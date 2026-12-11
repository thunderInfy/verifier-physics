"""The judged run of the key-path batch (benchmark/differential/fix1/PREREG_FIX1.md): results_fix1.json and
RESULTS_FIX1.md recounted from the rows. Nothing is run here (no solver, no checker)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
from collections import Counter
from pathlib import Path

from conftest import fail_unless_shallow

ROOT = Path(__file__).resolve().parents[1]
FIX1 = ROOT / "benchmark/differential/fix1"
RES = json.loads((FIX1 / "results_fix1.json").read_text())
MD = (FIX1 / "RESULTS_FIX1.md").read_text()
ROWS = RES["rows"]
COMP = [r for r in ROWS if r["purpose"] == "compare"]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_seed_and_the_cases_are_the_preregistered_ones():
    assert RES["seed"] == 20261202 and "20261202" in (FIX1 / "PREREG_FIX1.md").read_text()
    G = _load("gen_for_fix1", ROOT / "benchmark/differential/gen.py")
    assert [r["id"] for r in ROWS] == [c["id"] for c in G.cases(20261202)]
    assert (RES["totals"]["cases"], RES["totals"]["compared"], RES["totals"]["emptying"]) == (516, 486, 30)


def test_the_preregistration_is_committed_before_any_code_change_of_the_branch():
    """PREREG_FIX1.md is added by a commit that touches no .py file, and every commit of the branch that
    changes physverify/ comes after it (read from the history where it is there)."""
    log = subprocess.run(["git", "log", "--format=%H", "--diff-filter=A", "--", "benchmark/differential/fix1/PREREG_FIX1.md"],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
    if not log:
        fail_unless_shallow("no commit adds benchmark/differential/fix1/PREREG_FIX1.md")
    added = log[-1]
    files = subprocess.run(["git", "show", "--name-only", "--format=", added], cwd=ROOT, capture_output=True,
                           text=True).stdout.split()
    assert files == ["benchmark/differential/fix1/PREREG_FIX1.md"]
    later = subprocess.run(["git", "log", "--format=%H", f"{added}..HEAD", "--", "physverify"], cwd=ROOT,
                           capture_output=True, text=True).stdout.split()
    before = subprocess.run(["git", "log", "--format=%H", "-1", f"{added}^", "--", "physverify"], cwd=ROOT,
                            capture_output=True, text=True).stdout.split()
    assert later and before and before[0] not in later


def _classes(col: str, out_of_sample: bool) -> dict:
    return dict(Counter(r[f"class_{col}"] for r in COMP if r[f"class_{col}"]
                        and not (out_of_sample and r["in_the_full_run"])))


def test_bar_b_is_recounted_from_the_rows_on_all_cases_and_out_of_sample():
    t = RES["totals"]
    for col in ("base", "after"):
        assert _classes(col, False) == t[col]["unknown_solvers_decided"]
        assert _classes(col, True) == t[col]["unknown_solvers_decided_out_of_sample"]
        # a class is set only where the checker did not decide and the solvers decided an equivalent sentence
        for r in COMP:
            if r[f"class_{col}"]:
                assert r[f"checker_{col}"]["verdict"] not in ("VERIFIED", "REFUTED")
                assert r["outcome"] in ("holds", "fails") and r["relation"] == "equivalent"
    assert t["compared_out_of_sample"] == sum(not r["in_the_full_run"] for r in COMP)
    assert t["compared_out_of_sample"] + RES["overlap"]["compared_cases_also_in_the_full_run"] == t["compared"]
    for label, key in (("out of sample", "unknown_solvers_decided_out_of_sample"), ("all compared cases", "unknown_solvers_decided")):
        for k in ("A", "C", "pair-invalid", "other"):
            x, y = t["base"][key].get(k, 0), t["after"][key].get(k, 0)
            assert f"| {k} | {x} | {y} | {y - x:+d} |" in MD, (label, k)
        assert f"| Class ({label}) |" in MD


def test_the_comparisons_and_the_disagreements_are_recounted():
    R = _load("run_for_fix1", ROOT / "benchmark/differential/run.py")
    t = RES["totals"]
    for col in ("base", "after"):
        assert dict(Counter(r[f"comparison_{col}"] for r in COMP)) == t[col]["comparison"]
        for r in COMP:
            if r["outcome"] in ("holds", "fails") and r[f"comparison_{col}"] in ("agreement", "DISAGREEMENT",
                                                                               "consistent (weaker sentence)"):
                assert r[f"comparison_{col}"] == R.compare(r["relation"], r[f"checker_{col}"]["verdict"], r["outcome"])
        bad = sorted(r["id"] for r in COMP if r[f"comparison_{col}"] == "DISAGREEMENT"
                     or r[f"checker_{col}"]["verdict"] == "INCONSISTENT")
        assert bad == t[col]["disagreements"]
    assert f"(a) Disagreements after the fix: {len(t['after']['disagreements'])}" in MD


def test_the_ill_posed_pairs_and_the_moved_verdicts_are_recounted():
    t = RES["totals"]
    n = sum(r["checker_after"]["verdict"] == "MALFORMED" and "ill-posed: entropy pair" in r["checker_after"]["detail"]
            and "witness" in r["checker_after"]["detail"] for r in COMP)
    assert n == t["after"]["ill_posed_pair_with_witness"] and f"exact witness: {n} (e91b53f: 0)" in MD
    assert t["base"]["ill_posed_pair_with_witness"] == 0
    for col in ("base", "after"):
        assert t[col]["malformed_compared"] == sorted(r["id"] for r in COMP if r[f"checker_{col}"]["verdict"] == "MALFORMED")
        # MALFORMED is never counted as an UNKNOWN of bar (b)
        assert not [r["id"] for r in COMP if r[f"checker_{col}"]["verdict"] == "MALFORMED" and r[f"class_{col}"]]
    moved = sorted(r["id"] for r in ROWS if r["checker_base"]["verdict"] != r["checker_after"]["verdict"])
    assert moved == t["moved"] and all(f"`{i}`" in MD for i in moved)


def test_the_overlap_with_the_full_run_is_stated_and_flagged():
    ov = RES["overlap"]
    assert len(ov["also_in_the_full_run"]) == ov["compared_cases_also_in_the_full_run"]
    assert set(ov["of_which_among_the_20"]) <= set(ov["also_in_the_full_run"]) and ov["the_20"] == 20
    assert {r["id"] for r in COMP if r["in_the_full_run"]} == set(ov["also_in_the_full_run"])
    for i in ov["of_which_among_the_20"]:
        assert f"`{i}` (FLAGGED: a spec of the 20)" in MD


def test_no_emptying_spelling_reads_verified_or_raises_after_the_fix():
    emp = [r for r in ROWS if r["purpose"] != "compare"]
    assert len(emp) == 30
    assert not [r["id"] for r in emp if r["checker_after"]["verdict"] == "VERIFIED"
                or r["checker_after"]["verdict"].startswith(("raises", "failed"))]
