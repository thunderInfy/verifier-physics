"""Numbers of ROE_HH1_TIME.md: can the total time of a run with Roe's flux and the first Harten-Hyman fix stay finite?

    uv run python -B research/milestone-sw/roe_hh1_time.py

1. `certify`: inequalities in two variables, proved with interval arithmetic on rational numbers (no rounding). The proof
   uses them. `identities` checks, exactly and at random rational points, that they are the inequalities of the page.
2. `sweep`: every lemma on random pairs with the real flux (binary64, support only).
3. `weight_growth`: the depth weight W that would close the last gap for two cells (binary64 search, worst points again in
   40 digits; support only).
4. `runs`: whole runs in 60 and in 120 digits (support only).

Notation of the page: the deeper cell is on the left, x = sqrt(hL) >= y = sqrt(hR), r = y/x, p = -u, q = v, D = p + q,
w = x/c with c = sqrt((hL + hR)/2), so w = sqrt(2/(1 + r^2)).
"""
import importlib.util
import math
import random
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

G = Q(1, 7)  # the weight in V
SEED, DEPTH = 2677, 40
CFL = Q(2, 3)

_spec = importlib.util.spec_from_file_location("roe_efix_bound_for_time", Path(__file__).with_name("roe_efix_bound.py"))
_bound = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bound)
fluxes = _bound.fluxes


# 1. interval arithmetic with rational end points

class I:
    __slots__ = ("a", "b")

    def __init__(self, a, b=None):
        self.a, self.b = Q(a), Q(a if b is None else b)

    def __add__(self, o):
        o = iv(o)
        return I(self.a + o.a, self.b + o.b)
    __radd__ = __add__

    def __neg__(self):
        return I(-self.b, -self.a)

    def __sub__(self, o):
        return self + (-iv(o))

    def __rsub__(self, o):
        return iv(o) - self

    def __mul__(self, o):
        o = iv(o)
        t = (self.a * o.a, self.a * o.b, self.b * o.a, self.b * o.b)
        return I(min(t), max(t))
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = iv(o)
        assert o.a > 0
        return self * I(1 / o.b, 1 / o.a)

    def __rtruediv__(self, o):
        return iv(o) / self


def iv(x):
    return x if isinstance(x, I) else I(x)


def root(z, up):
    n = 2**40
    return Q(math.isqrt(z.numerator * n * n // z.denominator) + up, n)


def omega(r):
    """Enclosure of w = sqrt(2/(1 + r^2)), which decreases in r."""
    return I(root(2 / (1 + r.b**2), 0), root(2 / (1 + r.a**2), 1))


# Each function returns lower bounds; the inequality holds on the box if one of them is positive (each belongs to one term
# of V, or implies the inequality in another way that the page explains). Speeds are scaled so that max(|p|, |q|) = 1.

def j1a(r, s, w):  # p = 1, q = s: term p/(1 + G r^2) of V
    R = r * r
    rest = Q(3, 2) - G / 2 + s * (G - Q(5, 2) - Q(3, 2) * G * R) - (1 + G * R) * (1 + s) * w / (1 + r) * (1 - r * s)
    return [s.a / r.b**2 + rest.a]


def j2a(r, s, w):  # p = 1, q = s
    R, L, up = r * r, 1 + s, (1 - r * s) / (1 + r)
    N = 1 - s - R * (s - w * L) + G * (s + R * (3 - s - w * L))
    e = 1 - s + R * (s * s + up * w * L)
    first = w * r / (1 + r) * (L * L) - s * L + G * (2 - w * L) - G * R * (s * s + up * w * L)
    return [G * s.a / r.b**2 + first.a, ((1 + R * s) / (1 + R) * N - e).a]


def j3a(r, s, w):  # p = 1, q = s
    R, L, up = r * r, 1 + s, (1 - r * s) / (1 + r)
    N = s + R * (3 - s - w * L) + G * (1 - s - R * (s - w * L))
    e = R * (3 * s - s * s + up * w * L) - s
    return [(N / (1 + G * R) - e).a, ((1 + R * s) / (1 + R) * N - e).a]


def j2b(r, t, w):  # q = 1, p = t
    R, L, up = r * r, 1 + t, (t - r) / (1 + r)
    N = 2 - 2 * t - R + R * w * L + G * (1 + 2 * R - R * w * L)
    a, b = N / (1 + R) - 2 * (1 - t), N / (1 + R) - 1 - up * w * L
    return [(t * (N / (1 + G * R)) - 2 * t * (1 - t) - R * (1 + up * w * L)).a, (t * a + R * b).a, min(a.a, b.a)]


def j3b(r, t, w):  # q = 1, p = t
    R, L, up = r * r, 1 + t, (t - r) / (1 + r)
    N = 1 + 2 * R - R * w * L + G * (2 - 2 * t - R + R * w * L)
    b, n = N / (R + G) - 2 - up * w * L, N / (1 + R)
    return [(t + R * b).a, (t * (1 + n) + R * (n - 2 - up * w * L)).a, b.a]


def j3c(r, t, w):  # q = 1, p = -t; the fixed formula is used only for t <= (1 - r)/2
    if t.a > (1 - r.a) / 2:
        return [Q(1)]
    R, L, up = r * r, 1 - t, -((t + r) / (1 + r))
    N = 1 + 2 * R - R * w * L + G * (2 + 2 * t - R + R * w * L)
    b, n = N / (R + G) - 2 - up * w * L, N / (1 + R)
    mix = w * L * ((R + G) / (1 + r) - (1 - G) * r) - G * r
    return [(R * b - t).a, (R * (n - 2 - up * w * L) - t * (1 + n)).a, (t * (N - 1) - R * (2 + up * w * L)).a, mix.a]


def m0b(r, z, w):  # v = z y: loss of the deep cell when wave 1 goes left and wave 2 right
    R, v = r * r, r * z
    return [(Q(13, 10) - (2 / w - (v + r) / 2) * (1 - R + (r + R) * (1 + (v - r) * w / 2)) / 2).a]


def m0c(r, z, w):  # the same for the shallow cell, r >= 2/5
    R, k = r * r, (r + r * r) * w
    e = 1 / w + r * z - (1 - R) / k
    top = max(e.a**2, e.b**2)
    return [(Q(6, 5) * R).a - k.b * top / 8]


CERTIFICATES = {
    "J1, 0 <= q <= p/2": (j1a, (0, 1), (0, Q(1, 2))), "J2, 0 <= q <= p": (j2a, (0, 1), (0, 1)),
    "J3, 0 <= q <= p": (j3a, (0, 1), (0, 1)), "J2, 0 <= p <= q": (j2b, (0, 1), (0, 1)),
    "J3, 0 <= p <= q": (j3b, (0, 1), (0, 1)), "J3, p < 0 < q": (j3c, (0, 1), (0, Q(1, 2))),
    "loss, deep cell": (m0b, (0, 1), (-1, 1)), "loss, shallow cell": (m0c, (Q(2, 5), 1), (-1, 1))}


def certify(name):
    """Bisect until the inequality is certain on every box. Returns (proved, boxes, depth)."""
    f, (r0, r1), (s0, s1) = CERTIFICATES[name]
    todo, boxes, deepest = [(I(r0, r1), I(s0, s1), 0)], 0, 0
    while todo:
        r, s, k = todo.pop()
        boxes += 1
        if max(f(r, s, omega(r))) > 0:
            deepest = max(deepest, k)
            continue
        if k >= DEPTH:
            return False, boxes, k
        if (r.b - r.a) * (s1 - s0) >= (s.b - s.a) * (r1 - r0):
            m = (r.a + r.b) / 2
            todo += [(I(r.a, m), s, k + 1), (I(m, r.b), s, k + 1)]
        else:
            m = (s.a + s.b) / 2
            todo += [(r, I(s.a, m), k + 1), (r, I(m, s.b), k + 1)]
    return True, boxes, deepest


def limit_flux(r, p, q, w):
    """The fixed formula for x = 1: depth flux, momentum flux without pressure."""
    R, D, roe = r * r, p + q, (r * q - p) / (1 + r)
    return ((1 + R) * q - R * w * D) / 2, (R * q * q - p * q - roe * R * w * D) / 2


def limit_step(r, p, q, w):
    """New depths and outward momenta (left, right) in the limit, at dt/dx = (2/3)/max(|p|, |q|)."""
    lam, R = CFL / max(abs(p), abs(q)), r * r
    F, M = limit_flux(r, p, q, w)
    return 1 - lam * p - lam * F, R * (1 - lam * q) + lam * F, p + lam * (M - p * p), R * q - lam * (R * q * q - M)


def identities(count=300, seed=SEED):
    """The certified expressions are the inequalities of the page: exact equality at random rational r, s, w."""
    rng = random.Random(seed)
    for _ in range(count):
        r, s = Q(rng.randint(1, 999), 1000), Q(rng.randint(1, 999), 1000)
        w, R = 1 + Q(rng.randint(0, 414), 1000), r * r
        point = [I(z) for z in (r, s, w)]
        slack = {}
        for case, p, q in (("a", Q(1), s), ("b", s, Q(1)), ("c", -s, Q(1))):
            b, c, eb, ec = (3 * z for z in limit_step(r, p, q, w))
            V = {"left": p / (1 + G * R), "mean": (p + R * q) / (1 + R), "right": R * q / (R + G), "p-": -p}
            for k, v in V.items():
                slack["1", case, k] = v * (b + c) - eb - ec
                slack["2", case, k] = v * (b + G * c) - eb
                slack["3", case, k] = v * (c + G * b) - ec
        a = j1a(*point)
        assert a[0] == slack["1", "a", "left"] * (1 + G * R) / (2 * R)
        a = j2a(*point)
        assert a[0] == slack["2", "a", "left"] * (1 + G * R) / R and a[1] == slack["2", "a", "mean"]
        a = j3a(*point)
        assert a == [slack["3", "a", "left"], slack["3", "a", "mean"]]
        a = j2b(*point)
        assert a[:2] == [slack["2", "b", "left"], slack["2", "b", "mean"]]
        a = j3b(*point)
        assert a[:2] == [slack["3", "b", "right"], slack["3", "b", "mean"]]
        if s <= (1 - r) / 2:
            a = j3c(*point)
            assert a[:3] == [slack["3", "c", "right"], slack["3", "c", "mean"], slack["3", "c", "p-"]]
            # "right" (times (R + G)/R) plus half of "p-" (over R) is at least r times the fourth entry
            assert a[0] * (R + G) / R + a[2] / (2 * R) >= r * a[3]
    return count


# 2. the lemmas on random pairs, real flux

def pairs(n, seed):
    """Deeper cell on the left, x = 1; speeds from 1e-2 to 1e3, a third of the pairs close to the zone borders."""
    rng = np.random.default_rng(seed)
    r = np.where(rng.random(n) < 0.7, rng.random(n), 10.0**rng.uniform(-4, 0, n))
    size = 10.0**rng.uniform(-2, 3, n)
    u, v = rng.uniform(-1, 1, n) * size, rng.uniform(-1, 1, n) * size
    k = rng.integers(0, 9, n)
    v = np.where(k == 0, r * rng.uniform(-1.5, 1.5, n), v)
    u = np.where(k == 1, (1 - r) * v / 2 + rng.uniform(-2, 2, n), u)
    v = np.where(k == 2, u + rng.uniform(-2, 2, n), v)
    v = np.where(k == 3, -u * rng.uniform(0.9, 1.1, n), v)
    return r, u, v


def V(hl, ul, hr, ur):
    g, p, q = float(G), -ul, ur
    return np.max([ul, -ur, (hl * p + hr * q) / (hl + hr), hl * p / (hl + g * hr), hr * q / (hr + g * hl)], axis=0)


def sweep(n=1000000, seed=SEED):
    """Largest or smallest value of each quantity in the lemmas. x = 1, so sqrt(H) = 1 before the step."""
    r, u, v = pairs(n, seed)
    R, y, one = r * r, r, np.ones(n)
    c, D = np.sqrt((1 + R) / 2), v - u
    roe, S = (u + y * v) / (1 + y), np.maximum(1 + np.abs(u), y + np.abs(v))
    lam = float(CFL) / S * np.where(np.random.default_rng(seed + 1).random(n) < 0.7, 1, 0.3)
    l1, l2 = roe - c, roe + c
    d1 = np.maximum(0, np.maximum(l1 - (u - 1), v - y - l1))
    d2 = np.maximum(0, np.maximum(l2 - (u + 1), v + y - l2))
    m1, m2 = (np.maximum(np.abs(l1), d1) - l1) / 2, (np.maximum(np.abs(l2), d2) - l2) / 2
    n1, n2 = m1 + l1, m2 + l2
    a1, a2 = (R - 1 - y * D / c) / 2, (R - 1 + y * D / c) / 2
    F = (u + R * v - (m1 + n1) * a1 - (m2 + n2) * a2) / 2
    M = (u * u + 0.5 + R * v * v + R * R / 2 - (m1 + n1) * a1 * l1 - (m2 + n2) * a2 * l2) / 2
    hb, hc = 1 + lam * u - lam * F, R - lam * R * v + lam * F
    # from differences, so that a nearly empty cell keeps its digits
    ub = u + lam * (u * u + 0.5 - M - u * (u - F)) / hb
    vc = v + lam * (M - R * v * v - R * R / 2 - v * (F - R * v)) / hc
    old, new = V(one, u, R, v), V(hb, ub, hc, vc)
    before, after = np.maximum(np.abs(u), np.abs(v)), np.maximum(np.abs(ub), np.abs(vc))
    wide, alpha = D > 0, D / (1 + y)
    fan = wide & (v > y) & (roe < alpha - 2 * c + y) & (alpha > c - y)
    left, right = wide & (v <= -y) & (alpha > c - y), wide & (roe >= alpha + 2 * c - y)
    rest = wide & ~fan & ~left & ~right
    nbar, mbar = (n1 + n2) / 2, (m1 + m2) / 2
    out = {}

    def most(name, value, mask):
        out[name] = (int(mask.sum()), float(value[mask].max()))
    most("growth of V, D > 0", new - old, wide)
    most("growth of V, D <= 0", new - old, ~wide)
    most("growth of max|u|, D <= 0", after - before, ~wide)
    most("max|u| after minus max(max|u|, 23 V), D > 0", after - np.maximum(before, 23 * old), wide)
    most("max|u| after minus max(max|u|, 2.1 V), D > 0", after - np.maximum(before, 2.1 * old), wide)
    most("largest depth after, D > 0", np.maximum(hb, hc), wide)
    most("largest depth after, D <= 0", np.maximum(hb, hc), ~wide)
    most("minus deep cell after, other zones", -hb, rest)
    most("minus shallow cell after/(y^2 + lam nbar), other zones", -hc / (R + lam * nbar), rest)
    most("minus deep cell after (S/x), both waves fixed", -hb * S, fan)
    most("minus shallow cell after/(y^2 + lam v), both waves fixed", -hc / (R + lam * v), fan)
    most("lam mbar, D <= 0", lam * mbar, ~wide)
    return out


def formula_gap(count=300, digits=60, seed=SEED):
    """Both waves fixed: largest relative difference between the real flux and the closed formula of the page."""
    from mpmath import mp, mpf, sqrt
    rng, worst, used = random.Random(seed), 0, 0
    with mp.workdps(digits):
        while used < count:
            y, u, v = mpf(rng.random()), mpf(rng.uniform(-30, 30)), mpf(rng.uniform(-30, 30))
            c = sqrt((1 + y * y) / 2)
            alpha, roe = (v - u) / (1 + y), (u + y * v) / (1 + y)
            if not (v > y and alpha > c - y and roe < alpha - 2 * c + y):
                continue
            used += 1
            F, M = fluxes(mpf(1), u, y * y, v, "hh1", sqrt)
            f, m = limit_flux(y, -u, v, 1 / c)
            m += (y**4 + y * c * (1 - y * y)) / 2
            worst = max(worst, abs(F - f) / (abs(F) + 1), abs(M - m) / (abs(M) + 1))
        return used, float(worst)


# 3. the depth weight W = sqrt(H) phi(d), d = max(uL - uR, 0)/sqrt(H), with phi fixed by the stationary shocks

def log_phi():
    """d -> ln phi(d), from a table along the shock curve d = c(1 - r^2)/r, r = exp(-z)."""
    z = np.linspace(0, 16, 400001)
    r = np.exp(-z)
    c = np.sqrt((1 + r * r) / 2)
    d = c * (1 - r * r) / r
    slope = c * (1 + r * r) / r - r * (1 - r * r) / (2 * c)  # of d in z
    f = slope / (d + 2 * c + 2 * r * d / (1 + r))
    table = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * (z[1] - z[0]))])
    grid = np.log1p(d)
    return lambda t: np.interp(np.log1p(t), grid, table)


def log_phi_exact(d):
    """The same with mpmath, by quadrature, at the working precision."""
    from mpmath import exp, mp, mpf, quad, sqrt
    if d <= 0:
        return mpf(0)

    def shock(z):
        r = exp(-z)
        return sqrt((1 + r * r) / 2) * (1 - r * r) / r

    def f(z):
        r = exp(-z)
        c = sqrt((1 + r * r) / 2)
        e = c * (1 - r * r) / r
        return (c * (1 + r * r) / r - r * (1 - r * r) / (2 * c)) / (e + 2 * c + 2 * r * e / (1 + r))
    top = mpf(1)
    while shock(top) < d:
        top *= 2
    low, end = mpf(0), top  # bisection: shock increases, and findroot gives up for large d
    for _ in range(mp.prec + 10):
        mid = (low + end) / 2
        low, end = (mid, end) if shock(mid) < d else (low, mid)
    pieces = max(2, int(end) + 2)
    return quad(f, [end * k / (pieces - 1) for k in range(pieces)])


def states(r, roe, D):
    u = roe - r * D / (1 + r)
    return u, u + D


def weight_change(point, digits=40):
    """ln W after minus ln W before, in many digits, for (r, Roe mean, D, C); x = 1."""
    from mpmath import log, mp, mpf, sqrt
    with mp.workdps(digits):
        r, roe, D, C = (mpf(z) for z in point)
        C = mpf(2) / 3 if abs(C - mpf(2) / 3) < mpf(10)**-12 else C
        u, v = states(r, roe, D)
        R, lam = r * r, C / max(1 + abs(u), r + abs(v))
        F, M = fluxes(mpf(1), u, R, v, "hh1", sqrt)
        hb, hc = 1 + lam * (u - F), R - lam * (R * v - F)
        ub, vc = (u + lam * (u * u + mpf(1) / 2 - M)) / hb, (R * v - lam * (R * v * v + R * R / 2 - M)) / hc
        x = sqrt(max(hb, hc))
        return log(x) + log_phi_exact((ub - vc) / x) - log_phi_exact(-D)


def shock_point(r, cfl=CFL):
    """The stationary shock: Roe mean -c, jump D = -c(1 - r^2)/r."""
    from mpmath import mpf, sqrt
    r = mpf(r)
    c = sqrt((1 + r * r) / 2)
    return r, -c, -c * (1 - r * r) / r, mpf(cfl.numerator) / cfl.denominator


def weight_growth(n=700000, seed=SEED, keep=1500, rounds=300, recheck=5):
    """Largest ln W after - ln W before: {sign of D: (pairs, sampled, after local search, that point in 40 digits)}."""
    rng, lnphi, top_c = np.random.default_rng(seed), log_phi(), float(CFL)

    def side(k):
        return np.where(rng.random(k) < 0.5, -1, 1)

    def growth(r, roe, D, C):
        u, v = states(r, roe, D)
        R, y = r * r, r
        c, S = np.sqrt((1 + R) / 2), np.maximum(1 + np.abs(u), y + np.abs(v))
        lam, l1, l2 = C / S, roe - c, roe + c
        q1 = np.maximum(np.abs(l1), np.maximum(l1 - u + 1, v - y - l1))
        q2 = np.maximum(np.abs(l2), np.maximum(l2 - u - 1, v + y - l2))
        a1, a2 = (R - 1 - y * D / c) / 2, (R - 1 + y * D / c) / 2
        F = (u + R * v - q1 * a1 - q2 * a2) / 2
        M = (u * u + 0.5 + R * v * v + R * R / 2 - q1 * a1 * l1 - q2 * a2 * l2) / 2
        hb, hc = 1 + lam * (u - F), R - lam * (R * v - F)
        ub = u + lam * (u * u + 0.5 - M - u * (u - F)) / hb
        vc = v + lam * (M - R * v * v - R * R / 2 - v * (F - R * v)) / hc
        x = np.sqrt(np.maximum(hb, hc))
        return np.log(x) + lnphi(np.maximum(ub - vc, 0) / x) - lnphi(np.maximum(-D, 0))

    k = rng.random(n)
    r = np.where(k < 0.25, 1 - 10**rng.uniform(-4, -0.3, n), np.where(k < 0.5, 10**rng.uniform(-4, 0, n), rng.random(n)))
    r = np.clip(r, 1e-4, 1)
    c = np.sqrt((1 + r * r) / 2)
    roe = np.where(rng.random(n) < 0.5, rng.uniform(-3, 3, n), side(n) * (c + side(n) * 10**rng.uniform(-4, 0.5, n)))
    roe = np.where(rng.random(n) < 0.1, roe * 10**rng.uniform(0, 3, n), roe)
    D = np.where(rng.random(n) < 0.6, rng.uniform(-4, 3, n), side(n) * 10**rng.uniform(-3, 3, n))
    D = np.where(rng.random(n) < 0.3, -c * (1 - r * r) / r * (1 + side(n) * 10**rng.uniform(-4, 0, n)), D)
    C = np.where(rng.random(n) < 0.7, top_c, rng.uniform(0.001, top_c, n))
    points, out = np.array([r, roe, D, C]), {}
    values = growth(*points)
    for name, mask in (("D > 0", D > 0), ("D <= 0", D <= 0)):
        order = np.argsort(np.where(mask, -values, 9))[:keep]
        best, P = values[order], points[:, order]
        first = best[0]
        for _ in range(rounds):
            size, z = 10**rng.uniform(-6, -0.5, keep), rng.normal(size=(4, keep))
            new = np.array([np.clip(P[0] * (1 + size * z[0]), 1e-4, 1), P[1] + size * z[1], P[2] * (1 + size * z[2]),
                            np.clip(P[3] + size * z[3] * (rng.random(keep) < 0.3), 1e-3, top_c)])
            got = growth(*new)
            better = got > best
            P[:, better], best = new[:, better], np.where(better, got, best)
        worst = np.argsort(-best)[:recheck]
        out[name] = (int(mask.sum()), float(first), float(best.max()),
                     max(float(weight_change([float(z) for z in P[:, i]])) for i in worst))
    return out


def shocks(count=20):
    """Largest |ln W after - ln W before| on stationary shocks, r = 1/(count+1), ..., count/(count+1), in 40 digits."""
    from mpmath import mp
    with mp.workdps(40):
        return max(float(abs(weight_change(shock_point(Q(k, count + 1).numerator / mp.mpf(count + 1))))) for k in range(1, count + 1))


# 4. runs in many digits

def starts(cells, count, seed=SEED):
    """Depths exp(uniform(-9, 0)), velocities uniform(-1, 1) times exp(uniform(-1, 4)), one factor per row."""
    rng, out = random.Random(1000 * seed + cells), []
    for _ in range(count):
        size = math.exp(rng.uniform(-1, 4))
        out.append(([math.exp(rng.uniform(-9, 0)) for _ in range(cells)],
                    [size * rng.uniform(-1, 1) for _ in range(cells)]))
    return out


def one_run(h, u, cfl, steps, digits):
    """Speeds S_0, S_1, ... and the largest depth over the start's largest depth, with ghost copies at both ends."""
    from mpmath import mp, mpf, sqrt
    with mp.workdps(digits):
        h, u, C = [mpf(z) for z in h], [mpf(z) for z in u], mpf(cfl.numerator) / cfl.denominator
        top, speeds, deepest = max(h), [], mpf(0)
        for k in range(steps + 1):
            assert min(h) > 0
            S = max(abs(a) + sqrt(b) for a, b in zip(u, h))
            speeds.append(S)
            deepest = max(deepest, max(h) / top)
            if k == steps:
                break
            H, U, lam = [h[0]] + h + [h[-1]], [u[0]] + u + [u[-1]], C / S
            f = [fluxes(H[i], U[i], H[i + 1], U[i + 1], "hh1", sqrt) for i in range(len(H) - 1)]
            m = [a * b - lam * (f[i + 1][1] - f[i][1]) for i, (a, b) in enumerate(zip(h, u))]
            h = [a - lam * (f[i + 1][0] - f[i][0]) for i, a in enumerate(h)]
            u = [a / b for a, b in zip(m, h)]
        return [s / speeds[0] for s in speeds], deepest


def runs(cells, count, cfl, steps=100, digits=60):
    """(largest S_k/S_0, largest S_k/S_0 in the second half, largest depth ratio, largest difference at 2x digits)."""
    top = late = deep = gap = 0
    for h, u in starts(cells, count):
        a, da = one_run(h, u, cfl, steps, digits)
        b, db = one_run(h, u, cfl, steps, 2 * digits)
        gap = max(gap, abs(da - db) / da, *(abs(s - t) / s for s, t in zip(a, b)))
        top, late, deep = max(top, *a), max(late, *a[steps // 2:]), max(deep, da)
    return tuple(float(z) for z in (top, late, deep, gap))


RUNS = [(n, count, cfl) for n, count in ((2, 60), (3, 40), (4, 30), (8, 15)) for cfl in (Q(2, 3), Q(1, 2))]


def run_row(n, count, cfl, **kw):
    top, late, deep, gap = runs(n, count, cfl, **kw)
    return f"| {n} | {cfl} | {count} | {top:.4f} | {late:.4f} | {deep:.4f} |", gap


def main():
    print("Exact, used by the proof:")
    for name in CERTIFICATES:
        proved, boxes, deepest = certify(name)
        print(f"  {name}: {'proved' if proved else 'NOT PROVED'}, {boxes} boxes, {deepest} bisections at most")
    print(f"  identities: equal at {identities()} random rational points")
    used, gap = formula_gap()
    print(f"\nBoth waves fixed, 60 digits: {used} pairs, largest relative difference to the closed formula {gap:.1e}")
    print("\nRandom pairs, binary64, x = 1 (support only): count, largest value")
    for name, (count, value) in sweep().items():
        print(f"  {name}: {count}, {value:.4f}")
    print("\nDepth weight, x = 1, r >= 1e-4 (support only): ln W after - ln W before")
    phi = log_phi()
    print("  phi at 0.5, 1, 2, 4, 20:", ", ".join(f"{math.exp(phi(t)):.4f}" for t in (0.5, 1, 2, 4, 20)))
    for name, (count, first, best, exact) in weight_growth().items():
        print(f"  {name}: {count} pairs, sampled {first:.1e}, after local search {best:.1e}, "
              f"largest of the 5 worst in 40 digits {exact:.1e}")
    print(f"  20 stationary shocks, 40 digits: largest change {shocks():.1e}")
    print("\nRuns, 100 steps, 60 digits:\n| cells | C | runs | largest S_k/S_0 | same, k >= 50 | largest depth ratio |")
    worst = 0
    for row in RUNS:
        line, gap = run_row(*row)
        worst = max(worst, gap)
        print(line, flush=True)
    print(f"largest relative difference between 60 and 120 digits: {worst:.1e}")


if __name__ == "__main__":
    main()
