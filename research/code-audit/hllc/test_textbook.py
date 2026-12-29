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


# Rule 2, "Joining": the tables of planted swaps in PROPERTIES.md.
SWAPS = t.OUTPUT_SWAPS + t.SPEED_SWAPS
SWAP_TABLE = {}
for line in (pathlib.Path(__file__).parent / "PROPERTIES.md").read_text().split("### Planted swaps")[1].splitlines():
    if line.startswith("|"):
        cells = [x.strip() for x in line.strip("|").split("|")]
        SWAP_TABLE[cells[0]] = cells[1:]


@pytest.mark.parametrize("e", SWAPS, ids=lambda e: e.name)
def test_planted_swap(e):
    *counts, nearest, flux = t.swap_counts(e)
    row = [*map(str, counts), ", ".join(t.new_failures(e)) or "none", str(nearest), str(flux)]
    assert row == SWAP_TABLE[e.name]
    assert nearest > 0 and flux > 0                                # (ii-d) sees it, and it is a real fault


@pytest.mark.parametrize("e, a", t.HARMLESS, ids=lambda e: e.name)
def test_harmless_swap(e, a):
    """Equal as formulas. Roe and Einfeldt differ in the last of 60 digits, because their roots are cut."""
    assert all(t.near(e(*c), a(*c)) for c in t.SWAP_CASES)


@pytest.mark.parametrize("e", t.ACCEPTED + t.VARIANTS, ids=lambda e: e.name)
def test_accepted_speeds(e):
    """(1) always holds. (2) and H8 (i) hold except for the two averages."""
    average = e.name in ("Roe average", "Einfeldt")
    assert t.fails(t.s_check, e, t.SWAP_CASES) == 0
    assert (t.fails(t.outside, e, t.SWAP_CASES) > 0) == average
    assert (t.fails(t.h8_unequal, e, t.SWAP_CASES) > 0) == average
    assert t.run("H8", t.Joined(e))[1] == 0


def test_averages_that_do_not_enclose_the_gas_velocities():
    out = t.example_narrow_average()
    assert [(n, round(float(a), 3), round(float(b), 3)) for n, a, b in out] == [
        ("Roe average", 0.874, -0.874), ("Einfeldt", 0.563, -0.563)]


def test_swaps_at_one_state_with_rational_roots(monkeypatch):
    """No rounding in the swaps here. (2) holds for every swap: at such a state it sees none of them. Two swaps have the
    speeds of another accepted estimate here: one state does not decide (ii-d) either."""
    case = t.example_speed_swaps()
    swaps = t.OUTPUT_SWAPS + t.SPEED_SWAPS[:5]
    for e in [t.BASE] + swaps:
        monkeypatch.setattr(e, "root", t.rsqrt, raising=False)
    F = t.joined_flux(t.BASE, *case)
    assert t.BASE(*case) == (Q(-6, 5), Q(-1169, 1390), Q(1, 6))
    other = {"inputs: left and right state": ["min/max"], "speeds: uL and uR in the pressure": ["one-sided"]}
    for e in swaps:
        assert t.joined_flux(e, *case) != F and t.outside(e, *case), e.name
        same = [a.name for a in t.ACCEPTED + t.VARIANTS if t.near(e(*case)[::2], a(*case)[::2])]
        assert same == other.get(e.name, []), e.name


def test_one_path_at_a_time_is_not_enough():
    here, as_one_sided, right = t.example_path_alone()
    assert (here, as_one_sided, right) == (57, 57, 0)
    # the exchanged branches: on every path the speeds are those of some accepted estimate
    e = next(e for e in t.SPEED_SWAPS if e.name.startswith("adaptive"))
    assert all(any(t.differs(e, a, [c]) == 0 for a in t.ACCEPTED[:3]) for c in t.SWAP_CASES)


def test_floor_in_the_pressure_estimate():
    """A floor of 1e-6 instead of 0 changes no speed while both pressures are at least 1e-6."""
    f = t.estimate("floor", pressure=lambda self, L, R, g: max(self.linear(L, R), Q(1, 10**6)))
    cases = [c for c in t.SWAP_CASES if min(c[0][3], c[1][3]) >= Q(1, 10**6)]
    acts = [c for c in cases if t.BASE.linear(*t.BASE.sides(*c)) < Q(1, 10**6)]
    assert len(acts) > 10 and t.differs(f, t.BASE, cases) == 0


def test_pressure_estimate_does_not_always_give_G():
    assert sum(not SL < Ss < SR for SL, Ss, SR in (t.BASE(*c) for c in t.SWAP_CASES)) == 10


@pytest.mark.parametrize("c", t.SAMPLER_SWAPS, ids=lambda c: c.name)
def test_sampler_swap(c):
    assert SWAP_TABLE[c.name] == [", ".join(k for k in t.CHECKS if t.run(k, c, stop=True)[1])]
