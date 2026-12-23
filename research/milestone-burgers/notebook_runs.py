"""Tables for NOTEBOOK_RUNS_STATEMENT.md: float runs of the vendored PyClaw solver, and the grid thresholds of step 8.

    uv run python research/milestone-burgers/notebook_runs.py

Everything printed is TESTED (float64 runs, which prove nothing about the source) except the last table, which
evaluates a formula. No file is written.
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from physverify.solvers import pyclaw_step as S  # noqa: E402

GRIDS = (200, 400, 800, 1600)
DATA = ((2, 1), (1, 2), (-1, 2))
KAPPA = Fraction(9, 10)
RP = S.pyclaw(False)["rp"]


def params(a, b, n, t_end=0.5, efix=True):
    """The notebook's setup with PyClaw's defaults: 10 outputs, dt_initial 0.1, cfl_desired 0.9, cfl_max 1."""
    return {"lower": Fraction(-1), "upper": Fraction(1), "num_cells": n, "x0": Fraction(0), "left": Fraction(a),
            "right": Fraction(b), "efix": efix, "t_end": Fraction(t_end), "outputs": 10, "dt_variable": True,
            "order": 1, "limiters": 1, "dt_initial": 0.1, "dt_max": 1e99, "cfl_max": 1.0, "cfl_desired": 0.9}


def step(u, dtdx, efix=True):
    """One step of the vendored kernel (classic/solver.py:341-344), with two extrapolated ghost cells at each end."""
    q = np.concatenate(([u[0]] * 2, u, [u[-1]] * 2))[None, :]
    _, _, amdq, apdq = RP(q[:, :-1], q[:, 1:], None, None, {"efix": efix})
    q[0, 1:-1] -= dtdx * apdq[0, :-1]
    q[0, 1:-1] -= dtdx * amdq[0, 1:]
    return q[0, 2:-2]


def wide_gap(a, b, n, run, factor=2):
    """Largest difference on the window, over all steps, from a run on a window `factor` times as wide, same steps.
    Also whether the wide run has a constant cell for each step on each side (then it is the whole-line run, H11)."""
    side, dx = factor * n // 2, float(run["dx"])
    u, lo, gap = np.array([float(a)] * side + [float(b)] * side), side - n // 2, 0.0
    later = run["cells"][1:] + [run["final"]]
    for (dt, _), cells in zip(run["log"], later):
        u = step(u, float(dt) / dx)
        gap = max(gap, float(np.max(np.abs(u[lo:lo + n] - np.array([float(v) for v in cells])))))
    return gap, len(run["log"]) <= side


def case(job):
    """One datum on one grid: the row of the first table, and whether the run without the fix is the same."""
    a, b, n = job
    r, m = S.logged_run(params(a, b, n), keep_cells=True), max(abs(a), abs(b))
    gap, whole = wide_gap(a, b, n, r)
    assert whole, "the wide run is not the whole-line run"
    c = max(dt / r["dx"] * s for dt, s in r["log"])
    star = max(dt / r["dx"] * m for dt, _ in r["log"])
    row = (f"| ({a}, {b}) | {n} | {r['accepted']} | {n // 2} | {r['complete']} | {float(c):.4f} | {float(star):.6f}"
           f" | {float(r['final'][0]):.6g} | {float(r['final'][-1]):.6f} | {gap} |")
    plain = S.logged_run(params(a, b, n, efix=False), keep_cells=True)
    return row, all(r[k] == plain[k] for k in ("log", "cells", "final"))


def tables():
    jobs = [(a, b, n) for a, b in DATA for n in GRIDS]
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:      # largest grids first
        done = dict(zip(sorted(jobs, key=lambda j: -j[2]), pool.map(case, sorted(jobs, key=lambda j: -j[2]))))
    print("| data | N | steps | cells a side | complete | max c_n | max λ_n·M | first cell at T | last cell at T | gap to wide run |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for j in jobs:
        print(done[j][0])
    print("\n| data | N | runs with and without the fix |\n|---|---|---|")
    for a, b, n in jobs:
        print(f"| ({a}, {b}) | {n} | {'identical, bit for bit' if done[a, b, n][1] else 'different'} |")


def control():
    """A case the statement leaves out: a > 0 > b with the shock near the end."""
    r = S.logged_run(params(3, -1, 200, t_end=1), keep_cells=True)
    gap, whole = wide_gap(3, -1, 200, r, factor=8)
    print(f"\nControl (3, -1), T = 1, N = 200: gap {gap:.3g} (wide run is the whole-line run: {whole})")


def random_sign_test(trials=200):
    """Exact runs of (G) on many random jumps and random steps with λ·M ≤ 1, `a ≤ 0 or b ≥ 0`: narrow window against a
    wide one, the signs, the inflow cells and the bound of step 6. Returns the number of steps compared."""
    F = lambda l, r: max(max(l, 0) ** 2 / 2, min(r, 0) ** 2 / 2)  # noqa: E731
    def go(u, lam):
        p = [u[0]] + u + [u[-1]]
        return [p[i] - lam * (F(p[i], p[i + 1]) - F(p[i - 1], p[i])) for i in range(1, len(u) + 1)]
    rng, done = random.Random(1), 0
    while done < trials:
        a, b = (Fraction(rng.randint(-4, 4), 2) for _ in range(2))
        if a == b or not (a <= 0 or b >= 0):
            continue
        m, side, wide, steps = max(abs(a), abs(b)), 2, 10, 6
        u, w = [a] * side + [b] * side, [a] * wide + [b] * wide
        eta = Fraction(rng.randint(1, 9), 10) * m
        up = a < b and b == m                                   # the rarefaction whose large value is on the right
        y = [Fraction(0)] * wide                                # the linear upwind run of step 6, inflow J - eta
        top = m - max(a, 0) - eta
        for _ in range(steps):
            lam = Fraction(rng.randint(1, 8), 8) / m
            u, w = go(u, lam), go(w, lam)
            nu = lam * (m - eta / 2)
            y = [(1 - nu) * q + nu * p for p, q in zip([max(top, 0)] + y, y)]
            assert u == w[wide - side:wide + side], (a, b)
            assert b < 0 or min(w[wide:]) >= 0
            assert a > 0 or max(w[:wide]) <= 0
            assert not (a > 0 and b >= 0) or set(w[:wide]) == {a}
            assert not (a <= 0 and b < 0) or set(w[wide:]) == {b}
            assert not up or all(max(m - v - eta, 0) <= q for v, q in zip(w[wide:], y))
        done += 1
    print(f"\nExact rational runs, {trials} random jumps with a ≤ 0 or b ≥ 0, {steps} random steps each: no violation")


def threshold(a, b, t=Fraction(1, 2), d=1):
    """Smallest even N in a grid search over η for which step 8's bound holds at N and, as the exponent grows with N,
    beyond. R = N/2 cells of width 2d/N on the right."""
    m, best = b, None
    for k in range(1, 200):
        eta = float(1 - KAPPA) * m * k / 200
        speed, target = m - eta / 2, float(1 - KAPPA) * m - eta
        top, x = m - max(a, 0) - eta, speed * float(t) / d
        if x >= 1:
            continue
        need = math.log(max(top / target, 1)) * (1 + x) / (1 - x) ** 2      # R = need, from (R - xR)^2/(R + xR) = R(1-x)^2/(1+x)
        n = 2 * math.ceil(need)
        if best is None or n < best[0]:
            best = n, eta
    return best


if __name__ == "__main__":
    tables()
    control()
    random_sign_test()
    print("\nThresholds of step 8 (a formula, not a run):")
    for a, b in ((1, 2), (-1, 2), (-1, 1)):
        n, eta = threshold(a, b)
        print(f"  ({a}, {b}): N ≥ {n} with η = {eta:.3f}")
