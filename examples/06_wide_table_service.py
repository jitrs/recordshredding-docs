"""常驻单宽表服务：启动打开一次句柄，逐 tick 计算特征后合成宽表写入，读取按列裁剪。"""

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
WIDE_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ns", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("price", ColumnTypeFloat64(), nullable=False),
        ColumnDef("ma5", ColumnTypeFloat64(), nullable=True),
        ColumnDef("z20", ColumnTypeFloat64(), nullable=True),
        ColumnDef("cs_z", ColumnTypeFloat64(), nullable=True),
    ],
    key_column="ts_ns",
)


class WideTableService:
    """常驻单宽表服务：启动打开一次句柄，逐 tick 计算特征后合成宽表写入，读取按列裁剪。"""

    def __init__(self, data_dir: Path) -> None:
        self.stream_eng = rs.StreamEngine.build(PLAN)
        self.store = rshd.open(data_dir / "wide_table", schema=WIDE_SCHEMA)

    def on_tick(self, tick: pa.Table, trade_date: str) -> None:
        step_out = self.stream_eng.step(tick)
        wide_tick = pa.table(
            {
                "ts_ns": tick["ts_ns"],
                "symbol": tick["symbol"],
                "price": tick["price"],
                "ma5": step_out["ma5"],
                "z20": step_out["z20"],
                "cs_z": step_out["cs_z"],
            }
        )
        self.store.append(wide_tick, series_column="symbol", partition=trade_date)

    def read_raw_only(self) -> pa.Table:
        return self.store.read(columns=["ts_ns", "symbol", "price"])

    def read_features_only(self) -> pa.Table:
        return self.store.read(columns=["ts_ns", "symbol", "ma5", "z20", "cs_z"])

    def close(self) -> None:
        self.store.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("wide_table")
    svc = WideTableService(Path("./data/wide"))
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
        logger.info(
            "raw_only=%s feat_only=%s",
            svc.read_raw_only().column_names,
            svc.read_features_only().column_names,
        )
    finally:
        svc.close()
