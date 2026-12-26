"""The exact check of research/maxwell-energy: the upwind step for 1D Maxwell never increases the energy up to c lam = 1.
The proof is in lean/PhysVerify/MaxwellEnergy.lean; these tests do not run Lean."""
import importlib.util
import random
import re
from fractions import Fraction as Q
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research" / "maxwell-energy"
spec = importlib.util.spec_from_file_location("maxwell_energy_check", DIR / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

JUST_ABOVE = 1 + Q(1, 10**6)
STATES = 30


@pytest.mark.parametrize("nu", check.NUS, ids=str)
@pytest.mark.parametrize("n", check.SIZES)
def test_balance_and_sign(n, nu):
    wrong, grows = check.count(random.Random(7), n, nu, STATES)
    assert wrong == 0
    assert grows == (STATES if n >= 2 and nu > 1 else 0)  # above 1 every random (non-constant) state gains energy


@pytest.mark.parametrize("n", [2, 3, 4, 7])
def test_spike_grows_just_above_one(n):
    assert check.change(Q(3), JUST_ABOVE, check.spike(n)) == JUST_ABOVE * (JUST_ABOVE - 1) > 0


@pytest.mark.parametrize("n", check.SIZES)
def test_energy_is_conserved_at_one(n):
    rng = random.Random(8)
    for _ in range(STATES):
        c, U = check.random_state(rng, n)
        new = check.step(c, 1 / c, U)
        assert check.energy(c, new) == check.energy(c, U)
        assert n == 1 or new != U


def test_one_cell_does_not_change():
    U = [(Q(2), Q(-5, 3))]
    assert check.step(Q(3), Q(50), U) == U


@pytest.mark.parametrize("variant", [{"viscosity": Q(1, 4)}, {"weight": False}], ids=["viscosity c/4", "no c^2"])
def test_wrong_variants_break_the_balance_and_gain_energy(variant):
    wrong, grows = check.count(random.Random(9), 4, Q(9, 10), 100, **variant)
    assert wrong == 100 and grows > 0


def test_half_the_viscosity_grows_only_on_four_cells_or_more():
    for n in (2, 3):  # too few cells to see it at nu <= 1
        assert check.count(random.Random(10), n, Q(1), STATES, viscosity=Q(1, 4)) == (STATES, 0)
    c = Q(3)
    assert [check.change(c, nu, check.wave4(c), viscosity=Q(1, 4)) for nu in (Q(4, 5), Q(9, 10))] == [0, Q(9, 40)]
    assert check.change(c, Q(1, 2), check.triangle12(c), viscosity=Q(1, 4)) < 0
    assert check.change(c, Q(3, 5), check.triangle12(c), viscosity=Q(1, 4)) > 0


@pytest.mark.parametrize("order", [2, 3])
def test_runge_kutta_at_one(order):
    rng = random.Random(11)
    for _ in range(STATES):
        c, U = check.random_state(rng, rng.choice(check.SIZES))
        assert check.energy(c, check.rk(c, 1 / c, U, order)) <= check.energy(c, U)


def test_same_step_as_in_lean():
    lean = (ROOT / "lean" / "PhysVerify" / "MaxwellEnergy.lean").read_text()
    assert int(re.search(r"#guard digest = (\d+)", lean)[1]) == check.LEAN_DIGEST == check.digest()
