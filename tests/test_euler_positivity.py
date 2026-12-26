"""The exact check of research/euler-positivity: the Rusanov Euler step keeps density and pressure positive up to lam * max s = 1.
The proof is in lean/PhysVerify/EulerPositivity.lean; these tests do not run Lean."""
import importlib.util
import random
import re
from fractions import Fraction as Q
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "research" / "euler-positivity"
spec = importlib.util.spec_from_file_location("euler_positivity_check", DIR / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.fixture(scope="module")
def states():
    rng = random.Random(7)
    return [check.random_state(rng) for _ in range(600)]


def test_positive_at_courant_number_one(states):
    assert check.count(states, Q(1)) == {"density": 0, "pressure": 0}


def test_the_random_states_notice_a_larger_step(states):
    assert check.count(states, Q(11, 10))["density"] > 0


@pytest.mark.parametrize("n", [2, 3, 4, 7])
def test_witness_just_above_one(n):
    g, lam, C = Q(7, 5), Q(1, 3), 1 + Q(1, 10**6)
    e = (C - 1) / (2 * C)
    cells = check.witness(g, lam, C, e, n)
    assert all(lam * (abs(u) + c) == C and p > 0 for u, c, p in cells)
    assert check.step(g, lam, cells)[0][0] == 1 - C + C * e == -(C - 1) / 2


def test_one_cell_does_not_change():
    cells = check.witness(Q(7, 5), Q(1), Q(50), Q(1), 1)
    assert check.step(Q(7, 5), Q(1), cells) == [check.cell(Q(7, 5), *cells[0])]


def test_wave_speed_without_sound_speed_loses_pressure(states):
    g, cells = check.rest_with_a_pressure_jump()
    assert check.top(cells) == 1
    assert check.bad(g, check.step(g, Q(1), cells)) is None
    assert check.bad(g, check.step(g, Q(1), cells, sound=False)) == "pressure"
    assert check.count(states, Q(1), sound=False)["density"] == 0  # only the pressure fails in these states


def test_twice_the_viscosity_is_another_scheme(states):
    assert check.count(states, Q(1), viscosity=Q(1))["density"] > 0
    assert check.count(states, Q(1, 2), viscosity=Q(1)) == {"density": 0, "pressure": 0}


def test_same_step_as_in_lean():
    lean = (DIR.parents[1] / "lean" / "PhysVerify" / "EulerPositivity.lean").read_text()
    assert int(re.search(r"#guard digest = (\d+)", lean)[1]) == check.LEAN_DIGEST == check.digest()
