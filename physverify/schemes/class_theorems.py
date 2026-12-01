"""Claims about a class of schemes that a theorem decides for the whole class (exact).

`godunov_barrier` (claim `godunov_order_barrier`): "every linear scheme v_i = sum_j c_j u_{i+j} on the stated
stencil (offsets j = jmin..jmax; any finite stencil when none is stated) that is monotone (c_j >= 0) and
consistent with u_t + a u_x = 0 (sum_j c_j = 1, sum_j j c_j = -nu, nu = a dt/dx) is at most first order, for
every nu in the stated range that is not an integer": sum_j j^2 c_j != nu^2, which second order needs.

THE VERDICT DIRECTION. The kind's positive form is this at-most-first-order statement. The sentence "monotone
linear schemes are (or can be) second order" is the same kind NEGATED, so it is REFUTED with the reason below;
it is not another kind. At an integer nu = -j0 with j0 on the stencil the shift v_i = u_{i+j0} is a member and is
exact (every order): the degenerate case, which the kind excludes by its statement; the detail names it.

The certificate, for the stated stencil, exact in Fractions:

  1. the identity sum_j j^2 c_j - nu^2 - sum_j c_j (j + nu)^2 = -2 nu (sum_j j c_j + nu) - nu^2 (sum_j c_j - 1),
     an identity of polynomials in nu and the c_j, replayed with poly.py (`replay_identity`); Lean:
     `ClassKinds.second_moment_identity`, for every finite stencil;
  2. for nu not an integer every (j + nu)^2 >= d^2 > 0, d = dist(nu, Z); with c_j >= 0 and sum_j c_j = 1 the right
     side is >= d^2 > 0. Lean: `ClassKinds.godunov_order_barrier_meaning` (no offset equals -nu);
  3. a cross-check, not part of the proof: at a few rational nu of the range the exact LP minimum of
     sum_j j^2 c_j - nu^2 over the class (exactlp.py) is computed and must be >= d^2 > 0.

VERIFIED when the range has a point that is not an integer and where the class is non-empty (-nu on the
stencil's hull); otherwise the claim is vacuous: `harten_class.EMPTY_CLASS`. The check has no REFUTED of its
own: the statement is a theorem. A malformed stencil or range is UNKNOWN.

`conservation` (claim `conservation_class`): "every scheme in conservation form v_i = u_i - lam (F_{i+1/2} -
F_{i-1/2}), with any numerical flux F_{i+1/2} = Phi(u_{i+jmin}, ..., u_{i+jmax}) on the stated stencil (any
stencil, any formula, if none is stated), conserves sum_i u_i on every periodic grid". One interface flux, the same
F_{i+1/2} for the cell on its left and the cell on its right, is what conservation form means; a scheme that
computes two different values at one interface is not in the class. Decided by the theorem
`ClassKinds.conservation_class_meaning` (the sum telescopes); the check replays the telescoping exactly, as a
polynomial identity in lam, the u_i and the flux values G_i (free variables: Phi is arbitrary) on periodic grids
of N = 1..6 cells. No REFUTED of its own; a malformed stencil is UNKNOWN.
"""

from __future__ import annotations

import math
from fractions import Fraction

from . import exactlp, poly as P
from .checks import NOT_APPLICABLE, UNKNOWN, VERIFIED, result
from .harten_class import EMPTY_CLASS

LEAN_BARRIER = "PhysVerify.ClassKinds.godunov_order_barrier_meaning"
LEAN_IDENTITY = "PhysVerify.ClassKinds.second_moment_identity"


def _cvar(j: int) -> str:
    return f"c_{j}" if j >= 0 else f"c_m{-j}"


def identity_parts(js: list[int]) -> dict:
    """The polynomials of the identity for offsets js: lhs = sum j^2 c_j - nu^2 - sum c_j (j + nu)^2 and
    rhs = -2 nu (sum j c_j + nu) - nu^2 (sum c_j - 1)."""
    nu = P.var("nu")
    s0, s1, s2, sq = P.const(0), P.const(0), P.const(0), P.const(0)
    for j in js:
        c = P.var(_cvar(j))
        s0 = P.add(s0, c)
        s1 = P.add(s1, P.scale(c, Fraction(j)))
        s2 = P.add(s2, P.scale(c, Fraction(j * j)))
        shift = P.add(P.const(Fraction(j)), nu)
        sq = P.add(sq, P.mul(c, P.mul(shift, shift)))
    lhs = P.add(P.add(s2, P.mul(nu, nu), -1), sq, -1)
    rhs = P.add(P.scale(P.mul(nu, P.add(s1, nu)), Fraction(-2)), P.mul(P.mul(nu, nu), P.add(s0, P.const(1), -1)), -1)
    return {"lhs": lhs, "rhs": rhs}


def replay_identity(js: list[int]) -> bool:
    """The identity holds for these offsets: lhs - rhs is the zero polynomial."""
    parts = identity_parts(js)
    return not P.add(parts["lhs"], parts["rhs"], -1)


def lp_minimum(js: list[int], nu: Fraction) -> dict:
    """min over the class at nu of sum j^2 c_j - nu^2 (c_j >= 0, sum c_j = 1, sum j c_j = -nu), exact LP."""
    names = [_cvar(j) for j in js]
    conds = [(Fraction(0), {_cvar(j): Fraction(1)}, ">=") for j in js]
    conds += [(Fraction(-1), {_cvar(j): Fraction(1) for j in js}, "="),
              (nu, {_cvar(j): Fraction(j) for j in js if j}, "=")]
    m = exactlp.minimize_affine(conds, (-nu * nu, {_cvar(j): Fraction(j * j) for j in js if j}), names)
    return m


def dist_to_integers(x: Fraction) -> Fraction:
    f = x - math.floor(x)
    return min(f, 1 - f)


def _parse(cfg: dict) -> tuple[list[int] | None, tuple]:
    st = cfg.get("stencil")
    js = None
    if st is not None:
        if not (isinstance(st, list) and len(st) == 2 and all(isinstance(x, int) for x in st) and st[0] <= st[1]):
            raise ValueError("stencil is [jmin, jmax], two integers with jmin <= jmax (the offsets of u_{i+j})")
        js = list(range(st[0], st[1] + 1))
    r = cfg.get("nu_range")
    if r is None:
        return js, (None, None)
    if not (isinstance(r, list) and len(r) == 2):
        raise ValueError("nu_range is [lo, hi], two rationals with lo <= hi")
    lo, hi = Fraction(r[0]), Fraction(r[1])
    if lo > hi:
        raise ValueError("nu_range is empty (lo > hi)")
    return js, (lo, hi)


def _samples(js: list[int] | None, lo, hi) -> list[Fraction]:
    """Rational nu of the range, not integers, where the class is non-empty (-nu in [jmin, jmax]): the midpoints
    between consecutive integers, and the ends when they are not integers; at most six."""
    a = lo if lo is not None else Fraction(-3)
    b = hi if hi is not None else Fraction(3)
    if js is not None:
        a, b = max(a, Fraction(-js[-1])), min(b, Fraction(-js[0]))
    if a > b:
        return []
    out = [x for x in (a, b) if x.denominator != 1]
    k = math.floor(a)
    while k <= b and len(out) < 8:
        m = Fraction(2 * k + 1, 2)
        if a <= m <= b:
            out.append(m)
        k += 1
    if a < b and not out:                    # (a, b) between two integers with integer ends: its midpoint
        out.append((a + b) / 2)
    return sorted(set(out))[:6]


def godunov_barrier(spec: dict) -> dict:
    cfg = spec.get("claims", {}).get("godunov_order_barrier")
    if cfg is None:
        return result("godunov_barrier", NOT_APPLICABLE, "Godunov's order barrier",
                      "no class claim (claims.godunov_order_barrier)")
    try:
        js, (lo, hi) = _parse(cfg)
    except (ValueError, TypeError, ZeroDivisionError) as ex:
        return result("godunov_barrier", UNKNOWN, "Godunov's order barrier", f"malformed claim: {ex}")
    where = ("any finite stencil" if js is None else f"the stencil j = {js[0]}..{js[-1]}")
    rng = "every nu" if lo is None else f"every nu in [{lo}, {hi}]"
    claim = (f"every linear scheme v_i = sum_j c_j u_(i+j) on {where} with c_j >= 0, sum_j c_j = 1 and sum_j j c_j = "
             f"-nu is at most first order (sum_j j^2 c_j != nu^2), for {rng} that is not an integer")
    probe = js if js is not None else [-1, 0, 1]
    if not replay_identity(probe):
        return result("godunov_barrier", UNKNOWN, claim, "the second-moment identity did not replay (a bug in "
                                                         "class_theorems.py)")
    nus = _samples(js, lo, hi)
    if not nus:
        return result("godunov_barrier", EMPTY_CLASS, claim,
                      "no nu of the range is both not an integer and reachable by the stencil (-nu in [jmin, jmax]): "
                      "the class is empty there, so the claim is vacuous")
    checks = {}
    for nu in nus:
        d = dist_to_integers(nu)
        entry = {"dist(nu, Z)^2": str(d * d)}
        if js is not None:
            m = lp_minimum(js, nu)
            if m["status"] != "optimal" or m["value"] < d * d:
                return result("godunov_barrier", UNKNOWN, claim, f"at nu = {nu} the exact LP minimum of sum j^2 c_j "
                                                                 f"- nu^2 is {m.get('value')} (status {m['status']}), "
                                                                 f"not >= {d * d}: a bug in this check")
            entry["LP minimum of sum j^2 c_j - nu^2"] = str(m["value"])
        checks[str(nu)] = entry
    ints = [] if lo is None else [k for k in range(math.ceil(lo), math.floor(hi) + 1)
                                  if js is None or js[0] <= -k <= js[-1]]
    excluded = ("" if lo is not None and not ints else
                " Excluded by the statement (the degenerate case): " + (
                    ", ".join(f"nu = {k} (the shift v_i = {f'u_(i{-k:+d})' if k else 'u_i'} is a member and exact)"
                              for k in ints[:4])
                    if lo is not None else "every integer nu with -nu on the stencil, where the shift is exact")
                + ".")
    wit = {"identity": "sum_j j^2 c_j - nu^2 - sum_j c_j (j + nu)^2 = -2 nu (sum_j j c_j + nu) - nu^2 (sum_j c_j - 1)",
           "identity replayed for offsets": probe, "lower bound": "sum_j c_j (j + nu)^2 >= dist(nu, Z)^2 sum_j c_j "
           "= dist(nu, Z)^2 > 0", "cross-check at": checks}
    return result("godunov_barrier", VERIFIED, claim,
                  f"for nu not an integer, sum_j j^2 c_j - nu^2 = sum_j c_j (j + nu)^2 >= dist(nu, Z)^2 > 0 on the "
                  f"class ({LEAN_IDENTITY}, {LEAN_BARRIER}; the identity replayed exactly, the LP minimum checked at "
                  f"{len(checks)} value{'s' if len(checks) > 1 else ''} of nu): no monotone consistent linear scheme "
                  "there is second order. The sentence 'such schemes are second order' is this claim negated, so it "
                  "is REFUTED for this reason." + excluded, wit,
                  ["linear constant-coefficient schemes for u_t + a u_x = 0; order measured by the Taylor moments of "
                   "the weights (second order needs sum_j j^2 c_j = nu^2)"])


# ---------------------------------------------------------------- conservation_class

LEAN_CONSERVATION = "PhysVerify.ClassKinds.conservation_class_meaning"
GRIDS = range(1, 7)


def telescoping_residual(n: int) -> P.Poly:
    """sum_i (u_i - lam (G_i - G_{i-1})) - sum_i u_i on the periodic grid of n cells, as a polynomial in lam, the
    u_i and the interface fluxes G_i (G_{-1} is G_{n-1}): the zero polynomial when the step conserves."""
    lam, total = P.var("lam"), P.const(0)
    for i in range(n):
        g = P.add(P.var(f"G_{i}"), P.var(f"G_{(i - 1) % n}"), -1)
        total = P.add(total, P.add(P.var(f"u_{i}"), P.mul(lam, g), -1))
        total = P.add(total, P.var(f"u_{i}"), -1)
    return total


def conservation(spec: dict) -> dict:
    cfg = spec.get("claims", {}).get("conservation_class")
    if cfg is None:
        return result("conservation_class", NOT_APPLICABLE, "conservation class",
                      "no class claim (claims.conservation_class)")
    st = cfg.get("stencil")
    if st is not None and not (isinstance(st, list) and len(st) == 2 and all(isinstance(x, int) for x in st)
                               and st[0] <= st[1]):
        return result("conservation_class", UNKNOWN, "conservation class",
                      "malformed claim: stencil is [jmin, jmax], two integers with jmin <= jmax (F_(i+1/2) reads "
                      "u_(i+jmin) .. u_(i+jmax))")
    where = "any stencil" if st is None else f"the stencil u_(i{st[0]:+d}) .. u_(i{st[1]:+d})"
    claim = (f"every scheme in conservation form v_i = u_i - lam (F_(i+1/2) - F_(i-1/2)), with any numerical flux on "
             f"{where}, conserves sum_i u_i on every periodic grid")
    bad = [n for n in GRIDS if telescoping_residual(n)]
    if bad:
        return result("conservation_class", UNKNOWN, claim, f"the telescoping did not replay on N = {bad} (a bug in "
                                                            "class_theorems.py)")
    return result("conservation_class", VERIFIED, claim,
                  f"the sum telescopes for every flux, whatever its stencil or formula ({LEAN_CONSERVATION}); "
                  f"replayed exactly as a polynomial identity in lam, u_i and the fluxes G_i on N = "
                  f"{GRIDS[0]}..{GRIDS[-1]} periodic cells",
                  {"identity": "sum_i (u_i - lam (G_i - G_(i-1))) = sum_i u_i, G_(-1) = G_(N-1)",
                   "replayed on N": list(GRIDS)},
                  ["periodic grids; conservation form: one flux value per interface, used by both neighbouring cells"])
