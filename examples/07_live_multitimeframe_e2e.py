"""生产级多标的 E2E 示例（纯 recordshredding + ringstate）：
单条 tick -> LiveEngine.put 实时指标 -> 每秒对齐 commit_at / flush -> ringstate 原生 resample 视图 (15s/1m/5m/15m/1h) -> 多表+指标存盘。
"""

from __future__ import annotations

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


class MultiTimeframeLiveService:
    """纯 recordshredding + ringstate 常驻多标的实时特征与多周期 K 线服务。"""

    def __init__(self, data_dir: Path) -> None:
        self.live_eng = rs.LiveEngine.compile(MTF_SCRIPT)

        # 启动时打开全部持久化实表句柄并长期复用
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
            self._last_aligned_by_tf[tf] = (bucket_ms, bar_tbl)
            if next_sec_ms is None:
                self.bar_stores[tf].append(bar_tbl, series_column="symbol", partition=trade_date)
                self.bar_stores[tf].flush()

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

    def close(self) -> None:
        for store in self.bar_stores.values():
            store.close()
        self.aligned_1s.close()
        self.tick_live.close()
        self.raw_ticks.close()


if __name__ == "__main__":
    svc = MultiTimeframeLiveService(Path("./data/live_mtf"))
    try:
        symbols = ["S1", "S2", "S3"]
        trade_date = "20261228"
        base_ms = 1_766_900_000 * MS_PER_SEC

        # 模拟跨越 2 小时（每 15 秒每标的一条单笔 tick，共 480 个时间点 x 3 标的 = 1,440 条单笔 tick）
        for step in range(480):
            sec_ms = base_ms + step * 15 * MS_PER_SEC
            for idx, sym in enumerate(symbols):
                price = 100.0 + idx * 25.0 + step * 0.15 + ((step + idx) % 5) * 0.2
                volume = 10.0 + ((step + idx) % 7) * 2.0
                svc.on_tick(sec_ms + idx * 10, sym, price, volume, trade_date)

        svc.finalize_day(trade_date)
        bar_counts = {tf: store.read().num_rows for tf, store in svc.bar_stores.items()}
        print(
            "raw_ticks:", svc.raw_ticks.read().num_rows,
            "tick_live:", svc.tick_live.read().num_rows,
            "aligned_1s:", svc.aligned_1s.read().num_rows,
            "bars:", bar_counts,
        )
    finally:
        svc.close()
