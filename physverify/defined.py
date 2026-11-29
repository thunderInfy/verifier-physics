"""Is an expression defined at any state at all?

`why_undefined(e)` returns the first subexpression of `e` that divides by something identically zero (a
quotient whose denominator is the zero function, a negative power of the zero function), or None. Such an
expression has a value at no state, so no claim about it can be decided, in either direction; and it is easy to
lose in a normaliser: careless algebra reads 1/(0^(-1)) as 0, 0/(x - x) as 0, (x - x)/(x - x) as 1, and the
derivative of the "constant" 1/(x - x) as 0. Checkers call this on the expressions of a spec, as written, before
they differentiate, simplify or normalise them.

What it decides, and what it does not. Every subexpression is brought to a quotient N/D of polynomials with
rational coefficients (D not the zero polynomial) where that is possible: variables, rationals, pi (kept as an
indeterminate: it is transcendental, so a polynomial in it with rational coefficients is 0 only as a
polynomial), + - * /, integer powers. There "identically zero" is exact: N is the zero polynomial. A square
root or a rational power of an identically zero argument is zero; of anything else it is "not known to be
zero", as is every function application, and a product with a known-zero factor is zero. So an answer other
than None is always right (wherever the subexpression is defined at all it divides by 0), and None means only
that no identically zero denominator was found: a denominator that vanishes at some states, or one this
fragment cannot normalise, is not reported. Exact arithmetic (Fraction); nothing is sampled.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import E, to_str

Poly = dict          # monomial ((variable, exponent > 0), ...) sorted by variable -> non-zero Fraction
LIMIT = 4000         # monomials; beyond this a normal form is given up (the subexpression is then "not known")


def _add(a: Poly, b: Poly, s: int = 1) -> Poly:
    out = dict(a)
    for m, c in b.items():
        c = out.get(m, 0) + s * c
        if c:
            out[m] = c
        else:
            out.pop(m, None)
    return out


def _mul(a: Poly, b: Poly) -> Poly:
    out: Poly = {}
    for m1, c1 in a.items():
        for m2, c2 in b.items():
            e = dict(m1)
            for v, k in m2:
                e[v] = e.get(v, 0) + k
            m = tuple(sorted(e.items()))
            c = out.get(m, 0) + c1 * c2
            if c:
                out[m] = c
            else:
                out.pop(m, None)
    return out


def _pow(a: Poly, k: int) -> Poly | None:
    out: Poly = {(): Fraction(1)}
    for _ in range(k):
        out = _mul(out, a)
        if len(out) > LIMIT:
            return None
    return out


ONE: Poly = {(): Fraction(1)}
ZERO = ({}, ONE)


class _Undefined(Exception):
    pass


def _nf(e: E, memo: dict):
    """(N, D) with e = N/D and D != 0 as a polynomial, or None when e is outside the fragment (not known to be
    zero). Raises _Undefined(subexpression) at a division by an identically zero expression."""
    if id(e) in memo:
        return memo[id(e)][1]
    k, a = e.kind, e.args
    xs = [_nf(x, memo) for x in a]                       # every argument is looked at, whatever e is
    out = None
    if k == "var":
        out = ({((e.name, 1),): Fraction(1)}, ONE)
    elif k == "pi":
        out = ({(("pi", 1),): Fraction(1)}, ONE)         # no variable is called pi: the parser reads it as the constant
    elif k == "lit":
        out = ({(): Fraction(e.q)} if e.q else {}, ONE)
    elif k == "neg":
        out = xs[0] and (_add({}, xs[0][0], -1), xs[0][1])
    elif k in ("add", "sub"):
        if xs[0] and xs[1]:
            (n1, d1), (n2, d2), s = xs[0], xs[1], 1 if k == "add" else -1
            out = (_add(n1, n2, s), d1) if d1 == d2 else (_add(_mul(n1, d2), _mul(n2, d1), s), _mul(d1, d2))
    elif k == "mul":
        if any(x is not None and not x[0] for x in xs):
            out = ZERO                                   # a zero factor: zero wherever the product is defined
        elif xs[0] and xs[1]:
            out = (_mul(xs[0][0], xs[1][0]), _mul(xs[0][1], xs[1][1]))
    elif k == "div":
        if xs[1] is not None and not xs[1][0]:
            raise _Undefined(e)
        if xs[0] is not None and not xs[0][0]:
            out = ZERO
        elif xs[0] and xs[1]:
            out = (_mul(xs[0][0], xs[1][1]), _mul(xs[0][1], xs[1][0]))
    elif k in ("powi", "rpow"):
        zero = xs[0] is not None and not xs[0][0]
        if zero and e.q < 0:
            raise _Undefined(e)
        if zero and e.q > 0:
            out = ZERO
        elif k == "powi" and xs[0]:
            n, d = (xs[0] if e.q >= 0 else xs[0][::-1])
            n, d = _pow(n, abs(int(e.q))), _pow(d, abs(int(e.q)))
            out = (n, d) if n is not None and d is not None else None
    elif k == "sqrt":
        out = ZERO if xs[0] is not None and not xs[0][0] else None
    if out is not None and (len(out[0]) > LIMIT or len(out[1]) > LIMIT):
        out = None
    memo[id(e)] = (e, out)
    return out


def why_undefined(e: E) -> str | None:
    """The first subexpression of e that divides by something identically zero, as text, or None (see the
    module docstring for what None does and does not say)."""
    try:
        _nf(e, {})
    except _Undefined as ex:
        return f"division by 0: {to_str(ex.args[0])} divides by an expression that is identically zero"
    except RecursionError:
        return None
    return None
