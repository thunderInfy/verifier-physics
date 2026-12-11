"""Round 7 anuga COMPUTED-TRANSCRIBED phase B (benchmark/claims_r7/anuga_ct/phase_b_r7.py -> REPORT_ANUGA_CT_R7):
render and consistency checks, the ancestor checks (need the git history; skipped in a shallow clone), the row text,
the equivalence record. The fresh run needs the scratch venv (/tmp/w0708/r7_anuga) and skips without it (CI)."""
import json
import os
import subprocess
import sys

import pytest

from conftest import fail_unless_shallow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = os.path.join(ROOT, "benchmark", "claims_r7", "anuga_ct")
sys.path.insert(0, CT)

import phase_b_r7 as B  # noqa: E402

SCRATCH = "/tmp/w0708/r7_anuga"
VENV_PY = os.path.join(SCRATCH, "venv", "bin", "python")
HAVE_SCRATCH = os.path.isfile(VENV_PY)


def doc():
    with open(B.OUT_JSON) as fh:
        return json.load(fh)


def md():
    with open(B.OUT_MD) as fh:
        return fh.read()


def have_history():
    anc = B.ancestry(doc())
    return anc["run_from"] == "found" and anc["phase_a"] != "not found" and anc["step0"] != "not found"


@pytest.fixture
def _history():
    if not have_history():
        fail_unless_shallow("the phase A / step-0 / run commits are not found by subject on HEAD's history")


def test_generator_check(_history):
    assert B.main(["--check"]) == 0


def test_consistency():
    assert B.consistency(doc()) == []


@pytest.mark.usefixtures("_history")
def test_ancestry_true_for_the_report():
    anc = B.ancestry(doc())
    assert anc["phase_a"] is True and anc["step0"] is True
    assert anc["step0_branch"] is True and anc["controls"] is True
    assert doc()["ancestry_at_generation"] == {"phase_a": True, "step0": True, "step0_branch": True,
                                               "controls": True, "run_from": "found"}


@pytest.mark.usefixtures("_history")
def test_ancestry_logic_detects_a_non_ancestor():
    d = doc()
    swapped = {**d, "commits": {**d["commits"], "phase_a_subject": d["commits"]["run_from_subject"],
                                "run_from_subject": d["commits"]["phase_a_subject"]}}
    anc = B.ancestry(swapped)
    assert anc["phase_a"] is False      # the run commit is not an ancestor of phase A's
    assert anc["step0"] is False        # nor is the step-0 entry (written after phase A)
    assert anc["step0_branch"] is False and anc["controls"] is False
    missing = {**d, "commits": {**d["commits"], "phase_a_subject": "no such subject"}}
    assert B.ancestry(missing)["phase_a"] == "not found"


def test_rows_one_per_claim_and_not_reached_clause_on_the_same_line():
    lines = md().splitlines()
    for n in (3, 4, 11, 12):
        row = [ln for ln in lines if ln.startswith(f"- **GeoscienceAustralia/anuga_core#{n}**")]
        assert len(row) == 1, n
        assert B.LIMIT in row[0] and "trusted step:" in row[0] and "quantity_openmp.c:613-649" in row[0]
        assert "transcriptions_r7.py:" in row[0]
        if n in (3, 4):
            assert "DE1/DE2 shallow-water path NOT REACHED (compiled, x*c/c at core_kernels.c:2453)" in row[0]
            assert "the generic RK2/RK3 coefficient table the Generic_Domain docstring describes" in row[0]
        else:
            assert "NOT REACHED" not in row[0]
    for r in doc()["grades"]:
        assert "VERIFIED" not in r["grade"] and not r["grade"].startswith("COMPUTED ")


def test_equivalence_record():
    d = doc()
    eq = d["equivalence"]
    assert eq["mutant"]["change"] == "line 9: 1 -> 2" and eq["identical_on_all_sets"]
    assert eq["wrapper_equals_shipped_entry_on_all_sets"]
    assert len(eq["rows"]) == 5 and len(eq["sets_with_638_true_arm"]) == 2
    for r in eq["rows"]:
        assert r["mutant"] == r["original"] == r["shipped"]
        if r["line_638_true_arm"]:
            assert r["original"]["exception"] == {"type": "AssertionError", "message": B.ENTRY_MSG}
    line = [ln for ln in md().splitlines() if ln.startswith("EQUIVALENT-AT-INTERFACE mutants:")]
    assert len(line) == 1 and "relative to the entry point quantity_openmp_ext.update only" in line[0]
    assert all(d["cited_kills_2b"][k] for k in ("sign", "index", "coefficient"))
    assert not B.update_status(d)["void"]


def test_required_lines_present():
    text = md()
    assert "FMA contraction not checked by disassembly" in text
    assert B.ERRATUM in text
    assert [ln for ln in text.splitlines() if ln.startswith("Helper-level coverage of quantity_openmp.c:638")]
    assert '"' + B.PHASE_A_SUBJECT + '"' in text and doc()["commits"]["step0_subject"].startswith(B.STEP0_PREFIX)


def test_shadow_writers_and_replay_per_stage():
    d = doc()
    for method, n_stages in (("rk2", 4), ("rk3", 6)):
        m = d["methods"][method]
        writers = {w["writer"] for w in m["shadow"]["writers"] if w["state"]}
        assert writers <= B.ALLOWED
        assert m["shadow"]["y1_sha256"] == m["shadow"]["y1_sha256_phase_a"]
        rp = m["replay"]
        assert rp["per_event_equal"] and rp["final_equal"] and len(rp["stages"]) == n_stages
        assert all(s["bit_for_bit_after_stage"] and s["bit_for_bit_all_events_so_far"] for s in rp["stages"])
    assert any(w["writer"] == B.PY_DIVIDE_SITE for w in d["methods"]["rk3"]["shadow"]["writers"])
    assert not any(w["writer"] == B.PY_DIVIDE_SITE for w in d["methods"]["rk2"]["shadow"]["writers"])


def test_entry_wrapper_mirrors_the_assert():
    class Q:
        pass
    q = Q()
    q.centroid_values, q.explicit_update, q.semi_implicit_update = [1.0], [0.0], [4.0]
    with pytest.raises(AssertionError) as e:
        B.entry_update(B.T.load("_update"), q, 0.5)
    assert str(e.value) == B.ENTRY_MSG


@pytest.mark.skipif(not HAVE_SCRATCH, reason="needs the anuga scratch venv")
def test_fresh_run_equals_report(tmp_path):
    r = subprocess.run(["uv", "run", "-q", "--no-project", "--python", VENV_PY, "python", "-I",
                        os.path.join(CT, "phase_b_r7.py"), "run", "--dev", "--scratch", str(tmp_path)],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    with open(tmp_path / "dev_report.json") as fh:
        fresh = json.load(fh)
    strip = ("wall_seconds", "commits", "ancestry_at_generation", "builder_sha256")
    assert {k: v for k, v in fresh.items() if k not in strip} == {k: v for k, v in doc().items() if k not in strip}
