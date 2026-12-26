"""TVD claims whose CFL range bounds a state-dependent Courant number (the spec key claims.courant_speed).

A spec that writes claims.courant_speed, an expression s(uL, uR) (the interface speed), claims TVD for every
periodic state u and every dt/dx = lam > 0 whose Courant number nu = lam * max_j |s(u_j, u_{j+1})| lies in
claims.tvd_cfl = [lo, hi]. For a nonlinear flux this is the reading a CFL condition has in practice (the
Courant number of the step, computed from the state); the a*lam reading of limiters.py needs f = a*u. Specs
without the key never reach this module (limiters.tvd_harten and limiters.tv_increase hand over only when the
key is there), so their rows are unchanged.

- `tv_increase` (NECESSARY for TVD): a periodic rational state u and a rational nu in [lo, hi] with
  lam = nu / max_j |s_j| (states whose speeds all vanish are skipped) and TV(u^{n+1}) > TV(u^n). The supplied
  witnesses (from research/milestone-order2: the SCOPE table and derive.py) are tried first, then the candidate
  states of limiters.py at eight nu in the range. REFUTED only after replay.py recomputes the speeds, nu, lam,
  the step and both total variations from the spec's own expressions in Fractions.
- `tvd_harten` (SUFFICIENT): UNKNOWN until a Lean proof exists ("awaits burgers_coeff_bounds (Lean)"). No
  sampled or searched check here gives VERIFIED. The one route to VERIFIED is `lean_citation`: the spec is one
  of the pinned order-2 Burgers fluxes (PINNED, compared as parsed expressions), the claimed range lies in the
  theorem's [0, bound], and lean_cite.kernel_checked holds for the theorem for that limiter and the lemmas it
  rests on: the registry citations of the measured Lean store (MAIN_STORE) hold each accepted by the kernel on the
  standard axioms only, and lean/PhysVerify/BurgersOrder2.lean declares them with no sorry, admit or axiom (the
  text check alone never gives VERIFIED). Until a measured run has written those citations the row is UNKNOWN.
  `#print axioms` says the proof is complete, not what its statement means; tests/test_burgers_o2_seam.py ties
  the Lean step to the checker's.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from ..expr import intern, parse, to_str, variables as expr_variables
from . import checks, lean_cite, replay
from .checks import REFUTED, UNKNOWN, VERIFIED, result

KEY = "courant_speed"
AWAITS = "awaits burgers_coeff_bounds (Lean)"
LEAN_FILE = Path(__file__).resolve().parents[2] / "lean" / "PhysVerify" / "BurgersOrder2.lean"
SUPPORT = ("burgersStep_form", "burgers_coeff_bounds", "tvd_burgers_limiter_meaning")

# The order-2 Burgers fluxes the Lean theorems are about: Roe's flux (PyClaw's fluctuations, efix off) plus the
# limited wave-propagation correction (specs/wave-propagation/burgers-wave-propagation-{minmod,mc}-roe.json).
ROE = "(uL^2 + uR^2)/4 - abs(uL + uR)/4*(uR - uL)"
CORRECTION = {
    "minmod": ("(1 - abs(uL + uR)/2*lam)/2*(max(uL + uR, 0)/2*minmod(uR - uL, uL - uLL)"
               " + max(-uL - uR, 0)/2*minmod(uR - uL, uRR - uR))"),
    "mc": ("(1 - abs(uL + uR)/2*lam)/2*(max(uL + uR, 0)/2*minmod((uR - uLL)/2, 2*minmod(uR - uL, uL - uLL))"
           " + max(-uL - uR, 0)/2*minmod((uRR - uL)/2, 2*minmod(uR - uL, uRR - uR)))"),
}
PINNED = {k: {"pde": "u^2/2", "numerical_flux": f"{ROE} + {c}", "courant_speed": "(uL + uR)/2"}
          for k, c in CORRECTION.items()}
THEOREMS = {"minmod": ("tvd_burgers_minmod", Fraction(7, 8)), "mc": ("tvd_burgers_mc", Fraction(3, 4))}
# every Lean name this module may cite: what the measured run's registry must hold (lean_cite.CITING)
CITED = (*(t for t, _ in THEOREMS.values()), *SUPPORT)

SUPPLIED = "supplied (SCOPE/derive.py)"
# (state, Courant number, where it is from); lam is not stored: it is nu / max_j |s_j|, computed from the spec. The
# phi = 1 states come first (no limited spec's TV rises on them), so each broken spec reports a witness of its own
# row. SCOPE.md's sharpness table ([7/8, 9/8, 7/8, 1/8], [15/16, 17/16, 15/16, 1/16] at dt/dx = 1) bounds C + D;
# on the periodic grid their TV falls (2 -> 11/8, 2 -> 5/4), so they are no witnesses and are not here.
SEEDS = (
    (("2", "0", "-2"), "1/2", "SCOPE.md/derive.py, phi = 1: lam 1/2, Courant 1/2"),
    (("1", "0", "0"), "1/20", "derive.py, phi = 1: lam 1/10, Courant 1/20"),
    (("0", "0", "-1", "-2"), "1", "SCOPE.md TV table, minmod row: lam 2/3, Courant 1"),
    (("0", "0", "-3/2", "-2"), "1", "SCOPE.md/derive.py, MC row: lam 4/7, Courant 1"),
    (("-1/2", "-1/2", "-3/2", "-2"), "9/10", "SCOPE.md/derive.py, minmod row: lam 18/35, Courant 9/10"),
    (("0", "0", "-3/2", "-2"), "4/5", "SCOPE.md/derive.py, MC row: lam 16/35, Courant 4/5"),
)


def declared(spec: dict) -> bool:
    return KEY in spec.get("claims", {})


def claim(r, speed: str) -> str:
    return (f"TVD: sum_i |u_{{i+1}}^{{n+1}} - u_i^{{n+1}}| <= sum_i |u_{{i+1}}^n - u_i^n| for every periodic state and "
            f"every dt/dx > 0 whose Courant number nu = (dt/dx) * max_j |s_j|, s_j = {speed} at the interface "
            f"(uL, uR) = (u_j, u_{{j+1}}), lies in [{r[0]}, {r[1]}]")


def speed_expr(spec: dict):
    """The parsed claims.courant_speed; ValueError if it is no expression in uL, uR alone."""
    text = spec["claims"][KEY]
    if not isinstance(text, str):
        raise ValueError(f"claims.{KEY} is not an expression")
    e = checks._expr(spec, text)
    extra = expr_variables(e) - {"uL", "uR"}
    if extra:
        raise ValueError(f"claims.{KEY} = {text} uses {', '.join(sorted(extra))}; it may use uL, uR only")
    return e


def speeds(s, u: list) -> list:
    """s at every periodic interface (u_j, u_{j+1}), exact (replay.Failed if it has no value there)."""
    n = len(u)
    return [replay.value(s, {"uL": u[j], "uR": u[(j + 1) % n]}) for j in range(n)]


def tv_increase(spec: dict, r) -> dict:
    """See the module docstring. r = (lo, hi) with lo <= hi (limiters.tv_increase has checked both)."""
    from . import limiters as L
    lo, hi = r
    text = spec["claims"][KEY]
    c = claim(r, text)
    try:
        s = speed_expr(spec)
        H = checks.update(spec)
        flux = checks.numerical_flux(spec)
        Hi, Fi, si = intern(H), (None if flux is None else intern(flux)), intern(s)
    except Exception as ex:                                       # noqa: BLE001 (a parse error is coverage)
        return result("tv_increase", UNKNOWN, c, f"claims.{KEY} or the update not read: {ex}")
    nus = list(dict.fromkeys([lo + (hi - lo) * Fraction(t, 8) for t in (4, 8, 6, 2, 7, 1, 5, 3)]))
    tries = [([Fraction(x) for x in u], Fraction(nu), f"{SUPPLIED}: {why}") for u, nu, why in SEEDS]
    tried, hit = 0, None
    for u, nu, source in tries + [([Fraction(x) for x in d], nu, "search") for d in L._candidates() for nu in nus]:
        if not lo <= nu <= hi or nu <= 0:
            continue
        try:
            m = max(abs(x) for x in speeds(si, u))
            if m == 0:
                continue
            tried += 1
            v = L._step(Hi, u, nu / m, Fi)
        except (replay.Failed, replay.OutsideFragment) as ex:
            return result("tv_increase", UNKNOWN, c, f"no exact value in the search: {ex}")
        if v is not None and L.total_variation(v) > L.total_variation(u):
            hit = (u, nu, source)
            break
    if hit is None:
        return result("tv_increase", UNKNOWN, c,
                      f"no TV increase among {tried} (state, Courant number) pairs ({len(SEEDS)} supplied states, then "
                      "the search); a failed search proves nothing")
    u, nu, source = hit
    try:
        sp = speeds(s, u)
        m = max(abs(x) for x in sp)
        replay.require("the largest interface speed is non-zero", m, "!=", 0)
        lam = nu / m
        replay.in_range("the Courant number nu = lam*max_j |s_j|", lam * m, lo, hi)
        replay.require("dt/dx is positive", 0, "<", lam)
        v = replay.scalar_step(H, u, lam)
        tv0, tv1 = replay.total_variation(u), replay.total_variation(v)
        replay.require("the total variation rises", tv0, "<", tv1)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("tv_increase", ex, c)
    wit = {"periodic state u^n": [str(x) for x in u], "nu": str(nu), "lam": str(lam),
           "interface speeds s_j = s(u_j, u_{j+1})": [str(x) for x in sp], "max_j |s_j|": str(m),
           "u^{n+1}": [str(x) for x in v], "TV(u^n)": str(tv0), "TV(u^{n+1})": str(tv1), "source": source}
    return result("tv_increase", REFUTED, c,
                  f"TV grows from {tv0} to {tv1} in one step at Courant number {nu} (dt/dx = {lam}) on the periodic "
                  f"state {[str(x) for x in u]} ({source})", wit,
                  [f"periodic grid; the Courant number is lam * max_j |s_j| with s = {text} (claims.{KEY})"])


def _pinned_limiter(spec: dict) -> str | None:
    """The limiter whose pinned spec this is (pde, numerical flux and courant_speed equal as parsed
    expressions, no params), else None."""
    if spec.get("params"):
        return None
    try:
        got = {"pde": to_str(parse(spec["pde"]["flux"])), "numerical_flux": to_str(parse(spec["scheme"]["numerical_flux"])),
               "courant_speed": to_str(parse(spec["claims"][KEY]))}
    except Exception:                                             # noqa: BLE001
        return None
    for k, want in PINNED.items():
        if got == {x: to_str(parse(y)) for x, y in want.items()}:
            return k
    return None


def lean_citation(spec: dict, r) -> tuple[str | None, str | None, str]:
    """(the cited theorem, the measured store that holds it accepted, what was checked) if the Lean route applies,
    else (None, None, why not)."""
    k = _pinned_limiter(spec)
    if k is None:
        return None, None, "the spec is not one of the pinned order-2 Burgers fluxes the Lean theorems are about"
    name, bound = THEOREMS[k]
    if not (0 <= r[0] and r[1] <= bound):
        return None, None, f"[{r[0]}, {r[1]}] is not inside [0, {bound}], the range of {name}"
    store, how = lean_cite.kernel_checked((name, *SUPPORT), LEAN_FILE)
    if store is None:
        return None, None, how
    return name, store, (f"the spec is the pinned {k} flux (pde, numerical_flux and claims.{KEY} equal as parsed "
                         f"expressions), [{r[0]}, {r[1]}] lies in [0, {bound}]; {how}")


def tvd_harten(spec: dict, r) -> dict:
    """See the module docstring. r = (lo, hi) with lo <= hi (limiters.tvd_harten has checked both)."""
    text = spec["claims"][KEY]
    c = claim(r, text)
    try:
        speed_expr(spec)
    except Exception as ex:                                       # noqa: BLE001
        return result("tvd_harten", UNKNOWN, c, f"{AWAITS}; claims.{KEY} not read: {ex}")
    name, store, how = lean_citation(spec, r)
    if name is None:
        return result("tvd_harten", UNKNOWN, c,
                      f"{AWAITS}: Harten's coefficients of the nonlinear step are bounded only by a proof, and no "
                      f"sampled or searched check gives VERIFIED here ({how})")
    return lean_cite.cited(result("tvd_harten", VERIFIED, c, f"by {name}: {how}",
                                  {"lean theorem": name, "rests on": list(SUPPORT), "measured store": store},
                                  [f"the Courant number is lam * max_j |s_j| with s = {text} (claims.{KEY})"]))
