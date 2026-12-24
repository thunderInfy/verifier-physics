"""research/milestone-order2/first_order_limit.py: the first-order Burgers step is safe up to dt/dx max|u| = 1, not above."""
from __future__ import annotations

import importlib.util
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("order2_first_order_limit",
                                               ROOT / "research" / "milestone-order2" / "first_order_limit.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def test_the_step_is_pyclaws_and_godunovs_with_the_fix():
    cells = F.against_pyclaw(samples=40)
    assert min(cells.values()) > 500


def test_safe_at_one_in_every_case():
    seen = F.sufficiency(samples=400)
    assert {k[1:] for k in seen if k[0] == "R"} == {
        (False, "speeds meet"), (False, "speeds part"), (False, "one speed"),
        (True, "speeds meet"), (True, "speeds part"), (True, "one speed"), (True, "fix")}
    assert {k[1:] for k in seen if k[0] == "T"} == {(False, "one speed"), (True, "one speed"), (True, "fix")}


def test_fails_above_one():
    """The table of the note: nu, e, third cell - 1, rise of the total variation."""
    assert F.sharpness() == [
        (Fr(1001, 1000), Fr(1, 1001), Fr(1, 2002000), Fr(1, 1001000)),
        (Fr(11, 10), Fr(1, 11), Fr(1, 220), Fr(1, 110)),
        (Fr(3, 2), Fr(1, 3), Fr(1, 12), Fr(1, 6)),
        (Fr(2), Fr(1, 2), Fr(1, 4), Fr(1, 2)),
        (Fr(5), Fr(1, 2), Fr(11, 8), Fr(23, 4))]


def test_the_counts_of_the_note():
    counts = F.count()
    assert counts == {"edge speeds": (59040, 0, 0), "mean speed": (58920, 3170, 1510)}
    note = (ROOT / "research" / "milestone-order2" / "FIRST_ORDER_LIMIT.md").read_text()
    for name, row in counts.items():
        assert f"| {name} | " + " | ".join(f"{k:,}" for k in row) + " |" in note
