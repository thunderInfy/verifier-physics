"""research/milestone-sw/ROE_RUN.md: the exact checks, two certified runs and PyClaw's step, in a few seconds."""
import importlib.util
import random
from fractions import Fraction as Q
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "research" / "milestone-sw"


@pytest.fixture(scope="module")
def run():
    spec = importlib.util.spec_from_file_location("roe_run_under_test", HERE / "roe_run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_inequalities_by_sturm(run):
    lines = []
    run.algebra(lines.append)
    assert len(lines) == 3


def test_sturm_counts_roots(run):
    # (s - 1/4)(s - 1/3)^2 (s - 2): two distinct roots in (0, 1/2]
    p = [Q(1)]
    for r in (Q(1, 4), Q(1, 3), Q(1, 3), Q(2)):
        p = run.mul(p, [-r, Q(1)])
    assert run.roots(p, Q(0), Q(1, 2)) == 2


@pytest.mark.parametrize("cfl,step,not_wet,depth", [(Q(1, 2), 6, 2, "-1.054e-4"), (Q(1, 10), 52, 2, "-1.027e-11")])
def test_first_negative_step(run, cfl, step, not_wet, depth):
    r = run.two_cell(cfl)
    assert (r["step"], r["not_wet"][0], run.sci(r["depth"])) == (step, not_wet, depth)
    printed = depth.replace("-", "−")
    text = (HERE / "ROE_RUN.md").read_text(encoding="utf-8")
    assert f"| {cfl} | {step} | {printed} | {float(r['time']):.4f} | {not_wet} |" in text


def test_pyclaw_step_agrees(run):
    want, got, gap, drift, depth, lost = run.prescribed(Q(1, 2))
    assert want == got == 6 and depth < 0 and gap < 1e-12 and drift < 1e-12 and lost is None


def test_pyclaw_controller_reaches_a_negative_depth(run):
    step, depth, low, high, t = run.controller(0.45, 0.5)
    assert step == 7 and depth < 0 and 0.45 * (1 - 1e-12) <= low <= high <= 0.5 and t < 2.7


def test_identities_of_the_long_grid_proof():
    """Polynomial identities in Theorem 3, at more rational points than their degrees need."""
    rng = random.Random(2634)
    for _ in range(300):
        k, c, r, lam = (Q(rng.randint(1, 60), rng.randint(1, 60)) for _ in range(4))
        T = c**3 * (k + 3 * c / 2)

        def gamma(t):
            return 3 * c * k * t**2 + (6 * c - 2 * k) * t**3 - Q(9, 2) * t**4
        z = k + 2 * r
        assert gamma(r) == -(r**2 * z * (z - k - 3 * c) + r**4 / 2)
        assert gamma(c) == T
        assert 6 * c * k * r + 3 * (6 * c - 2 * k) * r**2 - 18 * r**3 == 6 * r * (c - r) * (k + 3 * r)
        H = r**2 * (z - k - 3 * c) * (1 - lam * z) + c**3 - lam * r**4 / 2 - lam * T
        assert H == (c - r)**2 * ((c + 2 * r) - lam * (k * (c + 2 * r) + Q(3, 2) * (c * c + 2 * c * r + 3 * r * r)))


def test_region_of_the_long_grid_proof_is_kept():
    """One update of a left cell from random states of K at state CFL 1/2 stays in K (sampled, binary64)."""
    rng = random.Random(1)
    k = 1.8
    for _ in range(20000):
        r, t = (10 ** rng.uniform(-3, 1) for _ in range(2))
        v = (k + 2 * r) * (1 + rng.choice((0, rng.random(), 10 * rng.random())))
        z = (k + 2 * t) * (1 + rng.choice((0, rng.random(), 10 * rng.random())))
        x, y = r * r, t * t
        lam = 0.5 / max(v + r, z + t)
        x1 = x - lam * (x * v - y * z)
        p1 = x * v - lam * (x * v * v + x * x / 2 - y * z * z - y * y / 2)
        assert x1 > 0 and p1 >= (k * x1 + 2 * x1**1.5) * (1 - 1e-11)
        assert p1 / x1 <= max(v, 9 * z / 8) * (1 + 1e-11)
