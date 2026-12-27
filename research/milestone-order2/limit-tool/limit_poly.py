"""Exact polynomials over the rationals and real algebraic numbers, in plain Python.

A polynomial is a list of coefficients, constant term first, without trailing zeros; [] is zero. No floats anywhere.
"""
import random
from fractions import Fraction as Fr
from itertools import combinations
from math import gcd, isqrt, lcm

MERSENNE = (127, 521, 607, 1279, 2203, 4253, 9689)  # 2^k - 1 is prime for these k


def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def add(p, q):
    if len(p) < len(q):
        p, q = q, p
    return trim([x + (q[i] if i < len(q) else 0) for i, x in enumerate(p)])


def scale(c, p):
    return trim([c * x for x in p])


def sub(p, q):
    return add(p, scale(-1, q))


def mul(*ps):
    out = [1]
    for q in ps:
        new = [0] * max(len(out) + len(q) - 1, 0)
        for i, x in enumerate(out):
            for j, y in enumerate(q):
                new[i + j] += x * y
        out = trim(new)
    return out


def power(p, n):
    return mul(*[p] * n)


def ev(p, x):
    v = 0
    for c in reversed(p):
        v = v * x + c
    return v


def deriv(p):
    return [i * c for i, c in enumerate(p)][1:]


def quo_rem(p, q):
    p, q, out = [Fr(x) for x in p], [Fr(x) for x in q], [Fr(0)] * max(len(p) - len(q) + 1, 0)
    while len(p) >= len(q):
        c, k = p[-1] / q[-1], len(p) - len(q)
        out[k] = c
        for i, x in enumerate(q):
            p[k + i] -= c * x
        p = trim(p[:-1])
    return trim(out), p


def exact_quo(p, q):
    out, rest = quo_rem(p, q)
    if rest:
        raise ArithmeticError("the division is not exact")
    return out


def poly_gcd(p, q):
    """The monic greatest common divisor."""
    while q:
        p, q = q, quo_rem(p, q)[1]
        q = primitive(q)
    return scale(1 / Fr(p[-1]), p) if p else []


def primitive(p):
    """The positive multiple with coprime integer coefficients."""
    if not p:
        return []
    p = [Fr(x) for x in p]
    m = lcm(*(x.denominator for x in p))
    ints = [int(x * m) for x in p]
    g = gcd(*ints)
    return [x // g for x in ints]


# ------------------------------------------------------------------------------------------------------ factorisation

def _mod(p, m):
    return trim([x % m for x in p])


def _rem_mod(p, q, m):
    """p mod q over the field with m elements; q is monic."""
    p = list(p)
    for k in range(len(p) - len(q), -1, -1):
        c = p[k + len(q) - 1] % m
        if c:
            for i, x in enumerate(q):
                p[k + i] -= c * x
    return _mod(p[:len(q) - 1], m)


def _quo_mod(p, q, m):
    p, out = list(p), [0] * max(len(p) - len(q) + 1, 0)
    for k in range(len(p) - len(q), -1, -1):
        out[k] = c = p[k + len(q) - 1] % m
        for i, x in enumerate(q):
            p[k + i] -= c * x
    return _mod(out, m)


def _monic(p, m):
    c = pow(p[-1], -1, m)
    return [x * c % m for x in p]


def _gcd_mod(p, q, m):
    while q:
        q = _monic(q, m)
        p, q = q, _rem_mod(p, q, m)
    return _monic(p, m) if p else []


def _pow_mod(p, e, q, m):
    out = [1]
    for bit in bin(e)[2:]:
        out = _rem_mod(mul(out, out), q, m)
        if bit == "1":
            out = _rem_mod(mul(out, p), q, m)
    return out


def _split(f, d, m, rng):
    """The factors of f, a product of irreducibles of degree d mod m."""
    if len(f) - 1 == d:
        return [f]
    while True:
        h = _mod([rng.randrange(m) for _ in range(len(f) - 1)], m)
        g = _gcd_mod(f, _mod(sub(_pow_mod(h, (m ** d - 1) // 2, f, m), [1]), m), m)
        if 1 < len(g) < len(f):
            return _split(g, d, m, rng) + _split(_quo_mod(f, g, m), d, m, rng)


def _factor_squarefree(f):
    """The irreducible factors of a primitive squarefree integer polynomial: factor modulo one prime above the size of
    every coefficient of a factor, then try the products of factors by exact division."""
    if len(f) <= 2:
        return [f] if len(f) == 2 else []
    n, lead = len(f) - 1, abs(f[-1])
    bound = 2 * lead * 2 ** n * (isqrt(sum(x * x for x in f)) + 1)
    for k in MERSENNE:
        m = 2 ** k - 1
        if m > bound and len(_gcd_mod(_mod(f, m), _mod(deriv(f), m), m)) == 1:
            break
    else:
        raise ArithmeticError("coefficients too large to factor")
    rest, local, d, x, rng = _monic(_mod(f, m), m), [], 0, [0, 1], random.Random(1)
    while len(rest) - 1 >= 2 * (d + 1):
        d += 1
        x = _pow_mod(x, m, rest, m)
        g = _gcd_mod(rest, _mod(sub(x, [0, 1]), m), m)
        if len(g) > 1:
            local += _split(g, d, m, rng)
            rest = _quo_mod(rest, g, m)
            x = _rem_mod(x, rest, m) if len(rest) > 1 else []
    if len(rest) > 1:
        local.append(rest)
    found, size = [], 1
    while 2 * size <= len(local):
        for pick in combinations(range(len(local)), size):
            g = [f[-1] % m]
            for i in pick:
                g = _mod(mul(g, local[i]), m)
            g = primitive([c - m if 2 * c > m else c for c in g])
            q, r = quo_rem(f, g)
            if not r:
                found.append(g)
                f = primitive(q)
                local = [h for i, h in enumerate(local) if i not in pick]
                break
        else:
            size += 1
    return found + [f]


def factor(p):
    """The irreducible factors over Q, primitive with positive leading coefficient, with multiplicities."""
    p = primitive(p)
    if len(p) <= 1:
        return []
    out = []
    for f in _factor_squarefree(primitive(exact_quo(p, poly_gcd(p, deriv(p))))):
        f, k = scale(-1, f) if f[-1] < 0 else f, 0
        while True:
            q, r = quo_rem(p, f)
            if r:
                break
            p, k = q, k + 1
        out.append((f, k))
    return sorted(out, key=lambda t: (len(t[0]), t[0]))


# --------------------------------------------------------------------------------------------- real algebraic numbers

def sturm(p):
    chain = [primitive(p), primitive(deriv(p))]
    while chain[-1]:
        chain.append(primitive(scale(-1, quo_rem(chain[-2], chain[-1])[1])))
    return chain[:-1]


def changes(chain, x):
    signs = [v for v in ((ev(p, x) if x is not None else p[-1]) for p in chain) if v]
    return sum((a < 0) != (b < 0) for a, b in zip(signs, signs[1:]))


def simplest_between(a, b):
    """The fraction with the smallest denominator strictly between a < b, for 0 <= a. b = None is infinity."""
    k = a.numerator // a.denominator
    if b is None or k + 1 < b:
        return Fr(k + 1)
    a, b = a - k, b - k  # now 0 <= a < b <= 1
    return k + 1 / simplest_between(1 / b, 1 / a if a else None)


class Root:
    """A real root of the irreducible polynomial `poly`, the only one in [lo, hi]. Rational: lo = hi."""

    def __init__(self, poly, lo, hi):
        self.poly, self.lo, self.hi = poly, Fr(lo), Fr(hi)

    @property
    def rational(self):
        return len(self.poly) == 2

    def refine(self, width=None):
        """Halve the interval, or go on until it is at most `width`."""
        if self.rational:
            return self
        up = ev(self.poly, self.hi) > 0
        while True:
            mid = (self.lo + self.hi) / 2
            if (ev(self.poly, mid) > 0) == up:
                self.hi = mid
            else:
                self.lo = mid
            if width is None or self.hi - self.lo <= width:
                return self

    def copy(self):
        return Root(self.poly, self.lo, self.hi)

    def __eq__(self, other):
        if self.poly != other.poly:
            return False
        if self.rational:
            return True
        lo, hi = max(self.lo, other.lo), min(self.hi, other.hi)
        if lo >= hi:
            return False
        chain = sturm(self.poly)
        return changes(chain, lo) - changes(chain, hi) == 1

    def __lt__(self, other):
        if self == other:
            return False
        a, b = self.copy(), other.copy()
        while a.hi >= b.lo and b.hi >= a.lo:
            a.refine()
            b.refine()
        return a.hi < b.lo

    def sign_of(self, p):
        """The sign of the polynomial p at this number."""
        if not quo_rem(p, self.poly)[1]:
            return 0
        x = self.copy()
        while True:
            lo, hi = bounds(p, x.lo, x.hi)
            if lo > 0 or hi < 0:
                return 1 if lo > 0 else -1
            x.refine()

    def __repr__(self):
        return f"Root({self.poly}, {self.lo}, {self.hi})"


def rational(x):
    x = Fr(x)
    return Root([-x.numerator, x.denominator], x, x)


def bounds(p, lo, hi):
    """Bounds of p on [lo, hi]."""
    a = b = Fr(0)
    for c in reversed(p):
        ends = (a * lo, a * hi, b * lo, b * hi)
        a, b = min(ends) + c, max(ends) + c
    return a, b


def roots(p, a, b):
    """The distinct roots of p in the open interval (a, b), in order, with disjoint isolating intervals inside it.
    b = None is infinity."""
    out = []
    for f, _ in factor(p):
        if len(f) == 2:
            x = Fr(-f[0], f[1])
            if a < x and (b is None or x < b):
                out.append(rational(x))
            continue
        chain = sturm(f)  # f has no rational root: no end below is a root
        top = Fr(b) if b is not None else max(Fr(a), Fr(0)) + 2 + max(abs(Fr(c, f[-1])) for c in f)
        todo = [(Fr(a), top)]
        while todo:
            lo, hi = todo.pop()
            n = changes(chain, lo) - changes(chain, hi)
            if n == 1:
                out.append(Root(f, lo, hi))
            elif n > 1:
                todo += [(lo, (lo + hi) / 2), ((lo + hi) / 2, hi)]
    for k, x in enumerate(out):
        while not x.rational and (x.lo <= a or (b is not None and x.hi >= b)):
            x.refine()
        for y in out[:k]:
            while x.hi >= y.lo and y.hi >= x.lo:
                x.refine()
                y.refine()
    return sorted(out, key=lambda x: x.lo)


# ------------------------------------------------------------------------------------------------ the field Q(theta)

def inverse_mod(p, k):
    """The inverse of p modulo the irreducible polynomial k."""
    r0, r1, s0, s1 = k, quo_rem(p, k)[1], [], [Fr(1)]
    while len(r1) > 1:
        q, r = quo_rem(r0, r1)
        r0, r1, s0, s1 = r1, r, s1, sub(s0, mul(q, s1))
    if not r1:
        raise ZeroDivisionError
    return scale(1 / Fr(r1[0]), s1)


def value_at(top, bottom, theta):
    """The number top(theta)/bottom(theta), as a Root of its own minimal polynomial."""
    if theta.rational:
        return rational(Fr(ev(top, theta.lo)) / ev(bottom, theta.lo))
    k = theta.poly
    n = len(k) - 1
    x = quo_rem(mul(top, inverse_mod(bottom, k)), k)[1]
    rows, p, j = [], [Fr(1)], 0  # rows: (pivot, vector, combination of the powers of x)
    while True:
        v, comb = p + [Fr(0)] * (n - len(p)), [Fr(0)] * j + [Fr(1)]
        for pivot, w, c in rows:
            if v[pivot]:
                t = v[pivot] / w[pivot]
                v = [a - t * b for a, b in zip(v, w)]
                comb = sub(comb, scale(t, c))
        pivot = next((i for i, a in enumerate(v) if a), None)
        if pivot is None:
            break
        rows.append((pivot, v, comb))
        p, j = quo_rem(mul(p, x), k)[1], j + 1
    m = primitive(comb)
    m = scale(-1, m) if m[-1] < 0 else m
    if len(m) == 2:
        return rational(Fr(-m[0], m[1]))
    chain, t = sturm(m), theta.copy()
    while True:
        (a, b), (c, d) = bounds(top, t.lo, t.hi), bounds(bottom, t.lo, t.hi)
        if c > 0 or d < 0:
            ends = (a / c, a / d, b / c, b / d)
            lo, hi = min(ends), max(ends)
            if changes(chain, lo) - changes(chain, hi) == 1:
                return Root(m, lo, hi)
        t.refine()
