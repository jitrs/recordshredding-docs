"""Verify every production script under `examples/` runs cleanly in an isolated working directory."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

PKG_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = PKG_ROOT / "examples"
EXAMPLE_SCRIPTS = sorted(EXAMPLES_DIR.glob("*.py"))


@pytest.mark.parametrize("script", EXAMPLE_SCRIPTS, ids=lambda p: p.name)
def test_example_script_runs_cleanly(script: Path, tmp_path: Path) -> None:
    spec = importlib.util.find_spec("recordshredding")
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    if spec is None or (
        spec.origin is not None and Path(spec.origin).resolve().is_relative_to(PKG_ROOT.resolve())
    ):
        existing_pp = env.get("PYTHONPATH")
        env["PYTHONPATH"] = (
            f"{PKG_ROOT}{os.pathsep}{existing_pp}" if existing_pp else str(PKG_ROOT)
        )
    res = subprocess.run(
        [sys.executable, str(script)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res.returncode == 0, f"{script.name} failed (exit={res.returncode}):\n{res.stderr}"
    assert res.stdout.strip(), f"{script.name} produced no output"
