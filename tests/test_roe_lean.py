"""The bytes in research/next-paper/roe-lean/RoeProblem.lean are problem.json on disk. Lean is not run here."""
import re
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
