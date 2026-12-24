"""The exact calculations quoted in section 8 of research/next-paper/derived-cfl/ROE_PRIOR_ART.md."""
import importlib.util
from fractions import Fraction as Q
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "research/next-paper/derived-cfl/roe_murillo2010_check.py"


@pytest.fixture(scope="module")
def m():
    spec = importlib.util.spec_from_file_location("roe_murillo2010_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rule_76_comes_down_to_half_our_constant(m):
    c = m.pair76()
    assert m.cubic(2*c) > 0 > m.cubic(2*c - Q(1, 10**4))      # just above half the root of the cubic


def test_courant_step_alone_dries_a_supercritical_cell(m):
    row = m.supercritical_row()
    assert all(v > m.root(h) for h, v in row)
    assert all(m.wet(*p) for p in zip(row, row[1:]))
    dt = m.step83(row)
    assert all(dt <= 1/max(abs(x) for x in m.face(*p)[:2]) for p in zip(row, row[1:]))
    assert m.new_depth(*row[:3], dt) < 0


def test_rule_76_saves_the_row_of_section_7(m):
    row = [(Q(1), Q(-1)), (Q(1), Q(5, 2)), (Q(1), Q(-1))]
    assert m.new_depth(*row, Q(4, 7)) == Q(-1, 2)
    assert m.step83(row) == Q(8, 49)
    assert m.new_depth(*row, Q(8, 49)) > 0
