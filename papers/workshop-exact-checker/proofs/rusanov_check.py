"""Exact checks for the Rusanov proposition in rusanov_prop.tex.

Run: uv run python papers/workshop-exact-checker/proofs/rusanov_check.py

sympy is not a project dependency; if it is missing the script re-runs itself
under `uv run --with sympy`. Every number below is an exact rational.

What is checked (step numbers match rusanov_prop.tex):
  S1  lambda^2 F(uL, uR) = Ft(lambda uL, lambda uR) and lambda H(u) = G(lambda u),
      exactly, on a rational grid (the scaling step; by hand it is max(|l x|,|l y|)
      = l max(|x|,|y|) for l > 0).
  S2  the expansion G = y + (x^2 - z^2)/4 + M(y,z)(z-y)/2 - M(x,y)(y-x)/2, as a
      polynomial identity with M1, M2 free symbols.
  S3  on every closed cell (signs of x, y, z; order of |x| vs |y| and |y| vs |z|),
      G is a polynomial; its partials, written in A=|x|, B=|y|, C=|z|, satisfy
        dG/dx >= 0, dG/dz >= 0  and  dG/dy >= 1 - 3c,
      shown by exact vertex enumeration of the cell polytope in (A, B, C) with c = 1
      (the partials in x, z are homogeneous of degree 1 and dG/dy - 1 is too, so the
      bounds scale with c). The bound 1 - 3c is attained.
  S4  the family lambda = 1, a = (3c+1)/6: box, order, H(after) - H(before) = -(c-1/3)^2.
  S5  the lambda = 1, c = 1 example H(0,1/2,0) = 1/4 > H(0,1,0) = 0.
  S6  brute force: on rational grids, H from its definition (no G, no cells) is
      non-decreasing in each argument at c = 1/3 for several lambda, and fails at
      c = 1/3 + 1/100, 1/2, 1.
"""

from __future__ import annotations

import itertools
import os
import sys
from fractions import Fraction as Fr

try:
    import sympy as sp
except ImportError:  # re-run with sympy available, without touching the project deps
    if os.environ.get("RUSANOV_CHECK_REEXEC"):
        raise
    os.environ["RUSANOV_CHECK_REEXEC"] = "1"
    os.execvp("uv", ["uv", "run", "--with", "sympy>=1.12", "python", os.path.abspath(__file__)])

CHECKS = 0


def ok(cond: bool, what: str) -> None:
    global CHECKS
    if not cond:
        print("FAIL:", what)
        sys.exit(1)
    CHECKS += 1


# ---------------------------------------------------------------- definitions (exact, Fractions)
def f(u):
    return u * u / 2


def F(uL, uR):
    return (f(uL) + f(uR)) / 2 - max(abs(uL), abs(uR)) * (uR - uL) / 2


def H(lam, a, b, c):
    return b - lam * (F(b, c) - F(a, b))


def Ft(p, q):  # lambda^2 F in the scaled variables w = lambda u
    return (p * p + q * q) / 4 - max(abs(p), abs(q)) * (q - p) / 2


def G(x, y, z):  # lambda H in the scaled variables
    return y - (Ft(y, z) - Ft(x, y))


# ---------------------------------------------------------------- S1 scaling
def s1() -> None:
    vals = [Fr(k, 7) for k in range(-9, 10)]
    for lam in (Fr(1), Fr(2), Fr(1, 3), Fr(5, 4)):
        for uL, uR in itertools.product(vals, vals):
            ok(lam * lam * F(uL, uR) == Ft(lam * uL, lam * uR), "S1 flux scaling")
        for u in itertools.product(vals[::3], repeat=3):
            ok(lam * H(lam, *u) == G(*(lam * v for v in u)), "S1 H scaling")


# ---------------------------------------------------------------- S2 expansion
x, y, z, M1, M2, c = sp.symbols("x y z M1 M2 c", real=True)
A, B, C = sp.symbols("A B C", nonnegative=True)


def s2() -> None:
    Ftsym = lambda p, q, M: (p**2 + q**2) / 4 - M * (q - p) / 2  # noqa: E731
    lhs = y - (Ftsym(y, z, M2) - Ftsym(x, y, M1))
    rhs = y + (x**2 - z**2) / 4 + M2 * (z - y) / 2 - M1 * (y - x) / 2
    ok(sp.expand(lhs - rhs) == 0, "S2 expansion")


# ---------------------------------------------------------------- S3 cells
def vertices(halfspaces):
    """Vertices of {v in R^3 : g(v) >= 0 for g in halfspaces}, g linear in A, B, C."""
    out = set()
    for trio in itertools.combinations(halfspaces, 3):
        sol = sp.solve([sp.Eq(g, 0) for g in trio], [A, B, C], dict=True)
        if len(sol) != 1 or len(sol[0]) != 3:
            continue
        v = sol[0]
        if all(g.subs(v) >= 0 for g in halfspaces):
            out.add((v[A], v[B], v[C]))
    return out


def s3() -> None:
    box = [A, B, C, 1 - A, 1 - B, 1 - C]  # c = 1
    mins = {"x": [], "y": [], "z": []}
    ncells = 0
    for sx, sy, sz in itertools.product((1, -1), repeat=3):
        for xy_x_big, yz_z_big in itertools.product((True, False), repeat=2):
            ncells += 1
            Mxy = sx * x if xy_x_big else sy * y
            Myz = sz * z if yz_z_big else sy * y
            Gcell = y + (x**2 - z**2) / 4 + Myz * (z - y) / 2 - Mxy * (y - x) / 2
            cell = box + [A - B if xy_x_big else B - A, C - B if yz_z_big else B - C]
            verts = vertices(cell)
            ok(len(verts) >= 1, "S3 nonempty cell")
            sub = {x: sx * A, y: sy * B, z: sz * C}
            for var, key in ((x, "x"), (y, "y"), (z, "z")):
                d = sp.expand(sp.diff(Gcell, var).subs(sub))
                if key == "y":
                    d = sp.expand(d - 1)
                ok(d.as_poly(A, B, C).is_homogeneous and sp.Poly(d, A, B, C).total_degree() <= 1,
                   "S3 homogeneous linear")
                mins[key].append(min(d.subs(dict(zip((A, B, C), v))) for v in verts))
    ok(ncells == 32, "S3 32 cells")
    ok(min(mins["x"]) >= 0, "S3 dG/dx >= 0")
    ok(min(mins["z"]) >= 0, "S3 dG/dz >= 0")
    ok(min(mins["y"]) == -3, "S3 dG/dy >= 1 - 3c, attained")
    print(f"S3: 32 cells; min dG/dx = {min(mins['x'])}, min dG/dz = {min(mins['z'])}, "
          f"min (dG/dy - 1)/c = {min(mins['y'])}")


# ---------------------------------------------------------------- S4 family
def s4() -> None:
    a = (3 * c + 1) / 6
    ok(sp.expand(c - a - (c - sp.Rational(1, 3)) / 2) == 0, "S4 c - a = (c-1/3)/2")
    # lambda = 1, before (-a, a, -a), after (-a, c, -a); for c >= 1/3: 0 <= a <= c,
    # so max(|-a|, |a|) = a and max(|c|, |-a|) = c.
    Hs = lambda xx, yy, zz, Mxy, Myz: (  # noqa: E731
        yy + (xx**2 - zz**2) / 4 + Myz * (zz - yy) / 2 - Mxy * (yy - xx) / 2)
    before = Hs(-a, a, -a, a, a)
    after = Hs(-a, c, -a, c, c)
    ok(sp.expand(after - before + (c - sp.Rational(1, 3)) ** 2) == 0, "S4 drop = (c-1/3)^2")
    for cv in (Fr(1, 3), Fr(334, 1000), Fr(103, 300), Fr(1, 2), Fr(1), Fr(7, 2), Fr(100)):
        av = (3 * cv + 1) / 6
        ok(0 <= av <= cv, "S4 box and order")
        drop = H(Fr(1), -av, av, -av) - H(Fr(1), -av, cv, -av)
        ok(drop == (cv - Fr(1, 3)) ** 2, "S4 drop from the definition")
    print("S4: H(-a,a,-a) - H(-a,c,-a) = (c-1/3)^2 symbolically and at 7 rational c")


# ---------------------------------------------------------------- S5 simple example
def s5() -> None:
    lo, hi = H(Fr(1), Fr(0), Fr(1, 2), Fr(0)), H(Fr(1), Fr(0), Fr(1), Fr(0))
    ok(lo == Fr(1, 4) and hi == 0, "S5 values")
    print(f"S5: lambda=1: H(0,1/2,0) = {lo} > H(0,1,0) = {hi}")


# ---------------------------------------------------------------- S6 brute force
def violations(lam, cb, n, extra=()):
    grid = sorted({cb / lam * Fr(k, n) for k in range(-n, n + 1)} | {e / lam for e in extra})
    bad = 0
    for i, j, k in itertools.product(range(len(grid)), repeat=3):
        h = H(lam, grid[i], grid[j], grid[k])
        if i + 1 < len(grid) and H(lam, grid[i + 1], grid[j], grid[k]) < h:
            bad += 1
        if j + 1 < len(grid) and H(lam, grid[i], grid[j + 1], grid[k]) < h:
            bad += 1
        if k + 1 < len(grid) and H(lam, grid[i], grid[j], grid[k + 1]) < h:
            bad += 1
    return bad


def s6() -> None:
    third = Fr(1, 3)
    for lam in (Fr(1), Fr(2), Fr(1, 3)):
        v = violations(lam, third, 12)
        ok(v == 0, f"S6 monotone at c = 1/3, lambda = {lam}")
    print("S6: c = 1/3, 25^3 grid, lambda in {1, 2, 1/3}: 0 decreasing steps")
    # Just above 1/3 the decrease lives only where |x|, |z| < y <= c, a thin region a
    # uniform 25-point grid misses (it finds 0 steps at c = 103/300); adding +-a, with
    # a = (3c+1)/6 from the family, gives the grid points where it shows.
    for cb in (third + Fr(1, 100), Fr(1, 2), Fr(1)):
        a = (3 * cb + 1) / 6
        for lam in (Fr(1), Fr(2)):
            v0 = violations(lam, cb, 12)
            v = violations(lam, cb, 12, extra=(a, -a))
            ok(v > 0, f"S6 fails at c = {cb}, lambda = {lam}")
            print(f"S6: c = {cb}, lambda = {lam}: uniform 25^3 grid {v0} decreasing steps, "
                  f"with +-a added {v}")
    # the c = 1/3 grid with its own +-a (= +-1/3, already on it) and +-1/4 added stays monotone
    ok(violations(Fr(1), third, 12, extra=(Fr(1, 4), Fr(-1, 4), Fr(1, 5))) == 0, "S6 1/3 extra")


if __name__ == "__main__":
    s1()
    s2()
    s3()
    s4()
    s5()
    s6()
    print(f"all {CHECKS} checks passed")
