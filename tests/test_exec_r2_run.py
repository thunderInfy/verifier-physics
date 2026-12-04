"""The one route (b) run on the round-2 records (benchmark/artifact_harvest/exec_r2/run/): counts, the typed set, the
pyGIMLi verdicts and candidate, and the EXPLORATORY (a)-vs-execution agreement. The run outputs must not exist at the
commit the PIN route (b) line was made in (the PIN is older than the outputs)."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "benchmark" / "artifact_harvest" / "exec_r2" / "run"


def _jsonl(name: str) -> list:
    return [json.loads(x) for x in (RUN / name).read_text().splitlines() if x.strip()]


def test_summary_counts():
    s = json.loads((RUN / "summary.json").read_text())
    assert s["n"] == 74
    assert s["total"] == {"artifacts": 74, "round1": 3, "a": 12, "b": 3, "either": 15}
    assert s["typed_b_ids"] == [f"gimli-org__pyGIMLi__c1of1:T0002.{i}" for i in (1, 2, 3)]
    assert s["candidates"] == 3
    assert s["seen_by_spike"]["seen_by_spike"] == 21 and s["seen_by_spike"]["seen_by_spike_either"] == 10


def test_a_and_b_disjoint_and_union_at_ceiling():
    rows = _jsonl("route_b.jsonl")
    assert len(rows) == 74
    assert not any(r["typed_a"] and r["typed_b"] for r in rows)
    assert sum(r["typed_a"] or r["typed_b"] for r in rows) == 15


def test_pygimli_verdicts_and_candidate():
    v = {x["artifact_id"]: x for x in _jsonl("verdicts.jsonl")}
    assert set(v) == {"T0002.1", "T0002.2", "T0002.3"}
    o = v["T0002.2"]["orders"]
    for p in ("1", "2", "3"):
        assert o[p]["autonomous"]["label"] == "VERIFIED"
        assert o[p]["nonautonomous"]["label"] == "NOT-CERTIFIED"
    assert [x["c"] for x in v["T0002.2"]["stage_times"]] == ["0", "0", "0"]
    assert [x["label"] for x in v["T0002.2"]["stage_times"]] == ["CONSISTENT", "INCONSISTENT", "INCONSISTENT"]
    assert all(x["label"] == "CONSISTENT" for x in v["T0002.3"]["stage_times"])


def test_report_wording():
    text = (RUN / "REPORT.md").read_text()
    flat = " ".join(text.replace("**", "").split()).lower()
    assert ("route (b) independently reproduces the stage-time defect found by the convergence study "
            "(findings/pygimli_rk3_stage_time.md)") in flat
    assert "found a bug" not in text
    assert "35 of the 74" in text and "ceiling" in text


def test_agreement_ab_all_agree():
    a = json.loads((RUN / "agreement_ab.json").read_text())
    ids = {(x["repository"], x["artifact_id"]) for x in a}
    assert {("CliMA/ClimaTimeSteppers.jl", f"T0007.{i}") for i in (1, 2, 3)} <= ids
    assert all(x["agree_all"] and x["n_compared"] > 0 for x in a)
    assert not any(x["typed_b"] for x in a)


def test_pin_commit_predates_outputs():
    log = subprocess.run(["git", "log", "--format=%H", "-S", "- 2026-12-04 PIN route (b)", "--",
                          "benchmark/ARTIFACT_PREREG.md"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert log, "no commit adds the PIN route (b) line"
    pin = log[-1]
    ls = subprocess.run(["git", "ls-tree", "-r", "--name-only", pin, "benchmark/artifact_harvest/exec_r2/run"],
                        cwd=ROOT, capture_output=True, text=True)
    assert ls.returncode == 0 and ls.stdout.strip() == ""
