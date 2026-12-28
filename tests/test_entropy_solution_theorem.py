"""The Lean theorems that the fan and the shock are entropy solutions (research/milestone-burgers/EntropySolution.lean)
and their record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, the Lean text has no shortcut, and the definitions and the main statements read as claimed. Lean itself
is run by check_entropy_solution.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
RECORD = json.loads((DIR / "EntropySolution.check.json").read_text())
TEXT = (DIR / "EntropySolution.lean").read_text()
FIELDS = """  measurable : Measurable (Function.uncurry u)
  measurable_init : Measurable u0
  bounded : ∃ C, (∀ t x, |u t x| ≤ C) ∧ ∀ x, |u0 x| ≤ C
"""
INITIAL = "  initial : ∀ r : ℝ, Tendsto (fun t => ∫ x in (-r)..r, |u t x - u0 x|) (𝓝[>] 0) (𝓝 0)\n\n"


def _script(monkeypatch):
    monkeypatch.syspath_prepend(str(DIR))
    spec = importlib.util.spec_from_file_location("check_entropy_solution", DIR / "check_entropy_solution.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _statement(name: str) -> str:
    """The statement, on one line, without the name."""
    s = re.search(rf"^theorem {re.escape(name)} (.*?) := by$", TEXT, re.M | re.S).group(1)
    return re.sub(r"\s+", " ", s)


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean", "NotebookRuns.lean", "NotebookCfl.lean",
                                      "FanRate.lean", "ShockRate.lean", "EntropySolution.lean"}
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


def test_every_recorded_theorem_is_printed_by_the_source():
    printed = [f"BurgersGodunov.{n}" for n in re.findall(r"^#print axioms (\S+)$", TEXT, re.M)]
    assert printed == list(RECORD["runs"]["EntropySolution.lean"]["axioms"])
    assert all(re.search(rf"^theorem {re.escape(n.split('.', 1)[1])} ", TEXT, re.M) for n in printed)


def test_the_source_has_no_shortcut():
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", TEXT)


def test_the_definitions_are_the_stated_ones():
    """Every k, every C^1 compactly supported test function >= 0, the initial term, and the L1 initial data."""
    assert "structure IsTest (φ : ℝ × ℝ → ℝ) : Prop where\n  smooth : ContDiff ℝ 1 φ\n  compact : HasCompactSupport φ\n" in TEXT
    assert "def dT (φ : ℝ × ℝ → ℝ) (t x : ℝ) : ℝ := deriv (fun s => φ (s, x)) t\n" in TEXT
    assert "def dX (φ : ℝ × ℝ → ℝ) (t x : ℝ) : ℝ := deriv (fun y => φ (t, y)) x\n" in TEXT
    assert ("structure IsEntropySolution (u : ℝ → ℝ → ℝ) (u0 : ℝ → ℝ) : Prop where\n" + FIELDS + """\
  entropy : ∀ (k : ℝ) (φ : ℝ × ℝ → ℝ), IsTest φ → (∀ p, 0 ≤ φ p) →
    0 ≤ (∫ t in Ioi (0 : ℝ), ∫ x, (|u t x - k| * dT φ t x +
      Real.sign (u t x - k) * (u t x ^ 2 / 2 - k ^ 2 / 2) * dX φ t x)) + ∫ x, |u0 x - k| * φ (0, x)
""" + INITIAL) in TEXT
    assert ("structure IsWeakSolution (u : ℝ → ℝ → ℝ) (u0 : ℝ → ℝ) : Prop where\n" + FIELDS + """\
  weak : ∀ φ : ℝ × ℝ → ℝ, IsTest φ →
    (∫ t in Ioi (0 : ℝ), ∫ x, (u t x * dT φ t x + u t x ^ 2 / 2 * dX φ t x)) + ∫ x, u0 x * φ (0, x) = 0
""" + INITIAL) in TEXT


def test_the_main_statements_have_no_hidden_hypothesis():
    """All real a and b for the solution from one jump; only a < b for the expansion shock."""
    for kind in ("Entropy", "Weak"):
        assert _statement(f"jumpSolution_is{kind}Solution") == (
            f"(a b : ℝ) : Is{kind}Solution (jumpSolution a b) (fun x => if x ≤ 0 then a else b)")
        assert _statement(f"jumpSolution_shift_is{kind}Solution") == (
            f"(a b x0 : ℝ) : Is{kind}Solution (fun t x => jumpSolution a b t (x - x0)) "
            "(fun x => if x ≤ x0 then a else b)")
    assert _statement("expansion_shock_not_entropy") == (
        "{a b : ℝ} (hab : a < b) : IsWeakSolution (shock a b) (fun x => if x ≤ 0 then a else b) ∧ "
        "¬ IsEntropySolution (shock a b) (fun x => if x ≤ 0 then a else b)")


def test_uniqueness_is_not_claimed():
    head = re.search(r"/-!\n# .*?-/", TEXT, re.S).group()
    assert "Not covered: uniqueness" in re.sub(r"\s+", " ", head)
