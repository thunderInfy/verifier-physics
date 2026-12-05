"""Round 3 hand check (13.7): benchmark/stepmap/HANDCHECK_RESULT.md exists, covers the 8 items of HANDCHECK.md and
HANDCHECK_ADDENDUM.md (A1-A4, C1-C4) with a classification from the allowed set, its summary table agrees with the
per-item sections, its final count matches, and the table reconstruction it cites still holds on the committed run
state (every accepted table rebuilt from the source constants equals the table the run read)."""
import importlib.util
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
RESULT = os.path.join(SM, "HANDCHECK_RESULT.md")

ACCEPTED_SET = {"CONFIRMED", "ADAPTER-CAVEAT", "NOT CONFIRMED"}
CANDIDATE_SET = {"REPORT-ARTIFACT", "REAL-FINDING", "UNDETERMINED"}
ITEMS = ["A1", "A2", "A3", "A4", "C1", "C2", "C3", "C4"]


def _text():
    assert os.path.exists(RESULT)
    return open(RESULT, encoding="utf-8").read()


def _summary(text):
    rows = re.findall(r"^\| (A\d|C\d) \| .* \| ([A-Z -]+?) \|$", text, re.M)
    return dict(rows)


def _sections(text):
    """item -> classification from the per-item 'Classification' lines."""
    out = {}
    for m in re.finditer(r"^Classification(?: \((C\d)\))?: ([A-Z -]+?)\s*$", text, re.M):
        item = m.group(1)
        if item is None:
            head = re.findall(r"^### ((?:A|C)\d)\b", text[:m.start()], re.M)
            item = head[-1]
        out[item] = m.group(2)
    return out


def test_result_has_the_8_items_with_allowed_classifications():
    s = _summary(_text())
    assert sorted(s) == ITEMS
    for k, v in s.items():
        assert v in (ACCEPTED_SET if k.startswith("A") else CANDIDATE_SET), (k, v)


def test_sections_agree_with_summary():
    text = _text()
    assert _sections(text) == _summary(text)


def test_final_count_matches_classifications():
    text = _text()
    s = _summary(text)
    real = sum(v == "REAL-FINDING" for v in s.values())
    art = sum(v == "REPORT-ARTIFACT" for v in s.values())
    last = [x for x in text.strip().splitlines() if x.strip()][-1]
    assert f"demonstrated {real} repository defects" in last
    assert f"{art} report-code artifacts" in last


def test_table_reconstruction_matches_run_state():
    spec = importlib.util.spec_from_file_location("hc_r3", os.path.join(SM, "handcheck_r3_tables.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = mod.check()
    assert len(res) == 11
    assert all(r["table_matches"] for r in res.values()), res
    assert all(r["gamma_out_matches"] in (None, True) for r in res.values()), res
