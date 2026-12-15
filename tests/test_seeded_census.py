"""The seeded-referee census (research/next-paper/seeded-referee/census/census.py) on hand-checked statements: three
population units read from the frozen arm S files, one writer text, and one small statement for the H atom. Each
expected site list below was worked out by hand from the statement text and the atom rules in census.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "research/next-paper/seeded-referee/census/census.py"
_spec = importlib.util.spec_from_file_location("seeded_census", PATH)
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

DATA = C.load()


def _unit(uid: str) -> dict:
    (u,) = [u for u in DATA["units"] if u["unit_id"] == uid]
    return u


def test_upwind_positivity_reference():
    # ∀ lam, 0 ≤ 1*lam → 1*lam ≤ 1 → NonnegComb (fun w => w 2 - lam * (1 * w 2 - 1 * w 1))
    u = _unit('benchmark/outside ["upwind-advection.json", {}] :: positivity :: positivity :: VERIFIED')
    assert "(0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ)" in u["statement"]
    s = C.sites(u["statement"])
    assert s["O"] == ["w1 w2"]                       # two stencil values in the update
    assert s["C"] == ["1", "1"]                      # (1 : ℝ) * (w 2), (1 : ℝ) * (w 1); the range's 1s do not count
    assert s["D"] == ["(0 ≤ (1 * lam))", "((1 * lam) ≤ 1)"]
    assert s["H"] == []
    assert s["Q"] == ["∀ lam → "]
    assert s["N"] == []


def test_refuted_consistency_reference():
    # ¬ (∀ lam, 0 < lam → ∀ q, (fun q => True) q → q 0 = (-1) * q 0): one state, the premise is True
    u = _unit("schemes/broken-advection-inconsistent-flux.json :: consistency :: consistency :: REFUTED")
    assert u["statement"].endswith("(q 0) = ((-1 : ℝ) * (q 0)))")
    s = C.sites(u["statement"])
    assert s == {"O": [], "C": ["-1"], "D": [], "H": [], "Q": ["∀ lam → "], "N": ["negated literal"]}


def test_monotone_refutation_domain_is_a_hypothesis():
    # MonotoneOn3 with the state domain 0 ≤ -lam*x + 1 ∧ 0 ≤ lam*x + 1: two H sites, its constants are not C sites
    u = _unit("schemes/broken-burgers-roe-no-entropy-fix.json :: refutation :: monotonicity :: REFUTED")
    s = C.sites(u["statement"])
    assert s["H"] == ["(0 ≤ ((((-1) * lam) * x) + 1))", "(0 ≤ ((lam * x) + 1))"]
    assert s["D"] == []                              # 0 < lam alone is not a range endpoint
    assert s["O"] and "u0 um1 up1" in s["O"]
    assert "-1" not in s["C"]
    assert s["N"] == ["negated literal"]


def test_writer_entropy_text():
    (w,) = [w for w in DATA["writer"] if w["text_id"] == "pilot 1 w07"]
    assert w["claims"] == "entropy_stable_tadmor"
    s = C.sites(w["statement"])
    assert s["O"] == ["uL uR"]
    assert s["C"] == ["4", "2", "6"]                 # (..)/4, 2 * lam, (..)/6; exponents are not sites
    assert s["D"] == [] and s["H"] == []
    assert s["Q"] == ["∀ lam → "]                    # ∀ uL uR has no implication after it
    assert s["N"] == ["negated literal", "order relation in the conclusion"]


def test_small_statements():
    # no CFL parameter, no hypothesis: only the constant
    assert C.sites("∀ (u : ℝ), (u + u) / 2 = u") == {"O": [], "C": ["2"], "D": [], "H": [], "Q": [], "N": []}
    # min encoded through √ (the store's printing): its / 2 is not a site; the explicit 1/2 is
    s = C.sites("∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => w 2 - lam * "
                "((((w 3 - w 2) + (w 2 - w 1)) - Real.sqrt (((w 3 - w 2) - (w 2 - w 1)) ^ (2 : ℕ))) / (2 : ℝ)) "
                "+ (1 / 2 : ℝ) * (w 2 - w 1))")
    assert s["C"] == ["1/2"]
    assert s["D"] == [] and s["H"] == []
    # an ∃ and a hypothesis on a second parameter
    s = C.sites("∃ nu : ℝ, 0 ≤ nu ∧ nu ≤ 2 ∧ ¬ PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => w 2 - nu * (w 2 - w 1))")
    assert s["Q"] == ["∃ nu"] and s["D"] == ["(0 ≤ nu)", "(nu ≤ 2)"] and s["N"] == ["negated literal"]


def test_census_counts_cover_the_population():
    assert len(DATA["units"]) == 108 and len({u["cluster"] for u in DATA["units"]}) == 73
    assert len(DATA["writer"]) == 20
