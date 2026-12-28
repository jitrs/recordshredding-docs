"""生产级多进程一写多读（SWMR）+ 跨进程写锁互斥示例（纯 recordshredding + ringstate）：
- 进程 1（主写进程）：通过 ringstate LiveEngine 实时算指标并持续写入磁盘热表，持有 `<root>/.writer.lock`；
- 进程 2 / 3（2 个并发读进程）：打开同一数据集目录，零阻塞并发读取实时热数据；
- 进程 4（冲突写进程）：在主写进程持有锁期间尝试写入同一目录，立刻被写锁拒绝（RecordShreddingError）；
- 主写进程退出后，操作系统自动释放锁，重启后的新写进程可无缝接管继续写入。
"""

from __future__ import annotations

import logging
import math
import multiprocessing as mp
import sys
import time
from multiprocessing.synchronize import Event as MpEvent
from pathlib import Path

import pyarrow as pa
import recordshredding as rshd
import ringstate as rs
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    RecordShreddingError,
    SchemaDef,
)

SYMBOLS = ("BTC-USD", "ETH-USD", "SOL-USD")
BASE_PRICES = {"BTC-USD": 90_000.0, "ETH-USD": 3_200.0, "SOL-USD": 180.0}
TRADE_DATE = "20261228"

LIVE_SCRIPT = """
schema {
    ts_ms: Datetime("ms")
    symbol: String
    price: Float64
    volume: Float64
}
key entity = "symbol"
key time = "ts_ms"

let pv = $price * $volume
export ma5 = rolling_mean($price, 5).over("symbol")
export vwap5 = rolling_sum(pv, 5).over("symbol") / (rolling_sum($volume, 5).over("symbol") + 1e-9)
"""

SIGNAL_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ms", ColumnTypeInt64(), False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), False),
        ColumnDef("price", ColumnTypeFloat64(), False),
        ColumnDef("ma5", ColumnTypeFloat64(), True),
        ColumnDef("vwap5", ColumnTypeFloat64(), True),
    ],
    key_column="ts_ms",
)


def _setup_logging(role: str) -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format=f"%(asctime)s [{role} pid=%(process)d] %(message)s",
        datefmt="%H:%M:%S",
        force=True,
    )
    return logging.getLogger(role)


def _primary_writer_proc(
    ds_dir_str: str,
    total_ticks: int,
    first_ready: MpEvent,
    contender_done: MpEvent,
    writer_done: MpEvent,
    result_q: mp.Queue[tuple[str, int]],
) -> None:
    """进程 1（主写进程）：持有目录级 .writer.lock，持续将实时指标写入磁盘热表。"""
    log = _setup_logging("writer-primary")
    live = rs.LiveEngine.compile(LIVE_SCRIPT)
    total_rows = 0
    with rshd.open(Path(ds_dir_str), schema=SIGNAL_SCHEMA) as store:
        t0 = 1_735_400_000_000
        for step in range(total_ticks):
            ts_ms = t0 + step * 100
            prices: list[float] = []
            for idx, sym in enumerate(SYMBOLS):
                px = round(BASE_PRICES[sym] * (1.0 + 0.002 * math.sin((step + idx) * 0.25)), 4)
                vol = round(1.0 + (step % 5) * 0.5, 2)
                prices.append(px)
                live.put({"ts_ms": ts_ms, "symbol": sym, "price": px, "volume": vol})
            aligned = live.commit_at(ts_ms)
            n = aligned.num_rows
            batch = pa.table(
                {
                    "ts_ms": pa.array([ts_ms] * n, type=pa.int64()),
                    "symbol": pa.array(list(SYMBOLS[:n]), type=pa.string()),
                    "price": pa.array(prices[:n], type=pa.float64()),
                    "ma5": aligned["ma5"],
                    "vwap5": aligned["vwap5"],
                }
            )
            total_rows += store.append(batch, series_column="symbol", partition=TRADE_DATE).rows_written
            store.flush()
            if step == 0:
                first_ready.set()
                log.info("首次落盘完成并持有 .writer.lock (已写 %d 行)", total_rows)
            elif step in (total_ticks // 2, total_ticks - 1):
                log.info("tick=%d/%d 持续写入中 (累计 %d 行)", step + 1, total_ticks, total_rows)
            time.sleep(0.005)
        # 确保冲突写进程已经完成抢锁测试后再释放写锁
        contender_done.wait(timeout=15.0)
        store.checkpoint()
        log.info("checkpoint 完成并释放写锁 (共 %d 行)", total_rows)
    writer_done.set()
    result_q.put(("writer-primary", total_rows))


def _contending_writer_proc(
    ds_dir_str: str,
    first_ready: MpEvent,
    contender_done: MpEvent,
    result_q: mp.Queue[tuple[str, int]],
) -> None:
    """进程 4（冲突写进程）：在主写进程活跃期间尝试写入同一数据集，验证立刻被写锁拒绝。"""
    log = _setup_logging("writer-blocked")
    first_ready.wait(timeout=15.0)
    rejected = 0
    with rshd.open(Path(ds_dir_str), schema=SIGNAL_SCHEMA) as rival:
        try:
            rival.append(
                {
                    "ts_ms": [1_735_499_999_000],
                    "symbol": ["BTC-USD"],
                    "price": [99_999.0],
                    "ma5": [99_999.0],
                    "vwap5": [99_999.0],
                },
                series="BTC-USD",
                partition=TRADE_DATE,
            )
        except RecordShreddingError as exc:
            rejected = 1
            log.info("尝试双写被写锁拦截（预期行为）: %s", exc)
    contender_done.set()
    result_q.put(("writer-blocked", rejected))


def _reader_proc(
    role: str,
    ds_dir_str: str,
    target_symbol: str | None,
    first_ready: MpEvent,
    writer_done: MpEvent,
    result_q: mp.Queue[tuple[str, int]],
) -> None:
    """并发读进程：打开同一数据集目录，无锁并发读取实时热数据。"""
    log = _setup_logging(role)
    first_ready.wait(timeout=15.0)
    reads = 0
    last_rows = 0
    with rshd.open(Path(ds_dir_str)) as reader:
        while True:
            done_now = writer_done.is_set()
            tbl = reader.read(
                series=target_symbol,
                columns=["ts_ms", "symbol", "price", "ma5", "vwap5"],
            )
            reads += 1
            last_rows = tbl.num_rows
            if reads in (1, 10) or done_now:
                latest_px = tbl.column("price")[-1].as_py() if last_rows > 0 else float("nan")
                latest_ma5 = tbl.column("ma5")[-1].as_py() if last_rows > 0 else float("nan")
                log.info(
                    "read#%d 零阻塞读到 %d 行 | 最新 price=%.2f ma5=%.2f",
                    reads,
                    last_rows,
                    latest_px,
                    latest_ma5 if latest_ma5 is not None else float("nan"),
                )
            if done_now:
                break
            time.sleep(0.01)
    result_q.put((role, last_rows))


def main() -> None:
    log = _setup_logging("coordinator")
    ds_dir = Path("./data/mp_swmr")
    total_ticks = 40

    ctx = mp.get_context("spawn")
    first_ready = ctx.Event()
    contender_done = ctx.Event()
    writer_done = ctx.Event()
    result_q: mp.Queue[tuple[str, int]] = ctx.Queue()

    procs = [
        ctx.Process(
            target=_primary_writer_proc,
            args=(str(ds_dir), total_ticks, first_ready, contender_done, writer_done, result_q),
        ),
        ctx.Process(
            target=_reader_proc,
            args=("reader-btc", str(ds_dir), "BTC-USD", first_ready, writer_done, result_q),
        ),
        ctx.Process(
            target=_reader_proc,
            args=("reader-all", str(ds_dir), None, first_ready, writer_done, result_q),
        ),
        ctx.Process(
            target=_contending_writer_proc,
            args=(str(ds_dir), first_ready, contender_done, result_q),
        ),
    ]

    for p in procs:
        p.start()
    for p in procs:
        p.join(timeout=30.0)
        assert p.exitcode == 0, f"process {p.name} exited with {p.exitcode}"

    results = dict(result_q.get() for _ in procs)
    assert results["writer-primary"] == total_ticks * len(SYMBOLS)
    assert results["writer-blocked"] == 1, "expected contending writer to be rejected by lock"
    assert results["reader-btc"] == total_ticks
    assert results["reader-all"] == total_ticks * len(SYMBOLS)

    # 主写进程退出后，OS 自动释放 .writer.lock，新写进程可立即接管继续写入
    with rshd.open(ds_dir, schema=SIGNAL_SCHEMA) as takeover:
        extra = takeover.append(
            {
                "ts_ms": [1_735_400_999_000],
                "symbol": ["BTC-USD"],
                "price": [91_000.0],
                "ma5": [90_500.0],
                "vwap5": [90_400.0],
            },
            series="BTC-USD",
            partition=TRADE_DATE,
        )
        assert extra.rows_written == 1
        final_rows = takeover.read().num_rows

    log.info(
        "多进程 SWMR + 写锁验证完成 | 结果=%s | 接管后总行数=%d",
        results,
        final_rows,
    )


if __name__ == "__main__":
    main()
