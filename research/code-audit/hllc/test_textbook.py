"""The checks of PROPERTIES.md on the textbook HLLC flux.

    uv run --with sympy==1.13.3 pytest -q research/code-audit/hllc/test_textbook.py
"""
import pathlib
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("sympy")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
try:
    import textbook as t
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("name", t.PROOFS)
def test_identity(name):
    exprs = t.PROOFS[name]()
    assert exprs and all(map(t.zero, exprs))


@pytest.mark.parametrize("name", t.CHECKS)
def test_textbook_at_exact_states(name):
    n, bad, first = t.run(name, t.T)
    assert n >= 60 and bad == 0, first


def test_every_path_is_reached():
    seen = {}
    for WL, WR, g in t.states(600, 3):
        SL, SR = t.T.speeds(WL, WR, g)
        n = t.T.region(SL, t.T.sstar(WL, WR, SL, SR), SR)
        seen[n] = seen.get(n, 0) + 1
    assert all(seen.get(n, 0) >= 20 for n in ("L", "R", "L*", "R*")), seen


# FAULT and FACT properties that catch each planted mistake: the table of PROPERTIES.md.
TABLE = {}
for line in (pathlib.Path(__file__).parent / "PROPERTIES.md").read_text().split("## Planted mistakes")[1].splitlines():
    cells = [x.strip() for x in line.strip("|").split("|")]
    if line.startswith("|") and cells[0] in {c.name for c in t.MISTAKES}:
        TABLE[cells[0]] = tuple([] if x == "none" else x.split(", ") for x in cells[1:3])


@pytest.mark.parametrize("c", t.MISTAKES, ids=lambda c: c.name)
def test_planted_mistake(c):
    hit = [k for k in t.CHECKS if t.run(k, c, stop=True)[1]]
    assert TABLE[c.name] == ([k for k in hit if k not in t.FACTS], [k for k in hit if k in t.FACTS])


def test_no_limit_where_sl_and_sstar_vanish_together():
    assert t.h5_corner() == 0


def test_examples():
    p, e, vacuum = t.example_negative_star_pressure()
    assert (p, e, vacuum) == (Q(-2, 5), Q(4, 5), False)
    SL, Ss, SR, FL, FR = t.example_order_fails()
    assert (SL, Ss, SR) == (0, Q(-4, 5), 5) and FL != FR
    jump, S, common = t.example_shock_outside()
    assert not any(jump) and (S, common) == (-2, Q(-11, 8))


def test_floating_point_example():
    """The Floating point section of PROPERTIES.md: its table, and NaN exactly where uL-aL rounds to uL."""
    text = (pathlib.Path(__file__).parent / "PROPERTIES.md").read_text().split("## Floating point")[1].split("\n## ")[0]
    rows = [[x.strip() for x in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("| 1e-")]
    assert len(rows) == 6
    for a, double, exact in rows:
        (_, F), (m, Fe) = t.float_probe(int(a[3:]))
        assert m == -Q(a)
        assert float(f"{F[3]:.7e}") == float(double) or (F[3] != F[3] and double == "NaN")
        assert float(f"{float(Fe[3]):.7e}") == float(exact)
    for k in range(2, 21):
        (m, F), _ = t.float_probe(k)
        assert (m == 0) == bool(F[3] != F[3]) == (k >= 16)


def d_at_rest(b, c):
    """D on path L* at u = 0, a = 1, with SL = -b, SR = c."""
    W, g = (Q(1), Q(0), Q(0), Q(3, 5)), Q(5, 3)
    return (t.jacobian(lambda V: t.T.path("L*", V, W, -Q(b), Q(c), g), W, g)
            - t.jacobian(lambda V: t.T.path("L*", W, V, -Q(b), Q(c), g), W, g))


def test_h10_side_remarks():
    assert not t.roots_real(d_at_rest(Q(1, 2), 2), False)          # one speed too narrow: complex eigenvalues
    D = d_at_rest(1, 2)
    assert t.roots_real(D, True) and not t.diagonalizable(D)       # b = a < c: too few eigenvectors
    assert t.diagonalizable(d_at_rest(1, 1))
