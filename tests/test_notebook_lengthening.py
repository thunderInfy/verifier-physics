"""The bound of Statement N for the notebook's runs (research/milestone-burgers/notebook_lengthening.py), a short version.

The cases assert, in exact rationals, the steps of NOTEBOOK_RUNS_STATEMENT.md, "The proof" (fan and shock) and "The step rule at an
output time". The runs of the vendored solver are floats. TESTED, not a proof. The full counts are the script's.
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


@pytest.mark.parametrize("shock", [False, True])
def test_the_proof_step_by_step(script, shock):
    """Growth of the squared error, rearranged levels = scheme's step, L1 error along x below the bound."""
    rng = random.Random(7)
    got = [script.scheme_case(rng, steps=5, shock=shock) for _ in range(100)]
    top = max(top for top, _ in got)
    assert top == 1 if shock else top > 4       # a fan was really tried with lam*M far above 1; a shock reaches 1
    assert 0.5 < max(near for _, near in got) <= 1  # the bound is not idle


def test_the_checks_can_fail(script, monkeypatch):
    """Steps longer than acceptance allows break the share; without the factor M the bound is false."""
    one, two, lam = Fraction(1), Fraction(2), Fraction(3, 2)
    for shock in (lambda: script.rearranged_shock([one, one], two, one, lam),
                  lambda: script.rearranged_fan([Fraction(3, 2), two], two, one, lam)):
        with pytest.raises(AssertionError):
            shock()
    real = script.below_bound
    monkeypatch.setattr(script, "below_bound", lambda err, jump, M, t, **kw: real(err, jump, 1, t, **kw))
    for shock in (False, True):
        rng = random.Random(7)
        with pytest.raises(AssertionError):
            for _ in range(100):
                script.scheme_case(rng, steps=5, shock=shock)


@pytest.mark.parametrize("data, n", [((2, 1), 200), ((1, 2), 200), ((-1, 2), 200), ((-1, 2), 800)])
def test_the_notebook_runs_are_below_the_bound(script, data, n):
    """TESTED on the vendored solver, floats: T = 1/2, cfl_desired = 0.9. The script runs N = 1600, for all three."""
    _, err, worst, bound = script.float_case(*data, n)
    assert 0 < err <= worst < bound / 2


def test_the_step_rule_with_a_large_factor(script):
    rng = random.Random(7)
    got = [script.control_case(rng) for _ in range(150)]
    assert sum(g[0] for g in got) > 10 and sum(g[1] for g in got) > 5  # lengthened steps, and outputs never reached


def test_where_a_lengthened_attempt_can_be_rejected(script):
    """Only for cfl_max dx/s < tend - t < cfl_desired dx/s + rho t, so never when cfl_desired < cfl_max and dx is at or above
    rho T M/(cfl_max - cfl_desired). window_case asserts both; here: all three kinds occur and the other two do reject."""
    rng = random.Random(7)
    got = [script.window_case(rng) for _ in range(600)]
    rejected = {k: sum(r for r, _, kind in got if kind == k) for k in ("above", "below", "equal")}
    assert sum(kind == "above" for _, _, kind in got) > 100
    assert rejected["above"] == 0 < min(rejected["below"], rejected["equal"])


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
