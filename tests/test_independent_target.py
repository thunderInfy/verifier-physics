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


# The same blind step rerun in the clean-room sandbox (clean/): its target is the first one up to text, and
# Equiv.lean proves the two `target`s are the same proposition.
CLEAN = HERE / "clean"
CLEAN_TARGET = (CLEAN / "target.lean").read_text()
EQUIV = (CLEAN / "Equiv.lean").read_text()


def test_clean_target_is_pasted_verbatim_up_to_the_namespace():
    assert CLEAN_TARGET.count("IndependentTarget") == 2
    renamed = CLEAN_TARGET.replace("IndependentTarget", "CleanTarget")
    assert f"noncomputable section\n\n{renamed}\nend\n" in EQUIV
    assert f"noncomputable section\n\n{TARGET}\nend\n" in EQUIV
    assert EQUIV.startswith("import Mathlib\n") and EQUIV.count("def target : Prop") == 2


def test_clean_target_matches_its_manifest():
    import hashlib
    man = json.loads((CLEAN / "manifest.json").read_text())
    assert man["engine"] == "codex" and man["model"] and man["effort"]
    assert man["save_as"] == "research/next-paper/independent-target/clean/target.lean"
    assert hashlib.sha256(CLEAN_TARGET.encode()).hexdigest() == man["output_sha256"]
    # The clean room got the same two inputs as the first run.
    inputs = {Path(f["path"]).name: f["sha256"] for f in man["files"]}
    for name, sha in inputs.items():
        assert hashlib.sha256((HERE / "codex_inputs" / name).read_bytes()).hexdigest() == sha, name
    assert sorted(inputs) == ["INSTRUCTIONS.md", "paper.tex"]


def test_equiv_has_no_holes():
    for bad in (r"\bsorry\b", r"\badmit\b", r"native_decide", r"^\s*(private\s+)?axiom\s", r"\bsorryAx\b"):
        assert not re.search(bad, EQUIV, re.M), bad
    assert "theorem clean_iff_first : CleanTarget.target ↔ IndependentTarget.target :=" in EQUIV
    assert EQUIV.rstrip().endswith("#print axioms clean_iff_first")


def test_equiv_log_accepted_with_standard_axioms_at_most():
    log = (CLEAN / "equiv.log").read_text()
    assert "error" not in log.lower() and "sorry" not in log.lower() and "warning" not in log.lower()
    assert "[office detach] exit 0" in log
    m = re.search(r"'clean_iff_first' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", log)
    assert m, log
    axioms = {a.strip() for a in (m.group(1) or "").split(",") if a.strip()}
    assert axioms <= {"propext", "Classical.choice", "Quot.sound"}, axioms
