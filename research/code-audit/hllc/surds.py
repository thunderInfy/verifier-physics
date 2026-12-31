"""Sums of square roots: c1 sqrt(d1) + c2 sqrt(d2) + ..., the c rational, the d different whole numbers without a square factor.

The roots of such d are independent over the rationals, so the sum is 0 only if every c is 0. That decides "exactly 0" where an
enclosure (`cvalues.bounds`) never can: a = sqrt(2/3) and then a*a - 2/3. A value is {d: c} without zero entries; {} is 0.
Anything else (the root of an irrational sum, another irrational power) raises Irrational: nothing is decided.
"""
from fractions import Fraction as Q
from functools import lru_cache
from math import gcd, isqrt

from cvalues import Irrational, exact_view

TERMS, LARGEST = 32, 10**7                                       # more terms, or a larger prime factor to look for: not decided
OPS = {"<": lambda s: s < 0, "<=": lambda s: s <= 0, ">": lambda s: s > 0, ">=": lambda s: s >= 0, "==": lambda s: s == 0,
       "!=": lambda s: s != 0}


@lru_cache(100000)
def split(n):
    """(s, d) with n = s^2 d and d without a square factor."""
    s, d, k = 1, 1, 2
    while k * k <= n:
        if k * k * k > n:                                        # what is left is a prime, a square, or two different primes
            break
        if k > LARGEST:
            raise Irrational("a number too large to factor")
        while n % (k * k) == 0:
            n, s = n // (k * k), s * k
        if n % k == 0:
            n, d = n // k, d * k
        k += 1
    r = isqrt(n)
    return (s * r, d) if r * r == n else (s, d * n)


def number(x):
    return {1: Q(x)} if x else {}


def add(x, y, sign=1):
    out = dict(x)
    for d, c in y.items():
        out[d] = out.get(d, 0) + sign * c
    out = {d: c for d, c in out.items() if c}
    if len(out) > TERMS:
        raise Irrational("too many roots")
    return out


def times(x, y):
    out = {}
    for d, c in x.items():
        for e, b in y.items():
            s = gcd(d, e)                                         # no factor twice in d or in e, so none in the rest
            f = d // s * (e // s)
            out[f] = out.get(f, 0) + c * b * s
    return add({}, out)


def over(x, y):
    """x / y: both times a conjugate of y until y is rational. Each step takes a p > 1 that divides some d of y and has no
    common factor with the others, and turns the sign of the roots with p: y = a + b sqrt(p) becomes a^2 - p b^2. p need not
    be prime, so nothing is factored."""
    if not y:
        raise ZeroDivisionError
    while set(y) != {1}:
        p = next(d for d in y if d != 1)
        for d in y:
            p = p if gcd(p, d) == 1 else gcd(p, d)
        other = {d: -c if d % p == 0 else c for d, c in y.items()}
        x, y = times(x, other), times(y, other)
    return {d: c / y[1] for d, c in x.items()}


def root(x):
    if not x:
        return {}
    if set(x) != {1}:
        raise Irrational("the root of an irrational sum")
    if x[1] < 0:
        raise ValueError("the root of a negative number")
    s, d = split(x[1].numerator * x[1].denominator)
    return {d: Q(s, x[1].denominator)}


def sign(x):
    """-1, 0 or 1, by whole roots with more and more digits. It ends, since a sum with an entry is not 0."""
    if not x:
        return 0
    bits = 64
    while True:
        lo = hi = Q(0)
        for d, c in x.items():
            r = isqrt(d << 2 * bits)
            a, b = c * Q(r, 1 << bits), c * Q(r + (r * r != d << 2 * bits), 1 << bits)
            lo, hi = lo + min(a, b), hi + max(a, b)
        if lo > 0 or hi < 0:
            return 1 if lo > 0 else -1
        bits *= 2


def values(table, roots, env, val):
    """The exact view of these nodes. env: rationals. val: {node: value}, filled and used again."""
    roots = exact_view(table, roots)
    for i in table.reach(roots):
        if i in val:
            continue
        op, *a = table.nodes[i]
        if op in ("num", "var"):
            if op == "var" and a[0] not in env:
                raise Irrational(f"{a[0]} is not a rational number here")
            val[i] = number(a[0] if op == "num" else env[a[0]])
            continue
        x, y = val[a[0]], val[a[-1]]
        if op in ("+", "-"):
            val[i] = add(x, y, 1 if op == "+" else -1)
        elif op == "neg":
            val[i] = add({}, x, -1)
        elif op == "*":
            val[i] = times(x, y)
        elif op == "/":
            val[i] = over(x, y)
        elif op == "sqrt":
            val[i] = root(x)
        elif op == "fabs":
            val[i] = add({}, x, -1) if sign(x) < 0 else x
        elif op in ("fmin", "fmax"):
            val[i] = x if (sign(add(x, y, -1)) <= 0) == (op == "fmin") else y
        elif x in ({}, {1: Q(1)}):                                # a power; its exponent is positive in the exact view
            val[i] = x
        else:
            raise Irrational("a power")
    return [val[r] for r in roots]


def holds(table, conds, env, val):
    """Are these conditions true? Each is (op, a, b, ...)."""
    return all(OPS[c[0]](sign(add(*values(table, c[1:3], env, val), -1))) for c in conds)
