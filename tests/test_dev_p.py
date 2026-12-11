"""The number p of the development rerun (benchmark/later_readings/dev_p.py). DEVELOPMENT, NOT A RESULT.

Recomputes p, the endpoint and the size of set 5 from the dev verdict files and checks RESULTS_dev.md. Counts only:
no item id, claim text or source is read out or printed here.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LATER = ROOT / "benchmark" / "later_readings"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


D = _load("dev_p_under_test", LATER / "dev_p.py")


def test_the_dev_verdict_files_are_committed():
    """They are on main and the tests below read them (they used to skip without them: see tests/SKIPS.md)."""
    assert all((LATER / f"verdicts_dev_{p}_{r}.json").is_file() for p in D.PARTS for r in D.READERS)


def test_wilson_and_size_rule():
    lo, hi = D.wilson(0, 10)
    assert lo == 0.0                                                # k = 0: upper bound z^2 / (n + z^2)
    assert math.isclose(hi, 3.841459 / (10 + 3.841459), rel_tol=1e-5)
    lo, hi = D.wilson(5, 10)
    assert math.isclose(lo + hi, 1.0) and math.isclose(lo, 0.2366, abs_tol=1e-4)
    assert D.size(0, 100) is None                                   # p = 0: stop rule
    k, n = 10, 100                                                  # p = 0.1, p/2 = 0.05, Wilson lower 0.0552
    assert D.size(k, n) == math.ceil(30 / min(0.05, D.wilson(k, n)[0])) == 600
    assert D.set5({"v3": {"r1": {"decided": 0, "all": 10}}, "v4": {"r1": {"decided": 5, "all": 10}}})["stop"]
    s = D.set5({"v3": {"r1": {"decided": 10, "all": 100}}, "v4": {"r1": {"decided": 5, "all": 10}}})
    assert not s["stop"] and s["n"] == max(s["sizes"].values()) == 600


def test_p_recomputed_from_the_verdict_files():
    nums = D.numbers()
    for part in D.PARTS:
        pin = D.L.load_pin(D.DEV, part)
        n_items = sum(1 for r in (ROOT / pin["view"]).read_text().splitlines() if r.strip())
        for r in D.READERS:
            v = json.loads((ROOT / pin["verdicts"][r]).read_text())
            x = nums[part][r]
            decided = sum(f["printed"] in ("VERIFIED", "REFUTED") for f in v["fields"])
            assert x["all"] == 2 * n_items and x["decided"] == decided
            assert x["p"] == Fraction(decided, 2 * n_items)
            assert x["new_kinds"] + x["older_kinds"] == decided
            assert x["match"] + x["wrong"] == x["endpoint_decided"] <= decided
            assert x["chosen_decided"] == 0, "a writer-chosen dt reached a decided field: a finding"


def test_results_dev_page_is_what_the_script_writes():
    text = (LATER / "RESULTS_dev.md").read_text()
    assert text.startswith("# DEVELOPMENT, NOT A RESULT")
    commit = re.search(r"Tree when generated: `([0-9a-f]+)`", text)[1]
    assert D.page(commit=commit) == text
