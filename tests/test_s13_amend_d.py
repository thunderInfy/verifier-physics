"""s13: AMENDMENT D, the round-3 adapter rule R2' (benchmark/ARTIFACT_PREREG.md, the last bullet).

Checks that the line appears once, as the last line of the file and the last bullet of section 13, directly after
AMENDMENT C; that it is the approved text (sha256, its newline included); that the file before it is byte-identical
to main's file at MAIND; and that the commit that added it added only this line.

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

MAIND = "233ef6f"

D_START = (
    "- 2026-12-05 AMENDMENT D (round 3 adapters; written after the C gate passed and before any harvested map was "
    "called): "
)
# sha256 of the approved line, its newline included.
D_SHA256 = "e195cadc2c63a9fbbd5874f354586e6017d5c7aa41e02fcc7cb8f4b316a96c8c"
C_START = "- 2026-12-05 AMENDMENT C (replaces contract rule (b) of the AMENDMENT above; "


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def _lines():
    data = PREREG.read_bytes()
    assert data.endswith(b"\n")
    return data, data.decode("utf-8").split("\n")[:-1]


def _line_commit():
    """The commit that added the line (the oldest commit changing the number of its occurrences)."""
    out = _git("log", "--format=%H", "-S", D_START, "--", PREREG_REL)
    assert out.returncode == 0, out.stderr.decode()
    commits = out.stdout.decode().split()
    if not commits:
        if _git("rev-parse", "--is-shallow-repository").stdout.decode().strip() == "true":
            pytest.skip("the commit that added AMENDMENT D is not in this shallow clone")
        pytest.fail("no commit on HEAD's history added the AMENDMENT D line")
    return commits[-1]


def test_line_once_and_last():
    _, lines = _lines()
    assert sum(l.startswith(D_START) for l in lines) == 1
    assert lines[-1].startswith(D_START)
    assert lines[-2].startswith(C_START)
    headings = [l for l in lines if l.startswith("## ")]
    assert headings[-1].startswith("## 13. ")


def test_line_text():
    _, lines = _lines()
    d = lines[-1]
    assert hashlib.sha256((d + "\n").encode("utf-8")).hexdigest() == D_SHA256
    for part in (
        "That rule is superseded here.",
        "Rule R2', applied to every map of the harvest set (242 DIRECT and the 150 of delegate_sample.json)",
        "There is ONE template per (repository, object type)",
        "UNKNOWN 'adapter construction failed: <error>' and is not patched",
        "the manifest's sha256 is recorded in the run commit before the first harvested map is called",
        "labelled 'adapter-mediated'",
        "(195 = run 2c, 0 verdict changes, the same 4 INCREMENT-ONLY flags), else STOP",
        "Timeouts 600 s for the probe and 300 s for layer 2",
        "EXPLORATORY, never the 13.8 headline",
    ):
        assert part in d


def test_file_before_line_is_maind():
    data, lines = _lines()
    tail = (lines[-1] + "\n").encode("utf-8")
    assert data.endswith(tail)
    before = data[: len(data) - len(tail)]
    assert before == show_on_history(MAIND, PREREG_REL)
    # the line commit appended exactly this line
    commit = _line_commit()
    assert show_on_history(commit + "^", PREREG_REL) == before
    assert show_on_history(commit, PREREG_REL) == data
