"""Exact test of the upwind (Rusanov) step for 1D Maxwell in RESULT.md, written from the scheme and not from the Lean file.
Usage: python3 -I research/maxwell-energy/check.py [STATES]     (default 100 random states for each N and nu)

All numbers are fractions, so nothing is rounded. A state is a list of (E, B); nu = c lam."""
import itertools
import random
import sys
from fractions import Fraction as Q

SIZES = (1, 2, 3, 4, 5, 8)
NUS = (Q(1, 10), Q(1, 2), Q(9, 10), Q(1), 1 + Q(1, 10**6), Q(3, 2), Q(3))
LABEL = {1 + Q(1, 10**6): "1+1e-6"}
# The number in the `#guard` at the end of the Lean file: the same digest, computed there from the Lean `step`.
LEAN_DIGEST = 687765455785948982


def step(c, lam, U, viscosity=Q(1, 2)):
    """One forward Euler step on the periodic grid. The viscosity term is `viscosity * c * jump`; 1/2 is the scheme."""
    n = len(U)
    F = [(c * c * B, E) for E, B in U]
    face = []
    for j in range(n):
        k = (j + 1) % n
        face.append([(F[j][d] + F[k][d]) / 2 - viscosity * c * (U[k][d] - U[j][d]) for d in (0, 1)])
    return [tuple(U[i][d] - lam * (face[i][d] - face[i - 1][d]) for d in (0, 1)) for i in range(n)]


def energy(c, U, weight=True):
    """sum (E^2 + c^2 B^2) / 2; weight=False leaves out the factor c^2."""
    return sum(E * E + (c * c if weight else 1) * B * B for E, B in U) / 2


def predicted(c, lam, U):
    """The right side of the balance."""
    n, nu = len(U), c * lam
    w = [E + c * B for E, B in U]
    v = [E - c * B for E, B in U]
    return -nu * (1 - nu) / 4 * sum((w[i] - w[i - 1]) ** 2 + (v[(i + 1) % n] - v[i]) ** 2 for i in range(n))


def number(rng):
    return Q(rng.randint(-99, 99), rng.randint(1, 20))


def random_state(rng, n):
    """(c, U) with c > 0 and c != 1."""
    c = Q(rng.choice([k for k in range(1, 60) if k != 12]), 12)
    return c, [(number(rng), number(rng)) for _ in range(n)]


def count(rng, n, nu, states, viscosity=Q(1, 2), weight=True):
    """(states where the balance fails, states whose energy grows)."""
    wrong = grows = 0
    for _ in range(states):
        c, U = random_state(rng, n)
        change = energy(c, step(c, nu / c, U, viscosity), weight) - energy(c, U, weight)
        wrong += change != predicted(c, nu / c, U)
        grows += change > 0
    return wrong, grows


def spike(n):
    """E = 1 in cell 0, everything else zero: the witness of the Lean file."""
    return [(Q(j == 0), Q(0)) for j in range(n)]


def change(c, nu, U, **variant):
    weight = variant.pop("weight", True)
    return energy(c, step(c, nu / c, U, **variant), weight) - energy(c, U, weight)


def rk(c, lam, U, order):
    def mix(a, V, b, W):
        return [(a * p[0] + b * q[0], a * p[1] + b * q[1]) for p, q in zip(V, W)]
    two = step(c, lam, step(c, lam, U))
    if order == 2:
        return mix(Q(1, 2), U, Q(1, 2), two)
    return mix(Q(1, 3), U, Q(2, 3), step(c, lam, mix(Q(3, 4), U, Q(1, 4), two)))


# A wave of w alone (v = 0) with period 4, which the scheme with half the viscosity amplifies for nu > 4/5.
def wave4(c):
    return [(Q(x), Q(x) / c) for x in (1, 0, -1, 0)]


# A triangle wave of w alone (v = 0) on 12 cells: longer, so half the viscosity already amplifies it at nu = 3/5.
def triangle12(c):
    return [(Q(min(i, 12 - i), 2), Q(min(i, 12 - i), 2) / c) for i in range(12)]


def digest():
    h, M = 0, 2**61 - 1
    five = [(Q(0), Q(0)), (Q(1), Q(0)), (Q(-2), Q(1, 3)), (Q(5, 7), Q(-4)), (Q(1, 10), Q(9, 4))]
    c = Q(3, 2)
    for U in itertools.product(five, repeat=3):
        new = step(c, Q(2, 7), list(U))
        for x in [x for q in new for x in q] + [energy(c, new)]:
            h = ((h * 1000003 + x.numerator % M) * 1000003 + x.denominator) % M
    return h


def main(states):
    rng = random.Random(1)
    variants = [("the scheme", {}), ("wrong: viscosity c/4", {"viscosity": Q(1, 4)}),
                ("wrong: energy without c^2", {"weight": False})]
    print(f"{states} random states for each entry: (states where the balance fails, states whose energy grows)")
    for name, options in variants:
        print(name)
        print("  nu      " + "".join(f"{'N = ' + str(n):>12}" for n in SIZES))
        for nu in NUS:
            row = [count(rng, n, nu, states, **options) for n in SIZES]
            print(f"  {LABEL.get(nu, str(nu)):<8}" + "".join(f"{str(r):>12}" for r in row))
    nu = 1 + Q(1, 10**6)
    print("spike, c = 3, nu = 1 + 1e-6, change of the energy:", {n: str(change(Q(3), nu, spike(n))) for n in SIZES})
    c = Q(3)
    print("viscosity c/4, period-4 wave, c = 3, change at nu = 3/5, 4/5, 9/10, 1:",
          [str(change(c, nu, wave4(c), viscosity=Q(1, 4))) for nu in (Q(3, 5), Q(4, 5), Q(9, 10), Q(1))])
    print("viscosity c/4, triangle wave on 12 cells, c = 3, change at nu = 1/2, 3/5:",
          [str(change(c, nu, triangle12(c), viscosity=Q(1, 4))) for nu in (Q(1, 2), Q(3, 5))])
    U = [(Q(0), Q(j == 0)) for j in range(4)]
    print("energy without c^2, B = 1 in one of 4 cells, c = 3, change at nu = 1/4, 1/3, 1/2, 1:",
          [str(change(c, nu, U, weight=False)) for nu in (Q(1, 4), Q(1, 3), Q(1, 2), Q(1))])
    for order in (2, 3):
        grows = {}
        for nu in (Q(1, 2), Q(1), Q(3, 2)):
            grows[str(nu)] = 0
            for _ in range(states):
                c, U = random_state(rng, rng.choice(SIZES))
                grows[str(nu)] += energy(c, rk(c, nu / c, U, order)) > energy(c, U)
        print(f"SSP-RK{order}: states whose energy grows, by nu:", grows)
    print("digest of the step on 125 states:", digest(), "(Lean:", LEAN_DIGEST, ")")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
