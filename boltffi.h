#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#if defined(_MSC_VER)
#include <intrin.h>
#elif !defined(__cplusplus)
#include <stdatomic.h>
#endif

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    int32_t code;
} FfiStatus;

#ifdef __cplusplus
static inline FfiStatus boltffi_status_from_code(int32_t code) {
    FfiStatus status = { code };
    return status;
}
#define FFI_STATUS_OK boltffi_status_from_code(0)
#define FFI_STATUS_NULL_POINTER boltffi_status_from_code(1)
#define FFI_STATUS_BUFFER_TOO_SMALL boltffi_status_from_code(2)
#define FFI_STATUS_INVALID_ARG boltffi_status_from_code(3)
#define FFI_STATUS_CANCELLED boltffi_status_from_code(4)
#define FFI_STATUS_INTERNAL_ERROR boltffi_status_from_code(100)
#else
#define FFI_STATUS_OK ((FfiStatus){0})
#define FFI_STATUS_NULL_POINTER ((FfiStatus){1})
#define FFI_STATUS_BUFFER_TOO_SMALL ((FfiStatus){2})
#define FFI_STATUS_INVALID_ARG ((FfiStatus){3})
#define FFI_STATUS_CANCELLED ((FfiStatus){4})
#define FFI_STATUS_INTERNAL_ERROR ((FfiStatus){100})
#endif

typedef struct {
    uint8_t *ptr;
    uintptr_t len;
    uintptr_t cap;
    uintptr_t align;
} FfiBuf_u8;

typedef struct {
    uint8_t *ptr;
    uintptr_t len;
    uintptr_t cap;
} FfiString;

typedef struct {
    FfiString message;
} FfiError;

typedef struct {
    const uint8_t *ptr;
    uintptr_t len;
} FfiSpan;

typedef const void *RustFutureHandle;
typedef int8_t StreamPollResult;
typedef int32_t WaitResult;
typedef void (*RustFutureContinuationCallback)(uint64_t callback_data, int8_t poll_result);
typedef void (*StreamContinuationCallback)(uint64_t callback_data, StreamPollResult result);

#if defined(_MSC_VER)
static inline bool boltffi_atomic_u8_cas(uint8_t *state, uint8_t expected, uint8_t desired) {
    return _InterlockedCompareExchange8((volatile char *)state, (char)desired, (char)expected) == (char)expected;
}

static inline uint64_t boltffi_atomic_u64_exchange(uint64_t *slot, uint64_t value) {
    return (uint64_t)_InterlockedExchange64((volatile __int64 *)slot, (__int64)value);
}

static inline bool boltffi_atomic_u64_cas(uint64_t *slot, uint64_t expected, uint64_t desired) {
    return (uint64_t)_InterlockedCompareExchange64((volatile __int64 *)slot, (__int64)desired, (__int64)expected) == expected;
}

static inline uint64_t boltffi_atomic_u64_load(uint64_t *slot) {
    return (uint64_t)_InterlockedCompareExchange64((volatile __int64 *)slot, 0, 0);
}
#elif defined(__cplusplus) && (defined(__clang__) || defined(__GNUC__))
static inline bool boltffi_atomic_u8_cas(uint8_t *state, uint8_t expected, uint8_t desired) {
    return __atomic_compare_exchange_n(state, &expected, desired, false, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE);
}

static inline uint64_t boltffi_atomic_u64_exchange(uint64_t *slot, uint64_t value) {
    return __atomic_exchange_n(slot, value, __ATOMIC_ACQ_REL);
}

static inline bool boltffi_atomic_u64_cas(uint64_t *slot, uint64_t expected, uint64_t desired) {
    return __atomic_compare_exchange_n(slot, &expected, desired, false, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE);
}

static inline uint64_t boltffi_atomic_u64_load(uint64_t *slot) {
    return __atomic_load_n(slot, __ATOMIC_ACQUIRE);
}
#elif defined(__cplusplus)
#error "BoltFFI C++ atomics require GCC, Clang, or MSVC"
#else
static inline bool boltffi_atomic_u8_cas(uint8_t *state, uint8_t expected, uint8_t desired) {
    return atomic_compare_exchange_strong_explicit((_Atomic uint8_t *)state, &expected, desired, memory_order_acq_rel, memory_order_acquire);
}

static inline uint64_t boltffi_atomic_u64_exchange(uint64_t *slot, uint64_t value) {
    return atomic_exchange_explicit((_Atomic uint64_t *)slot, value, memory_order_acq_rel);
}

static inline bool boltffi_atomic_u64_cas(uint64_t *slot, uint64_t expected, uint64_t desired) {
    return atomic_compare_exchange_strong_explicit((_Atomic uint64_t *)slot, &expected, desired, memory_order_acq_rel, memory_order_acquire);
}

static inline uint64_t boltffi_atomic_u64_load(uint64_t *slot) {
    return atomic_load_explicit((_Atomic uint64_t *)slot, memory_order_acquire);
}
#endif

typedef struct {
    uint64_t handle;
    const void *vtable;
} BoltFFICallbackHandle;

void boltffi_free_string(FfiString string);
void boltffi_free_buf(FfiBuf_u8 buf);
FfiString boltffi_buf_into_string(FfiBuf_u8 buf);
FfiBuf_u8 boltffi_buf_from_bytes(const uint8_t *ptr, uintptr_t len);
FfiBuf_u8 boltffi_buf_with_len(uintptr_t len);
FfiBuf_u8 boltffi_callback_error(const uint8_t *message, uintptr_t length);
FfiStatus boltffi_last_error_message(FfiString *out);
void boltffi_clear_last_error(void);
typedef uint32_t ___ColumnType;
#define COLUMN_TYPE_BOOL ((___ColumnType)0)
#define COLUMN_TYPE_INT8 ((___ColumnType)1)
#define COLUMN_TYPE_INT16 ((___ColumnType)2)
#define COLUMN_TYPE_INT32 ((___ColumnType)3)
#define COLUMN_TYPE_INT64 ((___ColumnType)4)
#define COLUMN_TYPE_INT128 ((___ColumnType)5)
#define COLUMN_TYPE_U_INT8 ((___ColumnType)6)
#define COLUMN_TYPE_U_INT16 ((___ColumnType)7)
#define COLUMN_TYPE_U_INT32 ((___ColumnType)8)
#define COLUMN_TYPE_U_INT64 ((___ColumnType)9)
#define COLUMN_TYPE_FLOAT32 ((___ColumnType)10)
#define COLUMN_TYPE_FLOAT64 ((___ColumnType)11)
#define COLUMN_TYPE_FIXED_STR ((___ColumnType)12)
#define COLUMN_TYPE_FIXED_BYTES ((___ColumnType)13)
typedef int32_t ___ExportFormat;
#define EXPORT_FORMAT_PARQUET ((___ExportFormat)0)
#define EXPORT_FORMAT_VORTEX ((___ExportFormat)1)
#define EXPORT_FORMAT_FEATHER_STREAM ((___ExportFormat)2)
#define EXPORT_FORMAT_FEATHER ((___ExportFormat)3)
typedef int32_t ___OrderPolicy;
#define ORDER_POLICY_STRICT_INCREASING ((___OrderPolicy)0)
#define ORDER_POLICY_NON_DECREASING ((___OrderPolicy)1)
#define ORDER_POLICY_DROP_DUPLICATE_OR_REGRESSED ((___OrderPolicy)2)
typedef int32_t ___PathKind;
#define PATH_KIND_SINGLE_SEGMENT ((___PathKind)0)
#define PATH_KIND_SEGMENT_DIR ((___PathKind)1)
#define PATH_KIND_DATASET ((___PathKind)2)
#define PATH_KIND_IN_MEMORY ((___PathKind)3)
void boltffi_release_class_19recordshredding_ffi5Store(uint64_t handle);
FfiBuf_u8 boltffi_init_class_19recordshredding_ffi5Store4open(const uint8_t *path_ptr, uintptr_t path_len, const uint8_t *opts_ptr, uintptr_t opts_len, uint64_t *return_out);
FfiBuf_u8 boltffi_init_class_19recordshredding_ffi5Store9in_memory(const uint8_t *schema_ptr, uintptr_t schema_len, const uint8_t *opts_ptr, uintptr_t opts_len, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store10append_ipc(uint64_t receiver, const uint8_t *ipc_bytes_ptr, uintptr_t ipc_bytes_len, const uint8_t *series_ptr, uintptr_t series_len, const uint8_t *series_column_ptr, uintptr_t series_column_len, const uint8_t *partition_ptr, uintptr_t partition_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream(uint64_t receiver, const uint8_t *opts_ptr, uintptr_t opts_len, uint64_t out_stream_addr);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store5flush(uint64_t receiver, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store10checkpoint(uint64_t receiver, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store4seal(uint64_t receiver, const uint8_t *partition_ptr, uintptr_t partition_len, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store7promote(uint64_t receiver, const uint8_t *partition_ptr, uintptr_t partition_len, bool delete_source, const uint8_t *merge_ptr, uintptr_t merge_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store7compact(uint64_t receiver, const uint8_t *partition_ptr, uintptr_t partition_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store6export(uint64_t receiver, const uint8_t *dest_ptr, uintptr_t dest_len, ___ExportFormat format, const uint8_t *opts_ptr, uintptr_t opts_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store10schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store10partitions(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store6series(uint64_t receiver, const uint8_t *partition_ptr, uintptr_t partition_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store7inspect(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store6verify(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_19recordshredding_ffi5Store5close(uint64_t receiver);
FfiBuf_u8 boltffi_function_19recordshredding_ffi7compact(const uint8_t *root_ptr, uintptr_t root_len, const uint8_t *partition_ptr, uintptr_t partition_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_function_19recordshredding_ffi6export(const uint8_t *src_ptr, uintptr_t src_len, const uint8_t *dest_ptr, uintptr_t dest_len, ___ExportFormat format, const uint8_t *opts_ptr, uintptr_t opts_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_function_19recordshredding_ffi7inspect(const uint8_t *path_ptr, uintptr_t path_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_function_19recordshredding_ffi17open_arrow_stream(const uint8_t *path_ptr, uintptr_t path_len, const uint8_t *opts_ptr, uintptr_t opts_len, uint64_t out_stream_addr);
FfiBuf_u8 boltffi_function_19recordshredding_ffi7promote(const uint8_t *root_ptr, uintptr_t root_len, const uint8_t *partition_ptr, uintptr_t partition_len, bool delete_source, const uint8_t *merge_ptr, uintptr_t merge_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_function_19recordshredding_ffi10promote_to(const uint8_t *active_root_ptr, uintptr_t active_root_len, const uint8_t *cold_root_ptr, uintptr_t cold_root_len, const uint8_t *partition_ptr, uintptr_t partition_len, bool delete_source, const uint8_t *merge_ptr, uintptr_t merge_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_function_19recordshredding_ffi6verify(const uint8_t *path_ptr, uintptr_t path_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_function_19recordshredding_ffi9write_ipc(const uint8_t *path_ptr, uintptr_t path_len, const uint8_t *ipc_bytes_ptr, uintptr_t ipc_bytes_len, const uint8_t *opts_ptr, uintptr_t opts_len, FfiBuf_u8 *return_out);

#ifdef __cplusplus
}
#endif