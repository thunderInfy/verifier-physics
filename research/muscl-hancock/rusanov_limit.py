"""Checks for RUSANOV_LIMIT.md: MUSCL-Hancock with the Rusanov flux on Burgers, step limit 2/theta - 1.

    uv run python -B research/muscl-hancock/rusanov_limit.py [section ...]

Without a section all of them run; sections (see SECTIONS) can run side by side.

1. `identity`: the eight polynomial formulas of sections 4 and 5, as identities between polynomials with rational coefficients (exact).
2. `chain`: every inequality written in those sections, at rational points of its case (exact at each point, a sample of points).
3. `attack`: tries to break (B) and (C) themselves: a grid, points next to the edges, points where a max ties (exact at each point).
4. `scheme`: the full scheme at and just above the limit, exact rational arithmetic; and the overshoot formula of section 2.
5. `scan`: (B) and (C) on random points in binary64 (support only).
6. `solver`: asks z3 (nonlinear real arithmetic) for a point that breaks (B) or (C), case by case. It gets the faces and the flux,
   not the formulas of 1. `solver_cover`: that no point is outside all cases.

w, d = M - w, k (the note's h in (B), k in (C)) and lam are the variables.
"""
import itertools
import random
import sys
import time
from fractions import Fraction as Q

import numpy as np
import z3

SEED = 2682


# the scheme

def flux(a, b):
    return (a * a + b * b) / 4 - max(abs(a), abs(b)) * (b - a) / 2


def half_slope(left, right, theta):
    if left * right <= 0:
        return Q(0)
    size = min(theta * abs(left), theta * abs(right), abs(left + right) / 2) / 2
    return size if left > 0 else -size


def update(w, theta, lam):
    """New value of the middle one of five cells."""
    h = [half_slope(w[i] - w[i - 1], w[i + 1] - w[i], theta) for i in (1, 2, 3)]
    right = [v + s * (1 - lam * v) for v, s in zip(w[1:4], h)]
    left = [v - s * (1 + lam * v) for v, s in zip(w[1:4], h)]
    return w[2] - lam * (flux(right[1], left[2]) - flux(right[0], left[1]))


def limit(theta):
    return 2 / Q(theta) - 1


# the two inequalities: (faces of the first flux), (faces of the second flux)

def faces(kind, w, d, k, lam):
    if kind == "B":
        return (w, w - k * (1 + lam * w)), (w + k * (1 - lam * w), w + d)
    return (w + d, w + k * (1 + lam * w)), (w - k * (1 - lam * w), w)


def gap(kind, w, d, k, lam):
    """d - lam (first flux - second flux); (B) and (C) say that it is >= 0."""
    one, two = faces(kind, w, d, k, lam)
    return d - lam * (flux(*one) - flux(*two))


def allowed(w, d, k, lam):
    return -1 <= w and 0 <= d and w + d <= 1 and 0 <= lam <= 1 and 0 <= k and (1 + lam) * k <= min(d, w + 1)


# polynomials in (w, d, k, lam): {exponents: coefficient}

class Poly:
    def __init__(self, terms):
        self.terms = {e: Q(c) for e, c in terms.items() if c}

    def __add__(self, o):
        out = dict(self.terms)
        for e, c in poly(o).terms.items():
            out[e] = out.get(e, 0) + c
        return Poly(out)
    __radd__ = __add__

    def __neg__(self):
        return Poly({e: -c for e, c in self.terms.items()})

    def __sub__(self, o):
        return self + -poly(o)

    def __rsub__(self, o):
        return poly(o) - self

    def __mul__(self, o):
        out = {}
        for (e, c), (f, g) in itertools.product(self.terms.items(), poly(o).terms.items()):
            n = tuple(i + j for i, j in zip(e, f))
            out[n] = out.get(n, 0) + c * g
        return Poly(out)
    __rmul__ = __mul__

    def __truediv__(self, n):
        return self * (1 / Q(n))


def poly(x):
    return x if isinstance(x, Poly) else Poly({(0, 0, 0, 0): x})


VARIABLES = tuple(Poly({tuple(int(i == j) for i in range(4)): 1}) for j in range(4))


# The cases. `sizes` are the values of the two maxima there, `formula` is E = first flux - second flux as the note writes it.
# a and c are the distances of the faces R and L from w, x = lam w; where w < 0 the note uses v = -w.

def parts(w, d, k, lam):
    return k * (1 - lam * w), k * (1 + lam * w), lam * w, -w


def b1(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return k * k * x + d * d / 4 - a * w - a * d / 2


def b2(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return 3 * c * c / 4 - a * a / 4 + d * d / 4 - a * d / 2 - 2 * k * w


def b3(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return 3 * c * c / 4 - a * a / 4 + d * d / 4 - a * d / 2 + 2 * k * v


def b4(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return 3 * c * c / 4 + c * v + (a * a - d * d) / 4 + d * v - a * d / 2


def c1(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return w * d + 3 * d * d / 4 + k * w * (1 - x) + k * k * x - c * d / 2


def c2(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return w * d + 3 * d * d / 4 + k * k * x + a * a / 2 - c * d / 2


def c3(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return 3 * d * d / 4 - d * v - lam * k * k * v + a * a / 2 - c * d / 2


def c4(w, d, k, lam):
    a, c, x, v = parts(w, d, k, lam)
    return d * d / 4 - k * v * (1 - lam * v) - lam * k * k * v + (a * a + c * c) / 2 - c * d / 2


CASES = {  # name: (inequality, sign of w, sizes of the two maxima as functions of the faces, formula)
    "B1": ("B", 1, lambda one, two: (one[0], two[1]), b1),
    "B2": ("B", 1, lambda one, two: (-one[1], two[1]), b2),
    "B3": ("B", -1, lambda one, two: (-one[1], two[1]), b3),
    "B4": ("B", -1, lambda one, two: (-one[1], -two[0]), b4),
    "C1": ("C", 1, lambda one, two: (one[0], two[1]), c1),
    "C2": ("C", 1, lambda one, two: (one[0], -two[0]), c2),
    "C3": ("C", -1, lambda one, two: (one[0], -two[0]), c3),
    "C4": ("C", -1, lambda one, two: (-one[1], -two[0]), c4),
}


def identity(name):
    """The formula of the case equals E, as polynomials in w, d, k, lam."""
    kind, _, sizes, formula = CASES[name]
    one, two = faces(kind, *VARIABLES)
    big, small = sizes(one, two)
    first = (one[0] * one[0] + one[1] * one[1]) / 4 - big * (one[1] - one[0]) / 2
    second = (two[0] * two[0] + two[1] * two[1]) / 4 - small * (two[1] - two[0]) / 2
    return not (first - second - formula(*VARIABLES)).terms


def in_case(name, w, d, k, lam):
    """The two sizes are the two maxima here."""
    kind, sign, sizes, _ = CASES[name]
    one, two = faces(kind, w, d, k, lam)
    return w * sign >= 0 and sizes(one, two) == (max(map(abs, one)), max(map(abs, two)))


def steps(name, w, d, k, lam):
    """The inequalities the note writes for the case, as a list of numbers that must be >= 0. Only for d > 0."""
    a, c, x, v = parts(w, d, k, lam)
    e, lamE = 1 - w, lam * CASES[name][3](w, d, k, lam)
    out = [d - a, d - c, 1 + w - a, 1 + w - c, d / 2 - lam * k, (1 + w) / 2 - lam * k]  # (1)
    if name == "B1":
        out += [lam * k * k * x + d * d / 4 - lamE, d / 2 + d / 4 - lam * k * k * x - d * d / 4]
    if name == "B2":
        out += [3 * c * c / 4 + d * d / 4 - lamE, d * d - 3 * c * c / 4 - d * d / 4, d - d * d]
    if name == "B3":
        out += [a - c, c * c / 2 - 3 * c * c / 4 + a * a / 4, (1 - v) * d / 4 - lam * c * c / 2, (1 + v) * d / 4 - lam * d * d / 4]
        bound = v * d if 2 * v <= 1 else (1 - v) * d
        out += [bound - 2 * lam * k * v, d - bound - d / 2, d + a - 2 * v, d / 2 + bound - lamE]
    if name == "B4":
        y = lam * v
        out += [y * d + y * (1 - y) * k + 3 * lam * k * k * (1 - y)**2 / 4 - lamE, d * (1 - y) / 2 - y * (1 - y) * k,
                3 * d * (1 - y) / 8 - 3 * lam * k * k * (1 - y)**2 / 4]
    if name == "C1":
        s = k / d

        def g(t):
            return lam * c1(w, t, s * t, lam) / t if t else x + s * x * (1 - x)
        middle = g(e / 2) if e else 0
        out += [1 / (1 + lam) - s, 1 - g(Q(0)), -abs(g(e) + g(Q(0)) - 2 * middle) if e else 0]
        if e:
            bracket = w * (1 - x) + e * (lam * s * w - (1 + x) / 2)
            out += [-abs(g(e) - lam * (1 - e / 4) - lam * s * bracket), 1 - lam + lam * e / 2 - bracket, (1 + lam) / 2 - g(e)]
    if name == "C2":
        out += [c * d / 2 - k * k * x - a * a / 2, w * d + 3 * d * d / 4 - lamE, d - w * d - 3 * d * d / 4]
    if name == "C3":
        E = c3(w, d, k, lam)
        out += [d * (3 * d / 4 - v + lam * k * v) - E, d * (3 + v) / 4 - d * (3 * d / 4 - v + lam * k * v)]
    if name == "C4":
        E = c4(w, d, k, lam)
        out += [d * d / 4 + a * a / 2 - E, d * (3 - v) / 4 - d * d / 4 - a * a / 2]
    return out + [d - lamE]


# points

EDGE = Q(1, 10**6)


def grid(n=12):
    """All allowed points of a grid with n + 1 values of each variable, plus values next to the edges."""
    unit = sorted({Q(i, n) for i in range(n + 1)} | {EDGE, 1 - EDGE})
    for lam, p, q, s in itertools.product(unit, repeat=4):
        w = 2 * p - 1
        d = q * (1 - w)
        yield w, d, s * min(d, w + 1) / (1 + lam), lam


def ties(n=24):
    """Allowed points where the two arguments of a max have the same size, or where a face is sonic (value 0)."""
    unit = [Q(i, n) for i in range(n + 1)] + [EDGE, 1 - EDGE]
    for lam, p, q in itertools.product(unit, repeat=3):
        w = 2 * p - 1
        d = q * (1 - w)
        for side, move in ((1 - lam * w, w), (1 + lam * w, w), (1 - lam * w, -w), (1 + lam * w, -w),
                           (1 - lam * w, 2 * w), (1 + lam * w, 2 * w), (1 - lam * w, -2 * w), (1 + lam * w, -2 * w),
                           (1 - lam * w, 2 * w + d), (1 + lam * w, 2 * w + d), (1 - lam * w, -2 * w - d), (1 + lam * w, -2 * w - d)):
            if side > 0 and allowed(w, d, move / side, lam):
                yield w, d, move / side, lam


def attack(points):
    """(count, failures of (B) or (C), smallest gap/(M - w) of each)."""
    count, bad, least = 0, [], {"B": Q(1), "C": Q(1)}
    for z in points:
        assert allowed(*z)
        count += 1
        for kind in "BC":
            value = gap(kind, *z)
            if value < 0:
                bad.append((kind, z))
            if z[1]:
                least[kind] = min(least[kind], value / z[1])
    return count, bad, least


def chain(points):
    """Points per case, and the failures of the written inequalities."""
    count, bad = dict.fromkeys(CASES, 0), []
    for z in points:
        if not z[1]:
            continue
        found = {"B": 0, "C": 0}
        for name in CASES:
            if in_case(name, *z):
                count[name] += 1
                found[CASES[name][0]] += 1
                if min(steps(name, *z)) < 0:
                    bad.append((name, z))
        if not all(found.values()):
            bad.append(("no case", z))
    return count, bad


def scan(n, seed=SEED):
    """Smallest gap/(M - w) of (B) and (C) on n random points in binary64. A third of the values of each variable is near an edge."""
    rng = np.random.default_rng(seed)

    def unit():
        u, side = rng.random(n), rng.random(n)
        near = 10.0**(-6 * rng.random(n))
        return np.where(side < 1 / 6, near, np.where(side < 1 / 3, 1 - near, u))
    lam, w, s = unit(), 2 * unit() - 1, unit()
    d = np.maximum(unit() * (1 - w), 1e-12)
    k = s * np.minimum(d, w + 1) / (1 + lam)

    def f(a, b):
        return (a * a + b * b) / 4 - np.maximum(abs(a), abs(b)) * (b - a) / 2
    keep = d > 1e-7  # below that, rounding error/d is not small
    out = {}
    for kind in "BC":
        one, two = faces(kind, w, d, k, lam)
        out[kind] = float((1 - lam * (f(*one) - f(*two)) / d)[keep].min())
    return int(keep.sum()), out


# the full scheme

THETAS = (Q(1), Q(5, 4), Q(3, 2), Q(7, 4), Q(2))


def scheme(n, seed=SEED):
    """Runs the full scheme at 1, 1/2 and 0.99 times the limit on random rational data. (updates, updates outside the three-cell range)."""
    rng, bad = random.Random(seed), []
    for i in range(n):
        theta = THETAS[i % 4]
        size = rng.choice((8, 1000))
        w = [Q(rng.randint(-size, size), size) for _ in range(5)]
        if i % 3 == 0:
            w.sort(reverse=i % 2 == 0)
        if i % 5 == 0:  # squeezed towards 1 or -1
            sign, shrink = rng.choice((-1, 1)), Q(1, rng.choice((10, 1000)))
            w = [sign * (1 - shrink * (1 - v)) for v in w]
        lam = limit(theta) * rng.choice((1, Q(1, 2), Q(99, 100)))
        if not min(w[1:4]) <= update(w, theta, lam) <= max(w[1:4]):
            bad.append((theta, lam, w))
    return n, bad


def witness(theta, e):
    return [Q(1), Q(1), Q(1), 1 - e, 1 - 2 * theta * e]


def best_e(theta, lam):
    """The e with the largest overshoot of this family, and that overshoot, theta^2 (lam - limit)^4/(256 lam)."""
    over = lam - limit(theta)
    return over / (2 * lam), theta**2 * over**4 / (256 * lam)


def tight(lam, e, t):
    """gap/(M - w) of (C) at w = 1 - e, M - w = t e, k as large as allowed; tends to (1 - lam)/(1 + lam) as e -> 0."""
    return gap("C", 1 - e, t * e, t * e / (1 + lam), lam) / (t * e)


# z3. "named": the variables are d and also the distances a, c, with their equations; "plain": M, and a, c are written out. Which one
# finishes is a matter of trial.
# goal "E": it looks for E > d, which contains lam E > d because 0 <= lam <= 1 and d >= 0; so "unsat" there is the stronger answer.
QUERIES = {"B1": ("plain", "E"), "B2": ("plain", "lam E"), "B3": ("named", "lam E"), "B4": ("plain", "lam E"),
           "C1": ("plain", "lam E"), "C2": ("plain", "E"), "C3": ("plain", "E"), "C4": ("plain", "E")}


def region(kind, sign, named):
    """Hypotheses of (B) or (C) with w = sign v, v >= 0: (d, lam, faces of the first flux, faces of the second, constraints)."""
    v, top, d, k, lam, a, c = z3.Reals("v M d k lam a c")
    w = v if sign > 0 else -v
    if named:
        top = w + d
    else:
        d = top - w
    rules = [v >= 0, v <= 1, d >= 0, top <= 1, lam >= 0, lam <= 1, k >= 0, (1 + lam) * k <= d, (1 + lam) * k <= w + 1]
    near, far = k * (1 - lam * w), k * (1 + lam * w)
    if named:
        rules += [a == near, c == far]
        near, far = a, c
    if kind == "B":
        return d, lam, (w, w - far), (w + near, top), rules
    return d, lam, (top, w + far), (w - near, w), rules


def is_max(size, pair):
    return z3.And([size >= e for z in pair for e in (z, -z)])


def ask(seconds, *constraints):
    s = z3.SolverFor("QF_NRA")
    s.set("timeout", 1000 * seconds)
    s.add(*constraints)
    return str(s.check())


def solver(name, seconds=90, factor=1):
    """z3's answer to "is there a point of this case with lam E > factor d?"; "unsat" means no."""
    kind, sign, sizes, _ = CASES[name]
    encoding, goal = QUERIES[name]
    d, lam, one, two, rules = region(kind, sign, encoding == "named")
    big, small = sizes(one, two)
    E = ((one[0] * one[0] + one[1] * one[1] - two[0] * two[0] - two[1] * two[1]) / 4
         - big * (one[1] - one[0]) / 2 + small * (two[1] - two[0]) / 2)
    return ask(seconds, *rules, is_max(big, one), is_max(small, two), (E if goal == "E" else lam * E) > factor * d)


def solver_cover(kind, sign, seconds=90):
    """Same for "is there a point of (B) or (C) with this sign of w that is in none of the cases?"."""
    _, _, one, two, rules = region(kind, sign, False)
    outside = []
    for which, side, sizes, _ in CASES.values():
        if (which, side) == (kind, sign):
            big, small = sizes(one, two)
            outside.append(z3.Not(z3.And(is_max(big, one), is_max(small, two))))
    return ask(seconds, *rules, *outside)


def show_points(label, points):
    points = list(points)
    count, bad, least = attack(points)
    print(f"attack, {label}: {count} points, {len(bad)} failures, smallest ratio B {float(least['B']):.3g} C {float(least['C']):.3g}")
    count, bad = chain(points)
    print(f"chain, {label}: {count}, {len(bad)} failures")


def show_scheme():
    count, bad = scheme(30000)
    print(f"scheme: {count} updates, {len(bad)} outside")
    for theta in THETAS:
        for over in (Q(1, 10), Q(1, 100)):
            lam = limit(theta) + over
            e, size = best_e(theta, lam)
            print(f"theta {theta}, lam = limit + {over}: overshoot {float(update(witness(theta, e), theta, lam) - 1):.3e}, "
                  f"formula {float(size):.3e}")


def show_solver(names):
    for name in names:
        start = time.time()
        answer = solver(name)
        remark = "; no answer in the time limit, which is not a failure of the hand proof" if answer == "unknown" else ""
        print(f"solver {name}: {answer} ({time.time() - start:.1f} s){remark}", flush=True)


SECTIONS = {
    "identity": lambda: print("identities:", {name: identity(name) for name in CASES}),
    "grid": lambda: show_points("grid", grid(8)),
    "ties": lambda: show_points("ties", ties(16)),
    "scan": lambda: print("scan:", scan(4_000_000)),
    "scheme": show_scheme,
    "cover": lambda: print("cover:", {(kind, sign): solver_cover(kind, sign) for kind in "BC" for sign in (1, -1)}),
    "solver": lambda: show_solver(name for name in CASES if name != "B3"),
    "solver-B3": lambda: show_solver(["B3"]),
}


if __name__ == "__main__":
    for section in sys.argv[1:] or SECTIONS:
        SECTIONS[section]()
