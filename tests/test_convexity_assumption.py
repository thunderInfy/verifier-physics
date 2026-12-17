"""An assumption the checker could check and does not (docs/FAULTS.md, 2026-11-30).

`selects_entropy_solution_semidiscrete` takes `entropy_stability` (Tadmor's inequality for one entropy pair) as
SUFFICIENT, with no `requires` (physverify/schemes/claims.py, CLAIMS). The step has two premises, carried as
assumption text (`_TADMOR`): the scheme converges, and the flux is strictly convex, since one entropy inequality
singles out the entropy solution only then. Nothing checks the convexity of the flux, which is decidable by form
(f'' > 0). So a spec with a non-convex flux and a declared entropy pair reads `VERIFIED` under an assumption
that is false of that very spec. Found by an outside referee's question, not by a test.

Not fixed: the row is under physverify/schemes, a key path of the measured Lean store; the fix (a `requires` on
convexity shown by form, else `UNKNOWN`) is scheduled with the next real Lean measurement. The strict xfail
below is what that fix must turn green."""

from __future__ import annotations

import json
import subprocess
from fractions import Fraction
from pathlib import Path

import pytest

from physverify.expr import diff, parse
from physverify.schemes import check, poly
from physverify.schemes import claims as C

ROOT = Path(__file__).resolve().parents[1]
KIND = "selects_entropy_solution_semidiscrete"
NOT_OPENED = ("benchmark/outside_v3/", "benchmark/outside_v4/")       # the two sets whose specs nobody here reads

# f = u^3/3: f'' = 2u changes sign. (u^2/2, u^4/4) is an entropy pair of it (q' = eta' f' = u^3); the numerical
# flux is the entropy-conservative flux [psi]/[v] with psi = u^4/12, less a diffusion uR - uL, so Tadmor's
# inequality holds: Q = (uR - uL)^2 >= 0
NON_CONVEX = {"name": "cubic flux, entropy-conservative flux less a diffusion",
              "pde": {"flux": "u^3/3"},
              "scheme": {"numerical_flux": "(uL^3 + uL^2*uR + uL*uR^2 + uR^3)/12 - (uR - uL)"},
              "named_claims": ["consistent", "entropy_stable_tadmor", KIND],
              "claims": {"entropy_stability": {"eta": "u^2/2", "q": "u^4/4"}}}


def second_derivative(flux: str) -> dict:
    """f'' of a scalar flux in u, as a normal form."""
    return poly.from_expr(diff(diff(parse(flux), "u"), "u"))


def strictly_convex_by_form(flux: str) -> bool:
    """f'' is a positive constant: what every committed flux under the claim has. (A fix may show more.)"""
    d2 = second_derivative(flux)
    return set(d2) == {()} and d2[()] > 0


def _verdicts(spec: dict) -> dict:
    return {v["claim"]: v for v in check(json.loads(json.dumps(spec)))["claims"]}


def test_the_table_takes_tadmors_inequality_as_sufficient_and_requires_nothing():
    """Where the fault is: the row of the claim, and the premise that is text only."""
    rows = {r[0]: r for r in C.CLAIMS[KIND][1]}
    assert rows["entropy_stability"][1] == C.SUFFICIENT and rows["entropy_stability"][2] == C._TADMOR
    assert "for a convex scalar flux" in C._TADMOR and "needs the scheme to converge" in C._TADMOR
    assert len(rows["entropy_stability"]) == 3                       # (check, relation, assumption): no `requires`


def test_the_reproducing_spec_is_what_the_row_says_it_is():
    """The flux is not convex, the pair is an entropy pair of it, the scheme is consistent and Tadmor's
    inequality holds (so `entropy_stable_tadmor` VERIFIED is right); and the verdict of the claim lists the
    assumption that is false here."""
    assert second_derivative(NON_CONVEX["pde"]["flux"]) == poly.scale(poly.var("u"), Fraction(2))
    assert not strictly_convex_by_form(NON_CONVEX["pde"]["flux"]) and strictly_convex_by_form("u^2/2")
    e = NON_CONVEX["claims"]["entropy_stability"]
    f1 = poly.from_expr(diff(parse(NON_CONVEX["pde"]["flux"]), "u"))
    assert poly.from_expr(diff(parse(e["q"]), "u")) == poly.mul(poly.from_expr(diff(parse(e["eta"]), "u")), f1)
    got = _verdicts(NON_CONVEX)
    assert got["consistent"]["verdict"] == got["entropy_stable_tadmor"]["verdict"] == C.VERIFIED
    assert got[KIND]["decided_by"] == ["entropy_stability"]
    assert any("for a convex scalar flux" in a for a in got[KIND]["assumes"])


@pytest.mark.xfail(strict=True, reason=(
    "docs/FAULTS.md, 2026-11-30: `selects_entropy_solution_semidiscrete` takes Tadmor's inequality for one "
    "entropy pair as SUFFICIENT and checks no convexity of the flux (physverify/schemes/claims.py, the row of "
    "the claim in CLAIMS; the premise is the text `_TADMOR`). With the flux u^3/3 it reads VERIFIED. Not fixed: "
    "a key path of the measured Lean store; the fix goes with the next real Lean measurement."))
def test_a_non_convex_flux_is_not_verified_to_select_the_entropy_solution():
    """The right answer where convexity is not shown: anything but VERIFIED."""
    assert _verdicts(NON_CONVEX)[KIND]["verdict"] != C.VERIFIED


def _spec_objects():
    """(file, spec) for every object with a `pde.flux` and a `scheme`, at any depth, in the committed JSON and
    JSON-lines files outside the two unopened sets."""
    names = subprocess.run(["git", "ls-files", "*.json", "*.jsonl"], cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout.split("\n")

    def dicts(x):
        if isinstance(x, dict):
            yield x
        for y in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()):
            yield from dicts(y)

    for n in names:
        if not n or n.startswith(NOT_OPENED):
            continue
        text = (ROOT / n).read_text()
        for doc in (text.splitlines() if n.endswith(".jsonl") else [text]):
            try:
                top = json.loads(doc)
            except ValueError:
                continue
            for d in dicts(top):
                if isinstance(d.get("pde"), dict) and "flux" in d["pde"] and isinstance(d.get("scheme"), dict):
                    yield n, d


# the committed specs that name the claim, and what it reads on each (2026-11-30)
NAMED = {"specs/generated/burgers/broken-roe-no-entropy-fix.json": "REFUTED",
         "specs/generated/burgers/engquist-osher.json": "VERIFIED",
         "specs/generated/burgers/lax-friedrichs.json": "VERIFIED",
         "specs/generated/burgers/roe-harten-fix.json": "UNKNOWN",
         "specs/generated/burgers/rusanov.json": "VERIFIED",
         "schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json": "REFUTED",
         "schemes/limiters/burgers-muscl-minmod-rusanov.json": "UNKNOWN"}


def test_every_committed_spec_that_names_the_claim_has_a_strictly_convex_flux():
    """What the row says of the stored verdicts. The specs that name the claim are these seven, each with the
    flux u^2/2; the three that read VERIFIED are the three the stored verdict files hold. (Asked of every
    committed spec object, named or not, the claim read VERIFIED on 17 of the 92 of the day the row was
    written, 16 with the flux u^2/2 and 1 with u^2: that run takes minutes and is not repeated here; a spec
    added since with a scalar flux and a declared entropy pair is caught below if it names the claim.)"""
    found = [(n, d) for n, d in _spec_objects() if KIND in d.get("named_claims", [])]
    assert len(found) >= 7 and {n for n, _ in found} >= set(NAMED)
    for n, d in found:
        assert isinstance(d["pde"]["flux"], str) and strictly_convex_by_form(d["pde"]["flux"]), n
    assert {d["pde"]["flux"] for n, d in found if n in NAMED} == {"u^2/2"}
    # the stored verdicts of the kind: the three VERIFIED of the specs under schemes/
    stored = json.loads((ROOT / "papers/scheme-claims/quantifier_rule_measured.json").read_text())["count"]["after"]
    rows = [c[1] for unit in stored for c in unit["claims"] if c[0] == KIND]
    assert sorted(rows) == sorted([*NAMED.values(), "REFUTED"]) and rows.count("VERIFIED") == 3


@pytest.mark.parametrize("name", [n for n, v in NAMED.items() if v == "VERIFIED"])
def test_the_three_verified_of_the_committed_specs_are_on_burgers_flux(name):
    spec = json.loads((ROOT / name).read_text())
    spec.pop("test", None)
    spec["named_claims"] = [KIND]
    for study in ("shock_speed", "entropy_rarefaction"):
        spec["claims"].pop(study, None)
    assert spec["pde"]["flux"] == "u^2/2" and _verdicts(spec)[KIND]["verdict"] == C.VERIFIED


def test_the_row_of_faults_md_states_the_scan():
    row = next(r for r in (ROOT / "docs/FAULTS.md").read_text().splitlines()
               if r.startswith("| 2026-11-30 | `selects_entropy_solution_semidiscrete` takes"))
    for said in ("An assumption the checker could check and does not; the verdict lists it",
                 f"{len(NAMED)} name the claim", f"{sum(v == 'VERIFIED' for v in NAMED.values())} of them read `VERIFIED`",
                 "on 17, 16 with the flux `u^2/2` and 1 with `u^2`",
                 "test_a_non_convex_flux_is_not_verified_to_select_the_entropy_solution", "not fixed, on main and at `dbcf669`"):
        assert said in row, said
