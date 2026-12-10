"""Front door for a limiter harvested from code: the function phi(r) (or a slope limiter L(a, b)), read with box
semantics, against one of four properties. Three verdicts, each certified and re-checked.

INPUT. {"phi": text, "form": "phi" | "slope", "property": "L1" | "L2" | "L3" | "L4"}. The text uses the syntax of
physverify/expr.py: numbers, + - * / ^ (integer exponents), parentheses, abs(x), min(x, y), max(x, y),
minmod(x, y); the variable is r (form "phi") or a, b (form "slope"). Nothing else (no sqrt, exp, ...).

DECIMALS. Every decimal literal of the text is read by physverify/typed_entry.py with S = 6 (the rule agreed for
Runge-Kutta tableaux, 2026-12-02): fewer than 6 significant digits is the exact written decimal; 6 or more is the
closed box [v - h, v + h], h = 5 * 10^-(d+1). Each box literal is a box variable c1, c2, ... in the order of the
text. A literal with an exponent ("1e-3") or a bare point (".5") is refused (UNKNOWN, as typed_entry refuses it).

THE PROPERTIES (all r real; phi must be defined wherever a property reads it):
  L1  phi(r) = 0 for r <= 0, and 0 <= phi(r) <= min(2r, 2) for r > 0             (Sweby's TVD region)
  L2  phi(1) = 1                                                                  (second order on smooth data)
  L3  phi(1/r) = phi(r)/r for every r > 0                                         (symmetry)
  L4  phi(r) = 0 for r <= 0; r <= phi(r) <= min(2r, 1) on (0, 1]; 1 <= phi(r) <= min(r, 2) on [1, inf)
      (the second-order region between minmod and superbee, a fixed region)

THE EXACT DECISION (no box variable left: the input itself, or a witness point). Each property is a list of
conditions f(r) >= 0 or f(r) = 0 on an interval J with rational (or infinite) ends, f built from phi. A function of
this syntax is a rational function of r wherever the sign of every |x| argument is fixed, so:
  1. Critical polynomials. Start from r, r - 1 and r - e for every finite end e of every J. Repeat: cut the line at
     the real roots of the critical polynomials (the "breakpoints"); in each open piece take a rational sample s;
     at s, evaluate every |x| argument innermost-first as a rational function N/D of r (the signs of the inner |.|
     taken at s) and add N and D to the critical set; likewise for every denominator of a division and every
     condition f. Stop when nothing new is added (at most MAX_ROUNDS rounds, total degree MAX_DEGREE).
  2. Why this is a proof. On an open piece no critical polynomial has a root. The innermost |x| arguments are
     rational functions whose N and D are critical, so each has one sign on the whole piece; with those signs
     fixed the next level is a rational function with critical N, D, so it has one sign too; and so on. Hence on
     the piece f = N_f/D_f, with N_f, D_f critical: f is identically 0 (N_f = 0) or has the one strict sign it
     has at s. So "f >= 0 on the piece" iff N_f = 0 or f(s) > 0, and "f = 0 on the piece" iff N_f = 0.
  3. Breakpoints. Roots are isolated exactly: rational roots (the linear factors, and rational roots found by the
     rational-root test) as points; the others as (S, (a, b)) with S the square-free product of all critical
     polynomials and (a, b) rational, S(a) S(b) != 0, exactly one root of S in (a, b) (Sturm). A rational
     breakpoint inside J is checked by exact evaluation there (so a jump of phi is seen). An irrational breakpoint
     rho inside J is covered by continuity: every denominator, as its rational function N/D on the piece to the
     left, has N(rho) != 0 and D(rho) != 0 (gcd with S and a Sturm count in (a, b)); by induction over nesting
     every division is then continuous at rho, so f is, and f(rho) is the limit of the piece's values (>= 0, or
     0). If that test fails the verdict is UNKNOWN.
  4. Unbounded pieces are pieces like any other: no critical root lies in them, so the sign argument of step 2
     holds on the whole ray.
  A failed condition gives an exact rational r0 (a sample or a rational breakpoint) and f(r0), evaluated exactly.

BOX SEMANTICS (the reading of rk_box.py, here for limiters): the printed limiter satisfies the property iff SOME
exact limiter in its box does.
* REFUTED needs an exact r0 and a condition whose interval enclosure over the WHOLE box (exact rational interval
  arithmetic, the box never shrunk) violates it: f(r0) = 0 excluded, or f(r0) < 0 for every point of the box.
  Candidate r0: the counterexamples of the exact decisions at the printed values and at the witness candidates,
  then FIXED_R0.
* VERIFIED needs an exact witness: for each box variable the MAX_WITNESS_CANDIDATES simplest rationals of its box
  (rk_box._candidates: smallest denominators first) and its written decimal; points in order of increasing rank
  sum (rk_box._points), at most MAX_WITNESS_POINTS (rk_box's constant); the first point where the exact decision
  holds is the witness. The search is a heuristic; the proof is the exact decision at the witness.
* Otherwise UNKNOWN, with the reason. With no box variable the exact decision is the verdict.

SLOPE LIMITERS (form "slope"). A slope limiter L(a, b) (a, b the left and right differences) is normalised to
phi(r) := L(r, 1), and only when L is positively homogeneous of degree 1, L(t a, t b) = t L(a, b) for t > 0. That
is decided from the syntax, by degree propagation (`degree`): a, b have degree 1; a nonzero constant (box
variables included) degree 0; the literal 0 every degree; + and - and min/max (written with |x|) need equal
degrees; |x| keeps the degree; * adds, / subtracts, x^k multiplies by k. Induction over the expression: a node of
degree d satisfies f(t a, t b) = t^d f(a, b) for t > 0 (|t^d x| = t^d |x| as t^d > 0), so degree 1 at the root is
the homogeneity. Then L(a, b) = b phi(a/b) for b > 0. Anything else is UNKNOWN('normalisation refused: ...').
This rule is shared with the second method (common mode: an error in it would hit both); docs/limiters.md says so.

THE RE-CHECK. Every VERIFIED and REFUTED certificate is re-checked by physverify/phi_box_recheck.py, which has its
own parser (min/max/minmod as themselves, not through |x|), its own decimal reading, its own conditions, its own
interval arithmetic, and re-derives every piece's rational functions at its own points from the certificate's
breakpoints (checking that its own critical polynomial has no root outside them). Only then is a verdict printed;
otherwise UNKNOWN('certificate failed re-check: ...'). This module counts roots with physverify/schemes/univariate.py
(Sturm); the re-check does not import it and uses physverify/recheck_algebra.py (Descartes) instead.

LABELS (generated by `text`; same style as rk_box): "VERIFIED: a limiter in the box satisfies L1 (witness: c1 =
1/2)", "REFUTED: no limiter in the box satisfies L1 (... excluded over the box at r = r0; box per entry: ...)",
"VERIFIED: this limiter satisfies L1", "REFUTED: this limiter does not satisfy L1 (...)", "UNKNOWN: <reason>".
Never "the printed limiter".
"""

from __future__ import annotations

import math
import re
import time
from fractions import Fraction

from . import expr as X
from .rk_box import MAX_WITNESS_CANDIDATES, MAX_WITNESS_POINTS, _candidates, _points, _simplest, _widths
from .schemes import univariate as U
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED
from .typed_entry import typed_entry

S_DIGITS = 6               # typed_entry's S: decimals with at least this many significant digits are boxes
PROPERTIES = ("L1", "L2", "L3", "L4")
# the claim-kind name of each property (the registry entries wait for the prereg step: docs/limiters.md)
KINDS = {"L1": "limiter_tvd_region", "L2": "limiter_phi_one", "L3": "limiter_symmetric",
         "L4": "limiter_sweby_region"}
FORMS = ("phi", "slope")
MAX_ROUNDS = 40            # rounds of the critical-polynomial fixpoint
MAX_DEGREE = 400           # total degree of the square-free critical polynomial
MAX_SECONDS = 120.0        # wall time of one verdict
RATIONAL_ROOT_BOUND = 10 ** 6   # the rational-root test is tried when |a_0|, |a_n| (integer form) are below this
FIXED_R0 = tuple(Fraction(x) for x in ("-1", "-1/2", "0", "1/3", "1/2", "1", "2", "3", "10"))
ZERO, ONE = Fraction(0), Fraction(1)


class Unsupported(ValueError):
    """The input is outside what this module decides."""


class Undecided(Exception):
    """The exact decision cannot conclude (a limit, phi undefined somewhere it is read, a continuity test)."""


class _Limit(Exception):
    pass


# ---------------------------------------------------------------- reading the text

_NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
_FUNCS = ("abs", "min", "max", "minmod")


def read(text: str, form: str, S: int = S_DIGITS) -> tuple[X.E, list[dict]]:
    """(AST, box variables) of a limiter text. Each decimal literal goes through typed_entry(literal, S): an exact
    one becomes the literal p/q, a box one the variable c<k> ({"name", "printed", "lo", "hi", "value"})."""
    if not isinstance(text, str):
        raise Unsupported("phi must be text")
    if form not in FORMS:
        raise Unsupported(f"form {form!r}: one of {FORMS}")
    allowed = {"r"} if form == "phi" else {"a", "b"}
    out, boxes, pos, s = [], [], 0, text.strip()
    while pos < len(s):
        m = X._TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise Unsupported(f"cannot read {s[pos:]!r}")
        tok = m.group(m.lastindex)
        pos = m.end()
        if m.lastindex == 1 and not tok.isdigit():          # a number with a point or an exponent
            try:
                t = typed_entry(tok, S)
            except ValueError as ex:
                raise Unsupported(f"literal {tok!r}: {ex}") from None
            if t[0] == "exact":
                out.append(f"({t[1]})")
            else:
                name = f"c{len(boxes) + 1}"
                boxes.append({"name": name, "printed": tok, "lo": t[1], "hi": t[2], "value": Fraction(tok)})
                out.append(name)
        elif m.lastindex == 2 and tok not in _FUNCS and tok not in allowed:
            raise Unsupported(f"name {tok!r}: the variable of form {form!r} is {' and '.join(sorted(allowed))}")
        else:
            out.append(tok)
    try:
        e = X.parse(" ".join(out))
    except (ValueError, IndexError) as ex:
        raise Unsupported(f"cannot parse {text!r}: {ex}") from None
    _validate(e, {})
    return e, boxes


def is_abs(e: X.E) -> X.E | None:
    """x if e is |x| (expr.py writes |x| as sqrt(x^2)), else None."""
    if e.kind == "sqrt" and e.args[0].kind == "powi" and e.args[0].q == 2:
        return e.args[0].args[0]
    return None


def _validate(e: X.E, memo: dict) -> None:
    if id(e) in memo:
        return
    memo[id(e)] = e
    if e.kind == "sqrt":
        if is_abs(e) is None:
            raise Unsupported("sqrt is outside the limiter syntax (only |x|, min, max, minmod)")
        _validate(is_abs(e), memo)
        return
    if e.kind not in ("var", "lit", "neg", "add", "sub", "mul", "div", "powi"):
        raise Unsupported(f"{e.kind} is outside the limiter syntax")
    for a in e.args:
        _validate(a, memo)


# ---------------------------------------------------------------- slope -> phi

ANY = "any"     # the degree of the literal 0 (homogeneous of every degree)


def degree(e: X.E, memo: dict | None = None):
    """The homogeneity degree of e in (a, b) by the rules of the module docstring; ANY for 0; Unsupported with the
    reason when a rule fails."""
    memo = {} if memo is None else memo
    if id(e) in memo:
        return memo[id(e)][1]
    k = e.kind
    inner = is_abs(e)
    if inner is not None:
        d = degree(inner, memo)                                   # |t^d x| = t^d |x|, t > 0
    elif k == "var":
        d = 1 if e.name in ("a", "b") else 0                      # a box variable is a constant
    elif k == "lit":
        d = ANY if e.q == 0 else 0
    elif k == "neg":
        d = degree(e.args[0], memo)
    elif k in ("add", "sub"):
        d1, d2 = degree(e.args[0], memo), degree(e.args[1], memo)
        if d1 != ANY and d2 != ANY and d1 != d2:
            raise Unsupported(f"{X.to_str(e)[:80]}: a sum of degrees {d1} and {d2}")
        d = d2 if d1 == ANY else d1
    elif k == "mul":
        d1, d2 = degree(e.args[0], memo), degree(e.args[1], memo)
        d = ANY if ANY in (d1, d2) else d1 + d2                   # f(t.) g(t.) = t^(d1 + d2) f g
    elif k == "div":
        d1, d2 = degree(e.args[0], memo), degree(e.args[1], memo)
        if d2 == ANY:
            raise Unsupported("a division by the constant 0")
        d = ANY if d1 == ANY else d1 - d2
    elif k == "powi":
        d1 = degree(e.args[0], memo)
        if d1 == ANY and e.q <= 0:
            raise Unsupported("0 to a non-positive power")
        d = ANY if d1 == ANY else d1 * e.q
    else:
        raise Unsupported(f"{k} has no degree rule")
    memo[id(e)] = (e, d)
    return d


def normalise(L: X.E) -> X.E:
    """phi(r) := L(r, 1) for a slope limiter positively homogeneous of degree 1 (Unsupported otherwise)."""
    try:
        d = degree(L)
    except Unsupported as ex:
        raise Unsupported(f"normalisation refused: {ex}") from None
    if d != 1:
        raise Unsupported(f"normalisation refused: L(a, b) has degree {d}, not 1 (phi(r) = L(r, 1) needs "
                          "L(t a, t b) = t L(a, b) for t > 0)")
    return X.substitute(L, {"a": X.var("r"), "b": X.lit(1)})


# ---------------------------------------------------------------- the properties

def _min(x, y):
    return X.piecewise("min", x, y)


def conditions(phi: X.E, prop: str) -> list[tuple]:
    """[(name, rel, f, J)]: f >= 0 (rel ">=") or f = 0 (rel "==") on J = (lo, lo_closed, hi, hi_closed), None an
    infinite end."""
    r, lit = X.var("r"), X.lit
    sub = lambda a, b: X.E("sub", (a, b))                                   # noqa: E731
    mul = lambda a, b: X.E("mul", (a, b))                                   # noqa: E731
    neg_line = ("phi(r) = 0 for r <= 0", "==", phi, (None, False, ZERO, True))
    pos = (ZERO, False, None, False)
    if prop == "L1":
        return [neg_line, ("phi(r) >= 0 for r > 0", ">=", phi, pos),
                ("phi(r) <= min(2r, 2) for r > 0", ">=", sub(_min(mul(lit(2), r), lit(2)), phi), pos)]
    if prop == "L2":
        return [("phi(1) = 1", "==", sub(phi, lit(1)), (ONE, True, ONE, True))]
    if prop == "L3":
        inv = X.substitute(phi, {"r": X.E("div", (lit(1), r))})
        return [("phi(1/r) = phi(r)/r for r > 0", "==", sub(inv, X.E("div", (phi, r))), pos)]
    if prop == "L4":
        lo, hi = (ZERO, False, ONE, True), (ONE, True, None, False)
        return [neg_line, ("phi(r) >= r on (0, 1]", ">=", sub(phi, r), lo),
                ("phi(r) <= min(2r, 1) on (0, 1]", ">=", sub(_min(mul(lit(2), r), lit(1)), phi), lo),
                ("phi(r) >= 1 on [1, inf)", ">=", sub(phi, lit(1)), hi),
                ("phi(r) <= min(r, 2) on [1, inf)", ">=", sub(_min(r, lit(2)), phi), hi)]
    raise Unsupported(f"property {prop!r}: one of {PROPERTIES}")


def in_J(x: Fraction, J) -> bool:
    lo, lc, hi, hc = J
    return ((lo is None or x > lo or (lc and x == lo)) and (hi is None or x < hi or (hc and x == hi)))


# ---------------------------------------------------------------- exact and interval evaluation

class _Undefined(Exception):
    pass


def ev_point(e: X.E, env: dict, memo: dict | None = None) -> Fraction:
    """The exact value of e at env (var name -> Fraction); _Undefined on a division by 0."""
    memo = {} if memo is None else memo
    if id(e) in memo:
        return memo[id(e)][1]
    k, a = e.kind, e.args
    inner = is_abs(e)
    if inner is not None:
        v = abs(ev_point(inner, env, memo))
    elif k == "var":
        v = env[e.name]
    elif k == "lit":
        v = Fraction(e.q)
    elif k == "neg":
        v = -ev_point(a[0], env, memo)
    elif k in ("add", "sub", "mul"):
        x, y = ev_point(a[0], env, memo), ev_point(a[1], env, memo)
        v = x + y if k == "add" else x - y if k == "sub" else x * y
    elif k == "div":
        y = ev_point(a[1], env, memo)
        if y == 0:
            raise _Undefined(X.to_str(a[1])[:80])
        v = ev_point(a[0], env, memo) / y
    elif k == "powi":
        x = ev_point(a[0], env, memo)
        if x == 0 and e.q < 0:
            raise _Undefined(X.to_str(a[0])[:80])
        v = x ** e.q
    else:
        raise Unsupported(k)
    memo[id(e)] = (e, v)
    return v


def _imul(x, y):
    p = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(p), max(p))


def _ipow(x, k):
    if k == 0:
        return (ONE, ONE)
    if k < 0:
        if x[0] <= 0 <= x[1]:
            raise _Undefined("a negative power of an interval containing 0")
        x = (1 / x[1], 1 / x[0])
        k = -k
    lo, hi = x[0] ** k, x[1] ** k
    if k % 2 == 0:
        if x[0] <= 0 <= x[1]:
            return (ZERO, max(lo, hi))
        return (min(lo, hi), max(lo, hi))
    return (lo, hi)


def ev_interval(e: X.E, env: dict, memo: dict | None = None) -> tuple[Fraction, Fraction]:
    """An enclosure of e over the box env (var name -> (lo, hi)), exact rational interval arithmetic;
    _Undefined when a denominator's enclosure contains 0."""
    memo = {} if memo is None else memo
    if id(e) in memo:
        return memo[id(e)][1]
    k, a = e.kind, e.args
    inner = is_abs(e)
    if inner is not None:
        x = ev_interval(inner, env, memo)
        v = x if x[0] >= 0 else (-x[1], -x[0]) if x[1] <= 0 else (ZERO, max(-x[0], x[1]))
    elif k == "var":
        v = env[e.name]
    elif k == "lit":
        v = (Fraction(e.q), Fraction(e.q))
    elif k == "neg":
        x = ev_interval(a[0], env, memo)
        v = (-x[1], -x[0])
    elif k in ("add", "sub", "mul"):
        x, y = ev_interval(a[0], env, memo), ev_interval(a[1], env, memo)
        v = ((x[0] + y[0], x[1] + y[1]) if k == "add" else (x[0] - y[1], x[1] - y[0]) if k == "sub"
             else _imul(x, y))
    elif k == "div":
        y = ev_interval(a[1], env, memo)
        if y[0] <= 0 <= y[1]:
            raise _Undefined("a denominator's enclosure contains 0")
        v = _imul(ev_interval(a[0], env, memo), (1 / y[1], 1 / y[0]))
    elif k == "powi":
        v = _ipow(ev_interval(a[0], env, memo), e.q)
    else:
        raise Unsupported(k)
    memo[id(e)] = (e, v)
    return v


# ---------------------------------------------------------------- rational functions of r on a piece

def _reduce(N: list, D: list) -> tuple[list, list]:
    """N/D in lowest terms with D monic (D != 0)."""
    N, D = U.trim(N), U.trim(D)
    if not N:
        return [], [ONE]
    g = U.gcd(N, D)
    if U.deg(g) > 0:
        N, D = U.divmod_(N, g)[0], U.divmod_(D, g)[0]
    c = D[-1]
    return [x / c for x in N], [x / c for x in D]


def _sign(x: Fraction) -> int:
    return (x > 0) - (x < 0)


class _Record:
    """The polynomials a piece contributes to the critical set, and whether its sample hit one of their roots."""

    def __init__(self):
        self.polys: list[list] = []
        self.degenerate = False

    def add(self, p):
        if U.deg(p) > 0:
            self.polys.append(p)


def rat(e: X.E, env: dict, s: Fraction, memo: dict, rec: _Record) -> tuple[list, list]:
    """e as N/D in r on the piece of the sample s: each |x| takes the sign of x at s (x's own rational function,
    innermost first); the N and D of every |x| argument and of every denominator go into rec."""
    if id(e) in memo:
        return memo[id(e)][1]
    k, a = e.kind, e.args
    inner = is_abs(e)
    if inner is not None:
        N, D = rat(inner, env, s, memo, rec)
        rec.add(N)
        rec.add(D)
        n, d = U.ev(N, s), U.ev(D, s)
        if (N and n == 0) or d == 0:                              # |0| = 0 whatever the sign: not a switch
            rec.degenerate = True
        sg = _sign(n) * _sign(d) or 1
        out = ([sg * x for x in N], D)                              # |x| = sign(x) x on the piece
    elif k == "var":
        out = ([ZERO, ONE], [ONE]) if e.name == "r" else _reduce([env[e.name]], [ONE])
    elif k == "lit":
        out = _reduce([Fraction(e.q)], [ONE])
    elif k == "neg":
        N, D = rat(a[0], env, s, memo, rec)
        out = ([-x for x in N], D)
    elif k in ("add", "sub"):
        (N1, D1), (N2, D2) = rat(a[0], env, s, memo, rec), rat(a[1], env, s, memo, rec)
        out = _reduce(U.add(U.mul(N1, D2), U.mul(N2, D1), 1 if k == "add" else -1), U.mul(D1, D2))
    elif k == "mul":
        (N1, D1), (N2, D2) = rat(a[0], env, s, memo, rec), rat(a[1], env, s, memo, rec)
        out = _reduce(U.mul(N1, N2), U.mul(D1, D2))
    elif k == "div":
        (N1, D1), (N2, D2) = rat(a[0], env, s, memo, rec), rat(a[1], env, s, memo, rec)
        rec.add(N2)
        rec.add(D2)
        if not N2:
            raise Undecided(f"the denominator {X.to_str(a[1])[:80]} is identically 0 on the piece around r = {s}")
        if U.ev(N2, s) == 0:
            rec.degenerate = True
        out = _reduce(U.mul(N1, D2), U.mul(D1, N2))
    elif k == "powi":
        N, D = rat(a[0], env, s, memo, rec)
        if e.q >= 0:
            out = _reduce(U.power(N, e.q), U.power(D, e.q))
        else:
            rec.add(N)
            if not N:
                raise Undecided(f"0 to a negative power on the piece around r = {s}")
            if U.ev(N, s) == 0:
                rec.degenerate = True
            out = _reduce(U.power(D, -e.q), U.power(N, -e.q))
    else:
        raise Unsupported(k)
    memo[id(e)] = (e, out)
    return out


def denominators(e: X.E, memo: dict | None = None) -> list[X.E]:
    """Every node of e whose value must be non-zero: the denominator of a division, the base of a negative power."""
    memo = {} if memo is None else memo
    out = []
    if id(e) in memo:
        return out
    memo[id(e)] = e
    if e.kind == "div":
        out.append(e.args[1])
    if e.kind == "powi" and e.q < 0:
        out.append(e.args[0])
    for a in e.args:
        out += denominators(a, memo)
    return out


# ---------------------------------------------------------------- roots

def _cauchy(p: list) -> Fraction:
    """M with every root of p in (-M, M): 1 + max |a_i / a_n|."""
    p = U.trim(p)
    return 1 + max((abs(c / p[-1]) for c in p[:-1]), default=ZERO)


def _divisors(n: int) -> list[int]:
    out, d = [], 1
    while d * d <= n:
        if n % d == 0:
            out += [d, n // d]
        d += 1
    return out


def rational_roots(p: list) -> set:
    """Rational roots of p by the rational-root test (skipped when the integer coefficients are large)."""
    p, out = U.trim(p), set()
    while p and p[0] == 0:
        out.add(ZERO)
        p = p[1:]
    if U.deg(p) < 1:
        return out
    den = math.lcm(*(c.denominator for c in p))
    ints = [int(c * den) for c in p]
    a0, an = abs(ints[0]), abs(ints[-1])
    if max(a0, an) > RATIONAL_ROOT_BOUND:
        return out
    for num in _divisors(a0):
        for d in _divisors(an):
            for x in (Fraction(num, d), Fraction(-num, d)):
                if U.ev(p, x) == 0:
                    out.add(x)
    return out


def squarefree_part(p: list) -> list:
    p = U.trim(p)
    return U.monic(U.divmod_(p, U.gcd(p, U.derivative(p)))[0])


def isolate(polys: list[list]) -> tuple[list, list]:
    """(breakpoints, S): the real roots of the product of `polys`, sorted, each ("q", x) (rational) or
    ("alg", a, b) (exactly one root of S, the square-free product, in (a, b), S(a) S(b) != 0, no rational
    breakpoint in (a, b)); S as a coefficient list."""
    prod = [ONE]
    rats = set()
    for p in polys:
        prod = U.mul(prod, p)
        rats |= rational_roots(p)
    if U.deg(prod) > MAX_DEGREE:
        raise _Limit(f"limit: critical polynomial of degree {U.deg(prod)} > MAX_DEGREE = {MAX_DEGREE}")
    S = squarefree_part(prod) if U.deg(prod) > 0 else [ONE]
    if U.deg(S) < 1:
        return [], S
    seq = U.sturm_sequence(S)
    M = _cauchy(S)
    todo, found = [(-M, M)], []
    while todo:
        a, b = todo.pop()
        n = U.roots_open(seq, a, b)
        if n == 0:
            continue
        inside = [q for q in rats if a < q < b]
        if n == 1 and len(inside) == 1:
            found.append(("q", inside[0]))
            continue
        if n == 1 and not inside:
            a, b = _off_roots(S, seq, a, b)
            found.append(("alg", a, b))
            continue
        m = (a + b) / 2
        if U.ev(S, m) == 0:
            found.append(("q", m))
        todo += [(a, m), (m, b)]
    found.sort(key=lambda t: t[1])
    for q in rats:
        assert any(t == ("q", q) for t in found), f"rational root {q} not isolated"
    return found, S


def _off_roots(S, seq, a, b):
    """Move an end of an isolating interval (a, b) that is a root of S inward, keeping the one root inside."""
    if U.ev(S, a) == 0:
        k = 1
        while U.ev(S, a + (b - a) / 2 ** k) == 0 or U.roots_open(seq, a + (b - a) / 2 ** k, b) != 1:
            k += 1
        a = a + (b - a) / 2 ** k
    if U.ev(S, b) == 0:
        k = 1
        while U.ev(S, b - (b - a) / 2 ** k) == 0 or U.roots_open(seq, a, b - (b - a) / 2 ** k) != 1:
            k += 1
        b = b - (b - a) / 2 ** k
    return a, b


def _left(bp):
    return bp[1]


def _right(bp):
    return bp[1] if bp[0] == "q" else bp[2]


def samples(bps: list) -> list[Fraction]:
    """One rational point in each open piece cut by the breakpoints, the simplest one of the gap."""
    if not bps:
        return [ZERO]
    out = [Fraction(math.ceil(_left(bps[0])) - 1)]
    for p, q in zip(bps, bps[1:]):
        lo, hi = _right(p), _left(q)
        out.append(lo if lo == hi else _simplest(lo, hi, False, False))
    out.append(Fraction(math.floor(_right(bps[-1])) + 1))
    return out


def alg_zero(p: list, S: list, a: Fraction, b: Fraction) -> bool:
    """Is p(rho) = 0 for the one root rho of S in (a, b)? iff gcd(p, S) has a root in (a, b)."""
    p = U.trim(p)
    if not p:
        return True
    h = U.gcd(p, S)
    return U.deg(h) > 0 and U.roots_open(U.sturm_sequence(h), a, b) > 0


# ---------------------------------------------------------------- the exact decision

def _key(p: list) -> tuple:
    return tuple(U.monic(p))


def decide(conds: list[tuple], env: dict, deadline: float | None = None) -> dict:
    """Decide every condition exactly for the box-free limiter (env gives the box variables exact values).
    {"holds": True, "certificate"} or {"holds": False, "counterexample": {condition, r, value}, "certificate"};
    Undecided or _Limit otherwise."""
    deadline = deadline or time.monotonic() + MAX_SECONDS
    crit: dict = {}
    for p in [[ZERO, ONE], [-ONE, ONE]] + [[-e, ONE] for _, _, _, J in conds for e in (J[0], J[2]) if e is not None]:
        crit[_key(p)] = U.monic(p)
    for rnd in range(MAX_ROUNDS):
        if time.monotonic() > deadline:
            raise _Limit(f"limit: more than {MAX_SECONDS} s (critical polynomials)")
        bps, S = isolate(list(crit.values()))
        pts = samples(bps)
        pieces, grew, degenerate = [], False, False
        for s in pts:
            memo, rec, fs = {}, _Record(), {}
            for name, rel, f, J in conds:
                if in_J(s, J):
                    N, D = rat(f, env, s, memo, rec)
                    rec.add(N)
                    rec.add(D)
                    fs[name] = (N, D)
            degenerate |= rec.degenerate
            for p in rec.polys:
                for _, fac in U.squarefree(p)[1]:
                    if _key(fac) not in crit:
                        crit[_key(fac)] = fac
                        grew = True
            pieces.append((s, memo, fs))
        if not grew and not degenerate:
            break
    else:
        raise _Limit(f"limit: the critical polynomials did not settle in MAX_ROUNDS = {MAX_ROUNDS} rounds")
    cert = {"breakpoints": [_bp_json(bp) for bp in bps], "S": [str(c) for c in S], "rounds": rnd + 1,
            "pieces": []}
    fail = None
    for s, memo, fs in pieces:
        row = {"sample": str(s), "conditions": {}}
        for name, rel, f, J in conds:
            if name not in fs:
                continue
            N, D = fs[name]
            v = U.ev(N, s) / U.ev(D, s)
            ok = (not N) if rel == "==" else (not N or v > 0)
            row["conditions"][name] = {"N": [str(c) for c in N], "D": [str(c) for c in D], "value at sample": str(v)}
            if not ok and fail is None:
                fail = {"condition": name, "r": s, "value": v}
        cert["pieces"].append(row)
    # breakpoints inside a J
    for i, bp in enumerate(bps):
        for name, rel, f, J in conds:
            if bp[0] == "q":
                if not in_J(bp[1], J):
                    continue
                try:
                    v = ev_point(f, {**env, "r": bp[1]})
                except _Undefined as ex:
                    raise Undecided(f"{name}: a denominator vanishes at r = {bp[1]} ({ex})") from None
                if (v != 0 if rel == "==" else v < 0) and fail is None:
                    fail = {"condition": name, "r": bp[1], "value": v}
            else:
                lo, hi = J[0], J[2]
                if (lo is not None and bp[2] <= lo) or (hi is not None and bp[1] >= hi):
                    continue
                memo = pieces[i][1]                       # the piece to the left of the breakpoint
                for node in denominators(f):
                    N, D = memo[id(node)][1] if id(node) in memo else rat(node, env, pieces[i][0], memo, _Record())
                    if alg_zero(N, S, bp[1], bp[2]) or alg_zero(D, S, bp[1], bp[2]):
                        raise Undecided(f"{name}: cannot show phi continuous at the irrational switch point in "
                                        f"({bp[1]}, {bp[2]})")
    if fail is not None:
        return {"holds": False, "counterexample": fail, "certificate": cert}
    return {"holds": True, "certificate": cert}


def _bp_json(bp) -> dict:
    return {"r": str(bp[1])} if bp[0] == "q" else {"root_in": [str(bp[1]), str(bp[2])]}


# ---------------------------------------------------------------- the door

def _env(boxes: list[dict], values) -> dict:
    return {b["name"]: v for b, v in zip(boxes, values)}


def _refute(conds, boxes, r0s) -> dict | None:
    """The first (r0, condition) whose enclosure over the whole box violates the condition."""
    box = {b["name"]: (b["lo"], b["hi"]) for b in boxes}
    for r0 in r0s:
        for name, rel, f, J in conds:
            if not in_J(r0, J):
                continue
            try:
                lo, hi = ev_interval(f, {**box, "r": (r0, r0)})
            except _Undefined:
                continue
            if (rel == "==" and not lo <= 0 <= hi) or (rel == ">=" and hi < 0):
                return {"r0": str(r0), "condition": name, "relation": rel, "enclosure": [str(lo), str(hi)]}
    return None


def text(verdict: str, prop: str, *, exact: bool, certificate: dict | None = None, reason: str | None = None) -> str:
    """The printed sentence of a verdict, generated from the certificate (labels as rk_box)."""
    c = certificate or {}
    if verdict == VERIFIED:
        if exact:
            return f"VERIFIED: this limiter satisfies {prop}"
        w = ", ".join(f"{k} = {v}" for k, v in c["witness"].items())
        return f"VERIFIED: a limiter in the box satisfies {prop} (witness: {w})"
    if verdict == REFUTED:
        if exact:
            return (f"REFUTED: this limiter does not satisfy {prop} ({c['condition']} fails at r = {c['r0']}: the "
                    f"value is {c['enclosure'][0]})")
        return (f"REFUTED: no limiter in the box satisfies {prop} ({c['condition']} excluded over the box at r = "
                f"{c['r0']}; box per entry: {_widths(c['box'])})")
    return f"UNKNOWN: {reason}"


def check(item: dict, *, S: int = S_DIGITS, seconds: float | None = None) -> dict:
    """The verdict on {"phi", "form", "property"} (module docstring). Returns {"verdict", "text", "certificate",
    "reason", "exact", "normalised", "property", "witness_search"}."""
    from . import phi_box_recheck
    t0 = time.monotonic()
    deadline = t0 + (MAX_SECONDS if seconds is None else seconds)
    prop, form = item.get("property"), item.get("form", "phi")
    out = {"property": prop, "normalised": form == "slope", "exact": None, "witness_search": None}

    def done(verdict, cert=None, reason=None):
        if verdict in (VERIFIED, REFUTED):
            ok, why = phi_box_recheck.recheck(cert)
            if not ok:
                verdict, reason = UNKNOWN, f"certificate failed re-check: {why}"
        out.update(verdict=verdict, certificate=cert, reason=reason, seconds=time.monotonic() - t0,
                   text=text(verdict, prop, exact=bool(out["exact"]), certificate=cert, reason=reason))
        return out

    try:
        if prop not in PROPERTIES:
            raise Unsupported(f"property {prop!r}: one of {PROPERTIES}")
        L, boxes = read(item.get("phi"), form, S)
        phi = normalise(L) if form == "slope" else L
    except Unsupported as ex:
        out["exact"] = True
        return done(UNKNOWN, reason=str(ex))
    out["exact"] = not boxes
    conds = conditions(phi, prop)
    base = {"phi": item["phi"], "form": form, "property": prop, "S": S,
            "box": {b["name"]: [str(b["lo"]), str(b["hi"])] for b in boxes},
            "printed": {b["name"]: b["printed"] for b in boxes}}
    if form == "slope":
        base["normalisation"] = {"rule": "phi(r) := L(r, 1), L positively homogeneous of degree 1 (syntax)",
                                 "phi": X.to_str(phi), "common_mode": True}
    r0s, notes = [], []
    try:
        at = decide(conds, _env(boxes, [b["value"] for b in boxes]), deadline)
        if not at["holds"]:
            r0s.append(at["counterexample"]["r"])
    except (Undecided, _Limit) as ex:
        at = None
        notes.append(f"at the printed values: {ex}")
    if not boxes:
        if at is None:
            return done(UNKNOWN, reason=notes[0])
        if at["holds"]:
            return done(VERIFIED, {**base, "kind": "verified", "witness": {}, "decision": at["certificate"]})
        ce = at["counterexample"]
        v = str(ce["value"])
        return done(REFUTED, {**base, "kind": "refuted", "r0": str(ce["r"]), "condition": ce["condition"],
                              "enclosure": [v, v], "decision": at["certificate"]})
    ref = _refute(conds, boxes, list(dict.fromkeys(r0s + list(FIXED_R0))))
    if ref is not None:
        return done(REFUTED, {**base, "kind": "refuted", **ref})
    cands = [_candidates(b["lo"], b["hi"], b["value"]) for b in boxes]
    tried, more, extra = 0, False, []
    for ranks in _points([len(c) for c in cands]):
        if tried >= MAX_WITNESS_POINTS:
            more = True
            break
        if time.monotonic() > deadline:
            return done(UNKNOWN, reason=f"limit: more than {MAX_SECONDS} s (exact witness)")
        tried += 1
        point = [c[k] for c, k in zip(cands, ranks)]
        try:
            d = decide(conds, _env(boxes, point), deadline)
        except (Undecided, _Limit) as ex:
            notes.append(str(ex))
            continue
        if d["holds"]:
            out["witness_search"] = {"points_tried": tried, "bound": MAX_WITNESS_POINTS, "found": True}
            return done(VERIFIED, {**base, "kind": "verified", "witness": {b["name"]: str(v) for b, v in
                                                                          zip(boxes, point)},
                                   "decision": d["certificate"], "points_tried": tried})
        extra.append(d["counterexample"]["r"])
    out["witness_search"] = {"points_tried": tried, "bound": MAX_WITNESS_POINTS, "found": False, "bound_hit": more}
    ref = _refute(conds, boxes, list(dict.fromkeys(extra)))
    if ref is not None:
        return done(REFUTED, {**base, "kind": "refuted", **ref})
    why = (f"no condition excluded over the box; no exact witness among {tried} candidate points"
           + (f" (bound MAX_WITNESS_POINTS = {MAX_WITNESS_POINTS} reached)" if more else " (all candidate points tried)"))
    if notes:
        why += "; " + "; ".join(dict.fromkeys(notes))
    return done(UNKNOWN, reason=why)
