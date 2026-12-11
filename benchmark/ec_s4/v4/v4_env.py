"""Load the v4 reader (benchmark/ec_s4/v4/reader) into sys.modules under the reader's module names, so that unchanged
harnesses which import `ec_check` etc. (review_r2/r2_run.py) run on v4. Import this module first; it refuses if a
reader module is already loaded from another directory. (As benchmark/ec_s4/a3prime/draft_env.py did for A3'.)"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE / "reader"
MODULES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4")

for m in MODULES:
    if m in sys.modules and Path(sys.modules[m].__file__).resolve().parent != V4:
        raise RuntimeError(f"{m} already loaded from {sys.modules[m].__file__}")
sys.path.insert(0, str(V4))
for m in MODULES:
    importlib.import_module(m)


def check():
    """Every reader module in use is v4's (call after the harness ran)."""
    bad = {m: sys.modules[m].__file__ for m in MODULES
           if m in sys.modules and Path(sys.modules[m].__file__).resolve().parent != V4}
    if bad:
        raise RuntimeError(f"not the v4 reader: {bad}")
    return True
