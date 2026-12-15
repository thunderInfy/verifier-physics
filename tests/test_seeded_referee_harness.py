"""The seeded-referee harness (research/next-paper/seeded-referee/harness/, a copy of the frozen arm S harness with
OPEN 34 / 35 fixed; PROVENANCE.md, CHANGES.md): its own tests, run in a separate pytest process.

A separate process because the harness's modules have generic names (score, report, structure, normalize, ...)
and import each other through sys.path; in this process they would clash with other modules of the same name
(tests/test_crosscheck_ls.py imports a `report`). The two Lean tests are deselected here, not skipped: this suite
never runs Lean. The arm S harness itself (fresh-writer/harness/) stays outside this suite (frozen)."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = "research/next-paper/seeded-referee/harness"
LEAN_TESTS = (f"{HARNESS}/test_harness.py::test_conserves_os_prove_in_lean",
              f"{HARNESS}/test_normalize.py::test_fallback_in_lean")


def test_seeded_referee_harness_suite():
    args = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rs", HARNESS]
    for t in LEAN_TESTS:
        args += ["--deselect", t]
    run = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=900,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"})
    out = run.stdout[-4000:] + run.stderr[-2000:]
    assert run.returncode == 0, out
    summary = run.stdout.strip().splitlines()[-1]
    m = re.fullmatch(r"=*\s*(\d+) passed, 2 deselected in [\d.]+s.*", summary)
    assert m and int(m.group(1)) >= 160, out             # every test ran: none skipped, both Lean tests deselected
