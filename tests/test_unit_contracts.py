"""Unit & contract tests covering all 14 column types, OrderPolicy, boundaries, empty inputs, and errors."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import recordshredding as rshd
from pyarrow import ipc
from recordshredding import (
    ColumnDef,
    ColumnTypeBool,
    ColumnTypeFixedBytes,
    ColumnTypeFixedStr,
    ColumnTypeFloat32,
    ColumnTypeFloat64,
    ColumnTypeInt8,
    ColumnTypeInt16,
    ColumnTypeInt32,
    ColumnTypeInt64,
    ColumnTypeInt128,
    ColumnTypeUInt8,
    ColumnTypeUInt16,
    ColumnTypeUInt32,
    ColumnTypeUInt64,
    ExportFormat,
    OrderPolicy,
    PathKind,
    RecordShreddingError,
    SchemaDef,
)


def test_all_14_column_types_and_nullable_roundtrip(tmp_path: Path) -> None:
    schema = SchemaDef(
        columns=[
            ColumnDef("c_bool", ColumnTypeBool(), False),
            ColumnDef("c_i8", ColumnTypeInt8(), False),
            ColumnDef("c_i16", ColumnTypeInt16(), False),
            ColumnDef("c_i32", ColumnTypeInt32(), False),
            ColumnDef("c_i64", ColumnTypeInt64(), False),
            ColumnDef("c_i128", ColumnTypeInt128(), True),
            ColumnDef("c_u8", ColumnTypeUInt8(), False),
            ColumnDef("c_u16", ColumnTypeUInt16(), False),
            ColumnDef("c_u32", ColumnTypeUInt32(), False),
            ColumnDef("c_u64", ColumnTypeUInt64(), True),
            ColumnDef("c_f32", ColumnTypeFloat32(), False),
            ColumnDef("c_f64", ColumnTypeFloat64(), True),
            ColumnDef("c_str", ColumnTypeFixedStr(16), True),
            ColumnDef("c_bin", ColumnTypeFixedBytes(4), False),
        ],
        key_column="c_i64",
    )
    u64_max = (1 << 64) - 1
    expected: dict[str, list[object]] = {
        "c_bool": [True, False, True, False],
        "c_i8": [-128, 0, 127, 1],
        "c_i16": [-32768, 0, 32767, 2],
        "c_i32": [-(1 << 31), 0, (1 << 31) - 1, 3],
        "c_i64": [-(1 << 63), 0, (1 << 62), (1 << 63) - 1],
        "c_i128": [Decimal(12345678901234567890), None, Decimal(-42), Decimal(0)],
        "c_u8": [0, 128, 255, 7],
        "c_u16": [0, 1024, 65535, 8],
        "c_u32": [0, 100_000, (1 << 32) - 1, 9],
        "c_u64": [0, None, u64_max, 10],
        "c_f32": [1.25, -2.5, 3.75, 0.0],
        "c_f64": [1.5, None, 3.5, -0.5],
        "c_str": ["alpha", None, "中文1234567890", ""],  # 16 exact UTF-8 bytes & empty string != None
        "c_bin": [b"\x01\x02\x03\x04", b"\xaa\xbb\xcc\xdd", b"\x00\x00\x00\x01", b"\x00\x00\x00\x00"],
    }
    tbl = pa.table(
        {
            "c_bool": pa.array(expected["c_bool"], type=pa.bool_()),
            "c_i8": pa.array(expected["c_i8"], type=pa.int8()),
            "c_i16": pa.array(expected["c_i16"], type=pa.int16()),
            "c_i32": pa.array(expected["c_i32"], type=pa.int32()),
            "c_i64": pa.array(expected["c_i64"], type=pa.int64()),
            "c_i128": pa.array(expected["c_i128"], type=pa.decimal128(38, 0)),
            "c_u8": pa.array(expected["c_u8"], type=pa.uint8()),
            "c_u16": pa.array(expected["c_u16"], type=pa.uint16()),
            "c_u32": pa.array(expected["c_u32"], type=pa.uint32()),
            "c_u64": pa.array(expected["c_u64"], type=pa.uint64()),
            "c_f32": pa.array(expected["c_f32"], type=pa.float32()),
            "c_f64": pa.array(expected["c_f64"], type=pa.float64()),
            "c_str": pa.array(expected["c_str"], type=pa.string()),
            "c_bin": pa.array(expected["c_bin"], type=pa.binary(4)),
        }
    )

    seg = tmp_path / "all_types.rshd"
    summary = rshd.write(tbl, str(seg), schema=schema, series="S0")
    assert summary.rows_written == 4
    assert summary.sealed is True

    # Default utf8=True decodes FixedStr to Arrow string; verify ALL 14 columns' types & values.
    out_utf8 = rshd.read(str(seg))
    assert out_utf8.num_rows == 4
    assert pa.types.is_string(out_utf8.schema.field("c_str").type)
    for col_name, exp_vals in expected.items():
        assert out_utf8[col_name].to_pylist() == exp_vals, f"mismatch on column {col_name}"
        if col_name != "c_str":
            assert out_utf8.schema.field(col_name).type == tbl.schema.field(col_name).type

    # utf8=False keeps raw FixedSizeBinary(16) zero-copy with exact trailing NUL padding.
    out_raw = rshd.read(seg, utf8=False)
    assert out_raw.schema.field("c_str").type == pa.binary(16)
    assert out_raw["c_str"].to_pylist() == [
        b"alpha" + b"\x00" * 11,
        None,
        "中文1234567890".encode(),
        b"\x00" * 16,
    ]


def test_order_policies_atomicity_and_multi_series_independence(tmp_path: Path) -> None:
    schema = SchemaDef(
        columns=[
            ColumnDef("ts", ColumnTypeInt64(), False),
            ColumnDef("v", ColumnTypeFloat64(), False),
        ],
        key_column="ts",
    )

    # StrictIncreasing: rejects cross-batch equal key, in-batch equal key, and regression atomically.
    with rshd.open(tmp_path / "strict.rshd", schema=schema, policy=OrderPolicy.STRICT_INCREASING) as s:
        s.append({"ts": [10, 20], "v": [1.0, 2.0]}, series="A")
        s.append({"ts": [5, 15], "v": [9.0, 8.0]}, series="B")  # independent watermark on B
        # Cross-batch equal key (20 == prev_max 20)
        with pytest.raises(RecordShreddingError, match="Order key"):
            s.append({"ts": [20], "v": [2.5]}, series="A")
        # In-batch equal key (25 == 25)
        with pytest.raises(RecordShreddingError, match="Order key"):
            s.append({"ts": [25, 25], "v": [3.0, 3.5]}, series="A")
        # Regression (20 < 25)
        with pytest.raises(RecordShreddingError, match="Order key regression"):
            s.append({"ts": [25, 20], "v": [3.0, 4.0]}, series="A")
        # Atomicity: rejected batches committed 0 rows to series A; series B unaffected.
        assert s.read(series="A")["ts"].to_pylist() == [10, 20]
        assert s.read(series="B")["ts"].to_pylist() == [5, 15]

    # NonDecreasing: accepts equal keys, rejects regressed keys atomically.
    with rshd.open(tmp_path / "nondec.rshd", schema=schema, policy=OrderPolicy.NON_DECREASING) as s:
        s.append({"ts": [10, 20, 20], "v": [1.0, 2.0, 3.0]}, series="A")
        assert s.read().num_rows == 3
        with pytest.raises(RecordShreddingError, match="Order key regression"):
            s.append({"ts": [30, 15], "v": [4.0, 5.0]}, series="A")
        assert s.read()["ts"].to_pylist() == [10, 20, 20]

    # DropDuplicateOrRegressed: silently drops <= prev_max rows.
    with rshd.open(tmp_path / "drop.rshd", schema=schema, policy=OrderPolicy.DROP_DUPLICATE_OR_REGRESSED) as s:
        s.append({"ts": [10, 20], "v": [1.0, 2.0]}, series="A")
        w = s.append({"ts": [15, 20, 30], "v": [9.0, 8.0, 3.0]}, series="A")
        assert w.rows_written == 1
        assert s.read()["ts"].to_pylist() == [10, 20, 30]


def test_inclusive_range_boundaries_and_empty_inputs(tmp_path: Path) -> None:
    seg = tmp_path / "bounds.rshd"
    tbl = pa.table(
        {
            "ts": pa.array([-100, 0, 100, 200, 300], type=pa.int64()),
            "v": pa.array([1.0, 2.0, 3.0, 4.0, 5.0], type=pa.float64()),
        }
    )
    rshd.write(tbl, seg, key="ts", series="S")

    # Exact inclusive endpoints
    assert rshd.read(seg, series="S", start=0, end=200)["ts"].to_pylist() == [0, 100, 200]
    assert rshd.read(seg, series="S", start=100, end=100)["ts"].to_pylist() == [100]
    assert rshd.read(seg, series="S", start=200)["ts"].to_pylist() == [200, 300]
    assert rshd.read(seg, series="S", end=0)["ts"].to_pylist() == [-100, 0]

    # Zero-match & reversed ranges preserve schema with 0 rows
    empty_rev = rshd.read(seg, series="S", start=200, end=100)
    assert empty_rev.num_rows == 0
    assert empty_rev.column_names == ["ts", "v"]

    empty_unknown = rshd.read(seg, series="NO_SUCH_SERIES")
    assert empty_unknown.num_rows == 0
    assert empty_unknown.column_names == ["ts", "v"]

    # Zero-row typed Table write
    empty_tbl = pa.table({"ts": pa.array([], type=pa.int64()), "v": pa.array([], type=pa.float64())})
    empty_seg = tmp_path / "empty.rshd"
    w_empty = rshd.write(empty_tbl, empty_seg, key="ts", series="S")
    assert w_empty.rows_written == 0
    assert rshd.read(empty_seg).num_rows == 0


def test_path_kind_detection_single_dir_and_dataset(tmp_path: Path) -> None:
    tbl1 = pa.table({"ts": [1, 2], "val": [10.0, 20.0]})
    tbl2 = pa.table({"ts": [3, 4], "val": [30.0, 40.0]})

    # Single segment file (+ top-level rshd.batches() happy path)
    seg = tmp_path / "single.rshd"
    rshd.write(tbl1, seg, key="ts")
    assert rshd.inspect(seg).kind == PathKind.SINGLE_SEGMENT
    with rshd.batches(seg, columns=["ts"]) as br:
        assert br.read_all()["ts"].to_pylist() == [1, 2]

    # Flat segment directory (+ top-level rshd.batches() happy path)
    flat_dir = tmp_path / "flat_dir"
    flat_dir.mkdir()
    rshd.write(tbl1, flat_dir / "000001.rshd", key="ts")
    rshd.write(tbl2, flat_dir / "000002.rshd", key="ts")
    dir_rep = rshd.inspect(flat_dir)
    assert dir_rep.kind == PathKind.SEGMENT_DIR
    assert dir_rep.hot_segments == 2
    assert dir_rep.total_rows == 4
    assert rshd.read(flat_dir).num_rows == 4
    with rshd.batches(flat_dir, start=2, end=3) as br:
        assert sorted(br.read_all()["ts"].to_pylist()) == [2, 3]

    # Multi-partition dataset root (+ top-level rshd.batches() happy path)
    ds = tmp_path / "ds"
    rshd.write(tbl1, ds, key="ts", partition="p1")
    rshd.write(tbl2, ds, key="ts", partition="p2")
    ds_rep = rshd.inspect(ds)
    assert ds_rep.kind == PathKind.DATASET
    assert ds_rep.partitions == ["p1", "p2"]
    assert rshd.read(ds, partitions=["p2"], partition_column="part")["part"].to_pylist() == ["p2", "p2"]
    with rshd.batches(ds, partitions=["p1", "p2"], columns=["ts"]) as br:
        assert sorted(br.read_all()["ts"].to_pylist()) == [1, 2, 3, 4]


def test_error_paths_utf8_bytes_nullability_corrupt_verify_and_close(tmp_path: Path) -> None:
    seg = tmp_path / "err.rshd"
    tbl = pa.table({"ts": [1, 2], "host": ["H1", "H2"], "v": [1.0, 2.0]})

    # Mutually exclusive series + series_column
    with pytest.raises(RecordShreddingError, match="series_column"):
        rshd.write(tbl, seg, key="ts", series="H1", series_column="host")

    # Non-existent path on inspect
    with pytest.raises(RecordShreddingError, match="does not exist"):
        rshd.inspect(tmp_path / "does_not_exist.rshd")

    # Unknown projection column
    rshd.write(tbl, seg, key="ts")
    with pytest.raises(RecordShreddingError, match="projection column"):
        rshd.read(seg, columns=["no_such_col"])

    # Corrupt segment detected by verify() AND rejected cleanly by read/batches/open
    corrupt_seg = tmp_path / "corrupt.rshd"
    corrupt_seg.write_bytes(b"NOT_A_VALID_SEGMENT" * 300)
    ver = rshd.verify(corrupt_seg)
    assert ver.ok is False
    assert len(ver.errors) == 1
    with pytest.raises(RecordShreddingError):
        rshd.read(corrupt_seg)
    with pytest.raises(RecordShreddingError):
        rshd.batches(corrupt_seg)
    with pytest.raises(RecordShreddingError):
        rshd.open(corrupt_seg)

    # Opening a brand-new path without schema allows lazy inference on first append,
    # while reading before any data exists fails cleanly.
    lazy_path = tmp_path / "brand_new_lazy.rshd"
    with rshd.open(lazy_path) as lazy_store:
        assert lazy_store.schema is None
        with pytest.raises(RecordShreddingError):
            lazy_store.read()
        lazy_store.append({"ts": [1, 2], "v": [1.0, 2.0]})
        assert lazy_store.read()["ts"].to_pylist() == [1, 2]

    # Exceeding max_series capacity on a single segment fails cleanly
    cap_schema = SchemaDef(
        columns=[ColumnDef("ts", ColumnTypeInt64(), False)],
        key_column="ts",
    )
    with rshd.open(tmp_path / "cap.rshd", schema=cap_schema, max_series=1) as cap_seg:
        cap_seg.append({"ts": [1]}, series="S1")
        with pytest.raises(RecordShreddingError):
            cap_seg.append({"ts": [2]}, series="S2")

    # In-memory store rejects disk-only ops, non-nullable null, UTF-8 byte overflow, and post-close
    schema = SchemaDef(
        columns=[
            ColumnDef("ts", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(6), False),
        ],
        key_column="ts",
    )
    mem = rshd.in_memory(schema)
    with pytest.raises(RecordShreddingError, match="in-memory"):
        mem.checkpoint()
    with pytest.raises(RecordShreddingError, match="in-memory"):
        mem.promote()
    with pytest.raises(RecordShreddingError, match="in-memory"):
        mem.compact()
    # 3 chars "中文a" = 7 UTF-8 bytes > FixedStr(6) rejected cleanly
    with pytest.raises(RecordShreddingError, match="FixedStr"):
        mem.append({"ts": [1], "host": ["中文a"]}, series="S1")
    # Null written into non-nullable column rejected cleanly
    with pytest.raises(RecordShreddingError, match="non-nullable"):
        mem.append(
            pa.table({"ts": pa.array([1], type=pa.int64()), "host": pa.array([None], type=pa.string())}),
            series="S1",
        )

    mem.close()
    mem.close()  # idempotent
    for closed_op in (
        lambda: mem.append({"ts": [1], "host": ["OK"]}, series="S1"),
        lambda: mem.read(),
        lambda: mem.batches(),
        lambda: mem.__arrow_c_stream__(),
        lambda: mem.flush(),
        lambda: mem.checkpoint(),
        lambda: mem.seal(),
        lambda: mem.promote(),
        lambda: mem.compact(),
        lambda: mem.export(tmp_path / "closed.feather"),
        lambda: mem.inspect(),
        lambda: mem.verify(),
        lambda: mem.series(),
        lambda: mem.partitions,
        lambda: mem.schema,
    ):
        with pytest.raises(RecordShreddingError, match="closed"):
            closed_op()


def test_input_protocols_heterogeneous_dicts_and_write_options(tmp_path: Path) -> None:
    # 1. ArrowConvertible protocol (.to_arrow())
    class _ArrowWrapper:
        def to_arrow(self) -> pa.Table:
            return pa.table({"ts": pa.array([1, 2], type=pa.int64()), "v": pa.array([1.5, 2.5], type=pa.float64())})

    seg_ac = tmp_path / "arrow_convertible.rshd"
    rshd.write(_ArrowWrapper(), seg_ac, key="ts")
    assert rshd.read(seg_ac)["v"].to_pylist() == [1.5, 2.5]

    # 2. DataFrameInterchange protocol (__dataframe__)
    class _InterchangeOnly:
        def __init__(self, inner: pa.Table) -> None:
            self._inner = inner

        def __dataframe__(self, nan_as_null: bool = False, allow_copy: bool = True) -> object:
            return self._inner.__dataframe__(nan_as_null=nan_as_null, allow_copy=allow_copy)

    seg_ic = tmp_path / "interchange.rshd"
    rshd.write(
        _InterchangeOnly(pa.table({"ts": pa.array([10, 20], type=pa.int64()), "v": pa.array([3.0, 4.0], type=pa.float64())})),
        seg_ic,
        key="ts",
    )
    assert rshd.read(seg_ic)["ts"].to_pylist() == [10, 20]

    # 3. Heterogeneous list[dict] preserves columns introduced after row 0
    seg_het = tmp_path / "heterogeneous.rshd"
    rshd.write([{"ts": 1}, {"ts": 2, "v": 42.0}], seg_het, key="ts")
    het_tbl = rshd.read(seg_het)
    assert het_tbl.column_names == ["ts", "v"]
    assert het_tbl["v"].to_pylist() == [None, 42.0]

    # 4. Unsupported input type raises explicit TypeError (not pandas AttributeError)
    with pytest.raises(TypeError, match="unsupported table input type"):
        rshd.write(object(), tmp_path / "bad_input.rshd", key="ts")  # type: ignore[arg-type]

    # 5. write() options: seal=False, policy=DROP_DUPLICATE_OR_REGRESSED, default_str_width=32
    seg_opts = tmp_path / "write_opts.rshd"
    long_label = "a_very_long_string_label_28c"
    w = rshd.write(
        {"ts": [10, 10, 20], "tag": [long_label, long_label, long_label]},
        seg_opts,
        key="ts",
        policy=OrderPolicy.DROP_DUPLICATE_OR_REGRESSED,
        default_str_width=32,
        seal=False,
    )
    assert w.rows_written == 2
    assert rshd.read(seg_opts)["ts"].to_pylist() == [10, 20]
    assert rshd.read(seg_opts)["tag"].to_pylist() == [long_label, long_label]
    # Unsealed segment can be reopened for further appends
    with rshd.open(seg_opts) as s:
        s.append({"ts": [30], "tag": ["ok"]})
        assert s.read()["ts"].to_pylist() == [10, 20, 30]


def test_in_memory_volatile_lifecycle_flush_inspect_export_and_seal(tmp_path: Path) -> None:
    schema = SchemaDef(
        columns=[
            ColumnDef("ts", ColumnTypeInt64(), False),
            ColumnDef("host", ColumnTypeFixedStr(16), False),
            ColumnDef("v", ColumnTypeFloat64(), False),
        ],
        key_column="ts",
    )
    with rshd.in_memory(schema) as mem:
        mem.append(
            {"ts": [10, 20, 30], "host": ["H1", "H1", "H2"], "v": [1.0, 2.0, 3.0]},
            series_column="host",
            partition="live",
        )
        # Stage 2 in-process flush is a clean no-op
        assert mem.flush() == 0

        # Inspect metadata on in-memory store
        rep = mem.inspect()
        assert rep.total_rows == 3
        assert rep.partitions == ["live"]

        # Export directly from pure in-memory store to Arrow IPC and Parquet
        feather_out = tmp_path / "mem_export.feather"
        assert mem.export(feather_out, format=ExportFormat.FEATHER).total_rows == 3
        with ipc.open_file(feather_out) as fr:
            assert sorted(fr.read_all()["ts"].to_pylist()) == [10, 20, 30]

        pq_out = tmp_path / "mem_export_pq"
        assert mem.export(pq_out, format=ExportFormat.PARQUET).total_rows == 3
        assert sorted(pq.read_table(pq_out)["ts"].to_pylist()) == [10, 20, 30]

        # Stage 4 in-process volatile seal freezes rows and keeps them readable
        assert mem.seal("live") == 3
        assert sorted(mem.read()["ts"].to_pylist()) == [10, 20, 30]


def test_config_bounds_path_traversal_and_unsupported_arrow_types(tmp_path: Path) -> None:
    schema = SchemaDef(
        columns=[ColumnDef("ts", ColumnTypeInt64(), False)],
        key_column="ts",
    )
    # Invalid config bounds fail cleanly without panicking
    with pytest.raises(RecordShreddingError):
        rshd.in_memory(schema, page_rows=0)
    with pytest.raises(RecordShreddingError):
        rshd.in_memory(schema, max_series=0)
    with pytest.raises(RecordShreddingError):
        rshd.write({"ts": [1], "s": ["a"]}, tmp_path / "bad_str_w.rshd", key="ts", default_str_width=0)

    # Path traversal in partition label rejected cleanly
    with rshd.open(tmp_path / "trav_ds", schema=schema) as ds, pytest.raises(RecordShreddingError):
        ds.append({"ts": [1]}, series="S1", partition="../escape")

    # Unsupported Arrow types (list, struct, date32) fail cleanly with RecordShreddingError
    bad_tables = [
        pa.table({"ts": pa.array([1], type=pa.int64()), "arr": pa.array([[1, 2]], type=pa.list_(pa.int64()))}),
        pa.table({"ts": pa.array([1], type=pa.int64()), "st": pa.array([{"a": 1}], type=pa.struct([("a", pa.int64())]))}),
        pa.table({"ts": pa.array([1], type=pa.int64()), "d": pa.array([1], type=pa.date32())}),
    ]
    for idx, bad_tbl in enumerate(bad_tables):
        with pytest.raises(RecordShreddingError):
            rshd.write(bad_tbl, tmp_path / f"bad_type_{idx}.rshd", key="ts")

    # Hot segment files must strictly use `.rshd` extension (reject custom/uppercase extensions)
    for bad_name in ("custom.dat", "upper.RSHD", "wrong.parquet"):
        bad_path = tmp_path / bad_name
        with pytest.raises(RecordShreddingError, match=r"\.rshd"):
            rshd.write({"ts": [1]}, bad_path, key="ts")
        with pytest.raises(RecordShreddingError, match=r"\.rshd"):
            rshd.open(bad_path, schema=schema)
        with pytest.raises(RecordShreddingError, match=r"\.rshd"):
            rshd.read(bad_path)
    no_ext_file = tmp_path / "plain_file"
    no_ext_file.write_bytes(b"not a segment")
    with pytest.raises(RecordShreddingError, match=r"\.rshd"):
        rshd.inspect(no_ext_file)
    with pytest.raises(RecordShreddingError, match=r"\.rshd"):
        rshd.verify(no_ext_file)
