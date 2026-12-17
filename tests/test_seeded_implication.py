"""The seeded referee's closed-implication check (research/next-paper/seeded-referee/implication/; PREREG.md, Record
2026-12-17): its own tests, run in a separate pytest process, as tests/test_seeded_referee_harness.py runs the
harness's.

A separate process because implication/ imports the harness's modules (normalize, leanterm, equiv, ...) through
sys.path, under generic names that would clash with other modules in this process. The two Lean tests (v1's synthetic
pairs through the committed battery; v2's (PREREG.md, Amendment 5) through the printing checks and the battery) are
deselected here, not skipped: this suite never runs Lean."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMPLICATION = "research/next-paper/seeded-referee/implication"
LEAN_TESTS = (f"{IMPLICATION}/test_implication.py::test_synthetic_pairs_in_lean_match_the_committed_table",
              f"{IMPLICATION}/v2/test_v2.py::test_synthetic_pairs_in_lean_match_the_committed_table")


def test_seeded_implication_suite():
    args = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rs", IMPLICATION]
    for t in LEAN_TESTS:
        args += ["--deselect", t]
    run = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=900,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"})
    out = run.stdout[-4000:] + run.stderr[-2000:]
    assert run.returncode == 0, out
    summary = run.stdout.strip().splitlines()[-1]
    m = re.fullmatch(r"=*\s*(\d+) passed, 2 deselected in [\d.]+s.*", summary)
    assert m and int(m.group(1)) >= 55, out              # every test ran: none skipped, the Lean tests deselected
