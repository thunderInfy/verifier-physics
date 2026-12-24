"""Numbers of ROE_HH1_TIME.md: can the total time of a run with Roe's flux and the first Harten-Hyman fix stay finite?

    uv run python -B research/milestone-sw/roe_hh1_time.py

1. `certify`: inequalities in two variables, proved with interval arithmetic on rational numbers (no rounding). The proof
   uses them. `identity` proves, with exact arithmetic, that they are the inequalities of the page, and the formulas of
   section 4.
2. `sweep`: every lemma on random pairs with the real flux (binary64, support only).
3. `weight_growth`: the depth weight W that would close the last gap for two cells (binary64 search, worst points again in
   40 digits; support only).
4. `runs`: whole runs in 60 and in 120 digits (support only).

Notation of the page: the deeper cell is on the left, x = sqrt(hL) >= y = sqrt(hR), r = y/x, p = -u, q = v, D = p + q,
w = x/c with c = sqrt((hL + hR)/2), so w = sqrt(2/(1 + r^2)).
"""
import importlib.util
import itertools
import math
import os
import random
from concurrent.futures import ProcessPoolExecutor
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


def j2b(r, t, w):  # q = 1, p = t. The slack with the mean is t a + R b, so a, b > 0 is enough (third entry)
    R, L, up = r * r, 1 + t, (t - r) / (1 + r)
    N = 2 - 2 * t - R + R * w * L + G * (1 + 2 * R - R * w * L)
    a, b = N / (1 + R) - 2 * (1 - t), N / (1 + R) - 1 - up * w * L
    return [(t * (N / (1 + G * R)) - 2 * t * (1 - t) - R * (1 + up * w * L)).a, (t * a + R * b).a, min(a.a, b.a)]


def j3b(r, t, w):  # q = 1, p = t. The slack with q r^2/(r^2 + G) is t + R b, so b > 0 is enough (third entry)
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


def limit_step(r, p, q, w, lam=None):
    """New depths and outward momenta (left, right) in the limit, at dt/dx = lam or (2/3)/max(|p|, |q|)."""
    lam, R = lam or CFL / max(abs(p), abs(q)), r * r
    F, M = limit_flux(r, p, q, w)
    return 1 - lam * p - lam * F, R * (1 - lam * q) + lam * F, p + lam * (M - p * p), R * q - lam * (R * q * q - M)


# Identities between rational functions, proved by exact evaluation on a grid.
#
# Each function in IDENTITIES returns differences that must vanish. Such a difference is N/D with polynomials N, D. `Degree`
# runs through the same code and returns a bound for the degree of N in each variable: for N1/D1 + N2/D2, that is
# (N1 D2 + N2 D1)/(D1 D2), it takes max(deg N1 + deg D2, deg N2 + deg D1), and for products it adds. Nothing is ever cancelled,
# so the bound is safe. If N vanishes on a product grid with more points in each variable than its degree there, N = 0 (one
# variable after the other). D is not 0 at the grid points, as the evaluation divides by it.

class Degree:
    """(degrees of the numerator, degrees of the denominator), one entry per variable."""
    __slots__ = ("n", "d")

    def __init__(self, n, d):
        self.n, self.d = n, d

    def _of(self, o):
        zero = (0,) * len(self.n)
        return o if isinstance(o, Degree) else Degree(zero, zero)

    def __add__(self, o):
        o = self._of(o)
        return Degree(tuple(max(a + d, b + c) for a, b, c, d in zip(self.n, self.d, o.n, o.d)),
                      tuple(b + d for b, d in zip(self.d, o.d)))
    __radd__ = __sub__ = __rsub__ = __add__

    def __mul__(self, o):
        o = self._of(o)
        return Degree(tuple(a + c for a, c in zip(self.n, o.n)), tuple(b + d for b, d in zip(self.d, o.d)))
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._of(o)
        return self * Degree(o.d, o.n)

    def __rtruediv__(self, o):
        return self._of(o) / self

    def __pow__(self, k):
        return Degree(tuple(k * a for a in self.n), tuple(k * b for b in self.d))

    def __neg__(self):
        return self

    def __lt__(self, o):  # only for the entries that are a minimum, which no identity uses
        return False
    __gt__ = __lt__
    a = b = property(lambda self: self)  # both ends of an interval


def j3c_rest(r, t, w):
    """>= 0 for t <= 1: (R + G)/R (first slack of j3c) + (third slack)/(2R) - r (fourth entry)."""
    R = r * r
    return (w * R * (1 - t) * (14 * R * t + r * (7 - 6 * t) + 3 * t) + 3 * r * R * t + 3 * R * t + 2 * r * t * t
            + 2 * t * t) / (14 * R * (1 + r))


def slacks(r, s, w):
    """The entries of j1a ... j3c are the slacks of J1-J3 (times a positive factor)."""
    R, slack = r * r, {}
    point = [z if isinstance(z, Degree) else I(z) for z in (r, s, w)]
    for case, p, q in (("a", 1, s), ("b", s, 1), ("c", -s, 1)):
        b, c, eb, ec = (3 * z for z in limit_step(r, p, q, w, CFL))
        for k, v in (("left", p / (1 + G * R)), ("mean", (p + R * q) / (1 + R)), ("right", R * q / (R + G)), ("p-", -p)):
            slack["1", case, k] = v * (b + c) - eb - ec
            slack["2", case, k] = v * (b + G * c) - eb
            slack["3", case, k] = v * (c + G * b) - ec
    out = [j1a(*point)[0] - slack["1", "a", "left"] * (1 + G * R) / (2 * R)]
    a = j2a(*point)
    out += [a[0] - slack["2", "a", "left"] * (1 + G * R) / R, a[1] - slack["2", "a", "mean"]]
    a = j3a(*point)
    out += [a[0] - slack["3", "a", "left"], a[1] - slack["3", "a", "mean"]]
    a = j2b(*point)
    out += [a[0] - slack["2", "b", "left"], a[1] - slack["2", "b", "mean"]]
    a = j3b(*point)
    out += [a[0] - slack["3", "b", "right"], a[1] - slack["3", "b", "mean"], a[0] - s - R * a[2]]
    a = j3c(*point)
    out += [a[0] - slack["3", "c", "right"], a[1] - slack["3", "c", "mean"], a[2] - slack["3", "c", "p-"]]
    return out + [a[0] * (R + G) / R + a[2] / (2 * R) - r * a[3] - j3c_rest(r, s, w)]


# The real flux. All r, c with 2c^2 = 1 + r^2 are rational functions of one k; r runs from 0 to 1 for k from 1 - 1/sqrt(2) to 1/2.

def curve(k):
    return (2 * k * k - 4 * k + 1) / (2 * k * k - 1), (2 * k - 2 * k * k - 1) / (2 * k * k - 1)


def roe_flux(r, c, u, v, q1, q2):
    """Fluxes of depth and momentum for x = 1 with the given q1, q2, and (a1, l1), (a2, l2)."""
    R, z, roe = r * r, r * (v - u) / c, (u + r * v) / (1 + r)
    a1, a2, l1, l2 = (R - 1 - z) / 2, (R - 1 + z) / 2, roe - c, roe + c
    return ((u + R * v - q1 * a1 - q2 * a2) / 2,
            (u * u + R * v * v + (1 + R * R) / 2 - q1 * a1 * l1 - q2 * a2 * l2) / 2), (a1, l1), (a2, l2)


def zone_flux(zone, r, c, u, v):
    """The flux of a zone. At numbers, checks that the definition in `fluxes` gives the same; so the numbers are in the zone."""
    alpha, roe = (v - u) / (1 + r), (u + r * v) / (1 + r)
    left, right, fixed1, fixed2 = -(roe - c), roe + c, alpha + c - r, alpha - c + r
    got = roe_flux(r, c, u, v, fixed1 if zone == "T2" else left, fixed2 if zone == "T1" else right)
    if not isinstance(got[0][0], Degree):
        roots = {Q(1): Q(1), r * r: r, (1 + r * r) / 2: c}
        assert fluxes(Q(1), u, r * r, v, "hh1", roots.__getitem__) == got[0], (zone, r, u, v)
    return got


def remainder(size, r, u, v):
    """Real flux of T1 or T2 minus the weighted mean of its two neighbours."""
    return size * (1 - r * r), -size * (r * r * v - u)


def t1_inflow(r, c, u, v):
    """T1: what cell c gains in depth and in momentum, per unit of dt/dx."""
    n2, a2, l2 = (v + r) / 2, (r * r - 1 + r * (v - u) / c) / 2, (u + r * v) / (1 + r) + c
    return -n2 * a2, -n2 * a2 * l2


def zone_t1(k, u, v):
    r, c = curve(k)
    R, alpha, roe, W = r * r, (v - u) / (1 + r), (u + r * v) / (1 + r), (r - v) / (2 * r)
    (F, M), _, (_, l2) = zone_flux("T1", r, c, u, v)
    fan, low = (roe_flux(r, c, u, v, *q)[0] for q in ((alpha + c - r, alpha - c + r), (c - roe, -c - roe)))
    dF, dM = remainder((R - v * v) / (4 * r), r, u, v)
    gain, push = t1_inflow(r, c, u, v)
    return [F - (1 - W) * fan[0] - W * low[0] - dF, M - (1 - W) * fan[1] - W * low[1] - dM,
            F - R * v - gain, M - R * v * v - R * R / 2 - push, v - l2 - alpha + c,
            R * v - fan[0] - (R * (v - u) / c - v * (1 - R)) / 2]


def t2_shallow(r, c, v, tau):
    """T2: what the shallow cell gains per unit of dt/dx."""
    alpha, n1 = (v + tau) / 2, (v - r) / 2
    n2 = v - alpha + c
    return (1 - r * r) * (n1 + n2) / 2 - r * (1 + r) * alpha * (n2 - n1) / (2 * c)


def zone_t2(k, v, tau):  # tau = alpha - (Roe mean), n = 2c - r
    r, c = curve(k)
    R, alpha, n = r * r, (v + tau) / 2, 2 * c - r
    u, roe, W = v - (1 + r) * alpha, v - alpha, (n - tau) / (2 * n)
    (F, M), (a1, _), _ = zone_flux("T2", r, c, u, v)
    fan, high = (roe_flux(r, c, u, v, *q)[0] for q in ((alpha + c - r, alpha - c + r), (roe - c, roe + c)))
    dF, dM = remainder((n * n - tau * tau) / (4 * n), r, u, v)
    return [F - (1 - W) * fan[0] - W * high[0] - dF, M - (1 - W) * fan[1] - W * high[1] - dM,
            F - R * v - t2_shallow(r, c, v, tau), F - u + (tau + n) / 2 * a1]


def losses(k, z, t):
    """Wave 1 left, wave 2 right, v = z r: what m0b and m0c bound. t in (0, 1) places alpha between its two limits."""
    r, c = curve(k)
    R, v, point = r * r, r * z, [e if isinstance(e, Degree) else I(e) for e in (r, z, 1 / c)]
    top = (v - r) / 2 + c  # wave 2 goes right up to here, and the loss of b increases in alpha
    b = zone_flux("Z", r, c, v - (1 + r) * top, v)[0][0] - (v - (1 + r) * top)
    alpha = c - r + t * (v + r) / 2
    loss = R * v - zone_flux("Z", r, c, v - (1 + r) * alpha, v)[0][0]
    slope = r * (1 + r) / c
    best = (c + v + (1 - R) / slope) / 2  # the loss of c is quadratic in alpha, largest here
    return [Q(13, 10) - b - m0b(*point)[0], Q(6, 5) * R - loss - slope * (alpha - best)**2 / 2 - shallow_end(r, z, c, point)]


def shallow_end(r, z, c, point):
    """m0c; for degrees the same without the maximum over the two ends of an interval."""
    if not isinstance(r, Degree):
        return m0c(*point)[0]
    k = (r + r * r) / c
    return Q(6, 5) * r * r - k * (c + r * z - (1 - r * r) / k)**2 / 8


BOX = (Q(3, 10), Q(2, 5))  # of k: r from 0.024 to 0.412
IDENTITIES = {"slacks of J1-J3": (slacks, ((0, Q(1, 2)), (0, Q(1, 4)), (1, Q(7, 5)))),
              "flux in T1": (zone_t1, ((Q(1, 3), Q(2, 5)), (-7, -5), (Q(-1, 10), Q(1, 10)))),
              "flux in T2": (zone_t2, (BOX, (3, 4), (Q(-1, 2), Q(1, 2)))),
              "losses in Z": (losses, (BOX, (Q(-1, 2), Q(1, 2)), (0, 1)))}


def identity(name):
    """(proved, degree bounds, grid points) for one entry of IDENTITIES."""
    f, box = IDENTITIES[name]
    unit = [tuple(int(i == j) for j in range(len(box))) for i in range(len(box))]
    bounds = [d.n for d in f(*(Degree(e, (0,) * len(box)) for e in unit))]
    degree = tuple(max(z) for z in zip(*bounds))
    axes = [[lo + (hi - lo) * Q(i, n + 2) for i in range(1, n + 2)] for (lo, hi), n in zip(box, degree)]  # n + 1 points
    return all(not any(f(*z)) for z in itertools.product(*axes)), degree, math.prod(map(len, axes))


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
    one1 = wide & (v > -y) & (v <= y) & (np.abs(l2) < d2)
    two = wide & (np.abs(l1) < d1) & (roe >= alpha - 2 * c + y) & (roe < alpha + 2 * c - y)
    face = (R * R + y * c * (1 - R)) / 2
    most("speed from the pressure, deep cell, both waves fixed", lam * (0.5 - face) / hb, fan)
    most("-v after minus V, T1, v < 0", -vc - old, one1 & (v < 0))
    most("mbar/S, alpha <= c - y", mbar / S, wide & (alpha <= c - y))
    most("loss of the deep cell/(S lam), T2", (1 - hb) / (S * lam), two)
    most("minus shallow cell after/(bound of section 4), T2", -hc / (R / 15 + lam * (1 - R) * nbar / 20 + lam * v / 5), two)
    return out


def deep_cell(r, u, v):
    """Zone F, x = 1, C = 2/3, 40 digits: (new depth of the deep cell, speed it gets from the pressure). u = 0 or below."""
    from mpmath import mp, mpf, sqrt
    with mp.workdps(40):
        r, u, v = mpf(r), mpf(u), mpf(v)
        R, c, lam = r * r, sqrt((1 + r * r) / 2), mpf(2) / 3 / max(1 + abs(u), r + abs(v))
        after = 1 + lam * (u - fluxes(mpf(1), u, R, v, "hh1", sqrt)[0])
        return after, lam * (mpf(1) / 2 - (R * R + r * c * (1 - R)) / 2) / after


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
    for name in IDENTITIES:
        proved, degree, points = identity(name)
        print(f"  identities, {name}: {'proved' if proved else 'NOT PROVED'}, degrees <= {degree}, {points} grid points")
    used, gap = formula_gap()
    print(f"\nBoth waves fixed, 60 digits: {used} pairs, largest relative difference to the closed formula {gap:.1e}")
    print(f"Deep cell, both waves fixed, r = 1e-9: speed from the pressure {float(deep_cell(1e-9, 0, 1.418)[1]):.4f} at u = 0, "
          f"v = 1.418; new depth {float(deep_cell(1e-9, -9, 10)[0]):.4f} at u = -9, v = 10")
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


if __name__ == "__main__":
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as workers:
        table = [workers.submit(run_row, *row) for row in RUNS]  # the rows do not depend on each other
        main()
        worst = 0
        for future in table:
            line, gap = future.result()
            worst = max(worst, gap)
            print(line, flush=True)
    print(f"largest relative difference between 60 and 120 digits: {worst:.1e}")
