"""The exact calculations quoted in sections 9 and 11 of research/next-paper/derived-cfl/ROE_PRIOR_ART.md."""
import importlib.util
from fractions import Fraction as Q
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "research/next-paper/derived-cfl/roe_murillo2009_check.py"


@pytest.fixture(scope="module")
def m():
    spec = importlib.util.spec_from_file_location("roe_murillo2009_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rule_49_comes_down_to_our_constant(m):
    row = m.edge_cell()
    assert all(m.roe.wet(*p) for p in zip(row, row[1:]))
    c = m.step49(*row)*m.roe.speed(row)
    assert m.roe.cubic(c) > 0 > m.roe.cubic(c - Q(1, 10**4))      # just above the root of the cubic


def test_rule_49_on_the_row_of_section_7(m):
    dt = m.step49(*m.ROW7)
    assert dt == Q(16, 49) == 2*m.roe.step83(m.ROW7)              # (76) without its factor 1/2
    assert m.roe.new_depth(*m.ROW7, dt) == Q(1, 7)                # the other face fills the cell


def test_rule_49_is_214_at_a_supercritical_face(m):
    row, d214 = m.supercritical_cell()
    assert m.losses(*row)[1] <= 0 and m.step49(*row) == d214


def test_courant_condition_101_allows_a_negative_depth(m):
    assert all(m.roe.wet(*p) for p in zip(m.ROW7, m.ROW7[1:]))
    assert m.courant(m.ROW7) == Q(4, 7)
    assert m.roe.new_depth(*m.ROW7, Q(4, 7)) == Q(-1, 2)


def test_depth_leaves_the_neighbours_range_at_a_small_step(m):
    row = [(Q(1), Q(-1, 10)), (Q(1), Q(1, 10)), (Q(1), Q(1, 10))]
    assert 0 < m.roe.new_depth(*row, Q(1, 1000)) < 1
