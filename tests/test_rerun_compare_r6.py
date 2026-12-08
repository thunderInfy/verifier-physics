"""Round 6 first probe run against the rerun (benchmark/claims_r6/rerun_compare_r6.py), on synthetic claims, and the
committed comparison against the two committed runs."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
C6 = ROOT / "benchmark" / "claims_r6"


def _load():
    name = "rerun_compare_r6_for_tests"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, C6 / "rerun_compare_r6.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


C = _load()


def _c(claim, verdict="ACCEPTED", cause=None, reached=True, pr=True):
    return {"claim": claim, "verdict": verdict, "cause": cause, "reached": reached, "probe_ran_reached": pr}


def test_agreeing_runs_have_no_differences():
    a = [_c("r#0"), _c("r#1", "UNKNOWN", "timeout", True, False)]
    assert C.compare(a, [dict(x) for x in a]) == []


def test_each_field_is_compared():
    a = [_c("r#0"), _c("r#1")]
    for f, v in (("verdict", "REJECTED"), ("cause", "crash"), ("reached", False), ("probe_ran_reached", False)):
        b = [_c("r#0"), dict(_c("r#1"), **{f: v})]
        assert C.compare(a, b) == [("r#1", {f: (a[1][f], v)})]


def test_different_claim_lists_raise():
    with pytest.raises(SystemExit):
        C.compare([_c("r#0")], [_c("r#1")])


def test_report_hook_opens_the_first_paragraph_only_on_a_difference(tmp_path):
    rep = tmp_path / "REPORT_R6_M3.md"
    body = "# t\n\nGenerated.\nPIN: sha256 of `REPORT_R6_M3.json` = `x`.\n\nGate (on M3p (a)): PASSES.\n\n- M3 = 1\n"
    rep.write_text(body)
    assert C.mark_report({"agree_all": True}, str(rep)) is False and rep.read_text() == body
    doc = {"agree_all": False, "n": 23, "differences": [{"claim": "r#1"}]}
    assert C.mark_report(doc, str(rep)) is True
    lines = rep.read_text().split("\n")
    assert lines[5].startswith("The rerun on the corrected environment") and lines[5].endswith("Gate (on M3p (a)): PASSES.")
    assert "r#1" in lines[5] and "RERUN_COMPARE_R6.md" in lines[5]
    C.mark_report(doc, str(rep))                                     # idempotent
    assert rep.read_text().count("The rerun on the corrected environment") == 1


def test_committed_comparison_matches_the_committed_runs():
    """RERUN_COMPARE_R6.json is what the script computes now from run_r6_first/ and run_r6/."""
    doc = C.build()
    committed = json.loads((C6 / "RERUN_COMPARE_R6.json").read_text())
    assert json.loads(json.dumps(doc)) == committed
    report = (C6 / "REPORT_R6_M3.md").read_text().split("\n")
    first = report[next(i for i, l in enumerate(report) if l.startswith("PIN: ")) + 2]
    assert first.startswith("The rerun on the corrected environment") == (not doc["agree_all"])
