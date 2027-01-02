import sys

from setuptools import Extension, setup

extension_compile_args = ["/std:c11", "/experimental:c11atomics"] if sys.platform == "win32" else []
native_lib = "recordshredding_ffi.dll" if sys.platform == "win32" else "librecordshredding_ffi.so"

setup(
    name="recordshredding",
    version="0.3.0",
    python_requires=">=3.11",
    packages=["recordshredding", "_recordshredding_native"],
    package_data={
        "recordshredding": ["py.typed", "*.pyi"],
        "_recordshredding_native": ["py.typed", "*.pyi", native_lib],
    },
    ext_modules=[
        Extension(
            "_recordshredding_native._native",
            sources=["_recordshredding_native/_native.c"],
            extra_compile_args=extension_compile_args,
        ),
    ],
    zip_safe=False,
)
