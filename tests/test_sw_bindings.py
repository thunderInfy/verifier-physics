"""The shallow-water step and its CFL bound must use the same inputs."""
from pathlib import Path

import pytest

from physverify import schemes
from physverify.expr import to_str
from physverify.schemes import checks, sw_lean, systems

ROOT = Path(__file__).resolve().parents[1]
LXF = ROOT / "schemes/systems/shallow-water-lax-friedrichs.json"
ROE = ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json"
HLL = ROOT / "specs/shallow-water/shallow-water-hll-order1.json"
GRIDS = (10, 20)


def _empirical_rejected(spec, field, name):
    report = schemes.check(spec, riemann_grids=GRIDS)
    direct = systems.riemann_studies(spec, GRIDS)
    assert [r["check"] for r in direct] == ["depth_positivity", "riemann_l1"]
    rows = {r["check"]: r for r in report["checks"]}
    assert rows["depth_positivity_exact"]["status"] == checks.UNKNOWN
    for row in (*direct, rows["depth_positivity"], rows["riemann_l1"]):
        assert row["status"] == checks.UNKNOWN
        assert field in row["detail"] and name in row["detail"]
        assert not row["witness"] and not row["guarantee"]
    claims = {c["claim"]: c for c in report["claims"]}
    for key in ("positive_depth_under_cfl", "converges_to_riemann_solution"):
        claim = claims[key]
        assert (claim["verdict"], claim["guarantee"], claim["decided_by"]) == (checks.UNKNOWN, "", [])
    return rows["depth_positivity_exact"]


def _rejected(spec, field, name):
    spec["named_claims"] = ["positive_depth_under_cfl", "converges_to_riemann_solution"]
    public = _empirical_rejected(spec, field, name)
    for row in (systems.depth_positivity_exact(spec), sw_lean.depth_positivity_exact(spec), public):
        assert row["status"] == checks.UNKNOWN
        assert field in row["detail"] and name in row["detail"]
        assert not row["witness"] and not row["guarantee"]


@pytest.mark.parametrize("component,term,name", [
    (0, "100*h0*mR", "h0"),
    (0, "hm1*mL", "hm1"),
    (0, "0*mp1", "mp1"),
    (1, "0*h0", "h0"),
    (1, "hp1*mR", "hp1"),
    (1, "mm1-mm1", "mm1"),
    (1, "m0*hL", "m0"),
    (1, "0*extra", "extra"),
])
def test_numerical_flux_requires_interface_inputs(monkeypatch, component, term, name):
    spec = schemes.load(LXF)
    spec["scheme"]["numerical_flux"][component] += " + " + term
    monkeypatch.setattr(systems, "run", lambda *args: pytest.fail("invalid interface reached the grid"))
    _empirical_rejected(spec, ("depth", "momentum")[component] + " flux", name)


@pytest.mark.parametrize("component,term,name", [
    (0, "extra-extra", "extra"),
    (1, "0*hL", "hL"),
    (1, "lam", "lam"),
])
def test_physical_flux_requires_state_inputs(monkeypatch, component, term, name):
    spec = schemes.load(LXF)
    spec["pde"]["flux"][component] += " + " + term
    monkeypatch.setattr(systems, "run", lambda *args: pytest.fail("invalid physical flux reached the grid"))
    _empirical_rejected(spec, "physical " + ("depth", "momentum")[component], name)


@pytest.mark.parametrize("direct_update", [False, True])
def test_empirical_inputs_without_depth_induction_domain(direct_update):
    spec = schemes.load(LXF)
    expected = systems.riemann_studies(spec, GRIDS)
    assert all(row["witness"]["table"] for row in expected)
    del spec["pde"]["domain"]
    spec["params"] = {"two": "2"}
    spec["scheme"]["numerical_flux"] = [f.replace("2*lam", "two*lam") for f in spec["scheme"]["numerical_flux"]]
    if direct_update:
        spec["scheme"] = {"update": [to_str(e) for e in systems.read(spec)["update"]]}
    assert systems.riemann_studies(spec, GRIDS) == expected
    assert systems.depth_positivity_exact(spec)["status"] == checks.NOT_APPLICABLE


@pytest.mark.parametrize("name,value", [("g", "4"), ("lam", "2"), ("h0", "4")])
def test_update_and_cfl_share_variables(name, value):
    spec = schemes.load(LXF)
    # The CFL implies g*lam^2*h0 <= 1, hence the depth stays at least h0/4.
    spec["scheme"] = {"update": ["h0*(1-3*g*lam^2*h0/4)", "m0"]}
    spec["claims"]["riemann"]["cfl"] = "1"
    spec["params"] = {name: value}
    _rejected(spec, "params", name)


@pytest.mark.parametrize("name", ["g", "lam", "h", "m", "hL", "hR", "mL", "mR",
                                  "hm1", "mm1", "h0", "m0", "hp1", "mp1"])
def test_reserved_even_if_unused(name):
    spec = schemes.load(LXF)
    spec["scheme"] = {"update": ["h0", "m0"]}
    spec["params"] = {name: "1"}
    _rejected(spec, "params", name)


@pytest.mark.parametrize("path,cfl,name", [
    (ROE, "1", "m0"),  # R3 has negative m0
    (ROE, "1/2", "lam"),
    (HLL, "1", "mL"),
    (LXF, "1", "extra"),
])
def test_only_gravity_is_symbolic(path, cfl, name):
    spec = schemes.load(path)
    spec["claims"]["riemann"]["cfl"] = cfl
    spec["pde"]["parameters"][name] = "positive"
    _rejected(spec, "pde.parameters", name)


def test_fixed_gravity_equal_to_r3():
    spec = schemes.load(ROE)
    spec["params"] = {"g": sw_lean.R3["g"]}
    _rejected(spec, "params", "g")


@pytest.mark.parametrize("missing", ["domain", "parameters", "cfl"])
def test_applicability_precedes_binding_check(missing):
    spec = schemes.load(LXF)
    spec["params"] = {"lam": "2"}
    if missing == "cfl":
        del spec["claims"]["riemann"]["cfl"]
    else:
        del spec["pde"][missing]
    assert systems.depth_positivity_exact(spec)["status"] == checks.NOT_APPLICABLE
    assert sw_lean.depth_positivity_exact(spec)["status"] == checks.NOT_APPLICABLE


def test_disjoint_fixed_constant():
    spec = schemes.load(LXF)
    spec["params"] = {"factor": "1/2"}
    spec["scheme"] = {"update": ["factor*h0", "factor*m0"]}
    report = schemes.check(spec, riemann_grids=GRIDS)
    rows = {r["check"]: r for r in report["checks"]}
    assert rows["depth_positivity_exact"]["status"] == checks.VERIFIED
    assert rows["depth_positivity"]["status"] == "NOT_REFUTED"
    assert rows["riemann_l1"]["witness"]["table"]
    claim = next(c for c in report["claims"] if c["claim"] == "positive_depth_under_cfl")
    assert (claim["verdict"], claim["guarantee"]) == (checks.VERIFIED, "exact")


@pytest.mark.parametrize("path", [ROE, HLL])
def test_disjoint_constant_still_outside_pinned_routes(path):
    spec = schemes.load(path)
    spec["params"] = {"extra": "1"}
    assert sw_lean.depth_positivity_exact(spec, "1/2")["status"] == checks.UNKNOWN
