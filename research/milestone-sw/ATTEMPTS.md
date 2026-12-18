# What survives a rejected periodic PyClaw step?

**A normal return can leave time unchanged or short of the target.** Check the
clock and the change in `status['numsteps']` before counting an update.

We inspect the [first periodic step](PERIODIC_STEP.md) and its retries
from the same input. Use a fresh serial Python order-1 solver, Roe or HLL,
positive depths, real arithmetic, no hooks, source or gauges, and one state
whose clock is `solution.t`. Keep the linked setup and array assumptions.
Take `cfl_max = 1`, positive dt and `dt_max`, and for adaptive steps a
nonnegative integer budget and 0 < `cfl_desired` ≤ 1.
No whole-run, binary64 or formal guarantee follows.

## One trial

[Classic step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L123)
selects dt before resetting the CFL cache to zero. The
[local loop](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L347)
reduces both signs on columns 0 through N+1 of N+3 pairs. These cover all
periodic faces, with duplicates. Its [one report](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L384)
is ν = dt S/dx for maximum absolute physical wave speed S.
[Serial CFL](../../physverify/solvers/vendor/clawpack/pyclaw/cfl.py#L19)
thus caches max(0, ν) = ν. Then [copyback](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L245)
binds `state.q` to the updated `qbc[:,2:-2]` view **before** either decision.

[step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L134)
returns False for ν ≥ 1 and True below. [evolve_to_time](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L618)
ignores that return and sets `accept_step` from [the strict rejection test](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L524).

- **ν ≤ 1**, including equality, keeps the trial, advances time and increments
  both the call's accepted count and cumulative `status['numsteps']`. The
  [status maximum](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L201)
  `cflmax` incorporates ν, starting at −∞.
- **ν > 1** advances neither clock nor count. [Fixed dt](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L647)
  includes ν in `cflmax` and raises `Exception('CFL too large, giving up!')`.
  **The rejected trial remains in `state.q`.**
- [Adaptive rejection](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L641)
  restores `solution.t` and rebinds `state.q` to the independent
  [backup](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L609)
  made with `state.q.copy('F')`. The original input array and `cflmax` are
  untouched. The trial dt and cached ν survive. Scratch `qbc` and its
  aliases still show trial values and can change on reuse.

Thus the [HLL positivity bound](SCOPE.md#b-hll-positivity) covers the accepted
update. Adaptive restoration preserves the positive input. Rejected trial
depths can be negative, even in the state visible after a fixed-step exception.

## When is there another attempt?

[Setup](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L575)
sets the fixed budget to one for `tend=None`. For a finite interval Δ
it uses m = int((Δ + 1e-10)/dt) and raises if |m dt − Δ| > 1e-5 Δ.
This can allow a small shortfall even with every fixed trial accepted.
Adaptive desired CFL above one raises. After those checks a target at or
behind the start sets the budget to zero.

[The loop](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L605)
spends one slot per attempt. [The exit checks](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L653)
break after one attempt for `tend=None`, even on adaptive rejection.
With zero adaptive slots this mode simply returns. A rejected adaptive
trial gets a retry within this call exactly when a finite target is still
ahead and a slot remains. At exhaustion short of a finite target, the loop
raises only for adaptive stepping with **accepted count == max_steps**
in this call (including 0 == 0). Any rejection defeats that test.

[Time selection](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L531)
starts with `dt_old=None`, records the initial dt and skips the cap on
that first proposal. Only at the next adaptive selection does positive
cached ν give

    p = min(dt_max, dt_used * cfl_desired / ν).

Status `dtmin` and `dtmax` track these capped proposals before target adjustment.
A nonpositive cache instead selects `dt_max` without recording those extrema.
If a zero dt is used, ν = 0 counts as accepted with no time advance.
For a future target, overshoot clips to r = tend − t. The separate test
`r - dt < 1.e-14*t` sets dt to r too, possibly **increasing** it above the cap.

On retry the [fill](PERIODIC_STEP.md#two-fills-by-inspection) rebuilds the
same pairs from restored values. For N ≥ 2 both ghost sources are physical.
For N = 1 all pairs were identical, so zero fluctuations left even the
inner ghosts intact. Thus S is unchanged and p S/dx ≤ `cfl_desired`.
Without upward adjustment (in particular at t = 0), the retry is accepted.
The tolerance can defeat this at positive t.

## Exact HLL replay

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/attempts.py
```

[attempts.py](attempts.py) observes the pinned loop through the
[exact bridge](../../physverify/solvers/pyclaw_step.py) and [rational-root adapter](roe_cfl.py).
Grid and solution are stand-ins. The clock forwards to `state.t`.
With g = dx = 1, unit depths and momenta (−2,0,2), S = 3. At used dt = d
the trial rows are (1+d/2, 1−d, 1+d/2) and (−2+13d/2, 0, 2−13d/2).
All nine checks passed. Defaults here are adaptive, t = 0, initial dt and
cap 2, desired CFL 1/2. A and R denote acceptance and rejection.

| Case | Target | Slots | Used dt and decision | Time gained | Steps | cflmax | Exit |
|---|---|---|---|---|---|---|---|
| Clipped, step returned False | 1/3 | 2 | 1/3 A | 1/3 | 1 | 1 | return |
| Fixed | None | 1 | 2 R | 0 | 0 | 6 | CFL error |
| Fixed dt 1/3 | 1/3 + 10⁻⁶ | 1 | 1/3 A | 1/3 | 1 | 1 | return |
| Single attempt | None | 2 | 2 R | 0 | 0 | −∞ | return |
| Exhausted | 2 | 1 | 2 R | 0 | 0 | −∞ | return |
| Retry | 2 | 2 | 2 R, 1/6 A | 1/6 | 1 | 1/2 | return |
| Cap 1/8 | 2 | 2 | 2 R, 1/8 A | 1/8 | 1 | 3/8 | return |
| Cap 1/8, t = 10¹⁵ | t+2 | 2 | 2 R, 2 R | 0 | 0 | −∞ | return |
| Initial dt 1/3 | 2 | 1 | 1/3 A | 1/3 | 1 | 1 | budget error |

The fixed dt 1/3 run stops 10⁻⁶ short. At t = 10¹⁵ the retry proposal
is 1/8 but the gap 15/8 is below the tolerance (about 10).
Both trials have ν = 6 and middle depth −1.
