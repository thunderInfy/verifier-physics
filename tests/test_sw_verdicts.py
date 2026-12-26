"""The checker's verdicts on specs/shallow-water/ (physverify/schemes/sw_lean.py), pinned.

Roe: positive_depth_under_cfl REFUTED (exact) by the supplied witness R3 of research/milestone-sw/SCOPE.md, replayed
from the spec's own depth update, h_1^{n+1} = -121/400. HLL: VERIFIED only when the measured Lean store's registry
holds pyclaw_hll_depth_pos and its lemmas accepted (physverify/schemes/lean_cite.py) and the file declares them;
otherwise UNKNOWN, "awaits pyclaw_hll_depth_pos (Lean)", and NOT_REFUTED as a claim (the empirical study only). The
real-store pin reads its expectation from MAIN_STORE. The Lean route is exercised with a temporary file
(sw_lean.LEAN_FILE monkeypatched) and a fake measured store (conftest.fake_lean_store; the gate itself is not
patched): VERIFIED for the pinned HLL at a state CFL <= 1 only, never for Roe, never on the file's text alone (a
store without the citations, a name missing, rejected, with errors or on sorryAx), and never on the store alone (a
missing file, a missing lemma, a sorry). The partial-domain rule keeps these rows only because each lists every
written denominator with why it is non-zero (schemes._settled); an incomplete list is downgraded."""
from __future__ import annotations

import copy
import json
import re
from fractions import Fraction as F
from pathlib import Path

import pytest

from conftest import STD_AXIOMS, accepted, fake_lean_store
from physverify import limits, schemes
from physverify.expr import E, parse
from physverify.schemes import checks, lean_cite, replay, sw_lean, systems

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


def FULL(n: str) -> str:
    """The full name LEAN_OK declares n under."""
    return f"PhysVerify.{n}"


def _main_store() -> dict:
    pn = (ROOT / "papers" / "scheme-claims" / "paper_numbers.py").read_text()
    name = re.search(r'^MAIN_STORE\s*=.*?"(lean_measured_\w+\.json)"', pn, re.M)[1]
    return json.loads((ROOT / "papers" / "scheme-claims" / name).read_text())


def hll_proved() -> bool:
    """The real file exists and the measured store's registry citations hold every cited name accepted on the
    standard axioms only (the check of the full names is lean_cite's, pinned on fake stores below)."""
    cit = _main_store().get("registry", {}).get("citations", {})
    return sw_lean.LEAN_FILE.is_file() and all(
        cit.get(n, {}).get("status") == "accepted" and isinstance(cit[n].get("axioms"), list)
        and set(cit[n]["axioms"]) <= set(STD_AXIOMS) for n in sw_lean.CITED)


def _spec(k: str) -> dict:
    return schemes.load(SPECS[k])


def _row(spec: dict) -> dict:
    """depth_positivity_exact as `check` reports it: sw_lean's row through the partial-domain rule."""
    [r] = schemes._on_the_domain(spec, [sw_lean.depth_positivity_exact(spec)])
    return r


@pytest.fixture
def no_lean(tmp_path, monkeypatch):
    """No Lean file, while the measured store holds every cited name accepted: the store alone never verifies."""
    monkeypatch.setattr(sw_lean, "LEAN_FILE", tmp_path / "ShallowWaterHLL.lean")
    fake_lean_store(monkeypatch, tmp_path, accepted(*sw_lean.CITED, full=FULL))


@pytest.fixture
def lean_text(tmp_path, monkeypatch):
    """The Lean file only (the store is set per test)."""
    f = tmp_path / "ShallowWaterHLL.lean"
    f.write_text(LEAN_OK)
    monkeypatch.setattr(sw_lean, "LEAN_FILE", f)
    return f


@pytest.fixture
def fake_lean(lean_text, tmp_path, monkeypatch):
    """The Lean file and a measured store whose registry citations hold every cited name accepted."""
    fake_lean_store(monkeypatch, tmp_path, accepted(*sw_lean.CITED, full=FULL))
    return lean_text


@pytest.fixture(scope="module")
def checked():
    return {k: schemes.check(_spec(k)) for k in SPECS}


def test_claim_verdicts(checked):
    hll = ("VERIFIED", "exact") if hll_proved() else ("NOT_REFUTED", "empirical")
    for k, want in (("roe", ("REFUTED", "exact")), ("hll", hll)):
        [c] = checked[k]["claims"]
        assert c["claim"] == "positive_depth_under_cfl" and (c["verdict"], c["guarantee"]) == want, k
    rows = {k: {r["check"]: r["status"] for r in checked[k]["checks"]} for k in SPECS}
    assert rows["roe"]["depth_positivity_exact"] == "REFUTED"
    assert rows["hll"]["depth_positivity_exact"] == ("VERIFIED" if hll_proved() else "UNKNOWN")


@pytest.mark.parametrize("bound", ["1", "3/2"])
def test_roe_refuted_by_supplied_r3(no_lean, bound):
    spec = _spec("roe")
    spec["claims"]["riemann"]["cfl"] = bound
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
    assert r["witness"]["measured store"] == "lean_measured_fake001.json" and "measured Lean store" in r["detail"]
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


def _store_variants():
    """(id, citations or None, why): fake stores that do not hold every cited name accepted under its full name."""
    def ok():
        return accepted(*sw_lean.CITED, full=FULL)
    out = [("no-citations", None, "has no registry citations")]
    for n in sw_lean.CITED:
        out.append((f"missing-{n}", {k: v for k, v in ok().items() if k != n}, f"{n} is not in the registry"))
    for n, status in zip(sw_lean.CITED, ("rejected", "error", "timeout")):
        c = ok()
        c[n]["status"] = status
        out.append((f"{status}-{n}", c, f"{n} is '{status}', not accepted"))
    c = ok()
    c[sw_lean.THEOREM]["axioms"] = [*STD_AXIOMS, "sorryAx"]
    out.append(("sorryAx", c, "rests on sorryAx"))
    c = ok()
    del c[sw_lean.SUPPORT[0]]["axioms"]
    out.append(("no-axioms", c, "has no list of axioms"))
    c = ok()
    c[sw_lean.THEOREM]["theorem"] = "PhysVerify.Other.pyclaw_hll_depth_pos"
    out.append(("other-full-name", c, "declares PhysVerify.pyclaw_hll_depth_pos"))
    return out


@pytest.mark.parametrize("citations, why", [v[1:] for v in _store_variants()], ids=[v[0] for v in _store_variants()])
def test_text_passes_but_the_store_does_not_hold_it_accepted(lean_text, tmp_path, monkeypatch, citations, why):
    """The required negative pin: the file declares every name with no sorry (the old text check passes), the
    store does not hold them all accepted: UNKNOWN, naming the name and the store."""
    store = fake_lean_store(monkeypatch, tmp_path, citations)
    r = _row(_spec("hll"))
    assert r["status"] == checks.UNKNOWN and r["detail"].startswith(sw_lean.AWAITS)
    assert why in r["detail"] and store.name in r["detail"]


def test_a_missing_store_file_is_unknown(lean_text, tmp_path, monkeypatch):
    fake_lean_store(monkeypatch, tmp_path, accepted(*sw_lean.CITED, full=FULL)).unlink()
    r = _row(_spec("hll"))
    assert r["status"] == checks.UNKNOWN and "lean_measured_fake001.json does not exist" in r["detail"]


def test_lean_route_refuses_cfl_above_bound(fake_lean):
    spec = _spec("hll")
    spec["claims"]["riemann"]["cfl"] = "3/2"
    r = _row(spec)
    assert r["status"] == checks.UNKNOWN and "exceeds 1" in r["detail"]
    assert sw_lean.AWAITS not in r["detail"] and "R3 gives no h <= 0" in r["detail"]


def test_roe_never_verified(fake_lean):
    spec = _spec("roe")
    assert not sw_lean.is_pinned_hll(spec) and sw_lean.settled_hll(spec) is None
    assert _row(spec)["status"] == checks.REFUTED
    spec["claims"]["riemann"]["cfl"] = "1/2"                             # R3 needs state CFL 1: not tried
    r = _row(spec)
    assert r["status"] == checks.REFUTED
    assert r["witness"]["counterexample"]["source"] == "constructed"


@pytest.mark.parametrize("bound,r", [("1/2", 41), ("1/1000", 8119), ("1/1000000", 9369319)])
@pytest.mark.parametrize("solver,want", [("roe", "REFUTED"), ("hll", "VERIFIED")])
def test_smaller_cfl_public_claim(solver, want, bound, r):
    spec = _spec(solver)
    spec["claims"]["riemann"]["cfl"] = bound
    direct = sw_lean.depth_positivity_exact(spec)
    report = schemes.check(spec, riemann_grids=(10, 20))
    rows = {row["check"]: row for row in report["checks"]}
    empirical, exact = rows["depth_positivity"], rows["depth_positivity_exact"]
    assert empirical["status"] == checks.UNKNOWN
    assert empirical["detail"].count("outside the claim") == 2
    for lam in ("2/5", "37/100"):
        assert f"dt/dx = {lam}: observed CFL number above {bound} at N = [10, 20]" in empirical["detail"]
    assert exact["status"] == direct["status"] == want
    label = lean_cite.CITED_EXACT if want == "VERIFIED" else checks.EXACT     # the HLL row rests on a cited Lean theorem
    assert exact["guarantee"] == label and exact["witness"] == direct["witness"]
    [claim] = report["claims"]
    assert claim["claim"] == "positive_depth_under_cfl"
    assert (claim["verdict"], claim["guarantee"], claim["decided_by"]) == (want, "exact", ["depth_positivity_exact"])
    if solver == "roe":
        w = exact["witness"]["counterexample"]
        assert (w["source"], w["r"], w["h_i^{n+1}"]) == ("constructed", r, "-1")
        assert set(w[schemes.SETTLED]) == set(schemes._denominators(spec))
        assert "index 1" in exact["detail"]
        assert all("z_j" not in a for a in exact["assumptions"] + claim["assumes"])
        assert "the certificate keeps" not in schemes.render(spec, report)
    else:
        assert exact["witness"]["lean theorem"] == sw_lean.THEOREM


def test_roe_first_switch():
    spec = _spec("roe")
    run = lambda c: sw_lean.depth_positivity_exact(spec, c)
    threshold = F(211, 360)
    for c, r in ((threshold, 7), (threshold - F(1, 10**30), 41)):
        hit = run(c)["witness"]["counterexample"]
        assert hit["r"] == r and max(map(F, hit["cfl_numbers"])) <= c
    assert run(F(1, 2**127))["status"] == checks.REFUTED


LAST_R = 7769927470067109254612252866121474934193
EXHAUSTED = "Roe search exhausted its budget of 52 candidate pairs without meeting the claimed state CFL bound"


def test_roe_last_pair(monkeypatch):
    # Compute D directly from the Roe wave at the jump, independently of the search's factorization.
    r, b = 7, 5
    thresholds = []
    for i in range(52):
        if i:
            r, b = 3*r + 4*b, 2*r + 3*b
        U = r*b*(r - 1)
        D = F((r + 1)*U - b*(r*r - 1), 2)
        thresholds.append((r, 2*(U + 1)/D))
    (r51, t51), (r52, t52) = thresholds[-2:]
    assert (r51, r52) == (1333108796552974910559500626578123263279, LAST_R)
    old_min = F(1, 2**128 - 1)
    assert t51 > old_min > t52 and all(t > old_min for _, t in thresholds[:-1])
    assert sw_lean.ROE_MAX_PAIRS == 52

    calls = []
    replay_depth = systems._replay_depth

    def counted(e, hit, c):
        calls.append(hit["r"])
        replay_depth(e, hit, c)

    monkeypatch.setattr(systems, "_replay_depth", counted)
    spec = _spec("roe")
    for bound, expected in ((t51, r51), (old_min, r52), (t52, r52)):
        calls.clear()
        row = sw_lean.depth_positivity_exact(spec, bound)
        assert row["status"] == checks.REFUTED and calls == [expected]
        hit = row["witness"]["counterexample"]
        assert hit["r"] == expected and hit["h_i^{n+1}"] == "-1"
        assert max(map(F, hit["cfl_numbers"])) == (t51 if expected == r51 else t52)

    calls.clear()
    below = F(t52.numerator - 1, t52.denominator)
    row = sw_lean.depth_positivity_exact(spec, below)
    assert row["status"] == checks.UNKNOWN and row["detail"] == EXHAUSTED
    assert not calls and not row["witness"]


@pytest.mark.parametrize("bound,r", [
    (F(2**128 - 1, 2**128), 7), (F(10**600 - 1, 10**600), 7),
    (F(1, 2**128), LAST_R), (F(1, 10**600), None),
])
def test_roe_large_denominators(bound, r):
    spec = _spec("roe")
    spec["claims"]["riemann"]["cfl"] = str(bound)
    report = schemes.check(spec, riemann_grids=(10, 20))
    rows = {row["check"]: row for row in report["checks"]}
    empirical, exact = rows["depth_positivity"], rows["depth_positivity_exact"]
    [claim] = report["claims"]
    assert claim["claim"] == "positive_depth_under_cfl"
    assert empirical["status"] == ("NOT_REFUTED" if r == 7 else checks.UNKNOWN)
    if r is None:
        assert exact["status"] == checks.UNKNOWN and exact["detail"] == EXHAUSTED
        assert (claim["verdict"], claim["guarantee"]) == (checks.UNKNOWN, "")
    else:
        assert (exact["status"], exact["guarantee"]) == (checks.REFUTED, checks.EXACT)
        assert (claim["verdict"], claim["guarantee"], claim["decided_by"]) == (
            "REFUTED", "exact", ["depth_positivity_exact"])
        hit = exact["witness"]["counterexample"]
        assert (hit["source"], hit["r"], hit["h_i^{n+1}"]) == ("constructed", r, "-1")
        assert set(hit[schemes.SETTLED]) == set(schemes._denominators(spec))


def test_roe_general_limits(monkeypatch):
    spec = _spec("roe")
    monkeypatch.setattr(sw_lean, "_roe_candidate", lambda c: pytest.fail("past a general limit"))
    with pytest.raises(limits.OutsideBounds, match="MAX_DECIMAL_EXPONENT"):
        sw_lean.depth_positivity_exact(spec, "1e-301")
    with pytest.raises(limits.OutsideBounds, match="PRINT_LIMIT_MESSAGE"):
        sw_lean.depth_positivity_exact(spec, F(1, 10**5000))
    for bound in ("1e-301", "1/" + "9"*5000):
        spec["claims"]["riemann"]["cfl"] = bound
        with pytest.raises(limits.OutsideBounds):
            schemes.check(spec, riemann_grids=(10, 20))


def test_roe_pin_uses_trees():
    spec = _spec("roe")
    spec["name"] = "other name"
    spec["scheme"]["numerical_flux"][1] = "(" + spec["scheme"]["numerical_flux"][1].replace("^", "**") + ")"
    assert sw_lean.depth_positivity_exact(spec, "1/2")["status"] == checks.REFUTED


@pytest.mark.parametrize("edit", ["momentum", "depth", "pde", "params", "update", "domain", "divisor"])
def test_constructed_route_refuses_edits(edit):
    spec = _spec("roe")
    if edit == "momentum":
        spec["scheme"]["numerical_flux"][1] = "mL"
    elif edit == "depth":
        spec["scheme"]["numerical_flux"][0] += " + 0"
    elif edit == "pde":
        spec["pde"]["flux"][1] += " + 0"
    elif edit == "params":
        spec["params"] = {"g": "1"}
    elif edit == "update":
        spec["scheme"]["update"] = ["h0", "m0"]
    elif edit == "domain":
        spec["pde"]["domain"]["m"] = "positive"
    else:
        spec["claims"]["other"] = "1/missing"
    assert sw_lean.depth_positivity_exact(spec, "1/2")["status"] == checks.UNKNOWN


def test_no_positive_bound_or_depth():
    spec = _spec("roe")
    for c in ("0", "-1/2"):
        assert sw_lean.depth_positivity_exact(spec, c)["status"] == checks.UNKNOWN
    del spec["pde"]["domain"]
    assert sw_lean.depth_positivity_exact(spec, "1/2")["status"] == checks.NOT_APPLICABLE


@pytest.mark.parametrize("fault", ["cfl", "depth", "r", "lam", "g", "hp1", "over", "missing"])
def test_corrupt_roe_candidate(monkeypatch, fault):
    c = F(1, 2)
    hit = sw_lean._roe_candidate(c)
    if fault == "cfl":
        hit["cfl_numbers"][2] = "0"
    elif fault == "depth":
        hit["h_i^{n+1}"] = "-2"
    elif fault == "r":
        hit["r"] += 1
    elif fault == "over":
        hit = sw_lean._roe_candidate(F(3, 4))  # real negative depth, CFL above the claimed half
    elif fault == "missing":
        hit = None
    else:
        hit["state"][fault] = "0"
    monkeypatch.setattr(sw_lean, "_roe_candidate", lambda _: hit)
    row = sw_lean.depth_positivity_exact(_spec("roe"), c)
    assert row["status"] == checks.UNKNOWN and "not confirmed" in row["detail"]


@pytest.mark.parametrize("fault", ["replay", "none", "partial", "empty"])
def test_constructed_route_needs_replay_and_evidence(monkeypatch, fault):
    settle = sw_lean.settled_at

    def broken(spec, pt):
        evidence = settle(spec, pt)
        if fault == "partial":
            evidence.popitem()
        elif fault == "empty":
            evidence["h"] = ""
        else:
            return None
        return evidence

    def failed(*args):
        raise replay.Failed("forced failure")

    if fault == "replay":
        monkeypatch.setattr(systems, "_replay_depth", failed)
    else:
        monkeypatch.setattr(sw_lean, "settled_at", broken)
    row = sw_lean.depth_positivity_exact(_spec("roe"), "1/2")
    assert row["status"] == checks.UNKNOWN and "not confirmed" in row["detail"]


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


@pytest.mark.parametrize("solver", ["roe", "hll"])
def test_pinned_routes_require_real_reader_update(fake_lean, monkeypatch, solver):
    spec = _spec(solver)
    sys = systems.read(spec)
    sys["update"][1] = E("add", (sys["update"][1], parse("0*sqrt(-h0)")))
    monkeypatch.setattr(systems, "read", lambda _: sys)
    row = sw_lean.depth_positivity_exact(spec, "1/2")
    assert row["status"] == checks.UNKNOWN and "momentum" in row["detail"]


def test_irrational_r3_evaluation_is_inconclusive(fake_lean):
    spec = _spec("roe")
    spec["scheme"]["numerical_flux"] = [
        x.replace("sqrt(g*(hL + hR)/2)", "(sqrt(g*(hL + hR))/sqrt(2))")
        for x in spec["scheme"]["numerical_flux"]]
    row = _row(spec)
    assert row["status"] == checks.UNKNOWN
    assert "R3 could not evaluate the depth update exactly" in row["detail"]
    assert "gives no h <= 0" not in row["detail"] and sw_lean.AWAITS not in row["detail"]


@pytest.mark.parametrize("bound", ["1/2", "1"])
def test_unpinned_flux_does_not_await_lean(no_lean, bound):
    spec = _spec("hll")
    spec["scheme"]["numerical_flux"][1] += " + 1"
    spec["claims"]["riemann"]["cfl"] = bound
    row = _row(spec)
    assert row["status"] == checks.UNKNOWN and sw_lean.AWAITS not in row["detail"]
    assert "not the pinned HLL flux" in row["detail"]
    assert ("R3 gives no h <= 0" if bound == "1" else "R3 needs a state CFL of 1") in row["detail"]
