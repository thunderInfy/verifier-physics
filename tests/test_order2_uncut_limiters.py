"""research/milestone-order2/uncut_limiters.py on smaller samples: limiters that are not cut at r <= 0 (entries 7 and 8 of
PyClaw's Python table) in the vendored step, and what EXACT_LIMIT.md says about them."""
import importlib.util
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research" / "milestone-order2"
_spec = importlib.util.spec_from_file_location("order2_uncut_limiters", DIR / "uncut_limiters.py")
U = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(U)
NOTE = (DIR / "EXACT_LIMIT.md").read_text()


def test_the_step_without_the_cut_is_the_vendored_step():
    assert U.step_against_pyclaw(samples=12) > 0


def test_three_cells_break_both_properties_at_every_courant_number():
    rows = U.three_cells()
    assert len(rows) == 14
    assert [e for _, lam, e in rows if lam == 1] == [Fr(1, 20), Fr(1, 8)]


def test_five_cells_need_phi_at_one_ratio_only():
    assert U.five_cells(samples=300) == 300


def test_the_five_cells_are_harmless_without_the_positive_value_or_with_the_fix():
    lam, r0 = Fr(1, 2), Fr(-2)
    u = U.five(lam, r0)
    assert U.fails(u, U.step(u, Fr(1), lambda r: Fr(0), False)) == (False, False)
    assert U.fails(u, U.step(u, Fr(1), lambda r: Fr(r == r0), True)) == (False, False)


def test_the_table_of_entries():
    rows = U.table()
    kinds = {k: U.summary(v) for k, v in rows.items()}
    assert [k for k, s in kinds.items() if s == "fails in 12 of 12"] == [0, 6, 7, 8, 10, 24]
    assert [k for k, s in kinds.items() if s == "NOT CHECKED"] == [11, 19, 20, 21, 22]
    kept = [k for k, s in kinds.items() if s == "no failure in 12"]
    assert len(kept) == 14 and all(row[2] <= 0 for k in kept for row in rows[k])


def test_positive_phi_at_zero_does_not_need_the_fix_off():
    assert all(rise > 0 for rise in U.positive_at_zero().values())


def test_entry_7_with_the_fix_on_fails_below_seven_eighths():
    out, rise = U.below_seven_eighths()
    assert out > 0 and rise > 0
    assert all(excess > 0 for _, excess in U.above_seven_eighths())


def test_the_search_with_the_fix_on_and_its_control():
    rows = U.search_with_fix(lams=(Fr(1, 2), Fr(1)), samples=2000, climbs=40, rounds=100)
    assert [(lam, a is not None, b is not None) for lam, a, b in rows] == [
        (Fr(1, 2), False, False), (Fr(1), True, True)]


def test_the_note():
    section = " ".join(NOTE.split("\n## Limiters that are not cut")[1].split("\n## ")[0].split())
    for words in ("e = lam^2 (2 - lam) phi(-2)/8", "87/100", "SEARCHED", "`uncut_fails`", "sets efix to True",
                  "NOT CHECKED: entries 11, 19, 20, 21, 22"):
        assert words in section, words
    for _, lam, e in U.three_cells(lams=(Fr(1, 2), Fr(7, 8), Fr(1))):
        assert str(e) in section, (lam, e)
