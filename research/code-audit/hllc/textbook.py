"""Textbook HLLC flux for the Euler equations, exact, and the checks of PROPERTIES.md on it.

Written from the jump conditions, without looking at any HLLC source code. The same formulas run on three kinds of
number: Fraction (exact states), Dual (exact derivatives) and sympy symbols (proofs).

    uv run --with sympy==1.13.3 python research/code-audit/hllc/textbook.py      # prints the tables

W = (rho, u, v, p): density, normal velocity, transverse velocity, pressure.
U = (rho, rho u, rho v, E), E = p/(g-1) + rho (u^2 + v^2)/2.
"""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
import random

import numpy as np
import sympy as sp

import clock


# ---------------------------------------------------------------- numbers

class Irrational(Exception):
    """A square root that is not rational: the state is skipped, never rounded."""


def rsqrt(x):
    x = Q(x)
    n, d = isqrt(x.numerator), isqrt(x.denominator)
    if n * n != x.numerator or d * d != x.denominator:
        raise Irrational(x)
    return Q(n, d)


class Dual:
    """value + derivative vector, exact (forward differentiation)."""

    def __init__(self, x, d):
        self.x, self.d = x, d

    def _of(self, o):
        return o if isinstance(o, Dual) else Dual(Q(o), [Q(0)] * len(self.d))

    def __add__(self, o):
        o = self._of(o)
        return Dual(self.x + o.x, [a + b for a, b in zip(self.d, o.d)])

    def __mul__(self, o):
        o = self._of(o)
        return Dual(self.x * o.x, [a * o.x + self.x * b for a, b in zip(self.d, o.d)])

    def __truediv__(self, o):
        o = self._of(o)
        return Dual(self.x / o.x, [(a * o.x - self.x * b) / o.x**2 for a, b in zip(self.d, o.d)])

    def __neg__(self):
        return self * -1

    def __sub__(self, o):
        return self + -self._of(o)

    def __rsub__(self, o):
        return self._of(o) - self

    def __rtruediv__(self, o):
        return self._of(o) / self

    def __lt__(self, o):
        return self.x < self._of(o).x

    def __gt__(self, o):
        return self.x > self._of(o).x

    def __pow__(self, n):
        """Whole exponents n >= 1 only."""
        return self if n == 1 else self * self ** (n - 1)

    __radd__, __rmul__ = __add__, __mul__


# ---------------------------------------------------------------- the textbook equations

class Textbook:
    """One method per formula, so that a planted mistake is one overridden method."""

    name = "textbook"

    def energy(self, W, g):
        r, u, v, p = W
        return p / (g - 1) + r * (u * u + v * v) / 2

    def cons(self, W, g):
        r, u, v, p = W
        return (r, r * u, r * v, self.energy(W, g))

    def flux(self, W, g):
        r, u, v, p = W
        return (r * u, r * u * u + p, r * u * v, u * (self.energy(W, g) + p))

    def sstar(self, WL, WR, SL, SR):
        (rL, uL, _, pL), (rR, uR, _, pR) = WL, WR
        mL, mR = rL * (SL - uL), rR * (SR - uR)
        return (pR - pL + mL * uL - mR * uR) / (mL - mR)

    def star(self, W, S, Ss, g, other):
        """Star state next to W, behind the outer wave S. `other` is the far state (unused; mistakes use it)."""
        r, u, v, p = W
        rs = r * (S - u) / (S - Ss)
        return (rs, rs * Ss, rs * v,
                rs * (self.energy(W, g) / r + (Ss - u) * (Ss + p / (r * (S - u)))))

    def star_flux(self, W, S, Ss, g, other):
        F, U, Us = self.flux(W, g), self.cons(W, g), self.star(W, S, Ss, g, other)
        return tuple(f + S * (a - b) for f, a, b in zip(F, Us, U))

    def region(self, SL, Ss, SR):
        if SL >= 0:
            return "L"
        if SR <= 0:
            return "R"
        return "L*" if Ss >= 0 else "R*"

    def path(self, name, WL, WR, SL, SR, g):
        """The formula of one region, whatever the region tests say."""
        if name in "LR":
            return self.flux(WL if name == "L" else WR, g)
        Ss = self.sstar(WL, WR, SL, SR)
        return self.star_flux(WL, SL, Ss, g, WR) if name == "L*" else self.star_flux(WR, SR, Ss, g, WL)

    def F(self, WL, WR, SL, SR, g):
        return self.path(self.region(SL, self.sstar(WL, WR, SL, SR), SR), WL, WR, SL, SR, g)

    # The textbook fixes no outer speeds. These are one common choice, used where a property needs "the code's own".
    def sound(self, W, g):
        return rsqrt(g * W[3] / W[0])

    def speeds(self, WL, WR, g):
        aL, aR = self.sound(WL, g), self.sound(WR, g)
        return min(WL[1] - aL, WR[1] - aR), max(WL[1] + aL, WR[1] + aR)


T = Textbook()


def star_pressure(W, S, Ss):
    """The one pressure of the jump conditions. It is not the gas-law pressure of the star state."""
    return W[3] + W[0] * (S - W[1]) * (Ss - W[1])


def internal(U):
    """Internal energy per mass of a conserved state."""
    return U[3] / U[0] - (U[1] ** 2 + U[2] ** 2) / (2 * U[0] ** 2)


def mirror(W):
    return (W[0], -W[1], W[2], W[3])


def good(WL, WR, SL, SR):
    """Condition G of PROPERTIES.md."""
    return SL < WL[1] and SR > WR[1] and SL < T.sstar(WL, WR, SL, SR) < SR


# ---------------------------------------------------------------- exact states

GAMMAS = (Q(5, 3), Q(7, 5), Q(25, 16))   # 25/16 is a square, so sqrt(p/rho) is rational too


def states(n, seed=1):
    """n pairs (WL, WR, g) with rational sound speeds; a third of the velocities are small, some densities tiny."""
    rnd = random.Random(seed)

    def one(g):
        r = Q(rnd.randint(1, 12), 4) * rnd.choice((1, 1, 1, Q(1, 10**5), 1000))
        a = Q(rnd.randint(1, 12), 4)
        u = Q(rnd.randint(-24, 24), rnd.choice((4, 4, 16)))
        return (r, u, Q(rnd.randint(-8, 8), 4), r * a * a / g)

    for _ in range(n):
        g = rnd.choice(GAMMAS)
        yield one(g), one(g), g


def given_speeds(n, seed=2):
    """Pairs with speeds chosen by us: the common choice, moved outwards by 0, 1/2 or 2 on each side."""
    rnd = random.Random(seed)
    for WL, WR, g in states(n, seed):
        SL, SR = T.speeds(WL, WR, g)
        yield WL, WR, SL - rnd.choice((0, Q(1, 2), 2)), SR + rnd.choice((0, Q(1, 2), 2)), g


# ---------------------------------------------------------------- checks at exact states
# A check gets one state at a time and yields (label, ok). See run() for undefined values.

CHECKS, FACTS = {}, {"H9", "H12", "H14"}


def check(source, n, seed):
    def deco(f):
        CHECKS[f.__name__.upper()] = lambda c: (lambda case=case: f(c, *case) for case in source(n, seed))
        return f
    return deco


def run(name, c, stop=False):
    """(states checked, states failed, first failing state).

    A division by zero is a failure at that state. A state with an irrational sound speed is skipped.
    """
    n, bad, first = 0, 0, None
    for case in CHECKS[name](c):
        try:
            for label, ok in case():
                n += 1
                if not ok:
                    bad, first = bad + 1, first or label
        except ZeroDivisionError:
            n, bad, first = n + 1, bad + 1, first or "undefined"
        except Irrational:
            pass
        if bad and stop:
            break
    return n, bad, first


@check(states, 200, 1)
def h1(c, W, _, g):
    yield (W, g), c.flux(W, g) == T.flux(W, g)


@check(given_speeds, 200, 2)
def h2(c, W, _, SL, SR, g):
    a = T.sound(W, g)
    for lo, hi in ((W[1] - a, W[1] + a), (W[1] - 2 * a, W[1] + 3 * a), c.speeds(W, W, g)):
        yield (W, lo, hi, g), c.F(W, W, lo, hi, g) == T.flux(W, g)


@check(states, 600, 3)
def h3(c, WL, WR, g):
    SL, SR = c.speeds(WL, WR, g)
    if good(WL, WR, SL, SR):
        yield (WL, WR, SL, SR, g), c.F(WL, WR, SL, SR, g) == T.F(WL, WR, SL, SR, g)


@check(given_speeds, 200, 4)
def h4(c, WL, WR, SL, SR, g):
    Ss = c.sstar(WL, WR, SL, SR)
    A, B = c.star(WL, SL, Ss, g, WR), c.star(WR, SR, Ss, g, WL)
    FA, FB = c.star_flux(WL, SL, Ss, g, WR), c.star_flux(WR, SR, Ss, g, WL)
    jumps = ((SL, T.cons(WL, g), T.flux(WL, g), A, FA), (Ss, A, FA, B, FB),
             (SR, B, FB, T.cons(WR, g), T.flux(WR, g)))
    yield (WL, WR, SL, SR, g), all(f2 - f1 == S * (u2 - u1) for S, U1, F1, U2, F2 in jumps
                                   for u1, f1, u2, f2 in zip(U1, F1, U2, F2))


@check(given_speeds, 500, 5)
def h5(c, WL, WR, SL, SR, g):
    """At a tie, the formulas of the paths taken just before, at and just after it must give one value."""
    e = Q(1, 10**9)

    def same(WL, WR, SL, SR, Ss, moves):
        names = {c.region(SL + i * e, Ss + j * e, SR + k * e) for i, j, k in moves}
        return len({c.path(n, WL, WR, SL, SR, g) for n in names}) == 1

    def shift(W, s):
        return (W[0], W[1] - s, W[2], W[3])

    # SL = 0 and SR = 0: move the states to the frame of that wave
    for s, moves in ((SL, ((-1, 0, 0), (0, 0, 0), (1, 0, 0))), (SR, ((0, 0, -1), (0, 0, 0), (0, 0, 1)))):
        a, b, lo, hi = shift(WL, s), shift(WR, s), SL - s, SR - s
        if good(a, b, lo, hi):
            yield (a, b, lo, hi, g), same(a, b, lo, hi, c.sstar(a, b, lo, hi), moves)
    # S* = 0: S* is affine in pR, solve for it
    if SL < 0 < SR:
        s0, s1 = (c.sstar(WL, (*WR[:3], Q(p)), SL, SR) for p in (0, 1))
        if s0 != s1 and s0 / (s0 - s1) > 0:
            b = (*WR[:3], s0 / (s0 - s1))
            yield (WL, b, SL, SR, g), same(WL, b, SL, SR, Q(0), ((0, -1, 0), (0, 0, 0), (0, 1, 0)))
    # an S* that ignores the pressures vanishes for two gases at rest
    a, b = ((W[0], Q(0), *W[2:]) for W in (WL, WR))
    lo, hi = T.speeds(a, b, g)
    if c.sstar(a, b, lo, hi) == 0:
        yield (a, b, lo, hi, g), same(a, b, lo, hi, Q(0), ((0, -1, 0), (0, 0, 0), (0, 1, 0)))


@check(states, 300, 6)
def h6(c, WL, B, g):
    WR = (g * WL[3] / T.sound(B, g) ** 2, WL[1], B[2], WL[3])     # same u and p, rational sound speed
    for lo, hi in (c.speeds(WL, WR, g), (WL[1] - 1, WL[1] + 2)):
        if lo < WL[1] < hi:
            yield (WL, WR, lo, hi, g), c.F(WL, WR, lo, hi, g) == T.flux(WL if WL[1] >= 0 else WR, g)


@check(given_speeds, 300, 7)
def h7(c, WL, WR, SL, SR, g):
    if good(WL, WR, SL, SR):
        F, M = c.F(WL, WR, SL, SR, g), c.F(mirror(WR), mirror(WL), -SR, -SL, g)
        yield (WL, WR, SL, SR, g), M == (-F[0], F[1], -F[2], -F[3])


@check(states, 200, 8)
def h8(c, W, _, g):
    SL, SR = c.speeds(W, W, g)
    a = T.sound(W, g)
    yield (W, g), SL <= W[1] - a and SR >= W[1] + a


@check(states, 400, 9)
def h9(c, WL, WR, g):
    SL, SR = c.speeds(WL, WR, g)
    Ss = c.sstar(WL, WR, SL, SR)
    n = c.region(SL, Ss, SR)
    if n in ("L*", "R*"):
        U = c.star(WL, SL, Ss, g, WR) if n == "L*" else c.star(WR, SR, Ss, g, WL)
        yield (WL, WR, SL, SR, g), U[0] > 0 and internal(U) > 0


def from_cons(U, g):
    r, m, n, E = U
    u, v = m / r, n / r
    return (r, u, v, (g - 1) * (E - r * (u * u + v * v) / 2))


def jacobian(f, W, g):
    """Derivative of f(W) in the conserved variables, exact."""
    U = [Dual(x, [Q(i == j) for j in range(4)]) for i, x in enumerate(T.cons(W, g))]
    rows = [x if isinstance(x, Dual) else Dual(Q(x), [Q(0)] * 4) for x in f(from_cons(U, g))]
    return sp.Matrix(4, 4, lambda i, j: sp.Rational(rows[i].d[j].numerator, rows[i].d[j].denominator))


X = sp.Symbol("x")


def roots_real(M, nonneg):
    """All eigenvalues of a rational matrix real (and >= 0), by counting roots exactly."""
    total = 0
    for f, k in M.charpoly(X).as_poly(X).sqf_list()[1]:
        total += k * f.count_roots(0 if nonneg else None, None)
    return total == M.rows


def diagonalizable(M):
    """The square-free part of the characteristic polynomial annihilates M."""
    P = sp.eye(M.rows)
    for f, _ in M.charpoly(X).as_poly(X).sqf_list()[1]:
        V = sp.zeros(M.rows)
        for a in f.all_coeffs():
            V = V * M + a * sp.eye(M.rows)
        P = P * V
    return P.is_zero_matrix


@check(states, 16, 10)
def h10(c, W, _, g):
    for u in (W[1], Q(0)):
        W = (W[0], u, *W[2:])
        a = T.sound(W, g)
        for lo, hi in (c.speeds(W, W, g), (u - a, u + a), (u - 2 * a, u + a), (u - a, u + 3 * a)):
            n = c.region(lo, c.sstar(W, W, lo, hi), hi)
            AL = jacobian(lambda V: c.path(n, V, W, lo, hi, g), W, g)
            AR = jacobian(lambda V: c.path(n, W, V, lo, hi, g), W, g)
            A = jacobian(lambda V: T.flux(V, g), W, g)
            yield (W, lo, hi, g), AL + AR == A and roots_real(AL - AR, True)


@check(states, 60, 11)
def h11(c, W, _, g):
    A = jacobian(lambda V: c.flux(V, g), W, g)
    yield (W, g), roots_real(A, False) and diagonalizable(A)


@check(states, 300, 12)
def h12(c, WL, WR, g):
    F = c.F(WL, WR, *c.speeds(WL, WR, g), g)
    for k, s in ((Q(1, 1000), 1), (1, 3)):
        a, b = ((k * r, s * u, s * v, k * s * s * p) for r, u, v, p in (WL, WR))
        yield (WL, WR, k, s, g), c.F(a, b, *c.speeds(a, b, g), g) == tuple(
            k * f * s**n for f, n in zip(F, (1, 2, 2, 3)))


@check(states, 600, 13)
def h13(c, WL, WR, g):
    """Samples only. On the C file a pass here is TESTED, never VERIFIED: see H13 in PROPERTIES.md."""
    for a, b in ((WL, WR), (WL, WL), (WL, mirror(WL))):
        SL, SR = c.speeds(a, b, g)
        c.F(a, b, SL, SR, g)                                      # run() counts a division by zero as a failure
        yield (a, b, SL, SR, g), True


@check(states, 400, 14)
def h14(c, WL, WR, g):
    yield (WL, WR, g), good(WL, WR, *c.speeds(WL, WR, g))


@check(states, 300, 15)
def h15(c, WL, WR, g):
    s = Q(5, 2)
    F = c.F(WL, WR, *c.speeds(WL, WR, g), g)
    a, b = ((r, u, v + s, p) for r, u, v, p in (WL, WR))
    yield (WL, WR, g), c.F(a, b, *c.speeds(a, b, g), g) == (
        F[0], F[1], F[2] + s * F[0], F[3] + s * F[2] + s * s * F[0] / 2)


# ---------------------------------------------------------------- planted mistakes

def mistake(name, **methods):
    return type("Mistake", (Textbook,), {"name": name, **methods})()


def _sstar(num, den):
    def f(self, WL, WR, SL, SR):
        (rL, uL, _, pL), (rR, uR, _, pR) = WL, WR
        mL, mR = rL * (SL - uL), rR * (SR - uR)
        return num(pL, pR, mL, mR, uL, uR) / den(mL, mR)
    return f


def _swapped_density(self, WL, WR, SL, SR):
    return T.sstar((WR[0], *WL[1:]), (WL[0], *WR[1:]), SL, SR)


def _star(rho=None, v=None, energy=None):
    def f(self, W, S, Ss, g, other):
        r, u, vv, p = W
        rs = rho(r, S, u, Ss) if rho else r * (S - u) / (S - Ss)
        e = energy(W, S, Ss, other) if energy else (Ss - u) * (Ss + p / (r * (S - u)))
        return (rs, rs * Ss, rs * (v(vv, other) if v else vv), rs * (self.energy(W, g) / r + e))
    return f


def _star_flux_with_sstar(self, W, S, Ss, g, other):
    return tuple(f + Ss * (a - b) for f, a, b in
                 zip(self.flux(W, g), self.star(W, S, Ss, g, other), self.cons(W, g)))


def _region(f):
    return lambda self, SL, Ss, SR: f(SL, Ss, SR)


def _floor(self, W, g):
    return Textbook.flux(self, (max(W[0], Q(1, 1000)), *W[1:]), g)


def _speeds(f):
    def s(self, WL, WR, g):
        return f(WL[1], self.sound(WL, g), WR[1], self.sound(WR, g))
    return s


MISTAKES = [
    mistake("S*: pressure difference has the wrong sign",
            sstar=_sstar(lambda pL, pR, mL, mR, uL, uR: pL - pR + mL * uL - mR * uR, lambda mL, mR: mL - mR)),
    mistake("S*: plus for minus in the denominator",
            sstar=_sstar(lambda pL, pR, mL, mR, uL, uR: pR - pL + mL * uL - mR * uR, lambda mL, mR: mL + mR)),
    mistake("S*: left and right density swapped", sstar=_swapped_density),
    mistake("S*: pressure difference left out",
            sstar=_sstar(lambda pL, pR, mL, mR, uL, uR: mL * uL - mR * uR, lambda mL, mR: mL - mR)),
    mistake("S*: 1e-12 added to the denominator",
            sstar=_sstar(lambda pL, pR, mL, mR, uL, uR: pR - pL + mL * uL - mR * uR,
                         lambda mL, mR: mL - mR - Q(1, 10**12))),
    mistake("star energy: p term missing", star=_star(energy=lambda W, S, Ss, o: (Ss - W[1]) * Ss)),
    mistake("star energy: p of the other side",
            star=_star(energy=lambda W, S, Ss, o: (Ss - W[1]) * (Ss + o[3] / (W[0] * (S - W[1]))))),
    mistake("star density: not changed by the wave", star=_star(rho=lambda r, S, u, Ss: r)),
    mistake("star state: transverse momentum dropped", star=_star(v=lambda v, o: 0 * v)),
    mistake("star state: transverse velocity of the other side", star=_star(v=lambda v, o: o[2])),
    mistake("star flux: S* used for SK", star_flux=_star_flux_with_sstar),
    mistake("region: < for > in the S* test",
            region=_region(lambda SL, Ss, SR: "L" if SL >= 0 else "R" if SR <= 0 else "L*" if Ss < 0 else "R*")),
    mistake("region: SR <= 0 test missing",
            region=_region(lambda SL, Ss, SR: "L" if SL >= 0 else "L*" if Ss >= 0 else "R*")),
    mistake("region: S* > 0 for S* >= 0",
            region=_region(lambda SL, Ss, SR: "L" if SL >= 0 else "R" if SR <= 0 else "L*" if Ss > 0 else "R*")),
    mistake("flux: p missing in the energy flux",
            flux=lambda self, W, g: (*T.flux(W, g)[:3], W[1] * self.energy(W, g))),
    mistake("energy: transverse kinetic energy missing",
            energy=lambda self, W, g: W[3] / (g - 1) + W[0] * W[1] * W[1] / 2),
    mistake("energy: g fixed at 7/5", energy=lambda self, W, g: T.energy(W, Q(7, 5))),
    mistake("flux: density floor 1e-3", flux=_floor),
    mistake("sound speed: g missing", sound=lambda self, W, g: rsqrt(W[3] / W[0])),
    mistake("speeds: max for min in SL",
            speeds=_speeds(lambda uL, aL, uR, aR: (max(uL - aL, uR - aR), max(uL + aL, uR + aR)))),
    mistake("speeds: SL from the left, SR from the right only",
            speeds=_speeds(lambda uL, aL, uR, aR: (uL - aL, uR + aR))),
    mistake("speeds: no sound speed, SL = min(uL, uR), SR = max(uL, uR)",
            speeds=_speeds(lambda uL, aL, uR, aR: (min(uL, uR), max(uL, uR)))),
    mistake("S*: numerator and denominator both with flipped sign",
            sstar=_sstar(lambda pL, pR, mL, mR, uL, uR: pL - pR - mL * uL + mR * uR, lambda mL, mR: mR - mL)),
]


def mutation_table():
    """[(name, FAULT properties that fail, FACT properties that fail)]"""
    out = []
    for c in MISTAKES:
        hit = [k for k in CHECKS if run(k, c, stop=True)[1]]
        out.append((c.name, [k for k in hit if k not in FACTS], [k for k in hit if k in FACTS]))
    return out


# ---------------------------------------------------------------- proofs (sympy)
# Each returns expressions that must be identically zero. What sympy cannot carry (signs) is written as an identity
# whose right side is visibly positive.

rL, rR, pL, pR, a_, b_, c_, g_ = sp.symbols("rho_L rho_R p_L p_R a b c g", positive=True)
uL, uR, vL, vR, SL_, SR_ = sp.symbols("u_L u_R v_L v_R S_L S_R", real=True)
WLs, WRs = (rL, uL, vL, pL), (rR, uR, vR, pR)
STAR = T.sstar(WLs, WRs, SL_, SR_)


def zero(e):
    return sp.cancel(sp.together(e)) == 0


def minus(A, B):
    return [x - y for x, y in zip(A, B)]


def prove_derivation():
    """Solve the jump conditions for S*, the star states and p*; compare with the quoted formulas."""
    out, press = [], []
    s = sp.Symbol("s", real=True)
    for W, S in ((WLs, SL_), (WRs, SR_)):
        r, u, v, p = W
        U, F = T.cons(W, g_), T.flux(W, g_)
        rs, ps, n, E = sp.symbols("rs ps n E")
        sol = sp.solve([F[0] - rs * s + S * (rs - U[0]),
                        F[1] - (rs * s * s + ps) + S * (rs * s - U[1]),
                        F[2] - n * s + S * (n - U[2]),
                        F[3] - s * (E + ps) + S * (E - U[3])], [rs, ps, n, E], dict=True)
        assert len(sol) == 1                         # linear system, one solution
        sol = sol[0]
        press.append(sol[ps])
        out += minus((sol[rs], sol[rs] * s, sol[n], sol[E]), T.star(W, S, s, g_, None))
        out.append(sol[ps] - star_pressure(W, S, s))
    speeds = sp.solve(press[0] - press[1], s)        # one pressure on both sides of the contact fixes S*
    assert len(speeds) == 1
    return out + [speeds[0] - STAR]


def prove_h3_h4():
    """The contact jump, and two other usual ways of writing the star flux (true for any contact speed s).

    The outer jumps hold by the definition of star_flux.
    """
    s = sp.Symbol("s", real=True)
    A, B = T.star(WLs, SL_, s, g_, None), T.star(WRs, SR_, s, g_, None)
    FA, FB = T.star_flux(WLs, SL_, s, g_, None), T.star_flux(WRs, SR_, s, g_, None)
    dp = star_pressure(WRs, SR_, s) - star_pressure(WLs, SL_, s)      # the contact jump fails by exactly this
    out = [fb - fa - s * (y - x) - dp * d for x, y, fa, fb, d in zip(A, B, FA, FB, (0, 1, 0, s))]
    out.append(dp.subs(s, STAR))                                      # and S* makes it zero
    for W, S in ((WLs, SL_), (WRs, SR_)):
        ps, U, F = star_pressure(W, S, s), T.star(W, S, s, g_, None), T.star_flux(W, S, s, g_, None)
        out += minus(F, (U[0] * s, U[1] * s + ps, U[2] * s, (U[3] + ps) * s))
        out += [f - (s * (S * q - h) + S * ps * d) / (S - s)
                for f, q, h, d in zip(F, T.cons(W, g_), T.flux(W, g_), (0, 1, 0, s))]
    return out


def prove_h2_h6():
    """Equal states, then an isolated contact."""
    out = []
    for A, B in ((WLs, WLs), (WLs, (rR, uL, vR, pL))):
        out.append(T.sstar(A, B, SL_, SR_) - uL)
        out += minus(T.path("L*", A, B, SL_, SR_, g_), T.flux(A, g_))
        out += minus(T.path("R*", A, B, SL_, SR_, g_), T.flux(B, g_))
    return out


def prove_h5():
    """SL = 0, SR = 0 (S* not 0), and S* = 0 with pR solved from S* = 0."""
    out = minus([x.subs(SL_, 0) for x in T.path("L*", WLs, WRs, SL_, SR_, g_)], T.flux(WLs, g_))
    out += minus([x.subs(SR_, 0) for x in T.path("R*", WLs, WRs, SL_, SR_, g_)], T.flux(WRs, g_))
    W0 = (rR, uR, vR, sp.solve(STAR, pR)[0])
    ps = star_pressure(WLs, SL_, 0)
    for n in ("L*", "R*"):
        out += minus(T.path(n, WLs, W0, SL_, SR_, g_), (0, ps, 0, 0))
    return out


def h5_corner():
    """Mass flux of path L* when SL = -e and S* = k e, as e -> 0: it depends on k, so there is no limit."""
    e, k = sp.symbols("e k", positive=True)
    m = T.star_flux(WLs, -e, k * e, g_, None)[0]
    return sp.simplify(sp.limit(m, e, 0) - rL * uL * k / (1 + k))


def prove_h7():
    """S* changes sign; then the plain flux and the star flux (any contact speed s) mirror. Same formula on both sides."""
    s = sp.Symbol("s", real=True)
    out = [T.sstar(mirror(WRs), mirror(WLs), -SR_, -SL_) + STAR]
    for F, G in ((T.flux(WLs, g_), T.flux(mirror(WLs), g_)),
                 (T.star_flux(WLs, SL_, s, g_, None), T.star_flux(mirror(WLs), -SL_, -s, g_, None))):
        out += minus(G, (-F[0], F[1], -F[2], -F[3]))
    return out


def prove_h12_h15():
    k, s, d = sp.symbols("k s d", positive=True)
    out = []
    for n in ("L", "R", "L*", "R*"):
        F = T.path(n, WLs, WRs, SL_, SR_, g_)
        A, B = ((k * r, s * u, s * v, k * s * s * p) for r, u, v, p in (WLs, WRs))
        G = T.path(n, A, B, s * SL_, s * SR_, g_)
        out += minus(G, [k * f * s**i for f, i in zip(F, (1, 2, 2, 3))])
        A, B = ((r, u, v + d, p) for r, u, v, p in (WLs, WRs))
        G = T.path(n, A, B, SL_, SR_, g_)
        out += minus(G, (F[0], F[1], F[2] + d * F[0], F[3] + d * F[2] + d * d * F[0] / 2))
    return out


def prove_h9():
    """Star internal energy e* = e + d p/(rho w) + d^2/2 with w = S - u, d = S* - u, and its completed square."""
    s = sp.Symbol("s", real=True)
    U = T.star(WLs, SL_, s, g_, None)
    w, d, e = SL_ - uL, s - uL, pL / ((g_ - 1) * rL)
    q = pL / (rL * w)
    square = (d + q) ** 2 / 2 + (w**2 - (g_ - 1) * pL / (2 * rL)) * pL / ((g_ - 1) * rL * w**2)
    # p* > 0 iff A B (uR-uL) < A pR + B pL, with A = rL (uL-SL), B = rR (SR-uR)
    A, B = rL * (uL - SL_), rR * (SR_ - uR)
    return [internal(U) - (e + d * q + d**2 / 2), internal(U) - square,
            star_pressure(WLs, SL_, STAR) - (A * pR + B * pL - A * B * (uR - uL)) / (A + B)]


def prove_h14():
    """If SL <= uL-aL, uR-aR and SR >= uR+aR then S* > SL (S* < SR is the mirror image)."""
    aL, aR, x, y, z = sp.symbols("a_L a_R x y z", nonnegative=True)      # x, y, z: how far the speeds lie outside
    W1 = (rL, uL, vL, rL * aL**2 / g_)
    SLx = uL - aL - x
    W2 = (rR, SLx + aR + y, vR, rR * aR**2 / g_)
    SRx = W2[1] + aR + z
    den = rL * (aL + x) + rR * (aR + z)                                  # = -(mL - mR) > 0
    lhs = (T.sstar(W1, W2, SLx, SRx) - SLx) * den
    rhs = (rL * (aL + x) ** 2 + W1[3] + rR * ((aR + z) * (aR + y) - aR**2) + rR * aR**2 * (g_ - 1) / g_)
    return [lhs - rhs]


def sym_jacobian(f, W, at):
    """Derivative of f(W) in conserved variables at the state `at`: (dF/dW)(dU/dW)^-1."""
    dF, dU = (sp.Matrix(x).jacobian(W).subs(at, simultaneous=True) for x in (f, T.cons(W, g_)))
    return (dF * dU.inv()).applyfunc(sp.cancel)


def d_matrix(path):
    """(u, A, A_L, A_R) at equal states with SL = u-b, SR = u+c, p = rho a^2/g."""
    r, u, v = sp.symbols("rho u v", real=True)
    at = {rL: r, rR: r, uL: u, uR: u, vL: v, vR: v, pL: r * a_**2 / g_, pR: r * a_**2 / g_,
          SL_: u - b_, SR_: u + c_}
    s = sp.Symbol("s", real=True)                  # chain rule through S*, which is u at equal states (H2)
    near, S = (WLs, SL_) if path == "L*" else (WRs, SR_)
    F = T.star_flux(near, S, s, g_, None)
    slope = sp.Matrix([sp.diff(f, s) for f in F]).subs(s, u).subs(at, simultaneous=True)
    direct = sym_jacobian([f.subs(s, u) for f in F], near, at)
    side = {W: (slope * sym_jacobian([STAR], W, at)).applyfunc(sp.cancel) for W in (WLs, WRs)}
    side[near] += direct
    return u, sym_jacobian(T.flux(WLs, g_), WLs, at), side[WLs], side[WRs]


def prove_h10():
    """D on path L*. With t = (b-u)/b in (0,1] and K = (bc+a^2)/(b+c):

    eigenvalues u, u and the roots of x^2 - 2(u + tK)x + det, with
    disc/4 = a^2 (1-t)^2 + t^2 (b^2-a^2)(c^2-a^2)/(b+c)^2 and
    det    = a^2 t(2-t) + (1-t)^2 (b^2-a^2) + 2t(1-t) c (b^2-a^2)/(b+c).
    """
    u, A, AL, AR = d_matrix("L*")
    out = list(AL + AR - A)
    t, K = (b_ - u) / b_, (b_ * c_ + a_**2) / (b_ + c_)
    det = a_**2 * t * (2 - t) + (1 - t) ** 2 * (b_**2 - a_**2) + 2 * t * (1 - t) * c_ * (b_**2 - a_**2) / (b_ + c_)
    disc = a_**2 * (1 - t) ** 2 + t**2 * (b_**2 - a_**2) * (c_**2 - a_**2) / (b_ + c_) ** 2
    out.append((u + t * K) ** 2 - det - disc)
    p = (AL - AR).charpoly(X).as_expr()
    out.append(p - (X - u) ** 2 * (X**2 - 2 * (u + t * K) * X + det))
    # at the usual speeds b = c = a these are |u-a|, |u+a|
    out.append((p - (X - u) ** 2 * (X - (a_ - u)) * (X - (a_ + u))).subs({b_: a_, c_: a_}))
    # u = 0: both star paths have the same derivatives, so the flux is differentiable there
    _, _, BL, BR = d_matrix("R*")
    out += list((AL - BL).subs(u, 0)) + list((AR - BR).subs(u, 0))
    return out


def prove_h11():
    """A R = R Lambda with an R whose determinant is a non-zero monomial, so no state is special."""
    r, u, v = sp.symbols("rho u v", real=True)
    A = sym_jacobian(T.flux(WLs, g_), WLs, {rL: r, uL: u, vL: v, pL: r * a_**2 / g_})
    k = (u**2 + v**2) / 2
    H = a_**2 / (g_ - 1) + k
    R = sp.Matrix([[1, 1, 0, 1], [u - a_, u, 0, u + a_], [v, v, 1, v], [H - u * a_, k, v, H + u * a_]])
    return list(A * R - R * sp.diag(u - a_, u, u, u + a_)) + [R.det() ** 2 - (2 * a_**3 / (g_ - 1)) ** 2]


PROOFS = {
    "S*, star states, p* solved from the jumps": prove_derivation, "H3, H4": prove_h3_h4, "H2, H6": prove_h2_h6,
    "H5": prove_h5, "H7": prove_h7, "H9 (conditions)": prove_h9, "H10": prove_h10, "H11": prove_h11,
    "H12, H15": prove_h12_h15, "H14 (sufficient speeds)": prove_h14,
}


# ---------------------------------------------------------------- single exact examples used in PROPERTIES.md

def example_negative_star_pressure():
    """No vacuum, common speeds, and the pressure of the jump conditions is negative. Returns (p*, e*, vacuum?)."""
    g = Q(5, 3)
    WL, WR = (Q(1), Q(-1), Q(0), Q(3, 5)), (Q(1), Q(1), Q(0), Q(3, 5))
    SL, SR = T.speeds(WL, WR, g)
    Ss = T.sstar(WL, WR, SL, SR)
    return (star_pressure(WL, SL, Ss), internal(T.star(WL, SL, Ss, g, WR)),
            WR[1] - WL[1] >= 2 * (T.sound(WL, g) + T.sound(WR, g)) / (g - 1))


def example_order_fails():
    """SL = uL-aL, SR = uR+aR: S* falls left of SL, and the flux jumps where SL = 0. Returns (SL, S*, SR, FL, FR*)."""
    g = Q(5, 3)
    WL, WR = (Q(1), Q(1), Q(0), Q(3, 5)), (Q(1), Q(1), Q(0), Q(48, 5))
    SL, SR = WL[1] - T.sound(WL, g), WR[1] + T.sound(WR, g)
    return (SL, T.sstar(WL, WR, SL, SR), SR,
            T.path("L", WL, WR, SL, SR, g), T.path("R*", WL, WR, SL, SR, g))


def example_shock_outside():
    """A left shock at speed -2 into WL, then a contact: the common SL is -11/8. Returns (jump residuals, S, SL)."""
    g, S = Q(5, 3), Q(-2)
    WL, WM, WR = (Q(5, 3), Q(0), Q(0), Q(1)), (Q(80, 21), Q(-9, 8), Q(0), Q(19, 4)), (Q(380, 3), Q(-9, 8), Q(0), Q(19, 4))
    res = [f2 - f1 - S * (u2 - u1) for u1, u2, f1, f2 in
           zip(T.cons(WL, g), T.cons(WM, g), T.flux(WL, g), T.flux(WM, g))]
    return res, S, T.speeds(WL, WR, g)[0]


def float_probe(k, real=np.float64, g=Q(7, 5)):
    """The common speeds and the textbook flux at a/|u| = 10^-k on the left, in `real` numbers and exactly.

    WL = (1, -1, 0, 10^-2k / g), WR = (1, 1, 0, 1/g), so aL = 10^-k and aR = 1.
    Returns ((mL, flux) in numpy, (mL, flux) as fractions). Python only: no C code is run here.
    """
    WL, WR = (Q(1), Q(-1), Q(0), Q(1, 100**k) / g), (Q(1), Q(1), Q(0), 1 / g)
    SL, SR = T.speeds(WL, WR, g)
    exact = WL[0] * (SL - WL[1]), T.F(WL, WR, SL, SR, g)
    g, WL, WR = real(g.numerator) / g.denominator, *(tuple(real(float(x)) for x in W) for W in (WL, WR))
    aL, aR = (np.sqrt(g * W[3] / W[0]) for W in (WL, WR))
    SL, SR = min(WL[1] - aL, WR[1] - aR), max(WL[1] + aL, WR[1] + aR)
    with np.errstate(all="ignore"):
        return (WL[0] * (SL - WL[1]), T.F(WL, WR, SL, SR, g)), exact


# ---------------------------------------------------------------- free symbols for the speeds (rule 2 of the dated section)

def free_sstar():
    """What is left of each property when S* is a free symbol s instead of its formula in SL and SR.

    {property: expressions}. A correct solver needs them all to be 0. H12 and H15 stay 0, and H7 if the two free S* are tied.
    """
    s, t, k, d = sp.symbols("s t k d", real=True)
    A, B = T.star(WLs, SL_, s, g_, None), T.star(WRs, SR_, s, g_, None)
    FA, FB = T.star_flux(WLs, SL_, s, g_, None), T.star_flux(WRs, SR_, s, g_, None)
    turned = minus(T.star_flux(mirror(WLs), -SL_, t, g_, None),          # t: the free S* of the mirrored call
                   (-FA[0], FA[1], -FA[2], -FA[3]))
    scaled = T.star_flux((rL, k * uL, k * vL, k * k * pL), k * SL_, k * s, g_, None)
    shifted = T.star_flux((rL, uL, vL + d, pL), SL_, s, g_, None)
    return {
        "H2": minus(FA, T.flux(WLs, g_)),                                # also H6: the path sees only its own side
        "H3": minus(FA, T.path("L*", WLs, WRs, SL_, SR_, g_)),
        "H4": [fb - fa - s * (y - x) for x, y, fa, fb in zip(A, B, FA, FB)],
        "H5": [(y - x).subs(s, 0) for x, y in zip(FA, FB)],
        "H7": turned,
        "H7, second S* set to minus the first": [e.subs(t, -s) for e in turned],
        "H12": minus(scaled, [k**i * f for i, f in zip((1, 2, 2, 3), FA)]),
        "H15": minus(shifted, (FA[0], FA[1], FA[2] + d * FA[0], FA[3] + d * FA[2] + d * d * FA[0] / 2)),
    }


def small_wave_error(path, W, g, dL, dR, e, speeds):
    """|flux(UL,UR) - F(U) - A_L hL - A_R hR| / e^2 (largest row) for hL = e^2 dL, hR = e^2 dR, exact.

    A_L and A_R are taken with the speeds fixed at speeds(0). The flux uses speeds(e). So a speed that moves by e moves
    like the square root of the size of the wave: continuous, but with no Lipschitz bound.
    """
    U0, lo, hi = T.cons(W, g), *speeds(0)
    h = [[e * e * x for x in d] for d in (dL, dR)]
    WL, WR = (from_cons([a + b for a, b in zip(U0, x)], g) for x in h)
    AL = jacobian(lambda V: T.path(path, V, W, lo, hi, g), W, g)
    AR = jacobian(lambda V: T.path(path, W, V, lo, hi, g), W, g)
    line = AL * sp.Matrix(h[0]) + AR * sp.Matrix(h[1])
    F = T.path(path, WL, WR, *speeds(e), g)
    return max(abs(f - f0 - Q(int(x.p), int(x.q))) for f, f0, x in zip(F, T.flux(W, g), line)) / (e * e)


def prove_h10_ties():
    """Where SL = 0 (SR = 0) at equal states, the star path has the derivatives of the outer path."""
    u, A, AL, AR = d_matrix("L*")
    w, A2, BL, BR = d_matrix("R*")
    return ([x.subs(u, b_) for M in (AL - A, AR) for x in M] + [x.subs(w, -c_) for M in (BR - A2, BL) for x in M])


PROOFS["H10 (SL = 0, SR = 0)"] = prove_h10_ties


# ---------------------------------------------------------------- vacuum: exact solution (derivation in PROPERTIES.md)

EMPTY = (Q(0), Q(0), Q(0), Q(0))          # a side with rho = 0. Its velocities have no meaning; its flux is 0.


def power(x, e):
    """x^e: exact for a whole exponent, otherwise only for floats and symbols (never rounded silently)."""
    if isinstance(e, (int, Q)) and Q(e).denominator == 1:
        return x ** int(e)
    if isinstance(x, (int, Q)):
        raise Irrational(x, e)
    return x**e


class Vacuum:
    """Euler Riemann problem with vacuum, at x/t = xi. The sound speeds are given, so g = 5/3 is exact.

    Left and right are written out separately, so that the mirror test compares two formulas.
    """

    name = "vacuum"

    def forms(self, WL, WR, g, aL, aR):
        """Vacuum forms between two gases."""
        return WR[1] - WL[1] >= 2 * (aL + aR) / (g - 1)

    def edge_left(self, W, a, g):
        return W[1] + 2 * a / (g - 1)

    def edge_right(self, W, a, g):
        return W[1] - 2 * a / (g - 1)

    def thin(self, W, q, u, v, g):
        """The gas W after its sound speed has dropped by the factor q at constant entropy."""
        return (W[0] * power(q, 2 / (g - 1)), u, v, W[3] * power(q, 2 * g / (g - 1)))

    def fan_left(self, W, a, g, xi, other):
        c = (2 * a + (g - 1) * (W[1] - xi)) / (g + 1)
        return self.thin(W, c / a, xi + c, W[2], g)

    def fan_right(self, W, a, g, xi, other):
        c = (2 * a - (g - 1) * (W[1] - xi)) / (g + 1)
        return self.thin(W, c / a, xi - c, W[2], g)

    def left(self, W, a, g, xi, other):
        """Gas on the left, vacuum on its right. `other` is the far state (unused; mistakes use it)."""
        if xi <= W[1] - a:
            return W
        return self.fan_left(W, a, g, xi, other) if xi < self.edge_left(W, a, g) else EMPTY

    def right(self, W, a, g, xi, other):
        if xi >= W[1] + a:
            return W
        return self.fan_right(W, a, g, xi, other) if xi > self.edge_right(W, a, g) else EMPTY

    def state(self, WL, WR, g, aL, aR, xi=Q(0)):
        """Only for rho = 0 on a side, or two gases that form vacuum."""
        if WL[0] == 0:
            return EMPTY if WR[0] == 0 else self.right(WR, aR, g, xi, WL)
        if WR[0] == 0 or xi <= self.edge_left(WL, aL, g):
            return self.left(WL, aL, g, xi, WR)
        return self.right(WR, aR, g, xi, WL)

    def F(self, WL, WR, g, aL, aR):
        """Flux at x/t = 0. Without vacuum: the textbook HLLC flux, as a code with a vacuum test would do."""
        if WL[0] == 0 or WR[0] == 0 or self.forms(WL, WR, g, aL, aR):
            return T.flux(self.state(WL, WR, g, aL, aR), g)
        return T.F(WL, WR, *T.speeds(WL, WR, g), g)


V = Vacuum()


def prove_vacuum():
    """Inside each fan, for every g: F(U)' = xi U' (each row over rho). Exponents: n = 2/(g-1), so g = 1 + 2/n.

    Before that, rho = rho0 (c/a)^n and p = rho c^2/g are checked on the output, with c = |u - xi|.
    """
    n, a = sp.symbols("n a", positive=True)
    xi = sp.Symbol("xi", real=True)
    g, out = 1 + 2 / n, []
    W0 = (rL, uL, vL, rL * a**2 / g)
    for fan, s in ((V.fan_left, 1), (V.fan_right, -1)):
        W = fan(W0, a, g, xi, None)
        c = sp.Symbol("c", positive=True)                  # at xi(c), so that c is a plain positive symbol
        at = {xi: uL + s * (n * a - (n + 1) * c)}
        r, u, v, p = (sp.powsimp(sp.expand_power_base(sp.simplify(x.subs(at)), force=True)) for x in W)
        rho = rL * (c / a) ** n
        out += [sp.simplify(r / rho) - 1, sp.simplify(p / (rho * c**2)) - 1 / g, u - at[xi] - s * c, v - vL,
                u + s * n * c - (uL + s * n * a)]
        w = (rho, u, v, rho * c**2 / g)                    # d/dxi = (d/dc) / (dxi/dc); the factor drops out
        out += [sp.simplify((sp.diff(f, c) - at[xi] * sp.diff(q, c)) / rho)
                for f, q in zip(T.flux(w, g), T.cons(w, g))]
    return out


PROOFS["vacuum fans, every g"] = prove_vacuum

GASES = ("forms", "border")               # both admissible, vacuum between them; at the border it is one point
EMPTIES = ("right empty", "left empty")


def vacuum_states(n, seed, kinds=(*GASES, "apart", *EMPTIES)):
    """(kind, WL, WR, g, aL, aR). `apart`: two gases, uR - uL just too small for vacuum."""
    rnd = random.Random(seed)
    for _ in range(n):
        g, kind = rnd.choice(GAMMAS[:2]), rnd.choice(kinds)
        (rl, al), (rr, ar) = ((Q(rnd.randint(1, 12), 4), Q(rnd.randint(1, 12), 4)) for _ in "LR")
        ul, vl = Q(rnd.randint(-60, 16), 4), Q(rnd.randint(-8, 8), 4)
        gap = {"border": 0, "apart": -Q(rnd.randint(1, 8), 8)}.get(kind, Q(rnd.randint(1, 40), 4))
        ur = -ul if kind == "left empty" else ul + 2 * (al + ar) / (g - 1) + gap
        WL, WR = (rl, ul, vl, rl * al * al / g), (rr, ur, vl + rnd.randint(1, 3), rr * ar * ar / g)
        yield (kind, EMPTY if kind == "left empty" else WL, EMPTY if kind == "right empty" else WR, g, al, ar)


VACUUM_CHECKS = {}


def vacuum_check(name, kinds, n=150):
    def deco(f):
        VACUUM_CHECKS[name] = (f, kinds, n)
        return f
    return deco


def run_vacuum(name, c, stop=False):
    """As run(): (checked, failed, first failing state)."""
    f, kinds, n = VACUUM_CHECKS[name]
    done, bad, first = 0, 0, None
    for case in vacuum_states(n, 20, kinds):
        try:
            ok = f(c, *case)
        except ZeroDivisionError:
            ok = False
        done += 1
        if not ok:
            bad, first = bad + 1, first or case
            if stop:
                break
    return done, bad, first


@vacuum_check("V1", GASES)
def v1(c, kind, WL, WR, g, aL, aR):
    return c.F(WL, WR, g, aL, aR) == V.F(WL, WR, g, aL, aR)


@vacuum_check("V1 at rho = 0", EMPTIES)
def v1_empty(c, *case):
    return v1(c, *case)


@vacuum_check("V2", GASES)
def v2(c, kind, WL, WR, g, aL, aR):
    F, M = c.F(WL, WR, g, aL, aR), c.F(mirror(WR), mirror(WL), g, aR, aL)
    return M == (-F[0], F[1], -F[2], -F[3])


@vacuum_check("V3", GASES)
def v3(c, kind, WL, WR, g, aL, aR):
    c.F(WL, WR, g, aL, aR)                # run_vacuum counts a division by zero. Samples only: TESTED, not VERIFIED.
    return True


@vacuum_check("V5", (*GASES, "apart"))
def v5(c, kind, WL, WR, g, aL, aR):
    return c.forms(WL, WR, g, aL, aR) == (kind != "apart")


# The next checks know the equations, not the solution: they would find a mistake in Vacuum itself.

def gases(WL, WR, aL, aR):
    """(gas, its sound speed, +1 left or -1 right, the other side)"""
    return [x for x in ((WL, aL, 1, WR), (WR, aR, -1, WL)) if x[0][0] != 0]


def fan_points(W, a, s, g):
    """Three places inside the fan, from the speed of its head to the speed of the vacuum edge."""
    return [W[1] + s * (-a + t * (a + 2 * a / (g - 1))) for t in (Q(1, 5), Q(1, 2), Q(6, 7))]


@vacuum_check("equations", ("forms", *EMPTIES), 60)
def fan_equations(c, kind, WL, WR, g, aL, aR):
    """F(U)' = xi U' inside each fan, with exact derivatives of the output. The output must not be constant."""
    for W, a, s, other in gases(WL, WR, aL, aR):
        for x in fan_points(W, a, s, g):
            w = c.state(WL, WR, g, aL, aR, x)
            if w == W or w == EMPTY:
                return False
            w = (c.fan_left if s == 1 else c.fan_right)(W, a, g, Dual(x, [Q(1)]), other)
            slope = [[getattr(y, "d", [0])[0] for y in f(w, g)] for f in (T.flux, T.cons)]
            if any(f != x * q for f, q in zip(*slope)):
                return False
    return True


@vacuum_check("invariants", ("forms", *EMPTIES), 60)
def fan_invariants(c, kind, WL, WR, g, aL, aR):
    """Entropy, Riemann invariant and v of the output. The sound speed comes from its p and rho."""
    num, den = g.numerator, g.denominator
    for W, a, s, _ in gases(WL, WR, aL, aR):
        for x in fan_points(W, a, s, g):
            r, u, v, p = c.state(WL, WR, g, aL, aR, x)
            b = s * (W[1] - u) * (g - 1) / 2 + a                         # the sound speed the invariant asks for
            if not (r > 0 and b > 0 and b * b == g * p / r and v == W[2]
                    and p**den * W[0]**num == W[3]**den * r**num):
                return False
    return True


@vacuum_check("continuity", ("forms", *EMPTIES), 60)
def fan_ends(c, kind, WL, WR, g, aL, aR):
    """The gas up to the head, a small change across it; rho and p tiny inside the vacuum edge, 0 outside."""
    e = Q(1, 10**6)
    for W, a, s, _ in gases(WL, WR, aL, aR):
        head, edge = W[1] - s * a, W[1] + s * 2 * a / (g - 1)
        out, inn, thin, none = (c.state(WL, WR, g, aL, aR, x)
                                for x in (head - s * e, head + s * e, edge - s * e, edge + s * e / 2))
        if out != W or none[0] or none[3] or max(abs(x - y) for x, y in zip(inn, W)) > 10**3 * e:
            return False
        if not 0 < thin[0] < W[0] * e or not 0 < thin[3] < W[3] * e:
            return False
    return True


def integral(f, x, y):
    """Exact for polynomials of degree <= 7: seven-point Newton-Cotes rule."""
    rows = zip(*(f(x + (y - x) * Q(i, 6)) for i in range(7)))
    return [(y - x) * sum(k * r for k, r in zip((41, 216, 27, 272, 27, 216, 41), row)) / 840 for row in rows]


@vacuum_check("box", ("forms", *EMPTIES), 60)
def conservation(c, kind, WL, WR, g, aL, aR):
    """Contents of [-X, 0] and [0, X] at t = 1 against what flowed in. This tests the flux at x/t = 0 itself.

    For g = 5/3 and 7/5, U is a polynomial in xi of degree <= 7 on each piece, so the integral is exact.
    """
    cuts = {Q(0)}
    for W, a, s, _ in gases(WL, WR, aL, aR):
        cuts |= {W[1] - s * a, W[1] + s * 2 * a / (g - 1)}
    X = max(map(abs, cuts)) + 1
    cuts = sorted(cuts | {-X, X})
    left, right = [Q(0)] * 4, [Q(0)] * 4
    for x, y in zip(cuts, cuts[1:]):
        for i, q in enumerate(integral(lambda z: T.cons(c.state(WL, WR, g, aL, aR, z), g), x, y)):
            (left if y <= 0 else right)[i] += q
    F0 = c.F(WL, WR, g, aL, aR)
    return (left == [X * q + f - f0 for q, f, f0 in zip(T.cons(WL, g), T.flux(WL, g), F0)]
            and right == [X * q + f0 - f for q, f, f0 in zip(T.cons(WR, g), T.flux(WR, g), F0)])


def vacuum_mistake(name, **methods):
    return type("VacuumMistake", (Vacuum,), {"name": name, **methods})()


def _fans(c=lambda a, u, g: (2 * a + (g - 1) * u) / (g + 1), velocity=lambda xi, s, b: xi + s * b,
          v=lambda W, other: W[2]):
    """Both fans from one formula: s = +1 left, -1 right. c(a, s (u - xi), g) is the sound speed in the fan."""
    def side(s):
        def fan(self, W, a, g, xi, other):
            b = c(a, s * (W[1] - xi), g)
            return self.thin(W, b / a, velocity(xi, s, b), v(W, other), g)
        return fan
    return {"fan_left": side(1), "fan_right": side(-1)}


def _until_edge(inside):
    """No test for the head: inside(solver, W, a, g, xi, other, side) up to the vacuum edge."""
    return {
        "left": lambda self, W, a, g, xi, o: inside(self, W, a, g, xi, o, "left")
        if xi < self.edge_left(W, a, g) else EMPTY,
        "right": lambda self, W, a, g, xi, o: inside(self, W, a, g, xi, o, "right")
        if xi > self.edge_right(W, a, g) else EMPTY}


def _forms(test):
    return lambda self, WL, WR, g, aL, aR: test(WR[1] - WL[1], (aL + aR) / (g - 1))


_BACK = _fans(velocity=lambda xi, s, b: xi - s * b)

VACUUM_MISTAKES = [
    vacuum_mistake("fan: formula of the other side", fan_left=Vacuum.fan_right, fan_right=Vacuum.fan_left),
    vacuum_mistake("fan: wrong sign of a in the sound speed", **_fans(c=lambda a, u, g: (-2 * a + (g - 1) * u) / (g + 1))),
    vacuum_mistake("fan: wrong sign of a in the velocity", **_BACK),
    vacuum_mistake("fan: wrong sign of a in the velocity, right side only", fan_right=_BACK["fan_right"]),
    vacuum_mistake("fan: g-1 for g+1", **_fans(c=lambda a, u, g: (2 * a + (g - 1) * u) / (g - 1))),
    vacuum_mistake("fan: transverse velocity of the other side", **_fans(v=lambda W, other: other[2])),
    vacuum_mistake("fan: exponent of rho used for p", thin=lambda self, W, q, u, v, g: (
        W[0] * power(q, 2 / (g - 1)), u, v, W[3] * power(q, 2 / (g - 1)))),
    vacuum_mistake("edge: factor 2 missing", edge_left=lambda self, W, a, g: W[1] + a / (g - 1),
                   edge_right=lambda self, W, a, g: W[1] - a / (g - 1)),
    vacuum_mistake("fan test missing: the gas up to the vacuum edge",
                   **_until_edge(lambda self, W, a, g, xi, o, side: W)),
    vacuum_mistake("head test missing: the fan beyond its head", **_until_edge(
        lambda self, W, a, g, xi, o, side: getattr(self, "fan_" + side)(W, a, g, xi, o))),
    vacuum_mistake("vacuum test: factor 2 missing", forms=_forms(lambda du, q: du >= q)),
    vacuum_mistake("vacuum test: > for >=", forms=_forms(lambda du, q: du > 2 * q)),
]


def vacuum_mutation_table():
    """[(name, V properties that fail, independent checks that fail)]"""
    out = []
    for c in VACUUM_MISTAKES:
        hit = [k for k in VACUUM_CHECKS if run_vacuum(k, c, stop=True)[1]]
        out.append((c.name, [k for k in hit if k[0] == "V"], [k for k in hit if k[0] != "V"]))
    return out


def example_vacuum_border():
    """V4: vacuum just forms at x/t = 0, where the exact flux is 0. Returns (exact flux, HLLC flux, common speeds)."""
    g = Q(5, 3)
    WL, WR = (Q(1), Q(-3), Q(0), Q(3, 5)), (Q(1), Q(3), Q(0), Q(3, 5))
    return V.F(WL, WR, g, Q(1), Q(1)), T.F(WL, WR, *T.speeds(WL, WR, g), g)


# ---------------------------------------------------------------- the estimator: accepted speeds, planted swaps
# Rule 2 of PROPERTIES.md ("Joining"). An estimate returns its three outputs in the order SL, S*, SR.

TOL = Q(1, 10**40)                        # two speeds nearer than this count as equal; roots carry 60 digits


def iroot(n, k):
    """Whole part of the k-th root of a whole number n >= 0."""
    if n < 2 or k == 1:
        return n
    if n.bit_length() <= k:     # n < 2^k. With g = 1.6666666666666667 k is 33333333333333334: no power may be computed
        return 1
    x = 1 << -(-n.bit_length() // k)
    while (y := ((k - 1) * x + n // x ** (k - 1)) // k) < x:
        x = y
    return x


@lru_cache(None)
def root(x, m=1, k=2):
    """x^(m/k) for x >= 0: exact if it is rational and x is short, else to about 60 digits."""
    x = Q(x)
    if max(x.numerator, x.denominator) < 10**40:
        n, d = iroot(x.numerator, k), iroot(x.denominator, k)
        if n**k == x.numerator and d**k == x.denominator:
            return Q(n, d) ** m
    with localcontext() as c:
        c.prec = 70
        y = (Decimal(x.numerator) / Decimal(x.denominator)) ** (Decimal(m) / k)
        c.prec = 60
        return Q(+y)


clock.DROP.append(root.cache_clear)


def near(A, B):
    return all(abs(a - b) <= TOL for a, b in zip(A, B))


class Estimate:
    """Pressure-based speeds, one method per formula. A side is K = (rho, u, p, a).

    PROPERTIES.md, "Accepted speeds", gives the source of each formula and says which were read.
    """

    name = "pressure, linearised"
    root = staticmethod(root)

    def linear(self, L, R):
        """Pressure between the waves of the linearised problem, with arithmetic means of rho and a."""
        return (L[2] + R[2]) / 2 - (R[1] - L[1]) / 2 * (L[0] + R[0]) / 2 * (L[3] + R[3]) / 2

    def pressure(self, L, R, g):
        return max(self.linear(L, R), Q(0))

    def q(self, K, p, g):
        return Q(1) if p <= K[2] else self.root(1 + (g + 1) / (2 * g) * (p / K[2] - 1))

    def factors(self, L, R, g):
        p = self.pressure(L, R, g)
        return self.q(L, p, g), self.q(R, p, g)

    def outer(self, L, R, g):
        qL, qR = self.factors(L, R, g)
        return L[1] - L[3] * qL, R[1] + R[3] * qR

    def sides(self, WL, WR, g):
        return tuple((W[0], W[1], W[3], T.sound(W, g)) for W in (WL, WR))

    def __call__(self, WL, WR, g):
        SL, SR = self.outer(*self.sides(WL, WR, g), g)
        return SL, T.sstar(WL, WR, SL, SR), SR


class Rarefactions(Estimate):
    name = "pressure, two rarefactions"

    def pressure(self, L, R, g):
        z = (g - 1) / (2 * g)
        m, k = z.numerator, z.denominator
        top = L[3] + R[3] - (g - 1) / 2 * (R[1] - L[1])
        return root(top / (L[3] / root(L[2], m, k) + R[3] / root(R[2], m, k)), k, m) if top > 0 else Q(0)


class Shocks(Estimate):
    name = "pressure, two shocks"
    floor = Q(0)                                  # of the pressure p0 in the weights

    def weight(self, K, p, g):
        return self.root(2 / ((g + 1) * K[0]) / (p + (g - 1) / (g + 1) * K[2]))

    def pressure(self, L, R, g):
        p = max(self.linear(L, R), self.floor)
        a, b = self.weight(L, p, g), self.weight(R, p, g)
        return max((a * L[2] + b * R[2] - (R[1] - L[1])) / (a + b), Q(0))


class Adaptive(Estimate):
    name = "pressure, adaptive"
    parts = Rarefactions(), Shocks()              # below both pressures, above both or far apart

    def branch(self, L, R):
        p, lo, hi = self.linear(L, R), min(L[2], R[2]), max(L[2], R[2])
        return "linearised" if hi <= 2 * lo and lo <= p <= hi else "rarefactions" if p < lo else "shocks"

    def pressure(self, L, R, g):
        b = self.branch(L, R)
        return self.linear(L, R) if b == "linearised" else self.parts[b == "shocks"].pressure(L, R, g)


def estimate(name, base=Estimate, **methods):
    return type("Estimate", (base,), {"name": name, **methods})()


def _outer(f):
    """Speeds written directly in rL, uL, pL, aL, rR, uR, pR, aR, g."""
    return lambda self, L, R, g: f(*L, *R, g)


def _roe(rL, uL, pL, aL, rR, uR, pR, aR, g):
    """Roe average (u, a). The transverse velocities are taken equal, so they drop out of a."""
    x = root(rL / rR)
    wL, wR = x / (1 + x), 1 / (1 + x)
    u = wL * uL + wR * uR
    H = sum(w * (a * a / (g - 1) + v * v / 2) for w, a, v in ((wL, aL, uL), (wR, aR, uR)))
    return u, root((g - 1) * (H - u * u / 2))


def _roe_speeds(*x):
    u, a = _roe(*x)
    return u - a, u + a


def _einfeldt(rL, uL, pL, aL, rR, uR, pR, aR, g):
    x = root(rL / rR)
    d = root((x * aL**2 + aR**2) / (1 + x) + x / (2 * (1 + x) ** 2) * (uR - uL) ** 2)
    u = (x * uL + uR) / (1 + x)
    return u - d, u + d


def _batten(*x):
    u, a = _roe(*x)
    return min(x[1] - x[3], u - a), max(x[5] + x[7], u + a)


def _one_wave(rL, uL, pL, aL, rR, uR, pR, aR, g):
    S = max(abs(uL) + aL, abs(uR) + aR)           # also the largest of |uK - aK|, |uK + aK|: the same number
    return -S, S


def _impedance_mean(self, L, R):
    return (L[2] + R[2]) / 2 - (R[1] - L[1]) / 2 * (L[0] * L[3] + R[0] * R[3]) / 2


def _characteristic(self, L, R):
    CL, CR = L[0] * L[3], R[0] * R[3]
    return (CR * L[2] + CL * R[2] + CL * CR * (L[1] - R[1])) / (CL + CR)


ACCEPTED = [
    Estimate(), Rarefactions(), Shocks(), Adaptive(),
    estimate("one-sided", outer=_outer(lambda rL, uL, pL, aL, rR, uR, pR, aR, g: (uL - aL, uR + aR))),
    estimate("min/max", outer=_outer(
        lambda rL, uL, pL, aL, rR, uR, pR, aR, g: (min(uL - aL, uR - aR), max(uL + aL, uR + aR)))),
    estimate("Roe average", outer=_outer(_roe_speeds)),
    estimate("Einfeldt", outer=_outer(_einfeldt)),
    estimate("one-sided and Roe", outer=_outer(_batten)),
    estimate("one wave", outer=_outer(_one_wave)),
]
VARIANTS = [estimate("pressure, linearised, mean of rho a", linear=_impedance_mean),
            estimate("pressure, linearised, characteristic form", linear=_characteristic)]
BASE = ACCEPTED[0]


class Clipped(Estimate):
    """SL = min(SL, 0), SR = max(SR, 0) on top of the estimate `inner`. S* comes from the speeds before or after this."""

    def __init__(self, inner, after, lo=min, hi=max, name=None):
        self.inner, self.after, self.lo, self.hi = inner, after, lo, hi
        self.name = name or f"{inner.name}, clipped at zero, S* {'after' if after else 'before'}"

    def __call__(self, WL, WR, g):
        SL, Ss, SR = self.inner(WL, WR, g)
        a, b = self.lo(SL, Q(0)), self.hi(SR, Q(0))
        return a, T.sstar(WL, WR, a, b) if self.after else Ss, b


CLIPS = [Clipped(e, after) for e in ACCEPTED + VARIANTS for after in (False, True)]
CLIP_SWAPS = [Clipped(BASE, False, max, min, "clip: bounds exchanged, S* before the clip"),
              Clipped(BASE, True, max, min, "clip: bounds exchanged, S* after the clip")]

# The samplers a clip is used with. The textbook tests the outer speeds first.
ORDERS = {
    "outer speeds first": T.region,
    "sign of S* first": lambda SL, Ss, SR: ("L" if SL >= 0 else "L*") if Ss >= 0 else ("R" if SR <= 0 else "R*"),
    "no test of the outer speeds": lambda SL, Ss, SR: "L*" if Ss >= 0 else "R*",      # only for clipped speeds
}


def ordered_flux(speeds, order, WL, WR, g):
    """The flux of the sampler with this order of tests, from the three outputs (SL, S*, SR) as they are."""
    SL, Ss, SR = speeds
    n = ORDERS[order](SL, Ss, SR)
    if n in ("L", "R"):
        return T.flux(WL if n == "L" else WR, g)
    return T.star_flux(WL, SL, Ss, g, WR) if n == "L*" else T.star_flux(WR, SR, Ss, g, WL)


def prove_clip():
    """The clip at zero, and the sign of S*.

    (a) SK = 0 gives F*K = FK for any contact speed.
    (b) W (S* - SL) = phi and W (S* - SR) = psi, with W = rhoL (uL-SL) + rhoR (SR-uR), positive under (2) of (ii-c).
    (c) phi at SL = 0 minus phi at SL = h is h [rhoL uL + rhoL (uL-h) + rhoR (SR-uR)], positive if 0 < h < uL.
        psi at SR = 0 minus psi at SR = -h is -h [rhoL (uL-SL) - rhoR (uR+h) - rhoR uR], negative if uR < -h < 0.
    So under condition G the clip of SL > 0 leaves S* > 0 (phi grows), and the clip of SR < 0 leaves S* < 0."""
    s, h = sp.symbols("s h", real=True)
    out = [x.subs(S, 0) - f for W, S in ((WLs, SL_), (WRs, SR_))
           for x, f in zip(T.star_flux(W, S, s, g_, None), T.flux(W, g_))]
    W = rL * (uL - SL_) + rR * (SR_ - uR)
    phi = pL - pR + rL * (SL_ - uL) ** 2 - rR * (SR_ - uR) * (SL_ - uR)
    psi = pL - pR + rL * (uL - SL_) * (uL - SR_) - rR * (SR_ - uR) ** 2
    return out + [
        W * (STAR - SL_) - phi, W * (STAR - SR_) - psi,
        phi.subs(SL_, 0) - phi.subs(SL_, h) - h * (rL * uL + rL * (uL - h) + rR * (SR_ - uR)),
        psi.subs(SR_, 0) - psi.subs(SR_, -h) + h * (rL * (uL - SL_) - rR * (uR + h) - rR * uR)]


def in_G(WL, WR, SL, Ss, SR):
    return SL < WL[1] and SR > WR[1] and SL < Ss < SR


def clip_changes(inner, after, cases):
    """What the clip does to one estimate. Counts of states: "acts", "acts in G"; "G lost", "G gained"; and for each
    order of tests (order, G holds before the clip): the flux at 0 differs from the one without the clip. For the
    sampler without outer tests, which needs clipped speeds, that is the textbook flux of the speeds before the clip."""
    n, clip = Counter(), Clipped(inner, after)
    for WL, WR, g in cases:
        plain, cut = inner(WL, WR, g), clip(WL, WR, g)
        g0, g1 = in_G(WL, WR, *plain), in_G(WL, WR, *cut)
        acts = plain[0] > 0 or plain[2] < 0
        n["acts"] += acts
        n["acts in G"] += acts and g0
        n["G lost"] += g0 and not g1
        n["G gained"] += g1 and not g0
        for order in ORDERS:
            want = ordered_flux(plain, order if "sign" in order else "outer speeds first", WL, WR, g)
            try:
                n[order, g0] += not near(ordered_flux(cut, order, WL, WR, g), want)
            except ZeroDivisionError:
                n[order, g0] += 1
    return n


def example_clip_leaves_G():
    """One-sided speeds, S* after the clip: G holds before the clip and not after it. (WL, WR, g)"""
    return (Q(1), Q(4), Q(0), Q(27, 5)), (Q(2), Q(0), Q(0), Q(24, 5)), Q(5, 3)


def example_clip_zero_over_zero():
    """One-sided speeds, outside G: SL = S* = 0 after the clip, so a star flux taken without testing SL is 0/0."""
    W = Q(1), Q(3, 2), Q(0), Q(3, 5)
    return W, mirror(W), Q(5, 3)


def prove_sources():
    """Three formulas of "Accepted speeds" that follow from others: AK and BK, P with CK, two rarefactions through u*."""
    p, u, zl, zr, y = sp.symbols("p u z_L z_R y", positive=True)
    out = []
    for r, pk in ((rL, pL), (rR, pR)):                            # (p+BK)/AK = (rhoK aK qK)^2
        A, B = 2 / ((g_ + 1) * r), (g_ - 1) / (g_ + 1) * pk
        out.append((p + B) / A - r * g_ * pk * (1 + (g_ + 1) / (2 * g_) * (p / pk - 1)))
    aL, aR = sp.symbols("a_L a_R", positive=True)
    sol = sp.solve([p - pL + rL * aL * (u - uL), p - pR - rR * aR * (u - uR)], [p, u], dict=True)[0]
    out.append(sol[p] - _characteristic(None, (rL, uL, pL, aL), (rR, uR, pR, aR)))
    # two rarefactions: y = p*^z, zK = pK^z. u* from "both one-sided forms are equal"; each is then y/zK
    left, right = 1 + (g_ - 1) / 2 * (uL - y) / aL, 1 + (g_ - 1) / 2 * (y - uR) / aR
    us = sp.solve(zl * left - zr * right, y)[0]
    closed = (aL + aR - (g_ - 1) / 2 * (uR - uL)) / (aL / zl + aR / zr)
    return out + [zl * left.subs(y, us) - closed, zr * right.subs(y, us) - closed]


PROOFS |= {"clip at zero": prove_clip, "accepted speeds: derived formulas": prove_sources}


# Swaps of the outputs. S* stays a formula of the speeds it was given.

def _outputs(f):
    def call(self, WL, WR, g):
        SL, Ss, SR = BASE(WL, WR, g)
        return f(WL, WR, SL, Ss, SR)
    return call


OUTPUT_SWAPS = [
    estimate("outputs: SL and SR, after S* is computed", __call__=_outputs(lambda WL, WR, SL, Ss, SR: (SR, Ss, SL))),
    estimate("outputs: SL and SR, before S* is computed",
             __call__=_outputs(lambda WL, WR, SL, Ss, SR: (SR, T.sstar(WL, WR, SR, SL), SL))),
    estimate("outputs: S* and SR", __call__=_outputs(lambda WL, WR, SL, Ss, SR: (SL, SR, Ss))),
    estimate("outputs: S* and SL", __call__=_outputs(lambda WL, WR, SL, Ss, SR: (Ss, SL, SR))),
    estimate("outputs: SL and SR, before S*, only on paths with a shock", outer=lambda self, L, R, g: (
        Estimate.outer(self, L, R, g)[::-1 if max(self.factors(L, R, g)) > 1 else 1])),
    estimate("inputs: left and right state", __call__=lambda self, WL, WR, g: BASE(WR, WL, g)),
]


# Swaps inside the estimate that reach the speeds only: S* is then computed correctly from the wrong speeds.

def crossed(L, R, i):
    """The two sides with entry i exchanged."""
    return (*L[:i], R[i], *L[i + 1:]), (*R[:i], L[i], *R[i + 1:])


def in_pressure(i, base=Estimate):
    return lambda self, L, R, g: base.pressure(self, *crossed(L, R, i), g)


def in_speeds(i):
    def outer(self, L, R, g):
        qL, qR = self.factors(L, R, g)
        L, R = crossed(L, R, i)
        return L[1] - L[3] * qL, R[1] + R[3] * qR
    return outer


def _states_in_speeds(self, L, R, g):
    qL, qR = self.factors(L, R, g)
    return R[1] - R[3] * qR, L[1] + L[3] * qL


def _q_test(self, L, R, g):
    p = self.pressure(L, R, g)
    return tuple(Q(1) if p <= other else self.root(1 + (g + 1) / (2 * g) * (p / own - 1))
                 for own, other in ((L[2], R[2]), (R[2], L[2])))


def _shocks(i):
    """Two-shock pressure with entry i exchanged in the two weights only."""
    def weights(self, L, R, g):
        p = max(self.linear(L, R), Q(0))
        a, b = (self.weight(K, p, g) for K in crossed(L, R, i))
        return max((a * L[2] + b * R[2] - (R[1] - L[1])) / (a + b), Q(0))
    return weights


SPEED_SWAPS = [
    estimate("speeds: qL and qR", factors=lambda self, L, R, g: Estimate.factors(self, L, R, g)[::-1]),
    estimate("speeds: uL and uR in the pressure", pressure=in_pressure(1)),
    estimate("speeds: aL and aR in SL, SR", outer=in_speeds(3)),
    estimate("speeds: left and right state in SL, SR", outer=_states_in_speeds),
    estimate("speeds: uL and uR in SL, SR", outer=in_speeds(1)),
    estimate("speeds: pL and pR in the test of q only", factors=_q_test),
    estimate("two rarefactions: uL and uR in the pressure", Rarefactions, pressure=in_pressure(1, Rarefactions)),
    estimate("two rarefactions: pL and pR in the pressure", Rarefactions, pressure=in_pressure(2, Rarefactions)),
    estimate("two shocks: rhoL and rhoR in the weights", Shocks, pressure=_shocks(0)),
    estimate("two shocks: pL and pR in the weights", Shocks, pressure=_shocks(2)),
    estimate("adaptive: rarefaction and shock branch", Adaptive, parts=Adaptive.parts[::-1]),
]
HARMLESS = [                                      # (swap, accepted estimate it equals): both formulas are symmetric
    (estimate("linearised pressure: aL and aR", pressure=in_pressure(3)), BASE),
    (estimate("linearised pressure: rhoL and rhoR", pressure=in_pressure(0)), BASE),
    (estimate("linearised pressure: pL and pR", pressure=in_pressure(2)), BASE),
    *((estimate(f"{e.name}: left and right state", outer=lambda self, L, R, g, e=e: e.outer(R, L, g)), e)
      for e in ACCEPTED if e.name in ("min/max", "Roe average", "Einfeldt", "one wave")),
]


class Joined(Textbook):
    """The textbook sampler fed by an estimate. The estimate's S* is used as it is, wherever its speeds are used."""

    def __init__(self, est):
        self.est, self.name, self.known = est, est.name, {}

    def speeds(self, WL, WR, g):
        SL, Ss, SR = self.est(WL, WR, g)
        self.known[WL, WR, SL, SR] = Ss
        return SL, SR

    def sstar(self, WL, WR, SL, SR):
        try:
            return self.known[WL, WR, SL, SR]
        except (KeyError, TypeError):             # speeds chosen by a check, or states that carry derivatives
            return T.sstar(WL, WR, SL, SR)


def joined_flux(est, WL, WR, g):
    c = Joined(est)
    return c.F(WL, WR, *c.speeds(WL, WR, g), g)


def no_vacuum(n, seed):
    for WL, WR, g in states(n, seed):
        if WR[1] - WL[1] < 2 / (g - 1) * (T.sound(WL, g) + T.sound(WR, g)):
            yield WL, WR, g


def s_check(est, WL, WR, g, clip_known=True):
    """(1) of (ii-c). With a clip at zero, S* may also be that of the speeds before the clip."""
    SL, Ss, SR = est(WL, WR, g)
    if clip_known and isinstance(est, Clipped):
        lo, _, hi = est.inner(WL, WR, g)
        if Ss == T.sstar(WL, WR, lo, hi):
            return True
    return Ss == T.sstar(WL, WR, SL, SR)


def outside(est, WL, WR, g):
    """(2) of (ii-c)."""
    SL, _, SR = est(WL, WR, g)
    return SL < WL[1] and SR > WR[1]


def h8_unequal(est, WL, WR, g):
    """H8 (i), a FACT."""
    SL, _, SR = est(WL, WR, g)
    return SL <= WL[1] - T.sound(WL, g) and SR >= WR[1] + T.sound(WR, g)


def fails(f, est, cases):
    """At how many cases a check fails. Undefined counts as a failure."""
    n = 0
    for case in cases:
        try:
            n += not f(est, *case)
        except ZeroDivisionError:
            n += 1
    return n


@lru_cache(None)
def accepted_speeds(accepted, case):
    return accepted(*case)[::2]


clock.DROP.append(accepted_speeds.cache_clear)


def differs(est, accepted, cases):
    """(ii-d): at how many cases SL or SR is not that of one accepted estimate, its branch conditions included."""
    return sum(not near(est(*c)[::2], accepted_speeds(accepted, c)) for c in cases)


def flux_changes(est, base, cases):
    return fails(lambda e, *c: near(joined_flux(e, *c), joined_flux(base, *c)), est, cases)


def base_of(est):
    if isinstance(est, Clipped):
        return est.inner
    return next(b for b in ACCEPTED[:4][::-1] if isinstance(est, type(b)))


@lru_cache(None)
def listed(est):
    """The properties H1-H15 that fail with this estimate. H12 fails on roots cut at 60 digits, so see new_failures()."""
    c = Joined(est)
    return [k for k in CHECKS if run(k, c, stop=True)[1]]


clock.DROP.append(listed.cache_clear)


def new_failures(est):
    """The properties that fail with the swap and hold without it."""
    return [k for k in listed(est) if k not in listed(base_of(est))]


SWAP_CASES = list(no_vacuum(150, 21))


def swap_counts(est, cases=SWAP_CASES):
    """At how many states: (1) fails, (2) fails, H8 (i) fails, SL or SR is not that of the nearest accepted estimate
    or variant (for a clip: also not that of one of them clipped correctly), the flux changes."""
    known = ACCEPTED + VARIANTS + (CLIPS if isinstance(est, Clipped) else [])
    return (fails(s_check, est, cases), fails(outside, est, cases), fails(h8_unequal, est, cases),
            min(differs(est, a, cases) for a in known), flux_changes(est, base_of(est), cases))


def floored_shocks(f):
    """The two-shock and the adaptive estimate with p0 = max(f, P) in place of max(0, P)."""
    shocks = estimate(f"two shocks, p0 at least {f}", Shocks, floor=f)
    return shocks, estimate(f"adaptive, p0 at least {f}", Adaptive, parts=(Adaptive.parts[0], shocks))


def example_path_alone(cases=SWAP_CASES):
    """Why one path at a time is not enough. uL and uR swapped in the pressure, on its path without shocks (q = 1, 1):
    (states there, those with the one-sided speeds, those with the speeds of the estimate without the swap)."""
    est = next(e for e in SPEED_SWAPS if e.name == "speeds: uL and uR in the pressure")
    plain = next(e for e in ACCEPTED if e.name == "one-sided")
    here = [c for c in cases if est.factors(*est.sides(*c), c[2]) == (1, 1)]
    return len(here), len(here) - differs(est, plain, here), len(here) - differs(est, BASE, here)


def example_speed_swaps():
    """Two colliding gases, g = 5/3, where every root is rational: (WL, WR, g)."""
    def side(p, q, a):
        pK = 4 * p / (5 * q * q - 1)              # makes q the shock factor for the pressure p
        return Q(5, 3) * pK / a**2, pK

    p = Q(19)
    (rL, pL), (rR, pR) = side(p, Q(2), Q(1)), side(p, Q(3, 2), Q(2))
    du = (pL + pR - 2 * p) / ((rL + rR) / 2 * Q(3, 2))
    return (rL, Q(4, 5), Q(0), pL), (rR, Q(4, 5) + du, Q(0), pR), Q(5, 3)


def example_narrow_average():
    """Accepted speeds that break (2): equal gases moving apart, no vacuum. [(name, SL - uL, SR - uR)]"""
    W = Q(1), Q(-11, 4), Q(0), Q(3, 5)
    WR = mirror(W)
    out = []
    for e in ACCEPTED:
        if not outside(e, W, WR, Q(5, 3)):
            SL, _, SR = e(W, WR, Q(5, 3))
            out.append((e.name, SL - W[1], SR - WR[1]))
    return out


# Swaps inside the sampler, for "what is still not covered".

def _path(f):
    """f gives the side whose flux is used on L and R, and the (side, speed) used on L* and R*."""
    def path(self, name, WL, WR, SL, SR, g):
        W, S = f(name, WL, WR, SL, SR)
        if name in "LR":
            return self.flux(W, g)
        return self.star_flux(W, S, self.sstar(WL, WR, SL, SR), g, WR if W is WL else WL)
    return path


SAMPLER_SWAPS = [
    mistake("sampler: SL and SR in the region tests", region=_region(lambda SL, Ss, SR: T.region(SR, Ss, SL))),
    mistake("sampler: S* and SR in the region tests", region=_region(lambda SL, Ss, SR: T.region(SL, SR, Ss))),
    mistake("sampler: S* and SL in the region tests", region=_region(lambda SL, Ss, SR: T.region(Ss, SL, SR))),
    mistake("sampler: FL and FR", path=_path(
        lambda n, WL, WR, SL, SR: (WR if n in ("L", "R*") else WL, SL if n == "L*" else SR))),
    mistake("sampler: F*L and F*R", path=_path(
        lambda n, WL, WR, SL, SR: (WR, SR) if n in ("L*", "R") else (WL, SL))),
    mistake("sampler: SL and SR in the star formulas", path=_path(
        lambda n, WL, WR, SL, SR: (WL if n in ("L", "L*") else WR, SR if n == "L*" else SL))),
    mistake("sampler: SL and SR in S*", sstar=lambda self, WL, WR, SL, SR: T.sstar(WL, WR, SR, SL)),
    mistake("sampler: FL and FR in the star fluxes", star_flux=lambda self, W, S, Ss, g, other: tuple(
        f - a + b for f, a, b in zip(T.star_flux(W, S, Ss, g, other), T.flux(W, g), T.flux(other, g)))),
]


if __name__ == "__main__":
    print("Floating point: a/|u|, mL and energy flux in doubles, then exact")
    for k in range(2, 21):
        (m, F), (me, Fe) = float_probe(k)
        print(f"  1e-{k:02d}: {m:.17g} {F[3]:.17g} | {float(me):.17g} {float(Fe[3]):.17g}")
    print("Proofs (identities)")
    for k, f in PROOFS.items():
        e = f()
        print(f"  {k}: {sum(map(zero, e))} of {len(e)}")
    print("Textbook at exact states")
    for k in CHECKS:
        n, bad, first = run(k, T)
        print(f"  {k}: {n} checked, {bad} failed", first or "")
    print("Planted mistakes | FAULT | FACT")
    for name, fault, fact in mutation_table():
        print(f"| {name} | {', '.join(fault) or 'none'} | {', '.join(fact) or 'none'} |")
    print("Vacuum solution at exact states")
    for k in VACUUM_CHECKS:
        n, bad, first = run_vacuum(k, V)
        print(f"  {k}: {n} checked, {bad} failed", first or "")
    print("Planted vacuum mistakes | V properties | independent checks")
    for name, prop, other in vacuum_mutation_table():
        print(f"| {name} | {', '.join(prop) or 'none'} | {', '.join(other) or 'none'} |")
    print(f"Planted swaps, {len(SWAP_CASES)} states | (1) | (2) | H8 (i) | H1-H15 | nearest accepted | flux changes")
    for e in OUTPUT_SWAPS + SPEED_SWAPS + CLIP_SWAPS:
        one, two, h8i, near_, flux = swap_counts(e)
        print(f"| {e.name} | {one} | {two} | {h8i} | {', '.join(new_failures(e)) or 'none'} | {near_} | {flux} |")
    print("One path alone (states, as one-sided, as without the swap)", example_path_alone())
    cases = list(no_vacuum(1500, 31))
    print(f"Clip at zero, {len(cases)} states: (order of tests, G before the clip) -> flux at 0 changes")
    for e in ACCEPTED + VARIANTS:
        for after in (False, True):
            n = clip_changes(e, after, cases)
            print(f"  {Clipped(e, after).name}: {({k: v for k, v in n.items() if v})}")
    print("Floor on p0: states, two-shock speeds change, adaptive speeds change")
    for f in (Q(1, 10**6), Q(1, 100)):
        cases = [c for c in SWAP_CASES if min(c[0][3], c[1][3]) >= f]
        print(f"  {f}: {len(cases)}", *(differs(e, a, cases) for e, a in zip(floored_shocks(f), ACCEPTED[2:4])))
    print("Harmless swaps: states where the speeds change")
    for e, a in HARMLESS:
        print(f"  {e.name}: {differs(e, a, SWAP_CASES)}")
    print("Accepted speeds that do not enclose uL and uR")
    for name, a, b in example_narrow_average():
        print(f"  {name}: SL - uL = {float(a):.4f}, SR - uR = {float(b):.4f}")
    print("Swaps in the sampler")
    for c in SAMPLER_SWAPS:
        print(f"| {c.name} | {', '.join(k for k in CHECKS if run(k, c, stop=True)[1])} |")
