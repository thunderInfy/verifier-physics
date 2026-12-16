"""Scalar Burgers Riemann problems: exact cell averages of the entropy solution (physverify/schemes/scalar_riemann.py)."""

from fractions import Fraction as Q

import numpy as np
import pytest

from physverify.schemes.scalar_riemann import burgers_riemann_averages as averages

CASES = [(Q(2), Q(1)), (Q(1), Q(2)), (Q(-1), Q(2)), (Q(1), Q(-1)), (Q(-2), Q(-1)), (Q(3, 2), Q(3, 2))]


def _edges(a, b, n):
    return [a + (b - a) * Q(j, n) for j in range(n + 1)]


@pytest.mark.parametrize("uL,uR", CASES)
def test_averages_integrate_to_the_exact_total(uL, uR):
    """sum_j ubar_j dx_j = integral of u0 - t*(f(u(b)) - f(u(a))): the conservation identity with the boundary
    fluxes, while the waves are inside [a, b]. Exact, on uneven cells too."""
    x0, t, a, b = Q(1, 3), Q(1, 7), Q(-1), Q(2)
    for edges in (_edges(a, b, 37), sorted(set(_edges(a, b, 11) + _edges(a, b, 13)))):
        avg = averages(edges, t, uL, uR, x0)
        assert all(isinstance(v, Q) for v in avg)
        total = sum(v * (r - l) for v, l, r in zip(avg, edges, edges[1:]))
        assert total == uL * (x0 - a) + uR * (b - x0) - t * (uR ** 2 / 2 - uL ** 2 / 2)


def test_the_shock_cell_gets_the_split():
    """(2, 1) from x0 = 0: shock at 3/2 at t = 1; the cell [5/4, 9/4] is 1/4 at uL = 2 and 3/4 at uR = 1."""
    edges = [Q(1, 4), Q(5, 4), Q(9, 4), Q(13, 4)]
    assert averages(edges, Q(1), Q(2), Q(1)) == [Q(2), Q(5, 4), Q(1)]
    # the shock on a cell interface: no cell is split
    assert averages([Q(1, 2), Q(3, 2), Q(5, 2)], Q(1), Q(2), Q(1)) == [Q(2), Q(1)]


def test_fan_edge_cells_by_hand():
    """(1, 2) from x0 = 0 at t = 1, fan on [1, 2]. Cell [3/4, 5/4]: 1/4 of u = 1, then the integral of y from 1 to
    5/4 = (25/16 - 1)/2 = 9/32; total 17/32 over 1/2: 17/16. Cell [7/4, 9/4]: (4 - 49/16)/2 = 15/32 and 1/4 of
    u = 2; total 31/32 over 1/2: 31/16. (-1, 2), fan on [-1, 2]: cell [-3/2, -1/2] is -1/2 plus the integral of y
    from -1 to -1/2 = (1/4 - 1)/2 = -3/8; average -7/8."""
    assert averages([Q(3, 4), Q(5, 4)], Q(1), Q(1), Q(2)) == [Q(17, 16)]
    assert averages([Q(7, 4), Q(9, 4)], Q(1), Q(1), Q(2)) == [Q(31, 16)]
    assert averages([Q(-3, 2), Q(-1, 2)], Q(1), Q(-1), Q(2)) == [Q(-7, 8)]


def test_inside_the_fan_the_average_is_the_midpoint_value():
    """u = (x - x0)/t is linear in the fan, so a cell inside it averages to its midpoint's value."""
    x0, t = Q(1, 2), Q(1, 7)
    edges = _edges(x0 - t, x0 + 2 * t, 9)
    assert averages(edges, t, Q(-1), Q(2), x0) == [((l + r) / 2 - x0) / t for l, r in zip(edges, edges[1:])]


def test_time_zero_is_the_step_and_cells_outside_the_waves_are_the_far_field():
    assert averages([Q(-1), Q(-1, 2), Q(1, 2), Q(1)], 0, Q(-1), Q(2)) == [Q(-1), Q(1, 2), Q(2)]
    with pytest.raises(ValueError):
        averages([Q(0), Q(1)], -1, Q(1), Q(2))
    avg = averages(_edges(Q(0), Q(1), 20), Q(1, 7), Q(2), Q(1), Q(1, 2))
    assert avg[:10] == [Q(2)] * 10 and avg[-5:] == [Q(1)] * 5


@pytest.mark.parametrize("uL,uR", CASES[:4])
def test_floats_match_fine_midpoint_quadrature_of_the_point_values(uL, uR):
    """Float inputs give floats; against a fine midpoint rule on the point solution they agree to the rule's error."""
    uL, uR, x0, t, n, sub = float(uL), float(uR), 0.5, 1 / 7, 50, 4000
    edges = np.arange(n + 1) / n
    avg = np.array(averages(edges, t, uL, uR, x0))
    x = (np.arange(n)[:, None] + (np.arange(sub)[None, :] + 0.5) / sub) / n
    xi = (x - x0) / t
    if uL > uR:
        u = np.where(xi < (uL + uR) / 2, uL, uR)
    else:
        u = np.clip(xi, uL, uR)
    assert np.max(np.abs(avg - u.mean(axis=1))) < 2 * abs(uL - uR) / sub
