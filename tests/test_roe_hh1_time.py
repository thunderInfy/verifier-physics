"""research/milestone-sw/ROE_HH1_TIME.md: the exact certificates of the proof, its lemmas on random pairs, a few whole runs."""
import importlib.util
import math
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


def test_the_identities_are_proved(time_script):
    """Each grid has more points in each variable than the degree there, so zero on the grid means zero everywhere."""
    points = 0
    for name in time_script.IDENTITIES:
        proved, degree, size = time_script.identity(name)
        assert proved and size == math.prod(n + 1 for n in degree), name
        points += size
    assert f"({points} points in all)" in TEXT


def test_degree_bounds(time_script):
    x, y = time_script.Degree((1, 0), (0, 0)), time_script.Degree((0, 1), (0, 0))
    z = (1 - x * y)**2 / (x + 3) - y / x  # [x (1 - x y)^2 - y (x + 3)] / (x (x + 3))
    assert z.n == (3, 2) and z.d == (2, 0)
    assert (5 / x).n == (0, 0) and (5 / x).d == (1, 0)


@pytest.mark.parametrize("name, part, wrong", [
    ("flux in T1", "remainder", lambda f: lambda size, r, u, v: f(-size, r, u, v)),  # wrong sign of the rest
    ("flux in T2", "remainder", lambda f: lambda size, r, u, v: f(-size, r, u, v)),
    ("flux in T1", "remainder", lambda f: lambda size, r, u, v: (0, 0)),  # "between F and L" without a rest
    ("flux in T2", "remainder", lambda f: lambda size, r, u, v: (0, 0)),
    ("flux in T1", "t1_inflow", lambda f: lambda r, c, u, v: tuple(-z for z in f(r, c, u, v))),
    ("flux in T2", "t2_shallow", lambda f: lambda r, c, v, tau: f(r, c, v, -tau)),
    ("losses in Z", "m0b", lambda f: lambda r, z, w: [e + Q(1, 100) for e in f(r, z, w)]),
    ("losses in Z", "m0c", lambda f: lambda r, z, w: f(r, -z, w)),
    ("slacks of J1-J3", "j3c_rest", lambda f: lambda r, t, w: f(r, t, w) + t * t),
    ("slacks of J1-J3", "j2b", lambda f: lambda r, t, w: f(r, t, -w))])
def test_a_wrong_formula_is_refused(time_script, monkeypatch, name, part, wrong):
    right = getattr(time_script, part)

    def mutant(*z):  # the degree bounds stay those of the right formula
        return (right if any(isinstance(e, time_script.Degree) for e in z) else wrong(right))(*z)
    monkeypatch.setattr(time_script, part, mutant)
    assert not time_script.identity(name)[0]


def test_pressure_on_the_deep_cell(time_script):
    """The bound x/3 is false, 2x/3 is what the page proves; and the new depth can be below x^3/(M + x), not below x^3/(2S)."""
    after, speed = time_script.deep_cell(1e-9, 0, 1.418)
    assert 1 / 3 < speed < 2 / 3 and "gives 0.3526x" in TEXT and f"{float(speed):.4f}" == "0.3526"
    after, _ = time_script.deep_cell(1e-9, -9, 10)
    assert 1 / 20 < after < 1 / 11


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
    assert got["speed from the pressure, deep cell, both waves fixed"] < 2 / 3
    assert got["-v after minus V, T1, v < 0"] < 1 / 3 and got["mbar/S, alpha <= c - y"] < 1
    assert got["loss of the deep cell/(S lam), T2"] < 1.09
    assert got["minus shallow cell after/(bound of section 4), T2"] < -1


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
