"""Calculation behind section 12 of ROE_PRIOR_ART.md: the step (70)-(71) of the 2006 paper can empty a cell. It is ours, not the paper's.

Run: python3 research/next-paper/derived-cfl/roe_murillo2006_check.py      (standard library only, under a second)

Mesh: an equilateral triangle C and its three neighbours, equal areas A, edge length l, flat bottom, g = 1, no solute gradient.
C meets U through the edge with outward normal -x, and D through the two edges with outward normals (1/2, +-sqrt(3)/2). All
velocities point along x. Each edge is then a 1D Roe problem in the normal velocities; the shear wave carries no depth.
Rule (73) equals (49) of the JCP 2009 paper; its calculations are in roe_murillo2009_check.py.
"""
import importlib.util
from fractions import Fraction as Q
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_roe2010b", Path(__file__).with_name("roe_murillo2010_check.py"))
roe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(roe)

A_U = Q(71, 97)                                    # sqrt of U's depth; (A_U^2 + 1)/2 = (85/97)^2, so every root is rational
U, C, D = (A_U**2, Q(3, 4)), (Q(1), Q(21, 5)), (Q(1), Q(21, 10))       # (depth, velocity along x)
C_HALF, D_HALF = (C[0], C[1]/2), (D[0], D[1]/2)    # normal velocities at the two edges with D
EDGES = [(U, C), (C_HALF, D_HALF), (C_HALF, D_HALF)]


def gamma(L, R):
    """(71) for the depth; with a constant concentration the solute part is the same number."""
    jump = abs(R[0] - L[0])
    return min(L[0], R[0], jump)/jump if jump else Q(1)


def step70():
    """(70) without source terms, as dt*l/A, over the interior edges."""
    return min(gamma(L, R)/max(abs(x) for x in roe.face(L, R)[:2]) for L, R in EDGES)


def drained():
    """Depth C loses per unit dt*l/A: right-going waves from U, left-going waves at the two edges with D."""
    l1, l2, a1, a2 = roe.face(U, C)
    m1, m2, b1, b2 = roe.face(C_HALF, D_HALF)
    return max(l1, 0)*a1 + max(l2, 0)*a2 + 2*(min(m1, 0)*b1 + min(m2, 0)*b2)


def cell_speeds():
    """v - sqrt(h) in the normal direction on both sides of each edge, with sqrt(h) given exactly."""
    return [U[1] - A_U, C[1] - 1, C_HALF[1] - 1, D_HALF[1] - 1]


if __name__ == "__main__":
    dt = step70()
    print("(70): dt*l/A", dt, float(dt), "| gamma", [str(gamma(*e)) for e in EDGES])
    print("new depth of C", 1 - dt*drained(), float(1 - dt*drained()))
    print("(73): dt*l/A", 1/drained(), float(1/drained()))
