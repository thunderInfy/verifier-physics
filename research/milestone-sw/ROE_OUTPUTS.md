# An extra output target reverses the final Roe depth

**At time 41/200, cell 1 ends negative in three steps and positive in four.**
The only change is an intermediate `evolve_to_time` target. All attempts
are accepted, with strictly positive input depths and both CFLs below 1/2.
Prescribing the intermediate output time clips step two. Simply observing
the trajectory would leave it unchanged.

Start each case fresh at zero with the [ROE_LATER](ROE_LATER.md) wet start.
Use three periodic cells numbered from zero, h = (1,1,3), m = (0,−4,4),
g = dx = 1, serial classic Python order 1 Roe, `efix=False`, two ghosts
per end, no aux, capacity, sources, gauges or hooks. Set `dt_variable=True`,
`dt_initial=dt=1/11`, `dt_max=1`, `cfl_desired=3/13`, `cfl_max=1/2`,
`max_steps=10`. Each call is `evolve_to_time(solution, T)` with an
absolute target T. A calls once with T = 41/200. B calls twice, first
with T = 41/400 and then with T = 41/200, reusing the same solver and
solution without a reset. Both runs stop at 41/200.
There is **no fourth update in A**.

## Real arithmetic

[The verifier](roe_outputs.py) encloses final h₁ in **[−0.001772, −0.001771]**
for A and **[0.001658, 0.001659]** for B. Below each integer n denotes
[n, n+1] in millionths, except that starred clocks are exact in those units.
CFLs use the input. Depths and clocks show the accepted output.

| Step | Proposal | Used dt | Clock | State CFL | Wave CFL | h₀ | h₁ | h₂ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Both 1 | 90909 | 90909 | 90909 | 454545 | 272727 | 1736763 | 581201 | 2682035 |
| A2 | 76923 | 76923 | 167832 | 475363 | 252689 | 2214816 | 222791 | 2562392 |
| A3 | 70250 | 37167 | 205000* | 420745 | 153512 | 2385952 | −1772 | 2615819 |
| B2 | 76923 | 11590 | 102500* | 71628 | 38075 | 1808797 | 527195 | 2664007 |
| B3 | 70250 | 70250 | 172750 | 455871 | 235555 | 2228792 | 194309 | 2576897 |
| B4 | 68822 | 32249 | 205000* | 404344 | 138646 | 2373546 | 1658 | 2624794 |

### By inspection of the pinned code

As in [HISTORY](HISTORY.md), setup allocates scratch once. Each
[fill](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L371-L437)
writes the interior (self-assignment after acceptance) and replaces both
[ghost pairs](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L461-L504), giving cell indices 1,2,0,1,2,0,1. All six
[Roe solves](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L59-L97)
therefore read the same periodic input before either subtraction.
[The update and CFL reduction](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L311-L354)
use face columns 0 through 4, covering every face. With w and b from
[ROE_LATER](ROE_LATER.md#update-and-interval-proof), speeds are w ± b.
The [serial cache](../../physverify/solvers/vendor/clawpack/pyclaw/cfl.py#L19-L29)
gets ν = dt S with S = max over faces of |w| + b. The separate state
CFL is dt max over cells of (|m/h| + √h). [Copyback](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L384-L385)
binds the state to the [interior view](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L239-L247).

[Selection](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L531-L552)
precedes [cache reset](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L123-L135).
Initially [dt_old is None](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L90),
so the solver ignores the initial cache and stores 1/11 in `dt_old`,
which stays set.
Thereafter it proposes min(1, dt · (3/13) / ν) using the last **used**
dt and cached ν. Thus step two has the same proposal in both cases.
B clips it to 41/400 − 1/11. The third proposals agree exactly in real
arithmetic because dt cancels in dt / ν and step two had the same input.
A clips this proposal to finish, while B takes it in full.

[The loop](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L572-L666)
backs up a copy each attempt. It [rejects only above the wave limit](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L524-L529).
Here every trial stays in place, time increases by dt and the loop exits
at the target. A new call restarts the local count and start time while
retaining scratch, cells, dt, `dt_old`, cache and cumulative status.

### Checked with rational intervals

We use [the same interval operations and step](roe_later.py#L8-L77),
including integer square root bounds, initial wetness and the strict
state CFL check. For each fixed input the update is affine in dt. Taking
the componentwise hull of the two endpoint updates encloses every allowed
dt even when it depends on the input. We round cells and cached ν outward
to multiples of 2⁻⁶⁴ between steps. Absolute values include zero when the
interval straddles it, and maxima use endpoint maxima. Positive input
depths and checked positive divisors cover h, √h, root sums, 2b and ν.

The script checks positive remainders, positive proposals strictly below
the cap, both CFLs strictly between zero and 1/2, step counts, target
clocks and terminal signs. Each proposal either overshoots strictly or
leaves a gap greater than 10⁻¹³ t, above the code's tolerance. On overshoot
at t > 0 the first adjustment sets dt = target − t. The residual is then
identically zero, so the second test against 10⁻¹⁴ t repeats the assignment
and t + dt equals the target exactly. We use these identities to avoid
subtracting independent bounds for the same quantity.

### One-call depth threshold

For a single call with the [ROE_CONTROLLER](ROE_CONTROLLER.md) data and
settings, change only the target to T = 24/143 + r, with 1/28 ≤ r ≤ 1/23.
The first two steps remain 1/11 and 1/13, ending at 24/143. Their gaps
1/13 + r and r both exceed the tolerance 10⁻¹⁴ t. The rounded bound
S₂ ≤ 3.285 gives (3/13)/S₂ > 1/23, so the loop clips step three to r.
Scaling the state CFL bound at 1/24 gives state CFL ≤ (24 · 0.472)/23 < 1/2.
The wave CFL is at most 4.131/23 < 1/2, so the loop accepts.

The third input, wave signs and fluctuations are unchanged from
[ROE_LATER](ROE_LATER.md#certified-bounds). On that input h₁ ∈ [0.222, 0.223]
and m₂ − m₁ ∈ [6.040, 6.042]. Thus the final depth h₁(r) = h₁ − r(m₂ − m₁)
is affine and strictly decreasing, with unique zero r∗ = h₁/(m₂ − m₁).

    1/28 < 37/1007 = 0.222/6.042 ≤ r∗ ≤ 0.223/6.040 = 223/6040 < 1/27.

Cell 1 ends positive at r = 1/28 and negative throughout [1/27, 1/23].
This includes r = 1063/28600 for T = 0.205 and r = 603/14300 for T = 0.21.
Cells 0 and 2 stay positive. Each depth is affine in r and at 1/24 lies
strictly above its positive input interval, so both increase with r.
The call ends at T without taking another step from zero or negative depth.
These real bounds do not cover the split schedule or binary64.

## Binary64 observation

The [bridge](../../physverify/solvers/pyclaw_step.py) loads the pinned
solver and Roe routine with ordinary NumPy. Grid, patch and one-state
solution are stand-ins. The solution forwards time and snapshots cells,
used dt and cache on each clock write. A rollback would also write the
clock and fail the acceptance check. We check storage sharing and reuse,
counts, clocks, finite states, positive input depths and both CFLs. We
reconstruct proposals from the previous dt and cache to check clipping
and compare the cached CFL with the three input faces. No solver method
is replaced.

| Step | Used dt | Clock | State CFL | Wave CFL | h₀ | h₁ | h₂ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Both 1 | .09090909 | .09090909 | .45454545 | .27272727 | 1.73676343 | .58120129 | 2.68203528 |
| A2 | .07692308 | .16783217 | .47536338 | .25268958 | 2.21481661 | .22279127 | 2.56239212 |
| A3 | .03716783 | .20500000 | .42074556 | .15351290 | 2.38595227 | −.00177165 | 2.61581939 |
| B2 | .01159091 | .10250000 | .07162862 | .03807573 | 1.80879735 | .52719542 | 2.66400723 |
| B3 | .07025014 | .17275014 | .45587148 | .23555511 | 2.22879283 | .19430947 | 2.57689770 |
| B4 | .03224986 | .20500000 | .40434441 | .13864622 | 2.37354684 | .00165824 | 2.62479492 |

These are rounded observations. The real proof relies on the transcription
and interval code. Neither result guarantees positivity for other schedules
or bounds floating-point error.

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/roe_outputs.py
```
