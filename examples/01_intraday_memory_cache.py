"""盘中纯内存实时缓存，收盘统一导出 Parquet / Vortex / Feather 冷归档。"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import pyarrow as pa
import recordshredding as rshd
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    ExportFormat,
    SchemaDef,
)

TICK_SCHEMA = SchemaDef(
    columns=[
        ColumnDef("ts_ns", ColumnTypeInt64(), nullable=False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), nullable=False),
        ColumnDef("price", ColumnTypeFloat64(), nullable=False),
    ],
    key_column="ts_ns",
)


class IntradayMemoryCache:
    """盘中纯内存实时缓存（零热盘 I/O），收盘统一导出冷归档。"""

    def __init__(self, archive_dir: Path) -> None:
        self.archive_dir = archive_dir
        self.store = rshd.in_memory(TICK_SCHEMA)

    def on_batch(self, batch: dict[str, list[object]], partition: str) -> None:
        self.store.append(batch, series_column="symbol", partition=partition)

    def query_live(self, symbol: str) -> pa.Table:
        return self.store.read(series=symbol, utf8=False)

    def export_eod(self, trade_date: str) -> None:
        out = self.archive_dir / trade_date
        self.store.export(out / "parquet", format=ExportFormat.PARQUET, partitions=[trade_date])
        self.store.export(out / f"{trade_date}.vortex", format=ExportFormat.VORTEX, partitions=[trade_date])
        self.store.export(out / f"{trade_date}.feather", format=ExportFormat.FEATHER, partitions=[trade_date])

    def close(self) -> None:
        self.store.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("intraday_cache")
    cache = IntradayMemoryCache(Path("./archive"))
    try:
        for t in (1000, 2000, 3000):
            cache.on_batch(
                {"ts_ns": [t, t], "symbol": ["S1", "S2"], "price": [10.0 + t * 1e-3, 20.0 + t * 1e-3]},
                partition="20261228",
            )
        logger.info("live S1 rows=%d", cache.query_live("S1").num_rows)
        cache.export_eod("20261228")
    finally:
        cache.close()
