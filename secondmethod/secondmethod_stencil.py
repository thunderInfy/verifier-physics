#!/usr/bin/env python3
"""
secondmethod_stencil.py -- independent, exact (rational-arithmetic) checker for explicit linear 1-D stencils
for linear advection u_t + a u_x = 0 on a uniform periodic grid, nu = a dt / dx.

Scheme:   u_i^{n+1} = sum_j c_j(nu) u_{i+j}^n ,  c_j(nu) = sum_k c_{j,k} nu^k   (integer offsets j).

Standard library only (fractions, itertools, math, json, argparse, dataclasses).  Every decision is made
with fractions.Fraction; no floats are used anywhere.

Usage
    python secondmethod_stencil.py input.json      -> one JSON line {"verdict", "property", "reason", "certificate"}
    python secondmethod_stencil.py --selftest      -> asserts the self-test table and prints it

Input
    {"weights": {"<j>": ["<c_{j,0}>", "<c_{j,1}>", ...], ...}, "nu_range": ["<lo>", "<hi>"],
     "property": {"order": p} | "positive" | "von_neumann" | "tvd"}
    Numbers: exact rationals ("1/2", "-1", JSON integers) or printed decimals ("0.999", "1.00").

Box semantics (printed decimals)
    A printed decimal v with d digits after the point (optionally followed by e<E>) denotes the closed interval
    [v - 5*10^-(d+1) * 10^E, v + 5*10^-(d+1) * 10^E].  The weights then denote the BOX of all exact coefficient
    choices; property P "holds" iff SOME exact choice in the box has P.
      VERIFIED  : an exact witness choice inside the box + an exact proof of P for that witness.
      REFUTED   : a proof (exact interval enclosures, linear in the box coordinates, optionally on sub-boxes that
                  cover the box) that NO choice in the box has P.
      UNKNOWN   : neither could be established (reason given).
    nu_range ends given as printed decimals are used at their exact printed value (they state the claim, they
    are not measured data); the certificate says so.

Exactness conventions
    * "Rationals as n/d strings": every rational in the output is printed as "n/d" (integers as "n/1").
    * Bernstein subdivision for von Neumann: maximum subdivision depth MAX_DEPTH = 10 (each split halves the box
      in every direction in which the reduced polynomial has positive degree), at most MAX_BOXES = 60000 boxes.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from dataclasses import dataclass, field
from fractions import Fraction

Q = Fraction
ZERO = Q(0)
ONE = Q(1)

MAX_DEPTH = 10          # maximum Bernstein subdivision depth (von Neumann)
MAX_BOXES = 60000       # hard cap on processed boxes (von Neumann)
VN_PIECES_MAX = 256     # max coefficient-box pieces in a von Neumann point-refutation enclosure


def fr(q) -> str:
    """Rational -> "n/d" string (always with a denominator)."""
    q = Q(q)
    return f"{q.numerator}/{q.denominator}"


def sgn(q) -> int:
    return (q > 0) - (q < 0)


class Malformed(Exception):
    pass


# =====================================================================================================
# 1. Parsing (no regular expressions; hand-written, strict)
# =====================================================================================================

_DIGITS = set("0123456789")


def _is_digits(s: str) -> bool:
    return len(s) > 0 and all(c in _DIGITS for c in s)


def _parse_signed_int(s: str) -> int:
    t = s.strip()
    neg = False
    if t[:1] in ("+", "-"):
        neg = t[0] == "-"
        t = t[1:]
    if not _is_digits(t):
        raise Malformed(f"not an integer: {s!r}")
    v = int(t)
    return -v if neg else v


@dataclass(frozen=True)
class Num:
    """One input number: exact (lo == hi == value) or printed decimal (box [lo, hi] around value)."""
    lo: Fraction
    hi: Fraction
    value: Fraction
    printed: bool
    text: str


def parse_num(tok) -> Num:
    if isinstance(tok, bool) or tok is None:
        raise Malformed(f"bad number {tok!r}")
    if isinstance(tok, int):
        v = Q(tok)
        return Num(v, v, v, False, str(tok))
    if not isinstance(tok, str):
        raise Malformed(f"bad number {tok!r}")
    s = tok.strip()
    if not s:
        raise Malformed("empty number")
    if "/" in s:
        a, _, b = s.partition("/")
        n = _parse_signed_int(a)
        bs = b.strip()
        if not _is_digits(bs):
            raise Malformed(f"bad denominator in {tok!r}")
        d = int(bs)
        if d == 0:
            raise Malformed(f"zero denominator in {tok!r}")
        v = Q(n, d)
        return Num(v, v, v, False, tok)
    low = s.lower()
    if "." in low:
        # printed decimal: [sign] intpart . fracpart [e exponent]
        mant, e_sep, ex = low.partition("e")
        e = 0
        if e_sep:
            e = _parse_signed_int(ex)
            if abs(e) > 1000:
                raise Malformed(f"exponent too large in {tok!r}")
        neg = False
        if mant[:1] in ("+", "-"):
            neg = mant[0] == "-"
            mant = mant[1:]
        ip, _, fp = mant.partition(".")
        if (ip and not _is_digits(ip)) or (fp and not _is_digits(fp)) or not (ip or fp):
            raise Malformed(f"bad decimal {tok!r}")
        d = len(fp)
        # v = (ip.fp) * 10^e ; half unit of the last printed digit = 5 * 10^-(d+1) * 10^e
        v = Q(int((ip or "0") + fp), 10 ** d) * (Q(10) ** e)
        if neg:
            v = -v
        half = Q(5, 10 ** (d + 1)) * (Q(10) ** e)
        return Num(v - half, v + half, v, True, tok)
    if "e" in low:
        raise Malformed(f"exponent without decimal point not supported: {tok!r}")
    v = Q(_parse_signed_int(s))
    return Num(v, v, v, False, tok)


def _no_dup_pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise Malformed(f"duplicate JSON key {k!r}")
        d[k] = v
    return d


def _reject_constant(name):
    raise Malformed(f"non-finite JSON constant {name}")


def load_json_text(text: str):
    # floats are kept as their literal text (so that "printed decimal" semantics apply to JSON numbers too)
    return json.loads(text, parse_float=lambda s: s, parse_constant=_reject_constant,
                      object_pairs_hook=_no_dup_pairs)


@dataclass
class Problem:
    weights: dict            # j -> list[Num]
    offsets: list            # sorted offsets
    nu_lo: Fraction
    nu_hi: Fraction
    nu_printed: list         # texts of printed nu_range ends
    prop: object             # ("order", p) | "positive" | "von_neumann" | "tvd"
    prop_json: object


def parse_property(p):
    if isinstance(p, str):
        if p in ("positive", "von_neumann", "tvd"):
            return p, p
        raise Malformed(f"unknown property {p!r}")
    if isinstance(p, dict) and list(p.keys()) == ["order"]:
        o = p["order"]
        if isinstance(o, bool) or not isinstance(o, int) or not (1 <= o <= 6):
            raise Malformed("order must be an integer 1..6")
        return ("order", o), {"order": o}
    raise Malformed(f"bad property {p!r}")


def parse_problem(obj) -> Problem:
    if not isinstance(obj, dict):
        raise Malformed("top level must be a JSON object")
    for key in ("weights", "nu_range", "property"):
        if key not in obj:
            raise Malformed(f"missing {key!r}")
    prop, prop_json = parse_property(obj["property"])
    w = obj["weights"]
    if not isinstance(w, dict) or len(w) == 0:
        raise Malformed("weights must be a non-empty object")
    weights = {}
    for key, coeffs in w.items():
        t = key.strip()
        body = t[1:] if t[:1] in ("+", "-") else t
        if not _is_digits(body):
            raise Malformed(f"non-integer offset {key!r}")
        j = int(t)
        if j in weights:
            raise Malformed(f"offset {j} given twice")
        if not isinstance(coeffs, list):
            raise Malformed(f"weight for offset {key!r} must be a list of coefficients")
        weights[j] = [parse_num(c) for c in coeffs]
    nr = obj["nu_range"]
    if not isinstance(nr, list) or len(nr) != 2:
        raise Malformed("nu_range must be [lo, hi]")
    a, b = parse_num(nr[0]), parse_num(nr[1])
    printed = [x.text for x in (a, b) if x.printed]
    lo, hi = a.value, b.value           # printed ends: exact printed value (the claim)
    if lo > hi:
        raise Malformed("nu_range lo > hi")
    return Problem(weights, sorted(weights), lo, hi, printed, prop, prop_json)


# =====================================================================================================
# 2. Univariate polynomial arithmetic over Q (lists, low degree first)
# =====================================================================================================

def ptrim(p):
    p = [Q(c) for c in p]
    while p and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    n = max(len(p), len(q))
    return ptrim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def pscale(p, c):
    return ptrim([c * a for a in p])


def psub(p, q):
    return padd(p, pscale(q, -1))


def pmul(p, q):
    if not p or not q:
        return []
    r = [ZERO] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            r[i + j] += a * b
    return ptrim(r)


def ppow(p, e):
    r = [ONE]
    for _ in range(e):
        r = pmul(r, p)
    return r


def peval(p, x):
    # Horner: p(x) = (...(p_n x + p_{n-1}) x + ...) x + p_0
    acc = ZERO
    for c in reversed(p):
        acc = acc * x + c
    return acc


def pderiv(p):
    return ptrim([i * p[i] for i in range(1, len(p))])


def pdeg(p):
    return len(p) - 1          # -1 for the zero polynomial


def pdivmod(a, b):
    a, b = ptrim(a), ptrim(b)
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    q = [ZERO] * max(len(a) - len(b) + 1, 0)
    r = list(a)
    while r and len(r) >= len(b):
        shift = len(r) - len(b)
        c = r[-1] / b[-1]
        q[shift] = c
        for i, bc in enumerate(b):
            r[shift + i] -= c * bc
        r = ptrim(r)
    return ptrim(q), r


def pexactdiv(a, b):
    q, r = pdivmod(a, b)
    if r:
        raise ArithmeticError("inexact polynomial division")
    return q


def pmonic(p):
    p = ptrim(p)
    return pscale(p, 1 / p[-1]) if p else []


def pgcd(a, b):
    a, b = ptrim(a), ptrim(b)
    while b:
        a, b = b, pdivmod(a, b)[1]
    return pmonic(a)


def paffine(p, c, h):
    """Coefficients of p(c + h t) in t (Horner with polynomials)."""
    r = []
    for a in reversed(p):
        r = padd(pmul(r, [Q(c), Q(h)]), [a])
    return r


def squarefree_decomposition(f):
    """Yun's algorithm: monic(f) = prod a_i^i with a_i square-free and pairwise coprime. Returns [(a_i, i)].
       a0 = gcd(f, f'), b = f/a0, c = f'/a0, d = c - b';  loop: a = gcd(b, d), b <- b/a, c <- d/a, d <- c - b'."""
    f = pmonic(f)
    if pdeg(f) <= 0:
        return []
    fp = pderiv(f)
    a0 = pgcd(f, fp)
    b = pexactdiv(f, a0)
    c = pexactdiv(fp, a0)
    d = psub(c, pderiv(b))
    out, i = [], 1
    while pdeg(b) > 0:
        a = pgcd(b, d)
        if pdeg(a) > 0:
            out.append((a, i))
        b = pexactdiv(b, a)
        c = pexactdiv(d, a)
        d = psub(c, pderiv(b))
        i += 1
    prod = [ONE]
    for a, k in out:
        prod = pmul(prod, ppow(a, k))
    assert prod == f, "Yun decomposition self-check failed"
    return out


def poly_json(p):
    return [fr(c) for c in p]


# =====================================================================================================
# 3. Exact non-negativity of a univariate polynomial on [lo, hi] (Sturm sequences)
# =====================================================================================================
#
# Sturm's theorem: for square-free g and a < b with g(a) != 0 != g(b), the number of distinct real roots of g in
# (a, b) is V(a) - V(b), where V(t) = number of sign changes in (g(t), g'(t), -rem(g, g'), ...).
#
# Decision for f on [lo, hi] (lo < hi):
#   f >= 0 on [lo, hi]  <=>  f(lo) >= 0, f(hi) >= 0, and f > 0 at one sample point in every open gap between
#   consecutive distinct roots of f inside (lo, hi) (f has constant sign on each such gap, and is 0 at the roots).
#   g = f / gcd(f, f') has the same distinct roots; roots exactly at lo / hi are divided out of g so that the
#   Sturm count on (lo, hi) is valid.  Roots are isolated by bisection with Sturm counts, and the samples are
#   isolating-interval endpoints (never roots), so every sample value of f is non-zero.

def sturm_sequence(g):
    seq = [g]
    d = pderiv(g)
    if not d:
        return seq
    seq.append(d)
    while True:
        r = pdivmod(seq[-2], seq[-1])[1]
        if not r:
            break
        seq.append(pscale(r, -1))          # p_{k+1} = -rem(p_{k-1}, p_k)
    return seq


def sign_variations(seq, x):
    s = [v for v in (sgn(peval(p, x)) for p in seq) if v != 0]
    return sum(1 for a, b in zip(s, s[1:]) if a != b)


@dataclass
class NonnegResult:
    ok: bool
    point: object = None          # rational t with f(t) < 0 when not ok
    value: object = None
    interior_roots: int = 0
    samples: list = field(default_factory=list)   # [(t, f(t))]

    def to_json(self):
        d = {"nonnegative": self.ok, "distinct_roots_in_open_interval": self.interior_roots,
             "sample_values": [[fr(t), fr(v)] for t, v in self.samples]}
        if not self.ok:
            d["negative_at"] = fr(self.point)
            d["value"] = fr(self.value)
        return d


def nonneg_on_interval(f, lo, hi) -> NonnegResult:
    f = ptrim(f)
    lo, hi = Q(lo), Q(hi)
    if not f:
        return NonnegResult(True, samples=[])                 # f == 0
    if lo == hi:
        v = peval(f, lo)
        return NonnegResult(v >= 0, lo if v < 0 else None, v if v < 0 else None, 0, [(lo, v)])
    samples = []
    for t in (lo, hi):
        v = peval(f, t)
        samples.append((t, v))
        if v < 0:
            return NonnegResult(False, t, v, 0, samples)
    if pdeg(f) == 0:
        return NonnegResult(True, samples=samples)
    g = pexactdiv(f, pgcd(f, pderiv(f)))                    # square-free part
    for t in (lo, hi):
        if peval(g, t) == 0:
            g = pexactdiv(g, [-t, ONE])                    # remove the (simple) root at an endpoint
    seq = sturm_sequence(g)

    def count(a, b):                                        # distinct roots of g in (a, b)
        return sign_variations(seq, a) - sign_variations(seq, b)

    def nonroot_split(a, b):
        D = max(pdeg(g), 0) + 2                             # D-1 > deg g candidate points: one is a non-root
        order = [Q(1, 2)] + [Q(i, D) for i in range(1, D)]
        for t in order:
            m = a + (b - a) * t
            if peval(g, m) != 0:
                return m
        raise AssertionError("unreachable: more candidates than roots")

    isolated = []
    stack = [(lo, hi)]
    while stack:
        a, b = stack.pop()
        k = count(a, b)
        if k == 0:
            continue
        if k == 1:
            isolated.append((a, b))
            continue
        m = nonroot_split(a, b)
        stack += [(a, m), (m, b)]
    isolated.sort()
    gaps = []
    if not isolated:
        gaps.append(nonroot_split(lo, hi))
    else:
        a1, b1 = isolated[0]
        if a1 > lo:
            gaps.append(a1)
        else:
            t = b1
            while True:                                      # walk towards lo until below the first root
                t = (lo + t) / 2
                if peval(g, t) != 0 and count(lo, t) == 0:
                    break
            gaps.append(t)
        for (_, b), _nxt in zip(isolated, isolated[1:]):
            gaps.append(b)                                   # b_i lies strictly between roots r_i and r_{i+1}
        an, bn = isolated[-1]
        if bn < hi:
            gaps.append(bn)
        else:
            t = an
            while True:
                t = (t + hi) / 2
                if peval(g, t) != 0 and count(t, hi) == 0:
                    break
            gaps.append(t)
    for t in gaps:
        v = peval(f, t)
        samples.append((t, v))
        if v < 0:
            return NonnegResult(False, t, v, len(isolated), samples)
        assert v != 0
    return NonnegResult(True, None, None, len(isolated), samples)


# =====================================================================================================
# 4. Bivariate polynomials in (x, nu): dict {(a, b): coef} for x^a nu^b
# =====================================================================================================

def bclean(P):
    return {k: Q(v) for k, v in P.items() if v != 0}


def badd(P, R):
    out = dict(P)
    for k, v in R.items():
        out[k] = out.get(k, ZERO) + v
    return bclean(out)


def bscale(P, c):
    return bclean({k: c * v for k, v in P.items()})


def bmul(P, R):
    out = {}
    for (a, b), u in P.items():
        for (c, d), v in R.items():
            out[(a + c, b + d)] = out.get((a + c, b + d), ZERO) + u * v
    return bclean(out)


def beval(P, x, nu):
    return sum((c * Q(x) ** a * Q(nu) ** b for (a, b), c in P.items()), ZERO)


def b_from_x(p):
    return bclean({(a, 0): c for a, c in enumerate(p)})


def b_from_nu(p):
    return bclean({(0, b): c for b, c in enumerate(p)})


def bdeg(P):
    if not P:
        return (-1, -1)
    return (max(a for a, _ in P), max(b for _, b in P))


def b_rows(P, outer):
    """outer = 0: list over x-degree a of polynomials in nu;  outer = 1: list over nu-degree b of polys in x."""
    if not P:
        return []
    n = bdeg(P)[outer] + 1
    rows = [[] for _ in range(n)]
    for (a, b), c in P.items():
        o, i = (a, b) if outer == 0 else (b, a)
        r = rows[o]
        if len(r) <= i:
            r.extend([ZERO] * (i + 1 - len(r)))
        r[i] += c
    return [ptrim(r) for r in rows]


def b_from_rows(rows, outer):
    out = {}
    for o, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != 0:
                out[(o, i) if outer == 0 else (i, o)] = Q(c)
    return out


def bdiv_linear(P, outer, r):
    """Divide P by (v - r), v = x (outer=0) or nu (outer=1), treating P as a polynomial in v with coefficients
       in Q[other variable].  Synthetic division: q_{n-2} = P_{n-1}, q_{i-1} = P_i + r q_i, rem = P_0 + r q_0.
       Returns the quotient or None when the remainder is not the zero polynomial."""
    rows = b_rows(P, outer)
    n = len(rows)
    if n <= 1:
        return None
    q = [None] * (n - 1)
    q[n - 2] = rows[n - 1]
    for i in range(n - 2, 0, -1):
        q[i - 1] = padd(rows[i], pscale(q[i], r))
    rem = padd(rows[0], pscale(q[0], r))
    if rem:
        return None
    return b_from_rows(q, outer)


def bpoly_json(P):
    return [[a, b, fr(c)] for (a, b), c in sorted(P.items())]


# =====================================================================================================
# 5. Chebyshev polynomials and the amplification factor
# =====================================================================================================
#
# g(theta, nu) = sum_j c_j(nu) e^{i j theta}.
# |g|^2 = sum_j sum_k c_j c_k e^{i (j-k) theta}; the imaginary parts cancel in (j,k) <-> (k,j) pairs, so
# |g|^2 = sum_{j,k} c_j c_k cos((j-k) theta) = sum_{j,k} c_j c_k T_{|j-k|}(x),  x = cos theta,
# by cos(n theta) = T_n(cos theta), T_0 = 1, T_1 = x, T_{n+1} = 2 x T_n - T_{n-1}.
# Independent form (asserted equal in the self-test):  e^{i j theta} = T_{|j|}(x) + i sgn(j) sin(theta) U_{|j|-1}(x)
# (sin(n theta) = sin(theta) U_{n-1}(cos theta), U_0 = 1, U_1 = 2x), hence
# g = Rr + i sin(theta) S,  Rr = sum_j c_j T_{|j|}(x),  S = sum_j c_j sgn(j) U_{|j|-1}(x),
# |g|^2 = Rr^2 + (1 - x^2) S^2.

_T_CACHE = [[ONE], [ZERO, ONE]]
_U_CACHE = [[ONE], [ZERO, Q(2)]]


def cheb_T(n):
    while len(_T_CACHE) <= n:
        _T_CACHE.append(psub(pmul([ZERO, Q(2)], _T_CACHE[-1]), _T_CACHE[-2]))
    return _T_CACHE[n]


def cheb_U(n):
    if n < 0:
        return []
    while len(_U_CACHE) <= n:
        _U_CACHE.append(psub(pmul([ZERO, Q(2)], _U_CACHE[-1]), _U_CACHE[-2]))
    return _U_CACHE[n]


def sinj_factor(j):
    """sin(j theta) / sin(theta) = sgn(j) U_{|j|-1}(x)  (0 for j = 0)."""
    if j == 0:
        return []
    return pscale(cheb_U(abs(j) - 1), sgn(j))


def abs_g_squared(cpolys):
    """|g|^2 as a polynomial in (x, nu): sum_{j,k} c_j(nu) c_k(nu) T_{|j-k|}(x)."""
    G = {}
    for j, cj in cpolys.items():
        for k, ck in cpolys.items():
            prod = pmul(cj, ck)
            if prod:
                G = badd(G, bmul(b_from_nu(prod), b_from_x(cheb_T(abs(j - k)))))
    return G


def one_minus_g2(cpolys):
    """P(x, nu) = 1 - |g|^2."""
    return badd({(0, 0): ONE}, bscale(abs_g_squared(cpolys), -1))


def abs_g_squared_via_RS(cpolys):
    """Independent route: Rr^2 + (1 - x^2) S^2 (used only to cross-check abs_g_squared in the self-test)."""
    Rr, S = {}, {}
    for j, c in cpolys.items():
        Rr = badd(Rr, bmul(b_from_nu(c), b_from_x(cheb_T(abs(j)))))
        S = badd(S, bmul(b_from_nu(c), b_from_x(sinj_factor(j))))
    return badd(bmul(Rr, Rr), bmul(b_from_x([ONE, ZERO, Q(-1)]), bmul(S, S)))


# =====================================================================================================
# 6. Exact von Neumann decision for ONE exact coefficient choice
# =====================================================================================================
#
# Claim: |g| <= 1 for all theta, nu in [lo, hi]  <=>  P(x, nu) = 1 - |g|^2 >= 0 on [-1,1] x [lo,hi].
# Step 1 (exact factor stripping).  Each of the factors  (1-x), (1+x), (nu-lo), (hi-nu)  is >= 0 on the region;
#   divide P by it as long as it divides exactly (synthetic division, zero remainder polynomial).  For a scheme of
#   order >= 1, sum_j c_j = 1 so |g(0)| = 1 and (1-x) divides P.  Then the content of the result in nu
#   (gcd of its coefficients w.r.t. x) and in x are square-free decomposed (Yun), and the even-multiplicity part
#   s(nu)^2 (resp. t(x)^2) is divided out: it is a square, so >= 0.
#   P = Fac * R with Fac >= 0 on the region, Fac = 0 only on finitely many lines.  Hence (region 2-D, lo < hi)
#   P >= 0  <=>  R >= 0 on the region   (<= trivial; => R >= 0 on the dense set Fac > 0 and R is continuous).
# Step 2 (Bernstein subdivision).  On a box [x0,x1] x [n0,n1], substitute x = x0 + (x1-x0) s, nu = n0 + (n1-n0) t
#   and write R = sum_{i,l} B_{i,l} Bern_{i,dx}(s) Bern_{l,dn}(t).  Since Bernstein basis functions are >= 0 and
#   sum to 1 on [0,1]^2:  min B >= 0  =>  R >= 0 on the box.  Corner coefficients are exact values of R at the
#   corners, so a negative corner coefficient is an exact rational point with R < 0.  Undecided boxes are split
#   at the midpoint by de Casteljau, up to MAX_DEPTH.
# REFUTED needs an exact (x0, nu0) with P < 0: from a point where R < 0 we move along a segment towards a
#   generic interior point by 2^-k until P itself (evaluated exactly) is < 0 (R < 0 persists nearby by
#   continuity and Fac > 0 off finitely many lines).
# If lo == hi the region is the segment [-1,1] x {lo}: P(x, lo) is decided exactly with Sturm sequences.

def strip_nonnegative_factors(P, lo, hi):
    R = P
    removed = []
    for name, outer, root, sign in (("(1-x)", 0, ONE, -1), ("(1+x)", 0, -ONE, 1),
                                    ("(nu-lo)", 1, lo, 1), ("(hi-nu)", 1, hi, -1)):
        k = 0
        while True:
            q = bdiv_linear(R, outer, root)
            if q is None:
                break
            R = bscale(q, sign)       # R = (v - r) q = (sign (v - r)) * (sign q),  sign (v-r) is the >=0 factor
            k += 1
        if k:
            removed.append({"factor": name, "power": k})
    for outer, vname in ((0, "nu"), (1, "x")):
        rows = b_rows(R, outer)              # outer=0: coefficients (in nu) of x^a -> content in nu
        g = []
        for r in rows:
            if r:
                g = pgcd(g, r)
        if pdeg(g) <= 0:
            continue
        S = [ONE]
        for a, k in squarefree_decomposition(g):
            if k >= 2:
                S = pmul(S, ppow(a, 2 * (k // 2)))
        if pdeg(S) <= 0:
            continue
        R = b_from_rows([pexactdiv(r, S) if r else [] for r in rows], outer)
        removed.append({"factor": f"square content in {vname}", "polynomial_low_to_high": poly_json(S)})
    return R, removed


def bernstein_coeffs(R, dx, dn, x0, x1, n0, n1):
    rows = [[ZERO] * (dn + 1) for _ in range(dx + 1)]
    for (a, b), c in R.items():
        rows[a][b] = c
    # affine substitution in x for every nu-power column, then in nu for every x-power row
    for b in range(dn + 1):
        col = paffine([rows[a][b] for a in range(dx + 1)], x0, x1 - x0)
        col = col + [ZERO] * (dx + 1 - len(col))
        for a in range(dx + 1):
            rows[a][b] = col[a]
    for a in range(dx + 1):
        r = paffine(rows[a], n0, n1 - n0)
        rows[a] = r + [ZERO] * (dn + 1 - len(r))

    # power -> Bernstein:  t^a = sum_{i>=a} C(i,a)/C(n,a) Bern_{i,n}(t)  =>  B_i = sum_{a<=i} C(i,a)/C(n,a) q_a
    def p2b(q, n):
        return [sum((Q(math.comb(i, a), math.comb(n, a)) * q[a] for a in range(i + 1)), ZERO) for i in range(n + 1)]

    for b in range(dn + 1):
        col = p2b([rows[a][b] for a in range(dx + 1)], dx)
        for a in range(dx + 1):
            rows[a][b] = col[a]
    for a in range(dx + 1):
        rows[a] = p2b(rows[a], dn)
    return rows


def de_casteljau_split(b):
    """Bernstein coefficients on [0,1/2] and [1/2,1] of the polynomial with coefficients b on [0,1]."""
    left, right = [b[0]], [b[-1]]
    cur = list(b)
    while len(cur) > 1:
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        left.append(cur[0])
        right.append(cur[-1])
    return left, right[::-1]


def split_x(B):
    dx = len(B) - 1
    dn = len(B[0]) - 1
    L = [[ZERO] * (dn + 1) for _ in range(dx + 1)]
    Rt = [[ZERO] * (dn + 1) for _ in range(dx + 1)]
    for l in range(dn + 1):
        a, b = de_casteljau_split([B[i][l] for i in range(dx + 1)])
        for i in range(dx + 1):
            L[i][l] = a[i]
            Rt[i][l] = b[i]
    return L, Rt


def split_nu(B):
    L, Rt = [], []
    for row in B:
        a, b = de_casteljau_split(row)
        L.append(a)
        Rt.append(b)
    return L, Rt


def find_negative_P(P, pt, lo, hi):
    x, n = pt
    if beval(P, x, n) < 0:
        return (x, n)
    for tx, tn in ((Q(1, 7), lo + (hi - lo) * Q(3, 7)), (Q(-3, 11), lo + (hi - lo) * Q(5, 11))):
        for k in range(1, 120):
            t = Q(1, 2 ** k)
            px, pn = x + (tx - x) * t, n + (tn - n) * t
            if beval(P, px, pn) < 0:
                return (px, pn)
    return None


def vn_exact(cpolys, lo, hi):
    """Returns dict(status=VERIFIED|REFUTED|UNKNOWN, reason, cert, point=(x0,nu0) if refuted)."""
    P = one_minus_g2(cpolys)
    cert = {"one_minus_abs_g_squared_terms_[x_pow,nu_pow,coef]": bpoly_json(P)}
    if not P:
        return {"status": "VERIFIED", "reason": "1 - |g|^2 is identically zero", "cert": cert}
    if lo == hi:
        f = [ZERO] * (bdeg(P)[0] + 1)
        for (a, b), c in P.items():
            f[a] += c * lo ** b                                 # P(x, lo) as a polynomial in x
        res = nonneg_on_interval(f, -ONE, ONE)
        cert["degenerate_nu_range"] = "nu fixed at lo = hi; P(x, lo) decided on [-1,1] by Sturm sequences"
        cert["sturm"] = res.to_json()
        if res.ok:
            return {"status": "VERIFIED", "reason": "P(x, nu0) >= 0 on [-1,1] (Sturm)", "cert": cert}
        return {"status": "REFUTED", "reason": "1-|g|^2 < 0 at an exact point", "cert": cert,
                "point": (res.point, lo)}
    R, removed = strip_nonnegative_factors(P, lo, hi)
    cert["removed_nonnegative_factors"] = removed
    cert["reduced_R_terms_[x_pow,nu_pow,coef]"] = bpoly_json(R)
    dx, dn = bdeg(R)
    queue = [(-ONE, ONE, lo, hi, bernstein_coeffs(R, dx, dn, -ONE, ONE, lo, hi), 0)]
    qi = 0
    certified, unresolved, neg = [], [], None
    while qi < len(queue):
        x0, x1, n0, n1, B, depth = queue[qi]
        queue[qi] = None
        qi += 1
        for (cx, cn, val) in ((x0, n0, B[0][0]), (x1, n0, B[dx][0]), (x0, n1, B[0][dn]), (x1, n1, B[dx][dn])):
            if val < 0:
                neg = (cx, cn)
                break
        if neg:
            break
        if min(min(r) for r in B) >= 0:
            certified.append((x0, x1, n0, n1))
            continue
        if depth >= MAX_DEPTH or len(queue) + 4 > MAX_BOXES:
            unresolved.append((x0, x1, n0, n1, min(min(r) for r in B)))
            continue
        pieces = [(x0, x1, B)]
        if dx > 0:
            L, Rt = split_x(B)
            xm = (x0 + x1) / 2
            pieces = [(x0, xm, L), (xm, x1, Rt)]
        for (a0, a1, Bx) in pieces:
            if dn > 0:
                L, Rt = split_nu(Bx)
                nm = (n0 + n1) / 2
                queue.append((a0, a1, n0, nm, L, depth + 1))
                queue.append((a0, a1, nm, n1, Rt, depth + 1))
            else:
                queue.append((a0, a1, n0, n1, Bx, depth + 1))
    cert["bernstein"] = {"max_depth": MAX_DEPTH, "boxes_certified": len(certified)}
    if neg is not None:
        pt = find_negative_P(P, neg, lo, hi)
        if pt is not None:
            cert["R_negative_at"] = [fr(neg[0]), fr(neg[1])]
            return {"status": "REFUTED", "reason": "1-|g|^2 < 0 at an exact point", "cert": cert, "point": pt}
        return {"status": "UNKNOWN", "reason": "R < 0 found but no exact P<0 point located", "cert": cert}
    if unresolved:
        touches = sum(1 for (a0, a1, b0, b1, _) in unresolved if a0 == -1 or a1 == 1 or b0 == lo or b1 == hi)
        cert["unresolved_boxes_sample"] = [[[fr(a0), fr(a1)], [fr(b0), fr(b1)], fr(m)]
                                           for (a0, a1, b0, b1, m) in unresolved[:8]]
        return {"status": "UNKNOWN",
                "reason": (f"Bernstein subdivision to depth {MAX_DEPTH} left {len(unresolved)} boxes undecided "
                           f"({touches} touching the boundary of [-1,1]x[lo,hi]); reduced R appears to have zeros "
                           f"that subdivision cannot separate"),
                "cert": cert}
    if len(certified) <= 64:
        cert["bernstein"]["boxes"] = [[[fr(a), fr(b)], [fr(c), fr(d)]] for a, b, c, d in certified]
    return {"status": "VERIFIED",
            "reason": "1-|g|^2 = (nonnegative factors) * R and every Bernstein coefficient of R is >= 0 on a "
                      "cover of [-1,1] x nu_range",
            "cert": cert}


# =====================================================================================================
# 7. Box helpers (coefficient choices)
# =====================================================================================================

def simplest_in(l, h):
    """Simplest rational (smallest denominator) in the closed interval [l, h] (continued-fraction recursion)."""
    l, h = Q(l), Q(h)
    if l <= 0 <= h:
        return ZERO
    if h < 0:
        return -simplest_in(-h, -l)
    fl = math.floor(l)
    if fl == l:
        return Q(fl)
    if fl + 1 <= h:
        return Q(fl + 1)
    return fl + 1 / simplest_in(1 / (h - fl), 1 / (l - fl))


def has_box(prob):
    return any(e.printed for ents in prob.weights.values() for e in ents)


def choice_simplest(prob):
    return {j: [simplest_in(e.lo, e.hi) for e in ents] for j, ents in prob.weights.items()}


def choice_center(prob):
    return {j: [e.value for e in ents] for j, ents in prob.weights.items()}


def in_box(prob, ch):
    return all(e.lo <= ch[j][k] <= e.hi for j, ents in prob.weights.items() for k, e in enumerate(ents))


def cpolys_of(ch):
    return {j: ptrim(v) for j, v in ch.items()}


def choice_json(ch):
    return {str(j): [fr(c) for c in v] for j, v in sorted(ch.items())}


def dedupe(chs):
    out, seen = [], set()
    for c in chs:
        key = tuple((j, tuple(v)) for j, v in sorted(c.items()))
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def cj_interval(ents, nu0):
    """Exact range of c_j(nu0) = sum_k c_{j,k} nu0^k over the box (linear in independent box coordinates)."""
    lo = hi = ZERO
    for k, e in enumerate(ents):
        w = nu0 ** k
        a, b = e.lo * w, e.hi * w
        lo += min(a, b)
        hi += max(a, b)
    return lo, hi


# =====================================================================================================
# 8. Order of accuracy
# =====================================================================================================
#
# Derivation.  Fix nu and let h = dx, u smooth.  The exact solution after one step is u(x - a dt) = u(x - nu h).
#   Taylor:  u(x - nu h)  = sum_m (-nu h)^m / m! u^(m)(x)
#            u(x + j h)   = sum_m (j h)^m  / m! u^(m)(x)
#   One-step error  E = sum_j c_j(nu) u(x + j h) - u(x - nu h) = sum_m h^m/m! u^(m)(x) tau_m(nu),
#            tau_m(nu) = sum_j c_j(nu) j^m - (-nu)^m.
#   tau_m == 0 for m = 0..p  <=>  E = O(h^{p+1}) for every smooth u (at fixed nu); with dt = nu h/a this is the
#   order-p condition (local truncation error E/dt = O(h^p)).  The conditions must hold as polynomial identities
#   in nu, i.e. coefficient-wise:  for every power k:  sum_j j^m c_{j,k} = (-1)^m [k == m].
#   Equivalent check used in the self-test: the scheme maps grid data of every polynomial u of degree <= p
#   exactly onto u(x - nu h).
#   Hand-derived and asserted:  upwind  tau_2 = nu - nu^2;  Lax-Wendroff  tau_3 = -nu + nu^3.
# Box semantics: the identities are LINEAR in the box coordinates c_{j,k}, so "exists a choice" is an exact
#   linear feasibility problem  A c = b, lo <= c <= hi  (decided by an exact two-phase simplex below).
#   Infeasible => Farkas: some y with  max_{c in box} y.(A c - b) < 0, which is checked by exact interval
#   evaluation (the range of a linear form over a box is computed exactly) -- that is the REFUTED certificate.

def taylor_residuals(cpolys, mmax):
    """tau_m(nu) = sum_j c_j(nu) j^m - (-nu)^m for m = 0..mmax."""
    out = []
    for m in range(mmax + 1):
        t = []
        for j, c in cpolys.items():
            t = padd(t, pscale(c, Q(j ** m)))
        target = [ZERO] * m + [Q((-1) ** m)]
        out.append(psub(t, target))
    return out


def order_holds(cpolys, p):
    return all(not t for t in taylor_residuals(cpolys, p))


def lp_pivot(T, r, c):
    pv = T[r][c]
    T[r] = [v / pv for v in T[r]]
    for i in range(len(T)):
        if i != r and T[i][c] != 0:
            f = T[i][c]
            T[i] = [a - f * b for a, b in zip(T[i], T[r])]


def linear_range(coeffs, const, lo, hi):
    """Exact range of const + sum_i coeffs_i x_i over the box lo <= x <= hi."""
    mn = mx = Q(const)
    for a, l, h in zip(coeffs, lo, hi):
        mn += min(a * l, a * h)
        mx += max(a * l, a * h)
    return mn, mx


def lp_box_feasible(A, b, lo, hi):
    """Exact phase-1 simplex (Bland's rule) for  A x = b, lo <= x <= hi.
       Substitution x = lo + s, 0 <= s <= w (w = hi - lo); rows: sgn_i (A s)_i + a_i = sgn_i r_i (r = b - A lo),
       s_j + t_j = w_j; minimise sum a_i.  Optimum 0 => feasible point.  Optimum > 0 => dual pi
       (pi_i = 1 - reduced cost of a_i) gives Farkas y = sgn * pi with max_box y.(Ax - b) < 0.
       Returns ("feasible", x) or ("infeasible", y, (min, max)); both are re-verified exactly here."""
    m, n = len(A), len(lo)
    w = [hi[j] - lo[j] for j in range(n)]
    r = [b[i] - sum((A[i][j] * lo[j] for j in range(n)), ZERO) for i in range(m)]
    sg = [1 if r[i] >= 0 else -1 for i in range(m)]
    ncol = 2 * n + m
    T, basis = [], []
    for i in range(m):
        row = [sg[i] * A[i][j] for j in range(n)] + [ZERO] * n + [ONE if k == i else ZERO for k in range(m)]
        T.append(row + [sg[i] * r[i]])
        basis.append(2 * n + i)
    for j in range(n):
        row = [ONE if k == j else ZERO for k in range(n)] * 2 + [ZERO] * m
        T.append(row + [w[j]])
        basis.append(n + j)
    cost = [ZERO] * (2 * n) + [ONE] * m
    while True:
        rc = [cost[c] - sum((cost[basis[i]] * T[i][c] for i in range(len(T))), ZERO) for c in range(ncol)]
        enter = next((c for c in range(ncol) if rc[c] < 0), None)
        if enter is None:
            break
        best = None
        for i in range(len(T)):
            if T[i][enter] > 0:
                ratio = T[i][-1] / T[i][enter]
                if best is None or ratio < best[0] or (ratio == best[0] and basis[i] < basis[best[1]]):
                    best = (ratio, i)
        if best is None:
            raise AssertionError("phase 1 cannot be unbounded")
        lp_pivot(T, best[1], enter)
        basis[best[1]] = enter
    obj = sum((cost[basis[i]] * T[i][-1] for i in range(len(T))), ZERO)
    if obj == 0:
        s = [ZERO] * n
        for i, bv in enumerate(basis):
            if bv < n:
                s[bv] = T[i][-1]
        x = [lo[j] + s[j] for j in range(n)]
        assert all(lo[j] <= x[j] <= hi[j] for j in range(n))
        assert all(sum((A[i][j] * x[j] for j in range(n)), ZERO) == b[i] for i in range(m))
        return ("feasible", x)
    y = [(1 - rc[2 * n + i]) * sg[i] for i in range(m)]
    yA = [sum((y[i] * A[i][j] for i in range(m)), ZERO) for j in range(n)]
    rng = linear_range(yA, -sum((y[i] * b[i] for i in range(m)), ZERO), lo, hi)
    assert rng[1] < 0 or rng[0] > 0, "Farkas certificate failed to verify"
    return ("infeasible", y, rng)


def order_lp(prob, p):
    """Linear system of the order-p identities in the printed box coordinates."""
    K = max([p] + [len(e) - 1 for e in prob.weights.values()])
    var_index, lo, hi = {}, [], []
    for j in prob.offsets:
        for k, e in enumerate(prob.weights[j]):
            if e.printed:
                var_index[(j, k)] = len(lo)
                lo.append(e.lo)
                hi.append(e.hi)
    rows = []
    for m in range(p + 1):
        for k in range(K + 1):
            coeffs, const = [ZERO] * len(lo), ZERO
            for j in prob.offsets:
                ents = prob.weights[j]
                if k < len(ents):
                    wgt = Q(j ** m)                                   # j^m (0^0 = 1)
                    if ents[k].printed:
                        coeffs[var_index[(j, k)]] += wgt
                    else:
                        const += wgt * ents[k].value
            target = Q((-1) ** m) if k == m else ZERO               # coefficient of nu^k in (-nu)^m
            rows.append(((m, k), coeffs, target - const))
    return var_index, lo, hi, rows


def witness_from_lp(prob, var_index, x):
    ch = choice_center(prob)
    for (j, k), idx in var_index.items():
        ch[j][k] = x[idx]
    return ch


def lp_order_witness(prob, p):
    var_index, lo, hi, rows = order_lp(prob, p)
    if any(not any(c) and rhs != 0 for _, c, rhs in rows):
        return None
    live = [(lab, c, rhs) for lab, c, rhs in rows if any(c)]
    res = lp_box_feasible([c for _, c, _ in live], [rhs for _, _, rhs in live], lo, hi)
    if res[0] != "feasible":
        return None
    return witness_from_lp(prob, var_index, res[1])


def decide_order(prob, p):
    cert = {}
    for name, ch in (("simplest rationals", choice_simplest(prob)), ("printed centres", choice_center(prob))):
        if order_holds(cpolys_of(ch), p):
            cert["witness_kind"] = name
            if has_box(prob):
                cert["witness"] = choice_json(ch)
            cert["identities"] = f"sum_j c_j(nu) j^m == (-nu)^m as polynomials, m = 0..{p}, checked exactly"
            return "VERIFIED", f"order {p} conditions hold exactly", cert
    var_index, lo, hi, rows = order_lp(prob, p)
    cert["residuals_tau_m_of_printed_centres"] = {
        str(m): poly_json(t) for m, t in enumerate(taylor_residuals(cpolys_of(choice_center(prob)), p))}
    for (m, k), c, rhs in rows:
        if not any(c) and rhs != 0:
            cert["violated_identity"] = {"m": m, "nu_power": k,
                                         "statement": f"coefficient of nu^{k} in sum_j c_j j^{m} is fixed (exact) "
                                                      f"and differs from that of (-nu)^{m} by {fr(-rhs)}"}
            return "REFUTED", f"order identity m={m} fails at nu^{k} for every choice in the box", cert
    live = [(lab, c, rhs) for lab, c, rhs in rows if any(c)]
    res = lp_box_feasible([c for _, c, _ in live], [rhs for _, _, rhs in live], lo, hi)
    if res[0] == "feasible":
        ch = witness_from_lp(prob, var_index, res[1])
        assert in_box(prob, ch) and order_holds(cpolys_of(ch), p)
        cert["witness_kind"] = "exact solution of the linear order identities inside the box (simplex vertex)"
        cert["witness"] = choice_json(ch)
        return "VERIFIED", f"order {p} conditions hold exactly for a witness in the box", cert
    _, y, rng = res
    cert["farkas"] = {
        "multipliers": [{"m": lab[0], "nu_power": lab[1], "y": fr(yi)} for (lab, _, _), yi in zip(live, y) if yi],
        "statement": "for every choice c in the box, sum_i y_i (lhs_i(c) - target_i) lies in [min, max], "
                     "which excludes 0, so the identities cannot all hold",
        "min": fr(rng[0]), "max": fr(rng[1])}
    return "REFUTED", f"order {p} identities are infeasible over the whole box (Farkas certificate)", cert


# =====================================================================================================
# 9. Positivity:  c_j(nu) >= 0 for all j, all nu in [lo, hi]
# =====================================================================================================
#
# Exact choice: decided per j with Sturm sequences (section 3).  Box: the c_j use disjoint box coordinates, so a
# witness can be chosen per j.  For nu >= 0, c_j(nu) = sum_k c_{j,k} nu^k is maximised pointwise by taking every
# coordinate at its upper end; for nu <= 0 by the upper end for even k and the lower end for odd k.  If that
# pointwise-maximal choice is negative at some nu0 of the corresponding half of the range, then
# max_box c_j(nu0) < 0 (verified exactly via cj_interval) and NO choice is positive -> REFUTED.

def extreme_choice(ents, side):
    if side > 0:
        return [e.hi for e in ents]
    return [e.hi if k % 2 == 0 else e.lo for k, e in enumerate(ents)]


def decide_positive(prob):
    lo, hi = prob.nu_lo, prob.nu_hi
    sides = []
    if hi >= 0:
        sides.append((max(lo, ZERO), hi, 1))
    if lo < 0:
        sides.append((lo, min(hi, ZERO), -1))
    witness, per_j = {}, {}
    for j in prob.offsets:
        ents = prob.weights[j]
        cands = [[simplest_in(e.lo, e.hi) for e in ents], [e.value for e in ents]]
        cands += [extreme_choice(ents, s) for _, _, s in sides]
        found = None
        for c in cands:
            res = nonneg_on_interval(ptrim(c), lo, hi)
            if res.ok:
                found = (c, res)
                break
        if found:
            witness[j] = found[0]
            per_j[str(j)] = found[1].to_json()
            continue
        for a, b, s in sides:
            res = nonneg_on_interval(ptrim(extreme_choice(ents, s)), a, b)
            if not res.ok:
                nu0 = res.point
                ilo, ihi = cj_interval(ents, nu0)
                assert ihi < 0
                cert = {"offset": j, "nu0": fr(nu0),
                        "max_over_box_of_c_j(nu0)": fr(ihi), "min_over_box_of_c_j(nu0)": fr(ilo),
                        "statement": "every choice in the box has c_j(nu0) <= max < 0"}
                return "REFUTED", f"c_{j}(nu) < 0 at nu = {fr(nu0)} for every choice in the box", cert
        return "UNKNOWN", (f"offset {j}: no candidate choice is non-negative on the whole range, and no single "
                           f"refuting point found (range straddles 0 with uncertain coefficients)"), {}
    cert = {"per_offset_sturm": per_j}
    if has_box(prob):
        cert["witness"] = choice_json(witness)
        assert in_box(prob, witness)
    return "VERIFIED", "every c_j(nu) >= 0 on nu_range (Sturm sequences)", cert


# =====================================================================================================
# 10. TVD
# =====================================================================================================
#
# Statement used.  Let L u = sum_j c_j S^j u on periodic sequences (any period N), TV(u) = sum_i |u_{i+1} - u_i|.
# Theorem: L is TVD (TV(L u) <= TV(u) for all periodic u, all periods N)  <=>  sum_j |c_j| <= 1.
#  (<=, sufficiency)  (L u)_{i+1} - (L u)_i = sum_j c_j (u_{i+j+1} - u_{i+j}), so by the triangle inequality and
#     re-indexing over a period, TV(L u) <= sum_j |c_j| sum_i |u_{i+j+1} - u_{i+j}| = (sum_j |c_j|) TV(u).
#     (On a small period offsets may coincide mod N; merged weights have sum |merged| <= sum |c_j|, still fine.)
#     In particular non-negative weights summing to 1 give sum |c_j| = 1: they are SUFFICIENT.
#  (=>, necessity)  Let W = max j - min j, M = W + 1, N = 2M, u_i = 1 for 0 <= i < M, 0 otherwise (period N).
#     TV(u) = 2.  The differences of u are +1 at i = N-1 and -1 at i = M-1; those of L u are
#     d_i = c_{N-1-i} - c_{M-1-i} (indices mod N); the two copies of the stencil occupy disjoint index windows of
#     length M, so TV(L u) = 2 sum_j |c_j|.  Hence TVD forces sum_j |c_j| <= 1.
#  Relation to "non-negative weights summing to 1": NECESSARY only together with consistency sum_j c_j = 1
#     (then sum |c_j| <= 1 = sum c_j forces every c_j >= 0); not necessary in general (c_0 = 1/2 is TVD).
#  REFUTED is therefore always backed by the explicit periodic step state above with TV growth.
# Exact decision for one choice:  sum_j |c_j(nu)| = max_{s in {+-1}^J} sum_j s_j c_j(nu), so
#     TVD on [lo,hi]  <=>  for every sign vector s:  1 - sum_j s_j c_j(nu) >= 0 on [lo,hi]   (Sturm, section 3).
# Box refutation at nu0:  min_box sum_j |c_j(nu0)| = sum_j min_{c_j(nu0) in [L_j,U_j]} |c_j(nu0)| (independent
#     coordinates), and TV(L u) for the step state is 2 sum_j |c_j(nu0)| >= 2 * that > 2 = TV(u).

def tv(v):
    N = len(v)
    return sum((abs(v[(i + 1) % N] - v[i]) for i in range(N)), ZERO)


def step_state(offsets, cvals):
    W = max(offsets) - min(offsets)
    M = W + 1
    N = 2 * M
    u = [ONE if i < M else ZERO for i in range(N)]
    un = [sum((cvals[j] * u[(i + j) % N] for j in offsets), ZERO) for i in range(N)]
    return N, u, un


def tvd_exact(prob, ch):
    lo, hi = prob.nu_lo, prob.nu_hi
    cp = cpolys_of(ch)
    nz = [j for j in prob.offsets if cp[j]]
    checked = 0
    for signs in itertools.product((1, -1), repeat=len(nz)):
        f = [ONE]
        for s, j in zip(signs, nz):
            f = psub(f, pscale(cp[j], s))                     # 1 - sum_j s_j c_j(nu)
        res = nonneg_on_interval(f, lo, hi)
        checked += 1
        if not res.ok:
            return False, res.point, dict(zip(nz, signs))
    return True, checked, None


def tvd_box_lower(prob, nu0):
    """min over the box of sum_j |c_j(nu0)| (exact)."""
    tot = ZERO
    for j in prob.offsets:
        L, U = cj_interval(prob.weights[j], nu0)
        tot += ZERO if L <= 0 <= U else min(abs(L), abs(U))
    return tot


def decide_tvd(prob):
    lo, hi = prob.nu_lo, prob.nu_hi
    cands = [choice_simplest(prob), choice_center(prob)]
    if has_box(prob):
        w1 = lp_order_witness(prob, 1)
        if w1 is not None:
            cands.append(w1)
    points = []
    for ch in dedupe(cands):
        ok, info, signs = tvd_exact(prob, ch)
        if ok:
            cert = {"criterion": "TVD <=> sum_j |c_j(nu)| <= 1 for all nu in range (proved in comments)",
                    "sign_vectors_checked_by_sturm": info}
            if has_box(prob):
                cert["witness"] = choice_json(ch)
            return "VERIFIED", "sum_j |c_j(nu)| <= 1 on nu_range (all sign patterns, Sturm)", cert
        points.append(info)
    points += [lo, hi] + [lo + (hi - lo) * Q(i, 8) for i in range(1, 8)]
    for nu0 in points:
        lb = tvd_box_lower(prob, nu0)
        if lb > 1:
            centre = {j: peval(ptrim([e.value for e in prob.weights[j]]), nu0) for j in prob.offsets}
            N, u, un = step_state(prob.offsets, centre)
            cert = {"nu0": fr(nu0), "min_over_box_sum_abs_c_j(nu0)": fr(lb),
                    "periodic_state": {"period_N": N, "u": [fr(v) for v in u], "TV(u)": fr(tv(u))},
                    "TV_after_one_step_lower_bound_over_box": fr(2 * lb),
                    "statement": "for every choice in the box TV(L u) = 2 sum_j |c_j(nu0)| >= bound > 2 = TV(u)"}
            if not has_box(prob):
                assert tv(un) == 2 * lb
            cert["printed_centre_step"] = {"u_next": [fr(v) for v in un], "TV(u_next)": fr(tv(un))}
            return "REFUTED", f"TV grows for the step state at nu = {fr(nu0)} for every choice in the box", cert
    return "UNKNOWN", "no witness satisfies sum|c_j| <= 1 and no single nu0 refutes the whole box", {}


# =====================================================================================================
# 11. von Neumann over the box
# =====================================================================================================
#
# Point refutation over the box at (x0, nu0), x0 in [-1,1]:  |g|^2 = Rr^2 + (1 - x0^2) S^2 with
#   Rr = sum_{j,k} c_{j,k} nu0^k T_{|j|}(x0),  S = sum_{j,k} c_{j,k} nu0^k sgn(j) U_{|j|-1}(x0)   (section 5),
#   both linear in the box coordinates, so their exact ranges [Rl,Rh], [Sl,Sh] over a (sub)box are computable;
#   |g|^2 >= minsq(Rl,Rh) + (1-x0^2) minsq(Sl,Sh)  (minsq = min of t^2 on the interval).  If this lower bound
#   exceeds 1 on every piece of a cover of the box (pieces from bisecting the widest coordinate), then
#   1 - |g|^2 < 0 at (x0, nu0) for every choice: REFUTED.

def minsq(l, h):
    return ZERO if l <= 0 <= h else min(l * l, h * h)


def vn_lower_bound(prob, box, x0, nu0):
    Rl = Rh = Sl = Sh = ZERO
    for j in prob.offsets:
        tj = peval(cheb_T(abs(j)), x0)
        uj = peval(sinj_factor(j), x0)
        for k in range(len(prob.weights[j])):
            l, h = box[(j, k)]
            w = nu0 ** k
            for coef, which in ((w * tj, 0), (w * uj, 1)):
                a, b = coef * l, coef * h
                if which == 0:
                    Rl += min(a, b)
                    Rh += max(a, b)
                else:
                    Sl += min(a, b)
                    Sh += max(a, b)
    return minsq(Rl, Rh) + (1 - x0 * x0) * minsq(Sl, Sh)


def vn_box_refute(prob, x0, nu0, max_pieces):
    full = {(j, k): (e.lo, e.hi) for j in prob.offsets for k, e in enumerate(prob.weights[j])}
    done, work = [], [full]
    while work:
        bx = work.pop()
        lb = vn_lower_bound(prob, bx, x0, nu0)
        if lb > 1:
            done.append((bx, lb))
            continue
        widest = max(bx, key=lambda key: bx[key][1] - bx[key][0])
        l, h = bx[widest]
        if h == l or len(done) + len(work) + 2 > max_pieces:
            return None
        m = (l + h) / 2
        a, b = dict(bx), dict(bx)
        a[widest] = (l, m)
        b[widest] = (m, h)
        work += [a, b]
    return done


def decide_vn(prob):
    lo, hi = prob.nu_lo, prob.nu_hi
    cands = [choice_simplest(prob), choice_center(prob)]
    if has_box(prob):
        for p in (2, 1):
            wit = lp_order_witness(prob, p)
            if wit is not None:
                cands.append(wit)
    points, reasons = [], []
    for ch in dedupe(cands):
        r = vn_exact(cpolys_of(ch), lo, hi)
        if r["status"] == "VERIFIED":
            cert = r["cert"]
            if has_box(prob):
                cert["witness"] = choice_json(ch)
            return "VERIFIED", r["reason"], cert
        if r["status"] == "REFUTED":
            points.append(r["point"])
        else:
            reasons.append(r["reason"])
            last_unknown = r
    grid = [(x, lo + (hi - lo) * Q(i, 4)) for x in (-ONE, Q(-1, 2), ZERO, Q(1, 2)) for i in range(5)]
    for idx, (x0, nu0) in enumerate(points + grid):
        pieces = vn_box_refute(prob, x0, nu0, VN_PIECES_MAX if idx < len(points) else 16)
        if pieces is not None:
            cert = {"x0_cos_theta": fr(x0), "nu0": fr(nu0),
                    "statement": "on every piece of a cover of the coefficient box, |g(x0,nu0)|^2 >= "
                                 "minsq(Re g) + (1-x0^2) minsq(Im g / sin theta) > 1, so 1-|g|^2 < 0",
                    "pieces": len(pieces)}
            if len(pieces) <= 8:
                cert["piece_lower_bounds_of_abs_g_squared"] = [fr(lb) for _, lb in pieces]
            if not has_box(prob):
                cert["one_minus_abs_g_squared_at_point"] = fr(1 - beval(abs_g_squared(
                    cpolys_of(choice_center(prob))), x0, nu0))
            return "REFUTED", f"1-|g|^2 < 0 at x=cos(theta)={fr(x0)}, nu={fr(nu0)} for every choice in the box", cert
    if reasons and not has_box(prob):
        return "UNKNOWN", reasons[0], last_unknown["cert"]
    return "UNKNOWN", ("no witness verified and no point refutes the whole box"
                       + (f"; witness attempts: {reasons}" if reasons else "")), {}


# =====================================================================================================
# 12. Driver
# =====================================================================================================

def decide(prob):
    prop = prob.prop
    if isinstance(prop, tuple):
        v, r, c = decide_order(prob, prop[1])
    elif prop == "positive":
        v, r, c = decide_positive(prob)
    elif prop == "von_neumann":
        v, r, c = decide_vn(prob)
    else:
        v, r, c = decide_tvd(prob)
    c = dict(c)
    c["nu_range"] = [fr(prob.nu_lo), fr(prob.nu_hi)]
    if prob.nu_printed:
        c["nu_range_note"] = ("nu_range ends given as printed decimals " + ", ".join(prob.nu_printed)
                              + " were taken at their exact printed values (the claim), not widened")
    if has_box(prob):
        c["box"] = {f"c[{j}][{k}]": [fr(e.lo), fr(e.hi)] for j in prob.offsets
                    for k, e in enumerate(prob.weights[j]) if e.printed}
    return {"verdict": v, "property": prob.prop_json, "reason": r, "certificate": c}


def run_obj(obj):
    prop_echo = obj.get("property") if isinstance(obj, dict) else None
    try:
        prob = parse_problem(obj)
    except Malformed as e:
        return {"verdict": "MALFORMED", "property": prop_echo, "reason": str(e), "certificate": {}}
    return decide(prob)


def run_text(text):
    try:
        obj = load_json_text(text)
    except Malformed as e:
        return {"verdict": "MALFORMED", "property": None, "reason": str(e), "certificate": {}}
    except ValueError as e:
        return {"verdict": "MALFORMED", "property": None, "reason": f"invalid JSON: {e}", "certificate": {}}
    return run_obj(obj)


# =====================================================================================================
# 13. Self-test
# =====================================================================================================

UPWIND = {"0": ["1", "-1"], "-1": ["0", "1"]}                                     # c0 = 1-nu, c-1 = nu
LW = {"-1": ["0", "1/2", "1/2"], "0": ["1", "0", "-1"], "1": ["0", "-1/2", "1/2"]}
FTCS = {"-1": ["0", "1/2"], "0": ["1"], "1": ["0", "-1/2"]}
LF = {"-1": ["1/2", "1/2"], "1": ["1/2", "-1/2"]}
# Beam-Warming (second-order upwind): c0 = (1-nu)(2-nu)/2, c-1 = nu(2-nu), c-2 = nu(nu-1)/2
BW = {"-2": ["0", "-1/2", "1/2"], "-1": ["0", "2", "-1"], "0": ["1", "-3/2", "1/2"]}
LW_PERT = {"-1": ["0", "1/2", "1/2"], "0": ["0.999", "0", "-1"], "1": ["0", "-1/2", "1/2"]}
LW_SHIFT = {"-1": ["0", "1/2", "1/2"], "0": ["1", "0", "-1"], "2": ["0", "-1/2", "1/2"]}
UPWIND_PRINTED = {"0": ["1", "-1"], "-1": ["0", "1.00"]}

PROPS = [("order1", {"order": 1}), ("order2", {"order": 2}), ("order3", {"order": 3}),
         ("positive", "positive"), ("von_neumann", "von_neumann"), ("tvd", "tvd")]

# Expected verdicts, derived by hand (order: order1, order2, order3, positive, von_neumann, tvd).
#  tau_m = sum_j c_j j^m - (-nu)^m.
EXPECTED = {
    # Upwind on [0,1]: tau_0 = 1-1 = 0, tau_1 = -nu+nu = 0, tau_2 = nu - nu^2 != 0 -> order 1 only.
    #  c0 = 1-nu >= 0, c-1 = nu >= 0 on [0,1] -> positive.  1-|g|^2 = 2 nu (1-nu)(1-x) >= 0 -> VN stable.
    #  Non-negative weights summing to 1 -> TVD.
    "upwind[0,1]": ("UPWIND", "0", "1", "VRRVVV"),
    # Lax-Wendroff: tau_0 = tau_1 = tau_2 = 0, tau_3 = -nu + nu^3 != 0 -> order 2, not 3.
    #  c1 = nu(nu-1)/2 = -1/8 at nu = 1/2 -> not positive.  1-|g|^2 = nu^2 (1-nu^2)(1-x)^2 >= 0 on [0,1].
    #  sum|c_j| = 1 + nu(1-nu) = 5/4 at nu=1/2 -> not TVD.
    "LW[0,1]": ("LW", "0", "1", "VVRRVR"),
    # LW on [0, 11/10]: same order/positivity/TVD; 1-|g|^2 = 4 (121/100)(1 - 121/100) < 0 at x=-1, nu=11/10.
    "LW[0,11/10]": ("LW", "0", "11/10", "VVRRRR"),
    # FTCS: tau_1 = -nu/2 - nu/2 + nu = 0, tau_2 = nu/2 - nu/2 - nu^2 != 0 -> order 1 only.
    #  c1 = -nu/2 < 0 at nu = 1.  |g|^2 = 1 + nu^2 sin^2 theta > 1 (e.g. x=0, nu=1) -> VN fails.
    #  sum|c_j| = 1 + nu > 1 at nu = 1 -> not TVD.
    "FTCS[0,1]": ("FTCS", "0", "1", "VRRRRR"),
    # Lax-Friedrichs: tau_1 = -(1+nu)/2 + (1-nu)/2 + nu = 0, tau_2 = 1 - nu^2 != 0 -> order 1 only.
    #  weights (1+-nu)/2 >= 0, sum 1 -> positive, TVD.  1-|g|^2 = (1-nu^2)(1-x^2) >= 0 -> VN.
    "LF[0,1]": ("LF", "0", "1", "VRRVVV"),
    # Beam-Warming on [0,2]: tau_2 = (2nu-nu^2) + 4(nu^2-nu)/2 - nu^2 = 0, tau_3 = 2nu - 3nu^2 + nu^3 != 0
    #  -> order 2, not 3.  c-2 = nu(nu-1)/2 < 0 on (0,1) -> not positive, and (consistent) not TVD.
    #  1-|g|^2 = nu (2-nu) (1-nu)^2 (1-x)^2 >= 0 on [0,2] -> VN stable.
    "BW[0,2]": ("BW", "0", "2", "VVRRVR"),
    # LW with c_{0,0} printed 0.999 = [0.9985, 0.9995]: tau_0 has constant term c_{0,0} - 1 != 0 for every
    #  choice -> fails the order-0 (consistency) identity, so every order p >= 1 is REFUTED.
    #  c1 = nu(nu-1)/2 is exact and negative at 1/2 -> not positive.
    #  VN: at nu = 1, x = -1: g = c_{0,0} - 2 in [-1.0015, -1.0005] -> |g|^2 > 1 -> REFUTED for the whole box.
    #  TVD: sum|c_j(1/2)| >= 3/8 + (0.9985 - 1/4) + 1/8 = 1.2485 > 1 -> REFUTED.
    "LW_pert[0,1]": ("LW_PERT", "0", "1", "RRRRRR"),
    # LW with the +1 offset moved to +2: tau_1 = -(nu+nu^2)/2 + (nu^2-nu) + nu = -nu/2 + nu^2/2 != 0
    #  -> no order >= 1.  c2 < 0 at 1/2 -> not positive; sum|c(1/2)| = 3/8 + 3/4 + 1/8 = 5/4 -> not TVD.
    #  VN: near x = 1, 1-|g|^2 ~ theta^2 (M2 - M1^2) with M1 = sum j c_j, M2 = sum j^2 c_j; at nu = 1/2:
    #  M1 = -5/8, M2 = -1/8, M2 - M1^2 < 0 -> unstable -> REFUTED.
    "LW_shift[0,1]": ("LW_SHIFT", "0", "1", "RRRRRR"),
    # Upwind with c_{-1,1} printed 1.00 = [0.995, 1.005]: the exact choice 1 (simplest rational) is upwind,
    #  so order 1, positive, VN, TVD are VERIFIED with that witness; order 2 needs sum j^2 c_{j,1} = 0 at nu^1,
    #  i.e. c_{-1,1} = 0, impossible in the box -> REFUTED (and order 3 likewise).
    "upwind_printed[0,1]": ("UPWIND_PRINTED", "0", "1", "VRRVVV"),
}

SCHEMES = {"UPWIND": UPWIND, "LW": LW, "FTCS": FTCS, "LF": LF, "BW": BW, "LW_PERT": LW_PERT,
           "LW_SHIFT": LW_SHIFT, "UPWIND_PRINTED": UPWIND_PRINTED}


def _poly_from_strs(lst):
    return ptrim([parse_num(s).value for s in lst])


def _apply_scheme_to_polynomial(cpolys, nu, coeffs_u):
    """Return (scheme applied to u at x=0 with h=1) - u(-nu) for u(x) = sum coeffs_u[q] x^q (exact)."""
    u = ptrim(coeffs_u)
    val = sum((peval(c, nu) * peval(u, Q(j)) for j, c in cpolys.items()), ZERO)
    return val - peval(u, -nu)


def selftest():
    import time
    # --- derivation checks: order conditions (Taylor) on upwind and Lax-Wendroff -------------------------
    up = {int(j): _poly_from_strs(v) for j, v in UPWIND.items()}
    lw = {int(j): _poly_from_strs(v) for j, v in LW.items()}
    tu = taylor_residuals(up, 3)
    assert tu[0] == [] and tu[1] == [] and tu[2] == [ZERO, ONE, -ONE]        # tau_2 = nu - nu^2 (hand-derived)
    tl = taylor_residuals(lw, 3)
    assert tl[0] == tl[1] == tl[2] == [] and tl[3] == [ZERO, -ONE, ZERO, ONE]  # tau_3 = -nu + nu^3
    # independent check: a scheme of order p is exact on polynomials of degree <= p
    for nu in (Q(1, 3), Q(3, 4)):
        assert _apply_scheme_to_polynomial(up, nu, [Q(2), Q(5)]) == 0           # degree 1: exact
        assert _apply_scheme_to_polynomial(up, nu, [0, 0, ONE]) != 0            # degree 2: not exact
        assert _apply_scheme_to_polynomial(lw, nu, [ONE, Q(-2), Q(7)]) == 0     # degree 2: exact
        assert _apply_scheme_to_polynomial(lw, nu, [0, 0, 0, ONE]) != 0         # degree 3: not exact
    # --- |g|^2 two ways, and hand-derived 1-|g|^2 -----------------------------------------------------
    x1m = b_from_x([ONE, -ONE])                                             # (1 - x)
    nu_ = b_from_nu([ZERO, ONE])
    for sch in (UPWIND, LW, FTCS, LF, BW, LW_SHIFT):
        cp = {int(j): _poly_from_strs(v) for j, v in sch.items()}
        assert abs_g_squared(cp) == abs_g_squared_via_RS(cp)
    assert one_minus_g2(up) == bmul(b_from_nu([ZERO, Q(2), Q(-2)]), x1m)                    # 2nu(1-nu)(1-x)
    assert one_minus_g2(lw) == bmul(b_from_nu([0, 0, ONE, 0, -ONE]), bmul(x1m, x1m))        # nu^2(1-nu^2)(1-x)^2
    bw = {int(j): _poly_from_strs(v) for j, v in BW.items()}
    bwf = pmul(pmul([ZERO, ONE], [Q(2), -ONE]), ppow([ONE, -ONE], 2))                       # nu(2-nu)(1-nu)^2
    assert one_minus_g2(bw) == bmul(b_from_nu(bwf), bmul(x1m, x1m))
    lf = {int(j): _poly_from_strs(v) for j, v in LF.items()}
    assert one_minus_g2(lf) == bmul(b_from_nu([ONE, 0, -ONE]), b_from_x([ONE, 0, -ONE]))     # (1-nu^2)(1-x^2)
    ft = {int(j): _poly_from_strs(v) for j, v in FTCS.items()}
    assert one_minus_g2(ft) == bmul(bmul(nu_, nu_), b_from_x([-ONE, 0, ONE]))               # -nu^2(1-x^2)
    # --- TVD step state: TV(Lu) = 2 sum|c_j| --------------------------------------------------------
    for cp in (lw, bw, ft):
        offs = sorted(cp)
        cv = {j: peval(cp[j], Q(1, 3)) for j in offs}
        N, u, un = step_state(offs, cv)
        assert tv(u) == 2 and tv(un) == 2 * sum(abs(v) for v in cv.values())
    # --- small unit checks: Sturm, Yun, simplest rational, LP ----------------------------------------
    assert nonneg_on_interval([Q(1, 4), -ONE, ONE], 0, 1).ok                # (nu - 1/2)^2 >= 0
    r = nonneg_on_interval([Q(-2), 0, ONE], 0, 2)                           # nu^2 - 2
    assert not r.ok and peval([Q(-2), 0, ONE], r.point) < 0
    r = nonneg_on_interval(pmul([Q(-1, 3), ONE], [Q(-2, 3), ONE]), 0, 1)    # (nu-1/3)(nu-2/3) < 0 between
    assert not r.ok and Q(1, 3) < r.point < Q(2, 3)
    assert squarefree_decomposition(pmul(ppow([-ONE, ONE], 2), [ONE, ONE])) == [([ONE, ONE], 1), ([-ONE, ONE], 2)]
    assert simplest_in(Q(9985, 10000), Q(9995, 10000)) == Q(666, 667)
    assert simplest_in(Q(995, 1000), Q(1005, 1000)) == 1
    st = lp_box_feasible([[ONE, ONE]], [ONE], [Q(915, 1000), Q(5, 100)], [Q(925, 1000), Q(15, 100)])
    assert st[0] == "feasible"
    st = lp_box_feasible([[ONE, ONE]], [ONE], [ZERO, ZERO], [Q(1, 4), Q(1, 4)])
    assert st[0] == "infeasible"
    # --- MALFORMED handling ---------------------------------------------------------------------------
    for bad in ({"weights": {}, "nu_range": ["0", "1"], "property": "tvd"},
                {"weights": {"1.5": ["1"]}, "nu_range": ["0", "1"], "property": "tvd"},
                {"weights": {"0": ["1/0"]}, "nu_range": ["0", "1"], "property": "tvd"},
                {"weights": {"0": ["abc"]}, "nu_range": ["0", "1"], "property": "tvd"},
                {"weights": {"0": ["1"]}, "nu_range": ["1", "0"], "property": "tvd"},
                {"weights": {"0": ["1"]}, "nu_range": ["0", "1"], "property": {"order": 0}},
                {"weights": {"0": ["1"], "+0": ["1"]}, "nu_range": ["0", "1"], "property": "tvd"}):
        assert run_obj(bad)["verdict"] == "MALFORMED", bad
    assert run_text('{"weights": {"0": ["1"], "0": ["1"]}, "nu_range": ["0","1"], "property": "tvd"}'
                    )["verdict"] == "MALFORMED"
    out = run_obj({"weights": UPWIND, "nu_range": ["0.0", "1.0"], "property": "positive"})
    assert out["verdict"] == "VERIFIED" and "nu_range_note" in out["certificate"]

    # --- the verdict table ---------------------------------------------------------------------------
    rows, failures = [], 0
    code = {"V": "VERIFIED", "R": "REFUTED", "U": "UNKNOWN"}
    for case, (sname, lo, hi, exp) in EXPECTED.items():
        for (pname, prop), e in zip(PROPS, exp):
            inp = {"weights": SCHEMES[sname], "nu_range": [lo, hi], "property": prop}
            t0 = time.perf_counter()
            res = run_text(json.dumps(inp))
            dt = time.perf_counter() - t0
            ok = res["verdict"] == code[e] and dt < 60
            failures += not ok
            rows.append((case, pname, code[e], res["verdict"], f"{dt:.2f}s", "ok" if ok else "FAIL"))
    w = [max(len(str(r[i])) for r in rows + [("case", "property", "expected", "got", "time", "")])
         for i in range(6)]
    hdr = ("case", "property", "expected", "got", "time", "")
    print("  ".join(str(h).ljust(w[i]) for i, h in enumerate(hdr)))
    for r in rows:
        print("  ".join(str(v).ljust(w[i]) for i, v in enumerate(r)))
    print(f"{len(rows) - failures}/{len(rows)} cases passed")
    assert failures == 0, f"{failures} self-test cases failed"


def main():
    ap = argparse.ArgumentParser(description="Exact checker for explicit linear 1-D advection stencils")
    ap.add_argument("input", nargs="?", help="input JSON file")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    if not args.input:
        ap.error("input file required (or --selftest)")
    try:
        with open(args.input, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as e:
        print(json.dumps({"verdict": "MALFORMED", "property": None, "reason": f"cannot read input: {e}",
                          "certificate": {}}))
        return
    print(json.dumps(run_text(text)))


if __name__ == "__main__":
    main()
