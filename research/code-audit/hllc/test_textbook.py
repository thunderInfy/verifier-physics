"""The checks of PROPERTIES.md on the textbook HLLC flux.

    uv run --with sympy==1.13.3 pytest -q research/code-audit/hllc/test_textbook.py
"""
import math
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
SWAPS = t.OUTPUT_SWAPS + t.SPEED_SWAPS + t.CLIP_SWAPS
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


def test_floor_on_p0():
    """Two shocks: a floor on the pressure in the weights changes the speeds and the flux. Adaptive: it never does while
    it is not above either pressure, because the shock branch has P >= pmin. Compared with ==, not to 40 digits."""
    shocks, adaptive = t.ACCEPTED[2:4]
    for f, n, changed in ((Q(1, 10**6), 146, 3), (Q(1, 100), 92, 1)):
        plain, chosen = t.floored_shocks(f)
        cases = [c for c in t.SWAP_CASES if min(c[0][3], c[1][3]) >= f]
        assert len(cases) == n
        assert t.differs(plain, shocks, cases) == t.flux_changes(plain, shocks, cases) == changed
        taken = [c for c in cases if adaptive.branch(*adaptive.sides(*c)) == "shocks"]
        assert len(taken) > 50 and all(t.BASE.linear(*t.BASE.sides(*c)) >= f for c in taken)
        assert all(chosen(*c) == adaptive(*c) for c in cases)


def test_floor_equal_to_the_lower_pressure():
    """Code that chooses the adaptive branch by max(f, P). At f = pmin the branch changes where P < pmin, the speeds only if
    the two-rarefaction p* is above pmin; for f < pmin nothing changes."""
    adaptive, g = t.ACCEPTED[3], Q(5, 3)

    def speeds(left, right, f):
        L, R = ((*x, Q(math.sqrt(g * x[2] / x[0]))) for x in (left, right))
        p, lo, hi = t.BASE.linear(L, R), min(L[2], R[2]), max(L[2], R[2])

        def branch(x):
            return "linearised" if hi <= 2 * lo and lo <= x <= hi else "rarefactions" if x < lo else "shocks"
        al, ar, z = float(L[3]), float(R[3]), 0.2

        def ps(x):
            if branch(x) == "linearised":
                return float(x)
            if branch(x) == "rarefactions":
                return ((al + ar - float(R[1] - L[1]) / 3) / (al / float(L[2])**z + ar / float(R[2])**z))**5
            G = [math.sqrt(0.75 / float(s[0]) / (max(0, float(x)) + float(s[2]) / 4)) for s in (L, R)]
            return (G[0] * float(L[2]) + G[1] * float(R[2]) - float(R[1] - L[1])) / sum(G)
        assert adaptive.branch(L, R) == branch(p)
        return [(branch(x), max(ps(x), float(L[2])), max(ps(x), float(R[2]))) for x in (p, max(f, p))]
    moves = (Q(1, 4), Q(-1, 2), Q(1, 4)), (Q(1, 8), Q(1, 2), Q(5, 8))
    a, b = speeds(*moves, Q(1, 4))
    assert (a[0], b[0]) == ("rarefactions", "shocks") and abs(a[1] - b[1]) > 0.005
    a, b = speeds(*moves, Q(249, 1000))
    assert a == b
    a, b = speeds((Q(1), Q(-1), Q(1)), (Q(1), Q(1), Q(1)), Q(1))
    assert (a[0], b[0]) == ("rarefactions", "linearised") and a[1:] == b[1:]


# Speeds clipped at zero.
KNOWN = t.ACCEPTED + t.VARIANTS
CLIP_TABLE = {}
for line in (pathlib.Path(__file__).parent / "PROPERTIES.md").read_text().split("### Speeds clipped at zero")[1].splitlines():
    if line.startswith("|"):
        cells = [x.strip() for x in line.strip("|").split("|")]
        CLIP_TABLE[cells[0]] = cells[1:]


@pytest.mark.parametrize("e", KNOWN, ids=lambda e: e.name)
def test_correct_clip_is_no_fault(e):
    """S* before or after the clip: (1) holds, (2) and H8 (i) fail nowhere they held, no property of H1 to H15 fails that
    held without the clip, and the flux is the same."""
    for c in (t.Clipped(e, False), t.Clipped(e, True)):
        assert t.fails(t.s_check, c, t.SWAP_CASES) == t.flux_changes(c, e, t.SWAP_CASES) == 0
        for f in (t.outside, t.h8_unequal):
            assert all(f(c, *x) for x in t.SWAP_CASES if f(e, *x))
        assert t.new_failures(c) == []


def test_clip_needs_the_speeds_before_it():
    """Without the rule for clipped speeds, (1) would call a correct code a FAULT."""
    before, after = t.Clipped(t.BASE, False), t.Clipped(t.BASE, True)
    acts = sum(before(*c)[::2] != t.BASE(*c)[::2] for c in t.SWAP_CASES)
    assert acts > 30
    assert t.fails(lambda e, *c: t.s_check(e, *c, clip_known=False), before, t.SWAP_CASES) == acts
    assert t.fails(lambda e, *c: t.s_check(e, *c, clip_known=False), after, t.SWAP_CASES) == 0


@pytest.mark.parametrize("e", KNOWN, ids=lambda e: e.name)
def test_clip_in_every_order_of_tests(e):
    """Flux at 0. In G it never changes, and with the outer speeds first it never changes at all: both are proved.
    Outside G the numbers are those of the table."""
    cases = list(t.no_vacuum(1500, 31))
    before, after = (t.clip_changes(e, a, cases) for a in (False, True))
    outer, sign, none = t.ORDERS
    for n in (before, after):
        assert not any(n[order, True] for order in t.ORDERS) and n[outer, False] == 0
    assert before["G lost"] == before[sign, False] == 0
    assert [before["acts"], before["acts in G"], after["G lost"], after[sign, False], before[none, False],
            after[none, False]] == list(map(int, CLIP_TABLE[e.name]))


def test_clip_can_leave_G():
    """S* after the clip is above SR = 2, and the flux at 0 is still FL in every order of tests."""
    WL, WR, g = t.example_clip_leaves_G()
    one = next(e for e in t.ACCEPTED if e.name == "one-sided")
    clip = t.Clipped(one, True)
    assert one(WL, WR, g) == (1, Q(9, 5), 2) and t.in_G(WL, WR, *one(WL, WR, g))
    assert clip(WL, WR, g) == (0, Q(83, 40), 2)
    assert all(t.ordered_flux(clip(WL, WR, g), o, WL, WR, g) == t.T.flux(WL, g) for o in t.ORDERS)

    def pressures(SL, Ss, SR):                    # p*K = pK + rhoK (SK - uK)(S* - uK), the contact condition of H4
        return [p + r * (S - u) * (Ss - u) for (r, u, _, p), S in ((WL, SL), (WR, SR))]

    assert pressures(*one(WL, WR, g)) == [12, 12]
    assert pressures(*t.Clipped(one, False)(WL, WR, g)) == [Q(71, 5), 12]


def test_clip_can_give_zero_over_zero():
    """Outside G, SL = S* = 0 after the clip: H13 fails if no outer speed is tested, and only then."""
    WL, WR, g = t.example_clip_zero_over_zero()
    one = next(e for e in t.ACCEPTED if e.name == "one-sided")
    outer, sign, none = t.ORDERS
    assert one(WL, WR, g) == (Q(1, 2), 0, Q(-1, 2))
    for after in (False, True):
        s = t.Clipped(one, after)(WL, WR, g)
        assert s == (0, 0, 0)
        assert t.ordered_flux(s, outer, WL, WR, g) == t.ordered_flux(s, sign, WL, WR, g) == t.T.flux(WL, g)
        with pytest.raises(ZeroDivisionError):
            t.ordered_flux(s, none, WL, WR, g)


def test_pressure_estimate_does_not_always_give_G():
    assert sum(not SL < Ss < SR for SL, Ss, SR in (t.BASE(*c) for c in t.SWAP_CASES)) == 10


@pytest.mark.parametrize("c", t.SAMPLER_SWAPS, ids=lambda c: c.name)
def test_sampler_swap(c):
    assert SWAP_TABLE[c.name] == [", ".join(k for k in t.CHECKS if t.run(k, c, stop=True)[1])]
