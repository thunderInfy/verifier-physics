"""EXPLORATORY output check (no verdict depends on it): benchmark/imex_s3/exploratory/ctie_rowsum.json is what
ctie_rowsum.py computes from the committed run_1.json (exact rationals, compared exactly), and the .md its rendering."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "benchmark" / "imex_s3" / "exploratory"


def _load():
    spec = importlib.util.spec_from_file_location("ctie_rowsum", DIR / "ctie_rowsum.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_committed_output_matches_a_rerun():
    mod = _load()
    old = json.loads((DIR / "ctie_rowsum.json").read_text(encoding="utf-8"))
    new = mod.compute()
    assert old == new
    assert old["label"].startswith("EXPLORATORY")
    assert (DIR / "ctie_rowsum.md").read_text(encoding="utf-8") == mod.render(old)
    assert old["zero_in_range_rows_2_to_s"] is True
