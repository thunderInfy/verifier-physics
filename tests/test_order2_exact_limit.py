"""research/milestone-order2/exact_limit.py on smaller samples: the step limit 1 - P/8 of PyClaw's order-2 Burgers step."""
from __future__ import annotations

import importlib.util
from fractions import Fraction as Fr
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("order2_exact_limit",
                                               ROOT / "research" / "milestone-order2" / "exact_limit.py")
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)


def test_own_step_is_pyclaws():
    assert X.against_pyclaw(samples=15) > 1000


def test_safe_at_the_limit_in_every_case():
    X.limiter_conditions()
    seen = X.sufficiency(samples=150)
    assert {k[2] for k in seen if k[0] == "R"} == {"speeds agree", "speeds meet", "speeds part",
                                                  "fix, neighbour same way", "fix, neighbour opposed"}
    assert {k[2] for k in seen if k[0] == "T"} == {"at most one neighbour", "both neighbours, u_j >= 0",
                                                  "both neighbours, u_j < 0", "fix"}


def test_fails_above_the_limit():
    rows = X.sharpness()
    assert [r[0] for r in rows] == list(X.LIMITERS)
    assert all(up > 0 and rise > 0 for *_, up, rise in rows)
    X.control(samples=60)


def test_the_check_can_fail(monkeypatch):
    """MC (P = 2, limit 3/4) entered with P = 1, so run at 7/8, is refused."""
    monkeypatch.setattr(X, "LIMITERS", {"MC": (4, 1, X.LIMITERS["MC"][2])})
    with pytest.raises(AssertionError):
        X.sufficiency(samples=300)


def test_excess_bound_and_named_data():
    X.excess_bound(samples=60)
    X.measures()
    X.wave_courant()
    phi, nu = X.LIMITERS["minmod"][2], Fr(9, 10)
    u = X.family(nu, Fr(1, 36), B=Fr(1, 9) + Fr(1, 36))
    v = X.step(u, nu, phi, False)
    assert X.excess(u, v) == Fr(1, 2880) and X.tv(v) - X.tv(u) == Fr(1, 1440)


def test_superbee_note():
    """The data of SUPERBEE.md: the vendored step is the formula without min(2, r), not textbook superbee."""
    from physverify.solvers.order2 import exact_step
    u, python, textbook = X.superbee_difference()
    assert exact_step(u, Fr(1, 4), 2, False) == python != textbook    # zeros at both ends: copied ends = periodic
