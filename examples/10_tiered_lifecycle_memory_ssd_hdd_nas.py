"""End-to-end 4-tier lifecycle example:
pure in-memory live ingest + SSD hot flush + HDD cold promotion + NAS archive migration,
followed by a single unified streaming read across all 4 tiers.
"""

from __future__ import annotations

import logging
import shutil
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import recordshredding as rshd
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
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


def make_ticks(start_ts: int, count: int, symbols: list[str], base_price: float) -> pa.Table:
    return pa.table(
        {
            "ts_ns": [start_ts + i * 10 for i in range(count)],
            "symbol": [symbols[i % len(symbols)] for i in range(count)],
            "price": [base_price + i * 0.5 for i in range(count)],
        }
    )


def archive_partition_to_external_drive(
    src_store: rshd.Store,
    partition: str,
    nas_root: Path,
    hdd_root: Path,
) -> None:
    """Export an older partition to `<nas_root>/<partition>/<series>.parquet` and reclaim HDD space."""
    part_dir = nas_root / partition
    part_dir.mkdir(parents=True, exist_ok=True)
    for sym in src_store.series(partition=partition):
        tbl = src_store.read(partitions=[partition], series=sym)
        if tbl.num_rows > 0:
            pq.write_table(tbl, part_dir / f"{sym}.parquet", row_group_size=4)
    hdd_part = hdd_root / partition
    if hdd_part.exists():
        shutil.rmtree(hdd_part)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("tiered_lifecycle")

    # Simulate 3 independent drives/directories (pass native Linux or Windows paths directly).
    base = Path("./tiered_demo")
    if base.exists():
        shutil.rmtree(base)
    ssd_hot = base / "ssd_hot"
    hdd_cold = base / "hdd_cold"
    nas_archive = base / "nas_archive"
    for d in (ssd_hot, hdd_cold, nas_archive):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Hot disk flush (SSD) + 2. Cold promotion (SSD -> HDD)
    with rshd.open(
        ssd_hot,
        schema=TICK_SCHEMA,
        policy=OrderPolicy.STRICT_INCREASING,
        cold_root=hdd_cold,
        read_only_tiers=[nas_archive],
    ) as disk_store:
        d1_batch = make_ticks(1_000, 6, ["SYM_A", "SYM_B"], base_price=10.0)
        d2_cold_batch = make_ticks(2_000, 6, ["SYM_A", "SYM_B"], base_price=20.0)
        disk_store.append(d1_batch, series_column="symbol", partition="20261228")
        disk_store.append(d2_cold_batch, series_column="symbol", partition="20261229")
        disk_store.flush()
        durable_rows = disk_store.checkpoint()
        logger.info("[SSD hot flush] durable checkpoint rows=%d", durable_rows)

        # Seal and atomically promote across drives (SSD -> HDD), removing SSD source `.rshd` files.
        disk_store.seal("20261228")
        disk_store.seal("20261229")
        prom = disk_store.promote(delete_source=True)
        logger.info(
            "[SSD -> HDD promote] segments=%s total_rows=%d parquet_files=%d",
            prom.segment_ids,
            prom.total_rows,
            prom.parquet_files,
        )

        # 3. Move oldest partition 20261228 to read-only NAS archive (plain Parquet, no `.committed`)
        archive_partition_to_external_drive(disk_store, "20261228", nas_archive, hdd_cold)
        logger.info("[HDD -> NAS archive] migrated 20261228 to %s and reclaimed HDD", nas_archive)

        # Append live unsealed SSD rows into 20261229 (same partition spans SSD hot + HDD cold)
        d2_hot_batch = make_ticks(2_500, 4, ["SYM_A", "SYM_B"], base_price=25.0)
        disk_store.append(d2_hot_batch, series_column="symbol", partition="20261229")
        disk_store.flush()
        logger.info("[SSD live append] appended %d hot rows to 20261229", d2_hot_batch.num_rows)

    # 4. Pure in-memory live ingest (20261230) + 5. Unified streaming read across all 4 tiers:
    #    - 20261228 (6 rows) -> NAS read-only archive (external `.parquet`, no `.committed`)
    #    - 20261229 (6 rows) -> HDD cold (`.parquet` + `.committed`)
    #    - 20261229 (4 rows) -> SSD hot (`.rshd`)
    #    - 20261230 (4 rows) -> Pure in-memory (`in_memory()`, zero disk I/O)
    with rshd.in_memory(
        TICK_SCHEMA,
        policy=OrderPolicy.STRICT_INCREASING,
        cold_root=hdd_cold,
        read_only_tiers=[ssd_hot, nas_archive],
    ) as live_store:
        today_mem_batch = make_ticks(3_000, 4, ["SYM_A", "SYM_C"], base_price=30.0)
        live_store.append(today_mem_batch, series_column="symbol", partition="20261230")
        logger.info("[In-memory live] appended %d rows to 20261230 (zero disk I/O)", today_mem_batch.num_rows)

        # A. Lazy zero-copy Arrow C Stream across all 4 tiers (20 rows total)
        total_streamed = 0
        batch_count = 0
        with live_store.batches(
            columns=["ts_ns", "symbol", "price"],
            partition_column="dt",
        ) as reader:
            for batch in reader:
                total_streamed += batch.num_rows
                batch_count += 1
        assert total_streamed == 20, f"expected 20 rows across 4 tiers, got {total_streamed}"
        logger.info(
            "[4-tier streaming read] Memory+SSD+HDD+NAS: batches=%d total_rows=%d partitions=%s",
            batch_count,
            total_streamed,
            live_store.partitions,
        )

        # B. Pushdown query across all 4 tiers (series + key range + column projection)
        filtered = live_store.read(
            series="SYM_A",
            start=1_020,
            end=3_020,
            columns=["ts_ns", "price"],
            partition_column="dt",
        )
        logger.info(
            "[4-tier filtered read] SYM_A in [1020, 3020] rows=%d ts=%s",
            filtered.num_rows,
            filtered.column("ts_ns").to_pylist(),
        )
        assert filtered.num_rows > 0

    # C. Offline research streaming read across the 3 disk tiers (SSD + HDD + NAS = 16 rows)
    with rshd.batches(ssd_hot, read_only_tiers=[hdd_cold, nas_archive]) as reader:
        disk_tbl = reader.read_all()
    assert disk_tbl.num_rows == 16, f"expected 16 disk rows, got {disk_tbl.num_rows}"
    logger.info("[3-tier offline read] rshd.batches(SSD, [HDD, NAS]) rows=%d", disk_tbl.num_rows)


if __name__ == "__main__":
    main()
