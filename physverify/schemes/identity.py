"""Stated identities: the paper's printed formula satisfies its defining identity (scalar 1D laws).

The other checks decide properties of a scheme; this one decides whether a formula a source prints
(a numerical entropy flux, a viscosity coefficient, an amplification factor) is right. The spec gives
the printed expressions in `claims.stated_identity`; the form fixes the identity they must satisfy:

  entropy_balance  the scheme's flux F(uL, uR), the entropy eta(u), the stated numerical entropy flux
                   Qh(uL, uR) (`entropy_flux`) and the stated dissipation term D(um1, u0, up1)
                   (`dissipation`, default 0: entropy conservation) satisfy, on the three-point stencil,
                       eta'(u_i) * (-(F_{i+1/2} - F_{i-1/2})) = -(Qh_{i+1/2} - Qh_{i-1/2}) + D,
                   i.e. d/dt eta(u_i) + (Qh_{i+1/2} - Qh_{i-1/2})/dx = D/dx for the semi-discrete
                   scheme du_i/dt = -(F_{i+1/2} - F_{i-1/2})/dx (D is dx times the printed right side).
  entropy_pair     q'(u) = eta'(u) f'(u) for the PDE flux f.
  viscosity_form   F(uL, uR) = (f(uL) + f(uR))/2 - Q (uR - uL)/2 for the stated Q (in uL, uR, lam;
                   `nu` stands for lam*a when f = a*u is linear).
  amplification    the stated g(z, nu) equals the von Neumann symbol sum_k c_k(nu) z^k of a linear
                   constant-coefficient update, z = e^{i theta}, compared as Laurent polynomials in z.
  flux_equality    the numerical flux (or a stated `lhs`) equals a stated target, piecewise by `branches`, or
                   the Godunov flux of a quadratic pde flux, on the stated domain (flux_equality.py, decided there
                   on sign cells and affine pieces; a gap in the cover of the branches is MALFORMED).

`let` (optional) names subexpressions, substituted in order into later lets and the stated
expressions (written in uL, uR; they are placed at each interface afterwards). `domain` (optional)
lists conditions "p > 0" or "p >= 0" on the variables; a witness must satisfy them.

The residual LHS - RHS is brought to N/Dn with N, Dn in the normal form of poly.py (division by a sum
is allowed here: N/Dn = 0 iff N = 0 where Dn != 0). VERIFIED: N normalises to 0, so the identity holds
wherever every denominator is non-zero, and the domain it is about has a point (the stated conditions, lam > 0
where the claim involves lam, every written denominator non-zero): one found by the point search, or one from an
exact decision when every condition is affine; an empty domain is MALFORMED (ill-posed), an undecided one UNKNOWN
(`_verified`). A non-zero N with no witness found is decided the same way: MALFORMED if that domain is empty,
else UNKNOWN (`_no_witness`). REFUTED: an exact rational point inside the domain, with
Dn != 0, where N/Dn != 0 (for the amplification form, a rational nu and a rational point z = ((1 - t^2)
+ 2 t i)/(1 + t^2) on the unit circle, where g as written and the symbol of the update are evaluated in
exact complex rationals by replay.py); every denominator the residual writes is non-zero at the point, also one
that cancelled (1/(1/x) at x = 0). UNKNOWN: anything outside the fragment (exp, log, non-integer powers, ...),
or a non-zero N with no witness found in a domain not shown empty. No verdict rests on a floating-point number.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from ..defined import as_written, denominator_nodes, why_undefined
from ..expr import E, diff, intern, lit, substitute, var, variables
from . import checks, linear, poly as P, replay
from .checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED, result

FORMS = ("entropy_balance", "entropy_pair", "viscosity_form", "amplification", "flux_equality")
VALUES = [Fraction(x) for x in (0, 1, -1, 2, "1/2", -2, "-1/2", 3)]
TS = [Fraction(x) for x in (1, "1/2", 2, "1/3", 3, -1, "-1/2", -2)]     # z = ((1 - t^2) + 2ti)/(1 + t^2)


# ---------------------------------------------------------------- rational functions over poly.py

class ZeroDenominator(P.Undecided):
    """A denominator normalises to 0: the expression has a value nowhere (on a sign cell: nowhere on the cell)."""


def rational(e: E, sqrt=None) -> tuple[P.Poly, P.Poly]:
    """(N, Dn) with e = N/Dn wherever every denominator in e is non-zero. Raises P.Undecided. `sqrt(node)`, if
    given, returns (n, d) for every sqrt node instead (flux_equality: |x| on a sign cell)."""
    k, a = e.kind, e.args
    rec = lambda x: rational(x, sqrt)
    if k in ("add", "sub"):
        (n1, d1), (n2, d2) = rec(a[0]), rec(a[1])
        return P.add(P.mul(n1, d2), P.mul(n2, d1), 1 if k == "add" else -1), P.mul(d1, d2)
    if k == "neg":
        n, d = rec(a[0])
        return P.scale(n, -1), d
    if k == "mul":
        (n1, d1), (n2, d2) = rec(a[0]), rec(a[1])
        return P.mul(n1, n2), P.mul(d1, d2)
    if k == "div":
        (n1, d1), (n2, d2) = rec(a[0]), rec(a[1])
        if not n2:
            raise ZeroDenominator("division by an expression that normalises to 0")
        return P.mul(n1, d2), P.mul(d1, n2)
    if k == "powi":
        n, d = rec(a[0])
        if e.q < 0 and not n:                         # 0^(-k) = 1/0: without this, 1/(0^(-1)) would be read as 0
            raise ZeroDenominator("division by an expression that normalises to 0")
        return (P.power(n, e.q), P.power(d, e.q)) if e.q >= 0 else (P.power(d, -e.q), P.power(n, -e.q))
    if k == "sqrt" and sqrt is not None:
        return sqrt(e)
    return P.from_expr(e), P.const(1)                 # var, lit, sqrt; anything else raises Undecided


def reduced(e: E) -> tuple[P.Poly, P.Poly, bool]:
    """`rational(e)` with a denominator that is a single monomial (a constant, lam, ...) moved into N
    as negative powers, and whether e has a denominator that is not a constant."""
    n, d = rational(e)
    divides = bool(set(d) - {()})
    if len(d) == 1 and all(a[0] == "v" for m in d for a, _ in m):
        return P.mul(n, P.inverse(d)), P.const(1), divides
    return n, d, divides


# ---------------------------------------------------------------- the stated expressions

def _block(spec: dict) -> dict:
    return spec["claims"]["stated_identity"]


def _stated(spec: dict, key: str) -> E:
    """The stated expression `key`, with the spec's params and the block's lets substituted."""
    e = checks._expr(spec, _block(spec)[key])
    lets = [(name, checks._expr(spec, s)) for name, s in _block(spec).get("let", {}).items()]
    for name, d in reversed(lets):                     # a later let may use an earlier one
        e = substitute(e, {name: d})
    return _defined(e)


def _defined(e: E) -> E:
    """e, unless it divides by something identically zero (then it has a value at no state and no identity
    about it is decided). Asked of every expression as the spec writes it, before `diff`: the derivative of
    the "constant" 1/(u - u) simplifies to 0, which would let the term vanish from the residual."""
    why = why_undefined(e)
    if why:
        raise P.Undecided(why)
    return e


def _at(e: E, left: str, right: str) -> E:
    return substitute(e, {"uL": var(left), "uR": var(right)})


def _sub(a: E, b: E) -> E:
    return E("sub", (a, b))


def _mul(a: E, b: E) -> E:
    return E("mul", (a, b))


def _sides(spec: dict, form: str) -> tuple[E, E, str]:
    """(LHS, RHS, the identity in words) for a real form."""
    f = _defined(checks.pde_flux(spec))
    if form == "entropy_pair":
        eta, q = _stated(spec, "eta"), _stated(spec, "q")
        return diff(q, "u"), _mul(diff(eta, "u"), diff(f, "u")), "q'(u) = eta'(u) f'(u)"
    F = checks.numerical_flux(spec)
    if F is None:
        raise P.Undecided("no numerical flux declared (scheme.numerical_flux)")
    _defined(F)
    if form == "entropy_balance":
        v = substitute(diff(_stated(spec, "eta"), "u"), {"u": var("u0")})
        Qh = _stated(spec, "entropy_flux")
        D = _stated(spec, "dissipation") if "dissipation" in _block(spec) else lit(0)
        lhs = _mul(v, E("neg", (_sub(_at(F, "u0", "up1"), _at(F, "um1", "u0")),)))
        rhs = E("add", (E("neg", (_sub(_at(Qh, "u0", "up1"), _at(Qh, "um1", "u0")),)), D))
        return lhs, rhs, ("eta'(u_i) * (-(F_{i+1/2} - F_{i-1/2})) = -(Qh_{i+1/2} - Qh_{i-1/2}) + D "
                          "(the semi-discrete entropy balance times dx)")
    Q = _stated(spec, "Q")
    if "nu" in variables(Q):
        a = P.from_expr(diff(f, "u"))
        if P.variables(a):
            raise P.Undecided("Q depends on nu = lam*a but f is not linear")
        Q = substitute(Q, {"nu": _mul(var("lam"), lit(P.evaluate(a, {})))})
    favg = E("div", (E("add", (_at_u(f, "uL"), _at_u(f, "uR"))), lit(2)))
    rhs = _sub(favg, E("div", (_mul(Q, _sub(var("uR"), var("uL"))), lit(2))))
    return F, rhs, "F(uL, uR) = (f(uL) + f(uR))/2 - Q (uR - uL)/2"


def _at_u(e: E, x: str) -> E:
    return substitute(e, {"u": var(x)})


def _domain_exprs(spec: dict) -> list[tuple[str, E, bool]]:
    """(the condition as written, p - q, strict) for each condition "p > q" (strict) or "p >= q"."""
    out = []
    for c in _block(spec).get("domain", []):
        op = ">=" if ">=" in c else ">"
        lhs, rhs = c.split(op)
        out.append((c.strip(), _sub(checks._expr(spec, lhs), checks._expr(spec, rhs)), op == ">"))
    return out


def _domain(spec: dict) -> list[tuple[P.Poly, P.Poly, bool]]:
    """(N, Dn, strict) for each condition N/Dn > 0 (strict) or >= 0."""
    return [(*rational(e), strict) for _, e, strict in _domain_exprs(spec)]


def _domain_as_written(spec: dict) -> list:
    """The stated domain as conditions for replay.py: each "p > q" / "p >= q", both sides as the spec writes
    them."""
    out = []
    for c in _block(spec).get("domain", []):
        op = ">=" if ">=" in c else ">"
        lhs, rhs = c.split(op)
        out.append((c.strip(), checks._expr(spec, rhs), "<=" if op == ">=" else "<", checks._expr(spec, lhs)))
    return out


def _inside(dom, pt) -> bool:
    for n, d, strict in dom:
        try:
            nv, dv = P.evaluate(n, pt), P.evaluate(d, pt)
        except ZeroDivisionError:
            return False
        if nv is None or not dv:
            return False
        if (nv / dv > 0) if strict else (nv / dv >= 0):
            continue
        return False
    return True


def _witness(N, Dn, dom, names, written=()):
    """An exact rational point inside the domain with Dn != 0 and N != 0, or None. `written`: (n, d) for each
    denominator n/d the residual writes; the point must have n != 0 and d != 0 for each of them. Dn != 0 alone
    does not say that: 1/(1/x) has Dn = 1, and it has no value at x = 0."""
    names = sorted(names)
    grid = (dict(zip(names, vs)) for vs in product(VALUES, repeat=len(names))) if len(names) <= 5 else iter(())
    for pt in [*grid, *checks._points(names)]:
        if not _inside(dom, pt):
            continue
        try:
            n, d = P.evaluate(N, pt), P.evaluate(Dn, pt)
            if not all(P.evaluate(a, pt) and P.evaluate(b, pt) for a, b in written):
                continue                               # a written denominator is 0 (or irrational) here
        except ZeroDivisionError:                      # a monomial denominator vanishes here
            continue
        if n and d:
            return pt, n / d
    return None


def _written_denominators(e: E) -> list[tuple[P.Poly, P.Poly]]:
    """(n, d) with D = n/d for every denominator D that e writes (`defined.denominator_nodes`)."""
    return [rational(d) for d in denominator_nodes(e)]


# ---------------------------------------------------------------- the stated domain has a point

# A VERIFIED "for all states in the stated domain" over an empty domain is about no state (docs/FAULTS.md, the
# empty-set family, 2026-12-13). The domain a VERIFIED rests on: the stated conditions, lam = dt/dx > 0 where the
# claim involves lam, and every written denominator non-zero (of the residual and of the conditions). It has a
# point if the point search finds one; when every condition is affine it is decided exactly (`_affine_point`);
# otherwise it is not decided, and the VERIFIED becomes UNKNOWN.
BRANCH_CAP = 64        # sign cases (N/Dn with Dn not constant, D != 0) of one affine decision
FM_CAP = 400           # inequalities alive at once during one Fourier-Motzkin elimination


class _Cap(Exception):
    """The affine decision is over the caps: not decided."""


def _conditions(spec: dict, exprs: list[E], lam: bool) -> list[tuple[str, str, object]]:
    """The domain a VERIFIED on `exprs` rests on, as (text, "cond", (N, Dn, strict)) for N/Dn > 0 / >= 0 and
    (text, "nonzero", n) for a written denominator n/d (its own denominators d are written ones too, listed
    apart). Raises P.Undecided (as `_domain` and `_written_denominators` do) outside the fragment."""
    stated = _domain_exprs(spec)
    out = [(c, "cond", (*rational(e), strict)) for c, e, strict in stated]
    every = [*exprs, *(e for _, e, _ in stated)]
    if lam and "lam" in set().union(*(variables(e) for e in every)):
        out.append((LAM, "cond", (P.var("lam"), P.const(1), True)))
    seen = set()
    for e in every:
        for d in denominator_nodes(e):
            if as_written(d) not in seen:
                seen.add(as_written(d))
                out.append((as_written(d) + WRITTEN, "nonzero", rational(d)[0]))
    return out


WRITTEN = " != 0 (a denominator the spec writes)"
LAM = "lam = dt/dx > 0"
DENOMINATORS = "every denominator of the stated expressions is non-zero"


def _shown(assumptions: list, conds) -> list:
    """The assumptions with the conditions the domain decision added to the stated ones named: lam = dt/dx > 0, and
    the written denominators (replacing the bare DENOMINATORS line), so the result shows the exact set it is about."""
    out = list(assumptions)
    dens = [t.removesuffix(WRITTEN) for t, kind, _ in conds if kind == "nonzero"]
    if dens:
        line = f"{DENOMINATORS}: " + ", ".join(f"{d} != 0" for d in dens)
        if DENOMINATORS in out:
            out[out.index(DENOMINATORS)] = line
        else:
            out.insert(0, line)
    if any(t == LAM for t, _, _ in conds) and LAM not in out:
        out.append(LAM)
    return out


def _holds(conds, pt) -> bool:
    for _, kind, c in conds:
        if kind == "cond":
            if not _inside([c], pt):
                return False
            continue
        try:
            v = P.evaluate(c, pt)
        except ZeroDivisionError:
            return False
        if not v:                                      # 0, or irrational (None)
            return False
    return True


def _names(conds) -> list[str]:
    out = set()
    for _, kind, c in conds:
        out |= P.variables(c[0]) | P.variables(c[1]) if kind == "cond" else P.variables(c)
    return sorted(out)


def _search(conds):
    """A rational point where every condition holds, by the point search of `_witness`, or None."""
    names = _names(conds)
    grid = (dict(zip(names, vs)) for vs in product(VALUES, repeat=len(names))) if len(names) <= 5 else iter(())
    for pt in [*grid, *checks._points(names)]:
        if _holds(conds, pt):
            return pt
    return None


def _linear(p: P.Poly) -> dict | None:
    """p as {variable: coefficient, (): constant} if p is affine in plain variables, else None."""
    out = {}
    for m, c in p.items():
        if m == ():
            out[()] = c
        elif len(m) == 1 and m[0][0][0] == "v" and m[0][1] == 1:
            out[m[0][0][1]] = c
        else:
            return None
    return out


def _neg(lin: dict) -> dict:
    return {k: -v for k, v in lin.items()}


def _cases(kind: str, c) -> list[list[tuple[dict, bool]]] | None:
    """The condition as a disjunction of conjunctions of affine inequalities (lin, strict): lin > 0 (strict) or
    lin >= 0; None if it is not affine. N/Dn > 0 iff (N > 0 and Dn > 0) or (-N > 0 and -Dn > 0), and the same
    with >= on N; D != 0 iff D > 0 or -D > 0."""
    if kind == "nonzero":
        d = _linear(c)
        return None if d is None else [[(d, True)], [(_neg(d), True)]]
    n, dn, strict = _linear(c[0]), _linear(c[1]), c[2]
    if n is None or dn is None:
        return None
    if set(dn) <= {()}:                                # a constant Dn (non-zero: rational() refuses 1/0)
        return [[(n if dn.get((), 0) > 0 else _neg(n), strict)]]
    return [[(n, strict), (dn, True)], [(_neg(n), strict), (_neg(dn), True)]]


def _fm(cons: list[tuple[dict, bool]], names: list[str]) -> dict | None:
    """A rational point with lin > 0 / >= 0 for every (lin, strict) in cons, or None if there is none: Fourier-
    Motzkin elimination in exact rationals (a positive combination of two inequalities is strict if either is,
    which keeps the elimination exact over Q with strict and non-strict ones), then back-substitution."""
    levels, cur = [], cons
    for x in names:
        levels.append((x, cur))
        lo = [c for c in cur if c[0].get(x, 0) > 0]
        hi = [c for c in cur if c[0].get(x, 0) < 0]
        nxt = [c for c in cur if not c[0].get(x, 0)]
        for (p, sp), (q, sq) in product(lo, hi):
            a, b = p[x], -q[x]
            comb = {k: b * p.get(k, 0) + a * q.get(k, 0) for k in set(p) | set(q) if k != x}
            nxt.append(({k: v for k, v in comb.items() if v}, sp or sq))
        if len(nxt) > FM_CAP:
            raise _Cap(f"more than {FM_CAP} inequalities while eliminating {x}")
        cur = nxt
    for lin, strict in cur:                            # no variable left: constants
        c = lin.get((), 0)
        if c < 0 or (strict and not c):
            return None
    pt: dict = {}
    for x, cs in reversed(levels):
        lows, highs = [], []
        for lin, strict in cs:
            a = lin.get(x, 0)
            if a:
                rest = lin.get((), 0) + sum(v * pt.get(y, 0) for y, v in lin.items() if y not in ((), x))
                (lows if a > 0 else highs).append((-rest / a, strict))
        lo = max(lows, key=lambda t: (t[0], t[1]), default=None)
        hi = min(highs, key=lambda t: (t[0], not t[1]), default=None)
        if lo is None and hi is None:
            pt[x] = Fraction(0)
        elif hi is None:
            pt[x] = lo[0] + 1 if lo[1] else lo[0]
        elif lo is None:
            pt[x] = hi[0] - 1 if hi[1] else hi[0]
        elif lo[0] < hi[0]:
            pt[x] = (lo[0] + hi[0]) / 2
        elif lo[0] == hi[0] and not lo[1] and not hi[1]:
            pt[x] = lo[0]
        else:                                          # cannot happen when the elimination said feasible
            raise _Cap(f"back-substitution found no value of {x}")
    return pt


def _affine_point(conds) -> dict | None:
    """Exact: a point of the domain if every condition is affine (`_cases`) and some case of their sign split is
    feasible over Q (`_fm`), else None if none is. Raises _Cap if a condition is not affine or the caps are passed."""
    cases = [_cases(kind, c) for _, kind, c in conds]
    if any(c is None for c in cases):
        raise _Cap("conditions not affine")
    count = 1
    for c in cases:
        count *= len(c)
    if count > BRANCH_CAP:
        raise _Cap(f"{count} sign cases, more than {BRANCH_CAP}")
    names = _names(conds)
    for pick in product(*cases):
        pt = _fm([x for conj in pick for x in conj], names)
        if pt is not None:
            return pt
    return None


def _domain_point(conds) -> tuple[str, object]:
    """("point", (the point, how it was found)), ("empty", the conflicting conditions: a minimal set by deletion),
    or ("undecided", why). A point is reported only after `_holds` has evaluated every condition at it."""
    try:
        pt, how = _search(conds), "the point search"
        if pt is None:
            pt, how = _affine_point(conds), "Fourier-Motzkin elimination over Q (every condition affine)"
        if pt is not None:
            if not _holds(conds, pt):
                return "undecided", f"the point of {how} does not satisfy the conditions"
            return "point", (pt, how)
        core = list(conds)
        for c in list(core):
            rest = [x for x in core if x is not c]
            if _affine_point(rest) is None:
                core = rest
        return "empty", [t for t, _, _ in core]
    except _Cap as ex:
        return "undecided", str(ex)


def _verified(claim: str, detail: str, wit: dict, assumptions: list, conds) -> dict:
    """The VERIFIED row `detail` says, if the domain it rests on (`conds`) has a point; MALFORMED if it has none;
    UNKNOWN if that is not decided. A claim with no condition is about every state, which exists."""
    if not conds:
        return result("stated_identity", VERIFIED, claim, detail, wit, assumptions)
    assumptions = _shown(assumptions, conds)
    kind, got = _domain_point(conds)
    if kind == "point":
        pt, how = got
        wit["a point of the domain"] = {**checks._fmt(pt), "found by": how}
        return result("stated_identity", VERIFIED, claim, detail, wit, assumptions)
    if kind == "empty":
        return _empty(claim, got, f"{detail}, but a VERIFIED would be about no state", wit, assumptions)
    return result("stated_identity", UNKNOWN, claim,
                  f"{detail}, but the stated domain was not shown to have a point ({got}; no point found by the "
                  "search)", wit, assumptions)


def _empty(claim: str, core: list, why: str, wit: dict, assumptions: list) -> dict:
    """MALFORMED (ill-posed): the domain has no state; `core` names a minimal conflicting set of conditions."""
    wit["empty domain"] = core
    return checks.ill_posed("stated_identity", claim,
                            f"empty domain: no state satisfies all of: {'; '.join(core)} (decided exactly over Q, "
                            f"every condition affine); {why}", wit, assumptions)


def _no_witness(claim: str, detail: str, wit: dict, assumptions: list, conds) -> dict:
    """A non-zero residual with no counterexample found: UNKNOWN, unless the domain (`conds()`, the one a VERIFIED
    would rest on) is decided empty, which makes the claim malformed whatever the residual (MALFORMED). A REFUTED
    needs no such step: its counterexample is a point of the domain."""
    try:
        cs = conds()
    except P.Undecided:
        cs = []
    if cs:
        kind, got = _domain_point(cs)
        if kind == "empty":
            return _empty(claim, got, f"{detail}: the claim is about no state", wit,
                          _shown(assumptions, cs))
    return result("stated_identity", UNKNOWN, claim, detail, wit, assumptions)


# ---------------------------------------------------------------- the amplification form

def _cmul(a, b):
    return a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]


def _cpow(z, k: int):
    if k < 0:
        z, k = (z[0], -z[1]), -k                       # |z| = 1, so z^-1 is the conjugate
    out = (Fraction(1), Fraction(0))
    for _ in range(k):
        out = _cmul(out, z)
    return out


def _ceval(p: P.Poly, nu: Fraction, z) -> tuple[Fraction, Fraction]:
    """p(nu, z) for p a Laurent polynomial in nu and z, z a complex rational on the unit circle."""
    re, im = Fraction(0), Fraction(0)
    for m, c in p.items():
        t = (c, Fraction(0))
        for a, k in m:
            t = _cmul(t, _cpow(z, k)) if a == ("v", "z") else (t[0] * nu ** k, t[1] * nu ** k)
        re, im = re + t[0], im + t[1]
    return re, im


def _amplification(spec: dict, claim: str) -> dict:
    got, bad = linear.coefficients(spec, "stated_identity", claim)
    if bad:
        return {**bad, "status": UNKNOWN if bad["status"] == NOT_APPLICABLE else bad["status"]}
    a, c = got
    symbol = {}
    for k, ck in c.items():
        symbol = P.add(symbol, P.mul(ck, P.power(P.var("z"), k)))
    g = P.from_expr(_stated(spec, "g"))
    if P.variables(g) - {"nu", "z"}:
        return result("stated_identity", UNKNOWN, claim, f"g uses {sorted(P.variables(g) - {'nu', 'z'})}, not only nu, z")
    r = P.add(g, symbol, -1)
    wit = {"nu": f"{a}*lam (a = {a})", "z": "e^{i theta}", "symbol sum_k c_k z^k": P.show(symbol),
           "stated g": P.show(g), "residual g - symbol": P.show(r)}
    assumptions = ["linear constant-coefficient update on a uniform grid; z^-1 = e^{-i theta}"]
    if not r:      # the domain is in nu (and z, |z| = 1, which the conditions do not name): stated conditions only
        return _verified(claim, "g - symbol normalises to 0 as a Laurent polynomial in z", wit, assumptions,
                         _conditions(spec, [], lam=False))
    hit = _amplification_witness(r, _domain(spec))
    if hit is None:
        return _no_witness(claim, "non-zero residual but no witness found", wit, assumptions,
                           lambda: _conditions(spec, [], lam=False))
    nu, z, found = hit
    try:
        v = _replay_amplification(spec, nu, z)
        replay.agree("Re(g - symbol)", found[0], v[0])
        replay.agree("Im(g - symbol)", found[1], v[1])
        t = z[1] / (1 + z[0])                          # tan(theta/2) of the point z = e^{i theta}, |z| = 1
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("stated_identity", ex, claim, wit, assumptions)
    wit["counterexample"] = {"nu": str(nu), "z": f"({z[0]}) + ({z[1]})i", "tan(theta/2)": str(t),
                             "g - symbol": f"({v[0]}) + ({v[1]})i"}
    return result("stated_identity", REFUTED, claim,
                  f"g - symbol = ({v[0]}) + ({v[1]})i != 0 at nu = {nu}, z = e^(i theta) with "
                  f"tan(theta/2) = {t}", wit, assumptions)


def _amplification_witness(r: P.Poly, dom):
    """(nu, z, r(nu, z)) with r != 0 there: a non-zero rational nu in the domain and a rational point z = (re, im)
    of the unit circle; or None. A search on the normal form only: _amplification hands what it returns to
    replay.py before it refutes."""
    for nu in VALUES:
        if not nu or not _inside(dom, {"nu": nu}):
            continue
        for t in TS:
            z = ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))
            v = _ceval(r, nu, z)
            if any(v):
                return nu, z, v
    return None


def _replay_amplification(spec: dict, nu: Fraction, z: tuple) -> tuple[Fraction, Fraction]:
    """g - symbol at the point, by replay.py in exact complex rationals: g(z, nu) as the spec writes it
    (replay.complex_value) against sum_k c_k z^k with the c_k from the update's response to unit data
    (replay.symbol, lam = nu/a). nu is non-zero and in the stated domain, |z| = 1, and the two differ, or
    Failed."""
    replay.require("nu is non-zero", nu, "!=", 0)
    replay.inside(_domain_as_written(spec), {"nu": nu})
    replay.require("z is on the unit circle, |z|^2 = 1", z[0] * z[0] + z[1] * z[1], "==", 1)
    g = replay.complex_value(_stated(spec, "g"), {"nu": nu, "z": z})
    s = replay.symbol(intern(checks.update(spec)), nu / replay.speed(checks.pde_flux(spec)), z)
    if g == s:
        raise replay.Failed(f"the violated relation: g = ({g[0]}) + ({g[1]})i is the symbol at the point")
    return g[0] - s[0], g[1] - s[1]


# ---------------------------------------------------------------- the check

def stated_identity(spec: dict) -> dict:
    block = spec.get("claims", {}).get("stated_identity")
    if block is None:
        return result("stated_identity", NOT_APPLICABLE, "stated identity", "no claims.stated_identity block")
    form = block.get("form")
    claim = f"stated identity ({form}): LHS - RHS = 0 for all states in the stated domain"
    if form not in FORMS:
        return result("stated_identity", UNKNOWN, claim, f"unknown form {form!r}; known: {FORMS}")
    if form == "flux_equality":
        from . import flux_equality                    # it builds on this module's helpers
        return flux_equality.check(spec)
    try:
        if form == "amplification":
            return _amplification(spec, claim)
        lhs, rhs, words = _sides(spec, form)
        claim = f"stated identity ({form}): {words}, for all states in the stated domain"
        N, Dn, divides = reduced(_sub(lhs, rhs))
        written = _written_denominators(_sub(lhs, rhs))
        dom = _domain(spec)
        conds = _conditions(spec, [lhs, rhs], lam=True) if not N else []
    except P.Undecided as ex:
        return result("stated_identity", UNKNOWN, claim, str(ex))
    wit = {"residual LHS - RHS": P.show(N) + ("" if Dn == P.const(1) else f" over {P.show(Dn)}")}
    assumptions = [DENOMINATORS] if divides else []
    if block.get("domain"):
        assumptions.append("states in the domain " + ", ".join(block["domain"]))
    if not N:
        return _verified(claim, "LHS - RHS normalises to 0", wit, assumptions, conds)
    names = P.variables(N) | P.variables(Dn)
    for n, d, _ in dom:                # the point must give every condition a value (N = 1 with "u > 0" raised)
        names |= P.variables(n) | P.variables(d)
    for a, b in written:               # a variable that cancelled from the residual still has to be non-zero
        names |= P.variables(a) | P.variables(b)
    if "lam" in names:                 # also a lam that cancelled: replay.compare asks lam > 0 of any point with lam
        dom.append((P.var("lam"), P.const(1), True))
        assumptions.append(LAM)
    hit = _witness(N, Dn, dom, names, written)
    if hit is None:
        return _no_witness(claim, "non-zero residual but no witness found in the domain", wit, assumptions,
                           lambda: _conditions(spec, [lhs, rhs], lam=True))
    pt, val = hit
    try:
        full = checks._completed(pt, lhs, rhs)
        region = _domain_as_written(spec) + ([("lam = dt/dx > 0", 0, "<", var("lam"))] if "lam" in full else [])
        a, b = replay.compare(lhs, "!=", rhs, full, region)
        replay.agree("LHS - RHS", val, a - b)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("stated_identity", ex, claim, wit, assumptions)
    val = a - b
    wit["counterexample"] = {"point": checks._fmt(pt), "LHS - RHS": str(val)}
    return result("stated_identity", REFUTED, claim, f"LHS - RHS = {val} != 0 at {checks._fmt(pt)}", wit, assumptions)
