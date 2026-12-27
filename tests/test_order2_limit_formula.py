"""research/milestone-order2/limit_formula.py on smaller samples: the limit formula, min(r^2, 1) in the vendored step, the
total variation search with its control, and the error table quoted in EXACT_LIMIT.md."""
import importlib.util
import re
from fractions import Fraction as Fr
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research" / "milestone-order2"
_spec = importlib.util.spec_from_file_location("order2_limit_formula", DIR / "limit_formula.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
NOTE = (DIR / "EXACT_LIMIT.md").read_text()


def test_the_formula_gives_the_known_limits_and_agrees_with_the_condition():
    assert list(F.formula(samples=600)) == list(F.KNOWN)
    assert F.bound(Fr(1), Fr(1)) == F.LIMIT == Fr(47, 48)


def test_a_changed_formula_is_refused(monkeypatch):
    """16 in place of 8, the second change that Lean rejects."""
    bound = F.bound
    monkeypatch.setattr(F, "bound", lambda p, r: (1 + bound(p, r)) / 2)
    with pytest.raises(AssertionError):
        F.formula(samples=600)


def test_the_vendored_step_fails_just_above_and_not_at_the_limit():
    from physverify.solvers import pyclaw_step
    before = pyclaw_step._exec
    assert len(F.fails_above()) == 4
    seen = F.search_at_limit(samples=300)
    assert all(row["TV rises at 47/48"] == 0 for row in seen.values())
    assert pyclaw_step._exec is before


def test_total_variation_search_and_its_control():
    assert F.check_step_np(samples=20) < 1e-11
    rows = F.tv_search(lams=(F.LIMIT,), above=(Fr(1),), climbs=60, rounds=500)
    assert len(rows) == 16
    for lam, _, _, relative, exact, _ in rows:
        assert (exact > 0 and relative > 1e-4) if lam == 1 else (exact <= 0 and relative < 1e-12)


def test_the_error_table_in_the_note():
    """Four of the six grids. The numbers are floats, so the last printed digit may differ by one."""
    rows = re.findall(r"^\| (minmod|van Leer|min\(r\^2, 1\)) \| (0\.7|own) \| (.*) \|$", NOTE, re.M)
    shown = {(name, kind): [float(x) for x in cells.split(" | ")] for name, kind, cells in rows}
    now = F.errors(grids=(64, 128, 256, 512))
    assert shown.keys() == now.keys()
    for key, row in now.items():
        assert len(shown[key]) == 6
        for (_, err, _), text in zip(row, shown[key]):
            assert err == pytest.approx(text, rel=2e-3), key
