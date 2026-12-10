"""Exact machinery for implicit and IMEX Runge-Kutta tables: order, stability function, A- and L-stability.

Not wired into any claim kind (IMEX stage 1, part B); the IMEX stage 1 ladder benchmark (runs 1 and 2) runs it on
named textbook tables, each VERIFIED / REFUTED re-checked as below. Every public function returns a plain dict
{"claim", "verdict", "reason", "code", "certificate"}; VERIFIED and REFUTED are
returned only after physverify/irk_recheck.py:recheck re-derives them from the certificate alone (otherwise the
verdict is UNKNOWN('certificate failed re-check: ...'), as in rk_box.py).

THE NUMBERS. Entries live in a real number field K = Q[x]/(m(x)), m monic and irreducible over Q, deg m <= 4, with
a rational isolating interval (lo, hi] holding exactly one real root alpha of m (Sturm count). An element is the
tuple of its d = deg m coordinates in the basis 1, alpha, ..., alpha^(d-1). Irreducibility is decided exactly: m is
rescaled to a monic integer polynomial n(y) = D^d m(y/D) (D = lcm of the denominators), which factors over Q iff it
factors over Z into monic factors (Gauss); a rational root is then an integer divisor of n(0) (all divisors tried)
and, for d = 4, a factor (y^2 + p y + q)(y^2 + r y + s) needs q s = n(0) with q a divisor: for each q the linear
equations of the y^3 and y coefficients fix p and r (or, when q = s, a discriminant that must be a perfect square),
checked exactly. |n(0)| above MAX_DIVISOR gives UNKNOWN (a limit), as do deg m > 4 and every failed check: never a
pass. The sign of a nonzero element e(alpha) (e != 0 with deg e < deg m cannot vanish at alpha) is found by
bisecting the isolating interval with exact Sturm counts of m until the interval-Horner enclosure of e over it
excludes 0. Plain Fractions are the d = 1 case (m = x, alpha = 0).

ORDER. Trees and gammas from rk_box.trees (up to rk_box.MAX_ORDER), Phi with the FULL matrix A:
Phi_i(t) = 1, Phi_i([t1..tk]) = prod_k sum_j a_ij Phi_j(tk); the residual of t is sum_i b_i Phi_i(t) - 1/gamma(t).
Order p is VERIFIED iff every residual of order <= p is exactly 0, else REFUTED with the first failing tree (the
rk_box.trees order) and its exact residual; p outside 1..MAX_ORDER is UNKNOWN.

STABILITY FUNCTION. R(z) = P(z)/Q(z), P = det(I - zA + z 1 b^T), Q = det(I - zA), coefficients in K, computed by
Bareiss's fraction-free elimination on the polynomial matrices over K[z] (every division exact; row swaps for a
zero pivot). The re-check recomputes both by evaluation at s + 1 rational points and interpolation.
A-STABILITY is decided on the reduced pair (P, Q divided by their monic gcd over K, so a cancelled factor cannot
refute): A-stable iff (1) "pole": every root of Q lies in Re z > 0: the Routh array of Q(-z) (leading coefficient
made positive) has every first-column entry > 0; a zero entry (a root on the axis or worse) is a failure; and
(2) "axis": E(y) = |Q(iy)|^2 - |P(iy)|^2 >= 0 for real y. E is even, E(y) = F(y^2); F >= 0 on [0, inf) is decided
by the square-free part G = F / gcd(F, F'), its Sturm sequence, the number N of roots of G in (0, inf), and N + 1
rational samples t_0 < ... < t_N with #roots of G in (0, t_k] = k and G(t_k) != 0, one in each gap between the
roots: F has one sign in each gap, so F >= 0 iff F(t_k) > 0 for every k (F = 0 identically passes). (1) and (2)
together are A-stability by the maximum principle (R is analytic on Re z <= 0 and bounded at infinity whenever (2)
holds). L-stable iff A-stable and (3) "r_inf": deg P < deg Q (reduced); R(inf) = lead(P)/lead(Q) is recorded when
the degrees agree. a_stable and l_stable evaluate all three every time (no short-circuit) and put each one's status
(PASS, FAIL, or UNKNOWN with its reason) and certificate in certificate["conditions"]. NAMING RULE (the ladder's
rule (b)): REFUTED names the FIRST failing graded condition in the order pole > axis > r_inf
(certificate["failed_first"], verdict code POLE / AXIS / R_INF); a decided failure is named even if a later one is
UNKNOWN, and an UNKNOWN earlier than the named one is listed in "undecided_before"; with no failure, an UNKNOWN makes
the verdict UNKNOWN (never a pass). A nonconstant gcd(P, Q) is reported in certificate["cancelled"]: at its roots
I - zA is singular, so the stage equations have no unique solution there although R is finite; reported, never
graded.
Stiffly accurate: the last row of A equals b exactly.

IMEX (additive pairs on bicoloured trees) is in physverify/irk_imex.py, on the field, tables and verdicts here.

REFUSALS. decide(kind, ...) refuses multistep / BDF, Rosenbrock / W-methods, claims about solver tolerances and
parametrised families with a reason code (UNKNOWN, never a pass); a non-numeric entry (a symbol) is refused as a
parametrised family; a float entry is refused (write it as a decimal string or a fraction).
"""

from __future__ import annotations

from dataclasses import dataclass, field as _dcfield
from fractions import Fraction
from math import isqrt

from . import rk_box
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

MAX_FIELD_DEGREE = 4
MAX_DIVISOR = 10 ** 12        # |n(0)| above this: irreducibility not decided (UNKNOWN)
MAX_REFINE = 4000             # bisections of the isolating interval for one sign
MAX_ORDER = rk_box.MAX_ORDER
MAX_STAGES = rk_box.MAX_STAGES
CLAIM_KINDS = ("field", "order", "stability_function", "a_stable", "l_stable", "stiffly_accurate", "imex_order",
               "imex_collapse")
REFUSED_KINDS = {
    "multistep": "OUT_OF_SCOPE_MULTISTEP", "bdf": "OUT_OF_SCOPE_MULTISTEP",
    "rosenbrock": "OUT_OF_SCOPE_ROSENBROCK", "w_method": "OUT_OF_SCOPE_ROSENBROCK",
    "solver_tolerance": "OUT_OF_SCOPE_SOLVER_TOLERANCE",
    "parametrised_family": "OUT_OF_SCOPE_PARAMETRISED_FAMILY",
}


class Refused(ValueError):
    """An input this module does not decide; `code` names the reason. Becomes an UNKNOWN verdict, never a pass."""

    def __init__(self, code: str, why: str):
        super().__init__(f"{code}: {why}")
        self.code = code
        self.why = why


# ---------------------------------------------------------------- the number field

@dataclass(eq=False)
class Field:
    """K = Q[x]/(m), alpha the one root of m in (lo, hi]. Elements: tuples of d Fractions."""
    m: tuple
    lo: Fraction
    hi: Fraction
    record: dict = _dcfield(default_factory=dict)
    _sturm: list | None = None

    @property
    def d(self) -> int:
        return len(self.m) - 1

    def c(self, q) -> tuple:
        return (Fraction(q),) + (Fraction(0),) * (self.d - 1)

    def zero(self) -> tuple:
        return self.c(0)

    def one(self) -> tuple:
        return self.c(1)

    def add(self, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def neg(self, a):
        return tuple(-x for x in a)

    def sub(self, a, b):
        return tuple(x - y for x, y in zip(a, b))

    def mul(self, a, b):
        d = self.d
        if d == 1:
            return (a[0] * b[0],)
        prod = [Fraction(0)] * (2 * d - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    prod[i + j] += x * y
        for k in range(2 * d - 2, d - 1, -1):
            c = prod[k]
            if c:
                for j in range(d + 1):
                    prod[k - d + j] -= c * self.m[j]
        return tuple(prod[:d])

    def inv(self, a):
        if self.is_zero(a):
            raise ZeroDivisionError("inverse of 0 in the field")
        if self.d == 1:
            return (1 / a[0],)
        # extended Euclid in Q[x]: s * a + t * m = g, g a nonzero constant since m is irreducible
        r0, r1 = _q(list(self.m)), _q(list(a))
        s0, s1 = [], [QQ.one()]
        while len(r1) > 1:
            q, r = p_divmod(QQ, r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, p_sub(QQ, s0, p_mul(QQ, q, s1))
        g = r1[0][0]
        coeffs = [x[0] / g for x in s1] + [Fraction(0)] * self.d
        return tuple(coeffs[:self.d])

    def is_zero(self, a) -> bool:
        return not any(a)

    def eq(self, a, b) -> bool:
        return tuple(a) == tuple(b)

    def enclose(self, a) -> tuple[Fraction, Fraction]:
        """Interval-Horner enclosure of a(x) for x in the current isolating interval."""
        lo, hi = self.lo, self.hi
        acc = (a[-1], a[-1])
        for x in reversed(a[:-1]):
            ps = (acc[0] * lo, acc[0] * hi, acc[1] * lo, acc[1] * hi)
            acc = (min(ps) + x, max(ps) + x)
        return acc

    def sign(self, a) -> int:
        if self.is_zero(a):
            return 0
        if self.d == 1:
            return 1 if a[0] > 0 else -1
        for _ in range(MAX_REFINE):
            elo, ehi = self.enclose(a)
            if elo > 0:
                return 1
            if ehi < 0:
                return -1
            mid = (self.lo + self.hi) / 2
            if p_count(QQ, self._sturm, self.lo, mid) == 1:
                self.hi = mid
            else:
                self.lo = mid
        raise Refused("FIELD_LIMIT", f"sign not decided after {MAX_REFINE} bisections")

    def read(self, x) -> tuple:
        """An entry: an int, a Fraction, a rational or decimal string, or a list of d of them (power basis)."""
        if isinstance(x, (list, tuple)):
            if not 1 <= len(x) <= self.d:
                raise Refused("BAD_ENTRY", f"{x!r}: a field element has at most {self.d} coordinates")
            v = tuple(_rat(y) for y in x)
            return v + (Fraction(0),) * (self.d - len(v))
        return self.c(_rat(x))

    def show(self, a) -> list:
        return [str(x) for x in a]

    def describe(self) -> dict:
        return {"m": [str(x) for x in self.m], "interval": [str(self.record["lo"]), str(self.record["hi"])]}


def _rat(x) -> Fraction:
    if isinstance(x, bool) or isinstance(x, float):
        raise Refused("FLOAT_ENTRY", f"{x!r}: write an entry as a fraction or a decimal string, not a float")
    if isinstance(x, (int, Fraction)):
        return Fraction(x)
    if isinstance(x, str):
        try:
            return Fraction(x.strip())
        except (ValueError, ZeroDivisionError):
            raise Refused("OUT_OF_SCOPE_PARAMETRISED_FAMILY",
                          f"{x!r} is not a number: symbolic or parametrised entries are not decided") from None
    raise Refused("BAD_ENTRY", f"{x!r}: not a number")


def _q(coeffs) -> list:
    """A Fraction coefficient list as a polynomial over QQ."""
    return p_trim(QQ, [(Fraction(c),) for c in coeffs])


QQ = Field((Fraction(0), Fraction(1)), Fraction(-1), Fraction(1), {"lo": Fraction(-1), "hi": Fraction(1)})


def _divisors(n: int) -> list[int]:
    n = abs(n)
    if n > MAX_DIVISOR:
        raise Refused("FIELD_LIMIT", f"|n(0)| = {n} > {MAX_DIVISOR}: irreducibility not decided")
    small = [k for k in range(1, isqrt(n) + 1) if n % k == 0]
    return sorted(set(small + [n // k for k in small]))


def _integer_monic(m: list[Fraction]) -> list[int]:
    """n(y) = D^d m(y/D), D the lcm of the denominators: monic with integer coefficients."""
    d, D = len(m) - 1, 1
    for c in m:
        D = D * c.denominator // _gcd(D, c.denominator)
    return [int(m[k] * Fraction(D) ** (d - k)) for k in range(d + 1)]


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def irreducibility(m: list[Fraction]) -> dict:
    """{"irreducible": bool, "n": n(y), "witness": a root or a factor or None, "tried": counts}. Exact; may raise
    Refused (limit)."""
    d = len(m) - 1
    n = _integer_monic(m)
    out = {"n": [str(x) for x in n], "witness": None}
    if d == 1:
        return {**out, "irreducible": True, "tried": 0}
    if n[0] == 0:
        return {**out, "irreducible": False, "witness": "root y = 0"}
    divs = _divisors(n[0])
    for q in divs:
        for y in (q, -q):
            if sum(c * y ** k for k, c in enumerate(n)) == 0:
                return {**out, "irreducible": False, "witness": f"root y = {y}"}
    tried = 2 * len(divs)
    if d == 4:
        a, b, c, e = n[3], n[2], n[1], n[0]
        for q0 in divs:
            for q in (q0, -q0):
                s = e // q
                tried += 1
                if q != s:
                    num, den = c - a * q, s - q
                    if num % den:
                        continue
                    p = num // den
                    r = a - p
                    if b == q + s + p * r:
                        return {**out, "irreducible": False, "witness": f"(y^2 + {p} y + {q})(y^2 + {r} y + {s})"}
                elif c == a * q:
                    disc = a * a - 4 * (b - 2 * q)
                    if disc >= 0 and isqrt(disc) ** 2 == disc:
                        return {**out, "irreducible": False,
                                "witness": f"q = s = {q}, p + r = {a}, p r = {b - 2 * q}"}
    return {**out, "irreducible": True, "tried": tried}


def make_field(m, interval) -> Field:
    """The field Q[x]/(m) with alpha the root of m in (lo, hi]; raises Refused (a named reason) on every failed
    check: not monic, degree outside 1..4, reducible, interval not isolating."""
    try:
        mm = [_rat(x) for x in m]
        lo, hi = (_rat(x) for x in interval)
    except (TypeError, ValueError) as e:
        if isinstance(e, Refused):
            raise
        raise Refused("FIELD_BAD", f"m = {m!r}, interval = {interval!r}") from None
    while mm and mm[-1] == 0:
        mm.pop()
    d = len(mm) - 1
    if d < 1:
        raise Refused("FIELD_BAD", "m must have degree >= 1")
    if d > MAX_FIELD_DEGREE:
        raise Refused("FIELD_DEGREE", f"deg m = {d} > {MAX_FIELD_DEGREE}: not decided")
    if mm[-1] != 1:
        raise Refused("FIELD_NOT_MONIC", f"leading coefficient {mm[-1]}, not 1")
    if not lo < hi:
        raise Refused("FIELD_INTERVAL", f"interval ({lo}, {hi}] is empty")
    irr = irreducibility(mm)
    if not irr["irreducible"]:
        raise Refused("FIELD_REDUCIBLE", f"m is reducible over Q ({irr['witness']})")
    mp = _q(mm)
    seq = sturm(QQ, mp)
    count = p_count(QQ, seq, lo, hi)
    if count != 1:
        raise Refused("FIELD_INTERVAL", f"({lo}, {hi}] holds {count} real roots of m, not 1")
    F = Field(tuple(mm), lo, hi, {"lo": lo, "hi": hi, "irreducibility": irr, "roots_in_interval": count})
    F._sturm = seq
    return F


def _field_of(spec) -> Field:
    if spec is None:
        return QQ
    if isinstance(spec, Field):
        return spec
    if not isinstance(spec, dict) or "m" not in spec or "interval" not in spec:
        raise Refused("FIELD_BAD", "field: {'m': [coefficients low to high], 'interval': [lo, hi]}")
    return make_field(spec["m"], spec["interval"])


# ---------------------------------------------------------------- polynomials over a field (lists, low -> high)

def p_trim(F, p):
    p = list(p)
    while p and F.is_zero(p[-1]):
        p.pop()
    return p


def p_add(F, p, q):
    n = max(len(p), len(q))
    z = F.zero()
    return p_trim(F, [F.add(p[k] if k < len(p) else z, q[k] if k < len(q) else z) for k in range(n)])


def p_neg(F, p):
    return [F.neg(x) for x in p]


def p_sub(F, p, q):
    return p_add(F, p, p_neg(F, q))


def p_mul(F, p, q):
    if not p or not q:
        return []
    out = [F.zero()] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if not F.is_zero(x):
            for j, y in enumerate(q):
                out[i + j] = F.add(out[i + j], F.mul(x, y))
    return p_trim(F, out)


def p_scale(F, c, p):
    return p_trim(F, [F.mul(c, x) for x in p])


def p_divmod(F, a, b):
    if not b:
        raise ZeroDivisionError("polynomial division by 0")
    a = list(a)
    inv = F.inv(b[-1])
    q = [F.zero()] * max(len(a) - len(b) + 1, 0)
    while len(a) >= len(b) and a:
        k = len(a) - len(b)
        c = F.mul(a[-1], inv)
        q[k] = c
        for j, y in enumerate(b):
            a[k + j] = F.sub(a[k + j], F.mul(c, y))
        a = p_trim(F, a[:-1])
    return p_trim(F, q), a


def p_exact_div(F, a, b):
    q, r = p_divmod(F, a, b)
    if r:
        raise ArithmeticError("inexact polynomial division")
    return q


def p_deriv(F, p):
    return p_trim(F, [F.mul(F.c(k), p[k]) for k in range(1, len(p))])


def p_gcd(F, a, b):
    """Monic gcd (the zero polynomial if both are 0)."""
    a, b = p_trim(F, a), p_trim(F, b)
    while b:
        a, b = b, p_divmod(F, a, b)[1]
    return p_scale(F, F.inv(a[-1]), a) if a else []


def p_eval(F, p, x):
    acc = F.zero()
    for c in reversed(p):
        acc = F.add(F.mul(acc, x), c)
    return acc


def p_sign_at(F, p, t) -> int:
    return F.sign(p_eval(F, p, F.c(t)))


def sturm(F, p):
    p = p_trim(F, p)
    seq = [p, p_deriv(F, p)]
    while seq[-1]:
        seq.append(p_neg(F, p_divmod(F, seq[-2], seq[-1])[1]))
    return seq[:-1]


def p_variations(F, seq, t) -> int:
    """Sign changes of the sequence at the rational t (None: +infinity), zeros dropped."""
    signs = [F.sign(q[-1]) if t is None else p_sign_at(F, q, t) for q in seq if q]
    signs = [s for s in signs if s]
    return sum(1 for x, y in zip(signs, signs[1:]) if x != y)


def p_count(F, seq, a, b) -> int:
    """Distinct real roots of seq[0] in (a, b] (b None: +infinity)."""
    return p_variations(F, seq, a) - p_variations(F, seq, b)


# ---------------------------------------------------------------- tables

def _matrix(F, A, s, name):
    if not isinstance(A, list) or len(A) != s or any(not isinstance(r, list) or len(r) != s for r in A):
        raise Refused("BAD_SHAPE", f"{name} must be {s} x {s}")
    return [[F.read(x) for x in r] for r in A]


def _vector(F, b, name, s=None):
    if not isinstance(b, list) or (s is not None and len(b) != s):
        raise Refused("BAD_SHAPE", f"{name} must be a list" + (f" of {s} entries" if s else ""))
    if not 1 <= len(b) <= MAX_STAGES:
        raise Refused("LIMIT", f"{len(b)} stages: this module decides 1..{MAX_STAGES}")
    return [F.read(x) for x in b]


def _table(F, A, b):
    bb = _vector(F, b, "b")
    return _matrix(F, A, len(bb), "A"), bb


def _show_matrix(F, A):
    return [[F.show(x) for x in r] for r in A]


def _rowdot(F, row, w):
    acc = F.zero()
    for a, x in zip(row, w):
        if not F.is_zero(a):
            acc = F.add(acc, F.mul(a, x))
    return acc


def _residuals(F, A, b, p) -> list[tuple[str, int, int, tuple]]:
    """(label, order, gamma, residual) for every rooted tree of order <= p, full A."""
    s = len(b)
    phi = {"t": [F.one()] * s}

    def weights(label):
        if label not in phi:
            vec = [F.one()] * s
            for ch in rk_box._children(label):
                w = weights(ch)
                vec = [F.mul(vec[i], _rowdot(F, A[i], w)) for i in range(s)]
            phi[label] = vec
        return phi[label]

    out = []
    for label, n, gamma in rk_box.trees(p):
        r = F.sub(_rowdot(F, b, weights(label)), F.c(Fraction(1, gamma)))
        out.append((label, n, gamma, r))
    return out


# ---------------------------------------------------------------- verdicts

def _verdict(claim, verdict, cert=None, reason=None, code=None) -> dict:
    out = {"claim": claim, "verdict": verdict, "reason": reason, "code": code, "certificate": cert}
    if verdict in (VERIFIED, REFUTED):
        from . import irk_recheck
        ok, why = irk_recheck.recheck(out)
        if not ok:
            out.update(verdict=UNKNOWN, reason=f"certificate failed re-check: {why}", code="RECHECK_FAILED")
    return out


def _guard(claim, fn):
    try:
        return fn()
    except Refused as e:
        return _verdict(claim, UNKNOWN, reason=e.why, code=e.code)


def field_check(m, interval) -> dict:
    """VERIFIED: m is monic, irreducible over Q, deg <= 4, and (lo, hi] isolates one real root."""
    def run():
        F = make_field(m, interval)
        return _verdict("field", VERIFIED, {"field": F.describe(), "irreducibility": F.record["irreducibility"],
                                            "roots_in_interval": 1})
    return _guard("field", run)


def order(A, b, p: int, *, field=None) -> dict:
    """The verdict on "the table (A, b), A full, has order p"."""
    def run():
        F = _field_of(field)
        if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= MAX_ORDER:
            raise Refused("LIMIT", f"order {p!r}: decided for 1..{MAX_ORDER}")
        AA, bb = _table(F, A, b)
        res = _residuals(F, AA, bb, p)
        fails = [r for r in res if not F.is_zero(r[3])]
        bad = fails[0] if fails else None
        cert = {"kind": "order", "field": F.describe(), "A": _show_matrix(F, AA), "b": [F.show(x) for x in bb],
                "p": p, "residuals": [[lab, g, F.show(r)] for lab, _, g, r in res],
                "failing": None if bad is None else bad[0], "failing_all": [r[0] for r in fails]}
        if bad is None:
            return _verdict("order", VERIFIED, cert)
        return _verdict("order", REFUTED, cert, reason=f"tree {bad[0]} (order {bad[1]}): residual "
                                                       f"{F.show(bad[3])} != 0; {len(fails)} of {len(res)} "
                                                       f"conditions fail: {', '.join(r[0] for r in fails)}")
    return _guard("order", run)


def orders(A, b, *, field=None) -> dict:
    """{p: order(A, b, p)} for p = 1..MAX_ORDER."""
    return {p: order(A, b, p, field=field) for p in range(1, MAX_ORDER + 1)}


# ---------------------------------------------------------------- stability function

def bareiss_det(F, M):
    """Determinant of a square matrix of polynomials over F (Bareiss fraction-free elimination over F[z])."""
    M = [list(r) for r in M]
    n, sign, prev = len(M), 1, [F.one()]
    for k in range(n - 1):
        if not M[k][k]:
            swap = next((i for i in range(k + 1, n) if M[i][k]), None)
            if swap is None:
                return []
            M[k], M[swap] = M[swap], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = p_exact_div(F, p_sub(F, p_mul(F, M[i][j], M[k][k]), p_mul(F, M[i][k], M[k][j])), prev)
        prev = M[k][k]
    det = M[n - 1][n - 1]
    return det if sign > 0 else p_neg(F, det)


def _pq(F, A, b):
    s = len(b)
    one, z = F.one(), F.zero()

    def entry(i, j, extra):
        a = F.sub(F.neg(A[i][j]), extra) if extra is not None else F.neg(A[i][j])
        return p_trim(F, [one if i == j else z, a])

    Q = bareiss_det(F, [[entry(i, j, None) for j in range(s)] for i in range(s)])
    P = bareiss_det(F, [[entry(i, j, F.neg(b[j])) for j in range(s)] for i in range(s)])
    return P, Q


def _stability(F, A, b) -> dict:
    P, Q = _pq(F, A, b)
    g = p_gcd(F, P, Q)
    Pr, Qr = p_exact_div(F, P, g), p_exact_div(F, Q, g)
    # normalise Qr(0) = 1 (Q(0) = 1, so g(0) != 0)
    c = F.inv(Qr[0])
    Pr, Qr = p_scale(F, c, Pr), p_scale(F, c, Qr)
    if len(Pr) < len(Qr):
        rinf = ["0"]
    elif len(Pr) == len(Qr):
        rinf = F.show(F.mul(Pr[-1], F.inv(Qr[-1])))
    else:
        rinf = "infinite"
    cancelled = None if len(g) <= 1 else {
        "gcd": [F.show(x) for x in g], "degree": len(g) - 1,
        "roots_note": "at a root z of the gcd, I - zA is singular: the stage equations have no unique solution at "
                      "h*lambda = z although R = P_reduced/Q_reduced is finite there; reported, never graded"}
    return {"P": [F.show(x) for x in P], "Q": [F.show(x) for x in Q], "gcd": [F.show(x) for x in g],
            "cancelled": cancelled,
            "P_reduced": [F.show(x) for x in Pr], "Q_reduced": [F.show(x) for x in Qr],
            "deg_P": len(Pr) - 1, "deg_Q": len(Qr) - 1, "R_inf": rinf,
            "determinant": "Bareiss fraction-free elimination over K[z]"}, Pr, Qr


def stability_function(A, b, *, field=None, claimed=None) -> dict:
    """R = P/Q of the table. With `claimed` = (P, Q) coefficient lists (low -> high): VERIFIED iff
    P * Qc == Pc * Q exactly, else REFUTED. Without it: VERIFIED (the computed R, re-checked)."""
    def run():
        F = _field_of(field)
        AA, bb = _table(F, A, b)
        cert, _, _ = _stability(F, AA, bb)
        cert = {"kind": "stability_function", "field": F.describe(), "A": _show_matrix(F, AA),
                "b": [F.show(x) for x in bb], **cert}
        if claimed is None:
            return _verdict("stability_function", VERIFIED, cert)
        Pc = p_trim(F, [F.read(x) for x in claimed[0]])
        Qc = p_trim(F, [F.read(x) for x in claimed[1]])
        cert["claimed"] = [[F.show(x) for x in Pc], [F.show(x) for x in Qc]]
        P = [F.read(x) for x in cert["P"]]
        Q = [F.read(x) for x in cert["Q"]]
        if not Qc:
            raise Refused("BAD_ENTRY", "claimed Q is the zero polynomial")
        same = p_sub(F, p_mul(F, P, Qc), p_mul(F, Pc, Q)) == []
        return _verdict("stability_function", VERIFIED if same else REFUTED, cert,
                        reason=None if same else "P * Q_claimed != P_claimed * Q")
    return _guard("stability_function", run)


def routh(F, Q) -> tuple[bool, list]:
    """Routh array of Q(-z) (leading coefficient made positive). (all first-column entries > 0, rows)."""
    n = len(Q) - 1
    H = [Q[k] if k % 2 == 0 else F.neg(Q[k]) for k in range(n + 1)]
    a = H[::-1]
    if F.sign(a[0]) < 0:
        a = [F.neg(x) for x in a]
    width = n // 2 + 2
    rows = [a[0::2], a[1::2]][:n + 1]
    rows = [r + [F.zero()] * (width - len(r)) for r in rows]
    while len(rows) < n + 1:
        r0, r1 = rows[-2], rows[-1]
        if F.is_zero(r1[0]):
            break
        inv = F.inv(r1[0])
        rows.append([F.mul(F.sub(F.mul(r1[0], r0[j + 1]), F.mul(r0[0], r1[j + 1])), inv)
                     for j in range(width - 1)] + [F.zero()])
    ok = len(rows) == n + 1 and all(F.sign(r[0]) > 0 for r in rows)
    return ok, rows


def imag_axis_F(F, P, Q):
    """F with F(y^2) = |Q(iy)|^2 - |P(iy)|^2 (P, Q real)."""
    def sq(p):
        # p(iy) = re(y) + i im(y): i^k = 1, i, -1, -i for k = 0, 1, 2, 3 mod 4
        re = p_trim(F, [c if k % 4 == 0 else F.neg(c) if k % 4 == 2 else F.zero() for k, c in enumerate(p)])
        im = p_trim(F, [c if k % 4 == 1 else F.neg(c) if k % 4 == 3 else F.zero() for k, c in enumerate(p)])
        return p_add(F, p_mul(F, re, re), p_mul(F, im, im))

    E = p_sub(F, sq(Q), sq(P))
    if any(not F.is_zero(E[k]) for k in range(1, len(E), 2)):
        raise ArithmeticError("E is not even")
    return E, p_trim(F, E[0::2])


def nonneg_halfline(F, f) -> tuple[bool, dict]:
    """Decide f(t) >= 0 for all t >= 0 (exact). Certificate: square-free part, Sturm counts, gap samples."""
    if not f:
        return True, {"zero": True}
    G = p_exact_div(F, f, p_gcd(F, f, p_deriv(F, f)))
    seq = sturm(F, G)
    N = p_count(F, seq, Fraction(0), None)
    B = Fraction(1)
    while p_count(F, seq, Fraction(0), B) < N:
        B *= 2
    iv, stack = [], [(Fraction(0), B)]
    while stack:
        a, c = stack.pop()
        k = p_count(F, seq, a, c)
        if k == 1:
            iv.append((a, c))
        elif k > 1:
            mid = (a + c) / 2
            stack += [(mid, c), (a, mid)]
    iv.sort()

    def good(t, k):
        return p_sign_at(F, G, t) != 0 and p_count(F, seq, Fraction(0), t) == k

    samples = []
    for k in range(N + 1):
        if k == 0:
            t = iv[0][1] if iv else Fraction(1)
            while not (t > 0 and good(t, 0)):
                t /= 2
        else:
            start, end = iv[k - 1][1], iv[k][1] if k < N else 2 * B
            t, j = start, 0
            while not good(t, k):
                j += 1
                t = start + (end - start) / 2 ** j
        samples.append((t, p_sign_at(F, f, t)))
    ok = all(sg > 0 for _, sg in samples)
    return ok, {"G": [F.show(x) for x in G], "roots_in_(0,inf)": N, "bound": str(B),
                "isolating": [[str(a), str(c)] for a, c in iv],
                "samples": [[str(t), sg] for t, sg in samples]}


CONDITIONS = ("pole", "axis", "r_inf")       # the naming rule's order
COND_CODE = {"pole": "POLE", "axis": "AXIS", "r_inf": "R_INF"}
PASS, FAIL = "PASS", "FAIL"


def _cond(fn) -> dict:
    """One condition's record; a Refused (e.g. a sign not settled within MAX_REFINE) makes it UNKNOWN."""
    try:
        return fn()
    except Refused as e:
        return {"status": UNKNOWN, "code": e.code, "reason": e.why}


def _pole(F, Qr) -> dict:
    ok, rows = routh(F, Qr)
    return {"status": PASS if ok else FAIL, "test": "Routh array of Q_reduced(-z): every root of Q_reduced has "
            "Re z > 0 iff all n + 1 first-column entries are > 0 (a zero entry, e.g. a root on the axis, fails)",
            "routh": [[F.show(x) for x in r] for r in rows], "first_column_signs": [F.sign(r[0]) for r in rows]}


def _axis(F, Pr, Qr) -> dict:
    E, f = imag_axis_F(F, Pr, Qr)
    ok, ecert = nonneg_halfline(F, f)
    return {"status": PASS if ok else FAIL, "test": "E(y) = |Q(iy)|^2 - |P(iy)|^2 = F(y^2) >= 0 for real y; "
            "witness_t = y^2 with F(t) < 0", "E": [F.show(x) for x in E], "F": [F.show(x) for x in f],
            "sturm": ecert, "witness_t": None if ok else next(t for t, sg in ecert["samples"] if sg < 0)}


def _r_inf(base) -> dict:
    return {"status": PASS if base["deg_P"] < base["deg_Q"] else FAIL, "deg_P": base["deg_P"],
            "deg_Q": base["deg_Q"], "R_inf": base["R_inf"]}


def name_first(status: dict, graded: list) -> tuple:
    """The naming rule: (verdict, first failing graded condition in CONDITIONS order, UNKNOWNs before it)."""
    failed = [c for c in graded if status[c] == FAIL]
    if failed:
        return REFUTED, failed[0], [c for c in graded[:graded.index(failed[0])] if status[c] == UNKNOWN]
    return (UNKNOWN if UNKNOWN in [status[c] for c in graded] else VERIFIED), None, []


def _why(name, c) -> str:
    if c["status"] == UNKNOWN:
        return f"{name}: undecided ({c['code']}: {c['reason']})"
    if name == "pole":
        return f"pole: Routh-Hurwitz: Q(z) has a root with Re z <= 0 (first column signs {c['first_column_signs']})"
    if name == "axis":
        return f"axis: E(y) < 0 at y^2 = {c['witness_t']}: |R(iy)| > 1"
    return f"r_inf: R(inf) = {c['R_inf']} != 0 (deg P = {c['deg_P']} >= deg Q = {c['deg_Q']})"


def _stable(kind, A, b, field):
    graded = list(CONDITIONS if kind == "l_stable" else CONDITIONS[:2])

    def run():
        F = _field_of(field)
        AA, bb = _table(F, A, b)
        base, Pr, Qr = _stability(F, AA, bb)
        conds = {"pole": _cond(lambda: _pole(F, Qr)), "axis": _cond(lambda: _axis(F, Pr, Qr)),
                 "r_inf": _cond(lambda: _r_inf(base))}
        verdict, first, before = name_first({c: conds[c]["status"] for c in CONDITIONS}, graded)
        cert = {"kind": kind, "field": F.describe(), "A": _show_matrix(F, AA), "b": [F.show(x) for x in bb], **base,
                "conditions_on": "P_reduced / Q_reduced (P and Q divided by their monic gcd: a cancelled factor is "
                                 "not a pole of R)", "conditions": conds, "graded": graded,
                "rule": "name the first failing graded condition in the order pole > axis > r_inf",
                "failed_first": first, "undecided_before": before}
        if verdict == REFUTED:
            also = [c for c in graded if c != first and conds[c]["status"] == FAIL]
            why = _why(first, conds[first]) + (f"; also failing: {', '.join(also)}" if also else "")
            why += "".join(f"; {_why(c, conds[c])}" for c in before)
            return _verdict(kind, REFUTED, cert, reason=why, code=COND_CODE[first])
        if verdict == UNKNOWN:
            c = next(c for c in graded if conds[c]["status"] == UNKNOWN)
            return _verdict(kind, UNKNOWN, cert, reason=_why(c, conds[c]), code=conds[c]["code"])
        return _verdict(kind, VERIFIED, cert)
    return _guard(kind, run)


def a_stable(A, b, *, field=None) -> dict:
    """Graded: pole, axis (r_inf is evaluated and reported, not graded)."""
    return _stable("a_stable", A, b, field)


def l_stable(A, b, *, field=None) -> dict:
    """Graded: pole, axis, r_inf."""
    return _stable("l_stable", A, b, field)


def stiffly_accurate(A, b, *, field=None) -> dict:
    def run():
        F = _field_of(field)
        AA, bb = _table(F, A, b)
        diff = [j + 1 for j in range(len(bb)) if not F.eq(AA[-1][j], bb[j])]
        cert = {"kind": "stiffly_accurate", "field": F.describe(), "A": _show_matrix(F, AA),
                "b": [F.show(x) for x in bb], "differing_columns": diff}
        return _verdict("stiffly_accurate", REFUTED if diff else VERIFIED, cert,
                        reason=f"last row of A != b in columns {diff}" if diff else None)
    return _guard("stiffly_accurate", run)


# ---------------------------------------------------------------- claim kinds

def decide(kind: str, **inputs) -> dict:
    """The verdict on a claim of the given kind; out-of-scope kinds are refused with a reason code."""
    if kind in REFUSED_KINDS:
        return _verdict(kind, UNKNOWN, reason=f"{kind}: out of scope for the Runge-Kutta table machinery",
                        code=REFUSED_KINDS[kind])
    from . import irk_imex
    fns = {"field": field_check, "order": order, "stability_function": stability_function, "a_stable": a_stable,
           "l_stable": l_stable, "stiffly_accurate": stiffly_accurate, "imex_order": irk_imex.imex_order,
           "imex_collapse": irk_imex.imex_collapse}
    if kind not in fns:
        return _verdict(kind, UNKNOWN, reason=f"unknown claim kind {kind!r}", code="UNKNOWN_CLAIM_KIND")
    try:
        return fns[kind](**inputs)
    except TypeError as e:
        return _verdict(kind, UNKNOWN, reason=f"bad inputs: {e}", code="BAD_INPUT")
