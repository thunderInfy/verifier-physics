"""The 20 compared cases of the full differential run where the checker answered UNKNOWN and the solvers decided,
split by benchmark/differential/unknown_classes.json (from UNKNOWN_INVESTIGATION.md), recounted here from
full_rows.jsonl and results_full.json without report.py, and the split sentence of RESULTS_FULL.md built again."""

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIFF = ROOT / "benchmark" / "differential"


def _rows(name: str) -> list:
    if name.endswith(".jsonl"):
        return [json.loads(x) for x in (DIFF / name).read_text().splitlines() if x.strip()]
    return json.loads((DIFF / name).read_text())["cases"]


def _undecided(rows: list) -> dict:
    """Compared, not compared, checker neither VERIFIED nor REFUTED, solvers decided, sentence equivalent."""
    return {r["id"]: r for r in rows if r["purpose"] == "compare" and r["comparison"] == "not compared"
            and r["checker"] not in ("VERIFIED", "REFUTED") and r["outcome"] in ("holds", "fails")
            and r["relation"] == "equivalent"}


def _classes() -> dict:
    return json.loads((DIFF / "unknown_classes.json").read_text())


@pytest.mark.parametrize("source", ["full_rows.jsonl", "results_full.json"])
def test_the_classes_file_lists_exactly_the_cases_the_checker_left_unknown(source):
    rows = _rows(source)
    und = _undecided(rows)
    # the same set by the wider rule (any comparison): no such case was compared otherwise
    wider = {r["id"] for r in rows if r["purpose"] == "compare" and r["checker"] not in ("VERIFIED", "REFUTED")
             and r["outcome"] in ("holds", "fails")}
    cases = _classes()["cases"]
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)) == 20
    assert set(ids) == set(und) == wider
    for c in cases:
        r = und[c["id"]]
        assert (c["kind"], c["checker"], c["solvers"]) == (r["kind"], r["checker"], r["outcome"]), c["id"]
        assert c["give_up"].startswith("physverify/schemes/checks.py:") and c["reason"], c["id"]


def test_the_split_is_9_6_3_2_and_11_against_9():
    cases = _classes()["cases"]
    by = Counter(c["class"] for c in cases)
    assert dict(by) == {"A": 9, "B-pair": 6, "B-convexity": 3, "C": 2}
    group = Counter(c["group"] for c in cases)
    assert dict(group) == {"coverage loss": 11, "invalid entropy pair": 9}
    assert all((c["class"] in ("A", "C")) == (c["group"] == "coverage loss") for c in cases)
    # the classes by kind and answer, as the investigation's summary gives them
    kinds = Counter((c["class"], c["kind"], c["solvers"]) for c in cases)
    assert kinds == {("A", "entropy_stable_tadmor", "holds"): 7, ("A", "entropy_stable_tadmor", "fails"): 2,
                     ("B-pair", "entropy_stable_tadmor", "fails"): 6,
                     ("B-convexity", "entropy_stable_tadmor", "fails"): 3,
                     ("C", "positive_under_cfl", "fails"): 2}
    # the example of the FAULTS row: g465 is the case whose 'fails' rests on eta'' >= 0 alone
    (g465,) = [c for c in cases if c["id"].startswith("g465-")]
    assert g465["class"] == "B-convexity" and "8 lam (uR - uL)^2" in g465["reason"]
    # the give-up points name the lines of the investigation
    inv = (DIFF / "UNKNOWN_INVESTIGATION.md").read_text()
    for c in cases:
        short = c["id"].split("-")[0]
        line = next(x for x in inv.splitlines() if x.startswith(f"| {short} |"))
        assert {"A": "| A |", "C": "| C |", "B-pair": "| B (pair) |", "B-convexity": "| B (convexity) |"}[c["class"]] \
            in line, short


def _report():
    sys.path.insert(0, str(DIFF))
    spec = importlib.util.spec_from_file_location("report", DIFF / "report.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_split_sentence_is_generated_with_every_number_of_sentence_i():
    """RESULTS_FULL.md keeps sentence (i) as the run printed it and adds the split version under it; the split
    version is rebuilt here from the rows, with every number of (i) kept."""
    md = (DIFF / "RESULTS_FULL.md").read_text()
    rows = _rows("full_rows.jsonl")
    comp = [r for r in rows if r["purpose"] == "compare"]
    c = Counter(r["comparison"] for r in comp)
    und = _undecided(rows)
    sufficient = sum(r["comparison"] == "not compared" and r["relation"] == "sufficient" for r in comp)
    both = sum(r["comparison"] == "not compared" and r["outcome"] == "timeout" for r in comp)
    assert sufficient + len(und) + both == c["not compared"] == 57
    by = Counter(x["class"] for x in _classes()["cases"])
    old = ("57 could not be compared (32 the sentence is only sufficient, 20 the checker said UNKNOWN, 5 both "
           "solvers timed out).")
    new = (f"{c['not compared']} could not be compared ({sufficient} the sentence is only sufficient; {len(und)} the "
           f"checker said UNKNOWN: in {by['A'] + by['C']} a coverage loss of the checker ({by['A']} a missing "
           f"procedure, {by['C']} a witness search started where a denominator vanishes), where the solvers did "
           f"better, and in {by['B-pair'] + by['B-convexity']} the declared entropy pair is invalid, which the "
           f"checker leaves UNKNOWN and our encoding counts as fails, and both should have called ill-posed; {both} "
           "both solvers timed out).")
    quoted = [x for x in md.splitlines() if x.startswith("> Checked against two SMT solvers")]
    assert len(quoted) == 2 and quoted[0].endswith(old) and quoted[1].endswith(new)
    assert quoted[0][:-len(old)] == quoted[1][:-len(new)]          # the head of the sentence is the same
    assert md.index(quoted[0]) < md.index("### (i), with the cases the checker left UNKNOWN split") \
        < md.index(quoted[1]) < md.index("### (ii) Power")
    assert "'The solvers did better' is said of the 11 only. The 9 are a fault of our encoding" in md
    # the page is what report.py renders from the stored results, and the split refuses a wrong classes file
    RP = _report()
    res = json.loads((DIFF / "results_full.json").read_text())
    power = json.loads((DIFF / "power.json").read_text())
    assert RP.render(res, power) == md
    bad = _classes()
    bad["cases"] = bad["cases"][1:]
    with pytest.raises(ValueError, match="does not list the cases"):
        RP.unknown_split(res["cases"], bad)
    bad = _classes()
    bad["cases"][0] = {**bad["cases"][0], "class": "B-pair"}
    with pytest.raises(ValueError, match="group"):
        RP.unknown_split(res["cases"], bad)
