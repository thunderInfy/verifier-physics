"""The exact step limits when the flux is any function: data just below and just above each limit, in fractions.

    uv run python research/milestone-order2/any_flux.py [ROUNDS]      (default 2000 random data sets per row)

The proof is Lean, exact-limit-lean/AnyFlux.lean. This script has its own step, written from the formula, and takes
nothing from the Lean text. A flux is a table of its values at the cell values. If the bound C holds between every two
entries of the table, it holds for the function that is linear between them and constant outside.

For each row of LIMITS (a limiter, all fluxes or the convex ones, range or total variation):

above   at limit + 1/1000 the data of the proof break the property;
below   at limit - 1/1000 the data of the proof, for 81 pairs (r, rho), and random data all keep it.

"Below" is a test on these data and not a proof. ANY_FLUX.md has the statements.
"""
import random
import sys
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EPS = Fr(1, 1000)
RATIOS = (EPS, Fr(1, 4), Fr(21, 44), Fr(1, 2), Fr(3, 4), Fr(1), Fr(3, 2), Fr(2), Fr(4))


def minmod(r):
    return max(Fr(0), min(Fr(1), r))


def van_leer(r):
    return 2 * r / (1 + r) if r > 0 else Fr(0)


def koren(r):
    return max(Fr(0), min(2 * r, (1 + 2 * r) / 3, Fr(2)))


def py_superbee(r):
    return max(Fr(0), min(Fr(1), 2 * r))


def quad(r):
    return min(r * r, Fr(1)) if r > 0 else Fr(0)


def half(r):
    return min(r / 2, Fr(1)) if r > 0 else Fr(0)


def cut(r):
    return r if 0 < r <= 1 else Fr(0)


# (limiter, convex fluxes only, property): the limit to six digits, a function of C that is 0 at the limit and positive
# above it, and the ratios of the data that fail above it: rho for the range data, (r, rho) for the other data.
LIMITS = {
    (minmod, False, "range"): ("0.875", lambda c: c - Fr(7, 8), 1),
    (van_leer, False, "range"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (koren, False, "range"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (py_superbee, False, "range"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (quad, False, "range"): ("0.875", lambda c: c - Fr(7, 8), 1),
    (half, False, "range"): ("0.9375", lambda c: c - Fr(15, 16), 1),
    (cut, False, "range"): ("0.875", lambda c: c - Fr(7, 8), 1),
    (minmod, False, "tv"): ("0.866025", lambda c: c * c - Fr(3, 4), (1, 1)),
    (van_leer, False, "tv"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (koren, False, "tv"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (py_superbee, False, "tv"): ("0.707107", lambda c: c * c - Fr(1, 2), (2, Fr(1, 2))),
    (quad, False, "tv"): ("0.845152", lambda c: Fr(1, 256) - (Fr(7, 8) - c) * c * (1 - c), (Fr(21, 44), 1)),
    (half, False, "tv"): ("0.897916", lambda c: (2 * c + 3) ** 2 - 23, (Fr(1, 2), 1)),
    (cut, False, "tv"): ("0.75", lambda c: c - Fr(3, 4), (2, 1)),
    (minmod, True, "tv"): ("0.875", lambda c: c - Fr(7, 8), 1),
    (van_leer, True, "tv"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (koren, True, "tv"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (py_superbee, True, "tv"): ("0.75", lambda c: c - Fr(3, 4), EPS),
    (quad, True, "tv"): ("0.875", lambda c: c - Fr(7, 8), 1),
    (half, True, "tv"): ("0.9375", lambda c: c - Fr(15, 16), 1),
    (cut, True, "tv"): ("0.792893", lambda c: 2 - (3 - 2 * c) ** 2, (2, 1)),
}


def step(u, f, nu, phi):
    """One step on periodic cells `u`, with the flux `f` given as a dictionary."""
    n = len(u)
    upwind, second = [], []  # the parts of the numerical flux at the interface right of each cell
    for j in range(n):
        here, there = u[j], u[(j + 1) % n]
        if here == there:
            upwind.append(f[here])
            second.append(Fr(0))
            continue
        speed = (f[there] - f[here]) / (there - here)
        behind = here - u[j - 1] if speed > 0 else u[(j + 2) % n] - there
        courant = nu * abs(speed)
        upwind.append(f[here] if speed > 0 else f[there])
        second.append(courant * (1 - courant) / 2 * phi(behind / (there - here)) * (there - here))
    return [u[i] - nu * (upwind[i] - upwind[i - 1]) - (second[i] - second[i - 1]) for i in range(n)]


def tv(u):
    return sum(abs(u[i] - u[i - 1]) for i in range(len(u)))


def keeps(what, u, v):
    if what == "tv":
        return tv(v) <= tv(u)
    n = len(u)
    return all(min(w) <= v[i] <= max(w) for i in range(n) for w in [(u[i - 1], u[i], u[(i + 1) % n])])


def flux(points, slopes):
    """The table with the given slopes between the sorted points, 0 at the first."""
    f = {points[0]: Fr(0)}
    for a, b, s in zip(points, points[1:], slopes):
        f[b] = f[a] + s * (b - a)
    return f


def bounded(f, nu, c):
    return all(nu * abs(f[x] - f[y]) <= c * abs(x - y) for x in f for y in f)


def is_convex(f):
    xs = sorted(f)
    slopes = [(f[b] - f[a]) / (b - a) for a, b in zip(xs, xs[1:])]
    return slopes == sorted(slopes)


def range_data(rho, c):
    """Falling: a jump rho with speed c, then a jump 1 with speed 1/2. The flux is convex."""
    top = 1 + Fr(rho)
    return [top, top, top, Fr(1), Fr(0), Fr(0)], flux([Fr(0), Fr(1), top], [Fr(1, 2), c])


def tv_data(r, rho, c, last):
    """Rising: jumps r, 1, 1/rho with speeds -1/2, c, last. The flux is convex if last = c."""
    a, b, d = Fr(r), 1 + Fr(r), 1 + Fr(r) + 1 / Fr(rho)
    return [Fr(0)] * 3 + [a, b] + [d] * 3, flux([Fr(0), a, b, d], [Fr(-1, 2), c, last])


def proof_data(ratios, c, convex):
    return tv_data(*ratios, c, c if convex else Fr(1, 2)) if isinstance(ratios, tuple) else range_data(ratios, c)


def random_data(rng, c, convex):
    """Few cell values, so equal cells and repeated values occur. Many slopes are +-c or 1/2."""
    pool = [Fr(rng.randint(-12, 12), rng.choice((1, 2, 3))) for _ in range(rng.randint(2, 6))]
    u = [rng.choice(pool) for _ in range(rng.randint(3, 9))]
    if rng.random() < 0.5:
        u.sort()
    points = sorted(set(u))
    slopes = [rng.choice((c, c, -c, Fr(1, 2), Fr(-1, 2), c * Fr(rng.randint(-8, 8), 8))) for _ in points[1:]]
    nu = rng.choice((Fr(1), Fr(1, 3), Fr(5, 2)))
    f = flux(points, sorted(slopes) if convex else slopes)
    return u, {x: y / nu for x, y in f.items()}, nu


def run(what, u, f, nu, phi, c, convex):
    """Does the property hold for one step? The flux is checked first."""
    if not bounded(f, nu, c) or convex and not is_convex(f):
        raise ValueError("the flux is not allowed")
    return keeps(what, u, step(u, f, nu, phi))


def check_row(key, rounds, rng):
    """(fails above, data sets below, how many of them fail)."""
    phi, convex, what = key
    digits, sign, ratios = LIMITS[key]
    limit = Fr(digits)
    if not sign(limit - Fr(1, 10**6)) < 0 < sign(limit + Fr(1, 10**6)):
        raise ValueError(f"the digits of {phi.__name__} are wrong")
    above, below = limit + EPS, limit - EPS
    fails = not run(what, *proof_data(ratios, above, convex), Fr(1), phi, above, convex)
    data = [(*proof_data(x, below, convex), Fr(1)) for x in (*RATIOS, *((r, rho) for r in RATIOS for rho in RATIOS))]
    data += [random_data(rng, below, convex) for _ in range(rounds)]
    return fails, len(data), sum(not run(what, *d, phi, below, convex) for d in data)


def burgers_differences(rounds, rng):
    """With f = x^2/2 the step is the vendored PyClaw code, entropy fix off. How many cells differ?"""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from physverify.solvers.order2 import exact_step
    wrong = cells = 0
    for _ in range(rounds):
        u = [Fr(rng.randint(-8, 8), 8) for _ in range(rng.randint(3, 9))]
        row = [u[k % len(u)] for k in range(-3, len(u) + 3)]
        for number, phi in ((1, minmod), (3, van_leer)):
            ours = step(u, {x: x * x / 2 for x in u}, Fr(3, 4), phi)
            theirs = exact_step(row, Fr(3, 4), number, False)[3:3 + len(u)]
            wrong += sum(a != b for a, b in zip(ours, theirs))
            cells += len(u)
    return wrong, cells


def main(rounds) -> int:
    rng = random.Random(27)
    wrong, cells = burgers_differences(40, rng)
    print(f"Burgers against the vendored code: {wrong} of {cells} cells differ")
    good = wrong == 0
    print("limiter      fluxes  property  limit     above  below (data sets, failures)")
    for key in LIMITS:
        phi, convex, what = key
        fails, sets, bad = check_row(key, rounds, rng)
        good &= fails and bad == 0
        print(f"{phi.__name__:12} {'convex' if convex else 'all':7} {what:9} {LIMITS[key][0]:9} "
              f"{'fails' if fails else 'KEPT':6} {sets}, {bad}")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 2000))
