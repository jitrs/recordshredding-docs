"""生产级同进程多线程一写多读（SWMR）纯内存示例（纯 recordshredding + ringstate）：
零磁盘 I/O：1 个写线程通过 ringstate LiveEngine 实时算指标写入匿名共享内存 Store，
3 个独立读线程并发从同一份内存 Store 零拷贝读取实时指标与运行盘中批量复核。
"""

from __future__ import annotations

import logging
import math
import sys
import threading
import time
from dataclasses import dataclass, field

import pyarrow as pa
import recordshredding as rshd
import ringstate as rs
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    SchemaDef,
)

SYMBOLS = ("BTC-USD", "ETH-USD", "SOL-USD", "NVDA")
BASE_PRICES = {"BTC-USD": 90_000.0, "ETH-USD": 3_200.0, "SOL-USD": 180.0, "NVDA": 140.0}

logger = logging.getLogger("swmr_hub")

# 写线程用 LiveEngine 实时产出 4 个指标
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
export ma20 = rolling_mean($price, 20).over("symbol")
export vwap5 = rolling_sum(pv, 5).over("symbol") / (rolling_sum($volume, 5).over("symbol") + 1e-9)
export cs_z = zscore($price).over("ts_ms")
"""

# 读线程 3 用 BatchEngine 直接对活内存表做盘中滚动波动复核
AUDIT_SCRIPT = """
schema {
    ts_ms: Int64
    symbol: String
    price: Float64
    ma5: Float64
}
key entity = "symbol"
key time = "ts_ms"

export spread = ($price - $ma5) / ($ma5 + 1e-9)
export vol10 = rolling_std($price, 10).over("symbol")
"""

SIGNAL_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ms", ColumnTypeInt64(), False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), False),
        ColumnDef("price", ColumnTypeFloat64(), False),
        ColumnDef("volume", ColumnTypeFloat64(), False),
        ColumnDef("ma5", ColumnTypeFloat64(), True),
        ColumnDef("ma20", ColumnTypeFloat64(), True),
        ColumnDef("vwap5", ColumnTypeFloat64(), True),
        ColumnDef("cs_z", ColumnTypeFloat64(), True),
    ],
    key_column="ts_ms",
)


@dataclass
class ThreadStats:
    reads: int = 0
    rows_seen: int = 0
    events: int = 0
    errors: list[BaseException] = field(default_factory=list)


class InMemorySignalHub:
    """同进程纯内存 SWMR 信号中枢：零写盘、零队列序列化、单写多读共享同一份列式内存。"""

    def __init__(self) -> None:
        # 纯内存模式：完全不触碰文件系统，所有线程共享同一 Store 句柄
        self.store = rshd.in_memory(SIGNAL_SCHEMA)
        self.live_engine = rs.LiveEngine.compile(LIVE_SCRIPT)
        self.audit_engine = rs.BatchEngine.compile(AUDIT_SCRIPT)
        self.first_batch_ready = threading.Event()
        self.writer_done = threading.Event()
        self.writer_rows = 0

    def _writer_loop(self, total_ticks: int, stats: ThreadStats) -> None:
        """单写线程：逐 tick 喂入 LiveEngine，commit_at 产出实时指标并追加到共享内存 Store。"""
        try:
            t0 = 1_735_300_000_000
            for step in range(total_ticks):
                ts_ms = t0 + step * 100
                prices: list[float] = []
                volumes: list[float] = []
                for idx, sym in enumerate(SYMBOLS):
                    drift = 1.0 + 0.002 * math.sin((step + idx) * 0.25) + 0.0001 * step
                    price = round(BASE_PRICES[sym] * drift, 4)
                    volume = round(1.5 + (step % 7) * 0.4 + idx * 0.2, 3)
                    prices.append(price)
                    volumes.append(volume)
                    self.live_engine.put(
                        {"ts_ms": ts_ms, "symbol": sym, "price": price, "volume": volume}
                    )

                aligned = self.live_engine.commit_at(ts_ms)
                n = aligned.num_rows
                if n > 0:
                    batch = pa.table(
                        {
                            "ts_ms": pa.array([ts_ms] * n, type=pa.int64()),
                            "symbol": pa.array(list(SYMBOLS[:n]), type=pa.string()),
                            "price": pa.array(prices[:n], type=pa.float64()),
                            "volume": pa.array(volumes[:n], type=pa.float64()),
                            "ma5": aligned["ma5"],
                            "ma20": aligned["ma20"],
                            "vwap5": aligned["vwap5"],
                            "cs_z": aligned["cs_z"],
                        }
                    )
                    summary = self.store.append(batch, series_column="symbol")
                    self.writer_rows += summary.rows_written
                    stats.rows_seen += summary.rows_written
                    stats.events += 1
                    self.first_batch_ready.set()
                    if step in (0, 25, 50, total_ticks - 1):
                        logger.info(
                            "tick=%d/%d 已写入总行数=%d (最新 ts_ms=%d)",
                            step + 1,
                            total_ticks,
                            self.writer_rows,
                            ts_ms,
                        )

                # 模拟实时行情到达节奏，让多个读线程并发观测到持续增长的水位
                time.sleep(0.0005)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)
        finally:
            self.first_batch_ready.set()
            self.writer_done.set()

    def _trend_reader_loop(self, symbol: str, stats: ThreadStats) -> None:
        """读线程 1：按水位增量订阅单标的（start 下推），实时监控 ma5/ma20 均线信号。"""
        last_ts = -1
        try:
            self.first_batch_ready.wait()
            while True:
                done_now = self.writer_done.is_set()
                tbl = self.store.read(
                    series=symbol,
                    columns=["ts_ms", "price", "ma5", "ma20", "vwap5"],
                    start=last_ts + 1 if last_ts >= 0 else None,
                )
                stats.reads += 1
                if tbl.num_rows > 0:
                    stats.rows_seen += tbl.num_rows
                    ts_col = tbl.column("ts_ms").to_pylist()
                    price_col = tbl.column("price").to_pylist()
                    ma5_col = tbl.column("ma5").to_pylist()
                    ma20_col = tbl.column("ma20").to_pylist()
                    vwap5_col = tbl.column("vwap5").to_pylist()
                    last_ts = int(ts_col[-1])
                    for m5, m20 in zip(ma5_col, ma20_col, strict=True):
                        if m5 is not None and m20 is not None and m5 > m20:
                            stats.events += 1
                    if stats.reads in (1, 15, 30) or done_now:
                        p = price_col[-1]
                        m5 = ma5_col[-1]
                        m20 = ma20_col[-1]
                        vw = vwap5_col[-1]
                        m5_s = f"{m5:.2f}" if m5 is not None else "NaN"
                        m20_s = f"{m20:.2f}" if m20 is not None else "NaN"
                        vw_s = f"{vw:.2f}" if vw is not None else "NaN"
                        logger.info(
                            "read#%d +%d行(累计 %d) | %s price=%.2f ma5=%s ma20=%s vwap5=%s",
                            stats.reads,
                            tbl.num_rows,
                            stats.rows_seen,
                            symbol,
                            p,
                            m5_s,
                            m20_s,
                            vw_s,
                        )
                if done_now:
                    break
                time.sleep(0.001)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)

    def _cross_section_reader_loop(self, stats: ThreadStats) -> None:
        """读线程 2：并发裁剪列读取最新截面 z-score（cs_z），跟踪全市场最强/最弱标的。"""
        try:
            self.first_batch_ready.wait()
            while True:
                done_now = self.writer_done.is_set()
                tbl = self.store.read(
                    columns=["ts_ms", "symbol", "price", "cs_z"],
                )
                stats.reads += 1
                if tbl.num_rows > 0:
                    stats.rows_seen = tbl.num_rows
                    # 取最新时间戳截面上的最大 |cs_z|
                    latest_ts = tbl.column("ts_ms")[-1].as_py()
                    cs_pairs = [
                        (sym, float(z))
                        for ts, sym, z in zip(
                            tbl.column("ts_ms").to_pylist(),
                            tbl.column("symbol").to_pylist(),
                            tbl.column("cs_z").to_pylist(),
                            strict=True,
                        )
                        if ts == latest_ts and z is not None
                    ]
                    if cs_pairs:
                        top_sym, top_z = max(cs_pairs, key=lambda item: abs(item[1]))
                        if abs(top_z) > 0.5:
                            stats.events += 1
                        if stats.reads in (1, 10, 20) or done_now:
                            logger.info(
                                "read#%d 当前表=%d行 | 最新截面最大 |cs_z|: %s (%+.3f)",
                                stats.reads,
                                tbl.num_rows,
                                top_sym,
                                top_z,
                            )
                if done_now:
                    break
                time.sleep(0.002)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)

    def _batch_audit_reader_loop(self, stats: ThreadStats) -> None:
        """读线程 3：在写入持续进行时，零拷贝全量扫描活内存表并运行 ringstate BatchEngine 盘中复核。"""
        try:
            self.first_batch_ready.wait()
            while True:
                done_now = self.writer_done.is_set()
                tbl = self.store.read(
                    columns=["ts_ms", "symbol", "price", "ma5"],
                )
                stats.reads += 1
                if tbl.num_rows >= len(SYMBOLS) * 10:
                    audit_out = self.audit_engine.eval(tbl)
                    stats.rows_seen = audit_out.num_rows
                    stats.events += 1
                    if stats.events in (1, 8, 15) or done_now:
                        last_spread = audit_out.column("spread")[-1].as_py()
                        last_vol = audit_out.column("vol10")[-1].as_py()
                        sp_s = f"{last_spread:+.5f}" if last_spread is not None else "NaN"
                        vl_s = f"{last_vol:.3f}" if last_vol is not None else "NaN"
                        logger.info(
                            "Batch复核#%d 扫描=%d行 | 末行 spread=%s vol10=%s",
                            stats.events,
                            audit_out.num_rows,
                            sp_s,
                            vl_s,
                        )
                if done_now:
                    break
                time.sleep(0.003)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)

    def run(self, total_ticks: int = 80) -> None:
        writer_stats = ThreadStats()
        trend_stats = ThreadStats()
        cs_stats = ThreadStats()
        audit_stats = ThreadStats()

        threads = [
            threading.Thread(
                target=self._writer_loop, args=(total_ticks, writer_stats), name="writer"
            ),
            threading.Thread(
                target=self._trend_reader_loop, args=("BTC-USD", trend_stats), name="reader-trend"
            ),
            threading.Thread(
                target=self._cross_section_reader_loop, args=(cs_stats,), name="reader-cs"
            ),
            threading.Thread(
                target=self._batch_audit_reader_loop, args=(audit_stats,), name="reader-audit"
            ),
        ]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        all_stats = [writer_stats, trend_stats, cs_stats, audit_stats]
        for s in all_stats:
            assert not s.errors, f"worker thread failed: {s.errors}"

        expected_rows = total_ticks * len(SYMBOLS)
        assert self.writer_rows == expected_rows
        assert trend_stats.rows_seen == total_ticks
        assert cs_stats.rows_seen == expected_rows
        assert audit_stats.rows_seen == expected_rows

        logger.info(
            "零写盘完成: writer=%d 行 (%d ticks) | trend_reader=%d 次读/%d 增量行/信号=%d | "
            "cs_reader=%d 次读/截面事件=%d | audit_reader=%d 次全量复核/末次行数=%d",
            self.writer_rows,
            writer_stats.events,
            trend_stats.reads,
            trend_stats.rows_seen,
            trend_stats.events,
            cs_stats.reads,
            cs_stats.events,
            audit_stats.reads,
            audit_stats.rows_seen,
        )

    def close(self) -> None:
        self.store.close()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(threadName)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    hub = InMemorySignalHub()
    try:
        hub.run(total_ticks=80)
    finally:
        hub.close()


if __name__ == "__main__":
    main()
