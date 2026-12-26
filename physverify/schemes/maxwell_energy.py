"""The electromagnetic energy of one step for the 1D vacuum Maxwell equations (the spec key claims.em_energy.cfl = C).

The claim, for state [E, B] and flux [c^2*B, E]: on every periodic grid, for all data and every lam = dt/dx > 0 with
c*lam <= C, one time step does not increase H = sum_i (E_i^2 + c^2*B_i^2)/2. The claim fixes H; a spec cannot state
another energy. c is a fixed number > 0 (`params`). The condition does not depend on the data, so it holds at every later
step with the same lam: H never increases over any number of steps.

The stepper is stated in claims.em_energy.method or claims.ssp.method. One of them alone counts for everything here; two
with different Butcher matrices: UNKNOWN; none: forward Euler.

The one row, `maxwell_energy` (exact arithmetic, not floats):

- UNKNOWN, and nothing is replayed, unless pde.state is [E, B] in this order and pde.flux is the pinned one: for the same
  physics in another order or scaling, H would be summed over the wrong components.
- VERIFIED only by `lean_citation`: the numerical flux is the pinned one too (PINNED: the Rusanov flux with viscosity
  speed c, compared as parsed expressions), C <= 1, and lean_cite.kernel_checked holds for the theorems of
  lean/PhysVerify/MaxwellEnergy.lean for the stepper: `energy_iff` (N >= 2 cells) and `nonincreasing` (N >= 1) for forward
  Euler, `ssp_rk2` and `ssp_rk3` for the two methods with the Butcher matrices of the Lean definitions. These two give a
  sufficient bound only. tests/test_maxwell_energy_seam.py ties the Lean steps to the checker's.
- REFUTED, for forward Euler only, after replay.py computes the whole step from the spec's own expressions at lam = C/c and
  H is larger after it, on one of two states: E = 1 in one of two cells (for the pinned scheme it gains C*(C - 1), so it
  works for every C > 1), or four cells with E + c*B = 2, 0, -2, 0 and E - c*B = 0. No growth on either: UNKNOWN.
- C <= 0: MALFORMED (no lam > 0 meets the condition).
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .. import limits
from ..expr import intern, parse, to_str
from . import checks, lean_cite, replay, ssp, systems
from .checks import REFUTED, UNKNOWN, VERIFIED, result

CHECK, CLAIM, KEY = "maxwell_energy", "em_energy_nonincreasing_under_cfl", "em_energy"
LEAN_FILE = Path(__file__).resolve().parents[2] / "lean" / "PhysVerify" / "MaxwellEnergy.lean"
THEOREMS = {"forward_euler": ("energy_iff", "nonincreasing"), "ssprk22": ("ssp_rk2",), "ssprk33": ("ssp_rk3",)}
CITED = tuple(t for ts in THEOREMS.values() for t in ts)   # what the measured run's registry must hold (lean_cite.CITING)
NAMES = {"forward_euler": "forward-Euler", "ssprk22": "SSP-RK2", "ssprk33": "SSP-RK3"}
BOUND = Fraction(1)
STATE = ["E", "B"]
PINNED = {"flux": ["c^2*B", "E"],
          "numerical_flux": ["(c^2*BL + c^2*BR)/2 - (c/2)*(ER - EL)", "(EL + ER)/2 - (c/2)*(BR - BL)"]}


def statement(c, C, stepper: str = "time") -> str:
    return (f"on every periodic grid, for all data and every lam = dt/dx > 0 with c*lam <= {C} (c = {c}), one {stepper} step "
            "does not increase H = sum_i (E_i^2 + c^2*B_i^2)/2")


def _same(got, want: list) -> bool:
    """Are the two lists of expressions equal as parsed trees?"""
    return (isinstance(got, list) and len(got) == len(want)
            and all(to_str(parse(a)) == to_str(parse(b)) for a, b in zip(got, want)))


def _number(x, what: str) -> Fraction:
    if isinstance(x, bool):
        raise ValueError(f"{what} is not a number")
    return limits.fraction(x)


def _speed(spec: dict) -> tuple[Fraction | None, str]:
    """(c, "") or (None, why it is not a number > 0)."""
    if "c" in (spec["pde"].get("parameters") or {}):
        return None, "c is symbolic (pde.parameters); the claim needs a number > 0 in params"
    if "c" not in (spec.get("params") or {}):
        return None, "c is missing: the claim needs a number > 0 in params"
    c = _number(spec["params"]["c"], "params.c")
    return (c, "") if c > 0 else (None, f"c = {c} is not > 0")


def _stepper(spec: dict) -> tuple[str | None, str]:
    """(the key of THEOREMS with the stated Butcher matrix, "") or (None, why there is none)."""
    stated = {f"claims.{b}.method": ssp.method_K(spec["claims"][b]["method"])[0]
              for b in (KEY, "ssp") if "method" in (spec["claims"].get(b) or {})}
    if len(stated) == 2 and len({str(K) for K in stated.values()}) == 2:
        return None, f"{' and '.join(stated)} state different time steppers"
    K = next(iter(stated.values()), ssp.method_K("forward_euler")[0])
    for name in THEOREMS:
        if ssp.method_K(name)[0] == K:
            return name, ""
    return None, f"{next(iter(stated))} is not forward Euler, SSP-RK2 or SSP-RK3 (compared by Butcher matrix)"


def _config(spec: dict):
    """((c, C, stepper, claim), None) or (None, the row)."""
    say = lambda status, why, s=statement("params.c", f"claims.{KEY}.cfl"): (None, result(CHECK, status, s, why))
    given = spec.get("claims", {}).get(KEY)
    if not isinstance(given, dict) or "cfl" not in given:
        return say(UNKNOWN, f"claims.{KEY}.cfl is missing")
    if extra := sorted(set(given) - {"cfl", "method"}):
        return say(UNKNOWN, f"not read: {', '.join(f'claims.{KEY}.{k}' for k in extra)}")
    try:
        c, why = _speed(spec)
        if c is None:
            return say(UNKNOWN, why)
        C = _number(given["cfl"], f"claims.{KEY}.cfl")
        s = statement(c, C)
        if spec["pde"].get("state") != STATE or not _same(spec["pde"]["flux"], PINNED["flux"]):
            return say(UNKNOWN, f"the claim is read only for pde.state = {STATE} and pde.flux = {PINNED['flux']}", s)
        if dom := sorted(spec["pde"].get("domain") or {}):
            return say(UNKNOWN, f"pde.domain restricts {', '.join(dom)}; the claim is about all data", s)
        if C <= 0:
            return None, checks.ill_posed(CHECK, s, f"empty set of steps: claims.{KEY}.cfl = {C} <= 0, and c*lam > 0 for "
                                          "every lam > 0", {"bound": str(C)})
        stepper, why = _stepper(spec)
        if stepper is None:
            return say(UNKNOWN, why, s)
    except limits.OutsideBounds:
        raise
    except Exception as ex:                                       # noqa: BLE001 (a parse error is coverage)
        return say(UNKNOWN, f"not read: {ex}")
    return (c, C, stepper, statement(c, C, NAMES[stepper])), None


# ---------------------------------------------------------------- VERIFIED: the Lean theorems

def pinned(spec: dict) -> bool:
    """The numerical flux equals PINNED as parsed expressions; nothing else is under scheme and c is the only parameter.
    (`_config` has compared the state and the pde flux.)"""
    return (set(spec["scheme"]) == {"numerical_flux"} and set(spec["params"]) == {"c"}
            and not spec["pde"].get("parameters") and _same(spec["scheme"]["numerical_flux"], PINNED["numerical_flux"]))


def lean_citation(spec: dict, C: Fraction, stepper: str) -> tuple[str | None, str]:
    """(the measured store that holds the stepper's theorems accepted, what was checked), or (None, why not)."""
    if not pinned(spec):
        return None, "the scheme is not the pinned one (Rusanov flux with viscosity speed c)"
    if C > BOUND:
        return None, f"the claimed CFL number {C} is above {BOUND}, the bound of {THEOREMS[stepper][0]}"
    store, how = lean_cite.kernel_checked(THEOREMS[stepper], LEAN_FILE)
    return store, how if store is None else (
        f"the spec is the pinned scheme (pde.flux and numerical_flux equal as parsed expressions), C = {C} <= {BOUND}; {how}")


# ---------------------------------------------------------------- REFUTED: the exact replay

def energy(c: Fraction, cells: list[dict]) -> Fraction:
    return sum(((q["E"] ** 2 + c ** 2 * q["B"] ** 2) / 2 for q in cells), Fraction(0))


def witnesses(c: Fraction) -> dict[str, list[dict]]:
    """The two states tried: E = 1 in one of two cells; the right-going wave E + c*B = 2, 0, -2, 0 on four cells."""
    return {"E = 1 in one of two cells": [{"E": Fraction(e), "B": Fraction(0)} for e in (1, 0)],
            "the wave E + c*B = 2, 0, -2, 0, E - c*B = 0 on four cells": [{"E": Fraction(e), "B": e / c}
                                                                          for e in (1, 0, -1, 0)]}


def _refute(spec: dict, c: Fraction, C: Fraction, s: str) -> tuple[dict | None, str]:
    """(the REFUTED row, "") if the forward-Euler step increases H on a state of `witnesses`, else (None, why not)."""
    sys = systems._algebraic_system(spec)
    updates, lam = {k: intern(e) for k, e in zip(sys["state"], sys["update"])}, C / c
    for name, data in witnesses(c).items():
        new = replay.step(updates, data, {"lam": lam})
        before, after = energy(c, data), energy(c, new)
        if after <= before:
            continue
        replay.require("lam is positive", 0, "<", lam)
        replay.require("the CFL condition holds", c * lam, "<=", C)
        replay.require("the step increases the energy", before, "<", after)
        show = lambda cells: [{k: str(v) for k, v in q.items()} for q in cells]
        return result(CHECK, REFUTED, s, f"at lam = {lam} (c*lam = {c * lam}) the energy goes from {before} to {after} for "
                      f"{name} (exact replay of the spec's step)",
                      {"periodic state": show(data), "lam": str(lam), "c": str(c), "energy before": str(before),
                       "energy after": str(after), "state after the step": show(new)}, _assumes("forward_euler")), ""
    return None, f"the step does not increase H for {' or '.join(witnesses(c))}; that proves nothing"


def _assumes(stepper: str) -> list[str]:
    return [f"periodic grid, exact arithmetic, one {NAMES[stepper]} step"]


def maxwell_energy(spec: dict) -> dict:
    """See the module docstring."""
    got, bad = _config(spec)
    if bad:
        return bad
    c, C, stepper, s = got
    store, how = lean_citation(spec, C, stepper)
    if store is not None:
        names = THEOREMS[stepper]
        by, more = ((f"{names[0]} (N >= 2 cells) and {names[1]} (N >= 1)",
                     f"{names[0]}: with N >= 2 the claim holds only for C <= {BOUND}") if stepper == "forward_euler" else
                    (names[0], f"{names[0]} gives a sufficient bound; nothing is said about C > {BOUND}"))
        return result(CHECK, VERIFIED, s, f"by {by}: {how}; {more}. The condition does not depend on the data, so H never "
                      "increases over any number of steps with the same lam",
                      {"lean theorem": names[0], "rests on": list(names[1:]), "measured store": store},
                      [*_assumes(stepper), "lam = dt/dx > 0"])
    if stepper != "forward_euler":
        return result(CHECK, UNKNOWN, s, f"no Lean theorem cited ({how}); a counterexample is searched for forward Euler only")
    try:
        row, why = _refute(spec, c, C, s)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed(CHECK, ex, s)
    return row or result(CHECK, UNKNOWN, s, f"no Lean theorem cited ({how}); no counterexample: {why}")
