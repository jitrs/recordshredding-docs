"""常驻双表服务（纯 recordshredding + ringstate）：启动时打开原始表与特征表，运行时持续复用并支持实时关联读取。"""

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

PLAN = rs.compile(
    """
    schema { ts_ns: Int64, symbol: String, price: Float64 }
    key entity = "symbol"
    key time = "ts_ns"
    let mu20 = rolling_mean($price, 20).over("symbol")
    let sd20 = rolling_std($price, 20).over("symbol")
    export ma5 = rolling_mean($price, 5).over("symbol")
    export z20 = ($price - mu20) / (sd20 + 1e-9)
    export cs_z = zscore(z20).over("ts_ns")
    """
)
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


class DualTableService:
    """常驻双表服务：启动时打开原始表与特征表，运行时持续复用并支持按需关联读取。"""

    def __init__(self, data_dir: Path) -> None:
        self.stream_eng = rs.StreamEngine.build(PLAN)
        self.raw_store = rshd.open(data_dir / "raw_table", schema=RAW_SCHEMA)
        self.feat_store = rshd.open(data_dir / "feat_table", schema=FEAT_SCHEMA)

    def on_tick(self, tick: pa.Table, trade_date: str) -> None:
        self.raw_store.append(tick, series_column="symbol", partition=trade_date)
        step_out = self.stream_eng.step(tick)
        self.feat_store.append(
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

    def query_joined(self) -> pa.Table:
        raw_tbl = self.raw_store.read()
        feat_tbl = self.feat_store.read()
        return raw_tbl.join(feat_tbl, keys=["ts_ns", "symbol"]).sort_by(
            [("ts_ns", "ascending"), ("symbol", "ascending")]
        )

    def close(self) -> None:
        self.feat_store.close()
        self.raw_store.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("dual_table")
    svc = DualTableService(Path("./data/dual"))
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
            svc.on_tick(tick, "20261228")
        joined = svc.query_joined()
        logger.info("joined rows=%d cols=%s", joined.num_rows, joined.column_names)
    finally:
        svc.close()
