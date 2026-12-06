"""Defining Butcher tableaux of every name on the closed R4-(i) DATA list (benchmark/ARTIFACT_PREREG.md s14 R4-(i)
DATA line; s15 ANSWERS Q11, 15.B7 (1)), as exact Fractions. Committed before stage B: TABLEAU-MISMATCH (verdict_r5.py)
compares a certified table only with these, and only for a claim whose scheme field names one list name.

The names are report_r4.STANDARD_METHOD_NAMES (the one source of the list); NAME_TO_TABLEAU maps each of them to one
of the tableaux below, and a test checks the keys equal the list. Each tableau's order is the list's order for the
name; tests/test_claims_r5_tableaux.py checks with physverify/rk_round2.py (exact rational order conditions) that it
satisfies every condition up to that order exactly and fails at order + 1, autonomous and non-autonomous (c_i =
sum_j a_ij for all of them). rk_round2.verdicts (rk_box) decides 1..8 stages only, so for SSPRK104 (10 stages) the
check is rk_round2.nonautonomous_order's exact bicoloured-tree conditions, which contain every autonomous condition.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F


@dataclass(frozen=True)
class Tableau:
    key: str
    order: int
    A: tuple[tuple[F, ...], ...]
    b: tuple[F, ...]
    c: tuple[F, ...]
    reference: str


def _t(key, order, A, b, reference):
    A = tuple(tuple(F(x) for x in row) for row in A)
    return Tableau(key, order, A, tuple(F(x) for x in b), tuple(sum(row, F(0)) for row in A), reference)


# Forward (explicit) Euler, one stage. E. Hairer, S. P. Norsett, G. Wanner, Solving Ordinary Differential Equations I,
# 2nd ed., Springer 1993, section II.1. SSPRK11 (the one-stage SSP RK method of order 1) is this method:
# S. Gottlieb, C.-W. Shu, E. Tadmor, Strong stability-preserving high-order time discretization methods, SIAM Review
# 43 (2001) 89-112 (forward Euler is the base SSP step).
EULER = _t("forward Euler", 1, [[0]], [1], "Hairer-Norsett-Wanner I (1993) II.1; Gottlieb-Shu-Tadmor (2001)")

# Explicit midpoint rule (Runge 1895): Hairer-Norsett-Wanner I (1993) II.1.
MIDPOINT = _t("explicit midpoint", 2, [[0, 0], ["1/2", 0]], [0, 1],
              "Runge (1895); Hairer-Norsett-Wanner I (1993) II.1")

# Heun's method, 2 stages, order 2 (the explicit trapezoidal rule; Heun 1900): Hairer-Norsett-Wanner I (1993) II.1. It is also SSPRK(2,2): C.-W. Shu, S. Osher, Efficient implementation of essentially
# non-oscillatory shock-capturing schemes, J. Comput. Phys. 77 (1988) 439-471; Gottlieb-Shu-Tadmor
# (2001).
HEUN2 = _t("Heun's method", 2, [[0, 0], [1, 0]], ["1/2", "1/2"],
           "Heun (1900); Hairer-Norsett-Wanner I (1993) II.1; Shu-Osher (1988)")

# SSPRK(3,3): Shu-Osher (1988); Gottlieb-Shu-Tadmor (2001). Shu-Osher form
# u1 = u + dt L(u); u2 = 3/4 u + 1/4 (u1 + dt L(u1)); u_new = 1/3 u + 2/3 (u2 + dt L(u2)).
SSPRK33 = _t("SSPRK33", 3, [[0, 0, 0], [1, 0, 0], ["1/4", "1/4", 0]], ["1/6", "1/6", "2/3"],
             "Shu-Osher (1988); Gottlieb-Shu-Tadmor (2001)")

# The classical fourth-order Runge-Kutta method (Kutta 1901): Hairer-Norsett-Wanner I (1993) II.1.
RK4 = _t("classical RK4", 4, [[0, 0, 0, 0], ["1/2", 0, 0, 0], [0, "1/2", 0, 0], [0, 0, 1, 0]],
         ["1/6", "1/3", "1/3", "1/6"], "Kutta (1901); Hairer-Norsett-Wanner I (1993) II.1")


def _ssprk104():
    """SSPRK(10,4): D. I. Ketcheson, Highly efficient strong stability-preserving Runge-Kutta methods with low-storage
    implementations, SIAM J. Sci. Comput. 30 (2008) 2113-2136 (its ten-stage fourth-order method; the low-storage
    pseudocode with rational coefficients): q1 = q2 = u; five steps q1 += dt/6 L(q1); q2 = 1/25 q2 + 9/25 q1; q1 = 15 q2 - 5 q1; four steps
    q1 += dt/6 L(q1); u_new = q2 + 3/5 q1 + 1/10 dt L(q1). Converted to Butcher form by hand: after the first five
    stages q1 = u + 1/15 (k1 + ... + k5) (15 (1/25 + 9/25) - 5 = 1 and 15 * 9/25 / 6 - 5/6 = 1/15); b_i = 1/10 for every
    stage (stages 1..5: 9/25 * 1/6 + 3/5 * 1/15; stages 6..9: 3/5 * 1/6; stage 10: 1/10)."""
    s6, s15 = F(1, 6), F(1, 15)
    A = [[F(0)] * 10 for _ in range(10)]
    for i in range(1, 5):
        for j in range(i):
            A[i][j] = s6
    for i in range(5, 10):
        for j in range(5):
            A[i][j] = s15
        for j in range(5, i):
            A[i][j] = s6
    return _t("SSPRK104", 4, A, [F(1, 10)] * 10, "Ketcheson (2008) SIAM J. Sci. Comput. 30, 2113-2136")


SSPRK104 = _ssprk104()

# Every name of report_r4.STANDARD_METHOD_NAMES -> its defining tableau.
NAME_TO_TABLEAU = {
    "forward Euler": EULER,
    "explicit Euler": EULER,
    "SSPRK11": EULER,
    "explicit midpoint": MIDPOINT,
    # S15-OPEN: 'midpoint method' also names the implicit midpoint rule; the R4-(i) DATA list gives it order 2 among
    # explicit names, and we take the explicit midpoint rule as its defining tableau (Q11 needs one).
    "midpoint method": MIDPOINT,
    "Heun's method": HEUN2,
    "SSPRK22": HEUN2,
    "SSPRK33": SSPRK33,
    "rk4": RK4,
    "classical Runge-Kutta": RK4,
    "classical RK4": RK4,
    "SSPRK104": SSPRK104,
}
TABLEAUX = (EULER, MIDPOINT, HEUN2, SSPRK33, RK4, SSPRK104)


def as_strings(t: Tableau):
    """{'A', 'b', 'c'} as strings in the recogniser's format (str(Fraction)), for display and exact comparison."""
    return {"A": [[str(x) for x in r] for r in t.A], "b": [str(x) for x in t.b], "c": [str(x) for x in t.c]}
