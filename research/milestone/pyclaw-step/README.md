# PyClaw's classic step on exact values (milestone M1)

`physverify/solvers/pyclaw_step.py` runs PyClaw's own classic 1D solver: the pinned vendored files
`pyclaw/solver.py`, `pyclaw/classic/solver.py`, `pyclaw/state.py` and `pyclaw/limiters/tvd.py` (Clawpack 5.15.0), with
the vendored `riemann/burgers_1D_py.py`. The source is not edited. The call is `ClawSolver1D.evolve_to_time` with
order 1, `kernel_language = "Python"`, a fixed dt, `BC.extrap` at both ends and `problem_data["efix"] = True`. Only
the PyClaw files that are not vendored are replaced: numpy's allocators (object arrays, as in `clawpack.py`),
the `riemann.static` tables, the patch/grid and solution attributes, and three unused imports.
The module docstring lists each stand-in, the attribute it supplies and why it changes no computed value. The
Courant-number holder is PyClaw's own `pyclaw/cfl.py` (vendored at 5.15.0, sha256 and git blob id in `PINS.json`;
the bytes came from GitHub's contents API at tag v5.15.0 and were not compared with a PyPI install). It replaced a
stand-in class, and the exact cases did not change.
PyClaw's own `_apply_bcs` fills the boundary cells.

## 1. Exact: every step is the spec's Godunov update

The cells are `Exact` values: Fractions that lift each float constant of the vendored code (0.5, 0.0, 1e-10, 1e-5,
1e-14) to its exact binary value. float() of one raises everywhere except PyClaw's debug log line. After every step
each cell must still be an `Exact`.

On domain [0, 1] with x0 = 1/2, dx = 1/n, dt/dx = 2/5 and five steps, each problem
(uL, uR) in {(1, 0), (0, 1), (-1/2, 1), (1, -1)} and each n in {10, 20} gives eight cases. In all of them, every
step equals the update of the `godunov` row (`specs/generated/burgers/godunov.json`) cell for cell. That update is
H = `checks.update(spec)`, evaluated exactly by `replay.value`, with the end values copied twice past each end as
in `convergence.transmissive`. The eight cases take about 0.2 s. The cells after each step are in `cases.json`
(`{"case": "uL=..,uR=..,n=..", "steps": [["p/q", ...], ...]}`, sorted keys). `tests/test_pyclaw_step.py`
regenerates it byte for byte and pins the sha256 of every vendored file the bridge runs.

A blind re-derivation agrees. `codex-rederive.json` is the output of a clean-room session (another model family,
given only the vendored source files; manifest `codex-rederive.json.clean.json`). It computed the same eight cases
from the update rule it read in the source. `tests/test_pyclaw_step.py` checks that its bytes match the manifest's
`output_sha256`, that its case keys equal `cases.json`'s in order, and that all 600 cell values equal as Fractions.

**TESTED, not proved:** PyClaw step = spec Godunov update = blind re-derivation by exact equality on 8 cases x 5 steps (600 values), not a proof that the updates are equivalent. Mutants: `godunov.json` `/2` -> `/3` caught at step 1, cell 4; `efix=False` changes only the (-1/2, 1) cases.

A float64 run rounds the same operations.

Mutation checks (2026-12-17):
- A changed Godunov coefficient in a scratch copy of `godunov.json` (not committed). `(uR - sqrt(uR^2))/2` became
  `/3`. Three tests failed, and the first mismatch was `uL=-1/2,uR=1,n=10: step 1, cell 4: PyClaw -9/20, spec
  -67/144`. That term only matters where uR < 0, so the first case to show it is the transonic one. The committed
  test makes a second change in memory: the final `^2/2` becomes `^2/3`. It fails first at `uL=1,uR=0,n=10: step 1,
  cell 5`.
- `efix = False`: only the two (-1/2, 1) cases differ (n = 10 from step 1 at cells 4 and 5; n = 20 from step 1 at
  cells 9 and 10). (1, 0), (0, 1) and (1, -1) are unchanged, since the fix acts only where q_l < 0 < q_r, and their
  data never have such an interface (in (0, 1), q_l = 0 is not < 0). Without the fix, PyClaw differs from the
  Godunov spec at `uL=-1/2,uR=1,n=10: step 1, cell 4: PyClaw -1/2, spec -9/20`.

Regenerate: `uv run python research/milestone/pyclaw-step/make_cases.py`. It refuses to write if any step differs
from the spec.

## 2. Float64 (EMPIRICAL)

The same harness in float64 runs the four problems to T = 1/4 at dt/dx = 2/5 on N in {80, 160, 320, 640, 1280,
2560, 5120}. dx = 1/N as before, but the domain is [-1/2, 3/2] (2N cells, the jump at x0 = 1/2), so N cells lie on
each side of x0. Every N is divisible by 8, so T*N/(dt/dx) = 5N/8 is a whole number of steps and PyClaw takes the
fixed dt as given; no row is run at another ratio. The L1 error is sum |u_i - a_i| / N against
`burgers_riemann_averages`, the exact cell averages at T. Nothing was tuned.

Regenerate: `uv run python research/milestone/pyclaw-step/make_cases.py --table` (about 15 s).

| problem | N | cells | steps | t final | max CFL | certificate (reach < cells each side) | end cells off by | L1 error | order |
|---|---|---|---|---|---|---|---|---|---|
| uL=1,uR=0 | 80 | 160 | 50 | 0.2500000000000002 | 0.4000 | yes (50 < 80) | 0.0e+00 | 6.393306e-03 |  |
| uL=1,uR=0 | 160 | 320 | 100 | 0.2500000000000002 | 0.4000 | yes (100 < 160) | 0.0e+00 | 3.198041e-03 | 0.999 |
| uL=1,uR=0 | 320 | 640 | 200 | 0.2500000000000002 | 0.4000 | yes (200 < 320) | 0.0e+00 | 1.599024e-03 | 1.000 |
| uL=1,uR=0 | 640 | 1280 | 400 | 0.24999999999999467 | 0.4000 | yes (400 < 640) | 0.0e+00 | 7.995118e-04 | 1.000 |
| uL=1,uR=0 | 1280 | 2560 | 800 | 0.24999999999999467 | 0.4000 | yes (800 < 1280) | 0.0e+00 | 3.997559e-04 | 1.000 |
| uL=1,uR=0 | 2560 | 5120 | 1600 | 0.24999999999999467 | 0.4000 | yes (1600 < 2560) | 0.0e+00 | 1.998780e-04 | 1.000 |
| uL=1,uR=0 | 5120 | 10240 | 3200 | 0.24999999999995026 | 0.4000 | yes (3200 < 5120) | 0.0e+00 | 9.993898e-05 | 1.000 |
| uL=0,uR=1 | 80 | 160 | 50 | 0.2500000000000002 | 0.4000 | yes (50 < 80) | 0.0e+00 | 1.478323e-02 |  |
| uL=0,uR=1 | 160 | 320 | 100 | 0.2500000000000002 | 0.4000 | yes (100 < 160) | 0.0e+00 | 9.184820e-03 | 0.687 |
| uL=0,uR=1 | 320 | 640 | 200 | 0.2500000000000002 | 0.4000 | yes (200 < 320) | 0.0e+00 | 5.555765e-03 | 0.725 |
| uL=0,uR=1 | 640 | 1280 | 400 | 0.24999999999999467 | 0.4000 | yes (400 < 640) | 0.0e+00 | 3.286752e-03 | 0.757 |
| uL=0,uR=1 | 1280 | 2560 | 800 | 0.24999999999999467 | 0.4000 | yes (800 < 1280) | 0.0e+00 | 1.907883e-03 | 0.785 |
| uL=0,uR=1 | 2560 | 5120 | 1600 | 0.24999999999999467 | 0.4000 | yes (1600 < 2560) | 0.0e+00 | 1.089828e-03 | 0.808 |
| uL=0,uR=1 | 5120 | 10240 | 3200 | 0.24999999999995026 | 0.4000 | yes (3200 < 5120) | 0.0e+00 | 6.141882e-04 | 0.827 |
| uL=-1/2,uR=1 | 80 | 160 | 50 | 0.2500000000000002 | 0.4000 | yes (50 < 80) | 0.0e+00 | 2.126277e-02 |  |
| uL=-1/2,uR=1 | 160 | 320 | 100 | 0.2500000000000002 | 0.4000 | yes (100 < 160) | 0.0e+00 | 1.334915e-02 | 0.672 |
| uL=-1/2,uR=1 | 320 | 640 | 200 | 0.2500000000000002 | 0.4000 | yes (200 < 320) | 0.0e+00 | 8.158830e-03 | 0.710 |
| uL=-1/2,uR=1 | 640 | 1280 | 400 | 0.24999999999999467 | 0.4000 | yes (400 < 640) | 0.0e+00 | 4.873133e-03 | 0.744 |
| uL=-1/2,uR=1 | 1280 | 2560 | 800 | 0.24999999999999467 | 0.4000 | yes (800 < 1280) | 0.0e+00 | 2.853656e-03 | 0.772 |
| uL=-1/2,uR=1 | 2560 | 5120 | 1600 | 0.24999999999999467 | 0.4000 | yes (1600 < 2560) | 0.0e+00 | 1.642975e-03 | 0.797 |
| uL=-1/2,uR=1 | 5120 | 10240 | 3200 | 0.24999999999995026 | 0.4000 | yes (3200 < 5120) | 0.0e+00 | 9.324276e-04 | 0.817 |
| uL=1,uR=-1 | 80 | 160 | 50 | 0.2500000000000002 | 0.4000 | yes (50 < 80) | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 160 | 320 | 100 | 0.2500000000000002 | 0.4000 | yes (100 < 160) | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 320 | 640 | 200 | 0.2500000000000002 | 0.4000 | yes (200 < 320) | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 640 | 1280 | 400 | 0.24999999999999467 | 0.4000 | yes (400 < 640) | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 1280 | 2560 | 800 | 0.24999999999999467 | 0.4000 | yes (800 < 1280) | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 2560 | 5120 | 1600 | 0.24999999999999467 | 0.4000 | yes (1600 < 2560) | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 5120 | 10240 | 3200 | 0.24999999999995026 | 0.4000 | yes (3200 < 5120) | 0.0e+00 | 0.000000e+00 |  |

**The comparison with the exact solution is free of boundary effects on every row (certificate).** The
"certificate" column is `scalar_riemann.certificate`, called by `boundary_certificate`. It needs the 5N/8 steps of
a radius-1 update to carry the jump fewer cells than lie on either side of x0: 5N/8 + 1 <= N. The certificate is
stated on [0, 1], so it is called on the problem scaled by 1/2 in x and t (Burgers' equation is unchanged by
scaling x and t together, and dt/dx stays 2/5): 2N cells, x0 = 1/2, T = 1/8. Then the bounded run equals the run
on the whole line, step for step. `tests/test_pyclaw_step.py` asserts it for every N in the table, and asserts that
it fails on the old domain [0, 1]. Widening the domain and shortening T are the same change up to that scaling.
The "end cells off by" column (largest distance of the first cell from uL, or the last from uR, after any step) is
0 on every row, as the certificate implies.

Where the orders settle (measured, nothing tuned):
- **(1, 0), shock:** 1.000 from N = 320 on.
- **Rarefaction orders (measured):** (0, 1) 0.827 and (-1/2, 1) 0.817 at N = 2560 -> 5120, below 1 and still rising.
  The rise per doubling shrinks (for (0, 1): +0.038, +0.032, +0.028, +0.023, +0.019). This table does not show
  where they settle. A longer run of the two rarefactions alone (`make_cases.py --tail`, about 13 min, same domain,
  certificate yes on every row) gives:

  | N | (0, 1) L1 error | order | (-1/2, 1) L1 error | order |
  |---|---|---|---|---|
  | 5120 | 6.141882e-04 | | 9.324276e-04 | |
  | 10240 | 3.422298e-04 | 0.844 | 5.227724e-04 | 0.835 |
  | 20480 | 1.888760e-04 | 0.858 | 2.900900e-04 | 0.850 |
  | 40960 | 1.033963e-04 | 0.869 | 1.595675e-04 | 0.862 |

  At N = 40960 both are still below 1 and still rising, by less each doubling (for (0, 1): +0.017, +0.014,
  +0.011). We have not found where they settle; we do not extrapolate.
- **(1, -1)** is a stationary shock on the cell face x = 1/2. The Godunov flux is 1/2 on both sides, so every cell
  stays put and the error is exactly 0. No order is defined.
- **Literature: not checked.** What the literature expects for first-order Godunov in L1 on a rarefaction corner
  (the kink where a constant state meets the fan) is not stated in anything this repo has read.
  `research/milestone-burgers/CONVERGENCE_SCOPE.md` mentions O(Δx) and O(Δx·|log Δx|) results for piecewise
  smooth solutions second-hand, from a review it did not read; that is not checked either.
- The convergence bound in CONVERGENCE_SCOPE.md is an upper bound on the error for all BV data.

The t final column is the solver's accumulated float time; it is within 5e-14 of 1/4 at every N (PyClaw's own
check allows 1e-5 relative).

## Files

- `physverify/solvers/pyclaw_step.py`: the bridge, the exact spec update, the cases, the float study.
- `tests/test_pyclaw_step.py`: the sha256 pins (cfl.py's git blob id too), the 8-case equality (under 30 s; about
  0.2 s), the two mutants, efix=False, the byte-for-byte regeneration, the value-by-value equality with
  `codex-rederive.json`, the certificate on every float grid, the float rows at N = 80 and 160, and that this
  README holds the table `--table` prints.
- `make_cases.py` (this folder): writes `cases.json` and prints the table.
- `codex-rederive.json`, `codex-rederive.json.clean.json`: the blind re-derivation and its clean-room manifest
  (not edited here).
