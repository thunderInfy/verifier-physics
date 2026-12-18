"""The checker's verdicts on specs/shallow-water/ (physverify/schemes/sw_lean.py), pinned.

Roe: positive_depth_under_cfl REFUTED (exact) by the supplied witness R3 of research/milestone-sw/SCOPE.md, replayed
from the spec's own depth update, h_1^{n+1} = -121/400. HLL: UNKNOWN, "awaits pyclaw_hll_depth_pos (Lean)", and
NOT_REFUTED as a claim (the empirical study only). The Lean route is exercised with a temporary file in tmp_path
(sw_lean.LEAN_FILE monkeypatched): it gives VERIFIED for the pinned HLL at a state CFL <= 1 only, never for Roe, and
never with a missing lemma or a sorry. The partial-domain rule keeps these rows only because each lists every
written denominator with why it is non-zero (schemes._settled); an incomplete list is downgraded."""
from __future__ import annotations

import copy
import json
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import schemes
from physverify.schemes import checks, sw_lean

ROOT = Path(__file__).resolve().parents[1]
SPECS = {"roe": ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json",
         "hll": ROOT / "specs/shallow-water/shallow-water-hll-order1.json"}
LEAN_OK = """import Mathlib.Data.Real.Sqrt

namespace PhysVerify

theorem hll_speed_le_state : True := trivial
theorem hll_depth_pos : True := trivial
theorem pyclaw_hll_depth_pos : True := trivial

end PhysVerify
"""


def _spec(k: str) -> dict:
    return schemes.load(SPECS[k])


def _row(spec: dict) -> dict:
    """depth_positivity_exact as `check` reports it: sw_lean's row through the partial-domain rule."""
    [r] = schemes._on_the_domain(spec, [sw_lean.depth_positivity_exact(spec)])
    return r


@pytest.fixture
def no_lean(tmp_path, monkeypatch):
    monkeypatch.setattr(sw_lean, "LEAN_FILE", tmp_path / "ShallowWaterHLL.lean")


@pytest.fixture
def fake_lean(tmp_path, monkeypatch):
    f = tmp_path / "ShallowWaterHLL.lean"
    f.write_text(LEAN_OK)
    monkeypatch.setattr(sw_lean, "LEAN_FILE", f)
    return f


@pytest.fixture(scope="module")
def checked():
    return {k: schemes.check(_spec(k)) for k in SPECS}


def test_claim_verdicts(checked):
    for k, want in (("roe", ("REFUTED", "exact")), ("hll", ("NOT_REFUTED", "empirical"))):
        [c] = checked[k]["claims"]
        assert c["claim"] == "positive_depth_under_cfl" and (c["verdict"], c["guarantee"]) == want, k
    rows = {k: {r["check"]: r["status"] for r in checked[k]["checks"]} for k in SPECS}
    assert rows["roe"]["depth_positivity_exact"] == "REFUTED"
    assert rows["hll"]["depth_positivity_exact"] == "UNKNOWN" or sw_lean.LEAN_FILE.is_file()


def test_roe_refuted_by_supplied_r3(no_lean):
    spec = _spec("roe")
    r = _row(spec)
    assert r["status"] == checks.REFUTED
    w = r["witness"]["counterexample"]
    assert w["source"] == sw_lean.SUPPLIED == "supplied (SCOPE.md R3)"
    assert F(w["h_i^{n+1}"]) == F(-121, 400)
    assert [F(x) for x in w["cfl_numbers"]] == [F(169, 189), F(1), F(93, 189)]
    assert set(w[schemes.SETTLED]) == set(schemes._denominators(spec))
    assert any(a.startswith(schemes.DENOMINATORS) for a in r["assumptions"])


def test_incomplete_settled_list_is_downgraded(no_lean):
    spec = _spec("roe")
    r = sw_lean.depth_positivity_exact(spec)
    bad = copy.deepcopy(r)
    settled = bad["witness"]["counterexample"][schemes.SETTLED]
    del settled[next(iter(settled))]
    [out] = schemes._on_the_domain(spec, [bad])
    assert out["status"] == checks.UNKNOWN and out["detail"].startswith("not counted as a refutation")
    other = {**copy.deepcopy(r), "check": "depth_positivity"}           # another check: the list does not count
    [out] = schemes._on_the_domain(spec, [other])
    assert out["status"] == checks.UNKNOWN


def test_hll_unknown_without_lean(no_lean):
    r = _row(_spec("hll"))
    assert r["status"] == checks.UNKNOWN and r["detail"].startswith(sw_lean.AWAITS)
    assert "does not exist" in r["detail"] and "R3 gives no h <= 0" in r["detail"]


def test_hll_verified_with_lean(fake_lean):
    spec = _spec("hll")
    assert sw_lean.is_pinned_hll(spec)
    r = _row(spec)
    assert r["status"] == checks.VERIFIED, r["detail"]
    assert r["witness"]["lean theorem"] == sw_lean.THEOREM
    assert set(r["witness"][schemes.SETTLED]) == set(schemes._denominators(spec))
    [c] = schemes.check(spec)["claims"]
    assert (c["verdict"], c["guarantee"]) == ("VERIFIED", "exact")


@pytest.mark.parametrize("edit, why", [
    (lambda s: s.replace("theorem hll_speed_le_state", "def hll_speed_le_state"), "declares no hll_speed_le_state"),
    (lambda s: s.replace(":= trivial\ntheorem pyclaw", ":= sorry\ntheorem pyclaw"), "sorry"),
    (lambda s: s.replace("theorem pyclaw_hll_depth_pos", "theorem pyclaw_hll_depth_pos'"),
     "declares no pyclaw_hll_depth_pos"),
])
def test_lean_route_refuses_a_bad_file(fake_lean, edit, why):
    fake_lean.write_text(edit(LEAN_OK))
    r = _row(_spec("hll"))
    assert r["status"] == checks.UNKNOWN and why in r["detail"]


def test_lean_route_refuses_cfl_above_bound(fake_lean):
    spec = _spec("hll")
    spec["claims"]["riemann"]["cfl"] = "3/2"
    r = _row(spec)
    assert r["status"] == checks.UNKNOWN and "exceeds 1" in r["detail"]


def test_roe_never_verified(fake_lean):
    spec = _spec("roe")
    assert not sw_lean.is_pinned_hll(spec) and sw_lean.settled_hll(spec) is None
    assert _row(spec)["status"] == checks.REFUTED
    spec["claims"]["riemann"]["cfl"] = "1/2"                             # R3 needs state CFL 1: not tried
    r = _row(spec)
    assert r["status"] == checks.UNKNOWN and "needs a state CFL of 1" in r["detail"]
    assert "not the pinned HLL flux" in r["detail"]


def test_perturbed_hll_is_not_pinned(fake_lean):
    spec = _spec("hll")
    nf = spec["scheme"]["numerical_flux"]
    spec["scheme"]["numerical_flux"] = [x.replace("sqrt(g*hL)", "sqrt(g*hR)", 1) for x in nf]
    assert not sw_lean.is_pinned_hll(spec)
    assert _row(spec)["status"] != checks.VERIFIED


@pytest.mark.parametrize("k", ["roe", "hll"])
def test_dry_domain_not_applicable(fake_lean, k):
    spec = _spec(k)
    del spec["pde"]["domain"]
    assert sw_lean.depth_positivity_exact(spec)["status"] == checks.NOT_APPLICABLE


def test_pinned_flux_is_the_spec_file():
    spec = json.loads(SPECS["hll"].read_text())
    assert spec["scheme"]["numerical_flux"] == sw_lean.PINNED["numerical_flux"]
    assert spec["pde"]["flux"] == sw_lean.PINNED["flux"]
