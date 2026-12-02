#!/usr/bin/env python3
"""
secondmethod_rk.py -- independent ("second method") checker for explicit Runge-Kutta tableaux.

Standard library only.  Every decision is made in exact rational arithmetic (fractions.Fraction);
floats appear only in the self-test timing column (human-readable printing).

Usage
    python secondmethod_rk.py input.json      -> prints one JSON line
    python secondmethod_rk.py --selftest      -> runs the built-in self-test and prints a summary table

Input JSON
    {"A": [[...],...], "b": [...], "c": [...] | null,
     "property": {"order": p} | {"ssp_coefficient": "<value>"}}
    Entries are strings: exact rationals ("0", "1/6", "-3/4") denote points; printed decimals
    ("0.391752226571890", d digits after the point) denote [v - 5*10^-(d+1), v + 5*10^-(d+1)].
    JSON integers are accepted as exact values; JSON floats are rejected (MALFORMED).

Conventions / documented choices
  * Structure: A must be s x s with every entry on or above the diagonal denoting the value 0.
    An exact "0" is required there, EXCEPT that a printed decimal whose printed value is 0
    (e.g. "0.000000000000000") is accepted and treated as the structural (exact) zero of an explicit
    method.  Any nonzero entry on/above the diagonal -> MALFORMED.  b (and c if given) have length s.
  * Variables of the box: a[i,j] (j < i), b[i], and c[i] if c is given (1-based names in output).
  * Elementary weights use A only:  Phi_i(tau) = 1,
        Phi_i([t_1,...,t_k]) = prod_{l=1..k} ( sum_{j<i} a_ij Phi_j(t_l) ),
    and the order condition for tree t is  sum_i b_i Phi_i(t) = 1/gamma(t),
        gamma(tau) = 1,  gamma([t_1..t_k]) = |t| * prod_l gamma(t_l).
    If c is given, the conditions  c_i - sum_j a_ij = 0  (i = 1..s) are appended to the system.
  * REFUTED (order): natural interval extension of the nested formula above over the box, with
    recursive bisection of the widest entry (depth <= 6, i.e. <= 64 pieces covering B per condition).
  * VERIFIED (order), tried in this sequence:
      1. point box: plain exact evaluation of every condition;
      2. exact rational witness: the tableau of "simplest rationals" in each entry interval (smallest
         denominator, Stern-Brocot), then the tableau of printed values; if every condition holds
         exactly at one of them, it is an exact tableau in B with the property;
      3. Poincare-Miranda on a square subsystem (see `try_miranda` for the free-variable rule);
    the interval-Newton alternative is NOT implemented; failures give UNKNOWN.
  * SSP coefficient: exact tableaux only; see `ssp_analysis`.  The monotonicity of the feasible set
    in r (if r is feasible then every r' in [0, r] is feasible; Kraaijevanger 1991) is relied upon and
    additionally sanity-checked on one sample point in every sign-constant interval.

Shu-Osher input (extension)
    {"shu_osher": {"alpha": [[a10], [a20, a21], ...], "beta": [[b10], [b20, b21], ...]},
     "property": {"order": p} | {"ssp_coefficient": "<value>"}}
    Row i (i = 1..s) has i entries alpha_{i,0..i-1}, beta_{i,0..i-1};
        u^(0) = u^n,  u^(i) = sum_{k<i} (alpha_{i,k} u^(k) + dt beta_{i,k} F(u^(k))),  u^{n+1} = u^(s).
    Entries as above (exact points or half-ulp decimal intervals); a decimal printed as zero keeps its
    interval (no structural-zero rule here); only exact rationals such as "0" are points.
  * Semantics: P holds iff SOME exact (alpha, beta) in the box B satisfies the consistency conditions
    sum_k alpha_{i,k} = 1 (i = 1..s) AND the derived Butcher tableau has P.
  * Butcher coefficients are derived exactly by recursive substitution (see `so_derive`):
        G[i][j] = beta_{i,j} + sum_{k=j+1}^{i-1} alpha_{i,k} G[k][j],   a_{i,j} = G[i-1][j-1],
        b_j = G[s][j-1];  evaluated with numbers, intervals or polynomials as needed.
  * Order: conditions = consistency rows (first) + tree conditions on the derived (A, b).  Same
    REFUTED / VERIFIED ladder as above (variables = all alpha/beta entries; Miranda free entries
    are chosen among the decimal entries).  If that ends in UNKNOWN, a second refutation is tried:
    an adaptive cover of B in which every piece has SOME condition whose enclosure excludes its
    target (`try_refute_cover`; budget COVER_MAX_BOXES boxes).
  * SSP: all entries exact -> consistency checked exactly (violated -> REFUTED), Butcher tableau
    derived, existing exact method.  Any decimal entry -> UNKNOWN('ssp on box not implemented').
  * Note on the self-test decimal cases: integers 0, 1 are kept exact ("0", "1").  If they are
    printed "0.0"/"1.0" (intervals of half-width 0.05) the 4th-digit-typo box provably contains an
    exact order-3 scheme (Miranda certificate) and REFUTED would be false; a self-test case shows this.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Optional

# ----------------------------------------------------------------------------------------------
# Formatting helpers (exact)
# ----------------------------------------------------------------------------------------------


def fmt(x) -> str:
    """Rational -> "n/d" string (always with a denominator)."""
    x = F(x)
    return f"{x.numerator}/{x.denominator}"


def fmt_iv(lo, hi) -> list:
    return [fmt(lo), fmt(hi)]


def dec_string(x: F, d: int) -> str:
    """Exact rational -> printed decimal with d digits (round half even on x*10^d). Used only to
    build self-test inputs."""
    n = round(x * 10 ** d)
    sign = "-" if n < 0 else ""
    n = abs(n)
    ip, fp = divmod(n, 10 ** d)
    return f"{sign}{ip}.{str(fp).zfill(d)}"


def approx_str(x: F, digits: int = 20) -> str:
    """Human-readable decimal of an exact rational WITHOUT floats (truncated)."""
    return dec_string(F(x), digits)


# ----------------------------------------------------------------------------------------------
# Parsing of entries
# ----------------------------------------------------------------------------------------------

_RAT = re.compile(r"^\s*([+-]?\d+)(?:/(\d+))?\s*$")
_DEC = re.compile(r"^\s*([+-]?)(\d+)\.(\d+)\s*$")


class Malformed(Exception):
    pass


@dataclass
class Entry:
    text: str
    lo: F
    hi: F
    value: F          # printed / exact value (midpoint of the interval)
    exact: bool


def parse_entry(v, where: str) -> Entry:
    """String -> interval.  Exact rational n/d: point [n/d, n/d].
    Printed decimal with d fractional digits, value v:  [v - 5*10^-(d+1), v + 5*10^-(d+1)]."""
    if isinstance(v, bool):
        raise Malformed(f"{where}: boolean is not a number")
    if isinstance(v, int):
        x = F(v)
        return Entry(str(v), x, x, x, True)
    if isinstance(v, tuple) and v and v[0] == "__float__":
        raise Malformed(f"{where}: JSON float {v[1]} not allowed (entries must be strings; no floats)")
    if not isinstance(v, str):
        raise Malformed(f"{where}: entry must be a string (got {type(v).__name__})")
    m = _RAT.match(v)
    if m:
        num = int(m.group(1))
        den = int(m.group(2)) if m.group(2) is not None else 1
        if den == 0:
            raise Malformed(f"{where}: zero denominator in {v!r}")
        x = F(num, den)
        return Entry(v, x, x, x, True)
    m = _DEC.match(v)
    if m:
        sign = -1 if m.group(1) == "-" else 1
        d = len(m.group(3))
        val = sign * F(int(m.group(2) + m.group(3)), 10 ** d)
        half = F(5, 10 ** (d + 1))       # half a unit in the last printed place
        return Entry(v, val - half, val + half, val, False)
    raise Malformed(f"{where}: cannot parse entry {v!r}")


# ----------------------------------------------------------------------------------------------
# Rooted trees (Butcher)
# ----------------------------------------------------------------------------------------------
# A rooted tree is the sorted tuple of its children's subtrees; the single vertex tau is ().


def tree_order(t) -> int:
    """|t| = 1 + sum |children|."""
    return 1 + sum(tree_order(u) for u in t)


def tree_gamma(t) -> int:
    """gamma(t) = |t| * prod_children gamma(child)  (density)."""
    g = tree_order(t)
    for u in t:
        g *= tree_gamma(u)
    return g


def tree_str(t) -> str:
    """tau -> "t";  [t1,...,tk] -> "[s(t1),...,s(tk)]"."""
    if t == ():
        return "t"
    return "[" + ",".join(tree_str(u) for u in t) + "]"


def _canon(children) -> tuple:
    return tuple(sorted(children))


def _add_leaf_everywhere(t) -> set:
    """All trees obtained from t by attaching one new leaf to one vertex (canonicalised)."""
    out = {_canon(t + ((),))}                     # new leaf attached at the root
    for k, u in enumerate(t):                     # or somewhere inside child k
        for u2 in _add_leaf_everywhere(u):
            out.add(_canon(t[:k] + (u2,) + t[k + 1:]))
    return out


def trees_up_to(p: int) -> list:
    """All rooted trees with 1 <= |t| <= p, grouped by order, deterministic order.
    Every tree of order n arises from some tree of order n-1 by adding a leaf (remove any leaf)."""
    by_order = {1: {()}}
    for n in range(2, p + 1):
        nxt = set()
        for t in by_order[n - 1]:
            nxt |= _add_leaf_everywhere(t)
        by_order[n] = nxt
    out = []
    for n in range(1, p + 1):
        out.extend(sorted(by_order[n], key=lambda t: (tree_str(t))))
    return out


# Number of order conditions (trees with |t| <= p) for p = 1..5 -- the counts 1,2,4,8,17 of the brief
# are these cumulative numbers; per exact order the counts are 1,1,2,4,9.
EXPECTED_TREE_COUNTS = [1, 2, 4, 8, 17]
EXPECTED_TREES_PER_ORDER = [1, 1, 2, 4, 9]


def assert_tree_counts():
    ts = trees_up_to(5)
    per = [sum(1 for t in ts if tree_order(t) == n) for n in range(1, 6)]
    cum = [len(trees_up_to(p)) for p in range(1, 6)]
    assert per == EXPECTED_TREES_PER_ORDER, per
    assert cum == EXPECTED_TREE_COUNTS, cum
    return cum


# ----------------------------------------------------------------------------------------------
# Exact interval arithmetic
# ----------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Interval:
    lo: F
    hi: F

    def __add__(self, o):
        # [a,b] + [c,d] = [a+c, b+d]
        if isinstance(o, Interval):
            return Interval(self.lo + o.lo, self.hi + o.hi)
        if isinstance(o, (int, F)):
            return Interval(self.lo + o, self.hi + o)
        return NotImplemented

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, o):
        if isinstance(o, (Interval, int, F)):
            return self + (-o)
        return NotImplemented

    def __rsub__(self, o):
        if isinstance(o, (int, F)):
            return (-self) + o
        return NotImplemented

    def __mul__(self, o):
        # [a,b]*[c,d] = [min(ac,ad,bc,bd), max(...)]
        if isinstance(o, Interval):
            ps = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
            return Interval(min(ps), max(ps))
        if isinstance(o, (int, F)):
            a, b = self.lo * o, self.hi * o
            return Interval(min(a, b), max(a, b))
        return NotImplemented

    __rmul__ = __mul__


def to_iv(x) -> Interval:
    if isinstance(x, Interval):
        return x
    x = F(x)
    return Interval(x, x)


def ipow(x, e: int) -> Interval:
    """Tight enclosure of {y^e : y in x}: for even e and 0 in x it is [0, max(|lo|,|hi|)^e];
    otherwise y^e is monotone on x (odd e) or on |x| (even e)."""
    x = to_iv(x)
    if e == 0:
        return Interval(F(1), F(1))
    a, b = x.lo ** e, x.hi ** e
    if e % 2 == 1:
        return Interval(a, b)
    if x.lo <= 0 <= x.hi:
        return Interval(F(0), max(a, b))
    return Interval(min(a, b), max(a, b))


# ----------------------------------------------------------------------------------------------
# Sparse multivariate polynomials with rational coefficients (optionally truncated in degree)
# ----------------------------------------------------------------------------------------------
# monomial = sorted tuple of (variable_position, exponent); () is the constant monomial.


def mono_mul(m1, m2):
    """x^a * x^b = x^(a+b)."""
    if not m1:
        return m2
    if not m2:
        return m1
    d = dict(m1)
    for v, e in m2:
        d[v] = d.get(v, 0) + e
    return tuple(sorted(d.items()))


def mono_deg(m) -> int:
    return sum(e for _, e in m)


@dataclass
class Poly:
    terms: dict
    maxdeg: Optional[int] = None   # if set, monomials of total degree > maxdeg are dropped (jets)

    def __add__(self, o):
        if isinstance(o, Poly):
            t = dict(self.terms)
            for m, c in o.terms.items():
                nc = t.get(m, 0) + c
                if nc:
                    t[m] = nc
                else:
                    t.pop(m, None)
            return Poly(t, self.maxdeg if self.maxdeg is not None else o.maxdeg)
        if isinstance(o, (int, F)):
            if o == 0:
                return self
            t = dict(self.terms)
            nc = t.get((), 0) + o
            if nc:
                t[()] = nc
            else:
                t.pop((), None)
            return Poly(t, self.maxdeg)
        return NotImplemented

    __radd__ = __add__

    def __neg__(self):
        return Poly({m: -c for m, c in self.terms.items()}, self.maxdeg)

    def __sub__(self, o):
        if isinstance(o, (Poly, int, F)):
            return self + (-o)
        return NotImplemented

    def __rsub__(self, o):
        if isinstance(o, (int, F)):
            return (-self) + o
        return NotImplemented

    def __mul__(self, o):
        if isinstance(o, Poly):
            md = self.maxdeg if self.maxdeg is not None else o.maxdeg
            t = {}
            for m1, c1 in self.terms.items():
                d1 = mono_deg(m1)
                for m2, c2 in o.terms.items():
                    if md is not None and d1 + mono_deg(m2) > md:
                        continue
                    m = mono_mul(m1, m2)
                    t[m] = t.get(m, 0) + c1 * c2
            return Poly({m: c for m, c in t.items() if c}, md)
        if isinstance(o, (int, F)):
            if o == 0:
                return Poly({}, self.maxdeg)
            return Poly({m: c * o for m, c in self.terms.items()}, self.maxdeg)
        return NotImplemented

    __rmul__ = __mul__

    def const(self) -> F:
        return F(self.terms.get((), 0))

    def lin(self, v: int) -> F:
        return F(self.terms.get(((v, 1),), 0))


def as_poly(x) -> Poly:
    if isinstance(x, Poly):
        return x
    x = F(x)
    return Poly({(): x} if x else {})


def poly_enclose(p: Poly, box: list) -> Interval:
    """Enclosure of p over a box: sum_mono coef * prod_v ipow(box_v, e_v) (exact interval arithmetic)."""
    lo, hi = F(0), F(0)
    for m, c in p.terms.items():
        t = Interval(F(c), F(c))
        for v, e in m:
            t = t * ipow(box[v], e)
        lo += t.lo
        hi += t.hi
    return Interval(lo, hi)


# ----------------------------------------------------------------------------------------------
# Exact linear algebra over Q
# ----------------------------------------------------------------------------------------------


def gauss_solve(M: list, rhs: list):
    """Solve M y = rhs exactly (Gaussian elimination, largest-|.| pivot). None if singular."""
    n = len(M)
    a = [list(map(F, row)) + [F(r)] for row, r in zip(M, rhs)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        if a[piv][col] == 0:
            return None
        a[col], a[piv] = a[piv], a[col]
        for r in range(n):
            if r != col and a[r][col] != 0:
                f = a[r][col] / a[col][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [a[i][n] / a[i][i] for i in range(n)]


def gauss_inverse(M: list):
    n = len(M)
    cols = []
    for k in range(n):
        e = [F(int(i == k)) for i in range(n)]
        y = gauss_solve(M, e)
        if y is None:
            return None
        cols.append(y)
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def determinant(M: list) -> F:
    """det M by exact elimination."""
    n = len(M)
    a = [list(map(F, row)) for row in M]
    det = F(1)
    for col in range(n):
        piv = next((r for r in range(col, n) if a[r][col] != 0), None)
        if piv is None:
            return F(0)
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
            det = -det
        det *= a[col][col]
        for r in range(col + 1, n):
            if a[r][col] != 0:
                f = a[r][col] / a[col][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return det


def round_rel(x: F, bits: int) -> F:
    """Round x to `bits` significant bits: nearest multiple of 2^(floor(log2|x|) - bits)."""
    x = F(x)
    if x == 0:
        return x
    e = abs(x.numerator).bit_length() - x.denominator.bit_length()
    q = F(2) ** (e - bits)
    return round(x / q) * q


def round_grid(x: F, q: F) -> F:
    """Nearest multiple of the grid quantum q > 0."""
    return round(F(x) / q) * q


def floor_pow2(x: F) -> F:
    """Largest 2^e <= x  (x > 0)."""
    e = x.numerator.bit_length() - x.denominator.bit_length()
    while F(2) ** e > x:
        e -= 1
    while F(2) ** (e + 1) <= x:
        e += 1
    return F(2) ** e


def simplest_between(lo: F, hi: F) -> F:
    """Rational with the smallest denominator in [lo, hi] (continued fractions / Stern-Brocot)."""
    lo, hi = F(lo), F(hi)
    if lo <= 0 <= hi:
        return F(0)
    if hi < 0:
        return -simplest_between(-hi, -lo)
    fl = lo.numerator // lo.denominator
    if fl == lo:
        return F(fl)
    if hi.numerator // hi.denominator > fl:      # an integer lies in (lo, hi]
        return F(fl + 1)
    # same integer part: x = fl + 1/y with y in [1/(hi-fl), 1/(lo-fl)]
    return fl + 1 / simplest_between(1 / (hi - fl), 1 / (lo - fl))


# ----------------------------------------------------------------------------------------------
# Tableau context and generic evaluation of the condition system
# ----------------------------------------------------------------------------------------------


@dataclass
class Var:
    name: str
    lo: F
    hi: F
    value: F   # printed/exact value

    @property
    def point(self) -> bool:
        return self.lo == self.hi


@dataclass
class Cond:
    kind: str          # 'tree' or 'c'
    name: str
    target: F
    tree: tuple = ()
    i: int = -1


@dataclass
class Ctx:
    s: int
    vars: list
    aid: list          # aid[i][j] = var index of a_ij for j < i
    bid: list
    cid: Optional[list]
    conds: list = field(default_factory=list)
    # Shu-Osher form only: so_alpha[i-1][k] / so_beta[i-1][k] = var index of alpha_{i,k} / beta_{i,k}
    # (i = 1..s, k = 0..i-1).  When set, aid/bid are unused: A and b are DERIVED from the leaves by
    # `so_derive` inside `lhs_values`.
    so_alpha: Optional[list] = None
    so_beta: Optional[list] = None


def _is_zero(x) -> bool:
    return isinstance(x, (int, F)) and x == 0


def _is_one(x) -> bool:
    return isinstance(x, (int, F)) and x == 1


def smul(x, y):
    if _is_zero(x) or _is_zero(y):
        return F(0)
    if _is_one(x):
        return y
    if _is_one(y):
        return x
    return x * y


def sadd(x, y):
    if _is_zero(x):
        return y
    if _is_zero(y):
        return x
    return x + y


def lhs_values(ctx: Ctx, leaf: list, which=None) -> list:
    """Left sides of the selected conditions, for leaf values of any ring-like type
    (Fraction, Interval, Poly).  Implements
        W_i(u)  = sum_{j<i} a_ij Phi_j(u)
        Phi_i(t) = prod_{u child of t} W_i(u)          (Phi_i(tau) = 1)
        tree condition lhs:  sum_i b_i Phi_i(t)
        c condition lhs:     c_i - sum_{j<i} a_ij.
    Shu-Osher contexts (ctx.so_alpha set): a_ij and b_i are first derived from the alpha/beta leaves
    by the recurrence of `so_derive` (same ring operations), and
        consistency condition lhs (kind 'cons', row i):  sum_{k<i} alpha_{i,k}   (target 1)."""
    s = ctx.s
    if ctx.so_alpha is not None:
        al = [[leaf[v] for v in row] for row in ctx.so_alpha]
        be = [[leaf[v] for v in row] for row in ctx.so_beta]
        A, b = so_derive(al, be)
    else:
        A = [[leaf[ctx.aid[i][j]] for j in range(i)] for i in range(s)]
        b = [leaf[k] for k in ctx.bid]
    memo_phi, memo_w = {}, {}

    def w(u):
        if u not in memo_w:
            ph = phi(u)
            row = []
            for i in range(s):
                acc = F(0)
                for j in range(i):
                    acc = sadd(acc, smul(A[i][j], ph[j]))
                row.append(acc)
            memo_w[u] = row
        return memo_w[u]

    def phi(t):
        if t not in memo_phi:
            res = [F(1)] * s
            for u in t:
                wu = w(u)
                res = [smul(res[i], wu[i]) for i in range(s)]
            memo_phi[t] = res
        return memo_phi[t]

    idx = range(len(ctx.conds)) if which is None else which
    out = []
    for k in idx:
        cd = ctx.conds[k]
        if cd.kind == "tree":
            ph = phi(cd.tree)
            acc = F(0)
            for i in range(s):
                acc = sadd(acc, smul(b[i], ph[i]))
        elif cd.kind == "cons":
            # sum_{k=0}^{i-1} alpha_{i,k}   (row i = cd.i + 1)
            acc = F(0)
            for k2 in range(cd.i + 1):
                acc = sadd(acc, leaf[ctx.so_alpha[cd.i][k2]])
        else:
            i = cd.i
            acc = leaf[ctx.cid[i]]
            for j in range(i):
                acc = acc - A[i][j] if not _is_zero(A[i][j]) else acc
        out.append(acc)
    return out


def build_ctx(A_e, b_e, c_e, p: Optional[int]) -> Ctx:
    s = len(b_e)
    vars_ = []
    aid = [[None] * s for _ in range(s)]
    for i in range(s):
        for j in range(i):
            e = A_e[i][j]
            aid[i][j] = len(vars_)
            vars_.append(Var(f"a[{i+1},{j+1}]", e.lo, e.hi, e.value))
    bid = []
    for i in range(s):
        bid.append(len(vars_))
        vars_.append(Var(f"b[{i+1}]", b_e[i].lo, b_e[i].hi, b_e[i].value))
    cid = None
    if c_e is not None:
        cid = []
        for i in range(s):
            cid.append(len(vars_))
            vars_.append(Var(f"c[{i+1}]", c_e[i].lo, c_e[i].hi, c_e[i].value))
    ctx = Ctx(s, vars_, aid, bid, cid)
    if p is not None:
        for t in trees_up_to(p):
            ctx.conds.append(Cond("tree", f"sum_i b_i Phi_i({tree_str(t)}) = 1/{tree_gamma(t)}",
                                  F(1, tree_gamma(t)), tree=t))
        if cid is not None:
            for i in range(s):
                ctx.conds.append(Cond("c", f"c[{i+1}] - sum_j a[{i+1},j] = 0", F(0), i=i))
    return ctx


# ----------------------------------------------------------------------------------------------
# Order: refutation by interval enclosure over (a cover of) the box
# ----------------------------------------------------------------------------------------------

REFUTE_DEPTH = 6   # at most 2^6 = 64 pieces per condition


def box_leaves(box: list) -> list:
    return [lo if lo == hi else Interval(lo, hi) for (lo, hi) in box]


def box_json(ctx: Ctx, box: list) -> dict:
    return {ctx.vars[v].name: fmt_iv(lo, hi) for v, (lo, hi) in enumerate(box)}


def try_refute(ctx: Ctx, k: int):
    """Return list of (sub-box, enclosure) covering B with every enclosure excluding the target of
    condition k, or None.  Bisection of the widest entry; each split keeps the union = parent box."""
    target = ctx.conds[k].target

    def rec(box, depth):
        enc = to_iv(lhs_values(ctx, box_leaves(box), [k])[0])
        if enc.hi < target or enc.lo > target:          # target not in enclosure
            return [(box, enc)]
        if depth == 0:
            return None
        widths = [hi - lo for (lo, hi) in box]
        v = max(range(len(box)), key=lambda q: (widths[q], -q))
        if widths[v] == 0:
            return None
        lo, hi = box[v]
        mid = (lo + hi) / 2
        left = rec(box[:v] + [(lo, mid)] + box[v + 1:], depth - 1)
        if left is None:
            return None
        right = rec(box[:v] + [(mid, hi)] + box[v + 1:], depth - 1)
        if right is None:
            return None
        return left + right

    full = [(x.lo, x.hi) for x in ctx.vars]
    return rec(full, REFUTE_DEPTH)


# ----------------------------------------------------------------------------------------------
# Order: verification
# ----------------------------------------------------------------------------------------------


def residuals_at(ctx: Ctx, x: list) -> list:
    """Exact f_k(x) = lhs_k(x) - target_k at a rational point."""
    vals = lhs_values(ctx, x)
    return [F(v) - cd.target for v, cd in zip(vals, ctx.conds)]


def jets(ctx: Ctx, x: list, free: list, maxdeg: Optional[int]):
    """Polynomials f_k(x + u) - target_k in the shift variables u_q (q = position in `free`),
    with all non-free entries at their values x_v.  maxdeg=1 gives value + exact Jacobian."""
    pos = {v: q for q, v in enumerate(free)}
    leaf = []
    for v in range(len(ctx.vars)):
        if v in pos:
            # x_v + u_q
            t = {((pos[v], 1),): F(1)}
            if x[v] != 0:
                t[()] = F(x[v])
            leaf.append(Poly(t, maxdeg))
        else:
            leaf.append(F(x[v]))
    vals = lhs_values(ctx, leaf)
    return [as_poly(v) - cd.target for v, cd in zip(vals, ctx.conds)]


def lin_part(polys: list, nfree: int):
    f = [p.const() for p in polys]
    J = [[p.lin(q) for q in range(nfree)] for p in polys]
    return f, J


GRID_BITS = 100        # Newton iterates are rounded to halfwidth * 2^-100
MIRANDA_ATTEMPTS = 6


def least_change_newton(ctx: Ctx, D: list, iters: int = 12):
    """Gauss-Newton for the underdetermined system f(x) = 0 over the nondegenerate entries D,
    least-change step w.r.t. weights W = diag(halfwidth_v^2):
        dx = W J^T (J W J^T)^{-1} (-f),   x <- round_grid(x + dx).
    Start at the printed values (box center)."""
    x = [v.value for v in ctx.vars]
    hw = {v: (ctx.vars[v].hi - ctx.vars[v].lo) / 2 for v in D}
    q = {v: hw[v] / 2 ** GRID_BITS for v in D}
    m = len(ctx.conds)
    for _ in range(iters):
        f, J = lin_part(jets(ctx, x, D, 1), len(D))
        if all(fi == 0 for fi in f):
            break
        W = [hw[v] ** 2 for v in D]
        JWJt = [[sum(J[a][k] * W[k] * J[b][k] for k in range(len(D))) for b in range(m)] for a in range(m)]
        y = gauss_solve(JWJt, [-fi for fi in f])
        if y is None:
            return None, "J W J^T singular at Newton iterate (Jacobian rank < number of conditions)"
        moved = False
        for k, v in enumerate(D):
            dx = W[k] * sum(J[a][k] * y[a] for a in range(m))
            nx = round_grid(x[v] + dx, q[v])
            if nx != x[v]:
                moved = True
            x[v] = nx
        if not moved:
            break
    return x, None


def select_free(J: list, D: list, room: dict, forbidden: set):
    """Deterministic free-variable rule: greedy full-pivoting Gaussian elimination on the scaled
    Jacobian S[l][v] = dF_l/dx_v * room_v (room_v = distance of the Newton point to the nearer edge of
    entry v's interval), restricted to non-forbidden entries.  At each step pick the (row, column) with
    the largest |S| (ties: lowest row, then lowest variable index), take that column as free, eliminate.
    Entries are rounded to 64 significant bits (heuristic only; the proof is done later exactly)."""
    m = len(J)
    cols = [k for k, v in enumerate(D) if v not in forbidden and room[v] > 0]
    S = [[round_rel(J[l][k] * room[D[k]], 64) for k in range(len(D))] for l in range(m)]
    rows = list(range(m))
    chosen = []
    for _ in range(m):
        best = None
        for l in rows:
            for k in cols:
                if best is None or abs(S[l][k]) > abs(S[best[0]][best[1]]):
                    best = (l, k)
        if best is None or S[best[0]][best[1]] == 0:
            return None
        l0, k0 = best
        chosen.append(D[k0])
        rows.remove(l0)
        cols.remove(k0)
        for l in rows:
            if S[l][k0] != 0:
                fct = S[l][k0] / S[l0][k0]
                S[l] = [round_rel(S[l][k] - fct * S[l0][k], 64) for k in range(len(D))]
    return chosen


def try_miranda(ctx: Ctx, x_newton: list, free: list):
    """Poincare-Miranda on the square subsystem in the m free entries (others fixed at exact x_v).
      1. polish x_F by square Newton: x_F <- x_F - J_F^{-1} f (rounded to the grid);
      2. radii r_q = largest power of two <= distance of x_q to the nearer edge of its interval;
         Miranda box X = prod_q [x_q - r_q, x_q + r_q]  (inside B; fixed entries are exact points of B);
      3. expand f_l(x + u) exactly as polynomials in u; J = their linear coefficients (= Jacobian at x);
         preconditioner M = J^{-1} rounded to 80 significant bits, det M != 0 checked exactly;
      4. g = M f (exact polynomials; zeros of g = zeros of f since M is nonsingular);
      5. Poincare-Miranda: for every q, the enclosure of g_q on the face u_q = -r_q and on the face
         u_q = +r_q (other u in [-r, r]) have opposite (weak) signs  =>  g has a zero in X.
    Returns (certificate, None) or (None, reason)."""
    x = list(x_newton)
    m = len(free)
    hw = {v: (ctx.vars[v].hi - ctx.vars[v].lo) / 2 for v in free}
    # fixed entries must be exact points inside their intervals
    for v, var in enumerate(ctx.vars):
        if v not in free:
            x[v] = min(max(x[v], var.lo), var.hi)
    for _ in range(4):
        f, J = lin_part(jets(ctx, x, free, 1), m)
        if all(fi == 0 for fi in f):
            break
        dx = gauss_solve(J, [-fi for fi in f])
        if dx is None:
            return None, "square Jacobian singular"
        for q, v in enumerate(free):
            x[v] = round_grid(x[v] + dx[q], hw[v] / 2 ** GRID_BITS)
    radii = []
    for v in free:
        room = min(x[v] - ctx.vars[v].lo, ctx.vars[v].hi - x[v])
        if room <= 0:
            return None, f"Newton center for {ctx.vars[v].name} not interior to its interval"
        radii.append(floor_pow2(room))
    polys = jets(ctx, x, free, None)
    _, J = lin_part(polys, m)
    Jinv = gauss_inverse(J)
    if Jinv is None:
        return None, "Jacobian of the subsystem singular at the center"
    M = [[round_rel(v, 80) for v in row] for row in Jinv]
    if determinant(M) == 0:
        return None, "rounded preconditioner singular"
    g = []
    for qrow in range(m):
        acc = Poly({})
        for l in range(m):
            if M[qrow][l] != 0:
                acc = acc + polys[l] * M[qrow][l]
        g.append(acc)
    faces = []
    for q in range(m):
        base = [Interval(-r, r) for r in radii]
        lo_box = list(base)
        lo_box[q] = -radii[q]
        hi_box = list(base)
        hi_box[q] = radii[q]
        e_lo = poly_enclose(g[q], lo_box)
        e_hi = poly_enclose(g[q], hi_box)
        ok = (e_lo.hi <= 0 and e_hi.lo >= 0) or (e_lo.lo >= 0 and e_hi.hi <= 0)
        faces.append({"free_entry": ctx.vars[free[q]].name,
                      "g_on_lower_face": fmt_iv(e_lo.lo, e_lo.hi),
                      "g_on_upper_face": fmt_iv(e_hi.lo, e_hi.hi), "sign_condition_holds": ok})
        if not ok:
            return None, f"Miranda sign condition fails for component {q} ({ctx.vars[free[q]].name})"
    cert = {
        "method": "Poincare-Miranda",
        "theorem": "g = M f continuous on box X; for every q: g_q <= 0 on {u_q=-r_q} and >= 0 on "
                   "{u_q=+r_q} (or reversed)  =>  exists u in X with g(u)=0; det M != 0 => f = 0 there",
        "free_entries": [ctx.vars[v].name for v in free],
        "center": {ctx.vars[v].name: fmt(x[v]) for v in free},
        "radii": {ctx.vars[v].name: fmt(r) for v, r in zip(free, radii)},
        "miranda_box": {ctx.vars[v].name: fmt_iv(x[v] - r, x[v] + r) for v, r in zip(free, radii)},
        "fixed_entries": {var.name: fmt(x[v]) for v, var in enumerate(ctx.vars) if v not in free},
        "conditions": [cd.name for cd in ctx.conds],
        "preconditioner_M": [[fmt(v) for v in row] for row in M],
        "det_M": fmt(determinant(M)),
        "faces": faces,
    }
    return cert, None


def verify_order(ctx: Ctx):
    """Try to prove that some exact tableau in B satisfies all conditions. (verdict cert, reason)."""
    nvar = len(ctx.vars)
    # 1. point box
    if all(v.point for v in ctx.vars):
        x = [v.lo for v in ctx.vars]
        r = residuals_at(ctx, x)
        if all(ri == 0 for ri in r):
            return {"method": "exact evaluation (point tableau)",
                    "conditions": [cd.name for cd in ctx.conds]}, None
        return None, "point tableau violates a condition"  # (cannot happen after refute pass)
    # 2. exact rational witnesses
    witnesses = [("simplest rationals", [simplest_between(v.lo, v.hi) for v in ctx.vars]),
                 ("printed values", [v.value for v in ctx.vars])]
    for label, x in witnesses:
        if all(ri == 0 for ri in residuals_at(ctx, x)):
            return {"method": f"exact rational witness ({label})",
                    "witness": {ctx.vars[v].name: fmt(x[v]) for v in range(nvar)},
                    "conditions": [cd.name for cd in ctx.conds],
                    "note": "every condition evaluated exactly at the witness; witness lies in B"}, None
    # 3. Poincare-Miranda
    m = len(ctx.conds)
    D = [v for v in range(nvar) if not ctx.vars[v].point]
    if len(D) < m:
        return None, (f"only {len(D)} non-degenerate (printed-decimal) entries for {m} conditions; "
                      "no exact rational witness found; Miranda needs m free entries "
                      "(interval Newton not implemented)")
    x, why = least_change_newton(ctx, D)
    if x is None:
        return None, why
    if all(ri == 0 for ri in residuals_at(ctx, x)) and all(
            var.lo <= x[v] <= var.hi for v, var in enumerate(ctx.vars)):
        return {"method": "exact rational witness (Newton iterate)",
                "witness": {ctx.vars[v].name: fmt(x[v]) for v in range(nvar)},
                "conditions": [cd.name for cd in ctx.conds]}, None
    _, J = lin_part(jets(ctx, x, D, 1), len(D))
    room = {v: max(F(0), min(x[v] - ctx.vars[v].lo, ctx.vars[v].hi - x[v])) for v in D}
    first = select_free(J, D, room, set())
    if first is None:
        return None, "no nonsingular choice of free entries (scaled Jacobian rank deficient)"
    forbid_list = [set()] + [{v} for v in first]
    reasons = []
    for attempt, forb in enumerate(forbid_list[:MIRANDA_ATTEMPTS]):
        free = first if attempt == 0 else select_free(J, D, room, forb)
        if free is None:
            reasons.append(f"attempt {attempt}: no free set")
            continue
        cert, why = try_miranda(ctx, x, sorted(free))
        if cert is not None:
            cert["attempt"] = attempt
            cert["free_entry_rule"] = (
                "least-change Newton from the printed values; free entries = greedy full-pivoting "
                "column choice on Jacobian scaled by room-to-edge; attempt k>0 forbids the k-th entry "
                "chosen in attempt 0; other entries fixed at the Newton point")
            return cert, None
        reasons.append(f"attempt {attempt}: {why}")
    return None, "Miranda failed: " + "; ".join(reasons) + " (interval Newton not implemented)"


def check_order(ctx: Ctx, p: int) -> dict:
    prop = {"order": p}
    # REFUTED: some condition's enclosure over a cover of B excludes its target
    for k, cd in enumerate(ctx.conds):
        pieces = try_refute(ctx, k)
        if pieces is not None:
            cert = {"condition": cd.name, "required": fmt(cd.target),
                    "pieces": [{"box": box_json(ctx, bx), "enclosure": fmt_iv(e.lo, e.hi)}
                               for bx, e in pieces]}
            if cd.kind == "tree":
                cert["tree"] = tree_str(cd.tree)
                cert["tree_order"] = tree_order(cd.tree)
                cert["gamma"] = tree_gamma(cd.tree)
            return {"verdict": "REFUTED", "property": prop,
                    "reason": f"enclosure over all of B excludes required value: {cd.name}",
                    "certificate": cert}
    cert, why = verify_order(ctx)
    if cert is not None:
        return {"verdict": "VERIFIED", "property": prop,
                "reason": f"all {len(ctx.conds)} conditions hold for an exact tableau in B "
                          f"({cert['method']})", "certificate": cert}
    return {"verdict": "UNKNOWN", "property": prop,
            "reason": f"not refuted (no enclosure excludes a target); not verified: {why}",
            "certificate": {"conditions": [cd.name for cd in ctx.conds]}}


# ----------------------------------------------------------------------------------------------
# SSP coefficient (exact tableaux)
# ----------------------------------------------------------------------------------------------
# Univariate polynomials: list of Fraction coefficients, low degree first, no trailing zeros.


def utrim(p):
    p = [F(c) for c in p]
    while p and p[-1] == 0:
        p.pop()
    return p


def uadd(p, q):
    n = max(len(p), len(q))
    return utrim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def uscale(p, c):
    return utrim([x * c for x in p])


def umul(p, q):
    if not p or not q:
        return []
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return utrim(out)


def ueval(p, x):
    acc = F(0)
    for c in reversed(p):           # Horner
        acc = acc * x + c
    return acc


def uderiv(p):
    return utrim([i * p[i] for i in range(1, len(p))])


def udivmod(p, q):
    p = list(p)
    out = [F(0)] * max(len(p) - len(q) + 1, 1)
    while len(p) >= len(q) and p:
        c = p[-1] / q[-1]
        d = len(p) - len(q)
        out[d] = c
        for i, b in enumerate(q):
            p[i + d] -= c * b
        p = utrim(p)
    return utrim(out), p


def umonic(p):
    return uscale(p, 1 / p[-1]) if p else p


def ugcd(p, q):
    while q:
        p, q = q, udivmod(p, q)[1]
    return umonic(p)


def usquarefree(p):
    """sqf(p) = p / gcd(p, p')  (same roots, all simple)."""
    g = ugcd(p, uderiv(p))
    return umonic(udivmod(p, g)[0])


def ulcm(p, q):
    return umonic(udivmod(umul(p, q), ugcd(p, q))[0])


def sturm_chain(p):
    """p0 = p, p1 = p', p_{k+1} = -rem(p_{k-1}, p_k)."""
    ch = [p, uderiv(p)]
    while ch[-1]:
        r = udivmod(ch[-2], ch[-1])[1]
        if not r:
            break
        ch.append(uscale(r, -1))
    return ch


def sign(x) -> int:
    return (x > 0) - (x < 0)


def sturm_V(chain, x) -> int:
    sg = [sign(ueval(p, x)) for p in chain]
    sg = [t for t in sg if t != 0]
    return sum(1 for a, b in zip(sg, sg[1:]) if a != b)


def isolate_roots(Q, a, b):
    """Disjoint isolating intervals (lo, hi), Q(lo) Q(hi) != 0, one root each, for roots in (a, b);
    Sturm: #roots in (a, b) = V(a) - V(b) when Q(a) Q(b) != 0."""
    ch = sturm_chain(Q)
    out = []

    def rec(lo, hi):
        n = sturm_V(ch, lo) - sturm_V(ch, hi)
        if n == 0:
            return
        if n == 1:
            out.append((lo, hi))
            return
        mid = (lo + hi) / 2
        k = 3
        while ueval(Q, mid) == 0:              # avoid splitting at a root
            mid = lo + (hi - lo) / k
            k += 1
        rec(lo, mid)
        rec(mid, hi)

    rec(a, b)
    return out


def ssp_K(A, b):
    """K = [[A, 0], [b^T, 0]]  ((s+1) x (s+1))."""
    s = len(b)
    K = [[F(0)] * (s + 1) for _ in range(s + 1)]
    for i in range(s):
        for j in range(s):
            K[i][j] = A[i][j]
    for j in range(s):
        K[s][j] = b[j]
    return K


def ssp_feasible(K, r: F):
    """Exact check at r: X = (I + rK)^{-1} K by forward substitution (I + rK is unit lower
    triangular, hence invertible):  X_i = K_i - r sum_{j<i} K_ij X_j.
    Feasible iff X >= 0 entrywise and r X e <= e.  Returns (ok, violation-or-None)."""
    n = len(K)
    X = []
    for i in range(n):
        row = list(K[i])
        for j in range(i):
            if K[i][j] != 0:
                row = [x - r * K[i][j] * y for x, y in zip(row, X[j])]
        X.append(row)
    for i in range(n):
        for j in range(n):
            if X[i][j] < 0:
                return False, f"((I+rK)^-1 K)[{i+1},{j+1}] = {fmt(X[i][j])} < 0"
    for i in range(n):
        tot = r * sum(X[i])
        if tot > 1:
            return False, f"r ((I+rK)^-1 K e)[{i+1}] = {fmt(tot)} > 1"
    return True, None


def ssp_polys(K):
    """Entries as polynomials in r: (I + rK)^{-1} K = sum_{k=0}^{n-1} (-r)^k K^{k+1}  (K nilpotent),
    and q_i(r) = 1 - r sum_j P_ij(r).  Feasible at r  <=>  all these polynomials >= 0 at r."""
    n = len(K)

    def matmul(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

    P = [[[] for _ in range(n)] for _ in range(n)]
    Kp = K
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if Kp[i][j] != 0:
                    mono = [F(0)] * k + [(-1) ** k * Kp[i][j]]
                    P[i][j] = uadd(P[i][j], mono)
        Kp = matmul(Kp, K)
    polys = [P[i][j] for i in range(n) for j in range(n)]
    for i in range(n):
        rowsum = []
        for j in range(n):
            rowsum = uadd(rowsum, P[i][j])
        polys.append(uadd([F(1)], umul([F(0), F(1)], uscale(rowsum, -1))))
    return polys


SSP_TOL = F(1, 10 ** 30)


def ssp_analysis(A, b) -> dict:
    """Exact SSP coefficient C = max{r >= 0 : feasible(r)}.
    Q := lcm of square-free parts of all non-constant entry polynomials (every sign change of any
    entry is a root of Q).  Positive roots of Q are isolated with Sturm sequences in (0, B], B the
    Cauchy bound 1 + max|q_i/q_n|.  Feasibility is constant between consecutive roots; it is tested
    exactly at one rational sample per gap.  By monotonicity, C = first root after which samples are
    infeasible.  The isolating interval (lo, hi) of C is then refined by bisection on rationals
    (sign of Q) to width <= SSP_TOL, and C is tested for being the simplest rational in (lo, hi)
    (exact: Q(candidate) == 0)."""
    K = ssp_K(A, b)
    res = {"K": [[fmt(v) for v in row] for row in K]}
    ok0, why0 = ssp_feasible(K, F(0))
    if not ok0:
        res.update(kind="exact", C=F(0), note=f"infeasible already at r = 0 ({why0}); C := 0",
                   lo=None, hi=F(0), consistent=True)
        return res
    polys = ssp_polys(K)
    Q = [F(1)]
    for p in polys:
        if len(p) >= 2:
            Q = ulcm(Q, usquarefree(p))
    if len(Q) >= 2 and Q[0] == 0:        # remove the root r = 0 (Q square-free: at most one factor r)
        Q = Q[1:]
    roots = []
    if len(Q) >= 2:
        Bnd = 1 + max(abs(c / Q[-1]) for c in Q[:-1])
        roots = isolate_roots(Q, F(0), Bnd)
    roots = [list(iv) for iv in roots]
    res["Q"] = [fmt(c) for c in Q]
    # samples: t_0 in (0, root_1), t_k = right end of root_k's interval (in (root_k, root_{k+1}))
    if roots:
        while roots[0][0] <= 0:
            lo, hi = roots[0]
            mid = (lo + hi) / 2
            if ueval(Q, mid) == 0:
                mid = (lo + mid) / 2
            if sign(ueval(Q, mid)) == sign(ueval(Q, hi)):
                roots[0][1] = mid
            else:
                roots[0][0] = mid
        samples = [roots[0][0]] + [iv[1] for iv in roots]
    else:
        samples = [F(1)]
    feas = [ssp_feasible(K, t) for t in samples]
    for t in samples[:3]:
        # consistency of the two independent formulations (forward substitution vs polynomials)
        assert ssp_feasible(K, t)[0] == all(ueval(p, t) >= 0 for p in polys)
    res["samples"] = [{"r": fmt(t), "feasible": f[0]} for t, f in zip(samples, feas)]
    if not feas[0][0]:
        res.update(kind="exact", C=F(0), lo=F(0), hi=samples[0],
                   note="feasible at r=0, infeasible on (0, first root of Q)",
                   consistent=all(not f[0] for f in feas))
        return res
    k = next((i for i, f in enumerate(feas) if not f[0]), None)
    if k is None:
        res.update(kind="inf", C=None, lo=samples[-1], hi=None, consistent=True,
                   note="feasible beyond the largest positive root of Q: C = infinity")
        return res
    consistent = all(not f[0] for f in feas[k:])
    lo, hi = roots[k - 1]
    exact = None
    while hi - lo > SSP_TOL:
        mid = (lo + hi) / 2
        vm = ueval(Q, mid)
        if vm == 0:
            exact = mid
            break
        if sign(vm) == sign(ueval(Q, hi)):
            hi = mid
        else:
            lo = mid
    if exact is None:
        cand = simplest_between(lo, hi)
        if lo < cand < hi and ueval(Q, cand) == 0:
            exact = cand
    res["consistent"] = consistent
    if exact is not None:
        res.update(kind="exact", C=exact, lo=exact, hi=hi,
                   note="C is the unique root of Q in its isolating interval and Q(C) = 0 exactly")
    else:
        res.update(kind="algebraic", C=None, lo=lo, hi=hi,
                   note="C = unique root of Q in (lo, hi) (Sturm isolation); not a simple rational")
    return res


def check_ssp(A_e, b_e, c_e, vtext) -> dict:
    prop = {"ssp_coefficient": vtext}
    ents = [e for row in A_e for e in row] + list(b_e) + (list(c_e) if c_e else [])
    if not all(e.exact for e in ents):
        return {"verdict": "UNKNOWN", "property": prop, "reason": "ssp on box not implemented",
                "certificate": {}}
    v = parse_entry(vtext, "property.ssp_coefficient")
    A = [[e.lo for e in row] for row in A_e]
    b = [e.lo for e in b_e]
    an = ssp_analysis(A, b)
    K = ssp_K(A, b)
    cert = {"K": an["K"], "Q_coefficients_low_to_high": an.get("Q"), "samples": an.get("samples"),
            "kind": an["kind"], "note": an["note"],
            "monotonicity_sanity_check": an["consistent"],
            "tolerance": fmt(SSP_TOL)}
    if c_e is not None:
        cert["c_consistent_with_row_sums"] = all(
            c_e[i].lo == sum(A[i]) for i in range(len(b)))
    if not an["consistent"]:
        return {"verdict": "UNKNOWN", "property": prop,
                "reason": "feasible set does not look like an interval [0, C]; not decided",
                "certificate": cert}
    if an["kind"] == "inf":
        cert["C"] = "inf"
        return {"verdict": "REFUTED", "property": prop,
                "reason": "SSP coefficient is infinite", "certificate": cert}
    if an["kind"] == "exact":
        C = an["C"]
        cert["C_exact"] = fmt(C)
        ok_lo = ssp_feasible(K, C)
        cert["check_at_C"] = {"r": fmt(C), "feasible": ok_lo[0], "violation": ok_lo[1]}
        if an["hi"] is not None:
            ok_hi = ssp_feasible(K, an["hi"])
            cert["check_at_hi"] = {"r": fmt(an["hi"]), "feasible": ok_hi[0], "violation": ok_hi[1]}
            if ok_hi[0]:
                return {"verdict": "UNKNOWN", "property": prop,
                        "reason": "internal inconsistency at hi", "certificate": cert}
        if C > 0 and not ok_lo[0]:
            return {"verdict": "UNKNOWN", "property": prop,
                    "reason": "internal inconsistency at C", "certificate": cert}
        if v.lo <= C <= v.hi:
            return {"verdict": "VERIFIED", "property": prop,
                    "reason": f"SSP coefficient is exactly {fmt(C)}, inside {fmt_iv(v.lo, v.hi)}",
                    "certificate": cert}
        return {"verdict": "REFUTED", "property": prop,
                "reason": f"SSP coefficient is exactly {fmt(C)}, outside {fmt_iv(v.lo, v.hi)}",
                "certificate": cert}
    # algebraic C in (lo, hi): split at the endpoints of the claimed interval (sign of Q decides)
    Q = utrim([F(x.split('/')[0]) / F(x.split('/')[1]) for x in an["Q"]])
    lo, hi = an["lo"], an["hi"]
    for pnt in (v.lo, v.hi):
        if lo < pnt < hi:
            qp = ueval(Q, pnt)
            if qp == 0:
                lo = hi = pnt        # C = pnt exactly
                break
            if sign(qp) == sign(ueval(Q, hi)):
                hi = pnt
            else:
                lo = pnt
    ok_lo = ssp_feasible(K, lo)
    ok_hi = ssp_feasible(K, hi)
    cert["lo"] = {"r": fmt(lo), "feasible": ok_lo[0], "violation": ok_lo[1]}
    cert["hi"] = {"r": fmt(hi), "feasible": ok_hi[0], "violation": ok_hi[1]}
    cert["C_approx"] = approx_str(lo, 25)
    if lo == hi:
        cert["C_exact"] = fmt(lo)
        if not ok_lo[0]:
            return {"verdict": "UNKNOWN", "property": prop, "reason": "inconsistency", "certificate": cert}
        return {"verdict": "VERIFIED", "property": prop,
                "reason": f"SSP coefficient equals claimed endpoint {fmt(lo)} exactly", "certificate": cert}
    if not ok_lo[0] or ok_hi[0]:
        return {"verdict": "UNKNOWN", "property": prop,
                "reason": "lo not feasible or hi not infeasible (inconsistency)", "certificate": cert}
    # C in [lo, hi): lo feasible, hi infeasible (monotonicity); also C is the root of Q in (lo, hi)
    if v.lo <= lo and hi <= v.hi:
        return {"verdict": "VERIFIED", "property": prop,
                "reason": f"C in ({fmt(lo)}, {fmt(hi)}) which lies inside the claimed interval",
                "certificate": cert}
    if hi <= v.lo or lo >= v.hi:
        return {"verdict": "REFUTED", "property": prop,
                "reason": f"C in ({fmt(lo)}, {fmt(hi)}) disjoint from the claimed value",
                "certificate": cert}
    return {"verdict": "UNKNOWN", "property": prop, "reason": "could not separate", "certificate": cert}


# ----------------------------------------------------------------------------------------------
# Shu-Osher form
# ----------------------------------------------------------------------------------------------
# Input  {"shu_osher": {"alpha": [[..],..], "beta": [[..],..]}, "property": ...}
#   row i (i = 1..s) holds alpha_{i,0..i-1} and beta_{i,0..i-1};
#   u^(0) = u^n,  u^(i) = sum_{k<i} ( alpha_{i,k} u^(k) + dt beta_{i,k} F(u^(k)) ),  u^{n+1} = u^(s).
# Every entry (exact or printed decimal, including a decimal printed as zero) is a variable of the
# box B; only the exact string "0" (or any exact rational) is a point.  There is no structural-zero
# rule in this form.
#
# Semantics: P holds iff SOME exact (alpha, beta) in B satisfies
#     (consistency)  sum_{k<i} alpha_{i,k} = 1   for i = 1..s, and
#     the Butcher tableau derived below has P.
# Condition system for order p = [consistency rows 1..s] + [tree conditions on the derived A, b].


def so_derive(alpha, beta):
    """Butcher coefficients of a Shu-Osher scheme, exactly, for entries of any ring-like type
    (Fraction -> numbers, Interval -> enclosures, Poly -> polynomials in the entries).

    Derivation (recursive substitution of earlier stages).  Claim: for i = 0..s
        u^(i) = d_i u^n + dt sum_{j<i} G[i][j] F(u^(j)),
    with  d_0 = 1, G[0][.] = 0 (empty sum), and for i >= 1
        d_i     = sum_{k<i} alpha_{i,k} d_k,
        G[i][j] = beta_{i,j} + sum_{k=j+1}^{i-1} alpha_{i,k} G[k][j]        (j < i).
    Proof by induction: substitute u^(k) = d_k u^n + dt sum_{j<k} G[k][j] F(u^(j)) into
        u^(i) = sum_{k<i} alpha_{i,k} u^(k) + dt sum_{k<i} beta_{i,k} F(u^(k)):
      the u^n coefficient is sum_k alpha_{i,k} d_k = d_i; the coefficient of dt F(u^(j)) is beta_{i,j}
      (from the k = j term) plus alpha_{i,k} G[k][j] from every k with j < k < i (G[k][j] = 0 for k <= j).
    Under the consistency conditions sum_k alpha_{i,k} = 1 we get d_i = 1 for all i (induction:
    d_i = sum_k alpha_{i,k} * 1 = 1), so u^(i) = u^n + dt sum_j G[i][j] F(u^(j)): stage u^(i-1) is
    Butcher stage Y_i (F is evaluated at u^(0..s-1)), hence (Butcher indices 1-based)
        a_{i,j} = G[i-1][j-1]   (1 <= j < i <= s),      b_j = G[s][j-1]   (j = 1..s),
    i.e. b = the coefficients of the last stage u^(s) = u^{n+1}.  (c_i = sum_j a_{i,j} is implied and
    not needed: the elementary weights use A only.)
    The G[i][j] are polynomials in alpha, beta (linear in beta).
    alpha, beta: lists of rows, alpha[i-1][k] = alpha_{i,k}.  Returns (A, b) with A[i][j] for j < i
    (0-based rows of length i, as `lhs_values` expects) and b of length s."""
    s = len(alpha)
    G = [[]]                                  # G[0] = [] : u^(0) = u^n has no F terms
    for i in range(1, s + 1):
        row = []
        for j in range(i):
            # G[i][j] = beta_{i,j} + sum_{k=j+1}^{i-1} alpha_{i,k} G[k][j]
            acc = beta[i - 1][j]
            for k in range(j + 1, i):
                acc = sadd(acc, smul(alpha[i - 1][k], G[k][j]))
            row.append(acc)
        G.append(row)
    # a_{i,j} = G[i-1][j-1]  ->  0-based A[i][j] = G[i][j] for j < i, i = 0..s-1
    A = [list(G[i]) for i in range(s)]
    # b_j = G[s][j-1]  ->  0-based b[j] = G[s][j]
    b = list(G[s])
    return A, b


def poly_str(p, names) -> str:
    """Readable form of a Poly / number with variable names (certificates only)."""
    if not isinstance(p, Poly):
        return fmt(p)
    if not p.terms:
        return "0"
    parts = []
    for m in sorted(p.terms, key=lambda m: (mono_deg(m), m)):
        c = p.terms[m]
        mono = "*".join(names[v] + (f"^{e}" if e > 1 else "") for v, e in m)
        if not mono:
            parts.append(fmt(c))
        elif c == 1:
            parts.append(mono)
        else:
            parts.append(f"({fmt(c)})*{mono}")
    return " + ".join(parts)


def so_symbolic(ctx: Ctx) -> dict:
    """Derived Butcher coefficients as polynomials in the named Shu-Osher entries (all entries
    treated as symbols, regardless of their values)."""
    names = [v.name for v in ctx.vars]
    leaf = [Poly({((v, 1),): F(1)}) for v in range(len(ctx.vars))]
    al = [[leaf[v] for v in row] for row in ctx.so_alpha]
    be = [[leaf[v] for v in row] for row in ctx.so_beta]
    A, b = so_derive(al, be)
    out = {}
    for i in range(ctx.s):
        for j in range(i):
            out[f"a[{i+1},{j+1}]"] = poly_str(A[i][j], names)
    for j in range(ctx.s):
        out[f"b[{j+1}]"] = poly_str(b[j], names)
    return out


def parse_shu_osher(so):
    """-> (alpha entries, beta entries) as lists of rows of Entry.  MALFORMED on bad shape."""
    if not isinstance(so, dict) or "alpha" not in so or "beta" not in so:
        raise Malformed("shu_osher must be an object with keys 'alpha' and 'beta'")
    al_raw, be_raw = so["alpha"], so["beta"]
    if not isinstance(al_raw, list) or not isinstance(be_raw, list) or len(al_raw) == 0:
        raise Malformed("shu_osher.alpha and shu_osher.beta must be non-empty lists of rows")
    s = len(al_raw)
    if len(be_raw) != s:
        raise Malformed(f"shu_osher: alpha has {s} rows, beta has {len(be_raw)}")
    al_e, be_e = [], []
    for i in range(1, s + 1):
        for nm, raw in (("alpha", al_raw), ("beta", be_raw)):
            row = raw[i - 1]
            if not isinstance(row, list) or len(row) != i:
                raise Malformed(f"shu_osher.{nm} row {i} must have exactly {i} entries "
                                f"({nm}_{{{i},0..{i-1}}})")
        al_e.append([parse_entry(al_raw[i - 1][k], f"alpha[{i},{k}]") for k in range(i)])
        be_e.append([parse_entry(be_raw[i - 1][k], f"beta[{i},{k}]") for k in range(i)])
    return al_e, be_e


def build_so_ctx(al_e, be_e, p: Optional[int]) -> Ctx:
    """Variables: alpha[i,k] (rows i = 1..s), then beta[i,k]; names use the input indexing
    (i = 1..s, k = 0..i-1).  Conditions: consistency rows first, then the tree conditions."""
    s = len(al_e)
    vars_ = []
    so_a, so_b = [], []
    for nm, ents, ids in (("alpha", al_e, so_a), ("beta", be_e, so_b)):
        for i in range(1, s + 1):
            row = []
            for k in range(i):
                e = ents[i - 1][k]
                row.append(len(vars_))
                vars_.append(Var(f"{nm}[{i},{k}]", e.lo, e.hi, e.value))
            ids.append(row)
    ctx = Ctx(s, vars_, None, None, None, so_alpha=so_a, so_beta=so_b)
    for i in range(s):
        ctx.conds.append(Cond("cons", f"consistency row {i+1}: sum_k alpha[{i+1},k] = 1", F(1), i=i))
    if p is not None:
        for t in trees_up_to(p):
            ctx.conds.append(Cond("tree", f"sum_i b_i Phi_i({tree_str(t)}) = 1/{tree_gamma(t)} "
                                          f"(A, b derived from alpha, beta)",
                                  F(1, tree_gamma(t)), tree=t))
    return ctx


# --- refutation by a cover of B on which every piece violates SOME condition -----------------
# The per-condition refuter (`try_refute`) needs ONE condition whose range over B misses its target.
# A Shu-Osher box often has wide entries (e.g. "0.75" = [0.745, 0.755]) that let every single
# condition be met while the system as a whole is infeasible.  `try_refute_cover` therefore
# subdivides B adaptively into pieces (each split halves one entry: union of halves = parent) and
# closes a piece as soon as the natural interval extension of ANY condition over that piece excludes
# the condition's target.  If all pieces close, every point of B violates some condition: REFUTED.
# Budget: COVER_MAX_BOXES evaluated boxes (deterministic; no timing in decisions).

COVER_MAX_BOXES = 60000


def _cover_split_var(ctx: Ctx, box: list, encs: list):
    """Heuristic choice of the entry to bisect (soundness does not depend on it):
    score_v = sum_k |df_k/dx_v (midpoint)| * width_v / width(enclosure_k), i.e. the first-order share
    of entry v in the width of each condition's enclosure; ties / all-zero -> widest entry."""
    D = [v for v, (lo, hi) in enumerate(box) if lo != hi]
    if not D:
        return None
    x = [(lo + hi) / 2 for (lo, hi) in box]
    _, J = lin_part(jets(ctx, x, D, 1), len(D))
    best, best_key = None, None
    for q, v in enumerate(D):
        w = box[v][1] - box[v][0]
        sc = F(0)
        for k, e in enumerate(encs):
            ew = e.hi - e.lo
            if ew > 0 and J[k][q] != 0:
                sc += abs(J[k][q]) * w / ew
        key = (sc, w, -v)
        if best_key is None or key > best_key:
            best, best_key = v, key
    return best


def try_refute_cover(ctx: Ctx):
    """-> (pieces, n_boxes, None) with pieces = [(box, k, enclosure_k)] covering B, or
    (None, n_boxes, reason)."""
    full = [(x.lo, x.hi) for x in ctx.vars]
    stack = [full]
    pieces = []
    n = 0
    while stack:
        box = stack.pop()
        n += 1
        if n > COVER_MAX_BOXES:
            return None, n - 1, f"cover budget of {COVER_MAX_BOXES} boxes exhausted"
        encs = [to_iv(e) for e in lhs_values(ctx, box_leaves(box))]
        k = next((k for k, (e, cd) in enumerate(zip(encs, ctx.conds))
                  if e.hi < cd.target or e.lo > cd.target), None)
        if k is not None:
            pieces.append((box, k, encs[k]))
            continue
        v = _cover_split_var(ctx, box, encs)
        if v is None:
            return None, n, "an exact point of B satisfies every condition"
        lo, hi = box[v]
        mid = (lo + hi) / 2
        stack.append(box[:v] + [(mid, hi)] + box[v + 1:])
        stack.append(box[:v] + [(lo, mid)] + box[v + 1:])
    return pieces, n, None


def check_so_order(ctx: Ctx, p: int) -> dict:
    """1. per-condition refutation and the verification ladder of `check_order` (unchanged code,
          applied to the Shu-Osher condition system);
       2. if that gives UNKNOWN: refutation by a cover with a per-piece violated condition."""
    out = check_order(ctx, p)
    if out["verdict"] != "UNKNOWN":
        return out
    pieces, n, why = try_refute_cover(ctx)
    if pieces is not None:
        used = sorted({k for _, k, _ in pieces})
        cert = {"method": "cover of B by sub-boxes, each with one condition whose interval "
                          "enclosure excludes its required value",
                "boxes_evaluated": n, "n_pieces": len(pieces),
                "conditions_used": [ctx.conds[k].name for k in used],
                "pieces": [{"box": box_json(ctx, bx), "condition": ctx.conds[k].name,
                            "required": fmt(ctx.conds[k].target), "enclosure": fmt_iv(e.lo, e.hi)}
                           for bx, k, e in pieces]}
        return {"verdict": "REFUTED", "property": {"order": p},
                "reason": f"B covered by {len(pieces)} pieces; on each piece the enclosure of some "
                          f"condition excludes its required value (conditions used: "
                          f"{'; '.join(cert['conditions_used'])})",
                "certificate": cert}
    out["reason"] += f"; cover refutation failed: {why}"
    return out


def check_so_ssp(al_e, be_e, vtext) -> dict:
    """All entries exact: check consistency exactly, derive the Butcher tableau, use `check_ssp`.
    Any decimal entry: UNKNOWN('ssp on box not implemented')."""
    prop = {"ssp_coefficient": vtext}
    if not all(e.exact for row in al_e + be_e for e in row):
        return {"verdict": "UNKNOWN", "property": prop, "reason": "ssp on box not implemented",
                "certificate": {}}
    s = len(al_e)
    al = [[e.lo for e in row] for row in al_e]
    be = [[e.lo for e in row] for row in be_e]
    for i in range(s):
        tot = sum(al[i], F(0))                     # sum_k alpha_{i,k}
        if tot != 1:
            return {"verdict": "REFUTED", "property": prop,
                    "reason": f"consistency condition violated: consistency row {i+1}: "
                              f"sum_k alpha[{i+1},k] = {fmt(tot)} != 1",
                    "certificate": {"condition": f"consistency row {i+1}: sum_k alpha[{i+1},k] = 1",
                                    "value": fmt(tot)}}
    Ad, bd = so_derive(al, be)
    A = [[F(Ad[i][j]) if j < i else F(0) for j in range(s)] for i in range(s)]
    b = [F(x) for x in bd]
    A_e = [[Entry(fmt(x), x, x, x, True) for x in row] for row in A]
    b_e = [Entry(fmt(x), x, x, x, True) for x in b]
    out = check_ssp(A_e, b_e, None, vtext)
    out["certificate"]["derived_butcher"] = {"A": [[fmt(x) for x in row] for row in A],
                                             "b": [fmt(x) for x in b]}
    return out


def check_shu_osher(obj, prop) -> dict:
    """Shu-Osher input (raises Malformed on bad input)."""
    if "A" in obj or "b" in obj:
        raise Malformed("give either a Butcher tableau (A, b) or 'shu_osher', not both")
    al_e, be_e = parse_shu_osher(obj["shu_osher"])
    if not isinstance(prop, dict) or len(prop) != 1:
        raise Malformed("property must be {'order': p} or {'ssp_coefficient': v}")
    if "order" in prop:
        p = prop["order"]
        if isinstance(p, str) and re.fullmatch(r"\d+", p):
            p = int(p)
        if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= 5:
            raise Malformed("order must be an integer 1..5")
        ctx = build_so_ctx(al_e, be_e, p)
        out = check_so_order(ctx, p)
        out["certificate"]["derived_butcher_symbolic"] = so_symbolic(ctx)
        if all(v.point for v in ctx.vars):
            A, b = so_derive([[e.lo for e in r] for r in al_e], [[e.lo for e in r] for r in be_e])
            out["certificate"]["derived_butcher"] = {
                "A": [[fmt(A[i][j]) if j < i else "0/1" for j in range(len(b))] for i in range(len(b))],
                "b": [fmt(x) for x in b]}
        out["property"] = prop
        return out
    if "ssp_coefficient" in prop:
        parse_entry(prop["ssp_coefficient"], "property.ssp_coefficient")
        out = check_so_ssp(al_e, be_e, prop["ssp_coefficient"])
        out["property"] = prop
        return out
    raise Malformed("unknown property")


# ----------------------------------------------------------------------------------------------
# Top level
# ----------------------------------------------------------------------------------------------


def malformed(prop, reason):
    return {"verdict": "MALFORMED", "property": prop, "reason": reason, "certificate": {}}


def check(obj) -> dict:
    prop = obj.get("property") if isinstance(obj, dict) else None
    try:
        if not isinstance(obj, dict):
            raise Malformed("input must be a JSON object")
        if "shu_osher" in obj:
            return check_shu_osher(obj, prop)
        A_raw, b_raw, c_raw = obj.get("A"), obj.get("b"), obj.get("c")
        if not isinstance(b_raw, list) or len(b_raw) == 0:
            raise Malformed("b must be a non-empty list")
        s = len(b_raw)
        if not isinstance(A_raw, list) or len(A_raw) != s or any(
                not isinstance(r, list) or len(r) != s for r in A_raw):
            raise Malformed(f"A must be {s} x {s} (square, matching len(b))")
        A_e = [[parse_entry(A_raw[i][j], f"A[{i+1}][{j+1}]") for j in range(s)] for i in range(s)]
        for i in range(s):
            for j in range(i, s):
                if A_e[i][j].value != 0:
                    raise Malformed(f"A not strictly lower triangular: A[{i+1}][{j+1}] = "
                                    f"{A_e[i][j].text!r} (method not explicit)")
        b_e = [parse_entry(b_raw[i], f"b[{i+1}]") for i in range(s)]
        c_e = None
        if c_raw is not None:
            if not isinstance(c_raw, list) or len(c_raw) != s:
                raise Malformed(f"c must be null or a list of length {s}")
            c_e = [parse_entry(c_raw[i], f"c[{i+1}]") for i in range(s)]
        if not isinstance(prop, dict) or len(prop) != 1:
            raise Malformed("property must be {'order': p} or {'ssp_coefficient': v}")
        if "order" in prop:
            p = prop["order"]
            if isinstance(p, str) and re.fullmatch(r"\d+", p):
                p = int(p)
            if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= 5:
                raise Malformed("order must be an integer 1..5")
            ctx = build_ctx(A_e, b_e, c_e, p)
            out = check_order(ctx, p)
            out["property"] = prop
            return out
        if "ssp_coefficient" in prop:
            parse_entry(prop["ssp_coefficient"], "property.ssp_coefficient")
            out = check_ssp(A_e, b_e, c_e, prop["ssp_coefficient"])
            out["property"] = prop
            return out
        raise Malformed("unknown property")
    except Malformed as exc:
        return malformed(prop, str(exc))


# ----------------------------------------------------------------------------------------------
# Self-test
# ----------------------------------------------------------------------------------------------

RK4 = {"A": [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"], ["0", "0", "1", "0"]],
       "b": ["1/6", "1/3", "1/3", "1/6"], "c": None}
HEUN = {"A": [["0", "0"], ["1", "0"]], "b": ["1/2", "1/2"], "c": None}
SSP33 = {"A": [["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]], "b": ["1/6", "1/6", "2/3"], "c": None}


def _with(base, prop, **changes):
    d = json.loads(json.dumps(base))
    for key, val in changes.items():
        if key == "b1":
            d["b"][0] = val
        elif key == "a32":
            d["A"][2][1] = val
        else:
            d[key] = val
    d["property"] = prop
    return d


def _sqrt2(digits=40) -> F:
    import math
    return F(math.isqrt(2 * 10 ** (2 * digits)), 10 ** digits)


def _gill_decimal():
    """Gill's 4th-order method, every entry printed with 15 decimals (all entries are boxes)."""
    r2 = _sqrt2()
    A = [[0, 0, 0, 0], [F(1, 2), 0, 0, 0], [(r2 - 1) / 2, (2 - r2) / 2, 0, 0], [0, -r2 / 2, 1 + r2 / 2, 0]]
    b = [F(1, 6), (2 - r2) / 6, (2 + r2) / 6, F(1, 6)]
    As = [[dec_string(F(A[i][j]), 15) if j < i else "0" for j in range(4)] for i in range(4)]
    return {"A": As, "b": [dec_string(F(x), 15) for x in b], "c": None}


def _two_stage_sqrt():
    """2-stage order 2 with a21 = sqrt(2)/2, b2 = 1/(2 a21) = sqrt(2)/2, b1 = 1 - b2, 15 decimals."""
    r2 = _sqrt2()
    a = r2 / 2
    return {"A": [["0", "0"], [dec_string(a, 15), "0"]],
            "b": [dec_string(1 - a, 15), dec_string(a, 15)], "c": None}


SO_SSP33 = {"alpha": [["1"], ["3/4", "1/4"], ["1/3", "0", "2/3"]],
            "beta": [["1"], ["0", "1/4"], ["0", "0", "2/3"]]}


def _so_decimal(so, ints_exact: bool):
    """Shu-Osher entries printed as decimals: non-terminating ones correctly rounded to 12 digits
    (1/3 -> 0.333333333333, 2/3 -> 0.666666666667), terminating ones with their own digits
    (3/4 -> 0.75).  Integers: kept as exact "0"/"1" if ints_exact, else "0.0"/"1.0"."""
    def enc(text):
        x = F(text)
        if x.denominator == 1 and ints_exact:
            return str(x.numerator)
        d = x.denominator
        for pr in (2, 5):
            while d % pr == 0:
                d //= pr
        if d != 1:                                   # non-terminating decimal expansion
            return dec_string(x, 12)
        k = 1
        while (x * 10 ** k).denominator != 1:        # fewest digits that represent x exactly
            k += 1
        return dec_string(x, k)
    return ([[enc(t) for t in r] for r in so["alpha"]], [[enc(t) for t in r] for r in so["beta"]])


def _typo4(text: str) -> str:
    """Change the 4th digit after the decimal point (d -> d+1 mod 10)."""
    i = text.index(".") + 4
    return text[:i] + str((int(text[i]) + 1) % 10) + text[i + 1:]


def _ode_f(u: F) -> F:
    return u * u + 1        # nonlinear right-hand side for the exact one-step cross-check


def _so_step(alpha, beta, u0: F, dt: F) -> F:
    """One exact step in Shu-Osher form:  u^(i) = sum_k alpha_ik u^(k) + dt beta_ik F(u^(k))."""
    u = [u0]
    for i in range(1, len(alpha) + 1):
        u.append(sum((alpha[i - 1][k] * u[k] + dt * beta[i - 1][k] * _ode_f(u[k]) for k in range(i)), F(0)))
    return u[-1]


def _butcher_step(A, b, u0: F, dt: F) -> F:
    """One exact explicit RK step:  Y_i = u0 + dt sum_j a_ij F(Y_j),  u1 = u0 + dt sum_i b_i F(Y_i)."""
    Y = []
    for i in range(len(b)):
        Y.append(u0 + dt * sum((A[i][j] * _ode_f(Y[j]) for j in range(i)), F(0)))
    return u0 + dt * sum((b[i] * _ode_f(Y[i]) for i in range(len(b))), F(0))


def selftest() -> int:
    import time
    rows = []
    failures = 0

    def case(name, inp, ok_fn, expect):
        nonlocal failures
        t0 = time.perf_counter()
        out = check(inp)
        dt = time.perf_counter() - t0
        good = ok_fn(out) and dt < 60
        failures += 0 if good else 1
        rows.append((name, expect, out["verdict"], f"{dt:.2f}s", "PASS" if good else "FAIL",
                     out.get("reason", "")[:70]))
        return out

    # tree counts
    t0 = time.perf_counter()
    counts = assert_tree_counts()
    rows.append(("tree counts orders 1..5", "1,2,4,8,17", ",".join(map(str, counts)),
                 f"{time.perf_counter()-t0:.2f}s", "PASS", ""))

    V = lambda o: o["verdict"] == "VERIFIED"
    R = lambda o: o["verdict"] == "REFUTED"
    case("RK4 exact, order 4", _with(RK4, {"order": 4}), V, "VERIFIED")
    case("RK4 exact, order 5", _with(RK4, {"order": 5}), R, "REFUTED")
    case("Heun exact, order 2", _with(HEUN, {"order": 2}), V, "VERIFIED")
    o = case("Heun exact, SSP = 1", _with(HEUN, {"ssp_coefficient": "1"}),
             lambda o: V(o) and o["certificate"].get("C_exact") == "1/1", "VERIFIED, C=1/1")
    case("SSPRK33 exact, order 3", _with(SSP33, {"order": 3}), V, "VERIFIED")
    case("SSPRK33 exact, SSP = 1", _with(SSP33, {"ssp_coefficient": "1"}),
         lambda o: V(o) and o["certificate"].get("C_exact") == "1/1", "VERIFIED, C=1/1")
    case("RK4 b1=0.166666666666667, order 4", _with(RK4, {"order": 4}, b1="0.166666666666667"),
         lambda o: o["verdict"] != "REFUTED", "not REFUTED")
    case("RK4 b1=0.1676666666667, order 1", _with(RK4, {"order": 1}, b1="0.1676666666667"), R, "REFUTED")
    case("RK4 b1=0.1676666666667, order 4", _with(RK4, {"order": 4}, b1="0.1676666666667"), R, "REFUTED")
    bad = _with(RK4, {"order": 4})
    bad["A"][0][1] = "1/2"
    case("malformed (A[1][2] != 0)", bad, lambda o: o["verdict"] == "MALFORMED", "MALFORMED")
    # extra cases
    case("Heun with c given, order 2", _with(HEUN, {"order": 2}, c=["0", "1"]), V, "VERIFIED")
    case("Heun with wrong c, order 2", _with(HEUN, {"order": 2}, c=["0", "1/2"]), R, "REFUTED")
    case("Heun SSP = 0.9 (wrong)", _with(HEUN, {"ssp_coefficient": "0.9"}), R, "REFUTED")
    case("Heun SSP = 1.00 (interval)", _with(HEUN, {"ssp_coefficient": "1.00"}), V, "VERIFIED")
    case("RK4 SSP = 0", _with(RK4, {"ssp_coefficient": "0"}), V, "VERIFIED")
    case("RK4 decimal entry, SSP", _with(RK4, {"ssp_coefficient": "0"}, b1="0.166666666666667"),
         lambda o: o["verdict"] == "UNKNOWN", "UNKNOWN")
    case("2-stage sqrt2 decimals, order 2", dict(_two_stage_sqrt(), property={"order": 2}),
         lambda o: V(o) and o["certificate"]["method"] == "Poincare-Miranda", "VERIFIED (Miranda)")
    case("2-stage sqrt2 decimals, order 3", dict(_two_stage_sqrt(), property={"order": 3}), R, "REFUTED")
    case("Gill all-decimal, order 4", dict(_gill_decimal(), property={"order": 4}),
         lambda o: V(o) and o["certificate"]["method"] == "Poincare-Miranda", "VERIFIED (Miranda)")
    case("RK4 a32=0.5000001, order 4", _with(RK4, {"order": 4}, a32="0.5000001"), R, "REFUTED")
    case("order 6 requested", _with(RK4, {"order": 6}), lambda o: o["verdict"] == "MALFORMED", "MALFORMED")

    # ---------------- Shu-Osher form ----------------
    # derivation check on SSPRK(3,3): exact numbers, symbolic polynomials, and an independent
    # exact one-step comparison of both forms on a nonlinear ODE
    t0 = time.perf_counter()
    so = SO_SSP33
    al = [[F(x) for x in r] for r in so["alpha"]]
    be = [[F(x) for x in r] for r in so["beta"]]
    Ad, bd = so_derive(al, be)
    A_full = [[F(Ad[i][j]) if j < i else F(0) for j in range(3)] for i in range(3)]
    ok_num = (A_full == [[0, 0, 0], [1, 0, 0], [F(1, 4), F(1, 4), 0]] and
              [F(x) for x in bd] == [F(1, 6), F(1, 6), F(2, 3)])
    sym = so_symbolic(build_so_ctx(*parse_shu_osher(so), None))
    ok_sym = (sym["b[1]"] == "beta[3,0] + alpha[3,1]*beta[1,0] + alpha[3,2]*beta[2,0] + "
                            "alpha[2,1]*alpha[3,2]*beta[1,0]"
              and sym["b[2]"] == "beta[3,1] + alpha[3,2]*beta[2,1]" and sym["b[3]"] == "beta[3,2]"
              and sym["a[2,1]"] == "beta[1,0]" and sym["a[3,1]"] == "beta[2,0] + alpha[2,1]*beta[1,0]"
              and sym["a[3,2]"] == "beta[2,1]")
    ok_step = _so_step(al, be, F(1, 2), F(1, 3)) == _butcher_step(A_full, bd, F(1, 2), F(1, 3))
    good = ok_num and ok_sym and ok_step
    failures += 0 if good else 1
    rows.append(("SO SSPRK33 -> Butcher derivation", "A,b of SSPRK33", "match" if good else "MISMATCH",
                 f"{time.perf_counter()-t0:.2f}s", "PASS" if good else "FAIL",
                 f"numeric {ok_num}, symbolic {ok_sym}, exact step u'=u^2+1 {ok_step}"))

    def so_in(alpha, beta, prop):
        return {"shu_osher": {"alpha": alpha, "beta": beta}, "property": prop}

    a33, b33 = SO_SSP33["alpha"], SO_SSP33["beta"]
    case("SO SSPRK33 exact, order 3", so_in(a33, b33, {"order": 3}),
         lambda o: V(o) and o["certificate"]["derived_butcher"] == {
             "A": [["0/1", "0/1", "0/1"], ["1/1", "0/1", "0/1"], ["1/4", "1/4", "0/1"]],
             "b": ["1/6", "1/6", "2/3"]}, "VERIFIED")
    case("SO SSPRK33 exact, order 4", so_in(a33, b33, {"order": 4}), R, "REFUTED")
    case("SO SSPRK33 exact, SSP = 1", so_in(a33, b33, {"ssp_coefficient": "1"}),
         lambda o: V(o) and o["certificate"].get("C_exact") == "1/1", "VERIFIED, C=1/1")
    case("SO SSPRK22 exact, order 2", so_in([["1"], ["1/2", "1/2"]], [["1"], ["0", "1/2"]], {"order": 2}),
         V, "VERIFIED")
    bad_a = [["1"], ["3/4", "1/3"], ["1/3", "0", "2/3"]]
    case("SO SSPRK33 alpha row 2 = [3/4,1/3], order 3", so_in(bad_a, b33, {"order": 3}),
         lambda o: R(o) and "consistency row 2" in o["reason"], "REFUTED (consistency row 2)")
    case("SO SSPRK33 alpha row 2 = [3/4,1/3], SSP", so_in(bad_a, b33, {"ssp_coefficient": "1"}),
         lambda o: R(o) and "consistency row 2" in o["reason"], "REFUTED (consistency row 2)")
    da, db = _so_decimal(SO_SSP33, ints_exact=True)
    case("SO SSPRK33 12-digit decimals, order 3", so_in(da, db, {"order": 3}),
         lambda o: V(o) and (o["certificate"]["method"] == "Poincare-Miranda"
                             or "exact rational witness" in o["certificate"]["method"]),
         "VERIFIED (Miranda/exact pt)")
    tb = json.loads(json.dumps(db))
    tb[2][2] = _typo4(tb[2][2])          # beta[3,2]: 0.666666666667 -> 0.666766666667
    case(f"SO SSPRK33 decimals, beta[3,2]={tb[2][2]}, ord 3", so_in(da, tb, {"order": 3}), R, "REFUTED")
    case("SO SSPRK33 decimals, SSP", so_in(da, db, {"ssp_coefficient": "1"}),
         lambda o: o["verdict"] == "UNKNOWN" and o["reason"] == "ssp on box not implemented", "UNKNOWN")
    # integers also printed as decimals ("1.0" = [0.95, 1.05], "0.0" = [-0.05, 0.05]): the typo box
    # then provably CONTAINS an exact order-3 scheme (the wide entries absorb the typo) -> VERIFIED.
    # This is why the typo case above keeps the integer entries exact ("1", "0").
    wa, wb = _so_decimal(SO_SSP33, ints_exact=False)
    wtb = json.loads(json.dumps(wb))
    wtb[2][2] = _typo4(wtb[2][2])
    case("SO typo box with '1.0'/'0.0' entries, ord 3", so_in(wa, wtb, {"order": 3}),
         lambda o: V(o) and o["certificate"]["method"] == "Poincare-Miranda", "VERIFIED (Miranda)")
    case("SO malformed row length", so_in([["1"], ["1"]], [["1"], ["0", "1/2"]], {"order": 2}),
         lambda o: o["verdict"] == "MALFORMED", "MALFORMED")

    w = [max(len(str(r[k])) for r in rows + [("case", "expected", "got", "time", "result", "reason")])
         for k in range(6)]
    hdr = ("case", "expected", "got", "time", "result", "reason")
    print(" | ".join(str(h).ljust(w[k]) for k, h in enumerate(hdr)))
    print("-+-".join("-" * x for x in w))
    for r in rows:
        print(" | ".join(str(c).ljust(w[k]) for k, c in enumerate(r)))
    print(f"\n{len(rows) - failures}/{len(rows)} passed")
    assert failures == 0, f"{failures} self-test case(s) failed"
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Independent exact checker for explicit RK tableaux")
    ap.add_argument("input", nargs="?", help="input JSON file")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.input:
        ap.error("input file required (or --selftest)")
    try:
        with open(args.input) as fh:
            obj = json.load(fh, parse_float=lambda s: ("__float__", s))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps(malformed(None, f"cannot read input: {exc}")))
        return 0
    # JSON floats were mapped to tuples -> parse_entry rejects them (no floats anywhere)
    try:
        out = check(obj)
    except Exception as exc:  # never crash silently: report as UNKNOWN
        out = {"verdict": "UNKNOWN", "property": obj.get("property") if isinstance(obj, dict) else None,
               "reason": f"internal error: {type(exc).__name__}: {exc}", "certificate": {}}
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
