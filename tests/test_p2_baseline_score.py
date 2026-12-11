"""The O1 scorer of the Paper 2 baseline (benchmark/p2_baseline/score.py): it reproduces the paper's sets 1-3
numbers from the primary reader outputs, and its printed run is the one recorded in O1_REPRODUCTION.md."""
import importlib.util
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P2 = ROOT / "benchmark" / "p2_baseline"
NUMBERS = ROOT / "papers" / "workshop-formalization-bottleneck" / "numbers.tex"


def _score():
    spec = importlib.util.spec_from_file_location("p2_score", P2 / "score.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _num(key: str) -> int:
    return int(re.search(r"\\pnset\{" + re.escape(key) + r"\}\{(\d+)\}", NUMBERS.read_text()).group(1))


def test_reproduces_paper_sets_1_to_3():
    s = _score()
    o = s.primary_outcomes()
    for st, key in (("1", "heldout.clean.stated"), ("2", "v2.clean.stated"), ("3", "v3.new.stated")):
        c = Counter(v[0] for v in o[st].values())
        assert c[s.FULL] == 0 and c[s.PART] == _num(key), (st, c)
    c = Counter(v[0] for st in "123" for v in o[st].values())
    assert sum(c.values()) == _num("blind.sentences")
    assert c[s.FULL] == 0 and c[s.FULL] + c[s.PART] == _num("blind.stated")


def test_set4_both_ways():
    s = _score()
    o = s.primary_outcomes()["4"]
    stated = {i for i, v in o.items() if v[0] != s.NONE}
    assert len(stated) == 4 and _num("v4.r1.stated") == 3
    assert stated - {"chandrashekar_2019_dg_notes:03", "spiteri_ruuth_2002_ssp:04", "spiteri_ruuth_2002_ssp:05"} == {
        "zhang_xia_shu_2012_triangles:06"}


def test_report_matches_recorded_run():
    text = (P2 / "O1_REPRODUCTION.md").read_text()
    recorded = re.search(r"## Output of that run.*?\n```\n(.*?)```", text, re.S).group(1)
    assert recorded == _score().report()


def test_rule_on_small_items():
    s = _score()
    named = {"claim": "positive_under_cfl", "relation": "same"}
    full = {"readings": [{"field": "both", "formalization": [named]}], "unformalized": []}
    assert s.outcome_v1(full) == s.FULL
    assert s.outcome_v1({"readings": [], "unformalized": [{"fields": "both"}]}) == s.NONE
    assert s.outcome_v1({"readings": [{"field": "both", "formalization": [{"unformalized": "x"}]}]}) == s.NONE
    for change in ({"narrowing": "f = u^2/2"}, {"narrowed": [{"param": "f", "quantifier": "universal"}]},
                   {"states_sentence": False}, {"instance_from_justification": True},
                   {"formalization": [named, {"unformalized": "x"}]},
                   {"formalization": [dict(named, relation="sufficient")]}, {"field": "alone"}):
        r = dict(full["readings"][0], **change)
        assert s.outcome_v1({"readings": [r]}) == s.PART, change
    assert s.outcome_v1(dict(full, unformalized=[{"fields": "alone"}])) == s.PART
    split = [dict(full["readings"][0], field="alone"), dict(full["readings"][0], field="with_hypotheses")]
    assert s.outcome_v1({"readings": split}) == s.FULL

    typed = {"direction": "sufficient", "layer_b": {"kind": "tvd_monotone_class"}}
    untyped = {"direction": "sufficient", "layer_b": {"kind": "class_kind_missing"}}
    assert s.outcome_layer_a({"claims": [typed]}) == s.FULL
    assert s.outcome_layer_a({"claims": [typed, untyped]}) == s.PART
    assert s.outcome_layer_a({"claims": [dict(typed, direction="equivalent")]}) == s.PART
    assert s.outcome_layer_a({"claims": [untyped]}) == s.NONE
    assert s.outcome_layer_a({"reason": "illegible", "note": "x"}) == s.NONE
