"""End-to-end workflows covering hot/cold lifecycle, reopen, concurrency, Arrow lifetime, and day rollover."""

from __future__ import annotations

import gc
import threading
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import recordshredding as rshd
from pyarrow import ipc
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    ExportFormat,
    OrderPolicy,
    PathKind,
    RecordShreddingError,
    SchemaDef,
)


def _gen_ticks(start_ts: int, count: int, hosts: list[str]) -> pa.Table:
    return pa.table(
        {
            "ts_ns": pa.array([start_ts + i * 10 for i in range(count)], type=pa.int64()),
            "host": pa.array([hosts[i % len(hosts)] for i in range(count)], type=pa.string()),
            "price": pa.array([100.0 + (i % 50) * 0.25 for i in range(count)], type=pa.float64()),
        }
    )


def _sorted_rows(tbl: pa.Table) -> list[tuple[int, str, float]]:
    rows = list(
        zip(
            tbl["ts_ns"].to_pylist(),
            tbl["host"].to_pylist(),
            tbl["price"].to_pylist(),
            strict=True,
        )
    )
    rows.sort()
    return rows


def test_e2e_hot_to_cold_same_partition_hybrid_and_all_exports(tmp_path: Path) -> None:
    ds_root = tmp_path / "market_ds"
    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("price", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )

    t1 = _gen_ticks(1_000, 40, ["SYM_A", "SYM_B"])
    t2 = _gen_ticks(2_000, 40, ["SYM_A", "SYM_B"])
    t3_same_part_hot = _gen_ticks(3_000, 20, ["SYM_A", "SYM_B"])
    t4_next_part_hot = _gen_ticks(4_000, 20, ["SYM_A", "SYM_C"])

    with rshd.open(
        ds_root,
        schema=schema,
        policy=OrderPolicy.STRICT_INCREASING,
        page_rows=8,  # multi-page chains per series
        max_series=32,
        max_pages=256,
    ) as store:
        w1 = store.append(t1, series_column="host", partition="20261227")
        assert w1.rows_written == 40 and w1.series_written == 2
        assert store.flush() > 0
        assert store.checkpoint() == 40
        assert store.seal("20261227") == 40

        store.append(t2, series_column="host", partition="20261227")
        assert store.seal("20261227") == 40

        # Promote & verify source .rshd files were actually deleted
        promo = rshd.promote(ds_root, partition="20261227", delete_source=True)
        assert promo.total_rows == 80 and len(promo.segment_ids) == 2
        active_d1 = ds_root / "active" / "20261227"
        assert list(active_d1.glob("*.rshd")) == []

        # Compact the 2 committed Parquet manifests into 1
        comp = rshd.compact(ds_root, partition="20261227")
        assert comp.total_rows == 80 and comp.output_segment_id == 3

        # Append live unsealed HOT rows into BOTH the SAME promoted partition and a NEW partition
        store.append(t3_same_part_hot, series_column="host", partition="20261227")
        store.append(t4_next_part_hot, series_column="host", partition="20261228")

        assert store.partitions == ["20261227", "20261228"]
        assert sorted(store.series()) == ["SYM_A", "SYM_B", "SYM_C"]
        assert store.schema is not None and store.schema.names == ["ts_ns", "host", "price"]

        # Exact cell-for-cell parity across same-partition cold+hot AND cross-partition hot
        expected_all = _sorted_rows(pa.concat_tables([t1, t2, t3_same_part_hot, t4_next_part_hot]))
        expected_with_part = sorted(
            [(*row, "20261227") for row in _sorted_rows(pa.concat_tables([t1, t2, t3_same_part_hot]))]
            + [(*row, "20261228") for row in _sorted_rows(t4_next_part_hot)]
        )
        hybrid = store.read(partition_column="dt", series_column="sid")
        assert _sorted_rows(hybrid) == expected_all
        actual_with_part = sorted(
            zip(
                hybrid["ts_ns"].to_pylist(),
                hybrid["host"].to_pylist(),
                hybrid["price"].to_pylist(),
                hybrid["dt"].to_pylist(),
                strict=True,
            )
        )
        assert actual_with_part == expected_with_part
        # Every host maps 1-to-1 to a unique non-empty series ID
        host_sid_pairs = set(zip(hybrid["host"].to_pylist(), hybrid["sid"].to_pylist(), strict=True))
        assert len(host_sid_pairs) == 3
        assert len({sid for _, sid in host_sid_pairs}) == 3
        assert all(bool(sid) for _, sid in host_sid_pairs)

        # Exact inclusive endpoint check on SYM_A (ts_ns: 1000, 1020, 1040, 1060, 1080)
        with store.batches(
            columns=["ts_ns", "price"],
            partitions=["20261227"],
            series="SYM_A",
            start=1_020,
            end=1_080,
        ) as reader:
            sliced = reader.read_all()
        assert sliced.column_names == ["ts_ns", "price"]
        assert sliced["ts_ns"].to_pylist() == [1_020, 1_040, 1_060, 1_080]

        rep = store.inspect()
        assert rep.kind == PathKind.DATASET and rep.total_rows == 120
        assert rep.cold_segments == 1 and rep.hot_segments == 2
        assert store.verify().ok is True

        # Export all 4 formats & verify row-level content parity
        pq_dir = tmp_path / "export_parquet"
        assert rshd.export(ds_root, pq_dir, format=ExportFormat.PARQUET).total_rows == 120
        assert _sorted_rows(pq.read_table(pq_dir)) == expected_all

        vx_file = tmp_path / "export.vortex"
        assert store.export(vx_file, format=ExportFormat.VORTEX).total_rows == 120
        assert vx_file.is_file() and vx_file.stat().st_size > 0

        feather_stream = tmp_path / "export.feathers"
        assert rshd.export(ds_root, feather_stream, format=ExportFormat.FEATHER_STREAM).total_rows == 120
        with ipc.open_stream(feather_stream) as sr:
            assert _sorted_rows(sr.read_all()) == expected_all

        feather_file = tmp_path / "export.feather"
        assert store.export(feather_file, format=ExportFormat.FEATHER).total_rows == 120
        with ipc.open_file(feather_file) as fr:
            assert _sorted_rows(fr.read_all()) == expected_all

        # Filtered export (columns + series + inclusive start/end range)
        filtered_feather = tmp_path / "export_filtered.feather"
        f_sum = store.export(
            filtered_feather,
            format=ExportFormat.FEATHER,
            columns=["ts_ns", "price"],
            partitions=["20261227"],
            series="SYM_A",
            start=1_020,
            end=1_080,
        )
        assert f_sum.total_rows == 4
        with ipc.open_file(filtered_feather) as fr:
            f_tbl = fr.read_all()
            assert f_tbl.column_names == ["ts_ns", "price"]
            assert f_tbl["ts_ns"].to_pylist() == [1_020, 1_040, 1_060, 1_080]


def test_e2e_close_reopen_durability_and_watermark_preservation(tmp_path: Path) -> None:
    seg = tmp_path / "reopen.rshd"
    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("price", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )

    with rshd.open(seg, schema=schema, policy=OrderPolicy.STRICT_INCREASING) as s1:
        s1.append(_gen_ticks(1_000, 10, ["H1"]), series="H1")
        assert s1.checkpoint() == 10

    # Reopen single segment with strict ordering and verify watermark persists across reopen
    with rshd.open(seg, schema=schema, policy=OrderPolicy.STRICT_INCREASING) as s2:
        assert s2.read().num_rows == 10
        with pytest.raises(RecordShreddingError, match="Order key regression"):
            s2.append(_gen_ticks(1_050, 1, ["H1"]), series="H1")
        s2.append(_gen_ticks(2_000, 5, ["H1"]), series="H1")
        assert s2.seal() == 15

    # Reopen dataset root without passing schema= (schema auto-discovery)
    ds = tmp_path / "reopen_ds"
    with rshd.open(ds, schema=schema) as w:
        w.append(_gen_ticks(100, 8, ["A"]), series="A", partition="p1")
        w.checkpoint()
        w.seal("p1")

    with rshd.open(ds) as r:
        assert r.schema is not None and r.schema.names == ["ts_ns", "host", "price"]
        assert r.read().num_rows == 8
        assert r.verify().ok is True


def _run_concurrent_writer_reader(label: str, store: rshd.Store) -> None:
    errors: list[Exception] = []
    done = threading.Event()
    barrier = threading.Barrier(3)
    reads_during_write = [0, 0]

    # Precompute exact expected full sequence (25 batches x 10 rows = 250 rows)
    expected_full: list[tuple[int, str, float]] = []
    for step in range(25):
        tbl = _gen_ticks(10_000 + step * 100, 10, ["W1"])
        expected_full.extend(_sorted_rows(tbl))

    def _writer() -> None:
        try:
            barrier.wait(timeout=5.0)
            for step in range(1, 25):
                base = 10_000 + step * 100
                store.append(_gen_ticks(base, 10, ["W1"]), series="W1", partition="live")
                time.sleep(0.001)
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)
        finally:
            done.set()

    def _reader(idx: int) -> None:
        try:
            barrier.wait(timeout=5.0)
            last = 0
            while not done.is_set():
                tbl = store.read(partitions=["live"], series="W1")
                n = tbl.num_rows
                assert n >= last, f"{label}[r{idx}]: non-monotonic row count {n} < {last}"
                assert _sorted_rows(tbl) == expected_full[:n], (
                    f"{label}[r{idx}]: snapshot of {n} rows is not an exact prefix of written data"
                )
                last = n
                reads_during_write[idx] += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    with store:
        # Seed batch 0 so partition "live" exists before concurrent reads begin
        store.append(_gen_ticks(10_000, 10, ["W1"]), series="W1", partition="live")
        wt = threading.Thread(target=_writer)
        r0 = threading.Thread(target=_reader, args=(0,))
        r1 = threading.Thread(target=_reader, args=(1,))
        wt.start()
        r0.start()
        r1.start()
        wt.join(timeout=10.0)
        r0.join(timeout=10.0)
        r1.join(timeout=10.0)
        assert not wt.is_alive(), f"{label}: writer thread timed out"
        assert not r0.is_alive(), f"{label}: reader-0 thread timed out"
        assert not r1.is_alive(), f"{label}: reader-1 thread timed out"
        assert not errors, f"{label} concurrency errors: {errors}"
        assert reads_during_write[0] > 0 and reads_during_write[1] > 0, (
            f"{label}: expected both readers to execute during active writes, got {reads_during_write}"
        )
        final = store.read(partitions=["live"], series="W1")
        assert _sorted_rows(final) == expected_full


def test_e2e_concurrent_writer_and_readers_disk_and_in_memory(tmp_path: Path) -> None:
    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("price", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )
    _run_concurrent_writer_reader(
        "in_memory", rshd.in_memory(schema, page_rows=16, max_pages=256)
    )
    _run_concurrent_writer_reader(
        "disk", rshd.open(tmp_path / "conc_ds", schema=schema, page_rows=16, max_pages=256)
    )

    # Independent top-level live reader observes Stage 1 unsealed appends while writer holds Store open
    live_ds = tmp_path / "live_cross_handle"
    with rshd.open(live_ds, schema=schema) as writer:
        writer.append(_gen_ticks(1_000, 10, ["L1"]), series="L1", partition="p1")
        assert rshd.read(live_ds, partitions=["p1"], series="L1").num_rows == 10
        writer.append(_gen_ticks(2_000, 15, ["L1"]), series="L1", partition="p1")
        with rshd.batches(live_ds, partitions=["p1"], series="L1") as br:
            assert br.read_all().num_rows == 25


def test_e2e_cold_watermark_dedup_idempotency_and_all_partitions_default(tmp_path: Path) -> None:
    """Covers cold-tier watermark across reopen, delete_source=False dedup, no-op promote/compact, and partition=None."""
    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("price", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )

    # 1. Cold-tier watermark preserved across promote(delete_source=True) -> compact -> close -> reopen
    cold_ds = tmp_path / "cold_wm_ds"
    with rshd.open(cold_ds, schema=schema, policy=OrderPolicy.STRICT_INCREASING) as s1:
        s1.append(_gen_ticks(100, 3, ["S1"]), series="S1", partition="20261228")  # ts: 100, 110, 120
        s1.seal("20261228")
        # delete_source=False: verify zero duplicate rows when .rshd and .parquet coexist
        p_keep = s1.promote(partition="20261228", delete_source=False)
        assert p_keep.total_rows == 3
        assert s1.read(partitions=["20261228"]).num_rows == 3

        # Re-promote with delete_source=True cleans up .rshd; idempotent re-calls return 0 rows
        s1.promote(partition="20261228", delete_source=True)
        assert s1.promote(partition="20261228").total_rows == 0
        s1.compact(partition="20261228")
        assert s1.compact(partition="20261228").total_rows == 0

    with rshd.open(cold_ds, schema=schema, policy=OrderPolicy.STRICT_INCREASING) as s2:
        # Equal key (120) and regressed key (110) must be rejected against cold-tier watermark
        with pytest.raises(RecordShreddingError, match="Order key"):
            s2.append(_gen_ticks(120, 1, ["S1"]), series="S1", partition="20261228")
        with pytest.raises(RecordShreddingError, match="Order key"):
            s2.append(_gen_ticks(110, 1, ["S1"]), series="S1", partition="20261228")
        assert s2.read(partitions=["20261228"])["ts_ns"].to_pylist() == [100, 110, 120]
        # Strictly higher key (200) succeeds
        s2.append(_gen_ticks(200, 1, ["S1"]), series="S1", partition="20261228")
        assert s2.read(partitions=["20261228"])["ts_ns"].to_pylist() == [100, 110, 120, 200]

    # 2. Multi-partition default partition=None seals, promotes, and compacts ALL partitions
    all_ds = tmp_path / "all_parts_ds"
    with rshd.open(all_ds, schema=schema) as store:
        store.append(_gen_ticks(10, 5, ["A"]), series="A", partition="p1")
        store.append(_gen_ticks(10, 7, ["B"]), series="B", partition="p2")
        assert store.seal() == 12
        store.append(_gen_ticks(200, 3, ["A"]), series="A", partition="p1")
        store.append(_gen_ticks(200, 4, ["B"]), series="B", partition="p2")
        assert store.seal() == 7
        assert rshd.promote(all_ds, delete_source=True).total_rows == 19
        assert rshd.compact(all_ds).total_rows == 19
        assert store.read().num_rows == 19
        assert store.inspect().hot_segments == 0
        assert store.inspect().cold_segments == 2


def test_e2e_arrow_stream_lifetime_partial_read_and_reclamation(tmp_path: Path) -> None:
    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("price", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )

    # 1. In-memory: retained RecordBatchReader + raw Table survive store.close() & gc.collect()
    with rshd.in_memory(schema, page_rows=8) as mem:
        mem.append(
            [{"ts_ns": 100 + i, "host": f"H{i % 3}", "price": float(i)} for i in range(60)],
            series_column="host",
            partition="live",
        )
        retained_reader = mem.batches(utf8=False)
        tbl_raw = mem.read(utf8=False)

        # Partial consumption + early close of multi-batch reader
        with mem.batches() as partial:
            first_batch = partial.read_next_batch()
            assert first_batch.num_rows > 0
        # `partial` closed cleanly without draining remaining batches

    gc.collect()
    drained = retained_reader.read_all()
    retained_reader.close()
    assert drained.num_rows == 60
    assert tbl_raw.num_rows == 60
    assert sum(tbl_raw["price"].to_pylist()) == sum(float(i) for i in range(60))

    # 2. Disk: retained zero-copy Table survives store.close() AND promote(delete_source=True)
    ds = tmp_path / "reclaim_ds"
    with rshd.open(ds, schema=schema, page_rows=8) as store:
        store.append(_gen_ticks(1_000, 30, ["S1"]), series="S1", partition="p1")
        store.seal("p1")
        retained_disk_tbl = store.read(utf8=False)

    rshd.promote(ds, partition="p1", delete_source=True)
    gc.collect()
    assert retained_disk_tbl.num_rows == 30
    assert retained_disk_tbl["ts_ns"].to_pylist()[0] == 1_000


def test_e2e_day_rollover_multi_format_cold_export_without_disrupting_hot_day(
    tmp_path: Path,
) -> None:
    """Day rollover: seal/promote/compact yesterday & export to Parquet/Vortex/IPC while today stays hot."""
    ds_root = tmp_path / "daily_store"
    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("price", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )

    with rshd.open(ds_root, schema=schema, policy=OrderPolicy.STRICT_INCREASING) as store:
        d1_a = _gen_ticks(1_000, 30, ["S1", "S2"])
        d1_b = _gen_ticks(2_000, 30, ["S1", "S2"])
        store.append(d1_a, series_column="host", partition="20261227")
        store.seal("20261227")
        store.append(d1_b, series_column="host", partition="20261227")

        # Day rollover -> Day 2 (20261228): live hot writes begin immediately
        d2_a = _gen_ticks(3_000, 25, ["S1", "S3"])
        store.append(d2_a, series_column="host", partition="20261228")

        # Archive Day 1 only (Day 2 stays unsealed & live hot)
        assert store.seal("20261227") == 30
        assert store.promote(partition="20261227", delete_source=True).total_rows == 60
        assert store.compact(partition="20261227").total_rows == 60
        assert list((ds_root / "active" / "20261227").glob("*.rshd")) == []
        assert len(list((ds_root / "active" / "20261228").glob("*.rshd"))) == 1

        # Export Day 1 only to different cold formats
        expected_d1 = _sorted_rows(pa.concat_tables([d1_a, d1_b]))
        d1_parquet = tmp_path / "cold_20261227_parquet"
        d1_vortex = tmp_path / "cold_20261227.vortex"
        d1_feather = tmp_path / "cold_20261227.feather"
        assert store.export(d1_parquet, format=ExportFormat.PARQUET, partitions=["20261227"]).total_rows == 60
        assert store.export(d1_vortex, format=ExportFormat.VORTEX, partitions=["20261227"]).total_rows == 60
        assert store.export(d1_feather, format=ExportFormat.FEATHER, partitions=["20261227"]).total_rows == 60

        assert _sorted_rows(pq.read_table(d1_parquet)) == expected_d1
        assert d1_vortex.is_file() and d1_vortex.stat().st_size > 0
        with ipc.open_file(d1_feather) as fr:
            assert _sorted_rows(fr.read_all()) == expected_d1

        # Day 2 continues accepting live hot appends without interruption
        d2_b = _gen_ticks(4_000, 15, ["S1", "S3"])
        store.append(d2_b, series_column="host", partition="20261228")

        cross_day = store.read(partitions=["20261227", "20261228"], partition_column="trade_date")
        expected_cross_day = sorted(
            [(*row, "20261227") for row in _sorted_rows(pa.concat_tables([d1_a, d1_b]))]
            + [(*row, "20261228") for row in _sorted_rows(pa.concat_tables([d2_a, d2_b]))]
        )
        actual_cross_day = sorted(
            zip(
                cross_day["ts_ns"].to_pylist(),
                cross_day["host"].to_pylist(),
                cross_day["price"].to_pylist(),
                cross_day["trade_date"].to_pylist(),
                strict=True,
            )
        )
        assert actual_cross_day == expected_cross_day
