"""Bindings of the three generic algebraic checks, before substitution and cancellation."""
from pathlib import Path

import pytest

from physverify import schemes
from physverify.expr import parse
from physverify.schemes import poly as P, systems
from physverify.schemes.checks import MALFORMED, REFUTED, UNKNOWN, VERIFIED

ROOT = Path(__file__).resolve().parents[1]
CHECKS = {systems.hyperbolicity: "hyperbolic", systems.consistency: "consistent", systems.conservation: "conservative"}


@pytest.fixture
def lf():
    spec = schemes.load(ROOT / "schemes/systems/shallow-water-lax-friedrichs.json")
    return {"pde": spec["pde"], "scheme": spec["scheme"]}


def _check(spec, hyper, scheme, reason=""):
    report = schemes.check({**spec, "named_claims": list(CHECKS.values())})
    rows = {r["check"]: r for r in report["checks"]}
    claims = {v["claim"]: v for v in report["claims"]}
    for check, name in CHECKS.items():
        want = hyper if check is systems.hyperbolicity else scheme
        direct, public = check(spec), rows[check.__name__]
        assert direct["status"] == public["status"] == claims[name]["verdict"] == want
        if want == UNKNOWN:
            assert reason and reason in direct["detail"] == public["detail"]
            assert not direct["witness"] and not public["guarantee"] and not claims[name]["decided_by"]


def test_empty_state():
    _check({"pde": {"state": [], "flux": []}, "scheme": {"update": []}}, UNKNOWN, UNKNOWN, "nonempty")


@pytest.mark.parametrize("pde,fixed,reason", [
    ({}, {"m": "0"}, "state"),
    ({"parameters": {"m": "positive", "g": "positive"}}, {}, "state"),
    ({}, {"g": "1"}, "symbolic"),
    ({"state": ["h", "h"]}, {}, "distinct"),
    ({"domain": {"h": "positive", "g": "positive"}}, {}, "domain"),
])
def test_ambiguous_pde(lf, pde, fixed, reason):
    lf["pde"].update(pde)
    _check(dict(lf, params=fixed), UNKNOWN, UNKNOWN, reason)


@pytest.mark.parametrize("name", ["x", "lam", "hL", "mp1"])
def test_cancelled_pde_input(lf, name):
    lf["pde"]["flux"][0] += f" + {name} - {name}"
    _check(lf, UNKNOWN, UNKNOWN, "pde.flux[0]")


@pytest.mark.parametrize("name", ["mL", "hR", "hm1", "m0", "hp1", "lam"])
@pytest.mark.parametrize("symbolic", [True, False])
def test_parameter_shadows_scheme_input(lf, name, symbolic):
    if symbolic:
        lf["pde"]["parameters"][name] = "positive"
    else:
        lf["params"] = {name: "1" if name in ("hR", "lam") else "0"}
    _check(lf, VERIFIED, UNKNOWN, name)


@pytest.mark.parametrize("name", ["hR", "lam"])
def test_identically_zero_denominator_still_takes_precedence(lf, name):
    lf["params"] = {name: "0"}
    assert systems.hyperbolicity(lf)["status"] == VERIFIED
    assert systems.consistency(lf)["status"] == systems.conservation(lf)["status"] == UNKNOWN
    report = schemes.check({**lf, "named_claims": list(CHECKS.values())})
    assert [r["check"] for r in report["checks"]] == ["defined"]
    assert {v["verdict"] for v in report["claims"]} == {MALFORMED}


@pytest.mark.parametrize("name", ["qL", "q0", "lam"])
def test_state_shadows_scheme_input(name):
    # q > 0 does not constrain the second state. The discriminant q^2 + 4*name can be negative.
    spec = {"pde": {"state": ["q", name], "flux": [name, f"q*{name}"], "domain": {"q": "positive"}},
            "scheme": {"update": ["q0", f"{name}0"]}}
    _check(spec, REFUTED, UNKNOWN, name)


@pytest.mark.parametrize("term", ["x", "0*x", "mL-mL", "0*h"])
def test_unbound_direct_input(lf, term):
    lf["scheme"] = {"update": ["h0", f"m0+{term}"]}
    _check(lf, VERIFIED, UNKNOWN, "scheme.update[1]")


@pytest.mark.parametrize("term", ["0*x", "h0-h0", "0*m"])
def test_unbound_interface_input(lf, term):
    lf["scheme"]["numerical_flux"][1] += f" + {term}"
    _check(lf, VERIFIED, UNKNOWN, "scheme.numerical_flux[1]")


def test_unbound_input_precludes_flux_fallback():
    spec = schemes.load(ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json")
    spec["scheme"]["numerical_flux"][1] += " + 0*h0"
    for check in (systems.consistency, systems.conservation):
        row = check(spec)
        assert row["status"] == UNKNOWN and "h0" in row["detail"] and not row["witness"]


@pytest.mark.parametrize("scheme", [{"numerical_flux": ["mL"]}, {"update": ["("]}, {}])
def test_hyperbolicity_does_not_read_scheme(lf, scheme):
    assert systems.hyperbolicity(dict(lf, scheme=scheme)) == systems.hyperbolicity(lf)


@pytest.mark.parametrize("scheme", [
    {"numerical_flux": ["k*vL", "a*rhoL"]},
    {"update": ["rho0 - lam*k*(v0-vm1)", "v0 - lam*a*(rho0-rhom1)"]},
])
def test_disjoint_fixed_and_symbolic_parameters(scheme):
    spec = {"pde": {"state": ["rho", "v"], "flux": ["k*v", "a*rho"], "parameters": {"a": "positive"}},
            "params": {"k": "2"}, "scheme": scheme}
    _check(spec, VERIFIED, VERIFIED)
    assert systems.hyperbolicity(spec)["witness"]["discriminant tr^2 - 4 det"] == "8*a"


@pytest.mark.parametrize("name", ["_x_q", "_y_q"])
@pytest.mark.parametrize("field,expression,flux,consistent", [
    ("numerical_flux", "{a}*qL", "{a}*qL", VERIFIED),
    ("update", "q0-lam*{a}*(q0-qm1)", "{a}*qL", VERIFIED),
    ("update", "q0-lam*({a}+1)*(q0-qm1)", "({a}+1)*qL", REFUTED),
])
def test_flux_recovery_preserves_parameter(name, field, expression, flux, consistent):
    spec = {"pde": {"state": ["q"], "flux": [f"{name}*q"], "parameters": {name: "positive"}},
            "scheme": {field: [expression.format(a=name)]}, "named_claims": ["consistent", "conservative"]}
    report = schemes.check(spec)
    rows = {r["check"]: r for r in report["checks"]}
    claims = {v["claim"]: v["verdict"] for v in report["claims"]}
    assert systems.consistency(spec)["status"] == rows["consistency"]["status"] == claims["consistent"] == consistent
    conservation = systems.conservation(spec)
    assert conservation["status"] == rows["conservation"]["status"] == claims["conservative"] == VERIFIED
    recovered = conservation["witness"]["recovered_flux"]["q"]
    assert P.from_expr(parse(recovered)) == P.from_expr(parse(flux.format(a=name)))


@pytest.mark.parametrize("name", ["_x_q", "_y_q"])
def test_flux_recovery_detects_source(name):
    spec = {"pde": {"state": ["q"], "flux": [f"{name}*q"], "parameters": {name: "positive"}},
            "scheme": {"update": [f"q0-lam*{name}*(q0-qm1)+1"]}, "named_claims": ["conservative"]}
    row = systems.conservation(spec)
    assert row["status"] == schemes.check(spec)["claims"][0]["verdict"] == REFUTED
    assert row["witness"]["telescoping_residual"] == {"q": "1"}
    assert row["witness"]["sum_change"]["q"] == str(len(row["witness"]["state"]))


def test_flux_recovery_across_components():
    spec = {"pde": {"state": ["q", "v"], "flux": ["_y_q*v", "_x_v*q"],
                    "parameters": {"_y_q": "positive", "_x_v": "positive"}},
            "scheme": {"update": ["q0-lam*_y_q*(vp1-v0)", "v0-lam*_x_v*(q0-qm1)"]}}
    _check(spec, VERIFIED, VERIFIED)
    recovered = systems.conservation(spec)["witness"]["recovered_flux"]
    assert P.from_expr(parse(recovered["q"])) == P.from_expr(parse("_y_q*vR"))
    assert P.from_expr(parse(recovered["v"])) == P.from_expr(parse("_x_v*qL"))
