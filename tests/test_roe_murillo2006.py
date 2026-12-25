"""The exact calculation quoted in section 12 of research/next-paper/derived-cfl/ROE_PRIOR_ART.md."""
import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "research/next-paper/derived-cfl/roe_murillo2006_check.py"


@pytest.fixture(scope="module")
def m():
    spec = importlib.util.spec_from_file_location("roe_murillo2006_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_entropy_fix_of_the_paper_does_not_act(m):
    assert m.A_U**2 == m.U[0]
    assert all(s > 0 for s in m.cell_speeds())                    # the smallest cell speeds, so no speed changes sign
    assert all(m.roe.wet(*e) for e in m.EDGES)


def test_step_70_can_make_a_depth_negative(m):
    assert all(m.gamma(*e) == 1 for e in m.EDGES)                 # (71) does not reduce the step
    depth = 1 - m.step70()*m.drained()
    assert -0.06 < depth < -0.04


def test_step_73_is_smaller_there(m):
    assert 0 < 1/m.drained() < m.step70()
