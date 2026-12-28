"""Link from a real code, PyClaw's classic 1D solver on Burgers with the Riemann solver `burgers_1D_py`
(Clawpack 5.15.0), to the scheme physverify checks. Trust label: exact (tested, not proven), as for
physverify/schemes/.

Two halves.

Flux link. `fluctuations(efix)` runs the vendored upstream function `burgers_1D` itself (the pinned file
vendor/clawpack/riemann/burgers_1D_py.py, executed as it is written) on symbolic-and-exact inputs: each value is a
`Sym`, a polynomial in uL, uR (the normal form of schemes/poly.py) together with its exact value at one rational
witness point. The only thing changed around the code is numpy's allocator: the module's `np` is numpy with
`empty` and `zeros` making object arrays, so the arrays hold these values instead of float64 (the float64 run
rounds the same operations; tests check the unmodified function on float64 agrees bit for bit where float64 is
exact). Every comparison the code makes is decided at the witness and logged with its polynomial.

Why one run per cell is the whole cell. The witnesses are one point of each face (open sector, open ray, origin)
of the arrangement of lines a*uL + b*uR = 0 given by `forms`. Each logged comparison polynomial must split into
such linear forms; a factor not yet in `forms` is added and the arrangement recomputed, until nothing new appears.
Then every comparison has one sign on each face, so at every point of a face the code takes the same branches and
computes the same polynomials as at the witness. A polynomial identity on a face is decided exactly: on an open
sector a polynomial is zero iff all its coefficients are, on a ray uL, uR = t*d (t > 0) the same holds in t, and
the origin is one point. The faces partition the plane, so an identity that holds on every face holds for all
(uL, uR). The spec flux is split into sign cells by schemes/checks.py:sign_cells (|x| = sqrt(x^2)), whose atoms are
added to `forms` the same way, so on each face one of its cells applies throughout.

Configuration link. `read_setup` reads a PyClaw setup script with `ast` (it never runs it) and `check_config`
compares what it found, with PyClaw's own defaults for every field left unset (read from the vendored PyClaw
source), against a required configuration; a field set through a value the AST cannot resolve to a literal is
UNRESOLVED, never guessed. It also reads the grid, Riemann initial data and the end time when they are literal, so
that four hypotheses of the cited convergence theorems (research/milestone-burgers/CONVERGENCE_SCOPE.md) are
decided for the run, in exact arithmetic (solvers/hypotheses.py): a fixed step (H7: `dt_variable` false
and `fixed_schedule` established), the CFL bound at the data (dt/dx * max|u0| <= `cfl_bound` <= 1), the boundary
certificate (H11: extrapolation ends far enough for the run's steps), and the class of the data (H10: `data_class`, L∞, BV, L1 and the cell
averages on the faces; hypothesis wording as cited in [S]; [CM] Theorem 1 (read on page images) has the convergence part, not the rate; Riemann data are not in
L1(R) and reach [S]'s statement only through the argued reduction of research/milestone-burgers/H10_REDUCTION.md).
Order 1 must be set explicitly (H8): unset means PyClaw's order 2. A limiter (minmod when unset) is inert at order 1
in the Python step: `limiter_gate` reads from the vendored step, with ast, that it applies limiters only under
`order == 2`. Order 2 is no longer refused outright. H8 still fails it, because the order-1 theorems cover order 1 only,
and the summary line and exit code stay those of order 1. A setup whose order reads as 2 (set, or PyClaw's default)
also gets the order-2 rows of solvers/order2.py (research/milestone-order2/SCOPE.md sections 1, 2 and 4):
- the wave-propagation spec its limiter and efix select (minmod, MC or none; any other limiter, or an unresolved
  limiter or efix: UNRESOLVED), and an exact check that PyClaw's step is that spec's update;
- for efix off with minmod or MC, TVD by an exact Harten certificate on every accepted step of the run, and the
  extrapolation ends as an argued step;
- the weak-solution limit, CITED at a fixed dt/dx only ([L02] Thms 12.1, 12.3);
- entropy, NOT COVERED.
Efix on, a variable dt and other limiters are NOT COVERED.

What a verdict says. `link` sums the lines up per run: COVERED (every hypothesis the report decides holds; COVERED
(argued: ...) when some of them hold only through an argued step, which the line names), NOT COVERED (the
hypotheses that fail are named, with the field and value) or UNDETERMINED (none fails, some are not decided). A REFUTED line is about the cited theorem's hypotheses: that theorem does not cover the run. It does not
say the run or its results are wrong.

What is not covered: Fortran kernels (riemann.burgers_1D is a compiled code, not this file), the SharpClaw
solvers, anything a caller changes on the solver after the setup function returns, and floating-point rounding
(exact arithmetic models the real numbers the float64 code approximates).
"""
from __future__ import annotations

import argparse
import ast
import builtins
import decimal
import functools
import hashlib
import json
import math
import operator
import sys
import types
from fractions import Fraction
from pathlib import Path

import numpy

from ..expr import parse, variables as expr_variables
from ..schemes import checks, replay, univariate
from ..schemes import poly as P
from . import hypotheses as H

VENDOR = Path(__file__).resolve().parent / "vendor" / "clawpack"
BURGERS = "riemann/burgers_1D_py.py"
CLASSIC = "pyclaw/classic/solver.py"
BASE = "pyclaw/solver.py"
TVD = "pyclaw/limiters/tvd.py"
STATE = "pyclaw/state.py"
# Godunov's flux for f = u^2/2, max(f(max(uL, 0)), f(min(uR, 0))), in the expression language: max(a, 0) =
# (a + |a|)/2, min(b, 0) = (b - |b|)/2 and max(A, B) = (A + B + |A - B|)/2, with |x| written sqrt(x^2).
_P = "(uL + sqrt(uL^2))/2"
_Q = "(uR - sqrt(uR^2))/2"
_A = f"({_P})^2/2"
_B = f"({_Q})^2/2"
GODUNOV_BURGERS = f"({_A} + {_B} + sqrt(({_A} - {_B})^2))/2"
# The numerical flux of specs/generated/burgers/broken-roe-no-entropy-fix.json (a test keeps the two equal).
ROE_NO_FIX = "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2"
# The bound row writes max(p, -q)^2/2 with p = max(uL, 0), q = min(uR, 0).
GODUNOV_SQUARE = f"(({_P} - {_Q} + sqrt(({_P} + {_Q})^2))/2)^2/2"
ENGQUIST_OSHER = f"{_A} + {_B}"
MAX_REFINEMENTS = 8
NEIGHBOURS = ((Fraction(-2), Fraction(1)), (Fraction(3), Fraction(-1)), (Fraction(1, 2), Fraction(5, 2)))


def vendored_source(rel: str) -> str:
    """The text of a vendored upstream file, after checking its sha256 against PINS.json (a mismatch raises)."""
    pins = json.loads((VENDOR / "PINS.json").read_text())["files"]
    data = (VENDOR / rel).read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if got != pins[rel]["sha256"]:
        raise ValueError(f"vendored {rel} has sha256 {got}, PINS.json pins {pins[rel]['sha256']}")
    return data.decode()


# ------------------------------------------------------------------ running the vendored Riemann solver exactly

class Sym:
    """A value inside the vendored code: polynomial `p` in uL, uR and its exact value `v` at the witness. Every
    comparison is decided by `v` and appended to `log` as (polynomial of left - right, operator, outcome); a
    truth test, float() or int() of a Sym raises, so no branch can bypass the log."""
    __slots__ = ("p", "v", "log")
    __hash__ = None

    def __init__(self, p, v, log):
        self.p, self.v, self.log = p, Fraction(v), log

    def lift(self, x):
        if isinstance(x, Sym):
            return x
        if isinstance(x, (float, numpy.floating)):
            if not numpy.isfinite(x):
                raise ValueError(f"non-finite constant {x} in the vendored code")
            return Sym(P.const(Fraction(float(x))), Fraction(float(x)), self.log)   # exact value of the binary float
        if isinstance(x, (int, numpy.integer, Fraction)):
            q = Fraction(int(x)) if isinstance(x, numpy.integer) else Fraction(x)
            return Sym(P.const(q), q, self.log)
        return NotImplemented

    def _op(self, other, f, g, swap=False):
        o = self.lift(other)
        if o is NotImplemented:
            return o
        a, b = (o, self) if swap else (self, o)
        return Sym(f(a.p, b.p), g(a.v, b.v), self.log)

    def __add__(self, o): return self._op(o, P.add, operator.add)
    def __radd__(self, o): return self._op(o, P.add, operator.add, True)
    def __sub__(self, o): return self._op(o, lambda p, q: P.add(p, q, -1), operator.sub)
    def __rsub__(self, o): return self._op(o, lambda p, q: P.add(p, q, -1), operator.sub, True)
    def __mul__(self, o): return self._op(o, P.mul, operator.mul)
    def __rmul__(self, o): return self._op(o, P.mul, operator.mul, True)
    def __neg__(self): return Sym(P.scale(self.p, -1), -self.v, self.log)
    def __pos__(self): return self

    def __pow__(self, k):
        if not isinstance(k, (int, numpy.integer)) or k < 0:
            return NotImplemented
        return Sym(P.power(self.p, int(k)), self.v ** int(k), self.log)

    def _cmp(self, other, name):
        o = self.lift(other)
        if o is NotImplemented:
            return o
        out = getattr(operator, name)(self.v - o.v, 0)
        self.log.append((P.add(self.p, o.p, -1), name, out))
        return numpy.bool_(out)             # what a float64 comparison returns, so `is True` behaves alike

    def __lt__(self, o): return self._cmp(o, "lt")
    def __le__(self, o): return self._cmp(o, "le")
    def __gt__(self, o): return self._cmp(o, "gt")
    def __ge__(self, o): return self._cmp(o, "ge")
    def __eq__(self, o): return self._cmp(o, "eq")
    def __ne__(self, o): return self._cmp(o, "ne")

    def __bool__(self):
        raise TypeError("the vendored code tested a symbolic value outside a logged comparison")

    def __float__(self):
        raise TypeError("the vendored code converted a symbolic value to float")

    def __int__(self):
        raise TypeError("the vendored code converted a symbolic value to int")


@functools.cache
def vendored_burgers(exact: bool):
    """The function `burgers_1D` of the pinned vendored file (see load_function)."""
    return load_function(vendored_source(BURGERS), exact)


def load_function(src: str, exact: bool, name: str = "burgers_1D"):
    """The function `name` of the module text `src`, executed. exact=True: its `import numpy` gets numpy with
    object-array `empty`/`zeros` (and `min`, `max`; any other numpy name is an error, so the surface the code may
    use is explicit). exact=False: plain numpy, the code as upstream runs it."""
    env = dict(vars(builtins))
    if exact:
        np_exact = types.SimpleNamespace(empty=_exact_alloc(numpy.empty), zeros=_exact_alloc(numpy.zeros),
                                         min=numpy.min, max=numpy.max)

        def importer(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "numpy" and not fromlist and level == 0:
                return np_exact
            raise ImportError(f"the vendored Riemann solver may import numpy only, not {name}")
        env["__import__"] = importer
    ns = {"__name__": "vendored_clawpack_burgers_1D_py", "__builtins__": env}
    exec(compile(src, str(VENDOR / BURGERS), "exec"), ns)
    return ns[name]


def _exact_alloc(make):
    """numpy's `make` (empty or zeros) giving an object array instead of float64; any other dtype or option is
    refused, since the exact run stands for float64 storage only (an int array would truncate)."""
    def alloc(shape, dtype=float, *rest, **kw):
        if numpy.dtype(dtype) != numpy.float64 or rest or kw:
            raise P.Undecided(f"the vendored code allocates with dtype {dtype!r} {rest or ''}{kw or ''}: the exact "
                             "run stands for float64 arrays only")
        return make(shape, dtype=object)
    return alloc


def run_at(efix: bool, uL, uR, rp=None):
    """(amdq, apdq, log) of the vendored burgers_1D (or `rp`, a function from load_function(..., exact=True)) for
    one interface with states uL, uR (rationals), as Syms. PyClaw calls the solver on every interface at once, so
    the interface is run beside each of NEIGHBOURS (constant states in another column), once as the first column
    and once as the second: its amdq and apdq must not change with the neighbour or the column (else P.Undecided),
    and a comparison between columns is logged and is not homogeneous, which `fluctuations` refuses. A dependence
    that none of these six runs shows is not caught; for the pinned file the float test of 1,089 interfaces in one
    call is the further evidence."""
    log: list = []
    first = None
    for (nL, nR), col in ((n, c) for n in NEIGHBOURS for c in (0, 1)):
        left, right = Sym(P.var("uL"), uL, log), Sym(P.var("uR"), uR, log)
        q_l, q_r = numpy.empty((1, 2), dtype=object), numpy.empty((1, 2), dtype=object)
        q_l[0, col], q_r[0, col] = left, right
        q_l[0, 1 - col], q_r[0, 1 - col] = left.lift(nL), left.lift(nR)
        _wave, _s, amdq, apdq = (rp or vendored_burgers(True))(q_l, q_r, None, None, {"efix": bool(efix)})
        got = (left.lift(amdq[0, col]), left.lift(apdq[0, col]))
        first = first or got
        if (got[0].p, got[1].p, got[0].v, got[1].v) != (first[0].p, first[1].p, first[0].v, first[1].v):
            raise P.Undecided(f"amdq, apdq at {_str_pt((uL, uR))} change with the neighbouring interface: the solver "
                              "does not act on each interface alone")
    return first[0], first[1], log


# ------------------------------------------------------------------ the arrangement of lines and its faces

def _form(a, b) -> tuple:
    """The line a*uL + b*uR = 0, scaled so that its first non-zero coefficient is 1."""
    a, b = Fraction(a), Fraction(b)
    lead = a if a else b
    return (a / lead, b / lead)


def _show_form(f) -> str:
    return P.show(P.add(P.scale(P.var("uL"), f[0]), P.scale(P.var("uR"), f[1])))


def linear_factors(c: P.Poly) -> list:
    """The lines a*uL + b*uR = 0 of the linear factors of c, when c is a rational constant times a product of
    rational linear forms in uL, uR; P.Undecided otherwise (a constant term, another variable or a square root, or
    an irreducible factor of degree >= 2). c = 0 (a comparison of equal values) has no factors."""
    if not c:
        return []
    bideg = checks._bidegree(c)
    if bideg is None:
        raise P.Undecided(f"comparison polynomial {P.show(c)} is not a polynomial in uL, uR")
    degs = {i + j for i, j in bideg}
    if len(degs) != 1:
        raise P.Undecided(f"comparison polynomial {P.show(c)} is not homogeneous")
    d = degs.pop()
    g = [bideg.get((i, d - i), Fraction(0)) for i in range(d + 1)]     # c = uR^d * g(uL/uR)
    low = min(i for i in range(d + 1) if g[i])
    high = max(i for i in range(d + 1) if g[i])
    out = ([_form(1, 0)] if low else []) + ([_form(0, 1)] if high < d else [])
    rest = g[low:high + 1]
    while univariate.deg(rest) > 0:
        r = _rational_root(rest)
        if r is None:
            raise P.Undecided(f"comparison polynomial {P.show(c)} has a factor that is not a rational linear form")
        out.append(_form(1, -r))
        rest, rem = univariate.divmod_(rest, [-r, Fraction(1)])
        assert not rem
    return list(dict.fromkeys(out))


def _rational_root(p: list) -> Fraction | None:
    """A rational root of p (p(0) != 0) by the rational root theorem, or None."""
    if univariate.deg(p) == 1:
        return -p[0] / p[1]
    den = 1
    for x in p:
        den = den * x.denominator // _gcd(den, x.denominator)
    ints = [int(x * den) for x in p]
    g = functools.reduce(_gcd, ints)
    a0, an = abs(ints[0]) // g, abs(ints[-1]) // g
    if max(a0, an) > 10 ** 6:
        raise P.Undecided("coefficients too large for the rational root search")
    for num in _divisors(a0):
        for d in _divisors(an):
            for r in (Fraction(num, d), Fraction(-num, d)):
                if univariate.ev(p, r) == 0:
                    return r
    return None


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def _divisors(n: int) -> list:
    return [k for k in range(1, n + 1) if n % k == 0]


def _angle_cmp(d, e) -> int:
    half = lambda v: 0 if v[1] > 0 or (v[1] == 0 and v[0] > 0) else 1
    if half(d) != half(e):
        return half(d) - half(e)
    cross = d[0] * e[1] - d[1] * e[0]
    return -1 if cross > 0 else 1 if cross < 0 else 0


def faces(forms) -> list:
    """The faces of the arrangement of the lines `forms` (always with uL = 0 and uR = 0 among them): the origin,
    each open ray and each open sector between two neighbouring rays, with a rational witness (a ray's direction;
    the sum of the two directions of a sector, which is inside it as neighbouring rays are less than pi apart)."""
    dirs = []
    for a, b in list(forms) + [(1, 0), (0, 1)]:
        for d in ((-b, a), (b, -a)):
            if not any(d[0] * e[1] == d[1] * e[0] and d[0] * e[0] + d[1] * e[1] > 0 for e in dirs):
                dirs.append(d)
    dirs.sort(key=functools.cmp_to_key(_angle_cmp))
    out = [{"kind": "origin", "witness": (Fraction(0), Fraction(0)), "dirs": []}]
    for k, d in enumerate(dirs):
        e = dirs[(k + 1) % len(dirs)]
        out.append({"kind": "ray", "witness": d, "dirs": [d]})
        out.append({"kind": "sector", "witness": (d[0] + e[0], d[1] + e[1]), "dirs": [d, e]})
    return out


def describe(face, forms) -> str:
    """The face as the signs of the forms on it, e.g. 'uL < 0, uR > 0, uL + uR = 0'."""
    parts = []
    for f in forms:
        s = f[0] * face["witness"][0] + f[1] * face["witness"][1]
        parts.append(f"{_show_form(f)} {'>' if s > 0 else '<' if s < 0 else '='} 0")
    return ", ".join(parts)


def _env(pt) -> dict:
    return {"uL": Fraction(pt[0]), "uR": Fraction(pt[1])}


def vanishes_on(D: P.Poly, face) -> bool:
    """D = 0 at every point of the face (exactly; D must be a polynomial in uL, uR)."""
    if D and checks._bidegree(D) is None:
        raise P.Undecided(f"{P.show(D)} is not a polynomial in uL, uR")
    if face["kind"] == "origin":
        return P.evaluate(D, _env((0, 0))) == 0
    if face["kind"] == "ray":
        d = face["dirs"][0]
        return not P.subst(D, {"uL": P.scale(P.var("_t"), d[0]), "uR": P.scale(P.var("_t"), d[1])})
    return not D


def point_where_nonzero(D: P.Poly, face) -> tuple:
    """A rational point of the face where D != 0 (D not vanishing on it). On a ray t*d, t = 1..n+1 (n = degree);
    on a sector a*d + b*e with a, b in 1..n+1: a non-zero polynomial of degree n cannot vanish on that grid."""
    if face["kind"] == "origin":
        return (Fraction(0), Fraction(0))
    n = max((i + j for i, j in checks._bidegree(D)), default=0)
    steps = range(1, n + 2)
    if face["kind"] == "ray":
        pts = [(t * face["dirs"][0][0], t * face["dirs"][0][1]) for t in steps]
    else:
        (d, e) = face["dirs"]
        pts = [(a * d[0] + b * e[0], a * d[1] + b * e[1]) for a in steps for b in steps]
    for pt in pts:
        if P.evaluate(D, _env(pt)) != 0:
            return pt
    raise P.Undecided(f"no point of the face with {P.show(D)} != 0 found")


def _str_pt(pt) -> str:
    return f"(uL, uR) = ({pt[0]}, {pt[1]})"


# ------------------------------------------------------------------ the flux link

def fluctuations(efix: bool, forms=(), rp=None) -> list:
    """amdq, apdq of the vendored burgers_1D (or `rp`) as an exact piecewise function: one row per face of the
    arrangement (refined until every comparison the code makes has one sign on each face), with the face, its
    witness and the two polynomials (poly.py normal form) valid on the whole face, and the arrangement's forms."""
    forms = list(dict.fromkeys([_form(1, 0), _form(0, 1)] + [_form(*f) for f in forms]))
    for _ in range(MAX_REFINEMENTS):
        rows, new = [], []
        for face in faces(forms):
            am, ap, log = run_at(efix, *face["witness"], rp=rp)
            for cond, _op, _out in log:
                new += [f for f in linear_factors(cond) if f not in forms and f not in new]
            rows.append({**face, "amdq": am.p, "apdq": ap.p, "forms": forms,
                         "comparisons": list(dict.fromkeys(f"{P.show(c)} {op} 0 is {out}" for c, op, out in log))})
        if not new:
            return rows
        forms = forms + new
    raise P.Undecided(f"the arrangement was still refining after {MAX_REFINEMENTS} rounds")


def polynomial_expr(e):
    """e itself, after refusing (P.Undecided) a division by an expression with variables or a negative power of
    one: the normal form would cancel such a denominator (u^3/(2*u) = u^2/2) and drop the points where e is
    undefined, so an identity could pass where the expression has no value."""
    todo = [e]
    while todo:
        x = todo.pop()
        if (x.kind == "div" and expr_variables(x.args[1])) or (x.kind == "powi" and x.q < 0
                                                               and expr_variables(x.args[0])):
            raise P.Undecided(f"`{x}` divides by an expression with variables: outside what the flux link decides")
        todo += list(x.args)
    return e


def _flux_poly(pde_flux: str, x: str) -> P.Poly:
    return P.subst(P.from_expr(polynomial_expr(parse(pde_flux))), {"u": P.var(x)})


def conservation(efix: bool, pde_flux: str = "u^2/2", rp=None) -> dict:
    """amdq + apdq = f(uR) - f(uL) for all uL, uR (the fluctuation split is conservative), exactly face by face."""
    claim = f"amdq + apdq = f(uR) - f(uL) with f(u) = {pde_flux}, efix={efix}"
    try:
        jump = P.add(_flux_poly(pde_flux, "uR"), _flux_poly(pde_flux, "uL"), -1)
        rows = fluctuations(efix, rp=rp)
        for row in rows:
            D = P.add(P.add(row["amdq"], row["apdq"]), jump, -1)
            if not vanishes_on(D, row):
                pt = point_where_nonzero(D, row)
                am, ap, _ = run_at(efix, *pt, rp=rp)
                return {"check": "conservation", "verdict": "REFUTED", "claim": claim,
                        "counterexample": {"point": _str_pt(pt), "amdq + apdq": str(am.v + ap.v),
                                           "f(uR) - f(uL)": str(P.evaluate(jump, _env(pt)))}}
    except P.Undecided as ex:
        return {"check": "conservation", "verdict": "UNRESOLVED", "claim": claim, "why": str(ex)}
    return {"check": "conservation", "verdict": "PASS", "claim": claim,
            "how": f"polynomial identity on each of the {len(rows)} faces (they partition the plane)"}


def implied_flux_matches(spec_flux_expr: str, efix: bool, pde_flux: str = "u^2/2", rp=None) -> dict:
    """Whether the interface flux the vendored solver implies, F = f(uL) + amdq(uL, uR), equals the spec flux at
    every (uL, uR), decided exactly face by face. REFUTED carries a rational point and both values there, the
    solver's recomputed by running the vendored code at that point and the spec's by schemes/replay.py:value.
    The classic update q_i -= dt/dx*(apdq_{i-1/2} + amdq_{i+1/2}) is the conservative scheme with flux F only
    together with `conservation` (then also F = f(uR) - apdq); `link` requires both."""
    claim = f"f(uL) + amdq(uL, uR) = {spec_flux_expr} for all uL, uR (burgers_1D_py, efix={efix})"
    try:
        e = polynomial_expr(parse(spec_flux_expr))
        cells = checks.sign_cells(e)
        forms = [f for _p, atoms in cells for a in atoms for f in linear_factors(a)]
        fL = _flux_poly(pde_flux, "uL")
        rows, differ = fluctuations(efix, forms, rp), []
        out = []
        for row in rows:
            w = _env(row["witness"])
            spec = next(p for p, atoms in cells if all(P.evaluate(a, w) >= 0 for a in atoms))
            F = P.add(fL, row["amdq"])
            D = P.add(F, spec, -1)
            same = vanishes_on(D, row)
            out.append({"face": describe(row, row["forms"]), "witness": _str_pt(row["witness"]),
                        "amdq": P.show(row["amdq"]), "apdq": P.show(row["apdq"]),
                        "implied flux": P.show(F), "spec flux": P.show(spec), "equal": same})
            if not same:
                differ.append((row, D))
    except P.Undecided as ex:
        return {"check": "implied flux", "verdict": "UNRESOLVED", "claim": claim, "why": str(ex)}
    res = {"check": "implied flux", "claim": claim, "faces": out}
    if not differ:
        return {**res, "verdict": "PASS",
                "how": f"polynomial identity on each of the {len(rows)} faces (they partition the plane)"}
    row, D = differ[0]
    pt = point_where_nonzero(D, row)
    am, _ap, _ = run_at(efix, *pt, rp=rp)
    implied = P.evaluate(fL, _env(pt)) + am.v
    spec_v = replay.value(e, _env(pt))
    assert implied != spec_v
    return {**res, "verdict": "REFUTED",
            "differs on": [describe(r, r["forms"]) for r, _ in differ],
            "counterexample": {"point": _str_pt(pt), "implied flux": str(implied), "spec flux": str(spec_v),
                               "amdq": str(am.v)}}


# ------------------------------------------------------------------ reading a setup script without running it

FIELDS = ("order", "limiters", "cfl_max", "cfl_desired", "dt_variable", "dt_initial", "dt_max", "kernel_language",
          "source_split", "step_source", "before_step")
SOLVER_CLASSES = ("ClawSolver1D", "ClawSolver2D", "ClawSolver3D", "SharpClawSolver1D", "SharpClawSolver2D",
                  "SharpClawSolver3D")


def _exits(s) -> int | None:
    """The line of a return or raise inside compound statement s (outside nested defs and classes), else None."""
    todo = list(ast.iter_child_nodes(s))
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.Return, ast.Raise)):
            return n.lineno
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            todo += list(ast.iter_child_nodes(n))
    return None


def _walk(stmts, conds, out):
    """(statement, enclosing conditions) for every statement run in sequence from `stmts`; a statement under
    if/for/while/match, in a with or try body or its except/else/finally, after a return or raise that may have run, gets
    the condition as text. Nested def and class bodies are not entered."""
    for s in stmts:
        out.append((s, conds))
        if isinstance(s, ast.If):
            t = ast.unparse(s.test)
            _walk(s.body, conds + [t], out)
            _walk(s.orelse, conds + [f"not ({t})"], out)
        elif isinstance(s, (ast.For, ast.AsyncFor, ast.While)):
            _walk(s.body + s.orelse, conds + [f"in loop `{ast.unparse(s).splitlines()[0]}`"], out)
        elif isinstance(s, (ast.With, ast.AsyncWith)):
            _walk(s.body, conds + ["in a with body (a context manager may skip the rest)"], out)
        elif isinstance(s, (ast.Try, ast.TryStar)):
            _walk(s.body, conds + ["in a try body (an exception skips the rest)"], out)
            for h in s.handlers:
                _walk(h.body, conds + ["in an except clause"], out)
            _walk(s.orelse + s.finalbody, conds + ["in try/else/finally"], out)
        elif isinstance(s, ast.Match):
            for c in s.cases:
                _walk(c.body, conds + [f"match case {ast.unparse(c.pattern)}"], out)
        line = s.lineno if isinstance(s, (ast.Return, ast.Raise)) else _exits(s)
        if line is not None:
            conds = conds + [f"after the return or raise at line {line}"]
    return out


def _bindings(stmts, nodes) -> dict:
    """name -> [(kind, value, conds, line)] for one scope: kind 'import' (value: the dotted module path), 'value'
    (a plain `name = value` statement of `stmts`) or 'other' (any other binding: a tuple or augmented target, a
    loop, with, walrus, except, match or comprehension variable, global/nonlocal, del, a def or class)."""
    out, direct = {}, {}
    for s, conds in stmts:
        if isinstance(s, ast.Import):
            for a in s.names:
                name = a.asname or a.name.split(".")[0]
                out.setdefault(name, []).append(("import", a.name if a.asname else name, conds, s.lineno))
        elif isinstance(s, ast.ImportFrom):
            for a in s.names:
                path = f"{s.module}.{a.name}" if s.level == 0 else None
                out.setdefault(a.asname or a.name, []).append(("import" if path else "other", path, conds, s.lineno))
        elif isinstance(s, (ast.Assign, ast.AnnAssign)) and s.value is not None:
            for t in (s.targets if isinstance(s, ast.Assign) else [s.target]):
                if isinstance(t, ast.Name):
                    direct[id(t)] = True
                    out.setdefault(t.id, []).append(("value", s.value, conds, s.lineno))
    for n in nodes:
        name = None
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load) and id(n) not in direct:
            name = n.id
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler, ast.MatchAs,
                            ast.MatchStar)):
            name = n.name
        elif isinstance(n, ast.MatchMapping):
            name = n.rest
        if name is not None:
            out.setdefault(name, []).append(("other", None, ["another kind of binding"], n.lineno))
        if isinstance(n, (ast.Global, ast.Nonlocal)):
            for name in n.names:
                out.setdefault(name, []).append(("other", None, ["global or nonlocal"], n.lineno))
    return out


class SetupArgumentError(ValueError):
    """An argument the caller names or writes in a way the setup function cannot take (exit 2 on the command line)."""


def parse_arguments(items) -> dict | None:
    """{name: value} from the command line's NAME=VALUE texts (None when there are none): each value a Python literal
    number, True, False or quoted string."""
    out = {}
    for item in items or ():
        name, eq, text = item.partition("=")
        if not eq or not name.isidentifier() or name in out:
            raise SetupArgumentError(f"--arg {item}: " + ("given twice" if name in out else "expected NAME=VALUE"))
        try:
            out[name] = ast.literal_eval(text.strip())
        except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError) as exc:
            raise SetupArgumentError(f"--arg {item}: the value is not a Python literal ({type(exc).__name__})") from exc
    return out or None


def _arguments(fn, given: dict, params: dict, local: dict) -> dict:
    """{parameter: (status, value or reason, source)} for a setup function the caller calls with `given`: the given
    value, else a literal default of the function, else UNRESOLVED (no value). A parameter the body binds again, or a
    decorated function, is UNRESOLVED. A name the function does not have is a SetupArgumentError."""
    if fn is None:
        raise SetupArgumentError("arguments given, but no setup function takes them")
    star = {a.arg for a in (fn.args.vararg, fn.args.kwarg) if a is not None}
    names = [n for n in params if n not in star]
    for n, v in given.items():
        if n not in names:
            raise SetupArgumentError(f"{fn.name}() has no parameter `{n}` (it has {', '.join(names) or 'none'})")
        if type(v) not in (int, float, bool, str) or isinstance(v, float) and not math.isfinite(v):
            raise SetupArgumentError(f"`{n}` = {v!r}: only a finite number, True, False or a string can be given")
    out = {}
    for n in names:
        d = params[n]
        literal = d.operand if isinstance(d, ast.UnaryOp) and isinstance(d.op, (ast.USub, ast.UAdd)) else d
        if n in given:
            st, v, source = "ok", given[n], "given by the caller"
        elif isinstance(literal, ast.Constant) and (literal is d or type(literal.value) in (int, float)):
            st, v, source = "ok", ast.literal_eval(d), f"default of {fn.name}(), not given"
        else:
            st, source = "UNRESOLVED", "no value given"
            v = f"`{n}` is a parameter of {fn.name}(): no value given" + (
                f", and its default {ast.unparse(d)} is not a literal" if d is not None else "")
        if st == "ok" and (fn.decorator_list or n in local):
            st, v = "UNRESOLVED", f"`{n}` is a parameter of {fn.name}(), which " + (
                "has a decorator" if fn.decorator_list else "binds it again") + ": its value is not followed"
        out[n] = (st, v, source)
    return out


def argument_lines(config: dict) -> list:
    """'q_l = 2: given by the caller' for each parameter, when the caller gave any argument (else empty)."""
    return [f"{a['name']}" + (f" = {a['value']!r}" if "value" in a else "") + f": {a['source']}"
            + (f" (UNRESOLVED: {a['why']})" if "why" in a and a["source"] != "no value given" else "")
            for a in config.get("arguments", [])]


def _resolver(tree: ast.Module, fn, given: dict | None = None):
    """(resolve, the function's bindings); resolve(node) -> ('ok', value) or ('UNRESOLVED', why). Literals, lists/tuples of them, a dotted name whose
    root is an imported module (value {'name': full dotted path}), and a name with exactly one binding, an
    unconditional `name = value` or import, in the function (or, if the function binds it nowhere, at module level).
    A name met in a module-level value is looked up at module level. With loose=True a name imported only as one
    of several clawpack modules resolves to all of them (used to recognise PyClaw constructors only). A function parameter, a conditional, repeated
    or other kind of binding, or any computed value is UNRESOLVED. With `given` (the caller's arguments) a parameter
    has the value of `_arguments`."""
    params = {}
    if fn is not None:
        args = fn.args.posonlyargs + fn.args.args
        defaults = [None] * (len(args) - len(fn.args.defaults)) + list(fn.args.defaults)
        params = {a.arg: d for a, d in zip(args, defaults)}
        params.update({a.arg: d for a, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults)})
        params.update({a.arg: None for a in (fn.args.vararg, fn.args.kwarg) if a is not None})
        local = _bindings(_walk(fn.body, [], []), [n for s in fn.body for n in ast.walk(s)])
        module = _bindings(_walk(tree.body, [], []), [n for s in tree.body if s is not fn for n in ast.walk(s)
                                                       if not _inside(n, fn)])
    else:
        local, module = _bindings(_walk(tree.body, [], []), [n for s in tree.body for n in ast.walk(s)]), {}

    called = {} if given is None else _arguments(fn, given, params, local)

    def resolve(node, depth=0, mod=False, loose=False):
        if depth > 20:
            return "UNRESOLVED", "binding chain too long"
        if isinstance(node, ast.Constant):
            return "ok", node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)) \
                and isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, (int, float)) \
                and not isinstance(node.operand.value, bool):
            return "ok", -node.operand.value if isinstance(node.op, ast.USub) else node.operand.value
        if isinstance(node, (ast.List, ast.Tuple)):
            vals = [resolve(x, depth + 1, mod, loose) for x in node.elts]
            bad = [v for v in vals if v[0] != "ok"]
            return bad[0] if bad else ("ok", [v[1] for v in vals])
        if isinstance(node, ast.Attribute):
            st, base = resolve(node.value, depth + 1, mod, loose)
            if st == "ok" and isinstance(base, dict):
                return "ok", {"name": f"{base['name']}.{node.attr}"}
            return ("UNRESOLVED", base) if st != "ok" else ("UNRESOLVED", f"`{ast.unparse(node)}` is no name")
        if isinstance(node, ast.Name):
            n = node.id
            if n in called and not mod:
                return called[n][:2]
            if n in params and not mod:
                d = params[n]
                return "UNRESOLVED", (f"`{n}` is a parameter of {fn.name}()" +
                                      (f" (default {ast.unparse(d)})" if d is not None else "") +
                                      ": the caller chooses it")
            at_module = mod or n not in local
            got = module.get(n, []) if at_module else local[n]
            if len(got) == 1 and not got[0][2] and got[0][0] != "other":
                kind, v = got[0][:2]
                if kind == "value" and not isinstance(v, (ast.Constant, ast.UnaryOp, ast.Tuple, ast.Name, ast.Attribute)):
                    return "UNRESOLVED", f"`{n}` is bound to `{ast.unparse(v)}`, which may be computed or changed later"
                return ("ok", {"name": v}) if kind == "import" else resolve(v, depth + 1, at_module)
            if not got:
                return "UNRESOLVED", f"`{n}` is not bound in the setup"
            if loose and all(k == "import" and v.startswith("clawpack.") for k, v, _c, _l in got):
                return "ok", {"name": "clawpack.(" + "|".join(sorted({v for _k, v, _c, _l in got})) + ")"}
            cands = [f"{'import ' + v if k == 'import' else '`' + ast.unparse(v) + '`' if k == 'value' else k}"
                     f" (line {ln}" + (f", if {' and '.join(c)})" if c else ")") for k, v, c, ln in got]
            return "UNRESOLVED", f"`{n}` is bound more than once or under a condition: " + "; ".join(cands)
        return "UNRESOLVED", f"computed value `{ast.unparse(node)}`"
    return resolve, local, called


def _inside(node, fn) -> bool:
    return fn.lineno <= getattr(node, "lineno", -1) <= fn.end_lineno


SOLVER_KEYS = ("solver", "riemann_solver") + FIELDS + ("bc_lower", "bc_upper")
CONTROLLER_KEYS = ("tfinal", "output_style", "num_output_times")   # off the controller holding the solver: when the run ends
CONTROLLER_DEFAULTS = {"output_style": 1, "num_output_times": 10}   # assumed from upstream controller.py
STATE_KEYS = ("efix", "index_capa", "state", "grid", "q0")
# the state's cell centres, as a setup may read them for its initial data (no mapping can be set: see _shape)
CENTRES = ("{s}.grid.p_centers[0]", "{s}.grid.x.centers", "{s}.grid.c_centers[0]")
HARMLESS = ("verbosity",)                   # a solver attribute that changes no computed value
CONTROLLER_SAFE = ("tfinal", "solution", "keep_copy", "outdir", "output_format", "output_file_prefix", "setplot",
                   "verbosity", "num_output_times", "output_style", "out_times", "overwrite")   # set after the run or never read in it


def _names(node) -> set:
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} if node is not None else set()


def _header(s) -> list:
    """What statement s evaluates itself: a compound statement's test, iterable, context or subject (its body is
    walked as statements of their own), a simple statement or a nested def or class whole."""
    if isinstance(s, (ast.If, ast.While)):
        return [s.test]
    if isinstance(s, (ast.For, ast.AsyncFor)):
        return [s.target, s.iter]
    if isinstance(s, (ast.With, ast.AsyncWith)):
        return [x for i in s.items for x in (i.context_expr, i.optional_vars) if x is not None]
    if isinstance(s, (ast.Try, ast.TryStar)):
        return [h.type for h in s.handlers if h.type is not None]
    if isinstance(s, ast.Match):
        return [s.subject] + [c.guard for c in s.cases if c.guard is not None]
    return [s]


def _call_name(v) -> str | None:
    return (getattr(v.func, "attr", None) or getattr(v.func, "id", None)) if isinstance(v, ast.Call) else None


def _touches_state(node) -> bool:
    return any(isinstance(n, ast.Attribute) and n.attr in ("problem_data", "index_capa") for n in ast.walk(node))


def _dotted(t) -> bool:
    return isinstance(t, ast.Name) or (isinstance(t, ast.Attribute) and _dotted(t.value))


def _pyclaw_call(v, names, resolve) -> bool:
    """v calls one of `names` of a clawpack module (resolved through the imports, not by its bare name; a root
    imported as one of several clawpack modules, pyclaw or petclaw, counts)."""
    if not isinstance(v, ast.Call):
        return False
    st, f = resolve(v.func, loose=True)
    return st == "ok" and isinstance(f, dict) and f["name"].startswith("clawpack.") \
        and f["name"].rsplit(".", 1)[-1] in names


def _hands_state(v, states: set, resolve, allowed=()) -> bool:
    """Some call in v receives a state, as an argument or as the object of a method call (other than the PyClaw
    constructors `allowed`): it may change the state in code not read here."""
    for c in (n for n in ast.walk(v) if isinstance(n, ast.Call)):
        if (_names(c) & states) and not _pyclaw_call(c, allowed, resolve):
            return True
    return False


def _shape(s, solvers: set, sroots: set, states: set, resolve):
    """The one form statement s has among those read_setup reads, or None. Forms (a single plain target each):
    ('build',) a solver constructed; ('alias',) a solver bound to another dotted name; ('state',) a PyClaw State
    constructed; ('holder',) the PyClaw Controller whose slot holds the solver, constructed; ('field', attr) and
    ('bc', attr, key) a solver attribute; ('controller',) an attribute in CONTROLLER_SAFE of an object holding the
    solver, its value handing the state at most to PyClaw's Solution; ('pd', key), ('pd_dict',), ('capa',) the
    state's problem_data item, whole problem_data, index_capa; ('data',) the state's q or aux array; ('read',) a
    name bound to something read off the state; ('return',) the function's result. Values of field, bc, pd,
    pd_dict and capa may name neither the solver nor the state; no value may hand the state to another call."""
    roots = sroots | states
    if isinstance(s, ast.Return):
        return ("return",) if s.value is None or isinstance(s.value, ast.Name) or not (_names(s.value) & roots) \
            else None
    if not (isinstance(s, ast.Assign) and len(s.targets) == 1):
        return None
    t, v = s.targets[0], s.value
    text, clean = ast.unparse(t), not (_names(v) & roots) and not _touches_state(v)
    if _dotted(t) and _call_name(v) in SOLVER_CLASSES:
        return ("build",)
    if isinstance(t, ast.Name) and _pyclaw_call(v, ("State",), resolve) and not (_names(v) & roots):
        return ("state",)
    if isinstance(t, ast.Name) and t.id in sroots and text not in solvers \
            and _pyclaw_call(v, ("Controller",), resolve) and not (_names(v) & roots):
        return ("holder",)
    if _dotted(t) and ast.unparse(v) in solvers:
        return ("alias",)
    if isinstance(t, ast.Attribute) and ast.unparse(t.value) in solvers:
        return ("field", t.attr) if clean else None
    if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Attribute):
        base, attr = ast.unparse(t.value.value), t.value.attr
        key = t.slice.value if isinstance(t.slice, ast.Constant) else None
        if base in solvers and attr in ("bc_lower", "bc_upper"):
            return ("bc", attr, key) if clean and key is not None else None
        if base in states and attr == "problem_data":
            return ("pd", key) if clean and key is not None else None
        if base in states and attr in ("q", "aux"):
            return ("data",) if not (_names(v) & sroots) and not _touches_state(v) \
                and not _hands_state(v, states, resolve) else None
        return None
    if isinstance(t, ast.Attribute) and ast.unparse(t.value) in states:
        if t.attr == "problem_data" and isinstance(v, ast.Dict) and clean \
                and all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in v.keys):
            return ("pd_dict",)
        return ("capa",) if t.attr == "index_capa" and clean else None
    if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id in sroots \
            and t.attr in CONTROLLER_SAFE and text not in solvers:
        return ("controller", t.attr) if not (_names(v) & sroots) and not _touches_state(v) \
            and not _hands_state(v, states, resolve, ("Solution",)) else None
    if isinstance(t, ast.Name) and t.id not in roots and not (_names(v) & sroots) and not _touches_state(v) \
            and not _hands_state(v, states, resolve):
        return ("read",)
    return None


def read_setup(path, function: str | None = None, args: dict | None = None) -> dict:
    """The run configuration a PyClaw setup script sets, read with `ast` and never executed. Fields: solver (the
    class constructed) and riemann_solver (its argument), the solver attributes in FIELDS, bc_lower / bc_upper
    (`solver.bc_lower[0] = ...`, `solver.bc_lower = [x]`, `solver.all_bcs = ...`), efix (`state.problem_data['efix']
    = ...` or a whole literal problem_data), index_capa, state (num_eqn, num_aux of `pyclaw.State(...)`), tfinal and
    output_style (on the controller holding the solver), grid (`_grid`) and q0 (Riemann data, `_riemann_data`).
    Each is {'status': 'set', 'value', 'line'}, {'status': 'unset'} (PyClaw's default then applies, see
    check_config) or {'status': 'UNRESOLVED', 'why', 'line'}.

    It fails closed. A value the AST does not resolve to a literal, an assignment under a condition, in a loop, a
    with or try body or after a possible return, is UNRESOLVED. Every statement that names the solver (or an
    object holding it) or the state, or touches problem_data or index_capa, must have one of the forms of `_shape`;
    any other such statement, a use inside a nested def, lambda or class, a second binding of the solver's or the
    state's name (except constructions in exclusive branches), a second unconditional solver, or a field set before
    a later construction makes the fields of that object UNRESOLVED. Reads the setup function only (the one
    constructing a solver, or `function`); what a caller changes on the solver after it returns is not seen. With `args`, {parameter: value}, the function is
    read as called with them and the others at their literal defaults; `arguments` then lists every parameter with its
    value and source (`_arguments`). Without `args` every parameter stays UNRESOLVED."""
    tree = ast.parse(Path(path).read_text())
    fns = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if function is not None:
        fn = next((f for f in fns if f.name == function), None)
        if fn is None:
            raise ValueError(f"no function {function} in {path}")
    else:
        hits = [f for f in fns if any(_call_name(c) in SOLVER_CLASSES for c in ast.walk(f))]
        if len(hits) > 1:
            raise ValueError(f"several functions construct a solver: {[f.name for f in hits]}; name one")
        fn = hits[0] if hits else None
    scope = fn if fn is not None else tree
    resolve, local, called = _resolver(tree, fn, args)
    stmts = _walk(scope.body, [], [])
    solvers, states, built, made = set(), set(), [], []
    for k, (s, conds) in enumerate(stmts):          # pass 1: the solver, its aliases and the state
        shape = _shape(s, solvers, set(), set(), resolve)
        if shape is not None and shape[0] in ("build", "alias"):
            solvers.add(ast.unparse(s.targets[0]))
            if shape[0] == "build":
                built.append((k, ast.unparse(s.targets[0]), conds, s.lineno))
        elif shape is not None and shape[0] == "state":
            states.add(s.targets[0].id)
            made.append((s, conds))
    sroots = {p.split(".")[0] for p in solvers}
    found, bad_solver, bad_state = {}, [], []
    params = {a.arg for a in ast.walk(fn.args) if isinstance(a, ast.arg)} if fn is not None else set()
    for k, (s, conds) in enumerate(stmts):
        if conds and _shape(s, solvers, set(), set(), resolve) == ("alias",):
            bad_solver.append(f"line {s.lineno}: a solver alias bound under a condition")
    bad_solver += [f"`{r}` is a parameter of {fn.name}() and also names the solver" for r in sorted(sroots & params)]
    patched = _module_writes(tree, resolve)
    bad_solver += patched
    bad_state += patched

    def note(field, value, conds, line, k):
        found.setdefault(field, []).append((value, conds, line, k))

    for k, (s, conds) in enumerate(stmts):          # pass 2: every statement that names them
        head = _header(s)
        used = set().union(*(_names(h) for h in head))
        on_s, on_t = used & sroots, (used & states) or any(_touches_state(h) for h in head)
        if not (on_s or on_t):
            continue
        shape = _shape(s, solvers, sroots, states, resolve) if head == [s] else None
        why = f"line {s.lineno} `{ast.unparse(s).splitlines()[0][:80]}` is not a form this reader follows"
        if shape is None:
            (bad_solver if on_s else []).append(why)
            (bad_state if on_t else []).append(why)
            continue
        kind, val = shape[0], getattr(s, "value", None)
        if kind == "build":
            note("solver", val.func, conds, s.lineno, k)
            rs = val.args[0] if val.args else next((kw.value for kw in val.keywords if kw.arg == "riemann_solver"), None)
            note("riemann_solver", rs, conds, s.lineno, k)
        elif kind == "field" and shape[1] in FIELDS:
            note(shape[1], val, conds, s.lineno, k)
        elif kind == "field" and shape[1] in ("bc_lower", "bc_upper"):
            note(shape[1], ("list", val), conds, s.lineno, k)
        elif kind == "field" and shape[1] == "all_bcs":
            note("bc_lower", val, conds, s.lineno, k)
            note("bc_upper", val, conds, s.lineno, k)
        elif kind == "field" and shape[1] not in HARMLESS:
            bad_solver.append(f"line {s.lineno} sets `{ast.unparse(s.targets[0])}`, an attribute this reader does not follow")
        elif kind == "bc":
            note(shape[1], val if shape[2] == 0 else None, conds, s.lineno, k)
        elif kind == "pd" and shape[1] == "efix":
            note("efix", val, conds, s.lineno, k)
        elif kind == "pd_dict":
            note("efix", ([x for key, x in zip(val.keys, val.values) if key.value == "efix"] or [("absent",)])[-1],
                 conds, s.lineno, k)                 # the last of repeated keys counts, as in Python
        elif kind == "capa":
            note("index_capa", val, conds, s.lineno, k)
        elif kind == "controller" and shape[1] in CONTROLLER_KEYS + ("solution",):
            note(shape[1], val, conds, s.lineno, k)
        elif kind == "read" and on_t:
            note("state_read", s, conds, s.lineno, k)
        elif kind == "data" and s.targets[0].value.attr == "q":
            note("q0", s, conds, s.lineno, k)
    for d in (n for n in ast.walk(scope) if n is not scope and isinstance(
            n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef))):
        inner = _names(d) | ({d.name} if hasattr(d, "name") else set())
        why = f"line {d.lineno}: a nested def, lambda or class names "
        if inner & sroots:
            bad_solver.append(why + ", ".join(sorted(inner & sroots)))
        if inner & states or _touches_state(d):
            bad_state.append(why + "the state")
    for name in sroots | states:
        kinds = [b for b in local.get(name, [])]
        builds = [b for b in built if b[1] == name]
        if len(kinds) > 1 and not (len(builds) == len(kinds) and all(b[2] for b in builds)):
            (bad_solver if name in sroots else bad_state).append(f"`{name}` is bound {len(kinds)} times")
    for slot in (p for p in solvers if "." in p):
        if sum(1 for s, _c in stmts if isinstance(s, ast.Assign) and any(ast.unparse(t) == slot for t in s.targets)) > 1:
            bad_solver.append(f"`{slot}` is assigned more than once")
    if len(built) > 1 and (any(not c for _k, _t, c, _l in built) or len({t for _k, t, _c, _l in built}) > 1):
        bad_solver.append("more than one solver is constructed (lines " + ", ".join(str(b[3]) for b in built) + ")")
    if len(made) > 1:
        bad_state.append("more than one State is constructed")

    out = {"path": str(path), "function": fn.name if fn is not None else None}
    if args is not None:
        out["arguments"] = [{"name": n, "source": source, "value" if st == "ok" else "why": v}
                            for n, (st, v, source) in called.items()]
    last_built = max((b[0] for b in built), default=-1)
    for field in SOLVER_KEYS + CONTROLLER_KEYS + ("efix", "index_capa"):
        got = found.get(field, [])
        early = [ln for _v, _c, ln, k in got if field in SOLVER_KEYS[2:] and k < last_built]
        if not got:
            out[field] = {"status": "unset"}
        elif early:
            out[field] = {"status": "UNRESOLVED", "line": early[0], "why": f"set at line {early[0]}, before the "
                          f"solver construction at line {max(built)[3]}, which resets it"}
        elif any(c for _v, c, _l, _k in got) or any(v is None for v, _c, _l, _k in got):
            out[field] = {"status": "UNRESOLVED", "line": got[-1][2], "why": "set " + "; ".join(
                f"at line {ln}" + (f" if {' and '.join(c)}" if c else "") +
                ("" if v is not None else " (an index other than 0)") for v, c, ln, _k in got)}
        elif got[-1][0] == ("absent",):
            out[field] = {"status": "unset", "line": got[-1][2]}
        else:
            node, line = got[-1][0], got[-1][2]
            st, v = resolve(node[1] if isinstance(node, tuple) else node)
            if isinstance(node, tuple) and st == "ok":  # solver.bc_lower = [x]: the one dimension's entry
                st, v = ("ok", v[0]) if isinstance(v, list) and len(v) == 1 else ("UNRESOLVED", "not a list of one")
            out[field] = {"status": "set", "value": v, "line": line} if st == "ok" else \
                {"status": "UNRESOLVED", "why": v, "line": line}
    out["state"] = {"status": "unset"}
    if len(made) == 1:
        (s, conds), = made
        args = {"num_eqn": s.value.args[1] if len(s.value.args) > 1 else None,
                "num_aux": s.value.args[2] if len(s.value.args) > 2 else None}
        args.update({kw.arg: kw.value for kw in s.value.keywords if kw.arg in args})
        vals = {a: resolve(n) if n is not None else ("ok", None) for a, n in args.items()}
        bad = [f"{a}: {w}" for a, (st, w) in vals.items() if st != "ok"]
        out["state"] = {"status": "UNRESOLVED", "line": s.lineno, "why": "; ".join(bad or [f"under {conds}"])} \
            if bad or conds else {"status": "set", "line": s.lineno, "value": {a: w for a, (_st, w) in vals.items()}}
    out["grid"] = _grid(made, scope, local, resolve)
    out["q0"] = _riemann_data(found.get("q0", []), states, scope, local, resolve)
    why = _run_state_why(found, made, states, resolve)
    if why:
        out["grid"], out["q0"] = _unresolved(why), _unresolved(why)
    for keys, bad in ((SOLVER_KEYS + CONTROLLER_KEYS, bad_solver), (STATE_KEYS, bad_state)):
        if bad:
            for field in keys:
                out[field] = {"status": "UNRESOLVED", "line": out[field].get("line"), "why": "; ".join(bad)}
    return out


def _module_writes(tree, resolve) -> list:
    """Where a name bound by an import may be changed: a store or `del` to or through it (`pyclaw.X = ...`,
    `pyclaw.X[0] = ...`), or the bare name used other than called or handed to a clawpack call (`setattr(pyclaw,
    ...)`, `m = pyclaw`). The setup may patch PyClaw that way, which this reader does not follow."""
    imported = {a.asname or a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                for a in n.names}
    parent = {id(c): n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
    out = []
    for n in (n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id in imported):
        top = n
        while isinstance(parent.get(id(top)), ast.Attribute):
            top = parent[id(top)]
        up = parent.get(id(top))
        store = not isinstance(top.ctx, ast.Load) or (isinstance(up, ast.Subscript) and up.value is top
                                                      and not isinstance(up.ctx, ast.Load))
        st, f = resolve(up.func, loose=True) if isinstance(up, ast.Call) else ("UNRESOLVED", None)
        handed = top is n and not (isinstance(up, ast.Call) and (up.func is n or (
            st == "ok" and isinstance(f, dict) and f["name"].startswith("clawpack."))))
        if store or handed:
            out.append(f"line {n.lineno}: `{ast.unparse(top)}` is written, deleted or handed on")
    return sorted(set(out))


def _run_state_why(found, made, states, resolve) -> str | None:
    """Why the State read for grid and data may not be the run's, or may change unseen; None if neither. The
    controller's solution must be set once, unconditionally, to pyclaw.Solution(state, domain) with the State's own
    names, and nothing may be read off the state into a name (an alias could change q or the grid in a statement
    that names only the alias) except the cell centres."""
    sol = found.get("solution", [])
    want = [made[0][0].targets[0].id, ast.unparse(made[0][0].value.args[0])] \
        if len(made) == 1 and made[0][0].value.args else None
    if want is None or len(sol) != 1 or sol[0][1] or not _pyclaw_call(sol[0][0], ("Solution",), resolve) \
            or sol[0][0].keywords or [ast.unparse(a) for a in sol[0][0].args] != want:
        return "the controller's solution is not set once, unconditionally, to pyclaw.Solution(state, domain)"
    centres = {f.format(s=name) for name in states for f in CENTRES}
    reads = [s for s, *_rest in found.get("state_read", [])]
    alias = [s for s in reads if ast.unparse(s.value) not in centres] or reads[1:]
    return f"line {alias[0].lineno} binds a name to something read off the state (other than one binding of the " \
        "cell centres), which could change it unseen" if alias else None


def _exact(v) -> Fraction | None:
    """Integers as written and floats as the exact decimal repr of the parsed float. Extra source digits lost
    during parsing are unavailable. The static model omits runtime rounding. Reject bools and nonfinite values."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or (isinstance(v, float) and not math.isfinite(v)):
        return None
    return Fraction(repr(v)) if isinstance(v, float) else Fraction(v)


def _unresolved(why, line=None) -> dict:
    return {"status": "UNRESOLVED", "why": why, "line": line}


def _bound_call(node, local, resolve, ctor, scope):
    """(call, None) when `node` is a name bound exactly once, unconditionally, by a single-target assignment to
    the PyClaw constructor `ctor` (resolved through the imports); (None, why) otherwise."""
    got = local.get(node.id, []) if isinstance(node, ast.Name) else []
    single = got and all(len(s.targets) == 1 for s in ast.walk(scope) if isinstance(s, ast.Assign)
                         and s.value is got[0][1])
    if len(got) != 1 or got[0][0] != "value" or got[0][2] or not single:
        return None, f"`{ast.unparse(node) if node is not None else '(none)'}` is not a name bound once, unconditionally"
    if not _pyclaw_call(got[0][1], (ctor,), resolve):
        return None, f"`{node.id}` is not bound to pyclaw.{ctor}(...)"
    return got[0][1], None


def _used_only(scope, name: str, allowed: set) -> str | None:
    """None when every read of `name` in scope (nested bodies included) is one of the nodes `allowed` (by id);
    else the first other read, which might change the object in code this reader does not follow."""
    for n in ast.walk(scope):
        if isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, ast.Load) and id(n) not in allowed:
            return f"line {n.lineno}: `{name}` is used other than as an argument this reader follows"
    return None


def _grid(made, scope, local, resolve) -> dict:
    """{'lower', 'upper', 'num_cells'} (exact) of the State's one Dimension: `state = pyclaw.State(domain, ...)`,
    `domain = pyclaw.Domain(x)` or `Domain([x])`, `x = pyclaw.Dimension(lower, upper, num_cells, name=...)`, each
    name bound once, unconditionally, and read only as a direct argument of these constructors (and of
    pyclaw.Solution for the domain). Anything else is UNRESOLVED."""
    if len(made) != 1 or made[0][1]:
        return _unresolved("not exactly one unconditional pyclaw.State construction")
    call = made[0][0].value
    dom_node = call.args[0] if call.args else None
    dom, why = _bound_call(dom_node, local, resolve, "Domain", scope)
    arg = dom.args[0] if dom is not None and len(dom.args) == 1 and not dom.keywords else None
    dim_node = arg.elts[0] if isinstance(arg, (ast.List, ast.Tuple)) and len(arg.elts) == 1 else arg
    dim, why = (None, why or "the domain is not pyclaw.Domain(x) or Domain([x])") if arg is None else \
        _bound_call(dim_node, local, resolve, "Dimension", scope)
    if dim is None:
        return _unresolved(why, call.lineno)
    kws = {k.arg: k.value for k in dim.keywords}
    if len(dim.args) > 3 or None in kws or set(kws) - {"lower", "upper", "num_cells", "name", "units"}:
        return _unresolved(f"line {dim.lineno}: Dimension arguments this reader does not follow", dim.lineno)
    nodes = {**dict(zip(("lower", "upper", "num_cells"), dim.args)), **kws}
    vals = {k: resolve(nodes[k]) if k in nodes else ("UNRESOLVED", f"{k} not given") for k in ("lower", "upper", "num_cells")}
    bad = [f"{k}: {w}" for k, (st, w) in vals.items() if st != "ok" or _exact(w) is None]
    g = {k: _exact(w) for k, (_st, w) in vals.items()} if not bad else {}
    if not bad and (not isinstance(vals["num_cells"][1], int) or g["num_cells"] < 1 or g["lower"] >= g["upper"]):
        bad = [f"no grid: lower {g['lower']}, upper {g['upper']}, num_cells {vals['num_cells'][1]!r}"]
    sol = {id(a) for c in ast.walk(scope) if _pyclaw_call(c, ("Solution",), resolve) for a in c.args}
    bad += [w for w in (_used_only(scope, dim_node.id, {id(dim_node)}),
                        _used_only(scope, dom_node.id, {id(dom_node)} | sol)) if w]
    if bad:
        return _unresolved("; ".join(bad), dim.lineno)
    return {"status": "set", "line": dim.lineno, "value": {**g, "num_cells": int(g["num_cells"])}}


_LEFT = {ast.LtE: ast.Gt, ast.Lt: ast.GtE}         # x <= x0 with x > x0, or x < x0 with x >= x0: a partition


def _term(node):
    """(comparison, value) of `(xc OP x0) * value` or `value * (xc OP x0)`, else None."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        for c, v in ((node.left, node.right), (node.right, node.left)):
            if isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.left, ast.Name):
                return c, v
    return None


def _riemann_data(entries, states, scope, local, resolve) -> dict:
    """{'left', 'right', 'x0', 'max_abs'} (exact) of the one initial-data statement `state.q[0, :] = (xc <= x0)*a +
    (xc > x0)*b` (terms and factors in either order; `<` with `>=` also), xc bound once, unconditionally, to the
    state's cell centres (CENTRES) and read only in these two comparisons, a, b, x0 literal numbers and a, b not a
    negative zero. Every other initial data is UNRESOLVED: the reader evaluates nothing else."""
    if len(entries) != 1 or entries[0][1]:
        return _unresolved("not exactly one unconditional assignment to the state's q" if entries else
                           "the setup sets no initial data")
    s = entries[0][0]
    v, line = s.value, s.lineno
    terms = [_term(x) for x in (v.left, v.right)] if isinstance(v, ast.BinOp) and isinstance(v.op, ast.Add) else []
    if ast.unparse(s.targets[0].slice) not in ("(0, :)", "0, :", "0") or len(terms) != 2 or None in terms:
        return _unresolved(f"line {line}: initial data not of the form (xc <= x0)*a + (xc > x0)*b", line)
    (c1, a_node), (c2, b_node) = sorted(terms, key=lambda tv: type(tv[0].ops[0]) not in _LEFT)
    xc = c1.left.id
    got = local.get(xc, [])
    centres = {f.format(s=name) for name in states for f in CENTRES}
    vals = [resolve(n) for n in (a_node, b_node, c1.comparators[0], c2.comparators[0])]
    bad = [w for st, w in vals if st != "ok"] + [f"{w!r} is not a number" for st, w in vals
                                                 if st == "ok" and _exact(w) is None]
    if type(c1.ops[0]) not in _LEFT or not isinstance(c2.ops[0], _LEFT[type(c1.ops[0])]) or c2.left.id != xc:
        bad.append("the two comparisons do not split the cells into x <= x0 and x > x0 (or x < x0 and x >= x0)")
    if len(got) != 1 or got[0][0] != "value" or got[0][2] or ast.unparse(got[0][1]) not in centres:
        bad.append(f"`{xc}` is not bound once, unconditionally, to the state's cell centres")
    bad += [w for w in [_used_only(scope, xc, {id(c1.left), id(c2.left)})] if w]
    if not bad:
        a, b, x0, x1 = (_exact(w) for _st, w in vals)
        bad += [f"comparisons with different x0 ({x0}, {x1})"] * (x0 != x1) + [
            "a negative zero state" for _st, w in vals[:2] if isinstance(w, float) and w == 0 and math.copysign(1, w) < 0]
    if bad:
        return _unresolved("; ".join(bad), line)
    return {"status": "set", "line": line, "value": {"left": a, "right": b, "x0": x0, "max_abs": max(abs(a), abs(b))}}


# ------------------------------------------------------------------ PyClaw's defaults and the configuration check

@functools.cache
def pyclaw_defaults() -> dict:
    """PyClaw's value of each field a setup leaves unset, read with ast from the vendored source: the
    `self.<field> = <value>` statements of ClawSolver.__init__ (classic/solver.py), then of Solver.__init__
    (solver.py; it runs last, from the super() call, so it wins), with `tvd.<name>` from tvd.py's module-level
    numbers and `[x]*self.num_dim` read as x for each dimension; index_capa and problem_data from State.__init__
    (state.py). Also the BC numbers (class BC of solver.py) and the limiter numbers. Each default is
    {'value', 'where': 'file:line'}."""
    trees = {rel: ast.parse(vendored_source(rel)) for rel in (CLASSIC, BASE, STATE, TVD)}
    tvd = {s.targets[0].id: s.value.value for s in trees[TVD].body
           if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name) and isinstance(s.value, ast.Constant)
           and isinstance(s.value.value, int)}
    bc_cls = next(s for s in trees[BASE].body if isinstance(s, ast.ClassDef) and s.name == "BC")
    bc = {s.targets[0].id: s.value.value for s in bc_cls.body if isinstance(s, ast.Assign)}

    def value(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant):
            return -node.operand.value
        if isinstance(node, ast.Dict) and not node.keys:
            return {}
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "tvd":
            return tvd[node.attr]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult) and isinstance(node.left, ast.List) \
                and len(node.left.elts) == 1:
            return value(node.left.elts[0])
        raise ValueError(f"unexpected default {ast.unparse(node)}")

    out = {}
    for rel, cls in ((CLASSIC, "ClawSolver"), (BASE, "Solver"), (STATE, "State")):
        c = next(s for s in trees[rel].body if isinstance(s, ast.ClassDef) and s.name == cls)
        init = next(s for s in c.body if isinstance(s, ast.FunctionDef) and s.name == "__init__")
        for s in init.body:
            if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Attribute) \
                    and ast.unparse(s.targets[0].value) == "self":
                key = {"rp": "riemann_solver"}.get(s.targets[0].attr, s.targets[0].attr)
                if key in FIELDS + ("bc_lower", "bc_upper", "index_capa", "problem_data"):
                    out[key] = {"value": value(s.value), "where": f"{rel}:{s.lineno}"}
    return {"fields": out, "bc": bc, "tvd": tvd}


def _under(node, parent, test: str) -> ast.If | None:
    """The innermost `if <test>:` whose body (not its else) holds node, or None."""
    child, up = node, parent.get(id(node))
    while up is not None:
        if isinstance(up, ast.If) and ast.unparse(up.test) == test and any(child is s for s in up.body):
            return up
        child, up = up, parent.get(id(up))
    return None


@functools.cache
def limiter_gate(src: str | None = None) -> dict:
    """Where the vendored classic step applies a limiter, read with ast from the pinned classic/solver.py (or the
    text `src`, for tests): {'ok': True, 'where': 'file:line'} of the `if self.order == 2:` that holds it, else
    {'ok': False, 'why'}. It
    fails closed: 'ok' only when the module names `limit` exactly once, as the call `tvd.limit(...)`, and that call
    sits in ClawSolver1D.step_hyperbolic, in the body of `if self.kernel_language == 'Python'` and of `if self.order
    == 2:`; every read there of the limiter array `limiter` is under that same test and its one binding is from
    self._mthlim; and no statement stores to an attribute `order` except ClawSolver.__init__'s default."""
    tree = ast.parse(vendored_source(CLASSIC) if src is None else src)
    parent = {id(c): n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
    py, o2 = "self.kernel_language == 'Python'", "self.order == 2"

    def fail(why):
        return {"ok": False, "why": f"{CLASSIC} no longer shows the limiter applied only under `{o2}`: {why}"}
    refs = [n for n in ast.walk(tree) if (isinstance(n, ast.Attribute) and n.attr == "limit")
            or (isinstance(n, ast.Name) and n.id == "limit") or (isinstance(n, ast.alias) and "limit" in
                                                                  (n.name.split(".")[-1], n.asname))]
    if len(refs) != 1 or not isinstance(refs[0], ast.Attribute) or ast.unparse(refs[0]) != "tvd.limit" \
            or not (isinstance(parent.get(id(refs[0])), ast.Call) and parent[id(refs[0])].func is refs[0]):
        return fail(f"`limit` is named {len(refs)} times, not once as the call tvd.limit(...)")
    cls = next((s for s in tree.body if isinstance(s, ast.ClassDef) and s.name == "ClawSolver1D"), None)
    fn = next((s for s in cls.body if isinstance(s, ast.FunctionDef) and s.name == "step_hyperbolic"), None) \
        if cls is not None else None
    gate = _under(refs[0], parent, o2)
    if fn is None or not _inside(refs[0], fn) or gate is None or _under(gate, parent, py) is None:
        return fail(f"tvd.limit (line {refs[0].lineno}) is not under `{py}` and `{o2}` in "
                    "ClawSolver1D.step_hyperbolic")
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and n.id == "limiter":
            if isinstance(n.ctx, ast.Load) and _under(n, parent, o2) is not gate:
                return fail(f"line {n.lineno} reads `limiter` outside line {gate.lineno}'s test")
            up = parent.get(id(n))
            if not isinstance(n.ctx, ast.Load) and not (isinstance(up, ast.Assign) and up.targets == [n]
                                                        and "self._mthlim" in ast.unparse(up.value)):
                return fail(f"line {n.lineno} binds `limiter` other than from self._mthlim")
    stores = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "order"
              and not isinstance(n.ctx, ast.Load)]
    base = next((s for s in tree.body if isinstance(s, ast.ClassDef) and s.name == "ClawSolver"), None)
    init = next((s for s in base.body if isinstance(s, ast.FunctionDef) and s.name == "__init__"), None) \
        if base is not None else None
    if len(stores) != 1 or init is None or not init.lineno <= stores[0] <= init.end_lineno:
        return fail(f"`order` is stored at lines {stores}, not only in ClawSolver.__init__")
    return {"ok": True, "where": f"{CLASSIC}:{gate.lineno}"}


def _effective(config: dict, field: str):
    """(state, value, how): state 'ok' with the value set by the setup or PyClaw's default, or 'UNRESOLVED'. The
    solver defaults are ClawSolver's, so a solver field left unset is UNRESOLVED when the setup's solver class is not
    resolved (another class may have another default)."""
    entry = config.get(field, {"status": "unset"})
    if entry["status"] == "set":
        return "ok", entry["value"], f"set at line {entry['line']}"
    if entry["status"] == "UNRESOLVED":
        return "UNRESOLVED", None, entry["why"]
    if entry["status"] == "unset" and field in CONTROLLER_DEFAULTS:
        return "ok", CONTROLLER_DEFAULTS[field], "unset: assumed Controller default"
    d = pyclaw_defaults()["fields"].get(field)
    if d is None:
        return "ok", None, "unset (no default in PyClaw's source)"
    if config.get("solver", {}).get("status") != "set" and field in SOLVER_KEYS:
        return "UNRESOLVED", None, f"unset, and the solver class is not resolved (ClawSolver's default is " \
                                   f"{d['value']!r}, {d['where']})"
    return "ok", d["value"], f"unset: PyClaw's default, {d['where']}"


def efix_value(config: dict):
    """(state, efix, how): state 'ok' with the bool burgers_1D acts on (it tests `if problem_data['efix']:`,
    so a literal counts by its truth value), 'unset', or 'UNRESOLVED' (also for a name, whose truth is unknown)."""
    entry = config.get("efix", {"status": "unset"})
    if entry["status"] == "unset":
        return "unset", None, "unset"
    if entry["status"] == "UNRESOLVED":
        return "UNRESOLVED", None, entry["why"]
    v = entry["value"]
    if isinstance(v, dict):
        return "UNRESOLVED", None, f"set to the name {v['name']} at line {entry['line']}"
    return "ok", bool(v), f"set to {v!r} at line {entry['line']}, read as {bool(v)} by `if problem_data['efix']:`"


def _dotted_tail(v, kind: str):
    """'BC.extrap' -> 'extrap' for {'name': 'clawpack.pyclaw.BC.extrap'} (kind 'BC'), likewise 'tvd'; None else."""
    if isinstance(v, dict):
        parts = v["name"].split(".")
        if parts[0] == "clawpack" and len(parts) >= 3 and parts[-2] == kind:
            return parts[-1]
    return None


def _riemann_name(v) -> str | None:
    """'burgers_1D_py' for clawpack.riemann.burgers_1D_py.burgers_1D, 'burgers_1D' for the compiled module
    clawpack.riemann.burgers_1D; None if v is no name under clawpack.riemann."""
    if isinstance(v, dict) and v["name"].startswith("clawpack.riemann."):
        parts = v["name"].split(".")[2:]
        if len(parts) == 2 and parts[0].endswith("_py") and parts[1] == parts[0][:-3]:
            return parts[0]             # the Python solver: the function burgers_1D of module burgers_1D_py
        if len(parts) == 1 and not parts[0].endswith("_py"):
            return parts[0]             # a compiled solver, passed as its module
    return None


def _verdict(field, verdict, value, required, note=""):
    return {"field": field, "verdict": verdict, "value": value, "required": required, "note": note}


EVIDENCE = "research/milestone/clawpack-link/evidence.txt"


def _variable(config):
    """(state, dt_variable as PyClaw reads it, how): it tests `if not self.dt_variable` (pyclaw/solver.py:586), so a
    literal counts by its truth value; a name or an unresolved entry is 'UNRESOLVED'."""
    st, v, how = _effective(config, "dt_variable")
    if st != "ok" or v is None or isinstance(v, (dict, list)):
        return "UNRESOLVED", None, how
    return "ok", bool(v), how


def _run_values(config, *, need_data=True) -> tuple:
    """Nominal dt_initial, uniform cell width, Riemann data and reasons. H7 needs only dt and the grid.
    A set grid has positive width and a positive integer cell count by _grid."""
    st, dt0, how = _effective(config, "dt_initial")
    dt = _exact(dt0) if st == "ok" else None
    g, q = config.get("grid", {"status": "unset"}), config.get("q0", {"status": "unset"})
    reasons = [] if dt is not None and dt > 0 else [f"dt_initial: need a positive number ({how})"]
    if g["status"] != "set":
        reasons.append(f"grid: {g.get('why', 'not read')}")
    if need_data and q["status"] != "set":
        reasons.append(f"initial data: {q.get('why', 'not read')}")
    dx = (g["value"]["upper"] - g["value"]["lower"]) / g["value"]["num_cells"] if g["status"] == "set" else None
    return dt, dx, q.get("value"), reasons


def _limiter_verdict(lim, want, how, cls, order, kernel):
    """H8 for a known nonzero limiter (set, or PyClaw's minmod when unset), given the solver class and the
    (state, value, how) of order and kernel_language. Order 2: the limiter acts, REFUTED. Order 1 with the Python
    kernel of ClawSolver1D: PASS, inert, when limiter_gate reads from the vendored step that it applies limiters
    only under `order == 2`, UNRESOLVED when it does not. Order 1 with another or an unresolved kernel or class (the
    Fortran step is not vendored), order unresolved or another order: UNRESOLVED."""
    (ost, o, ohow), (kst, k, khow) = order, kernel
    tail = f"{how}; order {o!r} ({ohow})"
    if ost != "ok":
        return _verdict("limiters", "UNRESOLVED", lim, want, f"{how}; whether it acts depends on the order: {ohow}")
    if type(o) is int and o == 2:
        return _verdict("limiters", "REFUTED", lim, want, f"{tail}: the limiter acts on the second-order correction "
                        f"({CLASSIC}:354-360); unset means PyClaw's minmod, so at order 2 only an explicit none passes")
    if not (type(o) is int and o == 1):
        return _verdict("limiters", "UNRESOLVED", lim, want, f"{tail}: only orders 1 and 2 are read")
    if kst != "ok" or k != "Python" or cls is None or not cls.startswith("clawpack.") \
            or not cls.endswith(".ClawSolver1D"):
        return _verdict("limiters", "UNRESOLVED", lim, want, f"{tail}; kernel_language {k!r} ({khow}), solver "
                        f"{cls}: only the Python step of ClawSolver1D is vendored and read")
    gate = limiter_gate()
    if not gate["ok"]:
        return _verdict("limiters", "UNRESOLVED", lim, want, f"{tail}; {gate['why']}")
    return _verdict("limiters", "PASS", lim, want, f"{tail}; inert at order 1: the vendored step applies limiters "
                    f"only under order == 2 ({gate['where']})")


def _dt_variable_verdict(config, want):
    """H7: the required dt_variable (only false is read)."""
    st, v, how = _variable(config)
    if want is not False:
        return _verdict("dt_variable", "UNRESOLVED", v, want, "only a required false is read")
    if st != "ok":
        return _verdict("dt_variable", "UNRESOLVED", v, want, how)
    if not v:
        return _verdict("dt_variable", "PASS", v, want, f"{how}. Fixed mode still calls get_dt ({BASE}:547-552). "
                        "See fixed_schedule for the exact step sizes.")
    return _verdict("dt_variable", "REFUTED", v, want, (
        f"{how}; PyClaw then takes each dt from the last step's Courant number ({BASE}:531-543), so dt/dx changes "
        f"between steps: the fixed-ratio hypothesis (H7) is not met as stated, and no VERIFIED convergence claim "
        f"rests on this run. Why this is required: {EVIDENCE}, run 2 (dt_variable=True, dt_initial = 0.3 on data "
        f"alternating 1, -1: PyClaw measures Courant number 0, dt/dx*max|u| = 6, and with efix=True max|u| reaches "
        f"1.6e+301 in three steps)"))


def _cfl_bound_verdict(config, want, schedule):
    """H7 with H6 at the data: dt/dx * max|u0| <= cfl_bound <= 1 for a fixed step, exactly."""
    try:
        bound = Fraction(want) if isinstance(want, str) else None
    except (ValueError, ZeroDivisionError):
        bound = None
    vst, variable, vhow = _variable(config)
    dt, dx, data, reasons = _run_values(config)
    if bound is None or not 0 < bound <= 1:
        return _verdict("cfl_bound", "UNRESOLVED", None, want, "the required cfl_bound must be a number in (0, 1]")
    if vst != "ok" or variable:
        why = f"dt_variable: {vhow}" if vst != "ok" else "dt_variable is true: no fixed dt/dx to bound"
        return _verdict("cfl_bound", "UNRESOLVED", None, want, why)
    if reasons:
        return _verdict("cfl_bound", "UNRESOLVED", None, want, "; ".join(reasons))
    r = H.fixed_ratio(dt, dx, data["max_abs"], bound)
    arithmetic = (f"dt_initial/dx * max|u0| = ({dt})/({dx}) * {data['max_abs']} = {r['courant']} "
                  f"{'<=' if r['holds'] else '>'} {bound}")
    if schedule["verdict"] != "PASS":
        return _verdict("cfl_bound", "UNRESOLVED", str(r["courant"]), want,
                        f"Nominal only. {arithmetic}. The run may use a different ratio. See fixed_schedule.")
    note = arithmetic + " (fixed dt = dt_initial, Riemann data, f'(u) = u)."
    if r["holds"]:
        note += (" Given H2 and H5 at this ratio, the maximum principle keeps max|u| <= max|u0| at every step "
                 "(induction argued in physverify/solvers/hypotheses.py).")
    return _verdict("cfl_bound", "PASS" if r["holds"] else "REFUTED", str(r["courant"]), want, note)


def _per_step_line():
    return _verdict("per_step_monotone", "OPEN", None, None, (
        f"dt_variable=True. Not shown: each step monotone at its own ratio. PyClaw accepts a step when its measured "
        f"Courant number, max over interfaces of dt/dx*|s| with s = (uL + uR)/2, is at most cfl_max "
        f"({BASE}:524-529), and that does not bound dt/dx*max|u| (see cfl_monitor; {EVIDENCE}, run 2). Either way "
        f"no VERIFIED convergence: the fixed-ratio hypothesis fails (see dt_variable)"))


def _end_time(config):
    """(T, reason): tfinal from the setup, the end time when the Controller's output_style is 1, its default in
    upstream controller.py (not vendored, so assumed rather than read)."""
    st, t, how = _effective(config, "tfinal")
    if st != "ok" or _exact(t) is None or _exact(t) <= 0:
        return None, f"tfinal: {how}"
    sst, style, show = _effective(config, "output_style")
    if sst != "ok" or _exact(style) != 1:
        # Keep the fixed schedule's diagnostic for the two literals that used to look like style 1.
        if sst == "ok" and (style is None or style is True):
            return None, f"output_style = {style!r} is not a schedule parameter"
        return None, f"output_style: {show}: only the default style 1 (end time tfinal) is read"
    return _exact(t), None


def _bc_name(config, side):
    st, v, _how = _effective(config, side)
    bc = pyclaw_defaults()["bc"]
    num = v if isinstance(v, int) and not isinstance(v, bool) else bc.get(_dotted_tail(v, "BC"))
    return {n: k for k, n in bc.items()}.get(num) if st == "ok" else None


def _h11_premises(config) -> list:
    """What the certificate's three-point update needs and the setup does not give (empty when all hold):
    extrapolation at both ends, PyClaw's ClawSolver1D at order 1 with the Python kernel and burgers_1D_py, no
    before_step, no source step, no capacity index, a fixed dt."""
    reasons = [f"{side} = {_bc_name(config, side)}: only extrap is the whole line cut short"
               for side in ("bc_lower", "bc_upper") if _bc_name(config, side) != "extrap"]
    st, cls, how = _effective(config, "solver")
    reasons += [] if st == "ok" and isinstance(cls, dict) and cls["name"].startswith("clawpack.") and \
        cls["name"].endswith(".ClawSolver1D") else [f"solver: {how}; the certificate is for PyClaw's ClawSolver1D"]
    for field, want in (("order", 1), ("kernel_language", "Python"), ("before_step", None), ("step_source", None),
                        ("index_capa", -1)):
        st, v, how = _effective(config, field)
        reasons += [] if st == "ok" and v == want and not isinstance(v, bool) else \
            [f"{field}: {v!r} ({how}); the certificate needs {want!r}, a plain three-point update"]
    st, rs, _how = _effective(config, "riemann_solver")
    reasons += [] if st == "ok" and _riemann_name(rs) == "burgers_1D_py" else ["the Riemann solver is not burgers_1D_py"]
    vst, variable, vhow = _variable(config)
    return reasons + ([] if vst == "ok" and not variable else [f"dt_variable: {vhow}; the step count needs a fixed dt"])


def _outputs(config):
    """(K, reason): the Controller's num_output_times, as set in the setup or its default 10 (upstream
    controller.py, not vendored: assumed rather than read)."""
    st, k, how = _effective(config, "num_output_times")
    if st == "ok" and k is None:
        return None, "num_output_times = None is not a schedule parameter"
    if st != "ok" or isinstance(k, bool) or not isinstance(k, int) or k < 1:
        return None, f"num_output_times: {how}"
    return k, None


def _fixed_schedule(config):
    """H7 in fixed mode, assuming Controller.run starts at zero with dt_initial and K equal intervals.
    In exact arithmetic int((m*dt + 1e-10)/dt) = m for dt > 1e-10 (pyclaw/solver.py:590-594).
    Induct on accepted steps. Before any nonfinal step of an interval, tend - t - dt >= dt and
    t <= (N-2)*dt. Thus eps*(N-2) <= 1 rules out the strict get_dt test, even at equality.
    On each final step (the only case if m = 1), resetting dt to tend - t leaves dt unchanged.
    The fixed clock therefore advances by dt until termination, including across output targets."""
    dt, dx, _, reasons = _run_values(config, need_data=False)
    (t_end, why), (k, kwhy) = _end_time(config), _outputs(config)
    reasons += [w for w in (why, kwhy) if w]
    if not reasons:
        steps = H.step_count(t_end, dt)
        if steps is None or steps % k:
            reasons.append(f"T/dt = ({t_end})/({dt}) = {t_end / dt} is not a positive integer that the {k} "
                           "output intervals split evenly")
        elif dt <= Fraction(1, 10**10):
            reasons.append(f"dt = {dt}. The step count requires dt > 1e-10 ({BASE}:590-594)")
        elif steps // k >= 2 and Fraction(1, 10**14) * (steps - 2) > 1:
            reasons.append(f"N = {steps}, N/K = {steps // k}. 1e-14*(N-2) > 1 allows get_dt to stretch a step "
                           f"before the target ({BASE}:547-552)")
    if reasons:
        return _verdict("fixed_schedule", "UNRESOLVED", None, None, "; ".join(reasons))
    return _verdict("fixed_schedule", "PASS", {"steps": steps, "outputs": k, "T": str(t_end)}, None,
                    f"Assuming Controller.run from t0 = 0, style 1, {k} intervals of {steps // k} steps at "
                    f"dt_initial = {dt}, dx = {dx}. Exact schedule only, without binary64 rounding or a "
                    "guarantee of completion.")


def _bc_certificate(config, schedule):
    """H11 needs the fixed schedule and, independently, the three-point update and enough constant cells."""
    reasons = _h11_premises(config)
    dt, _, data, more = _run_values(config)
    reasons += more
    if schedule is not None and schedule["verdict"] != "PASS" and not more:
        reasons.append(schedule["note"])
    if reasons:
        return _verdict("bc_certificate", "NOT_CERTIFIED", None, None, "H11 not certified: " + "; ".join(reasons))
    info = schedule["value"]
    steps, k, t_end = info["steps"], info["outputs"], info["T"]
    g = config["grid"]["value"]
    left, right = H.riemann_constant_cells(g["lower"], g["upper"], g["num_cells"], data["x0"])
    c = H.dependence_certificate(steps, left, right, data["left"] == data["right"])
    return _verdict("bc_certificate", "CERTIFIED" if c["certified"] else "NOT_CERTIFIED",
                    {k: c[k] for k in ("steps", "left", "right")}, None, (
        f"H11 {'certified' if c['certified'] else 'not certified'}: {c['why']} (N = T/dt, T = {t_end}, dt = {dt}, {k} output intervals of {steps // k} steps; "
        f"x0 = {data['x0']} on [{g['lower']}, {g['upper']}] with "
        f"{g['num_cells']} cells). Rests on: the three-point update ({CLASSIC}:342-344), extrapolation ghosts "
        f"({BASE}:458-460, 499-501), zero fluctuations at equal states and no entropy fix there ({BURGERS}:46-52, "
        f"55-58); so the interior values equal the whole-line run's bit for bit (physverify/solvers/hypotheses.py). "
        f"Assumed, not read: the run goes through Controller.run (output_style 1, t0 = 0; controller.py is not "
        f"vendored), and cell centres lie inside their cells. Both runs use the same exact schedule."))


H10_REDUCTION = "research/milestone-burgers/H10_REDUCTION.md"
H10_LABEL = "hypothesis wording as cited in [S]; [CM] Theorem 1 (read on page images) has the convergence part, not the rate"
H10_CITED = (
    '[S] Theorem 2.1, as quoted in research/milestone-burgers/CONVERGENCE_SCOPE.md lines 40-43: "The approximate '
    'solution generated by a monotone, conservative, and consistent numerical scheme (2.3) with a Lipschitz '
    'continuous numerical flux converges in L∞([0,T], L1(R)) to the entropy solution of (CL) for any initial '
    'condition in L1 ∩ L∞(R). In addition, if the initial condition has bounded variation, ‖u_Δx(·,t) − u(·,t)‖ ≤ '
    'C_T √Δx for all 0 ≤ t ≤ T."; scheme (2.3) takes "the initial data projected to cell averages" (lines 53-54)')
H10_L1_ARGUED = (
    "u0 is not in L1(R); H11's `bc_certificate` shows the run equals the whole-line run for N steps, and with fixed "
    "λ the numerical domain of dependence is finite, so the run equals the run from a compactly supported "
    "(L1 ∩ L∞ ∩ BV) modification of u0 — our argument, not a cited step")
H10_CELL_ARGUED = ("an O(Δx) L1 change of the discrete data; L1 contraction of a monotone conservative scheme keeps "
                   "it O(Δx) for all steps — our argument, not a check")


def _h10_l1(config, data, g, bc) -> dict:
    """H10's L1 part. u0 = 0: PASS. Otherwise u0 is not in L1(R): UNRESOLVED unless H11's certificate `bc` is
    CERTIFIED, N = T/dt is resolved and (for a jump, a != b) both dependence cones of H10_REDUCTION around x0 stay in
    the window; then PASS with the argued note, which cites that file and both widths."""
    a, b, x0 = data["left"], data["right"], data["x0"]
    if a == 0 and b == 0:
        return {"verdict": "PASS", "value": "u0 = 0", "note": "u0 = 0 is in L1(R)", "argued": []}
    out = lambda why: {"verdict": "UNRESOLVED", "value": "not in L1(R)", "argued": [],
                       "note": f"u0 is not in L1(R) and {why}, so the reduction of {H10_REDUCTION} does not apply"}
    if bc["verdict"] != "CERTIFIED":
        return out(f"H11's bc_certificate is {bc['verdict']}")
    dt, dx, _data, reasons = _run_values(config)
    t_end, why = _end_time(config)
    steps = None if why or reasons else H.step_count(t_end, dt)
    if steps is None:
        return out("N = T/dt is not resolved: " + "; ".join(reasons + [why or f"T/dt = {t_end}/{dt}"]))
    c = H.dependence_cones(x0, t_end, steps, dx, data["max_abs"], g["lower"], g["upper"])
    widths = (f"PDE cone max|f'(u)| * T = {data['max_abs']} * {t_end} = {c['pde']} (f'(u) = u on [min u0, max u0]), "
              f"scheme cone N * dx = {steps} * {dx} = {c['scheme']} (= T/λ), on each side of x0 = {x0}, in the "
              f"window [{g['lower']}, {g['upper']}] where bc_certificate holds")
    left = [name for name in ("pde", "scheme") if not c[f"{name}_inside"]]
    if a != b and left:
        return out(f"the {' and the '.join(left)} cone leaves the window: {widths}")
    note = f"{H10_L1_ARGUED} ({H10_REDUCTION}; {widths}" + \
        ("; constant data: no jump, so the cones constrain nothing)" if a == b else ")")
    return {"verdict": "PASS", "value": "not in L1(R), argued", "note": note, "cones": c,
            "argued": [{"short": "u0 not in L1(R), reduced to compact support by H11 and finite dependence cones",
                        "note": note, "source": H10_REDUCTION}]}


def _h10_cells(data, g) -> dict:
    """H10's cell-average part, on the faces lower + k*dx (hypotheses.cell_place): x0 on a face or outside the
    window, PASS (exact); inside a cell off its centre, PASS with the argued note and the cell; within
    1e-12 * max(1, |x0|) of the centre of cell k (the one float threshold), PASS with the argued note too: the run
    may give cell k either state, and either way the data differ from the cell averages in cell k alone, by at most
    |a - b| * (1/2 + gap/dx) * dx in L1 (gap = |x0 - centre|, returned as `gap`). Both argued cases carry the first-order tag.
    UNRESOLVED only if that threshold reaches dx/2, where x0 need not lie in cell k."""
    a, b, x0, n = data["left"], data["right"], data["x0"], g["num_cells"]
    dx = (g["upper"] - g["lower"]) / n
    if a == b:
        return {"verdict": "PASS", "value": {"cells": "constant"}, "argued": [],
                "note": "constant data: every cell average is the value the run sets, exactly"}
    p = H.cell_place(g["lower"], g["upper"], n, x0, Fraction(1, 10 ** 12) * max(1, abs(x0)))
    k, where, gap = p["cell"], p["where"], p["gap"]
    if where == "centre" and 2 * gap >= dx:
        return {"verdict": "UNRESOLVED", "value": {"cells": where, "cell": k}, "argued": [], "note": (
            f"x0 = {x0} is within 1e-12 * max(1, |x0|) of the centre of cell {k}, but its distance {gap} is at "
            f"least dx/2 = {dx / 2}, so x0 need not lie in cell {k} and one cell does not bound the change")}
    if where == "centre":
        bound = abs(a - b) * (Fraction(1, 2) + gap / dx) * dx
        tag = f"argued step not valid at this order (x0 at the centre of cell {k})"
        note = (f"x0 = {x0} is within 1e-12 * max(1, |x0|) of the centre of cell {k} of {n} (distance gap = {gap}): "
                f"the run may give that cell either state (float rounding is not modelled), and either way the "
                f"data differ from the cell averages in cell {k} alone; {H10_CELL_ARGUED} (L1 change at most "
                f"|a - b| * (1/2 + gap/dx) * dx = {abs(a - b)} * (1/2 + ({gap})/({dx})) * {dx} = {bound}). Convergence "
                f"and the √Δx rate survive this O(Δx) change, a first-order rate does not: {tag}")
        return {"verdict": "PASS", "value": {"cells": where, "cell": k, "bound": str(bound)}, "gap": gap, "note": note,
                "argued": [{"short": f"x0 at the centre of cell {k}, an O(Δx) L1 change of the cell averages",
                            "note": note, "order_1": tag}]}
    if where in ("face", "outside"):
        return {"verdict": "PASS", "value": {"cells": where}, "argued": [], "note": (
            f"x0 = {x0} {'is on a face' if where == 'face' else 'lies outside the window'} of the grid of {n} cells "
            f"on [{g['lower']}, {g['upper']}]: every cell lies wholly on one side of x0, so the values the run sets "
            f"are the exact cell averages; every centre is at least dx/2 = {dx / 2} from x0, so rounding the "
            f"centres cannot carry a cell across x0 (assumed: float rounding is not modelled)")}
    share = p["share"]
    got = "left" if g["lower"] + (k + Fraction(1, 2)) * dx < x0 else "right"
    tag = f"argued step not valid at this order (x0 inside cell {k})"
    note = (f"x0 = {x0} lies inside cell {k} of {n}, off its centre: the run sets that cell to the {got} state, "
            f"while its average puts a share {share} of the cell on the other side; {H10_CELL_ARGUED} (L1 change "
            f"|a - b| * share * dx = {abs(a - b)} * {share} * {dx} = {abs(a - b) * share * dx}). Convergence and "
            f"the √Δx rate survive this O(Δx) change, a first-order rate does not: {tag}")
    return {"verdict": "PASS", "value": {"cells": where, "cell": k, "share": str(share)}, "note": note,
            "argued": [{"short": f"x0 inside cell {k}, an O(Δx) L1 change of the cell averages", "note": note,
                        "order_1": tag}]}


def _data_class(config, bc) -> dict:
    """H10, the class of the initial data, decided exactly on literal Riemann data u0 = a for x <= x0, b for x > x0
    (`bc` is H11's bc_certificate line). L∞: max(|a|, |b|), PASS. BV: TV(u0) = |a - b|, PASS. L1 (`_h10_l1`) and
    the cell averages (`_h10_cells`; x0 inside a cell or at its centre is an argued O(Δx) L1 change, tagged not
    valid for a first-order rate): PASS, PASS with an argued note, or UNRESOLVED; never REFUTED. Periodic
    boundaries, a boundary, data or a grid not read: UNRESOLVED. The line carries `argued`, a list of the argued steps. H10:
    hypothesis wording as cited in [S]; [CM] Theorem 1 (read on page images) has the convergence part, not the rate (H10_CITED)."""
    want = "u0 in L1 ∩ L∞(R) for convergence, also BV for the √Δx rate, projected to cell averages ([S] Theorem 2.1)"
    tail = f"{H10_LABEL}. {H10_CITED}"
    unset = {"status": "unset"}
    q, gr = config.get("q0", unset), config.get("grid", unset)
    ends = (_bc_name(config, "bc_lower"), _bc_name(config, "bc_upper"))
    why = "a periodic boundary: the data live on a torus, outside R" if "periodic" in ends else \
        "a boundary condition not read as a named PyClaw BC (it may be periodic)" if None in ends else \
        f"initial data: {q.get('why', 'not read')}; only literal Riemann data are read" if q["status"] != "set" else \
        f"grid: {gr.get('why', 'not read')}" if gr["status"] != "set" else None
    if why:
        return {**_verdict("data_class", "UNRESOLVED", None, want, f"H10 unresolved: {why}. {tail}"), "argued": []}
    data, g = q["value"], gr["value"]
    l1, cells = _h10_l1(config, data, g, bc), _h10_cells(data, g)
    tv = abs(data["left"] - data["right"])
    verdict = "UNRESOLVED" if "UNRESOLVED" in (l1["verdict"], cells["verdict"]) else "PASS"
    value = {"Linf": str(data["max_abs"]), "TV": str(tv), "L1": l1["value"], **cells["value"]}
    if "cones" in l1:
        value["cones"] = {k: str(l1["cones"][k]) for k in ("pde", "scheme")}
    note = (f"H10 {'unresolved' if verdict == 'UNRESOLVED' else 'holds'}: L∞: max(|a|, |b|) = {data['max_abs']}, "
            f"finite [PASS]; BV: TV(u0) = |a - b| = {tv} [PASS]; L1: [{l1['verdict']}] {l1['note']}; cell averages: "
            f"[{cells['verdict']}] {cells['note']}. {tail}")
    return {**_verdict("data_class", verdict, value, want, note), "argued": l1["argued"] + cells["argued"]}


JUMP_NOTE = "research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md"
JUMP_BOUND = f"our bound for one jump (Statement N, {JUMP_NOTE})"
# What the bound rests on; `entropy_label` adds what the exact solution rests on
JUMP_PROOF = ("Proved in Lean, in real arithmetic: the bound for PyClaw's step as we transcribed it, for steps with a Courant number "
              "of at most 1 (accepted steps, if cfl_max <= 1), with the jump anywhere in its cell. Read and tested, not proved: the "
              "transcription matches PyClaw's source (5,120 exact cases, 0 differences, on a stand-in for NumPy arrays)")
ENTROPY_DIR = "research/milestone-burgers"
ENTROPY_THEOREM = "jumpSolution_shift_isEntropySolution"
JUMP_TIME_THEOREM = "pyclaw_jump_bound_near_at"
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def _clean_record(stem: str, theorem: str, root: Path) -> bool:
    """Whether <stem>.check.json in ENTROPY_DIR records a clean Lean run of `theorem` in <stem>.lean: every file exit 0, no
    axiom but the standard three, and the same Lean sources, toolchain and Mathlib pin as now. The record says what a run
    printed; the check_*.py beside it repeats that run."""
    path = root / ENTROPY_DIR / f"{stem}.check.json"
    if not path.is_file():
        return False
    rec, now = json.loads(path.read_text()), lambda p: p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()
    return (f"BurgersGodunov.{theorem}" in rec["runs"].get(f"{stem}.lean", {}).get("axioms", {})
            and set(rec["runs"]) == set(rec["sources"])
            and all(r["exit"] == 0 and set(ax.strip("[]").split(", ")) <= STANDARD_AXIOMS
                    for r in rec["runs"].values() for ax in r["axioms"].values() or [""])
            and all(now(root / ENTROPY_DIR / name) == sha for name, sha in rec["sources"].items())
            and rec["toolchain"] == (root / "lean/lean-toolchain").read_text().strip()
            and rec["lake_manifest_sha256"] == now(root / "lean/lake-manifest.json"))


def entropy_theorem(root: Path = Path(__file__).resolve().parents[2]) -> bool:
    """Whether the fan and the shock are recorded as proved entropy solutions (ENTROPY_THEOREM)."""
    return _clean_record("EntropySolution", ENTROPY_THEOREM, root)


def jump_time_theorem(root: Path = Path(__file__).resolve().parents[2]) -> bool:
    """Whether the bound against the exact solution at T itself is recorded as proved (JUMP_TIME_THEOREM)."""
    return _clean_record("JumpTime", JUMP_TIME_THEOREM, root)


def jump_time_label() -> str:
    """What carries the bound from the sum of the accepted steps to the requested time T, or that nothing does."""
    if not jump_time_theorem():
        return (f"The record {ENTROPY_DIR}/JumpTime.check.json does not match: it is not of a clean Lean run of {JUMP_TIME_THEOREM} on "
                "the current sources. So nothing here carries the bound from the sum of the accepted steps to a later T")
    return (f"Proved in Lean ({JUMP_TIME_THEOREM}, {ENTROPY_DIR}/JumpTime.lean): the bound against the exact solution at the requested "
            "time T, for a sum of accepted steps below, at or above T, with the term |a-b| M |T - tau|")


def entropy_label(which: str) -> str:
    """What is proved and what is cited about the exact solution, for which = "fan", "shock" or "fan and the shock"."""
    one = which in ("fan", "shock")
    if not entropy_theorem():
        return (f"Cited, not proved: the {which} {'is the entropy solution' if one else 'are the entropy solutions'} of Burgers' "
                "equation with these initial data (Kruzkov 1970)")
    return (f"Proved in Lean ({ENTROPY_THEOREM}, {ENTROPY_DIR}/EntropySolution.lean): the {which} "
            f"{'is an entropy solution' if one else 'are entropy solutions'} of Burgers' equation with these initial data, in the sense of "
            f"Kruzkov (1970), on the whole line. Cited, not proved: {'it' if one else 'each'} is the only one (Kruzkov 1970)")


def jump_labels() -> str:
    """What the bound rests on, for a fan and a shock together: research/milestone-burgers/end_to_end.py."""
    return f"{JUMP_PROOF}. {jump_time_label()}. {entropy_label('fan and the shock')}"


def same_run_without_fix(config) -> bool:
    """Whether the Riemann data are read and have one sign (a, b >= 0 or a, b <= 0). Then a Burgers run under
    Statement N's settings never has l < 0 < r at an interface, the one place where efix acts, so the runs with and
    without it are the same in exact arithmetic (JUMP_NOTE, argued)."""
    q = config.get("q0", {"status": "unset"})
    return q["status"] == "set" and q["value"]["left"] * q["value"]["right"] >= 0


def jump_bound(a, b, tau, dx, gap=Fraction(0), T=None) -> Fraction:
    """A rational upper bound on the L1 distance, on the window, between the state the run returns at tau, the exact sum of
    its accepted steps, and the exact solution. Fixed and variable steps alike; M = max(|a|, |b|). Two cases:
    - T given (the run reached T, `jump_route`): the exact solution at T, by JUMP_TIME_THEOREM.
      B >= |a-b| * (sqrt(M * tau * dx) + 3/2 * dx + gap + M * |T - tau|);
    - T None (the run stopped early, or that theorem's record does not match): the exact solution at tau, by Statement N.
      B >= |a-b| * (sqrt(M * tau * dx) + 3/2 * dx + gap). The claim ends at tau, so nothing is added for the time after it.
    The root is rounded up to a multiple of 1e-20; every other term is exact."""
    scale, M = 10 ** 20, max(abs(a), abs(b))
    n = math.ceil(M * tau * dx * scale ** 2)
    root = Fraction(math.isqrt(n - 1) + 1 if n else 0, scale)
    return abs(a - b) * (root + Fraction(3, 2) * dx + gap + (0 if T is None else M * abs(T - tau)))


def l1_error(cells, lower, dx, a, b, x0, t):
    """The L1 distance on the grid between the cell values and the entropy solution of a | b at x0 at time t > 0, exact in Fractions:
    the sum over the cells [lower + k dx, lower + (k+1) dx] of the integral of |cell - exact|, the left side of `pyclaw_jump_bound`
    (research/milestone-burgers/JumpRun.lean). The shock and the fan are those of its `jumpSolution`."""
    if a > b:
        s = x0 + (a + b) / 2 * t
        marks, exact = [s], lambda x, mid: a if mid < s else b
    else:
        lo, hi = x0 + a * t, x0 + b * t
        marks, exact = [lo, hi], lambda x, mid: a if mid < lo else b if mid > hi else (x - x0) / t
    total = Fraction(0)
    for k, u in enumerate(cells):
        l, r = lower + k * dx, lower + (k + 1) * dx
        points = [l, *sorted(m for m in marks if l < m < r), r]
        for p, q in zip(points, points[1:]):
            e, f = exact(p, (p + q) / 2) - u, exact(q, (p + q) / 2) - u          # linear between p and q
            total += (q - p) * (abs(e + f) / 2 if e * f >= 0 else (e * e + f * f) / (2 * abs(e - f)))
    return total


def rounded(x: Fraction, digits: int = 4, mode=decimal.ROUND_CEILING) -> str:
    """x to `digits` significant decimal digits: never below x, or with ROUND_FLOOR never above."""
    with decimal.localcontext(prec=digits, rounding=mode):
        return str(decimal.Decimal(x.numerator) / decimal.Decimal(x.denominator))


def _fixed_steps(p) -> tuple:
    """([dt_n], clock) of PyClaw's run with dt_variable=False when no step is rejected (a rejection raises), in binary64 as
    evolve_to_time and get_dt compute them (pyclaw/solver.py): the settings alone decide them. The clock is
    tstart + (n+1)*dt in each output interval, and a dt clipped at an output is kept for the next interval."""
    import numpy
    dts, t, dt = [], 0.0, p["dt_initial"]
    for end in map(float, numpy.linspace(0.0, float(p["t_end"]), p["outputs"] + 1)[1:]):
        start = t
        for n in range(int((end - start + 1e-10) / dt) if end > start else 0):
            if t + dt > end or end - t - dt < 1.e-14 * t:
                dt = end - t
            dts.append(dt)
            t = start + (n + 1) * dt
            if t >= end:
                break
    return dts, t


def _accepted_steps(p, log) -> tuple:
    """([(dt_n, s_n)], dx, reasons): the log as Fractions, and why it is not an unbroken run of accepted steps from t = 0
    on this grid. Variable step: PyClaw's clock is the binary64 sum t = t + dt from 0.0 over the accepted steps, so that
    sum of the logged dt_n must be the clock PyClaw returned, exactly: a step left out or put in shows unless it leaves
    that sum unchanged. Fixed step: the logged dt_n and the clock must be those of `_fixed_steps`. dx must be the binary64
    cell width of the setup's grid."""
    steps, dx = [(Fraction(d), Fraction(s)) for d, s in log["steps"]], Fraction(log["dx"])
    reasons, clock = [], 0.0
    if dx != Fraction((float(p["upper"]) - float(p["lower"])) / p["num_cells"]):
        reasons.append(f"the log is for cells of width {float(dx)!r}, not for the setup's grid")
    for n, (d, _) in enumerate(steps):
        if d < 0 or Fraction(float(d)) != d:
            return steps, dx, [*reasons, f"accepted step n = {n} has dt_n = {d}, not a binary64 number >= 0"]
        clock += float(d)
    if not p["dt_variable"]:
        dts, clock = _fixed_steps(p)
        if dts != [d for d, _ in steps]:
            reasons.append("the logged steps are not the ones PyClaw takes with this fixed dt")
    if log.get("accepted") != len(steps) or log.get("clock") != clock:
        reasons.append(f"the log is not an unbroken run of accepted steps from t = 0: its {len(steps)} steps lead to t = {clock!r}, "
                       f"PyClaw reports {log.get('accepted')} accepted steps and t = {log.get('clock')!r}")
    return steps, dx, reasons


def jump_route(config, log, why="") -> dict:
    """Our bound for one jump, variable or fixed step: does Statement N of JUMP_NOTE bound the L1 error of this run of a | b?
    `log` is the step log of the H7v row (convergence.py; `why` is that row's reason). HOLDS only if each condition does,
    decided in Fraction arithmetic; else REFUSED, with the reasons. (S) Godunov for Burgers: the settings of
    pyclaw_step.step_log_params, efix=True or data of one sign (`same_run_without_fix`), cfl_max <= 1. (D) a jump with a
    whole cell on each side. (E) a <= 0 or b >= 0. (A) an unbroken log from t = 0 with dt_n >= 0 and dt_n/dx * max|u^n| <= 1
    at every step. a = b: the bound is 0, and (D) and (E) are not needed. The caller decides H1-H5, H8 and H9, and that
    the flux is Godunov's.
    `tau` is the exact sum of the logged dt_n; PyClaw's float clock decides nothing here. `reached_T` says whether the bound
    covers the requested time T: tau >= T, or tau below T by at most T/10^9 (`_beside`) if something carries the bound from
    tau to T: JUMP_TIME_THEOREM with a record that matches (`jump_time_theorem`), or a = b, where the exact solution does not
    change in time. The theorem holds for any tau; the tolerance is our choice, and its cost M |T - tau| is in the bound.
    `covered_to` is T if reached_T and tau if not. `bound_at` is the time of the exact solution in the bound: T if reached_T
    and the bound is carried there, else tau. When it HOLDS, `numbers` also has the measured error of the run's last cells,
    always at tau (`_measured_error`), or why there is none; it decides nothing."""
    from . import pyclaw_step
    p, reasons = pyclaw_step.step_log_params(config)
    refused = lambda why: {"by": JUMP_BOUND, "verdict": "REFUSED", "reasons": why, "argued": []}
    if reasons:
        return refused(reasons)
    if not log or not log["steps"]:
        return refused(["no accepted step logged" + (why and f" ({why.rstrip('.')})")])
    data, g, T = config["q0"]["value"], config["grid"]["value"], p["t_end"]
    a, b = data["left"], data["right"]
    steps, dx, broken = _accepted_steps(p, log)
    need = lambda ok, why: None if ok else reasons.append(why)
    need(p["efix"] or same_run_without_fix(config), "efix=False: the flux is not Godunov's")
    need(Fraction(p["cfl_max"]) <= 1, f"cfl_max = {p['cfl_max']} > 1")
    need(a == b or 0 not in H.riemann_constant_cells(g["lower"], g["upper"], g["num_cells"], data["x0"]),
         f"there is not a whole cell on each side of the jump at x0 = {data['x0']}")
    need(not a > 0 > b, f"a = {a} > 0 > b = {b}: a > 0 > b is outside our statement. This is a limit of our proof, not a "
                        "finding against the run")
    cells = _h10_cells(data, g)
    need(cells["verdict"] == "PASS", f"H10: {cells['note']}")
    reasons += broken
    cfl = H.per_step_cfl(steps, dx, Fraction(1), Fraction(2))       # c_n <= 1; the second bound never decides
    w = cfl["witness"]
    need(cfl["holds"], w and f"CFL: dt_n/dx * max|u^n| = {w['c']} (about {float(w['c']):.6g}) > 1 at accepted step n = {w['n']}")
    tau = sum(d for d, _ in steps)
    numbers = {"N": len(steps), "max_c": str(cfl["max_c"]), "sum_dt_minus_T": str(tau - T)}
    if reasons:
        return {**refused(reasons), "numbers": numbers}
    gap = cells.get("gap", Fraction(0))
    carried = a == b or jump_time_theorem()
    reached = tau >= T or carried and _beside(tau, T)
    at = T if reached and carried else tau
    bound = jump_bound(a, b, tau, dx, gap, T if reached and carried else None)
    numbers.update(bound=str(bound), bound_printed=rounded(bound), M=str(data["max_abs"]), dx=str(dx), gap=str(gap))
    measured = _measured_error(data, g, log, tau, dx, tau >= T or _beside(tau, T))
    numbers.update(measured)
    argued = []
    if a == b:
        argued.append(f"a = b = {a}: a constant stays constant under the scheme and is the exact solution, so the bound is 0")
    if not p["efix"]:
        argued.append(f"efix=False: a = {a} and b = {b} have one sign, so no interface has l < 0 < r and the run is the one with "
                      "efix=True, step for step, in exact arithmetic")
    return {"by": JUMP_BOUND, "verdict": "HOLDS", "reasons": [], "argued": argued, "tau": str(tau), "reached_T": reached,
            "covered_to": str(T if reached else tau), "bound_at": str(at), "numbers": numbers,
            "text": _jump_text(p, data, log, tau, reached, carried, bound, gap, cfl["max_c"], measured)}


def _beside(tau, T) -> bool:
    """Whether the accepted steps add up to T but for rounding: their sum is within T/10^9 of it. The one tolerance on the
    time reached, and our choice."""
    return abs(tau - T) <= T / 10 ** 9


def _measured_error(data, g, log, tau, dx, ended) -> dict:
    """A measurement on one run, which decides nothing: `l1_error` of the cells the run ended with (log["final"], the
    float.hex() of each double; a cell -0.0 is recorded as 0.0) at tau, on the cells of the bound, whose width dx is the
    run's double. `error_exact_dx_change` is the exact change of that number when the cells have the setup's width
    (upper - lower)/N instead. `error_omitted` says why there is no number. `ended`: the run came to T, or beside it by
    rounding, by the exact sum of its steps. The log's own `complete` asks for PyClaw's clock to equal every output time to the last bit, which a
    fixed-step run can miss without stopping early."""
    final, n = log.get("final"), g["num_cells"]
    if not final or len(final) != n:
        return {"error_omitted": f"the log has {len(final or [])} final cells, not {n}"}
    if not ended:
        return {"error_omitted": "the run is incomplete, it stopped before T"}
    cells, lower = [Fraction(float.fromhex(h)) for h in final], Fraction(g["lower"])
    at = lambda width: l1_error(cells, lower, width, data["left"], data["right"], data["x0"], tau)
    error = at(dx)
    return {"error": str(error), "error_printed": rounded(error), "error_exact_dx_change": str(at((g["upper"] - lower) / n) - error),
            "final_sha256": hashlib.sha256("".join(h + "\n" for h in final).encode()).hexdigest()}


def _jump_text(p, data, log, tau, reached, carried, bound, gap, top, measured) -> str:
    """jump_route's report of a covered run: the one place where it is worded. The text names T as the time covered only when
    `reached` (route["reached_T"]), which also gives the exit code. The bound is at T if also `carried`, else at tau."""
    a, b, T = data["left"], data["right"], p["t_end"]
    off, beside = tau - T, _beside(tau, T)
    sign, size = "+" if off > 0 else "-", rounded(abs(off), 2, decimal.ROUND_FLOOR if off > 0 else decimal.ROUND_CEILING) if off else ""
    total = f"T {sign} {size}" if off else "T"         # tau in words, when it is beside T or above it
    until = f"{T}" if reached else f"{T} - {size}" if beside else rounded(tau, 6, decimal.ROUND_FLOOR)
    head = f"COVERED up to t = {until}" + ("" if reached else f", short of the requested T = {T},")
    window = f"on the window [{p['lower']}, {p['upper']}]"
    if a == b:
        said = [f"{head} by an argument for constant data", f"The data are the constant {a}, which stays constant under the scheme "
                f"and is the exact solution, so at every t <= {until} the scheme's L1 error {window} is 0. Argued, not proved in Lean"]
    else:
        tail = (f", rounded up, with a = {a}, b = {b}, M = max(|a|, |b|) = {data['max_abs']}, dx = {float(Fraction(log['dx'])):.6g}" +
                (f", gap = {rounded(gap)} (x0 is that far from a cell centre)" if gap else ""))
        terms = f"sqrt(M tau dx) + 1.5 dx{' + gap' if gap else ''}"
        if reached and carried:
            said = [f"{head} by {JUMP_BOUND}, taken at T itself", "The state the scheme returns after the accepted steps, which add up to "
                    f"tau = {total}, is at L1 distance at most {rounded(bound)} {window} from the exact solution at the requested time T = {T}. "
                    f"That is |a-b| ({terms} + M |T - tau|){tail}. The same number bounds the scheme's error at every earlier time"]
        else:
            said = [f"{head} by {JUMP_BOUND}", f"At every t <= {until}, the scheme's L1 error {window} is at most {rounded(bound)}. "
                    f"That is |a-b| ({terms}) at tau, the sum of the accepted steps{tail}"]
    said += ["This is a bound for the scheme in exact arithmetic with this run's accepted steps, not a measurement of the floating-point run"]
    if "error" in measured:
        change = Fraction(measured["error_exact_dx_change"])
        apart = ("The bound is against the exact solution at T, not at tau; it is no smaller than our bound at tau, so the two numbers "
                 "can be compared. " if a != b and reached and carried and off else "")
        said += [f"Measured on this floating-point run: its last cells are at L1 distance {measured['error_printed']} (rounded up) from the exact "
                 f"{'constant' if a == b else 'shock' if a > b else 'fan'}, at tau, the sum of the accepted steps, and on the same cells as the bound. "
                 f"{apart}We computed the distance exactly in rationals from the run's doubles, so it includes the run's rounding" +
                 (f" (the cells have the run's dx, a double; with dx = (upper - lower)/N exactly it changes by about {float(change):.1g})" if change else "")]
        if Fraction(measured["error"]) > bound:
            said += ["The measured distance is ABOVE the bound. The bound is for exact arithmetic, so rounding in the run could do this; so could "
                     "a mistake in what we read or trust"]
        said += ["The measurement is about this one run, is not a theorem and decides nothing. It trusts that the run is PyClaw's: the vendored "
                 "PyClaw code ran with our stand-ins for clawpack.riemann.static, the clawpack.pyclaw package, the patch, the solution, the "
                 "Controller, util.add_parent_doc, importlib.reload and inspect, and we set the initial cells" +
                 ("" if a == b else ". The exact solution's formula is the one in the Lean statement (jumpSolution)"),
                 "The claim gives no accuracy to compare them with, so we print both numbers and judge neither"]
    else:
        said += [f"No measured error is printed, because {measured['error_omitted']}",
                 "The claim gives no accuracy to compare the bound with, so we print the number and do not judge it"]
    said += [] if a == b else [JUMP_PROOF, *([] if carried and not reached else [jump_time_label()]), entropy_label("shock" if a > b else "fan")]
    said += [] if p["efix"] else ["Also argued: efix=False gives the same run as efix=True, as a and b have one sign"]
    said += [f"Checked exactly on this log: dt_n/dx * max|u^n| <= 1 at all {len(log['steps'])} accepted steps (largest about {float(top):.6g})"]
    if off < 0 and reached:
        said += [f"The accepted steps add up to {total}, by rounding. We count a sum below T by at most T/10^9 as T. That tolerance is our "
                 "choice" + ("" if a == b else ": the theorem holds for any sum of steps, and what the difference costs, |a-b| M |T - tau|, is "
                             "already in the bound")]
    elif not reached:
        said += [f"The accepted steps add up to {until}, not to the requested T = {T}. Nothing is claimed after {until}" if beside else
                 f"The run was asked for T = {T} and stopped at {until}. Nothing is claimed after {until}"]
    elif off:
        said += [f"The accepted steps add up to {total}, which is past T" + ("" if a == b else "; what the difference costs, |a-b| M |T - tau|, "
                 "is already in the bound" if carried else "; the bound is taken at that sum and holds at every earlier time, T included")]
    if reached and log["missed_outputs"]:
        said += ["Earlier outputs were not reached on time: " + "; ".join(
            f"output {m['output']} (t = {m['target']!r}) returned at t = {m['returned']!r}" for m in log["missed_outputs"])]
    said += [] if a == b else [f"The same formula, with that grid's dx{' and gap' if gap else ''}, holds for any other run of the same data that "
                               f"meets the same conditions, with the sum of that run's own accepted steps as tau. Those runs were not checked"]
    return ". ".join(said)


def check_config(config: dict, required: dict) -> list:
    """One verdict per required field: PASS, REFUTED (the field and the value with which the cited theorem does not
    cover the run; see `summary`) or UNRESOLVED, with
    PyClaw's default (from the vendored source) for every field the setup leaves unset. Required fields beyond
    the scheme itself (CONVERGENCE_SCOPE.md): `dt_variable: false` (H7, fixed mode, with the derived
    `fixed_schedule` line checking the exact output schedule) and `cfl_bound: c` (H7 with
    H6 at the data: dt/dx * max|u0| <= c <= 1, exactly, for a fixed step). Lines that never count as PASS or
    REFUTED: OPEN `per_step_monotone` (only with dt_variable=True) and `cfl_monitor` (what PyClaw's Courant number
    measures), and the H11 certificate `bc_certificate`, CERTIFIED or NOT_CERTIFIED. Last, H10 `data_class`
    (`_data_class`): PASS, PASS with argued steps (listed in its `argued`), or UNRESOLVED, never REFUTED."""
    req, d = required["required"], pyclaw_defaults()
    schedule = _fixed_schedule(config) if _variable(config)[:2] == ("ok", False) else None
    out = []
    st, cls_v, how = _effective(config, "solver")
    cls = cls_v["name"] if isinstance(cls_v, dict) else None
    if st != "ok" or cls is None:
        why = how if st != "ok" else "no solver constructor found"
        out.append(_verdict("code", "UNRESOLVED", None, required["code"], why))
        out.append(_verdict("solver", "UNRESOLVED", None, required["solver"], why))
    else:
        out.append(_verdict("code", "PASS" if cls.startswith(required["code"] + ".") else "REFUTED", cls,
                            required["code"], how))
        name = cls.rsplit(".", 1)[-1]
        out.append(_verdict("solver", "PASS" if name == required["solver"] else "REFUTED", name, required["solver"],
                            how))
    st, rs, how = _effective(config, "riemann_solver")
    rname = _riemann_name(rs) if st == "ok" else None
    out.append(_verdict("riemann_solver", "UNRESOLVED" if rname is None else
                        "PASS" if rname == required["riemann_solver"] else "REFUTED",
                        rname, required["riemann_solver"], how if rname or st != "ok" else f"{rs!r}: {how}"))
    ost, order, ohow = _effective(config, "order")
    kst, kernel, khow = _effective(config, "kernel_language")
    for field, want in req.items():
        if field == "order":
            out.append(_verdict(field, "UNRESOLVED" if ost != "ok" else "PASS" if order == want else "REFUTED",
                                order, want, ohow))
        elif field == "limiters":
            st, lim, how = _effective(config, "limiters")
            nums = None
            if st == "ok":
                items = lim if isinstance(lim, list) else [lim]
                nums = [x if isinstance(x, int) and not isinstance(x, bool) else
                        d["tvd"].get(_dotted_tail(x, "tvd")) for x in items]
            if want != "none":
                out.append(_verdict(field, "UNRESOLVED", lim, want, "only 'none' is read"))
            elif isinstance(lim, list) and len(lim) != 1:
                out.append(_verdict(field, "REFUTED", lim, want, f"{how}; setup refuses a list of limiters whose "
                                    f"length is not 1 or num_waves = 1 ({CLASSIC}:162-171, 207): no run"))
            elif nums is None or None in nums:
                out.append(_verdict(field, "UNRESOLVED", lim, want, how if st != "ok" else f"unknown limiter {lim!r}"))
            elif not any(nums):
                out.append(_verdict(field, "PASS", lim, want, how))
            else:
                out.append(_limiter_verdict(lim, want, how, cls, (ost, order, ohow), (kst, kernel, khow)))
        elif field == "efix":
            st, v, how = efix_value(config)
            if st == "unset":
                out.append(_verdict(field, "REFUTED", None, want, f"{how}; burgers_1D reads problem_data['efix'] "
                                    f"without a default ({BURGERS}:55) and State starts with problem_data = {{}} "
                                    f"({d['fields']['problem_data']['where']}), so the run stops with a KeyError"))
            else:
                out.append(_verdict(field, "UNRESOLVED" if st != "ok" else "PASS" if v == want else "REFUTED", v,
                                    want, how))
        elif field == "cfl_max_le":
            st, v, how = _effective(config, "cfl_max")
            dst, desired, dhow = _effective(config, "cfl_desired")
            vst, variable, _vhow = _effective(config, "dt_variable")
            num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
            if st != "ok" or not num(v):
                out.append(_verdict(field, "UNRESOLVED", v, want, how))
            elif Fraction(v) > Fraction(want):
                out.append(_verdict(field, "REFUTED", v, want, how))
            elif vst != "ok" or (variable and (dst != "ok" or not num(desired))):
                out.append(_verdict(field, "UNRESOLVED", v, want, f"{how}; dt_variable or cfl_desired unresolved"))
            elif variable and desired > v:
                out.append(_verdict(field, "REFUTED", v, want, f"{how}; cfl_desired = {desired} ({dhow}) exceeds it "
                                    f"with dt_variable, which evolve_to_time refuses ({BASE}:595-597): no run"))
            else:
                out.append(_verdict(field, "PASS", v, want, how))
        elif field == "dt_variable":
            out.append(_dt_variable_verdict(config, want))
        elif field == "cfl_bound":
            out.append(_cfl_bound_verdict(config, want, schedule))
        elif field == "kernel_language":
            out.append(_verdict(field, "UNRESOLVED" if kst != "ok" else "PASS" if kernel == want else "REFUTED",
                                kernel, want, khow))
        elif field == "source_split":
            st, v, how = _effective(config, "source_split")
            sst, src, show = _effective(config, "step_source")
            if st == "ok" and v == want:
                out.append(_verdict(field, "PASS", v, want, how))
            elif sst == "ok" and src is None and st == "ok" and isinstance(v, int) and not isinstance(v, bool):
                out.append(_verdict(field, "PASS", v, want, f"{how}; inert: step_source is None ({show}), and the "
                                    f"classic step runs a source step only when it is set ({CLASSIC}:126, 137-144)"))
            elif sst == "ok":
                out.append(_verdict(field, "REFUTED" if st == "ok" else "UNRESOLVED", v, want,
                                    f"{how}; step_source is set ({show}), so a source step runs"))
            else:
                out.append(_verdict(field, "UNRESOLVED", v, want, f"{how}; step_source: {show}"))
        elif field == "bc":
            allowed = {d["bc"][b] for b in want if b in d["bc"]}
            names = {n: k for k, n in d["bc"].items()}
            vals, notes, bad, unres = [], [], [], False
            for side in ("bc_lower", "bc_upper"):
                st, v, how = _effective(config, side)
                num = v if isinstance(v, int) and not isinstance(v, bool) else d["bc"].get(_dotted_tail(v, "BC"))
                vals.append(names.get(num, v))
                notes.append(f"{side}: {how}")
                if st != "ok" or (v is not None and num is None):
                    unres = True
                elif v is None:
                    bad.append(f"{side} unset: PyClaw has no default boundary condition ({BASE}:208-209) and "
                               f"Solver.is_valid refuses None ({BASE}:281-283)")
                elif num not in allowed:
                    bad.append(f"{side} = {names.get(num, num)}")
            if not bad and not unres and (vals[0] == "periodic") != (vals[1] == "periodic"):
                bad.append("periodic on one side only")
            out.append(_verdict(field, "REFUTED" if bad else "UNRESOLVED" if unres else "PASS", vals, want,
                                "; ".join(bad + notes)))
        elif field == "time_integrator":
            name = cls.rsplit(".", 1)[-1] if cls else None
            if want != "forward_euler":
                out.append(_verdict(field, "UNRESOLVED", None, want, "only forward_euler is read"))
            elif name is None or ost != "ok" or kst != "ok":
                out.append(_verdict(field, "UNRESOLVED", None, want, "solver class, order or kernel unresolved"))
            elif name == "ClawSolver1D" and kernel == "Python" and order == 1:
                out.append(_verdict(field, "PASS", "forward_euler", want, f"the Python classic step is one update "
                                    f"q -= dt/dx*(apdq from the left + amdq from the right), {CLASSIC}:342-344, "
                                    f"with no correction when order != 2 ({CLASSIC}:354)"))
            elif name == "ClawSolver1D" and kernel == "Python":
                out.append(_verdict(field, "REFUTED", f"order {order}", want, f"order 2 adds the wave-limited "
                                    f"second-order correction to the update ({CLASSIC}:354-380)"))
            else:
                out.append(_verdict(field, "UNRESOLVED", None, want, f"{name} with kernel {kernel!r}: that step is "
                                    "not read here"))
        else:
            out.append(_verdict(field, "UNRESOLVED", None, want, "no reader for this required field"))
    st, v, how = _effective(config, "before_step")
    out.append(_verdict("before_step", "UNRESOLVED" if st != "ok" or v is not None else "PASS", v, None,
                        f"{how}; not in the required shape: a function run before every step can change q"))
    sv = config.get("state", {"status": "unset"})
    want = {"num_eqn": 1, "num_aux": 0}
    if sv["status"] == "set":
        ne, na = sv["value"]["num_eqn"], sv["value"]["num_aux"]
        out.append(_verdict("state", "PASS" if ne == 1 and na in (None, 0) else "REFUTED", sv["value"], want,
                            f"pyclaw.State at line {sv['line']}; not in the required shape: burgers_1D_py solves one "
                            f"equation with no aux array (num_aux defaults to 0, {STATE}:119); otherwise PyClaw fails "
                            f"or runs another problem"))
    else:
        out.append(_verdict("state", "UNRESOLVED", None, want, sv.get("why", "no pyclaw.State constructed in the setup")))
    st, v, how = _effective(config, "index_capa")
    num = st == "ok" and isinstance(v, int) and not isinstance(v, bool)
    out.append(_verdict("index_capa", "UNRESOLVED" if not num else "PASS" if v == -1 else "REFUTED", v, -1,
                        f"{how}; not in the required shape: with a capacity index >= 0 the Python step divides "
                        f"dt/dx by aux[index_capa] ({CLASSIC}:314-317), another scheme"))
    if schedule is not None:
        out.append(schedule)
    elif _variable(config)[:2] == ("ok", True):
        out.append(_per_step_line())
    out.append(_verdict("cfl_monitor", "OPEN", None, None, f"theorem hypothesis, see CONVERGENCE_SCOPE.md. The "
                        f"Courant number PyClaw checks is the max over interfaces of dt/dx*|s|, s = (uL + uR)/2 "
                        f"({CLASSIC}:347-351, {BURGERS}:47), not dt/dx*max_i |f'(u_i)|: at a transonic "
                        f"interface s can be 0 while |uL|, |uR| are large (data alternating a, -a read Courant "
                        f"number 0), so cfl_max <= 1 does not by itself give dt/dx*max|u| <= 1, the CFL condition "
                        f"under which the scheme is monotone."))
    out.append(_bc_certificate(config, schedule))
    out.append(_data_class(config, out[-1]))
    return out


# ------------------------------------------------------------------ the summary line and the command line

# The hypothesis of research/milestone-burgers/CONVERGENCE_SCOPE.md each line decides for the run; None: a line
# that decides none (the OPEN lines and the information line). A line not listed counts under "other".
HYPOTHESIS = {"conservation": "H2", "implied flux": "H9", "riemann_solver": "H9", "efix": "H9", "state": "H1",
              "code": "H8", "solver": "H8", "kernel_language": "H8", "order": "H8", "limiters": "H8",
              "dt_variable": "H7", "fixed_schedule": "H7",
              "time_integrator": "H7", "source_split": "H7", "before_step": "H7",
              "index_capa": "H7", "cfl_bound": "H6", "cfl_max_le": "H6", "bc": "H11", "bc_certificate": "H11",
              "data_class": "H10", "per_step_monotone": None, "cfl_monitor": None,
              "implied flux (information)": None}
# The lines without which a hypothesis is not decided at all (a required configuration may leave a field out).
DECISIVE = (("H1", "state"), ("H2", "conservation"), ("H6", "cfl_bound"), ("H7", "dt_variable"),
            ("H7", "time_integrator"), ("H8", "order"), ("H8", "limiters"), ("H8", "kernel_language"),
            ("H9", "implied flux"), ("H10", "data_class"), ("H11", "bc_certificate"))
NOT_A_WRONG_RUN ="the cited theorem does not cover this run, which does not make the run or its results wrong"


def _hkey(h: str):
    return (0, int(h[1:])) if h[:1] == "H" and h[1:].isdigit() else (1, h)


def _item(line: dict) -> str:
    """'dt_variable=True' for a configuration line, the point for a flux check."""
    if "check" in line:
        cx = line.get("counterexample", {})
        return f"{line['check']}" + (f" fails at {cx['point']}" if "point" in cx else "")
    v = line["value"]
    return f"{line['field']} unset" if v is None and line["verdict"] == "REFUTED" else \
        f"{line['field']}={v!r}" if line["verdict"] == "REFUTED" else line["field"]


def summary(flux: list, verdicts: list) -> dict:
    """The run in one line. COVERED: every line that decides a hypothesis is PASS or CERTIFIED, and each line of
    DECISIVE is there, plus fixed_schedule when dt_variable passes (an omitted line is 'not checked'). NOT COVERED: some
    line is REFUTED; those hypotheses are named with the field and value that break them (the cited theorem does
    not cover the run; nothing says the run is wrong), with the undecided ones after. UNDETERMINED: none REFUTED,
    some UNRESOLVED or NOT_CERTIFIED. The per-line verdict names are unchanged. A COVERED run some of whose PASS
    lines rest on an argued step (a line's `argued`, so far only H10) reads 'COVERED (argued: H10 <reason>)', never
    plain COVERED; `argued` lists those notes, and `first_order_rate` the steps that hold for convergence and the
    √Δx rate but not for a first-order rate."""
    argued = [(HYPOTHESIS.get(line.get("field")), a) for line in verdicts for a in line.get("argued", [])]
    order_1 = [a["order_1"] for _h, a in argued if "order_1" in a]
    bad, open_ = {}, {}
    for line in flux + verdicts:
        name = line.get("check", line.get("field"))
        h = HYPOTHESIS.get(name, "other")
        if h is None:
            continue
        if line["verdict"] == "REFUTED":
            bad.setdefault(h, []).append(_item(line))
        elif line["verdict"] not in ("PASS", "CERTIFIED"):
            open_.setdefault(h, []).append(_item(line))
    names = {line.get("check", line.get("field")) for line in flux + verdicts}
    for h, name in DECISIVE:
        if name not in names:
            open_.setdefault(h, []).append(f"{name} not checked")
    if "fixed_schedule" not in names and any(line.get("field") == "dt_variable" and line["verdict"] == "PASS"
                                             for line in verdicts):
        open_.setdefault("H7", []).append("fixed_schedule not checked")
    show = lambda d, what: "; ".join(f"{h}{what} ({', '.join(d[h])})" for h in sorted(d, key=_hkey))
    decided = sorted({h for h in HYPOTHESIS.values() if h}, key=_hkey)
    if bad:
        text = f"NOT COVERED: {show(bad, ' not met')}" + (f"; not decided: {show(open_, '')}" if open_ else "") \
            + f". {NOT_A_WRONG_RUN[0].upper()}{NOT_A_WRONG_RUN[1:]}."
        verdict = "NOT COVERED"
    elif open_:
        verdict, text = "UNDETERMINED", f"UNDETERMINED: no hypothesis fails; not decided: {show(open_, '')}"
    else:
        hs = sorted({h for h, _a in argued}, key=_hkey)
        why = "; ".join(f"{h} " + "; ".join(a["short"] for g, a in argued if g == h) for h in hs)
        verdict, text = "COVERED", (f"COVERED{f' (argued: {why})' if argued else ''}: {', '.join(decided)} hold for "
                                    "this run (H3-H5 are decided on the spec: CONVERGENCE_SCOPE.md)")
        text += "".join(f"; no first-order rate rests on this run: {t}" for t in order_1)
    return {"verdict": verdict, "not met": bad, "not decided": open_, "text": text,
            "argued": [f"{h}: {a['note']}" for h, a in argued], "first_order_rate": order_1}


def _bound_flux(required: dict, efix: bool | None) -> tuple[str | None, str]:
    """Read only the exact scalar Burgers expressions supported by the face comparison."""
    if required.get("scheme") != "godunov":
        return None, f"no flux for {required.get('scheme')!r}"
    row = required.get("spec_scheme")
    if not isinstance(row, dict):
        return None, "missing or invalid spec_scheme object; supply the generated numerics_config.json"
    if set(row) != {"name", "pde", "scheme"} or not isinstance(row["name"], str) or not row["name"].strip():
        return None, "spec_scheme requires only a nonempty name, pde and scheme (no params)"
    if row["pde"] != {"flux": "u^2/2"}:
        return None, "spec_scheme.pde must be scalar Burgers with only flux u^2/2"
    scheme = row["scheme"]
    if not isinstance(scheme, dict) or set(scheme) != {"numerical_flux"}:
        return None, "spec_scheme.scheme must contain only numerical_flux"
    expr = scheme["numerical_flux"]
    # With the entropy fix on, both known substitutions admit exact counterexamples.
    # In particular, never certify the Roe substitution as Godunov when the fix is off.
    if expr in (GODUNOV_SQUARE, GODUNOV_BURGERS) or (efix is True and expr in (ENGQUIST_OSHER, ROE_NO_FIX)):
        return expr, ""
    return None, "unsupported spec_scheme.scheme.numerical_flux for godunov; expected the Burgers square or max form"


def link(setup, required: dict, function: str | None = None, args: dict | None = None) -> dict:
    """The whole link for one setup script: the configuration it sets, the flux link for its efix (conservation and
    the implied flux against the required scheme's flux; with efix=False also, as information, against the broken
    Roe spec), the configuration verdicts, the summary line and the exit code: 0 when the summary is COVERED, 1
    when NOT COVERED, 3 when UNDETERMINED (the OPEN lines and the information line do not count; a NOT_CERTIFIED
    H11 certificate leaves the run UNDETERMINED). When the setup's order reads as 2, also "order2": order2.rows (the
    spec its limiter and efix select, the step against that spec, TVD, the weak-solution limit, entropy); they leave
    the summary and the exit code as they are. `args`: the caller's arguments (`read_setup`). With efix=False also
    "implied_flux_with_fix": the verdict the implied flux would have with the fix on (used by our bound for one jump)."""
    config = read_setup(setup, function, args)
    st, efix, how = efix_value(config)
    valid = (isinstance(required, dict) and isinstance(required.get("required"), dict)
             and all(isinstance(required.get(k), str) for k in ("code", "solver", "riemann_solver")))
    spec, why = _bound_flux(required, efix) if valid else (None, "missing or invalid required configuration")
    rst, rs, rhow = _effective(config, "riemann_solver")
    rname = _riemann_name(rs) if rst == "ok" else None
    flux = []
    if rname != "burgers_1D_py":
        flux.append({"check": "implied flux", "verdict": "UNRESOLVED", "why": "the flux link is about the vendored "
                     f"burgers_1D_py only; this setup's Riemann solver: {rname or rhow}"})
    elif spec is None:
        flux.append({"check": "implied flux", "verdict": "UNRESOLVED", "why": why})
    elif st == "ok":
        flux += [conservation(efix), implied_flux_matches(spec, efix)]
        if not efix:
            flux.append({**implied_flux_matches(ROE_NO_FIX, False), "check": "implied flux (information)",
                         "note": "equal means the refutations of specs/generated/burgers/broken-roe-no-entropy-fix.json "
                                 "apply to this run"})
    else:
        flux.append({"check": "implied flux", "verdict": "UNRESOLVED", "why": f"efix not known: {how}",
                     "if efix=True": implied_flux_matches(spec, True)["verdict"],
                     "if efix=False": implied_flux_matches(spec, False)["verdict"]})
    with_fix = implied_flux_matches(spec, True)["verdict"] if efix is False and spec and rname == "burgers_1D_py" else None
    cfg = check_config(config, required) if valid else []
    s = summary(flux, cfg)
    res = {"config": config, "flux": flux, "verdicts": cfg, "summary": s,
           "exit": {"COVERED": 0, "NOT COVERED": 1, "UNDETERMINED": 3}[s["verdict"]]}
    if with_fix:
        res["implied_flux_with_fix"] = with_fix
    ost, order, _ = _effective(config, "order")
    if ost == "ok" and order == 2 and not isinstance(order, bool):
        from . import order2
        res["order2"] = order2.rows(config)
    return res


def spec_binding(path) -> tuple[dict | None, str]:
    """Verify both manifest hashes and the generated configuration against the supplied spec."""
    from ..spec import dump, loads, numerics_config, sha256
    try:
        data = Path(path).read_bytes()
        spec = loads(data)
        expected = numerics_config(spec)
        out = Path(path).parent / "generated" / spec["system"]["slug"]
        manifest = loads((out / "MANIFEST.json").read_bytes())
        cfg = (out / "numerics_config.json").read_bytes()
        if manifest["spec_sha256"] != sha256(data) or manifest["files"]["numerics_config.json"] != sha256(cfg):
            return None, (f"{out / 'MANIFEST.json'} does not record the spec {path} (sha256 {sha256(data)}) and the "
                          f"numerics_config.json beside it; regenerate with python -m physverify.spec {path}")
        binding = loads(cfg)
        # Compare JSON types too (in Python True == 1), retaining the generated field order for reports.
        if dump(binding) != dump(expected):
            return None, (f"{out / 'numerics_config.json'} does not match the solver binding of {path}; "
                          f"regenerate with python -m physverify.spec {path}")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError, RecursionError) as e:
        return None, f"{path}: no generated binding could be read for it ({e}); regenerate with python -m physverify.spec"
    return binding, sha256(data)


def main(argv=None) -> int:
    """python -m physverify.solvers.clawpack SETUP.py (--spec SPEC.json | --required REQUIRED.json) [--function NAME]
    [--arg NAME=VALUE ...] [--json]
    --arg gives an argument of the setup function (repeat it for each); the others take their literal defaults, and the
    report says which is which. Prints `link`'s summary line, flux link and configuration verdicts (then, at order 2, the order-2 line and rows)
    and returns its exit code. --spec reads the
    required configuration from the spec's generated numerics_config.json (`spec_binding`; exit 2 if it was not
    generated from these spec bytes) and names the spec's sha256 in the report."""
    ap = argparse.ArgumentParser(prog="python -m physverify.solvers.clawpack")
    ap.add_argument("setup")
    given = ap.add_mutually_exclusive_group(required=True)
    given.add_argument("--spec")
    given.add_argument("--required")
    ap.add_argument("--function")
    ap.add_argument("--arg", action="append", metavar="NAME=VALUE")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.spec:
        required, sha = spec_binding(a.spec)
        if required is None:
            print(sha)
            return 2
    else:
        from ..spec import loads
        try:
            required, sha = loads(Path(a.required).read_bytes()), None
        except (OSError, ValueError, RecursionError) as exc:
            print(f"invalid required configuration: {exc}")
            return 2
    try:
        res = link(a.setup, required, a.function, parse_arguments(a.arg))
    except SetupArgumentError as exc:
        ap.error(str(exc))
    if sha:
        res["spec"] = {"path": a.spec, "sha256": sha}
    if a.json:
        print(json.dumps(res, indent=1, default=str))
        return res["exit"]
    print(res["summary"]["text"])
    for line in argument_lines(res["config"]):
        print(f"argument {line}")
    if sha:
        print(f"required configuration: the generated numerics_config.json of {a.spec}, sha256 {sha}")
    for f in res["flux"]:
        print(f"[{f['verdict']}] {f['check']}: {f.get('claim', '')}")
        for k in ("how", "why", "note", "differs on", "counterexample", "if efix=True", "if efix=False"):
            if k in f:
                print(f"    {k}: {f[k]}")
    for v in res["verdicts"]:
        print(f"[{v['verdict']}] {v['field']}: value {v['value']!r}, required {v['required']!r}"
              + (f" ({v['note']})" if v["note"] else ""))
    if "order2" in res:
        from . import order2
        print(order2.summary(res["order2"]))
        for r in res["order2"]:
            print(f"[{r['verdict']}] {r['row']}: {r['text']}")
    return res["exit"]


if __name__ == "__main__":
    sys.exit(main())
