"""The Lean theorems on the L1 rate of the window run towards the shock (research/milestone-burgers/ShockRate.lean) and
their record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, and the Lean text has no shortcut. Lean itself is run by check_shock_rate.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
RECORD = json.loads((DIR / "ShockRate.check.json").read_text())
TEXT = (DIR / "ShockRate.lean").read_text()
MAIN = ("l1Error_eq_l1Dist", "shock_integrable", "shock_rate", "shock_rate_between", "shock_limit", "jump_rate",
        "shock_rate_example")
ACCEPTED = "0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1"


def _script(monkeypatch):
    monkeypatch.syspath_prepend(str(DIR))
    spec = importlib.util.spec_from_file_location("check_shock_rate", DIR / "check_shock_rate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _statement(name: str) -> str:
    return re.search(rf"^theorem {name} .*?:= by$", TEXT, re.M | re.S).group()


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean", "NotebookRuns.lean", "NotebookCfl.lean",
                                      "FanRate.lean", "ShockRate.lean"}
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
    assert {f"BurgersGodunov.{n}" for n in MAIN} <= set(runs["ShockRate.lean"]["axioms"])


def test_every_recorded_theorem_is_printed_by_the_source():
    printed = [f"BurgersGodunov.{n}" for n in re.findall(r"^#print axioms (\S+)$", TEXT, re.M)]
    assert printed == list(RECORD["runs"]["ShockRate.lean"]["axioms"])
    assert all(re.search(rf"^theorem {n.split('.')[1]} ", TEXT, re.M) for n in printed)


def test_the_source_has_no_shortcut():
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", TEXT)


def test_the_rates_assume_only_accepted_steps():
    """The rates have the hypotheses of the grid, the jump and acceptance, no other; the bounds are as stated."""
    s = _statement("shock_rate")
    assert re.findall(r"\((h\w+) :", s) == ["hL", "hR", "hab", "hE", "hdx", "hacc"]
    assert "(hab : b < a) (hE : a ≤ 0 ∨ 0 ≤ b)" in s and ACCEPTED in s
    assert "(a - b) * √(max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx)" in s
    s = _statement("shock_rate_between")
    assert re.findall(r"\((h\w+) :", s) == ["hL", "hR", "hab", "hE", "hdx", "hacc", "h1", "h2"]
    assert ACCEPTED in s and "(a - b) * (√(max |a| |b| * t * dx) + dx)" in s
    s = _statement("jump_rate")
    assert re.findall(r"\((h\w+) :", s) == ["hL", "hR", "hab", "hE", "hdx", "hacc"]
    assert "(hab : a ≠ b) (hE : a ≤ 0 ∨ 0 ≤ b)" in s and ACCEPTED in s
    assert "|a - b| * √(max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx)" in s


def test_the_exact_solutions_are_the_stated_ones():
    assert "def shock (a b t x : ℝ) : ℝ := if x ≤ (a + b) / 2 * t then a else b\n" in TEXT
    assert "def jumpSolution (a b t : ℝ) : ℝ → ℝ := if a < b then fan a b t else shock a b t\n" in TEXT


def test_the_mesh_width_comes_before_the_grid():
    """In the limit D0 is chosen before the cell width, the window, the ratios and the number of steps."""
    s = _statement("shock_limit")
    order = [s.index(q) for q in ("∃ D0 > 0,", "∀ dx,", "∀ L j R : ℤ", "∀ (lam : ℕ → ℝ) (n : ℕ)")]
    assert order == sorted(order)
