"""research/milestone-order2/any_flux.py: every limit fails just above and holds on the data just below, in fractions."""
import importlib.util
import random
from fractions import Fraction as Fr
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parent.parent / "research/milestone-order2"
_spec = importlib.util.spec_from_file_location("order2_any_flux", DIR / "any_flux.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


@pytest.mark.parametrize("key", list(A.LIMITS), ids=lambda k: f"{k[0].__name__}-{'convex' if k[1] else 'all'}-{k[2]}")
def test_the_limit(key):
    fails_above, sets, failures_below = A.check_row(key, 40, random.Random(5))
    assert fails_above and sets == 130 and failures_below == 0


def test_the_step_is_the_vendored_code_for_burgers():
    wrong, cells = A.burgers_differences(15, random.Random(6))
    assert wrong == 0 and cells > 100


def test_minmod_between_its_two_limits():
    """At C = 87/100 the data of the proof keep the range and raise the total variation, and that flux is not convex."""
    c = Fr(87, 100)
    u, f = A.tv_data(1, 1, c, Fr(1, 2))
    assert A.run("range", u, f, 1, A.minmod, c, False) and not A.run("tv", u, f, 1, A.minmod, c, False)
    assert not A.is_convex(f)


def test_a_flux_that_breaks_the_bound_is_refused():
    u, f = A.range_data(1, Fr(9, 10))
    with pytest.raises(ValueError):
        A.run("range", u, f, 1, A.minmod, Fr(7, 8), False)


def test_the_note_has_these_limits():
    note = (DIR / "ANY_FLUX.md").read_text()
    for digits in ("0.866025", "0.845152", "0.897916", "0.792893"):
        assert digits in note and digits in {row[0] for row in A.LIMITS.values()}
