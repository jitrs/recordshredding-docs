"""End-to-end tests for cross-platform 3-tier storage (Memory/SSD hot + HDD cold + NAS archive)."""

from __future__ import annotations

import os
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import recordshredding as rshd


def _tick_schema() -> rshd.SchemaDef:
    return rshd.SchemaDef(
        columns=[
            rshd.ColumnDef("ts_ns", rshd.ColumnTypeInt64(), False),
            rshd.ColumnDef("host", rshd.ColumnTypeFixedStr(16), False),
            rshd.ColumnDef("price", rshd.ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )


def _write_external_parquet(path: Path, table: pa.Table, row_group_size: int = 4) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, row_group_size=row_group_size)


def test_python_three_tier_ssd_hdd_nas_streaming(tmp_path: Path) -> None:
    ssd_hot = tmp_path / "ssd_hot"
    hdd_cold = tmp_path / "hdd_cold"
    nas_arch = tmp_path / "nas_arch"
    ssd_hot.mkdir()
    hdd_cold.mkdir()
    nas_arch.mkdir()

    # External unmanaged NAS archive (Form A + Form B, no `.committed`)
    nas_a = pa.table({"ts_ns": [100, 110, 120], "host": ["SYM_A"] * 3, "price": [1.0, 2.0, 3.0]})
    nas_b = pa.table({"ts_ns": [105, 115], "host": ["SYM_B"] * 2, "price": [4.0, 5.0]})
    _write_external_parquet(nas_arch / "20261201" / "SYM_A.parquet", nas_a)
    _write_external_parquet(nas_arch / "20261201" / "SYM_B-000001.parquet", nas_b)

    with rshd.open(
        ssd_hot,
        schema=_tick_schema(),
        policy=rshd.OrderPolicy.STRICT_INCREASING,
        cold_root=hdd_cold,
        read_only_tiers=[nas_arch],
    ) as store:
        hdd_tbl = pa.table(
            {"ts_ns": [200, 210], "host": ["SYM_A", "SYM_B"], "price": [10.0, 11.0]}
        )
        hot_tbl = pa.table({"ts_ns": [300, 310], "host": ["SYM_A", "SYM_A"], "price": [20.0, 21.0]})

        store.append(hdd_tbl, series_column="host", partition="20261215")
        store.seal("20261215")
        prom = store.promote(partition="20261215", delete_source=True)
        assert prom.total_rows == 2
        assert (hdd_cold / "20261215" / "000001.committed").is_file()

        store.append(hot_tbl, series_column="host", partition="20261230")

        # Streaming zero-copy Arrow C Stream across all 3 tiers
        streamed_rows = 0
        with store.batches(columns=["ts_ns", "price"]) as reader:
            for batch in reader:
                streamed_rows += batch.num_rows
        assert streamed_rows == 9

        # Filtered pushdown on external NAS Parquet (series + key range)
        filtered = store.read(
            partitions=["20261201"],
            series="SYM_A",
            start=110,
            end=120,
            columns=["ts_ns", "price"],
        )
        assert filtered.column("ts_ns").to_pylist() == [110, 120]

    # One-shot `rshd.batches` across all 3 tiers
    with rshd.batches(ssd_hot, read_only_tiers=[hdd_cold, nas_arch]) as reader:
        tbl = reader.read_all()
    assert tbl.num_rows == 9


def test_python_in_memory_hot_plus_nas_and_offline_tier_handling(tmp_path: Path) -> None:
    nas_arch = tmp_path / "nas_arch"
    missing_nas = tmp_path / "missing_nas"
    nas_arch.mkdir()

    nas_tbl = pa.table({"ts_ns": [100, 110], "host": ["SYM_A", "SYM_A"], "price": [1.5, 2.5]})
    _write_external_parquet(nas_arch / "20261201" / "SYM_A.parquet", nas_tbl)

    with rshd.in_memory(_tick_schema(), read_only_tiers=[nas_arch]) as store:
        mem_tbl = pa.table({"ts_ns": [500], "host": ["SYM_A"], "price": [9.5]})
        store.append(mem_tbl, series_column="host", partition="20261230")
        assert store.read().num_rows == 3

        # Missing tier fails fast by default
        with pytest.raises(rshd.RecordShreddingError):
            store.read(read_only_tiers=[missing_nas])

        # Opt-in skip works cleanly
        ok = store.read(read_only_tiers=[missing_nas], ignore_unavailable_tiers=True)
        assert ok.num_rows == 3
    assert not os.path.exists(missing_nas)
