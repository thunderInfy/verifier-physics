"""The implicit-Krawczyk ladder prereg entry and its oracle (benchmark/ikraw/): physverify never imports the oracle,
the oracle imports nothing from physverify, a rerun reproduces ORACLE_OUT.txt verbatim with no mismatch, every value
the oracle checks appears in the entry's row of the same ID, and the prereg index (benchmark/prereg/index.py) lists the entry."""
import re
import subprocess
import sys
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
IKRAW = ROOT / "benchmark" / "ikraw"
ORACLE = IKRAW / "expected_oracle.py"
OUT = IKRAW / "ORACLE_OUT.txt"
ENTRY = ROOT / "benchmark" / "prereg" / "20261209T112416Z-prereg-ikraw-ladder.md"
ROW = re.compile(r"^  ([NMCP]\d+[a-z]?) ")
CHECK = re.compile(r"^  CHECK (\S+) (.*?) := (.*)$")
FACT = re.compile(r"^  CHECK (\S+) (.*): (yes|no)$")


def _rows():
    rows = {}
    for line in ENTRY.read_text(encoding="utf-8").split("\n"):
        m = ROW.match(line)
        if m:
            assert m[1] not in rows, f"row {m[1]} twice"
            rows[m[1]] = line
    return rows


def test_physverify_never_imports_benchmark_ikraw():
    for p in (ROOT / "physverify").rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        assert "ikraw" not in text and "jac_check" not in text, p


def test_oracle_imports_nothing_from_physverify():
    for p in (ORACLE, IKRAW / "jac_check.py"):
        assert not re.search(r"^\s*(import|from)\s+(physverify|\.)", p.read_text(encoding="utf-8"), re.M), p


def test_oracle_rerun_matches_the_committed_output():
    run = subprocess.run([sys.executable, "-I", str(ORACLE)], capture_output=True, text=True, cwd=ROOT, timeout=600)
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    assert run.stdout == OUT.read_text(encoding="utf-8")
    assert "MISMATCH" not in run.stdout
    assert re.search(r"^checks: \d+, mismatches: 0$", run.stdout, re.M)


def test_every_checked_value_appears_in_its_row_of_the_entry():
    rows = _rows()
    out = OUT.read_text(encoding="utf-8").split("\n")
    checks = [CHECK.match(x) for x in out if CHECK.match(x) and not FACT.match(x)]
    facts = [FACT.match(x) for x in out if FACT.match(x)]
    assert len(checks) >= 60 and facts
    for f in facts:
        assert f[3] in ("yes", "no")
    missing = [(m[1], m[2], m[3]) for m in checks if m[1] not in rows or m[3] not in rows[m[1]]]
    assert not missing, missing
    # every row of the entry has an oracle section (N7a-c are checked on their inputs only)
    seen = {m[1] for m in checks} | {f[1] for f in facts}
    assert set(rows) - seen == set(), sorted(set(rows) - seen)


def test_entry_counts_and_index():
    rows = _rows()
    assert len(rows) == 23
    first = ENTRY.read_text(encoding="utf-8").split("\n", 1)[0]
    assert first.startswith("- 2026-12-09 PREREG IKRAW LADDER: ") and "23 rows, 41 claims" in first
    assert f"| `{ENTRY.name}` | {first} |" in prereg_index().render()
