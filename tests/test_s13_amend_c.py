"""s13: AMENDMENT C, the contract rule that replaces rule (b) of the 2026-12-05 AMENDMENT
(benchmark/ARTIFACT_PREREG.md, the last bullet).

Checks that the line appears once, directly after the PIN 13.2 population line (only later dated lines, such as
AMENDMENT D, may follow it) in section 13; that it is the
text of the brief (sha256, its newline included); that the file before it is byte-identical to main's file at MAINC;
and that the commit that added it added only this line.

The line commit is a work-branch commit whose id changes when the branch is rebased, so it is found from the history
(git log), never written down. Earlier versions are read with `git show`.
"""

import hashlib
import subprocess
from pathlib import Path

import pytest

from conftest import show_on_history

ROOT = Path(__file__).resolve().parents[1]
PREREG_REL = "benchmark/ARTIFACT_PREREG.md"
PREREG = ROOT / PREREG_REL

MAINC = "d95bdf4"

C_START = (
    "- 2026-12-05 AMENDMENT C (replaces contract rule (b) of the AMENDMENT above; written after the harvest Step 0 "
    "gate fired and before any harvested map was probed): "
)
# sha256 of the line as given in the brief, its newline included.
C_SHA256 = "13354a4267f2b0847e385a7611d07e1aef067ecbc0ffd3fb379fa18ae919c0fc"
PIN_POP_START = "- 2026-12-05 PIN 13.2 round-3 population "


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def _lines():
    """The file and its lines, cut after the AMENDMENT C line: later dated lines (AMENDMENT D, checked by
    tests/test_s13_amend_d.py) may follow it, and these tests judge only what comes up to it."""
    data = PREREG.read_bytes()
    assert data.endswith(b"\n")
    lines = data.decode("utf-8").split("\n")[:-1]
    c = [i for i, l in enumerate(lines) if l.startswith(C_START)]
    assert len(c) == 1
    lines = lines[: c[0] + 1]
    cut = "".join(l + "\n" for l in lines).encode("utf-8")
    assert data.startswith(cut)
    return cut, lines


def _line_commit():
    """The commit that added the line (the oldest commit changing the number of its occurrences)."""
    out = _git("log", "--format=%H", "-S", C_START, "--", PREREG_REL)
    assert out.returncode == 0, out.stderr.decode()
    commits = out.stdout.decode().split()
    if not commits:
        if _git("rev-parse", "--is-shallow-repository").stdout.decode().strip() == "true":
            pytest.skip("the commit that added AMENDMENT C is not in this shallow clone")
        pytest.fail("no commit on HEAD's history added the AMENDMENT C line")
    return commits[-1]


def test_line_once_and_last():
    _, lines = _lines()
    assert sum(l.startswith(C_START) for l in lines) == 1
    assert lines[-1].startswith(C_START)
    assert lines[-2].startswith(PIN_POP_START)
    headings = [l for l in lines if l.startswith("## ")]
    assert headings[-1].startswith("## 13. ")


def test_line_text():
    _, lines = _lines()
    c = lines[-1]
    assert hashlib.sha256((c + "\n").encode("utf-8")).hexdigest() == C_SHA256
    for part in (
        "Rule (b) and AMBIGUOUS-CONTRACT are withdrawn.",
        "the default contract is STATE",
        "so rule C changes no verdict",
        "carries the flag INCREMENT-ONLY",
        "is never reported as a CANDIDATE defect, is counted in neither part of the 13.8 numerator",
        "0 verdict changes against run 2c, and exactly 4 INCREMENT-ONLY flags",
        "there is no further amendment in round 3: the round stops",
    ):
        assert part in c


def test_file_before_line_is_mainc():
    data, lines = _lines()
    tail = (lines[-1] + "\n").encode("utf-8")
    assert data.endswith(tail)
    before = data[: len(data) - len(tail)]
    assert before == show_on_history(MAINC, PREREG_REL)
    # the line commit appended exactly this line
    commit = _line_commit()
    assert show_on_history(commit + "^", PREREG_REL) == before
    assert show_on_history(commit, PREREG_REL) == data
