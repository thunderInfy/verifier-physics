"""Exact normal form for the expressions that numerical fluxes use.

A `Poly` is a Laurent polynomial over Q whose atoms are variables and square roots
`sqrt(p)` of polynomials that are obviously non-negative (every monomial has a positive
coefficient and even exponents; so sqrt(u^2) = |u| is allowed). The only rewrite rule
beyond ring arithmetic is sqrt(p)^2 = p, which holds because p >= 0. `sqrt` of an exact
square r^2 is r when r is non-negative by form (sqrt(u^4/4) = u^2/2), and otherwise one
canonical atom (sqrt(4*u^2) = 2*sqrt(u^2)); see its docstring.

Two expressions with the same normal form are equal wherever every denominator is
non-zero. Different normal forms do NOT prove the expressions differ (the atoms may be
related, e.g. sqrt(u^2*v^2) and sqrt(u^2)*sqrt(v^2)); callers must then find an exact counterexample point.
sqrt(q^2k) is also accepted for any q, since a syntactic even power is non-negative. Anything outside this fragment (pi, sin, non-integer powers, division by a sum) raises
`Undecided`.

Domain-positive variables (`positive=` in `from_expr` and `sqrt`). A caller that works on a stated
domain where some variables are > 0 (the depth h and gravity g of shallow water) may pass them as
`positive`; then sqrt(p) is also accepted when p is non-negative by form with those variables at
any exponent (e.g. sqrt(g*h)). Soundness: on the domain p >= 0, so sqrt(p) is real and
sqrt(p)^2 = p there, which is the only rule the normal form uses. Off the domain the atom means
nothing, so every result built from such an atom holds on the domain only, and the caller must
record "these variables are > 0" as a side condition of its verdict. Without `positive` nothing
changes.
"""

from __future__ import annotations

import functools
from fractions import Fraction
from math import gcd, isqrt, lcm

from .. import limits
from ..expr import E, intern

MAX_TERMS, MAX_BITS = limits.MAX_EXPANSION_TERMS, limits.MAX_COEFFICIENT_BITS
Poly = dict  # {monomial: Fraction}; monomial = tuple of (atom, exponent), sorted


class Undecided(Exception):
    """The expression is outside the fragment this normal form decides."""


class _Atom(tuple):
    """A square-root atom ("s", items): a plain tuple (same equality, repr and order) that caches its
    hash and repr, which nested limiters otherwise recompute over and over."""
    def __hash__(self):
        try:
            return self._h
        except AttributeError:
            self._h = tuple.__hash__(self)
            return self._h

    def __repr__(self):
        try:
            return self._r
        except AttributeError:
            self._r = tuple.__repr__(self)
            return self._r


_ATOMS: dict = {}           # hash-consing of square-root atoms: one object per value
_ATOMS_MAX = 1 << 16        # cleared when it grows past this (only sharing is lost, never a value)


def _atom(items: tuple) -> _Atom:
    """The square-root atom ("s", items), shared: an equal atom built earlier is returned instead of a new
    one, so equal atoms are the same object and comparing two atoms never re-walks a shared sub-atom."""
    a = _Atom(("s", items))
    got = _ATOMS.get(a)
    if got is not None:
        return got
    if len(_ATOMS) >= _ATOMS_MAX:
        _ATOMS.clear()
    _ATOMS[a] = a
    return a


def _key(x):
    """Sort key: orders as repr(x) would (the order every normal form, witness and certificate has always
    been written in), without building repr(x). Nested limiters make an atom's repr grow by a factor of
    about 100 per level (its sub-atoms are written out each time they occur: 250 MB at minmod depth 4),
    while the distinct atoms stay few; `_repr_cmp` compares two values element by element and decides a
    pair of atoms once."""
    return _REPR_ORDER(x)


_CMP: dict = {}             # (id a, id b) -> (a, b, cmp(repr a, repr b)) for atoms a, b


def _first(x) -> str:
    return "(" if isinstance(x, tuple) else repr(x)[0]


def _repr_cmp(x, y) -> int:
    """The sign of cmp(repr(x), repr(y)), for the values a normal form is made of: tuples (and atoms), and
    the variable names, int exponents and Fraction coefficients in them.

    Why element by element is the same order. Values of different kinds have reprs that differ at the first
    character ('(' a tuple, a quote a name, a digit or '-' an int, 'F' a Fraction). Two tuples' reprs are
    "(" + ", ".join(element reprs) + ")" (",)" for one element), so they are ordered by the first pair of
    elements that differ, PROVIDED a difference of two element reprs is decided inside the elements. It is,
    or one repr is a proper prefix of the other: tuples, names and Fractions close at their last character,
    so only an int can be a proper prefix of another (1 and 12); then the shorter continues with ',' or ')'
    and the longer with a digit, so the shorter is smaller, as in the comparison of the two strings. When
    every common element is equal, the shorter tuple continues with ')', the longer with ', ': the shorter
    is smaller, except a tuple of one element (",)" against ", ": the longer is smaller) and the empty tuple
    (')' against the first character of the other's first element)."""
    if x is y:
        return 0
    tx, ty = isinstance(x, tuple), isinstance(y, tuple)
    if not (tx and ty):
        if tx or ty or type(x) is not type(y):
            a, b = _first(x), _first(y)
            if a != b:
                return -1 if a < b else 1
        a, b = repr(x), repr(y)
        return (a > b) - (a < b)
    atoms = isinstance(x, _Atom) and isinstance(y, _Atom)
    if atoms:
        hit = _CMP.get((id(x), id(y)))
        if hit is not None and hit[0] is x and hit[1] is y:
            return hit[2]
    out = 0
    for a, b in zip(x, y):
        out = _repr_cmp(a, b)
        if out:
            break
    else:
        if len(x) != len(y):
            short, sign = (x, -1) if len(x) < len(y) else (y, 1)
            other = y if short is x else x
            if not short:
                out = sign if ")" < _first(other[0]) else -sign
            elif len(short) == 1:
                out = -sign
            else:
                out = sign
    if atoms:
        if len(_CMP) >= _ATOMS_MAX:
            _CMP.clear()
        _CMP[id(x), id(y)] = (x, y, out)
    return out


_REPR_ORDER = functools.cmp_to_key(_repr_cmp)


def _mono(pairs: dict) -> tuple:
    return tuple(sorted(((a, k) for a, k in pairs.items() if k != 0), key=_key))


def const(q) -> Poly:
    q = Fraction(q)
    return {(): q} if q else {}


def var(name: str) -> Poly:
    return {((("v", name), 1),): Fraction(1)}


def add(p: Poly, q: Poly, sign: int = 1) -> Poly:
    out = dict(p)
    _add_into(out, q, sign)
    return out


def scale(p: Poly, c) -> Poly:
    return {m: v * c for m, v in p.items()} if c else {}


def _mono_mul(m1: tuple, m2: tuple) -> Poly:
    pairs: dict = dict(m1)
    for a, k in m2:
        pairs[a] = pairs.get(a, 0) + k
    out: Poly = {(): Fraction(1)}
    for a, k in pairs.items():
        if a[0] == "s" and k >= 2:  # sqrt(p)^k = sqrt(p)^(k mod 2) * p^(k div 2)
            out = mul(out, _atom_power(a, k // 2))
            pairs[a] = k % 2
    rest = {_mono(pairs): Fraction(1)}
    return rest if out == {(): Fraction(1)} else mul(out, rest)


def _atom_power(a, n: int) -> Poly:
    """power(p, n) for the radicand p of the square-root atom a, kept on the atom (a._pw) when a is an _Atom:
    the rewrite sqrt(p)^2 = p meets the same atom again and again under nested limiters. Exact: the value
    depends on the atom's value and n alone, and nothing mutates a Poly it is given (mul, add and scale build
    new dicts), so the stored dict is never changed by its users."""
    if not isinstance(a, _Atom):
        return power(dict(a[1]), n)
    try:
        got = a._pw
    except AttributeError:
        got = a._pw = {}
    if n not in got:
        got[n] = power(dict(a[1]), n)
    return got[n]


def _add_into(out: Poly, q: Poly, sign: int = 1) -> None:
    """`add(out, q, sign)` in place: the same entries in the same order, without copying out."""
    for m, c in q.items():
        out[m] = out.get(m, 0) + sign * c
        if not out[m]:
            del out[m]


def mul(p: Poly, q: Poly) -> Poly:
    """p*q. Refused (limits.OutsideBounds) while multiplying, as soon as the result has more terms than
    MAX_EXPANSION_TERMS or a product of coefficients more bits than MAX_COEFFICIENT_BITS."""
    out: Poly = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            c = c1 * c2
            if c.denominator.bit_length() > MAX_BITS or c.numerator.bit_length() > MAX_BITS:
                limits.coefficient_ok(c, "schemes.poly.mul")
            _add_into(out, scale(_mono_mul(m1, m2), c))
        if len(out) > MAX_TERMS:
            limits.terms_ok(len(out), "schemes.poly.mul")
    return out


def power(p: Poly, n: int) -> Poly:
    limits.power_ok(n, "schemes.poly.power")
    if n < 0:
        return power(inverse(p), -n)
    out: Poly = {(): Fraction(1)}
    for _ in range(n):
        out = mul(out, p)
    return out


def inverse(p: Poly) -> Poly:
    """1/p, only for a single monomial over plain variables (assumed non-zero)."""
    if len(p) != 1:
        raise Undecided("division by a sum is outside the polynomial fragment")
    ((m, c),) = p.items()
    if any(a[0] != "v" for a, _ in m):
        raise Undecided("division by a square root")
    return {_mono({a: -k for a, k in m}): 1 / c}


def _obviously_nonneg(p: Poly) -> bool:
    return all(c > 0 and all(k % 2 == 0 for a, k in m if a[0] == "v") for m, c in p.items())


def _exact_sqrt(q: Fraction) -> Fraction | None:
    n, d = isqrt(q.numerator), isqrt(q.denominator)
    return Fraction(n, d) if n * n == q.numerator and d * d == q.denominator else None


def sqrt(p: Poly, nonneg: bool = False) -> Poly:
    """sqrt(p); `nonneg` says p >= 0 is already known (a syntactic square, or a substitution
    instance of an atom already shown non-negative everywhere).

    Exact squares. If p is the square of a polynomial r over plain variables (`square_root`: r * r == p
    as polynomials, exact rational coefficients, r's leading coefficient > 0), then p >= 0 everywhere,
    so the argument is accepted whatever `nonneg` says, and:
      - if r is non-negative by form (`_obviously_nonneg`: positive coefficients, even exponents), the
        result is r itself. Soundness: on the reals sqrt(r^2) = |r|, and |r| = r where r >= 0, which
        holds at every point (each monomial of r is >= 0), wherever every denominator is non-zero;
      - otherwise the result is c * sqrt(r0^2), where r = c * r0, c > 0 rational and r0 has coprime
        integer coefficients with a positive leading one (`_content`). Soundness: sqrt(c^2 r0^2) =
        |c| |r0| = c sqrt(r0^2), with no claim about the sign of r0. This makes the atom canonical:
        r and -r square to the same p, and p, 4p, p/4 give the same atom times 2, 1, 1/2.
    |r| = r is used only where r is non-negative by form, never where r could be negative."""
    if not p:
        return {}
    if set(p) == {()} and p[()] > 0 and _exact_sqrt(p[()]) is not None:
        return const(_exact_sqrt(p[()]))
    r = square_root(p)
    if r is not None:
        if _obviously_nonneg(r):
            return dict(r)
        c = _content(r)
        return scale(_sqrt_atom(scale(p, 1 / (c * c))), c)
    if not (nonneg or _obviously_nonneg(p)):
        raise Undecided(f"cannot show sqrt argument {show(p)} is non-negative")
    return _sqrt_atom(p)


def _sqrt_atom(p: Poly) -> Poly:
    return {((_atom(tuple(sorted(p.items(), key=_key))), 1),): Fraction(1)}


def _content(r: Poly) -> Fraction:
    """c > 0 with r / c having coprime integer coefficients: the gcd of the numerators over the lcm of the
    denominators."""
    num, den = 0, 1
    for q in r.values():
        num, den = gcd(num, q.numerator), lcm(den, q.denominator)
    return Fraction(num, den)


_ROOTS: dict = {}           # radicand items -> square_root's answer (cleared past _ATOMS_MAX: time only)


def square_root(p: Poly) -> Poly | None:
    """r with r * r == p as polynomials and r's leading coefficient > 0 (the first monomial in lex order
    of the exponent vectors, variables sorted by name), for p over plain variables (Laurent exponents
    allowed); None if there is none, or p has a square-root atom (then nothing is tried), or r would have
    more than MAX_EXPANSION_TERMS terms. Exact: the answer is checked by multiplying r by itself."""
    if not p or any(a[0] != "v" for m in p for a, _ in m):
        return None
    key = tuple(sorted(p.items(), key=_key))
    if key not in _ROOTS:
        if len(_ROOTS) >= _ATOMS_MAX:
            _ROOTS.clear()
        try:
            _ROOTS[key] = _square_root(p)
        except limits.OutsideBounds:
            _ROOTS[key] = None
    return _ROOTS[key]


def _square_root(p: Poly) -> Poly | None:
    """The leading-term recursion: r's leading term is the square root of p's (even exponents, a rational
    square coefficient); each next term t of r is (the leading term of p - r^2) / (2 * r's leading term),
    and its exponents must lie in half of p's exponent box (the Newton polytope of r^2 is twice r's), so
    the strictly decreasing terms are finitely many."""
    names = sorted({a[1] for m in p for a, _ in m})
    rest = {tuple(dict((a[1], k) for a, k in m).get(n, 0) for n in names): c for m, c in p.items()}
    lo = [min(v[i] for v in rest) for i in range(len(names))]
    hi = [max(v[i] for v in rest) for i in range(len(names))]
    top = max(rest)
    c0 = _exact_sqrt(rest[top]) if rest[top] > 0 and not any(e % 2 for e in top) else None
    if c0 is None:
        return None
    lead = tuple(e // 2 for e in top)
    root: dict = {}
    term = (lead, c0)
    while term is not None:
        t, ct = term
        for s, cs in list(root.items()) + [(t, ct / 2)]:
            m = tuple(a + b for a, b in zip(s, t))
            rest[m] = rest.get(m, 0) - 2 * ct * cs
            if not rest[m]:
                del rest[m]
        root[t] = ct
        term = _next_term(rest, lead, c0, lo, hi) if rest else None
        if rest and (term is None or len(root) >= MAX_TERMS):
            return None
    r = {_mono({("v", n): k for n, k in zip(names, t)}): c for t, c in root.items()}
    return r if mul(r, r) == p else None


def _next_term(rest: dict, lead: tuple, c0: Fraction, lo: list, hi: list):
    """(t, c): the term with t + lead = the leading monomial of `rest`, or None if t leaves half the box."""
    m = max(rest)
    t = tuple(a - b for a, b in zip(m, lead))
    if any(not (x <= 2 * e <= y) for x, e, y in zip(lo, t, hi)):
        return None
    return t, rest[m] / (2 * c0)


# The normal form without a sqrt hook, kept across calls. The checks of one scheme normalise the same update
# several times (conservation, linear_coefficients, monotonicity: each builds it afresh), and with nested
# limiters one normalisation is seconds. _SHARED is an `expr.intern` table kept across calls, so equal trees
# get the same shared node whatever call they come from; _DEFAULT maps (id of a shared node, positive) to
# (node, its normal form). Exact: without a hook the normal form of a node is a function of the node's value
# and `positive` alone (the same code on the same value; the atoms are equal values whether or not _ATOMS
# was cleared in between), and a stored node is kept alive, so its id is never reused while the entry is
# there. With a hook the result depends on the hook (the sign cells' assignment), so nothing is kept across
# calls. Both are cleared together, before a call and never during one, when _DEFAULT grows past _ATOMS_MAX
# entries or the intern table (or its map of the input nodes seen, under the key None) past 4 * _ATOMS_MAX:
# only time is lost, never a value. No expression is hashed: the table's keys are kinds, ids, names, numbers.
_SHARED: dict = {}
_DEFAULT: dict = {}


def from_expr(e: E, sqrt_hook=None, positive=(), _memo: dict | None = None) -> Poly:
    """Normal form of e. `sqrt_hook(e, rec)`, if given, replaces the default handling of every
    sqrt node (rec normalises a subexpression with the same hook). `positive`: variables known to
    be > 0 on the caller's domain (see the module docstring); they only widen which sqrt arguments
    are accepted. Equal subtrees are normalised once per call (the result is the same); without a hook,
    once across calls too (_DEFAULT). The caller gets its own copy of the dict."""
    if _memo is None:
        if sqrt_hook is not None:
            e, _memo = intern(e), {}
        else:
            if (len(_DEFAULT) >= _ATOMS_MAX or len(_SHARED) >= 4 * _ATOMS_MAX
                    or len(_SHARED.get(None, ())) >= 4 * _ATOMS_MAX):
                _DEFAULT.clear()
                _SHARED.clear()
            e, _memo = intern(e, _SHARED), _DefaultMemo(tuple(sorted(positive)))
        return dict(from_expr(e, sqrt_hook, positive, _memo))
    if id(e) in _memo:
        return _memo[id(e)][1]
    out = _from_expr(e, sqrt_hook, positive, _memo)
    _memo[id(e)] = (e, out)
    return out


class _DefaultMemo:
    """The memo of a call without a hook: a view of _DEFAULT for one value of `positive`."""
    __slots__ = ("positive",)

    def __init__(self, positive: tuple):
        self.positive = positive

    def __contains__(self, i) -> bool:
        return (i, self.positive) in _DEFAULT

    def __getitem__(self, i):
        return _DEFAULT[i, self.positive]

    def __setitem__(self, i, value) -> None:
        _DEFAULT[i, self.positive] = value


def _from_expr(e: E, sqrt_hook, positive, _memo) -> Poly:
    rec = lambda x: from_expr(x, sqrt_hook, positive, _memo)
    k, a = e.kind, e.args
    if k == "var": return var(e.name)
    if k == "lit": return const(e.q)
    if k == "neg": return scale(rec(a[0]), -1)
    if k == "add": return add(rec(a[0]), rec(a[1]))
    if k == "sub": return add(rec(a[0]), rec(a[1]), -1)
    if k == "mul": return mul(rec(a[0]), rec(a[1]))
    if k == "div": return mul(rec(a[0]), inverse(rec(a[1])))
    if k == "powi": return power(rec(a[0]), e.q)
    if k == "sqrt" and sqrt_hook: return sqrt_hook(e, rec)
    if k == "sqrt":
        arg = rec(a[0])
        return sqrt(arg, (a[0].kind == "powi" and a[0].q % 2 == 0)
                    or bool(positive) and nonneg_by_form(arg, positive=positive))
    raise Undecided(f"{k} is outside the polynomial fragment")


def subst(p: Poly, env: dict[str, Poly], _cache: dict | None = None) -> Poly:
    """Replace variables by polynomials (re-normalizing square roots; each distinct square-root atom
    is re-normalized once per call)."""
    cache = {} if _cache is None else _cache
    out: Poly = {}
    for m, c in p.items():
        term: Poly = const(c)
        for a, k in m:
            if a[0] == "v":
                term = mul(term, power(env[a[1]], k) if a[1] in env else {_mono({a: k}): Fraction(1)})
            else:
                if a not in cache:
                    cache[a] = sqrt(subst(dict(a[1]), env, cache), nonneg=True)
                term = mul(term, power(cache[a], k))
        _add_into(out, term)
    return out


def evaluate(p: Poly, env: dict[str, Fraction], _cache: dict | None = None) -> Fraction | None:
    """Exact value at a rational point, or None if a square root is irrational there (each distinct
    square-root atom is evaluated once per call)."""
    cache = {} if _cache is None else _cache
    total = Fraction(0)
    for m, c in p.items():
        for a, k in m:
            if a[0] == "v":
                c *= Fraction(env[a[1]]) ** k
                continue
            if a not in cache:
                inner = evaluate(dict(a[1]), env, cache)
                cache[a] = None if inner is None else _exact_sqrt(inner)
            r = cache[a]
            if r is None:
                return None
            c *= r ** k
        total += c
    return total


def variables(p: Poly) -> set[str]:
    out: set[str] = set()
    for m in p:
        for a, _ in m:
            out |= {a[1]} if a[0] == "v" else _atom_variables(a)
    return out


def _atom_variables(a: _Atom) -> frozenset:
    """The variables of a square-root atom, kept on the atom (a shared sub-atom is walked once)."""
    try:
        return a._v
    except AttributeError:
        a._v = frozenset(variables(dict(a[1])))
        return a._v


def divide_difference(p: Poly, x: str, y: str, k: int) -> Poly | None:
    """q with p = (y - x)^k * q as an identity of normal forms, or None if there is none.

    Substitutes y = x + h and keeps p only if every monomial carries h^k explicitly; square-root
    atoms are re-normalised with their argument in terms of x and h. Then h = y - x is put back.
    """
    h = "_h"
    ph = subst(p, {y: add(var(x), var(h))})
    q: Poly = {}
    for m, c in ph.items():
        e = dict(m).get(("v", h), 0)
        if e < k:
            return None
        q = add(q, {_mono({**dict(m), ("v", h): e - k}): c})
    q = subst(q, {h: add(var(y), var(x), -1)})
    return q if not add(p, mul(power(add(var(y), var(x), -1), k), q), -1) else None


def derivative(p: Poly, x: str) -> Poly:
    """dp/dx by the power rule, for p whose square-root atoms do not involve x (on a sign cell
    every |.| has already been replaced by +-(.), so the cell polynomial qualifies)."""
    out: Poly = {}
    for m, c in p.items():
        d = dict(m)
        if any(a[0] == "s" and x in variables(dict(a[1])) for a in d):
            raise Undecided(f"derivative in {x} of a square root of an expression in {x}")
        k = d.pop(("v", x), 0)
        if k:
            out = add(out, {_mono({**d, ("v", x): k - 1}): c * k})
    return out


def nonneg_by_form(p: Poly, nonneg=(), positive=()) -> bool:
    """p >= 0 because every coefficient is positive and every factor of every monomial is >= 0:
    variables in `nonneg` (any exponent >= 0), in `positive` (any exponent), the rest only to
    even powers; square-root atoms are >= 0 by construction."""
    for m, c in p.items():
        if c <= 0:
            return False
        for a, k in m:
            if a[0] != "v" or a[1] in positive:
                continue
            if (k < 0) if a[1] in nonneg else (k % 2 != 0):
                return False
    return True


def positive_by_form(p: Poly, positive=()) -> bool:
    """p > 0 where every variable in `positive` is > 0: p is non-negative by form and at least one
    monomial is a product of `positive` variables only (no square root, which may vanish, and no
    other variable, whose even power may vanish), so that monomial is > 0 and the rest are >= 0."""
    return nonneg_by_form(p, positive=positive) and any(
        all(a[0] == "v" and a[1] in positive for a, _ in m) for m in p)


SHOW_MAX = 1 << 20          # characters of a written-out normal form before atoms are named instead


class _TooLong(Exception):
    pass


def show(p: Poly) -> str:
    """p as text, every square-root atom written out where it occurs. Past SHOW_MAX characters (nested
    limiters: the written-out form grows by a factor of about 100 per level of minmod) the atoms are
    named instead, `@1`, `@2`, ..., inner first, and defined once after the polynomial:
    `<p> where @1 = sqrt(...), @2 = sqrt(... @1 ...)`."""
    try:
        return _show(p, lambda a: _atom_text(a), [0])
    except _TooLong:
        names: dict = {}
        defs: list = []

        def name(a):
            if a not in names:
                inner = _show(dict(a[1]), name, None)
                names[a] = f"@{len(names) + 1}"
                defs.append(f"{names[a]} = sqrt({inner})")
            return names[a]
        body = _show(p, name, None)
        return f"{body} where " + ", ".join(defs)


def _atom_text(a: _Atom) -> str:
    """sqrt(<argument>) written out, kept on the atom; _TooLong past SHOW_MAX."""
    try:
        return a._s
    except AttributeError:
        a._s = f"sqrt({_show(dict(a[1]), _atom_text, [0])})"
        return a._s


def _show(p: Poly, atom_text, used: list | None) -> str:
    if not p:
        return "0"
    terms = []
    for m, c in sorted(p.items(), key=lambda mc: _key(mc[0])):
        factors = [(a[1] if a[0] == "v" else atom_text(a)) + (f"^{k}" if k != 1 else "") for a, k in m]
        if used is not None:
            used[0] += sum(map(len, factors))
            if used[0] > SHOW_MAX:
                raise _TooLong
        head = [] if c == 1 and factors else ["-"] if c == -1 and factors else [limits.printable(c)]
        terms.append("".join(head) + ("*" if head != ["-"] and head and factors else "") + "*".join(factors))
    return " + ".join(terms).replace("+ -", "- ")
