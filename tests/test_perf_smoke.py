"""CI-sandbox-safe performance smoke tests with fine-grained, user-facing metrics.

Run with `-s` to print the formatted performance table:
    pixi run pytest packages/recordshredding-docs/tests/test_perf_smoke.py -v -s
Scale row count locally via:
    RSHD_PERF_ROWS=1000000 pixi run pytest packages/recordshredding-docs/tests/test_perf_smoke.py -v -s
"""

from __future__ import annotations

import os
import time
import tracemalloc
from pathlib import Path

import duckdb
import numpy as np
import polars as pl
import pyarrow as pa
import recordshredding as rshd
import ringstate as rs
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    ExportFormat,
    SchemaDef,
)

# Default 50k rows keeps peak RAM small and total runtime < 1.5s on GitHub Actions runners.
PERF_ROWS = max(1_000, int(os.environ.get("RSHD_PERF_ROWS", "50000")))
PERF_SERIES = 50
PAGE_ROWS = 512


def _expected_series_count(n_rows: int, n_series: int, series_idx: int) -> int:
    if series_idx >= n_rows:
        return 0
    return (n_rows - 1 - series_idx) // n_series + 1


def _build_synthetic_table(n_rows: int, n_series: int) -> pa.Table:
    return pa.table(
        {
            "ts_ns": pa.array([1_000_000 + (i // n_series) for i in range(n_rows)], type=pa.int64()),
            "host": pa.array([f"H{i % n_series:03d}" for i in range(n_rows)], type=pa.string()),
            "value": pa.array(
                [(i % 1000) * 0.5 + 1.0 + (i % 7) * 0.13 for i in range(n_rows)],
                type=pa.float64(),
            ),
        }
    )


def _assert_feature_parity(
    ref_tbl: pa.Table, cand_tbl: pa.Table, cols: list[str], *, atol: float = 1e-10
) -> None:
    for col in cols:
        a = ref_tbl[col].to_numpy(zero_copy_only=False)
        b = cand_tbl[col].to_numpy(zero_copy_only=False)
        finite_a = np.isfinite(a)
        finite_b = np.isfinite(b)
        assert np.array_equal(finite_a, finite_b), f"finite mask mismatch on {col}"
        assert finite_a.any(), f"no finite values to compare for {col}"
        assert np.allclose(a[finite_a], b[finite_a], rtol=1e-10, atol=atol), f"parity mismatch on {col}"


def _polars_eval_features(df: pl.DataFrame, *, filter_ts: int | None = None) -> pa.Table:
    out = (
        df.sort(["ts_ns", "host"])
        .with_columns(
            pl.col("value").rolling_mean(5, min_samples=1).over("host").alias("ma5"),
            pl.col("value").rolling_mean(20, min_samples=1).over("host").alias("ma20"),
            pl.col("value").rolling_std(20, min_samples=2, ddof=1).over("host").alias("sd20"),
        )
        .with_columns(
            ((pl.col("value") - pl.col("ma20")) / (pl.col("sd20") + 1e-9)).alias("z20"),
            ((pl.col("ma5") - pl.col("ma5").mean().over("ts_ns")) / pl.col("ma5").std(ddof=1).over("ts_ns")).alias(
                "cs_z"
            ),
        )
        .select(["ts_ns", "host", "ma5", "ma20", "sd20", "z20", "cs_z"])
    )
    if filter_ts is not None:
        out = out.filter(pl.col("ts_ns") == filter_ts).sort("host")
    return out.to_arrow()


def _fmt_rate(rows: int, secs: float) -> str:
    if secs <= 0:
        return "N/A"
    rate = rows / secs
    if rate >= 1_000_000:
        return f"{rate / 1_000_000:6.2f} M rows/s"
    if rate >= 1_000:
        return f"{rate / 1_000:6.1f} K rows/s"
    return f"{rate:6.0f} rows/s"


def _fmt_size(num_bytes: int) -> str:
    mib = num_bytes / (1024 * 1024)
    if mib >= 1.0:
        return f"{mib:5.2f} MiB"
    return f"{num_bytes / 1024:5.1f} KiB"


def _dir_size(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def test_perf_smoke_disk_and_in_memory_ingest_and_zero_copy_query(tmp_path: Path) -> None:
    tbl = _build_synthetic_table(PERF_ROWS, PERF_SERIES)
    raw_bytes = tbl.nbytes
    expected_h0 = _expected_series_count(PERF_ROWS, PERF_SERIES, 0)
    max_pages = max(4096, ((PERF_ROWS // PAGE_ROWS) + PERF_SERIES * 2) * 2)

    schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("value", ColumnTypeFloat64(), False),
        ],
        key_column="ts_ns",
    )
    # Identical 5-feature rolling + cross-sectional formula for head-to-head DuckDB vs RingState
    rs_feat_cols = ["ma5", "ma20", "sd20", "z20", "cs_z"]
    rs_plan = rs.compile(
        """
        schema {
            ts_ns: Int64
            host: String
            value: Float64
        }
        key entity = "host"
        key time = "ts_ns"

        export ma5 = rolling_mean($value, 5).over("host")
        export ma20 = rolling_mean($value, 20).over("host")
        export sd20 = rolling_std($value, 20).over("host")
        export z20 = ($value - ma20) / (sd20 + 1e-9)
        export cs_z = zscore(ma5).over("ts_ns")
        """
    )
    duck_batch_sql_tpl = """
        WITH w AS (
            SELECT
                ts_ns,
                host,
                value,
                AVG(value) OVER (PARTITION BY host ORDER BY ts_ns ROWS BETWEEN 4 PRECEDING AND CURRENT ROW) AS ma5,
                AVG(value) OVER (PARTITION BY host ORDER BY ts_ns ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS ma20,
                STDDEV_SAMP(value) OVER (PARTITION BY host ORDER BY ts_ns ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS sd20
            FROM {src}
        )
        SELECT
            ts_ns,
            host,
            ma5,
            ma20,
            sd20,
            (value - ma20) / (sd20 + 1e-9) AS z20,
            (ma5 - AVG(ma5) OVER (PARTITION BY ts_ns)) / NULLIF(STDDEV_SAMP(ma5) OVER (PARTITION BY ts_ns), 0) AS cs_z
        FROM w
        ORDER BY ts_ns, host
    """
    duck_step_sql_tpl = """
        WITH w AS (
            SELECT
                ts_ns,
                host,
                value,
                AVG(value) OVER (PARTITION BY host ORDER BY ts_ns ROWS BETWEEN 4 PRECEDING AND CURRENT ROW) AS ma5,
                AVG(value) OVER (PARTITION BY host ORDER BY ts_ns ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS ma20,
                STDDEV_SAMP(value) OVER (PARTITION BY host ORDER BY ts_ns ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS sd20
            FROM win_tbl
        )
        SELECT
            ts_ns,
            host,
            ma5,
            ma20,
            sd20,
            (value - ma20) / (sd20 + 1e-9) AS z20,
            (ma5 - AVG(ma5) OVER (PARTITION BY ts_ns)) / NULLIF(STDDEV_SAMP(ma5) OVER (PARTITION BY ts_ns), 0) AS cs_z
        FROM w
        WHERE ts_ns = {cur_ts}
        ORDER BY host
    """

    rows_report: list[tuple[str, int, float, str]] = []
    n_ticks = max(1, PERF_ROWS // PERF_SERIES)
    range_start = 1_000_000 + (n_ticks // 4)
    range_end = range_start + max(1, n_ticks // 10)
    expected_win_ts = [
        1_000_000 + (i // PERF_SERIES)
        for i in range(0, PERF_ROWS, PERF_SERIES)
        if range_start <= 1_000_000 + (i // PERF_SERIES) <= range_end
    ]

    # All timed benchmarks run with tracemalloc OFF so latencies are undistorted.
    # Pre-warm DuckDB connection so in-memory vs on-disk SQL timings are symmetric.
    with duckdb.connect() as con:
        con.sql("SELECT 1").fetchall()

        # 1. Pure in-memory tier (isolated lifecycle so RAM is released before on-disk tier)
        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=128, max_pages=max_pages) as mem:
            t0 = time.perf_counter()
            mem.append(tbl, series_column="host")
            t_mem_write = time.perf_counter() - t0
            rows_report.append(("In-Memory | Batch Append", PERF_ROWS, t_mem_write, "RAM"))

            t0 = time.perf_counter()
            full_raw = mem.read(utf8=False)
            t_mem_read_raw = time.perf_counter() - t0
            assert full_raw.num_rows == PERF_ROWS
            rows_report.append(("In-Memory | Full Read (zero-copy)", full_raw.num_rows, t_mem_read_raw, "Arrow Table"))

            t0 = time.perf_counter()
            full_utf8 = mem.read(utf8=True)
            t_mem_read_utf8 = time.perf_counter() - t0
            assert full_utf8.num_rows == PERF_ROWS
            rows_report.append(("In-Memory | Full Read (UTF-8 text)", full_utf8.num_rows, t_mem_read_utf8, "Arrow Table"))

            t0 = time.perf_counter()
            s0 = mem.read(series="H000", columns=["ts_ns", "value"])
            t_mem_series = time.perf_counter() - t0
            assert s0.num_rows == expected_h0
            rows_report.append(("In-Memory | Single Series + 2 Cols", s0.num_rows, t_mem_series, "H000"))

            t0 = time.perf_counter()
            s0_win = mem.read(series="H000", start=range_start, end=range_end, columns=["ts_ns", "value"])
            t_mem_range = time.perf_counter() - t0
            assert s0_win["ts_ns"].to_pylist() == expected_win_ts
            rows_report.append(("In-Memory | Series + Time Window", s0_win.num_rows, t_mem_range, "10% window"))

            t0 = time.perf_counter()
            pl_df = pl.DataFrame(mem)
            t_polars = time.perf_counter() - t0
            assert pl_df.height == PERF_ROWS
            rows_report.append(("In-Memory | Polars DataFrame Load", pl_df.height, t_polars, "Arrow stream"))

            t0 = time.perf_counter()
            duck_mem_out = con.sql(duck_batch_sql_tpl.format(src="mem")).to_arrow_table()
            t_duck_mem = time.perf_counter() - t0
            assert duck_mem_out.num_rows == PERF_ROWS
            rows_report.append(("In-Memory | DuckDB Window (5 feats)", PERF_ROWS, t_duck_mem, "ma5/20+sd20+z20+cs_z"))

            t0 = time.perf_counter()
            pl_mem_out = _polars_eval_features(pl.DataFrame(mem))
            t_pl_mem = time.perf_counter() - t0
            assert pl_mem_out.num_rows == PERF_ROWS
            _assert_feature_parity(duck_mem_out, pl_mem_out, rs_feat_cols)
            rows_report.append(("In-Memory | Polars Window (5 feats)", PERF_ROWS, t_pl_mem, "ma5/20+sd20+z20+cs_z"))

            t0 = time.perf_counter()
            mem_panel = mem.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])
            rs_mem_out = rs.BatchEngine.build(rs_plan).eval(mem_panel)
            t_rs_mem = time.perf_counter() - t0
            assert rs_mem_out.num_rows == PERF_ROWS
            _assert_feature_parity(duck_mem_out, rs_mem_out, rs_feat_cols)
            rows_report.append(
                (
                    "In-Memory | RingState Batch (5 feats)",
                    PERF_ROWS,
                    t_rs_mem,
                    f"{t_duck_mem / t_rs_mem:.1f}x DuckDB / {t_pl_mem / t_rs_mem:.1f}x Polars",
                )
            )

            rs_mem_step_eng = rs.StreamEngine.build(rs_plan)
            t0 = time.perf_counter()
            step_panel = mem.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])
            rs_mem_step_out = pa.concat_tables(
                [rs_mem_step_eng.step(step_panel.slice(offset, PERF_SERIES)) for offset in range(0, PERF_ROWS, PERF_SERIES)]
            )
            t_rs_mem_step = time.perf_counter() - t0
            assert rs_mem_step_out.num_rows == PERF_ROWS
            _assert_feature_parity(duck_mem_out, rs_mem_step_out, rs_feat_cols)
            rows_report.append(
                (
                    "In-Memory | RingState step (5 feats)",
                    PERF_ROWS,
                    t_rs_mem_step,
                    f"{t_duck_mem / t_rs_mem_step:.1f}x DuckDB / {t_pl_mem / t_rs_mem_step:.1f}x Polars",
                )
            )

        # Release in-memory Arrow/Polars buffers before benchmarking streaming & on-disk tiers
        del full_raw, full_utf8, s0, s0_win, pl_df, duck_mem_out, pl_mem_out, mem_panel, rs_mem_out, step_panel, rs_mem_step_out

        # Head-to-head incremental streaming: 200 ticks x 50 series = 10,000 rows (same append + 5 features per tick)
        stream_ticks_count = 200
        stream_ticks = [
            pa.table(
                {
                    "ts_ns": pa.array([2_000_000 + step] * PERF_SERIES, type=pa.int64()),
                    "host": pa.array([f"H{h:03d}" for h in range(PERF_SERIES)], type=pa.string()),
                    "value": pa.array(
                        [((step * PERF_SERIES + h) % 1000) * 0.5 + 1.0 + (h % 7) * 0.13 for h in range(PERF_SERIES)],
                        type=pa.float64(),
                    ),
                }
            )
            for step in range(stream_ticks_count)
        ]
        stream_rows = stream_ticks_count * PERF_SERIES

        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=128, max_pages=1024) as live_duck:
            t0 = time.perf_counter()
            last_duck_step = pa.table({})
            for step, tick in enumerate(stream_ticks):
                cur_ts = 2_000_000 + step
                live_duck.append(tick, series_column="host")
                win_tbl = live_duck.read(start=cur_ts - 19, end=cur_ts)
                assert win_tbl.num_rows > 0
                last_duck_step = con.sql(duck_step_sql_tpl.format(cur_ts=cur_ts)).to_arrow_table()
            t_duck_stream = time.perf_counter() - t0
        rows_report.append(("Stream    | DuckDB Window (200 ticks)", stream_rows, t_duck_stream, "5 feats/tick"))

        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=128, max_pages=1024) as live_pl:
            t0 = time.perf_counter()
            last_pl_step = pa.table({})
            for step, tick in enumerate(stream_ticks):
                cur_ts = 2_000_000 + step
                live_pl.append(tick, series_column="host")
                win_df = pl.from_arrow(live_pl.read(start=cur_ts - 19, end=cur_ts))
                assert isinstance(win_df, pl.DataFrame)
                last_pl_step = _polars_eval_features(win_df, filter_ts=cur_ts)
            t_pl_stream = time.perf_counter() - t0
        _assert_feature_parity(last_duck_step, last_pl_step, rs_feat_cols)
        rows_report.append(("Stream    | Polars Window (200 ticks)", stream_rows, t_pl_stream, "5 feats/tick"))

        rs_batch_stream_eng = rs.BatchEngine.build(rs_plan)
        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=128, max_pages=1024) as live_rs_batch:
            t0 = time.perf_counter()
            last_rs_batch_step = pa.table({})
            for step, tick in enumerate(stream_ticks):
                cur_ts = 2_000_000 + step
                live_rs_batch.append(tick, series_column="host")
                win_panel = live_rs_batch.read(start=cur_ts - 19, end=cur_ts).sort_by(
                    [("ts_ns", "ascending"), ("host", "ascending")]
                )
                batch_step_out = rs_batch_stream_eng.eval(win_panel)
                last_rs_batch_step = batch_step_out.slice(batch_step_out.num_rows - PERF_SERIES, PERF_SERIES)
            t_rs_batch_stream = time.perf_counter() - t0
        _assert_feature_parity(last_duck_step, last_rs_batch_step, rs_feat_cols)
        rows_report.append(
            (
                "Stream    | RingState Batch (200 ticks)",
                stream_rows,
                t_rs_batch_stream,
                f"{t_duck_stream / t_rs_batch_stream:.1f}x DuckDB / {t_pl_stream / t_rs_batch_stream:.1f}x Polars",
            )
        )

        rs_stream_eng = rs.StreamEngine.build(rs_plan)
        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=128, max_pages=1024) as live_rs:
            t0 = time.perf_counter()
            last_rs_step = pa.table({})
            for tick in stream_ticks:
                live_rs.append(tick, series_column="host")
                last_rs_step = rs_stream_eng.step(tick)
            t_rs_stream = time.perf_counter() - t0
        _assert_feature_parity(last_duck_step, last_rs_step, rs_feat_cols)
        del stream_ticks, last_duck_step, last_pl_step, last_rs_batch_step, last_rs_step
        rows_report.append(
            (
                "Stream    | RingState step (200 ticks)",
                stream_rows,
                t_rs_stream,
                f"{t_duck_stream / t_rs_stream:.1f}x DuckDB / {t_pl_stream / t_rs_stream:.1f}x Polars",
            )
        )

        # High-frequency small-batch streaming append (200 x 100 rows = 20,000 rows)
        small_batches = [
            pa.table(
                {
                    "ts_ns": pa.array(range(step * 100, (step + 1) * 100), type=pa.int64()),
                    "host": pa.array(["STREAM_0"] * 100, type=pa.string()),
                    "value": pa.array([float(step)] * 100, type=pa.float64()),
                }
            )
            for step in range(200)
        ]
        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=16, max_pages=256) as stream_mem:
            t0 = time.perf_counter()
            for sb in small_batches:
                stream_mem.append(sb, series="STREAM_0")
            t_small_stream = time.perf_counter() - t0
            assert stream_mem.read().num_rows == 20_000
        del small_batches
        rows_report.append(("In-Memory | Streaming 200x100 Rows", 20_000, t_small_stream, "per-call overhead"))

        # 2. On-disk hot tier: append, checkpoint, seal, and hot queries
        ds_dir = tmp_path / "perf_ds"
        with rshd.open(ds_dir, schema=schema, page_rows=PAGE_ROWS, max_series=128, max_pages=max_pages) as store:
            t0 = time.perf_counter()
            w = store.append(tbl, series_column="host", partition="20261228")
            t_disk_append = time.perf_counter() - t0
            assert w.rows_written == PERF_ROWS
            rows_report.append(("On-Disk   | Hot Batch Append", PERF_ROWS, t_disk_append, "no fsync"))

            t0 = time.perf_counter()
            assert store.checkpoint() == PERF_ROWS
            t_disk_checkpoint = time.perf_counter() - t0
            rows_report.append(("On-Disk   | Durable Checkpoint", PERF_ROWS, t_disk_checkpoint, "fsync barrier"))

            t0 = time.perf_counter()
            assert store.seal("20261228") == PERF_ROWS
            t_disk_seal = time.perf_counter() - t0
            hot_size = _dir_size(ds_dir)
            rows_report.append(("On-Disk   | Seal + Truncate", PERF_ROWS, t_disk_seal, _fmt_size(hot_size)))

            t0 = time.perf_counter()
            disk_full = store.read(utf8=False)
            t_disk_read = time.perf_counter() - t0
            assert disk_full.num_rows == PERF_ROWS
            rows_report.append(("On-Disk   | Full Read (zero-copy)", disk_full.num_rows, t_disk_read, "Arrow Table"))

            t0 = time.perf_counter()
            disk_series = store.read(series="H000", columns=["ts_ns", "value"])
            t_disk_series = time.perf_counter() - t0
            assert disk_series.num_rows == expected_h0
            rows_report.append(("On-Disk   | Single Series + 2 Cols", disk_series.num_rows, t_disk_series, "H000"))

            t0 = time.perf_counter()
            disk_win = store.read(series="H000", start=range_start, end=range_end, columns=["ts_ns", "value"])
            t_disk_range = time.perf_counter() - t0
            assert disk_win["ts_ns"].to_pylist() == expected_win_ts
            rows_report.append(("On-Disk   | Series + Time Window", disk_win.num_rows, t_disk_range, "10% window"))

            t0 = time.perf_counter()
            duck_disk_out = con.sql(duck_batch_sql_tpl.format(src="store")).to_arrow_table()
            t_duck_disk = time.perf_counter() - t0
            assert duck_disk_out.num_rows == PERF_ROWS
            rows_report.append(("On-Disk   | DuckDB Window (5 feats)", PERF_ROWS, t_duck_disk, "ma5/20+sd20+z20+cs_z"))

            t0 = time.perf_counter()
            pl_disk_out = _polars_eval_features(pl.DataFrame(store))
            t_pl_disk = time.perf_counter() - t0
            assert pl_disk_out.num_rows == PERF_ROWS
            _assert_feature_parity(duck_disk_out, pl_disk_out, rs_feat_cols)
            rows_report.append(("On-Disk   | Polars Window (5 feats)", PERF_ROWS, t_pl_disk, "ma5/20+sd20+z20+cs_z"))

            t0 = time.perf_counter()
            disk_panel = store.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])
            rs_disk_out = rs.BatchEngine.build(rs_plan).eval(disk_panel)
            t_rs_disk = time.perf_counter() - t0
            assert rs_disk_out.num_rows == PERF_ROWS
            _assert_feature_parity(duck_disk_out, rs_disk_out, rs_feat_cols)
            rows_report.append(
                (
                    "On-Disk   | RingState Batch (5 feats)",
                    PERF_ROWS,
                    t_rs_disk,
                    f"{t_duck_disk / t_rs_disk:.1f}x DuckDB / {t_pl_disk / t_rs_disk:.1f}x Polars",
                )
            )

            # 3. Cold tier: promote with delete_source=True and benchmark cold Parquet reads
            t0 = time.perf_counter()
            promo = store.promote(partition="20261228", delete_source=True)
            t_promote = time.perf_counter() - t0
            assert promo.total_rows == PERF_ROWS
            rows_report.append(("Archive   | Promote to Parquet", PERF_ROWS, t_promote, f"{promo.parquet_files} files"))

            t0 = time.perf_counter()
            cold_full = store.read()
            t_cold_read = time.perf_counter() - t0
            assert cold_full.num_rows == PERF_ROWS
            rows_report.append(("Cold Tier | Full Read (Parquet)", cold_full.num_rows, t_cold_read, "promoted"))

            t0 = time.perf_counter()
            cold_win = store.read(series="H000", start=range_start, end=range_end, columns=["ts_ns", "value"])
            t_cold_range = time.perf_counter() - t0
            assert cold_win["ts_ns"].to_pylist() == expected_win_ts
            rows_report.append(("Cold Tier | Series + Time Window", cold_win.num_rows, t_cold_range, "10% window"))

            # 4. Hybrid cold+hot read in the same partition
            hot_extra_rows = 5_000
            hot_extra = pa.table(
                {
                    "ts_ns": pa.array(
                        [1_000_000 + n_ticks + (i // PERF_SERIES) + 1 for i in range(hot_extra_rows)],
                        type=pa.int64(),
                    ),
                    "host": pa.array([f"H{i % PERF_SERIES:03d}" for i in range(hot_extra_rows)], type=pa.string()),
                    "value": pa.array([float(i % 100) for i in range(hot_extra_rows)], type=pa.float64()),
                }
            )
            store.append(hot_extra, series_column="host", partition="20261228")
            t0 = time.perf_counter()
            hybrid_full = store.read()
            t_hybrid_read = time.perf_counter() - t0
            assert hybrid_full.num_rows == PERF_ROWS + hot_extra_rows
            rows_report.append(("Hybrid    | Cold+Hot Full Read", hybrid_full.num_rows, t_hybrid_read, "same partition"))

            # 5. Export formats
            export_raw_bytes = raw_bytes + hot_extra.nbytes
            pq_dir = tmp_path / "export_parquet"
            t0 = time.perf_counter()
            e_pq = store.export(pq_dir, format=ExportFormat.PARQUET)
            t_exp_pq = time.perf_counter() - t0
            assert e_pq.total_rows == PERF_ROWS + hot_extra_rows
            pq_size = _dir_size(pq_dir)
            assert pq_size > 0
            rows_report.append(("Export    | Parquet (Zstd)", e_pq.total_rows, t_exp_pq, f"{_fmt_size(pq_size)} ({export_raw_bytes / pq_size:.1f}x vs raw)"))

            vx_file = tmp_path / "export.vortex"
            t0 = time.perf_counter()
            e_vx = store.export(vx_file, format=ExportFormat.VORTEX)
            t_exp_vx = time.perf_counter() - t0
            assert e_vx.total_rows == PERF_ROWS + hot_extra_rows
            vx_size = _dir_size(vx_file)
            assert vx_size > 0
            rows_report.append(("Export    | Vortex (Zstd)", e_vx.total_rows, t_exp_vx, f"{_fmt_size(vx_size)} ({export_raw_bytes / vx_size:.1f}x vs raw)"))

            feather_file = tmp_path / "export.feather"
            t0 = time.perf_counter()
            e_feather = store.export(feather_file, format=ExportFormat.FEATHER)
            t_exp_feather = time.perf_counter() - t0
            assert e_feather.total_rows == PERF_ROWS + hot_extra_rows
            feather_size = _dir_size(feather_file)
            assert feather_size > 0
            rows_report.append(("Export    | Feather", e_feather.total_rows, t_exp_feather, _fmt_size(feather_size)))

    # Isolated Python memory-budget check (decoupled from timed latencies above)
    tracemalloc.start()
    try:
        with rshd.in_memory(schema, page_rows=PAGE_ROWS, max_series=128, max_pages=max_pages) as mem_chk:
            mem_chk.append(tbl, series_column="host")
            _ = mem_chk.read(utf8=False)
        _, py_peak_bytes = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    lines = [
        "",
        f"Performance Summary | {PERF_ROWS:,} rows x {PERF_SERIES} series x 3 cols | Raw Arrow: {_fmt_size(raw_bytes)} | Python Peak: {_fmt_size(py_peak_bytes)}",
        "-" * 102,
        f"{'Scenario':<40} | {'Rows':>8} | {'Latency':>9} | {'Throughput':>14} | {'Detail'}",
        "-" * 102,
    ]
    for name, n, secs, detail in rows_report:
        lines.append(f"{name:<40} | {n:>8,} | {secs * 1000:>6.2f} ms | {_fmt_rate(n, secs):>14} | {detail}")
    lines.append("-" * 102)
    print("\n".join(lines))

    # Row-scaled CI-safe ceilings (catch severe regressions without runner flakiness).
    scale = max(1.0, PERF_ROWS / 50_000)
    assert py_peak_bytes < int(64 * 1024 * 1024 * scale)
    assert t_mem_write < 10.0 * scale
    assert t_mem_read_raw < 5.0 * scale
    assert t_mem_read_utf8 < 5.0 * scale
    assert t_mem_series < 2.0 * scale
    assert t_mem_range < 2.0 * scale
    assert t_polars < 5.0 * scale
    assert t_duck_mem < 10.0 * scale
    assert t_pl_mem < 10.0 * scale
    assert t_rs_mem < 10.0 * scale
    assert t_rs_mem_step < 10.0 * scale
    assert t_duck_stream < 15.0
    assert t_pl_stream < 15.0
    assert t_rs_batch_stream < 15.0
    assert t_rs_stream < 5.0
    assert t_small_stream < 10.0
    assert t_disk_append < 10.0 * scale
    assert t_disk_checkpoint < 10.0 * scale
    assert t_disk_seal < 10.0 * scale
    assert t_disk_read < 5.0 * scale
    assert t_disk_series < 2.0 * scale
    assert t_disk_range < 2.0 * scale
    assert t_duck_disk < 10.0 * scale
    assert t_pl_disk < 10.0 * scale
    assert t_rs_disk < 10.0 * scale
    assert t_promote < 15.0 * scale
    assert t_cold_read < 10.0 * scale
    assert t_cold_range < 5.0 * scale
    assert t_hybrid_read < 10.0 * scale
    assert t_exp_pq < 15.0 * scale
    assert t_exp_vx < 20.0 * scale
    assert t_exp_feather < 10.0 * scale
