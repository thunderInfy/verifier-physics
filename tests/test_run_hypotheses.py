"""Run-mode hypotheses come from the current link even when the spec report has stale run rows."""
import json
from pathlib import Path

import pytest

from physverify import spec as S
from physverify.solvers import clawpack as K
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/clawpack"
FIXED = FIX / "setup_fixed_step.py"
VARIABLE = FIX / "setup_variable_step.py"
SPEC_IDS = ["H1", "H2", "H3", "H4", "H5"]
RUN_IDS = ["H6", "H7", "H7v", "H8", "H9", "H10", "H11"]


@pytest.fixture
def scratch(tmp_path, capsys):
    path = tmp_path / "burgers.json"
    path.write_bytes((ROOT / "specs/burgers.json").read_bytes())
    cache = tmp_path / "generated/burgers/convergence_report.json"
    cache.parent.mkdir(parents=True)
    report = json.loads((ROOT / "specs/generated/burgers/convergence_report.json").read_bytes())
    assert report["spec_sha256"] == S.sha256(path.read_bytes())
    scheme = next(s for s in report["schemes"] if s["slug"] == "godunov")

    def run(setup):
        cache.write_bytes(S.dump(report))
        code = V.main([str(path), "--scheme", "godunov", "--run", str(setup), "--json"])
        result = json.loads(capsys.readouterr().out)
        selected, = result["schemes"]
        assert selected["run"]["exit"] == code
        return result

    return scheme, run


@pytest.mark.parametrize("setup", [VARIABLE, FIXED], ids=["variable", "fixed"])
def test_cli_ignores_cached_run_rows(scratch, setup):
    scheme, run = scratch
    control = run(setup)
    result, = control["schemes"]
    rows = result["hypotheses"]
    assert [r["id"] for r in rows] == SPEC_IDS + RUN_IDS
    assert [r["level"] for r in rows] == ["spec"] * 5 + ["run"] * 7
    claims = {h: text for h, level, text in V.HYPOTHESES if level == "run"}
    claims["H7v"] = V.H7V[2]
    assert {r["id"]: r["hypothesis"] for r in rows[5:]} == claims
    status = [r["status"] for r in rows[5:]]
    if setup == VARIABLE:
        # covered through the variable-step route; the fixed-step result and every row stay as they were
        assert result["run"]["verdict"] == "COVERED" and result["run"]["exit"] == 0
        assert result["run"]["fixed_step"]["verdict"] == "NOT COVERED" and result["run"]["fixed_step"]["exit"] == 1
        assert status == [V.NOT_CERTIFIED, V.REFUTED, V.CERTIFIED, V.CERTIFIED, V.CERTIFIED,
                          V.NOT_CERTIFIED, V.NOT_CERTIFIED]
    else:
        assert result["run"]["verdict"] == "COVERED" and result["run"]["exit"] == 0
        assert status == [V.CERTIFIED, V.CERTIFIED, V.CERTIFIED, V.CERTIFIED, V.CERTIFIED, V.ARGUED, V.CERTIFIED]
    assert {r["id"]: r["argued_in"] for r in rows[5:] if "argued_in" in r} == (
        {h: a for h, a in V.RUN_ARGUED.items() if h != "H6"} if setup == FIXED else {})
    assert all("note" not in r for r in rows[5:])
    assert rows[7]["step_log"]["accepted"] > 0

    spec, cached = scheme["hypotheses"][:5], scheme["hypotheses"][5:]
    forged = [dict(r, level="spec", hypothesis="fake", status=V.CERTIFIED, assurance="fake", reason="fake",
                   note="fake", argued_in="fake", link_lines=[], extra=True) for r in cached]
    malformed = [None, 7, [], {}, {"id": []}, {"id": "unknown", "level": "spec"}] + [
        {"id": r["id"], "level": {}, "note": ["fake"]} for r in cached]
    for damage, replacement in [
        ("forged", forged), ("missing", []), ("doubled", cached * 2), ("shuffled", cached[::-1]),
        ("malformed", malformed), ("injected", cached + [{"id": "H7v", "level": "spec", "status": V.REFUTED}]),
    ]:
        scheme["hypotheses"] = spec + replacement
        assert run(setup) == control, damage


def test_forged_spec_levels_cannot_dispatch_run_decisions(scratch):
    scheme, run = scratch
    for r in scheme["hypotheses"][:5]:
        r["level"] = "run"
    rows = run(FIXED)["schemes"][0]["hypotheses"]
    assert [r["id"] for r in rows] == SPEC_IDS + RUN_IDS
    for original, shown in zip(scheme["hypotheses"][:5], rows[:5], strict=True):
        assert shown["level"] == "spec" and "run" in shown
        assert (shown["status"], shown["reason"]) == (original["status"], original["reason"])
    assert rows[0]["link_lines"] and rows[1]["link_lines"]
    assert rows[5]["status"] == rows[7]["status"] == V.NOT_CERTIFIED


def test_direct_rows_use_supplied_premises_and_direct_h10(scratch, tmp_path):
    scheme, run = scratch
    setup = tmp_path / "zero.py"
    source = FIXED.read_text().split("def setup():")[1]
    setup.write_text("def setup():" + source.replace("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=0)*0.0 + (xc>0)*0.0"))
    report = run(setup)
    res = K.link(setup, report["run"]["required"])

    def direct():
        return V.run_rows(scheme, res, K.HYPOTHESIS)["hypotheses"]

    control = direct()
    for rows in (control, report["schemes"][0]["hypotheses"]):
        h10, = [r for r in rows if r["id"] == "H10"]
        assert h10["status"] == V.CERTIFIED and h10["assurance"] == V.LINK and "argued_in" not in h10
    assert control[5]["status"] == V.ARGUED and control[5]["argued_in"] == V.RUN_ARGUED["H6"]
    cached = {r["id"]: r for r in scheme["hypotheses"]}
    cached["H6"].pop("argued_in", None)
    assert direct() == control
    cached["H6"]["argued_in"] = "fake"
    for hid in ("H2", "H5"):
        cached[hid]["status"] = V.REFUTED
        h6 = direct()[5]
        assert h6["status"] == V.NOT_CERTIFIED and hid in h6["reason"] and "argued_in" not in h6
        cached[hid]["status"] = V.CERTIFIED
    del scheme["hypotheses"][5:]
    assert direct() == control
