"""research/milestone-sw/ROE_HH1_TIME.md: the exact certificates of the proof, its lemmas on random pairs, a few whole runs."""
import importlib.util
import re
from fractions import Fraction as Q
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "research" / "milestone-sw"
TEXT = (HERE / "ROE_HH1_TIME.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def time_script():
    spec = importlib.util.spec_from_file_location("roe_hh1_time_under_test", HERE / "roe_hh1_time.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_certificate_is_proved(time_script):
    assert len(time_script.CERTIFICATES) == 8
    for name in time_script.CERTIFICATES:
        proved, boxes, deepest = time_script.certify(name)
        assert proved and f"| {name} | {boxes} | {deepest} |" in TEXT, (name, boxes, deepest)


def test_the_certified_expressions_are_the_inequalities(time_script):
    assert time_script.identities(60) == 60


def test_a_false_inequality_is_not_certified(time_script, monkeypatch):
    """With the weight 1/5 in V instead of 1/7, V can grow in the limit, and the bisection must not end well."""
    monkeypatch.setattr(time_script, "G", Q(1, 5))
    monkeypatch.setattr(time_script, "DEPTH", 20)
    assert not all(time_script.certify(name)[0] for name in time_script.CERTIFICATES if name.startswith("J"))


def test_lemmas_on_random_pairs(time_script):
    got = {name: value for name, (_, value) in time_script.sweep(100000).items()}
    for name in ("growth of V, D > 0", "growth of V, D <= 0", "growth of max|u|, D <= 0"):
        assert got[name] < 1
    assert got["max|u| after minus max(max|u|, 23 V), D > 0"] < 1
    assert got["largest depth after, D > 0"] <= 1 + 1e-12
    assert got["largest depth after, D <= 0"] > 2  # so the depth bound does need an argument
    assert all(value < -0.1 for name, value in got.items() if name.startswith("minus"))
    assert got["lam mbar, D <= 0"] <= 2 / 3 + 1e-12


def test_formula_with_both_waves_fixed(time_script):
    used, gap = time_script.formula_gap(count=30)
    assert used == 30 and gap < 1e-55


def test_depth_weight(time_script):
    assert time_script.shocks(5) < 1e-35
    for count, sampled, searched, exact in time_script.weight_growth(n=60000, keep=200, rounds=60, recheck=2).values():
        assert count > 10000 and max(sampled, searched) < 1e-9 and exact < 1e-30


def test_runs(time_script):
    assert sum(count for _, count, _ in time_script.RUNS) == 290 and "290 of them" in TEXT
    line, gap = time_script.run_row(8, 15, Q(2, 3))
    assert line in TEXT and gap < 1e-20
    for cells, count, cfl in time_script.RUNS:
        assert re.search(rf"^\| {cells} \| {cfl} \| {count} \|", TEXT, re.M)
