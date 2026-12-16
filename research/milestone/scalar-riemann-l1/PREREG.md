# Scalar Burgers L1 Riemann study: preregistration

Written 2026-12-16, committed before the study was run on any of the cases below (no run of the Godunov or
Roe-without-fix scheme on these Riemann data, at any grid, before this commit). Once this file is committed, its
bands, thresholds, cases, grids, lambdas, T and x0 are fixed. A result outside a band is reported as a miss in
`RESULTS.md`; nothing here is edited after seeing data. A later change would be a dated amendment below the
original text, saying what changed and that it came after the results.

## What is run

- PDE: u_t + (u^2/2)_x = 0 (scalar inviscid Burgers).
- Domain [0, 1], N uniform cells, jump at x0 = 1/2 (a cell interface on every grid), transmissive
  (constant-extrapolation) ghost cells.
- Data and time: Riemann data (uL, uR), T = 1/7 for every case.
- Time stepping: the spec's fully discrete update (the same evaluator `convergence.combined` uses), at fixed
  dt/dx. Each case runs at dt/dx = 2/5 and at dt/dx = 37/100 (the second chosen to be incommensurate). With
  steps = ceil(T*N/lam) and dt = T/steps, the dt/dx actually used is T*N/steps <= lam. Both satisfy
  lam*max|u0| <= 1, the claimed CFL number (max|u0| = 2: 4/5 and 37/50).
- Grids: N = 100, 200, 400, 800 (the standard grids of the systems study, `systems.GRIDS`). The observed order
  in the bands is the one between the last two grids, p = log2(L1(400)/L1(800)).
- Error: L1 = sum_j |u_j - ubar_j| dx at T, where ubar_j is the exact cell average of the entropy solution over
  cell j, computed in closed form with exact rationals (no point values, no quadrature).
- Boundary certificate, checked in exact arithmetic before each run: for a stencil of radius r (r = 1 for these
  three-point schemes), at least r*steps + 1 cells on each side of x0 are constant in the data, so no cell that
  can differ from the far field reaches a boundary and the run equals the whole-line run bit for bit. A case that
  fails it is refused (UNKNOWN). After each run the two boundary cells must still hold uL and uR exactly.
- `RESULTS.md` may add N = 1600 and 3200 as information. Those grids are not used for the band.

## The cases

| case | (uL, uR) | exact solution at T = 1/7 |
|---|---|---|
| shock | (2, 1) | shock at speed 3/2, at x = 1/2 + 3/14 = 5/7 |
| one-sided rarefaction | (1, 2) | fan u = (x - x0)/t on [1/2 + 1/7, 1/2 + 2/7] |
| transonic rarefaction | (-1, 2) | fan on [1/2 - 1/7, 1/2 + 2/7], through the sonic point u = 0 at x0 |

Positive case: the Godunov flux for Burgers, F = max(f(max(uL, 0)), f(min(uR, 0))), written with
max(a, b) = (a + b + |a - b|)/2. Negative case: the Roe (Murman) flux without an entropy fix,
F = (uL^2 + uR^2)/4 - |(uL + uR)/2|*(uR - uL)/2, on the transonic data only. Spec files: `specs/` beside this file.

## Bands for the observed order (Godunov flux), last two grids

A case is a **hit** when p lies in its band at both dt/dx; otherwise it is a **miss** (and RESULTS.md says at
which dt/dx).

| case | band for p | reason |
|---|---|---|
| shock (2, 1) | [0.85, 1.15] | A monotone scheme carries a shock as a discrete profile a few cells wide, whatever dx: the L1 error is about (jump) x (profile width) x dx, so first order. |
| one-sided rarefaction (1, 2) | [0.70, 1.10] | First order up to a log factor: the error comes from the centred discontinuity at t = 0 (known O(dx log(1/dx)) behaviour for centred rarefactions under monotone schemes) and from the two kinks at the fan edges. Between N = 400 and 800 a pure dx log(1/dx) error gives p of about 0.86; a mix with a plain O(dx) part gives p between that and 1. |
| transonic rarefaction (-1, 2) | [0.70, 1.10] | Same as the one-sided fan. The Godunov flux puts F = f(0) = 0 at the sonic interface, so no expansion shock is expected; any sonic glitch is a few cells wide and should cost O(dx). |

Known risk for the shock band, written down before the run: on these grids the shock's sub-cell position at T
(5N/7 mod 1) differs from grid to grid, and the effective dt/dx (T*N/steps) differs slightly too. The L1 error of
a discrete shock depends on that phase, so the two-grid order can move off 1 by an amount we cannot predict here.
We keep the band as stated; if the shock misses, the phase is the first thing to look at, and it stays a miss.

What these bands are not: Kuznetsov's estimate, ||u_dx(T) - u(T)||_L1 <= C_T dx^(1/2) for monotone conservative
consistent schemes and BV data, is an **upper bound** on the error for all BV data (attained for some data). It
is **not** a prediction of the rates above, and a rate near 1 does not contradict it. A rate in band is
**TESTED** on these data and grids; it is not proved, and it is not a theorem's rate.

## The check's verdict (the rule in the code, stated here too)

Per case and dt/dx, from the L1 errors e1 = L1(400), e2 = L1(800): NOT_REFUTED if log2(e1/e2) >= 0.3 (the error
falls); REFUTED_EMPIRICALLY if |e2 - e1| < 0.1*e2 (it has settled at a non-zero value); UNKNOWN otherwise. The
row is REFUTED_EMPIRICALLY if any case/dt/dx is, NOT_REFUTED if all are, else UNKNOWN. It is a NECESSARY row
for `converges_to_riemann_solution`, with an EMPIRICAL guarantee: it can never make the claim VERIFIED.

Expected: NOT_REFUTED for the Godunov spec (all three cases, both dt/dx).

## The negative case: Roe without entropy fix on (-1, 2)

The Roe speed of the initial jump is (uL + uR)/2 = 1/2 > 0, so the scheme upwinds and keeps the left state.
A jump from -1 to 1 has Roe speed 0 and F = f(-1) = f(1) = 1/2: a stationary expansion shock, which the scheme
cannot spread. We expect the limit to be that stationary expansion shock at x0 from -1 to 1, followed by the fan
from 1 to 2 on [x0 + t, x0 + 2t]. Its L1 distance to the entropy solution is t/2 + t/2 = t, so about
1/7 = 0.143 at T, as dx -> 0.

Threshold, fixed now: at both dt/dx, (a) the L1 errors at N = 400 and N = 800 are within 10% of each other,
|e800 - e400| < 0.1*e800, and (b) both are above the floor 0.05. Then the study must return REFUTED_EMPIRICALLY
for `converges_to_riemann_solution`. The value 1/7 is our expectation of the level, not part of the threshold.
If the data disagree (the error falls, or settles below the floor, or the verdict is something else), we report
that and do not change the case.
