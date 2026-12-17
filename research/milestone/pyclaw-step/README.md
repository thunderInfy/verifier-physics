# PyClaw's classic step on exact values (milestone M1)

`physverify/solvers/pyclaw_step.py` runs PyClaw's own classic 1D solver: the pinned vendored files
`pyclaw/solver.py`, `pyclaw/classic/solver.py`, `pyclaw/state.py` and `pyclaw/limiters/tvd.py` (Clawpack 5.15.0), with
the vendored `riemann/burgers_1D_py.py`. The source is not edited. The call is `ClawSolver1D.evolve_to_time` with
order 1, `kernel_language = "Python"`, a fixed dt, `BC.extrap` at both ends and `problem_data["efix"] = True`. Only
the PyClaw files that are not vendored are replaced: numpy's allocators (object arrays, as in `clawpack.py`),
the `riemann.static` tables, the CFL holder, the patch/grid and solution attributes, and three unused imports.
The module docstring lists each stand-in, the attribute it supplies and why it changes no computed value.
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

What this is: an exact check on eight fixed cases, the same kind of statement as a test. It is not a proof for
all data. It says that PyClaw's step, with these settings, computes the same rational numbers as the spec's
update. A float64 run rounds those operations.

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

The same harness in float64 runs the four problems to T = 1/4 on n in {100, 200, 400, 800} at dt/dx = 2/5. The
L1 error is sum |u_i - a_i| / n against `burgers_riemann_averages`, the exact cell averages at T. Nothing was
tuned.

Regenerate: `uv run python research/milestone/pyclaw-step/make_cases.py --table` (about 1 s).

| problem | N | dt/dx used | steps | t final | max CFL | end cells off by | L1 error | order |
|---|---|---|---|---|---|---|---|---|
| uL=1,uR=0 | 100 | 25/63 (2/5 refused) | 63 | 0.2500000000000009 | 0.3968 | 0.0e+00 | 1.974369e-03 |  |
| uL=1,uR=0 | 200 | 2/5 | 125 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 2.558437e-03 | -0.374 (dt/dx differs) |
| uL=1,uR=0 | 400 | 2/5 | 250 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 1.279219e-03 | 1.000 |
| uL=1,uR=0 | 800 | 2/5 | 500 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 6.396094e-04 | 1.000 |
| uL=0,uR=1 | 100 | 25/63 (2/5 refused) | 63 | 0.2500000000000009 | 0.3968 | 5.5e-11 | 1.275614e-02 |  |
| uL=0,uR=1 | 200 | 2/5 | 125 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 7.833121e-03 | 0.704 (dt/dx differs) |
| uL=0,uR=1 | 400 | 2/5 | 250 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 4.702418e-03 | 0.736 |
| uL=0,uR=1 | 800 | 2/5 | 500 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 2.764148e-03 | 0.767 |
| uL=-1/2,uR=1 | 100 | 25/63 (2/5 refused) | 63 | 0.2500000000000009 | 0.3968 | 5.5e-11 | 1.837870e-02 |  |
| uL=-1/2,uR=1 | 200 | 2/5 | 125 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 1.142300e-02 | 0.686 (dt/dx differs) |
| uL=-1/2,uR=1 | 400 | 2/5 | 250 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 6.927618e-03 | 0.722 |
| uL=-1/2,uR=1 | 800 | 2/5 | 500 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 4.110148e-03 | 0.753 |
| uL=1,uR=-1 | 100 | 25/63 (2/5 refused) | 63 | 0.2500000000000009 | 0.3968 | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 200 | 2/5 | 125 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 400 | 2/5 | 250 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 0.000000e+00 |  |
| uL=1,uR=-1 | 800 | 2/5 | 500 | 0.2500000000000002 | 0.4000 | 0.0e+00 | 0.000000e+00 |  |

What the table shows, and what it does not:
- **N = 100 was refused.** T*N/(dt/dx) = 62.5 steps is not a whole number, and PyClaw's `evolve_to_time` raises "dt
  does not divide (tend-tstart) and dt is fixed!". That row is a rerun at the dt/dx that `scalar_riemann.
  certificate` uses, 25/63 (63 steps), and it is labelled. Its order to N = 200 compares two different dt/dx and is
  marked "(dt/dx differs)". For (1, 0) that order is negative.
- **Orders 400 -> 800**: 1.000 for the shock (1, 0). For the two rarefactions, 0.767 for (0, 1) and 0.753 for
  (-1/2, 1), still rising. This table does not say where they settle.
- **(1, -1)** is a stationary shock on the cell face x = 1/2. The Godunov flux is 1/2 on both sides, so every cell
  stays put and the error is exactly 0. No order is defined.
- **Waves inside [0, 1]**, from exact wave speeds at T = 1/4 (`waves_inside`). The (1, 0) shock is at 5/8. The
  (0, 1) fan spans [1/2, 3/4] and the (-1/2, 1) fan spans [3/8, 3/4]. The (1, -1) shock stays at 1/2. So the exact
  solution is uL and uR in the end cells.
- **`scalar_riemann.certificate` does not apply at any of these grids.** At N = 200 it says: "125 steps of a radius-1
  update can carry the jump 125 cells, and only 100 cells lie left and 100 right of x0: a boundary would be
  reached". The same holds at 100, 400 and 800: 5N/8 steps exceed the N/2 cells on each side of x0.
- **What stands in for the certificate (argued, observed).** The "end cells off by" column is the largest
  distance of cell 0 from uL, or of cell N-1 from uR, after any step. Where it is 0, the bounded run equals the
  run on the whole line, by induction over steps. The update has radius 1. At an interface with equal states the
  wave is 0, so both fluctuations are exactly 0, even in float64. The extrapolated ghost cell equals cell 0 = uL,
  which is what the whole-line run holds there. The same holds on the right. This is an argument from the observed
  ends, not a certificate. At N = 100 it fails for the two rarefactions: the numerical spread of the fan reaches the
  right end, 5.5e-11 below 1 after 63 steps. That is the size of the binomial tail of 63 upwind steps at Courant
  number 0.4, 50 cells out. Those two rows are not whole-line runs. How much that moves their L1 is not measured.

## Files

- `physverify/solvers/pyclaw_step.py`: the bridge, the exact spec update, the cases, the float study.
- `tests/test_pyclaw_step.py`: the sha256 pins, the 8-case equality (under 30 s; about 0.2 s), the two mutants,
  efix=False, the byte-for-byte regeneration, and the float rows at N = 100 and 200.
- `make_cases.py` (this folder): writes `cases.json` and prints the table.
