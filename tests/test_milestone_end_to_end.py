"""The Burgers milestone end to end (research/milestone-burgers/END_TO_END.md).

Pins what the solver link says about the efix pair that isolates the entropy fix, and what it says about the two
named setups, and (slow) that END_TO_END.md is what research/milestone-burgers/end_to_end.py writes today."""
import subprocess
import sys
from pathlib import Path

import pytest

from physverify.solvers.clawpack import link, spec_binding

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/clawpack"


@pytest.fixture(scope="module")
def runs():
    required, sha = spec_binding(ROOT / "specs/burgers.json")
    assert required is not None, sha
    names = ("setup_fixed_step.py", "setup_fixed_step_no_efix.py", "setup_corrected.py",
             "riemann_book_burgers_setup.py")
    return {n: link(FIX / n, required) for n in names}


def _line(res, field):
    (v,) = [v for v in res["verdicts"] if v["field"] == field]
    return v


def _flux(res, check):
    (f,) = [f for f in res["flux"] if f["check"] == check]
    return f


def test_efix_on_fixed_step_is_covered(runs):
    res = runs["setup_fixed_step.py"]
    assert res["exit"] == 0
    assert res["summary"]["verdict"] == "COVERED"
    assert res["summary"]["text"].startswith("COVERED (argued: H10")
    assert _line(res, "efix")["verdict"] == "PASS"
    assert _flux(res, "implied flux")["verdict"] == "PASS"


def test_efix_off_fixed_step_is_not_covered_by_the_efix_row(runs):
    res = runs["setup_fixed_step_no_efix.py"]
    assert res["exit"] == 1
    assert res["summary"]["verdict"] == "NOT COVERED"
    assert list(res["summary"]["not met"]) == ["H9"]
    assert res["summary"]["text"].startswith("NOT COVERED: H9 not met (implied flux fails at (uL, uR) = (-1, 2), "
                                             "efix=False).")
    assert _line(res, "efix")["verdict"] == "REFUTED"
    assert _flux(res, "implied flux")["verdict"] == "REFUTED"


def test_named_setups_are_not_covered_by_variable_dt(runs):
    """Both named setups keep PyClaw's variable dt, so H7 fails whatever efix is (a finding of the milestone)."""
    for n in ("setup_corrected.py", "riemann_book_burgers_setup.py"):
        res = runs[n]
        assert res["exit"] == 1, n
        assert "H7" in res["summary"]["not met"], n
        assert _line(res, "dt_variable")["verdict"] == "REFUTED", n
    assert _line(runs["setup_corrected.py"], "efix")["verdict"] == "PASS"
    assert "H9" not in runs["setup_corrected.py"]["summary"]["not met"]


def test_upstream_setup_leaves_efix_to_the_caller(runs):
    res = runs["riemann_book_burgers_setup.py"]
    assert _line(res, "efix")["verdict"] == "UNRESOLVED"
    assert _flux(res, "implied flux")["verdict"] == "UNRESOLVED"
    assert "H9" in res["summary"]["not decided"]


@pytest.mark.slow
def test_end_to_end_doc_is_current():
    """About a minute: re-runs the spec regeneration check, the link and convergence report on five setups, and
    every flux-equality row."""
    out = subprocess.run([sys.executable, "research/milestone-burgers/end_to_end.py", "--check"], cwd=ROOT,
                         capture_output=True, text=True, timeout=600)
    assert out.returncode == 0, out.stdout + out.stderr
    assert out.stdout.strip() == "research/milestone-burgers/END_TO_END.md: up to date"
