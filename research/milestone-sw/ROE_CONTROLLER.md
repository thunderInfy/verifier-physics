# One adaptive call accepts a negative Roe depth

**The third accepted step leaves cell 1 in [−0.029, −0.028] at the target.**
The pinned loop selects the [three prescribed steps](ROE_LATER.md) in one
`evolve_to_time(solution, T)` call. All exact fans are wet initially.
The controller tests **wave CFL**. The **state CFL** bound below 1/2
was checked separately on each input.

Use a fresh serial Python `ClawSolver1D`, order 1, periodic boundaries,
`shallow_roe_1D`, `efix=False`, g = dx = 1 and the
[periodic setup and storage assumptions](PERIODIC_STEP.md#path-and-assumptions).
Use one state with a shared solution clock, no hooks, gauges, sources,
capacity, auxiliary fields or outside changes.

    h = (1, 1, 3)     m = (0, −4, 4)     t = 0
    dt_variable = True     dt_initial = dt = 1/11
    cfl_desired = 3/13     cfl_max = 1/2     dt_max = 1     max_steps = 10
    T = 1/11 + 1/13 + 1/24

## Real arithmetic by hand with the interval certificate

On each [fill](PERIODIC_STEP.md#two-fills-by-inspection), physical columns
A, B, C give padded columns B, C, A, B, C, A, B. After acceptance
[`state.q`](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L245-L247)
is the interior view. The next interior copy is self-assignment and both
ghost stores read only physical columns, replacing all stale ghosts.
The adaptive backup is independent. Thus each solve reads the current
accepted cells, including on the unused last pair. Positive input depths
make every depth and face mean under a root positive. The
[Roe routine](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L69-L97)
finishes all fluctuations before either row changes.

The [classic step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L123-L135)
selects dt before clearing the [cache](../../physverify/solvers/vendor/clawpack/pyclaw/cfl.py#L19-L29).
The [reduction](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L338-L351)
takes both signs on pairs 0 through 4, covering all three faces.
Its single report sets the cache to ν = dt S, where S is the maximum
absolute wave speed on this input. The [loop](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L595-L666)
ignores the step return and [rejects only for ν > 1/2](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L524-L529).
The desired value passes the entry check since 3/13 < 1/2.

1. [Selection](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L531-L552)
   starts with `dt_old=None`, so the first proposal is 1/11.
   The gap T − t − dt is 1/13 + 1/24 > 0, and the tolerance is zero.
   On face 0 → 1 the Roe speeds are −2 ± 1. On 1 → 2 and 2 → 0
   they are respectively (4 − 8/√3) ± √2 and (2 − 2/√3) ± √2.
   Since 8/5 < √3 < 2, both centres have magnitude below 1,
   so these last four speeds have magnitude below 1 + √2 < 3.
   Hence S₁ = 3 and 3/13 < ν₁ = 3/11 < 1/2. Acceptance advances
   the clock to 1/11.
2. With positive cache the proposal is min(1, dt · (3/13) / ν).
   This gives 1/13. The gap 1/24 exceeds `1.e-14*t` (t < 1), so
   neither overshoot nor near-target adjustment applies here either.
   The [interval verifier](roe_later.py) bounds the three face maxima
   on this input by [3284,3285], [2041,2042], [2106,2107] in thousandths.
   Thus 3284/1000 ≤ S₂ ≤ 3285/1000 and ν₂ = S₂/13 < 3/11.
   Acceptance advances time to 1/11 + 1/13.
3. Since 3 < S₂ < 72/13, the proposal (3/13)/S₂ lies strictly
   between 1/24 and 1/13. Overshoot clips it to T − t = 1/24.
   The tolerance branch sets the same value. The certified face maxima
   are now [4130,4131], [2557,2558], [2015,2016] in thousandths.
   Thus ν₃ = S₃/24 ≤ 4131/24000 < ν₂. The loop accepts again.

At each stage the selected dt justifies using the corresponding
[certified update](ROE_LATER.md#certified-bounds). All depths stay
positive through step two. The input state CFLs dt max(|m/h| + √h)
are at most 455, 476 and 472 thousandths. The loop keeps the third
update with negative depth in cell 1. Each acceptance adds dt to time
and increments both the local count and `status['numsteps']`. At three
of ten slots used, t = T breaks the loop and status returns normally.
There is no fourth Roe solve. The cache holds ν₃ while
`status['cflmax']` retains 3/11. The recorded dt extrema cover
proposals two and three before clipping.

[ROE_OUTPUTS.md](ROE_OUTPUTS.md) bounds the one-call depth threshold and
shows how prescribing an intermediate output reverses the final sign at
T = 41/200.

## Binary64 observations

    UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/roe_controller.py

[The replay](roe_controller.py) uses the [pin-checking bridge](../../physverify/solvers/pyclaw_step.py)
with NumPy and stand-ins for the grid, patch and solution. The solution
forwards clock writes to the state and snapshots each attempt, including
any rollback. Both calls reached the stored target with no retries.
Values below are rounded for display.

| Solver | Step | Used dt | Wave CFL | State CFL | Time | New h₁ |
|---|---:|---:|---:|---:|---:|---:|
| Roe | 1 | 0.090909 | 0.272727 | 0.454545 | 0.090909 | 0.581201 |
| Roe | 2 | 0.076923 | 0.252690 | 0.475363 | 0.167832 | 0.222791 |
| Roe | 3 | 0.041667 | 0.172094 | 0.471673 | 0.209499 | −0.028953 |
| HLL | 1 | 0.090909 | 0.454545 | 0.454545 | 0.090909 | 0.894655 |
| HLL | 2 | 0.046154 | 0.159328 | 0.159328 | 0.137063 | 0.867610 |
| HLL | 3 | 0.066849 | 0.207768 | 0.207768 | 0.203912 | 0.849316 |
| HLL | 4 | 0.005587 | 0.015014 | 0.015014 | 0.209499 | 0.850670 |

The HLL control used the same settings and target. Its own four steps
kept all depths positive. Both runs had finite physical arrays and row
sums within 10⁻¹³ of (5, 0) after every acceptance. These are observations
on this build. The real argument concerns this Roe example only and gives
no floating-point guarantee.
