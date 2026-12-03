#!/usr/bin/env python3
"""
secondmethod_limiter.py -- clean-room, exact checker for flux limiters phi(r).

Written from the mathematical specification only.  Standard library only
(fractions, itertools, math, json, argparse, dataclasses, re).  Every decision
is made with exact rational arithmetic (fractions.Fraction); floats never occur.

Usage
    python secondmethod_limiter.py input.json     -> prints one JSON line
    python secondmethod_limiter.py --selftest     -> runs the self-test table

Input JSON: {"phi": <expr>, "form": "phi"|"slope", "property": "L1"|"L2"|"L3"|"L4"}

Method (summary)
  1. Parse the JSON expression tree (strict syntax; anything else -> MALFORMED).
  2. Slope form: decide degree-1 positive homogeneity FROM THE SYNTAX, then apply
     the normalisation rule phi(r) := L(r, 1).
  3. Turn phi into a "guarded family": a finite list of branches
         (guards g_i(r) <= 0 or g_i(r) > 0,  divisors d_j(r) != 0,  value R(r))
     with all g_i, d_j, R rational functions of r with rational coefficients.
     At every real r exactly one branch is active (or none, if phi(r) is
     undefined because a divisor on the evaluated path vanishes).
  4. Every polynomial whose sign could change something (numerators and
     denominators of guards, divisors, values, and of value - bound for every
     bound of the property) is collected.  Their real roots are the cut points:
     rational roots are found exactly (rational root theorem), the remaining
     (irrational) roots are isolated in disjoint rational intervals with a Sturm
     sequence of the square-free product.
  5. Between consecutive cut points (and on the two unbounded pieces) none of
     these polynomials has a root, so every sign is constant there and is
     decided exactly at one rational sample point of the piece.  At each cut
     point the signs are decided exactly: rational point -> exact evaluation;
     irrational point -> gcd with the cut polynomial plus Sturm-refined
     isolating interval.
  6. VERIFIED lists every piece with the inequality checked; REFUTED gives an
     exact counterexample r0 with exact values.
  7. Printed decimals: box semantics.  We try exact witnesses inside the box
     (simplest rational per constant, printed value, corners); a verified
     witness gives VERIFIED.  REFUTED only if exact rational interval
     arithmetic over the WHOLE box shows a violation at some rational r0.
     Otherwise UNKNOWN.
"""

import argparse
import itertools
import json
import math
import re
from dataclasses import dataclass, field
from fractions import Fraction

F0 = Fraction(0)
F1 = Fraction(1)


class Malformed(Exception):
    """Input does not follow the expression syntax."""


class Undefined(Exception):
    """Exact evaluation hit a division by zero."""


class NoEnclosure(Exception):
    """Interval evaluation could not produce an enclosure (divisor interval contains 0)."""


class GiveUp(Exception):
    """Resource limit or internal inconsistency -> verdict UNKNOWN with the message."""


def fr(x):
    """Rational as an "n/d" string (always with the denominator)."""
    x = Fraction(x)
    return f"{x.numerator}/{x.denominator}"


def sgn(x):
    return (x > 0) - (x < 0)


# =============================================================================
# 1. Dense univariate polynomials over Q: tuple of Fractions, index = power.
#    p = (c0, c1, ..., cn) means c0 + c1 r + ... + cn r^n; zero poly = ().
# =============================================================================

def p_trim(c):
    c = [Fraction(x) for x in c]
    while c and c[-1] == 0:
        c.pop()
    return tuple(c)


def p_deg(p):
    return len(p) - 1          # deg(0) = -1


def p_add(a, b):
    n = max(len(a), len(b))
    return p_trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def p_neg(a):
    return tuple(-x for x in a)


def p_sub(a, b):
    return p_add(a, p_neg(b))


def p_scale(a, c):
    return p_trim([x * c for x in a])


def p_mul(a, b):
    # (sum a_i r^i)(sum b_j r^j) = sum_k (sum_{i+j=k} a_i b_j) r^k
    if not a or not b:
        return ()
    out = [F0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return p_trim(out)


def p_shift(a, k):
    """a(r) * r^k."""
    return p_trim([F0] * k + list(a)) if a else ()


def p_divmod(a, b):
    """Euclidean division a = q b + rem, deg rem < deg b (b != 0)."""
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    rem = list(a)
    db = p_deg(b)
    if p_deg(a) < db:
        return (), p_trim(a)
    q = [F0] * (p_deg(a) - db + 1)
    lb = b[-1]
    for i in range(p_deg(a), db - 1, -1):
        c = rem[i] / lb
        q[i - db] = c
        if c:
            for j in range(db + 1):
                rem[i - db + j] -= c * b[j]
    return p_trim(q), p_trim(rem[:db])


def p_monic(p):
    if not p:
        return ()
    return tuple(x / p[-1] for x in p)


def p_gcd(a, b):
    """Monic gcd by the Euclidean algorithm: gcd(a, b) = gcd(b, a mod b)."""
    a, b = p_trim(a), p_trim(b)
    while b:
        a, b = b, p_divmod(a, b)[1]
    return p_monic(a)


def p_deriv(p):
    # d/dr sum c_i r^i = sum i c_i r^(i-1)
    return p_trim([i * p[i] for i in range(1, len(p))])


def p_eval(p, x):
    # Horner: (((c_n) x + c_{n-1}) x + ...) x + c_0
    acc = F0
    for c in reversed(p):
        acc = acc * x + c
    return acc


def p_sqfree(p):
    """Square-free part p / gcd(p, p'), monic: same distinct roots, all simple."""
    if p_deg(p) < 1:
        return p_monic(p)
    g = p_gcd(p, p_deriv(p))
    return p_monic(p_divmod(p, g)[0])


def p_lcm(a, b):
    """lcm(a, b) = a b / gcd(a, b), monic."""
    g = p_gcd(a, b)
    return p_monic(p_divmod(p_mul(a, b), g)[0])


def p_str(p, v="r"):
    if not p:
        return "0"
    parts = []
    for i in range(len(p) - 1, -1, -1):
        c = p[i]
        if c == 0:
            continue
        mon = "" if i == 0 else (v if i == 1 else f"{v}^{i}")
        a = abs(c)
        if mon:
            term = mon if a == 1 else f"{a}*{mon}"
        else:
            term = str(a)
        parts.append(("-" if c < 0 else "+", term))
    s = ("-" if parts[0][0] == "-" else "") + parts[0][1]
    for sg, t in parts[1:]:
        s += f" {sg} {t}"
    return s


# ---------------------------- Sturm sequences --------------------------------

_STURM_CACHE = {}


def sturm(p):
    """Sturm sequence p0 = p, p1 = p', p_{k+1} = -rem(p_{k-1}, p_k).
    Each member is divided by |leading coefficient| (a positive constant, which
    does not change any sign).  For square-free p and a < b with p(a), p(b) != 0:
        #{distinct roots of p in (a, b)} = V(a) - V(b),
    V(x) = number of sign changes of (p0(x), p1(x), ...), zeros dropped."""
    if p in _STURM_CACHE:
        return _STURM_CACHE[p]
    if p_deg(p) < 1:
        seq = [p]
    else:
        seq = [p, p_deriv(p)]
        while True:
            rem = p_divmod(seq[-2], seq[-1])[1]
            if not rem:
                break
            rem = p_neg(rem)
            rem = p_scale(rem, 1 / abs(rem[-1]))
            seq.append(rem)
    _STURM_CACHE[p] = seq
    return seq


def sign_changes(seq, x):
    signs = [sgn(p_eval(q, x)) for q in seq]
    signs = [s for s in signs if s != 0]
    return sum(1 for i in range(1, len(signs)) if signs[i] != signs[i - 1])


def count_roots_open(p, a, b):
    """Distinct real roots of square-free p in (a, b), requires p(a), p(b) != 0."""
    seq = sturm(p)
    return sign_changes(seq, a) - sign_changes(seq, b)


# ------------------------ rational roots (exact) -----------------------------

DIVISOR_LIMIT = 10 ** 14


def _divisors(n):
    n = abs(n)
    if n == 0:
        return [0]
    if n > DIVISOR_LIMIT:
        raise GiveUp(f"coefficient {n} too large for the rational root search")
    small, large = [], []
    for d in range(1, math.isqrt(n) + 1):
        if n % d == 0:
            small.append(d)
            if d != n // d:
                large.append(n // d)
    return small + large[::-1]


def split_rational_roots(p):
    """Return (set of rational roots of p, cofactor of p without rational roots).
    Rational root theorem: for integer coefficients a_0..a_n with a_0 != 0, a
    rational root u/v in lowest terms has u | a_0 and v | a_n."""
    roots = set()
    p = p_trim(p)
    # r = 0 is a root iff c_0 = 0; divide by r.
    while len(p) >= 2 and p[0] == 0:
        roots.add(F0)
        p = p[1:]
    if p_deg(p) < 1:
        return roots, p
    den = 1
    for c in p:
        den = den * c.denominator // math.gcd(den, c.denominator)
    ints = [int(c * den) for c in p]
    g = 0
    for c in ints:
        g = math.gcd(g, c)
    ints = [c // g for c in ints]
    cands = set()
    for u in _divisors(ints[0]):
        for v in _divisors(ints[-1]):
            cands.add(Fraction(u, v))
            cands.add(Fraction(-u, v))
    for x in sorted(cands):
        # divide out (r - x) as long as x is a root (multiplicity)
        while p_deg(p) >= 1 and p_eval(p, x) == 0:
            roots.add(x)
            p = p_divmod(p, (-x, F1))[0]
    return roots, p


# ------------------------- algebraic cut points ------------------------------

@dataclass
class AlgPoint:
    """The unique root of square-free Q in the open interval (lo, hi);
    Q(lo) != 0, Q(hi) != 0.  'label' is a small factor of Q having this root
    (for printing).  'exact' is set if bisection ever hits the root exactly."""
    Q: tuple
    lo: Fraction
    hi: Fraction
    label: tuple = ()
    exact: object = None

    def refine(self):
        # bisection: the root lies in the half where Q changes sign
        mid = (self.lo + self.hi) / 2
        v = p_eval(self.Q, mid)
        if v == 0:
            self.exact = mid
            return
        if sgn(v) == sgn(p_eval(self.Q, self.lo)):
            self.lo = mid
        else:
            self.hi = mid


def pt_str(x):
    if isinstance(x, Fraction):
        return fr(x)
    if x.exact is not None:
        return fr(x.exact)
    return f"root of {p_str(x.label or x.Q)} in ({fr(x.lo)}, {fr(x.hi)})"


def pt_json(x):
    if isinstance(x, Fraction):
        return fr(x)
    if x.exact is not None:
        return fr(x.exact)
    return {"root_of": p_str(x.label or x.Q), "in": [fr(x.lo), fr(x.hi)]}


def alg_sign(q, c):
    """Exact sign of polynomial q at the algebraic point c.
    (a) g = gcd(q, Q): q(c) = 0 iff g has the root c, i.e. iff g has a root in
        (lo, hi) (Q has only c there and g | Q, so Sturm count of g decides).
    (b) otherwise refine (lo, hi) until q has no root in [lo, hi] (Sturm count 0,
        q(lo), q(hi) != 0); then sign q(c) = sign q(lo) by continuity."""
    if not q:
        return 0
    if p_deg(q) == 0:
        return sgn(q[0])
    if c.exact is not None:
        return sgn(p_eval(q, c.exact))
    g = p_gcd(q, c.Q)
    if p_deg(g) >= 1 and count_roots_open(g, c.lo, c.hi) >= 1:
        return 0
    qs = p_sqfree(q)
    for _ in range(100000):
        if c.exact is not None:
            return sgn(p_eval(q, c.exact))
        if p_eval(qs, c.lo) != 0 and p_eval(qs, c.hi) != 0 and count_roots_open(qs, c.lo, c.hi) == 0:
            return sgn(p_eval(q, c.lo))
        c.refine()
    raise GiveUp("sign at an algebraic point not decided within the refinement limit")


def isolate(Q):
    """Isolate all real roots of square-free Q (deg >= 1) in disjoint open
    rational intervals.  Cauchy bound: every root has |x| < B = 1 + max|q_i/q_n|,
    so Q(+-B) != 0.  Bisect, counting roots with Sturm, until each interval has
    exactly one root; split points are chosen with Q(split) != 0."""
    if p_deg(Q) < 1:
        return []
    B = 1 + max(abs(c / Q[-1]) for c in Q[:-1])
    out = []
    stack = [(-B, B)]
    steps = 0
    while stack:
        steps += 1
        if steps > 200000:
            raise GiveUp("root isolation did not finish within the step limit")
        a, b = stack.pop()
        n = count_roots_open(Q, a, b)
        if n == 0:
            continue
        if n == 1:
            out.append(AlgPoint(Q, a, b))
            continue
        m = None
        for den in itertools.count(2):
            for num in range(1, den):
                t = a + (b - a) * Fraction(num, den)
                if p_eval(Q, t) != 0:
                    m = t
                    break
            if m is not None:
                break
        stack.append((a, m))
        stack.append((m, b))
    out.sort(key=lambda c: c.lo)
    return out


def build_cuts(polys, extra_rationals):
    """All real roots of all polys (plus the given rationals), sorted, distinct.
    Returns a list of Fractions and AlgPoints and the irrational cut polynomial Q."""
    R = set(extra_rationals)
    Q = (F1,)
    factors = []
    for p in polys:
        roots, rest = split_rational_roots(p)
        R |= roots
        if p_deg(rest) >= 1:
            rest = p_sqfree(rest)
            factors.append(rest)
            Q = p_lcm(Q, rest)
    algs = isolate(Q)
    for c in algs:
        # make the closed interval [lo, hi] free of every rational cut point
        while any(c.lo <= x <= c.hi for x in R):
            c.refine()
            if c.exact is not None:
                raise GiveUp("internal: rational root left in the irrational cut polynomial")
        for f in sorted(factors, key=len):
            if p_eval(f, c.lo) != 0 and p_eval(f, c.hi) != 0 and count_roots_open(f, c.lo, c.hi) == 1:
                c.label = f
                break
    pts = sorted(list(R) + algs, key=lambda x: x if isinstance(x, Fraction) else x.lo)
    return pts, Q


# ---------------------- simplest rationals in intervals ----------------------

def simplest_open(x, y):
    """A simplest (smallest denominator) rational in the open interval (x, y), x < y.
    Continued-fraction recursion: if an integer lies in (x, y) take the smallest
    in absolute value; otherwise fl < x < y <= fl + 1 and t -> 1/(t - fl) maps
    the interval onto (1/(y-fl), 1/(x-fl))."""
    if x < 0 < y:
        return F0
    if y <= 0:
        return -simplest_open(-y, -x)
    n = math.floor(x) + 1
    if n < y:
        return Fraction(n)
    fl = math.floor(x)
    lo = 1 / (y - fl)
    if x == fl:
        return fl + 1 / Fraction(math.floor(lo) + 1)
    return fl + 1 / simplest_open(lo, 1 / (x - fl))


def simplest_closed(x, y):
    """A simplest rational in the closed interval [x, y], x <= y."""
    if x <= 0 <= y:
        return F0
    if y < 0:
        return -simplest_closed(-y, -x)
    fl = math.floor(x)
    if fl == x:
        return Fraction(x)
    if fl + 1 <= y:
        return Fraction(fl + 1)
    return fl + 1 / simplest_closed(1 / (y - fl), 1 / (x - fl))


# =============================================================================
# 2. Rational functions N/D (gcd-reduced, D monic).
# =============================================================================

RF_ZERO = ((), (F1,))


def rf(n, d=(F1,)):
    n, d = p_trim(n), p_trim(d)
    if not d:
        raise ZeroDivisionError("rational function with zero denominator")
    if not n:
        return RF_ZERO
    g = p_gcd(n, d)
    if p_deg(g) >= 1:
        n, d = p_divmod(n, g)[0], p_divmod(d, g)[0]
    lc = d[-1]
    return (p_scale(n, 1 / lc), p_scale(d, 1 / lc))


def rf_const(c):
    return rf((Fraction(c),))


RF_R = ((F0, F1), (F1,))


def rf_add(A, B):   # N1/D1 + N2/D2 = (N1 D2 + N2 D1)/(D1 D2)
    return rf(p_add(p_mul(A[0], B[1]), p_mul(B[0], A[1])), p_mul(A[1], B[1]))


def rf_neg(A):
    return (p_neg(A[0]), A[1])


def rf_sub(A, B):
    return rf_add(A, rf_neg(B))


def rf_mul(A, B):   # (N1/D1)(N2/D2) = N1 N2 / (D1 D2)
    return rf(p_mul(A[0], B[0]), p_mul(A[1], B[1]))


def rf_div(A, B):   # (N1/D1)/(N2/D2) = N1 D2 / (D1 N2), B != 0
    return rf(p_mul(A[0], B[1]), p_mul(A[1], B[0]))


def rf_is_const(A):
    return p_deg(A[0]) <= 0 and p_deg(A[1]) == 0


def rf_const_value(A):
    return (A[0][0] if A[0] else F0) / A[1][0]


def rf_recip_arg(A):
    """R(1/r) as a rational function of r (valid for r != 0):
    N(1/r) = Nrev(r)/r^n, D(1/r) = Drev(r)/r^m  =>  R(1/r) = Nrev r^m / (Drev r^n),
    where Nrev = reversed coefficient list of N (degree n), Drev likewise (m)."""
    if not A[0]:
        return RF_ZERO
    n, m = p_deg(A[0]), p_deg(A[1])
    nrev, drev = tuple(reversed(A[0])), tuple(reversed(A[1]))
    return rf(p_shift(nrev, m), p_shift(drev, n))


def rf_eval(A, x):
    d = p_eval(A[1], x)
    if d == 0:
        raise Undefined()
    return p_eval(A[0], x) / d


def rf_str(A):
    if A[1] == (F1,):
        return p_str(A[0])
    return f"({p_str(A[0])})/({p_str(A[1])})"


# =============================================================================
# 3. Expression syntax: parsing, exact evaluation, interval evaluation.
#    Internal nodes:  ('const', q) ('dec', v, half, text, idx) ('var', name)
#    ('add'|'sub'|'mul'|'div', x, y) ('neg'|'abs', x) ('min'|'max', (xs...))
#    ('if_le', left, right, then, else)
# =============================================================================

RE_RATIONAL = re.compile(r"[+-]?\d+(?:/\d+)?")
RE_DECIMAL = re.compile(r"[+-]?(?:\d+\.\d*|\.\d+)")
BINARY = ("add", "sub", "mul", "div")
MAX_DEPTH = 200


def parse_const(s, decs):
    if not isinstance(s, str):
        raise Malformed(f"const must be a string, got {type(s).__name__}")
    s = s.strip()
    if RE_RATIONAL.fullmatch(s):
        if "/" in s and int(s.split("/")[1]) == 0:
            raise Malformed(f"const {s!r} has zero denominator")
        return ("const", Fraction(s))
    if RE_DECIMAL.fullmatch(s):
        # printed decimal with d digits after the point denotes
        # [v - 5*10^-(d+1), v + 5*10^-(d+1)]
        d = len(s.split(".")[1])
        v = Fraction(s)
        half = Fraction(5, 10 ** (d + 1))
        node = ("dec", v, half, s, len(decs))
        decs.append(node)
        return node
    raise Malformed(f"const {s!r} is neither an exact rational nor a printed decimal")


def parse_expr(obj, variables, decs, depth=0):
    if depth > MAX_DEPTH:
        raise Malformed("expression nested too deeply")
    if not isinstance(obj, dict) or len(obj) != 1:
        raise Malformed(f"expression node must be an object with exactly one key: {json.dumps(obj)[:80]}")
    (key, val), = obj.items()
    if key == "const":
        return parse_const(val, decs)
    if key == "var":
        if not isinstance(val, str) or val not in variables:
            raise Malformed(f"variable {val!r} not allowed here (allowed: {sorted(variables)})")
        return ("var", val)
    if key in BINARY:
        if not isinstance(val, list) or len(val) != 2:
            raise Malformed(f"'{key}' needs a list of exactly 2 expressions")
        return (key, parse_expr(val[0], variables, decs, depth + 1),
                parse_expr(val[1], variables, decs, depth + 1))
    if key in ("neg", "abs"):
        if not isinstance(val, dict):
            raise Malformed(f"'{key}' needs a single expression")
        return (key, parse_expr(val, variables, decs, depth + 1))
    if key in ("min", "max"):
        if not isinstance(val, list) or len(val) < 2:
            raise Malformed(f"'{key}' needs a list of at least 2 expressions")
        return (key, tuple(parse_expr(v, variables, decs, depth + 1) for v in val))
    if key == "if_le":
        if not isinstance(val, list) or len(val) != 4:
            raise Malformed("'if_le' needs a list of exactly 4 expressions")
        return ("if_le",) + tuple(parse_expr(v, variables, decs, depth + 1) for v in val)
    raise Malformed(f"unknown operator {key!r}")


def children(node):
    t = node[0]
    if t in ("const", "dec", "var"):
        return ()
    if t in ("min", "max"):
        return node[1]
    return node[1:]


def rebuild(node, kids):
    t = node[0]
    if t in ("min", "max"):
        return (t, tuple(kids))
    return (t,) + tuple(kids)


def substitute(node, fn):
    """Bottom-up rewrite: leaves are passed to fn (which returns a replacement)."""
    if node[0] in ("const", "dec", "var"):
        return fn(node)
    return rebuild(node, [substitute(k, fn) for k in children(node)])


def eval_exact(node, r):
    """Exact value phi(r) (Fraction).  min/max/add/... evaluate all arguments;
    if_le evaluates only the taken branch.  Division by zero -> Undefined."""
    t = node[0]
    if t == "const":
        return node[1]
    if t == "dec":
        raise GiveUp("internal: exact evaluation of an unresolved decimal")
    if t == "var":
        return r
    if t in BINARY:
        x, y = eval_exact(node[1], r), eval_exact(node[2], r)
        if t == "add":
            return x + y
        if t == "sub":
            return x - y
        if t == "mul":
            return x * y
        if y == 0:
            raise Undefined()
        return x / y
    if t == "neg":
        return -eval_exact(node[1], r)
    if t == "abs":
        return abs(eval_exact(node[1], r))
    if t == "min":
        return min(eval_exact(k, r) for k in node[1])
    if t == "max":
        return max(eval_exact(k, r) for k in node[1])
    if t == "if_le":
        if eval_exact(node[1], r) <= eval_exact(node[2], r):
            return eval_exact(node[3], r)
        return eval_exact(node[4], r)
    raise GiveUp(f"internal: unknown node {t}")


def eval_box(node, r):
    """Exact rational interval enclosure [lo, hi] of phi(r) over ALL choices of
    the decimal constants in their intervals (each leaf independently)."""
    t = node[0]
    if t == "const":
        return (node[1], node[1])
    if t == "dec":
        return (node[1] - node[2], node[1] + node[2])
    if t == "var":
        return (r, r)
    if t in BINARY:
        a, b = eval_box(node[1], r), eval_box(node[2], r)
        if t == "add":   # [a0+b0, a1+b1]
            return (a[0] + b[0], a[1] + b[1])
        if t == "sub":   # [a0-b1, a1-b0]
            return (a[0] - b[1], a[1] - b[0])
        if t == "div":   # a * [1/b1, 1/b0], needs 0 not in b
            if b[0] <= 0 <= b[1]:
                raise NoEnclosure()
            b = (1 / b[1], 1 / b[0])
        prods = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
        return (min(prods), max(prods))
    if t == "neg":
        a = eval_box(node[1], r)
        return (-a[1], -a[0])
    if t == "abs":
        a = eval_box(node[1], r)
        if a[0] >= 0:
            return a
        if a[1] <= 0:
            return (-a[1], -a[0])
        return (F0, max(-a[0], a[1]))
    if t in ("min", "max"):
        ivs = [eval_box(k, r) for k in node[1]]
        f = min if t == "min" else max
        return (f(i[0] for i in ivs), f(i[1] for i in ivs))
    if t == "if_le":
        left, right = eval_box(node[1], r), eval_box(node[2], r)
        d = (left[0] - right[1], left[1] - right[0])    # enclosure of left - right
        if d[1] <= 0:
            return eval_box(node[3], r)
        if d[0] > 0:
            return eval_box(node[4], r)
        a, b = eval_box(node[3], r), eval_box(node[4], r)
        return (min(a[0], b[0]), max(a[1], b[1]))
    raise GiveUp(f"internal: unknown node {t}")


# =============================================================================
# 4. Slope form: degree-1 positive homogeneity decided from the syntax.
#
#    Rule implemented (each node gets a degree k, meaning f(t a, t b) = t^k f(a, b)
#    for all t > 0 wherever f is defined):
#      a, b                     : degree 1
#      nonzero constant, decimal: degree 0      (c = t^0 c)
#      the exact constant 0     : ANY degree    (0 = t^k 0 for every k)
#      add/sub/min/max          : all arguments of one common degree k -> k
#                                 (t^k x + t^k y = t^k (x + y); min/max commute
#                                  with multiplication by t^k > 0)
#      neg, abs                 : degree of the argument (|t^k x| = t^k |x|)
#      mul                      : k1 + k2           (ANY if a factor is ANY)
#      div                      : k1 - k2           (refused if divisor is ANY)
#      if_le(l, r, x, y)        : deg l = deg r = k (then l <= r iff t^k l <= t^k r),
#                                 x and y of one common degree -> that degree
#    L must come out with degree 1 (or ANY, i.e. identically 0).  Then
#    L(a, b) = b L(a/b, 1) for b > 0, so phi(r) := L(r, 1) is the limiter.
#    With this rule a nonzero constant can only meet degree-0 quantities in
#    add/min/max/comparisons and only reaches degree 1 as a multiplier (or a
#    divisor) of a degree-1 subexpression or inside a comparison -- which is the
#    constant-placement condition of the specification.  "a + 1" fails (1 vs 0).
# =============================================================================

ANY = "any"


class Refused(Exception):
    pass


def unify(degs, what):
    ks = {k for k in degs if k != ANY}
    if len(ks) > 1:
        raise Refused(f"{what} mixes degrees {sorted(ks)}")
    return ks.pop() if ks else ANY


def degree(node):
    t = node[0]
    if t == "const":
        return ANY if node[1] == 0 else 0
    if t == "dec":
        return 0
    if t == "var":
        return 1
    if t in ("add", "sub"):
        return unify([degree(node[1]), degree(node[2])], t)
    if t in ("min", "max"):
        return unify([degree(k) for k in node[1]], t)
    if t in ("neg", "abs"):
        return degree(node[1])
    if t == "mul":
        k1, k2 = degree(node[1]), degree(node[2])
        return ANY if ANY in (k1, k2) else k1 + k2
    if t == "div":
        k1, k2 = degree(node[1]), degree(node[2])
        if k2 == ANY:
            raise Refused("division by the constant 0")
        return ANY if k1 == ANY else k1 - k2
    if t == "if_le":
        unify([degree(node[1]), degree(node[2])], "if_le comparison")
        return unify([degree(node[3]), degree(node[4])], "if_le branches")
    raise Refused(f"unknown node {t}")


def normalise_slope(tree):
    """phi(r) := L(r, 1): substitute a -> r, b -> 1."""
    def leaf(n):
        if n[0] == "var":
            return ("var", "r") if n[1] == "a" else ("const", F1)
        return n
    return substitute(tree, leaf)


# =============================================================================
# 5. Guarded family: phi as finitely many branches (guards, divisors, value).
# =============================================================================

@dataclass(frozen=True)
class Branch:
    guards: tuple     # ((R, 'le'), ...) meaning R(r) <= 0 ; ((R, 'gt'), ...) meaning R(r) > 0
    domain: tuple     # (R, ...) each must be != 0 (divisors on the evaluated path)
    value: tuple      # rational function R(r) (placeholder 0 if a divisor is identically 0)


BRANCH_CAP = 60000


def mk_branch(guards, domain, value):
    """Normalise; returns None if the guards are contradictory."""
    gs, seen = [], set()
    for R, k in guards:
        if rf_is_const(R):
            c = rf_const_value(R)
            if not (c <= 0 if k == "le" else c > 0):
                return None           # constant guard false -> branch impossible
            continue                  # constant guard true -> drop it
        if (R, k) in seen:
            continue
        if (R, "gt" if k == "le" else "le") in seen:
            return None               # R <= 0 and R > 0 together
        seen.add((R, k))
        gs.append((R, k))
    ds = []
    for R in domain:
        if rf_is_const(R) and R[0]:
            continue                  # nonzero constant divisor: always fine
        if R not in ds:
            ds.append(R)
    return Branch(tuple(gs), tuple(ds), value)


def _collect(out, br):
    if br is not None:
        out[br] = None
        if len(out) > BRANCH_CAP:
            raise GiveUp(f"more than {BRANCH_CAP} branches; expression too large")


def _combine2(A, B, op):
    out = {}
    for a in A:
        for b in B:
            g, d = a.guards + b.guards, a.domain + b.domain
            if op == "add":
                _collect(out, mk_branch(g, d, rf_add(a.value, b.value)))
            elif op == "sub":
                _collect(out, mk_branch(g, d, rf_sub(a.value, b.value)))
            elif op == "mul":
                _collect(out, mk_branch(g, d, rf_mul(a.value, b.value)))
            elif op == "div":
                # value a/b; the divisor b.value joins the domain (must be != 0)
                v = RF_ZERO if not b.value[0] else rf_div(a.value, b.value)
                _collect(out, mk_branch(g, d + (b.value,), v))
            elif op in ("min", "max"):
                # min(x, y) = x where x - y <= 0, y where x - y > 0
                # max(x, y) = y where x - y <= 0, x where x - y > 0
                diff = rf_sub(a.value, b.value)
                le_val, gt_val = (a.value, b.value) if op == "min" else (b.value, a.value)
                _collect(out, mk_branch(g + ((diff, "le"),), d, le_val))
                _collect(out, mk_branch(g + ((diff, "gt"),), d, gt_val))
    return list(out)


def family(node):
    t = node[0]
    if t == "const":
        return [Branch((), (), rf_const(node[1]))]
    if t == "var":
        return [Branch((), (), RF_R)]
    if t == "dec":
        raise GiveUp("internal: decimal left in exact family")
    if t in BINARY:
        return _combine2(family(node[1]), family(node[2]), t)
    if t == "neg":
        return [Branch(b.guards, b.domain, rf_neg(b.value)) for b in family(node[1])]
    if t == "abs":
        # |x| = x where -x <= 0 ; -x where -x > 0
        out = {}
        for b in family(node[1]):
            m = rf_neg(b.value)
            _collect(out, mk_branch(b.guards + ((m, "le"),), b.domain, b.value))
            _collect(out, mk_branch(b.guards + ((m, "gt"),), b.domain, m))
        return list(out)
    if t in ("min", "max"):
        # min(x1, ..., xn) = min(min(x1, ..., x_{n-1}), xn)
        acc = family(node[1][0])
        for k in node[1][1:]:
            acc = _combine2(acc, family(k), t)
        return acc
    if t == "if_le":
        # if_le(l, r, x, y) = x where l - r <= 0, y where l - r > 0 (only taken branch evaluated)
        L, Rr, X, Y = (family(k) for k in node[1:])
        out = {}
        for bl in L:
            for br in Rr:
                diff = rf_sub(bl.value, br.value)
                g0, d0 = bl.guards + br.guards, bl.domain + br.domain
                for bx in X:
                    _collect(out, mk_branch(g0 + bx.guards + ((diff, "le"),), d0 + bx.domain, bx.value))
                for by in Y:
                    _collect(out, mk_branch(g0 + by.guards + ((diff, "gt"),), d0 + by.domain, by.value))
        return list(out)
    raise GiveUp(f"internal: unknown node {t}")


def l3_family(fam):
    """Family of G(r) = r*phi(1/r) - phi(r) on r > 0 (phi(1/r) = phi(r)/r  <=>  G = 0).
    phi(1/r) branches: every guard, divisor and value R(r) replaced by R(1/r)."""
    inv = []
    for b in fam:
        nb = mk_branch(tuple((rf_recip_arg(R), k) for R, k in b.guards),
                       tuple(rf_recip_arg(R) for R in b.domain), rf_recip_arg(b.value))
        if nb is not None:
            inv.append(nb)
    out = {}
    for b1 in inv:
        for b2 in fam:
            v = rf_sub(rf_mul(RF_R, b1.value), b2.value)
            _collect(out, mk_branch(b1.guards + b2.guards, b1.domain + b2.domain, v))
    return list(out)


# =============================================================================
# 6. Properties as lists of requirements  F(r) = phi(r) - h(r)  REL  0  on a region.
# =============================================================================

@dataclass(frozen=True)
class Req:
    lo: object          # Fraction or None (= -inf)
    lo_closed: bool
    hi: object          # Fraction or None (= +inf)
    hi_closed: bool
    h: tuple            # bound as rational function
    rel: str            # '==0' | '<=0' | '>=0'  applied to phi - h
    text: str


TWO_R = ((F0, Fraction(2)), (F1,))
ZERO, ONE, TWO = rf_const(0), rf_const(1), rf_const(2)

REQS = {
    # L1: phi = 0 (r <= 0);  phi >= 0, phi <= 2r, phi <= 2 (r > 0)   [min(2r,2) split]
    "L1": [Req(None, False, F0, True, ZERO, "==0", "phi(r) = 0 for r <= 0"),
           Req(F0, False, None, False, ZERO, ">=0", "phi(r) >= 0 for r > 0"),
           Req(F0, False, None, False, TWO_R, "<=0", "phi(r) <= 2r for r > 0"),
           Req(F0, False, None, False, TWO, "<=0", "phi(r) <= 2 for r > 0")],
    # L3: r phi(1/r) - phi(r) = 0 for r > 0 (family built by l3_family)
    "L3": [Req(F0, False, None, False, ZERO, "==0",
               "r*phi(1/r) - phi(r) = 0 for r > 0  (<=> phi(1/r) = phi(r)/r)")],
    # L4: phi = 0 (r <= 0); r <= phi <= min(2r,1) on (0,1]; 1 <= phi <= min(r,2) on [1,inf)
    "L4": [Req(None, False, F0, True, ZERO, "==0", "phi(r) = 0 for r <= 0"),
           Req(F0, False, F1, True, RF_R, ">=0", "phi(r) >= r for 0 < r <= 1"),
           Req(F0, False, F1, True, TWO_R, "<=0", "phi(r) <= 2r for 0 < r <= 1"),
           Req(F0, False, F1, True, ONE, "<=0", "phi(r) <= 1 for 0 < r <= 1"),
           Req(F1, True, None, False, ONE, ">=0", "phi(r) >= 1 for r >= 1"),
           Req(F1, True, None, False, RF_R, "<=0", "phi(r) <= r for r >= 1"),
           Req(F1, True, None, False, TWO, "<=0", "phi(r) <= 2 for r >= 1")],
    "L2": [Req(F1, True, F1, True, ONE, "==0", "phi(1) = 1")],
}


def cmp_pt(x, e):
    """sign(x - e) for a cut point / sample x and a rational e that is a cut point."""
    if isinstance(x, Fraction):
        return sgn(x - e)
    if x.exact is not None:
        return sgn(x.exact - e)
    if x.hi < e:
        return -1
    if x.lo > e:
        return 1
    raise GiveUp("internal: region endpoint inside an isolating interval")


def in_region(q, x):
    if q.lo is not None:
        c = cmp_pt(x, q.lo)
        if c < 0 or (c == 0 and not q.lo_closed):
            return False
    if q.hi is not None:
        c = cmp_pt(x, q.hi)
        if c > 0 or (c == 0 and not q.hi_closed):
            return False
    return True


def rel_holds(s, rel):
    return s == 0 if rel == "==0" else (s <= 0 if rel == "<=0" else s >= 0)


# =============================================================================
# 7. Exact decision for an exact (decimal-free) phi.
# =============================================================================

@dataclass
class Cell:
    kind: str                  # 'open' or 'point'
    desc: str
    sample: object = None      # Fraction (open pieces)
    point: object = None       # Fraction or AlgPoint (cut points)
    cache: dict = field(default_factory=dict)

    def where(self):
        return self.sample if self.kind == "open" else self.point

    def psign(self, p):
        """Exact sign of polynomial p on this cell (constant on open cells)."""
        if p in self.cache:
            return self.cache[p]
        x = self.where()
        s = sgn(p_eval(p, x)) if isinstance(x, Fraction) else alg_sign(p, x)
        self.cache[p] = s
        return s


def make_cells(pts):
    """(-inf, p0), {p0}, (p0, p1), {p1}, ..., {pn}, (pn, +inf) with a rational
    sample strictly inside each open piece (simplest rational of the gap)."""
    lo = lambda x: x if isinstance(x, Fraction) else x.lo
    hi = lambda x: x if isinstance(x, Fraction) else x.hi
    if not pts:
        return [Cell("open", "(-inf, +inf)", sample=F0)]
    cells = [Cell("open", f"(-inf, {pt_str(pts[0])})", sample=Fraction(math.ceil(lo(pts[0])) - 1))]
    for i, p in enumerate(pts):
        cells.append(Cell("point", "{" + pt_str(p) + "}", point=p))
        if i + 1 < len(pts):
            a, b = hi(p), lo(pts[i + 1])
            s = simplest_open(a, b) if a < b else a     # a == b only between two irrational intervals
            cells.append(Cell("open", f"({pt_str(p)}, {pt_str(pts[i + 1])})", sample=s))
    cells.append(Cell("open", f"({pt_str(pts[-1])}, +inf)", sample=Fraction(math.floor(hi(pts[-1])) + 1)))
    return cells


def rf_sign(A, cell):
    sd = cell.psign(A[1])
    if sd == 0:
        raise GiveUp("internal: denominator vanishes where the domain was declared valid")
    return cell.psign(A[0]) * sd


def active_branches(fam, cell):
    """Branches whose divisors are all nonzero and whose guards all hold at the cell."""
    hits = []
    for b in fam:
        if any(cell.psign(R[0]) == 0 or cell.psign(R[1]) == 0 for R in b.domain):
            continue
        ok = True
        for R, k in b.guards:
            s = rf_sign(R, cell)
            if (k == "le" and s > 0) or (k == "gt" and s <= 0):
                ok = False
                break
        if ok:
            hits.append(b)
    if len({b.value for b in hits}) > 1:
        raise GiveUp("internal: overlapping branches with different values")
    return hits


def _exact_or_undef(tree, x):
    try:
        return fr(eval_exact(tree, x))
    except Undefined:
        return "undefined (division by zero)"


def decide_L2(tree):
    # L2: phi(1) = 1, decided by exact evaluation of the tree at r = 1.
    try:
        v = eval_exact(tree, F1)
    except Undefined:
        return {"verdict": "REFUTED", "reason": "phi(1) is undefined (division by zero)",
                "certificate": {"r0": "1/1", "phi(r0)": "undefined"}, "_cex": [F1]}
    if v == 1:
        return {"verdict": "VERIFIED", "reason": "phi(1) = 1 exactly",
                "certificate": {"pieces": [{"piece": "{1/1}", "check": "phi(1) - 1 = 0",
                                            "phi(1)": fr(v), "how": "exact rational evaluation at r = 1"}]},
                "_cex": []}
    return {"verdict": "REFUTED", "reason": f"phi(1) = {fr(v)} != 1",
            "certificate": {"r0": "1/1", "phi(r0)": fr(v), "requirement": "phi(1) = 1",
                            "F(r0) = phi(1) - 1": fr(v - 1)}, "_cex": [F1]}


def decide_exact(tree, prop):
    """Decide property prop for an exact phi tree in the variable r."""
    if prop == "L2":
        return decide_L2(tree)
    fam = family(tree)
    label = "phi"
    if prop == "L3":
        fam = l3_family(fam)
        label = "r*phi(1/r) - phi(r)"
    reqs = REQS[prop]

    # --- cut polynomials: every numerator/denominator whose sign matters ---
    crit = set()

    def add(p):
        if p_deg(p) >= 1:
            crit.add(p_monic(p))
    for b in fam:
        for R, _ in b.guards:
            add(R[0]); add(R[1])
        for R in b.domain:
            add(R[0]); add(R[1])
        add(b.value[1])
        for q in reqs:
            add(rf_sub(b.value, q.h)[0])     # numerator of F = value - h
    pts, Q = build_cuts(sorted(crit), {F0, F1})   # 0 and 1 bound the regions
    cells = make_cells(pts)

    pieces, viol_rat, viol_alg = [], [], []
    for cell in cells:
        active = [q for q in reqs if in_region(q, cell.where())]
        if not active:
            continue
        hits = active_branches(fam, cell)
        how = ("open piece: all cut polynomials (hence N, D of every quantity below) are root-free here, "
               f"so signs are constant; evaluated exactly at sample r = {fr(cell.sample)}"
               if cell.kind == "open" else
               ("cut point: exact rational evaluation" if isinstance(cell.point, Fraction) else
                "irrational cut point: sign via gcd with cut polynomial and Sturm-refined isolating interval"))
        entry = {"piece": cell.desc, "how": how}
        if not hits:
            entry[label] = "undefined (division by zero)"
            v = {"cell": cell, "req": active[0], "undefined": True}
            (viol_rat if isinstance(cell.where(), Fraction) or cell.where().exact is not None
             else viol_alg).append(v)
            pieces.append(entry)
            continue
        b = hits[0]
        entry[label] = rf_str(b.value)
        checks = []
        for q in active:
            F = rf_sub(b.value, q.h)
            s = rf_sign(F, cell)
            ok = rel_holds(s, q.rel)
            checks.append({"requirement": q.text, "F": f"{label} - ({rf_str(q.h)})" if prop != "L3" else label,
                           "F(r)": rf_str(F), "sign": s, "holds": ok})
            if not ok:
                v = {"cell": cell, "req": q, "undefined": False, "F": F, "value": b.value}
                x = cell.where()
                (viol_rat if isinstance(x, Fraction) or x.exact is not None else viol_alg).append(v)
        entry["checks"] = checks
        pieces.append(entry)

    cut_info = {"cut_points": [pt_json(p) for p in pts],
                "irrational_cut_polynomial": p_str(Q) if p_deg(Q) >= 1 else None}
    if viol_rat:
        v = viol_rat[0]
        x = v["cell"].where()
        r0 = x if isinstance(x, Fraction) else x.exact
        cert = {"r0": fr(r0), "piece": v["cell"].desc, "requirement": v["req"].text,
                "phi(r0)": _exact_or_undef(tree, r0)}
        if prop == "L3" and r0 > 0:
            cert["phi(1/r0)"] = _exact_or_undef(tree, 1 / r0)
        if not v["undefined"]:
            cert["F(r0)"] = fr(rf_eval(v["F"], r0))
            cert["F"] = label if prop == "L3" else f"phi - ({rf_str(v['req'].h)})"
            cert["relation required"] = v["req"].rel
        cert["violations_found"] = len(viol_rat) + len(viol_alg)
        reason = (f"{v['req'].text} fails at r0 = {fr(r0)}"
                  + (" (phi undefined there)" if v["undefined"] else ""))
        return {"verdict": "REFUTED", "reason": reason, "certificate": cert,
                "_cex": [w["cell"].where() if isinstance(w["cell"].where(), Fraction) else w["cell"].where().exact
                         for w in viol_rat]}
    if viol_alg:
        # Violation only at irrational cut points (phi discontinuous there): exact
        # algebraic counterexample; no rational point of that one-point piece exists.
        v = viol_alg[0]
        return {"verdict": "REFUTED",
                "reason": f"{v['req'].text} fails at the irrational point {v['cell'].desc} "
                          "(no rational counterexample exists in that one-point piece)",
                "certificate": {"r0_algebraic": pt_json(v["cell"].point), "requirement": v["req"].text,
                                **cut_info}, "_cex": []}
    return {"verdict": "VERIFIED", "reason": f"all requirements of {prop} hold on every piece",
            "certificate": {**cut_info, "pieces": pieces}, "_cex": []}


# =============================================================================
# 8. Box semantics for printed decimals.
# =============================================================================

def box_violation(tree, prop, r0):
    """If, for EVERY choice of the decimals, prop fails at r0 (shown by an exact
    interval enclosure), return a certificate; otherwise None."""
    for q in REQS[prop]:
        if not in_region(q, r0):
            continue
        try:
            if prop == "L3":
                # enclosure of G = r0*phi(1/r0) - phi(r0) (constants treated independently: superset)
                i1, i2 = eval_box(tree, 1 / r0), eval_box(tree, r0)
                enc_phi = i2
                G = (r0 * i1[0] - i2[1], r0 * i1[1] - i2[0])
            else:
                enc_phi = eval_box(tree, r0)
                h = rf_eval(q.h, r0)
                G = (enc_phi[0] - h, enc_phi[1] - h)     # enclosure of F = phi - h
        except NoEnclosure:
            continue
        # strict violation for every point of the enclosure:
        #   '==0': 0 not in G ;  '<=0': G.lo > 0 ;  '>=0': G.hi < 0
        bad = ((q.rel == "==0" and (G[0] > 0 or G[1] < 0)) or
               (q.rel == "<=0" and G[0] > 0) or (q.rel == ">=0" and G[1] < 0))
        if bad:
            return {"r0": fr(r0), "requirement": q.text,
                    "enclosure_phi(r0)": [fr(enc_phi[0]), fr(enc_phi[1])],
                    "enclosure_F(r0)": [fr(G[0]), fr(G[1])], "relation required": q.rel,
                    "method": "exact rational interval arithmetic over the whole box"}
    return None


def decide_box(tree, prop, decs):
    if not decs:
        res = decide_exact(tree, prop)
        res["certificate"] = {"witness": "the expression itself (no decimals)", **res["certificate"]}
        return res
    ivs = [(d[1] - d[2], d[1] + d[2]) for d in decs]
    # witnesses: simplest rational per interval, printed values, then corners
    cands = [tuple(simplest_closed(a, b) for a, b in ivs), tuple(d[1] for d in decs)]
    if len(decs) <= 3:
        cands += list(itertools.product(*[(a, b) for a, b in ivs]))
    seen, tried, cex = set(), [], []
    for w in cands:
        if w in seen:
            continue
        seen.add(w)
        choice = {d[4]: w[i] for i, d in enumerate(decs)}
        exact_tree = substitute(tree, lambda n: ("const", choice[n[4]]) if n[0] == "dec" else n)
        try:
            res = decide_exact(exact_tree, prop)
        except GiveUp as e:
            tried.append({"witness": [fr(x) for x in w], "verdict": "UNKNOWN", "reason": str(e)})
            continue
        wdesc = [{"constant": d[3], "interval": [fr(a), fr(b)], "chosen": fr(x)}
                 for d, (a, b), x in zip(decs, ivs, w)]
        if res["verdict"] == "VERIFIED":
            res["reason"] = "exact witness inside the box satisfies " + prop + "; " + res["reason"]
            res["certificate"] = {"witness": wdesc, **res["certificate"]}
            return res
        tried.append({"witness": [fr(x) for x in w], "verdict": res["verdict"], "reason": res["reason"]})
        cex += [x for x in res.get("_cex", []) if x not in cex]
    for r0 in cex[:200]:
        cert = box_violation(tree, prop, r0)
        if cert:
            return {"verdict": "REFUTED",
                    "reason": f"for every choice in the box, {cert['requirement']} fails at r0 = {cert['r0']}",
                    "certificate": {**cert, "witnesses_tried": tried}, "_cex": [r0]}
    return {"verdict": "UNKNOWN",
            "reason": "no exact witness in the box satisfies the property, and no counterexample "
                      "valid for the whole box was found",
            "certificate": {"witnesses_tried": tried}, "_cex": []}


# =============================================================================
# 9. Top level.
# =============================================================================

def run(obj):
    out = {"verdict": None, "property": None, "normalised": False, "reason": "", "certificate": {}}
    try:
        if not isinstance(obj, dict):
            raise Malformed("input must be a JSON object")
        for k in ("phi", "form", "property"):
            if k not in obj:
                raise Malformed(f"missing key {k!r}")
        prop, form = obj["property"], obj["form"]
        out["property"] = prop if isinstance(prop, str) else None
        if prop not in ("L1", "L2", "L3", "L4"):
            raise Malformed(f"unknown property {prop!r}")
        if form not in ("phi", "slope"):
            raise Malformed(f"unknown form {form!r}")
        decs = []
        tree = parse_expr(obj["phi"], {"r"} if form == "phi" else {"a", "b"}, decs)
    except Malformed as e:
        out.update(verdict="MALFORMED", reason=str(e))
        return out
    cert_pre = {}
    if form == "slope":
        try:
            k = degree(tree)
            if k not in (1, ANY):
                raise Refused(f"L has syntactic degree {k}, not 1")
        except Refused as e:
            out.update(verdict="UNKNOWN",
                       reason=f"normalisation refused: not degree-1 homogeneous by syntax ({e})")
            return out
        tree = normalise_slope(tree)
        out["normalised"] = True
        cert_pre["normalisation"] = ("applied: phi(r) := L(r, 1); L is positively homogeneous of degree 1 "
                                     "by the syntactic degree rule")
    try:
        res = decide_box(tree, prop, decs)
    except GiveUp as e:
        out.update(verdict="UNKNOWN", reason=str(e), certificate=cert_pre)
        return out
    except RecursionError:
        out.update(verdict="UNKNOWN", reason="expression too deep", certificate=cert_pre)
        return out
    out.update(verdict=res["verdict"], reason=res["reason"], certificate={**cert_pre, **res["certificate"]})
    return out


# =============================================================================
# 10. Self-test.  Expected verdicts derived by hand from the definitions.
# =============================================================================

def C(s): return {"const": s}
def V(n): return {"var": n}
def ADD(x, y): return {"add": [x, y]}
def SUB(x, y): return {"sub": [x, y]}
def MUL(x, y): return {"mul": [x, y]}
def DIV(x, y): return {"div": [x, y]}
def NEG(x): return {"neg": x}
def ABS(x): return {"abs": x}
def MIN(*xs): return {"min": list(xs)}
def MAX(*xs): return {"max": list(xs)}
def IFLE(l, r, t, e): return {"if_le": [l, r, t, e]}


R_ = V("r")
TWO_R_ = MUL(C("2"), R_)

MINMOD = MAX(C("0"), MIN(C("1"), R_))
SUPERBEE = MAX(C("0"), MIN(TWO_R_, C("1")), MIN(R_, C("2")))
MC = MAX(C("0"), MIN(TWO_R_, DIV(ADD(C("1"), R_), C("2")), C("2")))
VANLEER = DIV(ADD(R_, ABS(R_)), ADD(C("1"), ABS(R_)))
VANALBADA = DIV(ADD(MUL(R_, R_), R_), ADD(MUL(R_, R_), C("1")))
KOREN = MAX(C("0"), MIN(TWO_R_, DIV(ADD(C("1"), TWO_R_), C("3")), C("2")))
SUPERBEE3 = MAX(C("0"), MIN(MUL(C("3"), R_), C("1")), MIN(R_, C("2")))
MINMOD910 = MAX(C("0"), MIN(C("9/10"), R_))
MC_DEC = MAX(C("0"), MIN(TWO_R_, MUL(ADD(C("1"), R_), C("0.50")), C("2")))
MINMOD_DEC090 = MAX(C("0"), MIN(C("0.90"), R_))
MINMOD_DEC104 = MAX(C("0"), MIN(C("1.04"), R_))
# irrational cut points 2 -+ sqrt(3), +-sqrt(3): phi = max(0, min(2r, 2, (r^2+1)/2))
QUAD = MAX(C("0"), MIN(TWO_R_, C("2"), DIV(ADD(MUL(R_, R_), C("1")), C("2"))))

A_, B_ = V("a"), V("b")
# minmod slope limiter: 0 if a b < 0, else the argument of smaller modulus
MINMOD_SLOPE = IFLE(C("0"), MUL(A_, B_), IFLE(ABS(A_), ABS(B_), A_, B_), C("0"))
# MC slope limiter: 0 if a b <= 0; else sign(a) min(2|a|, |a+b|/2, 2|b|), written as
# min(2a, (a+b)/2, 2b) when a > 0 (then b > 0) and max(2a, (a+b)/2, 2b) when a < 0.
MC_SLOPE = IFLE(MUL(A_, B_), C("0"), C("0"),
                IFLE(C("0"), A_,
                     MIN(MUL(C("2"), A_), DIV(ADD(A_, B_), C("2")), MUL(C("2"), B_)),
                     MAX(MUL(C("2"), A_), DIV(ADD(A_, B_), C("2")), MUL(C("2"), B_))))
NONHOM_SLOPE = ADD(A_, C("1"))

V_, R4, U_ = "VERIFIED", "REFUTED", "UNKNOWN"

SELFTEST = [
    # minmod phi = max(0, min(1, r)):  r <= 0 -> 0;  0<r<=1 -> r;  r>1 -> 1.
    # L1: r <= min(2r,2) on (0,1], 1 <= 2 on r>1                         -> VERIFIED
    # L2: phi(1) = min(1,1) = 1                                          -> VERIFIED
    # L3: r<=1: phi(r)/r = 1 = phi(1/r) (1/r>=1); r>=1: phi(1/r) = 1/r = 1/r -> VERIFIED
    # L4: (0,1]: r <= r <= min(2r,1); [1,inf): 1 <= 1 <= min(r,2)        -> VERIFIED
    ("minmod", MINMOD, "phi", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    # superbee: 0 (r<=0), 2r (0,1/2], 1 [1/2,1], r [1,2], 2 (r>=2).
    # L1: 2r<=min(2r,2); 1<=2r for r>=1/2; r<=min(2r,2) on [1,2]; 2<=2  -> VERIFIED
    # L2: max(0,1,1) = 1                                                 -> VERIFIED
    # L3: r<=1/2: phi(1/r)=2=2r/r; 1/2<=r<=1: phi(1/r)=1/r=1/r; symmetric -> VERIFIED
    # L4: (0,1/2]: r<=2r<=min(2r,1); [1/2,1]: r<=1<=min(2r,1)=1; [1,2]: 1<=r<=min(r,2);
    #     r>=2: 1<=2<=2                                                  -> VERIFIED
    ("superbee", SUPERBEE, "phi", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    # MC: phi = max(0, m), m = min(2r, (1+r)/2, 2); r<=0 -> m<=2r<=0 -> 0.
    # L1: r>0: 0 < m <= min(2r,2)                                        -> VERIFIED
    # L2: min(2, 1, 2) = 1                                               -> VERIFIED
    # L3: phi(1/r) = min(2/r, (1+1/r)/2, 2) = (1/r) min(2, (r+1)/2, 2r) = phi(r)/r -> VERIFIED
    # L4: (0,1]: m >= r since 2r>=r, (1+r)/2>=r, 2>=r; m <= (1+r)/2 <= 1, m <= 2r.
    #     [1,inf): m >= 1 since 2r>=2, (1+r)/2>=1; m <= (1+r)/2 <= r, m <= 2  -> VERIFIED
    ("MC", MC, "phi", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    # van Leer: r<=0: (r - r)/(1 - r) = 0; r>0: 2r/(1+r).
    # L1: 0 <= 2r/(1+r) <= 2r (1+r>=1) and < 2                           -> VERIFIED
    # L2: 2/2 = 1                                                        -> VERIFIED
    # L3: phi(1/r) = (2/r)/(1+1/r) = 2/(1+r) = phi(r)/r                  -> VERIFIED
    # L4: (0,1]: r <= 2r/(1+r) <=> r <= 1; 2r/(1+r) <= 1 <=> r <= 1; <= 2r.
    #     [1,inf): >= 1 <=> r >= 1; <= r <=> 2 <= 1+r; <= 2               -> VERIFIED
    ("van Leer", VANLEER, "phi", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    # van Albada (r^2+r)/(r^2+1): at r = -1/2 value (1/4-1/2)/(5/4) = -1/5 != 0,
    # so "phi = 0 for r <= 0" fails (negative on (-1,0), positive for r < -1).
    # L1: REFUTED.  L2: 2/2 = 1 VERIFIED.
    # L3: phi(1/r) = (1/r^2+1/r)/(1/r^2+1) = (1+r)/(1+r^2) = phi(r)/r     -> VERIFIED
    # L4: REFUTED by the same negative r (r>0 part would hold).
    ("van Albada", VANALBADA, "phi", {"L1": R4, "L2": V_, "L3": V_, "L4": R4}),
    # Koren: m = min(2r, (1+2r)/3, 2), phi = max(0, m).
    # L1: as MC                                                          -> VERIFIED
    # L2: min(2, 1, 2) = 1                                               -> VERIFIED
    # L3: r = 1/2: phi(1/2) = min(1, 2/3, 2) = 2/3, phi(2) = min(4, 5/3, 2) = 5/3,
    #     r phi(1/r) = 5/6 != 2/3                                        -> REFUTED
    # L4: (0,1]: 2r>=r, (1+2r)/3>=r <=> r<=1, 2>=r; (1+2r)/3 <= 1 <=> r <= 1.
    #     [1,inf): (1+2r)/3 >= 1, 2r >= 2, 2 >= 1; (1+2r)/3 <= r <=> r >= 1 -> VERIFIED
    ("Koren", KOREN, "phi", {"L1": V_, "L2": V_, "L3": R4, "L4": V_}),
    # superbee with 3r: r = 1/4: max(0, min(3/4,1), min(1/4,2)) = 3/4 > 2r = 1/2.
    # L1: REFUTED.  L2: max(0, min(3,1), min(1,2)) = 1 VERIFIED.
    # L3: r = 1/4: phi(4) = max(0, 1, 2) = 2, r phi(1/r) = 1/2 != 3/4    -> REFUTED
    # L4: phi(1/4) = 3/4 > min(2r,1) = 1/2                               -> REFUTED
    ("superbee 3r", SUPERBEE3, "phi", {"L1": R4, "L2": V_, "L3": R4, "L4": R4}),
    # minmod with 9/10: phi = max(0, min(9/10, r)).
    # L1: r>0: phi <= r <= 2r and phi <= 9/10 <= 2                       -> VERIFIED
    # L2: phi(1) = 9/10 != 1                                             -> REFUTED
    # L3: r = 1/2: phi(2) = 9/10, r phi(1/r) = 9/20 != 1/2               -> REFUTED
    # L4: r = 1: phi = 9/10 < 1                                           -> REFUTED
    ("minmod 9/10", MINMOD910, "phi", {"L1": V_, "L2": R4, "L3": R4, "L4": R4}),
    # MC with printed decimal "0.50" in place of 1/2: box [0.495, 0.505] contains 1/2,
    # the simplest rational in it; with 1/2 it is exactly MC: all VERIFIED (witness 1/2).
    ("MC 0.50 (box)", MC_DEC, "phi", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    # minmod with "0.90": box c in [0.895, 0.905]; phi(1) = min(c, 1) = c != 1 for every c.
    # L2: REFUTED (enclosure of phi(1) is [179/200, 181/200]).
    ("minmod 0.90 (box)", MINMOD_DEC090, "phi", {"L2": R4}),
    # minmod with "1.04": c in [1.035, 1.045], phi(r) = c for r >= c, phi(1/r) = 1/r there,
    # so r phi(1/r) - phi(r) = 1 - c < 0 for every c: L3 REFUTED for the whole box.
    # L4 holds for any c >= 1 (phi = r on (0,1], min(c,r) in [1, min(r,2)] for r >= 1): VERIFIED.
    ("minmod 1.04 (box)", MINMOD_DEC104, "phi", {"L3": R4, "L4": V_}),
    # phi = max(0, min(2r, 2, (r^2+1)/2)): irrational cut points 2 -+ sqrt(3), sqrt(3).
    # L1: r <= 0: min <= 2r <= 0 -> 0;  r > 0: min > 0 and min <= 2r, <= 2  -> VERIFIED
    # L2: min(2, 2, 1) = 1                                                 -> VERIFIED
    # L3: r = 2: phi(2) = min(4, 2, 5/2) = 2; phi(1/2) = min(1, 2, 5/8) = 5/8,
    #     r phi(1/r) = 5/4 != 2                                            -> REFUTED
    # L4: r = 3/2: phi = min(3, 2, 13/8) = 13/8 > r = 3/2                  -> REFUTED
    ("quadratic (irrational cuts)", QUAD, "phi", {"L1": V_, "L2": V_, "L3": R4, "L4": R4}),
    # slope forms: normalised phi(r) = L(r, 1) equals the phi forms (asserted at 20
    # points below), so the verdicts are those of minmod and MC.
    ("minmod (slope)", MINMOD_SLOPE, "slope", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    ("MC (slope)", MC_SLOPE, "slope", {"L1": V_, "L2": V_, "L3": V_, "L4": V_}),
    # a + 1: degree(a) = 1, degree(1) = 0, add of different degrees -> refused.
    ("a + 1 (slope)", NONHOM_SLOPE, "slope", {"L1": U_, "L2": U_, "L3": U_, "L4": U_}),
]

MALFORMED_CASES = [
    ("unknown op", {"phi": {"pow": [R_, C("2")]}, "form": "phi", "property": "L1"}),
    ("var a in phi form", {"phi": V("a"), "form": "phi", "property": "L1"}),
    ("var r in slope form", {"phi": V("r"), "form": "slope", "property": "L1"}),
    ("exponent const", {"phi": C("1e3"), "form": "phi", "property": "L1"}),
    ("min of one", {"phi": {"min": [R_]}, "form": "phi", "property": "L1"}),
    ("missing property", {"phi": R_, "form": "phi"}),
    ("bad property", {"phi": R_, "form": "phi", "property": "L9"}),
    ("numeric const", {"phi": {"const": 1}, "form": "phi", "property": "L1"}),
]

POINTS20 = [Fraction(s) for s in ("-3", "-2", "-1", "-1/2", "-1/3", "0", "1/4", "1/3", "1/2", "2/3",
                                  "3/4", "1", "5/4", "3/2", "2", "5/2", "3", "7/2", "4", "10")]


def selftest():
    rows, failures = [], 0
    for name, expr, form, expected in SELFTEST:
        for prop in ("L1", "L2", "L3", "L4"):
            if prop not in expected:
                continue
            res = run({"phi": expr, "form": form, "property": prop})
            json.dumps(res)                       # certificate must be serialisable
            ok = res["verdict"] == expected[prop]
            if ok and res["verdict"] == "REFUTED":
                c = res["certificate"]
                ok = "r0" in c or "r0_algebraic" in c
            if ok and form == "slope" and expected[prop] != U_:
                ok = res["normalised"] and "normalisation" in res["certificate"]
            if ok and expected[prop] == U_ and form == "slope":
                ok = res["reason"].startswith("normalisation refused: not degree-1 homogeneous by syntax")
            failures += not ok
            rows.append((name, prop, expected[prop], res["verdict"], "ok" if ok else "FAIL",
                         res["certificate"].get("r0", "")))
    # slope normalisation equals the phi forms at 20 rational points, exactly
    for name, slope_expr, phi_expr in (("minmod", MINMOD_SLOPE, MINMOD), ("MC", MC_SLOPE, MC)):
        s_tree = normalise_slope(parse_expr(slope_expr, {"a", "b"}, []))
        p_tree = parse_expr(phi_expr, {"r"}, [])
        ok = all(eval_exact(s_tree, x) == eval_exact(p_tree, x) for x in POINTS20)
        failures += not ok
        rows.append((f"{name} slope==phi @20 pts", "-", "equal", "equal" if ok else "differ",
                     "ok" if ok else "FAIL", ""))
    for name, obj in MALFORMED_CASES:
        res = run(obj)
        ok = res["verdict"] == "MALFORMED"
        failures += not ok
        rows.append((name, obj.get("property", "-"), "MALFORMED", res["verdict"], "ok" if ok else "FAIL", ""))
    w = [max(len(str(r[i])) for r in rows) for i in range(6)]
    head = ("case", "prop", "expected", "got", "result", "r0")
    w = [max(w[i], len(head[i])) for i in range(6)]
    print("  ".join(h.ljust(w[i]) for i, h in enumerate(head)))
    for r in rows:
        print("  ".join(str(x).ljust(w[i]) for i, x in enumerate(r)))
    print(f"{len(rows) - failures}/{len(rows)} passed")
    assert failures == 0, f"{failures} self-test case(s) failed"


def main():
    ap = argparse.ArgumentParser(description="exact flux-limiter property checker")
    ap.add_argument("input", nargs="?", help="input JSON file")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.input:
        ap.error("input file required (or --selftest)")
    try:
        with open(a.input) as f:
            obj = json.load(f)
    except (OSError, ValueError) as e:
        print(json.dumps({"verdict": "MALFORMED", "property": None, "normalised": False,
                          "reason": f"cannot read JSON: {e}", "certificate": {}}))
        return
    print(json.dumps(run(obj)))


if __name__ == "__main__":
    main()
