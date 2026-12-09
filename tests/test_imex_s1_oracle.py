"""benchmark/imex_s1/expected_oracle.py: never imported by physverify, and its output carries the key values that
the IMEX stage-1 ladder prereg entry states."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORACLE = ROOT / "benchmark" / "imex_s1" / "expected_oracle.py"
ENTRY = ROOT / "benchmark" / "prereg" / "20261209T084957Z-prereg-imex-s1-ladder.md"

# Each string appears verbatim both in the entry and in the oracle's output.
KEY_VALUES = [
    "1, 1, 2, 4, 9, 20", "2, 4, 14, 52",                                  # tree counts
    "0.0073593", "1.2084966", "-0.6443631", "0.0517941", "0.0068567",     # SD2, SD3
    "5/18", "5/36", "1/18", "1/36",                                       # N5: R2 order-4 trees
    "-81/64",                                                             # N1: E(9)
    "m reducible (rational root -2, 2)", "-39/100",                       # N7
    "(Sturm count 0)", "(Sturm count 2)", "degree 5 > 3", "179/32",
    "97/200", "4/201", "67/400", "5897",                                  # M1, M2, M3
    "0 -> -1/4", "-1/16, 1/16, 25/8, 99/50, 1", "[-6, -5]", "7/8",         # M4 and its search
    "candidate 201", "candidates tried: 320", "pole-only: 4",
    "-1/100, 1",                                                          # M4b
    "-0.0128872", "-0.0064436",                                           # M7
    "7/400", "3/200",                                                     # M9
    "4/2305843009213693953", "1/4611686018427387904",                     # M11
    "768614336404564651/4611686018427387904",
    "5316911983139663496226914259548766193/191408831393027885698148216680369618944",
    "-49/51", "97/103", "103/1200",                                       # C1, C2
    "25003", "563", "2560000",                                            # C4 unreduced
]


def test_physverify_never_imports_the_oracle():
    for p in (ROOT / "physverify").rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        assert "expected_oracle" not in text and "imex_s1" not in text, p


def test_oracle_imports_nothing_from_physverify():
    src = ORACLE.read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+physverify", src, re.M)
    assert src.splitlines()[0].startswith('"""Derivation of the expected values of the IMEX stage-1 ladder prereg'
                                          ' entry. Never imported by physverify or by the run.')


def test_oracle_reproduces_the_entry_values():
    out = subprocess.run([sys.executable, str(ORACLE)], capture_output=True, text=True, check=True,
                         cwd=ROOT, timeout=600).stdout
    entry = ENTRY.read_text(encoding="utf-8")
    missing_out = [k for k in KEY_VALUES if k not in out]
    missing_entry = [k for k in KEY_VALUES if k not in entry]
    assert not missing_out, missing_out
    assert not missing_entry, missing_entry
    # the reduced reading is the rule, and only C4 differs between the readings
    assert "tables with a nonconstant gcd(P, Q): C4\n" in out
    assert "tables whose stability verdicts differ between the readings: C4\n" in out
    assert "only C4 differs between the readings" in entry
