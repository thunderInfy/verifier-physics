"""Statement N for PyClaw's step and acceptance test (research/milestone-burgers/JumpRun.lean) and its record.

Without Lean: the committed record is about the current sources, toolchain and Mathlib pin, holds the axioms the check
script asks for, and the Lean text has no shortcut. The transcribed step is compared with the vendored PyClaw source:
the lines the docstrings name still read as they did. Lean itself is run by check_jump_run.py --write, not in CI.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/milestone-burgers"
VENDOR = ROOT / "physverify/solvers/vendor/clawpack"
RECORD = json.loads((DIR / "JumpRun.check.json").read_text())
TEXT = (DIR / "JumpRun.lean").read_text()


def _script(monkeypatch):
    monkeypatch.syspath_prepend(str(DIR))
    spec = importlib.util.spec_from_file_location("check_jump_run", DIR / "check_jump_run.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _statement(name: str) -> str:
    return re.search(rf"^theorem {name} .*?:= by$", TEXT, re.M | re.S).group()


def test_the_record_is_about_the_current_files():
    assert set(RECORD["sources"]) == {"Godunov.lean", "VariableDt.lean", "NotebookRuns.lean", "NotebookCfl.lean",
                                      "FanRate.lean", "ShockRate.lean", "JumpRun.lean"}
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
    assert "BurgersGodunov.pyclaw_jump_bound" in runs["JumpRun.lean"]["axioms"]


def test_every_recorded_theorem_is_printed_by_the_source():
    printed = [f"BurgersGodunov.{n}" for n in re.findall(r"^#print axioms (\S+)$", TEXT, re.M)]
    assert printed == list(RECORD["runs"]["JumpRun.lean"]["axioms"])
    assert all(re.search(rf"^theorem {re.escape(n.split('.', 1)[1])} ", TEXT, re.M) for n in printed)


def test_the_source_has_no_shortcut():
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern|ofReduceBool)\b", TEXT)


def test_the_bound_is_statement_n():
    s = _statement("pyclaw_jump_bound")
    assert re.findall(r"\((h\w+) :", s) == ["hdx", "hab", "hE", "hLR", "hu", "hL", "hR", "hacc", "hm", "h1", "h2"]
    assert "(hab : a ≠ b)" in s and "(hE : a ≤ 0 ∨ 0 ≤ b)" in s
    assert "(hu : JumpData L R X dx a b x0 u)" in s and "(hacc : PyAccepted L R lam u n)" in s
    assert "|pyRun L R lam u m i - jumpSolution a b t (x - x0)|" in s
    assert s.endswith("|a - b| * (√(max |a| |b| * t * dx) + 3 / 2 * dx) := by")


def test_the_acceptance_lemma_does_not_ask_for_the_signs():
    s = _statement("accepted_of_pyAccepted")
    assert "Monotone u ∨ Antitone u" in s and "0 ≤ b" not in s and "a ≤ 0" not in s


def test_the_transcribed_lines_are_still_in_the_source():
    """The docstrings of JumpRun.lean name these lines; the transcription was read against them."""
    lines = {
        "riemann/burgers_1D_py.py": {
            46: "wave[0,:,:] = q_r - q_l",
            47: "s[0,:] = 0.5 * (q_r[0,:] + q_l[0,:])",
            50: "s_index[0,:] = s[0,:]",
            51: "amdq[0,:] = np.min(s_index,axis=0) * wave[0,0,:]",
            52: "apdq[0,:] = np.max(s_index,axis=0) * wave[0,0,:]",
            56: "transonic = (q_l[0,:] < 0.0) * (q_r[0,:] > 0.0)",
            57: "amdq[0,transonic] = -0.5 * q_l[0,transonic]**2",
            58: "apdq[0,transonic] = 0.5 * q_r[0,transonic]**2",
        },
        "pyclaw/classic/solver.py": {
            338: "LL = self.num_ghost - 1",
            339: "UL = self.num_ghost + grid.num_cells[0] + 1",
            343: "q[m,LL:UL] -= dtdx[LL:UL]*apdq[m,LL-1:UL-1]",
            344: "q[m,LL-1:UL-1] -= dtdx[LL-1:UL-1]*amdq[m,LL-1:UL-1]",
            349: "smax1 = np.max(dtdx[LL:UL]*s[mw,LL-1:UL-1])",
            350: "smax2 = np.max(-dtdx[LL-1:UL-1]*s[mw,LL-1:UL-1])",
            351: "cfl = max(cfl,smax1,smax2)",
        },
    }
    for name, want in lines.items():
        source = (VENDOR / name).read_text().splitlines()
        assert {n: source[n - 1].strip() for n in want} == want, name
