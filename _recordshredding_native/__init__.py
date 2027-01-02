from __future__ import annotations


from dataclasses import dataclass
from dataclasses import field as _boltffi_field



from enum import IntEnum





import struct



import sys
from uuid import UUID as _UUID
from pathlib import Path

from . import _native


def _shared_library_filename() -> str:
    if sys.platform == "win32":
        return "recordshredding_ffi.dll"
    if sys.platform == "darwin":
        return "librecordshredding_ffi.dylib"
    return "librecordshredding_ffi.so"


_native._initialize_loader(str(Path(__file__).resolve().with_name(_shared_library_filename())))



_BOLTFFI_STRUCT_I8 = struct.Struct("<b")
_BOLTFFI_STRUCT_U8 = struct.Struct("<B")
_BOLTFFI_STRUCT_I16 = struct.Struct("<h")
_BOLTFFI_STRUCT_U16 = struct.Struct("<H")
_BOLTFFI_STRUCT_I32 = struct.Struct("<i")
_BOLTFFI_STRUCT_U32 = struct.Struct("<I")
_BOLTFFI_STRUCT_I64 = struct.Struct("<q")
_BOLTFFI_STRUCT_U64 = struct.Struct("<Q")
_BOLTFFI_STRUCT_F32 = struct.Struct("<f")
_BOLTFFI_STRUCT_F64 = struct.Struct("<d")

_BOLTFFI_UNPACK_I8 = _BOLTFFI_STRUCT_I8.unpack_from
_BOLTFFI_UNPACK_I16 = _BOLTFFI_STRUCT_I16.unpack_from
_BOLTFFI_UNPACK_U16 = _BOLTFFI_STRUCT_U16.unpack_from
_BOLTFFI_UNPACK_I32 = _BOLTFFI_STRUCT_I32.unpack_from
_BOLTFFI_UNPACK_U32 = _BOLTFFI_STRUCT_U32.unpack_from
_BOLTFFI_UNPACK_I64 = _BOLTFFI_STRUCT_I64.unpack_from
_BOLTFFI_UNPACK_U64 = _BOLTFFI_STRUCT_U64.unpack_from
_BOLTFFI_UNPACK_F32 = _BOLTFFI_STRUCT_F32.unpack_from
_BOLTFFI_UNPACK_F64 = _BOLTFFI_STRUCT_F64.unpack_from


def _boltffi_u32(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U32.pack(int(value))


def _boltffi_wire_bool(value: bool) -> bytes:
    return b"\x01" if value else b"\x00"


def _boltffi_wire_i8(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I8.pack(int(value))


def _boltffi_wire_u8(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U8.pack(int(value))


def _boltffi_wire_i16(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I16.pack(int(value))


def _boltffi_wire_u16(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U16.pack(int(value))


def _boltffi_wire_i32(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I32.pack(int(value))


def _boltffi_wire_u32(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U32.pack(int(value))


def _boltffi_wire_i64(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I64.pack(int(value))


def _boltffi_wire_u64(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U64.pack(int(value))


def _boltffi_wire_isize(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I64.pack(int(value))


def _boltffi_wire_usize(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U64.pack(int(value))


def _boltffi_wire_f32(value: float) -> bytes:
    return _BOLTFFI_STRUCT_F32.pack(float(value))


def _boltffi_wire_f64(value: float) -> bytes:
    return _BOLTFFI_STRUCT_F64.pack(float(value))


def _boltffi_wire_string(value: str) -> bytes:
    payload = value.encode("utf-8")
    return _boltffi_u32(len(payload)) + payload


def _boltffi_wire_bytes(value: bytes) -> bytes:
    payload = bytes(value)
    return _boltffi_u32(len(payload)) + payload


def _boltffi_split_duration(value: float) -> tuple[int, int]:
    total = float(value)
    if total < 0:
        raise ValueError("duration must be non-negative")
    seconds = int(total)
    nanos = round((total - seconds) * 1_000_000_000)
    if nanos == 1_000_000_000:
        return seconds + 1, 0
    return seconds, nanos


def _boltffi_split_system_time(value: float) -> tuple[int, int]:
    total = float(value)
    seconds = int(total // 1)
    nanos = round((total - seconds) * 1_000_000_000)
    if nanos == 1_000_000_000:
        return seconds + 1, 0
    return seconds, nanos


def _boltffi_wire_duration(value: float) -> bytes:
    seconds, nanos = _boltffi_split_duration(value)
    return seconds.to_bytes(8, "little", signed=False) + nanos.to_bytes(4, "little", signed=False)


def _boltffi_wire_system_time(value: float) -> bytes:
    seconds, nanos = _boltffi_split_system_time(value)
    return seconds.to_bytes(8, "little", signed=True) + nanos.to_bytes(4, "little", signed=False)


def _boltffi_wire_uuid(value: _UUID | str) -> bytes:
    raw = _UUID(str(value)).bytes
    high = int.from_bytes(raw[:8], "big")
    low = int.from_bytes(raw[8:], "big")
    return high.to_bytes(8, "little", signed=False) + low.to_bytes(8, "little", signed=False)


def _boltffi_wire_url(value: str) -> bytes:
    return _boltffi_wire_string(str(value))


def _boltffi_wire_optional(value, encode) -> bytes:
    if value is None:
        return b"\x00"
    return b"\x01" + encode(value)


def _boltffi_wire_result(value, encode_ok, encode_err) -> bytes:
    ok, payload = value
    if ok:
        return b"\x00" + encode_ok(payload)
    return b"\x01" + encode_err(payload)


def _boltffi_wire_sequence(value, count, encode) -> bytes:
    items = list(value)
    if len(items) != count:
        raise ValueError("invalid BoltFFI sequence count")
    return _boltffi_u32(count) + b"".join(encode(item) for item in items)


def _boltffi_wire_map(value, encode_key, encode_value) -> bytes:
    items = list(value.items())
    return _boltffi_u32(len(items)) + b"".join(
        encode_key(key) + encode_value(item) for key, item in items
    )


def _boltffi_enum_value(value, enum_type, enum_name: str) -> int:
    if not isinstance(value, enum_type):
        raise TypeError(f"expected {enum_name}")
    return int(value)


def _boltffi_error_exception(error):
    for error_type in type(error).__mro__:
        exception_type = globals().get(f"{error_type.__name__}Exception")
        if exception_type is not None:
            return exception_type(error)
    return RuntimeError(error)


def _boltffi_call(error_decoder, call):
    try:
        return call()
    except RuntimeError as error:
        if error.args and isinstance(error.args[0], bytes):
            raise _boltffi_error_exception(error_decoder(error.args[0])) from error
        raise


class _BoltFfiWireReader:
    __slots__ = ("_data", "_offset")

    def __init__(self, data: bytes) -> None:
        self._data = data
        self._offset = 0

    def finish(self) -> None:
        if self._offset != len(self._data):
            raise ValueError("trailing BoltFFI wire bytes")

    def read(self, count: int) -> bytes:
        offset = self._offset
        end = offset + count
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        return self._data[offset:end]

    def bool(self) -> bool:
        value = self.u8()
        if value > 1:
            raise ValueError("invalid BoltFFI bool")
        return value == 1

    def i8(self) -> int:
        offset = self._offset
        self._offset = offset + 1
        return _BOLTFFI_UNPACK_I8(self._data, offset)[0]

    def u8(self) -> int:
        offset = self._offset
        if offset >= len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = offset + 1
        return self._data[offset]

    def i16(self) -> int:
        offset = self._offset
        self._offset = offset + 2
        return _BOLTFFI_UNPACK_I16(self._data, offset)[0]

    def u16(self) -> int:
        offset = self._offset
        self._offset = offset + 2
        return _BOLTFFI_UNPACK_U16(self._data, offset)[0]

    def i32(self) -> int:
        offset = self._offset
        self._offset = offset + 4
        return _BOLTFFI_UNPACK_I32(self._data, offset)[0]

    def u32(self) -> int:
        offset = self._offset
        self._offset = offset + 4
        return _BOLTFFI_UNPACK_U32(self._data, offset)[0]

    def i64(self) -> int:
        offset = self._offset
        self._offset = offset + 8
        return _BOLTFFI_UNPACK_I64(self._data, offset)[0]

    def u64(self) -> int:
        offset = self._offset
        self._offset = offset + 8
        return _BOLTFFI_UNPACK_U64(self._data, offset)[0]

    def isize(self) -> int:
        return self.i64()

    def usize(self) -> int:
        return self.u64()

    def f32(self) -> float:
        offset = self._offset
        self._offset = offset + 4
        return _BOLTFFI_UNPACK_F32(self._data, offset)[0]

    def f64(self) -> float:
        offset = self._offset
        self._offset = offset + 8
        return _BOLTFFI_UNPACK_F64(self._data, offset)[0]

    def string(self) -> str:
        count = self.u32()
        offset = self._offset
        end = offset + count
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        return str(memoryview(self._data)[offset:end], "utf-8")

    def bytes(self) -> bytes:
        return self.read(self.u32())

    def fixed(self, layout) -> tuple:
        offset = self._offset
        self._offset = offset + layout.size
        return layout.unpack_from(self._data, offset)

    def fixed_sequence(self, layout, factory) -> list:
        count = self.u32()
        offset = self._offset
        end = offset + count * layout.size
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        window = memoryview(self._data)[offset:end]
        return [factory(*values) for values in layout.iter_unpack(window)]

    def enum_sequence(self, layout, enum_type) -> list:
        count = self.u32()
        offset = self._offset
        end = offset + count * layout.size
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        window = memoryview(self._data)[offset:end]
        members = enum_type._value2member_map_
        try:
            return [members[value] for (value,) in layout.iter_unpack(window)]
        except KeyError as error:
            raise ValueError(f"invalid {enum_type.__name__} value") from error

    def duration(self) -> float:
        return self.u64() + self.u32() / 1_000_000_000

    def system_time(self) -> float:
        return self.i64() + self.u32() / 1_000_000_000

    def uuid(self) -> _UUID:
        high = self.u64().to_bytes(8, "big", signed=False)
        low = self.u64().to_bytes(8, "big", signed=False)
        return _UUID(bytes=high + low)

    def url(self) -> str:
        return self.string()

    def optional(self, decode):
        tag = self.u8()
        if tag == 0:
            return None
        if tag == 1:
            return decode()
        raise ValueError("invalid BoltFFI option tag")

    def result(self, decode_ok, decode_err):
        tag = self.u8()
        if tag == 0:
            return (True, decode_ok())
        if tag == 1:
            return (False, decode_err())
        raise ValueError("invalid BoltFFI result tag")

    def sequence(self, decode) -> list:
        return [decode() for _ in range(self.u32())]

    def map(self, decode_key, decode_value) -> dict:
        return {decode_key(): decode_value() for _ in range(self.u32())}


def _boltffi_read_wire(data: bytes, decode):
    reader = _BoltFfiWireReader(data)
    try:
        value = decode(reader)
    except struct.error as error:
        raise ValueError("truncated BoltFFI wire bytes") from error
    reader.finish()
    return value



def _boltffi_read_d4a279f0b66ffdf1(data: bytes):
    return _boltffi_read_wire(data, lambda reader: FfiError._boltffi_from_reader(reader))


_native._register_wire_codec("read_d4a279f0b66ffdf1", _boltffi_read_d4a279f0b66ffdf1)


def _boltffi_read_d477da33681de279(data: bytes):
    return _boltffi_read_wire(data, lambda reader: WriteSummary._boltffi_from_reader(reader))


_native._register_wire_codec("read_d477da33681de279", _boltffi_read_d477da33681de279)


def _boltffi_read_94828222bbb26957(data: bytes):
    return _boltffi_read_wire(data, lambda reader: PromoteSummary._boltffi_from_reader(reader))


_native._register_wire_codec("read_94828222bbb26957", _boltffi_read_94828222bbb26957)


def _boltffi_read_1497d20162db7713(data: bytes):
    return _boltffi_read_wire(data, lambda reader: CompactSummary._boltffi_from_reader(reader))


_native._register_wire_codec("read_1497d20162db7713", _boltffi_read_1497d20162db7713)


def _boltffi_read_34a7cde8603a4160(data: bytes):
    return _boltffi_read_wire(data, lambda reader: ExportSummary._boltffi_from_reader(reader))


_native._register_wire_codec("read_34a7cde8603a4160", _boltffi_read_34a7cde8603a4160)


def _boltffi_read_bf04f784f44bd44e(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.optional(lambda: reader.bytes()))


_native._register_wire_codec("read_bf04f784f44bd44e", _boltffi_read_bf04f784f44bd44e)


def _boltffi_read_88fe13077020b58c(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.sequence(lambda: reader.string()))


_native._register_wire_codec("read_88fe13077020b58c", _boltffi_read_88fe13077020b58c)


def _boltffi_read_f487d61a657cacc6(data: bytes):
    return _boltffi_read_wire(data, lambda reader: InspectReport._boltffi_from_reader(reader))


_native._register_wire_codec("read_f487d61a657cacc6", _boltffi_read_f487d61a657cacc6)


def _boltffi_read_146d324414895b9b(data: bytes):
    return _boltffi_read_wire(data, lambda reader: VerifyReport._boltffi_from_reader(reader))


_native._register_wire_codec("read_146d324414895b9b", _boltffi_read_146d324414895b9b)



def _boltffi_write_766cdeb069dd2b0a(path) -> bytes:
    return _boltffi_wire_string(path)


_native._register_wire_codec("write_766cdeb069dd2b0a", _boltffi_write_766cdeb069dd2b0a)


def _boltffi_write_63716b68152377a3(opts) -> bytes:
    return opts._boltffi_wire()


_native._register_wire_codec("write_63716b68152377a3", _boltffi_write_63716b68152377a3)


def _boltffi_write_c728f7073c4c0cbb(schema) -> bytes:
    return schema._boltffi_wire()


_native._register_wire_codec("write_c728f7073c4c0cbb", _boltffi_write_c728f7073c4c0cbb)


def _boltffi_write_6864fe2eb04c3198(ipc_bytes) -> bytes:
    return _boltffi_wire_bytes(ipc_bytes)


_native._register_wire_codec("write_6864fe2eb04c3198", _boltffi_write_6864fe2eb04c3198)


def _boltffi_write_89aca480c90b0a92(series) -> bytes:
    return _boltffi_wire_optional(series, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))


_native._register_wire_codec("write_89aca480c90b0a92", _boltffi_write_89aca480c90b0a92)


def _boltffi_write_56f743bb72494280(series_column) -> bytes:
    return _boltffi_wire_optional(series_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))


_native._register_wire_codec("write_56f743bb72494280", _boltffi_write_56f743bb72494280)


def _boltffi_write_0f82c04ba3dc758d(partition) -> bytes:
    return _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))


_native._register_wire_codec("write_0f82c04ba3dc758d", _boltffi_write_0f82c04ba3dc758d)


def _boltffi_write_a33c23bb733cd54d(opts) -> bytes:
    return opts._boltffi_wire()


_native._register_wire_codec("write_a33c23bb733cd54d", _boltffi_write_a33c23bb733cd54d)


def _boltffi_write_d6391a467412b407(merge) -> bytes:
    return _boltffi_wire_optional(merge, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))


_native._register_wire_codec("write_d6391a467412b407", _boltffi_write_d6391a467412b407)


def _boltffi_write_14d497de296cd35f(dest) -> bytes:
    return _boltffi_wire_string(dest)


_native._register_wire_codec("write_14d497de296cd35f", _boltffi_write_14d497de296cd35f)


def _boltffi_write_bd581b48d2a2b3cf(root) -> bytes:
    return _boltffi_wire_string(root)


_native._register_wire_codec("write_bd581b48d2a2b3cf", _boltffi_write_bd581b48d2a2b3cf)


def _boltffi_write_ec85588a25eeec83(src) -> bytes:
    return _boltffi_wire_string(src)


_native._register_wire_codec("write_ec85588a25eeec83", _boltffi_write_ec85588a25eeec83)


def _boltffi_write_d8f28f61165f7a07(active_root) -> bytes:
    return _boltffi_wire_string(active_root)


_native._register_wire_codec("write_d8f28f61165f7a07", _boltffi_write_d8f28f61165f7a07)


def _boltffi_write_1c9b368b26c235c7(cold_root) -> bytes:
    return _boltffi_wire_string(cold_root)


_native._register_wire_codec("write_1c9b368b26c235c7", _boltffi_write_1c9b368b26c235c7)


def _boltffi_write_237c135768b7fe81(opts) -> bytes:
    return opts._boltffi_wire()


_native._register_wire_codec("write_237c135768b7fe81", _boltffi_write_237c135768b7fe81)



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
    __slots__ = ()

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "ColumnType":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "ColumnType":
        tag = reader.u32()
        if tag == 0:
            return ColumnTypeBool._boltffi_from_reader_payload(reader)
        if tag == 1:
            return ColumnTypeInt8._boltffi_from_reader_payload(reader)
        if tag == 2:
            return ColumnTypeInt16._boltffi_from_reader_payload(reader)
        if tag == 3:
            return ColumnTypeInt32._boltffi_from_reader_payload(reader)
        if tag == 4:
            return ColumnTypeInt64._boltffi_from_reader_payload(reader)
        if tag == 5:
            return ColumnTypeInt128._boltffi_from_reader_payload(reader)
        if tag == 6:
            return ColumnTypeUInt8._boltffi_from_reader_payload(reader)
        if tag == 7:
            return ColumnTypeUInt16._boltffi_from_reader_payload(reader)
        if tag == 8:
            return ColumnTypeUInt32._boltffi_from_reader_payload(reader)
        if tag == 9:
            return ColumnTypeUInt64._boltffi_from_reader_payload(reader)
        if tag == 10:
            return ColumnTypeFloat32._boltffi_from_reader_payload(reader)
        if tag == 11:
            return ColumnTypeFloat64._boltffi_from_reader_payload(reader)
        if tag == 12:
            return ColumnTypeFixedStr._boltffi_from_reader_payload(reader)
        if tag == 13:
            return ColumnTypeFixedBytes._boltffi_from_reader_payload(reader)
        raise ValueError("invalid ColumnType tag")


@dataclass(frozen=True, slots=True)
class ColumnTypeBool(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(0)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeBool":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeInt8(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(1)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeInt8":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeInt16(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(2)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeInt16":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeInt32(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(3)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeInt32":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeInt64(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(4)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeInt64":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeInt128(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(5)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeInt128":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt8(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(6)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeUInt8":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt16(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(7)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeUInt16":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt32(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(8)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeUInt32":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeUInt64(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(9)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeUInt64":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeFloat32(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(10)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeFloat32":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeFloat64(ColumnType):
    pass

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(11)

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeFloat64":
        return cls()


@dataclass(frozen=True, slots=True)
class ColumnTypeFixedStr(ColumnType):
    width: int

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(12) + b"".join((
            _boltffi_wire_u16(self.width),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeFixedStr":
        return cls(
            width=reader.u16(),
        )


@dataclass(frozen=True, slots=True)
class ColumnTypeFixedBytes(ColumnType):
    width: int

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(13) + b"".join((
            _boltffi_wire_u16(self.width),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "ColumnTypeFixedBytes":
        return cls(
            width=reader.u16(),
        )



_native._register_column_type(ColumnType)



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

_native._register_export_format(ExportFormat)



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

_native._register_order_policy(OrderPolicy)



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

_native._register_path_kind(PathKind)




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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.name),
            self.col_type._boltffi_wire(),
            _boltffi_wire_bool(self.nullable),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "ColumnDef":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "ColumnDef":
        return cls(
            name=reader.string(),
            col_type=ColumnType._boltffi_from_reader(reader),
            nullable=reader.bool(),
        )


_native._register_column_def(ColumnDef)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_sequence(self.merged_segment_ids, len(self.merged_segment_ids), lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_u32(self.output_segment_id),
            _boltffi_wire_u64(self.total_rows),
            _boltffi_wire_u64(self.parquet_files),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "CompactSummary":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "CompactSummary":
        return cls(
            merged_segment_ids=reader.sequence(lambda: reader.u32()),
            output_segment_id=reader.u32(),
            total_rows=reader.u64(),
            parquet_files=reader.u64(),
        )


_native._register_compact_summary(CompactSummary)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.format),
            _boltffi_wire_string(self.destination),
            _boltffi_wire_u64(self.total_rows),
            _boltffi_wire_u64(self.files_written),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "ExportSummary":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "ExportSummary":
        return cls(
            format=reader.string(),
            destination=reader.string(),
            total_rows=reader.u64(),
            files_written=reader.u64(),
        )


_native._register_export_summary(ExportSummary)



@dataclass(frozen=True, slots=True)
class FfiError:
    """Error raised when a storage, schema, query, or durability operation fails.

    Attributes:
        message: Human-readable error description.
    """
    message: str

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.message),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "FfiError":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "FfiError":
        return cls(
            message=reader.string(),
        )


_native._register_ffi_error(FfiError)


class FfiErrorException(RuntimeError):
    __slots__ = ("error",)

    def __init__(self, error: FfiError) -> None:
        self.error = error
        super().__init__(error)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_i32(_boltffi_enum_value(self.kind, PathKind, "PathKind")),
            _boltffi_wire_optional(self.schema, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
            _boltffi_wire_sequence(self.partitions, len(self.partitions), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_u64(self.series_count),
            _boltffi_wire_u64(self.hot_segments),
            _boltffi_wire_u64(self.cold_segments),
            _boltffi_wire_u64(self.total_rows),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "InspectReport":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "InspectReport":
        return cls(
            kind=PathKind(reader.i32()),
            schema=reader.optional(lambda: SchemaDef._boltffi_from_reader(reader)),
            partitions=reader.sequence(lambda: reader.string()),
            series_count=reader.u64(),
            hot_segments=reader.u64(),
            cold_segments=reader.u64(),
            total_rows=reader.u64(),
        )


_native._register_inspect_report(InspectReport)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_sequence(self.segment_ids, len(self.segment_ids), lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_u64(self.series_count),
            _boltffi_wire_u64(self.total_rows),
            _boltffi_wire_u64(self.parquet_files),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "PromoteSummary":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "PromoteSummary":
        return cls(
            segment_ids=reader.sequence(lambda: reader.u32()),
            series_count=reader.u64(),
            total_rows=reader.u64(),
            parquet_files=reader.u64(),
        )


_native._register_promote_summary(PromoteSummary)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_optional(self.columns, lambda __boltffi_value_0: _boltffi_wire_sequence(__boltffi_value_0, len(__boltffi_value_0), lambda __boltffi_value_1: _boltffi_wire_string(__boltffi_value_1))),
            _boltffi_wire_optional(self.partitions, lambda __boltffi_value_0: _boltffi_wire_sequence(__boltffi_value_0, len(__boltffi_value_0), lambda __boltffi_value_1: _boltffi_wire_string(__boltffi_value_1))),
            _boltffi_wire_optional(self.series, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_optional(self.start_key, lambda __boltffi_value_0: _boltffi_wire_i64(__boltffi_value_0)),
            _boltffi_wire_optional(self.end_key, lambda __boltffi_value_0: _boltffi_wire_i64(__boltffi_value_0)),
            _boltffi_wire_bool(self.convert_fixed_str_to_utf8),
            _boltffi_wire_optional(self.partition_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_optional(self.series_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_sequence(self.read_only_tiers, len(self.read_only_tiers), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_bool(self.ignore_unavailable_tiers),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "QueryOptions":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "QueryOptions":
        return cls(
            columns=reader.optional(lambda: reader.sequence(lambda: reader.string())),
            partitions=reader.optional(lambda: reader.sequence(lambda: reader.string())),
            series=reader.optional(lambda: reader.string()),
            start_key=reader.optional(lambda: reader.i64()),
            end_key=reader.optional(lambda: reader.i64()),
            convert_fixed_str_to_utf8=reader.bool(),
            partition_column=reader.optional(lambda: reader.string()),
            series_column=reader.optional(lambda: reader.string()),
            read_only_tiers=reader.sequence(lambda: reader.string()),
            ignore_unavailable_tiers=reader.bool(),
        )


_native._register_query_options(QueryOptions)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_sequence(self.columns, len(self.columns), lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
            _boltffi_wire_optional(self.key_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "SchemaDef":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "SchemaDef":
        return cls(
            columns=reader.sequence(lambda: ColumnDef._boltffi_from_reader(reader)),
            key_column=reader.optional(lambda: reader.string()),
        )


_native._register_schema_def(SchemaDef)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_optional(self.schema, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
            _boltffi_wire_i32(_boltffi_enum_value(self.policy, OrderPolicy, "OrderPolicy")),
            _boltffi_wire_u16(self.default_str_width),
            _boltffi_wire_optional(self.page_rows, lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_optional(self.max_series, lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_optional(self.max_pages, lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_optional(self.cold_root, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_sequence(self.read_only_tiers, len(self.read_only_tiers), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_bool(self.ignore_unavailable_tiers),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "StoreOptions":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "StoreOptions":
        return cls(
            schema=reader.optional(lambda: SchemaDef._boltffi_from_reader(reader)),
            policy=OrderPolicy(reader.i32()),
            default_str_width=reader.u16(),
            page_rows=reader.optional(lambda: reader.u32()),
            max_series=reader.optional(lambda: reader.u32()),
            max_pages=reader.optional(lambda: reader.u32()),
            cold_root=reader.optional(lambda: reader.string()),
            read_only_tiers=reader.sequence(lambda: reader.string()),
            ignore_unavailable_tiers=reader.bool(),
        )


_native._register_store_options(StoreOptions)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_bool(self.ok),
            _boltffi_wire_i32(_boltffi_enum_value(self.kind, PathKind, "PathKind")),
            _boltffi_wire_u64(self.segments_checked),
            _boltffi_wire_u64(self.manifests_checked),
            _boltffi_wire_sequence(self.errors, len(self.errors), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "VerifyReport":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "VerifyReport":
        return cls(
            ok=reader.bool(),
            kind=PathKind(reader.i32()),
            segments_checked=reader.u64(),
            manifests_checked=reader.u64(),
            errors=reader.sequence(lambda: reader.string()),
        )


_native._register_verify_report(VerifyReport)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_optional(self.key_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_optional(self.series, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_optional(self.series_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_optional(self.partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_optional(self.schema, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
            _boltffi_wire_i32(_boltffi_enum_value(self.policy, OrderPolicy, "OrderPolicy")),
            _boltffi_wire_u16(self.default_str_width),
            _boltffi_wire_bool(self.seal),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "WriteOptions":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "WriteOptions":
        return cls(
            key_column=reader.optional(lambda: reader.string()),
            series=reader.optional(lambda: reader.string()),
            series_column=reader.optional(lambda: reader.string()),
            partition=reader.optional(lambda: reader.string()),
            schema=reader.optional(lambda: SchemaDef._boltffi_from_reader(reader)),
            policy=OrderPolicy(reader.i32()),
            default_str_width=reader.u16(),
            seal=reader.bool(),
        )


_native._register_write_options(WriteOptions)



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

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_u64(self.rows_written),
            _boltffi_wire_u64(self.series_written),
            _boltffi_wire_string(self.partition),
            _boltffi_wire_bool(self.sealed),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "WriteSummary":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "WriteSummary":
        return cls(
            rows_written=reader.u64(),
            series_written=reader.u64(),
            partition=reader.string(),
            sealed=reader.bool(),
        )


_native._register_write_summary(WriteSummary)




class Store:
    """Stateful unified handle exported via BoltFFI for continuous append, durability, and querying."""
    __slots__ = ("_handle",)


    def __init__(self) -> None:
        raise TypeError("Store cannot be constructed directly")


    @classmethod
    def _from_handle(cls, handle: int) -> "Store":
        value = cls.__new__(cls)
        value._handle = handle
        return value

    def __del__(self) -> None:
        handle = getattr(self, "_handle", None)
        if handle is not None:
            self._handle = None
            _native._boltffi_store_release(handle)

    @classmethod
    def open(cls, path: str, opts: StoreOptions) -> "Store":
        """Opens or creates a disk-backed store at `path`."""
        return Store._from_handle(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_open(path, opts._boltffi_wire())))

    @classmethod
    def in_memory(cls, schema: SchemaDef, opts: StoreOptions) -> "Store":
        """Creates an isolated pure in-memory store with zero filesystem I/O."""
        return Store._from_handle(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_in_memory(schema._boltffi_wire(), opts._boltffi_wire())))

    def append_ipc(self, ipc_bytes: bytes, series: str | None, series_column: str | None, partition: str | None) -> WriteSummary:
        """Appends an Arrow IPC stream into this store."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_append_ipc(self, ipc_bytes, _boltffi_wire_optional(series, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)), _boltffi_wire_optional(series_column, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)), _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))

    def open_arrow_stream(self, opts: QueryOptions, out_stream_addr: int) -> None:
        """Opens a zero-copy Arrow C Stream over this store and writes it into `out_stream_addr`."""
        _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_open_arrow_stream(self, opts._boltffi_wire(), out_stream_addr))

    def flush(self) -> int:
        """Stage 2: Requests asynchronous OS writeback of dirty pages."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_flush(self))

    def checkpoint(self) -> int:
        """Stage 3: Commits durable checkpoints (fails fast in memory mode)."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_checkpoint(self))

    def seal(self, partition: str | None) -> int:
        """Stage 4: Seals one partition (or all open writers when `partition` is `None`)."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_seal(self, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))

    def promote(self, partition: str | None, delete_source: bool, merge: str | None) -> PromoteSummary:
        """Promotes sealed `.rshd` segments to Zstd `.parquet`.

        Optional `merge` selects the built-in Parquet layout rule: `"none"`, `"symbol"`, or `"time"`.
        """
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_promote(self, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)), delete_source, _boltffi_wire_optional(merge, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))

    def compact(self, partition: str | None) -> CompactSummary:
        """Compacts committed Parquet archives."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_compact(self, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))

    def export(self, dest: str, format: ExportFormat, opts: QueryOptions) -> ExportSummary:
        """Exports data from this store to `dest` in Parquet, Vortex, or Arrow IPC format."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_export(self, dest, format, opts._boltffi_wire()))

    def schema_ipc(self) -> bytes | None:
        """Returns the Arrow IPC-encoded schema bytes if known."""
        return _boltffi_read_wire(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_schema_ipc(self)), lambda reader: reader.optional(lambda: reader.bytes()))

    def partitions(self) -> list[str]:
        """Lists discovered partition labels."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_partitions(self))

    def series(self, partition: str | None) -> list[str]:
        """Lists human-readable series labels."""
        return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_series(self, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))

    def inspect(self) -> InspectReport:
        """Returns metadata report for this store."""
        return _boltffi_read_wire(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_inspect(self)), lambda reader: InspectReport._boltffi_from_reader(reader))

    def verify(self) -> VerifyReport:
        """Verifies integrity of on-disk artifacts."""
        return _boltffi_read_wire(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_verify(self)), lambda reader: VerifyReport._boltffi_from_reader(reader))

    def close(self) -> None:
        """Flushes and releases open writers/locks deterministically."""
        _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native._boltffi_store_close(self))







def compact(root: str, partition: str | None) -> CompactSummary:
    """Compacts committed Parquet archives across one or all partitions."""
    return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.compact(root, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))
def export(src: str, dest: str, format: ExportFormat, opts: QueryOptions) -> ExportSummary:
    """Exports readable hot/cold data from `src` to `dest` in Parquet, Vortex, or Arrow IPC format."""
    return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.export(src, dest, format, opts._boltffi_wire()))
def inspect(path: str) -> InspectReport:
    """Inspects a `.rshd` file, directory, or dataset root."""
    return _boltffi_read_wire(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.inspect(path)), lambda reader: InspectReport._boltffi_from_reader(reader))
def open_arrow_stream(path: str, opts: QueryOptions, out_stream_addr: int) -> None:
    """Opens a zero-copy Arrow C Stream over `path` (single `.rshd`, directory, or dataset) and
    writes the initialized `FFI_ArrowArrayStream` into `out_stream_addr`.

    Intended strictly for BoltFFI language-binding glue (e.g. Python `ctypes.addressof`) where
    `out_stream_addr` points to a caller-allocated, properly aligned `FFI_ArrowArrayStream` slot.
    """
    _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.open_arrow_stream(path, opts._boltffi_wire(), out_stream_addr))
def promote(root: str, partition: str | None, delete_source: bool, merge: str | None) -> PromoteSummary:
    """Promotes sealed `.rshd` segments to Zstd `.parquet` across one or all partitions.

    Optional `merge` selects the built-in Parquet layout rule: `"none"`, `"symbol"`, or `"time"`.
    """
    return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.promote(root, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)), delete_source, _boltffi_wire_optional(merge, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))
def promote_to(active_root: str, cold_root: str, partition: str | None, delete_source: bool, merge: str | None) -> PromoteSummary:
    """Promotes sealed `.rshd` segments from `active_root` directly into a separate `cold_root`.

    Optional `merge` selects the built-in Parquet layout rule: `"none"`, `"symbol"`, or `"time"`.
    """
    return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.promote_to(active_root, cold_root, _boltffi_wire_optional(partition, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)), delete_source, _boltffi_wire_optional(merge, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0))))
def verify(path: str) -> VerifyReport:
    """Verifies integrity of `.rshd` segments and `.committed` Parquet manifests."""
    return _boltffi_read_wire(_boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.verify(path)), lambda reader: VerifyReport._boltffi_from_reader(reader))
def write_ipc(path: str, ipc_bytes: bytes, opts: WriteOptions) -> WriteSummary:
    """One-shot write of an Arrow IPC stream into a `.rshd` file or partitioned dataset root."""
    return _boltffi_call(_boltffi_read_d4a279f0b66ffdf1, lambda: _native.write_ipc(path, ipc_bytes, opts._boltffi_wire()))

MODULE_NAME = "_recordshredding_native"
PACKAGE_NAME = "recordshredding_ffi"
PACKAGE_VERSION = "0.3.0"

__all__ = [
    "MODULE_NAME",
    "PACKAGE_NAME",
    "PACKAGE_VERSION",
    "ColumnDef",
    "CompactSummary",
    "ExportSummary",
    "FfiError",
    "FfiErrorException",
    "InspectReport",
    "PromoteSummary",
    "QueryOptions",
    "SchemaDef",
    "StoreOptions",
    "VerifyReport",
    "WriteOptions",
    "WriteSummary",
    "ColumnType",
    "ColumnTypeBool",
    "ColumnTypeInt8",
    "ColumnTypeInt16",
    "ColumnTypeInt32",
    "ColumnTypeInt64",
    "ColumnTypeInt128",
    "ColumnTypeUInt8",
    "ColumnTypeUInt16",
    "ColumnTypeUInt32",
    "ColumnTypeUInt64",
    "ColumnTypeFloat32",
    "ColumnTypeFloat64",
    "ColumnTypeFixedStr",
    "ColumnTypeFixedBytes",
    "ExportFormat",
    "OrderPolicy",
    "PathKind",
    "Store",
    "compact",
    "export",
    "inspect",
    "open_arrow_stream",
    "promote",
    "promote_to",
    "verify",
    "write_ipc",
]
