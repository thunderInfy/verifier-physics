"""The reader's exact arithmetic (prereg EC s4, N1-N2): Laurent polynomials over Q in atoms, with half-integer
exponents on positive atoms (the root relation r(x)^2 = x is built into the representation: x^(1/2) * x^(1/2)
= x), and rational functions whose denominator is a product of powers of normalised polynomial factors.

Atoms are strings. Positive atoms (N1 domain): rho_S, p_S, h_S, the parameter atoms G (= gamma - 1, see READER_RULES
P1) and g, and constant roots c[q] (q a positive rational; c[q]^(1/2) = sqrt(q), integer powers folded into the
coefficient). Only positive atoms may carry negative or half-integer exponents; any other atom (velocities,
normal components, log atoms lam(..), opaque atoms) only non-negative integer exponents, so a division by such a
monomial becomes a denominator factor.

Soundness (N0): every operation here is an identity of functions wherever the denominators are nonzero; the zero
test is "the numerator is the zero polynomial". Nothing is evaluated numerically. Exact division (`divexact`) is
the textbook one-divisor division algorithm (lex order on exponent vectors in doubled exponents): it returns the
quotient only if the remainder is zero, which for a single divisor is exactly divisibility.

This module is the reader's "simplifier". ec_recheck.py must not import it (a test inspects that).
"""
from __future__ import annotations

from fractions import Fraction

ZERO = Fraction(0)
ONE = Fraction(1)


class Deadline(Exception):
    """Raised by tick() after the active time limit (N6)."""


_deadline = [None]   # absolute time.monotonic() value, or None
_counter = [0]


def set_deadline(t):
    _deadline[0] = t


def tick():
    _counter[0] += 1
    if _deadline[0] is not None and _counter[0] % 256 == 0:
        import time
        if time.monotonic() > _deadline[0]:
            raise Deadline()


def is_positive_atom(a: str) -> bool:
    return (a.startswith("rho_") or a.startswith("p_") or a.startswith("h_") or a in ("G", "g")
            or a.startswith("c["))


def const_of_root(a: str) -> Fraction:
    return Fraction(a[2:-1])


def root_atom(q: Fraction) -> str:
    return f"c[{q}]"


# ------------------------------------------------------------------------------------------------ monomials

def mono_mul(m1, m2):
    """(coefficient factor, monomial) of m1 * m2; monomials are sorted tuples of (atom, Fraction exponent)."""
    if not m1:
        return ONE, m2
    if not m2:
        return ONE, m1
    d = dict(m1)
    for a, e in m2:
        d[a] = d.get(a, ZERO) + e
    return _norm_mono(d)


def _norm_mono(d):
    c = ONE
    out = []
    for a in sorted(d):
        e = d[a]
        if e == 0:
            continue
        if a.startswith("c["):
            k = e.numerator // e.denominator   # floor
            frac = e - k
            if k:
                c *= const_of_root(a) ** k
            if frac:
                out.append((a, frac))
            continue
        out.append((a, e))
    return c, tuple(out)


def mono_pow(m, k):
    return _norm_mono({a: e * k for a, e in m})


# ------------------------------------------------------------------------------------------------ polynomials

def padd(p, q, s=ONE):
    r = dict(p)
    for m, c in q.items():
        v = r.get(m, ZERO) + s * c
        if v:
            r[m] = v
        else:
            r.pop(m, None)
    return r


def pmul(p, q):
    r = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            tick()
            k, m = mono_mul(m1, m2)
            v = r.get(m, ZERO) + c1 * c2 * k
            if v:
                r[m] = v
            else:
                r.pop(m, None)
    return r


def pscale(p, c, mono=()):
    if c == 0:
        return {}
    r = {}
    for m, v in p.items():
        k, mm = mono_mul(m, mono)
        r[mm] = r.get(mm, ZERO) + v * c * k
    return {m: v for m, v in r.items() if v}


def ppow(p, k):
    r = {(): ONE}
    base = p
    while k:
        if k & 1:
            r = pmul(r, base)
        k >>= 1
        if k:
            base = pmul(base, base)
    return r


def pconst(c):
    c = Fraction(c)
    return {(): c} if c else {}


def patom(a):
    return {((a, ONE),): ONE}


def is_const(p):
    return not p or (len(p) == 1 and () in p)


def const_value(p):
    return p.get((), ZERO) if is_const(p) else None


def freeze(p):
    return tuple(sorted(p.items()))


def _lex_order(*polys):
    atoms = sorted({a for p in polys for m in p for a, _ in m})
    idx = {a: i for i, a in enumerate(atoms)}

    def key(m):
        v = [0] * len(atoms)
        for a, e in m:
            v[idx[a]] = e
        return tuple(v)
    return key


def leading(p, key):
    return max(p, key=key)


def content_split(p):
    """p = coef * mono * q with q content-free (min exponent 0 for every atom) and monic in lex order."""
    atoms = {a for m in p for a, _ in m}
    mins = {}
    for a in atoms:
        mins[a] = min(dict(m).get(a, ZERO) for m in p)
    mono = tuple(sorted((a, e) for a, e in mins.items() if e))
    inv = tuple((a, -e) for a, e in mono)
    q = {}
    for m, c in p.items():
        k, mm = mono_mul(m, inv)
        q[mm] = q.get(mm, ZERO) + c * k
    q = {m: c for m, c in q.items() if c}
    key = _lex_order(q)
    lc = q[leading(q, key)]
    q = {m: c / lc for m, c in q.items()}
    return lc, mono, q


def divexact(a, b):
    """a / b if b divides a in the Laurent ring (b content-free), else None."""
    if not a:
        return {}
    # shift a to non-negative exponents
    atoms = {x for m in a for x, _ in m} | {x for m in b for x, _ in m}
    shift = {}
    for x in atoms:
        mn = min(dict(m).get(x, ZERO) for m in a)
        if mn < 0:
            shift[x] = -mn
    sh = tuple(sorted(shift.items()))
    p = pscale(a, ONE, sh) if sh else dict(a)
    key = _lex_order(p, b)
    lb = leading(b, key)
    cb = b[lb]
    lbd = dict(lb)
    q = {}
    steps = 0
    while p:
        tick()
        steps += 1
        if steps > 20000:
            return None
        lp = leading(p, key)
        lpd = dict(lp)
        # divisible: every exponent of lb <= that of lp (positive atoms may be half-integers; same lattice)
        t = {}
        for x, e in lbd.items():
            if lpd.get(x, ZERO) < e:
                return None
        for x, e in lpd.items():
            t[x] = e - lbd.get(x, ZERO)
        tm = tuple(sorted((x, e) for x, e in t.items() if e))
        tc = p[lp] / cb
        q[tm] = q.get(tm, ZERO) + tc
        p = padd(p, pscale(b, tc, tm), -ONE)
    if sh:
        inv = tuple((x, -e) for x, e in sh)
        q = pscale(q, ONE, inv)
    return {m: c for m, c in q.items() if c}


# ------------------------------------------------------------------------------------------------ rational functions

class RF:
    """num / prod(F_k ^ e_k); den is a dict frozen-factor -> positive int exponent."""
    __slots__ = ("num", "den")

    def __init__(self, num, den=None):
        self.num = num
        self.den = den or {}

    @staticmethod
    def const(c):
        return RF(pconst(c))

    @staticmethod
    def atom(a):
        return RF(patom(a))

    def is_zero(self):
        return not self.num

    def __add__(self, o):
        return _rf_add(self, o, ONE)

    def __sub__(self, o):
        return _rf_add(self, o, -ONE)

    def __neg__(self):
        return RF({m: -c for m, c in self.num.items()}, dict(self.den))

    def __mul__(self, o):
        den = dict(self.den)
        for k, e in o.den.items():
            den[k] = den.get(k, 0) + e
        return RF(pmul(self.num, o.num), den)

    def inv(self):
        if not self.num:
            raise ZeroDivisionError("division by the zero polynomial")
        num = {(): ONE}
        for k, e in self.den.items():
            num = pmul(num, ppow(dict(k), e))
        lc, mono, q = content_split(self.num)
        # positive part of the content is a Laurent unit; any other atom becomes a factor of its own
        pos = tuple((a, -e) for a, e in mono if is_positive_atom(a))
        den = {}
        for a, e in mono:
            if not is_positive_atom(a):
                den[freeze(patom(a))] = den.get(freeze(patom(a)), 0) + int(e)
        if not is_const(q):
            den[freeze(q)] = den.get(freeze(q), 0) + 1
        num = pscale(num, ONE / lc, pos)
        return RF(num, den)

    def __truediv__(self, o):
        return self * o.inv()

    def __pow__(self, k: int):
        if k == 0:
            return RF.const(1)
        if k < 0:
            return self.inv() ** (-k)
        r = RF({(): ONE})
        for _ in range(k):
            r = r * self
        return r

    def const_value(self):
        if self.den:
            return None
        return const_value(self.num)

    def __repr__(self):
        return f"RF({self.num!r} / {self.den!r})"


def _rf_add(x, y, s):
    if not y.num:
        return RF(dict(x.num), dict(x.den))
    if not x.num:
        return RF({m: s * c for m, c in y.num.items()}, dict(y.den))
    if x.den == y.den:
        return RF(padd(x.num, y.num, s), dict(x.den))
    keys = set(x.den) | set(y.den)
    den = {k: max(x.den.get(k, 0), y.den.get(k, 0)) for k in keys}
    nx, ny = x.num, y.num
    for k in keys:
        dx = den[k] - x.den.get(k, 0)
        dy = den[k] - y.den.get(k, 0)
        if dx:
            nx = pmul(nx, ppow(dict(k), dx))
        if dy:
            ny = pmul(ny, ppow(dict(k), dy))
    return RF(padd(nx, ny, s), den)


def cancel(r: RF) -> RF:
    """Divide out denominator factors that divide the numerator exactly (same function, smaller form)."""
    num = r.num
    den = {}
    for k, e in sorted(r.den.items()):
        f = dict(k)
        while e:
            q = divexact(num, f)
            if q is None:
                break
            num, e = q, e - 1
        if e:
            den[k] = e
    return RF(num, den)


def rf_equal(a: RF, b: RF) -> bool:
    return (a - b).is_zero()


GAMMA = {(("G", ONE),): ONE, (): ONE}       # gamma = G + 1
GAMMA_KEY = freeze(GAMMA)


def poly_is_syntactically_positive(p) -> bool:
    return bool(p) and all(c > 0 for c in p.values()) and all(is_positive_atom(a) for m in p for a, _ in m)


def nf_positive(r: RF) -> bool:
    """Syntactic positivity of the normal form (N2): numerator a positive-coefficient sum of monomials in positive
    atoms; every denominator factor the same."""
    r = cancel(r)
    return poly_is_syntactically_positive(r.num) and all(
        poly_is_syntactically_positive(dict(k)) for k in r.den)


def as_monomial(r: RF):
    """(c, mono, j) with r = c * mono * gamma^j, c > 0 rational and mono in positive atoms only, or None."""
    r = cancel(r)
    j = 0
    num = r.num
    den = dict(r.den)
    if GAMMA_KEY in den:
        j -= den.pop(GAMMA_KEY)
    if den:
        return None
    while len(num) > 1:
        q = divexact(num, GAMMA)
        if q is None:
            return None
        num, j = q, j + 1
    if len(num) != 1:
        return None
    (mono, c), = num.items()
    if c <= 0 or not all(is_positive_atom(a) for a, _ in mono):
        return None
    return c, mono, j


def is_square_rational(q: Fraction):
    from math import isqrt
    a, b = q.numerator, q.denominator
    ra, rb = isqrt(a), isqrt(b)
    if ra * ra == a and rb * rb == b:
        return Fraction(ra, rb)
    return None


def rf_atoms(r: RF):
    s = {a for m in r.num for a, _ in m}
    for k in r.den:
        s |= {a for m, _ in k for a, _ in m}
    return s
