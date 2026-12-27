"""The exact step limit as a formula in the limiter alone, and the limiter min(r^2, 1), whose range limit is 47/48.

    uv run python research/milestone-order2/limit_formula.py [formula] [pyclaw] [tv] [errors]     (default: all four)

The proof is Lean, exact-limit-lean/LimitFormula.lean. This script checks and measures around it:

formula  the formula against the known limits, in fractions
pyclaw   min(r^2, 1) as an extra entry of the vendored PyClaw limiter table, in memory: the step fails just above
         47/48, and a seeded search at 47/48 finds nothing (SEARCHED)
tv       hill climbs for a rise of the total variation with min(r^2, 1) between 7/8 and 47/48 (SEARCHED)
errors   L1 errors on smooth periodic Burgers data before the shock: minmod, van Leer, min(r^2, 1) (TESTED, floats)

EXACT_LIMIT.md has the results.
"""
import contextlib
import importlib.util
import math
import random
import sys
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("order2_exact_limit_for_formula", HERE / "exact_limit.py")
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)

LIMIT = Fr(47, 48)
ENTRY = 1001                    # the number of min(r^2, 1) in the patched table; PyClaw's own go to 23


def quad(r):
    return min(r * r, 1) if r > 0 else 0


# name: (phi for r > 0, known limit, a ratio r at which the formula is within 10^-8 of it)
KNOWN = {
    "minmod": (lambda r: min(r, 1), Fr(7, 8), Fr(1, 10**9)),
    "van Albada": (lambda r: (r * r + r) / (1 + r * r), Fr(7, 8), Fr(1, 10**9)),
    "van Leer": (lambda r: 2 * r / (1 + r), Fr(3, 4), Fr(1, 10**9)),
    "steep": (lambda r: min(r + 8 * r * r, 2 * r, Fr(2)), Fr(31, 40), Fr(1, 8)),
    "min(r^2, 1)": (quad, LIMIT, Fr(1)),
}


def bound(p, r) -> Fr:
    """What the ratio r > 0 allows, with p = phi(r)/r."""
    q = r / (1 + 2 * r)
    return 1 - (p - 2 * q) ** 2 / (8 * p * (1 - q)) if p > 2 * q else Fr(1)


def condition_at(p, r, lam) -> bool:
    """`StepCondition` at one r, for all c in (0, lam): the concave quadratic in c is <= 0 at its largest."""
    q = r / (1 + 2 * r)

    def f(c):
        return p * c * (1 - c) / 2 - (1 - lam) - q * (lam - c)

    return lam <= 0 or f(max(Fr(0), min(lam, Fr(1, 2) + q / p) if p else lam)) <= 0


def formula(samples=4000, seed=31) -> dict:
    """The smallest bound on a grid of r, per limiter; the condition against the formula on random (p, r, lam)."""
    out = {}
    for name, (phi, limit, worst) in KNOWN.items():
        grid = [worst] + [Fr(i, 40) for i in range(1, 401)] + [Fr(i) for i in range(11, 60)]
        low = min(bound(phi(r) / r, r) for r in grid)
        assert limit <= low <= limit + Fr(1, 10**8), (name, low)
        assert low == bound(phi(worst) / worst, worst), name
        out[name] = low
    rng, seen = random.Random(seed), {True: 0, False: 0, "edge": 0}
    for k in range(samples):
        p, r = Fr(rng.randint(0, 80), 40), Fr(rng.randint(1, 90), rng.choice((7, 30, 200)))
        lam = Fr(rng.randint(-10, 100), 100) if k % 3 == 1 else 1 - Fr(rng.randint(0, 100), 500)
        if k % 3 == 0:
            lam = bound(p, r)
            seen["edge"] += 1
        got = condition_at(p, r, lam)
        assert got == (lam <= bound(p, r)), (p, r, lam)
        seen[got] += 1
    assert min(seen.values()) > samples // 10, seen
    return out


# ------------------------------------------------------------------------------------------------- the vendored step

@contextlib.contextmanager
def quad_in_pyclaw():
    """min(r^2, 1) under the number ENTRY in the limiter table of every vendored tvd.py executed inside. The file is not
    touched: `pyclaw_step` executes its text, and the entry is added to the dictionary that this makes."""
    if str(HERE.parents[1]) not in sys.path:
        sys.path.insert(0, str(HERE.parents[1]))
    from physverify.solvers import pyclaw_step
    original, added = pyclaw_step._exec, []

    def patched(rel, table, name):
        module = original(rel, table, name)
        if rel == pyclaw_step.TVD:
            assert ENTRY not in module.limiter_functions
            module.limiter_functions[ENTRY] = lambda r, cfl: np.array([pyclaw_step.Exact(quad(x)) for x in r], object)
            added.append(name)
        return module

    pyclaw_step._exec = patched
    try:
        yield added
    finally:
        pyclaw_step._exec = original


def pyclaw_steps(sets, nu, efix) -> list:
    """One periodic step of the vendored code with min(r^2, 1) per data set, each padded by three wrapped cells."""
    from physverify.solvers.order2 import exact_step
    row = [x for u in sets for x in (u[k % len(u)] for k in range(-3, len(u) + 3))]
    with quad_in_pyclaw() as added:
        new, at, out = exact_step(row, nu, ENTRY, efix), 0, []
    assert added
    for u in sets:
        out.append(new[at + 3:at + 3 + len(u)])
        at += len(u) + 6
    return out


def fail_data(lam, r, c) -> list:
    """`failData` of ClassLimitFull.lean, nu = 1."""
    t = (lam - c) / (1 + 2 * r)
    return [lam, lam, lam - 2 * r * t] + [lam - 2 * (1 + r) * t] * 3


def fails_above() -> list:
    """The vendored step on the six cells, at 47/48 + d: (d, third cell - largest old cell, rise of the TV)."""
    rows = []
    for d in (Fr(1, 10**9), Fr(1, 10**6), Fr(1, 1000), Fr(1, 100)):
        lam = LIMIT + d
        u = fail_data(lam, Fr(1), Fr(5, 6))
        assert max(map(abs, u)) == lam
        for efix in (False, True):
            v, = pyclaw_steps([u], Fr(1), efix)
            assert v == X.step(u, Fr(1), quad, efix)
            assert v[2] > lam == max(u) and not X.in_range(u, v) and X.tv(v) > X.tv(u), (d, efix)
        rows.append((d, v[2] - lam, X.tv(v) - X.tv(u)))
    u = fail_data(LIMIT, Fr(1), Fr(5, 6))                   # at the limit the third cell ends exactly on the largest
    assert pyclaw_steps([u], Fr(1), False)[0][2] == LIMIT
    return rows


def sample(rng, top) -> list:
    """4 to 7 periodic cells with max|u| = top: whole numbers, near-flat pieces, or `fail_data` near r = 1 moved."""
    n, kind = rng.randint(4, 7), rng.randrange(3)
    if kind == 0:
        u = [Fr(rng.randint(-9, 9)) for _ in range(n)]
    elif kind == 1:
        base = [rng.choice((-20, -5, 5, 20)) for _ in range(2)]
        u = [base[i * 2 // n] + Fr(rng.randint(-10, 10), 10) for i in range(n)]
    else:
        u = fail_data(top, Fr(rng.randint(20, 60), 40), top * Fr(rng.randint(60, 99), 100))
        u = (u + u[-1:])[:n]
        u[rng.randrange(n)] += Fr(rng.randint(-2, 2), 400)
        if rng.random() < 0.5:
            u = [-x for x in reversed(u)]
    m = max(map(abs, u))
    return [x * top / m for x in u] if m else sample(rng, top)


def search_at_limit(samples=3000, seed=32) -> dict:
    """SEARCHED: seeded data at lam = 47/48 through the vendored step, no cell outside its range. The same data at
    lam = 1 must leave it. Total variation: counted, not asserted."""
    rng = random.Random(seed)
    sets, out = [sample(rng, LIMIT) for _ in range(samples)], {}
    for efix in (False, True):
        new = pyclaw_steps(sets, Fr(1), efix)
        assert all(X.in_range(u, v) for u, v in zip(sets, new)), efix
        above = [[x / LIMIT for x in u] for u in sets]
        broken = sum(not X.in_range(u, v) for u, v in zip(above, pyclaw_steps(above, Fr(1), efix)))
        assert broken > samples // 100, broken
        out[efix] = {"sets": samples, "range left at 47/48": 0, "range left at 1": broken,
                     "TV rises at 47/48": sum(X.tv(v) > X.tv(u) for u, v in zip(sets, new))}
    return out


# --------------------------------------------------------------------------------------- many steps at once, in floats

PHI = {"minmod": lambda r: np.minimum(r, 1.0), "van Leer": lambda r: 2 * r / (1 + r),
       "min(r^2, 1)": lambda r: np.minimum(r * r, 1.0)}


def step_np(u, nu, phi, efix=False):
    """`exact_limit.step` in floats on rows of periodic data, u of shape (..., n)."""
    right = np.roll(u, -1, -1)
    d, s = right - u, (right + u) / 2
    up = np.where(s > 0, np.roll(d, 1, -1), np.roll(d, -1, -1))
    r = np.divide(up, d, out=np.zeros_like(d), where=d != 0)
    f = np.where(r > 0, phi(np.maximum(r, 0.0)), 0.0)
    minus, plus = np.minimum(s, 0) * d, np.maximum(s, 0) * d
    if efix:
        fan = (u < 0) & (right > 0)
        minus, plus = np.where(fan, -u * u / 2, minus), np.where(fan, right * right / 2, plus)
    F = np.abs(s) * (1 - nu * np.abs(s)) / 2 * f * d
    return u - nu * (np.roll(plus, 1, -1) + minus) - nu * (F - np.roll(F, 1, -1))


def tv_np(u):
    return np.abs(u - np.roll(u, 1, -1)).sum(-1)


def check_step_np(samples=200, seed=33) -> float:
    """The largest difference between the float step and the exact one."""
    rng, worst = random.Random(seed), 0.0
    exact = {"minmod": X.LIMITERS["minmod"][2], "van Leer": X.LIMITERS["van Leer"][2], "min(r^2, 1)": quad}
    for _ in range(samples):
        u = sample(rng, Fr(9, 10))
        for name, phi in exact.items():
            for efix in (False, True):
                v = step_np(np.array([float(x) for x in u]), 1.0, PHI[name], efix)
                worst = max(worst, max(abs(a - float(b)) for a, b in zip(v, X.step(u, Fr(1), phi, efix))))
    assert worst < 1e-11, worst
    return worst


# -------------------------------------------------------------------------- total variation between 7/8 and 47/48

def climb_tv(lam, n, efix, climbs, rounds, rng):
    """`climbs` hill climbs at once, nu = 1 and max|u| = lam: the largest rise of the TV over the TV before, and its data.
    Moves change one cell, or set it equal to its neighbour. Of moves that change nothing, half are kept."""
    phi, rows = PHI["min(r^2, 1)"], np.arange(climbs)

    def score(u):
        before = tv_np(u)
        return np.where(before > 1e-9, (tv_np(step_np(u, 1.0, phi, efix)) - before) / np.maximum(before, 1e-9), -1.0)

    def norm(u):
        top = np.abs(u).max(-1, keepdims=True)
        return np.where(top > 1e-9, u * lam / np.maximum(top, 1e-9), lam)

    u = rng.uniform(-1, 1, (climbs, n))
    u[::3] = np.abs(u[::3])                                             # one sign
    steps = np.array([1.0, 1.0, 0.9, 0.7, 0.7, 0.7, 0.7])[:n]           # the shape of `fail_data`
    u[1::3] = steps + rng.normal(0, 0.1, u[1::3].shape)
    u = norm(u)
    best, size = score(u), np.full(climbs, 0.3)
    for _ in range(rounds):
        w, at = u.copy(), rng.integers(0, n, climbs)
        w[rows, at] += rng.normal(0, 1, climbs) * size
        flat = rng.random(climbs) < 0.1
        w[rows[flat], at[flat]] = u[rows[flat], at[flat] - 1]
        w = norm(w)
        got = score(w)
        keep = (got > best + 1e-15) | ((np.abs(got - best) <= 1e-15) & (rng.random(climbs) < 0.5))
        size = np.where(got > best + 1e-15, np.minimum(size * 1.5, 0.5), np.maximum(size * 0.99, 1e-5))
        u[keep], best[keep] = w[keep], got[keep]
    k = int(best.argmax())
    return float(best[k]), u[k]


def coefficient_sum(climbs=4000, rounds=1500, seed=35) -> list:
    """SEARCHED: the largest C_j + D_j at lam = 47/48 (Step 3 of the note needs <= 1 for the total variation). It depends
    on four cells only, so four periodic cells are the general case. Rows (fix, largest value, data)."""
    phi, rng, out, lam = PHI["min(r^2, 1)"], np.random.default_rng(seed), [], float(LIMIT)

    def score(u):                                       # nu = 1; the formulas of `exact_limit.coefficients`
        right = np.roll(u, -1, -1)
        d, s = right - u, (right + u) / 2
        c = np.abs(s)
        r = np.divide(np.where(s > 0, np.roll(d, 1, -1), np.roll(d, -1, -1)), d, out=np.zeros_like(d), where=d != 0)
        f = np.where(r > 0, phi(np.maximum(r, 0.0)), 0.0)
        p = np.divide(f, r, out=np.zeros_like(d), where=r > 0)
        k = c * (1 - c) / 2
        first = np.where(efix & (u < 0) & (right > 0), (u * u + right * right) / (2 * np.maximum(d, 1e-300)), c)
        return (first - k * f + np.where(np.roll(s, 1, -1) <= 0, np.roll(k * p, 1, -1), 0)
                + np.where(np.roll(s, -1, -1) > 0, np.roll(k * p, -1, -1), 0)).max(-1)

    for efix in (False, True):
        u = rng.uniform(-lam, lam, (climbs, 4))
        best, size = score(u), 0.3
        for _ in range(rounds):
            w = np.clip(u + rng.normal(0, size, u.shape) * (rng.random(u.shape) < 0.5), -lam, lam)
            got = score(w)
            keep = got > best
            u[keep], best[keep], size = w[keep], got[keep], max(size * 0.99, 1e-5)
        k = int(best.argmax())
        out.append((efix, float(best[k]), [float(x) for x in u[k]]))
    return out


def confirm(u, lam) -> tuple:
    """The data in fractions with max|u| <= lam, and the exact rise of the TV with the fix off and on."""
    w = [Fr(round(x * 10**9), 10**9) for x in u]
    top = max(map(abs, w))
    w = [x * Fr(lam) / top for x in w]
    return w, tuple(X.tv(X.step(w, Fr(1), quad, efix)) - X.tv(w) for efix in (False, True))


def tv_search(lams=(Fr(9, 10), Fr(15, 16), LIMIT), above=(LIMIT + Fr(1, 500), Fr(1)), climbs=600, rounds=1500,
              seed=34) -> list:
    """SEARCHED: rows (lam, cells, fix, largest relative rise in floats, exact rise). `above` is the control."""
    rng, rows = np.random.default_rng(seed), []
    for lam in (*lams, *above):
        for n in (4, 5, 6, 7):
            for efix in (False, True):
                got, u = climb_tv(float(lam), n, efix, climbs, rounds, rng)
                rows.append((lam, n, efix, got, confirm(u, lam)[1][efix], [float(x) for x in u]))
    return rows


# ------------------------------------------------------------------------------------------------------ what it costs

MEAN, WAVE, END = 0.6, 0.4, 0.2         # u0 = 0.6 + 0.4 sin(2 pi x), so max|u| = 1; the shock forms at 1/(0.8 pi) = 0.398


def exact_averages(n, t):
    """Cell averages at time t before the shock: x = a + t u0(a), and the integral of u is [U0 + t u0^2/2] in a."""
    x = np.arange(n + 1) / n
    a = x - t * MEAN
    for _ in range(60):
        g = a + t * (MEAN + WAVE * np.sin(2 * np.pi * a)) - x
        a = a - g / (1 + t * WAVE * 2 * np.pi * np.cos(2 * np.pi * a))
    assert np.abs(a + t * (MEAN + WAVE * np.sin(2 * np.pi * a)) - x).max() < 1e-13
    whole = MEAN * a - WAVE * np.cos(2 * np.pi * a) / (2 * np.pi) + t * (MEAN + WAVE * np.sin(2 * np.pi * a)) ** 2 / 2
    return np.diff(whole) * n


def l1_error(name, n, courant) -> tuple:
    """(L1 error at END, number of steps). The steps are equal and nu max|u| is at most `courant`."""
    steps = math.ceil(END * n / courant - 1e-9)
    nu, u = END * n / steps, exact_averages(n, 0.0)
    for _ in range(steps):
        u = step_np(u, nu, PHI[name])
    return float(np.abs(u - exact_averages(n, END)).mean()), steps


OWN = {"minmod": Fr(7, 8), "van Leer": Fr(3, 4), "min(r^2, 1)": LIMIT}


def errors(grids=(64, 128, 256, 512, 1024, 2048)) -> dict:
    """{(limiter, "0.7" or "own"): [(n, error, steps)]}; "own" is the limiter's own limit minus 1/1000."""
    return {(name, kind): [(n, *l1_error(name, n, 0.7 if kind == "0.7" else float(own) - 1e-3)) for n in grids]
            for kind in ("0.7", "own") for name, own in OWN.items()}


def main(which) -> None:
    if "formula" in which:
        for name, low in formula().items():
            print(f"formula, {name}: {float(low):.10f}, known limit {KNOWN[name][1]}")
        print("formula = condition on 4000 random (p, r, lam)")
    if "pyclaw" in which:
        for d, up, rise in fails_above():
            print(f"vendored step, min(r^2, 1), lam = 47/48 + {d}: cell {float(up):.3e} above, TV rises {float(rise):.3e}")
        for efix, row in search_at_limit().items():
            print(f"vendored step, fix {'on' if efix else 'off'}: {row}")
    if "tv" in which:
        print(f"float step against the exact one: largest difference {check_step_np():.1e}")
        for lam, n, efix, got, exact, u in tv_search():
            print(f"TV, lam = {lam}, {n} cells, fix {'on ' if efix else 'off'}: largest relative rise {got:.3e}, "
                  f"exact rise {float(exact):.3e}" + (f"  {[round(x, 6) for x in u]}" if exact > 0 else ""))
        for efix, top, u in coefficient_sum():
            print(f"largest C_j + D_j at 47/48, fix {'on ' if efix else 'off'}: {top:.6f}  {[round(x, 6) for x in u]}")
    if "errors" in which:
        for (name, kind), row in errors().items():
            e = [x[1] for x in row]
            print(f"L1, {name}, Courant {kind}: " + ", ".join(f"{n}: {err:.3e} ({k} steps)" for n, err, k in row)
                  + "; orders " + ", ".join(f"{math.log2(a / b):.2f}" for a, b in zip(e, e[1:])))


if __name__ == "__main__":
    main(sys.argv[1:] or ("formula", "pyclaw", "tv", "errors"))
