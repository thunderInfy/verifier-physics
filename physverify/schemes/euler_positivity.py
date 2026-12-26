"""Positive density and pressure of one step for the 1D Euler equations (the spec key claims.positivity.cfl = C).

The claim, for state [rho, m, E], pressure p = (gamma - 1)*(E - m^2/(2*rho)) and velocity u = m/rho: on every periodic
grid, for all data with rho > 0 and p > 0 and every lam = dt/dx > 0 with lam*(|u_j| + sqrt(gamma*p_j/rho_j)) <= C in
every cell, ONE forward-Euler step gives rho > 0 and p > 0 in every cell. It is no claim for all time: the condition has
to hold again at the next step. gamma is a fixed number > 1 (`params`).

The one row, `euler_positivity` (exact arithmetic, not floats):

- VERIFIED only by `lean_citation`: the spec is the pinned scheme (PINNED: the Euler flux and the Rusanov flux whose
  face speed is the larger |u| + c of the two cells, compared as parsed expressions), C <= 1, and
  lean_cite.kernel_checked holds for the theorems of lean/PhysVerify/EulerPositivity.lean. `positive_iff_real` is the
  claim over the reals (N >= 2 cells); `sufficient` covers N = 1 as well. Over the rationals `sufficient` alone would
  speak only of states whose sound speeds are rational. tests/test_euler_positivity_seam.py ties the Lean step to
  the checker's.
- REFUTED only after replay.py computes the whole step from the spec's own expressions, and rho or p of a cell is not
  positive. The data are those of the Lean theorem `sharp`: gas at rest on two cells, equal sound speeds 1, density 1 in
  one cell and e in the other. gamma*p/rho = 1 is a square, so nothing is rounded. For the pinned scheme they work
  for every C > 1. Another numerical flux is refuted if it fails on them; if not, the row is UNKNOWN.
- A time stepper other than forward Euler: UNKNOWN. The speeds change from stage to stage, so C <= 1 on the data does not
  give C <= 1 at the stages, and the step is not carried over by convexity.
- C <= 0: MALFORMED (the sound speed is positive, so no state meets the condition).
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .. import limits
from ..expr import intern, parse, to_str
from . import checks, lean_cite, replay, ssp, systems
from .checks import REFUTED, UNKNOWN, VERIFIED, result

CHECK, CLAIM, KEY = "euler_positivity", "positive_density_pressure_under_cfl", "positivity"
LEAN_FILE = Path(__file__).resolve().parents[2] / "lean" / "PhysVerify" / "EulerPositivity.lean"
CITED = ("positive_iff_real", "sufficient")          # what the measured run's registry must hold (lean_cite.CITING)
BOUND = Fraction(1)
STATE = ["rho", "m", "E"]


def _flux(s: str) -> tuple[str, str, str]:
    """The Euler flux at the state with suffix s ("", "L" or "R")."""
    u, p = f"m{s}/rho{s}", f"(gamma - 1)*(E{s} - m{s}^2/(2*rho{s}))"
    return f"m{s}", f"m{s}*({u}) + {p}", f"({u})*(E{s} + {p})"


def _speed(s: str) -> str:
    return f"abs(m{s}/rho{s}) + sqrt(gamma*((gamma - 1)*(E{s} - m{s}^2/(2*rho{s})))/rho{s})"


PINNED = {"flux": list(_flux("")),
          "numerical_flux": [f"({fl} + {fr})/2 - max({_speed('L')}, {_speed('R')})/2*({c}R - {c}L)"
                             for c, fl, fr in zip(STATE, _flux("L"), _flux("R"))]}
ASSUMES = ["periodic grid, exact arithmetic, one forward-Euler step"]


def statement(gamma, C) -> str:
    return (f"on every periodic grid, for all data with rho > 0 and p > 0 (gamma = {gamma}) and every lam = dt/dx > 0 with "
            f"lam*(|u_j| + sqrt(gamma*p_j/rho_j)) <= {C} in every cell, one forward-Euler step gives rho > 0 and p > 0 in "
            "every cell")


def _same(got, want: list) -> bool:
    """Are the two lists of expressions equal as parsed trees?"""
    return (isinstance(got, list) and len(got) == len(want)
            and all(to_str(parse(a)) == to_str(parse(b)) for a, b in zip(got, want)))


def _gamma(spec: dict) -> tuple[Fraction | None, str]:
    """(gamma, "") or (None, why it is not a number > 1)."""
    if "gamma" in (spec["pde"].get("parameters") or {}):
        return None, "gamma is symbolic (pde.parameters); the claim needs a number > 1 in params"
    if "gamma" not in (spec.get("params") or {}):
        return None, "gamma is missing: the claim needs a number > 1 in params"
    g = limits.fraction(spec["params"]["gamma"])
    return (g, "") if g > 1 else (None, f"gamma = {g} is not > 1")


def _config(spec: dict):
    """((gamma, C, claim), None) or (None, the row)."""
    say = lambda status, why, c=statement("params.gamma", "claims.positivity.cfl"): (None, result(CHECK, status, c, why))
    given = spec.get("claims", {}).get(KEY)
    if not isinstance(given, dict) or "cfl" not in given:
        return say(UNKNOWN, f"claims.{KEY}.cfl is missing")
    if extra := sorted(set(given) - {"cfl", "method"}):
        return say(UNKNOWN, f"not read: {', '.join(f'claims.{KEY}.{k}' for k in extra)}")
    try:
        gamma, why = _gamma(spec)
        if gamma is None:
            return say(UNKNOWN, why)
        if isinstance(given["cfl"], bool):
            raise ValueError(f"claims.{KEY}.cfl is not a number")
        C = limits.fraction(given["cfl"])
        c = statement(gamma, C)
        if spec["pde"].get("state") != STATE or not _same(spec["pde"]["flux"], PINNED["flux"]):
            return say(UNKNOWN, f"the claim is read only for pde.state = {STATE} and pde.flux = {PINNED['flux']}", c)
        if other := sorted(set(spec["pde"].get("domain") or {}) - {"rho", "E"}):
            return say(UNKNOWN, f"pde.domain restricts {', '.join(other)}; the claim is about all data with rho > 0, p > 0", c)
        if C <= 0:
            return None, checks.ill_posed(CHECK, c, f"empty set of states: claims.{KEY}.cfl = {C} <= 0, and the sound speed "
                                          "is positive at every state with rho > 0 and p > 0", {"bound": str(C)})
        for block in (KEY, "ssp"):                                # a stepper stated in either place
            method = (spec["claims"].get(block) or {}).get("method", "forward_euler")
            if ssp.method_K(method)[0] != ssp.method_K("forward_euler")[0]:
                return say(UNKNOWN, f"claims.{block}.method is not forward Euler: the speeds change from stage to stage, so "
                           "the CFL condition on the data does not give it at the stages", c)
    except limits.OutsideBounds:
        raise
    except Exception as ex:                                       # noqa: BLE001 (a parse error is coverage)
        return say(UNKNOWN, f"not read: {ex}")
    return (gamma, C, c), None


# ---------------------------------------------------------------- VERIFIED: the Lean theorems

def pinned(spec: dict) -> bool:
    """The numerical flux equals PINNED as parsed expressions; nothing else is under scheme and gamma is the only
    parameter. (`_config` has compared the state and the pde flux.)"""
    return (set(spec["scheme"]) == {"numerical_flux"} and set(spec["params"]) == {"gamma"}
            and not spec["pde"].get("parameters") and _same(spec["scheme"]["numerical_flux"], PINNED["numerical_flux"]))


def lean_citation(spec: dict, C: Fraction) -> tuple[str | None, str]:
    """(the measured store that holds the theorems accepted, what was checked), or (None, why not)."""
    if not pinned(spec):
        return None, "the scheme is not the pinned one (Rusanov flux, face speed max(|uL| + cL, |uR| + cR))"
    if C > BOUND:
        return None, f"the claimed CFL number {C} is above {BOUND}, the bound of {CITED[0]}"
    store, how = lean_cite.kernel_checked(CITED, LEAN_FILE)
    return store, how if store is None else (
        f"the spec is the pinned scheme (pde.flux and numerical_flux equal as parsed expressions), C = {C} <= {BOUND}; {how}")


# ---------------------------------------------------------------- REFUTED: the exact replay

def pressure(gamma: Fraction, q: dict) -> Fraction:
    return (gamma - 1) * (q["E"] - q["m"] ** 2 / (2 * q["rho"]))


def meets_cfl(gamma: Fraction, q: dict, lam: Fraction, C: Fraction) -> bool:
    """lam*(|u| + c) <= C for the sound speed c = sqrt(gamma*p/rho), by squares: c <= s iff s >= 0 and c^2 <= s^2."""
    s = C / lam - abs(q["m"] / q["rho"])
    return s >= 0 and gamma * pressure(gamma, q) <= s ** 2 * q["rho"]


def witness(gamma: Fraction, C: Fraction) -> list[dict]:
    """Gas at rest on two cells with density 1 and e and sound speed 1. The pinned scheme gives the first cell the density
    1 - lam*(1 - e), so with lam = C > 1 any e < (C - 1)/C makes it negative."""
    e = min(Fraction(1, 16), (C - 1) / (2 * C)) if C > 1 else Fraction(1, 16)
    return [{"rho": r, "m": Fraction(0), "E": r / (gamma * (gamma - 1))} for r in (Fraction(1), e)]


def _refute(spec: dict, gamma: Fraction, C: Fraction, c: str) -> tuple[dict | None, str]:
    """(the REFUTED row, "") if the step of `witness` leaves the positive states, else (None, why not)."""
    sys = systems._algebraic_system(spec)
    data, lam = witness(gamma, C), C                              # equal sound speeds 1: lam*(|u| + c) = lam = C
    new = replay.step({k: intern(e) for k, e in zip(sys["state"], sys["update"])}, data, {"lam": lam})
    bad = [j for j, q in enumerate(new) if q["rho"] <= 0 or pressure(gamma, q) <= 0]
    if not bad:
        return None, "the step of the two-cell data at rest stays positive; that proves nothing"
    replay.require("lam is positive", 0, "<", lam)
    for q in data:
        replay.require("rho of the data is positive", 0, "<", q["rho"])
        replay.require("p of the data is positive", 0, "<", pressure(gamma, q))
        replay.require("the CFL condition holds on the data", meets_cfl(gamma, q, lam, C), "==", True)
    j, q = bad[0], new[bad[0]]
    what = f"rho = {q['rho']}" if q["rho"] <= 0 else f"p = {pressure(gamma, q)}"
    show = lambda cells: [{k: str(v) for k, v in x.items()} for x in cells]
    return result(CHECK, REFUTED, c, f"at lam = {lam} cell {j} gets {what} <= 0 from positive data at rest on {len(data)} cells "
                  f"with lam*(|u| + c) = {C} in each (exact replay of the spec's step)",
                  {"periodic state": show(data), "lam": str(lam), "gamma": str(gamma), "cell": j,
                   "state after the step": show(new)}, ASSUMES), ""


def euler_positivity(spec: dict) -> dict:
    """See the module docstring."""
    got, bad = _config(spec)
    if bad:
        return bad
    gamma, C, c = got
    store, how = lean_citation(spec, C)
    if store is not None:
        return result(CHECK, VERIFIED, c, f"by {CITED[0]} (N >= 2 cells) and {CITED[1]} (N >= 1): {how}; {CITED[0]}: with N >= 2 "
                      f"the claim holds only for C <= {BOUND}",
                      {"lean theorem": CITED[0], "rests on": list(CITED[1:]), "measured store": store},
                      [*ASSUMES, "lam = dt/dx > 0"])
    try:
        row, why = _refute(spec, gamma, C, c)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed(CHECK, ex, c)
    return row or result(CHECK, UNKNOWN, c, f"no Lean theorem cited ({how}); no counterexample: {why}")
