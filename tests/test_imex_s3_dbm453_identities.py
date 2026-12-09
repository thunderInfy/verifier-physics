"""EXPLORATORY output check (no verdict depends on it): benchmark/imex_s3/exploratory/DBM453_IDENTITIES.json is what
dbm453_identities.py computes from the committed IMEX stage 2 inputs (the script takes under a second, so it is
rerun), and the committed .md is its rendering."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "imex_s3" / "exploratory"

# Every exact quantity in the output is an int, bool, str (rationals are written as strings) or a container of them.
# The only JSON floats are float64 diagnostics (the lstsq coefficients under float_diagnostic.dependent and the
# float residuals), whose last digits depend on the machine / BLAS build, so only those get a tolerance.
REL_TOL, ABS_TOL = 1e-10, 1e-12


def same_up_to_float_noise(a, b, path="$"):
    """Raise AssertionError at the first difference between two JSON-like values: exact for everything except
    float vs float, which is compared with math.isclose(rel_tol=1e-10, abs_tol=1e-12). Dict key sets, list lengths
    and types (bool is not int, int is not float) must match exactly."""
    if isinstance(a, float) and isinstance(b, float):
        assert math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL), f"{path}: {a!r} != {b!r}"
        return
    assert type(a) is type(b), f"{path}: type {type(a).__name__} != {type(b).__name__}"
    if isinstance(a, dict):
        assert set(a) == set(b), f"{path}: keys differ: {sorted(set(a) ^ set(b))}"
        for k in a:
            same_up_to_float_noise(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), f"{path}: length {len(a)} != {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            same_up_to_float_noise(x, y, f"{path}[{i}]")
    else:
        assert a == b, f"{path}: {a!r} != {b!r}"


def test_comparator_float_noise_passes():
    a = {"rank": 13, "dep": {"X": {"K": 0.9999999999999976, "L": 1.0000000000000007, "Z": 0.0}}}
    b = {"rank": 13, "dep": {"X": {"K": 0.9999999999999978, "L": 1.0000000000000002, "Z": 1e-15}}}
    same_up_to_float_noise(a, b)
    same_up_to_float_noise([1.0], [1.0 + 1e-15])


@pytest.mark.parametrize("a, b", [
    ({"x": 1.0}, {"x": 1.000001}),                      # a 1e-6 float difference
    ({"x": 0.0}, {"x": 1e-6}),
    ({"rank": 13}, {"rank": 12}),                       # a differing rank
    ({"kept": ["A", "B"]}, {"kept": ["A", "C"]}),       # a differing condition set
    ({"kept": ["A", "B"]}, {"kept": ["B", "A"]}),       # order is kept exact too
    ({"kept": ["A"]}, {"kept": ["A", "B"]}),
    ({"c": "1/3"}, {"c": "1/3000000000000001"}),        # rationals are strings: exact
    ({"ok": True}, {"ok": False}),
    ({"ok": True}, {"ok": 1}),                          # bool vs int
    ({"n": 1}, {"n": 1.0}),                             # int vs float
    ({"a": 1}, {"a": 1, "b": 2}),                       # key sets
    ({"x": None}, {"x": 0.0}),
])
def test_comparator_rejects_real_differences(a, b):
    with pytest.raises(AssertionError):
        same_up_to_float_noise(a, b)


def _load():
    spec = importlib.util.spec_from_file_location("dbm453_identities", DIR / "dbm453_identities.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_committed_json_matches_a_rerun():
    mod = _load()
    old = json.loads((DIR / "DBM453_IDENTITIES.json").read_text())
    assert old["label"].startswith("EXPLORATORY")
    assert old["input_sha256"] == hashlib.sha256((ROOT / old["input"]).read_bytes()).hexdigest()
    assert old["run1_sha256"] == hashlib.sha256((ROOT / old["run1"]).read_bytes()).hexdigest()
    new = mod.run()
    new["source_ties"] = mod.source_ties()
    same_up_to_float_noise(mod.comparable(old), mod.comparable(new))


def test_committed_md_is_the_rendering():
    mod = _load()
    old = json.loads((DIR / "DBM453_IDENTITIES.json").read_text())
    assert (DIR / "DBM453_IDENTITIES.md").read_text() == mod.render_md(old)


def test_headline_facts():
    d = json.loads((DIR / "DBM453_IDENTITIES.json").read_text())
    t = d["tie_sets"]
    assert [set(t[k]["jacobian_rank_random_points"].values()) for k in ("T0", "T1", "T2")] == [{20}, {10}, {5}]
    assert not any(e["in_span"] for e in t["T0"]["dependent"].values())
    assert all(e["in_span"] and e["residual_identity"] for e in t["T2"]["dependent"].values())
    assert all(e["integer_combination"]["residual_identity"] for e in t["T2"]["dependent"].values()
               if "integer_combination" in e)
