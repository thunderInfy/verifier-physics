"""Textbook HLLC flux for the Euler equations, exact, and the checks of PROPERTIES.md on it.

Written from the jump conditions, without looking at any HLLC source code. The same formulas run on three kinds of
number: Fraction (exact states), Dual (exact derivatives) and sympy symbols (proofs).

    uv run --with sympy==1.13.3 python research/code-audit/hllc/textbook.py      # prints the tables

W = (rho, u, v, p): density, normal velocity, transverse velocity, pressure.
U = (rho, rho u, rho v, E), E = p/(g-1) + rho (u^2 + v^2)/2.
"""
from fractions import Fraction as Q
from math import isqrt
import random

import numpy as np
import sympy as sp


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


def float_probe(k):
    """The common speeds and the textbook flux at a/|u| = 10^-k on the left, in doubles and exactly.

    g = 7/5, WL = (1, -1, 0, 10^-2k / g), WR = (1, 1, 0, 1/g), so aL = 10^-k and aR = 1.
    Returns ((mL, flux) in numpy doubles, (mL, flux) as fractions). Python only: no C code is run here.
    """
    g = Q(7, 5)
    WL, WR = (Q(1), Q(-1), Q(0), Q(1, 100**k) / g), (Q(1), Q(1), Q(0), 1 / g)
    SL, SR = T.speeds(WL, WR, g)
    exact = WL[0] * (SL - WL[1]), T.F(WL, WR, SL, SR, g)
    g, WL, WR = np.float64(7) / 5, tuple(map(np.float64, WL)), tuple(map(np.float64, WR))
    aL, aR = (np.sqrt(g * W[3] / W[0]) for W in (WL, WR))
    SL, SR = min(WL[1] - aL, WR[1] - aR), max(WL[1] + aL, WR[1] + aR)
    with np.errstate(all="ignore"):
        return (WL[0] * (SL - WL[1]), T.F(WL, WR, SL, SR, g)), exact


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
