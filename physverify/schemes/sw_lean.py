"""Depth positivity for PyClaw's order-1 shallow-water steps (specs/shallow-water/): two witnesses and a Lean route.

`systems.depth_positivity_exact` decides the claim for fluxes it can write as polynomials in the depths and
velocities. The Roe and HLL fluxes of riemann/shallow_1D_py.py divide by square roots (sqrt(hL) + sqrt(hR),
sqrt(g (hL + hR)/2)), so it returns UNKNOWN on them. `depth_positivity_exact` here runs it first and returns its
row unchanged unless that row is UNKNOWN on a shallow-water spec that claims h > 0, g > 0 and a CFL number c > 0.
Then:

- REFUTED by the witness R3 of research/milestone-sw/SCOPE.md (section c), if c >= 1: the stencil cells 0..2 of
  h = (49, 289, 961, 289), u = (-155/2, -155/2, 31/2, 0), g = 1, dt/dx = 2/189, whose state CFL numbers are
  169/189, 1 and 93/189. replay.py recomputes the CFL numbers and h_1^{n+1} from the spec's own depth update in
  Fractions (every square root there is of a rational square); the row says "supplied (SCOPE.md R3)". Constant
  extension of the stencil gives positive periodic data whose first step has h <= 0, as for the searched
  counterexamples of depth_positivity_exact. The Roe step gives h_1^{n+1} = -121/400.
- For 0 < c < 1, construct a three-cell candidate for the pinned Roe flux (efix off). Only replay of the
  spec update at the reported state and complete denominator evidence can give REFUTED.
- VERIFIED only by `lean_citation`: the spec is the pinned HLL flux (pde, numerical_flux equal as parsed
  expressions, no params), c <= 1, and lean_cite.kernel_checked holds for `pyclaw_hll_depth_pos` and the lemmas
  it rests on (CITED): the registry citations of the measured Lean store (MAIN_STORE) hold each accepted by the
  kernel on the standard axioms only, and lean/PhysVerify/ShallowWaterHLL.lean declares them with no sorry, admit
  or axiom (the text check alone never gives VERIFIED), as for courant.lean_citation. Otherwise UNKNOWN, "awaits
  pyclaw_hll_depth_pos (Lean)".

The spec's denominators (square roots, s1 - s2) are 0 at no state of h > 0, g > 0, but they are not monomials, so
the partial-domain rule of schemes/__init__.py would make both rows UNKNOWN. Each row therefore lists every written
denominator under SETTLED with why it is non-zero (`_settled` there keeps the row only if the list is complete):
each refutation with its exact values at both interfaces and the three cells (`settled_at`), the Lean row with the
argument for the pinned HLL flux (`settled_hll`: a depth or its square root; s1 - s2 <= -2 cbar < 0).

The CFL number here is the verifier's state CFL, lam * max_j (|u_j| + sqrt(g h_j)), not PyClaw's Courant number
lam * max |s_p| over the waves (SCOPE.md gap 4). For HLL with Einfeldt's speeds the two are equal; for Roe the
Courant number is at most the state CFL.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .. import limits
from ..defined import as_written
from ..expr import intern, parse, to_str, variables
from . import SETTLED, _denominators, checks, lean_cite, poly, replay, sw_flux, systems
from .checks import REFUTED, UNKNOWN, VERIFIED, result

AWAITS = "awaits pyclaw_hll_depth_pos (Lean)"
THEOREM = "pyclaw_hll_depth_pos"
SUPPORT = ("hll_depth_pos", "hll_speed_le_state")
CITED = (THEOREM, *SUPPORT)                          # what the measured run's registry must hold (lean_cite.CITING)
LEAN_FILE = Path(__file__).resolve().parents[2] / "lean" / "PhysVerify" / "ShallowWaterHLL.lean"
BOUND = Fraction(1)                                  # the theorem's state CFL bound

# PyClaw's shallow_hll_1D (efix off) as F = f(qL) + min(s1, 0) (q_hat - qL) + min(s2, 0) (qR - q_hat), Einfeldt's
# speeds s1 = min(ubar -+ cbar, uL -+ cL), s2 = max(ubar +- cbar, uR +- cR) with Roe's averages.
_UBAR = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR))"
_CBAR = "sqrt(g*(hL + hR)/2)"
_S1 = f"min(min({_UBAR} + {_CBAR}, {_UBAR} - {_CBAR}), min(mL/hL + sqrt(g*hL), mL/hL - sqrt(g*hL)))"
_S2 = f"max(max({_UBAR} + {_CBAR}, {_UBAR} - {_CBAR}), max(mR/hR + sqrt(g*hR), mR/hR - sqrt(g*hR)))"
_QH = f"((mR - mL - {_S2}*hR + {_S1}*hL)/({_S1} - {_S2}))"
_QM = f"((mR^2/hR + g*hR^2/2 - (mL^2/hL + g*hL^2/2) - {_S2}*mR + {_S1}*mL)/({_S1} - {_S2}))"
PINNED = {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"],
          "numerical_flux": [f"mL + min({_S1}, 0)*({_QH} - hL) + min({_S2}, 0)*(hR - {_QH})",
                             f"mL^2/hL + g*hL^2/2 + min({_S1}, 0)*({_QM} - mL) + min({_S2}, 0)*(mR - {_QM})"]}

# Roe with efix off. Each left-going depth fluctuation contributes its speed times as much momentum.
_SLOW, _FAST = f"({_UBAR} - {_CBAR})", f"({_UBAR} + {_CBAR})"
_LEFT1 = f"min({_SLOW}, 0)*(-(mR - mL) + {_FAST}*(hR - hL))/(2*{_CBAR})"
_LEFT2 = f"min({_FAST}, 0)*((mR - mL) - {_SLOW}*(hR - hL))/(2*{_CBAR})"
ROE_FLUX = [f"mL + {_LEFT1} + {_LEFT2}", f"mL^2/hL + g*hL^2/2 + {_LEFT1}*{_SLOW} + {_LEFT2}*{_FAST}"]
ROE_MAX_PAIRS = 52  # Including (7, 5). Pair 52 first meets the old minimum bound 1/(2**128 - 1).

SUPPLIED = "supplied (SCOPE.md R3)"
# R3's stencil cells 0, 1, 2 (i = 1) in the slots of depth_positivity_exact, and the state CFL bound it needs.
R3 = {"lam": "2/189", "g": "1", "hm1": "49", "mm1": "-7595/2", "h0": "289", "m0": "-44795/2", "hp1": "961",
      "mp1": "29791/2"}
R3_CFL = Fraction(1)


def _applies(spec: dict, c) -> bool:
    pde = spec["pde"]
    try:
        c = Fraction(c)
    except (TypeError, ValueError):
        return False
    return (c > 0 and pde.get("domain", {}).get("h") == "positive" and pde.get("parameters", {}).get("g") == "positive"
            and systems._shallow_water(spec))


def is_pinned_hll(spec: dict) -> bool:
    """The spec is PINNED: state, pde flux and numerical flux equal as parsed expressions, and no params."""
    if spec.get("params"):
        return False
    try:
        same = lambda a, b: len(a) == len(b) and all(to_str(parse(x)) == to_str(parse(y)) for x, y in zip(a, b))
        pde, nf = spec["pde"], spec["scheme"].get("numerical_flux")
        return (pde["state"] == PINNED["state"] and isinstance(nf, list) and same(pde["flux"], PINNED["flux"])
                and same(nf, PINNED["numerical_flux"]))
    except Exception:                                             # noqa: BLE001
        return False


def lean_citation(spec: dict, c: Fraction) -> tuple[str | None, str | None, str]:
    """(the cited theorem, the measured store that holds it accepted, what was checked) if the Lean route applies,
    else (None, None, why not)."""
    if not is_pinned_hll(spec):
        return None, None, "the spec is not the pinned HLL flux (PyClaw's shallow_hll_1D) the Lean theorem is about"
    if c > BOUND:
        return None, None, f"the claimed state CFL {c} exceeds {BOUND}, the bound of {THEOREM}"
    store, how = lean_cite.kernel_checked(CITED, LEAN_FILE)
    if store is None:
        return None, None, how
    return THEOREM, store, (f"the spec is the pinned HLL flux (pde and numerical_flux equal as parsed expressions), "
                            f"the state CFL {c} is at most {BOUND}, and {how}")


_PAIR, _CELL = ("hL", "mL", "hR", "mR"), ("h", "m")


def settled_at(spec: dict, pt: dict) -> dict | None:
    """{denominator as written: its values} for every denominator the spec writes, each evaluated exactly at the
    two interfaces (numerical flux) or the three cells (pde flux) of the stencil state pt and non-zero at all of
    them; None if one is 0 there, has no exact value, or is in other variables."""
    cells = [{"h": pt[f"h{j}"], "m": pt[f"m{j}"]} for j in systems.SLOTS]
    pairs = [{"hL": a["h"], "mL": a["m"], "hR": b["h"], "mR": b["m"]} for a, b in zip(cells, cells[1:])]
    out = {}
    for text, d in _denominators(spec).items():
        free = variables(d) - {"g", "lam"}
        at = pairs if free <= set(_PAIR) else cells if free <= set(_CELL) else None
        if at is None:
            return None
        vals = [replay.evaluate(intern(d), {**x, "g": pt["g"], "lam": pt["lam"]}) for x in at]
        if any(v is None or v == 0 for v in vals):
            return None
        out[text] = "non-zero at the witness: " + ", ".join(map(str, vals))
    return out


# Why each denominator of the pinned HLL flux is non-zero at every state of h > 0, g > 0.
_POSITIVE = ("a depth, or the square root of one, or a sum of such (h > 0)")
_SPEEDS = ("s1 - s2 <= (ubar - cbar) - (ubar + cbar) = -2 cbar < 0, cbar = sqrt(g (hL + hR)/2) > 0 (g > 0, h > 0)")


def settled_hll(spec: dict) -> dict | None:
    """{denominator: why it is non-zero on the domain} for the pinned HLL spec, else None."""
    if not is_pinned_hll(spec):
        return None
    why = dict.fromkeys(("h", "hL", "hR", "sqrt(hL)", "sqrt(hR)", "sqrt(hL) + sqrt(hR)"), _POSITIVE)
    why[as_written(parse(f"{_S1} - {_S2}"))] = _SPEEDS
    written = _denominators(spec)
    return {t: why[t] for t in written} if set(written) <= set(why) else None


def _r3(spec: dict, sys: dict, row: dict, c: Fraction) -> dict | None:
    """The REFUTED row from R3, an unconfirmed row if the replay disagrees, or None if R3 is no witness here."""
    if c < R3_CFL:
        return None
    try:
        e = sys["update"][0]
        pt = {k: Fraction(v) for k, v in R3.items()}
        v = replay.value(intern(e), pt)
    except Exception:                                             # noqa: BLE001 (no exact value: not a witness)
        return None
    if v > 0:
        return None
    sqrt_h = {"m1": 7, "0": 17, "p1": 31}
    cfl = [pt["lam"] * (abs(pt[f"m{j}"] / pt[f"h{j}"]) + sqrt_h[j]) for j in systems.SLOTS]
    hit = {"state": dict(R3), "h_i^{n+1}": str(v), "cfl_numbers": [str(x) for x in cfl]}
    wit, assumptions, claim = {}, row.get("assumptions") or [], row["claim"]
    try:
        systems._replay_depth(e, hit, c)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("depth_positivity_exact", ex, claim, wit, assumptions)
    wit["counterexample"] = {**hit, "source": SUPPLIED}
    try:
        settled = settled_at(spec, pt)
    except replay.OutsideFragment as ex:
        return checks.unconfirmed("depth_positivity_exact", ex, claim, assumptions=assumptions)
    if settled is not None:
        wit["counterexample"][SETTLED] = settled
    return result("depth_positivity_exact", REFUTED, claim,
                  f"h_i^{{n+1}} = {hit['h_i^{n+1}']} <= 0 at the exact positive stencil state {hit['state']} with CFL "
                  f"numbers {hit['cfl_numbers']} <= {c} ({SUPPLIED}; replayed from the spec's depth update)",
                  wit, assumptions)


class _RoeBudgetExhausted(Exception):
    """No pair in the search budget met the bound."""


def _roe_candidate(c: Fraction) -> dict:
    """Propose the first admissible stencil. Only the comparison depends on the input bit lengths."""
    r, b = 7, 5
    for i in range(ROE_MAX_PAIRS):
        if i:
            r, b = 3 * r + 4 * b, 2 * r + 3 * b
        U = r * b * (r - 1)
        D = b * (r - 1)**2 * (r + 1) // 2
        if 2 * (U + 1) * c.denominator <= c.numerator * D:
            lam = Fraction(2, D)
            pt = dict(g=1, lam=lam, hm1=1, mm1=-U, h0=1, m0=-U, hp1=r * r, mp1=r * U)
            speeds = (U + 1, U + 1, b * (r - 1) + r)
            return {"r": r, "b": b, "state": checks._fmt(pt), "h_i^{n+1}": "-1",
                    "cfl_numbers": [str(lam * s) for s in speeds]}
    raise _RoeBudgetExhausted


def _constructed_roe(spec: dict, sys: dict, claim: str, c: Fraction) -> dict | None:
    """Only for 0 < c < 1. Return None for any other PDE, domain or update."""
    if not sw_flux._in_scope(spec):
        return None
    if sys["flux"] != list(map(parse, PINNED["flux"])) or sys["nf"] != list(map(parse, ROE_FLUX)):
        return None
    check = "depth_positivity_exact"
    try:
        hit = _roe_candidate(c)
        if hit is None:
            raise replay.Failed("missing constructed Roe witness")
        systems._replay_depth(sys["update"][0], hit, c)
        pt = {k: Fraction(v) for k, v in hit["state"].items()}
        r, b = hit["r"], hit["b"]
        if not (r > b > 0 and pt["hp1"] == r * r == 2 * b * b - 1 and pt["g"] == 1 and hit["h_i^{n+1}"] == "-1"):
            raise replay.Failed("inconsistent constructed Roe witness")
        for j, reported in zip(systems.SLOTS, hit["cfl_numbers"], strict=True):
            measured = replay.value(parse(f"lam*(abs(m{j}/h{j}) + sqrt(g*h{j}))"), pt)
            replay.agree(f"state CFL at {j}", reported, measured)
        # Only evaluate the pinned divisors at these potentially large states.
        written = _denominators(spec)
        if written != _denominators({"pde": spec["pde"], "scheme": spec["scheme"]}):
            raise replay.Failed("additional written denominators outside the Roe fluxes")
        evidence = settled_at(spec, pt)
        if (not isinstance(evidence, dict) or not evidence or evidence.keys() != written.keys()
                or not all(isinstance(v, str) and v.strip() for v in evidence.values())):
            raise replay.Failed("incomplete denominator evidence for the constructed Roe stencil")
    except _RoeBudgetExhausted:
        return result(check, UNKNOWN, claim, f"Roe search exhausted its budget of {ROE_MAX_PAIRS} candidate pairs "
                      "without meeting the claimed state CFL bound")
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed(check, ex, claim)
    return result(check, REFUTED, claim,
                  f"Constructed periodic Roe stencil with g = 1 and positive depths. State CFL numbers "
                  f"{hit['cfl_numbers']} <= {c}. Replaying the spec update gives h_i^{{n+1}} = {hit['h_i^{n+1}']} "
                  "in the middle cell (index 1). The expanding interface has a dry exact middle.",
                  {"counterexample": {**hit, "source": "constructed", SETTLED: evidence}})


def depth_positivity_exact(spec: dict, cfl=None) -> dict:
    """systems.depth_positivity_exact, then (on its UNKNOWN rows only) the witnesses and the Lean route above."""
    c = cfl if cfl is not None else spec.get("claims", {}).get("riemann", {}).get("cfl")
    # Direct calls can bypass the public reader's exponent and printing limits.
    if isinstance(c, str):
        limits.decimal_exponent_ok(c)
    elif isinstance(c, Fraction):
        limits.printable(c)
    row = systems.depth_positivity_exact(spec, cfl)
    if row["status"] != UNKNOWN or not _applies(spec, c):
        return row
    c = Fraction(c)
    try:
        sys = systems._depth_system(spec)
    except poly.Undecided:
        return row
    witness = _r3(spec, sys, row, c) if c >= R3_CFL else _constructed_roe(spec, sys, row["claim"], c)
    if witness is not None:
        return systems._guard_depth_step(spec, sys, witness) if witness["status"] == REFUTED else witness
    name, store, how = lean_citation(spec, c)
    assumptions = row.get("assumptions") or []
    if name is None:
        r3 = "gives no h <= 0 here" if c >= R3_CFL else f"needs a state CFL of {R3_CFL}"
        return result("depth_positivity_exact", UNKNOWN, row["claim"],
                      f"{AWAITS}: {row['detail']}; the witness R3 {r3}, and no sampled or searched check gives "
                      f"VERIFIED ({how})", row.get("witness"), assumptions)
    verified = result("depth_positivity_exact", VERIFIED, row["claim"], f"by {name}: {how}",
                      {"lean theorem": name, "rests on": list(SUPPORT), "measured store": store,
                       SETTLED: settled_hll(spec)},
                      assumptions + ["the CFL number is the state CFL lam*max_j (|u_j| + sqrt(g h_j)), "
                                     "not PyClaw's Courant number"])
    return systems._guard_depth_step(spec, sys, verified)
