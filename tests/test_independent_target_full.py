"""Both parts of the Rusanov proposition against a clean-room target (research/next-paper/independent-target/full).

Static checks only (no Lean; CI does not run it): the target is the clean room's output (its sha256 is the
manifest's), RusanovFull.lean pastes it byte for byte, imports the two generated modules whose records were
accepted, proves `target_i` and `target_ii` without sorry or new axioms, and the logged Lean run accepted both with
the standard axioms only."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT / "research" / "next-paper" / "independent-target"
HERE = TOP / "full"
FULL = (HERE / "RusanovFull.lean").read_text()
TARGET = (HERE / "target.lean").read_text()
MANIFEST = json.loads((HERE / "target.lean.clean.json").read_text())
LOG = (HERE / "run.log").read_text()
HOLES = (r"\bsorry\b", r"\badmit\b", r"native_decide", r"^\s*(private\s+)?axiom\s", r"\bsorryAx\b")
STD = "[propext, Classical.choice, Quot.sound]"


def test_target_is_the_clean_room_output():
    assert hashlib.sha256(TARGET.encode()).hexdigest() == MANIFEST["output_sha256"]
    assert MANIFEST["output_sha256"].startswith("80420e32") and MANIFEST["output_sha256"].endswith("c57a66")
    assert MANIFEST["engine"] == "codex" and MANIFEST["model"] == "gpt-6.3-astra" and MANIFEST["effort"] == "high"
    assert MANIFEST["save_as"] == "research/next-paper/independent-target/full/target.lean"
    assert MANIFEST["session_ok"] is True and MANIFEST["tool_calls"] == 3
    assert MANIFEST["tool_calls_naming_outside_paths"] == 0


def test_manifest_is_redacted():
    assert MANIFEST["owner"] == "[redacted]"
    assert all(f["from"].startswith("[redacted]/") for f in MANIFEST["files"])
    assert "/home/" not in json.dumps(MANIFEST) and "argv" not in MANIFEST


def test_clean_room_inputs_are_committed():
    inputs = {Path(f["path"]).name: f["sha256"] for f in MANIFEST["files"]}
    assert sorted(inputs) == ["INSTRUCTIONS.md", "paper.tex"]
    # INSTRUCTIONS.md is new (both parts); paper.tex is the W9 excerpt, reused from ../codex_inputs/.
    assert hashlib.sha256((HERE / "codex_inputs" / "INSTRUCTIONS.md").read_bytes()).hexdigest() == inputs[
        "INSTRUCTIONS.md"]
    assert hashlib.sha256((TOP / "codex_inputs" / "paper.tex").read_bytes()).hexdigest() == inputs["paper.tex"]
    assert not (HERE / "codex_inputs" / "paper.tex").exists()
    # the README quotes the instructions verbatim
    assert (HERE / "codex_inputs" / "INSTRUCTIONS.md").read_text() in (HERE / "README.md").read_text()


def test_audit():
    audit = (HERE / "audit.txt").read_text()
    assert audit.startswith("Clean-room audit for w1380: 3 tool calls; 0 touch a path outside /work, 0 use the "
                            "network, 0 use the sandbox's private /tmp.\n")
    for call in ("cat INSTRUCTIONS.md", "cat paper.tex", "cat > /work/target.lean <<'EOF'"):
        assert call in audit
    assert "/home/" not in audit


def test_target_is_pasted_verbatim():
    assert f"noncomputable section\n\n{TARGET}\nend\n" in FULL
    assert FULL.count("def target_i : Prop") == 1 and FULL.count("def target_ii : Prop") == 1


def test_target_states_both_parts_by_hand():
    assert "Real.sqrt" not in TARGET and "MonotoneOn" not in TARGET
    assert "max |p| |q|" in TARGET
    assert "∀ c : ℝ, 0 < c → c ≤ 1 / 3 →" in TARGET and "∀ c : ℝ, 0 < c → c > 1 / 3 →" in TARGET
    assert TARGET.count("∀ lam : ℝ, 0 < lam →") == 2 and "∃ u v : ℝ × ℝ × ℝ," in TARGET


def test_imports_the_recorded_generated_modules():
    assert FULL.startswith("import Generated.U7Gluing\nimport Generated.RusanovSharp\n")
    run = (HERE / "run.sh").read_text()
    sha = re.search(r"^SHA=([0-9a-f]{20})$", run, re.M).group(1)
    rec = json.loads((ROOT / "benchmark" / "sign_cover" / "lean_gluing_results.json").read_text())["theorems"][sha]
    assert rec["unit"] == "schemes/burgers-rusanov.json" and rec["name"] == "u7_monotone3"
    assert rec["status"] == "accepted"
    sharp = json.loads((ROOT / "parametric" / "burgers-rusanov-monotone-sharp.record.json").read_text())
    assert [t["name"] for t in sharp["theorems"]] == ["s0_monotonicity_sharp", "s0_monotonicity_sharp_sqrt"]
    assert all(t["lean"]["accepted"] for t in sharp["theorems"])
    assert re.search(r"^SHARP_SHA=[0-9a-f]{64}$", run, re.M)


def test_proofs_use_the_generated_theorems_and_have_no_holes():
    for bad in HOLES:
        assert not re.search(bad, FULL, re.M), bad
    assert "theorem full_i : IndependentTargetFull.target_i := by" in FULL
    assert "theorem full_ii : IndependentTargetFull.target_ii := by" in FULL
    i = FULL.index("theorem full_i :")
    ii = FULL.index("theorem full_ii :")
    assert "u7_monotone3" in FULL[i:ii] and "s0_monotonicity_sharp" in FULL[ii:]
    assert FULL.rstrip().endswith("#print axioms full_i\n#print axioms full_ii")


def test_logged_run_accepted_both_with_standard_axioms():
    assert f"'full_i' depends on axioms: {STD}" in LOG
    assert f"'full_ii' depends on axioms: {STD}" in LOG
    assert f"'u7_monotone3' depends on axioms: {STD}" in LOG
    assert f"'s0_monotonicity_sharp' depends on axioms: {STD}" in LOG
    assert "RusanovFull.lean accepted in" in LOG and "[office detach] exit 0" in LOG
    assert "error" not in LOG.lower() and "sorry" not in LOG.lower()
    # every axiom line in the log is the standard three
    for m in re.finditer(r"depends on axioms: (\[[^\]]*\])", LOG):
        assert m.group(1) == STD, m.group(0)
