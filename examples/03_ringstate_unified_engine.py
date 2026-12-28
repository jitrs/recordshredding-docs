"""常驻存算一体引擎：在线 ringstate StreamEngine 写内存特征库，盘后 BatchEngine 直接回放同一原始库。"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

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

FACTOR_SCRIPT = """
schema {
    ts_ns: Int64
    symbol: String
    price: Float64
}
key entity = "symbol"
key time = "ts_ns"

let mu20 = rolling_mean($price, 20).over("symbol")
let sd20 = rolling_std($price, 20).over("symbol")

export ma5 = rolling_mean($price, 5).over("symbol")
export z20 = ($price - mu20) / (sd20 + 1e-9)
export cs_z = zscore(z20).over("ts_ns")
"""

RAW_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ns", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("price", ColumnTypeFloat64(), nullable=False),
    ],
    key_column="ts_ns",
)
FEAT_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ns", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("ma5", ColumnTypeFloat64(), nullable=True),
        ColumnDef("z20", ColumnTypeFloat64(), nullable=True),
        ColumnDef("cs_z", ColumnTypeFloat64(), nullable=True),
    ],
    key_column="ts_ns",
)


class UnifiedFeatureEngine:
    """常驻存算一体引擎：在线 StreamEngine 实时写内存特征库，盘后 BatchEngine 直接回放同一原始库。"""

    def __init__(self, data_dir: Path) -> None:
        self.plan = rs.compile(FACTOR_SCRIPT)
        self.stream_eng = rs.StreamEngine.build(self.plan)
        self.raw_store = rshd.open(data_dir / "raw_ticks", schema=RAW_SCHEMA)
        self.live_feat = rshd.in_memory(FEAT_SCHEMA)

    def on_tick(self, tick: pa.Table, trade_date: str) -> None:
        self.raw_store.append(tick, series_column="symbol", partition=trade_date)
        step_out = self.stream_eng.step(tick)
        self.live_feat.append(
            pa.table(
                {
                    "ts_ns": tick["ts_ns"],
                    "symbol": tick["symbol"],
                    "ma5": step_out["ma5"],
                    "z20": step_out["z20"],
                    "cs_z": step_out["cs_z"],
                }
            ),
            series_column="symbol",
            partition=trade_date,
        )

    def replay_batch(self, trade_date: str) -> pa.Table:
        panel = self.raw_store.read(partitions=[trade_date]).sort_by(
            [("ts_ns", "ascending"), ("symbol", "ascending")]
        )
        out = rs.BatchEngine.build(self.plan).eval(panel)
        return pa.table(
            {
                "ts_ns": panel["ts_ns"],
                "symbol": panel["symbol"],
                "ma5": out["ma5"],
                "z20": out["z20"],
                "cs_z": out["cs_z"],
            }
        )

    def close(self) -> None:
        self.live_feat.close()
        self.raw_store.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("unified_engine")
    engine = UnifiedFeatureEngine(Path("./data/unified"))
    try:
        symbols = ["S1", "S2", "S3"]
        for t in range(30):
            tick = pa.table(
                {
                    "ts_ns": pa.array([1000 + t] * len(symbols), type=pa.int64()),
                    "symbol": pa.array(symbols, type=pa.string()),
                    "price": pa.array([10.0 + t * 0.5 + i * 2.0 for i in range(len(symbols))], type=pa.float64()),
                }
            )
            engine.on_tick(tick, "20261228")
        stream_tbl = engine.live_feat.read()
        batch_tbl = engine.replay_batch("20261228")
        logger.info("stream rows=%d batch rows=%d", stream_tbl.num_rows, batch_tbl.num_rows)
    finally:
        engine.close()
