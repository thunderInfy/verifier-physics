"""Rule 6 of the dated section of PROPERTIES.md: when a witness counts on float code.

    uv run --with sympy==1.13.3 pytest -q research/code-audit/hllc/test_witness.py

Here "the C" is the textbook run in numpy float32. No C code is compiled.
"""
import pathlib
import random
import sys
from fractions import Fraction as Q

import numpy as np
import pytest

pytest.importorskip("sympy")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
try:
    import textbook as t
    import witness as w
finally:
    sys.path.pop(0)

G, F32 = Q(5, 3), np.float32
G32 = F32(5) / F32(3)


def exact(x):
    return Q(float(x))


def in_float(c):
    """The solver c with its square root in float32."""
    if type(c).sound is not t.Textbook.sound:                          # the planted sound speed without g
        return type("Float", (type(c),), {"sound": lambda self, W, g: np.sqrt(W[3] / W[0])})()
    return type("Float", (type(c),), {"sound": lambda self, W, g: np.sqrt(g * W[3] / W[0])})()


def gas(rnd):
    """rho = 5m, p = 3 m a^2: exact floats with sound speed exactly a for g = 5/3."""
    m, a = Q(rnd.randint(1, 60), 16) * rnd.choice((1, 1, 1, Q(1, 2**17), 2**10)), Q(rnd.randint(1, 48), 16)
    W = (5 * m, Q(rnd.randint(-96, 96), 16), Q(rnd.randint(-32, 32), 16), 3 * m * a * a)
    assert all(exact(F32(x)) == x for x in W)
    return W, a


def pairs(n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        yield *gas(rnd), *gas(rnd)


def floats(W):
    return tuple(map(F32, W))


def solve(c, WL, WR):
    """(float32 flux, exact flux of c, S) with the speeds c computes itself."""
    f, A, B = in_float(c), floats(WL), floats(WR)
    with np.errstate(all="ignore"):
        C = f.F(A, B, *f.speeds(A, B, G32), G32)
    SL, SR = c.speeds(WL, WR, G)
    return C, c.F(WL, WR, SL, SR, G), w.sizes(WL, WR, G, (SL, SR))


# ---------------------------------------------------------------- the rule itself

def test_row_counts_from_100_r():
    S = Q(1)
    floor = w.ULP
    assert w.row(1.0, 1, 1 - 100 * floor, S) == (100 * floor, floor, True)             # |C - formula| = 0: the floor acts
    assert not w.row(1.0, 1, 1 - 99 * floor, S).counts
    assert w.row(1.0 + 2**-10, 1, 1 - Q(100, 2**10), S) == (Q(100, 2**10), Q(1, 2**10), True)
    assert not w.row(1.0 + 2**-10, 1, 1 - Q(99, 2**10), S).counts


def test_lucky_zero():
    """The C hits the formula exactly, and the formula is off by one rounding error. Without the floor it would count."""
    r = w.row(1.0, 1, 1 + Q(1, 2**24), 4)
    assert r.D > 0 and exact(1.0) - 1 == 0 and not r.counts


def test_row_of_zeros():
    assert w.row(0.0, 0, 0, 0) == (0, 0, False)
    W = (Q(5), Q(0), Q(0), Q(3))                                       # gas at rest: three rows are zeros
    C, f, S = solve(t.T, W, W)
    assert not w.counts(C, f, t.T.flux(W, G), S)


def test_not_finite():
    """inf or NaN where the formula has a value is a remark; where it has none (H13), it counts."""
    assert not w.row(float("nan"), 1, 2, 1).counts and not w.row(float("inf"), 1, 2, 1).counts
    assert w.undefined(float("nan"), 1, 1) and w.undefined(float("inf"), 1, 1)
    assert w.undefined(1.001, 1, 1) and not w.undefined(1.0, 1, 1) and not w.undefined(1 + 2**-23, 1, 1)
    assert not w.undefined(0.0, 0, 0)


def test_undefined_without_a_textbook_value():
    """mL = mR with SL < 0 < SR: the textbook divides by zero too. Only inf or NaN counts."""
    WL, WR = (Q(5), Q(2), Q(0), Q(3)), (Q(15), Q(2), Q(0), Q(3))
    with pytest.raises(ZeroDivisionError):
        t.T.F(WL, WR, Q(-1), Q(1), G)                                  # mL = 5 (-1 - 2) = mR = 15 (1 - 2); SR < uR
    assert all(w.undefined(float(x), None, 1) for x in ("nan", "inf", "-inf"))
    assert not any(w.undefined(x, None, 1) for x in (0.0, 1.0, -1e30))


def test_stored_exponent_may_or_may_not_be_whole():
    """2/(g-1) for g = 5/3: g stored as float, and computed in double and then stored as float."""
    assert F32(2) / (G32 - F32(1)) == F32(3.0000002) != 3 and F32(2.0 / (5.0 / 3.0 - 1.0)) == 3
    with np.errstate(invalid="ignore"):
        assert np.isnan(F32(-2) ** F32(3.0000002)) and F32(-2) ** F32(3) == -8


def test_enclosures():
    lo, hi = w.sqrt_ends(2)
    assert lo * lo < 2 < hi * hi and hi - lo < Q(1, 2**79) and w.sqrt_ends(Q(9, 4)) == (Q(3, 2), Q(3, 2))
    assert w.row(float(lo), (lo, hi), 1, 1).counts
    assert w.row(1.0, (Q(0), Q(3)), 2, 0).D == 0                       # they overlap: no difference is shown
    r = w.row(1.0, (Q(1), Q(2)), 5, 0)
    assert (r.D, r.R) == (3, 1)                                        # D from the near end, R from the far end


def test_when_it_counts_the_c_is_wrong_too():
    rnd, n = random.Random(5), 0
    for _ in range(4000):
        f, x = Q(rnd.randint(-999, 999), 64), Q(rnd.randint(-999, 999), 64)
        C = float(f) + rnd.choice((0, 1, -1)) * 2.0**-rnd.randint(0, 20)
        r = w.row(C, f, x, rnd.randint(0, 50))
        if r.counts:
            n += 1
            assert abs(exact(C) - x) >= r.D * Q(99, 100)
    assert n > 1000


def test_inequality():
    # SL <= u - a, as terms (u, -a, -SL) of a sum >= 0
    assert w.inequality(-0.5, (1, -1, Q(-1, 2))).counts
    assert not w.inequality(0.5, (1, -1, Q(1, 2))).counts              # it holds
    assert not w.inequality(0.0, (1, -1, 0)).counts                    # equality: a strict > 0 fails, but never counts
    assert not w.inequality(-2.0**-22, (1, -1, -Q(1, 2**22))).counts   # four half-gaps: rounding size
    assert not w.inequality(0.0, (1, -1, Q(-1, 2))).counts             # the C does not show it


# ---------------------------------------------------------------- float solvers against it

def test_correct_float_textbook_gives_no_witness():
    """2000 states. D = 0 there, so we also compare with a formula read with g rounded to float: D > 0, never counted."""
    g, worst, differ = exact(G32), Q(0), 0
    for WL, _, WR, _ in pairs(2000, 1):
        C, f, S = solve(t.T, WL, WR)
        assert all(map(np.isfinite, C)) and not w.counts(C, f, f, S)
        rounded = t.T.F(WL, WR, *t.T.speeds(WL, WR, G), g)             # the usual speeds do not need g: a is given
        r = w.rows(C, rounded, f, S)
        differ += any(x.D > 0 for x in r)
        assert not any(x.counts for x in r)
        worst = max(worst, *(abs(exact(c) - y) / (w.ULP * s) for c, y, s in zip(C, f, S) if s))
    assert differ > 1500
    assert worst < 30, float(worst)


# With exact inputs, H3 sees these planted mistakes; so must rule 6, except for one that is too small.
H3_SEES = [c for c in t.MISTAKES if t.run("H3", c, stop=True)[1]]
TOO_SMALL = "S*: 1e-12 added to the denominator"


@pytest.mark.parametrize("c", t.MISTAKES, ids=lambda c: c.name)
def test_planted_mistakes_in_float(c):
    n = 0
    for WL, _, WR, _ in pairs(300, 2):
        try:
            SL, SR = c.speeds(WL, WR, G)
            if not t.good(WL, WR, SL, SR):
                continue
            C, f, S = solve(c, WL, WR)
        except (ZeroDivisionError, t.Irrational):
            continue
        n += w.counts(C, f, t.T.F(WL, WR, SL, SR, G), S)
    assert (n > 0) == (c in H3_SEES and c.name != TOO_SMALL), n


# ---------------------------------------------------------------- vacuum route

def vacuum(c, WL, WR, aL, aR):
    A, B = floats(WL), floats(WR)
    a, b = (np.sqrt(G32 * W[3] / W[0]) if W[0] else F32(0) for W in (A, B))
    return c.F(A, B, G32, a, b), c.F(WL, WR, G, aL, aR), w.sizes(WL, WR, G, w.vacuum_speeds(WL, WR, G, aL, aR))


def vacuum_pairs(n, seed):
    rnd = random.Random(seed)
    for WL, aL, WR, aR in pairs(n, seed):
        kind = rnd.choice(("forms", "left empty", "right empty"))
        if kind == "forms":
            WR = (WR[0], WL[1] + 3 * (aL + aR) + Q(rnd.randint(1, 64), 16), *WR[2:])
        yield (t.EMPTY if kind == "left empty" else WL), aL, (t.EMPTY if kind == "right empty" else WR), aR


def test_vacuum_sizes():
    WL, WR = (Q(5), Q(-4), Q(1), Q(3)), (Q(5), Q(7), Q(0), Q(3))
    assert w.vacuum_speeds(WL, WR, G, 1, 1) == [-5, -1, 4, 8]
    assert w.vacuum_speeds(WL, t.EMPTY, G, 1, 1) == [-5, -1] and w.vacuum_speeds(t.EMPTY, WR, G, 1, 1) == [4, 8]
    assert w.sizes(WL, t.EMPTY, G, (-5, -1))[0] == 20 + 5 * 5
    odd = (Q(0), Q(9), Q(9), Q(9))                                     # rho = 0: its other entries mean nothing
    assert w.sizes(WL, odd, G, w.vacuum_speeds(WL, odd, G, 1, 1)) == w.sizes(WL, t.EMPTY, G, (-5, -1))


def test_both_sides_vacuum():
    S = w.sizes(t.EMPTY, t.EMPTY, G, w.vacuum_speeds(t.EMPTY, t.EMPTY, G, 0, 0))
    assert S == [0, 0, 0, 0]
    assert not w.counts([0.0] * 4, [0] * 4, [0] * 4, S)
    tiny = Q(1, 2**20)
    assert w.counts([0.0, float(tiny), 0.0, 0.0], [0, tiny, 0, 0], [0] * 4, S)
    assert not w.counts([0.0] * 4, [0, tiny, 0, 0], [0] * 4, S)        # the C does not reproduce it


def test_correct_float_vacuum_gives_no_witness():
    worst = Q(0)
    for WL, aL, WR, aR in vacuum_pairs(1500, 3):
        C, f, S = vacuum(t.V, WL, WR, aL, aR)
        assert f == t.V.F(WL, WR, G, aL, aR) and not w.counts(C, f, f, S)
        worst = max(worst, *(abs(exact(c) - y) / (w.ULP * s) for c, y, s in zip(C, f, S) if s))
    assert worst < 30, float(worst)


@pytest.mark.parametrize("c", t.VACUUM_MISTAKES, ids=lambda c: c.name)
def test_planted_vacuum_mistakes_in_float(c):
    """The two mistakes in the vacuum test alone do not change the flux at these states.

    The wrong sign in the sound speed makes the base of a power negative. The exact exponents 3 and 5 allow that.
    A float exponent may not be whole, depending on how it is computed. Here g is stored as float and 2/(g-1) is
    3.0000002, so the C gives NaN. That is a failure of V3, found by `undefined`, not of V1.
    """
    n = lost = 0
    for WL, aL, WR, aR in vacuum_pairs(300, 4):
        with np.errstate(invalid="ignore"):
            C, f, S = vacuum(c, WL, WR, aL, aR)
        x = t.V.F(WL, WR, G, aL, aR)
        n += w.counts(C, f, x, S)
        lost += any(np.isnan(float(y)) and w.undefined(y, z, s) for y, z, s in zip(C, x, S))
    nan = c.name == "fan: wrong sign of a in the sound speed"
    assert (n > 0) == (not nan and not c.name.startswith("vacuum test")), n
    assert (lost > 0) == nan, lost


# ---------------------------------------------------------------- H5 on floats

def tie(c):
    """SL = u - 2 = 0 at u = 2, a float. x0 and x1: the closest floats around it where exact and float paths agree."""
    def at(u):
        WL, WR = (Q(5), u, Q(0), Q(3)), (Q(5), u, Q(1), Q(12))
        f, A, B = in_float(c), floats(WL), floats(WR)
        lo, hi = f.speeds(A, B, G32)
        n32 = f.region(lo, f.sstar(A, B, lo, hi), hi)
        C, _, S = solve(c, WL, WR)
        SL, SR = c.speeds(WL, WR, G)
        return C, {n: c.path(n, WL, WR, SL, SR, G) for n in ("L", "L*")}, S, (
            c.region(SL, c.sstar(WL, WR, SL, SR), SR), n32)

    x0 = x1 = F32(2)
    while at(exact(x0))[3] != ("L*", "L*"):
        x0 = np.nextafter(x0, F32(0))
    while at(exact(x1))[3] != ("L", "L"):
        x1 = np.nextafter(x1, F32(9))
    assert exact(x1) - exact(x0) <= Q(4, 2**23)
    (C0, P0, S0, _), (C1, P1, S1, _) = at(exact(x0)), at(exact(x1))
    return any(w.jump(C0[i], C1[i], P0["L*"][i], P1["L*"][i], P0["L"][i], P1["L"][i], S0[i], S1[i]) for i in range(4))


def test_jump_at_a_tie():
    assert not tie(t.T)                                                # the two formulas differ, but only by the step
    bad = next(c for c in t.MISTAKES if c.name == "star flux: S* used for SK")
    assert tie(bad)


def test_jump_allows_for_the_step():
    assert w.jump(0.0, 1.0, 0, 0, 1, 1, 1, 1)
    assert not w.jump(0.0, 1.0, 0, 1, 0, 1, 1, 1)                      # A = B: all of the difference is the step
    assert not w.jump(0.0, float("nan"), 0, 0, 1, 1, 1, 1)
