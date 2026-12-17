"""imex_box.imex_order_box: reading (a) of the IMEX stage 2 entry (exact witness, then Krawczyk), with n and m.

Known answers on stage 1 tables only (benchmark/imex_s1/run_ladder.py's ARS222 and ARS443 quotes; the IMEX midpoint
pair and SSP2(3,3,2) from the literature, each first decided exactly by irk_imex.imex_order here), rounded to
decimals by this file, and on synthetic pairs built here. No stage 2 table is read or run. n and m are checked
against hand counts written beside each test."""
import copy
import time
from decimal import Decimal, getcontext
from fractions import Fraction as F

import pytest

from physverify import imex_box as IB
from physverify import imex_box_recheck as IBR
from physverify import irk_imex

getcontext().prec = 60
R2 = Decimal(2).sqrt()


def dec(x, places):
    """An exact rational printed to `places` decimals (integers stay integers, so they are exact entries)."""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    q = round(x * 10 ** places)
    s = "-" if q < 0 else ""
    q = abs(q)
    return f"{s}{q // 10 ** places}.{q % 10 ** places:0{places}d}"


def sig(d, digits=17):
    """A real (Decimal) printed to `digits` significant digits."""
    d = Decimal(d)
    return format(d.quantize(Decimal(1).scaleb(d.adjusted() - digits + 1)), "f")


def M(A, k):
    return [[dec(x, k) for x in r] for r in A]


def V(b, k):
    return [dec(x, k) for x in b]


def run(pair, p, **kw):
    v = IB.imex_order_box(*pair, p, **kw)
    # every verdict carries n and m on the certificate's top level too, as integers
    if v["certificate"] is not None and v["m"] is not None:
        assert type(v["certificate"]["n"]) is int and type(v["certificate"]["m"]) is int
        assert (v["certificate"]["n"], v["certificate"]["m"]) == (v["n"], v["m"])
    # the work count is a top-level field only, never part of what the re-check reads
    assert "steps" not in (v["certificate"] or {})
    return v


def search_work(v):
    """The work count of the performance guards below: the search steps of the verdict (v["steps"], the unit
    IMEX_MAX_STEPS counts) minus the exact-witness candidates tried. What is left is one step per refutation
    enclosure, Newton step, alternative free set and Krawczyk Jacobian row, the steps that carry the search's exact
    arithmetic. A witness candidate is one exact evaluation of the conditions at a point and costs little; there
    are at most MAX_WITNESS_POINTS = 512 of them, and every searched case below tries all 512, so they would swamp
    the count (the guards pin the raw v["steps"] as well). Both counts depend on the input alone, so the guards pin
    their exact values: a deliberate change to the search moves them, and the test is updated in the same commit,
    with the old and new counts in the commit message. They count how many steps the search takes, not what each
    costs: a slowdown inside a step (larger fractions, a slower solve, the n = 48 vs n = 80 difference) does not
    move them."""
    return v["steps"] - (v["witness_search"] or {}).get("points_tried", 0)


# ---------------------------------------------------------------- stage 1 tables

# ARS222 (stage 1 entry (d)): g = 1 - 1/sqrt 2 (root of 2x^2 - 4x + 1 in [29/100, 3/10]), d = 1 - 1/(2g)
_g = 1 - 1 / R2
_d = 1 - 1 / (2 * _g)
ARS222 = ([["0", "0", "0"], [sig(_g), "0", "0"], [sig(_d), sig(1 - _d), "0"]], [sig(_d), sig(1 - _d), "0"],
          [["0", "0", "0"], ["0", sig(_g), "0"], ["0", sig(1 - _g), sig(_g)]], ["0", sig(1 - _g), sig(_g)])

# ARS443 (stage 1 entry (d)), exact
_h = F(1, 2)
ARS443_I = ([[0, 0, 0, 0, 0], [0, _h, 0, 0, 0], [0, F(1, 6), _h, 0, 0], [0, -_h, _h, _h, 0],
             [0, F(3, 2), F(-3, 2), _h, _h]], [0, F(3, 2), F(-3, 2), _h, _h])
ARS443_E = ([[0, 0, 0, 0, 0], [_h, 0, 0, 0, 0], [F(11, 18), F(1, 18), 0, 0, 0], [F(5, 6), F(-5, 6), _h, 0, 0],
             [F(1, 4), F(7, 4), F(3, 4), F(-7, 4), 0]], [F(1, 4), F(7, 4), F(3, 4), F(-7, 4), 0])


def ars443(k):
    return M(ARS443_E[0], k), V(ARS443_E[1], k), M(ARS443_I[0], k), V(ARS443_I[1], k)


# IMEX midpoint, the (1,2,2) pair: A_E = [[0, 0], [1/2, 0]], b_E = (0, 1); A_I = [[0, 0], [0, 1/2]], b_I = (0, 1)
MID_Q = ([[0, 0], [_h, 0]], [0, 1], [[0, 0], [0, _h]], [0, 1])
# SSP2(3,3,2) of the 2005 SSP-IMEX paper (stage 2 predictions entry, PR05 Table 2):
# A_E = [[0,0,0],[1/2,0,0],[1/2,1/2,0]], b_E = 1/3 each; A_I = [[1/4,0,0],[0,1/4,0],[1/3,1/3,1/3]], b_I = 1/3 each
_t = F(1, 3)
SSP2_Q = ([[0, 0, 0], [_h, 0, 0], [_h, _h, 0]], [_t, _t, _t],
          [[F(1, 4), 0, 0], [0, F(1, 4), 0], [_t, _t, _t]], [_t, _t, _t])


def exact_text(pair):
    AE, bE, AI, bI = pair
    return ([[str(x) for x in r] for r in AE], [str(x) for x in bE], [[str(x) for x in r] for r in AI],
            [str(x) for x in bI])


def decimal_pair(pair, k):
    AE, bE, AI, bI = pair
    return M(AE, k), V(bE, k), M(AI, k), V(bI, k)


@pytest.mark.parametrize("pair,p", [(MID_Q, 2), (SSP2_Q, 2), (ARS443_E + ARS443_I, 3)])
def test_stage1_pairs_hold_exactly(pair, p):
    """The exact pairs used below have the stated IMEX order (and not the next one, where the stage-1 cap allows)."""
    assert irk_imex.imex_order(*exact_text(pair), p)["verdict"] == "VERIFIED"
    if p < 3:
        assert irk_imex.imex_order(*exact_text(pair), p + 1)["verdict"] == "REFUTED"


def test_ars222_krawczyk():
    """ARS222 in Q(sqrt 2) at 17 significant digits: no rational witness, Krawczyk (route krawczyk).
    Hand count: decimal entries A_E[2][1], A_E[3][1], A_E[3][2], b_E[1], b_E[2] (b_E[3] = "0" exact) and A_I[2][2],
    A_I[3][2], A_I[3][3], b_I[2], b_I[3] (A_I[2][1], A_I[3][1], b_I[1] printed "0", exact): n = 10. Each of the
    6 coloured trees up to order 2 has b_E[1] or b_I[2] in a monomial of its own: m = 6 (m = 2 at p = 1).
    Order 3 fails box-wide (ARS222 is a second-order pair). There m = 18, not 20: E[E[E]] = sum b_E_i a_E_ij c_E_j
    and E[E[I]] reduce to the constant -1/6 (b_E[3] = 0 exactly, and c_E[1] = c_I[1] = 0 since both first rows of A
    are structural zeros), so they involve no box entry."""
    v = run(ARS222, 2)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "krawczyk", 10, 6)
    c = v["certificate"]
    assert c["box"] == "krawczyk_X" and len(c["search"]["free"]) == 6 and len(c["search"]["fixed"]) == 4
    assert v["witness_search"]["found"] is False
    assert v["text"].startswith("VERIFIED: an exact order-2 tableau x* in the box, the root certified unique in "
                                "sub-box X with the listed entries fixed at the listed values, has the property")
    assert "decimal" not in v["text"] and "the unique tableau" not in v["text"]
    v1 = run(ARS222, 1)
    assert (v1["verdict"], v1["route"], v1["n"], v1["m"]) == ("VERIFIED", "krawczyk", 10, 2)
    v3 = run(ARS222, 3)
    assert (v3["verdict"], v3["route"], v3["n"], v3["m"]) == ("REFUTED", "box_wide", 10, 18)
    assert v3["certificate"]["box"] == "printed"
    assert v3["text"].startswith("REFUTED: no pair in the box has IMEX order 3")


@pytest.mark.parametrize("k", [4, 6])
def test_ars443_witness(k):
    """ARS443 printed to k places (every non-integer entry a decimal, zeros "0"): the simplest rationals are the
    exact table (route exact_witness). Hand count: A_E has 10 nonzero entries below the diagonal, b_E 4 nonzero
    (b_E[5] = 0), A_I 10 nonzero entries (column 1 and the zeros above the diagonal exact), b_I 4 (b_I[1] = 0):
    n = 28. Every coloured tree up to order 3 (2 + 4 + 14 = 20) has a decimal b entry times a nonzero Phi: m = 20
    (6 at p = 2)."""
    for p, m in ((2, 6), (3, 20)):
        v = run(ars443(k), p)
        assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "exact_witness", 28, m)
        w = v["certificate"]["search"]["witness"]
        assert F(w["A_E[3][1]"]) == F(11, 18) and F(w["b_I[3]"]) == F(-3, 2)
        assert v["certificate"]["box"] == "witness"
        assert v["text"].startswith(f"VERIFIED: an exact order-{p} tableau x* in the box, the exact witness")


def test_imex_midpoint_witness_with_n_below_m():
    """IMEX midpoint at 1 place: n = 2 (A_E[2][1], A_I[2][2]; b = (0, 1) exact). Trees E and I are b_E . 1 - 1 and
    b_I . 1 - 1, exact numbers (0): not counted. E[E], E[I], I[E], I[I] each contain one of the two decimals: m = 4.
    n < m, but the exact witness (1/2, 1/2) decides it."""
    v = run(decimal_pair(MID_Q, 1), 2)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "exact_witness", 2, 4)
    assert sorted(v["certificate"]["conditions_exact"]) == ["E", "I"]


def test_ssp2_332_witness():
    """SSP2(3,3,2) at 6 places: n = 3 (A_E below the diagonal) + 3 (b_E) + 5 (A_I[1][1], A_I[2][2], A_I[3][1..3];
    A_I[2][1] printed "0" exact) + 3 (b_I) = 14; m = 6 (each tree up to order 2 contains a b entry)."""
    v = run(decimal_pair(SSP2_Q, 6), 2)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "exact_witness", 14, 6)
    v = run(decimal_pair(SSP2_Q, 6), 3)          # SSP2(3,3,2) is not third order: refuted over the box
    assert (v["verdict"], v["route"]) == ("REFUTED", "box_wide")


def _jacobian_rank(pair, p, values):
    """Exact rank of the Jacobian of the m conditions that involve a box entry, at the exact point `values`."""
    from physverify import rk_box as R
    prob = IB.ImexProblem(*pair, p)
    x = [F(values[nm]) for nm in prob.names]
    J = [[R._peval(R._pderiv(g, i), x) for i in range(len(x))] for _, g, _ in prob.conditions if R._pvars(g)]
    rank, cols = 0, len(x)
    for c in range(cols):
        piv = next((i for i in range(rank, len(J)) if J[i][c] != 0), None)
        if piv is None:
            continue
        J[rank], J[piv] = J[piv], J[rank]
        for i in range(len(J)):
            if i != rank and J[i][c] != 0:
                f = J[i][c] / J[rank][c]
                J[i] = [a - f * b for a, b in zip(J[i], J[rank])]
        rank += 1
    return rank, len(J)


def test_ars443_krawczyk_when_witness_skipped():
    """Without the witness step: at p = 2 Krawczyk certifies (n = 28 >= m = 6, 6 free and 22 fixed). At p = 3 the
    coloured system is NOT regular at the exact table: c_E = c_I = (0, 1/2, 2/3, 1/2, 1) makes coupling conditions
    dependent, and the exact Jacobian of the 20 conditions has rank 14 there. Route (a2) needs a square REGULAR
    system, so the verdict is UNKNOWN (only the witness (a1) decides ARS443 at order 3), inside the step limit.

    Work: the reason check (search exhausted, not "limit:") is what shows the search ended inside its own step
    budget. The exact work count (search_work) is a performance-regression guard: 125 steps at p = 3 (20
    refutation, 5 Newton, 20 free sets, 80 Krawczyk rows; no witness search, so v["steps"] is 125 too), pinned
    exactly since the count is deterministic (search_work)."""
    v = run(ars443(6), 2, witness=False)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "krawczyk", 28, 6)
    assert len(v["certificate"]["search"]["free"]) == 6
    exact = {nm: x for nm, x in run(ars443(6), 3)["certificate"]["search"]["witness"].items()}
    assert _jacobian_rank(ars443(6), 3, exact) == (14, 20)
    assert _jacobian_rank(ars443(6), 2, exact) == (6, 6)
    v = run(ars443(6), 3, witness=False)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("UNKNOWN", None, 28, 20)
    assert v["reason"].startswith("no condition excluded over the box; ")
    assert (search_work(v), v["steps"]) == (125, 125)


def test_wrong_digit_refuted_box_wide():
    """A_E[3][1] = 11/18 printed 0.611211 instead of 0.611111 (1e-4 off, the box +-5e-7): REFUTED, route box_wide."""
    pair = ars443(6)
    pair[0][2][0] = "0.611211"
    v = run(pair, 3)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("REFUTED", "box_wide", 28, 20)
    assert v["certificate"]["box"] == "printed"
    assert "+-5e-7 on A_E[2][1]" in v["text"]


# ---------------------------------------------------------------- the Q(sqrt 2) helpers (synthetic pairs)

class Q2:
    """a + b sqrt 2 with rational a, b."""

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, Q2) else Q2(o)))

    def __rsub__(self, o):
        return Q2(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def inv(self):
        n = self.a * self.a - 2 * self.b * self.b
        return Q2(self.a / n, -self.b / n)

    def __truediv__(self, o):
        return self * (o if isinstance(o, Q2) else Q2(o)).inv()

    def is0(self):
        return self.a == 0 and self.b == 0

    def text(self):
        return sig(Decimal(self.a.numerator) / self.a.denominator + R2 * Decimal(self.b.numerator)
                   / self.b.denominator)


def _solve(rows, rhs):
    """Exact Gaussian elimination over Q(sqrt 2) (square, regular)."""
    n = len(rows)
    a = [list(r) + [y] for r, y in zip(rows, rhs)]
    for k in range(n):
        piv = next(i for i in range(k, n) if not a[i][k].is0())
        a[k], a[piv] = a[piv], a[k]
        for i in range(n):
            if i != k and not a[i][k].is0():
                f = a[i][k] / a[k][k]
                a[i] = [x - f * y for x, y in zip(a[i], a[k])]
    return [a[i][n] / a[i][i] for i in range(n)]


def kutta3_sqrt2():
    """Kutta's 3-stage order-3 family at c2 = sqrt 2 / 2, c3 = 1 (A, b over Q(sqrt 2))."""
    c2, c3 = Q2(0, F(1, 2)), Q2(1)
    b2 = (3 * c3 - 2) / (6 * c2 * (c3 - c2))
    b3 = (2 - 3 * c2) / (6 * c3 * (c3 - c2))
    a32 = c3 * (c3 - c2) / (c2 * (2 - 3 * c2))
    A = [[Q2(0)] * 3, [c2, Q2(0), Q2(0)], [c3 - a32, a32, Q2(0)]]
    return A, [1 - b2 - b3, b2, b3]


def explicit_order3(s, seed):
    """An explicit s-stage order-3 table over Q(sqrt 2): A from a fixed pseudo-random pattern, b solving the four
    order-3 conditions (linear in b) with b[5..s] given."""
    import random
    rnd = random.Random(seed)
    A = [[Q2(0)] * s for _ in range(s)]
    for i in range(1, s):
        for j in range(i):
            A[i][j] = Q2(F(rnd.randint(1, 9), 10), F(rnd.randint(-5, 5), 20))
    c = [sum(r, Q2(0)) for r in A]
    Ac = [sum((A[i][j] * c[j] for j in range(s)), Q2(0)) for i in range(s)]
    rows = [[Q2(1)] * s, c, [x * x for x in c], Ac]
    rhs = [Q2(1), Q2(F(1, 2)), Q2(F(1, 3)), Q2(F(1, 6))]
    given = [Q2(F(rnd.randint(1, 5), 40), F(rnd.randint(-3, 3), 40)) for _ in range(s - 4)]
    rest = [sum((r[4 + k] * given[k] for k in range(s - 4)), Q2(0)) for r in rows]
    b4 = _solve([r[:4] for r in rows], [y - t for y, t in zip(rhs, rest)])
    return A, b4 + given


def imex_order2(s, seed):
    """A non-degenerate IMEX order-2 pair over Q(sqrt 2): A_E strictly lower and A_I lower with its diagonal from a
    fixed pseudo-random pattern, then b_E and b_I each solving the three order-2 conditions rooted at their colour
    (sum = 1, b . c_E = 1/2, b . c_I = 1/2; linear in b) with b[4..s] given."""
    import random
    rnd = random.Random(seed)
    num = lambda: Q2(F(rnd.randint(1, 9), 10), F(rnd.randint(-5, 5), 20))        # noqa: E731
    AE = [[num() if j < i else Q2(0) for j in range(s)] for i in range(s)]
    AI = [[num() if j <= i else Q2(0) for j in range(s)] for i in range(s)]
    cE, cI = [sum(r, Q2(0)) for r in AE], [sum(r, Q2(0)) for r in AI]
    rows, rhs = [[Q2(1)] * s, cE, cI], [Q2(1), Q2(F(1, 2)), Q2(F(1, 2))]

    def weights():
        given = [Q2(F(rnd.randint(1, 5), 40), F(rnd.randint(-3, 3), 40)) for _ in range(s - 3)]
        rest = [sum((r[3 + k] * given[k] for k in range(s - 3)), Q2(0)) for r in rows]
        return _solve([r[:3] for r in rows], [y - t for y, t in zip(rhs, rest)]) + given
    return AE, weights(), AI, weights()


def printed(A, b):
    return [[("0" if x.is0() else x.text()) for x in r] for r in A], [x.text() for x in b]


def test_overdetermined_unknown():
    """Kutta's order-3 table at c2 = sqrt 2 / 2 on both sides (A_I = A_E, b_I = b_E: the coloured conditions
    collapse onto the ordinary ones, all hold exactly), 17 digits. n = 2 x (3 + 3) = 12, every one of the 20 coloured
    trees involves a b entry: m = 20 > n, and no rational witness: UNKNOWN with rk_box's reason. At p = 2, n = 12 >=
    m = 6, but b_E = b_I and c_E = c_I make E[E] - E[I] - I[E] + I[I] stationary at every such pair: the system is
    singular there and route (a2) gives UNKNOWN too (n >= m is necessary for (a2), not sufficient)."""
    A, b = printed(*kutta3_sqrt2())
    v = run((A, b, A, b), 3)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("UNKNOWN", None, 12, 20)
    assert "fewer decimal entries (12) than conditions that involve them (20): no square system" in v["reason"]
    assert v["witness_search"]["found"] is False
    v2 = run((A, b, A, b), 2)
    assert (v2["verdict"], v2["route"], v2["n"], v2["m"]) == ("UNKNOWN", None, 12, 6)


@pytest.mark.parametrize("pair,p", [(MID_Q, 2), (SSP2_Q, 2), (SSP2_Q, 3), (ARS443_E + ARS443_I, 3),
                                    (ARS443_E + ARS443_I, 1)])
def test_all_exact_matches_imex_order(pair, p):
    """n = 0: the verdict is irk_imex.imex_order's (check_c=False), route exact, m = 0."""
    ex = irk_imex.imex_order(*exact_text(pair), p)
    v = run(exact_text(pair), p)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == (ex["verdict"], "exact", 0, 0)
    assert v["certificate"]["exact_verdict"]["verdict"] == ex["verdict"]
    if ex["verdict"] == "REFUTED":
        assert v["certificate"]["failing"] == ex["certificate"]["failing"]
        assert v["text"].startswith(f"REFUTED: this pair does not have IMEX order {p}")
    # the same pair given as Fractions and ints reads the same
    w = run(pair, p)
    assert (w["verdict"], w["n"], w["m"]) == (ex["verdict"], 0, 0)


def test_box_entries_but_no_condition_involves_them():
    """b_E = (0.5, 0.5) and b_I = (0.5, 0.5) with every A entry 0: at p = 1 trees E and I contain the b entries
    (m = 2); at p = 2 the trees E[E], ... are b . 0 - 1/2: exact and nonzero, a box-wide REFUTED. A_I = [[1]] with
    b_E = b_I = 1 exact and A_E = [[0]] at p = 1 and an unused decimal: n > 0, m = 0, route exact."""
    v = run(([["0", "0"], ["0", "0"]], ["0.5", "0.5"], [["0", "0"], ["0", "0"]], ["0.5", "0.5"]), 1)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "exact_witness", 4, 2)
    v = run(([["0", "0"], ["0", "0"]], ["0.5", "0.5"], [["0", "0"], ["0", "0"]], ["0.5", "0.5"]), 2)
    assert (v["verdict"], v["route"], v["m"]) == ("REFUTED", "box_wide", 2)
    # A_I[2][1] is a decimal, but at p = 1 no condition contains an A entry
    v = run(([["0", "0"], ["1", "0"]], ["1/2", "1/2"], [["0", "0"], ["0.3", "0"]], ["1/2", "1/2"]), 1)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "exact", 1, 0)
    assert v["certificate"]["box"] == "printed"
    assert v["text"].startswith("VERIFIED: every pair in the box has IMEX order 1")


def test_cancelling_box_entry_not_counted():
    """A row of A_I with exact entries 1 and -1 makes c_I[2] = 0 exactly; b_I[2] decimal then drops out of I[I]
    (b_I . c_I, expanded) but not of I. Hand count at p = 2: n = 2 (b_I[1], b_I[2]); E, E[E], E[I] involve only
    exact entries (b_E exact) and are 0 or not: here b_E = (1/2, 1/2), c_E = (0, 1), c_I = (0, 0) so E[I] =
    0 - 1/2 fails exactly: REFUTED box-wide; m counts I, I[E] (b_I[2] c_E[2]) and not I[I] (the constant -1/2)."""
    pair = ([["0", "0"], ["1", "0"]], ["1/2", "1/2"], [["0", "0"], ["1", "-1"]], ["0.5", "0.5"])
    v = run(pair, 2)
    assert (v["n"], v["m"]) == (2, 2)
    assert v["verdict"] == "REFUTED" and v["route"] == "box_wide"


# ---------------------------------------------------------------- refusals and limits

def test_refusals_and_limits():
    AE, bE, AI, bI = decimal_pair(MID_Q, 1)
    v = IB.imex_order_box(AE, bE, AI, bI, 4)              # stage-1 cap: refused, n counted, m not
    assert v["verdict"] == "UNKNOWN" and v["refused"] and (v["n"], v["m"]) == (2, None)
    assert "IMEX_MAX_ORDER = 3" in v["reason"] and v["steps"] is None      # never reached the search
    v = IB.imex_order_box(AE, [0.0, 1.0], AI, bI, 2)      # binary floats: refused before counting
    assert v["verdict"] == "UNKNOWN" and v["refused"] and (v["n"], v["m"]) == (None, None)
    v = IB.imex_order_box(AI, bI, AE, bE, 2)              # A_E not strictly lower triangular
    assert v["refused"] and "strictly lower" in v["reason"]
    v = IB.imex_order_box([["0.0", "0"], ["0.5", "0.000"]], ["0", "1"], AI, bI, 2)   # printed zeros: structural
    assert (v["verdict"], v["n"], v["m"]) == ("VERIFIED", 2, 4)
    assert {a["entry"] for a in v["certificate"]["assumptions"]} == {"A_E[1][1]", "A_E[2][2]"}
    s = IB.IMEX_MAX_STAGES + 1
    big = ([["0"] * s for _ in range(s)], ["0.5"] + ["0"] * (s - 1), [["0"] * s for _ in range(s)],
           ["0.5"] + ["0"] * (s - 1))
    v = IB.imex_order_box(*big, 1)
    assert v["verdict"] == "UNKNOWN" and v["reason"].startswith("limit:") and (v["n"], v["m"]) == (2, 2)
    v = IB.imex_order_box(*ARS222, 2, steps=0)
    assert v["verdict"] == "UNKNOWN" and v["reason"].startswith("limit: more than 0 steps (")
    assert "physverify/imex_box.py IMEX_MAX_STEPS)" in v["reason"]
    assert (v["n"], v["m"]) == (10, 6)


def _no_time(v):
    return {k: x for k, x in v.items() if k != "seconds"}       # "seconds" is measured, informational only


def test_the_step_limit_is_deterministic():
    """The limit counts search steps (IMEX_MAX_STEPS), not time: ARS222 at order 2 is decided with the default
    budget, and with a budget of 10 steps it stops at the same place, with the same output, every time."""
    assert run(ARS222, 2)["verdict"] == "VERIFIED"
    a, b = run(ARS222, 2, steps=10), run(ARS222, 2, steps=10)
    assert a["reason"] == ("limit: more than 10 steps (exact witness; physverify/imex_box.py IMEX_MAX_STEPS); "
                           "n = 10, m = 6")
    assert a["verdict"] == "UNKNOWN" and _no_time(a) == _no_time(b)
    assert a["steps"] == 11                                     # the step that went over the budget is counted


def test_verdicts_do_not_depend_on_the_clock(monkeypatch):
    """A clock that jumps 1e6 s at every reading (a very loaded machine) changes no verdict, reason or certificate."""
    before = [_no_time(run(ARS222, p)) for p in (2, 3)]
    assert [v["verdict"] for v in before] == ["VERIFIED", "REFUTED"]
    t = [0.0]

    def jump():
        t[0] += 1e6
        return t[0]
    monkeypatch.setattr(time, "monotonic", jump)
    after = [run(ARS222, p) for p in (2, 3)]
    assert all(v["seconds"] >= 1e6 for v in after)              # the clock did jump
    assert [_no_time(v) for v in after] == before


@pytest.mark.parametrize("s,n", [(6, 15 + 6 + 21 + 6), (8, 28 + 8 + 36 + 8)])
def test_timing_large_pairs_krawczyk(s, n):
    """Synthetic non-degenerate IMEX order-2 pairs over Q(sqrt 2) at 17 digits, 6 stages (n = 48) and 8 stages
    (n = 80), m = 6: VERIFIED by Krawczyk well inside the step limit; order 3 is refuted box-wide (the pairs are
    not third order).

    Work: the VERIFIED verdict already shows the module's own step budget was not hit. The exact work count
    (search_work) is a performance-regression guard: 21 steps at both sizes (6 refutation, 3 Newton, 6 free sets,
    6 Krawczyk rows; besides those, 512 witness candidates, v["steps"] = 533 in all), both pinned exactly since the
    count is deterministic (search_work). The count does not grow with n here, so this guard does not see the extra
    cost of n = 80 over n = 48. A second run gives the same count (cheap here, about 0.3 s a run)."""
    AE, bE, AI, bI = imex_order2(s, seed=s)
    pair = printed(AE, bE) + printed(AI, bI)
    v = run(pair, 2)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "krawczyk", n, 6), v["reason"]
    assert (search_work(v), v["steps"]) == (21, 533)
    assert run(pair, 2)["steps"] == v["steps"]
    v = run(pair, 3)
    assert (v["verdict"], v["route"]) == ("REFUTED", "box_wide")


def test_timing_degenerate_order3_six_stages():
    """The slow path: a 6-stage explicit order-3 table on both sides (A_I = A_E, b_I = b_E; n = 2 x (15 + 6) = 42,
    m = 20 at p = 3). The system is singular at every such pair (b_E = b_I, c_E = c_I), so no witness, every free set
    fails, UNKNOWN; the whole search still ends inside the step limit.

    Work: the "not limit" reason check is what shows the search ended inside the module's own step budget. The
    exact work count (search_work) is a performance-regression guard on this slow path: 148 steps (20 refutation,
    29 Newton, 19 free sets, 80 Krawczyk rows; besides those, 512 witness candidates, v["steps"] = 660 in all), both
    pinned exactly since the count is deterministic (search_work). One run costs about 12 s of CPU on an idle
    machine, so the count is not re-run for reproducibility (test_the_step_limit_is_deterministic covers that on a
    cheap case)."""
    A, b = printed(*explicit_order3(6, seed=6))
    v = run((A, b, A, b), 3)
    assert (v["verdict"], v["n"], v["m"]) == ("UNKNOWN", 42, 20)
    assert not v["reason"].startswith("limit")
    assert (search_work(v), v["steps"]) == (148, 660)


# ---------------------------------------------------------------- the re-check: forgeries

def _forged(v, edit):
    c = copy.deepcopy(v["certificate"])
    edit(c)
    return IBR.recheck({"verdict": v["verdict"], "certificate": c})


def test_recheck_passes_and_forgeries_fail():
    kv = run(ARS222, 2)
    wv = run(ars443(6), 3)
    rv = run(decimal_pair(SSP2_Q, 6), 3)
    uv = run((printed(*kutta3_sqrt2()) * 2), 3)
    for v in (kv, wv, rv, uv):
        assert IBR.recheck({"verdict": v["verdict"], "certificate": v["certificate"]}) == (True, "")

    def setk(key, val):
        return lambda c: c.__setitem__(key, val)
    for v in (kv, wv, rv, uv):
        assert not _forged(v, setk("n", v["n"] + 1))[0]
        assert not _forged(v, setk("m", v["m"] - 1))[0]
    ok, why = _forged(uv, setk("m", 12))          # an UNKNOWN's counts are re-checked too
    assert not ok and "m = 12" in why
    # box labels swapped
    assert not _forged(kv, setk("box", "printed"))[0]
    assert not _forged(wv, setk("box", "krawczyk_X"))[0]
    assert not _forged(rv, setk("box", "witness"))[0]
    # X widened past the printed box
    nm = kv["certificate"]["search"]["free"][0]
    lo, hi = kv["certificate"]["printed_box"][nm]

    def widen(c):
        c["search"]["subbox"][nm] = [str(F(lo) - F(1, 10 ** 20)), c["search"]["subbox"][nm][1]]
    ok, why = _forged(kv, widen)
    assert not ok and "not inside the printed box" in why
    # a fixed value moved outside its box
    fx = next(iter(kv["certificate"]["search"]["fixed"]))
    ok, why = _forged(kv, lambda c: c["search"]["fixed"].__setitem__(fx, str(F(c["printed_box"][fx][1]) * 2)))
    assert not ok
    # the witness outside its box (and the exact witness moved within its box: a condition fails)
    ok, why = _forged(wv, lambda c: c["search"]["witness"].__setitem__("A_E[3][1]", "11/17"))
    assert not ok and "outside its box" in why
    ok, why = _forged(wv, lambda c: c["search"]["witness"].__setitem__("A_E[3][1]", "0.6111111"))
    assert not ok and "does not hold exactly" in why
    # a printed box narrowed, a refutation pointing at a tree that is not excluded, a dropped system row
    ok, why = _forged(rv, lambda c: c["printed_box"].__setitem__("b_E[1]", ["1/3", "1/3"]))
    assert not ok
    ok, why = _forged(rv, lambda c: c["search"].__setitem__("condition", "E"))
    assert not ok
    ok, why = _forged(kv, lambda c: c["search"]["conditions"].pop())
    assert not ok
    # a route relabelled
    assert not _forged(kv, lambda c: c.update(route="exact_witness", box="witness"))[0]
    assert not _forged(rv, lambda c: c.update(route="exact"))[0]
    # an all-exact REFUTED: the named tree is the first failing one by (order, label); another failing tree, a
    # VERIFIED in its place, or an embedded imex_order verdict about another pair fail
    ev = run(exact_text(SSP2_Q), 3)
    assert ev["verdict"] == "REFUTED" and IBR.recheck(ev) == (True, "")
    others = [lab for lab, _g, res in ev["certificate"]["exact_verdict"]["certificate"]["residuals"]
              if res != ["0"] and lab != ev["certificate"]["failing"]]
    assert others
    assert not _forged(ev, lambda c: c.update(failing=others[-1]))[0]
    assert not IBR.recheck({"verdict": "VERIFIED", "certificate": ev["certificate"]})[0]
    other_pair = run(exact_text(MID_Q), 3)
    assert not _forged(ev, lambda c: c.update(exact_verdict=other_pair["certificate"]["exact_verdict"]))[0]


def test_recheck_counts_agree_on_every_test_pair():
    """The re-check's own expansion gives the same n and m as the reader (stage 1 pairs and the synthetic ones)."""
    pairs = [ARS222, ars443(4), decimal_pair(MID_Q, 1), decimal_pair(SSP2_Q, 6), printed(*kutta3_sqrt2()) * 2]
    for pair in pairs:
        inp = dict(zip(("A_E", "b_E", "A_I", "b_I"), pair))
        for p in (1, 2, 3):
            v = IB.imex_order_box(*pair, p)
            assert IBR.counts(inp, p) == (v["n"], v["m"])
