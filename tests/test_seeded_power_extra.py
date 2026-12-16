"""The seeded-referee power simulation's extra rows (research/next-paper/seeded-referee/power/extra.py), reported
only: `extra.py --quick --check` reproduces its quick fixture byte for byte; the main simulation's outputs are
unchanged (POWER_SIM_SHA = sha256 of power/SHA256SUMS, and every file listed there still has its listed sha); the
decision rule is unchanged since its first commit; the exact McNemar helper agrees with sim.py's."""

from __future__ import annotations

import hashlib
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POWER = ROOT / "research/next-paper/seeded-referee/power"
RULE = POWER / "DECISION_RULE.md"
POWER_SIM_SHA = "2a6a2120f86438f3f6ba0655e6c0ad513a6294663626c1570b8c14e65eb1f246"
_spec = importlib.util.spec_from_file_location("seeded_power_extra", POWER / "extra.py")
EXTRA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EXTRA)


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def test_quick_check_reproduces():
    assert EXTRA.main(["--quick", "--check"]) == 0


def test_main_sim_outputs_unchanged():
    sums = POWER / "SHA256SUMS"
    assert hashlib.sha256(sums.read_bytes()).hexdigest() == POWER_SIM_SHA
    for line in sums.read_text().splitlines():
        sha, rel = line.split("  ", 1)
        assert hashlib.sha256((POWER.parent / rel).read_bytes()).hexdigest() == sha, rel


def test_rule_unchanged_since_first_commit():
    rel = str(RULE.relative_to(ROOT))
    commits = _git("log", "--format=%H", "--", rel).split()
    assert len(commits) == 1
    assert RULE.read_text() == _git("show", f"{commits[0]}:{rel}") + "\n"


def test_mcnemar_cells_match_sim():
    for n in (40, 77, 100):
        a = EXTRA.mcnemar_power_cells(n, *EXTRA.fa_cells(0.0, 0.0))
        b = EXTRA.SIM.mcnemar_power(n, 0.10, 0.25, 0.3, 0.05)
        assert abs(a - b) < 1e-12


def test_unclear_cells_move_the_right_way():
    p10, p01 = EXTRA.fa_cells(0.0, 0.0)
    q10, q01 = EXTRA.fa_cells(0.1, 0.05)
    assert q10 < p10 and q01 > p01                 # adverse: fewer B1-only alarms, more rater-only
