"""Certificates that a polynomial is nonnegative or positive on an interval, in the form `Cert.check` in LimitCert.lean
reads. Nothing here is trusted: Lean checks every certificate again.
"""
from dataclasses import dataclass
from fractions import Fraction as Fr
from functools import lru_cache
from math import comb, lcm

from limit_poly import ev, exact_quo, factor, mul, power, primitive, roots, scale, simplest_between, trim

DEPTH = 60


class NoCertificate(Exception):
    """The polynomial has the wrong sign somewhere, or the search for a certificate was given up."""


@lru_cache(maxsize=4096)
def _factor(p):
    return factor(list(p))


def is_positive_form(p, s, t):
    """The numerator of p((s + t z)/(1 + z)), or of p(s + z) if t is None: constant term > 0, the others >= 0."""
    n = len(p) - 1
    if n < 0:
        return False
    out = [Fr(0)] * (n + 1)
    if t is None:
        for k, c in enumerate(p):
            for i in range(k + 1):
                out[i] += c * comb(k, i) * Fr(s) ** (k - i)
    else:
        for k, c in enumerate(p):
            if c:
                for i, x in enumerate(mul(power([Fr(s), Fr(t)], k), power([1, 1], n - k))):
                    out[i] += c * x
    return out[0] > 0 and min(out) >= 0


def middle(s, t):
    """A simple fraction in the middle half of [s, t]."""
    return simplest_between(s + (t - s) / 4, t - (t - s) / 4)


def subdivide(H, a, b):
    """The points after a that make every segment positive in the form above."""
    if a == b:
        if ev(H, a) <= 0:
            raise NoCertificate(f"not positive at {a}")
        return []
    out, start = [], a
    todo = [(a, b, 0)]
    if b is None:
        top = a
        while not is_positive_form(H, top, None):
            top = max(2 * top, Fr(1))
            if top > 2 ** 200:
                raise NoCertificate("not positive near infinity")
        todo = [(a, top, 0)] if top > a else []
    while todo:
        s, t, depth = todo.pop()
        if is_positive_form(H, s, t):
            out.append(t)
        elif depth == DEPTH:
            raise NoCertificate(f"no positive form near {start}")
        else:
            m = middle(s, t)
            todo += [(m, t, depth + 1), (s, m, depth + 1)]
    return out


@dataclass
class Plan:
    """c F = S^2 (r - a)^i (b - r)^j H for some c > 0, with H > 0 on [a, b]; b None is a ray."""
    F: list
    a: Fr
    b: Fr | None
    S: list
    i: int
    j: int
    H: list
    pts: list

    def numbers(self):
        return [self.a, *([] if self.b is None else [self.b]), *self.pts]


def plan(F, a, b, strict=False, ends=True):
    """A certificate for F >= 0 on [a, b], or raise. `strict`: F > 0 inside; without `ends` also at the ends."""
    F, a = trim(F), Fr(a)
    b = None if b is None else Fr(b)
    if not F:
        if strict:
            raise NoCertificate("zero is not positive")
        return Plan(F, a, b, [], 0, 0, [1], [b] if b is not None and b != a else [])
    S, i, j, rest = [1], 0, 0, primitive(F)
    for f, m in _factor(tuple(rest)):
        x = Fr(-f[0], f[1]) if len(f) == 2 else None
        if x is not None and x == a:
            i = m
        elif x is not None and x == b:
            j = m
        elif a != b and ((a < x and (b is None or x < b)) if x is not None else roots(f, a, b)):
            if m % 2:
                raise NoCertificate(f"a change of sign between {a} and {b}")
            S = mul(S, power(f, m // 2))
        else:
            continue
        rest = exact_quo(rest, power(f, m))
    H = primitive(scale((-1) ** j, rest))
    if a == b:
        if i and ev(H, a) < 0:  # (r - a)^(i-1) (a - r) in place of (r - a)^i
            i, j, H = i - 1, 1, scale(-1, H)
        inner = a
    else:
        inner = simplest_between(a, b)
    if ev(H, inner) <= 0:
        raise NoCertificate(f"negative at {inner}")
    if strict and (S != [1] or (not ends and (i or j))):
        raise NoCertificate("zero somewhere")
    return Plan(F, a, b, S, i, j, H, subdivide(H, a, b))


def common_denominator(*things):
    """The least common denominator of numbers and of the points of plans."""
    nums = [y for x in things for y in (x.numbers() if isinstance(x, Plan) else [Fr(x)])]
    return lcm(*(y.denominator for y in nums))


def scaled(x, w):
    y = Fr(x) * w
    if y.denominator != 1:
        raise ArithmeticError(f"{x} is not a multiple of 1/{w}")
    return y.numerator


def show(x):
    """A list of integers, an integer or a truth value as Lean text."""
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, list):
        if any(Fr(c).denominator != 1 for c in x):
            raise ArithmeticError("a coefficient is not an integer")
        return "[" + ", ".join(str(int(c)) for c in x) + "]"
    return str(x) if x >= 0 else f"({x})"


def cert(p, w):
    """The plan as a Lean term, in units of 1/w."""
    lo, hi = scaled(p.a, w), 0 if p.b is None else scaled(p.b, w)
    kappa, H = 1, p.H
    if p.F:
        product = mul(p.S, p.S, power([-lo, w], p.i), power([hi, -w], p.j), p.H)
        c = Fr(p.F[-1]) / product[-1]
        if c <= 0 or scale(c, product) != p.F:
            raise ArithmeticError("the certificate is not an identity")
        kappa, H = c.denominator, scale(c.numerator, p.H)
    pts = [scaled(x, w) for x in p.pts]
    return (f"⟨{show(p.S)}, {p.i}, {p.j}, {kappa}, {w}, {lo}, {hi}, {show(p.b is None)}, {show(pts)}, {show(H)}⟩")


def parts(A, N, a, b):
    """Plans that cover [a, b], each for N >= 0 (True) or for -A >= 0 (False)."""
    minus = scale(-1, A)

    def one(lo, hi):
        for kind, F in ((True, N), (False, minus)):
            try:
                return kind, plan(F, lo, hi)
            except NoCertificate:
                pass
        return None

    if (whole := one(a, b)) or a == b:
        if not whole:
            raise NoCertificate(f"the loss is too large at {a}")
        return [whole]
    zeros = roots(mul(A, N) if N and A else A or N, a, b)
    cuts = [a, *(simplest_between(x.hi, y.lo) for x, y in zip(zeros, zeros[1:])), b]
    out, k = [], 0
    while k < len(cuts) - 1:
        for m in range(len(cuts) - 1, k, -1):
            if part := one(cuts[k], cuts[m]):
                out.append(part)
                k = m
                break
        else:
            raise NoCertificate(f"the loss is too large between {cuts[k]} and {cuts[k + 1]}")
    return out
