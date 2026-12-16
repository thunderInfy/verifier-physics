"""Scalar Burgers Riemann problems through the shock: exact cell averages of the entropy solution.

For u_t + (u^2/2)_x = 0 with u = uL for x < x0 and u = uR for x > x0 at t = 0, the entropy solution is
- uL > uR: a shock at the Rankine-Hugoniot speed s = (uL + uR)/2;
- uL < uR: the centred rarefaction u = (x - x0)/t on [x0 + uL t, x0 + uR t], constant outside;
- uL = uR: the constant.
It is piecewise constant and piecewise linear in x, so its integral over a cell has a closed form. Fed Fractions,
`burgers_riemann_averages` is exact.
"""

from __future__ import annotations


def burgers_riemann_primitive(x, t, uL, uR, x0=0):
    """A primitive G(x) of the entropy solution u(., t) in x: G' = u and G is continuous, so
    G(b) - G(a) is the integral of u(., t) over [a, b]. Closed form on each piece."""
    xi = x - x0
    if t == 0 or uL == uR:
        return uL * xi if xi <= 0 else uR * xi
    if uL > uR:
        p = (uL + uR) / 2 * t                    # the shock's displacement
        return uL * xi if xi <= p else uL * p + uR * (xi - p)
    a, b = uL * t, uR * t                         # the fan's edges, relative to x0
    if xi <= a:
        return uL * xi
    if xi <= b:
        return uL * a + (xi * xi - a * a) / (2 * t)
    return uL * a + (b * b - a * a) / (2 * t) + uR * (xi - b)


def burgers_riemann_averages(edges, t, uL, uR, x0=0) -> list:
    """The exact cell average of the entropy solution at time t >= 0 over each cell [edges[j], edges[j+1]]
    (edges increasing, any spacing): (G(edges[j+1]) - G(edges[j])) / (edges[j+1] - edges[j]) with G the closed-form
    primitive above. No point values, no quadrature: with Fraction inputs the averages are exact rationals."""
    if t < 0:
        raise ValueError("t must be >= 0")
    G = [burgers_riemann_primitive(x, t, uL, uR, x0) for x in edges]
    return [(G[j + 1] - G[j]) / (edges[j + 1] - edges[j]) for j in range(len(edges) - 1)]
