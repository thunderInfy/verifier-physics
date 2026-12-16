"""The seeded-referee harness (research/next-paper/seeded-referee/harness/, a copy of the frozen arm S harness with
OPEN 34 / 35 fixed; PROVENANCE.md, CHANGES.md): its own tests, run in a separate pytest process.

A separate process because the harness's modules have generic names (score, report, structure, normalize, ...)
and import each other through sys.path; in this process they would clash with other modules of the same name
(tests/test_crosscheck_ls.py imports a `report`). The two Lean tests are deselected here, not skipped: this suite
never runs Lean. The arm S harness itself (fresh-writer/harness/) stays outside this suite (frozen)."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = "research/next-paper/seeded-referee/harness"
CTRL_V4 = ROOT / HARNESS / "controls-v4"
CTRL_V3C = ROOT / "research/next-paper/fresh-writer/harness/controls-v3c"
POPMAP_SHA256 = "c40cd830d0aa0d2fc3da5bcfa46c3116998720a99167d3ca5d85041c196fd421"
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


def _sums(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text().splitlines():
        sha, name = line.split("  ", 1)
        out[name] = sha
    return out


def test_controls_v4_sha256sums():
    """controls-v4/SHA256SUMS lists every file of the folder (not its subfolders, not itself), each with its sha256."""
    sums = _sums(CTRL_V4 / "SHA256SUMS")
    files = {p.name for p in CTRL_V4.iterdir() if p.is_file() and p.name != "SHA256SUMS"}
    assert set(sums) == files
    for name, sha in sums.items():
        assert hashlib.sha256((CTRL_V4 / name).read_bytes()).hexdigest() == sha, name


def test_controls_v4_population_map_is_v3c():
    """The v4 controls ran on v3c's population map, byte for byte (controls-v4/EXPECTED.md)."""
    for d in (CTRL_V4, CTRL_V3C):
        assert hashlib.sha256((d / "population_map.json").read_bytes()).hexdigest() == POPMAP_SHA256
    assert _sums(CTRL_V4 / "SHA256SUMS")["population_map.json"] == POPMAP_SHA256
