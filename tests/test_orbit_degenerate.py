"""The orbit check's degenerate route (h(r) = r³ f(r) the same at every r > 0, `PhysVerify.HConstant.refutes`),
without Lean: for which theory the judge states it, and the obligation it builds. That Lean accepts the inverse-cube
certificates and rejects the degenerate script for Newtonian gravity is in tests/test_lean.py."""
import json
from pathlib import Path

import pytest

from physverify import registry
from physverify.obligations import build
from physverify.theory import load_theory
from physverify.tools import orbit

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = registry.load(sorted((ROOT / "data").glob("**/*.json")))
EVS = {e.id: e for e in EVIDENCE}
ORBITS = sorted(e.id for e in EVIDENCE if e.extra.get("orbit"))
EXPECTED = json.loads((ROOT / "tests" / "data" / "orbit_degenerate_expected.json").read_text())


def _theory(name):
    return load_theory(ROOT / "theories" / f"{name}.json")


def test_expected_file_lists_every_theory_and_orbit():
    assert sorted(EXPECTED["theories"]) == sorted(p.stem for p in (ROOT / "theories").glob("*.json"))
    assert EXPECTED["orbit_files"] == ORBITS
    moved = {n for n, t in EXPECTED["theories"].items() if t["before"] != t["after"]}
    assert moved == {"inverse-cube-force"} and EXPECTED["theories"]["inverse-cube-force"]["after"] == "REFUTED"


@pytest.mark.parametrize("name", sorted(EXPECTED["theories"]))
def test_degenerate_route_proposed_only_where_expected(name):
    th = _theory(name)
    got = sorted(c.args["evidence"] for c in orbit.propose(th, EVIDENCE)
                 if build(c.kind, c.args, th, EVS).conclusion == "PhysVerify.OrbitExcluded.of_hconstant")
    assert got == (ORBITS if name == "inverse-cube-force" else [])
    if th.central_force:      # the statement the judge builds for any orbit candidate, proposed or not
        routes = {build("orbit_excluded", {"evidence": e}, th, EVS).conclusion for e in ORBITS}
        assert routes == {"PhysVerify.OrbitExcluded.of_hconstant" if name == "inverse-cube-force"
                          else "PhysVerify.OrbitExcluded.of_eccentric"}


def test_inverse_cube_obligation_on_an_orbit_file():
    """The known answer, at the obligation level: on orbit-earth the judge asks Lean for b₁ < a₂ and h constant
    on r > 0 for K/r³ under K > 0, concludes through OrbitExcluded.of_hconstant, and says what is refuted and that the
    radial equation is assumed with this f at every r > 0."""
    th = _theory("inverse-cube-force")
    (c,) = [c for c in orbit.propose(th, EVIDENCE) if c.args["evidence"] == "orbit-earth"]
    assert (c.tool, c.kind, c.args) == ("orbit", "orbit_excluded", {"evidence": "orbit-earth"})
    ob = build(c.kind, c.args, th, EVS)
    assert ob.statement == ("(147830475000 : ℝ) < (151339500000 : ℝ) ∧ ∀ env : ℕ → ℝ, 0 < env 0 → "
                            "HConstant (.div (.var 0) (.powi (.var 1) (3))) 1 env")
    assert ob.conclusion == "PhysVerify.OrbitExcluded.of_hconstant" and ob.guarantee == "proven"
    assert ob.claim == ("force law f(r) = (K / (r)^(3)) admits no orbit with perihelion in [1.464e+11, 1.478e+11] "
                        "and aphelion in [1.513e+11, 1.529e+11]: h(r) = r³ f(r) is the same at every r > 0, so the "
                        "only orbits with a local min and a local max of r are circles, and the two boxes are "
                        "disjoint")
    assert "for every r > 0" in ob.assumptions[0] and ob.assumptions[0].startswith("Newton's second law")
    assert ob.assumptions[1].startswith("orbit-earth: r(t) has a local min (r_peri) and a local max (r_aph)")
    # the proof script is generic: apart from the hypothesis names it introduces, nothing in it names the law
    first, intro, *body = c.proof.splitlines()
    assert intro == "intro env hp_K x y hx hy" and not any(s in "\n".join(body) for s in ("K", "^", "3", ".div"))


@pytest.mark.parametrize("name", ["inverse-fourth-force", "newton-gravity"])
def test_eccentric_obligation_where_h_is_not_constant(name):
    """h = K/r, h = GM r: the EccentricExcluded statement, its assumptions as before the degenerate route. A planner
    cannot make the judge state HConstant for Newtonian gravity: the route is the judge's, not in args."""
    ob = build("orbit_excluded", {"evidence": "orbit-earth"}, _theory(name), EVS)
    assert ob.conclusion == "PhysVerify.OrbitExcluded.of_eccentric" and ob.statement.startswith("∀ env")
    assert "HConstant" not in ob.statement and "for every r > 0" not in ob.assumptions[0]


RECEIPT = "inverse-cube-force-on-orbit-earth"


def test_inverse_cube_receipt_says_refuted_through_the_degenerate_route(monkeypatch):
    """theories/receipts/inverse-cube-force-on-orbit-earth (a real run on lean-build, tools/judge_receipt.py): the
    1/r^3 force on one orbit file, REFUTED with exit code 1, one finding, through HConstant.refutes, Lean-accepted
    with the standard axioms. Its theory and data files are those here (object ids), and the finding has the tool,
    claim and assumptions of the obligation the judge builds now (compared without Lean)."""
    import hashlib
    from physverify import judge as J
    from physverify.planner import plan
    raw = (ROOT / "theories" / "receipts" / f"{RECEIPT}.txt").read_bytes()
    side = json.loads((ROOT / "theories" / "receipts" / f"{RECEIPT}.json").read_text())
    assert side["transcript"] == f"{RECEIPT}.txt" and hashlib.sha256(raw).hexdigest() == side["transcript_sha256"]
    theory, data = "theories/inverse-cube-force.json", "data/orbit-earth.json"
    assert side["command"] == f"python3 -m physverify {theory} {data}" and side["exit_code"] == 1
    assert list(side["trees"]) == ["lean", "physverify", theory, data] and side["host"] == "lean-build"
    for path in (theory, data):
        blob = (ROOT / path).read_bytes()
        assert side["trees"][path] == hashlib.sha1(b"blob %d\0" % len(blob) + blob).hexdigest(), path
    lines = raw.decode().splitlines()
    assert lines[0] == "## Central force f = K/r^3 (gravity in 4 space dimensions, any K > 0): REFUTED"
    assert "    via: PhysVerify.HConstant.refutes" in lines
    assert "    Lean kernel accepted; axioms: Classical.choice, Quot.sound, propext. generic constant-h script " \
           "(degenerate route)" in lines
    monkeypatch.setattr(J.lean_backend, "check", lambda s, p: J.lean_backend.LeanResult(False, set(), "no Lean here"))
    th, ev = _theory("inverse-cube-force"), registry.load([str(ROOT / data)], registry.DEFAULT_ALPHA)
    (f,) = J.judge(th, ev, plan(th, ev)).findings
    assert [ln for ln in lines if ln.startswith("- [")] == [f"- [REFUTED] ({f.tool}, proven) {f.claim}"]
    assert [ln[len("    assumes: "):] for ln in lines if ln.startswith("    assumes: ")] == list(f.assumptions)
