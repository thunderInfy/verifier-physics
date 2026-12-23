"""Lengthened steps on a Burgers rarefaction (research/milestone-burgers/notebook_lengthening.py), a short version.

The cases assert, in exact rationals, the inequalities of steps L1, L2, L4, L5 and L6 of NOTEBOOK_RUNS_STATEMENT.md, "Lengthened steps".
TESTED, not a proof. The full counts are the script's.
"""
import importlib.util
import random
import sys
from fractions import Fraction
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "research/milestone-burgers"


@pytest.fixture(scope="module")
def script():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(sys, "path", [str(DIR), *sys.path])
        spec = importlib.util.spec_from_file_location("notebook_lengthening", DIR / "notebook_lengthening.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yield mod


def test_one_step_inequalities_with_large_ratios(script):
    rng = random.Random(7)
    got = [script.scheme_case(rng, steps=5) for _ in range(80)]
    assert max(top for top, _ in got) > 4  # lam*M far above 1 was really tried
    assert Fraction(1, 2) < max(used for _, used in got) <= 1  # the constant of step L4 is not idle


def test_the_step_rule_with_a_large_factor(script):
    rng = random.Random(7)
    got = [script.control_case(rng) for _ in range(150)]
    assert sum(g[0] for g in got) > 10 and sum(g[1] for g in got) > 5  # lengthened steps, and outputs never reached


def test_the_checks_can_fail(script):
    """A step longer than acceptance allows breaks step L1."""
    u, lam = [Fraction(1), Fraction(1), Fraction(2), Fraction(2)], Fraction(3, 2)
    with pytest.raises(AssertionError):
        script.check_right_end(u, script.step(u, lam), lam, Fraction(1), Fraction(2), 2, Fraction(1, 2))


def test_the_vendored_solver_lengthens(script):
    p, run, e, k = script.lengthened_run()
    dt, s = run["log"][k]
    first, t = script.replay(p, run)[0][k]
    assert dt > Fraction(first) and dt - Fraction(first) < Fraction(1, 10**14) * Fraction(t)
    lam = dt / run["dx"]
    assert lam * s < 1                                                  # accepted
    assert lam * run["log"][k - 1][1] - Fraction(9, 10) > Fraction(1, 10**13)  # first: broken, far above rounding
    assert e["first at"] == k and e["time"] < 0


def test_a_large_lengthening_is_accepted(script):
    _, longer, lam_s, lam_m = script.big_accepted()
    assert longer > 1.09 and lam_s < 1 < lam_m


@pytest.mark.parametrize("data", [(1, 2), (2, 1)])
def test_a_rejected_lengthened_step_is_never_repaired(script, data):
    """Below dx ~ 1e-14*t*s the solver uses up its attempts and stops short of the end time without an error."""
    tend = 1 + 4e-13
    log, tries, end = script.late_start(*data, 1e-14, tend, max_steps=300)
    assert tries == 300 and len(log) < 100 and 0 < tend - end < 2e-14
