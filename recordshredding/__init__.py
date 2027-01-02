"""Zero-cognitive-load Python SDK for `recordshredding` over BoltFFI and zero-copy Arrow C Stream."""

from __future__ import annotations

import ctypes
import io
import os
from collections.abc import Callable, Mapping, Sequence
from types import TracebackType
from typing import Protocol, Self, TypeAlias, cast, runtime_checkable

import _recordshredding_native as _ffi
import pyarrow as pa
import pyarrow.interchange as _interchange
import pyarrow.ipc as _ipc
from _recordshredding_native import (
    ColumnDef,
    ColumnType,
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
    CompactSummary,
    ExportFormat,
    ExportSummary,
    InspectReport,
    OrderPolicy,
    PathKind,
    PromoteSummary,
    QueryOptions,
    SchemaDef,
    StoreOptions,
    VerifyReport,
    WriteOptions,
    WriteSummary,
)
from _recordshredding_native import FfiErrorException as RecordShreddingError

__all__ = [
    "ArrowConvertible",
    "ArrowStreamExportable",
    "ColumnDef",
    "ColumnType",
    "ColumnTypeBool",
    "ColumnTypeFixedBytes",
    "ColumnTypeFixedStr",
    "ColumnTypeFloat32",
    "ColumnTypeFloat64",
    "ColumnTypeInt8",
    "ColumnTypeInt16",
    "ColumnTypeInt32",
    "ColumnTypeInt64",
    "ColumnTypeInt128",
    "ColumnTypeUInt8",
    "ColumnTypeUInt16",
    "ColumnTypeUInt32",
    "ColumnTypeUInt64",
    "CompactSummary",
    "DataFrameInterchange",
    "ExportFormat",
    "ExportSummary",
    "InspectReport",
    "OrderPolicy",
    "PathKind",
    "PathLike",
    "PromoteSummary",
    "QueryOptions",
    "RecordShreddingError",
    "SchemaDef",
    "Store",
    "StoreOptions",
    "TableInput",
    "VerifyReport",
    "WriteOptions",
    "WriteSummary",
    "batches",
    "compact",
    "export",
    "in_memory",
    "inspect",
    "open",
    "promote",
    "read",
    "verify",
    "write",
]

PathLike: TypeAlias = str | os.PathLike[str]


@runtime_checkable
class ArrowStreamExportable(Protocol):
    """Any object implementing the Arrow PyCapsule C Stream protocol (e.g. Polars, DuckDB, Store)."""

    def __arrow_c_stream__(self, requested_schema: object = None) -> object: ...


@runtime_checkable
class ArrowConvertible(Protocol):
    """Any tabular object exposing a zero-arg `.to_arrow()` method."""

    def to_arrow(self) -> pa.Table: ...


@runtime_checkable
class DataFrameInterchange(Protocol):
    """Any DataFrame implementing the Python DataFrame Interchange Protocol (e.g. pandas.DataFrame)."""

    def __dataframe__(self, nan_as_null: bool = False, allow_copy: bool = True) -> object: ...


TableInput: TypeAlias = (
    pa.Table
    | pa.RecordBatch
    | pa.RecordBatchReader
    | ArrowStreamExportable
    | ArrowConvertible
    | DataFrameInterchange
    | Mapping[str, Sequence[object]]
    | Sequence[Mapping[str, object]]
)


class _ArrowArrayStream(ctypes.Structure):
    _fields_ = [("_slots", ctypes.c_void_p * 5)]


def _make_query(
    *,
    columns: Sequence[str] | None = None,
    partitions: Sequence[str] | None = None,
    series: str | None = None,
    start: int | None = None,
    end: int | None = None,
    utf8: bool = True,
    partition_column: str | None = None,
    series_column: str | None = None,
    read_only_tiers: Sequence[PathLike] | None = None,
    ignore_unavailable_tiers: bool = False,
) -> QueryOptions:
    return QueryOptions(
        columns=list(columns) if columns is not None else None,
        partitions=list(partitions) if partitions is not None else None,
        series=series,
        start_key=start,
        end_key=end,
        convert_fixed_str_to_utf8=utf8,
        partition_column=partition_column,
        series_column=series_column,
        read_only_tiers=[os.fspath(p) for p in read_only_tiers] if read_only_tiers else [],
        ignore_unavailable_tiers=ignore_unavailable_tiers,
    )


def _to_ipc_bytes(data: TableInput) -> bytes:
    if isinstance(data, pa.RecordBatch):
        table = pa.Table.from_batches([data])
    elif isinstance(data, pa.Table):
        table = data
    elif isinstance(data, pa.RecordBatchReader):
        table = data.read_all()
    elif type(data).__module__ == "pandas" or type(data).__module__.startswith("pandas."):
        table = pa.Table.from_pandas(data, preserve_index=False)
    elif isinstance(data, ArrowStreamExportable):
        table = pa.table(data)
    elif isinstance(data, Mapping):
        table = pa.table(dict(data))
    elif isinstance(data, Sequence) and not isinstance(data, (str, bytes, bytearray)):
        rows = list(data)
        if rows and all(isinstance(r, Mapping) for r in rows):
            all_keys = list(dict.fromkeys(str(k) for r in rows for k in r))
            if any(len(r) != len(all_keys) for r in rows):
                rows = [{k: r.get(k) for k in all_keys} for r in rows]
        table = pa.Table.from_pylist(rows)
    elif isinstance(data, ArrowConvertible):
        table = data.to_arrow()
    elif isinstance(data, DataFrameInterchange):
        table = _interchange.from_dataframe(data)
    else:
        raise TypeError(
            f"unsupported table input type {type(data).__name__!r}; "
            "expected pyarrow Table/RecordBatch/RecordBatchReader, pandas/polars DataFrame, "
            "DuckDB relation, dict of columns, or list of row dicts"
        )

    sink = io.BytesIO()
    with _ipc.new_stream(sink, table.schema) as writer:
        writer.write_table(table)
    return sink.getvalue()


def _import_c_stream(fill_fn: Callable[[int], None]) -> pa.RecordBatchReader:
    c_stream = _ArrowArrayStream()
    fill_fn(ctypes.addressof(c_stream))
    return cast(
        pa.RecordBatchReader,
        pa.RecordBatchReader._import_from_c(ctypes.addressof(c_stream)),
    )


def batches(
    path: PathLike,
    *,
    columns: Sequence[str] | None = None,
    partitions: Sequence[str] | None = None,
    series: str | None = None,
    start: int | None = None,
    end: int | None = None,
    utf8: bool = True,
    partition_column: str | None = None,
    series_column: str | None = None,
    read_only_tiers: Sequence[PathLike] | None = None,
    ignore_unavailable_tiers: bool = False,
) -> pa.RecordBatchReader:
    """Open a zero-copy PyArrow ``RecordBatchReader`` over a ``.rshd`` file, directory, or dataset.

    Auto-detects whether ``path`` is a single ``.rshd`` segment, a flat segment directory, or a
    partitioned hot/cold dataset root. Returned batches retain ownership of their underlying
    memory safely even after the reader is closed.

    Args:
        path: Path to a ``.rshd`` file, flat directory of ``.rshd`` files, or dataset root.
        columns: Optional column names to project before metadata injection.
        partitions: Optional partition labels (``"/"``-joined) to scan; ``None`` scans all.
        series: Optional single series key filter (UTF-8, ``<= 64`` bytes).
        start: Optional inclusive lower bound on the schema's ordering key column.
        end: Optional inclusive upper bound on the schema's ordering key column.
        utf8: When ``True`` (default), decode ``FixedStr`` columns to Arrow ``string``;
            when ``False``, keep zero-copy ``fixed_size_binary`` buffers.
        partition_column: Optional injected ``string`` column carrying each row's partition label.
        series_column: Optional injected ``string`` column carrying each row's series identifier.
        read_only_tiers: Optional ordered list of read-only cold/archive tier directories (e.g. HDD, NAS).
        ignore_unavailable_tiers: Skip missing/unreachable read-only tiers instead of raising an error.

    Returns:
        A streaming ``pyarrow.RecordBatchReader`` (supports ``with`` context management and
        zero-copy handoff to Polars/DuckDB).

    Raises:
        RecordShreddingError: If the path is invalid, corrupt, or has incompatible schemas.
    """
    opts = _make_query(
        columns=columns,
        partitions=partitions,
        series=series,
        start=start,
        end=end,
        utf8=utf8,
        partition_column=partition_column,
        series_column=series_column,
        read_only_tiers=read_only_tiers,
        ignore_unavailable_tiers=ignore_unavailable_tiers,
    )
    path_str = os.fspath(path)
    return _import_c_stream(lambda addr: _ffi.open_arrow_stream(path_str, opts, addr))


def read(
    path: PathLike,
    *,
    columns: Sequence[str] | None = None,
    partitions: Sequence[str] | None = None,
    series: str | None = None,
    start: int | None = None,
    end: int | None = None,
    utf8: bool = True,
    partition_column: str | None = None,
    series_column: str | None = None,
    read_only_tiers: Sequence[PathLike] | None = None,
    ignore_unavailable_tiers: bool = False,
) -> pa.Table:
    """Read matching rows into a zero-copy PyArrow ``Table``.

    Convenience wrapper around ``batches(...).read_all()`` that auto-detects single ``.rshd``
    files, flat directories, and partitioned hot+cold datasets.

    Args:
        path: Path to a ``.rshd`` file, flat segment directory, or dataset root.
        columns: Optional column names to project.
        partitions: Optional partition labels (``"/"``-joined) to scan; ``None`` scans all.
        series: Optional single series key filter (UTF-8, ``<= 64`` bytes).
        start: Optional inclusive lower bound on the ordering key column.
        end: Optional inclusive upper bound on the ordering key column.
        utf8: Decode ``FixedStr`` columns to Arrow ``string`` (``True``) or keep zero-copy
            ``fixed_size_binary`` (``False``).
        partition_column: Optional injected ``string`` column for the partition label.
        series_column: Optional injected ``string`` column for the series identifier.
        read_only_tiers: Optional ordered list of read-only cold/archive tier directories (e.g. HDD, NAS).
        ignore_unavailable_tiers: Skip missing/unreachable read-only tiers instead of raising an error.

    Returns:
        A ``pyarrow.Table`` containing all matching rows across hot and cold tiers.

    Raises:
        RecordShreddingError: If the path does not exist, is corrupt, or filter options are invalid.
    """
    return batches(
        path,
        columns=columns,
        partitions=partitions,
        series=series,
        start=start,
        end=end,
        utf8=utf8,
        partition_column=partition_column,
        series_column=series_column,
        read_only_tiers=read_only_tiers,
        ignore_unavailable_tiers=ignore_unavailable_tiers,
    ).read_all()


def write(
    data: TableInput,
    path: PathLike,
    *,
    key: str | None = None,
    series: str | None = None,
    series_column: str | None = None,
    partition: str | None = None,
    schema: SchemaDef | None = None,
    policy: OrderPolicy = OrderPolicy.NON_DECREASING,
    default_str_width: int = 64,
    seal: bool = True,
) -> WriteSummary:
    """Write tabular data in one shot to a ``.rshd`` file or partitioned dataset directory.

    Accepts PyArrow ``Table``/``RecordBatch``/``RecordBatchReader``, Polars/pandas ``DataFrame``,
    DuckDB relations, column dicts, or lists of row dicts.

    Args:
        data: Input tabular data (``TableInput``).
        path: Destination ``.rshd`` file path or dataset root directory.
        key: Optional non-nullable integer column name used as the per-series ordering key when
            inferring the schema.
        series: Constant series label for all rows (mutually exclusive with ``series_column``).
        series_column: Input column name (string or ``int64``/``uint64``) used to split rows into
            distinct series (mutually exclusive with ``series``).
        partition: Partition label (defaults to ``"default"`` for dataset targets).
        schema: Optional explicit ``SchemaDef``; inferred from ``data`` or existing store if ``None``.
        policy: Monotonicity policy enforced on ``key`` (default ``OrderPolicy.NON_DECREASING``).
        default_str_width: Default byte width for inferred string/binary columns (default ``64``).
        seal: Seal written segment(s) immediately when ``True`` (default).

    Returns:
        A ``WriteSummary`` reporting ``rows_written``, ``series_written``, ``partition``, and ``sealed``.

    Raises:
        TypeError: If ``data`` is not a supported tabular input.
        RecordShreddingError: On schema mismatch, null violation, ordering violation, or I/O error.
    """
    opts = WriteOptions(
        key_column=key,
        series=series,
        series_column=series_column,
        partition=partition,
        schema=schema,
        policy=policy,
        default_str_width=default_str_width,
        seal=seal,
    )
    return _ffi.write_ipc(os.fspath(path), _to_ipc_bytes(data), opts)


def promote(
    root: PathLike,
    *,
    cold_root: PathLike | None = None,
    partition: str | None = None,
    delete_source: bool = False,
    merge: str | None = None,
) -> PromoteSummary:
    """Promote sealed ``.rshd`` segments into Zstd-compressed cold ``.parquet`` archives.

    Only sealed, uncovered segments are promoted; open live segments are left untouched.

    Args:
        root: Dataset root directory (or hot ``active_root`` when ``cold_root`` is set).
        cold_root: Optional separate cold tier destination directory (e.g., HDD).
        partition: Optional single partition label (``"/"``-joined); ``None`` promotes all partitions.
        delete_source: Remove promoted ``.rshd`` source files after atomic manifest commit.
        merge: Optional built-in Parquet layout rule: ``"none"``, ``"symbol"``, or ``"time"``.

    Returns:
        A ``PromoteSummary`` with promoted ``segment_ids``, ``series_count``, ``total_rows``,
        and ``parquet_files``.

    Raises:
        RecordShreddingError: If a sealed segment is unreadable/corrupt or I/O fails.
    """
    if cold_root is not None:
        return _ffi.promote_to(
            os.fspath(root), os.fspath(cold_root), partition, delete_source, merge
        )
    return _ffi.promote(os.fspath(root), partition, delete_source, merge)


def compact(root: PathLike, *, partition: str | None = None) -> CompactSummary:
    """Compact multiple committed cold Parquet manifests into a single superseding archive.

    Verifies input Parquet checksums and schema consistency before merging in chronological
    segment order. Safe to call when fewer than two manifests exist (no-op).

    Args:
        root: Dataset root directory.
        partition: Optional single partition label (``"/"``-joined); ``None`` compacts all partitions.

    Returns:
        A ``CompactSummary`` reporting ``merged_segment_ids``, ``output_segment_id``,
        ``total_rows``, and ``parquet_files``.

    Raises:
        RecordShreddingError: If any input archive fails checksum or schema verification.
    """
    return _ffi.compact(os.fspath(root), partition)


def export(
    src: PathLike,
    dest: PathLike,
    *,
    format: ExportFormat = ExportFormat.PARQUET,
    columns: Sequence[str] | None = None,
    partitions: Sequence[str] | None = None,
    series: str | None = None,
    start: int | None = None,
    end: int | None = None,
    utf8: bool = True,
) -> ExportSummary:
    """Export readable hot and/or cold data to Parquet, Vortex, Feather, or Feather Stream.

    Supports full query pushdown so only the requested partitions, series, key range, and columns
    are exported.

    Args:
        src: Source ``.rshd`` file, segment directory, or dataset root.
        dest: Destination directory (for ``ExportFormat.PARQUET``) or file path (for ``VORTEX``,
            ``FEATHER_STREAM``, ``FEATHER``).
        format: Target ``ExportFormat`` (default ``ExportFormat.PARQUET``).
        columns: Optional column names to export.
        partitions: Optional partition labels to export; ``None`` exports all.
        series: Optional single series key filter.
        start: Optional inclusive lower key bound.
        end: Optional inclusive upper key bound.
        utf8: Decode ``FixedStr`` columns to Arrow ``string`` when ``True`` (default).

    Returns:
        An ``ExportSummary`` with ``format``, ``destination``, ``total_rows``, and ``files_written``.

    Raises:
        RecordShreddingError: On invalid path, filter error, or export I/O failure.
    """
    opts = _make_query(
        columns=columns,
        partitions=partitions,
        series=series,
        start=start,
        end=end,
        utf8=utf8,
    )
    return _ffi.export(os.fspath(src), os.fspath(dest), format, opts)


def inspect(path: PathLike) -> InspectReport:
    """Inspect structural metadata of a ``.rshd`` file, flat directory, or dataset root.

    Args:
        path: Path to a ``.rshd`` file, segment directory, or dataset root.

    Returns:
        An ``InspectReport`` containing ``kind``, ``schema``, ``partitions``, ``series_count``,
        ``hot_segments``, ``cold_segments``, and ``total_rows``.

    Raises:
        RecordShreddingError: If ``path`` does not exist or contains unreadable metadata.
    """
    return _ffi.inspect(os.fspath(path))


def verify(path: PathLike) -> VerifyReport:
    """Verify integrity of ``.rshd`` headers, durable checkpoint slots, page chains, and cold manifests.

    Checks Parquet byte lengths and XXH3 checksums for all active ``.committed`` manifests.

    Args:
        path: Path to a ``.rshd`` file, segment directory, or dataset root.

    Returns:
        A ``VerifyReport`` with ``ok``, ``kind``, ``segments_checked``, ``manifests_checked``,
        and ``errors``.

    Raises:
        RecordShreddingError: If ``path`` does not exist.
    """
    return _ffi.verify(os.fspath(path))


class Store:
    """Stateful handle for continuous ingest, 4-stage durability, promotion, and zero-copy reads.

    Created via ``open()`` (disk-backed) or ``in_memory()`` (pure volatile shared memory).
    Supports the ``with`` context manager protocol (closing deterministically on exit) and the
    Arrow PyCapsule C Stream protocol (``__arrow_c_stream__``) for direct consumption by PyArrow,
    Polars, and DuckDB.
    """

    def __init__(self, inner: _ffi.Store) -> None:
        self._inner = inner

    def __enter__(self) -> Self:
        """Enter the context manager and return this ``Store``."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close the store deterministically when leaving the ``with`` block."""
        self.close()

    def __arrow_c_stream__(self, requested_schema: object = None) -> object:
        """Export a zero-copy Arrow C Stream PyCapsule for PyArrow, Polars, or DuckDB."""
        return self.batches().__arrow_c_stream__(requested_schema)

    def append(
        self,
        data: TableInput,
        *,
        series: str | None = None,
        series_column: str | None = None,
        partition: str | None = None,
    ) -> WriteSummary:
        """Append tabular data (Stage 1: immediately visible to live readers).

        Args:
            data: Input tabular data (PyArrow, Polars, pandas, DuckDB, dict, or list of dicts).
            series: Constant series label for all rows (mutually exclusive with ``series_column``).
            series_column: Column name used to split rows into distinct series.
            partition: Target partition label (defaults to ``"default"`` for datasets).

        Returns:
            A ``WriteSummary`` with ``rows_written``, ``series_written``, ``partition``, and ``sealed``.

        Raises:
            TypeError: If ``data`` is not a supported tabular input.
            RecordShreddingError: On schema mismatch, ordering violation, or if store is closed.
        """
        return self._inner.append_ipc(_to_ipc_bytes(data), series, series_column, partition)

    def batches(
        self,
        *,
        columns: Sequence[str] | None = None,
        partitions: Sequence[str] | None = None,
        series: str | None = None,
        start: int | None = None,
        end: int | None = None,
        utf8: bool = True,
        partition_column: str | None = None,
        series_column: str | None = None,
        read_only_tiers: Sequence[PathLike] | None = None,
        ignore_unavailable_tiers: bool = False,
    ) -> pa.RecordBatchReader:
        """Open a zero-copy PyArrow ``RecordBatchReader`` over all hot and cold data in this store.

        Args:
            columns: Optional column names to project.
            partitions: Optional partition labels to scan; ``None`` scans all.
            series: Optional single series key filter.
            start: Optional inclusive lower key bound.
            end: Optional inclusive upper key bound.
            utf8: Decode ``FixedStr`` columns to Arrow ``string`` (``True``) or keep zero-copy
                ``fixed_size_binary`` (``False``).
            partition_column: Optional injected ``string`` column for the partition label.
            series_column: Optional injected ``string`` column for the series identifier.
            read_only_tiers: Optional extra read-only cold/archive tiers for this query.
            ignore_unavailable_tiers: Skip missing/unreachable read-only tiers instead of failing.

        Returns:
            A streaming ``pyarrow.RecordBatchReader``.

        Raises:
            RecordShreddingError: If the store is closed or has no readable segments.
        """
        opts = _make_query(
            columns=columns,
            partitions=partitions,
            series=series,
            start=start,
            end=end,
            utf8=utf8,
            partition_column=partition_column,
            series_column=series_column,
            read_only_tiers=read_only_tiers,
            ignore_unavailable_tiers=ignore_unavailable_tiers,
        )
        return _import_c_stream(lambda addr: self._inner.open_arrow_stream(opts, addr))

    def read(
        self,
        *,
        columns: Sequence[str] | None = None,
        partitions: Sequence[str] | None = None,
        series: str | None = None,
        start: int | None = None,
        end: int | None = None,
        utf8: bool = True,
        partition_column: str | None = None,
        series_column: str | None = None,
        read_only_tiers: Sequence[PathLike] | None = None,
        ignore_unavailable_tiers: bool = False,
    ) -> pa.Table:
        """Read matching rows from this store into a zero-copy PyArrow ``Table``.

        Convenience wrapper around ``self.batches(...).read_all()``.

        Args:
            columns: Optional column names to project.
            partitions: Optional partition labels to scan; ``None`` scans all.
            series: Optional single series key filter.
            start: Optional inclusive lower key bound.
            end: Optional inclusive upper key bound.
            utf8: Decode ``FixedStr`` columns to Arrow ``string`` (``True``) or keep zero-copy
                ``fixed_size_binary`` (``False``).
            partition_column: Optional injected ``string`` column for the partition label.
            series_column: Optional injected ``string`` column for the series identifier.
            read_only_tiers: Optional extra read-only cold/archive tiers for this query.
            ignore_unavailable_tiers: Skip missing/unreachable read-only tiers instead of failing.

        Returns:
            A ``pyarrow.Table`` across active hot segments and promoted cold archives.
        """
        return self.batches(
            columns=columns,
            partitions=partitions,
            series=series,
            start=start,
            end=end,
            utf8=utf8,
            partition_column=partition_column,
            series_column=series_column,
            read_only_tiers=read_only_tiers,
            ignore_unavailable_tiers=ignore_unavailable_tiers,
        ).read_all()

    def flush(self) -> int:
        """Stage 2: Request asynchronous OS writeback of dirty pages without blocking on disk sync.

        In ``in_memory()`` mode this is a no-op returning ``0``.

        Returns:
            Approximate dirty bytes scheduled for writeback.
        """
        return self._inner.flush()

    def checkpoint(self) -> int:
        """Stage 3: Commit a crash-consistent durable checkpoint barrier on disk.

        Returns:
            Total durably committed rows across active writers.

        Raises:
            RecordShreddingError: Always raised in ``in_memory()`` mode (volatile storage cannot
                guarantee disk durability), or on I/O failure.
        """
        return self._inner.checkpoint()

    def seal(self, partition: str | None = None) -> int:
        """Stage 4: Seal and freeze active segment(s) so they become immutable and promotable.

        On disk, flushes, truncates to exact used bytes, and syncs the parent directory.
        In ``in_memory()`` mode, freezes the segment in memory without disk I/O.

        Args:
            partition: Partition label to seal, or ``None`` to seal all open partitions.

        Returns:
            Total rows in the sealed segment(s).
        """
        return self._inner.seal(partition)

    def promote(
        self,
        *,
        partition: str | None = None,
        delete_source: bool = False,
        merge: str | None = None,
    ) -> PromoteSummary:
        """Promote sealed ``.rshd`` segments to Zstd-compressed cold ``.parquet`` archives.

        Args:
            partition: Optional partition label; ``None`` promotes all partitions.
            delete_source: Remove promoted ``.rshd`` files after atomic commit.
            merge: Optional built-in Parquet layout rule: ``"none"``, ``"symbol"``, or ``"time"``.

        Returns:
            A ``PromoteSummary``.

        Raises:
            RecordShreddingError: Always raised in ``in_memory()`` mode or on I/O failure.
        """
        return self._inner.promote(partition, delete_source, merge)

    def compact(self, *, partition: str | None = None) -> CompactSummary:
        """Compact multiple committed cold Parquet manifests into one superseding archive.

        Args:
            partition: Optional partition label; ``None`` compacts all partitions.

        Returns:
            A ``CompactSummary``.

        Raises:
            RecordShreddingError: Always raised in ``in_memory()`` mode or on verification failure.
        """
        return self._inner.compact(partition)

    def export(
        self,
        dest: PathLike,
        *,
        format: ExportFormat = ExportFormat.PARQUET,
        columns: Sequence[str] | None = None,
        partitions: Sequence[str] | None = None,
        series: str | None = None,
        start: int | None = None,
        end: int | None = None,
        utf8: bool = True,
    ) -> ExportSummary:
        """Export data from this store (disk or in-memory) to Parquet, Vortex, or Feather.

        Args:
            dest: Destination directory (for ``PARQUET``) or file path (for ``VORTEX``,
                ``FEATHER_STREAM``, ``FEATHER``).
            format: Target ``ExportFormat`` (default ``ExportFormat.PARQUET``).
            columns: Optional column names to export.
            partitions: Optional partition labels to export; ``None`` exports all.
            series: Optional single series key filter.
            start: Optional inclusive lower key bound.
            end: Optional inclusive upper key bound.
            utf8: Decode ``FixedStr`` columns to Arrow ``string`` when ``True`` (default).

        Returns:
            An ``ExportSummary``.
        """
        opts = _make_query(
            columns=columns,
            partitions=partitions,
            series=series,
            start=start,
            end=end,
            utf8=utf8,
        )
        return self._inner.export(os.fspath(dest), format, opts)

    @property
    def schema(self) -> pa.Schema | None:
        """The Arrow ``Schema`` of this store, or ``None`` if no schema has been established yet."""
        raw = self._inner.schema_ipc()
        if raw is None:
            return None
        return _ipc.open_stream(io.BytesIO(raw)).schema

    @property
    def partitions(self) -> list[str]:
        """Sorted list of discovered partition labels (``"/"``-joined) in this store."""
        return self._inner.partitions()

    def series(self, partition: str | None = None) -> list[str]:
        """List human-readable series labels in ``partition`` (or across all partitions if ``None``).

        Args:
            partition: Optional partition label (``"/"``-joined).

        Returns:
            Sorted list of distinct series labels.
        """
        return self._inner.series(partition)

    def inspect(self) -> InspectReport:
        """Return a structural ``InspectReport`` for this store (hot/cold segment and row counts)."""
        return self._inner.inspect()

    def verify(self) -> VerifyReport:
        """Verify integrity of on-disk segments and cold manifests (always ``ok=True`` in memory)."""
        return self._inner.verify()

    def close(self) -> None:
        """Flush and deterministically release open writers, memory mappings, and OS file locks.

        Existing zero-copy Arrow tables or readers already obtained from this store remain valid
        after ``close()`` until Python garbage-collects them.
        """
        self._inner.close()


def open(
    path: PathLike,
    *,
    schema: SchemaDef | None = None,
    policy: OrderPolicy = OrderPolicy.NON_DECREASING,
    default_str_width: int = 64,
    page_rows: int | None = None,
    max_series: int | None = None,
    max_pages: int | None = None,
    cold_root: PathLike | None = None,
    read_only_tiers: Sequence[PathLike] | None = None,
    ignore_unavailable_tiers: bool = False,
) -> Store:
    """Open or create a disk-backed ``Store`` over a ``.rshd`` file or partitioned dataset root.

    When reopening an existing dataset with ``schema=None``, the schema (including ordering key
    and ``FixedStr`` widths) is automatically restored from existing hot segments or cold Parquet
    archive footers.

    Args:
        path: Path to a ``.rshd`` file, dataset root directory, or hot ``active_root`` when ``cold_root`` is set.
        schema: Optional explicit ``SchemaDef``.
        policy: Monotonicity policy enforced on the ordering key column.
        default_str_width: Default byte width for inferred string/binary columns (default ``64``).
        page_rows: Optional rows per columnar page.
        max_series: Optional maximum distinct series per segment.
        max_pages: Optional maximum pages per segment before automatic rollover.
        cold_root: Optional separate writable cold tier directory (e.g., HDD) for ``promote()``/``compact()``.
        read_only_tiers: Optional ordered list of read-only cold/archive tier directories (e.g., HDD, NAS).
        ignore_unavailable_tiers: Skip missing/unreachable read-only tiers instead of raising an error.

    Returns:
        An open ``Store`` handle (recommended to use with ``with rs.open(...) as store:``).

    Raises:
        RecordShreddingError: On invalid configuration, schema conflict, or I/O failure.
    """
    opts = StoreOptions(
        schema=schema,
        policy=policy,
        default_str_width=default_str_width,
        page_rows=page_rows,
        max_series=max_series,
        max_pages=max_pages,
        cold_root=os.fspath(cold_root) if cold_root is not None else None,
        read_only_tiers=[os.fspath(p) for p in read_only_tiers] if read_only_tiers else [],
        ignore_unavailable_tiers=ignore_unavailable_tiers,
    )
    return Store(_ffi.Store.open(os.fspath(path), opts))


def in_memory(
    schema: SchemaDef,
    *,
    policy: OrderPolicy = OrderPolicy.NON_DECREASING,
    default_str_width: int = 64,
    page_rows: int | None = None,
    max_series: int | None = None,
    max_pages: int | None = None,
    cold_root: PathLike | None = None,
    read_only_tiers: Sequence[PathLike] | None = None,
    ignore_unavailable_tiers: bool = False,
) -> Store:
    """Create an isolated volatile in-memory ``Store`` with zero filesystem I/O for hot writes.

    Supports live zero-copy Arrow reads, ``flush()`` (no-op), ``seal()`` (in-memory freeze),
    and ``export()`` to Parquet/Vortex/IPC. Optional ``cold_root`` and ``read_only_tiers`` may be
    attached for hybrid live-memory + on-disk cold/archive reads. Disk-only durability operations
    (``checkpoint()``, ``promote()``, ``compact()``) fail fast with ``RecordShreddingError``.

    Args:
        schema: Explicit ``SchemaDef`` for the in-memory store.
        policy: Monotonicity policy enforced on the ordering key column.
        default_str_width: Default byte width for inferred string/binary columns (default ``64``).
        page_rows: Optional rows per columnar page.
        max_series: Optional maximum distinct series per segment.
        max_pages: Optional maximum pages per segment before rollover.
        cold_root: Optional on-disk cold directory attached for hybrid reads.
        read_only_tiers: Optional ordered list of read-only cold/archive directories (e.g., HDD, NAS).
        ignore_unavailable_tiers: Skip missing/unreachable read-only tiers instead of raising an error.

    Returns:
        An isolated in-memory ``Store`` handle.
    """
    opts = StoreOptions(
        schema=None,
        policy=policy,
        default_str_width=default_str_width,
        page_rows=page_rows,
        max_series=max_series,
        max_pages=max_pages,
        cold_root=os.fspath(cold_root) if cold_root is not None else None,
        read_only_tiers=[os.fspath(p) for p in read_only_tiers] if read_only_tiers else [],
        ignore_unavailable_tiers=ignore_unavailable_tiers,
    )
    return Store(_ffi.Store.in_memory(schema, opts))
