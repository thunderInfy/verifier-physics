"""Load the A3' DRAFT reader (benchmark/ec_s4/a3prime/reader) into sys.modules under the reader's module names, so
that unchanged harnesses which import `ec_check` etc. (review_r2/r2_run.py, differential/diff_run.py) run on the
draft. Import this module first; it refuses if a frozen reader module is already loaded."""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAFT = HERE / "reader"
MODULES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4")

for m in MODULES:
    if m in sys.modules and Path(sys.modules[m].__file__).resolve().parent != DRAFT:
        raise RuntimeError(f"{m} already loaded from {sys.modules[m].__file__}")
sys.path.insert(0, str(DRAFT))
for m in MODULES:
    importlib.import_module(m)


def check():
    """Every reader module in use is the draft's (call after the harness ran)."""
    bad = {m: sys.modules[m].__file__ for m in MODULES
           if m in sys.modules and Path(sys.modules[m].__file__).resolve().parent != DRAFT}
    if bad:
        raise RuntimeError(f"not the draft reader: {bad}")
    return True
