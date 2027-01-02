#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <float.h>
#include <limits.h>
#include <math.h>
#include <string.h>

#include "../boltffi.h"

#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#endif
typedef void (*boltffi_python_boltffi_free_string_fn)(FfiString);
static boltffi_python_boltffi_free_string_fn boltffi_python_boltffi_free_string = NULL;
typedef void (*boltffi_python_boltffi_free_buf_fn)(FfiBuf_u8);
static boltffi_python_boltffi_free_buf_fn boltffi_python_boltffi_free_buf = NULL;
typedef FfiString (*boltffi_python_boltffi_buf_into_string_fn)(FfiBuf_u8);
static boltffi_python_boltffi_buf_into_string_fn boltffi_python_boltffi_buf_into_string = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_buf_from_bytes_fn)(const uint8_t *, uintptr_t);
static boltffi_python_boltffi_buf_from_bytes_fn boltffi_python_boltffi_buf_from_bytes = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_buf_with_len_fn)(uintptr_t);
static boltffi_python_boltffi_buf_with_len_fn boltffi_python_boltffi_buf_with_len = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_callback_error_fn)(const uint8_t *, uintptr_t);
static boltffi_python_boltffi_callback_error_fn boltffi_python_boltffi_callback_error = NULL;
typedef FfiStatus (*boltffi_python_boltffi_last_error_message_fn)(FfiString *);
static boltffi_python_boltffi_last_error_message_fn boltffi_python_boltffi_last_error_message = NULL;
typedef void (*boltffi_python_boltffi_clear_last_error_fn)(void);
static boltffi_python_boltffi_clear_last_error_fn boltffi_python_boltffi_clear_last_error = NULL;
typedef void (*boltffi_python_boltffi_release_class_19recordshredding_ffi5Store_fn)(uint64_t);
static boltffi_python_boltffi_release_class_19recordshredding_ffi5Store_fn boltffi_python_boltffi_release_class_19recordshredding_ffi5Store = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open_fn boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory_fn boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc_fn)(uint64_t, const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream_fn)(uint64_t, const uint8_t *, uintptr_t, uint64_t);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush_fn)(uint64_t, uint64_t *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint_fn)(uint64_t, uint64_t *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal_fn)(uint64_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote_fn)(uint64_t, const uint8_t *, uintptr_t, bool, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact_fn)(uint64_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export_fn)(uint64_t, const uint8_t *, uintptr_t, ___ExportFormat, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series_fn)(uint64_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close_fn)(uint64_t);
static boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close_fn boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi7compact_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi7compact_fn boltffi_python_boltffi_function_19recordshredding_ffi7compact = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi6export_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, ___ExportFormat, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi6export_fn boltffi_python_boltffi_function_19recordshredding_ffi6export = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi7inspect_fn)(const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi7inspect_fn boltffi_python_boltffi_function_19recordshredding_ffi7inspect = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t);
static boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream_fn boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi7promote_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, bool, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi7promote_fn boltffi_python_boltffi_function_19recordshredding_ffi7promote = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi10promote_to_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, bool, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi10promote_to_fn boltffi_python_boltffi_function_19recordshredding_ffi10promote_to = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi6verify_fn)(const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi6verify_fn boltffi_python_boltffi_function_19recordshredding_ffi6verify = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc_fn boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc = NULL;

#ifdef _WIN32
static HMODULE boltffi_python_library_handle = NULL;
#else
static void *boltffi_python_library_handle = NULL;
#endif

static void boltffi_python_release_host_state(void);
static int boltffi_python_bind_host_state(void);

static void boltffi_python_clear_symbols(void) {
    boltffi_python_boltffi_free_string = NULL;
    boltffi_python_boltffi_free_buf = NULL;
    boltffi_python_boltffi_buf_into_string = NULL;
    boltffi_python_boltffi_buf_from_bytes = NULL;
    boltffi_python_boltffi_buf_with_len = NULL;
    boltffi_python_boltffi_callback_error = NULL;
    boltffi_python_boltffi_last_error_message = NULL;
    boltffi_python_boltffi_clear_last_error = NULL;
    boltffi_python_boltffi_release_class_19recordshredding_ffi5Store = NULL;
    boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open = NULL;
    boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify = NULL;
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi7compact = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi6export = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi7inspect = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi7promote = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi10promote_to = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi6verify = NULL;
    boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc = NULL;
}

static void boltffi_python_unload_library(void) {
    boltffi_python_clear_symbols();
    if (boltffi_python_library_handle == NULL) {
        return;
    }
#ifdef _WIN32
    FreeLibrary(boltffi_python_library_handle);
#else
    dlclose(boltffi_python_library_handle);
#endif
    boltffi_python_library_handle = NULL;
}

static int boltffi_python_load_library(PyObject *library_path) {
#ifdef _WIN32
    wchar_t *wide_library_path = NULL;
#else
    const char *utf8_library_path = NULL;
    const char *loader_error = NULL;
#endif
    if (!PyUnicode_Check(library_path)) {
        PyErr_SetString(PyExc_TypeError, "expected str library path");
        return 0;
    }
#ifdef _WIN32
    wide_library_path = PyUnicode_AsWideCharString(library_path, NULL);
    if (wide_library_path == NULL) {
        return 0;
    }
    boltffi_python_library_handle = LoadLibraryW(wide_library_path);
    PyMem_Free(wide_library_path);
    if (boltffi_python_library_handle == NULL) {
        PyErr_Format(PyExc_ImportError, "failed to load native library from %S", library_path);
        return 0;
    }
#else
    utf8_library_path = PyUnicode_AsUTF8(library_path);
    if (utf8_library_path == NULL) {
        return 0;
    }
    dlerror();
    boltffi_python_library_handle = dlopen(utf8_library_path, RTLD_NOW | RTLD_LOCAL);
    if (boltffi_python_library_handle == NULL) {
        loader_error = dlerror();
        if (loader_error == NULL) {
            PyErr_Format(PyExc_ImportError, "failed to load native library from %S", library_path);
        } else {
            PyErr_Format(PyExc_ImportError, "failed to load native library from %S: %s", library_path, loader_error);
        }
        return 0;
    }
#endif
    return 1;
}

static int boltffi_python_bind_symbols(void) {
#ifdef _WIN32
    boltffi_python_boltffi_free_string = (boltffi_python_boltffi_free_string_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_free_string");
#else
    boltffi_python_boltffi_free_string = (boltffi_python_boltffi_free_string_fn)dlsym(boltffi_python_library_handle, "boltffi_free_string");
#endif
    if (boltffi_python_boltffi_free_string == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_free_string");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_free_buf = (boltffi_python_boltffi_free_buf_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_free_buf");
#else
    boltffi_python_boltffi_free_buf = (boltffi_python_boltffi_free_buf_fn)dlsym(boltffi_python_library_handle, "boltffi_free_buf");
#endif
    if (boltffi_python_boltffi_free_buf == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_free_buf");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_buf_into_string = (boltffi_python_boltffi_buf_into_string_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_buf_into_string");
#else
    boltffi_python_boltffi_buf_into_string = (boltffi_python_boltffi_buf_into_string_fn)dlsym(boltffi_python_library_handle, "boltffi_buf_into_string");
#endif
    if (boltffi_python_boltffi_buf_into_string == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_buf_into_string");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_buf_from_bytes = (boltffi_python_boltffi_buf_from_bytes_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_buf_from_bytes");
#else
    boltffi_python_boltffi_buf_from_bytes = (boltffi_python_boltffi_buf_from_bytes_fn)dlsym(boltffi_python_library_handle, "boltffi_buf_from_bytes");
#endif
    if (boltffi_python_boltffi_buf_from_bytes == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_buf_from_bytes");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_buf_with_len = (boltffi_python_boltffi_buf_with_len_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_buf_with_len");
#else
    boltffi_python_boltffi_buf_with_len = (boltffi_python_boltffi_buf_with_len_fn)dlsym(boltffi_python_library_handle, "boltffi_buf_with_len");
#endif
    if (boltffi_python_boltffi_buf_with_len == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_buf_with_len");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_callback_error = (boltffi_python_boltffi_callback_error_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_callback_error");
#else
    boltffi_python_boltffi_callback_error = (boltffi_python_boltffi_callback_error_fn)dlsym(boltffi_python_library_handle, "boltffi_callback_error");
#endif
    if (boltffi_python_boltffi_callback_error == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_callback_error");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_last_error_message = (boltffi_python_boltffi_last_error_message_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_last_error_message");
#else
    boltffi_python_boltffi_last_error_message = (boltffi_python_boltffi_last_error_message_fn)dlsym(boltffi_python_library_handle, "boltffi_last_error_message");
#endif
    if (boltffi_python_boltffi_last_error_message == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_last_error_message");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_clear_last_error = (boltffi_python_boltffi_clear_last_error_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_clear_last_error");
#else
    boltffi_python_boltffi_clear_last_error = (boltffi_python_boltffi_clear_last_error_fn)dlsym(boltffi_python_library_handle, "boltffi_clear_last_error");
#endif
    if (boltffi_python_boltffi_clear_last_error == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_clear_last_error");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_release_class_19recordshredding_ffi5Store = (boltffi_python_boltffi_release_class_19recordshredding_ffi5Store_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_release_class_19recordshredding_ffi5Store");
#else
    boltffi_python_boltffi_release_class_19recordshredding_ffi5Store = (boltffi_python_boltffi_release_class_19recordshredding_ffi5Store_fn)dlsym(boltffi_python_library_handle, "boltffi_release_class_19recordshredding_ffi5Store");
#endif
    if (boltffi_python_boltffi_release_class_19recordshredding_ffi5Store == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_release_class_19recordshredding_ffi5Store");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open = (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_19recordshredding_ffi5Store4open");
#else
    boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open = (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_19recordshredding_ffi5Store4open");
#endif
    if (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_19recordshredding_ffi5Store4open");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory = (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_19recordshredding_ffi5Store9in_memory");
#else
    boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory = (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_19recordshredding_ffi5Store9in_memory");
#endif
    if (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_19recordshredding_ffi5Store9in_memory");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10append_ipc");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10append_ipc");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store10append_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store5flush");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store5flush");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store5flush");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10checkpoint");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10checkpoint");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store10checkpoint");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store4seal");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store4seal");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store4seal");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store7promote");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store7promote");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store7promote");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store7compact");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store7compact");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store7compact");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store6export");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store6export");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store6export");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10schema_ipc");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store10schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10partitions");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store10partitions");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store10partitions");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store6series");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store6series");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store6series");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store7inspect");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store7inspect");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store7inspect");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store6verify");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store6verify");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store6verify");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store5close");
#else
    boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close = (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_19recordshredding_ffi5Store5close");
#endif
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_19recordshredding_ffi5Store5close");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi7compact = (boltffi_python_boltffi_function_19recordshredding_ffi7compact_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi7compact");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi7compact = (boltffi_python_boltffi_function_19recordshredding_ffi7compact_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi7compact");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi7compact == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi7compact");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi6export = (boltffi_python_boltffi_function_19recordshredding_ffi6export_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi6export");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi6export = (boltffi_python_boltffi_function_19recordshredding_ffi6export_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi6export");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi6export == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi6export");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi7inspect = (boltffi_python_boltffi_function_19recordshredding_ffi7inspect_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi7inspect");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi7inspect = (boltffi_python_boltffi_function_19recordshredding_ffi7inspect_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi7inspect");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi7inspect == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi7inspect");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream = (boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi17open_arrow_stream");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream = (boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi17open_arrow_stream");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi17open_arrow_stream");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi7promote = (boltffi_python_boltffi_function_19recordshredding_ffi7promote_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi7promote");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi7promote = (boltffi_python_boltffi_function_19recordshredding_ffi7promote_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi7promote");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi7promote == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi7promote");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi10promote_to = (boltffi_python_boltffi_function_19recordshredding_ffi10promote_to_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi10promote_to");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi10promote_to = (boltffi_python_boltffi_function_19recordshredding_ffi10promote_to_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi10promote_to");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi10promote_to == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi10promote_to");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi6verify = (boltffi_python_boltffi_function_19recordshredding_ffi6verify_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi6verify");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi6verify = (boltffi_python_boltffi_function_19recordshredding_ffi6verify_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi6verify");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi6verify == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi6verify");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc = (boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi9write_ipc");
#else
    boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc = (boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_function_19recordshredding_ffi9write_ipc");
#endif
    if (boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_19recordshredding_ffi9write_ipc");
        return 0;
    }
    return 1;
}

static PyObject *boltffi_python_initialize_loader(PyObject *self, PyObject *library_path) {
    (void)self;
    if (boltffi_python_library_handle != NULL) {
        Py_RETURN_NONE;
    }
    if (!boltffi_python_load_library(library_path)) {
        return NULL;
    }
    if (!boltffi_python_bind_symbols()) {
        return NULL;
    }
    if (!boltffi_python_bind_host_state()) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static void boltffi_python_free_module(void *module) {
    (void)module;
    boltffi_python_release_host_state();
    boltffi_python_unload_library();
}static FfiBuf_u8 boltffi_python_callback_error(void) {
    PyObject *exception_type = NULL;
    PyObject *exception = NULL;
    PyObject *traceback = NULL;
    PyErr_Fetch(&exception_type, &exception, &traceback);
    PyErr_NormalizeException(&exception_type, &exception, &traceback);
    PyObject *message = exception != NULL ? PyObject_Str(exception) : NULL;
    Py_ssize_t length = 0;
    const char *bytes = message != NULL ? PyUnicode_AsUTF8AndSize(message, &length) : NULL;
    FfiBuf_u8 error = boltffi_python_boltffi_callback_error((const uint8_t *)bytes, (uintptr_t)length);
    Py_XDECREF(message);
    Py_XDECREF(exception_type);
    Py_XDECREF(exception);
    Py_XDECREF(traceback);
    PyErr_Clear();
    return error;
}



static void boltffi_python_write_u16_le(uint8_t *buffer, uint16_t value) {
    buffer[0] = (uint8_t)(value & 0xffu);
    buffer[1] = (uint8_t)((value >> 8) & 0xffu);
}

static void boltffi_python_write_u32_le(uint8_t *buffer, uint32_t value) {
    buffer[0] = (uint8_t)(value & 0xffu);
    buffer[1] = (uint8_t)((value >> 8) & 0xffu);
    buffer[2] = (uint8_t)((value >> 16) & 0xffu);
    buffer[3] = (uint8_t)((value >> 24) & 0xffu);
}

static void boltffi_python_write_u64_le(uint8_t *buffer, uint64_t value) {
    buffer[0] = (uint8_t)(value & 0xffu);
    buffer[1] = (uint8_t)((value >> 8) & 0xffu);
    buffer[2] = (uint8_t)((value >> 16) & 0xffu);
    buffer[3] = (uint8_t)((value >> 24) & 0xffu);
    buffer[4] = (uint8_t)((value >> 32) & 0xffu);
    buffer[5] = (uint8_t)((value >> 40) & 0xffu);
    buffer[6] = (uint8_t)((value >> 48) & 0xffu);
    buffer[7] = (uint8_t)((value >> 56) & 0xffu);
}

static int boltffi_python_wire_fixed(const uint8_t *payload, Py_ssize_t payload_len, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = PyBytes_FromStringAndSize((const char *)payload, payload_len);
    if (wire == NULL) {
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)payload_len;
    return 1;
}

static int boltffi_python_wire_payload(const uint8_t *payload, Py_ssize_t payload_len, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    if (payload_len < 0 || (uint64_t)payload_len > UINT32_MAX || payload_len > PY_SSIZE_T_MAX - 4) {
        PyErr_SetString(PyExc_OverflowError, "payload is too large");
        return 0;
    }
    Py_ssize_t wire_len = payload_len + 4;
    PyObject *wire = PyBytes_FromStringAndSize(NULL, wire_len);
    if (wire == NULL) {
        return 0;
    }
    uint8_t *bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    boltffi_python_write_u32_le(bytes, (uint32_t)payload_len);
    if (payload_len > 0) {
        memcpy(bytes + 4, payload, (size_t)payload_len);
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = (uintptr_t)wire_len;
    return 1;
}


static int boltffi_python_wire_string(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    Py_ssize_t len = 0;
    const char *utf8 = PyUnicode_AsUTF8AndSize(value, &len);
    if (utf8 == NULL) {
        return 0;
    }
    return boltffi_python_wire_payload((const uint8_t *)utf8, len, out_wire, out_ptr, out_len);
}


static int boltffi_python_wire_bytes(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    Py_buffer view;
    if (PyObject_GetBuffer(value, &view, PyBUF_CONTIG_RO) < 0) {
        return 0;
    }
    int ok = boltffi_python_wire_payload((const uint8_t *)view.buf, view.len, out_wire, out_ptr, out_len);
    PyBuffer_Release(&view);
    return ok;
}


static int boltffi_python_wire_raw(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    Py_buffer view;
    if (PyObject_GetBuffer(value, &view, PyBUF_CONTIG_RO) < 0) {
        return 0;
    }
    int ok = boltffi_python_wire_fixed((const uint8_t *)view.buf, view.len, out_wire, out_ptr, out_len);
    PyBuffer_Release(&view);
    return ok;
}


static PyObject *boltffi_python_wire_codecs = NULL;

static int boltffi_python_validate_codec_bytes(const uint8_t *ptr, uintptr_t len) {
    if (ptr == NULL && len != 0) {
        PyErr_SetString(PyExc_RuntimeError, "native callback argument contains an invalid buffer");
        return 0;
    }
    if (len > PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native callback argument is too large");
        return 0;
    }
    return 1;
}

static PyObject *boltffi_python_register_wire_codec(PyObject *self, PyObject *args) {
    const char *key = NULL;
    PyObject *callable = NULL;
    (void)self;
    if (!PyArg_ParseTuple(args, "sO", &key, &callable)) {
        return NULL;
    }
    if (!PyCallable_Check(callable)) {
        PyErr_SetString(PyExc_TypeError, "wire codec must be callable");
        return NULL;
    }
    if (boltffi_python_wire_codecs == NULL) {
        boltffi_python_wire_codecs = PyDict_New();
        if (boltffi_python_wire_codecs == NULL) {
            return NULL;
        }
    }
    if (PyDict_SetItemString(boltffi_python_wire_codecs, key, callable) < 0) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_wire_codec(const char *key) {
    PyObject *callable = NULL;
    if (boltffi_python_wire_codecs == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "wire codec registry is not initialized");
        return NULL;
    }
    callable = PyDict_GetItemString(boltffi_python_wire_codecs, key);
    if (callable == NULL) {
        PyErr_Format(PyExc_RuntimeError, "wire codec %s is not registered", key);
        return NULL;
    }
    return callable;
}

static PyObject *boltffi_python_decode_wire_codec(const char *key, const uint8_t *ptr, uintptr_t len) {
    PyObject *callable = NULL;
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_codec_bytes(ptr, len)) {
        return NULL;
    }
    callable = boltffi_python_wire_codec(key);
    if (callable == NULL) {
        return NULL;
    }
    wire = PyBytes_FromStringAndSize((const char *)ptr, (Py_ssize_t)len);
    if (wire == NULL) {
        return NULL;
    }
    result = PyObject_CallOneArg(callable, wire);
    Py_DECREF(wire);
    return result;
}

static int boltffi_python_encode_wire_codec(const char *key, PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *callable = boltffi_python_wire_codec(key);
    PyObject *wire = NULL;
    if (callable == NULL) {
        return 0;
    }
    wire = PyObject_CallOneArg(callable, value);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "wire codec must return bytes");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}


static PyObject *boltffi_python_decode_read_d4a279f0b66ffdf1(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_d4a279f0b66ffdf1", ptr, len);
}

static PyObject *boltffi_python_decode_read_d477da33681de279(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_d477da33681de279", ptr, len);
}

static PyObject *boltffi_python_decode_read_94828222bbb26957(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_94828222bbb26957", ptr, len);
}

static PyObject *boltffi_python_decode_read_1497d20162db7713(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_1497d20162db7713", ptr, len);
}

static PyObject *boltffi_python_decode_read_34a7cde8603a4160(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_34a7cde8603a4160", ptr, len);
}

static PyObject *boltffi_python_decode_read_bf04f784f44bd44e(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_bf04f784f44bd44e", ptr, len);
}

static PyObject *boltffi_python_decode_read_88fe13077020b58c(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_88fe13077020b58c", ptr, len);
}

static PyObject *boltffi_python_decode_read_f487d61a657cacc6(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_f487d61a657cacc6", ptr, len);
}

static PyObject *boltffi_python_decode_read_146d324414895b9b(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_146d324414895b9b", ptr, len);
}


static int boltffi_python_encode_write_766cdeb069dd2b0a(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_766cdeb069dd2b0a", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_63716b68152377a3(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_63716b68152377a3", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_c728f7073c4c0cbb(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_c728f7073c4c0cbb", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_6864fe2eb04c3198(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_6864fe2eb04c3198", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_89aca480c90b0a92(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_89aca480c90b0a92", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_56f743bb72494280(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_56f743bb72494280", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_0f82c04ba3dc758d(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_0f82c04ba3dc758d", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_a33c23bb733cd54d(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_a33c23bb733cd54d", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_d6391a467412b407(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_d6391a467412b407", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_14d497de296cd35f(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_14d497de296cd35f", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_bd581b48d2a2b3cf(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_bd581b48d2a2b3cf", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_ec85588a25eeec83(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_ec85588a25eeec83", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_d8f28f61165f7a07(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_d8f28f61165f7a07", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_1c9b368b26c235c7(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_1c9b368b26c235c7", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_237c135768b7fe81(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_237c135768b7fe81", value, out_wire, out_ptr, out_len);
}



static uint16_t boltffi_python_read_u16_le(const uint8_t *buffer) {
    return ((uint16_t)buffer[0])
        | ((uint16_t)buffer[1] << 8);
}

static uint32_t boltffi_python_read_u32_le(const uint8_t *buffer) {
    return ((uint32_t)buffer[0])
        | ((uint32_t)buffer[1] << 8)
        | ((uint32_t)buffer[2] << 16)
        | ((uint32_t)buffer[3] << 24);
}

static uint64_t boltffi_python_read_u64_le(const uint8_t *buffer) {
    return ((uint64_t)buffer[0])
        | ((uint64_t)buffer[1] << 8)
        | ((uint64_t)buffer[2] << 16)
        | ((uint64_t)buffer[3] << 24)
        | ((uint64_t)buffer[4] << 32)
        | ((uint64_t)buffer[5] << 40)
        | ((uint64_t)buffer[6] << 48)
        | ((uint64_t)buffer[7] << 56);
}

typedef struct {
    const uint8_t *ptr;
    uintptr_t len;
    uintptr_t offset;
} boltffi_python_wire_reader;

typedef struct {
    uint8_t *ptr;
    uintptr_t len;
    uintptr_t offset;
} boltffi_python_wire_writer;

static int boltffi_python_wire_add(uintptr_t *size, uintptr_t amount) {
    if (amount > (uintptr_t)PY_SSIZE_T_MAX - *size) {
        PyErr_SetString(PyExc_OverflowError, "wire payload is too large");
        return 0;
    }
    *size += amount;
    return 1;
}

static int boltffi_python_wire_reader_read(boltffi_python_wire_reader *reader, uintptr_t count, const uint8_t **out) {
    if (count > reader->len - reader->offset) {
        PyErr_SetString(PyExc_ValueError, "truncated BoltFFI wire bytes");
        return 0;
    }
    *out = reader->ptr + reader->offset;
    reader->offset += count;
    return 1;
}

static int boltffi_python_wire_reader_u8(boltffi_python_wire_reader *reader, uint8_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 1, &bytes)) {
        return 0;
    }
    *out = bytes[0];
    return 1;
}

static int boltffi_python_wire_reader_u16(boltffi_python_wire_reader *reader, uint16_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 2, &bytes)) {
        return 0;
    }
    *out = boltffi_python_read_u16_le(bytes);
    return 1;
}

static int boltffi_python_wire_reader_u32(boltffi_python_wire_reader *reader, uint32_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 4, &bytes)) {
        return 0;
    }
    *out = boltffi_python_read_u32_le(bytes);
    return 1;
}

static int boltffi_python_wire_reader_u64(boltffi_python_wire_reader *reader, uint64_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 8, &bytes)) {
        return 0;
    }
    *out = boltffi_python_read_u64_le(bytes);
    return 1;
}

static int boltffi_python_wire_writer_write(boltffi_python_wire_writer *writer, const uint8_t *payload, uintptr_t len) {
    if (len > writer->len - writer->offset) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer overflow");
        return 0;
    }
    if (len != 0) {
        memcpy(writer->ptr + writer->offset, payload, (size_t)len);
    }
    writer->offset += len;
    return 1;
}

static int boltffi_python_wire_writer_u8(boltffi_python_wire_writer *writer, uint8_t value) {
    return boltffi_python_wire_writer_write(writer, &value, 1);
}

static int boltffi_python_wire_writer_u16(boltffi_python_wire_writer *writer, uint16_t value) {
    uint8_t bytes[2];
    boltffi_python_write_u16_le(bytes, value);
    return boltffi_python_wire_writer_write(writer, bytes, 2);
}

static int boltffi_python_wire_writer_u32(boltffi_python_wire_writer *writer, uint32_t value) {
    uint8_t bytes[4];
    boltffi_python_write_u32_le(bytes, value);
    return boltffi_python_wire_writer_write(writer, bytes, 4);
}

static int boltffi_python_wire_writer_u64(boltffi_python_wire_writer *writer, uint64_t value) {
    uint8_t bytes[8];
    boltffi_python_write_u64_le(bytes, value);
    return boltffi_python_wire_writer_write(writer, bytes, 8);
}

static int boltffi_python_validate_owned_memory(FfiBuf_u8 buffer) {
    if (buffer.ptr == NULL && buffer.len != 0) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned invalid buffer");
        return 0;
    }
    if (buffer.len > PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native buffer is too large");
        return 0;
    }
    return 1;
}

static int boltffi_python_validate_owned_buffer(FfiBuf_u8 buffer) {
    if (!boltffi_python_validate_owned_memory(buffer)) {
        return 0;
    }
    if (buffer.len < 4) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned truncated wire buffer");
        return 0;
    }
    return 1;
}

static int boltffi_python_validate_owned_fixed_buffer(FfiBuf_u8 buffer, uintptr_t expected_len) {
    if (!boltffi_python_validate_owned_memory(buffer)) {
        return 0;
    }
    if (buffer.len != expected_len) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned wrong fixed wire size");
        return 0;
    }
    return 1;
}

static void boltffi_python_release_owned_buffer(FfiBuf_u8 buffer) {
    boltffi_python_boltffi_free_buf(buffer);
}





static PyObject *boltffi_python_decode_owned_raw_wire(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    result = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}



static int boltffi_python_validate_registered_type_object(PyObject *type_object, const char *type_name) {
    if (!PyType_Check(type_object)) {
        PyErr_Format(PyExc_TypeError, "expected type for %s", type_name);
        return 0;
    }
    return 1;
}

static int boltffi_python_store_registered_type(PyObject **type_slot, PyObject *type_object, const char *type_name) {
    if (!boltffi_python_validate_registered_type_object(type_object, type_name)) {
        return 0;
    }
    Py_INCREF(type_object);
    Py_XDECREF(*type_slot);
    *type_slot = type_object;
    return 1;
}

static int boltffi_python_expect_registered_type(PyObject *type_object, const char *type_name) {
    if (type_object != NULL) {
        return 1;
    }
    PyErr_Format(PyExc_ImportError, "native type %s is not registered", type_name);
    return 0;
}

static int boltffi_python_expect_type_instance(PyObject *value, PyObject *type_object, const char *type_name) {
    int is_instance = 0;
    if (!boltffi_python_expect_registered_type(type_object, type_name)) {
        return 0;
    }
    is_instance = PyObject_IsInstance(value, type_object);
    if (is_instance < 0) {
        return 0;
    }
    if (is_instance == 0) {
        PyErr_Format(PyExc_TypeError, "expected %s", type_name);
        return 0;
    }
    return 1;
}

static PyObject *boltffi_python_get_record_field(PyObject *value, const char *record_name, const char *field_name) {
    PyObject *field_value = PyObject_GetAttrString(value, field_name);
    if (field_value == NULL && PyErr_ExceptionMatches(PyExc_AttributeError)) {
        PyErr_Clear();
        PyErr_Format(PyExc_TypeError, "%s is missing field %s", record_name, field_name);
    }
    return field_value;
}

static PyObject *boltffi_python_box_registered_record(PyObject *type_object, PyObject *constructor_args, const char *record_name) {
    PyObject *record_value = NULL;
    if (constructor_args == NULL) {
        return NULL;
    }
    if (!boltffi_python_expect_registered_type(type_object, record_name)) {
        Py_DECREF(constructor_args);
        return NULL;
    }
    record_value = PyObject_CallObject(type_object, constructor_args);
    Py_DECREF(constructor_args);
    return record_value;
}


typedef PyObject *(*boltffi_python_load_c_style_enum_member_fn)(PyObject *, Py_ssize_t);

typedef struct boltffi_python_c_style_enum_registration {
    PyObject *type_object;
    Py_ssize_t member_count;
    PyObject **members_by_wire_tag;
} boltffi_python_c_style_enum_registration;

static void boltffi_python_release_registered_enum_members(PyObject **members_by_wire_tag, Py_ssize_t member_count) {
    Py_ssize_t member_index = 0;
    for (member_index = 0; member_index < member_count; member_index += 1) {
        Py_XDECREF(members_by_wire_tag[member_index]);
        members_by_wire_tag[member_index] = NULL;
    }
}

static void boltffi_python_clear_c_style_enum_registration(
    boltffi_python_c_style_enum_registration *registration
) {
    Py_XDECREF(registration->type_object);
    registration->type_object = NULL;
    boltffi_python_release_registered_enum_members(
        registration->members_by_wire_tag,
        registration->member_count
    );
}

static PyObject *boltffi_python_load_c_style_enum_member(
    PyObject *type_object,
    const char *enum_name,
    const char *member_name,
    PyObject *native_value
) {
    PyObject *named_member = NULL;
    PyObject *resolved_member = NULL;
    if (native_value == NULL) {
        return NULL;
    }
    named_member = PyObject_GetAttrString(type_object, member_name);
    if (named_member == NULL) {
        return NULL;
    }
    resolved_member = PyObject_CallOneArg(type_object, native_value);
    if (resolved_member == NULL) {
        Py_DECREF(named_member);
        return NULL;
    }
    if (named_member != resolved_member) {
        PyErr_Format(PyExc_ValueError, "native enum %s member %s has the wrong value", enum_name, member_name);
        Py_DECREF(named_member);
        Py_DECREF(resolved_member);
        return NULL;
    }
    Py_DECREF(resolved_member);
    return named_member;
}

static int boltffi_python_store_c_style_enum_registration(
    boltffi_python_c_style_enum_registration *registration,
    PyObject *type_object,
    const char *enum_name,
    boltffi_python_load_c_style_enum_member_fn load_member
) {
    PyObject **loaded_members = NULL;
    Py_ssize_t member_index = 0;
    if (!boltffi_python_validate_registered_type_object(type_object, enum_name)) {
        return 0;
    }
    loaded_members = PyMem_Calloc((size_t)registration->member_count, sizeof(PyObject *));
    if (loaded_members == NULL) {
        PyErr_NoMemory();
        return 0;
    }
    for (member_index = 0; member_index < registration->member_count; member_index += 1) {
        loaded_members[member_index] = load_member(type_object, member_index);
        if (loaded_members[member_index] == NULL) {
            boltffi_python_release_registered_enum_members(loaded_members, registration->member_count);
            PyMem_Free(loaded_members);
            return 0;
        }
    }
    boltffi_python_clear_c_style_enum_registration(registration);
    if (!boltffi_python_store_registered_type(&registration->type_object, type_object, enum_name)) {
        boltffi_python_release_registered_enum_members(loaded_members, registration->member_count);
        PyMem_Free(loaded_members);
        return 0;
    }
    for (member_index = 0; member_index < registration->member_count; member_index += 1) {
        registration->members_by_wire_tag[member_index] = loaded_members[member_index];
    }
    PyMem_Free(loaded_members);
    return 1;
}

static int boltffi_python_expect_enum_instance(
    PyObject *value,
    const boltffi_python_c_style_enum_registration *registration,
    const char *enum_name
) {
    return boltffi_python_expect_type_instance(value, registration->type_object, enum_name);
}

static PyObject *boltffi_python_box_registered_enum_member(
    const boltffi_python_c_style_enum_registration *registration,
    Py_ssize_t member_index,
    const char *enum_name
) {
    PyObject *member = NULL;
    if (!boltffi_python_expect_registered_type(registration->type_object, enum_name)) {
        return NULL;
    }
    if (member_index < 0 || member_index >= registration->member_count) {
        PyErr_SetString(PyExc_RuntimeError, "native enum member index is invalid");
        return NULL;
    }
    if (registration->members_by_wire_tag[member_index] == NULL) {
        PyErr_Format(PyExc_ImportError, "native enum %s member cache is not initialized", enum_name);
        return NULL;
    }
    member = registration->members_by_wire_tag[member_index];
    Py_INCREF(member);
    return member;
}



static int boltffi_python_parse_bool(PyObject *value, bool *out) {
    if (!PyBool_Check(value)) {
        PyErr_SetString(PyExc_TypeError, "expected bool");
        return 0;
    }
    *out = value == Py_True;
    return 1;
}

static PyObject *boltffi_python_box_bool(bool value) {
    return PyBool_FromLong(value ? 1 : 0);
}




















static int boltffi_python_parse_i32(PyObject *value, int32_t *out) {
    long long parsed = PyLong_AsLongLong(value);
    if (parsed == -1 && PyErr_Occurred()) {
        return 0;
    }
    if (parsed < INT32_MIN || parsed > INT32_MAX) {
        PyErr_SetString(PyExc_OverflowError, "expected i32");
        return 0;
    }
    *out = (int32_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_i32(int32_t value) {
    return PyLong_FromLong((long)value);
}
















static int boltffi_python_parse_u32(PyObject *value, uint32_t *out) {
    unsigned long long parsed = PyLong_AsUnsignedLongLong(value);
    if (parsed == (unsigned long long)-1 && PyErr_Occurred()) {
        return 0;
    }
    if (parsed > UINT32_MAX) {
        PyErr_SetString(PyExc_OverflowError, "expected u32");
        return 0;
    }
    *out = (uint32_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_u32(uint32_t value) {
    return PyLong_FromUnsignedLong((unsigned long)value);
}

















static int boltffi_python_parse_u64(PyObject *value, uint64_t *out) {
    unsigned long long parsed = PyLong_AsUnsignedLongLong(value);
    if (parsed == (unsigned long long)-1 && PyErr_Occurred()) {
        return 0;
    }
    *out = (uint64_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_u64(uint64_t value) {
    return PyLong_FromUnsignedLongLong((unsigned long long)value);
}











static PyObject *boltffi_python_column_def_type = NULL;

static PyObject *boltffi_python_wrapper_register_column_def(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_column_def() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_column_def_type, args[0], "ColumnDef")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_column_def(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_column_def_type, "ColumnDef")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "ColumnDef._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "ColumnDef wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_column_def(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_column_def_type, "ColumnDef")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_column_def_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_compact_summary_type = NULL;

static PyObject *boltffi_python_wrapper_register_compact_summary(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_compact_summary() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_compact_summary_type, args[0], "CompactSummary")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_compact_summary(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *merged_segment_ids_value = NULL;
    PyObject *output_segment_id_value = NULL;
    PyObject *total_rows_value = NULL;
    PyObject *parquet_files_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_compact_summary_type, "CompactSummary")) {
        goto done;
    }
    merged_segment_ids_value = boltffi_python_get_record_field(value, "CompactSummary", "merged_segment_ids");
    if (merged_segment_ids_value == NULL) {
        goto done;
    }
    output_segment_id_value = boltffi_python_get_record_field(value, "CompactSummary", "output_segment_id");
    if (output_segment_id_value == NULL) {
        goto done;
    }
    total_rows_value = boltffi_python_get_record_field(value, "CompactSummary", "total_rows");
    if (total_rows_value == NULL) {
        goto done;
    }
    parquet_files_value = boltffi_python_get_record_field(value, "CompactSummary", "parquet_files");
    if (parquet_files_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = merged_segment_ids_value;
        PyObject *sequence = PySequence_Fast(field_value, "expected sequence");
        Py_ssize_t item_count = 0;
        Py_ssize_t index = 0;
        if (sequence == NULL) {
            goto done;
        }
        item_count = PySequence_Fast_GET_SIZE(sequence);
        if (item_count > UINT32_MAX) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "sequence field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            Py_DECREF(sequence);
            goto done;
        }
        for (index = 0; index < item_count; index += 1) {
            PyObject *item = PySequence_Fast_GET_ITEM(sequence, index);
            if (!boltffi_python_wire_add(&wire_len, 4)) {
                Py_DECREF(sequence);
                goto done;
            }
        }
        Py_DECREF(sequence);
    }
    {
        PyObject *field_value = output_segment_id_value;
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            goto done;
        }
    }
    {
        PyObject *field_value = total_rows_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    {
        PyObject *field_value = parquet_files_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = merged_segment_ids_value;
        PyObject *sequence = PySequence_Fast(field_value, "expected sequence");
        Py_ssize_t item_count = 0;
        Py_ssize_t index = 0;
        if (sequence == NULL) {
            goto done;
        }
        item_count = PySequence_Fast_GET_SIZE(sequence);
        if (item_count > UINT32_MAX) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "sequence too large to encode");
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)item_count)) {
            Py_DECREF(sequence);
            goto done;
        }
        for (index = 0; index < item_count; index += 1) {
            PyObject *item = PySequence_Fast_GET_ITEM(sequence, index);
            uint32_t parsed = 0;
            if (!boltffi_python_parse_u32(item, &parsed)) {
                Py_DECREF(sequence);
                goto done;
            }
            if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)parsed)) {
                Py_DECREF(sequence);
                goto done;
            }
        }
        Py_DECREF(sequence);
    }
    {
        PyObject *field_value = output_segment_id_value;
        uint32_t parsed = 0;
        if (!boltffi_python_parse_u32(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = total_rows_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = parquet_files_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(merged_segment_ids_value);
    Py_XDECREF(output_segment_id_value);
    Py_XDECREF(total_rows_value);
    Py_XDECREF(parquet_files_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_compact_summary_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[4] = {0};
    {
        uint32_t count = 0;
        Py_ssize_t index = 0;
        PyObject *item = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &count)) {
            goto done;
        }
        if (count > (uint32_t)PY_SSIZE_T_MAX) {
            PyErr_SetString(PyExc_OverflowError, "native sequence is too large");
            goto done;
        }
        values[0] = PyList_New((Py_ssize_t)count);
        if (values[0] == NULL) {
            goto done;
        }
        for (index = 0; index < (Py_ssize_t)count; index += 1) {
            uint32_t decoded = 0;
            uint32_t bytes = 0;
            if (!boltffi_python_wire_reader_u32(reader, &bytes)) {
                goto done;
            }
            decoded = bytes;
            item = boltffi_python_box_u32(decoded);
            if (item == NULL) {
                goto done;
            }
            PyList_SET_ITEM(values[0], index, item);
            item = NULL;
        }
    }
    {
        uint32_t decoded = 0;
        uint32_t bytes = 0;
        if (!boltffi_python_wire_reader_u32(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[1] = boltffi_python_box_u32(decoded);
        if (values[1] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[2] = boltffi_python_box_u64(decoded);
        if (values[2] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[3] = boltffi_python_box_u64(decoded);
        if (values[3] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_compact_summary_type, "CompactSummary")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_compact_summary_type, values, 4, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    Py_XDECREF(values[2]);
    Py_XDECREF(values[3]);
    return result;
}

static PyObject *boltffi_python_decode_owned_compact_summary(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_compact_summary_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_export_summary_type = NULL;

static PyObject *boltffi_python_wrapper_register_export_summary(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_export_summary() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_export_summary_type, args[0], "ExportSummary")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_export_summary(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *format_value = NULL;
    PyObject *destination_value = NULL;
    PyObject *total_rows_value = NULL;
    PyObject *files_written_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_export_summary_type, "ExportSummary")) {
        goto done;
    }
    format_value = boltffi_python_get_record_field(value, "ExportSummary", "format");
    if (format_value == NULL) {
        goto done;
    }
    destination_value = boltffi_python_get_record_field(value, "ExportSummary", "destination");
    if (destination_value == NULL) {
        goto done;
    }
    total_rows_value = boltffi_python_get_record_field(value, "ExportSummary", "total_rows");
    if (total_rows_value == NULL) {
        goto done;
    }
    files_written_value = boltffi_python_get_record_field(value, "ExportSummary", "files_written");
    if (files_written_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = format_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = destination_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = total_rows_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    {
        PyObject *field_value = files_written_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = format_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = destination_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = total_rows_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = files_written_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(format_value);
    Py_XDECREF(destination_value);
    Py_XDECREF(total_rows_value);
    Py_XDECREF(files_written_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_export_summary_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[4] = {0};
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[0] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[0] == NULL) {
            goto done;
        }
    }
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[1] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[1] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[2] = boltffi_python_box_u64(decoded);
        if (values[2] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[3] = boltffi_python_box_u64(decoded);
        if (values[3] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_export_summary_type, "ExportSummary")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_export_summary_type, values, 4, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    Py_XDECREF(values[2]);
    Py_XDECREF(values[3]);
    return result;
}

static PyObject *boltffi_python_decode_owned_export_summary(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_export_summary_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_ffi_error_type = NULL;

static PyObject *boltffi_python_wrapper_register_ffi_error(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_ffi_error() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_ffi_error_type, args[0], "FfiError")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_ffi_error(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *message_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_ffi_error_type, "FfiError")) {
        goto done;
    }
    message_value = boltffi_python_get_record_field(value, "FfiError", "message");
    if (message_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = message_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = message_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(message_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_ffi_error_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[1] = {0};
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[0] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[0] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_ffi_error_type, "FfiError")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_ffi_error_type, values, 1, NULL);
done:
    Py_XDECREF(values[0]);
    return result;
}

static PyObject *boltffi_python_decode_owned_ffi_error(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_ffi_error_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_inspect_report_type = NULL;

static PyObject *boltffi_python_wrapper_register_inspect_report(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_inspect_report() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_inspect_report_type, args[0], "InspectReport")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_inspect_report(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_inspect_report_type, "InspectReport")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "InspectReport._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "InspectReport wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_inspect_report(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_inspect_report_type, "InspectReport")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_inspect_report_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_promote_summary_type = NULL;

static PyObject *boltffi_python_wrapper_register_promote_summary(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_promote_summary() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_promote_summary_type, args[0], "PromoteSummary")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_promote_summary(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *segment_ids_value = NULL;
    PyObject *series_count_value = NULL;
    PyObject *total_rows_value = NULL;
    PyObject *parquet_files_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_promote_summary_type, "PromoteSummary")) {
        goto done;
    }
    segment_ids_value = boltffi_python_get_record_field(value, "PromoteSummary", "segment_ids");
    if (segment_ids_value == NULL) {
        goto done;
    }
    series_count_value = boltffi_python_get_record_field(value, "PromoteSummary", "series_count");
    if (series_count_value == NULL) {
        goto done;
    }
    total_rows_value = boltffi_python_get_record_field(value, "PromoteSummary", "total_rows");
    if (total_rows_value == NULL) {
        goto done;
    }
    parquet_files_value = boltffi_python_get_record_field(value, "PromoteSummary", "parquet_files");
    if (parquet_files_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = segment_ids_value;
        PyObject *sequence = PySequence_Fast(field_value, "expected sequence");
        Py_ssize_t item_count = 0;
        Py_ssize_t index = 0;
        if (sequence == NULL) {
            goto done;
        }
        item_count = PySequence_Fast_GET_SIZE(sequence);
        if (item_count > UINT32_MAX) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "sequence field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            Py_DECREF(sequence);
            goto done;
        }
        for (index = 0; index < item_count; index += 1) {
            PyObject *item = PySequence_Fast_GET_ITEM(sequence, index);
            if (!boltffi_python_wire_add(&wire_len, 4)) {
                Py_DECREF(sequence);
                goto done;
            }
        }
        Py_DECREF(sequence);
    }
    {
        PyObject *field_value = series_count_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    {
        PyObject *field_value = total_rows_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    {
        PyObject *field_value = parquet_files_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = segment_ids_value;
        PyObject *sequence = PySequence_Fast(field_value, "expected sequence");
        Py_ssize_t item_count = 0;
        Py_ssize_t index = 0;
        if (sequence == NULL) {
            goto done;
        }
        item_count = PySequence_Fast_GET_SIZE(sequence);
        if (item_count > UINT32_MAX) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "sequence too large to encode");
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)item_count)) {
            Py_DECREF(sequence);
            goto done;
        }
        for (index = 0; index < item_count; index += 1) {
            PyObject *item = PySequence_Fast_GET_ITEM(sequence, index);
            uint32_t parsed = 0;
            if (!boltffi_python_parse_u32(item, &parsed)) {
                Py_DECREF(sequence);
                goto done;
            }
            if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)parsed)) {
                Py_DECREF(sequence);
                goto done;
            }
        }
        Py_DECREF(sequence);
    }
    {
        PyObject *field_value = series_count_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = total_rows_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = parquet_files_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(segment_ids_value);
    Py_XDECREF(series_count_value);
    Py_XDECREF(total_rows_value);
    Py_XDECREF(parquet_files_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_promote_summary_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[4] = {0};
    {
        uint32_t count = 0;
        Py_ssize_t index = 0;
        PyObject *item = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &count)) {
            goto done;
        }
        if (count > (uint32_t)PY_SSIZE_T_MAX) {
            PyErr_SetString(PyExc_OverflowError, "native sequence is too large");
            goto done;
        }
        values[0] = PyList_New((Py_ssize_t)count);
        if (values[0] == NULL) {
            goto done;
        }
        for (index = 0; index < (Py_ssize_t)count; index += 1) {
            uint32_t decoded = 0;
            uint32_t bytes = 0;
            if (!boltffi_python_wire_reader_u32(reader, &bytes)) {
                goto done;
            }
            decoded = bytes;
            item = boltffi_python_box_u32(decoded);
            if (item == NULL) {
                goto done;
            }
            PyList_SET_ITEM(values[0], index, item);
            item = NULL;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[1] = boltffi_python_box_u64(decoded);
        if (values[1] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[2] = boltffi_python_box_u64(decoded);
        if (values[2] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[3] = boltffi_python_box_u64(decoded);
        if (values[3] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_promote_summary_type, "PromoteSummary")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_promote_summary_type, values, 4, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    Py_XDECREF(values[2]);
    Py_XDECREF(values[3]);
    return result;
}

static PyObject *boltffi_python_decode_owned_promote_summary(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_promote_summary_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_query_options_type = NULL;

static PyObject *boltffi_python_wrapper_register_query_options(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_query_options() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_query_options_type, args[0], "QueryOptions")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_query_options(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_query_options_type, "QueryOptions")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "QueryOptions._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "QueryOptions wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_query_options(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_query_options_type, "QueryOptions")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_query_options_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_schema_def_type = NULL;

static PyObject *boltffi_python_wrapper_register_schema_def(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_schema_def() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_schema_def_type, args[0], "SchemaDef")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_schema_def(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_schema_def_type, "SchemaDef")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "SchemaDef._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "SchemaDef wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_schema_def(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_schema_def_type, "SchemaDef")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_schema_def_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_store_options_type = NULL;

static PyObject *boltffi_python_wrapper_register_store_options(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_store_options() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_store_options_type, args[0], "StoreOptions")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_store_options(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_store_options_type, "StoreOptions")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "StoreOptions._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "StoreOptions wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_store_options(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_store_options_type, "StoreOptions")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_store_options_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_verify_report_type = NULL;

static PyObject *boltffi_python_wrapper_register_verify_report(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_verify_report() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_verify_report_type, args[0], "VerifyReport")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_verify_report(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_verify_report_type, "VerifyReport")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "VerifyReport._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "VerifyReport wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_verify_report(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_verify_report_type, "VerifyReport")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_verify_report_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_write_options_type = NULL;

static PyObject *boltffi_python_wrapper_register_write_options(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_write_options() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_write_options_type, args[0], "WriteOptions")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_write_options(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_write_options_type, "WriteOptions")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "WriteOptions._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "WriteOptions wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_write_options(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_write_options_type, "WriteOptions")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_write_options_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_write_summary_type = NULL;

static PyObject *boltffi_python_wrapper_register_write_summary(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_write_summary() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_write_summary_type, args[0], "WriteSummary")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_write_summary(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *rows_written_value = NULL;
    PyObject *series_written_value = NULL;
    PyObject *partition_value = NULL;
    PyObject *sealed_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_write_summary_type, "WriteSummary")) {
        goto done;
    }
    rows_written_value = boltffi_python_get_record_field(value, "WriteSummary", "rows_written");
    if (rows_written_value == NULL) {
        goto done;
    }
    series_written_value = boltffi_python_get_record_field(value, "WriteSummary", "series_written");
    if (series_written_value == NULL) {
        goto done;
    }
    partition_value = boltffi_python_get_record_field(value, "WriteSummary", "partition");
    if (partition_value == NULL) {
        goto done;
    }
    sealed_value = boltffi_python_get_record_field(value, "WriteSummary", "sealed");
    if (sealed_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = rows_written_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    {
        PyObject *field_value = series_written_value;
        if (!boltffi_python_wire_add(&wire_len, 8)) {
            goto done;
        }
    }
    {
        PyObject *field_value = partition_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = sealed_value;
        if (!boltffi_python_wire_add(&wire_len, 1)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = rows_written_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = series_written_value;
        uint64_t parsed = 0;
        if (!boltffi_python_parse_u64(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u64(&writer, (uint64_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = partition_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = sealed_value;
        bool parsed = 0;
        if (!boltffi_python_parse_bool(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u8(&writer, parsed ? 1 : 0)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(rows_written_value);
    Py_XDECREF(series_written_value);
    Py_XDECREF(partition_value);
    Py_XDECREF(sealed_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_write_summary_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[4] = {0};
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[0] = boltffi_python_box_u64(decoded);
        if (values[0] == NULL) {
            goto done;
        }
    }
    {
        uint64_t decoded = 0;
        uint64_t bytes = 0;
        if (!boltffi_python_wire_reader_u64(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[1] = boltffi_python_box_u64(decoded);
        if (values[1] == NULL) {
            goto done;
        }
    }
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[2] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[2] == NULL) {
            goto done;
        }
    }
    {
        bool decoded = 0;
        uint8_t byte = 0;
        if (!boltffi_python_wire_reader_u8(reader, &byte)) {
            goto done;
        }
        if (byte > 1) {
            PyErr_SetString(PyExc_ValueError, "invalid BoltFFI bool");
            goto done;
        }
        decoded = byte == 1;
        values[3] = boltffi_python_box_bool(decoded);
        if (values[3] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_write_summary_type, "WriteSummary")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_write_summary_type, values, 4, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    Py_XDECREF(values[2]);
    Py_XDECREF(values[3]);
    return result;
}

static PyObject *boltffi_python_decode_owned_write_summary(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_write_summary_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}




static int boltffi_python_list_wire_str(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *sequence = NULL;

    PyObject *wire = NULL;
    boltffi_python_wire_writer writer;
    uintptr_t wire_len = 4;
    Py_ssize_t item_count = 0;
    Py_ssize_t index = 0;
    int ok = 0;
    sequence = PySequence_Fast(value, "expected sequence");
    if (sequence == NULL) {
        return 0;
    }
    item_count = PySequence_Fast_GET_SIZE(sequence);
    if (item_count > UINT32_MAX) {
        PyErr_SetString(PyExc_OverflowError, "sequence too large to encode");
        goto done;
    }

    /* sized first, so the payload is written once into one buffer */
    for (index = 0; index < item_count; index += 1) {
        Py_ssize_t len = 0;

        /* the str keeps its UTF-8, so the write pass reads it again for free */
        if (PyUnicode_AsUTF8AndSize(PySequence_Fast_GET_ITEM(sequence, index), &len) == NULL) {
            goto done;
        }

        if ((uint64_t)len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "sequence element too large to encode");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4) || !boltffi_python_wire_add(&wire_len, (uintptr_t)len)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    writer.ptr = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.len = wire_len;
    writer.offset = 0;
    if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)item_count)) {
        goto done;
    }
    for (index = 0; index < item_count; index += 1) {

        Py_ssize_t len = 0;
        const char *payload = PyUnicode_AsUTF8AndSize(PySequence_Fast_GET_ITEM(sequence, index), &len);
        if (payload == NULL) {
            goto done;
        }

        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)len)
            || !boltffi_python_wire_writer_write(&writer, (const uint8_t *)payload, (uintptr_t)len)) {
            goto done;
        }
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);

    Py_DECREF(sequence);
    return ok;
}

static PyObject *boltffi_python_list_decode_str(FfiBuf_u8 buffer) {
    boltffi_python_wire_reader reader;
    PyObject *result = NULL;
    PyObject *item = NULL;
    uint32_t item_count = 0;
    Py_ssize_t index = 0;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    if (!boltffi_python_wire_reader_u32(&reader, &item_count)) {
        goto done;
    }
    /* every element takes at least its four length bytes */
    if ((uintptr_t)item_count > (reader.len - reader.offset) / 4) {
        PyErr_SetString(PyExc_ValueError, "truncated BoltFFI wire bytes");
        goto done;
    }
    result = PyList_New((Py_ssize_t)item_count);
    if (result == NULL) {
        goto done;
    }
    for (index = 0; index < (Py_ssize_t)item_count; index += 1) {
        uint32_t len = 0;
        const uint8_t *payload = NULL;
        if (!boltffi_python_wire_reader_u32(&reader, &len)
            || !boltffi_python_wire_reader_read(&reader, len, &payload)) {
            Py_CLEAR(result);
            goto done;
        }

        item = PyUnicode_FromStringAndSize((const char *)payload, (Py_ssize_t)len);

        if (item == NULL) {
            Py_CLEAR(result);
            goto done;
        }
        PyList_SET_ITEM(result, index, item);
        item = NULL;
    }
    if (reader.offset != reader.len) {
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
        Py_CLEAR(result);
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}



static PyObject *boltffi_python_column_type_type = NULL;

static PyObject *boltffi_python_wrapper_register_column_type(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_column_type() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_column_type_type, args[0], "ColumnType")) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static int boltffi_python_wire_column_type(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_column_type_type, "ColumnType")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "ColumnType._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "ColumnType wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_column_type(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_column_type_type, "ColumnType")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_column_type_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}

static PyObject *boltffi_python_export_format_members_by_wire_tag[4] = {NULL};
static const char *boltffi_python_export_format_member_names[4] = {
    "PARQUET",
    "VORTEX",
    "FEATHER_STREAM",
    "FEATHER"
};
static const ___ExportFormat boltffi_python_export_format_member_native_values[4] = {
    0,
    1,
    2,
    3
};
static boltffi_python_c_style_enum_registration boltffi_python_export_format_registration = {
    NULL,
    4,
    boltffi_python_export_format_members_by_wire_tag,
};

static PyObject *boltffi_python_load_export_format_member(PyObject *type_object, Py_ssize_t member_index) {
    PyObject *native_value = NULL;
    PyObject *member = NULL;
    native_value = boltffi_python_box_i32(boltffi_python_export_format_member_native_values[member_index]);
    member = boltffi_python_load_c_style_enum_member(
        type_object,
        "ExportFormat",
        boltffi_python_export_format_member_names[member_index],
        native_value
    );
    Py_XDECREF(native_value);
    return member;
}

static PyObject *boltffi_python_wrapper_register_export_format(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_export_format() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_c_style_enum_registration(
        &boltffi_python_export_format_registration,
        args[0],
        "ExportFormat",
        boltffi_python_load_export_format_member
    )) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static int boltffi_python_parse_export_format(PyObject *value, ___ExportFormat *out) {
    if (!boltffi_python_expect_enum_instance(value, &boltffi_python_export_format_registration, "ExportFormat")) {
        return 0;
    }
    return boltffi_python_parse_i32(value, out);
}

static int boltffi_python_export_format_native_to_wire_tag(___ExportFormat value, int32_t *out) {
    switch (value) {
        case 0:
            *out = 0;
            return 1;
        case 1:
            *out = 1;
            return 1;
        case 2:
            *out = 2;
            return 1;
        case 3:
            *out = 3;
            return 1;
        default:
            PyErr_SetString(PyExc_ValueError, "invalid ExportFormat value");
            return 0;
    }
}

static int boltffi_python_wire_export_format(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    ___ExportFormat native_value = 0;
    uint8_t bytes[4] = {0};
    if (!boltffi_python_parse_export_format(value, &native_value)) {
        return 0;
    }
    boltffi_python_write_u32_le(bytes, (uint32_t)native_value);
    return boltffi_python_wire_fixed(bytes, 4, out_wire, out_ptr, out_len);
}

static PyObject *boltffi_python_box_export_format_from_wire_tag(int32_t wire_tag) {
    switch (wire_tag) {
        case 0:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_export_format_registration,
                0,
                "ExportFormat"
            );
        case 1:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_export_format_registration,
                1,
                "ExportFormat"
            );
        case 2:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_export_format_registration,
                2,
                "ExportFormat"
            );
        case 3:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_export_format_registration,
                3,
                "ExportFormat"
            );
        default:
            PyErr_SetString(PyExc_RuntimeError, "native enum wire tag is invalid");
            return NULL;
    }
}

static PyObject *boltffi_python_box_export_format(___ExportFormat value) {
    int32_t wire_tag = 0;
    if (!boltffi_python_export_format_native_to_wire_tag(value, &wire_tag)) {
        return NULL;
    }
    return boltffi_python_box_export_format_from_wire_tag(wire_tag);
}

static PyObject *boltffi_python_decode_owned_export_format(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    ___ExportFormat native_value = 0;
    if (!boltffi_python_validate_owned_fixed_buffer(buffer, 4)) {
        goto done;
    }
    native_value = (___ExportFormat)boltffi_python_read_u32_le(buffer.ptr);
    result = boltffi_python_box_export_format(native_value);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}

static PyObject *boltffi_python_order_policy_members_by_wire_tag[3] = {NULL};
static const char *boltffi_python_order_policy_member_names[3] = {
    "STRICT_INCREASING",
    "NON_DECREASING",
    "DROP_DUPLICATE_OR_REGRESSED"
};
static const ___OrderPolicy boltffi_python_order_policy_member_native_values[3] = {
    0,
    1,
    2
};
static boltffi_python_c_style_enum_registration boltffi_python_order_policy_registration = {
    NULL,
    3,
    boltffi_python_order_policy_members_by_wire_tag,
};

static PyObject *boltffi_python_load_order_policy_member(PyObject *type_object, Py_ssize_t member_index) {
    PyObject *native_value = NULL;
    PyObject *member = NULL;
    native_value = boltffi_python_box_i32(boltffi_python_order_policy_member_native_values[member_index]);
    member = boltffi_python_load_c_style_enum_member(
        type_object,
        "OrderPolicy",
        boltffi_python_order_policy_member_names[member_index],
        native_value
    );
    Py_XDECREF(native_value);
    return member;
}

static PyObject *boltffi_python_wrapper_register_order_policy(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_order_policy() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_c_style_enum_registration(
        &boltffi_python_order_policy_registration,
        args[0],
        "OrderPolicy",
        boltffi_python_load_order_policy_member
    )) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static int boltffi_python_parse_order_policy(PyObject *value, ___OrderPolicy *out) {
    if (!boltffi_python_expect_enum_instance(value, &boltffi_python_order_policy_registration, "OrderPolicy")) {
        return 0;
    }
    return boltffi_python_parse_i32(value, out);
}

static int boltffi_python_order_policy_native_to_wire_tag(___OrderPolicy value, int32_t *out) {
    switch (value) {
        case 0:
            *out = 0;
            return 1;
        case 1:
            *out = 1;
            return 1;
        case 2:
            *out = 2;
            return 1;
        default:
            PyErr_SetString(PyExc_ValueError, "invalid OrderPolicy value");
            return 0;
    }
}

static int boltffi_python_wire_order_policy(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    ___OrderPolicy native_value = 0;
    uint8_t bytes[4] = {0};
    if (!boltffi_python_parse_order_policy(value, &native_value)) {
        return 0;
    }
    boltffi_python_write_u32_le(bytes, (uint32_t)native_value);
    return boltffi_python_wire_fixed(bytes, 4, out_wire, out_ptr, out_len);
}

static PyObject *boltffi_python_box_order_policy_from_wire_tag(int32_t wire_tag) {
    switch (wire_tag) {
        case 0:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_order_policy_registration,
                0,
                "OrderPolicy"
            );
        case 1:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_order_policy_registration,
                1,
                "OrderPolicy"
            );
        case 2:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_order_policy_registration,
                2,
                "OrderPolicy"
            );
        default:
            PyErr_SetString(PyExc_RuntimeError, "native enum wire tag is invalid");
            return NULL;
    }
}

static PyObject *boltffi_python_box_order_policy(___OrderPolicy value) {
    int32_t wire_tag = 0;
    if (!boltffi_python_order_policy_native_to_wire_tag(value, &wire_tag)) {
        return NULL;
    }
    return boltffi_python_box_order_policy_from_wire_tag(wire_tag);
}

static PyObject *boltffi_python_decode_owned_order_policy(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    ___OrderPolicy native_value = 0;
    if (!boltffi_python_validate_owned_fixed_buffer(buffer, 4)) {
        goto done;
    }
    native_value = (___OrderPolicy)boltffi_python_read_u32_le(buffer.ptr);
    result = boltffi_python_box_order_policy(native_value);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}

static PyObject *boltffi_python_path_kind_members_by_wire_tag[4] = {NULL};
static const char *boltffi_python_path_kind_member_names[4] = {
    "SINGLE_SEGMENT",
    "SEGMENT_DIR",
    "DATASET",
    "IN_MEMORY"
};
static const ___PathKind boltffi_python_path_kind_member_native_values[4] = {
    0,
    1,
    2,
    3
};
static boltffi_python_c_style_enum_registration boltffi_python_path_kind_registration = {
    NULL,
    4,
    boltffi_python_path_kind_members_by_wire_tag,
};

static PyObject *boltffi_python_load_path_kind_member(PyObject *type_object, Py_ssize_t member_index) {
    PyObject *native_value = NULL;
    PyObject *member = NULL;
    native_value = boltffi_python_box_i32(boltffi_python_path_kind_member_native_values[member_index]);
    member = boltffi_python_load_c_style_enum_member(
        type_object,
        "PathKind",
        boltffi_python_path_kind_member_names[member_index],
        native_value
    );
    Py_XDECREF(native_value);
    return member;
}

static PyObject *boltffi_python_wrapper_register_path_kind(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_path_kind() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_c_style_enum_registration(
        &boltffi_python_path_kind_registration,
        args[0],
        "PathKind",
        boltffi_python_load_path_kind_member
    )) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static int boltffi_python_parse_path_kind(PyObject *value, ___PathKind *out) {
    if (!boltffi_python_expect_enum_instance(value, &boltffi_python_path_kind_registration, "PathKind")) {
        return 0;
    }
    return boltffi_python_parse_i32(value, out);
}

static int boltffi_python_path_kind_native_to_wire_tag(___PathKind value, int32_t *out) {
    switch (value) {
        case 0:
            *out = 0;
            return 1;
        case 1:
            *out = 1;
            return 1;
        case 2:
            *out = 2;
            return 1;
        case 3:
            *out = 3;
            return 1;
        default:
            PyErr_SetString(PyExc_ValueError, "invalid PathKind value");
            return 0;
    }
}

static int boltffi_python_wire_path_kind(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    ___PathKind native_value = 0;
    uint8_t bytes[4] = {0};
    if (!boltffi_python_parse_path_kind(value, &native_value)) {
        return 0;
    }
    boltffi_python_write_u32_le(bytes, (uint32_t)native_value);
    return boltffi_python_wire_fixed(bytes, 4, out_wire, out_ptr, out_len);
}

static PyObject *boltffi_python_box_path_kind_from_wire_tag(int32_t wire_tag) {
    switch (wire_tag) {
        case 0:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_path_kind_registration,
                0,
                "PathKind"
            );
        case 1:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_path_kind_registration,
                1,
                "PathKind"
            );
        case 2:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_path_kind_registration,
                2,
                "PathKind"
            );
        case 3:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_path_kind_registration,
                3,
                "PathKind"
            );
        default:
            PyErr_SetString(PyExc_RuntimeError, "native enum wire tag is invalid");
            return NULL;
    }
}

static PyObject *boltffi_python_box_path_kind(___PathKind value) {
    int32_t wire_tag = 0;
    if (!boltffi_python_path_kind_native_to_wire_tag(value, &wire_tag)) {
        return NULL;
    }
    return boltffi_python_box_path_kind_from_wire_tag(wire_tag);
}

static PyObject *boltffi_python_decode_owned_path_kind(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    ___PathKind native_value = 0;
    if (!boltffi_python_validate_owned_fixed_buffer(buffer, 4)) {
        goto done;
    }
    native_value = (___PathKind)boltffi_python_read_u32_le(buffer.ptr);
    result = boltffi_python_box_path_kind(native_value);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}



static PyObject *boltffi_python_callable_wrapper_boltffi_release_class_19recordshredding_ffi5Store(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t handle;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_release() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (boltffi_python_boltffi_release_class_19recordshredding_ffi5Store == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        return NULL;
    }
    if (!boltffi_python_parse_u64(args[0], &handle)) {
        return NULL;
    }
    boltffi_python_boltffi_release_class_19recordshredding_ffi5Store(handle);
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_19recordshredding_ffi5Store4open(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *path_wire = NULL;
    const uint8_t *path_ptr = NULL;
    uintptr_t path_len = 0;
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_open() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &path_wire, &path_ptr, &path_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_init_class_19recordshredding_ffi5Store4open(path_ptr, path_len, opts_ptr, opts_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(path_wire);
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_19recordshredding_ffi5Store9in_memory(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *schema_wire = NULL;
    const uint8_t *schema_ptr = NULL;
    uintptr_t schema_len = 0;
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_in_memory() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_raw(args[0], &schema_wire, &schema_ptr, &schema_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_init_class_19recordshredding_ffi5Store9in_memory(schema_ptr, schema_len, opts_ptr, opts_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(schema_wire);
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10append_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *ipc_bytes_wire = NULL;
    const uint8_t *ipc_bytes_ptr = NULL;
    uintptr_t ipc_bytes_len = 0;
    PyObject *series_wire = NULL;
    const uint8_t *series_ptr = NULL;
    uintptr_t series_len = 0;
    PyObject *series_column_wire = NULL;
    const uint8_t *series_column_ptr = NULL;
    uintptr_t series_column_len = 0;
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 5) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_append_ipc() takes 5 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &ipc_bytes_wire, &ipc_bytes_ptr, &ipc_bytes_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[2], &series_wire, &series_ptr, &series_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[3], &series_column_wire, &series_column_ptr, &series_column_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[4], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10append_ipc(receiver, ipc_bytes_ptr, ipc_bytes_len, series_ptr, series_len, series_column_ptr, series_column_len, partition_ptr, partition_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_write_summary(return_success);
done:
    Py_XDECREF(ipc_bytes_wire);
    Py_XDECREF(series_wire);
    Py_XDECREF(series_column_wire);
    Py_XDECREF(partition_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    uint64_t out_stream_addr;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 3) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_open_arrow_stream() takes 3 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }
    if (!boltffi_python_parse_u64(args[2], &out_stream_addr)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream(receiver, opts_ptr, opts_len, out_stream_addr);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    Py_INCREF(Py_None);
    result = Py_None;
done:
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store5flush(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_flush() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5flush(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10checkpoint(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_checkpoint() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10checkpoint(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store4seal(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_seal() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store4seal(receiver, partition_ptr, partition_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(partition_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store7promote(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    bool delete_source;
    PyObject *merge_wire = NULL;
    const uint8_t *merge_ptr = NULL;
    uintptr_t merge_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 4) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_promote() takes 4 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }
    if (!boltffi_python_parse_bool(args[2], &delete_source)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[3], &merge_wire, &merge_ptr, &merge_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7promote(receiver, partition_ptr, partition_len, delete_source, merge_ptr, merge_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_promote_summary(return_success);
done:
    Py_XDECREF(partition_wire);
    Py_XDECREF(merge_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store7compact(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_compact() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7compact(receiver, partition_ptr, partition_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_compact_summary(return_success);
done:
    Py_XDECREF(partition_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store6export(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *dest_wire = NULL;
    const uint8_t *dest_ptr = NULL;
    uintptr_t dest_len = 0;
    ___ExportFormat format;
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 4) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_export() takes 4 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[1], &dest_wire, &dest_ptr, &dest_len)) {
        goto done;
    }
    if (!boltffi_python_parse_export_format(args[2], &format)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[3], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6export(receiver, dest_ptr, dest_len, format, opts_ptr, opts_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_export_summary(return_success);
done:
    Py_XDECREF(dest_wire);
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_raw_wire(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10partitions(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_partitions() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store10partitions(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_list_decode_str(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store6series(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_series() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6series(receiver, partition_ptr, partition_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_list_decode_str(return_success);
done:
    Py_XDECREF(partition_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store7inspect(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_inspect() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store7inspect(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_raw_wire(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store6verify(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_verify() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store6verify(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_raw_wire(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store5close(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_store_close() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_19recordshredding_ffi5Store5close(receiver);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    Py_INCREF(Py_None);
    result = Py_None;
done:
    Py_XDECREF(error);
    return result;
}


static int boltffi_python_bind_host_state(void) {
    return 1;
}

static void boltffi_python_release_host_state(void) {
    Py_CLEAR(boltffi_python_column_def_type);
    Py_CLEAR(boltffi_python_compact_summary_type);
    Py_CLEAR(boltffi_python_export_summary_type);
    Py_CLEAR(boltffi_python_ffi_error_type);
    Py_CLEAR(boltffi_python_inspect_report_type);
    Py_CLEAR(boltffi_python_promote_summary_type);
    Py_CLEAR(boltffi_python_query_options_type);
    Py_CLEAR(boltffi_python_schema_def_type);
    Py_CLEAR(boltffi_python_store_options_type);
    Py_CLEAR(boltffi_python_verify_report_type);
    Py_CLEAR(boltffi_python_write_options_type);
    Py_CLEAR(boltffi_python_write_summary_type);
    Py_CLEAR(boltffi_python_column_type_type);
    boltffi_python_clear_c_style_enum_registration(&boltffi_python_export_format_registration);
    boltffi_python_clear_c_style_enum_registration(&boltffi_python_order_policy_registration);
    boltffi_python_clear_c_style_enum_registration(&boltffi_python_path_kind_registration);

    Py_CLEAR(boltffi_python_wire_codecs);

}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi7compact(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *root_wire = NULL;
    const uint8_t *root_ptr = NULL;
    uintptr_t root_len = 0;
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "compact() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi7compact == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &root_wire, &root_ptr, &root_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi7compact(root_ptr, root_len, partition_ptr, partition_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_compact_summary(return_success);
done:
    Py_XDECREF(root_wire);
    Py_XDECREF(partition_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi6export(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *src_wire = NULL;
    const uint8_t *src_ptr = NULL;
    uintptr_t src_len = 0;
    PyObject *dest_wire = NULL;
    const uint8_t *dest_ptr = NULL;
    uintptr_t dest_len = 0;
    ___ExportFormat format;
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 4) {
        PyErr_Format(PyExc_TypeError, "export() takes 4 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi6export == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &src_wire, &src_ptr, &src_len)) {
        goto done;
    }
    if (!boltffi_python_wire_string(args[1], &dest_wire, &dest_ptr, &dest_len)) {
        goto done;
    }
    if (!boltffi_python_parse_export_format(args[2], &format)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[3], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi6export(src_ptr, src_len, dest_ptr, dest_len, format, opts_ptr, opts_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_export_summary(return_success);
done:
    Py_XDECREF(src_wire);
    Py_XDECREF(dest_wire);
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi7inspect(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *path_wire = NULL;
    const uint8_t *path_ptr = NULL;
    uintptr_t path_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "inspect() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi7inspect == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &path_wire, &path_ptr, &path_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi7inspect(path_ptr, path_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_raw_wire(return_success);
done:
    Py_XDECREF(path_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi17open_arrow_stream(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *path_wire = NULL;
    const uint8_t *path_ptr = NULL;
    uintptr_t path_len = 0;
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    uint64_t out_stream_addr;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 3) {
        PyErr_Format(PyExc_TypeError, "open_arrow_stream() takes 3 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &path_wire, &path_ptr, &path_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }
    if (!boltffi_python_parse_u64(args[2], &out_stream_addr)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi17open_arrow_stream(path_ptr, path_len, opts_ptr, opts_len, out_stream_addr);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    Py_INCREF(Py_None);
    result = Py_None;
done:
    Py_XDECREF(path_wire);
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi7promote(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *root_wire = NULL;
    const uint8_t *root_ptr = NULL;
    uintptr_t root_len = 0;
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    bool delete_source;
    PyObject *merge_wire = NULL;
    const uint8_t *merge_ptr = NULL;
    uintptr_t merge_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 4) {
        PyErr_Format(PyExc_TypeError, "promote() takes 4 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi7promote == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &root_wire, &root_ptr, &root_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }
    if (!boltffi_python_parse_bool(args[2], &delete_source)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[3], &merge_wire, &merge_ptr, &merge_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi7promote(root_ptr, root_len, partition_ptr, partition_len, delete_source, merge_ptr, merge_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_promote_summary(return_success);
done:
    Py_XDECREF(root_wire);
    Py_XDECREF(partition_wire);
    Py_XDECREF(merge_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi10promote_to(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *active_root_wire = NULL;
    const uint8_t *active_root_ptr = NULL;
    uintptr_t active_root_len = 0;
    PyObject *cold_root_wire = NULL;
    const uint8_t *cold_root_ptr = NULL;
    uintptr_t cold_root_len = 0;
    PyObject *partition_wire = NULL;
    const uint8_t *partition_ptr = NULL;
    uintptr_t partition_len = 0;
    bool delete_source;
    PyObject *merge_wire = NULL;
    const uint8_t *merge_ptr = NULL;
    uintptr_t merge_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 5) {
        PyErr_Format(PyExc_TypeError, "promote_to() takes 5 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi10promote_to == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &active_root_wire, &active_root_ptr, &active_root_len)) {
        goto done;
    }
    if (!boltffi_python_wire_string(args[1], &cold_root_wire, &cold_root_ptr, &cold_root_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[2], &partition_wire, &partition_ptr, &partition_len)) {
        goto done;
    }
    if (!boltffi_python_parse_bool(args[3], &delete_source)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[4], &merge_wire, &merge_ptr, &merge_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi10promote_to(active_root_ptr, active_root_len, cold_root_ptr, cold_root_len, partition_ptr, partition_len, delete_source, merge_ptr, merge_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_promote_summary(return_success);
done:
    Py_XDECREF(active_root_wire);
    Py_XDECREF(cold_root_wire);
    Py_XDECREF(partition_wire);
    Py_XDECREF(merge_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi6verify(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *path_wire = NULL;
    const uint8_t *path_ptr = NULL;
    uintptr_t path_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "verify() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi6verify == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &path_wire, &path_ptr, &path_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi6verify(path_ptr, path_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_raw_wire(return_success);
done:
    Py_XDECREF(path_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi9write_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *path_wire = NULL;
    const uint8_t *path_ptr = NULL;
    uintptr_t path_len = 0;
    PyObject *ipc_bytes_wire = NULL;
    const uint8_t *ipc_bytes_ptr = NULL;
    uintptr_t ipc_bytes_len = 0;
    PyObject *opts_wire = NULL;
    const uint8_t *opts_ptr = NULL;
    uintptr_t opts_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 3) {
        PyErr_Format(PyExc_TypeError, "write_ipc() takes 3 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &path_wire, &path_ptr, &path_len)) {
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &ipc_bytes_wire, &ipc_bytes_ptr, &ipc_bytes_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[2], &opts_wire, &opts_ptr, &opts_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_19recordshredding_ffi9write_ipc(path_ptr, path_len, ipc_bytes_ptr, ipc_bytes_len, opts_ptr, opts_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_write_summary(return_success);
done:
    Py_XDECREF(path_wire);
    Py_XDECREF(ipc_bytes_wire);
    Py_XDECREF(opts_wire);
    Py_XDECREF(error);
    return result;
}



static PyMethodDef boltffi_python_methods[] = {

    {"_register_wire_codec", (PyCFunction)boltffi_python_register_wire_codec, METH_VARARGS, NULL},

    {"_initialize_loader", (PyCFunction)boltffi_python_initialize_loader, METH_O, NULL},
    {"_register_column_def", (PyCFunction)boltffi_python_wrapper_register_column_def, METH_FASTCALL, NULL},
    {"_register_compact_summary", (PyCFunction)boltffi_python_wrapper_register_compact_summary, METH_FASTCALL, NULL},
    {"_register_export_summary", (PyCFunction)boltffi_python_wrapper_register_export_summary, METH_FASTCALL, NULL},
    {"_register_ffi_error", (PyCFunction)boltffi_python_wrapper_register_ffi_error, METH_FASTCALL, NULL},
    {"_register_inspect_report", (PyCFunction)boltffi_python_wrapper_register_inspect_report, METH_FASTCALL, NULL},
    {"_register_promote_summary", (PyCFunction)boltffi_python_wrapper_register_promote_summary, METH_FASTCALL, NULL},
    {"_register_query_options", (PyCFunction)boltffi_python_wrapper_register_query_options, METH_FASTCALL, NULL},
    {"_register_schema_def", (PyCFunction)boltffi_python_wrapper_register_schema_def, METH_FASTCALL, NULL},
    {"_register_store_options", (PyCFunction)boltffi_python_wrapper_register_store_options, METH_FASTCALL, NULL},
    {"_register_verify_report", (PyCFunction)boltffi_python_wrapper_register_verify_report, METH_FASTCALL, NULL},
    {"_register_write_options", (PyCFunction)boltffi_python_wrapper_register_write_options, METH_FASTCALL, NULL},
    {"_register_write_summary", (PyCFunction)boltffi_python_wrapper_register_write_summary, METH_FASTCALL, NULL},
    {"_register_column_type", (PyCFunction)boltffi_python_wrapper_register_column_type, METH_FASTCALL, NULL},
    {"_register_export_format", (PyCFunction)boltffi_python_wrapper_register_export_format, METH_FASTCALL, NULL},
    {"_register_order_policy", (PyCFunction)boltffi_python_wrapper_register_order_policy, METH_FASTCALL, NULL},
    {"_register_path_kind", (PyCFunction)boltffi_python_wrapper_register_path_kind, METH_FASTCALL, NULL},
    {"_boltffi_store_release", (PyCFunction)boltffi_python_callable_wrapper_boltffi_release_class_19recordshredding_ffi5Store, METH_FASTCALL, NULL},
    {"_boltffi_store_open", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_19recordshredding_ffi5Store4open, METH_FASTCALL, NULL},
    {"_boltffi_store_in_memory", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_19recordshredding_ffi5Store9in_memory, METH_FASTCALL, NULL},
    {"_boltffi_store_append_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10append_ipc, METH_FASTCALL, NULL},
    {"_boltffi_store_open_arrow_stream", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store17open_arrow_stream, METH_FASTCALL, NULL},
    {"_boltffi_store_flush", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store5flush, METH_FASTCALL, NULL},
    {"_boltffi_store_checkpoint", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10checkpoint, METH_FASTCALL, NULL},
    {"_boltffi_store_seal", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store4seal, METH_FASTCALL, NULL},
    {"_boltffi_store_promote", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store7promote, METH_FASTCALL, NULL},
    {"_boltffi_store_compact", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store7compact, METH_FASTCALL, NULL},
    {"_boltffi_store_export", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store6export, METH_FASTCALL, NULL},
    {"_boltffi_store_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_store_partitions", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store10partitions, METH_FASTCALL, NULL},
    {"_boltffi_store_series", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store6series, METH_FASTCALL, NULL},
    {"_boltffi_store_inspect", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store7inspect, METH_FASTCALL, NULL},
    {"_boltffi_store_verify", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store6verify, METH_FASTCALL, NULL},
    {"_boltffi_store_close", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_19recordshredding_ffi5Store5close, METH_FASTCALL, NULL},
    {"compact", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi7compact, METH_FASTCALL, NULL},
    {"export", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi6export, METH_FASTCALL, NULL},
    {"inspect", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi7inspect, METH_FASTCALL, NULL},
    {"open_arrow_stream", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi17open_arrow_stream, METH_FASTCALL, NULL},
    {"promote", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi7promote, METH_FASTCALL, NULL},
    {"promote_to", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi10promote_to, METH_FASTCALL, NULL},
    {"verify", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi6verify, METH_FASTCALL, NULL},
    {"write_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_19recordshredding_ffi9write_ipc, METH_FASTCALL, NULL},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef boltffi_python_module = {
    PyModuleDef_HEAD_INIT,
    "_native",
    NULL,
    -1,
    boltffi_python_methods,
    NULL,
    NULL,
    NULL,
    boltffi_python_free_module
};

PyMODINIT_FUNC PyInit__native(void) {
    PyObject *module = PyModule_Create(&boltffi_python_module);
    if (module == NULL) {
        return NULL;
    }
    return module;
}