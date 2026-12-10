"""Exact algebra for the re-checks, sharing no code with physverify/irk.py or physverify/schemes/univariate.py.

Used by irk_recheck.py (the field, polynomials over it, root counts, nonnegativity) and, since 2026-12-10, by
phi_box_recheck.py and stencil_box_recheck.py (the q_* functions: polynomials over Q as plain Fraction lists, built
on the same code with K = QQ). Standard library only; nothing imported from physverify. Plain functions on tuples
and lists of Fractions.

FIELD. K = Q[x]/(m), m monic with rational coefficients, deg m in 1..4, irreducible over Q, and a rational interval
(lo, hi] holding exactly one real root alpha of m (the input format irk.make_field accepts). K is a dict
{"m": coefficients low -> high, "d": deg m, "iv": [lo, hi]}; "iv" is narrowed in place as signs are found. An element
is a tuple of d Fractions, its coordinates in 1, alpha, ..., alpha^(d-1).
* product: the product of the coordinate polynomials, folded back with a table of alpha^k (k = d .. 2d - 2) in the
  power basis, built once per field;
* inverse: the d x d matrix of multiplication by a, solved for the coordinates of 1 by Gaussian elimination over Q
  (a singular matrix means m is not irreducible: it raises);
* sign of a nonzero element e (e(alpha) != 0 since m is irreducible and deg e < d): bisect (lo, hi] by the SIGN OF m
  at the midpoint (alpha is a simple root, so m changes sign there and only there in the interval) until
  |e(c)| > r * sum_k k |e_k| R^(k-1), c the midpoint, r the half-width and R = max(|lo|, |hi|): a mean-value bound
  on |e(x) - e(c)| over the interval. irk.Field.sign bisects with Sturm counts of m and an interval-Horner enclosure.
* irreducibility: m is rescaled to a monic integer n(y) = D^d m(y / D); a rational root of n is an integer, and the
  real roots of n are isolated (Descartes, below) inside the Cauchy bound and each isolating interval is narrowed to
  width < 1/2, so the integers to try are the at most one inside each; for d = 4 with no rational root, n factors
  into two quadratics over Z iff its resolvent cubic t^3 - b t^2 + (ac - 4e) t - (a^2 e - 4be + c^2) (n = y^4 + a y^3
  + b y^2 + c y + e) has an integer root t = q + s with a^2 - 4(b - t) and t^2 - 4e perfect squares, the factors
  then (y^2 + p y + q)(y^2 + r y + s) with p, r and q, s the roots of X^2 - aX + (b - t) and X^2 - tX + e; every
  factorisation found is confirmed by multiplying it out. irk tries every divisor of n(0) and solves for p and r.
  No limit on |n(0)|.

ROOTS. distinct_roots(K, p, a, b) counts the distinct real roots of p in (a, b] (b None: +infinity) by Descartes'
rule of signs with bisection (the Vincent-Collins-Akritas method): p is made square-free (p / gcd(p, p')), the open
interval (a, b) is mapped onto (0, inf) by x = (a + b y) / (1 + y), and the sign variations V of the coefficients of
(1 + y)^n p((a + b y) / (1 + y)) bound the number of roots in (a, b) with the same parity: V = 0 gives none, V = 1
exactly one; otherwise the interval is halved (the midpoint tested exactly). For (a, inf), h(u) = p(a + u) is
counted on (0, 1), at u = 1, and on (1, inf) as the open (0, 1) of the reversed polynomial u^n h(1/u). No Sturm
sequence anywhere.

NONNEGATIVITY. nonneg_halfline(K, f) decides f(t) >= 0 for all t >= 0: Yun's square-free decomposition
f = c f_1 f_2^2 f_3^3 ..., the odd part O = f_1 f_3 f_5 ...; f changes sign on (0, inf) only at the roots of O, so
f >= 0 on [0, inf) iff f is the zero polynomial, or O has no root in (0, inf) and the leading coefficient of f is
positive (the sign of f near +infinity; t = 0 follows by continuity). irk.nonneg_halfline instead isolates the
roots of the square-free part with Sturm counts and evaluates f at one sample in every gap.

OVER Q (q_*). q_gcd, q_divmod, q_square_free are p_gcd, p_divmod, square_free with K = QQ. q_roots(p, a, b,
closed) counts distinct real roots on an open or closed interval, either end possibly infinite, by distinct_roots
(Descartes, above). q_nonneg_on(p, lo, hi) decides p >= 0 on [lo, hi] by the Moebius map x = (lo + hi t)/(1 + t)
onto t in [0, inf) and nonneg_halfline. schemes/univariate.py, which the doors phi_box.py and stencil_box.py use,
counts roots with Sturm sequences and decides nonnegativity by a Sturm count of the odd part plus one interior
sample; the square-free decomposition (Yun) is the same algorithm here, written separately.

Anything outside this (a degree outside 1..4, a float, a sign or a root count not settled within the limits)
raises Undecided with a code: the caller reports UNKNOWN, never a pass.
"""

from __future__ import annotations

from fractions import Fraction
from math import floor, isqrt

MAX_DEGREE = 4
MAX_BISECT = 4000           # midpoint steps for one sign
MAX_DEPTH = 400             # bisection depth of one Descartes root count


class Undecided(ValueError):
    """An input or a computation this module does not decide; `code` names the reason."""

    def __init__(self, code: str, why: str):
        super().__init__(f"{code}: {why}")
        self.code = code
        self.why = why


# ---------------------------------------------------------------- rationals

def rat(x) -> Fraction:
    """An int, a Fraction or a rational / decimal string (not a float, not a bool)."""
    if isinstance(x, (bool, float)) or not isinstance(x, (int, Fraction, str)):
        raise Undecided("BAD_ENTRY", f"{x!r}: not an exact rational")
    try:
        return Fraction(x.strip() if isinstance(x, str) else x)
    except (ValueError, ZeroDivisionError):
        raise Undecided("BAD_ENTRY", f"{x!r}: not a rational") from None


def _sgn(q) -> int:
    return (q > 0) - (q < 0)


def _qeval(m, x):
    """A rational polynomial (low -> high) at a rational x."""
    acc = Fraction(0)
    for c in reversed(m):
        acc = acc * x + c
    return acc


def _qmul(p, q):
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] += x * y
    return out


# ---------------------------------------------------------------- the field

def field(m, interval) -> dict:
    """K = Q[x]/(m) with alpha the root of m in (lo, hi]. Raises Undecided on every failed check."""
    if not isinstance(m, (list, tuple)) or not isinstance(interval, (list, tuple)) or len(interval) != 2:
        raise Undecided("FIELD_BAD", f"m = {m!r}, interval = {interval!r}")
    mm = [rat(x) for x in m]
    lo, hi = rat(interval[0]), rat(interval[1])
    while mm and mm[-1] == 0:
        mm.pop()
    d = len(mm) - 1
    if not 1 <= d <= MAX_DEGREE:
        raise Undecided("FIELD_DEGREE", f"deg m = {d}: decided for 1..{MAX_DEGREE}")
    if mm[-1] != 1:
        raise Undecided("FIELD_NOT_MONIC", f"leading coefficient {mm[-1]}")
    if not lo < hi:
        raise Undecided("FIELD_INTERVAL", f"({lo}, {hi}] is empty")
    witness = reducible(mm)
    if witness:
        raise Undecided("FIELD_REDUCIBLE", f"m is reducible over Q ({witness})")
    n = distinct_roots(QQ, [(c,) for c in mm], lo, hi)
    if n != 1:
        raise Undecided("FIELD_INTERVAL", f"({lo}, {hi}] holds {n} real roots of m, not 1")
    K = {"m": tuple(mm), "d": d, "iv": [lo, hi]}
    if d > 1:
        # irreducible, so alpha is simple and irrational: m(lo), m(hi) are nonzero with opposite signs
        if _sgn(_qeval(mm, lo)) * _sgn(_qeval(mm, hi)) != -1:
            raise Undecided("FIELD_INTERVAL", "m does not change sign over the interval")
        K["fold"] = _fold_table(mm)
    return K


def _fold_table(m):
    """alpha^k in the power basis for k = d .. 2d - 2."""
    d = len(m) - 1
    cur = [-c for c in m[:d]]                    # alpha^d
    out = [tuple(cur)]
    for _ in range(d - 2):
        top = cur[-1]
        cur = [Fraction(0)] + cur[:-1]
        cur = [x - top * c for x, c in zip(cur, m[:d])]
        out.append(tuple(cur))
    return out


QQ = {"m": (Fraction(0), Fraction(1)), "d": 1, "iv": [Fraction(-1), Fraction(1)]}


def c(K, q) -> tuple:
    return (Fraction(q),) + (Fraction(0),) * (K["d"] - 1)


def zero(K) -> tuple:
    return c(K, 0)


def one(K) -> tuple:
    return c(K, 1)


def add(K, a, b):
    return tuple(x + y for x, y in zip(a, b))


def neg(K, a):
    return tuple(-x for x in a)


def sub(K, a, b):
    return tuple(x - y for x, y in zip(a, b))


def is_zero(K, a) -> bool:
    return all(x == 0 for x in a)


def eq(K, a, b) -> bool:
    return tuple(a) == tuple(b)


def mul(K, a, b):
    d = K["d"]
    if d == 1:
        return (a[0] * b[0],)
    raw = _qmul(a, b)
    out = list(raw[:d])
    for k, coeff in enumerate(raw[d:]):
        if coeff:
            out = [x + coeff * y for x, y in zip(out, K["fold"][k])]
    return tuple(out)


def inv(K, a):
    """Solve (multiplication by a) x = 1 over Q."""
    d = K["d"]
    if is_zero(K, a):
        raise ZeroDivisionError("inverse of 0 in the field")
    if d == 1:
        return (1 / a[0],)
    basis = [tuple(Fraction(int(i == j)) for i in range(d)) for j in range(d)]
    cols = [mul(K, a, e) for e in basis]                  # column j = a * alpha^j
    M = [[cols[j][i] for j in range(d)] + [Fraction(int(i == 0))] for i in range(d)]
    for k in range(d):
        piv = next((i for i in range(k, d) if M[i][k] != 0), None)
        if piv is None:
            raise ArithmeticError("multiplication by a nonzero element is singular: m is not irreducible")
        M[k], M[piv] = M[piv], M[k]
        p = M[k][k]
        M[k] = [x / p for x in M[k]]
        for i in range(d):
            if i != k and M[i][k] != 0:
                f = M[i][k]
                M[i] = [x - f * y for x, y in zip(M[i], M[k])]
    return tuple(M[i][d] for i in range(d))


def sign(K, a) -> int:
    if is_zero(K, a):
        return 0
    if K["d"] == 1:
        return _sgn(a[0])
    m = K["m"]
    lo, hi = K["iv"]
    s_lo = _sgn(_qeval(m, lo))
    lip = [k * abs(x) for k, x in enumerate(a)][1:]          # |e'| coefficients
    for _ in range(MAX_BISECT):
        mid, r = (lo + hi) / 2, (hi - lo) / 2
        R = max(abs(lo), abs(hi))
        bound = r * sum(x * R ** k for k, x in enumerate(lip))
        v = _qeval(a, mid)
        if abs(v) > bound:
            K["iv"] = [lo, hi]
            return _sgn(v)
        s = _sgn(_qeval(m, mid))
        if s == 0:
            raise ArithmeticError("m has a rational root: not irreducible")
        if s == s_lo:
            lo = mid
        else:
            hi = mid
    K["iv"] = [lo, hi]
    raise Undecided("FIELD_LIMIT", f"sign not settled after {MAX_BISECT} bisections")


def read(K, x) -> tuple:
    """An entry: a rational, or a list of at most d rationals (power basis)."""
    if isinstance(x, (list, tuple)):
        if not 1 <= len(x) <= K["d"]:
            raise Undecided("BAD_ENTRY", f"{x!r}: at most {K['d']} coordinates")
        v = tuple(rat(y) for y in x)
        return v + (Fraction(0),) * (K["d"] - len(v))
    return c(K, rat(x))


def _scale_q(q, a):
    return tuple(q * x for x in a)


# ---------------------------------------------------------------- polynomials over K (lists, low -> high)

def p_trim(K, p):
    p = list(p)
    while p and is_zero(K, p[-1]):
        p.pop()
    return p


def p_add(K, p, q):
    if len(p) < len(q):
        p, q = q, p
    return p_trim(K, [add(K, x, q[i]) if i < len(q) else x for i, x in enumerate(p)])


def p_neg(K, p):
    return [neg(K, x) for x in p]


def p_sub(K, p, q):
    return p_add(K, p, p_neg(K, q))


def p_mul(K, p, q):
    if not p or not q:
        return []
    out = [zero(K)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if is_zero(K, x):
            continue
        for j, y in enumerate(q):
            out[i + j] = add(K, out[i + j], mul(K, x, y))
    return p_trim(K, out)


def p_scale(K, a, p):
    return p_trim(K, [mul(K, a, x) for x in p])


def p_divmod(K, a, b):
    b = p_trim(K, b)
    if not b:
        raise ZeroDivisionError("polynomial division by 0")
    r = p_trim(K, a)
    lead_inv = inv(K, b[-1])
    q = [zero(K)] * max(len(r) - len(b) + 1, 0)
    while r and len(r) >= len(b):
        k = len(r) - len(b)
        t = mul(K, r[-1], lead_inv)
        q[k] = t
        r = p_sub(K, r, [zero(K)] * k + p_scale(K, t, b))
    return p_trim(K, q), r


def p_exact_div(K, a, b):
    q, r = p_divmod(K, a, b)
    if r:
        raise ArithmeticError("inexact polynomial division")
    return q


def p_deriv(K, p):
    return p_trim(K, [_scale_q(Fraction(k), x) for k, x in enumerate(p)][1:])


def p_monic(K, p):
    return p_scale(K, inv(K, p[-1]), p) if p else []


def p_gcd(K, a, b):
    """Monic gcd; [] if both are 0."""
    a, b = p_trim(K, a), p_trim(K, b)
    while b:
        a, b = b, p_divmod(K, a, b)[1]
    return p_monic(K, a)


def p_eval(K, p, x):
    acc = zero(K)
    for coeff in reversed(p):
        acc = add(K, mul(K, acc, x), coeff)
    return acc


def p_eval_q(K, p, t):
    """p at a rational t (K-element)."""
    acc = zero(K)
    for coeff in reversed(p):
        acc = add(K, _scale_q(t, acc), coeff)
    return acc


def sign_at(K, p, t) -> int:
    return sign(K, p_eval_q(K, p, Fraction(t)))


def square_free(K, p):
    p = p_trim(K, p)
    if len(p) <= 1:
        return p
    return p_exact_div(K, p, p_gcd(K, p, p_deriv(K, p)))


def yun(K, f):
    """Yun's square-free decomposition: [f_1, f_2, ...] monic with f = lead(f) prod f_i^i."""
    f = p_trim(K, f)
    if len(f) <= 1:
        return []
    d0 = p_deriv(K, f)
    a0 = p_gcd(K, f, d0)
    b, cc = p_exact_div(K, f, a0), p_exact_div(K, d0, a0)
    dd = p_sub(K, cc, p_deriv(K, b))
    out = []
    while len(b) > 1:
        ai = p_gcd(K, b, dd)
        b = p_exact_div(K, b, ai)
        cc = p_exact_div(K, dd, ai)
        dd = p_sub(K, cc, p_deriv(K, b))
        out.append(ai)
    return out


# ---------------------------------------------------------------- Descartes root counting

def _variations(K, p) -> int:
    s = [x for x in (sign(K, e) for e in p) if x]
    return sum(1 for u, v in zip(s, s[1:]) if u != v)


def _qpow(base, k):
    out = [Fraction(1)]
    for _ in range(k):
        out = _qmul(out, base)
    return out


def _moebius(K, p, a, b):
    """Coefficients of (1 + y)^n p((a + b y) / (1 + y)), n = deg p."""
    n = len(p) - 1
    out = [zero(K)] * (n + 1)
    for k, coeff in enumerate(p):
        if is_zero(K, coeff):
            continue
        r = _qmul(_qpow([a, b], k), _qpow([Fraction(1), Fraction(1)], n - k))
        for i, q in enumerate(r):
            if q:
                out[i] = add(K, out[i], _scale_q(q, coeff))
    return out


def _open_roots(K, g, a, b, depth=0) -> int:
    """Real roots of the square-free g in the open interval (a, b), a < b rational."""
    if depth > MAX_DEPTH:
        raise Undecided("ROOT_LIMIT", f"root count not settled within {MAX_DEPTH} bisections")
    v = _variations(K, _moebius(K, g, a, b))
    if v <= 1:
        return v
    mid = (a + b) / 2
    return (_open_roots(K, g, a, mid, depth + 1) + int(is_zero(K, p_eval_q(K, g, mid)))
            + _open_roots(K, g, mid, b, depth + 1))


def _shift(K, p, a):
    """p(x + a), by Horner's rule in x + a."""
    out = []
    for coeff in reversed(p):
        out = p_add(K, p_add(K, [_scale_q(a, x) for x in out], [zero(K)] + out), [coeff])
    return out


def distinct_roots(K, p, a, b=None) -> int:
    """Distinct real roots of p (nonzero) in (a, b]; b None is +infinity."""
    g = square_free(K, p)
    if not g:
        raise ValueError("root count of the zero polynomial")
    if len(g) == 1:
        return 0
    a = Fraction(a)
    if b is not None:
        b = Fraction(b)
        if b <= a:
            return 0
        return _open_roots(K, g, a, b) + int(is_zero(K, p_eval_q(K, g, b)))
    # (a, inf): h(u) = g(a + u) on u in (0, 1), u = 1, and u in (1, inf), the last as the reversed
    # polynomial u^n h(1/u) on (0, 1)
    h = _shift(K, g, a)
    if is_zero(K, h[0]):
        h = h[1:]                            # a root at x = a is not in (a, inf); h is square-free, so one factor u
    if len(h) <= 1:
        return 0
    one_q = Fraction(1)
    return (_open_roots(K, h, Fraction(0), one_q) + int(is_zero(K, p_eval_q(K, h, one_q)))
            + _open_roots(K, h[::-1], Fraction(0), one_q))


def nonneg_halfline(K, f) -> bool:
    """f(t) >= 0 for every t >= 0 (exact): odd part of Yun's decomposition has no root in (0, inf), lead(f) > 0."""
    f = p_trim(K, f)
    if not f:
        return True
    odd = [one(K)]
    for i, fi in enumerate(yun(K, f), start=1):
        if i % 2:
            odd = p_mul(K, odd, fi)
    if len(odd) > 1 and distinct_roots(K, odd, 0, None):
        return False
    return sign(K, f[-1]) > 0


# ---------------------------------------------------------------- polynomials over Q (plain Fraction lists)
# For the limiter and stencil re-checks. Each wraps the K = QQ code above (an element is a 1-tuple), so the gcd,
# division, root counts and nonnegativity are the ones irk_recheck.py already runs, not written a second time.

def _to(p):
    return [(Fraction(x),) for x in p]


def _back(P):
    return [x[0] for x in P]


def q_trim(p) -> list:
    p = [Fraction(x) for x in p]
    while p and p[-1] == 0:
        p.pop()
    return p


def q_add(p, q, s=1) -> list:
    n = max(len(p), len(q))
    return q_trim([(p[i] if i < len(p) else 0) + s * (q[i] if i < len(q) else 0) for i in range(n)])


def q_mul(p, q) -> list:
    return q_trim(_qmul(p, q)) if p and q else []


def q_pow(p, k: int) -> list:
    return q_trim(_qpow(q_trim(p), k)) if k else [Fraction(1)]


def q_eval(p, x) -> Fraction:
    return _qeval([Fraction(c) for c in p], Fraction(x))


def q_divmod(a, b) -> tuple[list, list]:
    qq, r = p_divmod(QQ, _to(a), _to(b))
    return _back(qq), _back(r)


def q_gcd(a, b) -> list:
    """Monic gcd; [] if both are 0."""
    return _back(p_gcd(QQ, _to(a), _to(b)))


def q_square_free(p) -> list:
    """p / gcd(p, p'), monic; [] for p = 0."""
    g = square_free(QQ, _to(p))
    return _back(p_monic(QQ, g))


def q_roots(p, a=None, b=None, closed=False) -> int:
    """Distinct real roots of the nonzero p in the open interval (a, b) ([a, b] if closed); None ends are infinite.
    Descartes with bisection (distinct_roots); (-inf, b) is (-b, inf) for p(-x)."""
    P = _to(q_trim(p))
    if not P:
        raise ValueError("root count of the zero polynomial")
    a = None if a is None else Fraction(a)
    b = None if b is None else Fraction(b)
    ends = 0
    if closed:
        ends = sum(1 for e in {a, b} if e is not None and is_zero(QQ, p_eval_q(QQ, P, e)))
    if a is not None and b is not None:
        if b <= a:
            return ends if a == b else 0
        return distinct_roots(QQ, P, a, b) - int(is_zero(QQ, p_eval_q(QQ, P, b))) + ends
    if a is not None:
        return distinct_roots(QQ, P, a, None) + ends
    R = [(c[0] * (-1) ** k,) for k, c in enumerate(P)]                    # p(-x)
    if b is not None:
        return distinct_roots(QQ, R, -b, None) + ends
    return (distinct_roots(QQ, P, Fraction(0), None) + int(P[0][0] == 0)
            + distinct_roots(QQ, R, Fraction(0), None))


def q_nonneg_on(p, lo, hi) -> bool:
    """p(x) >= 0 for every x in [lo, hi] (exact). x = (lo + hi t)/(1 + t) maps t in [0, inf) onto [lo, hi), and
    g(t) = (1 + t)^n p(x) has the sign of p(x) there, so the question is nonneg_halfline(g) (Yun's odd part of g has
    no root in (0, inf), Descartes, and lead(g) > 0); hi itself follows by continuity and is evaluated as well.
    An even-multiplicity root inside (a double root of p is a double root of g) is allowed. univariate.nonneg_on
    instead counts the odd part's roots in (lo, hi) with a Sturm sequence and samples one interior point."""
    p, lo, hi = q_trim(p), Fraction(lo), Fraction(hi)
    if lo > hi:
        raise Undecided("EMPTY_INTERVAL", f"[{lo}, {hi}] is empty")
    if not p:
        return True
    if lo == hi:
        return _qeval(p, lo) >= 0
    g = p_trim(QQ, _moebius(QQ, _to(p), lo, hi))
    return nonneg_halfline(QQ, g) and _qeval(p, hi) >= 0


# ---------------------------------------------------------------- irreducibility over Q

def _integer_monic(m):
    d, D = len(m) - 1, 1
    for x in m:
        D = D * x.denominator // _gcd(D, x.denominator)
    return [int(m[k] * Fraction(D) ** (d - k)) for k in range(d + 1)]


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def _isolate(g, a, b, depth=0):
    """Real roots of the square-free rational g in (a, b): exact roots and open intervals of width < 1/2, one root
    each."""
    if depth > MAX_DEPTH:
        raise Undecided("ROOT_LIMIT", "integer roots not isolated")
    gk = [(x,) for x in g]
    v = _variations(QQ, _moebius(QQ, gk, a, b))
    if v == 0:
        return [], []
    if v == 1 and b - a < Fraction(1, 2):
        return [], [(a, b)]
    mid = (a + b) / 2
    e1, i1 = _isolate(g, a, mid, depth + 1)
    e2, i2 = _isolate(g, mid, b, depth + 1)
    return e1 + ([mid] if _qeval(g, mid) == 0 else []) + e2, i1 + i2


def integer_roots(n) -> list[int]:
    """Integer roots of a monic integer polynomial (low -> high)."""
    n = [Fraction(x) for x in n]
    if n[0] == 0:
        return sorted({0} | set(integer_roots(n[1:]) if len(n) > 2 else []))
    g = [x[0] for x in square_free(QQ, [(x,) for x in n])]
    B = 1 + max(abs(x) for x in n[:-1])            # Cauchy: every root has |y| < B
    exact, ivs = _isolate(g, -B, B)
    cands = [x for x in exact if x.denominator == 1]
    for lo, hi in ivs:
        k = floor(lo) + 1                            # the one integer that can lie in (lo, hi), width < 1/2
        if k < hi:
            cands.append(Fraction(k))
    return sorted({int(x) for x in cands if _qeval(n, x) == 0})


def reducible(m) -> str | None:
    """A witness that the monic rational m (deg 1..4) factors over Q, or None if it is irreducible."""
    d = len(m) - 1
    if d == 1:
        return None
    n = _integer_monic(m)
    roots = integer_roots(n)
    if roots:
        return f"n(y) has the root y = {roots[0]}"
    if d < 4:
        return None
    e, cc, b, a = n[0], n[1], n[2], n[3]
    cubic = [-(a * a * e - 4 * b * e + cc * cc), a * cc - 4 * e, -b, 1]
    for t in integer_roots(cubic):
        d1, d2 = a * a - 4 * (b - t), t * t - 4 * e
        if d1 < 0 or d2 < 0 or isqrt(d1) ** 2 != d1 or isqrt(d2) ** 2 != d2:
            continue
        r1, r2 = isqrt(d1), isqrt(d2)
        for p in (Fraction(a + r1, 2), Fraction(a - r1, 2)):
            q = Fraction(t + r2, 2)
            if _qmul([q, p, Fraction(1)], [t - q, a - p, Fraction(1)]) == [Fraction(x) for x in n]:
                return f"n(y) = (y^2 + {p} y + {q})(y^2 + {a - p} y + {t - q})"
    return None
