"""Enclose three periodic first-order Roe steps in real arithmetic. See ROE_LATER.md."""

from fractions import Fraction as Q
from math import ceil, floor, isqrt
from typing import NamedTuple


class Interval(NamedTuple):
    lo: Q
    hi: Q

    def __add__(self, other):
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other):
        return Interval(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self, other):
        products = [x * y for x in self for y in other]
        return Interval(min(products), max(products))

    def __truediv__(self, other):
        if other.lo <= 0:
            raise ValueError("expected a strictly positive denominator")
        return self * Interval(Q(1) / other.hi, Q(1) / other.lo)

    def sqrt(self):
        if self.lo < 0:
            raise ValueError("negative radicand")
        scale = 10**12
        lower = isqrt(floor(self.lo * scale**2))
        upper = isqrt(floor(self.hi * scale**2)) + 1
        return Interval(Q(lower, scale), Q(upper, scale))

    def thousandths(self):
        return floor(self.lo * 1000), ceil(self.hi * 1000)


def point(x):
    return Interval(Q(x), Q(x))


def step(grid, dt, initial):
    if dt < 0 or any(h.lo <= 0 for h, m in grid):
        raise ValueError("invalid step input")
    c = [h.sqrt() for h, m in grid]
    u = [m / h for h, m in grid]
    cfl = dt * max(max(-v.lo, v.hi) + z.hi for v, z in zip(u, c))
    if cfl >= Q(1, 2):
        raise ValueError("strict state CFL bound failed")

    # Read every face from the same input, accumulating into a separate copy.
    result = [list(cell) for cell in grid]
    speeds = []
    two, time = point(2), point(dt)
    for i, (hl, ml) in enumerate(grid):
        j = (i + 1) % len(grid)
        hr, mr = grid[j]
        if initial and (u[j] - u[i]).hi >= 2 * (c[i] + c[j]).lo:
            raise ValueError("initial wetness bound failed")
        w = (ml / c[i] + mr / c[j]) / (c[i] + c[j])
        b = ((hl + hr) / two).sqrt()
        s1, s2 = w - b, w + b
        speeds.append((s1, s2))
        dh, dm = hr - hl, mr - ml
        a1 = (s2 * dh - dm) / (two * b)
        a2 = (dm - s1 * dh) / (two * b)
        for s, a in ((s1, a1), (s2, a2)):
            for cell, part in ((i, min), (j, max)):
                weight = time * Interval(part(s.lo, Q(0)), part(s.hi, Q(0)))
                result[cell][0] -= weight * a
                result[cell][1] -= weight * (s * a)

    print("state CFL upper", ceil(1000 * cfl))
    print("speeds", [[s.thousandths() for s in pair] for pair in speeds])
    print("output (h, m)", [[x.thousandths() for x in cell] for cell in result])
    return result


def verify():
    grid = [(point(h), point(m)) for h, m in ((1, 0), (1, -4), (3, 4))]
    print("All bounds in thousandths. Cells and right faces in index order.")
    for n, dt in enumerate((Q(1, 11), Q(1, 13), Q(1, 24))):
        grid = step(grid, dt, initial=(n == 0))
    if grid[1][0].hi >= 0 or min(grid[0][0].lo, grid[2][0].lo) <= 0:
        raise ValueError("terminal depth bounds failed")
    print("PASS")


if __name__ == "__main__":
    verify()
