# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Builds and runs the PC test of the firmware's board-independent part (needs g++)."""
import shutil
import subprocess
from pathlib import Path

import pytest


def test_firmware_core(tmp_path):
    compiler = shutil.which("g++") or shutil.which("c++")
    if compiler is None:
        pytest.skip("no C++ compiler")
    source = Path(__file__).parent / "firmware" / "test_core.cpp"
    program = tmp_path / "test_core"
    subprocess.run([compiler, "-std=c++11", "-Wall", "-Wextra", "-O1", "-o", str(program), str(source)], check=True)
    result = subprocess.run([str(program)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
