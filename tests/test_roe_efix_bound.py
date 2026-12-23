"""research/milestone-sw/ROE_EFIX_BOUND.md: every case bound of the proof on random pairs, the constants, the families."""
import importlib.util
import math
from fractions import Fraction as Q
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "research" / "milestone-sw"
TEXT = (HERE / "ROE_EFIX_BOUND.md").read_text(encoding="utf-8")


def load(name):
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def bound():
    return load("roe_efix_bound")


@pytest.fixture(scope="module")
def swept(bound):
    return bound.sweep(batches=4)


def test_every_case_bound_holds(bound, swept):
    assert len(swept) == 22
    for name, (count, gap, _, _) in swept.items():
        assert count > 1000 and gap <= bound.TOL, (name, count, gap)


def test_the_sweep_gets_close_to_both_constants(bound, swept):
    for fix, near in (("hh1", 1.49), ("hh2", 1.124)):
        _, _, ratio, where = swept[fix, "all: M <= kappa W"]
        assert near < ratio < bound.KAPPA[fix]
        assert abs(bound.precise_ratio(where, fix) - ratio) < 1e-8


def test_a_smaller_constant_would_be_caught(bound, monkeypatch):
    monkeypatch.setattr(bound, "KAPPA", {"hh1": 1.49, "hh2": 1.12})
    found = bound.sweep(batches=2)
    assert all(found[fix, "all: M <= kappa W"][1] > bound.TOL for fix in ("hh1", "hh2"))


def test_flux_agrees_with_the_scheme_of_roe_efix(bound):
    import numpy as np
    other = load("roe_efix")
    for h, m, k, n in other.sample(200):
        for fix in bound.FIXES:
            want = other.middle_flux(*(np.array([z]) for z in (h, m, k, n)), fix)
            got = bound.fluxes(h, m / h, k, n / k, fix)
            assert all(abs(a - b[0]) < 1e-12 for a, b in zip(got, want))


def test_constant_of_the_second_fix(bound):
    t, low, top = bound.kappa2()
    assert top - low < Q(1, 10**15) and low > Q(9, 8)
    assert abs(float(low) - bound.KAPPA["hh2"]) < 1e-12
    assert "κ₂ = 1.125415529…" in TEXT and f"{float(low):.12f}".startswith("1.125415529")
    assert "t* = 0.119023333…" in TEXT and f"{float(t):.12f}".startswith("0.119023333")
    assert "0.888560690…" in TEXT and f"{float(1 / top):.12f}".startswith("0.888560690")
    assert bound.K(Q(1, 7), bound.exact_sqrt) == 9 + Q(1, 343)


def test_families_reach_the_constants(bound):
    t = float(bound.kappa2()[0])
    for fix, s, V in (("hh1", 0.01, 1e4), ("hh1", 0.001, 1e6), ("hh2", t, 1e4), ("hh2", t, 1e6)):
        got = bound.loss(s, V, fix)
        assert got < bound.KAPPA[fix] and f"{got:.8f}" in TEXT


def test_eight_ninths_is_too_large_for_the_second_fix(bound):
    depth = 1 - Q(8, 9) * bound.loss(Q(1, 7), Q(10)**4, "hh2", bound.exact_sqrt)
    assert isinstance(depth, Q) and depth < 0
    assert f"−{-float(depth) * 1e4:.3f}e-4" in TEXT


@pytest.mark.parametrize("fix, cfl", [("hh1", 2 / 3), ("hh2", 0.88856)])
def test_random_rows_stay_positive_at_the_limit(bound, fix, cfl):
    low, left = bound.random_rows(fix, cfl, steps=60, rows=500)
    assert low > 0 and left > 100
    assert low >= 1 - cfl * bound.KAPPA[fix]


def test_speeds_in_many_digits(bound):
    first, second = (bound.growth(fix, starts=9, steps=60) for fix in ("hh1", "hh2"))
    assert max(first) < 1.2 < 10 < max(second)
    assert math.isfinite(max(second))


def test_shifted_double_rarefactions(bound):
    """Both limits are separated by start A; the rows are those of the page."""
    rows = bound.shifted_rows()  # also asserts that no depth is negative below the limit
    assert len(rows) == 6 and all(row in TEXT for row in rows)
    for fix, below, above in (("hh1", "0.66", "0.67"), ("hh2", "0.888", "0.889")):
        assert Q(below) < 1 / Q(bound.KAPPA[fix]) < Q(above)
        for digits in (None, 60):
            assert bound.shifted("A", fix, below, 20, digits)[0] == "end"
            assert bound.shifted("A", fix, above, 1, digits)[0] == "empty"
    for start in bound.SHIFTED:
        for fix in bound.FIXES:
            for cfl in bound.SHIFTED_CFL:
                assert bound.shifted(start, fix, cfl, 20)[:2] == bound.shifted(start, fix, cfl, 20, 60)[:2]


def test_many_cells(bound):
    """hh1 reaches time 1, hh2 stalls, also in binary64; the rows are those of the page."""
    rows = bound.many_rows()  # 60 digits, as on the page
    assert len(rows) == 3 and all(row in TEXT for row in rows), rows
    for cfl in bound.MANY_CFL:
        assert bound.many_cells("hh1", cfl)[0] == "end"
        how, _, time, low = bound.many_cells("hh2", cfl)
        assert how == "stall" and time < 0.054 and low > 0
    assert bound.many_cells("none", "2/3")[:2] == ("empty", 8)  # rounding: 60 digits have no negative depth there


def test_long_runs_in_fewer_steps(bound):
    said = []
    bound.long_runs(said.append, digits=100, steps=60)
    tops = [float(line.split("|")[2]) for line in said if line.startswith("| (")]
    assert len(tops) == 2 and max(tops) < 1.003
    assert [line.split("|")[3].strip() for line in said if "digits |" in line] == ["19", "39"]
