"""Ecosystem interoperability tests for PyArrow, Pandas, Polars, and DuckDB."""

from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.compute as pc
import pytest
import recordshredding as rshd
import ringstate as rs
from recordshredding import (
    ColumnDef,
    ColumnTypeFixedStr,
    ColumnTypeFloat64,
    ColumnTypeInt64,
    RecordShreddingError,
    SchemaDef,
)
from ringstate import lsp as rs_lsp


def _schema(*, nullable_value: bool = False) -> SchemaDef:
    return SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("value", ColumnTypeFloat64(), nullable_value),
        ],
        key_column="ts_ns",
    )


def test_pyarrow_batch_reader_multibatch_and_compute_filter(tmp_path: Path) -> None:
    b1 = pa.record_batch(
        {
            "ts_ns": pa.array([10, 20], type=pa.int64()),
            "host": pa.array(["A", "A"], type=pa.string()),
            "value": pa.array([1.0, 5.0], type=pa.float64()),
        }
    )
    b2 = pa.record_batch(
        {
            "ts_ns": pa.array([30, 40], type=pa.int64()),
            "host": pa.array(["B", "B"], type=pa.string()),
            "value": pa.array([2.0, 9.0], type=pa.float64()),
        }
    )

    # Direct RecordBatch write
    seg1 = tmp_path / "direct_batch.rshd"
    rshd.write(b1, seg1, key="ts_ns", series_column="host")
    assert rshd.read(seg1)["ts_ns"].to_pylist() == [10, 20]

    # Multi-batch RecordBatchReader write + pyarrow.compute filter
    seg2 = tmp_path / "reader.rshd"
    reader_in = pa.RecordBatchReader.from_batches(b1.schema, [b1, b2])
    rshd.write(reader_in, seg2, key="ts_ns", series_column="host")
    out = rshd.read(seg2)
    mask = pc.call_function("greater", [out["value"], 3.0])
    filtered = out.filter(mask)
    assert sorted(filtered["ts_ns"].to_pylist()) == [20, 40]


def test_pandas_nullable_dtypes_nulls_and_non_default_index(tmp_path: Path) -> None:
    idx = pd.Index(["r0", "r1", "r2", "r3"], name="custom_idx")
    df = pd.DataFrame(
        {
            "ts_ns": pd.Series([100, 200, 300, 400], index=idx, dtype="int64"),
            "host": pd.Series(["H1", "H1", "H2", "H2"], index=idx, dtype="string"),
            "value": pd.Series([10.5, np.nan, 30.5, 40.5], index=idx, dtype="float64"),
            "cnt": pd.Series([1, pd.NA, 3, 4], index=idx, dtype="Int64"),
            "ok": pd.Series([True, pd.NA, False, True], index=idx, dtype="boolean"),
        },
        index=idx,
    )
    seg = tmp_path / "pandas.rshd"
    rshd.write(df, seg, key="ts_ns", series_column="host")
    got = rshd.read(seg).to_pandas().sort_values("ts_ns").reset_index(drop=True)

    # Non-default index was not leaked as an extra column
    assert list(got.columns) == ["ts_ns", "host", "value", "cnt", "ok"]
    assert got["ts_ns"].tolist() == [100, 200, 300, 400]
    assert got["host"].tolist() == ["H1", "H1", "H2", "H2"]
    assert pd.isna(got["value"].iloc[1])
    assert pd.isna(got["cnt"].iloc[1])
    assert pd.isna(got["ok"].iloc[1])
    assert got["cnt"].iloc[2] == 3

    # In-memory store with Pandas DataFrame
    with rshd.in_memory(_schema(nullable_value=True)) as mem:
        mem.append(df[["ts_ns", "host", "value"]], series_column="host")
        mem_df = mem.read().to_pandas().sort_values("ts_ns").reset_index(drop=True)
        assert pd.isna(mem_df["value"].iloc[1])
        assert mem_df["value"].iloc[3] == 40.5


def test_polars_dataframe_full_values_nulls_and_binary(tmp_path: Path) -> None:
    pl_df = pl.DataFrame(
        {
            "ts_ns": pl.Series([1000, 1100, 1200, 1300], dtype=pl.Int64),
            "host": pl.Series(["N1", "N1", "N2", "N2"], dtype=pl.String),
            "value": pl.Series([1.25, None, 3.75, 5.00], dtype=pl.Float64),
        }
    )
    ds = tmp_path / "polars_ds"
    with rshd.open(ds, schema=_schema(nullable_value=True)) as store:
        store.append(pl_df, series_column="host", partition="20261228")

        # Zero-copy Polars ingestion directly from Store (__arrow_c_stream__) + full value check
        got = pl.DataFrame(store).sort("ts_ns")
        assert got.to_dict(as_series=False) == pl_df.to_dict(as_series=False)

        # Zero-copy Polars filter over RecordBatchReader
        with store.batches(series="N2") as br:
            got_n2 = pl.from_arrow(br)
        assert isinstance(got_n2, pl.DataFrame)
        assert got_n2.filter(pl.col("value") > 4.0)["ts_ns"].to_list() == [1300]

        # Raw zero-copy binary mode (utf8=False)
        raw_pl = pl.from_arrow(store.read(utf8=False))
        assert isinstance(raw_pl, pl.DataFrame)
        assert raw_pl.schema["host"] == pl.Binary


def test_duckdb_direct_stream_disk_store_reusable_and_pushdown_parity(tmp_path: Path) -> None:
    tbl = pa.table(
        {
            "ts_ns": pa.array([10, 20, 30, 40, 50], type=pa.int64()),
            "host": pa.array(["A", "A", "B", "B", "B"], type=pa.string()),
            "value": pa.array([10.0, 20.0, 5.0, 15.0, 25.0], type=pa.float64()),
        }
    )
    ds = tmp_path / "duck_ds"

    with duckdb.connect() as con:
        # 1. Disk Store queried directly via __arrow_c_stream__ twice (reusable stream) + parity
        with rshd.open(ds, schema=_schema()) as store:
            store.append(tbl, series_column="host", partition="20261228")
            q1 = con.sql(
                "SELECT host, COUNT(*) AS cnt, SUM(value) AS total "
                "FROM store WHERE value >= 10.0 GROUP BY host ORDER BY host"
            ).fetchall()
            q2 = con.sql("SELECT ts_ns, value FROM store WHERE host = 'B' AND ts_ns BETWEEN 30 AND 45 ORDER BY ts_ns").fetchall()
            assert q1 == [("A", 2, 30.0), ("B", 2, 40.0)]

            # Differential parity: storage pushdown matches DuckDB SQL WHERE exactly
            pushed = store.read(series="B", start=30, end=45, columns=["ts_ns", "value"])
            pushed_rows = sorted(zip(pushed["ts_ns"].to_pylist(), pushed["value"].to_pylist(), strict=True))
            assert pushed_rows == q2

        # 2. Pure in-memory Store + direct DuckDB relation write (zero manual .to_arrow_table())
        with rshd.in_memory(_schema()) as mem:
            mem.append(tbl, series_column="host")
            mem_rows = con.sql("SELECT host, MAX(value) FROM mem GROUP BY host ORDER BY host").fetchall()
            assert mem_rows == [("A", 20.0), ("B", 25.0)]

            rel = con.sql("SELECT ts_ns, host, value * 2.0 AS value FROM mem")
            out_seg = tmp_path / "from_duck_rel.rshd"
            rshd.write(rel, out_seg, key="ts_ns", series_column="host")
            assert sum(rshd.read(out_seg)["value"].to_pylist()) == 150.0


def test_ecosystem_schema_drift_and_non_nullable_null_rejection() -> None:
    """Pandas/Polars schema drift (missing column, type mismatch, null in non-nullable) fails cleanly."""
    with rshd.in_memory(_schema(nullable_value=False)) as mem:
        # Missing column from Pandas
        pd_missing = pd.DataFrame({"ts_ns": [1], "host": ["H1"]})
        with pytest.raises(RecordShreddingError):
            mem.append(pd_missing, series_column="host")

        # Type mismatch (Int32 instead of Int64) from Polars
        pl_wrong_type = pl.DataFrame(
            {
                "ts_ns": pl.Series([1], dtype=pl.Int32),
                "host": pl.Series(["H1"], dtype=pl.String),
                "value": pl.Series([1.0], dtype=pl.Float64),
            }
        )
        with pytest.raises(RecordShreddingError):
            mem.append(pl_wrong_type, series_column="host")

        # Null in non-nullable column from Pandas (NaN) and Polars (None)
        pd_null = pd.DataFrame({"ts_ns": [1], "host": ["H1"], "value": [np.nan]})
        with pytest.raises(RecordShreddingError, match="non-nullable"):
            mem.append(pd_null, series_column="host")

        pl_null = pl.DataFrame(
            {
                "ts_ns": pl.Series([1], dtype=pl.Int64),
                "host": pl.Series(["H1"], dtype=pl.String),
                "value": pl.Series([None], dtype=pl.Float64),
            }
        )
        with pytest.raises(RecordShreddingError, match="non-nullable"):
            mem.append(pl_null, series_column="host")


def test_ringstate_batch_stream_and_feature_store_roundtrip(tmp_path: Path) -> None:
    """recordshredding <-> ringstate: LSP + Lean4 + 9-feature multi-horizon/CS DAG with bit-exact batch/stream parity."""
    script = """
    schema {
        ts_ns: Int64
        host: String
        value: Float64
    }
    key entity = "host"
    key time = "ts_ns"

    fn rolling_z(x, w) {
        let mu = rolling_mean(x, w)
        let sd = rolling_std(x, w)
        (x - mu) / (sd + 1e-9)
    }

    let diff1 = delta($value, 1).over("host")
    let ew10 = ewm_mean($value, span=10).over("host")
    let ew30 = ewm_mean($value, span=30).over("host")

    export spread_ewm = ew10 - ew30
    export z5 = rolling_z($value, 5).over("host")
    export z20 = rolling_z($value, 20).over("host")
    export z60 = rolling_z($value, 60).over("host")
    export vol20 = rolling_std(diff1, 20).over("host")
    export skew20 = rolling_skew($value, 20).over("host")
    export cs_rank_z20 = rank(z20).over("ts_ns")
    export cs_z_spread = zscore(spread_ewm).over("ts_ns")
    export composite = 0.4 * cs_rank_z20 + 0.3 * cs_z_spread + 0.3 * z60
    """
    assert not any(d.severity == 1 for d in rs_lsp.analyze(script))
    plan = rs.compile(script)
    assert plan.verify_lean().passed

    feature_cols = [
        "spread_ewm",
        "z5",
        "z20",
        "z60",
        "vol20",
        "skew20",
        "cs_rank_z20",
        "cs_z_spread",
        "composite",
    ]
    hosts = ["H1", "H2", "H3"]
    ticks = [
        pa.table(
            {
                "ts_ns": pa.array([1_000 + t] * len(hosts), type=pa.int64()),
                "host": pa.array(hosts, type=pa.string()),
                "value": pa.array(
                    [10.0 + t * 0.5 + h_idx * 3.0 + ((t + h_idx) % 5) * 0.25 for h_idx in range(len(hosts))],
                    type=pa.float64(),
                ),
            }
        )
        for t in range(70)
    ]

    # 1. Store raw time-series in recordshredding, read back, compute 9-feature batch DAG, and persist back
    raw_seg = tmp_path / "raw_ticks.rshd"
    rshd.write(pa.concat_tables(ticks), raw_seg, key="ts_ns", series_column="host")
    raw_panel = rshd.read(raw_seg).sort_by([("ts_ns", "ascending"), ("host", "ascending")])
    batch_feat = rs.BatchEngine.build(plan).eval(raw_panel)

    batch_feat_tbl = pa.table(
        {"ts_ns": raw_panel["ts_ns"], "host": raw_panel["host"], **{c: batch_feat[c] for c in feature_cols}}
    )
    feat_schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            *(ColumnDef(c, ColumnTypeFloat64(), True) for c in feature_cols),
        ],
        key_column="ts_ns",
    )
    feat_seg = tmp_path / "ringstate_features.rshd"
    rshd.write(batch_feat_tbl, feat_seg, schema=feat_schema, series_column="host")
    persisted_batch = rshd.read(feat_seg).sort_by([("ts_ns", "ascending"), ("host", "ascending")])
    assert persisted_batch.num_rows == 210
    assert persisted_batch.column_names == ["ts_ns", "host", *feature_cols]
    # Post-warmup final tick (past 60-tick z60 window): all 9 features must be finite
    final_slice = persisted_batch.slice(persisted_batch.num_rows - len(hosts), len(hosts))
    for col in feature_cols:
        assert np.isfinite(final_slice[col].to_numpy(zero_copy_only=False)).all(), f"non-finite {col} on final tick"

    # 2. Incremental StreamEngine -> live in-memory recordshredding append -> bit-exact parity across all 9 features
    stream_eng = rs.StreamEngine.build(plan)
    with rshd.in_memory(feat_schema) as mem_feat:
        for tick in ticks:
            step_out = stream_eng.step(tick)
            mem_feat.append(
                pa.table({"ts_ns": tick["ts_ns"], "host": tick["host"], **{c: step_out[c] for c in feature_cols}}),
                series_column="host",
            )
        stream_persisted = mem_feat.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])

    assert stream_persisted.schema.equals(persisted_batch.schema)
    pd.testing.assert_frame_equal(
        stream_persisted.to_pandas(),
        persisted_batch.to_pandas(),
        check_exact=True,
    )


def _build_demo_ticks_and_plan() -> tuple[pa.Table, rs.Plan, list[str]]:
    plan = rs.compile(
        """
        schema {
            ts_ns: Int64
            host: String
            value: Float64
        }
        key entity = "host"
        key time = "ts_ns"

        fn rolling_z(x, w) {
            let mu = rolling_mean(x, w)
            let sd = rolling_std(x, w)
            (x - mu) / (sd + 1e-9)
        }

        export ma5 = rolling_mean($value, 5).over("host")
        export z20 = rolling_z($value, 20).over("host")
        export cs_z = zscore(z20).over("ts_ns")
        """
    )
    hosts = ["H1", "H2", "H3"]
    ticks = [
        pa.table(
            {
                "ts_ns": pa.array([1_000 + t] * len(hosts), type=pa.int64()),
                "host": pa.array(hosts, type=pa.string()),
                "value": pa.array(
                    [20.0 + t * 0.4 + idx * 2.5 + ((t + idx) % 4) * 0.1 for idx in range(len(hosts))],
                    type=pa.float64(),
                ),
            }
        )
        for t in range(30)
    ]
    return pa.concat_tables(ticks), plan, ["ma5", "z20", "cs_z"]


def test_dual_tables_separate_raw_and_feature_live_join(tmp_path: Path) -> None:
    """Two separate tables (raw + ringstate features) open simultaneously and joined via DuckDB."""
    raw_tbl, plan, feat_cols = _build_demo_ticks_and_plan()
    raw_schema = _schema()
    feat_schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            *(ColumnDef(c, ColumnTypeFloat64(), True) for c in feat_cols),
        ],
        key_column="ts_ns",
    )

    with (
        rshd.open(tmp_path / "raw_table", schema=raw_schema) as raw_store,
        rshd.open(tmp_path / "feat_table", schema=feat_schema) as feat_store,
    ):
        raw_store.append(raw_tbl, series_column="host", partition="20261228")
        panel = raw_store.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])
        computed = rs.BatchEngine.build(plan).eval(panel)
        feat_tbl = pa.table(
            {"ts_ns": panel["ts_ns"], "host": panel["host"], **{c: computed[c] for c in feat_cols}}
        )
        feat_store.append(feat_tbl, series_column="host", partition="20261228")

        assert raw_store.schema is not None and raw_store.schema.names == ["ts_ns", "host", "value"]
        assert feat_store.schema is not None and feat_store.schema.names == ["ts_ns", "host", *feat_cols]

        with duckdb.connect() as con:
            joined_tbl = con.sql(
                """
                SELECT r.ts_ns, r.host, r.value, f.ma5, f.z20, f.cs_z
                FROM raw_store AS r
                INNER JOIN feat_store AS f USING (ts_ns, host)
                ORDER BY r.ts_ns, r.host
                """
            ).to_arrow_table()

    expected = pa.table(
        {"ts_ns": panel["ts_ns"], "host": panel["host"], "value": panel["value"], **{c: computed[c] for c in feat_cols}}
    )
    pd.testing.assert_frame_equal(joined_tbl.to_pandas(), expected.to_pandas(), check_exact=True)


def test_combined_wide_table_raw_and_computed_projection_and_promote(tmp_path: Path) -> None:
    """Start from raw table -> compute features via ringstate -> combine into wide table -> project & promote."""
    raw_tbl, plan, feat_cols = _build_demo_ticks_and_plan()
    wide_schema = SchemaDef(
        columns=[
            ColumnDef("ts_ns", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("value", ColumnTypeFloat64(), False),
            *(ColumnDef(c, ColumnTypeFloat64(), True) for c in feat_cols),
        ],
        key_column="ts_ns",
    )

    wide_panel = raw_tbl.sort_by([("ts_ns", "ascending"), ("host", "ascending")])
    wide_computed = rs.BatchEngine.build(plan).eval(wide_panel)
    wide_tbl = pa.table(
        {
            "ts_ns": wide_panel["ts_ns"],
            "host": wide_panel["host"],
            "value": wide_panel["value"],
            **{c: wide_computed[c] for c in feat_cols},
        }
    )

    with rshd.open(tmp_path / "wide_table", schema=wide_schema) as wide_store:
        wide_store.append(wide_tbl, series_column="host", partition="20261228")

        raw_only = wide_store.read(columns=["ts_ns", "host", "value"]).sort_by(
            [("ts_ns", "ascending"), ("host", "ascending")]
        )
        feat_only = wide_store.read(columns=["ts_ns", "host", *feat_cols]).sort_by(
            [("ts_ns", "ascending"), ("host", "ascending")]
        )
        assert raw_only.column_names == ["ts_ns", "host", "value"]
        assert feat_only.column_names == ["ts_ns", "host", *feat_cols]

        wide_hot = wide_store.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])
        pd.testing.assert_frame_equal(wide_hot.to_pandas(), wide_tbl.to_pandas(), check_exact=True)

        wide_store.seal("20261228")
        assert wide_store.promote(partition="20261228", delete_source=True).total_rows == len(raw_tbl)
        wide_cold = wide_store.read().sort_by([("ts_ns", "ascending"), ("host", "ascending")])
        pd.testing.assert_frame_equal(wide_cold.to_pandas(), wide_tbl.to_pandas(), check_exact=True)
