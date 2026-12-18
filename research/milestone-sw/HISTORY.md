# Periodic HLL through a finite history

**Proved by hand.** In one pinned `evolve_to_time` call, after every finite
prefix of attempts ending in acceptance or adaptive rollback, the physical
cells have strictly positive depths and their initial total mass and momentum.
They equal the composition of just the accepted updates, using each actual
dt. This includes acceptance at CFL 1. A fixed CFL exception leaves the
**rejected** trial visible. The result still applies to the preceding
accepted values, which may no longer be stored.

Use the [first-step assumptions](PERIODIC_STEP.md#path-and-assumptions)
and [controller assumptions](ATTEMPTS.md) throughout. Start fresh with
one serial 1D state and clock, N ≥ 1, positive depths, real momenta,
g, dx > 0, Python `ClawSolver1D`, order 1, `shallow_hll_1D`, two ghosts
each side, both periodic boundaries active, no capacity, aux, source,
hooks, gauges or outside changes. Use real arithmetic, successful operations,
ordinary views and value copies even on overlap. Take `cfl_max=1`, initial
dt and cap positive, and for adaptive stepping a finite nonnegative integer
budget and desired CFL in (0,1].

## Induction on attempts

**Storage.** Write Q for `solver.qbc`, I for `Q[:,2:-2]` and q for the
last accepted values (initially the input). Before every attempt q has
positive depths and the initial totals. `state.q` holds q, either in
separate storage or as I. For N = 1
both inner ghosts also equal the single cell A. No other ghost condition
is needed. [Setup](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L195-L219)
[allocates and fills](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L341-L349)
a separate Q, giving `[0,A,A,A,0]` for N = 1 as in
[the two fills](PERIODIC_STEP.md#two-fills-by-inspection). This establishes
the base case. Each [adaptive backup](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L605-L618)
copies the current cells with `copy('F')` and saves the time **before**
the step. Even when the input is I, the copy is independent of Q.

**Selection and fill.** [Classic step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L123-L135)
[selects dt](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L531-L552)
before resetting the cache to zero. Initially `dt_old` is
[None](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L90).
The first or fixed proposal keeps dt. Subsequent adaptive proposals use
the last trial's dt and cached ν, even after rejection, taking
min(cap, dt · desired / ν) for ν > 0 and the cap otherwise. Each proposal
is positive. With a finite target every attempted iteration starts below it
by the [entry](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L575-L605)
and [exit](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L653-L666)
tests. Either adjustment replaces dt by the positive remainder, possibly
increasing it.

[Every step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L289-L328)
[fills](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L371-L437)
by [writing q to I](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L271-L286)
first. This is exact self-assignment after acceptance and overwrites the
whole rejected interior after rollback. The [lower](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L461-L463)
then [upper](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L502-L504)
stores copy columns N,N+1 to 0,1 and 2,3 to N+2,N+3.

- N ≥ 3 uses the last two then first two physical columns (one shared
  source at N = 3). At N = 2 both copy the same two physical columns.
  Neither store overwrites any source. All stale ghosts are replaced.
- N = 1 maps `[*,L,A,R,*]` to `[L,A,A,A,R]` by the overlapping copies.
  L = R = A by induction, so all five columns agree.

**Trial.** Thus all N+3 pairs, including the unused last one, are periodic
with positive depths even following a negative trial. In
[HLL](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L119-L165)
the depths, their roots and the root sum are positive, and
s₂ − s₁ ≥ 2 c̄ > 0. All divisions and roots are defined. [COLUMNS.md](COLUMNS.md)
gives fresh, initialized outputs before the overlapping
[updates](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L338-L351).
For N = 1 the flux jump vanishes and the middle state is
(s₁ A − s₂ A)/(s₁ − s₂) = A. Both waves and fluctuations vanish, so
**even the inner ghosts stay A** on every trial.

At order 1 with λ = dt/dx, [STEP_INDEX.md](STEP_INDEX.md) and
[the flux identity](SYMBOLIC_LINK.md) give, modulo N and in both rows,

    trial[k] = q[k] − λ (F(q[k],q[k+1]) − F(q[k−1],q[k])).

Both subtractions use fluctuations from the same input. No root or
division uses a partially updated depth. Each face occurs once with
each sign, preserving dx times each physical row sum.

The reduction uses both signs of λs for both waves at j = 0,…,N+1.
Face (j−2) mod N runs through all faces once at j = 2,…,N+1.
The first two columns add repeats.
[One report](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L384-L385)
therefore sets the [serial cache](../../physverify/solvers/vendor/clawpack/pyclaw/cfl.py#L19-L29)
to ν = λ max |s| on this input. [Copyback](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L245-L247)
binds `state.q` to I before the decision. Older views of I already show
this trial.

**Decision.** [The loop](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L618-L651)
ignores the step return (False even at equality) and
[rejects only above 1](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L524-L529).

- Acceptance keeps I and increments the count. Since s₁ ≤ uL − cL < uL
  and s₂ ≥ uR + cR > uR, [§b](SCOPE.md#b-hll-positivity) gives strict
  positivity for every cell at its local CFL ≤ ν ≤ 1. The trial becomes q.
- Adaptive rejection rebinds `state.q` to the saved copy and restores time.
  Q and old views retain the trial while q is unchanged. Both continuing
  branches preserve the invariant, completing the induction.
- Fixed rejection raises without restoring I or advancing time or count.
  Continuing from this exception is outside the result.

**Successive normal calls** on the same untouched objects inherit the
invariant. [The setup flag](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L300)
[skips reallocation](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L572-L583).
The local count and start time restart, while dt, `dt_old`, cache and
status persist. A zero-attempt return preserves the cells. Adaptive
acceptance adds dt to time. Fixed acceptance sets t = tstart + (n+1) dt
at zero-based attempt n, which can differ from accumulating the used steps.
The result makes no claim about reaching a target, binary64 execution,
Lean or convergence.

## Exact replay of examples

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/history.py
```

[history.py](history.py) runs the pinned loop via the [exact bridge](../../physverify/solvers/pyclaw_step.py)
with object arrays, [rational roots](roe_cfl.py), grid, patch and
[solution stand-ins](attempts.py). It checks every padded solve input,
each trial against the [parsed update](../../physverify/schemes/replay.py#L133),
local and cached CFL against λ max(|u| + √h) by §b, decisions, aliases,
cells, totals, counts and time. All six histories passed with g = dx = 1,
desired CFL and cap 1. A and R mark accepted and rejected dt values.

| Initial cells | Mode | Observed attempts |
|---|---|---|
| N = 1, (1,1) | Adaptive | 1 R, 1/2 A, 1/2 A |
| Same, start 3·10¹³, interval 3/4 | Fixed | 1/4 A, 1/2 A, clock gains 1 |
| Unit depths, momenta (2,−2) | Adaptive | 1/3 A, 1/3 A, 3/5 A |
| Depths (49,49,1,1), at rest | Adaptive | 66/875 A, 1/7 R, 4805/36391 A |
| Unit depths, momenta (−24,−24,24,24) | Adaptive | 1/25 A, 100 R, next call 245/3223 A |
| Same | Fixed | 1/25 A, 100 R, CFL exception |

At rest the first update raises the maximum speed from 7 to 36391/4805.
The proposal based on 7 fails. The retry succeeds at equality in the
same call. In the last two runs the start is 9999·10¹² and the interval
100 + 1/25. The tolerance is about 99.99, so the second proposal 1/25
jumps to 100. The depth of cell 0 changes from 49/25 to −13919/10225 in scratch.
After two adaptive slots the restored depth is 49/25 and the next call
uses `tend=None`. The fixed exception exposes the negative depth.
