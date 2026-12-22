"""The generated files in research/next-paper/roe-lean agree with their sources. Lean is not run here."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "research/next-paper"


def test_the_lean_file_holds_the_bytes_of_the_problem():
    text = (ROOT / "roe-lean/RoeProblem.lean").read_text()
    table = re.search(r"def bytes : Bytes := unpackAll \[\n(.*?)\]\n", text, re.S)[1]
    rows = [re.fullmatch(r"  \((\d+), 0x([0-9a-f]+)\)", row) for row in table.split(",\n")]
    assert all(len(row[2]) == 2 * int(row[1]) for row in rows)
    raw = (ROOT / "derived-cfl/fixtures/problem.json").read_bytes()
    assert bytes.fromhex("".join(row[2] for row in rows)) == raw
    assert f"bytes.length = {len(raw)} :=" in text


def test_the_generated_files_are_what_the_program_writes():
    """Among them the hashes of the modules that are not in git. In a process of its own, because of the module names."""
    code = ("import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import check\n"
            "print([p.name for p, text in check.generated().items() if p.read_text() != text])")
    done = subprocess.run([sys.executable, "-c", code, str(ROOT / "roe-lean")], capture_output=True, text=True)
    assert (done.returncode, done.stdout) == (0, "[]\n"), done.stderr


def test_the_lower_bound_is_reported_as_conditional():
    """It is open in Lean until all leaves are built. `H` speaks about the checker and nothing else."""
    text = (ROOT / "roe-lean/LowerBound.lean").read_text()
    assert ("theorem lower_of_leaves (H : ∀ k ∈ cases, ∀ C ∈ cellsOf k.mid, Passes k.system C.root) : "
            "p.LowerBound (333 / 400) :=") in text
    first = (ROOT / "roe-lean/RESULTS.md").read_text().split("\n")[0]
    assert "conditional on the leaves" in first and "still open in Lean until all leaves are built" in first
