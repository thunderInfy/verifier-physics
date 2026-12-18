"""Depth positivity for PyClaw's order-1 shallow-water steps (specs/shallow-water/): a supplied witness, a Lean route.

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
- VERIFIED only by `lean_citation`: the spec is the pinned HLL flux (pde, numerical_flux equal as parsed
  expressions, no params), c <= 1, and lean/PhysVerify/ShallowWaterHLL.lean declares `pyclaw_hll_depth_pos` and
  the lemmas it rests on, with no sorry, admit or axiom in the file. The row cites the theorem; the proof is
  checked by the Lean build (tests/test_lean.py), as for courant.lean_citation. Otherwise UNKNOWN, "awaits
  pyclaw_hll_depth_pos (Lean)".

The spec's denominators (square roots, s1 - s2) are 0 at no state of h > 0, g > 0, but they are not monomials, so
the partial-domain rule of schemes/__init__.py would make both rows UNKNOWN. Each row therefore lists every written
denominator under SETTLED with why it is non-zero (`_settled` there keeps the row only if the list is complete):
the R3 row with its exact values at both interfaces and the three cells (`settled_at`), the Lean row with the
argument for the pinned HLL flux (`settled_hll`: a depth or its square root; s1 - s2 <= -2 cbar < 0).

The CFL number here is the verifier's state CFL, lam * max_j (|u_j| + sqrt(g h_j)), not PyClaw's Courant number
lam * max |s_p| over the waves (SCOPE.md gap 4). For HLL with Einfeldt's speeds the two are equal; for Roe the
Courant number is at most the state CFL.
"""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path

from ..defined import as_written
from ..expr import intern, parse, to_str, variables
from . import SETTLED, _denominators, checks, replay, systems
from .checks import REFUTED, UNKNOWN, VERIFIED, result

AWAITS = "awaits pyclaw_hll_depth_pos (Lean)"
THEOREM = "pyclaw_hll_depth_pos"
SUPPORT = ("hll_depth_pos", "hll_speed_le_state")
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


def lean_citation(spec: dict, c: Fraction) -> tuple[str | None, str]:
    """(the cited theorem, what was checked) if the Lean route applies, else (None, why not)."""
    if not is_pinned_hll(spec):
        return None, "the spec is not the pinned HLL flux (PyClaw's shallow_hll_1D) the Lean theorem is about"
    if c > BOUND:
        return None, f"the claimed state CFL {c} exceeds {BOUND}, the bound of {THEOREM}"
    if not LEAN_FILE.is_file():
        return None, f"lean/PhysVerify/{LEAN_FILE.name} does not exist"
    src = LEAN_FILE.read_text()
    missing = [x for x in (THEOREM, *SUPPORT) if not re.search(rf"^\s*(theorem|lemma)\s+{x}(?![\w'.!?])", src, re.M)]
    if missing:
        return None, f"lean/PhysVerify/{LEAN_FILE.name} declares no {', '.join(missing)}"
    if re.search(r"\b(sorry|admit|axiom)\b", src):
        return None, f"lean/PhysVerify/{LEAN_FILE.name} contains sorry, admit or axiom"
    return THEOREM, (f"the spec is the pinned HLL flux (pde and numerical_flux equal as parsed expressions), the state "
                     f"CFL {c} is at most {BOUND}, and lean/PhysVerify/{LEAN_FILE.name} declares {THEOREM} with "
                     f"{', '.join(SUPPORT)} and no sorry, admit or axiom; the proof is checked by the Lean build "
                     "(tests/test_lean.py), not by this row")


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


def _r3(spec: dict, row: dict, c: Fraction) -> dict | None:
    """The REFUTED row from R3, an unconfirmed row if the replay disagrees, or None if R3 is no witness here."""
    if c < R3_CFL:
        return None
    try:
        e = systems.read(spec)["update"][0]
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
    settled = settled_at(spec, pt)
    if settled is not None:
        wit["counterexample"][SETTLED] = settled
    return result("depth_positivity_exact", REFUTED, claim,
                  f"h_i^{{n+1}} = {hit['h_i^{n+1}']} <= 0 at the exact positive stencil state {hit['state']} with CFL "
                  f"numbers {hit['cfl_numbers']} <= {c} ({SUPPLIED}; replayed from the spec's depth update)",
                  wit, assumptions)


def depth_positivity_exact(spec: dict, cfl=None) -> dict:
    """systems.depth_positivity_exact, then (on its UNKNOWN rows only) the witness R3 and the Lean route above."""
    row = systems.depth_positivity_exact(spec, cfl)
    c = cfl if cfl is not None else spec.get("claims", {}).get("riemann", {}).get("cfl")
    if row["status"] != UNKNOWN or not _applies(spec, c):
        return row
    c = Fraction(c)
    refuted = _r3(spec, row, c)
    if refuted is not None:
        return refuted
    name, how = lean_citation(spec, c)
    assumptions = row.get("assumptions") or []
    if name is None:
        r3 = "gives no h <= 0 here" if c >= R3_CFL else f"needs a state CFL of {R3_CFL}"
        return result("depth_positivity_exact", UNKNOWN, row["claim"],
                      f"{AWAITS}: {row['detail']}; the witness R3 {r3}, and no sampled or searched check gives "
                      f"VERIFIED ({how})", row.get("witness"), assumptions)
    return result("depth_positivity_exact", VERIFIED, row["claim"], f"by {name}: {how}",
                  {"lean theorem": name, "rests on": list(SUPPORT), SETTLED: settled_hll(spec)},
                  assumptions + ["the CFL number is the state CFL lam*max_j (|u_j| + sqrt(g h_j)), not PyClaw's "
                                 "Courant number"])
