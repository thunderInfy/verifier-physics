"""IMEX stage 2 groundwork: tests of the E low-coefficient lemma (tests only; physverify is unchanged).

THE LEMMA (our derivation, see benchmark/DESIGN_IMEX.md, "Stage 2: E low-coefficient lemma (tests)"). For an exact
Butcher table of order p, R = P/Q with P = det(I - zA + z 1 b^T), Q = det(I - zA) satisfies P = Q e^z + O(z^(p+1)),
and |e^(iy)| = 1, so E(y) = |Q(iy)|^2 - |P(iy)|^2 = O(y^(p+1)): the coefficients of y^j, j <= p, are exactly 0.
Stage 2 will drop them at the unique order-p table in a Krawczyk box and enclose the rest over the box.

What is checked here:
  (a) every exact POSITIVE single-table order claim of the stage-1 ladder (tables parsed from the entry by
      benchmark/imex_s1/run_ladder.py, not retyped): E's coefficients of y^0..y^p are 0; the first nonzero index and
      its value are recorded as data (sign not asserted as a property, only compared with the recorded run);
  (b) one order-deficient negative where dropping the low coefficients would be wrong;
  (c) the generic 2-stage fully implicit table: the y^2 coefficient of E is an explicit polynomial combination of
      the order conditions (ideal membership, multipliers found by a linear solve over Q).
P, Q, E and the order residuals all come from physverify/irk.py (_pq, imag_axis_F, _residuals), in (c) over a ring
of polynomials in the six table symbols via a small adapter with irk's field interface.
"""

from __future__ import annotations

import importlib.util
import itertools
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import irk

ROOT = Path(__file__).resolve().parents[1]
LADDER = ROOT / "benchmark" / "imex_s1" / "run_ladder.py"


def _ladder():
    spec = importlib.util.spec_from_file_location("imex_s1_run_ladder_e", LADDER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _E(F, A, b, reduced=False):
    """E's coefficients in y (low -> high) from irk: unreduced P, Q by default, or P_reduced, Q_reduced."""
    if reduced:
        _, P, Q = irk._stability(F, A, b)
    else:
        P, Q = irk._pq(F, A, b)
    E, _ = irk.imag_axis_F(F, P, Q)
    return E


def _first_nonzero(F, E):
    k = next((j for j, c in enumerate(E) if not F.is_zero(c)), None)
    return None if k is None else (k, F.show(E[k]))


# ---------------------------------------------------------------- (a) the stage-1 positives

def _positive_order_claims():
    """(label, table, which, p) for every expected-VERIFIED single-table order claim of the positives group."""
    rl = _ladder()
    out = []
    for c in rl.positives():
        if c["kind"] == "order" and c["expected"] == "VERIFIED":
            out.append((c["label"], c["table"], c["which"], c["p"]))
    return out


# The run of 2026-12-09: first nonzero coefficient of E (index in y, value as irk shows it: power-basis coordinates
# of the table's field), on the unreduced P, Q. None: E = 0 identically. Recorded data, not part of the lemma.
FIRST_NONZERO = {
    "BE order 1": (2, ["1"]),
    "IM order 2": None,
    "TR order 2": None,
    "G2 order 4": None,
    "R2 order 3": (4, ["1/36"]),
    "SD2 order 2": (4, ["-7/4", "6"]),                 # -7/4 + 6 g2
    "SD3 order 3": (4, ["-1/4", "2", "-3"]),           # -1/4 + 2 g3 - 3 g3^2
    "G3 order 5": None,
    "R3 order 5": (6, ["1/3600", "0"]),
    "ARS222 implicit order 2": (4, ["-7/4", "6"]),
    "ARS222 explicit order 2": (4, ["-1/4", "0"]),
    "ARS443 implicit order 3": (4, ["1/24"]),
    "ARS443 explicit order 3": (4, ["19/144"]),
}

CLAIMS = _positive_order_claims()


def test_the_positive_claims_are_the_expected_set():
    # every single-table order of the ladder's positives, implicit tables of the IMEX pairs included (the explicit
    # tables are covered too: the lemma does not depend on A being implicit)
    assert sorted(lab for lab, *_ in CLAIMS) == sorted(FIRST_NONZERO)


@pytest.mark.parametrize("label,table,which,p", CLAIMS, ids=[c[0] for c in CLAIMS])
def test_low_coefficients_of_E_vanish_at_the_claimed_order(label, table, which, p):
    rl = _ladder()
    t = rl.build(table)
    A_api, b_api = rl.api(t, which)
    assert irk.order(A_api, b_api, p, field=t["field"])["verdict"] == "VERIFIED"   # the premise, decided exactly
    F = irk._field_of(t["field"])
    A, b = irk._table(F, A_api, b_api)
    for reduced in (False, True):
        E = _E(F, A, b, reduced=reduced)
        nonzero_low = [j for j in range(min(p + 1, len(E))) if not F.is_zero(E[j])]
        assert nonzero_low == [], f"{label}: coefficients of y^{nonzero_low} of E are nonzero (reduced={reduced})"
    E = _E(F, A, b)
    first = _first_nonzero(F, E)
    assert first is None or first[0] > p
    assert first == FIRST_NONZERO[label]


# ---------------------------------------------------------------- (b) an order-deficient negative

def test_backward_euler_claimed_order_2_has_a_nonzero_low_coefficient():
    # Backward Euler A = [[1]], b = (1), claimed order 2. By hand: Q = 1 - z, P = det(1 - z + z) = 1, so R = 1/(1 - z)
    # = 1 + z + z^2 + ..., which matches e^z only to O(z^2) (order 1; z^2 coefficient 1 against 1/2).
    # |Q(iy)|^2 = |1 - iy|^2 = 1 + y^2, |P(iy)|^2 = 1, so E = y^2: the y^2 coefficient (j = 2 <= p) is 1, not 0.
    # Dropping the y^0..y^2 coefficients would leave E' = 0 and lose the only term of E.
    v = irk.order([["1"]], ["1"], 2)
    assert v["verdict"] == "REFUTED" and v["certificate"]["failing"] == "[t]"
    F = irk.QQ
    A, b = irk._table(F, [["1"]], ["1"])
    E = _E(F, A, b)
    assert [F.show(c) for c in E] == [["0"], ["0"], ["1"]]
    assert [j for j in range(3) if not F.is_zero(E[j])] == [2]


# ---------------------------------------------------------------- (c) the generic 2-stage table, symbolically

NV = 6
SYMS = ("a11", "a12", "a21", "a22", "b1", "b2")


class MPoly:
    """Exact polynomial in the 6 symbols: {exponent tuple: nonzero Fraction}."""

    __slots__ = ("t",)

    def __init__(self, t=None):
        self.t = {k: Fraction(v) for k, v in (t or {}).items() if v}

    @staticmethod
    def const(q):
        return MPoly({(0,) * NV: Fraction(q)})

    @staticmethod
    def var(i):
        return MPoly({tuple(1 if k == i else 0 for k in range(NV)): Fraction(1)})

    def __add__(self, o):
        o = o if isinstance(o, MPoly) else MPoly.const(o)
        t = dict(self.t)
        for k, v in o.t.items():
            t[k] = t.get(k, 0) + v
        return MPoly(t)

    __radd__ = __add__

    def __neg__(self):
        return MPoly({k: -v for k, v in self.t.items()})

    def __sub__(self, o):
        return self + (-(o if isinstance(o, MPoly) else MPoly.const(o)))

    def __rsub__(self, o):
        return MPoly.const(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, MPoly) else MPoly.const(o)
        t = {}
        for k1, v1 in self.t.items():
            for k2, v2 in o.t.items():
                k = tuple(x + y for x, y in zip(k1, k2))
                t[k] = t.get(k, 0) + v1 * v2
        return MPoly(t)

    __rmul__ = __mul__

    def __eq__(self, o):
        o = o if isinstance(o, MPoly) else MPoly.const(o)
        return self.t == o.t

    def __bool__(self):
        return bool(self.t)

    def degree(self):
        return max((sum(k) for k in self.t), default=-1)

    def __str__(self):
        if not self.t:
            return "0"
        parts = []
        for k in sorted(self.t, key=lambda e: (-sum(e), tuple(-x for x in e))):
            mono = "*".join(SYMS[i] + (f"^{e}" if e > 1 else "") for i, e in enumerate(k) if e)
            parts.append(f"({self.t[k]})" + (f"*{mono}" if mono else ""))
        return " + ".join(parts)


class Ring:
    """irk's field interface over MPoly, so irk._pq, irk.imag_axis_F and irk._residuals run unchanged. inv exists
    only for nonzero constants (Bareiss on a 2 x 2 divides by the initial pivot 1 only)."""

    def zero(self):
        return MPoly()

    def one(self):
        return MPoly.const(1)

    def c(self, q):
        return MPoly.const(q)

    def add(self, a, b):
        return a + b

    def neg(self, a):
        return -a

    def sub(self, a, b):
        return a - b

    def mul(self, a, b):
        return a * b

    def is_zero(self, a):
        return not a

    def eq(self, a, b):
        return a == b

    def inv(self, a):
        assert a.degree() == 0, "inverse of a nonconstant polynomial"
        return MPoly.const(1 / a.t[(0,) * NV])

    def show(self, a):
        return str(a)


R2 = Ring()
a11, a12, a21, a22, b1, b2 = (MPoly.var(i) for i in range(NV))
A_SYM = [[a11, a12], [a21, a22]]
B_SYM = [b1, b2]


def _conditions(p):
    """Order residuals up to p from irk._residuals over the ring, checked against the formulas written out."""
    res = {lab: r for lab, _, _, r in irk._residuals(R2, A_SYM, B_SYM, p)}
    c1, c2 = a11 + a12, a21 + a22
    by_hand = {"t": b1 + b2 - 1, "[t]": b1 * c1 + b2 * c2 - Fraction(1, 2),
               "[t,t]": b1 * c1 * c1 + b2 * c2 * c2 - Fraction(1, 3),
               "[[t]]": b1 * (a11 * c1 + a12 * c2) + b2 * (a21 * c1 + a22 * c2) - Fraction(1, 6)}
    assert set(res) <= set(by_hand)
    for lab, r in res.items():
        assert r == by_hand[lab], lab
    return [res[k] for k in ("t", "[t]", "[t,t]", "[[t]]") if k in res]


def _monomials(deg):
    return [e for d in range(deg + 1) for e in itertools.product(range(d + 1), repeat=NV) if sum(e) == d]


def _solve(cols, target):
    """A solution x of sum_k x_k cols[k] = target (cols, target: {monomial: Fraction}) or None. Exact Gauss-Jordan."""
    rows_keys = sorted(set(target).union(*cols))
    n = len(cols)
    M = [[col.get(r, Fraction(0)) for col in cols] + [target.get(r, Fraction(0))] for r in rows_keys]
    piv_cols, r = [], 0
    for c in range(n):
        pr = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if pr is None:
            continue
        M[r], M[pr] = M[pr], M[r]
        inv = 1 / M[r][c]
        M[r] = [x * inv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        piv_cols.append(c)
        r += 1
    if any(row[n] != 0 for row in M[r:]):
        return None
    x = [Fraction(0)] * n
    for i, c in enumerate(piv_cols):
        x[c] = M[i][n]
    return x


def ideal_multipliers(f, conds, max_deg=4):
    """(degree bound D, multipliers) with f = sum mult_i * conds_i, each multiplier of total degree <= D, for the
    smallest D <= max_deg that works; None if none up to max_deg."""
    for D in range(max_deg + 1):
        basis = [(i, m) for i in range(len(conds)) for m in _monomials(D)]
        cols = [(MPoly({m: 1}) * conds[i]).t for i, m in basis]
        x = _solve(cols, f.t)
        if x is not None:
            mult = [MPoly() for _ in conds]
            for (i, m), v in zip(basis, x):
                if v:
                    mult[i] = mult[i] + MPoly({m: v})
            return D, mult
    return None


def _E_generic():
    P, Q = irk._pq(R2, A_SYM, B_SYM)
    E, _ = irk.imag_axis_F(R2, P, Q)
    return E


def test_generic_two_stage_E_low_coefficients():
    E = _E_generic()
    # y^0: |Q(0)|^2 - |P(0)|^2 = 1 - 1, identically 0; odd powers are 0 identically (imag_axis_F checks evenness)
    assert not E[0] and not E[1] and not E[3]
    # by hand: Q = 1 + Q1 z + Q2 z^2, P = Q + z b^T adj(I - zA) 1 gives P1 = Q1 + B, P2 = Q2 + b.c - B tr A
    # (B = b1 + b2), so the y^2 coefficient Q1^2 - 2 Q2 - P1^2 + 2 P2 = 2 b.c - B^2
    c1, c2 = a11 + a12, a21 + a22
    assert E[2] == 2 * (b1 * c1 + b2 * c2) - (b1 + b2) * (b1 + b2)


@pytest.mark.parametrize("p", [2, 3])
def test_generic_two_stage_y2_coefficient_is_in_the_order_ideal(p):
    E, conds = _E_generic(), _conditions(p)
    assert len(conds) == {2: 2, 3: 4}[p]
    found = ideal_multipliers(E[2], conds, max_deg=4)
    assert found is not None, f"no multipliers of degree <= 4 put the y^2 coefficient in the order-<={p} ideal"
    D, mult = found
    combo = MPoly()
    for m, c in zip(mult, conds):
        combo = combo + m * c
    assert combo == E[2]                     # the identity, exactly
    assert D == 1                            # recorded: found at degree bound 1 (0 fails: B^2 needs a b-multiplier)
    # recorded multipliers: E_2 = -(b1 + b2 + 1) * tau1 + 2 * tau2 (+ 0 * the two order-3 conditions when p = 3),
    # i.e. 2 b.c - B^2 = 2 (b.c - 1/2) - (B - 1)(B + 1)
    assert mult[0] == -(b1 + b2 + 1) and mult[1] == 2 and all(not m for m in mult[2:])
    # every coefficient y^j, j <= p, is then 0 on the order-p variety: y^0, y^1, y^3 identically, y^2 by the identity
    assert all(not E[j] for j in range(p + 1) if j != 2)
