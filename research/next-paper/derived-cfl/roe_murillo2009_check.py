"""Calculations behind sections 9 and 11 of ROE_PRIOR_ART.md (g = 1, flat bottom, 1D). They are ours, not the papers'.

Run: python3 research/next-paper/derived-cfl/roe_murillo2009_check.py      (standard library only, under a second)
Everything is in exact fractions. States are (depth, velocity).
"""
import importlib.util
from fractions import Fraction as Q
from math import inf
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_roe2010", Path(__file__).with_name("roe_murillo2010_check.py"))
roe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(roe)

ROW7 = [(Q(1), Q(-1)), (Q(1), Q(5, 2)), (Q(1), Q(-1))]      # the row of section 7


def losses(L, C, R):
    """Depth the middle cell loses through its left and its right face, per unit dt/dx (negative: it gains)."""
    l1, l2, a1, a2 = roe.face(L, C)
    m1, m2, b1, b2 = roe.face(C, R)
    return max(l1, 0)*a1 + max(l2, 0)*a2, min(m1, 0)*b1 + min(m2, 0)*b2


def step49(L, C, R):
    """Reference step (49) of the JCP 2009 paper, as dt/dx: depth over the sum of the draining contributions only."""
    drain = sum(max(x, Q(0)) for x in losses(L, C, R))
    return C[0]/drain if drain else inf


def courant(cells):
    """(101) of the 2007 paper with CFL = 1 and no source terms, as dt/dx."""
    return min(1/max(abs(x) for x in roe.face(L, R)[:2]) for L, R in zip(cells, cells[1:]))


def edge_cell(eps=Q(1, 10**6)):
    """The near-worst wet face of `pair76`, with the right state repeated behind it."""
    t = Q(1407, 2500)
    a = (2*t*t - 4*t + 1)/(2*t*t - 1)
    r = 1 + t*(a - 1)
    dv = 2*(a + 1)*(1 - eps)
    vl = r - eps - dv/(a + 1)
    return [(a*a, vl), (Q(1), vl + dv), (Q(1), vl + dv)]


def supercritical_cell():
    """Second cell of section 8's supercritical row, with the 2016 limit (214) at its left face."""
    row = roe.supercritical_row()[:3]
    (hl, vl), (h, v) = row[:2]
    return row, h/(h*v - hl*vl)


if __name__ == "__main__":
    row = edge_cell()
    c = step49(*row)*roe.speed(row)
    assert all(roe.wet(*p) for p in zip(row, row[1:]))
    assert roe.cubic(c) > 0 > roe.cubic(c - Q(1, 10**4))
    print("(49) near its least value, as a state CFL number:", float(c))

    dt = courant(ROW7)
    print("section 7's row, (101): dt/dx", dt, "| new depth", roe.new_depth(*ROW7, dt))
    print("section 7's row, (49): dt/dx", step49(*ROW7), "| (76):", roe.step83(ROW7), "| new depth", roe.new_depth(*ROW7, step49(*ROW7)))

    row, d214 = supercritical_cell()
    print("supercritical cell: (49)", step49(*row), "= (214)", d214, "| losses", *losses(*row))

    row = [(Q(1), Q(-1, 10)), (Q(1), Q(1, 10)), (Q(1), Q(1, 10))]
    print("equal depths, small expansion: new depth at dt/dx = 1/1000:", roe.new_depth(*row, Q(1, 1000)))
