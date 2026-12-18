"""The same expanded step can have different input contracts at the interface and on the stencil."""
from pathlib import Path

import pytest

from physverify import schemes
from physverify.expr import to_str
from physverify.schemes import checks, systems

LXF = Path(__file__).resolve().parents[1] / "schemes/systems/shallow-water-lax-friedrichs.json"


@pytest.mark.parametrize("component,term,expected", [
    (0, "100*h0*mR", checks.REFUTED),
    (1, "0*h0", checks.VERIFIED),
])
def test_interface_and_direct_update_with_identical_trees(component, term, expected):
    spec = schemes.load(LXF)
    spec["scheme"]["numerical_flux"][component] += " + " + term
    expanded = systems.read(spec)["update"]
    report = schemes.check(spec, riemann_grids=(10, 20))
    rows = {r["check"]: r for r in report["checks"]}
    for name in ("depth_positivity", "riemann_l1", "depth_positivity_exact"):
        row = rows[name]
        assert row["status"] == checks.UNKNOWN and not row["guarantee"] and not row["witness"]
        assert "h0" in row["detail"]
    claims = {c["claim"]: c for c in report["claims"]}
    for name in ("positive_depth_under_cfl", "converges_to_riemann_solution"):
        claim = claims[name]
        assert (claim["verdict"], claim["guarantee"], claim["decided_by"]) == (checks.UNKNOWN, "", [])

    spec["scheme"] = {"update": [to_str(e) for e in expanded]}
    assert systems.read(spec)["update"] == expanded
    direct = schemes.check(spec, riemann_grids=(10, 20))
    rows = {r["check"]: r for r in direct["checks"]}
    assert rows["depth_positivity_exact"]["status"] == expected
    depth = next(c for c in direct["claims"] if c["claim"] == "positive_depth_under_cfl")
    assert (depth["verdict"], depth["guarantee"], depth["decided_by"]) == (expected, "exact", ["depth_positivity_exact"])
