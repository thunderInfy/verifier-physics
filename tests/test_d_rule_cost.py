"""tools/d_rule_cost.py: one run (set 4 of the later readings, on a special case, and the development rerun of
set 4 as printed) recomputed directly from the verdict files and the items file, without the runner; and the
report is the script's output."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LATER = ROOT / "benchmark" / "later_readings"


def _tool():
    s = importlib.util.spec_from_file_location("d_rule_cost_test", ROOT / "tools" / "d_rule_cost.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _expected(items: str) -> dict:
    out = {}
    for line in (ROOT / items).read_text().splitlines():
        if line.strip():
            it = json.loads(line)
            for f in ("alone", "with_hypotheses"):
                out[it["id"], f] = it[f"expected_{f}"]
    return out


def _decided(verdicts: str, which: str) -> dict:
    v = json.loads((LATER / verdicts).read_text())
    return {(r["id"], r["field"]): r[which] for r in v["fields"] if r[which] in ("VERIFIED", "REFUTED")}


def _score(exp: str, verdict: str) -> str:
    if exp not in ("TRUE", "FALSE"):
        return "UNSCORED"
    return "MATCH" if (verdict == "VERIFIED") == (exp == "TRUE") else "WRONG"


def _strict(exp, d1, d2):
    """STRICT by hand: before (r1) and after, as {score: count}, and what was removed."""
    after = {k: v for k, v in d1.items() if d2.get(k) == v}
    count = lambda d: {s: sum(_score(exp[k], v) == s for k, v in d.items()) for s in ("MATCH", "WRONG", "UNSCORED")}
    removed = {k: v for k, v in d1.items() if k not in after}
    return count(d1), count(after), count(removed)


def test_set4_special_strict_by_hand():
    exp = _expected("benchmark/outside_v4/items.jsonl")
    d1, d2 = _decided("verdicts_v4_r1.json", "special"), _decided("verdicts_v4_r2.json", "special")
    before, after, removed = _strict(exp, d1, d2)
    assert before == {"MATCH": 4, "WRONG": 1, "UNSCORED": 1}          # RESULTS_v4.md: r1 on a special case 5 = 4 + 1
    assert after == {"MATCH": 2, "WRONG": 0, "UNSCORED": 0}
    assert removed == {"MATCH": 2, "WRONG": 1, "UNSCORED": 1}
    c = _tool().later_run("benchmark/later_readings/V4_PIN.md", None)["special"]
    x = c["variants"]["STRICT"]
    assert c["before"] == before and x["after"] == after and x["removed"] == removed


def test_dev_v4_printed_by_hand():
    exp = _expected("benchmark/outside_v4/items.jsonl")
    d1, d2 = _decided("verdicts_dev_v4_r1.json", "printed"), _decided("verdicts_dev_v4_r2.json", "printed")
    before, after, removed = _strict(exp, d1, d2)
    assert before == {"MATCH": 0, "WRONG": 3, "UNSCORED": 1}          # RESULTS_dev_v4.md: r1 3 decided, 0 match
    assert after == {"MATCH": 0, "WRONG": 0, "UNSCORED": 0}
    c = _tool().later_run("benchmark/later_readings/DEV_PIN.md", "v4")["printed"]
    assert c["variants"]["STRICT"]["after"] == after
    assert c["variants"]["VETO_ON_CONFLICT"]["after"] == before       # r2 decides none and vetoes none
    assert c["variants"]["MIXED"]["after"] == {"MATCH": 0, "WRONG": 1, "UNSCORED": 1}


def test_combine():
    m = _tool()
    V, R, NP, N = "VERIFIED", "REFUTED", "NOT_PASSED", "NONE"
    assert [m.combine(V, s, "STRICT") for s in (V, R, NP, N)] == [V, None, None, None]
    assert [m.combine(V, s, "VETO_ON_CONFLICT") for s in (V, R, NP, N)] == [V, None, V, V]
    assert [m.combine(V, s, "MIXED") for s in (V, R, NP, N)] == [V, None, None, V]
    assert m.combine(NP, N, "VETO_ON_CONFLICT") is None


def test_report_is_the_output():
    assert (ROOT / "docs" / "d-rule-cost.md").read_text() == _tool().render()
