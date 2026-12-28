"""常驻分析读服务：单句柄复用，零拷贝对接 ringstate / Polars / DuckDB / PyArrow / Pandas。"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import duckdb
import polars as pl
import recordshredding as rshd
import ringstate as rs
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    SchemaDef,
)

SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ns", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("price", ColumnTypeFloat64(), nullable=False),
    ],
    key_column="ts_ns",
)
PLAN = rs.compile(
    """
    schema { ts_ns: Int64, symbol: String, price: Float64 }
    key entity = "symbol"
    key time = "ts_ns"
    export ma5 = rolling_mean($price, 5).over("symbol")
    """
)


class AnalyticsReader:
    """常驻分析读服务：单句柄复用，零拷贝对接 ringstate / Polars / DuckDB / PyArrow / Pandas。"""

    def __init__(self, store_path: Path) -> None:
        self.store = rshd.open(store_path, schema=SCHEMA)
        self.con = duckdb.connect()

    def run_queries(self) -> None:
        # 1) ringstate Batch：零拷贝读取并执行批量特征计算
        panel = self.store.read().sort_by([("ts_ns", "ascending"), ("symbol", "ascending")])
        feat_batch = rs.BatchEngine.build(PLAN).eval(panel)

        # 2) Polars：零拷贝转为 DataFrame
        df_pl = pl.from_arrow(self.store.read())

        # 3) DuckDB：通过 Arrow C Stream 协议直接对 Store 执行 SQL
        live_store = self.store  # noqa: F841
        agg = self.con.sql(
            "SELECT symbol, count(*) AS cnt, avg(price) AS avg_px FROM live_store GROUP BY symbol"
        ).to_arrow_table()

        # 4) PyArrow：流式逐批消费（适合大表或低内存环境）
        with self.store.batches(columns=["ts_ns", "price"], start=10, end=30) as reader:
            total = sum(batch.num_rows for batch in reader)

        # 5) Pandas：经 Arrow 转为 DataFrame
        df_pd = self.store.read().to_pandas()
        logging.getLogger("analytics_reader").info(
            "ringstate=%d polars=%d duckdb=%d pyarrow_window=%d pandas=%d",
            len(feat_batch["ma5"]),
            len(df_pl),
            agg.num_rows,
            total,
            len(df_pd),
        )

    def close(self) -> None:
        self.con.close()
        self.store.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    store_path = Path("./data/analytics")
    with rshd.open(store_path, schema=SCHEMA) as writer:
        for t in (10, 20, 30):
            writer.append(
                {"ts_ns": [t, t], "symbol": ["S1", "S2"], "price": [100.0 + t, 200.0 + t]},
                series_column="symbol",
                partition="20261228",
            )

    reader = AnalyticsReader(store_path)
    try:
        reader.run_queries()
    finally:
        reader.close()
