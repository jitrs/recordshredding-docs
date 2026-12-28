"""生产级多线程 + 多周期 + 写盘 E2E 示例（纯 recordshredding + ringstate）：
1 个写线程：单条 tick -> LiveEngine.put 实时指标 -> 每秒对齐 commit_at / flush -> 原生 resample 视图 (15s/1m/5m/15m/1h) -> 8 张磁盘实表持续落盘；
3 个读线程：并发从同一批磁盘热表零拷贝读取逐笔指标、秒级对齐截面指标和多周期 K 线指标。
"""

from __future__ import annotations

import logging
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import pyarrow as pa
import recordshredding as rshd
import ringstate as rs
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    OrderPolicy,
    SchemaDef,
)

MS_PER_SEC = 1_000
logger = logging.getLogger("live_mtf")
TIMEFRAMES: dict[str, int] = {
    "15s": 15 * MS_PER_SEC,
    "1m": 60 * MS_PER_SEC,
    "5m": 5 * 60 * MS_PER_SEC,
    "15m": 15 * 60 * MS_PER_SEC,
    "1h": 60 * 60 * MS_PER_SEC,
}

# 单份 ringstate 脚本同时完成逐笔指标、跨标的截面指标，以及 15s/1m/5m/15m/1h 原生 resample 视图
MTF_SCRIPT = """
schema {
    ts_ms: Datetime("ms")
    symbol: String
    price: Float64
    volume: Float64
}
key entity = "symbol"
key time = "ts_ms"

let pv = $price * $volume
export tick_ma5 = rolling_mean($price, 5).over("symbol")
export tick_vwap = rolling_sum(pv, 5).over("symbol") / (rolling_sum($volume, 5).over("symbol") + 1e-9)
export tick_cs_z = zscore($price).over("ts_ms")

resample s15 = "15s" (align = "live") {
    let o = first($price)
    let h = max($price)
    let l = min($price)
    let c = last($price)
    let v = sum($volume)
    export open = o
    export high = h
    export low = l
    export close = c
    export volume = v
    export ma3 = rolling_mean(c, 3).over("symbol")
    export rk = rank(c).over("ts_ms")
}

resample m1 = "1m" (align = "live") {
    let o = first($price)
    let h = max($price)
    let l = min($price)
    let c = last($price)
    let v = sum($volume)
    export open = o
    export high = h
    export low = l
    export close = c
    export volume = v
    export ma3 = rolling_mean(c, 3).over("symbol")
    export rk = rank(c).over("ts_ms")
}

resample m5 = "5m" (align = "live") {
    let o = first($price)
    let h = max($price)
    let l = min($price)
    let c = last($price)
    let v = sum($volume)
    export open = o
    export high = h
    export low = l
    export close = c
    export volume = v
    export ma3 = rolling_mean(c, 3).over("symbol")
    export rk = rank(c).over("ts_ms")
}

resample m15 = "15m" (align = "live") {
    let o = first($price)
    let h = max($price)
    let l = min($price)
    let c = last($price)
    let v = sum($volume)
    export open = o
    export high = h
    export low = l
    export close = c
    export volume = v
    export ma3 = rolling_mean(c, 3).over("symbol")
    export rk = rank(c).over("ts_ms")
}

resample h1 = "1h" (align = "live") {
    let o = first($price)
    let h = max($price)
    let l = min($price)
    let c = last($price)
    let v = sum($volume)
    export open = o
    export high = h
    export low = l
    export close = c
    export volume = v
    export ma3 = rolling_mean(c, 2).over("symbol")
    export rk = rank(c).over("ts_ms")
}

export s15_open = s15.open
export s15_high = s15.high
export s15_low = s15.low
export s15_close = s15.close
export s15_volume = s15.volume
export s15_ma3 = s15.ma3
export s15_rk = s15.rk

export m1_open = m1.open
export m1_high = m1.high
export m1_low = m1.low
export m1_close = m1.close
export m1_volume = m1.volume
export m1_ma3 = m1.ma3
export m1_rk = m1.rk

export m5_open = m5.open
export m5_high = m5.high
export m5_low = m5.low
export m5_close = m5.close
export m5_volume = m5.volume
export m5_ma3 = m5.ma3
export m5_rk = m5.rk

export m15_open = m15.open
export m15_high = m15.high
export m15_low = m15.low
export m15_close = m15.close
export m15_volume = m15.volume
export m15_ma3 = m15.ma3
export m15_rk = m15.rk

export h1_open = h1.open
export h1_high = h1.high
export h1_low = h1.low
export h1_close = h1.close
export h1_volume = h1.volume
export h1_ma3 = h1.ma3
export h1_rk = h1.rk
"""

TF_PREFIX = {"15s": "s15", "1m": "m1", "5m": "m5", "15m": "m15", "1h": "h1"}

RAW_TICK_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ms", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("price", ColumnTypeFloat64(), nullable=False),
        ColumnDef("volume", ColumnTypeFloat64(), nullable=False),
    ],
    key_column="ts_ms",
)
TICK_LIVE_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ms", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("price", ColumnTypeFloat64(), nullable=False),
        ColumnDef("tick_ma5", ColumnTypeFloat64(), nullable=True),
        ColumnDef("tick_vwap", ColumnTypeFloat64(), nullable=True),
    ],
    key_column="ts_ms",
)
ALIGNED_1S_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ms", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("tick_ma5", ColumnTypeFloat64(), nullable=True),
        ColumnDef("tick_vwap", ColumnTypeFloat64(), nullable=True),
        ColumnDef("tick_cs_z", ColumnTypeFloat64(), nullable=True),
        ColumnDef("s15_ma3", ColumnTypeFloat64(), nullable=True),
        ColumnDef("m1_ma3", ColumnTypeFloat64(), nullable=True),
        ColumnDef("m5_ma3", ColumnTypeFloat64(), nullable=True),
        ColumnDef("m15_ma3", ColumnTypeFloat64(), nullable=True),
        ColumnDef("h1_ma3", ColumnTypeFloat64(), nullable=True),
    ],
    key_column="ts_ms",
)
BAR_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ms", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("open", ColumnTypeFloat64(), nullable=True),
        ColumnDef("high", ColumnTypeFloat64(), nullable=True),
        ColumnDef("low", ColumnTypeFloat64(), nullable=True),
        ColumnDef("close", ColumnTypeFloat64(), nullable=True),
        ColumnDef("volume", ColumnTypeFloat64(), nullable=True),
        ColumnDef("ma3", ColumnTypeFloat64(), nullable=True),
        ColumnDef("rk", ColumnTypeFloat64(), nullable=True),
    ],
    key_column="ts_ms",
)


@dataclass
class ReaderStats:
    reads: int = 0
    rows_seen: int = 0
    errors: list[BaseException] = field(default_factory=list)


class MultiTimeframeLiveService:
    """纯 recordshredding + ringstate 常驻多线程多标的实时特征与多周期 K 线写盘服务。"""

    def __init__(self, data_dir: Path) -> None:
        self.live_eng = rs.LiveEngine.compile(MTF_SCRIPT)

        # 启动时打开全部 8 张持久化磁盘热表句柄并长期复用
        self.raw_ticks = rshd.open(data_dir / "raw_ticks", schema=RAW_TICK_SCHEMA, policy=OrderPolicy.NON_DECREASING)
        self.tick_live = rshd.open(data_dir / "tick_live", schema=TICK_LIVE_SCHEMA, policy=OrderPolicy.NON_DECREASING)
        self.aligned_1s = rshd.open(
            data_dir / "aligned_1s", schema=ALIGNED_1S_SCHEMA, policy=OrderPolicy.STRICT_INCREASING
        )
        self.bar_stores: dict[str, rshd.Store] = {
            tf: rshd.open(data_dir / f"bars_{tf}", schema=BAR_SCHEMA, policy=OrderPolicy.STRICT_INCREASING)
            for tf in TIMEFRAMES
        }

        self._cur_sec_ms: int | None = None
        self._entity_order: list[str] = []
        self._known_entities: set[str] = set()
        self._has_uncommitted = False
        self._last_aligned_by_tf: dict[str, tuple[int, pa.Table]] = {}

        # 线程同步事件：写线程首次落表后唤醒对应读线程，结束时通知收尾
        self.tick_ready = threading.Event()
        self.aligned_ready = threading.Event()
        self.bars_ready = threading.Event()
        self.writer_done = threading.Event()

    def on_tick(self, ts_ms: int, symbol: str, price: float, volume: float, trade_date: str) -> dict[str, object]:
        """单条 tick 入口：写原始表 -> LiveEngine.put 取实时指标 -> 写 tick 实时指标表；跨秒提交对齐行指标并每秒 flush。"""
        sec_ms = (ts_ms // MS_PER_SEC) * MS_PER_SEC
        if self._cur_sec_ms is not None and sec_ms > self._cur_sec_ms:
            self._commit_second_and_flush(self._cur_sec_ms, sec_ms, trade_date)
        self._cur_sec_ms = sec_ms

        # 1) 原始单条 tick 写入热表
        self.raw_ticks.append(
            {"ts_ms": [ts_ms], "symbol": [symbol], "price": [price], "volume": [volume]},
            series=symbol,
            partition=trade_date,
        )

        # 2) ringstate LiveEngine.put：单条 tick 实时预览指标（含实时多周期视图）
        if symbol not in self._known_entities:
            self._known_entities.add(symbol)
            self._entity_order.append(symbol)
        preview = self.live_eng.put({"ts_ms": sec_ms, "symbol": symbol, "price": price, "volume": volume})
        self._has_uncommitted = True

        # 3) 写入逐笔实时指标表
        self.tick_live.append(
            {
                "ts_ms": [ts_ms],
                "symbol": [symbol],
                "price": [price],
                "tick_ma5": [preview["tick_ma5"]],
                "tick_vwap": [preview["tick_vwap"]],
            },
            series=symbol,
            partition=trade_date,
        )
        self.tick_ready.set()
        return preview

    def _commit_second_and_flush(self, sec_ms: int, next_sec_ms: int | None, trade_date: str) -> None:
        """按 1 秒对齐提交截面行指标，按周期边界落盘 1m/5m/15m/1h 实表，并对所有热表执行每秒 flush。"""
        if not self._has_uncommitted:
            return
        aligned = self.live_eng.commit_at(sec_ms)
        self._has_uncommitted = False

        n = aligned.num_rows
        syms = pa.array(self._entity_order[:n], type=pa.string())
        aligned_tbl = pa.table(
            {
                "ts_ms": pa.array([sec_ms] * n, type=pa.int64()),
                "symbol": syms,
                "tick_ma5": aligned["tick_ma5"],
                "tick_vwap": aligned["tick_vwap"],
                "tick_cs_z": aligned["tick_cs_z"],
                "s15_ma3": aligned["s15_ma3"],
                "m1_ma3": aligned["m1_ma3"],
                "m5_ma3": aligned["m5_ma3"],
                "m15_ma3": aligned["m15_ma3"],
                "h1_ma3": aligned["h1_ma3"],
            }
        )
        self.aligned_1s.append(aligned_tbl, series_column="symbol", partition=trade_date)
        self.aligned_ready.set()

        # 利用 ringstate 原生 resample 视图输出：在每个周期桶切换或收尾时，直接写入对应周期实表
        for tf, period_ms in TIMEFRAMES.items():
            bucket_ms = (sec_ms // period_ms) * period_ms
            prefix = TF_PREFIX[tf]
            bar_tbl = pa.table(
                {
                    "ts_ms": pa.array([bucket_ms] * n, type=pa.int64()),
                    "symbol": syms,
                    "open": aligned[f"{prefix}_open"],
                    "high": aligned[f"{prefix}_high"],
                    "low": aligned[f"{prefix}_low"],
                    "close": aligned[f"{prefix}_close"],
                    "volume": aligned[f"{prefix}_volume"],
                    "ma3": aligned[f"{prefix}_ma3"],
                    "rk": aligned[f"{prefix}_rk"],
                }
            )
            prev = self._last_aligned_by_tf.get(tf)
            if prev is not None and prev[0] < bucket_ms:
                self.bar_stores[tf].append(prev[1], series_column="symbol", partition=trade_date)
                self.bar_stores[tf].flush()
                if tf == "15s":
                    self.bars_ready.set()
            self._last_aligned_by_tf[tf] = (bucket_ms, bar_tbl)
            if next_sec_ms is None:
                self.bar_stores[tf].append(bar_tbl, series_column="symbol", partition=trade_date)
                self.bar_stores[tf].flush()
                self.bars_ready.set()

        # 每秒异步 flush 热页
        self.raw_ticks.flush()
        self.tick_live.flush()
        self.aligned_1s.flush()

    def finalize_day(self, trade_date: str) -> None:
        """提交最后一秒未落盘的截面指标与各周期最后一根 K 线，并统一 checkpoint 落盘确认。"""
        if self._cur_sec_ms is not None and self._has_uncommitted:
            self._commit_second_and_flush(self._cur_sec_ms, None, trade_date)
        self.raw_ticks.checkpoint()
        self.tick_live.checkpoint()
        self.aligned_1s.checkpoint()
        for store in self.bar_stores.values():
            store.checkpoint()

    def _writer_loop(self, symbols: list[str], trade_date: str, steps: int, stats: ReaderStats) -> None:
        """单写线程：逐条喂入 tick，实时写盘 8 张表并在收尾执行 checkpoint 落盘确认。"""
        base_ms = 1_766_900_000 * MS_PER_SEC
        try:
            for step in range(steps):
                sec_ms = base_ms + step * 15 * MS_PER_SEC
                for idx, sym in enumerate(symbols):
                    price = 100.0 + idx * 25.0 + step * 0.15 + ((step + idx) % 5) * 0.2
                    volume = 10.0 + ((step + idx) % 7) * 2.0
                    self.on_tick(sec_ms + idx * 10, sym, price, volume, trade_date)
                    stats.rows_seen += 1
                if step in (0, steps // 2, steps - 1):
                    logger.info("step=%d/%d 已写盘 tick=%d", step + 1, steps, stats.rows_seen)
            self.finalize_day(trade_date)
            logger.info("写盘与全表 checkpoint 完成 (共 %d ticks)", stats.rows_seen)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)
        finally:
            self.tick_ready.set()
            self.aligned_ready.set()
            self.bars_ready.set()
            self.writer_done.set()

    def _tick_reader_loop(self, symbol: str, stats: ReaderStats) -> None:
        """读线程 1：从磁盘热表 tick_live 按 start 水位增量订阅逐笔实时指标。"""
        last_ts = -1
        try:
            self.tick_ready.wait()
            while True:
                done_now = self.writer_done.is_set()
                tbl = self.tick_live.read(
                    series=symbol,
                    columns=["ts_ms", "price", "tick_ma5", "tick_vwap"],
                    start=last_ts + 1 if last_ts >= 0 else None,
                )
                stats.reads += 1
                if tbl.num_rows > 0:
                    stats.rows_seen += tbl.num_rows
                    last_ts = int(tbl.column("ts_ms")[-1].as_py())
                    if stats.reads in (1, 10) or done_now:
                        px = tbl.column("price")[-1].as_py()
                        ma5 = tbl.column("tick_ma5")[-1].as_py()
                        vwap = tbl.column("tick_vwap")[-1].as_py()
                        logger.info(
                            "read#%d +%d行(累计 %d) | %s price=%.2f tick_ma5=%.2f tick_vwap=%.2f",
                            stats.reads,
                            tbl.num_rows,
                            stats.rows_seen,
                            symbol,
                            px,
                            ma5 if ma5 is not None else float("nan"),
                            vwap if vwap is not None else float("nan"),
                        )
                if done_now:
                    break
                time.sleep(0.002)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)

    def _aligned_reader_loop(self, stats: ReaderStats) -> None:
        """读线程 2：并发读取秒级对齐磁盘热表 aligned_1s，观测多周期联合指标。"""
        try:
            self.aligned_ready.wait()
            while True:
                done_now = self.writer_done.is_set()
                tbl = self.aligned_1s.read(
                    columns=["ts_ms", "symbol", "tick_cs_z", "s15_ma3", "m1_ma3", "m5_ma3", "h1_ma3"],
                )
                stats.reads += 1
                if tbl.num_rows > 0:
                    stats.rows_seen = tbl.num_rows
                    if stats.reads in (1, 8) or done_now:
                        cs_z = tbl.column("tick_cs_z")[-1].as_py()
                        m1 = tbl.column("m1_ma3")[-1].as_py()
                        h1 = tbl.column("h1_ma3")[-1].as_py()
                        logger.info(
                            "read#%d aligned_1s=%d行 | 末行 cs_z=%+.3f m1_ma3=%s h1_ma3=%s",
                            stats.reads,
                            tbl.num_rows,
                            cs_z if cs_z is not None else 0.0,
                            f"{m1:.2f}" if m1 is not None else "NaN",
                            f"{h1:.2f}" if h1 is not None else "NaN",
                        )
                if done_now:
                    break
                time.sleep(0.003)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)

    def _bars_reader_loop(self, stats: ReaderStats) -> None:
        """读线程 3：并发读取多周期磁盘 K 线表（15s/1m/5m/15m/1h），观测各周期实时闭合进度。"""
        try:
            self.bars_ready.wait()
            while True:
                done_now = self.writer_done.is_set()
                counts: dict[str, int] = {}
                for tf, store in self.bar_stores.items():
                    try:
                        counts[tf] = store.read(columns=["ts_ms", "close", "ma3", "rk"]).num_rows
                    except rshd.RecordShreddingError:
                        counts[tf] = 0
                stats.reads += 1
                stats.rows_seen = sum(counts.values())
                if stats.reads in (1, 6) or done_now:
                    logger.info("read#%d 各周期已落盘 K 线行数=%s", stats.reads, counts)
                if done_now:
                    break
                time.sleep(0.004)
        except BaseException as exc:  # noqa: BLE001
            stats.errors.append(exc)

    def run_multithreaded(self, symbols: list[str], trade_date: str, steps: int = 480) -> None:
        writer_stats = ReaderStats()
        tick_stats = ReaderStats()
        aligned_stats = ReaderStats()
        bars_stats = ReaderStats()

        threads = [
            threading.Thread(
                target=self._writer_loop, args=(symbols, trade_date, steps, writer_stats), name="writer"
            ),
            threading.Thread(
                target=self._tick_reader_loop, args=(symbols[0], tick_stats), name="reader-tick"
            ),
            threading.Thread(
                target=self._aligned_reader_loop, args=(aligned_stats,), name="reader-1s"
            ),
            threading.Thread(
                target=self._bars_reader_loop, args=(bars_stats,), name="reader-bars"
            ),
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        for s in (writer_stats, tick_stats, aligned_stats, bars_stats):
            assert not s.errors, f"worker thread failed: {s.errors}"

        bar_counts = {tf: store.read().num_rows for tf, store in self.bar_stores.items()}
        assert tick_stats.rows_seen == steps
        assert aligned_stats.rows_seen == steps * len(symbols)
        assert bars_stats.rows_seen == sum(bar_counts.values())

        logger.info(
            "多线程多周期写盘完成 | raw_ticks=%d tick_live=%d aligned_1s=%d bars=%s",
            self.raw_ticks.read().num_rows,
            self.tick_live.read().num_rows,
            self.aligned_1s.read().num_rows,
            bar_counts,
        )

    def close(self) -> None:
        for store in self.bar_stores.values():
            store.close()
        self.aligned_1s.close()
        self.tick_live.close()
        self.raw_ticks.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(threadName)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    svc = MultiTimeframeLiveService(Path("./data/live_mtf"))
    try:
        svc.run_multithreaded(symbols=["S1", "S2", "S3"], trade_date="20261228", steps=480)
    finally:
        svc.close()
