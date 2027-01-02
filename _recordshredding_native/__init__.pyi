from __future__ import annotations

from uuid import UUID as _UUID


from dataclasses import dataclass



from enum import IntEnum





MODULE_NAME: str
PACKAGE_NAME: str
PACKAGE_VERSION: str | None

@dataclass(frozen=True, slots=True)
class ColumnDef:
    """Named column specification inside a `SchemaDef`.

    Attributes:
        name: Unique non-empty column name (1..=255 UTF-8 bytes).
        col_type: Physical storage type (`ColumnType*` variant).
        nullable: Whether the column accepts null values (`False` required for `key_column`).
    """
    name: str
    col_type: ColumnType
    nullable: bool



@dataclass(frozen=True, slots=True)
class CompactSummary:
    """Summary returned by `compact()` and `Store.compact()`.

    Attributes:
        merged_segment_ids: All segment IDs covered by the compacted archive manifest(s).
        output_segment_id: Newly assigned segment ID of the compacted output manifest.
        total_rows: Total rows written to the compacted Parquet files.
        parquet_files: Number of compacted `.parquet` files written.
    """
    merged_segment_ids: list[int]
    output_segment_id: int
    total_rows: int
    parquet_files: int



@dataclass(frozen=True, slots=True)
class ExportSummary:
    """Summary returned by `export()` and `Store.export()`.

    Attributes:
        format: Export format name (`"parquet"`, `"vortex"`, `"feather_stream"`, or `"feather"`).
        destination: Destination file or directory path.
        total_rows: Total rows exported.
        files_written: Number of output files written.
    """
    format: str
    destination: str
    total_rows: int
    files_written: int



@dataclass(frozen=True, slots=True)
class FfiError:
    """Error raised when a storage, schema, query, or durability operation fails.

    Attributes:
        message: Human-readable error description.
    """
    message: str


class FfiErrorException(RuntimeError):
    error: FfiError
    def __init__(self, error: FfiError) -> None: ...



@dataclass(frozen=True, slots=True)
class InspectReport:
    """Structural metadata report returned by `inspect()` and `Store.inspect()`.

    Attributes:
        kind: Detected `PathKind` (`SINGLE_SEGMENT`, `SEGMENT_DIR`, `DATASET`, or `IN_MEMORY`).
        schema: Discovered `SchemaDef`, or `None` if the store has no written segments yet.
        partitions: Sorted list of discovered partition labels (`"/"`-joined).
        series_count: Distinct series count across readable hot and cold tiers.
        hot_segments: Number of active/sealed `.rshd` segments not yet superseded by cold archives.
        cold_segments: Number of active `.committed` cold Parquet archive manifests.
        total_rows: Total readable rows across hot and uncovered cold segments.
    """
    kind: PathKind
    schema: SchemaDef | None
    partitions: list[str]
    series_count: int
    hot_segments: int
    cold_segments: int
    total_rows: int



@dataclass(frozen=True, slots=True)
class PromoteSummary:
    """Summary returned by `promote()` and `Store.promote()`.

    Attributes:
        segment_ids: Segment IDs promoted to cold Parquet in this call.
        series_count: Total series entries written across promoted segments.
        total_rows: Total committed rows promoted.
        parquet_files: Number of `.parquet` files written.
    """
    segment_ids: list[int]
    series_count: int
    total_rows: int
    parquet_files: int



@dataclass(frozen=True, slots=True)
class QueryOptions:
    """Low-level query pushdown options (most callers use keyword arguments on `read()`/`batches()`).

    Attributes:
        columns: Optional column names to project before metadata injection.
        partitions: Optional partition labels (`"/"`-joined) to scan; `None` scans all.
        series: Optional single series key filter (UTF-8, `<= 64` bytes).
        start_key: Optional inclusive lower bound on `key_column`.
        end_key: Optional inclusive upper bound on `key_column`.
        convert_fixed_str_to_utf8: Decode `FixedStr` columns to Arrow `string` (`True`) or keep
            zero-copy `fixed_size_binary` (`False`).
        partition_column: Optional injected `string` column carrying each row's partition label.
        series_column: Optional injected `string` column carrying each row's series identifier.
    """
    columns: list[str] | None
    partitions: list[str] | None
    series: str | None
    start_key: int | None
    end_key: int | None
    convert_fixed_str_to_utf8: bool
    partition_column: str | None
    series_column: str | None
    read_only_tiers: list[str]
    ignore_unavailable_tiers: bool



@dataclass(frozen=True, slots=True)
class SchemaDef:
    """Fixed-column schema definition for a store or one-shot write.

    Attributes:
        columns: Ordered list of `ColumnDef` entries.
        key_column: Optional non-nullable integer column (`Int32`, `UInt32`, `Int64`, `UInt64`)
            used for per-series ordering enforcement and inclusive range pushdown.
    """
    columns: list[ColumnDef]
    key_column: str | None



@dataclass(frozen=True, slots=True)
class StoreOptions:
    """Low-level options for opening or creating a stateful `Store`.

    Attributes:
        schema: Optional explicit `SchemaDef` (auto-discovered on reopen when `None`).
        policy: Monotonicity policy enforced on `key_column`.
        default_str_width: Default byte width for inferred string/binary columns (default `64`).
        page_rows: Optional rows per columnar page (power-of-two friendly; default engine size).
        max_series: Optional maximum distinct series per segment.
        max_pages: Optional maximum columnar pages per segment before automatic rollover.
    """
    schema: SchemaDef | None
    policy: OrderPolicy
    default_str_width: int
    page_rows: int | None
    max_series: int | None
    max_pages: int | None
    cold_root: str | None
    read_only_tiers: list[str]
    ignore_unavailable_tiers: bool



@dataclass(frozen=True, slots=True)
class VerifyReport:
    """Integrity verification report returned by `verify()` and `Store.verify()`.

    Attributes:
        ok: `True` when zero integrity errors were detected.
        kind: Detected `PathKind`.
        segments_checked: Number of `.rshd` segment files verified.
        manifests_checked: Number of `.committed` cold manifests and Parquet files verified.
        errors: List of human-readable integrity error messages (empty when `ok` is `True`).
    """
    ok: bool
    kind: PathKind
    segments_checked: int
    manifests_checked: int
    errors: list[str]



@dataclass(frozen=True, slots=True)
class WriteOptions:
    """Low-level options for one-shot writes (most callers use keyword arguments on `write()`).

    Attributes:
        key_column: Optional ordering key column name when inferring schema.
        series: Constant series label for all rows (mutually exclusive with `series_column`).
        series_column: Input column name used to split rows into distinct series.
        partition: Partition label (defaults to `"default"` for dataset targets).
        schema: Optional explicit `SchemaDef`; inferred from input data when `None`.
        policy: Monotonicity policy enforced on `key_column`.
        default_str_width: Default byte width for inferred string/binary columns (default `64`).
        seal: Seal the written segment immediately when `True`.
    """
    key_column: str | None
    series: str | None
    series_column: str | None
    partition: str | None
    schema: SchemaDef | None
    policy: OrderPolicy
    default_str_width: int
    seal: bool



@dataclass(frozen=True, slots=True)
class WriteSummary:
    """Summary returned by `write()` and `Store.append()`.

    Attributes:
        rows_written: Number of rows accepted and committed by this call.
        series_written: Number of distinct series written by this call.
        partition: Target partition label (`\""` for single-segment `.rshd` files).
        sealed: `True` if the target segment was sealed as part of this call.
    """
    rows_written: int
    series_written: int
    partition: str
    sealed: bool




class ColumnType:
    """Physical column type for schema definitions.

    Supported variants:
        - `ColumnTypeBool`, `ColumnTypeInt8`..`ColumnTypeInt128`,
          `ColumnTypeUInt8`..`ColumnTypeUInt64`, `ColumnTypeFloat32`, `ColumnTypeFloat64`.
        - `ColumnTypeFixedStr(width)`: Fixed-width UTF-8 string (`1..=65535` bytes),
          zero-padded on disk and optionally decoded to Arrow `string` on read.
        - `ColumnTypeFixedBytes(width)`: Fixed-width raw binary (`1..=65535` bytes),
          always read as Arrow `fixed_size_binary[width]`.
    """
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeBool(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeInt8(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeInt16(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeInt32(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeInt64(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeInt128(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt8(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt16(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt32(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt64(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeFloat32(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeFloat64(ColumnType):
    pass


@dataclass(frozen=True, slots=True)
class ColumnTypeFixedStr(ColumnType):
    width: int


@dataclass(frozen=True, slots=True)
class ColumnTypeFixedBytes(ColumnType):
    width: int




class ExportFormat(IntEnum):
    """Output archive or interchange format for `export()`.

    Members:
        PARQUET: Zstd-compressed Apache Parquet files in a destination directory.
        VORTEX: Single cold Vortex archive file (`.vortex`).
        FEATHER_STREAM: Single streaming Feather file (`.feathers`).
        FEATHER: Single Feather v2 random-access file (`.feather`).
    """
    PARQUET = 0
    VORTEX = 1
    FEATHER_STREAM = 2
    FEATHER = 3


class OrderPolicy(IntEnum):
    """Monotonicity policy enforced on each series' `key_column` during writes.

    Members:
        STRICT_INCREASING: Rejects the entire batch if any key is `<=` the previous key.
        NON_DECREASING: Allows equal keys (`>=`); rejects the batch on regression (`<`).
        DROP_DUPLICATE_OR_REGRESSED: Silently drops rows whose key is `<=` the series watermark.
    """
    STRICT_INCREASING = 0
    NON_DECREASING = 1
    DROP_DUPLICATE_OR_REGRESSED = 2


class PathKind(IntEnum):
    """Storage layout kind auto-detected by `inspect()` and `verify()`.

    Members:
        SINGLE_SEGMENT: A single `.rshd` segment file.
        SEGMENT_DIR: A flat directory containing `.rshd` segment files.
        DATASET: A partitioned dataset root (`active/` and/or `archive/`).
        IN_MEMORY: A volatile pure in-memory store with zero filesystem I/O.
    """
    SINGLE_SEGMENT = 0
    SEGMENT_DIR = 1
    DATASET = 2
    IN_MEMORY = 3



class Store:
    """Stateful unified handle exported via BoltFFI for continuous append, durability, and querying."""
    _handle: int

    def __init__(self) -> None: ...

    @classmethod
    def _from_handle(cls, handle: int) -> "Store": ...
    def __del__(self) -> None: ...
    @classmethod
    def open(cls, path: str, opts: StoreOptions) -> "Store":
        """Opens or creates a disk-backed store at `path`."""
    @classmethod
    def in_memory(cls, schema: SchemaDef, opts: StoreOptions) -> "Store":
        """Creates an isolated pure in-memory store with zero filesystem I/O."""
    def append_ipc(self, ipc_bytes: bytes, series: str | None, series_column: str | None, partition: str | None) -> WriteSummary:
        """Appends an Arrow IPC stream into this store."""
    def open_arrow_stream(self, opts: QueryOptions, out_stream_addr: int) -> None:
        """Opens a zero-copy Arrow C Stream over this store and writes it into `out_stream_addr`."""
    def flush(self) -> int:
        """Stage 2: Requests asynchronous OS writeback of dirty pages."""
    def checkpoint(self) -> int:
        """Stage 3: Commits durable checkpoints (fails fast in memory mode)."""
    def seal(self, partition: str | None) -> int:
        """Stage 4: Seals one partition (or all open writers when `partition` is `None`)."""
    def promote(self, partition: str | None, delete_source: bool, merge: str | None) -> PromoteSummary:
        """Promotes sealed `.rshd` segments to Zstd `.parquet`.

        Optional `merge` selects the built-in Parquet layout rule: `"none"`, `"symbol"`, or `"time"`.
        """
    def compact(self, partition: str | None) -> CompactSummary:
        """Compacts committed Parquet archives."""
    def export(self, dest: str, format: ExportFormat, opts: QueryOptions) -> ExportSummary:
        """Exports data from this store to `dest` in Parquet, Vortex, or Arrow IPC format."""
    def schema_ipc(self) -> bytes | None:
        """Returns the Arrow IPC-encoded schema bytes if known."""
    def partitions(self) -> list[str]:
        """Lists discovered partition labels."""
    def series(self, partition: str | None) -> list[str]:
        """Lists human-readable series labels."""
    def inspect(self) -> InspectReport:
        """Returns metadata report for this store."""
    def verify(self) -> VerifyReport:
        """Verifies integrity of on-disk artifacts."""
    def close(self) -> None:
        """Flushes and releases open writers/locks deterministically."""





def compact(root: str, partition: str | None) -> CompactSummary:
    """Compacts committed Parquet archives across one or all partitions."""
def export(src: str, dest: str, format: ExportFormat, opts: QueryOptions) -> ExportSummary:
    """Exports readable hot/cold data from `src` to `dest` in Parquet, Vortex, or Arrow IPC format."""
def inspect(path: str) -> InspectReport:
    """Inspects a `.rshd` file, directory, or dataset root."""
def open_arrow_stream(path: str, opts: QueryOptions, out_stream_addr: int) -> None:
    """Opens a zero-copy Arrow C Stream over `path` (single `.rshd`, directory, or dataset) and
    writes the initialized `FFI_ArrowArrayStream` into `out_stream_addr`.

    Intended strictly for BoltFFI language-binding glue (e.g. Python `ctypes.addressof`) where
    `out_stream_addr` points to a caller-allocated, properly aligned `FFI_ArrowArrayStream` slot.
    """
def promote(root: str, partition: str | None, delete_source: bool, merge: str | None) -> PromoteSummary:
    """Promotes sealed `.rshd` segments to Zstd `.parquet` across one or all partitions.

    Optional `merge` selects the built-in Parquet layout rule: `"none"`, `"symbol"`, or `"time"`.
    """
def promote_to(active_root: str, cold_root: str, partition: str | None, delete_source: bool, merge: str | None) -> PromoteSummary:
    """Promotes sealed `.rshd` segments from `active_root` directly into a separate `cold_root`.

    Optional `merge` selects the built-in Parquet layout rule: `"none"`, `"symbol"`, or `"time"`.
    """
def verify(path: str) -> VerifyReport:
    """Verifies integrity of `.rshd` segments and `.committed` Parquet manifests."""
def write_ipc(path: str, ipc_bytes: bytes, opts: WriteOptions) -> WriteSummary:
    """One-shot write of an Arrow IPC stream into a `.rshd` file or partitioned dataset root."""
