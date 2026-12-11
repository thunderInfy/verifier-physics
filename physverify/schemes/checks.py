"""Exact structural checks for 1D three-point schemes u_t + f(u)_x = 0 (and five-point ones).

Stencil variables: um1, u0, up1 (u_{i-1}^n, u_i^n, u_{i+1}^n) and lam = dt/dx. A numerical
flux F is written in uL, uR. A wider scheme may also use um2, up2 (u_{i-2}^n, u_{i+2}^n) and a flux
F(uLL, uL, uR, uRR) = F_{i+1/2}(u_{i-1}, u_i, u_{i+1}, u_{i+2}); three-point specs are handled
exactly as before (`stencil_of`), and the limited schemes' own checks are in `limiters.py`. Every check returns a plain dict with an explicit witness
(a normal form, a recovered flux, a coefficient list, or an exact rational counterexample),
so each verdict can later be replayed as a Lean certificate.

The entropy check (`entropy_stability`) is Tadmor's semi-discrete inequality: exact, but it says
nothing about the time discretisation.

Statuses: VERIFIED (exact identity or exact inequality certificate), REFUTED (exact rational
counterexample, re-evaluated in Fraction arithmetic), UNKNOWN (outside the decided fragment),
NOT_APPLICABLE. No verdict here ever rests on a floating-point number.
"""

from __future__ import annotations

import random
from fractions import Fraction
from itertools import combinations
from math import comb

from .. import core, limits
from ..expr import E, diff, intern, lit, parse, substitute, to_str, var, variables as expr_variables
from . import poly as P, replay, univariate

VERIFIED, REFUTED, UNKNOWN, NOT_APPLICABLE = "VERIFIED", "REFUTED", "UNKNOWN", "NOT_APPLICABLE"
# The label of an exact verdict that no accepted Lean theorem stands behind: decided in exact rational arithmetic
# by this package, not replayed in Lean (for most checks no replay exists or is planned; lean_cert.py upgrades
# the label where one exists and Lean accepts it).
EXACT = "exact (Python Fraction arithmetic; not replayed in Lean)"
# The same label as it read up to and including commit 3ba4846 on main ("pending" promised a replay). Result
# files recorded before the rename keep it and are not rewritten (the measured Lean stores, the held-out
# verdicts); code that reads a recorded label goes through `is_exact_label`.
EXACT_BEFORE_3ba4846 = "exact (Python Fraction arithmetic; Lean certificate pending)"


def is_exact_label(guarantee: str) -> bool:
    """Is this guarantee the exact-Python label, under its current or its earlier wording, with or without
    caveats after it ("; semi-discrete inequality only, ...")?"""
    return any(guarantee == b or guarantee.startswith(b + "; ") for b in (EXACT, EXACT_BEFORE_3ba4846))


STENCIL = ("um1", "u0", "up1")
STENCIL5 = ("um2", "um1", "u0", "up1", "up2")                  # u_{i-2}, ..., u_{i+2}
OFFSET5 = {name: k - 2 for k, name in enumerate(STENCIL5)}
FLUX_ARGS = {"uLL": -1, "uL": 0, "uR": 1, "uRR": 2}            # F_{i+1/2}(u_{i-1}, u_i, u_{i+1}, u_{i+2})


def stencil_of(names) -> tuple:
    """The three-point stencil if `names` uses no u_{i-2}, u_{i+2}, else the five-point one, so every
    three-point spec is handled (and reported) exactly as before."""
    return STENCIL if not set(names) & {"um2", "up2"} else STENCIL5


def _at_interface(shift: int) -> dict:
    """Flux arguments at the interface i + shift + 1/2, as stencil variables."""
    return {x: var(STENCIL5[k + shift + 2]) for x, k in FLUX_ARGS.items()}


def result(check, status, claim, detail="", witness=None, assumptions=()):
    return {"check": check, "status": status, "guarantee": EXACT if status in (VERIFIED, REFUTED) else "",
            "claim": claim, "detail": detail, "witness": witness or {}, "assumptions": list(assumptions)}


# What a replay can end with other than its numbers: replay.Failed (the reason), or an exception because the
# search handed over something that is no witness at all (a missing field, a text that is no number). All of
# them withhold.
NOT_CONFIRMED = (replay.Failed, replay.OutsideFragment, KeyError, ValueError, TypeError, ZeroDivisionError)


ILL_POSED = "ill-posed: "
# The verdict of the theory layer for input that breaks the contract (physverify/core.py; judge.py gives it to an
# ill-dimensioned theory). The schemes layer uses the same word for ill-posed input; it is not a new class, and
# it is never UNKNOWN: UNKNOWN says the checker could not decide (coverage), MALFORMED that there is nothing to
# decide.
MALFORMED = core.MALFORMED


def ill_posed(check, claim, why, witness=None, assumptions=()):
    """The row of ill-posed input: the claim is about an empty set (a range with lo > hi, a bound of the wrong
    sign), its data are not what the claim kind says (an entropy pair that is none, a non-convex entropy), or an
    expression it needs has a value at no state (`schemes.check`, the `defined` row). MALFORMED, with the reason
    ("ill-posed: ...") and the exact witness (the empty range, the bound, the rational point and the values
    replayed there, the subexpression): never VERIFIED, never REFUTED, never UNKNOWN, never an exception. A
    well-formedness no, in the differential test's words (benchmark/differential/ENCODING.md, section 2)."""
    return result(check, MALFORMED, claim, ILL_POSED + why, witness, assumptions)


def empty_range(check, claim, key, lo, hi):
    """`ill_posed` for a claimed range [lo, hi] with lo > hi (no nu in it)."""
    return ill_posed(check, claim, f"empty CFL range: claims.{key} = [{lo}, {hi}] has lo > hi, so the claim is "
                     "about no nu", {"range": [str(lo), str(hi)]})


def negative_bound(check, claim, key, c):
    """`ill_posed` for a claimed bound c < 0 on lam*|.| (no state with lam > 0 meets it)."""
    return ill_posed(check, claim, f"empty set of states: claims.{key} = {c} < 0, and lam*|x| <= {c} holds for no "
                     "state", {"bound": str(c)})


def no_value(ex) -> bool:
    """Did a replay fail because the spec's expressions have no value at the witness (a denominator the spec
    writes vanishes there, e.g. lam = 0 at nu = 0, or a square root is irrational)? Such a point is no state of
    the claim, so a search moves on to another candidate instead of withdrawing the refutation."""
    return isinstance(ex, ZeroDivisionError) or (isinstance(ex, replay.Failed) and str(ex).startswith("no value at the point"))


def off_denominators(confirm, candidates: list, negative, lo: Fraction, hi: Fraction):
    """(x, confirm(x)) for the first candidate nu in [lo, hi] that `confirm` (an exact replay) accepts. A
    candidate where the replay finds no value (`no_value`: a denominator of the spec vanishes there, as lam
    does at nu = 0) is passed over; the order is the search's own, so a witness that replayed before is the
    one found now. When all are used up, rational points near each one, inside [lo, hi] and off 0, where
    `negative` (the search's own test on the normal form) still holds are tried. Any other failed replay ends
    the search with that failure, as before; if every candidate has no value, the first such failure is
    raised. The judge stays the replay: nothing here is a verdict."""
    first = None
    order = list(candidates)
    for x in order:
        try:
            return x, confirm(x)
        except NOT_CONFIRMED as ex:
            if not no_value(ex):
                raise
            first = first or ex
    for x in order:
        for k in range(1, 41):
            for y in (x + (hi - lo) / 2 ** k, x - (hi - lo) / 2 ** k):
                if y == 0 or not lo <= y <= hi or not negative(y):
                    continue
                try:
                    return y, confirm(y)
                except NOT_CONFIRMED as ex:
                    if not no_value(ex):
                        raise
    raise first


def unconfirmed(check, ex, claim, witness=None, assumptions=()):
    """The row of a refutation whose witness replay.py did not confirm: UNKNOWN, never REFUTED."""
    why = ex if isinstance(ex, (replay.Failed, str)) else f"the witness cannot be read ({type(ex).__name__}: {ex})"
    return result(check, UNKNOWN, claim, f"witness not confirmed by replay: {why}", witness, assumptions)


def _expr(spec: dict, s: str) -> E:
    return substitute(parse(s), {k: lit(limits.fraction(v)) for k, v in spec.get("params", {}).items()})


def pde_flux(spec: dict) -> E:
    return _expr(spec, spec["pde"]["flux"])


def numerical_flux(spec: dict) -> E | None:
    s = spec["scheme"].get("numerical_flux")
    return _expr(spec, s) if s else None


def update(spec: dict) -> E:
    """u_i^{n+1} as an expression in um1, u0, up1, lam (and um2, up2 for a wider stencil). A numerical
    flux is two-point, F(uL, uR), or up to four-point, F(uLL, uL, uR, uRR) = F_{i+1/2}(u_{i-1}, u_i,
    u_{i+1}, u_{i+2})."""
    F = numerical_flux(spec)
    if F is None:
        return _expr(spec, spec["scheme"]["update"])
    at = lambda shift: substitute(F, _at_interface(shift))
    return E("sub", (var("u0"), E("mul", (var("lam"), E("sub", (at(0), at(-1)))))))


def _points(names, n=200, seed=0):
    rng = random.Random(seed)
    yield {v: Fraction(1) for v in names}
    for _ in range(n):
        yield {v: Fraction(rng.choice([1, -1]) * rng.randint(1, 9), rng.randint(1, 4)) for v in names}


def _nonzero_point(p: P.Poly, extra=()):
    """An exact rational point where p evaluates to a non-zero value, or None."""
    names = sorted(P.variables(p) | set(extra))
    for pt in _points(names):
        v = P.evaluate(p, pt)
        if v:
            return pt, v
    return None


def _fmt(pt: dict) -> dict:
    return {k: str(v) for k, v in pt.items()}


# ---------------------------------------------------------------- conservation

def telescoping(H: P.Poly) -> tuple[P.Poly, P.Poly]:
    """Candidate flux potential Phi(x, y) with H - u0 = Phi(u0, up1) - Phi(um1, u0).

    If such Phi exists for D = H - u0, then D(0, x, y) + D(0, 0, x) = Phi(x, y) - Phi(0, 0),
    so this candidate is the only one up to a constant. Returns (Phi, residual); the update is
    in flux form exactly when the residual normal form is 0.
    """
    D = P.add(H, P.var("u0"), -1)
    z, x, y = P.const(0), P.var("_x"), P.var("_y")
    phi = P.add(P.subst(D, {"um1": z, "u0": x, "up1": y}), P.subst(D, {"um1": z, "u0": z, "up1": x}))
    at = lambda a, b: P.subst(phi, {"_x": P.var(a), "_y": P.var(b)})
    return phi, P.add(D, P.add(at("u0", "up1"), at("um1", "u0"), -1), -1)


def telescoping_wide(e: E) -> tuple[P.Poly, P.Poly, list]:
    """`telescoping` for a stencil u_{i+kmin}, ..., u_{i+kmax} (kmin >= -2, kmax <= 2), given the update
    as an expression e: the candidate Phi(y_1, ..., y_m), m = kmax - kmin, on the window
    u_{i+kmin+1}, ..., u_{i+kmax}, with D = H - u0 = Phi(window at i + 1/2) - Phi(window at i - 1/2).
    If such Phi exists, then sum_{s=0}^{m-1} D(s + 1 zeros, y_1, ..., y_{m-s}) telescopes to
    Phi(y) - Phi(0), so this candidate is the only one up to a constant (for m = 2 it is
    `telescoping`'s). The substitutions are made in the expression and the residual
    D - (Phi(at i + 1/2) - Phi(at i - 1/2)) is normalised once (shared subexpressions are normalised
    once, which keeps nested limiters cheap). Returns (Phi in the flux argument names of `FLUX_ARGS`,
    residual normal form, those names in window order)."""
    D = E("sub", (e, var("u0")))
    used = P.variables(P.from_expr(D))
    ks = [OFFSET5[x] for x in STENCIL5 if x in used]
    kmin, kmax = min(ks + [-1]), max(ks + [1])
    slots = [STENCIL5[k + 2] for k in range(kmin, kmax + 1)]
    m = kmax - kmin
    names = [x for x, k in FLUX_ARGS.items() if kmin + 1 <= k <= kmax]
    phi = lit(0)
    for s in range(m):
        vals = [lit(0)] * (s + 1) + [var(x) for x in names[:m - s]]
        phi = E("add", (phi, substitute(D, dict(zip(slots, vals)))))
    at = lambda shift: substitute(phi, {x: var(STENCIL5[FLUX_ARGS[x] + shift + 2]) for x in names})
    return P.from_expr(phi), P.from_expr(E("sub", (D, E("sub", (at(0), at(-1)))))), names


def periodic_change(H: P.Poly, state: list, lam) -> Fraction | None:
    """sum_i (u_i^{n+1} - u_i^n) on a periodic grid, exactly (None if a sqrt is irrational)."""
    n, total = len(state), Fraction(0)
    for i in range(n):
        v = P.evaluate(H, {**{x: state[(i + k) % n] for x, k in OFFSET5.items()}, "lam": lam})
        if v is None:
            return None
        total += v - state[i]
    return total


def conservation(spec: dict) -> dict:
    claim = "discrete conservation on a periodic grid: sum_i (u_i^{n+1} - u_i^n) = 0"
    try:
        e = update(spec)
        H = P.from_expr(e)
        wide = stencil_of(P.variables(H)) == STENCIL5
        phi, residual = telescoping(H) if not wide else telescoping_wide(e)[:2]
    except P.Undecided as ex:
        return result("conservation", UNKNOWN, claim, str(ex))
    if not residual and wide:
        F = P.scale(P.mul(phi, P.inverse(P.var("lam"))), -1)
        rng = random.Random(1)
        state = [Fraction(rng.randint(-20, 20), rng.randint(1, 7)) for _ in range(9)]
        return result("conservation", VERIFIED, claim,
                      "update telescopes: u_i^{n+1} - u_i^n = -lam*(F_{i+1/2} - F_{i-1/2}) with "
                      "F_{i+1/2} = F(uLL, uL, uR, uRR) at (u_{i-1}, u_i, u_{i+1}, u_{i+2})",
                      {"recovered_flux": P.show(F), "residual_normal_form": "0",
                       "spot_check": {"state": [str(s) for s in state], "lam": "1/3",
                                      "sum_change": str(periodic_change(H, state, Fraction(1, 3)))}},
                      ["lam = dt/dx != 0"])
    if not residual:
        F = P.scale(P.mul(P.subst(phi, {"_x": P.var("uL"), "_y": P.var("uR")}), P.inverse(P.var("lam"))), -1)
        rng = random.Random(1)
        state = [Fraction(rng.randint(-20, 20), rng.randint(1, 7)) for _ in range(7)]
        return result("conservation", VERIFIED, claim,
                      "update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i))",
                      {"recovered_flux": P.show(F), "flux_potential_Phi(_x,_y)": P.show(phi),
                       "residual_normal_form": "0",
                       "spot_check": {"state": [str(s) for s in state], "lam": "1/3",
                                      "sum_change": str(periodic_change(H, state, Fraction(1, 3)))}},
                      ["lam = dt/dx != 0"])
    hit = _changing_state(H)
    if hit is None:
        return result("conservation", UNKNOWN, claim,
                      f"telescoping residual {P.show(residual)} is non-zero but no counterexample found")
    state, lam, d = hit
    try:
        replay.require("lam is non-zero", lam, "!=", 0)
        got = replay.sum_change({"u": intern(e)}, [{"u": s} for s in state], {"lam": lam})["u"]
        replay.agree("the total change", d, got)
        replay.require("the total changes", got, "!=", 0)
    except NOT_CONFIRMED as ex:
        return unconfirmed("conservation", ex, claim)
    return result("conservation", REFUTED, claim,
                  f"update is not in flux form (telescoping residual {P.show(residual)}); "
                  f"total changes by {got} on the periodic state below",
                  {"telescoping_residual": P.show(residual), "state": [str(s) for s in state],
                   "lam": str(lam), "sum_change": str(got)})


def _changing_state(H: P.Poly):
    """(periodic state, lam, total change != 0), or None. A search on the normal form only: conservation hands
    what it returns to replay.py before it refutes."""
    rng = random.Random(2)
    for n in (3, 4, 5, 6):
        for _ in range(50):
            state = [Fraction(rng.randint(-9, 9), rng.randint(1, 3)) for _ in range(n)]
            lam = Fraction(rng.randint(1, 4), rng.randint(1, 4))
            d = periodic_change(H, state, lam)
            if d:
                return state, lam, d
    return None


# ---------------------------------------------------------------- consistency

def consistency(spec: dict) -> dict:
    claim = "consistency: F(u, u) = f(u)"
    try:
        f = P.from_expr(pde_flux(spec))
        F = numerical_flux(spec)
        if F is not None:
            F, how = P.from_expr(F), "declared numerical flux"
        else:
            e = update(spec)
            H = P.from_expr(e)
            wide = stencil_of(P.variables(H)) == STENCIL5
            phi, residual = telescoping(H) if not wide else telescoping_wide(e)[:2]
            if residual:
                return result("consistency", NOT_APPLICABLE, claim, "update is not in flux form, so it has no numerical flux")
            if not wide:
                phi = P.subst(phi, {"_x": P.var("uL"), "_y": P.var("uR")})
            F = P.scale(P.mul(phi, P.inverse(P.var("lam"))), -1)
            zero = {x: 0 for x in FLUX_ARGS}
            F = P.add(F, P.const(P.evaluate(f, {"u": 0}) - (P.evaluate(F, {**zero, "lam": 1}) or 0)))
            how = "flux recovered from the update (fixed up to a constant by F(0,0) = f(0))"
        Fuu = P.subst(F, {x: P.var("u") for x in FLUX_ARGS})
        r = P.add(Fuu, f, -1)
    except P.Undecided as ex:
        return result("consistency", UNKNOWN, claim, str(ex))
    wit = {"F(u,u)": P.show(Fuu), "f(u)": P.show(f), "residual_normal_form": P.show(r), "flux": how}
    if not r:
        return result("consistency", VERIFIED, claim, "F(u,u) - f(u) normalizes to 0", wit,
                      ["sqrt arguments are sums of even powers, so sqrt(p)^2 = p"] if "sqrt" in wit["F(u,u)"] else [])
    hit = _nonzero_point(r)
    if hit is None:
        return result("consistency", UNKNOWN, claim, f"residual {P.show(r)} not decided", wit)
    pt, v = hit
    try:
        Fuu, fu = _diagonal_values(spec, pt)
        replay.agree("F(u,u) - f(u)", v, Fuu - fu)
    except NOT_CONFIRMED as ex:
        return unconfirmed("consistency", ex, claim, wit)
    v = Fuu - fu
    wit.update(point=_fmt(pt), residual_value=limits.printable(v))
    return result("consistency", REFUTED, claim, f"F(u,u) - f(u) = {limits.printable(v)} at {_fmt(pt)}", wit)


def _completed(pt: dict, *exprs) -> dict:
    """pt with the value 1 for every symbol the expressions write that the search left out (a symbol that
    cancelled in the normal form): the replay evaluates the expressions as written and needs them all."""
    return {**{x: Fraction(1) for e in exprs for x in expr_variables(e)}, **pt}


def _diagonal_values(spec: dict, pt: dict) -> tuple[Fraction, Fraction]:
    """(F(u, u), f(u)) at the refuting point of `consistency`, by replay.py from the spec's expressions: the
    declared numerical flux with every argument u, or the flux the update telescopes to
    (replay.recovered_diagonal, base state 0). The point has no zero coordinate and the two differ, or Failed."""
    f, F = pde_flux(spec), numerical_flux(spec)
    if F is not None:
        Fuu = substitute(F, {x: var("u") for x in FLUX_ARGS})
        return replay.compare(Fuu, "!=", f, _completed(pt, Fuu, f), nonzero=True)
    e = intern(update(spec))
    env = _completed(pt, e, f)
    ks = [OFFSET5[x] for x in STENCIL5 if x in env]
    slots = [s for s, k in replay.SLOTS.items() if min(ks + [-1]) <= k <= max(ks + [1])]
    rest = {k: v for k, v in env.items() if k not in STENCIL5}
    q = {"u": rest.pop("u", Fraction(1))}
    Fuu = replay.recovered_diagonal(e, f, "u", q, {"u": Fraction(0)}, rest, slots)
    return replay.compare(Fuu, "!=", f, {**rest, **q}, nonzero=True)


# ---------------------------------------------------------------- entropy stability (semi-discrete, Tadmor)

SEMI_DISCRETE = ("semi-discrete only: the inequality is for the method of lines du_i/dt = -(F_{i+1/2} - F_{i-1/2})/dx; "
                 "the time discretisation is not covered (forward Euler can produce entropy), so the fully "
                 "discrete scheme is not certified")
ENTROPY_EXACT = EXACT + "; semi-discrete inequality only, time stepping not certified"
_VALUES = [Fraction(x) for x in (0, 1, -1, 2, -2, "1/2", "-1/2", 3, -3, "1/3", "-1/3", "3/2", "-3/2")]


def entropy_pair(spec: dict) -> tuple[E, E, str]:
    """(eta, q) in u: declared in claims.entropy, or (u^2/2, u^3/3) when the flux is Burgers' u^2/2."""
    c = spec["claims"]["entropy_stability"]
    if "eta" in c:
        return _expr(spec, c["eta"]), _expr(spec, c["q"]), "declared"
    if P.add(P.from_expr(pde_flux(spec)), P.from_expr(parse("u^2/2")), -1):
        raise P.Undecided("no entropy pair declared and the flux is not Burgers' u^2/2")
    return parse("u^2/2"), parse("u^3/3"), "default for Burgers"


def _key(p: P.Poly) -> tuple:
    return tuple(sorted(p.items(), key=P._key))


class _Split(Exception):
    def __init__(self, p):
        self.p = p


def sign_cells(e: E) -> list[tuple[P.Poly, list]]:
    """Split every |x| = sqrt(x^(2k)) in e into sign cases. Returns [(poly, atoms)]: on the closed
    cell {a >= 0 for a in atoms} the expression equals poly, and the cells cover every (uL, uR).
    The same |x| (or |-x|) gets the same sign throughout, so nested and repeated atoms are consistent."""
    def hook(assign):
        def h(node, rec):
            a = node.args[0]
            if a.kind != "powi" or a.q % 2:
                raise P.Undecided("square root of something other than an even power")
            x = P.power(rec(a.args[0]), a.q // 2)
            if set(x) <= {()}:
                return P.const(abs(x.get((), Fraction(0))))
            for key, sgn in ((_key(x), 1), (_key(P.scale(x, -1)), -1)):
                if key in assign:
                    return P.scale(x, sgn * assign[key][1])
            raise _Split(x)
        return h
    todo, out = [{}], []
    while todo:
        assign = todo.pop(0)
        try:
            p = P.from_expr(e, hook(assign))
        except _Split as s:
            todo += [{**assign, _key(s.p): (s.p, sgn)} for sgn in (1, -1)]
            if len(out) + len(todo) > limits.MAX_SIGN_CELLS:
                raise P.Undecided(f"more than {limits.MAX_SIGN_CELLS} sign cells (limits.MAX_SIGN_CELLS: |.| nested "
                                  "or repeated on independent arguments; the cells are not pruned)")
            continue
        out.append((p, [P.scale(x, sgn) for x, sgn in assign.values()]))
    return out


def _affine(a: P.Poly):
    """(cL, cR, c0) with a = cL*uL + cR*uR + c0 and the c's free of uL, uR; None if a is not affine."""
    out = {"uL": {}, "uR": {}, "": {}}
    for m, c in a.items():
        d = dict(m)
        if any(x[0] == "s" and P.variables(dict(x[1])) & {"uL", "uR"} for x in d):
            return None
        eL, eR = d.pop(("v", "uL"), 0), d.pop(("v", "uR"), 0)
        if eL < 0 or eR < 0 or eL + eR > 1:
            return None
        k = "uL" if eL else "uR" if eR else ""
        out[k] = P.add(out[k], {P._mono(d): c})
    return out["uL"], out["uR"], out[""]


def _change_of_variables(c1, c2):
    """uL, uR in terms of _s = a1 and _t = a2 (a1, a2 affine), if the determinant is a monomial."""
    (l1, r1, o1), (l2, r2, o2) = c1, c2
    det = P.add(P.mul(l1, r2), P.mul(r1, l2), -1)
    if not det:
        return None
    try:
        inv = P.inverse(det)
    except P.Undecided:
        return None
    s, t = P.add(P.var("_s"), o1, -1), P.add(P.var("_t"), o2, -1)
    return {"uL": P.mul(inv, P.add(P.mul(r2, s), P.mul(r1, t), -1)),
            "uR": P.mul(inv, P.add(P.mul(l1, t), P.mul(l2, s), -1))}


def certify_nonneg(T: P.Poly, atoms: list) -> dict | None:
    """A certificate that T >= 0 on {a >= 0 for a in atoms} (lam > 0), or None.

    Either T is non-negative by its form (positive coefficients, even powers of uL and uR, any
    power of lam, square roots), or after the linear change of variables _s = a1, _t = a2 it is
    non-negative by form with _s >= 0 and, if a2 is an atom, _t >= 0 (otherwise a2 is one of the
    free coordinates uL, uR, uR - uL and _t must occur to even powers)."""
    if P.nonneg_by_form(T, positive={"lam"}):
        return {"coordinates": "uL, uR", "in_coordinates": P.show(T)}
    free = [P.var("uL"), P.var("uR"), P.add(P.var("uR"), P.var("uL"), -1)]
    cands = [(a, _affine(a), True) for a in atoms] + [(a, _affine(a), False) for a in free]
    cands = [x for x in cands if x[1] is not None]
    for i, (a1, c1, n1) in enumerate(cands):
        if not n1:
            break
        for a2, c2, n2 in cands[i + 1:]:
            sub = _change_of_variables(c1, c2)
            if sub is None:
                continue
            T2 = P.subst(T, sub)
            if P.nonneg_by_form(T2, nonneg={"_s"} | ({"_t"} if n2 else set()), positive={"lam"}):
                return {"coordinates": f"_s = {P.show(a1)} >= 0, _t = {P.show(a2)}" + (" >= 0" if n2 else " (free)"),
                        "uL": P.show(sub["uL"]), "uR": P.show(sub["uR"]), "in_coordinates": P.show(T2)}
    return None


def _cfl_atoms(spec: dict) -> list:
    c = spec["claims"]["entropy_stability"].get("cfl")
    if c is None:
        return []
    c = P.const(Fraction(c))
    return [P.add(c, P.mul(P.var("lam"), P.var(x)), s) for x in ("uL", "uR") for s in (-1, 1)]


def _show_atom(a: P.Poly) -> str:
    return f"{P.show(a)} >= 0"


def entropy_stability(spec: dict) -> dict:
    """Tadmor's semi-discrete entropy-stability test for a numerical flux F(uL, uR).

    With entropy variable v = eta'(u) and potential psi = v f - q, the entropy-conservative flux is
    F* = [psi]/[v] ([.] = right minus left). The interface between states uL, uR produces entropy
    [v] F - [psi] = [v](F - F*), so the semi-discrete scheme is entropy stable (d/dt sum eta(u_i) dx
    <= boundary terms) iff Q = -[v](F - F*) >= 0 for all states. We certify Q >= 0 exactly, cell by
    cell after splitting |x| into sign cases, or find an exact rational point with Q < 0."""
    cfl = spec["claims"]["entropy_stability"].get("cfl")
    claim = ("semi-discrete entropy stability (Tadmor): Q = -(v(uR) - v(uL))*(F(uL, uR) - F*(uL, uR)) >= 0 "
             "for all uL, uR" + (f" with lam*|uL|, lam*|uR| <= {cfl}" if cfl else ""))
    assumptions = [SEMI_DISCRETE] + ([f"lam*|uL|, lam*|uR| <= {cfl} (a CFL-type bound on the states)"] if cfl else [])
    if cfl is not None:
        try:
            c = Fraction(cfl)
        except (ValueError, ZeroDivisionError, TypeError) as ex:
            return result("entropy_stability", UNKNOWN, claim, f"claims.entropy_stability.cfl = {cfl!r} is no number ({ex})")
        if c < 0:
            return negative_bound("entropy_stability", claim, "entropy_stability.cfl", c)
    try:
        F_e = numerical_flux(spec)
        if F_e is None:
            return result("entropy_stability", NOT_APPLICABLE, claim, "no numerical flux declared")
        if P.variables(P.from_expr(F_e)) & {"uLL", "uRR"}:
            return result("entropy_stability", UNKNOWN, claim, "Tadmor's check covers two-point fluxes F(uL, uR) only")
        eta, q, how = entropy_pair(spec)
        f_e = pde_flux(spec)
        f, v = P.from_expr(f_e), P.from_expr(diff(eta, "u"))
        compat = P.add(P.from_expr(diff(q, "u")), P.mul(v, P.from_expr(diff(f_e, "u"))), -1)
        if compat:
            return _not_a_pair(claim, eta, q, f_e, compat, assumptions)
        convex = _convexity(eta)
        if convex is not True:
            return _not_convex(claim, eta, convex, assumptions)
        psi = P.add(P.mul(v, f), P.from_expr(q), -1)
        at = lambda p, x: P.subst(p, {"u": P.var(x)})
        jv, jpsi = (P.add(at(p, "uR"), at(p, "uL"), -1) for p in (v, psi))
        F = P.from_expr(F_e)
        # Q = -[v](F - F*) = [psi] - [v] F, as [v] F* = [psi]: Q is formed without the division by [v] (a
        # polynomial in uL, uR whenever F is), the same expression `_entropy_production` replays and the Lean
        # statement of a refutation writes (lean_cert.refutation_obligations)
        Q = P.add(jpsi, P.mul(jv, F), -1)
        cells = sign_cells(F_e)
    except P.Undecided as ex:
        return result("entropy_stability", UNKNOWN, claim, str(ex))
    if "lam" in P.variables(Q):
        assumptions.append("lam = dt/dx > 0 is a fixed parameter of the flux")
    if any(atoms for _, atoms in cells):
        assumptions.append("|x| = sqrt(x^2) is split into the cases x >= 0 and x <= 0")
    wit = {"entropy_pair": {"eta": to_str(eta), "q": to_str(q), "source": how, "v = eta'": P.show(v),
                            "psi = v*f - q": P.show(psi), "q' - eta'*f'": "0", "eta''": convex_note(eta)},
           "F_star = [psi]/[v]": _f_star(jv, jpsi), "Q": P.show(Q)}
    cons = _cfl_atoms(spec)
    try:        # divide_difference puts uR = uL + h into Q: a flux with 1/uR is then outside the fragment
        D = P.divide_difference(Q, "uL", "uR", 2)
        cert = None if D is None else certify_nonneg(D, cons)
        if cert:
            wit.update({"D = Q/(uR - uL)^2": P.show(D), "certificate": cert})
            return _entropy_result(VERIFIED, claim, "Q = (uR - uL)^2 * D with D >= 0 (certificate below)", wit, assumptions)
        rows, failed, near = [], [], []
        for Fc, atoms in cells:
            Qc = P.add(jpsi, P.mul(jv, Fc), -1)
            Dc = P.divide_difference(Qc, "uL", "uR", 2)
            target = Dc if Dc is not None else Qc
            c = certify_nonneg(target, atoms + cons)
            if c is None and (bd := box_decide(target, atoms + cons)):
                c = bd["certificate"] if bd["nonneg"] else None
                near += [] if bd["nonneg"] else bd["points"]
            row = {"cell": [_show_atom(a) for a in atoms + cons], "F": P.show(Fc), "Q": P.show(Qc)}
            if Dc is not None:
                row["D = Q/(uR - uL)^2"] = P.show(Dc)
            else:
                row["certified"] = "Q itself (not divisible by (uR - uL)^2 on this cell)"
            rows.append({**row, "certificate": c or "none found"})
            if c is None:
                failed.append(len(rows) - 1)
    except P.Undecided as ex:
        return result("entropy_stability", UNKNOWN, claim, str(ex), wit, assumptions)
    wit["cells"] = rows
    if not failed:
        return _entropy_result(VERIFIED, claim, f"Q >= 0 certified on each of {len(rows)} sign cells (they cover the plane)",
                               wit, assumptions)
    hit = _entropy_producing_point(Q, cons) or _entropy_point_near(Q, cons, near)
    if hit is None:
        return result("entropy_stability", UNKNOWN, claim,
                      f"no certificate on sign cells {failed} and no rational point with Q < 0 found (searched: the "
                      "points the exact line decision proposed, a grid of states, random rational states, and states "
                      "uR = u + h near the diagonal, |h| = 2^-k, k <= 30)", wit, assumptions)
    full, found = hit
    try:
        val = _entropy_production(spec, eta, q, full, cfl)
        replay.agree("Q", found, val)
    except NOT_CONFIRMED as ex:
        return unconfirmed("entropy_stability", ex, claim, wit, assumptions)
    pt = {k: v for k, v in full.items() if k != "lam" or "lam" in P.variables(Q)}
    jump_v = P.evaluate(jv, pt)
    wit["counterexample"] = {"point": _fmt(pt), "Q": str(val), "F": str(P.evaluate(F, pt)),
                             "F_star": str(P.evaluate(jpsi, pt) / jump_v) if jump_v else "undefined ([v] = 0 here)",
                             "entropy_production [v]F - [psi]": str(-val)}
    return _entropy_result(REFUTED, claim, f"Q = {val} < 0 at {_fmt(pt)}: this interface produces entropy "
                           f"[v]F - [psi] = {-val} > 0", wit, assumptions)


_W = ("uL", "uR")


def _scale_states(p: P.Poly) -> P.Poly | None:
    """lam^k * p(uL/lam, uR/lam) with k the least that leaves no negative power of lam (w = lam*u, written
    uL, uR again); None if lam is left in it. lam^k > 0, so the sign is kept."""
    q = P.subst(p, {x: P.mul(P.var(x), P.inverse(P.var("lam"))) for x in _W})
    k = -min((dict(m).get(("v", "lam"), 0) for m in q), default=0)
    q = P.mul(q, P.power(P.var("lam"), k))
    return None if "lam" in P.variables(q) else q


def _bidegree(p: P.Poly) -> dict | None:
    """{(i, j): c} with p = sum c uL^i uR^j, or None if p is not a polynomial in uL, uR alone."""
    out = {}
    for m, c in p.items():
        d = dict(m)
        if any(a[0] != "v" or a[1] not in _W or k < 0 for a, k in d.items()):
            return None
        out[(d.get(("v", "uL"), 0), d.get(("v", "uR"), 0))] = c
    return out


def _region(atoms: list, scaled: bool):
    """The region {a >= 0} in the coordinates of `box_decide`: (cone, c) with cone a list of (a0, a1),
    a0*uL + a1*uR >= 0, and |uL|, |uR| <= c (c None: no bound). None if an atom is of another shape, or the
    bounds are not one c for both coordinates on both sides. Unscaled (the target has no lam), an atom with
    lam is a CFL bound that every state meets for lam small enough: it is left out, which leaves a superset."""
    cone, bounds = [], {}
    for a in atoms:
        if "lam" in P.variables(a):
            if not scaled:
                continue
            a = _scale_states(a)
            if a is None:
                return None
        b = _bidegree(a)
        if b is None or any(i + j > 1 for i, j in b):
            return None
        c0, cl, cr = b.get((0, 0), Fraction(0)), b.get((1, 0), Fraction(0)), b.get((0, 1), Fraction(0))
        if not cl and not cr:
            if c0 < 0:
                return None
            continue
        if not c0:
            cone.append((cl, cr))
        elif c0 > 0 and (not cl or not cr):
            x, k = ("uL", cl) if cl else ("uR", cr)
            bounds.setdefault((x, k > 0), set()).add(c0 / abs(k))
        else:
            return None
    if not bounds:
        return cone, None
    values = {min(v) for v in bounds.values()}
    if len(bounds) != 4 or len(values) != 1:
        return None
    return cone, values.pop()


def box_decide(T: P.Poly, atoms: list) -> dict | None:
    """Decide T >= 0 on the cell {a >= 0 for a in atoms} for every lam > 0, exactly, for T of one shape: in
    w = lam*u (or u itself when T has no lam), T is a polynomial in uL, uR whose homogeneous parts have degrees
    m and m + 1 only, the cell is a cone of half-planes through 0 cut by |uL|, |uR| <= c (or by nothing).

    Every point of the plane is x*(1, t) or x*(s, 1) with t, s in [-1, 1], and on that line
    T = x^m (A(t) + x B(t)): linear in x after the factor x^m. On such a line the box is |x| <= c (as |t| <= 1)
    and each cone atom fixes the sign of x, or nothing where it vanishes; so T >= 0 on the line iff a few
    univariate polynomials in t are >= 0 (A, and A + e B at the far end e of each allowed half of the x-range,
    with the sign of x^m; B's sign for an unbounded half). [-1, 1] is cut where a cone atom changes sign, each
    piece and each cut point is decided by `univariate.nonneg_on` (square-free decomposition and Sturm). Returns
    {"nonneg": True, "certificate"} or {"nonneg": False, "point": candidate state (uL, uR, lam)} (the caller
    replays it), or None when T or the cell has another shape."""
    scaled = "lam" in P.variables(T)
    W = _scale_states(T) if scaled else T
    b = None if W is None else _bidegree(W)
    if not b:
        return None
    degs = sorted({i + j for i, j in b})
    if len(degs) > 2 or (len(degs) == 2 and degs[1] != degs[0] + 1):
        return None
    m = degs[0]
    reg = _region(atoms, scaled)
    if reg is None:
        return None
    cone, c = reg
    INF = None
    checked = []
    for which in ("t", "s"):                  # direction (1, t) or (s, 1)
        def coeffs(deg):
            out = [Fraction(0)] * (deg + 1)
            for (i, j), v in b.items():
                if i + j == deg:
                    out[j if which == "t" else i] += v
            return out
        A, B = coeffs(m), (coeffs(m + 1) if len(degs) == 2 else [Fraction(0)])
        lin = [(a0, a1) if which == "t" else (a1, a0) for a0, a1 in cone]      # atom . direction = p + r*t
        cuts = sorted({-p / r for p, r in lin if r and -1 < -p / r < 1})
        pts = [Fraction(-1)] + cuts + [Fraction(1)]
        pieces = [(x, x) for x in cuts] + list(zip(pts, pts[1:]))
        for lo, hi in pieces:
            mid = (lo + hi) / 2
            signs = {(p + r * mid > 0) - (p + r * mid < 0) for p, r in lin}
            halves = [h for h in (1, -1) if -h not in signs]           # x >= 0 allowed unless an atom needs x <= 0
            for h in halves:
                sgn = 1 if h > 0 or m % 2 == 0 else -1
                conds = [("A", univariate.trim([sgn * x for x in A]), Fraction(0))]
                if c is not None:
                    e = h * c
                    conds.append((f"A + ({e})*B", univariate.add([sgn * x for x in A], [sgn * e * x for x in B]), e))
                else:
                    conds.append(("B" if h > 0 else "-B", univariate.trim([sgn * h * x for x in B]), INF))
                for name, poly, e in conds:
                    d = univariate.nonneg_on(poly, lo, hi)
                    checked.append(f"{which} in [{lo}, {hi}], x {'>=' if h > 0 else '<='} 0: {name} >= 0")
                    if d["nonneg"]:
                        continue
                    t = d["counterexample"]["x"]
                    xs = [e] if e else [h * (c if c is not None else Fraction(1)) / 2 ** k for k in range(0, 40)]
                    if e is INF:
                        xs = [Fraction(h * 2 ** k) for k in range(0, 40)]
                    d1 = (Fraction(1), t) if which == "t" else (t, Fraction(1))
                    cands = [{"uL": x * d1[0], "uR": x * d1[1]} for x in xs]
                    return {"nonneg": False, "points": [{**p, "lam": Fraction(1)} if scaled else p for p in cands],
                            "scaled": scaled}
    return {"nonneg": True, "certificate": {
        "method": "lines through 0: T = x^m (A(t) + x B(t)) on x*(1, t) and x*(s, 1), t, s in [-1, 1]; each "
                  "condition decided by square-free decomposition and Sturm (univariate.nonneg_on)",
        "coordinates": "w = lam*u (written uL, uR), T = lam^k * target" if scaled else "uL, uR",
        "T": P.show(W), "m": m, "box": "none" if c is None else f"|uL|, |uR| <= {c}",
        "cone": [f"{a0}*uL + {a1}*uR >= 0" for a0, a1 in cone], "conditions": checked}}


def certify_box(T: P.Poly, atoms: list) -> dict | None:
    """The certificate of `box_decide` when it decides T >= 0, else None."""
    d = box_decide(T, atoms)
    return d["certificate"] if d and d["nonneg"] else None


def _f_star(jv: P.Poly, jpsi: P.Poly) -> str:
    """The entropy-conservative flux F* = [psi]/[v], shown for information where the normal form can write it
    ([v]/(uR - uL) a monomial); the check itself works on Q = [psi] - [v] F and never forms F*."""
    try:
        g, h = (P.divide_difference(p, "uL", "uR", 1) for p in (jv, jpsi))
        if g is not None and h is not None:
            return P.show(P.mul(h, P.inverse(g)))
    except P.Undecided:
        pass
    return "not written: [psi]/[v] is no polynomial here (Q = [psi] - [v] F is used)"


def _in_u(p: P.Poly) -> list | None:
    """[c_0, c_1, ...] with p = sum_j c_j u^j, or None if p is not a polynomial in u alone."""
    if P.variables(p) - {"u"} or any(a[0] != "v" or k < 0 for m in p for a, k in m):
        return None
    c = [Fraction(0)] * (1 + max((k for m in p for _, k in m), default=0))
    for m, v in p.items():
        c[m[0][1] if m else 0] += v
    return c


def _convexity(eta: E):
    """Decide eta'' >= 0 for every real u. True; or ("negative", u, eta''(u)) with eta''(u) < 0 at a rational u
    (by exact substitution); or ("undecided", why). For eta'' a polynomial in u: every real root lies inside
    (-B, B), B = 1 + max |c_i / c_n| (Cauchy's bound), so eta'' >= 0 on the line iff it is >= 0 on [-B, B]
    (`univariate.nonneg_on`, exact) and, which then follows, positive at -B and B."""
    e2 = P.from_expr(diff(diff(eta, "u"), "u"))
    if P.nonneg_by_form(e2):
        return True
    c = _in_u(e2)
    if c is None:
        return ("undecided", f"eta'' = {P.show(e2)} is not a polynomial in u, and not >= 0 by form")
    c = univariate.trim(c)
    if not c:
        return True
    if len(c) == 1:
        return True if c[0] >= 0 else ("negative", Fraction(0), c[0])
    B = 1 + max(abs(x / c[-1]) for x in c[:-1])
    d = univariate.nonneg_on(c, -B, B)
    if not d["nonneg"]:
        x = d["counterexample"]["x"]
        return ("negative", x, univariate.ev(c, x))
    assert univariate.ev(c, B) > 0 and univariate.ev(c, -B) > 0, "a root outside Cauchy's bound"
    return True


def convex_note(eta: E) -> str:
    e2 = P.from_expr(diff(diff(eta, "u"), "u"))
    return (f"{P.show(e2)} >= 0 " + ("by form" if P.nonneg_by_form(e2) else
                                     "for every real u (exact: square-free decomposition and Sturm on Cauchy's "
                                     "root bound)"))


def _pair_text(eta: E, q: E) -> str:
    return f"(eta, q) = ({to_str(eta)}, {to_str(q)})"


def _not_a_pair(claim, eta: E, q: E, f_e: E, compat: P.Poly, assumptions) -> dict:
    """q' != eta' f' as polynomials: ill-posed, with a rational u where they differ, checked by replay.py from
    the expressions as written. UNKNOWN (no witness) if none is found or the replay does not confirm it."""
    lhs, rhs = diff(q, "u"), E("mul", (diff(eta, "u"), diff(f_e, "u")))
    hit = _nonzero_point(compat, ("u",))
    if hit is not None:
        pt, _ = hit
        try:
            a, b = replay.compare(lhs, "!=", rhs, _completed(pt, lhs, rhs))
        except NOT_CONFIRMED:
            hit = None
    if hit is None:
        return result("entropy_stability", UNKNOWN, claim,
                      f"q' - eta' f' = {P.show(compat)} != 0 as a normal form, but no rational u where it is non-zero "
                      "was confirmed: not an entropy pair as far as we can tell", assumptions=assumptions)
    return ill_posed("entropy_stability", claim,
                     f"entropy pair {_pair_text(eta, q)}: q' - eta' f' = {P.show(compat)} != 0; witness "
                     f"{', '.join(f'{k} = {v}' for k, v in _fmt(pt).items())}: q' = {a}, eta' f' = {b} (exact "
                     "substitution), so q is no entropy flux for eta: not an entropy pair",
                     {"entropy_pair": {"eta": to_str(eta), "q": to_str(q), "q' - eta'*f'": P.show(compat)},
                      "ill_posed": {"point": _fmt(pt), "q'": str(a), "eta'*f'": str(b)}}, assumptions)


def _not_convex(claim, eta: E, convex, assumptions) -> dict:
    """eta'' < 0 somewhere (ill-posed, with the point, checked by replay.py), or not decided (UNKNOWN)."""
    if convex[0] == "negative":
        x = convex[1]
        e2 = diff(diff(eta, "u"), "u")
        try:
            val, _ = replay.compare(e2, "<", 0, _completed({"u": x}, e2))
        except NOT_CONFIRMED as ex:
            return unconfirmed("entropy_stability", ex, claim, assumptions=assumptions)
        return ill_posed("entropy_stability", claim,
                         f"entropy pair: eta = {to_str(eta)} is not convex; witness u = {x}: eta''(u) = {val} "
                         "< 0 (exact substitution)",
                         {"entropy_pair": {"eta": to_str(eta)}, "ill_posed": {"point": {"u": str(x)}, "eta''": str(val)}},
                         assumptions)
    return result("entropy_stability", UNKNOWN, claim, f"eta'' >= 0 not decided: {convex[1]}", assumptions=assumptions)


def _lams(Q: P.Poly) -> list:
    return [Fraction(1)] if "lam" not in P.variables(Q) else [Fraction(1, 2), Fraction(1), Fraction(1, 4), Fraction(2)]


def _negative_q(Q: P.Poly, cons: list, pt: dict):
    """Q at pt if pt is a state of the claim (lam > 0, the CFL atoms) and Q < 0 there, else None."""
    if pt["lam"] == 0 or any(P.evaluate(a, pt) < 0 for a in cons):
        return None
    try:
        val = P.evaluate(Q, pt)
    except ZeroDivisionError:              # the flux divides by 0 at this point: it is no state of the scheme
        return None
    return val if val is not None and val < 0 else None


def _entropy_producing_point(Q: P.Poly, cons: list):
    """(point with uL, uR, lam; Q there, < 0), or None. A search on the normal form only: entropy_stability
    hands what it returns to replay.py before it refutes. A grid of states and random states (the search as it
    was before 2026-12-01, so the witnesses it found are unchanged; `_entropy_point_near` comes after it)."""
    pts = [{"uL": a, "uR": b, "lam": l} for l in _lams(Q) for a in _VALUES for b in _VALUES]
    pts += [{**pt, "lam": abs(pt["lam"])} for pt in _points(("uL", "uR", "lam"))]
    for pt in pts:
        if (val := _negative_q(Q, cons, pt)) is not None:
            return pt, val
    return None


def _entropy_point_near(Q: P.Poly, cons: list, near=()):
    """After `_entropy_producing_point` found nothing: the points `box_decide` proposed (with lam = 1, or, for
    a point without lam, the largest lam = 2^-j that meets the CFL bound), then the diagonal: Q vanishes on
    uL = uR, so where it is negative nearby, it is at uR = u + h for h small (h = +-2^-k, k <= 30)."""
    ok = lambda pt: _negative_q(Q, cons, pt)  # noqa: E731
    lams = _lams(Q)
    for pt in (p if "lam" in p else {**p, "lam": Fraction(1, 2 ** j)}
               for p in near for j in ([0] if "lam" in p else range(41))):
        if (val := ok(pt)) is not None:
            return pt, val
    for l in lams:
        for u in _VALUES + [Fraction(j, 8) for j in range(-24, 25)]:
            for k in range(1, 31):
                for h in (Fraction(1, 2 ** k), -Fraction(1, 2 ** k)):
                    if (val := ok({"uL": u, "uR": u + h, "lam": l})) is not None:
                        return {"uL": u, "uR": u + h, "lam": l}, val
    return None


def _entropy_production(spec: dict, eta: E, q: E, pt: dict, cfl) -> Fraction:
    """Q = [psi] - [v] F at the point, by replay.py from the spec's flux expressions and the entropy pair
    (v = eta', psi = v f - q; this is -(v(uR) - v(uL))*(F - F*) with the division by [v] multiplied out).
    The point has lam > 0 and meets the claimed bound lam*|uL|, lam*|uR| <= cfl, and Q < 0, or Failed."""
    v = diff(eta, "u")
    psi = E("sub", (E("mul", (v, pde_flux(spec))), q))
    jump = lambda e: E("sub", (substitute(e, {"u": var("uR")}), substitute(e, {"u": var("uL")})))
    Q = E("sub", (jump(psi), E("mul", (jump(v), numerical_flux(spec)))))
    region = [("lam > 0", 0, "<", var("lam"))]
    region += [(f"lam*|{x}| <= {cfl}", parse(f"lam*abs({x})"), "<=", Fraction(cfl)) for x in ("uL", "uR") if cfl]
    return replay.compare(Q, "<", 0, _completed(pt, Q), region)[0]


def _entropy_result(status, claim, detail, wit, assumptions):
    r = result("entropy_stability", status, claim, detail, wit, assumptions)
    r["guarantee"] = ENTROPY_EXACT
    return r


# ---------------------------------------------------------------- positivity (linear schemes)

def _compose_affine(c: list, lo: Fraction, w: Fraction) -> list:
    """Coefficients of p(lo + w t) from coefficients c of p(nu) (Horner)."""
    out: list = [Fraction(0)]
    for a in reversed(c):
        nxt = [Fraction(0)] * (len(out) + 1)
        for j, b in enumerate(out):
            nxt[j] += b * lo
            nxt[j + 1] += b * w
        nxt[0] += a
        out = nxt
    return out


def bernstein(c: list, lo: Fraction, hi: Fraction) -> list:
    """Bernstein coefficients of p on [lo, hi]; all >= 0 certifies p >= 0 there."""
    a = _compose_affine(c, lo, hi - lo)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    n = max(len(a) - 1, 1)
    a += [Fraction(0)] * (n + 1 - len(a))
    return [sum(Fraction(comb(k, j), comb(n, j)) * a[j] for j in range(k + 1)) for k in range(n + 1)]


def _horner(c: list, x: Fraction) -> Fraction:
    return sum((a * x ** j for j, a in enumerate(c)), Fraction(0))


class NotLinear(Exception):
    """The PDE is not u_t + a u_x = 0 or the update is not linear in (um1, u0, up1)."""


class NonlinearFlux(NotLinear):
    pass


def linear_coefficients(spec: dict) -> tuple[Fraction, dict]:
    """(a, {stencil name: c_k}) with u_i^{n+1} = sum_k c_k u_{i+k}^n for u_t + a u_x = 0, each c_k a
    Poly in nu = a*lam. Raises NotLinear (the reason) or P.Undecided."""
    f = P.from_expr(pde_flux(spec))
    H = P.from_expr(update(spec))
    if list(f) != [((("v", "u"), 1),)]:
        raise NonlinearFlux(f"nonlinear flux f = {P.show(f)}")
    a = f[((("v", "u"), 1),)]
    coeffs: dict = {}
    for m, c in H.items():
        us = [(x, k) for x, k in m if x[0] == "v" and x[1] in STENCIL5]
        if len(us) != 1 or us[0][1] != 1 or any(x[0] == "s" for x, _ in m):
            raise NotLinear("update is not linear in (um1, u0, up1)" if stencil_of(P.variables(H)) == STENCIL
                            else "update is not linear in (um2, um1, u0, up1, up2)")
        rest = P.subst({P._mono({x: k for x, k in m if x != us[0][0]}): c}, {"lam": P.scale(P.var("nu"), 1 / a)})
        coeffs[us[0][0][1]] = P.add(coeffs.get(us[0][0][1], {}), rest)
    return a, coeffs


def positivity_claim(lo: Fraction, hi: Fraction) -> str:
    """The printed claim of the positivity check for the range [lo, hi] (from the spec; once Lean has accepted
    the statement, from the bounds read back out of that statement: lean_readback.py)."""
    return f"positivity: every coefficient c_k(nu) >= 0 for nu = a*dt/dx in [{lo}, {hi}]"


def positivity(spec: dict) -> dict:
    cfl = spec.get("claims", {}).get("positive_cfl")
    if cfl is None:
        return result("positivity", NOT_APPLICABLE, "positivity", "no CFL range claimed")
    lo, hi = (Fraction(x) for x in cfl)
    claim = positivity_claim(lo, hi)
    if lo > hi:              # the empty-set family (docs/FAULTS.md): ill-posed, never VERIFIED
        return empty_range("positivity", claim, "positive_cfl", lo, hi)
    try:
        a, coeffs = linear_coefficients(spec)
    except P.Undecided as ex:
        return result("positivity", UNKNOWN, claim, str(ex))
    except NonlinearFlux:
        return result("positivity", NOT_APPLICABLE, claim,
                      "nonlinear flux: positivity/monotonicity of nonlinear schemes is out of scope in v0")
    except NotLinear as ex:
        return result("positivity", NOT_APPLICABLE, claim, str(ex))
    wit: dict = {"nu": f"{a}*lam (a = {a})", "coefficients": {}, "bernstein": {}}
    for name in stencil_of(coeffs):
        p = coeffs.get(name, {})
        c = nu_coefficients(p)
        if c is None:
            return result("positivity", UNKNOWN, claim, f"coefficient of {name} is not a polynomial in nu")
        b = bernstein(c, lo, hi)
        wit["coefficients"][name] = P.show(p)
        wit["bernstein"][name] = [str(x) for x in b]
        if min(b) >= 0:
            continue
        grid = [lo, hi] + [lo + (hi - lo) * Fraction(j, 64) for j in range(1, 64)]
        bads = [x for x in grid if _horner(c, x) < 0]
        if not bads:
            # Bernstein on the whole interval cannot certify an interior double root: decide exactly
            d = univariate.nonneg_on(c, lo, hi)
            wit.setdefault("exact_decision", {})[name] = univariate.jsonable(d["certificate"])
            if d["nonneg"]:
                continue
            bads = [d["counterexample"]["x"]]

        def confirm(bad):
            replay.in_range("nu", bad, lo, hi)
            got = replay.unit_response(intern(update(spec)), OFFSET5[name], bad / replay.speed(pde_flux(spec)))
            replay.agree(f"the coefficient of {name}", _horner(c, bad), got)
            replay.require(f"the coefficient of {name} is negative", got, "<", 0)
            return got
        try:
            bad, got = off_denominators(confirm, bads, lambda x: _horner(c, x) < 0, lo, hi)
        except NOT_CONFIRMED as ex:
            return unconfirmed("positivity", ex, claim, wit)
        wit.update(offending=name, violating_nu=str(bad), value=str(got))
        return result("positivity", REFUTED, claim,
                      f"coefficient of {name} = {P.show(p)} is {got} < 0 at nu = {bad}", wit)
    if "exact_decision" in wit:
        wit["lean"] = LEAN_STURM
        return result("positivity", VERIFIED, claim,
                      "u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n with each c_k >= 0 on the interval: by non-negative "
                      f"Bernstein coefficients, or, for {', '.join(wit['exact_decision'])}, by the exact "
                      "square-free/Sturm decision (no root of odd multiplicity inside, positive at a sample point)", wit)
    return result("positivity", VERIFIED, claim,
                  "u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n with all Bernstein coefficients of each c_k on the "
                  "interval >= 0 (for affine c_k these are the endpoint values)", wit)


LEAN_STURM = ("the Sturm certificate itself is not replayed in Lean: the Lean statement of this verdict "
              "(NonnegComb) is proved by nlinarith with the square of the even part as a hint, and if Lean "
              "rejects that proof the verdict keeps the exact-Python label")


def nu_coefficients(p: P.Poly) -> list | None:
    """[c_0, c_1, ...] with p = sum_j c_j nu^j, or None if p is not a polynomial in nu alone."""
    if P.variables(p) - {"nu"} or any(k < 0 for m in p for _, k in m):
        return None
    c = [Fraction(0)] * (1 + max((k for m in p for _, k in m), default=0))
    for m, v in p.items():
        c[m[0][1] if m else 0] += v
    return c


# ---------------------------------------------------------------- monotonicity (fully discrete, Crandall-Majda)

SCALED = {"um1": "w_m1", "u0": "w_0", "up1": "w_p1"}    # w_k = lam*u_k


def _monotone_cfl_atoms(spec: dict, c: Fraction) -> list:
    """The CFL region lam*|f'(x)| <= c for x in um1, u0, up1, as atoms c - lam*f'(x), c + lam*f'(x) >= 0.
    f' must be affine, so that for fixed lam the region is a box in (um1, u0, up1)."""
    fp = P.derivative(P.from_expr(pde_flux(spec)), "u")
    if P.variables(fp) - {"u"} or any(a[0] != "v" or k > 1 for m in fp for a, k in m):
        raise P.Undecided(f"f' = {P.show(fp)} is not affine in u, so the CFL region is not a box")
    return [P.add(P.const(c), P.mul(P.var("lam"), P.subst(fp, {"u": P.var(x)})), s) for x in STENCIL for s in (-1, 1)]


def _scaled(p: P.Poly) -> tuple[P.Poly, int]:
    """(lam^k * p with u_k = w_k/lam, k): the substitution and the factor lam^k > 0 keep the sign of p,
    and k is chosen so that no negative power of lam is left."""
    q = P.subst(p, {x: P.mul(P.var(w), P.inverse(P.var("lam"))) for x, w in SCALED.items()})
    k = -min((dict(m).get(("v", "lam"), 0) for m in q), default=0)
    return P.mul(q, P.power(P.var("lam"), k)), k


def _linear(p: P.Poly, names) -> tuple[Fraction, dict] | None:
    """(c0, {x: c}) with p = c0 + sum c*x over plain variables in names, or None if p is not affine."""
    c0, lin = Fraction(0), {}
    for m, c in p.items():
        if not m:
            c0 += c
            continue
        if len(m) != 1 or m[0][0][0] != "v" or m[0][0][1] not in names or m[0][1] != 1:
            return None
        lin[m[0][0][1]] = c
    return c0, lin


def _solve(cols: list, rhs: dict, names: list) -> list | None:
    """The unique mu with sum_j mu_j cols[j] = rhs (vectors as dicts over names), or None."""
    rows = [[col.get(v, Fraction(0)) for col in cols] + [rhs.get(v, Fraction(0))] for v in names]
    for j in range(len(cols)):
        i = next((i for i in range(j, len(rows)) if rows[i][j]), None)
        if i is None:
            return None
        rows[j], rows[i] = rows[i], rows[j]
        piv = rows[j][j]
        rows[j] = [x / piv if x else x for x in rows[j]]
        for i2 in range(len(rows)):
            if i2 != j and (f := rows[i2][j]):
                rows[i2] = [a - f * b if b else a for a, b in zip(rows[i2], rows[j])]   # b = 0 leaves a as is
    if any(row[-1] for row in rows[len(cols):]):
        return None
    return [rows[j][-1] for j in range(len(cols))]


def certify_farkas(p: P.Poly, atoms: list) -> dict | None:
    """A certificate that the affine p is >= 0 on {a >= 0 for a in atoms}: multipliers mu_j >= 0 and a
    constant r >= 0 with p - sum_j mu_j a_j = r, an identity replayed in the normal form. This is the
    affine Farkas lemma, so on a non-empty polyhedron such a certificate exists whenever p >= 0 there;
    an optimal one is basic (its atoms have independent linear parts), so trying subsets of at most
    as many atoms as there are variables is complete."""
    names = sorted(P.variables(p).union(*(P.variables(a) for a in atoms)))
    lp = _linear(p, names)
    if lp is None:
        return None
    usable = [(a, la) for a in atoms if (la := _linear(a, names)) is not None]
    for size in range(len(names) + 1):
        for combo in combinations(usable, size):
            mu = _solve([la[1] for _, la in combo], lp[1], names)
            if mu is None or any(m < 0 for m in mu):
                continue
            r = lp[0] - sum((m * la[0] for m, (_, la) in zip(mu, combo)), Fraction(0))
            rest = p
            for m, (a, _) in zip(mu, combo):
                rest = P.add(rest, P.scale(a, m), -1)
            if r < 0 or rest != P.const(r):
                continue
            return {"farkas": f"{P.show(p)} = {r}" + "".join(f" + {m}*({P.show(a)})" for m, (a, _) in zip(mu, combo) if m),
                    "multipliers": {P.show(a): str(m) for m, (a, _) in zip(mu, combo) if m}, "remainder": str(r)}
    return None


def _certify_in_lam(p: P.Poly, atoms: list) -> dict | None:
    """p(lam) >= 0 by Bernstein coefficients on the lam-interval cut out by the atoms affine in lam alone
    (a superset of the region, so this is sound)."""
    if P.variables(p) - {"lam"} or any(a[0] != "v" or k < 0 for m in p for a, k in m):
        return None
    lo, hi = Fraction(0), None
    for a in atoms:
        la = _linear(a, ["lam"])
        if la is None or not la[1]:
            continue
        b = -la[0] / la[1]["lam"]
        if la[1]["lam"] > 0:
            lo = max(lo, b)
        else:
            hi = b if hi is None else min(hi, b)
    if hi is None or hi < lo:
        return None
    c = [Fraction(0)] * (1 + max((k for m in p for _, k in m), default=0))
    for m, v in p.items():
        c[m[0][1] if m else 0] += v
    b = bernstein(c, lo, hi)
    return {"bernstein_on_lam": [str(lo), str(hi)], "coefficients": [str(x) for x in b]} if min(b) >= 0 else None


def _certify_partial(p: P.Poly, atoms: list) -> dict | None:
    """certify_nonneg (by form; its change of variables is for uL, uR only and finds nothing here), then
    the affine Farkas certificate, then Bernstein in lam. Each is a sufficient condition for p >= 0."""
    return certify_nonneg(p, atoms) or certify_farkas(p, atoms) or _certify_in_lam(p, atoms)


def _box(atoms: list, lam: Fraction, x: str) -> tuple[Fraction, Fraction] | None:
    """The interval of x allowed by the CFL atoms at this lam ([-1, 1] if they do not bound x)."""
    lo, hi = None, None
    for a in atoms:
        la = _linear(P.subst(a, {"lam": P.const(lam)}), [x])
        if la is None:
            return None
        if not la[1]:
            if la[0] < 0:
                return None
            continue
        b = -la[0] / la[1][x]
        if la[1][x] > 0:
            lo = b if lo is None else max(lo, b)
        else:
            hi = b if hi is None else min(hi, b)
    lo, hi = (Fraction(-1) if lo is None else lo), (Fraction(1) if hi is None else hi)
    return (lo, hi) if lo < hi else None


def _vertices(atoms: list, names: list) -> list[dict]:
    """The vertices of the polytope {a >= 0 for a in atoms} (all affine in names), exactly."""
    lins = [_linear(a, names) for a in atoms]
    if None in lins:
        return []
    out = []
    for combo in combinations(range(len(lins)), len(names)):
        cols = [{i: lins[i][1].get(v, Fraction(0)) for i in combo} for v in names]
        x = _solve(cols, {i: -lins[i][0] for i in combo}, list(combo))
        if x is None:
            continue
        pt = dict(zip(names, x))
        if pt not in out and all(c0 + sum(c * pt[v] for v, c in lin.items()) >= 0 for c0, lin in lins):
            out.append(pt)
    return out


def _probe_cell(H: P.Poly, p: P.Poly, reg: list, cfl: list, x: str) -> dict | None:
    """Guided search on a cell where the scaled partial p (in w) was not certified: at lam = 1 (so
    w = u), take the vertex of the cell where p is least and step towards the centroid, so the state
    is inside the cell, then look for an exact decreasing pair."""
    one = {"lam": P.const(1)}
    p1, reg1 = P.subst(p, one), [P.subst(a, one) for a in reg]
    names = sorted(SCALED.values())
    if P.variables(p1) - set(names):
        return None
    vs = _vertices(reg1, names)
    if not vs or _linear(p1, names) is None:
        return None
    val = lambda pt: P.evaluate(p1, pt)
    v = min(vs, key=val)
    if val(v) >= 0:
        return None
    g = {n: sum(pt[n] for pt in vs) / len(vs) for n in names}
    box = _box([a for a in cfl if x in P.variables(a)], Fraction(1), x)
    for eps in (Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000)):
        s = {u: v[w] + eps * (g[w] - v[w]) for u, w in SCALED.items()}
        s["lam"] = Fraction(1)
        h0 = P.evaluate(H, s)
        for h in (eps / 10, eps / 100):
            if h0 is None or box is None or s[x] + h > box[1]:
                continue
            h1 = P.evaluate(H, {**s, x: s[x] + h})
            if h1 is not None and h1 < h0:
                return {"lam": "1", "state (um1, u0, up1)": [str(s[k]) for k in STENCIL],
                        "increased": x, "by": str(h), "H before": str(h0), "H after": str(h1)}
    return None


def _decrease(H: P.Poly, cfl: list) -> dict | None:
    """Exact states s <= s' (differing in one argument) in the CFL region with H(s') < H(s), or None."""
    lams = [Fraction(1), Fraction(1, 2), Fraction(2), Fraction(1, 3)]
    if not any(P.variables(a) & set(STENCIL) for a in cfl):           # f' constant: the CFL bounds lam
        hi = min((-la[0] / la[1]["lam"] for a in cfl if (la := _linear(a, ["lam"])) and la[1].get("lam", 0) < 0),
                 default=Fraction(1))
        lams = [hi * Fraction(t) for t in (1, "99/100", "3/4", "1/2", "1/4", "1/10")]
    ts = [Fraction(t) for t in (0, "1/6", "1/4", "1/3", "1/2", "2/3", "3/4", "5/6", 1)]
    for lam in lams:
        box = {x: _box([a for a in cfl if x in P.variables(a) or not P.variables(a) & set(STENCIL)], lam, x)
               for x in STENCIL}
        if None in box.values():
            continue
        vals = {x: [lo + (hi - lo) * t for t in ts] for x, (lo, hi) in box.items()}
        for um1 in vals["um1"]:
            for u0 in vals["u0"]:
                for up1 in vals["up1"]:
                    s = {"um1": um1, "u0": u0, "up1": up1, "lam": lam}
                    h0 = P.evaluate(H, s)
                    for x in STENCIL:
                        lo, hi = box[x]
                        h = (hi - lo) / 120
                        if h0 is None or s[x] + h > hi:
                            continue
                        h1 = P.evaluate(H, {**s, x: s[x] + h})
                        if h1 is not None and h1 < h0:
                            return {"lam": str(lam), "state (um1, u0, up1)": [str(s[k]) for k in STENCIL],
                                    "increased": x, "by": str(h), "H before": str(h0), "H after": str(h1)}
    return None


def monotonicity(spec: dict) -> dict:
    """Monotonicity of the fully discrete update u_i^{n+1} = H(u_{i-1}, u_i, u_{i+1}) under a CFL bound.

    The claim: H is non-decreasing in each argument for lam = dt/dx > 0 and states with
    lam*|f'(u)| <= c (c = claims.monotone_cfl), f' affine, so that for fixed lam the region is a box.

    Method. Every |x| = sqrt(x^2) in H is split into sign cases (`sign_cells`); on each closed cell
    H equals a polynomial H_c. We differentiate H_c in um1, u0 and up1 and certify each partial >= 0
    on the cell intersected with the CFL region. To make the certificates affine we substitute
    u_k = w_k/lam and multiply by a power of lam (both keep signs, as lam > 0); then each partial and
    each atom is affine in (w_m1, w_0, w_p1, lam) for the three-point Burgers and advection fluxes.
    Certificates: by form (`certify_nonneg`), an affine Farkas identity p = r + sum mu_j a_j with
    mu_j, r >= 0, or Bernstein coefficients in lam. A cell whose atoms are contradictory (a Farkas
    certificate that -1 >= 0 on it) is empty and skipped.

    Why non-negative partials on every cell imply H is non-decreasing, boundaries included: H is
    built from polynomials and |.|, so it is continuous and locally Lipschitz. Fix lam and two
    arguments and let g(t) = H with the third argument t, on an interval of the box. The closed
    cells cover it, and each meets the line in finitely many closed intervals and points (the cells
    are semi-algebraic). Away from the finitely many endpoints, t is interior to some cell's piece,
    where g' = dH_c/dt >= 0. g is Lipschitz, so g(b) - g(a) is the integral of g', which is >= 0: a
    finite set of kinks has measure zero, and a one-sided derivative there is never needed.

    REFUTED needs exact rational states s <= s', differing in one argument, both in the CFL region,
    with H(s') < H(s) in Fraction arithmetic: a direct violation of the claim, not of a derivative."""
    c = spec.get("claims", {}).get("monotone_cfl")
    claim = (f"monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with "
             f"lam*|f'(u)| <= {c}")
    if c is None:
        return result("monotonicity", NOT_APPLICABLE, "monotonicity", "no CFL bound claimed (claims.monotone_cfl)")
    try:
        bound = Fraction(c)
    except (ValueError, ZeroDivisionError, TypeError) as ex:
        return result("monotonicity", UNKNOWN, claim, f"claims.monotone_cfl = {c!r} is no number ({ex})")
    if bound < 0:            # the empty-set family (docs/FAULTS.md): ill-posed, never VERIFIED
        return negative_bound("monotonicity", claim, "monotone_cfl", bound)
    assumptions =["lam = dt/dx > 0", f"every state u in the stencil has lam*|f'(u)| <= {c}"]
    try:
        e = update(spec)
        H = P.from_expr(e)
        if stencil_of(P.variables(H)) != STENCIL:
            from . import limiters                    # five-point (limited) updates: per-cell partials in nu
            return limiters.monotonicity_wide(spec)
        cfl = _monotone_cfl_atoms(spec, Fraction(c))
        region = [_scaled(a)[0] for a in cfl] + [P.var("lam")]
        cells = sign_cells(e)
        rows, failed, probes = [], [], []
        for Hc, atoms in cells:
            reg = [_scaled(a)[0] for a in atoms] + region
            row = {"cell": [_show_atom(a) for a in atoms], "H": P.show(Hc), "partials": {}}
            bad = []
            for x in STENCIL:
                d = P.derivative(Hc, x)
                s, k = _scaled(d)
                cert = _certify_partial(s, reg)
                row["partials"][x] = {f"dH/d{x}": P.show(d), f"lam^{k}*dH/d{x} in w": P.show(s),
                                      "certificate": cert or "none found"}
                if cert is None:
                    bad.append(x)
                    probes.append((s, reg, x))
            if bad and (empty := certify_farkas(P.const(-1), reg)):
                row["empty"], bad = empty, []
            failed += [(len(rows), x) for x in bad]
            rows.append(row)
    except P.Undecided as ex:
        return result("monotonicity", UNKNOWN, claim, str(ex), assumptions=assumptions)
    wit = {"H": P.show(H), "region": [_show_atom(a) for a in cfl] + ["lam > 0"],
           "scaling": "w_m1 = lam*um1, w_0 = lam*u0, w_p1 = lam*up1", "cells": rows}
    if any(atoms for _, atoms in cells):
        assumptions.append("|x| = sqrt(x^2) is split into the cases x >= 0 and x <= 0")
    if not failed:
        return result("monotonicity", VERIFIED, claim,
                      f"every partial of H is >= 0 on each of {len(rows)} closed sign cells within the CFL region "
                      "(certificates below); H is continuous, so it is non-decreasing", wit, assumptions)
    hit = next((h for s, reg, x in probes if (h := _probe_cell(H, s, reg, cfl, x))), None) or _decrease(H, cfl)
    if hit:
        try:
            _replay_decrease(spec, e, hit, c)
        except NOT_CONFIRMED as ex:
            return unconfirmed("monotonicity", ex, claim, wit, assumptions)
        wit["counterexample"] = hit
        return result("monotonicity", REFUTED, claim,
                      f"H decreases from {hit['H before']} to {hit['H after']} when {hit['increased']} increases by "
                      f"{hit['by']} at lam = {hit['lam']}, state {hit['state (um1, u0, up1)']}", wit, assumptions)
    return result("monotonicity", UNKNOWN, claim,
                  f"no certificate for {failed} and no decreasing pair of rational states found", wit, assumptions)


def _replay_decrease(spec: dict, e: E, hit: dict, c) -> None:
    """The decreasing pair of `_probe_cell` / `_decrease`, by replay.py from the spec's update e: lam > 0, both
    states have lam*|f'(u)| <= c at every stencil value, the raised argument is raised, and H before > H after,
    with the two values the search printed. Failed otherwise."""
    s = {**dict(zip(STENCIL, (Fraction(v) for v in hit["state (um1, u0, up1)"]))), "lam": Fraction(hit["lam"])}
    speed = lambda x: substitute(parse("lam*abs(fp)"), {"fp": substitute(diff(pde_flux(spec), "u"), {"u": var(x)})})
    region = [("lam > 0", 0, "<", var("lam"))] + [(f"lam*|f'({x})| <= {c}", speed(x), "<=", Fraction(c)) for x in STENCIL]
    before, after = replay.decrease(intern(e), s, hit["increased"], Fraction(hit["by"]), region)
    replay.agree("H before", hit["H before"], before)
    replay.agree("H after", hit["H after"], after)


# ---------------------------------------------------------------- sharpness of a monotone CFL bound (parametric)

SHARP_T = "t"        # the family's parameter shifted: c = above + t, and the claim is for every t > 0


def sharp_claim(above) -> str:
    return (f"no CFL bound above {above} keeps H monotone: for every c > {above} there are lam > 0 and stencil states "
            f"s <= s' (each argument), both with lam*|f'(u)| <= c, with H(s') < H(s)")


def monotonicity_sharp(spec: dict, above, family: dict) -> dict:
    """The parametric claim "every bound c > above fails": for each real c > above, `monotone_under_cfl` with bound c
    is false. One row per (spec, above). The witness is a family given as expressions in c (`family`: "lam",
    "before" and "after", the states (um1, u0, up1)); the check trusts nothing in it and decides, exactly, for every
    real t > 0 with c = above + t:
      lam(c) > 0; before <= after in each argument; lam*|f'(u)| <= c at all six values; H(after) < H(before).
    Each of these is a polynomial in t once every |x| = sqrt(x^2) of H (and of the box) is resolved, and |x| is
    resolved by the sign of x on t > 0. The sign test is sufficient, not complete: a polynomial in t whose
    coefficients are all >= 0 is >= 0 on t > 0 (> 0 if one is non-zero), and all <= 0 likewise. Anything else
    (a sign that this test cannot fix, a sqrt of no syntactic square, a division by a non-constant) is UNKNOWN,
    never REFUTED: a family that fails says nothing about the claim. The bound itself (that `above` keeps H
    monotone) is the separate `monotonicity` row of the spec at monotone_cfl = above."""
    claim = sharp_claim(above)
    assumptions = ["c ranges over all reals > " + str(above) + " (no upper end)", "lam = dt/dx > 0",
                   "the region of each c is that of `monotonicity`: lam*|f'(u)| <= c at each stencil value"]
    try:
        c0 = Fraction(above)
        if c0 < 0:
            return negative_bound("monotonicity_sharp", claim, "above", c0)
        e = update(spec)
        if stencil_of(expr_variables(e)) != STENCIL:
            raise P.Undecided("only the three-point update (um1, u0, up1) is stated")
        c = E("add", (lit(c0), var(SHARP_T)))
        at = lambda s: substitute(parse(str(s)), {"c": c})
        lam = at(family["lam"])
        sides = {k: [at(x) for x in family[k]] for k in ("before", "after")}
        if any(len(v) != 3 for v in sides.values()):
            raise P.Undecided("a state of the family is not three values (um1, u0, up1)")
        H = lambda s: _in_t(substitute(e, {**dict(zip(STENCIL, s)), "lam": lam}))
        fp = diff(pde_flux(spec), "u")
        facts, lam_t = {}, _in_t(lam)
        facts["lam > 0"] = _sign_in_t(lam_t, strict=True, want=1)
        for k, x in enumerate(STENCIL):
            facts[f"{x} before <= {x} after"] = _sign_in_t(_in_t(E("sub", (sides["after"][k], sides["before"][k]))), want=1)
        for side, s in sides.items():
            for x, v in zip(STENCIL, s):
                speed = _in_t(E("mul", (lam, E("sqrt", (E("powi", (substitute(fp, {"u": v}),), q=2),)))))
                facts[f"lam*|f'({x} {side})| <= c"] = _sign_in_t(P.add(_in_t(c), speed, -1), want=1)
        D = P.add(H(sides["after"]), H(sides["before"]), -1)
        facts["H(after) - H(before) < 0"] = _sign_in_t(D, strict=True, want=-1)
    except (P.Undecided, KeyError, TypeError, ValueError, ZeroDivisionError) as ex:
        return result("monotonicity_sharp", UNKNOWN, claim, f"the family is not certified: {ex}", assumptions=assumptions)
    bad = [k for k, ok in facts.items() if not ok]
    wit = {"above": str(c0), "family (in c)": {k: family[k] for k in ("lam", "before", "after")},
           "parameter": f"c = {c0} + {SHARP_T}, {SHARP_T} > 0",
           "H(after) - H(before) in t": P.show(D),
           "facts (each a polynomial in t of one sign on t > 0)": sorted(facts)}
    if bad:
        return result("monotonicity_sharp", UNKNOWN, claim,
                      f"the sign test does not certify {bad} on t > 0", wit, assumptions)
    return result("monotonicity_sharp", VERIFIED, claim,
                  f"for every c > {c0} the family gives lam > 0 and states before <= after in the CFL box of c with "
                  f"H(after) - H(before) = {P.show(D)} < 0, t = c - {c0} (exact, as polynomials in t)", wit, assumptions)


def _in_t(e: E) -> P.Poly:
    """e as a polynomial in t alone; each sqrt(x^2) is |x|, resolved by the sign of x on t > 0."""
    def hook(node, rec):
        arg = node.args[0]
        if arg.kind != "powi" or arg.q != 2:
            raise P.Undecided(f"sqrt of {to_str(arg)}, which is not written as a square")
        x = rec(arg.args[0])
        if _sign_in_t(x, want=1):
            return x
        if _sign_in_t(x, want=-1):
            return P.scale(x, -1)
        raise P.Undecided(f"the sign of {P.show(x)} on t > 0 is not fixed by its coefficients")
    p = P.from_expr(e, sqrt_hook=hook)
    if P.variables(p) - {SHARP_T} or any(a[0] != "v" or k < 0 for m in p for a, k in m):
        raise P.Undecided(f"{P.show(p)} is not a polynomial in {SHARP_T}")
    return p


def _sign_in_t(p: P.Poly, want: int, strict: bool = False) -> bool:
    """want * p >= 0 (> 0 if strict) for every t > 0, by the signs of the coefficients of p in t."""
    return all(want * q >= 0 for q in p.values()) and (not strict or any(q != 0 for q in p.values()))


# ---------------------------------------------------------------- steady non-entropy step (discrete and semi-discrete)

STEADY_PAIRS = [(Fraction(-1), Fraction(1)), (Fraction(-1, 2), Fraction(1)), (Fraction(0), Fraction(1))]
STEADY_STENCILS = (("H(uL, uL, uL)", "LLL", "L"), ("H(uR, uR, uR)", "RRR", "R"),
                   ("H(uL, uL, uR)", "LLR", "L"), ("H(uL, uR, uR)", "LRR", "R"))
STEADY_INTERFACES = (("F(uL, uR) - F(uL, uL)", "LR", "LL"), ("F(uR, uR) - F(uL, uR)", "RR", "LR"))


def steady_identities(H: P.Poly, uL: Fraction, uR: Fraction) -> dict:
    """{stencil: normal form in lam of H(stencil) - target} for the four stencils of the step uL | uR."""
    v = {"L": uL, "R": uR}
    return {name: P.add(P.subst(H, {x: P.const(v[c]) for x, c in zip(STENCIL, s)}), P.const(v[t]), -1)
            for name, s, t in STEADY_STENCILS}


def semidiscrete_identities(F: P.Poly, uL: Fraction, uR: Fraction) -> dict:
    """{name: normal form in lam} of F(uL, uR) - F(uL, uL) and F(uR, uR) - F(uL, uR): both are 0 iff the
    three interface fluxes of the step uL | uR are equal."""
    v = {"L": uL, "R": uR}
    at = lambda s: P.subst(F, {"uL": P.const(v[s[0]]), "uR": P.const(v[s[1]])})
    return {name: P.add(at(a), at(b), -1) for name, a, b in STEADY_INTERFACES}


def _steps(width: int) -> list[str]:
    """Every window of `width` cells on the step uL | uR: L^p R^(width - p), from all L to all R."""
    return ["L" * p + "R" * (width - p) for p in range(width, -1, -1)]


def _call(fn: str, s: str) -> str:
    return f"{fn}({', '.join('u' + c for c in s)})"


# The five-point update sees six windows of the step (two constant, four straddling the jump), with u_i
# in the middle; a four-point flux F(uLL, uL, uR, uRR) sees five interfaces.
STEADY_STENCILS5 = tuple((_call("H", s), s, s[2]) for s in _steps(5))
STEADY_INTERFACES4 = tuple((f"{_call('F', a)} - {_call('F', b)}", a, b) for b, a in zip(_steps(4), _steps(4)[1:]))


def _window(e: E, names, s: str, uL: Fraction, uR: Fraction) -> P.Poly:
    """The normal form, in lam, of e with the window s (a string of L and R) put in for `names`. The
    numbers go into the expression before normalising, which is much cheaper than substituting them
    into the normal form of a nested limiter; the result is the same normal form."""
    v = {"L": uL, "R": uR}
    return P.from_expr(substitute(e, {x: lit(v[c]) for x, c in zip(names, s)}))


def _until_nonzero(items) -> dict:
    """{name: normal form} up to and including the first non-zero one (the caller only asks whether all
    are 0, and a limited scheme's windows are costly to normalise)."""
    out = {}
    for name, p in items:
        out[name] = p
        if p:
            break
    return out


def steady_identities5(e: E, uL: Fraction, uR: Fraction) -> dict:
    """`steady_identities` for a five-point update e: {window: H(window) - its centre value} in lam,
    stopping at the first non-zero one."""
    return _until_nonzero((name, P.add(_window(e, STENCIL5, s, uL, uR), P.const(uL if t == "L" else uR), -1))
                          for name, s, t in STEADY_STENCILS5)


def semidiscrete_identities4(e: E, uL: Fraction, uR: Fraction) -> dict:
    """`semidiscrete_identities` for a four-point flux e: the differences of consecutive interface fluxes
    across the step, all 0 iff the five interface fluxes it meets are equal; stops at the first non-zero one."""
    at = lambda s: _window(e, FLUX_ARGS, s, uL, uR)
    return _until_nonzero((name, P.add(at(a), at(b), -1)) for name, a, b in STEADY_INTERFACES4)


REPLAY_LAMS = (Fraction(1, 2), Fraction(1))                   # the dt/dx at which a frozen step is replayed


def _steady_candidates(fp: P.Poly, given: list):
    """(found by, uL, uR) for the pairs to try, uL < uR with f'(uL) < f'(uR): the spec's rarefaction cases and
    STEADY_PAIRS, then pairs of small rationals. Candidates only: steady_nonentropy_step tests the identities
    of each and hands the frozen ones to replay.py (_replay_steady), which tests the two inequalities again."""
    fp_at = lambda x: P.evaluate(fp, {"u": x})
    search = [(a, b) for a in _VALUES for b in _VALUES if a < b]
    for found_by, pairs in (("candidate pair", given + STEADY_PAIRS), ("search over small rationals", search)):
        for uL, uR in pairs:
            if uL < uR and fp_at(uL) < fp_at(uR):
                yield found_by, uL, uR


def _replay_steady(G: E, f: E, uL: Fraction, uR: Fraction, discrete: bool) -> dict | None:
    """The frozen step by replay.py, from the update (discrete) or the numerical flux G and the flux f as the
    spec writes them (expressions, not normal forms): uL < uR, f'(uL) < f'(uR) (expr.diff of f as written), and
    at each dt/dx of REPLAY_LAMS the update returns the centre value at every five-cell window of the step,
    resp. the flux has one value at every four-cell window. A three-point update or a two-point flux reads the
    cells it names. Returns f and f' at uL and uR; None if G has no value at a window (the pair is then no state
    pair of the scheme as written, and the check passes it over); replay.Failed if a value is there and is not
    what the refutation needs. A second look at a few dt/dx: "at every dt/dx" rests on the identities in the
    normal form, and f'' >= 0 on its form."""
    v = {"L": uL, "R": uR}
    names, wins = (STENCIL5, [s for _, s, _ in STEADY_STENCILS5]) if discrete else (tuple(FLUX_ARGS), _steps(4))
    points = [(s, lam, {**{x: v[c] for x, c in zip(names, s)}, "lam": lam}) for lam in REPLAY_LAMS for s in wins]
    if any(replay.evaluate(G, pt) is None for _, _, pt in points):
        return None
    replay.require("uL < uR", uL, "<", uR)
    dL, dR = replay.compare(diff(f, "u"), "<", replay.value(diff(f, "u"), {"u": uR}), {"u": uL})
    first = {}
    for s, lam, pt in points:
        g = replay.value(G, pt)
        if discrete:
            replay.require(f"H at the window {s}, dt/dx = {lam}, is its centre value", g, "==", v[s[2]])
        else:
            replay.require(f"F at the window {s}, dt/dx = {lam}, is F at the window {wins[0]}", g, "==",
                           first.setdefault(lam, g))
    return {"f'(uL)": dL, "f'(uR)": dR, "f(uL)": replay.value(f, {"u": uL}), "f(uR)": replay.value(f, {"u": uR})}


STEADY_MODES = {
    "discrete": ("steady_nonentropy_step",
                 "no steady non-entropy step: no Riemann data uL < uR with f'(uL) < f'(uR) is an exact fixed point "
                 "of the update at every lam = dt/dx > 0 (necessary for selecting the entropy solution)"),
    "semidiscrete": ("steady_nonentropy_step_semidiscrete",
                     "no steady non-entropy step of the method of lines: no Riemann data uL < uR with "
                     "f'(uL) < f'(uR) has F(uL, uL) = F(uL, uR) = F(uR, uR) (necessary for the semi-discrete "
                     "scheme selecting the entropy solution)")}


def steady_nonentropy_step(spec: dict, mode: str = "discrete") -> dict:
    """Exact refutation of entropy selection: Riemann data uL < uR that the scheme never changes. One
    check, two instantiations: `discrete`, the fully discrete update H, and `semidiscrete`, the method
    of lines du_i/dt = -(F_{i+1/2} - F_{i-1/2})/dx with the declared numerical flux F (the flux
    Tadmor's check uses).

    The argument. Let u_i^0 = uL for i < j and uR for i >= j, with uL < uR and the jump at a cell
    interface (x0 = 0), so the same step is represented exactly on every grid.
    - Discrete: only four stencils occur. If H(uL, uL, uL) = uL, H(uR, uR, uR) = uR, H(uL, uL, uR) = uL
      and H(uL, uR, uR) = uR (the first two hold for any consistent conservative scheme; the last two
      straddle the jump), then u^1 = u^0, so u^n = u^0 for every n and every dx at fixed dt/dx (on the
      infinite grid, or with transmissive boundaries, which only see constant states).
    - Semi-discrete: only three interface fluxes occur, F(uL, uL) left of the jump, F(uL, uR) at it
      and F(uR, uR) right of it. If F(uL, uL) = F(uL, uR) = F(uR, uR), every F_{i+1/2} - F_{i-1/2} is 0
      and the step is a steady state of the method of lines for every dx. F is built from polynomials
      and |.|, so it is locally Lipschitz and the right-hand side is Lipschitz on bounded sets of
      l-infinity; by Picard-Lindelof the steady state is the solution. The condition is used as it
      stands, so consistency is not needed (with it, the condition says F(uL, uR) = f(uL) = f(uR)).
    - Five-point stencils (an update in um2..up2, a flux F(uLL, uL, uR, uRR)): the same argument with
      every window that meets the jump. The update sees six windows, H(uL, uL, uL, uL, uL) = uL,
      H(uL, uL, uL, uL, uR) = uL, H(uL, uL, uL, uR, uR) = uL, H(uL, uL, uR, uR, uR) = uR,
      H(uL, uR, uR, uR, uR) = uR and H(uR, uR, uR, uR, uR) = uR (`STEADY_STENCILS5`); the method of lines
      sees five interface fluxes, F(LLLL), F(LLLR), F(LLRR), F(LRRR), F(RRRR), which must be equal
      (`STEADY_INTERFACES4`). Limited schemes whose slopes vanish next to a step (minmod, superbee)
      reduce on these windows to their first-order flux, so they keep its steady steps.
    Either way the solutions converge, trivially, to the stationary step. For convex f (f'' >= 0 by
    form) with f'(uL) < f'(uR), f is not affine on [uL, uR], so the entropy solution of this Riemann
    problem (unique, by Kruzkov) is the rarefaction fan, which differs from the step on a set of
    positive measure at every t > 0. So the scheme does not select the entropy solution. The step is a
    weak solution (an expansion shock) only if f(uL) = f(uR) and the scheme is conservative; the
    refutation needs neither.

    The identities are normal forms in lam = dt/dx (in the semi-discrete case lam can only enter as a
    fixed parameter of F, as in Lax-Friedrichs), so they hold for every lam > 0, in particular at
    every claimed CFL number. Candidate pairs: the spec's rarefaction cases, then STEADY_PAIRS, then
    a search over pairs of small rationals (`_steady_candidates`). REFUTED needs one pair where all the
    normal forms are 0 and which replay.py confirms on the update (or the flux) as the spec writes it, at
    every window and a few dt/dx, with uL < uR and f'(uL) < f'(uR) (`_replay_steady`); a pair it does not
    confirm gives UNKNOWN. If none is found the check is UNKNOWN: a failed search proves nothing, and it
    never verifies."""
    check, claim = STEADY_MODES[mode]
    discrete = mode == "discrete"
    try:
        f = P.from_expr(pde_flux(spec))
        if discrete:
            G_e = update(spec)
            G, args = P.from_expr(G_e), set(STENCIL)
        else:
            F_e = numerical_flux(spec)
            if F_e is None:
                return result(check, NOT_APPLICABLE, claim, "no numerical flux declared, so no method of lines")
            G_e = F_e
            G, args = P.from_expr(F_e), {"uL", "uR"}
    except P.Undecided as ex:
        return result(check, UNKNOWN, claim, str(ex))
    wide = stencil_of(P.variables(G)) != STENCIL if discrete else bool(P.variables(G) & {"uLL", "uRR"})
    if wide:
        args = set(STENCIL5) if discrete else set(FLUX_ARGS)
    if P.variables(f) - {"u"} or P.variables(G) - args - {"lam"}:
        return result(check, UNKNOWN, claim, "the flux or the " + ("update" if discrete else "numerical flux")
                      + " has free parameters")
    fp = P.derivative(f, "u")
    fpp = P.derivative(fp, "u")
    if not P.nonneg_by_form(fpp):
        return result(check, NOT_APPLICABLE, claim,
                      f"f'' = {P.show(fpp)} is not >= 0 by form, so the entropy solution of uL < uR need not be a fan")
    if "u" not in P.variables(fp):
        return result(check, NOT_APPLICABLE, claim, "linear flux: f' is constant, so no data "
                      "has f'(uL) < f'(uR) and every weak solution of a Riemann problem is the entropy solution")
    identities = {(True, False): steady_identities, (True, True): steady_identities5,
                  (False, False): semidiscrete_identities, (False, True): semidiscrete_identities4}[discrete, wide]
    cases = spec.get("claims", {}).get("entropy_rarefaction", {}).get("cases", [])
    given = [(Fraction(k["uL"]), Fraction(k["uR"])) for k in cases]
    tried, undecided = 0, 0
    for found_by, uL, uR in _steady_candidates(fp, given):
        tried += 1
        try:
            res = identities(G_e if wide else G, uL, uR)
        except P.Undecided:
            undecided += 1
            continue
        if any(res.values()):
            continue
        try:                    # the step as the spec writes it; the row's numbers of f and f' come from here
            at_pair = _replay_steady(intern(G_e), pde_flux(spec), uL, uR, discrete)
        except NOT_CONFIRMED as ex:
            return unconfirmed(check, ex, claim)
        if at_pair is None:                              # the update or the flux divides by 0 at the pair
            continue
        fL, fR, dL, dR = (at_pair[k] for k in ("f(uL)", "f(uR)", "f'(uL)", "f'(uR)"))
        info = (f"information: f(uL) = f(uR) = {fL} and conservation is verified, so the frozen step is an "
                "expansion-shock weak solution" if fL == fR and conservation(spec)["status"] == VERIFIED else
                "information: conservation is not verified or f(uL) != f(uR), so the frozen step may not even "
                "be a weak solution")
        name = {"L": str(uL), "R": str(uR)}
        at = lambda fn, s: f"{fn}({', '.join(name[c] for c in s)})"
        if discrete:
            shown = {k: f"{at('H', s)} - {name[t]} = 0 in lam"
                     for k, s, t in (STEADY_STENCILS5 if wide else STEADY_STENCILS)}
            what = "an exact fixed point of the update at every dt/dx"
        else:
            shown = {k: f"{at('F', a)} - {at('F', b)} = 0 in lam"
                     for k, a, b in (STEADY_INTERFACES4 if wide else STEADY_INTERFACES)}
            if wide:
                for s in ("LLRR", "LLLR", "LRRR"):
                    shown[_call("F", s)] = P.show(_window(G_e, FLUX_ARGS, s, uL, uR))
                what = "a steady state of the method of lines: the five interface fluxes it meets are equal"
            else:
                shown["F(uL, uR)"] = P.show(P.subst(G, {"uL": P.const(uL), "uR": P.const(uR)}))
                what = "a steady state of the method of lines: F(uL, uL) = F(uL, uR) = F(uR, uR)"
        wit = {"uL": str(uL), "uR": str(uR), "found_by": found_by, "identities": shown,
               "f''(u)": P.show(fpp), "f'(uL)": str(dL), "f'(uR)": str(dR),
               "f(uL)": str(fL), "f(uR)": str(fR)}
        return result(check, REFUTED, claim,
                      f"the step uL = {uL} | uR = {uR} is {what} ({found_by}); f'(uL) = {dL} < "
                      f"f'(uR) = {dR}, so the entropy solution is the rarefaction fan, not this step", wit,
                      [f"f is convex (f'' = {P.show(fpp)} >= 0 by form) and f'(uL) < f'(uR): for this data the "
                       "entropy solution is the rarefaction fan, not the stationary step",
                       "the jump sits at a cell interface (x0 = 0) on every grid, so the step is represented "
                       "exactly for every dx; the grid is infinite or its boundaries are transmissive",
                       info])
    return result(check, UNKNOWN, claim,
                  f"no steady step among {tried} rational pairs uL < uR with f'(uL) < f'(uR) (candidates, then a "
                  f"search over a small grid; {undecided} not decided); a failed search proves nothing")


def steady_nonentropy_step_semidiscrete(spec: dict) -> dict:
    """The semi-discrete instantiation of `steady_nonentropy_step` (its own id, so the claims table can
    give it its own row)."""
    return steady_nonentropy_step(spec, "semidiscrete")
