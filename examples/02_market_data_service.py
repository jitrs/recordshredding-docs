"""常驻行情存储服务：启动建句柄、高频写入、周期 checkpoint、换日无感归档昨日。"""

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
    OrderPolicy,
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


class MarketDataService:
    """常驻行情存储服务：启动建句柄、高频写入、周期 checkpoint、换日归档昨日。"""

    def __init__(self, data_dir: Path, checkpoint_every: int = 100) -> None:
        self.data_dir = data_dir
        self.checkpoint_every = checkpoint_every
        self._batches = 0
        self.store = rshd.open(
            data_dir / "market_data",
            schema=TICK_SCHEMA,
            policy=OrderPolicy.STRICT_INCREASING,
        )

    def on_tick_batch(self, batch: dict[str, list[object]], trade_date: str) -> None:
        self.store.append(batch, series_column="symbol", partition=trade_date)
        self._batches += 1
        if self._batches % self.checkpoint_every == 0:
            self.store.checkpoint()  # Stage 3: 落盘屏障，可安全 ACK 上游
        else:
            self.store.flush()  # Stage 2: 异步刷盘，不阻塞写入

    def on_day_rollover(self, prev_date: str, export_dir: Path) -> None:
        # 仅封口并归档昨日分区，今日分区继续正常接收热写
        self.store.seal(prev_date)
        self.store.promote(partition=prev_date, delete_source=True)
        self.store.compact(partition=prev_date)
        self.store.export(export_dir / f"{prev_date}_pq", format=ExportFormat.PARQUET, partitions=[prev_date])
        self.store.export(export_dir / f"{prev_date}.vortex", format=ExportFormat.VORTEX, partitions=[prev_date])
        self.store.export(export_dir / f"{prev_date}.feather", format=ExportFormat.FEATHER, partitions=[prev_date])

    def query_days(self, dates: list[str]) -> pa.Table:
        # 自动合并昨日冷 Parquet 与今日热 .rshd
        return self.store.read(partitions=dates, partition_column="trade_date")

    def close(self) -> None:
        self.store.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("market_data")
    svc = MarketDataService(Path("./data"), checkpoint_every=2)
    try:
        svc.on_tick_batch({"ts_ns": [10, 10], "symbol": ["S1", "S2"], "price": [100.1, 200.2]}, "20261227")
        svc.on_tick_batch({"ts_ns": [20, 20], "symbol": ["S1", "S2"], "price": [100.5, 200.8]}, "20261227")
        # 换日：今日数据先流入，再归档昨日
        svc.on_tick_batch({"ts_ns": [30, 30], "symbol": ["S1", "S2"], "price": [101.0, 201.5]}, "20261228")
        svc.on_day_rollover("20261227", Path("./data/exports"))
        logger.info("cross-day rows=%d", svc.query_days(["20261227", "20261228"]).num_rows)
    finally:
        svc.close()
