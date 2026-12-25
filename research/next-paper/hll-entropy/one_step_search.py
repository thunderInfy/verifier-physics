"""One HLL step from one jump: does an updated cell fall below min(s(UL), s(UR)), s = p/rho^gamma?

NUMERICAL, HLL ONLY. Random draws in double precision; no optimisation towards bad cases.
Each draw: rhoL = pL = 1; rhoR and pR log-uniform in [1/100, 100]; closing speed W = uL - uR uniform in
[-1, 6] (aL + aR); common velocity uniform in [-2, 2] (aL + aR + |W|).
The time step is CFL / S (dx = 1), where S is the largest of |sL|, |sR|, |uL| + aL, |uR| + aR.
Draws with sR <= sL have no HLL state; they are left out and counted.
"U*" is the HLL formula, also when 0 is outside (sL, sR) and the flux does not use it.
All runs share one random stream, in the order printed; two processes each jump to their place in it.
Usage: uv run python one_step_search.py
"""
from multiprocessing import Pool

import numpy as np

SEED = 1
DRAWS = 2_000_000
GAMMAS = (("1.05", 1.05), ("1.4", 1.4), ("5/3", 5 / 3), ("3", 3.0))
CFLS = (1, 0.9, 0.5)
LINES = [(name, g, kind, cfl) for name, g in GAMMAS for kind in ("DAVIS", "PVRS") for cfl in CFLS]


def state(g, rho, u, p):
    return np.array([rho, rho * u, p / (g - 1) + rho * u * u / 2])


def flux(g, rho, u, p):
    return np.array([rho * u, rho * u * u + p, u * (g * p / (g - 1) + rho * u * u / 2)])


def entropy(g, U):
    """p/rho^g, or -1 if density or pressure is not positive."""
    p = (g - 1) * (U[2] - U[1]**2 / U[0] / 2)
    return np.where((p > 0) & (U[0] > 0), p / np.abs(U[0])**g, -1)


def speeds(kind, g, left, right, aL, aR):
    (rL, uL, pL), (rR, uR, pR) = left, right
    if kind == "DAVIS":
        return np.minimum(uL - aL, uR - aR), np.maximum(uL + aL, uR + aR)
    # PVRS: pressure estimate, then the shock speed on each side whose pressure is lower
    ps = np.maximum((pL + pR) / 2 + (uL - uR) / 8 * (rL + rR) * (aL + aR), 0)

    def q(p):
        return np.sqrt(1 + (g + 1) / (2 * g) * np.maximum(ps / p - 1, 0))
    return uL - aL * q(pL), uR + aR * q(pR)


def run(line):
    """One line of the table, as a dict."""
    _, g, kind, cfl = LINES[line]
    bits = np.random.PCG64(SEED)
    bits.advance(4 * DRAWS * line)      # each line uses four uniform numbers per draw
    rng = np.random.Generator(bits)
    rR = 10**rng.uniform(-2, 2, DRAWS)
    pR = 10**rng.uniform(-2, 2, DRAWS)
    rL = pL = np.ones(DRAWS)
    aL, aR = np.sqrt(g * pL / rL), np.sqrt(g * pR / rR)
    W = rng.uniform(-1, 6, DRAWS) * (aL + aR)
    common = rng.uniform(-2, 2, DRAWS) * (aL + aR + abs(W))
    left, right = (rL, common + W / 2, pL), (rR, common - W / 2, pR)
    sL, sR = speeds(kind, g, left, right, aL, aR)
    ok = sR > sL
    S = np.max([abs(sL), abs(sR), abs(left[1]) + aL, abs(right[1]) + aR], axis=0)
    lam = cfl / S

    UL, UR, FL, FR = state(g, *left), state(g, *right), flux(g, *left), flux(g, *right)
    with np.errstate(all="ignore"):     # the draws left out may divide by zero
        star = (sR * UR - sL * UL + FL - FR) / (sR - sL)
        F = np.where(sL >= 0, FL, np.where(sR <= 0, FR, FL + sL * (star - UL)))
        bound = np.minimum(entropy(g, UL), entropy(g, UR))
        ratio = entropy(g, star) / bound
        cells = [entropy(g, U) / bound - 1 for U in (UL - lam * (F - FL), UR - lam * (FR - F))]
        width = (sR - sL) / S
    bad = ok & (ratio < 1 - 1e-9)
    # If sL >= 0 the left cell keeps its state (s/bound - 1 >= 0 exactly); if sR <= 0 the right cell does.
    changed = (ok & (sL < 0), ok & (sR > 0))
    deepest = np.argmin(np.where(ok, ratio, np.inf))
    return dict(out=int(np.sum(~ok)), star=ratio[deepest], bad=int(np.sum(bad)),
                width_deepest=width[deepest] if bad.any() else np.nan,
                width_max=np.max(width[bad]) if bad.any() else np.nan,
                all=min(np.min(c[ok]) for c in cells),
                changed=min(np.min(c[m]) for c, m in zip(cells, changed)))


def main():
    print(f"seed {SEED}, {DRAWS} draws per line")
    print("U*/bound: smallest s(U*)/bound. below: draws with s(U*)/bound < 1 - 1e-9. width: (sR - sL)/S, at the smallest")
    print("U*/bound and the largest among the draws below. cells: smallest s/bound - 1 over both updated cells (negative =")
    print("below the bound), over all of them and over those the step changes. nan: no draw below.")
    print(f"{'gamma':5} {'speeds':6} {'CFL':>3} {'left out':>8} {'U*/bound':>12} {'below':>7} {'width at':>9} "
          f"{'width max':>9} {'cells, all':>11} {'changed':>11}")
    rows = {"DAVIS": [], "PVRS": []}
    with Pool(2) as pool:
        for (name, _, kind, cfl), v in zip(LINES, pool.imap(run, range(len(LINES)))):
            rows[kind].append(v)
            print(f"{name:5} {kind:6} {cfl:>3} {v['out']:>8} {v['star']:>12.7g} {v['bad']:>7} "
                  f"{v['width_deepest']:>9.2g} {v['width_max']:>9.2g} {v['all']:>+11.3e} {v['changed']:>+11.3e}",
                  flush=True)
    for kind, vs in rows.items():
        n, out = DRAWS * len(vs), sum(v["out"] for v in vs)
        print(f"{kind}: {n} draws, {out} left out (sR <= sL), {n - out} used, {sum(v['bad'] for v in vs)} with U* below; "
              f"updated cells: smallest s/bound - 1 {min(v['all'] for v in vs):+.3e}, "
              f"changed cells only {min(v['changed'] for v in vs):+.3e}")


if __name__ == "__main__":
    main()
