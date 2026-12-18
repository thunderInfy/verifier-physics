"""Exact depth verdicts require a real step in both components."""
from pathlib import Path

import pytest

from physverify import schemes
from physverify.schemes import checks, sw_lean, systems

ROOT = Path(__file__).resolve().parents[1]
RUS = ROOT / "schemes/systems/shallow-water-rusanov.json"
LXF = ROOT / "schemes/systems/shallow-water-lax-friedrichs.json"
ROE = ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json"
HLL = ROOT / "specs/shallow-water/shallow-water-hll-order1.json"


def _check(spec, want, *, lp=True, empirical=None):
    if lp:
        assert systems.depth_positivity_exact(spec)["status"] == want
    direct = sw_lean.depth_positivity_exact(spec)
    report = schemes.check(spec, riemann_grids=(10, 20))
    exact = next(r for r in report["checks"] if r["check"] == "depth_positivity_exact")
    claim = next(r for r in report["claims"] if r["claim"] == "positive_depth_under_cfl")
    assert direct["status"] == exact["status"] == want
    if want == checks.UNKNOWN:
        assert not exact["guarantee"] and "counterexample" not in exact["witness"]
        assert claim["guarantee"] != "exact"
        if empirical is None:
            assert claim["verdict"] in ("UNKNOWN", "NOT_REFUTED")
        else:
            assert (claim["verdict"], claim["guarantee"]) == (empirical, "empirical")
        assert "depth_positivity_exact" not in claim["decided_by"]
    else:
        assert (claim["verdict"], claim["guarantee"]) == (want, "exact")
    return exact


@pytest.mark.parametrize("path,term", [
    (RUS, "sqrt(-hL)"),
    (LXF, "0*sqrt(-hR)"),
    (LXF, "0*hnext"),
    (LXF, "sqrt(mL) - sqrt(mL)"),
    (LXF, "0*(h0 - h0)"),  # a stencil slot is not an interface argument
    (ROE, "sqrt(hL-50)"),
    (ROE, "0/log(-hL)"),
    (ROE, "0*sqrt(-hR)"),
    (ROE, "sqrt(hR-285)"),  # roots 2, 26 at the two middle faces, undefined on a|a
    (ROE, "sqrt(338-hL)"),  # roots 17, 7 there, undefined on c|c
    (HLL, "0*sqrt(-hL)"),
])
def test_bad_momentum_flux(path, term):
    spec = schemes.load(path)
    spec["scheme"]["numerical_flux"][1] += " + " + term
    _check(spec, checks.UNKNOWN)


@pytest.mark.parametrize("depth", ["h0", "-h0"])
@pytest.mark.parametrize("term", ["sqrt(-hm1)", "0*sqrt(-hp1)", "sqrt(-g)^0"])
def test_direct_update_proof_and_search(depth, term):
    spec = schemes.load(LXF)
    spec["scheme"] = {"update": [depth, "m0 + " + term]}
    # A nonfinite base to power zero yields 1 in the separate empirical run.
    empirical = "REFUTED_EMPIRICALLY" if (depth, term) == ("-h0", "sqrt(-g)^0") else None
    _check(spec, checks.UNKNOWN, empirical=empirical)


@pytest.mark.parametrize("path", [LXF, RUS])
def test_searched_flux_counterexample_needs_real_momentum(path):
    spec = schemes.load(path)
    spec["claims"]["riemann"]["cfl"] = "101/100"
    spec["scheme"]["numerical_flux"][1] += " + sqrt(-hL)"
    _check(spec, checks.UNKNOWN)


@pytest.mark.parametrize("term", ["0*hnext", "hL-hL"])
def test_cancelled_free_input_in_update(term):
    spec = schemes.load(LXF)
    spec["scheme"] = {"update": ["h0", "m0 + " + term]}
    _check(spec, checks.UNKNOWN)


def test_missing_momentum_update():
    spec = schemes.load(LXF)
    spec["scheme"] = {"update": ["h0"]}
    _check(spec, checks.UNKNOWN)


def test_direct_real_irrational_momentum():
    spec = schemes.load(LXF)
    spec["scheme"] = {"update": ["h0", "sqrt(2) + sqrt(g*h0 + m0^2) + sqrt(mp1^2/hp1^2) + mm1/lam"]}
    _check(spec, checks.VERIFIED)


@pytest.mark.parametrize("term", ["sqrt(2)", "sqrt((hL-49)*(hL-289)*(hL-961))"])
def test_real_roe_momentum_at_supplied_witness(term):
    spec = schemes.load(ROE)
    spec["scheme"]["numerical_flux"][1] += " + " + term
    row = _check(spec, checks.REFUTED, lp=False)
    assert row["witness"]["counterexample"]["source"] == sw_lean.SUPPLIED


@pytest.mark.parametrize("component", [0, 1])
def test_supplied_witness_needs_direct_update_at_both_ends(component):
    spec = schemes.load(ROE)
    # Outside the LP fragment. At R3 this root is zero on all three cells.
    spec["scheme"] = {"update": ["-h0 + 0*sqrt((h0-49)*(h0-289)*(h0-961))", "m0"]}
    _check(spec, checks.REFUTED, lp=False)
    spec["scheme"]["update"][component] += " + 0*sqrt(h0-285)"
    _check(spec, checks.UNKNOWN)


def test_searched_witness_can_replay_conditional_momentum():
    spec = schemes.load(LXF)
    spec["scheme"] = {"update": ["-h0", "m0 + sqrt(h0 - 81/100)"]}
    row = _check(spec, checks.REFUTED)
    assert row["witness"]["counterexample"]["state"]["h0"] == "81/100"


def test_roe_witness_outside_declared_domain():
    spec = schemes.load(ROE)
    spec["pde"]["domain"]["m"] = "positive"  # R3 has two negative momenta
    _check(spec, checks.UNKNOWN)


def test_zero_denominator_keeps_precedence():
    spec = schemes.load(LXF)
    spec["scheme"]["numerical_flux"][1] += " + 0/mL"
    report = schemes.check(spec, riemann_grids=(10, 20))
    row = next(r for r in report["checks"] if r["check"] == "depth_positivity_exact")
    assert row["status"] == checks.MALFORMED and row["witness"]["denominator"] == "mL"


@pytest.mark.parametrize("radicand,want", [
    ("1+3*m0/(131769/1000000000)", checks.UNKNOWN),  # negative on aab
    ("1-3*m0/(131769/1000000000)", checks.UNKNOWN),  # negative on bcc
    ("3*(mp1-mm1)/(131769/1000000000)-2", checks.REFUTED),
])
def test_searched_witness_on_three_cells_with_copied_boundary(radicand, want):
    spec = schemes.load(ROOT / "schemes/systems/broken-shallow-water-nonconservative.json")
    spec["claims"]["riemann"]["cfl"] = "11/10"
    hit = systems.depth_positivity_exact(spec)["witness"]["counterexample"]
    assert hit["state"] == {
        "lam": "1", "g": "1", "hm1": "121/1000000", "h0": "121/100", "hp1": "121/1000000",
        "mm1": "-131769/1000000000", "m0": "0", "mp1": "131769/1000000000",
    }
    assert hit["cfl_numbers"] == ["11/10"] * 3
    assert hit["h_i^{n+1}"] == "-10769/1000000000"

    # The control has radicands 1, 4, 1 on aab, abc, bcc. It fails on aaa, ccc and periodic edges.
    spec["scheme"]["update"][1] += f" + sqrt({radicand})"
    row = _check(spec, want)
    if want == checks.REFUTED:
        assert row["witness"]["counterexample"] == hit
