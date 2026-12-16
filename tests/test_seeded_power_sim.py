"""The seeded-referee pre-signing power simulation (research/next-paper/seeded-referee/power/): the decision rule was
committed before the simulation code and is unchanged since; `sim.py --quick --check` reproduces its quick outputs
byte for byte; the rule picks the narrowest qualifying stratum and never S3. No Lean, no structure.py run."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POWER = ROOT / "research/next-paper/seeded-referee/power"
RULE = POWER / "DECISION_RULE.md"
_spec = importlib.util.spec_from_file_location("seeded_power_sim", POWER / "sim.py")
SIM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SIM)


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def _added(path: Path) -> str:
    out = _git("log", "--diff-filter=A", "--format=%H", "--", str(path.relative_to(ROOT))).split()
    assert len(out) == 1, f"{path.name} added in {len(out)} commits"
    return out[0]


def test_rule_committed_before_sim_and_unchanged():
    rule, sim = _added(RULE), _added(POWER / "sim.py")
    assert rule != sim
    assert subprocess.run(["git", "merge-base", "--is-ancestor", rule, sim], cwd=ROOT).returncode == 0
    # the rule's commit touches nothing else
    assert _git("show", "--name-only", "--format=", rule).split() == [str(RULE.relative_to(ROOT))]
    # no later commit changed it, and the file equals the committed text
    assert _git("log", "--format=%H", "--", str(RULE.relative_to(ROOT))).split() == [rule]
    assert RULE.read_text() == _git("show", f"{rule}:{RULE.relative_to(ROOT)}") + "\n"


def test_quick_check_reproduces():
    assert SIM.main(["--quick", "--check"]) == 0


def _table(**kw):
    t = {(s, c): 0.0 for s in SIM.STRATA for c in SIM.CAPS}
    for k, v in kw.items():
        s, c = k.split("_")
        t[(s, c)] = v
    return t


def test_rule_narrowest_first():
    assert SIM.select(_table(S1_K1=0.85, S2_K1=0.95, S2_K2=0.99))["stratum"] == "S1"
    d = SIM.select(_table(S1_K1=0.79, S2_K1=0.81, S1_K2=0.9))
    assert (d["stratum"], d["cap"], d["fallback"]) == ("S2", "K1", False)
    d = SIM.select(_table(S1_K1=0.5, S2_K1=0.7, S1_K2=0.8, S2_K2=0.9))
    assert (d["stratum"], d["cap"], d["fallback"]) == ("S1", "K2", False)
    d = SIM.select(_table(S1_K2=0.6, S2_K2=0.8))
    assert (d["stratum"], d["cap"], d["fallback"]) == ("S2", "K2", False)


def test_rule_never_s3():
    d = SIM.select(_table(S3_K1=0.99, S3_K2=0.99, S1_K1=0.1, S2_K1=0.2, S1_K2=0.3, S2_K2=0.4))
    assert (d["stratum"], d["cap"], d["fallback"]) == ("S2", "K2", True)
    assert d["power"] == 0.4
