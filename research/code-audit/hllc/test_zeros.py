"""The search for exact zeros of the divisors on the path in use (zeros.py; PROPERTIES.md, H13, 31 December 2026).

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_zeros.py

`which_zero` computes mL - mR and the two mass fluxes of the averaged estimates by hand, in fractions, without the reader and without textbook.py.
"""
import math
import os
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import hunts  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import zeros  # noqa: E402
sys.path[:] = before

ROE = "Roe average"
# the weighted mean of the kinetic energies in place of the kinetic energy of the mean velocity
MEAN = "0.5f * (um * um + vm * vm)", "0.5f * (wl * (ul * ul + vl * vl) + wr * (ur * ur + vr * vr)) / (wl + wr)"
G = Q(5, 3)


def lab(folder, name, *changes):
    m = mapping.load(own.solver(str(folder), own.c_file(name, *changes)))
    S = reading.read(m, m["directions"][0])
    return m, S, hunts.lab(S, str(folder / "b"))


def root(x):
    r = Q(math.isqrt(x.numerator), math.isqrt(x.denominator))
    assert r * r == x, f"{x} is not a square"
    return r


def middle(WL, WR, mean, g=G):
    """(u, c2) of SL = u - c, SR = u + c; rational when rhoL/rhoR is a square."""
    s = root(WL[0] / WR[0])                                       # sqrt(rhoL) in units of sqrt(rhoR)
    average = lambda f: (s * f(WL) + f(WR)) / (s + 1)  # noqa: E731
    u, v = average(lambda W: W[1]), average(lambda W: W[2])
    kinetic = lambda W: (W[1] ** 2 + W[2] ** 2) / 2  # noqa: E731
    if mean == "Einfeldt":
        return u, average(lambda W: g * W[3] / W[0]) + s / (2 * (s + 1) ** 2) * (WR[1] - WL[1]) ** 2
    h = average(lambda W: g * W[3] / W[0] / (g - 1) + kinetic(W))
    return u, (g - 1) * (h - (average(kinetic) if mean else (u * u + v * v) / 2))


def which_zero(WL, WR, mean):
    """"mL - mR", or "mL" / "mR" where SL = uL / SR = uR and x/t = 0 lies between S* and that wave (the energy there has p/m); or None."""
    u, c2 = middle(WL, WR, mean)
    is_c = lambda x: x >= 0 and x * x == c2  # noqa: E731
    if is_c((WL[0] * (u - WL[1]) - WR[0] * (u - WR[1])) / (WL[0] + WR[0])):
        return "mL - mR"
    for name, c in (("mL", u - WL[1]), ("mR", WR[1] - u)):
        if is_c(c):                                               # so c is rational here, and S* with it
            mL, mR = WL[0] * (u - c - WL[1]), WR[0] * (u + c - WR[1])
            star = (WR[3] - WL[3] + mL * WL[1] - mR * WR[1]) / (mL - mR)
            if u - c < 0 <= star if name == "mL" else star <= 0 < u + c:
                return name
    return None


def is_zero(WL, WR, mean):
    return which_zero(WL, WR, mean) is not None


def false_ones(S, mean):
    return [W for W in zeros.states(S) if not is_zero(*W, mean)]


# the independent formula itself, at two states worked out by hand
def test_the_check_by_hand():
    assert is_zero((Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18)), False)       # c^2 = a^2 + U^2/3 = 6 + 3 = U^2
    assert is_zero((Q(1), Q(-5), Q(0), Q(15)), (Q(1), Q(5), Q(0), Q(15)), True)        # c^2 = a^2 = 25 = U^2
    assert not is_zero((Q(1), Q(-5), Q(0), Q(15)), (Q(1), Q(5), Q(0), Q(15)), False)
    assert not is_zero((Q(1), Q(5), Q(0), Q(15)), (Q(1), Q(-5), Q(0), Q(15)), True)    # SL = -5, SR = 5: mL - mR = -20
    # c = 2/3, u = 1/3: SR = 1 = uR, S* = -1, so the energy behind the right wave divides by mR = 0
    assert which_zero((Q(45), Q(-1), Q(0), Q(8)), (Q(180), Q(1), Q(0), Q(8)), False) == "mR"


@pytest.mark.parametrize("changes", [(), (MEAN,)], ids=["Roe average", "mean of the kinetic energies"])
def test_the_zeros_are_zeros_and_the_compiled_c_shows_them(tmp_path, changes):
    mean = bool(changes)
    m, S, L = lab(tmp_path, ROE, *changes)
    found = zeros.states(S)
    assert found and not false_ones(S, mean)
    assert {which_zero(*W, mean) for W in found} >= {"mL - mR"}
    assert any(WL[0] != WR[0] for WL, WR in found) and any(WL[2] != WR[2] for WL, WR in found)
    S["matched"] = None if mean else {"pair": (base := next(e for e in sp.ACCEPTED if e.name == ROE)).outer, "base": base,
                                        "clipped": False}
    shown = list(hunts.at_zeros(S, L, False))
    assert shown
    for r in shown:
        assert all(any(not math.isfinite(float(x)) for x in r["seen"].outputs[build]) for build in ("audited", "IEEE"))
        assert ("no accepted estimate matched" if mean else "has no value at this state either" if r["WL"][2] == r["WR"][2]
                else "is written for equal transverse velocities") in r["textbook"]
    assert shown[0]["WL"][2] == shown[0]["WR"][2]


@pytest.mark.parametrize("name", ["one-sided", "min/max", "Einfeldt", "pressure, linearised", "pressure, two rarefactions",
                                  "pressure, two shocks", "one-sided and Roe", "one wave"])
def test_the_other_estimates(tmp_path, name):
    m, S, L = lab(tmp_path, name)
    found = zeros.states(S)
    if name == "Einfeldt":
        assert found
        assert not false_ones(S, "Einfeldt")
    else:
        assert found == []


@pytest.mark.parametrize("changes", [(), (MEAN,)], ids=["Roe average", "mean of the kinetic energies"])
def test_a_search_that_accepts_a_near_zero_is_caught(tmp_path, monkeypatch, changes):
    """Planted: every guess counts, and it is read as the nearest fraction with a denominator up to 16."""
    monkeypatch.setattr(zeros, "exact", lambda S, WL, WR: True)
    monkeypatch.setattr(zeros, "CLOSE", 0.1)
    monkeypatch.setattr(zeros, "SMALL", 16)
    m, S, L = lab(tmp_path, ROE, *changes)
    false = false_ones(S, bool(changes))
    assert false                                                  # the check by hand sees the plant
    S["zeros"] = false
    S["matched"] = None
    assert list(hunts.at_zeros(S, L, False)) == []                # and rule 6 shows none of them: the C gives finite values


def test_near_zeros_are_refused_by_exact(tmp_path):
    m, S, L = lab(tmp_path, ROE)
    WL, WR = (Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18))
    assert zeros.exact(S, WL, WR)
    for e in (Q(1, 2**10), Q(1, 2**18)):
        assert not zeros.exact(S, (*WL[:3], WL[3] + e), WR)
    assert not zeros.exact(S, (Q(1), Q(-3), Q(0), Q(18, 5)), (Q(1), Q(3), Q(0), Q(18, 5)))     # a zero, but 3.6 is no float


# the verdicts ---------------------------------------------------------------------------------------------------------
def test_the_three_searches(tmp_path, monkeypatch):
    """H13, and H12 and H15 with the reason that the flux has no value. The random states are left out."""
    monkeypatch.setattr(hunts, "pool", lambda *a: ())
    m, S, L = lab(tmp_path, ROE, MEAN)
    S["matched"] = None
    for search in (hunts.h12, hunts.h13, hunts.h15):
        got = [x for _, x in search(S, L)]
        assert got and all("no accepted estimate matched" in x["textbook"] for x in got)
        if search is not hunts.h13:
            assert all("the flux has no value at the first state" in x["note"] for x in got)


def test_no_witness_for_a_correct_file(tmp_path, monkeypatch):
    monkeypatch.setattr(hunts, "pool", lambda *a: ())
    m, S, L = lab(tmp_path, "one-sided")
    assert [list(f(S, L)) for f in (hunts.h12, hunts.h13, hunts.h15)] == [[], [], []]


@pytest.mark.parametrize("name, changes, verdict, said", [
    (ROE, (), "FAULT", "the estimate itself has this gap, it is not a mistake in the coding"),
    (ROE, (MEAN,), "FAULT", "no accepted estimate matched"),
    ("one-sided", (), "TESTED", "no division by an exact zero")])
def test_h13_at_the_speeds(tmp_path, name, changes, verdict, said):
    m = mapping.load(own.solver(str(tmp_path), own.c_file(name, *changes)))
    for x in jj.judge(m, 30, 30)["directions"].values():
        v = x["verdicts"]["H13 at the speeds"]
        assert v["verdict"] == verdict and said in v["reason"], v["reason"]


# H15 with the planted mean --------------------------------------------------------------------------------------------
def test_the_planted_speeds_follow_the_shift():
    """The planted term is the mean of the squares less the square of the mean: a b / (a + b)^2 (uR - uL)^2, and the same for v.
    So it does not change when v is shifted, and H15 holds wherever the flux has a value."""
    import sympy
    a, b, x, y, s = sympy.symbols("a b x y s", positive=True)
    spread = lambda x, y: (a * x**2 + b * y**2) / (a + b) - ((a * x + b * y) / (a + b)) ** 2  # noqa: E731
    assert sympy.simplify(spread(x, y) - a * b / (a + b) ** 2 * (x - y) ** 2) == 0
    # c^2 of the plant is that of the Roe average less (g - 1)/2 of the two spreads; both are free of the shift
    assert sympy.simplify(spread(x + s, y + s) - spread(x, y)) == 0
