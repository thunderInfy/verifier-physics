"""Exact test of the Rusanov Euler step in RESULT.md, written from the scheme and not from the Lean file.
Usage: python3 -I research/euler-positivity/check.py [STATES]     (default 8000 random states)

A cell is given by (u, c, p) and has rho = gamma p / c^2, so all speeds are rational and nothing is rounded."""
import itertools
import random
import sys
from fractions import Fraction as Q

# The number in the `#guard` at the end of the Lean file: the same digest, computed there from the Lean `step`.
LEAN_DIGEST = 750710002636788985


def cell(g, u, c, p):
    rho = g * p / c**2
    return rho, rho * u, p / (g - 1) + rho * u * u / 2


def pressure(g, U):
    rho, m, E = U
    return (g - 1) * (E - m * m / (2 * rho))


def flux(g, U):
    rho, m, E = U
    u, p = m / rho, pressure(g, U)
    return m, m * u + p, u * (E + p)


def step(g, lam, cells, viscosity=Q(1, 2), sound=True):
    """One step of the periodic grid of (u, c, p) cells. The two options give the wrong variants."""
    n = len(cells)
    U = [cell(g, *t) for t in cells]
    F = [flux(g, w) for w in U]
    s = [abs(u) + (c if sound else 0) for u, c, _ in cells]
    face = []
    for j in range(n):
        k = (j + 1) % n
        a = max(s[j], s[k])
        face.append([(F[j][d] + F[k][d]) / 2 - viscosity * a * (U[k][d] - U[j][d]) for d in range(3)])
    return [tuple(U[i][d] - lam * (face[i][d] - face[i - 1][d]) for d in range(3)) for i in range(n)]


def bad(g, new):
    """'density' or 'pressure' if some new cell has one that is not positive, else None."""
    if any(U[0] <= 0 for U in new):
        return "density"
    return "pressure" if any(pressure(g, U) <= 0 for U in new) else None


def top(cells):
    return max(abs(u) + c for u, c, _ in cells)


def size(rng, e):
    return Q(rng.randint(1, 99), rng.randint(1, 99)) * Q(10) ** rng.randint(-e, e)


def random_state(rng):
    g = 1 + size(rng, 2)
    cells = []
    for _ in range(rng.randint(1, 5)):
        cells.append((rng.choice((-1, 0, 1, 1, -1)) * size(rng, 3), size(rng, 3), size(rng, 6)))
    if rng.random() < Q(1, 2):  # every cell at the largest speed: the coefficient of U_i is then 0
        S = top(cells)
        cells = [(u, S - abs(u), p) for u, _, p in cells]
    return g, cells


def count(states, C, **variant):
    """How many random states lose density or pressure at lam * max s = C."""
    out = {"density": 0, "pressure": 0}
    for g, cells in states:
        b = bad(g, step(g, C / top(cells), cells, **variant))
        if b:
            out[b] += 1
    return out


def witness(g, lam, C, e, n):
    """Gas at rest, all sound speeds C / lam, density 1 in cell 0 and e in the others."""
    S = C / lam
    return [(Q(0), S, (1 if j == 0 else e) * S * S / g) for j in range(n)]


def rest_with_a_pressure_jump():
    """gamma = 7/5, u = 0, c = 1, p = 1, 1, 100: the variant without a sound speed has no viscosity here."""
    return Q(7, 5), [(Q(0), Q(1), Q(1)), (Q(0), Q(1), Q(1)), (Q(0), Q(1), Q(100))]


def digest():
    h, M = 0, 2**61 - 1
    six = [(Q(0), Q(1), Q(1)), (Q(3), Q(1, 2), Q(2)), (Q(-5, 2), Q(1), Q(1, 3)), (Q(1, 7), Q(3), Q(10)),
           (Q(-1), Q(2, 5), Q(1, 100)), (Q(2), Q(3, 2), Q(7))]
    for cells in itertools.product(six, repeat=3):
        for new in step(Q(7, 5), Q(2, 7), cells):
            for x in new:
                h = ((h * 1000003 + x.numerator % M) * 1000003 + x.denominator) % M
    return h


def main(n):
    rng = random.Random(1)
    states = [random_state(rng) for _ in range(n)]
    print(f"{n} random states, N = 1..5; states with a density or pressure <= 0 after one step:")
    print("  the scheme, lam * max s = 1:            ", count(states, Q(1)))
    print("  the scheme, lam * max s = 11/10:        ", count(states, Q(11, 10)))
    print("  viscosity a instead of a/2, at 1:       ", count(states, Q(1), viscosity=Q(1)))
    print("  viscosity a instead of a/2, at 1/2:     ", count(states, Q(1, 2), viscosity=Q(1)))
    print("  a from |u| only, lam * max(|u|+c) = 1:  ", count(states, Q(1), sound=False))
    C = 1 + Q(1, 10**6)
    e = (C - 1) / (2 * C)
    for N in (1, 2, 3, 4, 7):
        cells = witness(Q(7, 5), Q(1, 3), C, e, N)
        print(f"  witness, C = 1 + 1e-6, N = {N}: new density of cell 0 = {step(Q(7, 5), Q(1, 3), cells)[0][0]}")
    g, cells = rest_with_a_pressure_jump()
    print("  gas at rest, p = 1, 1, 100, a from |u|: new pressures",
          [str(pressure(g, U)) for U in step(g, Q(1), cells, sound=False)])
    print("digest of the step on 216 states:", digest(), "(Lean:", LEAN_DIGEST, ")")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
