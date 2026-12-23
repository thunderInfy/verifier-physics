"""The Lean theorems on the L1 rate of the window run towards the rarefaction fan
(research/milestone-burgers/FanRate.lean) and their record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, and the Lean text has no shortcut. Lean itself is run by check_fan_rate.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
RECORD = json.loads((DIR / "FanRate.check.json").read_text())
TEXT = (DIR / "FanRate.lean").read_text()
MAIN = ("right_energy_step", "fan_rate", "fan_rate_between", "fan_limit", "fan_rate_example")


def _script(monkeypatch):
    monkeypatch.syspath_prepend(str(DIR))
    spec = importlib.util.spec_from_file_location("check_fan_rate", DIR / "check_fan_rate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _statement(name: str) -> str:
    return re.search(rf"^theorem {name} .*?:= by$", TEXT, re.M | re.S).group()


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean", "NotebookRuns.lean", "FanRate.lean"}
    assert RECORD["sources"] == {n: _sha(DIR / n) for n in RECORD["sources"]}
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == _sha(ROOT / "lean/lake-manifest.json")


def test_the_axioms_are_the_recorded_ones_and_standard(monkeypatch):
    runs = RECORD["runs"]
    assert {n: r["axioms"] for n, r in runs.items()} == _script(monkeypatch).AXIOMS
    assert all(r["exit"] == 0 for r in runs.values())
    for axioms in (a for r in runs.values() for a in r["axioms"].values()):
        assert set(axioms.strip("[]").split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
    assert {f"BurgersGodunov.{n}" for n in MAIN} <= set(runs["FanRate.lean"]["axioms"])


def test_every_recorded_theorem_is_printed_by_the_source():
    printed = [f"BurgersGodunov.{n}" for n in re.findall(r"^#print axioms (\S+)$", TEXT, re.M)]
    assert printed == list(RECORD["runs"]["FanRate.lean"]["axioms"])
    assert all(re.search(rf"^theorem {n.split('.')[1]} ", TEXT, re.M) for n in printed)


def test_the_source_has_no_shortcut():
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", TEXT)


def test_the_rate_assumes_only_accepted_steps():
    """Theorem 1 has the hypotheses of the grid, the jump and acceptance, and no other; the bound is the stated one."""
    s = _statement("fan_rate")
    assert re.findall(r"\((h\w+) :", s) == ["hL", "hR", "hab", "hdx", "hacc"]
    assert "0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1" in s
    assert "(b - a) * √(max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx)" in s


def test_the_mesh_width_comes_before_the_grid():
    """In the limit D0 is chosen before the cell width, the window, the ratios and the number of steps."""
    s = _statement("fan_limit")
    order = [s.index(q) for q in ("∃ D0 > 0,", "∀ dx,", "∀ L j R : ℤ", "∀ (lam : ℕ → ℝ) (n : ℕ)")]
    assert order == sorted(order)
