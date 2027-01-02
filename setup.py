import sys

from setuptools import Extension, setup

extension_compile_args = ["/std:c11", "/experimental:c11atomics"] if sys.platform == "win32" else []

setup(
    name="recordshredding_ffi",
    version="0.3.0",
    python_requires=">=3.10",
    packages=["_recordshredding_native"],
    package_data={ "_recordshredding_native": ["py.typed", "*.pyi", "*.dll", "*.dylib", "*.so"] },
    ext_modules=[
        Extension(
            "_recordshredding_native._native",
            sources=["_recordshredding_native/_native.c"],
            extra_compile_args=extension_compile_args,
        ),
    ],
    zip_safe=False,
)
