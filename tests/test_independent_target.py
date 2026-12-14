"""The flagship theorem against an independently written target (research/next-paper/independent-target).

Static checks only (no Lean): the target in RusanovFlagship.lean is the blind session's text verbatim, the file
imports the generated u7 gluing file whose record is the accepted `u7_monotone3`, it proves the target without
sorry or new axioms, and the logged Lean run accepted it with the standard axioms only."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "research" / "next-paper" / "independent-target"
FLAGSHIP = (HERE / "RusanovFlagship.lean").read_text()
TARGET = (HERE / "codex_target.lean").read_text()


def test_target_is_pasted_verbatim():
    assert f"noncomputable section\n\n{TARGET}\nend\n" in FLAGSHIP
    assert FLAGSHIP.count("def target : Prop") == 1


def test_target_is_written_with_abs_and_max_not_the_generator_form():
    assert "Real.sqrt" not in TARGET and "MonotoneOn3" not in TARGET
    assert "max |p| |q|" in TARGET and "lam * |a| ≤ c" in TARGET


def test_imports_the_recorded_u7_gluing_file():
    assert FLAGSHIP.startswith("import Generated.U7Gluing\n")
    sha = re.search(r"^SHA=([0-9a-f]{20})$", (HERE / "run.sh").read_text(), re.M).group(1)
    rec = json.loads((ROOT / "benchmark" / "sign_cover" / "lean_gluing_results.json").read_text())["theorems"][sha]
    assert rec["unit"] == "schemes/burgers-rusanov.json" and rec["name"] == "u7_monotone3"
    assert rec["status"] == "accepted"


def test_bridge_has_no_holes():
    for bad in (r"\bsorry\b", r"\badmit\b", r"native_decide", r"^\s*(private\s+)?axiom\s", r"\bsorryAx\b"):
        assert not re.search(bad, FLAGSHIP, re.M), bad
    assert "theorem flagship_independent : IndependentTarget.target := by" in FLAGSHIP
    assert FLAGSHIP.rstrip().endswith("#print axioms flagship_independent")


def test_logged_run_accepted_with_standard_axioms():
    log = (HERE / "run.log").read_text()
    assert "'flagship_independent' depends on axioms: [propext, Classical.choice, Quot.sound]" in log
    assert "RusanovFlagship.lean accepted in" in log and "error" not in log.lower()
