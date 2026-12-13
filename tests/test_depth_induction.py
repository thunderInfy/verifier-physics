"""The standalone depth-induction Lean files (research/next-paper/depth-induction/): they are what assemble.py writes
from the specs, their one-step part is the accepted one-step source byte for byte, and (with a Lean build) they check
with only the standard axioms. Nothing here reads or changes the stores."""
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from physverify import lean_backend

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research" / "next-paper" / "depth-induction"
STANDARD = {"propext", "Classical.choice", "Quot.sound"}


def _assemble():
    spec = importlib.util.spec_from_file_location("depth_assemble", DIR / "assemble.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_files_are_what_assemble_writes():
    stale = [str(p) for p, t in _assemble().build().items() if p.read_text() != t]
    assert not stale, f"rerun assemble.py write: {stale}"


def test_closed_files_start_with_the_accepted_one_step_source():
    asm = _assemble()
    from tools import sign_cover as sc
    rec = json.loads((ROOT / "benchmark/sign_cover/lean_depth_results.json").read_text())["theorems"]
    for tag in asm.COMMITTED:
        u = asm.unit_texts(tag, dict(asm.UNITS)[tag])
        src = sc.source(u["ob"])
        assert (DIR / f"closed_{tag}.lean").read_text().startswith(src)
        hit = rec[sc.sha(src)]
        assert hit["status"] == "accepted" and hit["name"] == f"{tag}_positive_depth"


def test_claim_premises_are_the_orbit_ones():
    """The CFL premise is on the orbit at every cell of the steps before n, and nothing is assumed at step n."""
    text = (DIR / "DepthInduction.lean").read_text()
    for tag, _ in _assemble().UNITS:
        for kind in ("any_momentum", "all_n"):
            m = re.search(rf"theorem {tag}_positive_depth_{kind}_of_step\n    \(step : (.*)\) :\n    (.*) := by", text)
            assert m, (tag, kind)
            claim = m.group(2)
            assert claim.startswith("∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → ")
            assert claim.endswith("∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10))"
                                  " → ∀ i, 0 < h n i")
            assert claim.count("(∀ n i, m (n + 1) i =") == (kind == "all_n")


needs_lean = pytest.mark.skipif(
    shutil.which("lake") is None and not (Path.home() / ".elan/bin/lake").exists()
    or not (lean_backend.LEAN_DIR / ".lake/packages/mathlib").is_dir(),
    reason="no Lean toolchain / Mathlib build")


@needs_lean
@pytest.mark.lean
@pytest.mark.parametrize("name,theorems", [
    ("DepthInduction.lean", ()),
    ("closed_d0.lean", ("d0_positive_depth_any_momentum", "d0_positive_depth_all_n")),
    ("closed_d1.lean", ("d1_positive_depth_any_momentum", "d1_positive_depth_all_n"))])
def test_lean_checks(name, theorems):
    r = subprocess.run(["lake", "env", "lean", str(DIR / name)], cwd=lean_backend.LEAN_DIR, env=lean_backend._env(),
                       capture_output=True, text=True, timeout=1800)
    log = r.stdout + r.stderr
    assert r.returncode == 0 and "error" not in log, log[-3000:]
    for t in theorems:
        assert lean_backend._axioms(f"DepthInduction.{t}", log) == STANDARD, log[-3000:]
