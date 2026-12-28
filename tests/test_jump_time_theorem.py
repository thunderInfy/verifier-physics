"""The one-jump bound at the time asked for (research/milestone-burgers/JumpTime.lean) and its record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, and the Lean text states the expected theorems and has no shortcut. Lean itself is run by
check_jump_time.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
RECORD = json.loads((DIR / "JumpTime.check.json").read_text())
TEXT = (DIR / "JumpTime.lean").read_text()
JUMP_RUN = (DIR / "JumpRun.lean").read_text()


def _script(monkeypatch):
    monkeypatch.syspath_prepend(str(DIR))
    spec = importlib.util.spec_from_file_location("check_jump_time", DIR / "check_jump_time.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _statement(name: str, text: str = TEXT) -> str:
    """The statement from its first binder to `:= by`, with single spaces."""
    return " ".join(re.search(rf"^theorem {name} (.*?) := by$", text, re.M | re.S).group(1).split())


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean", "NotebookRuns.lean", "NotebookCfl.lean",
                                      "FanRate.lean", "ShockRate.lean", "JumpRun.lean", "JumpTime.lean"}
    assert RECORD["sources"] == {n: _sha(DIR / n) for n in RECORD["sources"]}
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == _sha(ROOT / "lean/lake-manifest.json")


def test_the_axioms_are_the_recorded_ones_and_standard(monkeypatch):
    runs = RECORD["runs"]
    assert set(runs) == set(RECORD["sources"])
    assert {n: r["axioms"] for n, r in runs.items()} == _script(monkeypatch).AXIOMS
    assert all(r["exit"] == 0 for r in runs.values())
    for axioms in (a for r in runs.values() for a in r["axioms"].values()):
        assert set(axioms.strip("[]").split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}


def test_every_theorem_is_printed_and_recorded():
    printed = re.findall(r"^#print axioms (\S+)$", TEXT, re.M)
    assert [f"BurgersGodunov.{n}" for n in printed] == list(RECORD["runs"]["JumpTime.lean"]["axioms"])
    assert set(re.findall(r"^theorem (\S+)", TEXT, re.M)) - set(printed) == {"jumpSolution_intervalIntegrable"}


def test_the_source_has_no_shortcut():
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", TEXT)


def test_the_exact_solution_at_two_times():
    assert _statement("jumpSolution_time") == (
        "(a b : ℝ) {s t A B : ℝ} (hs : 0 ≤ s) (ht : 0 ≤ t) (hAB : A ≤ B) : "
        "∫ x in A..B, |jumpSolution a b s x - jumpSolution a b t x| ≤ |a - b| * (max |a| |b| * |s - t|)")


def test_the_bounds_are_those_of_jump_run_at_t_plus_the_time_term():
    """The same hypotheses at `t`, and `0 ≤ T`; the same left side with `T`; the same right side plus the time term."""
    for name in ("pyclaw_jump_bound_near", "pyclaw_jump_bound"):
        want = _statement(name, JUMP_RUN)
        for old, new in ((" t : ℝ}", " t T : ℝ}"), (", lam k) :", ", lam k) (hT : 0 ≤ T) :"),
                         ("jumpSolution a b t (x - x0)", "jumpSolution a b T (x - x0)")):
            assert want.count(old) == 1
            want = want.replace(old, new)
        assert want.endswith(")")
        assert _statement(f"{name}_at") == want[:-1] + " + max |a| |b| * |T - t|)"


def test_the_examples_are_on_both_sides():
    before, after = _statement("jump_time_example_before"), _statement("jump_time_example_after")
    assert "∧ 0 ≤ T ∧ t < T ∧" in before and "∧ 0 ≤ T ∧ T < t ∧" in after
    for s in (before, after):
        assert "JumpData 0 2 0 1 2 1 (6 / 5) (jump 2 1 0)" in s and "PyAccepted 0 2 lam (jump 2 1 0) 3" in s
