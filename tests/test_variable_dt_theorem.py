"""The Lean theorems behind the variable-time-step note (research/milestone-burgers/VariableDt.lean) and their record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, and the Lean text has no shortcut. Lean itself is run by check_variable_dt.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
RECORD = json.loads((DIR / "VariableDt.check.json").read_text())
MAIN = ("weighted_step_le", "weighted_run_le", "summable_weighted_step", "summable_weighted_run", "cfl45", "cfl45_cells")


def _script():
    spec = importlib.util.spec_from_file_location("check_variable_dt", DIR / "check_variable_dt.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean"}
    assert RECORD["sources"] == {n: _sha(DIR / n) for n in RECORD["sources"]}
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == _sha(ROOT / "lean/lake-manifest.json")


def test_the_axioms_are_the_recorded_ones_and_standard():
    runs = RECORD["runs"]
    assert {n: r["axioms"] for n, r in runs.items()} == _script().AXIOMS
    assert all(r["exit"] == 0 for r in runs.values())
    for axioms in (a for r in runs.values() for a in r["axioms"].values()):
        assert set(axioms.strip("[]").split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
    assert {f"BurgersGodunov.{n}" for n in MAIN} <= set(runs["VariableDt.lean"]["axioms"])


def test_every_recorded_theorem_is_printed_by_the_source():
    text = (DIR / "VariableDt.lean").read_text()
    printed = [f"BurgersGodunov.{n}" for n in re.findall(r"^#print axioms (\S+)$", text, re.M)]
    assert printed == list(RECORD["runs"]["VariableDt.lean"]["axioms"])
    assert all(re.search(rf"^theorem {n.split('.')[1]} ", text, re.M) for n in printed)


def test_the_source_has_no_shortcut():
    text = (DIR / "VariableDt.lean").read_text()
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", text)
