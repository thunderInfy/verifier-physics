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

`denominators(e)` is the companion question, for a denominator that vanishes at SOME states: it lists what e
divides by, as written (the right side of every quotient, the base of every negative power, wherever it stands:
inside a square root or a function too), leaving out the ones that are a non-zero constant in the fragment above
(2, 1/3, pi - 3). e is defined only where all of them are non-zero, so a verdict reached after cancelling or
clearing one of them is a verdict about those states, and the checker has to say so. It does not see what is
not written as a division: log(u) at u <= 0, a square root or a rational power of a negative number, and a
denominator hidden in a name the spec does not spell out.
"""

from __future__ import annotations

import itertools
from fractions import Fraction

from . import limits
from .expr import E, lit, substitute, to_str, variables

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
    """a*b; refused (limits.OutsideBounds) while multiplying past MAX_EXPANSION_TERMS terms or a coefficient
    of more than MAX_COEFFICIENT_BITS bits."""
    out: Poly = {}
    for m1, c1 in a.items():
        for m2, c2 in b.items():
            e = dict(m1)
            for v, k in m2:
                e[v] = e.get(v, 0) + k
            m = tuple(sorted(e.items()))
            p = c1 * c2
            if max(p.numerator.bit_length(), p.denominator.bit_length()) > limits.MAX_COEFFICIENT_BITS:
                limits.coefficient_ok(p, "defined._mul")
            c = out.get(m, 0) + p
            if c:
                out[m] = c
            else:
                out.pop(m, None)
        if len(out) > limits.MAX_EXPANSION_TERMS:
            limits.terms_ok(len(out), "defined._mul")
    return out


def _pow(a: Poly, k: int) -> Poly | None:
    limits.power_ok(k, "defined._pow")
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


def _constant(d: E) -> bool:
    """Is d a non-zero constant in the fragment (a rational function of pi alone, not the zero one)?"""
    try:
        nf = _nf(d, {})
    except (_Undefined, RecursionError):
        return False
    return bool(nf and nf[0]) and all(v == "pi" for p in nf for m in p for v, _ in m)


def as_written(d: E) -> str:
    s = to_str(d)
    return s[1:-1] if d.kind in ("add", "sub", "mul", "div") else s


def denominator_nodes(e: E) -> list[E]:
    """The subexpressions e divides by that are not non-zero constants, each once, in the order written."""
    out: dict = {}
    seen: dict = {}                  # a subexpression that is one object has the same denominators again

    def walk(x: E):
        if id(x) in seen:
            return
        seen[id(x)] = x
        for a in x.args:
            walk(a)
        d = x.args[1] if x.kind == "div" else x.args[0] if x.kind in ("powi", "rpow") and x.q < 0 else None
        if d is not None and as_written(d) not in out and not _constant(d):
            out[as_written(d)] = d
    try:
        walk(e)
    except RecursionError:
        pass
    return list(out.values())


def monomial_in(d: E, names) -> bool:
    """Is the numerator of d, in the fragment, one monomial (times a non-zero rational) in the variables `names`
    only? Then d is non-zero wherever those variables are and d is defined (what d itself divides by is a
    denominator of its own, asked separately). False for a sum, for a variable outside `names`, and for
    anything the fragment cannot normalise."""
    try:
        nf = _nf(d, {})
    except (_Undefined, RecursionError):
        return False
    return bool(nf) and len(nf[0]) == 1 and all(v in names for m in nf[0] for v, _ in m)


def not_decided(reached: list[str], held: str) -> str:
    """The detail of a for-all claim that is not decided because the spec divides by `reached`, denominators that
    are 0 at states the claim quantifies over; `held` is what was established where they are non-zero. A verdict
    may not shrink the claim's own quantifier: the narrower statement is a finding, never the verdict."""
    d = ", ".join(reached)
    one = len(reached) == 1
    what = ("a state variable" if one and reached[0].isidentifier() else
            "which involves a state variable" if one else "which involve state variables")
    return (f"the spec divides by {d}, {what} the claim's data reach; the claim as stated is not decided. "
            f"What holds: {held}, on the states where {d} {'is' if one else 'are'} non-zero")


# The values tried for each state variable of a denominator, 0 first (in every set a scheme claim quantifies over:
# all states, the positive states, the states within a bound).
_TRIED = tuple(Fraction(x) for x in ("0", "1", "-1", "1/2", "2", "-1/2", "-2", "3", "-3", "1/3", "-1/3"))
_MAX_TRIED = 2000            # assignments tried per denominator


def vanishes_at(d: E, state: dict) -> bool:
    """The replay of a zero: is d, with the values `state` (variable -> Fraction) put in, identically zero in the
    variables left (dt/dx, the Fourier variable, ...)? Exact: its normal form's numerator is the zero polynomial.
    False when the substituted d is outside the fragment of `_nf` or divides by an identically zero expression
    of its own (that is a denominator of its own, asked separately)."""
    try:
        nf = _nf(substitute(d, {v: lit(q) for v, q in state.items()}), {})
    except (_Undefined, RecursionError, limits.OutsideBounds):
        return False
    return nf is not None and not nf[0]


def zero_state(d: E, outside) -> dict | None:
    """A state at which the denominator d is exactly 0, whatever the values of the variables in `outside` (dt/dx,
    a param, a variable a domain declares positive, which are not assigned): {state variable: Fraction}, each
    confirmed by `vanishes_at`; None when none is found. Tried: every assignment of the values `_TRIED` to the
    state variables of d (at most `_MAX_TRIED`), then, for each variable, the root of d where d is linear in it
    with rational coefficients once the others have values. None does not mean d is non-zero on the states (a
    root that depends on lam, an irrational root, uR^2 + 1 are not found or do not exist)."""
    names = sorted(variables(d) - set(outside))
    if not names:
        return None
    for n, values in enumerate(itertools.product(_TRIED, repeat=len(names))):
        if n >= _MAX_TRIED:
            break
        state = dict(zip(names, values))
        if vanishes_at(d, state):
            return state
    for v in names:
        others = [w for w in names if w != v]
        for n, values in enumerate(itertools.product(_TRIED, repeat=len(others))):
            if n >= _MAX_TRIED // len(names):
                break
            state = dict(zip(others, values))
            try:
                nf = _nf(substitute(d, {w: lit(q) for w, q in state.items()}), {})
            except (_Undefined, RecursionError, limits.OutsideBounds):
                continue
            if not nf or any(w != v for m in nf[0] for w, _ in m):
                continue
            c1, c0 = nf[0].get(((v, 1),), Fraction(0)), nf[0].get((), Fraction(0))
            if c1 and set(nf[0]) <= {((v, 1),), ()}:
                state[v] = -c0 / c1
                if vanishes_at(d, state):
                    return state
    return None


def denominators(e: E) -> list[str]:
    """`denominator_nodes(e)` as text: what must be non-zero for e, as written, to have a value (see the module
    docstring for what is and is not seen)."""
    return [as_written(d) for d in denominator_nodes(e)]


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
