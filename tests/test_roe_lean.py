"""The generated files in research/next-paper/roe-lean agree with their sources. Lean is not run here."""
import json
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


def test_the_lower_bound_has_no_hypothesis():
    """The statements in the module that `check.py build` compiles last. That Lean accepts it is recorded in runs.json."""
    text = (ROOT / "roe-lean/Lower.lean").read_text()
    assert "\ntheorem lower : p.LowerBound (333 / 400) := lower_of_used_leaves all_pass\n" in text
    assert ("\ntheorem result : ∃ p, readProblem bytes = some p ∧ p.LowerBound (333 / 400) ∧ p.FailingCase (442853 / 500000) :=\n"
            "  ⟨p, reads, lower, failing⟩\n") in text
    assert not re.search(r"^(variable|axiom)\b", text, re.M)
    first = (ROOT / "roe-lean/RESULTS.md").read_text().split("\n")[0]
    assert "333/400" in first and "conditional" not in first and "still open" not in first


def test_the_record_of_the_build_belongs_to_these_files():
    """`check.py confirm` compared the built modules with cells.sha256. Its counts are those of the certificate."""
    runs = json.loads((ROOT / "roe-lean/runs.json").read_text())
    cells = [line.split()[1].removesuffix(".lean") for line in (ROOT / "roe-lean/cells.sha256").read_text().splitlines()]
    assert set(cells) | {"LowerBound", "Failing", "Lower"} <= runs["build"].keys() and not runs["rejected"]
    assert all(r["exit"] == 0 for r in runs["build"].values())
    done = runs["confirm"]
    assert done["ok"] and len(done["cases"]) == 20 and sum(c["cells"] for c in done["cases"].values()) == 120
    assert sum(done["leaves"].values()) + done["crossed"] == done["certificate"] == 3905
    assert done["output"].count("depends on axioms: [propext, Classical.choice, Quot.sound]") == 2


def test_no_module_skips_a_proof():
    """Also the generated ones that are not in git."""
    code = ("import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import check\n"
            "print([n for n, text in check.modules().items() if check.FORBIDDEN.search(text)], len(check.modules()))")
    done = subprocess.run([sys.executable, "-c", code, str(ROOT / "roe-lean")], capture_output=True, text=True)
    assert (done.returncode, done.stdout) == (0, "[] 141\n"), done.stderr
