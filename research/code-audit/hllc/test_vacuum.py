"""The exact vacuum solution and V1-V5 of PROPERTIES.md, and the claims of its dated section about pieces and speeds.

    uv run --with sympy==1.13.3 pytest -q research/code-audit/hllc/test_vacuum.py
"""
import pathlib
import sys
from fractions import Fraction as Q

import numpy as np
import pytest

pytest.importorskip("sympy")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
try:
    import textbook as t
finally:
    sys.path.pop(0)

TEXT = (pathlib.Path(__file__).parent / "PROPERTIES.md").read_text()


# ---------------------------------------------------------------- vacuum

@pytest.mark.parametrize("name", t.VACUUM_CHECKS)
def test_vacuum_solution(name):
    n, bad, first = t.run_vacuum(name, t.V)
    assert n >= 60 and bad == 0, first


def test_every_piece_is_reached():
    """x/t = 0 lies in the left gas, the left fan, the vacuum, the right fan and the right gas."""
    seen = {}
    for kind, WL, WR, g, aL, aR in t.vacuum_states(300, 20, (*t.GASES, *t.EMPTIES)):
        u = t.V.state(WL, WR, g, aL, aR)
        side = "vacuum" if u == t.EMPTY else "left gas" if u == WL else "right gas" if u == WR else (
            "left fan" if WL[0] and u[2] == WL[2] else "right fan")
        seen[side] = seen.get(side, 0) + 1
    assert len(seen) == 5 and min(seen.values()) >= 20, seen


ROWS = {}
for line in TEXT.splitlines():
    cells = [x.strip() for x in line.strip("|").split("|")]
    if line.startswith("|") and cells[0] in {c.name for c in t.VACUUM_MISTAKES}:
        ROWS[cells[0]] = tuple([] if x == "none" else x.split(", ") for x in cells[1:3])


@pytest.mark.parametrize("c", t.VACUUM_MISTAKES, ids=lambda c: c.name)
def test_planted_vacuum_mistake(c):
    hit = [k for k in t.VACUUM_CHECKS if t.run_vacuum(k, c, stop=True)[1]]
    assert hit and ROWS[c.name] == ([k for k in hit if k[0] == "V"], [k for k in hit if k[0] != "V"])


def test_both_sides_empty():
    assert t.V.F(t.EMPTY, t.EMPTY, Q(5, 3), Q(0), Q(0)) == (0, 0, 0, 0)


def test_exponents():
    for g, e in ((Q(5, 3), (3, 5)), (Q(7, 5), (5, 7))):
        assert (2 / (g - 1), 2 * g / (g - 1)) == e
    with pytest.raises(t.Irrational):                                  # another g is never rounded silently
        t.V.F((Q(1), Q(0), Q(0), Q(16, 25)), t.EMPTY, Q(25, 16), Q(1), Q(0))


@pytest.mark.parametrize("g", (25 / 16, 1.1, 3.7))
def test_other_g_in_doubles(g):
    """Conservation again, for exponents that are not whole: Gauss rule on each piece, its points moved towards the ends (roots there)."""
    x, k = np.polynomial.legendre.leggauss(80)
    for _ in range(2):
        x, k = (3 * x - x**3) / 2, k * 3 * (1 - x**2) / 2
    for aL, uL, aR, uR in ((1.0, 0.25, 0.5, 40.0), (0.5, -40.0, 1.5, 0.5), (1.0, 3.0, 1.0, 60.0)):
        WL, WR = (1.5, uL, 0.5, 1.5 * aL**2 / g), (0.75, uR, -1.0, 0.75 * aR**2 / g)
        cuts = [uL - aL, uL + 2 * aL / (g - 1), uR - 2 * aR / (g - 1), uR + aR]
        assert t.V.forms(WL, WR, g, aL, aR) and cuts == sorted(cuts)
        X = max(map(abs, cuts)) + 1
        ends, total = sorted({-X, 0.0, *(c for c in cuts if c < 0)}), np.zeros(4)
        for a, b in zip(ends, ends[1:]):
            for xi, h in zip(x, k):
                state = t.V.state(WL, WR, g, aL, aR, (a + b) / 2 + (b - a) / 2 * xi)
                total += h * (b - a) / 2 * np.array(t.T.cons(state, g), dtype=float)
        F0 = np.array(t.V.F(WL, WR, g, aL, aR), dtype=float)
        want = X * np.array(t.T.cons(WL, g)) + np.array(t.T.flux(WL, g)) - F0
        assert np.allclose(total, want, rtol=1e-9, atol=1e-7)


def test_v4_example():
    exact, hllc = t.example_vacuum_border()
    assert exact == (0, 0, 0, 0) and hllc == (0, Q(-12, 5), 0, 0)


# ---------------------------------------------------------------- the code in pieces: free symbols for the speeds

def test_free_sstar_breaks_a_correct_solver():
    """S* must be its own formula in SL and SR. As a free symbol it fails all of these on the textbook."""
    holds = {k: all(map(t.zero, e)) for k, e in t.free_sstar().items()}
    assert holds == {"H2": False, "H3": False, "H4": False, "H5": False, "H7": False,
                     "H7, second S* set to minus the first": True, "H12": True, "H15": True}


STATE = (Q(1), Q(1, 4), Q(1, 2), Q(3, 5)), Q(5, 3)                     # a = 1
D1, D2 = (1, 2, -1, 3), (-2, 1, 1, 1)


@pytest.mark.parametrize("path", ("L*", "R*"))
def test_h10_needs_only_continuous_speeds(path):
    """SL = -1 - e, SR = 2 + e for a wave of size e^2: continuous, no Lipschitz bound. The error still goes to 0."""
    err = [t.small_wave_error(path, *STATE, D1, D2, Q(1, 10**k), lambda e: (-1 - e, 2 + e)) for k in (1, 2, 3, 4)]
    assert all(y < x / 5 for x, y in zip(err, err[1:])) and err[-1] < Q(1, 5000)


@pytest.mark.parametrize("path", ("L*", "R*"))
def test_h10_fails_if_a_speed_jumps(path):
    """SL jumps from -1 to -2: the error stays, except for hL = hR, where A_L + A_R = A does not see the speeds."""
    def speeds(e):
        return -1 - (e > 0), Q(2)

    assert t.small_wave_error(path, *STATE, D1, D2, Q(1, 10**4), speeds) > Q(1, 5)
    assert t.small_wave_error(path, *STATE, D1, D1, Q(1, 10**4), speeds) < Q(1, 10**6)


# ---------------------------------------------------------------- what rule 9 expects of the rounding probe

def test_probe_in_float():
    g, tiny = Q(5, 3), Q(float(np.finfo(np.float32).tiny))
    p = {k: Q(1, 100**k) / g for k in range(2, 21)}
    assert [k for k in p if p[k] < Q(1, 10**6)] == list(range(3, 21))  # the floor 1e-6 acts from k = 3 on
    assert [k for k in p if p[k] < tiny] == [19, 20]                   # subnormal in float
    bad = [k for k in p if not np.isfinite(t.float_probe(k, np.float32, g)[0][1][3])]
    assert bad == list(range(8, 21))
