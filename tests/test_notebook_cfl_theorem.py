"""The Lean theorems on the CFL bound of Burgers runs from one jump under an idealised step control
(research/milestone-burgers/NotebookCfl.lean) and their record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, and the Lean text has no shortcut. Lean itself is run by check_notebook_cfl.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
RECORD = json.loads((DIR / "NotebookCfl.check.json").read_text())
TEXT = (DIR / "NotebookCfl.lean").read_text()
MAIN = ("shock_cfl", "upwind_tail", "rarefaction_cfl", "rarefaction_cfl_mirror", "rarefaction_cfl_fine", "shock_window",
        "rarefaction_window", "rarefaction_window_mirror", "rarefaction_window_fine", "rarefaction_cfl_fine_false",
        "control_const", "shock_example", "rarefaction_fine_example")


def _script(monkeypatch):
    monkeypatch.syspath_prepend(str(DIR))
    spec = importlib.util.spec_from_file_location("check_notebook_cfl", DIR / "check_notebook_cfl.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean", "NotebookRuns.lean", "NotebookCfl.lean"}
    assert RECORD["sources"] == {n: _sha(DIR / n) for n in RECORD["sources"]}
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == _sha(ROOT / "lean/lake-manifest.json")


def test_the_axioms_are_the_recorded_ones_and_standard(monkeypatch):
    runs = RECORD["runs"]
    assert {n: r["axioms"] for n, r in runs.items()} == _script(monkeypatch).AXIOMS
    assert all(r["exit"] == 0 for r in runs.values())
    for axioms in (a for r in runs.values() for a in r["axioms"].values()):
        assert set(axioms.strip("[]").split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
    assert {f"BurgersGodunov.{n}" for n in MAIN} <= set(runs["NotebookCfl.lean"]["axioms"])


def test_every_recorded_theorem_is_printed_by_the_source():
    printed = [f"BurgersGodunov.{n}" for n in re.findall(r"^#print axioms (\S+)$", TEXT, re.M)]
    assert printed == list(RECORD["runs"]["NotebookCfl.lean"]["axioms"])
    assert all(re.search(rf"^theorem {n.split('.')[1]} ", TEXT, re.M) for n in printed)


def test_the_source_has_no_shortcut():
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", TEXT)


def test_the_grid_bound_comes_before_the_grid():
    """In the two fine-grid theorems D0 is chosen before the cell width, the window, the steps and their number."""
    for name in ("rarefaction_cfl_fine", "rarefaction_window_fine"):
        statement = re.search(rf"^theorem {name} .*?:=$|^theorem {name} .*?:= by$", TEXT, re.M | re.S).group()
        order = [statement.index(s) for s in ("∃ D0 > 0,", "∀ dx : ℝ", "∀ L j R : ℤ", "∀ (lam : ℕ → ℝ) (n : ℕ)")]
        assert order == sorted(order)
