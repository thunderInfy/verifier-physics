# The notebook's own runs: do they converge, and how fast?
Note, 2026-12-22, corrected 2026-12-23; on 2026-12-25 the last argued steps went to Lean. The convergence report decides Statement N for one run: `jump_route` in
`physverify/solvers/clawpack.py`. Real arithmetic; **float rounding is not modelled**. We have not looked for a printed version of our own steps.

**Answer.** Yes, for all three data (2, 1), (1, 2), (−1, 2), with the entropy fix. On every grid the L1 window error is at most
|a − b|·(√(M·T·Δx) + (3/2)Δx), up to the time the run reaches. The proof is direct. In real arithmetic it is
one Lean theorem about PyClaw's step and Courant number as we transcribed them: `pyclaw_jump_bound` in `JumpRun.lean`. It asks for
steps with Δt ≥ 0 and a Courant number of at most 1, and nothing else of the step control. Every step with Δt ≥ 0 that PyClaw accepts with
`cfl_max` ≤ 1 is one, so it covers accepted fixed steps too. This is what the code checks. A second, older proof goes through [OS] Theorem 3. It asks for more and gives no
rate, and the code does not use it. The one case left out is a > 0 > b.

**Correction, 2026-12-23.** The former Statement N had a fault. Its hypothesis (F) asked every run of the family to reach T. PyClaw may
lengthen a step to land on an output time, and with that rule taken literally no run reaches T once Δx is below about 1e-14·T·M ("The step
rule at an output time"). So for a > b, where (F) allowed the lengthening, the statement was true but empty for the literal rule. The new
statement speaks about the time the run reaches.

Labels: CITED (published theorem), PROVEN (in Lean already), ARGUED (our proof on paper), READ (from the source code), TESTED (runs,
which prove nothing), OPEN. Two more since 2026-12-23, both over the real numbers, with the theorem named beside the label:
- **proved in Lean**: `NotebookRuns.lean`, `FanRate.lean` and `ShockRate.lean`, about the scheme (G) with given steps, and `JumpRun.lean`,
  about PyClaw's step and Courant number as transcribed there, for steps with a Courant number of at most 1;
- **proved in Lean for the idealised control**: `NotebookCfl.lean`. Its structure `Control` assumes λ_k ≥ 0, λ_k s_k ≤ 1,
  λ_k s_{k−1} ≤ κ for k ≥ 1, and Σλ_k Δx ≤ T.

**What stays trusted.** That the transcription matches the Python source (READ, line numbers in `JumpRun.lean`, and TESTED, see "The test of the
transcription"; not proved). That the fan and the shock are the *only* entropy solutions for their data (CITED, Kruzkov 1970; that they are entropy solutions is proved in Lean, `EntropySolution.lean`). That the logged steps are the ones PyClaw accepted (READ: the log is written after the acceptance test).
Floating point is not modelled. For the second proof only: that PyClaw's control satisfies `Control`, and steps 9 and 10. The verdict of this
note is therefore "covered", not VERIFIED.

**The test of the transcription** (`transcription_check/transcription.json`, made independently of the transcription's authors). It compares
the transcribed step and Courant number with PyClaw's own solver lines in exact fractions: 3,120 exhaustive cases and 2,000 random ones (seed
314159), with 0 differences. The limits: the solver lines ran on a small stand-in for NumPy arrays, not on real NumPy. The full driver and
the state and CFL cache classes were not run. A test on finitely many cases is not a proof. It also found that a Courant number of at
most 1 is not PyClaw's acceptance test when `cfl_max` < 1; the wording here was corrected for that on 2026-12-25. No theorem changed.

Symbols, Theorem A, Propositions B and C, and [OS] are those of `VARIABLE_DT_STATEMENT.md`; "H10" is
`H10_REDUCTION.md`, "Unequal time steps". In short: F(l, r) = max(max(l,0)²/2, min(r,0)²/2); (G) is u_i' = u_i − λ_n[F(u_i, u_{i+1}) −
F(u_{i−1}, u_i)], λ_n = Δt_n/Δx; s_n = max|u_i^n| over the window cells; M = max(|a|, |b|); κ = `cfl_desired`; K = number of output times.

**The runs** (READ, notebook cells 10, 11 and 17). `setup(q_l, q_r, N=N, efix=True)` with N = 200 set in the cell; `setup`'s own
defaults are N = 500 and `efix=False`. x in [−1, 1], a = q_l where the cell centre is ≤ 0, b = q_r elsewhere, T = 1/2, order 1,
Python kernel, `extrap` at both ends. The time-step settings are PyClaw's defaults: κ = 0.9, `cfl_max` = 1, K = 10.

## The statement
**Hypotheses.**
- **(S) Settings.** Order 1, Python kernel, `efix=True`, `extrap` at both ends, equal cells, no source, capacity function or hook,
  `cfl_max` ≤ 1.
- **(D) Data.** Each cell starts with exactly a if its centre is left of x0 and exactly b if it is right of x0 (a centre at x0: either). a ≠ b,
  and at least one cell on each side. So the starting jump sits on a cell face, at most Δx/2 from x0 (proved in Lean).
- **(E) Ends.** a ≤ 0 or b ≥ 0. (For a < b this always holds.)
- **(A) Steps.** Any steps with λ_n ≥ 0 and λ_n s_n ≤ 1, equal or not. The run reaches the time τ = ΣΔt_n ≤ T. For t_n ≤ t < t_{n+1}, "the run at time t"
  is u^n, constant on each cell.

**Statement N.** Under (S), (D), (E), (A), on every grid and for every t ≤ τ,

    L1 window error at t  ≤  |a − b|·( √(M·T·Δx) + (3/2)·Δx ).
The error is the integral over the window of |run − entropy solution from the jump at x0|.

**Labels of Statement N.** Proved in Lean for real numbers: `pyclaw_jump_bound`, one theorem with everything below inside. READ and
TESTED, not proved: the transcription. Proved in Lean, in `EntropySolution.lean`: fan and shock are
entropy solutions. CITED: each is the only one. Floats not modelled. In detail:
- *The scheme*, a jump on a cell face, and given steps with 0 ≤ λ_k and λ_k·|cell| ≤ 1 on the window. At the end t_n
  of a step the error is at most |a − b|√(M·t_n·Δx): `fan_rate` for a < b; `shock_rate` for a > b under (E), where the shock may leave the
  window. Inside a step it is at most |a − b|(√(M·t·Δx) + Δx): `fan_rate_between`,
  `shock_rate_between`. These two need a next step; `pyclaw_jump_bound` also takes t = τ. `fan_limit`, `shock_limit`: one mesh
  width serves all grids, windows, accepted steps and step ends up to T.
- *The (3/2)Δx.* One Δx is the term inside a step. The other Δx/2 is for a jump x0 off the cell faces: moving it to the nearest
  face costs at most |a − b|Δx/2 (`jumpSolution_shift`, `JumpDataNear.face`). If x0 is a distance e < Δx/2 from a cell centre and that cell is on
  the wrong side, |a − b|e is added: `pyclaw_jump_bound_near`.
- *The code's step* is (G): `pyRun_eq_windowRun`, for the step with the fix and `extrap` ghost cells as transcribed (READ and TESTED).
- *PyClaw's accepted steps satisfy (A)* if `cfl_max` ≤ 1 and Δt ≥ 0: `accepted_of_pyAccepted` (below).
- *The exact solution*: the explicit fan and the explicit shock, against which Lean measures the error, are entropy solutions of Burgers' equation
  with these initial data, in the sense of Kruzkov (1970), on the whole line: `jumpSolution_shift_isEntropySolution` (`EntropySolution.lean`).
- *CITED*, not proved: each is the only entropy solution for its data (Kruzkov 1970).
- *Not covered*: floating-point numbers, and a > 0 > b.

So on any grids Δx → 0 with a, b, T fixed, the error up to τ tends to 0, uniformly in t ≤ τ, with this rate. The steps, κ, `max_steps` and
the window may change with the grid. If a run stops at τ < T, Statement N alone says nothing about (τ, T]; `JumpTime.lean`, next, does. That a run reaches T is a separate fact, read
from the log of that run.

**At T itself, when the steps add up to a time beside it** (proved in Lean: `JumpTime.lean`). Let t be a time the bound covers and T ≥ 0, before
or after t. The exact solution changes by at most |a − b|·M·|T − t| in L1 between t and T, over any window (`jumpSolution_time`). So the values
of the run at t are within |a − b|·(√(M t Δx) + (3/2)Δx + M|T − t|) of the exact solution at T (`pyclaw_jump_bound_at`; with a
doubt e about the side of a cell centre, `pyclaw_jump_bound_near_at`). This is for a gap of rounding size. For a run that really stops early it is
still true, but the last term is large and it says little. The report uses it when the run reached T ("The time reached", below).

**PyClaw's accepted steps satisfy (A), if `cfl_max` ≤ 1 and Δt ≥ 0.** PyClaw compares with `cfl_max` its own number p_n = λ_n·(largest |mean of two neighbours| over all
interfaces, the two ends with their ghost copies). The cells are monotone in i (Proposition B), so the largest mean is at an end, where
the ghost copies the cell. There the mean is the end cell itself. So p_n = λ_n s_n, and an accepted step has λ_n s_n ≤ `cfl_max` ≤ 1.
(Proved in Lean, with the limit 1: p_n ≤ 1 at every step gives λ_n s_n ≤ 1, `accepted_of_pyAccepted`, and back, `pyAccepted_iff`. That PyClaw
rejects exactly when p_n > `cfl_max` was READ.) This needs sorted cells, not (E). The converse, that PyClaw accepts every step with p_n ≤ 1,
needs `cfl_max` = 1. For a fixed step with λM ≤ 1, p_n ≤ 1 at every step (`pyAccepted_of_fixed`). So with `cfl_max` = 1 every step is accepted.
With `cfl_max` < λM the first step is rejected, as p_0 = λM.

**Given up.** The bound is not sharp: for shocks one should expect better than √Δx. It says nothing on a > 0 > b, on floats, or on data
other than the one jump of (D). A √Δx rate for monotone schemes is classical (Kuznetsov, CITED). We have not searched for this proof in print.

## The proof
Assume a ≠ b, so M > 0. The reflection x → −x, u → −u maps (G) to itself and (a, b) to (−b, −a). "Mirror" means this.
Let W be the run of (G) on the whole line, from a left of the starting jump and b right of it, **with the steps Δt_n the bounded run took**.
"Left cells" and "right cells" are those left and right of the jump in the starting data. This is the proof on paper. The Lean proof bounds
the same squared error, but as sums over the cells, and does not state every step below.

**Step 1. Signs** (proved in Lean: `run_right_nonneg`, mirror `run_left_nonpos`). *If b ≥ 0 and λ_k M ≤ 1 for all k < n, all right cells of W are ≥ 0 at step n.* Take a right cell with value
q ≥ 0, right neighbour r ≥ 0 and left neighbour p of any sign. Then F(q, r) = q²/2 and F(p, q) ≥ 0, so
q' = q − λq²/2 + λF(p, q) ≥ q(1 − λq/2) ≥ 0. The last part needs only λq ≤ 2. Mirror: if a ≤ 0, all left cells stay ≤ 0.

**Step 2. Inflow** (proved in Lean: `run_left_eq`, mirror `run_right_eq`). *If a > 0 and b ≥ 0, every left cell of W equals a at every step.* All values stay ≥ 0, so F(l, r) = l²/2
at every interface. A left cell and its left neighbour both hold a, so in-flux and out-flux are both a²/2. Mirror: if a ≤ 0 and
b < 0, every right cell equals b at every step.

**Step 3. Both ends** (proved in Lean: `windowRun_eq_run`). *Under (E), if λ_k M ≤ 1 for k < n, the bounded run equals W on the window at step n.* The two can differ
only through the flux at an end, so induct on the step. Under `extrap` the right-end flux is F(u, u) = u²/2, with u the last cell.
- b ≥ 0: in W the flux there is F(u, w), w the next cell. Both are ≥ 0 (step 1), so it is u²/2 as well.
- b < 0, so a ≤ 0: u = w = b (step 2), and the fluxes agree.

The left end is the mirror. **No step count and no distance enters.** For a > 0 > b neither lemma applies on both sides,
and the statement is false there: `windowRun_ne_run`, an exact example ("Left out", below).

### A rarefaction, a < b
Only the exact fan is used. λ_n M ≤ 1 may fail here, so the run need not equal W, and we work on the bounded run itself.

**Fan 1. Setting.** Move the exact solution's jump from x0 to the face where the data jump. That changes it by at most (b − a)Δx/2 in L1, at
every time. By induction on the steps, from λ_n s_n ≤ 1 alone:
- The cells stay in [a, b] (proved in Lean: `windowRun_mem_range`) and sorted (Proposition B; proved in Lean for the right
  cells when b > 0, `rightCells_run`; the left cells are the mirror).
- Right cells stay ≥ 0 if b ≥ 0, left cells ≤ 0 if a ≤ 0. This is the argument of step 1, which needs only λ_n q ≤ 2 for the cell's own value q.
- If a > 0, left cells stay a: all cells are ≥ 0, and `extrap` copies a. If b < 0, right cells stay b (mirror).

If b > 0, write the right cells as w_1 ≤ … ≤ w_R and put w_0 = max(a, 0). The flux into cell 1 is w_0²/2, because F(l, r) = 0 for l ≤ 0 ≤ r.
The flux out of the last one is w_R²/2. So 0 ≤ w_0 ≤ w_1 and w_i′ = w_i − (λ_n/2)(w_i² − w_{i−1}²). If a < 0, the left cells are the mirror of
this, with levels from max(−b, 0) to −a. Where the cells stay constant the exact solution is the same constant.

**Fan 2. Positions.** Put D = RΔx. For a level v in (w_0, b) let X_n(v) = Δx·#{i ≤ R : w_i^n < v} be where the run passes v, measured from the
face, and Y_n(v) = min(v·t_n, D) where the exact fan does. Both grow with v, and at t = 0 both are 0.

**Fan 3. One step moves levels.** Split each level: of a level v with X_n(v) < D, the share λ_n v moves one cell to the right and the rest
stays. Formally, on (w_0, b) × (0, 1) with area as the measure, Z(v, r) = X_n(v) + Δx if X_n(v) < D and r < λ_n v, else Z = X_n(v).
The share is at most 1: X_n(v) < D means v ≤ w_R ≤ s_n. Before the step the mass at positions below iΔx is w_i − w_0. A move is one
cell long, so what crosses to iΔx comes from the levels in (w_{i−1}, w_i): the mass ∫λ_n v dv = (λ_n/2)(w_i² − w_{i−1}²). So the
mass of {Z < iΔx} is w_i′ − w_0, for every i = 1, …, R. That fixes the distribution of Z: **the increasing rearrangement of Z is
X_{n+1}**. (This is a statement about the distribution. One random draw of the moves would not give the scheme's step.)

**Fan 4. The squared error.** For fixed v, Z − X_n has mean v·Δt_n and variance at most Δx·v·Δt_n over r. So the mean of (Z − (Y_n + vΔt_n))² is
at most (X_n − Y_n)² + Δx·v·Δt_n. Capping Y at D does not raise it, as positions are ≤ D. For a level already at D the error does not
grow. Rearranging Z in increasing order does not raise the integral, because Y_{n+1} grows with v. Sum over the steps:
∫(X_n − Y_n)² dv ≤ Δx·T·(b² − w_0²)/2 ≤ (b − w_0)·M·T·Δx.

**Fan 5. L1.** The area between two sorted graphs is the same read along x or along v, so the L1 error on the right cells is ∫|X_n − Y_n| dv, at
most (b − w_0)√(M·T·Δx) by Cauchy–Schwarz. The left side adds the same with its own levels, and the two level ranges together have
length at most b − a.

**Fan 6. Between steps.** For t in (t_n, t_{n+1}) apply 1 to 5 to a last step cut to end at t; it is accepted too. It differs from u^n by
Δx·Σθ_i(difference of neighbours) ≤ (b − a)Δx, with θ_i = λ(w_i + w_{i−1})/2 ≤ 1 for the cut step, and the mirror on the left. ∎

### A shock, a > b
By (E) and the mirror take a > b ≥ 0, so M = a. Put σ = (a + b)/2, the shock speed; 0 < σ ≤ M.

**Shock 1. Setting.** Move the exact jump to the face, as in Fan 1; the cost is at most (a − b)Δx/2. *λ_n M ≤ 1 at every step, and the
bounded run is W on the window.* Induct: if λ_k M ≤ 1 for k < n, then the bounded run is W on the window (step 3) and its left cells are a
(step 2). So s_n = M, and acceptance gives λ_n M ≤ 1. (The bound is step 5, `shock_cfl`.) From here work with W on the whole line; the
window error is at most the error on the line. Let u_1, u_2, … be the right cells of W and u_0 = a. By step 2 the flux is l²/2 everywhere, so
u_i′ = u_i + (λ_n/2)(u_{i−1}² − u_i²). As λ_n a ≤ 1, the values stay in [b, a] and fall with i. After n steps u_i = b for i > n.
(Proved in Lean: `run_shockCells`.)

**Shock 2. Positions.** For a level v in (b, a) let X_n(v) = Δx·#{i ≥ 1 : u_i^n ≥ v}, measured from the face. It falls as v grows. The exact
shock has every level at the same place, σt_n. At t = 0 both are 0. Levels may leave the window; they are counted on the line.

**Shock 3. One step moves levels.** Of each level v the share λ_n v ≤ λ_n a ≤ 1 moves one cell to the right. Formally Z(v, r) = X_n(v) + Δx
if r < λ_n v, else X_n(v), on (b, a) × (0, 1). Before the step the mass at positions ≥ iΔx is u_i − b. What crosses to iΔx comes from the levels
in (u_i, u_{i−1}): the mass ∫λ_n v dv = (λ_n/2)(u_{i−1}² − u_i²). So the mass of {Z ≥ iΔx} is u_i′ − b, for every i ≥ 1: **the decreasing
rearrangement of Z is X_{n+1}**.

**Shock 4. The squared error.** Put e = X_n(v) − σt_n. Over r, Z − X_n is Δx with probability λ_n v, so its mean is vΔt_n and its mean square is
Δx·v·Δt_n. Hence the mean of (Z − σt_{n+1})² = (e − σΔt_n + Z − X_n)² is

    e² + 2e(v − σ)Δt_n + Δx·v·Δt_n + [(v − σ)² − v²]Δt_n².
Integrate over v in (b, a):
- ∫e(v − σ) dv ≤ 0. This is Chebyshev's inequality: e falls with v, v − σ grows with v, and ∫(v − σ) dv = 0.
- ∫v dv = σ(a − b).
- ∫[(v − σ)² − v²] dv = σ²(a − b) − 2σ·σ(a − b) = −σ²(a − b) ≤ 0.

The target σt_{n+1} is the same for all levels, so any rearrangement of Z keeps the integral. So ∫(X_{n+1} − σt_{n+1})² dv ≤ ∫(X_n − σt_n)² dv +
Δx·Δt_n·σ(a − b), and in all ∫(X_n − σt_n)² dv ≤ Δx·T·σ(a − b) ≤ (a − b)·M·T·Δx.

**Shock 5. L1, and between steps.** On the left cells run and exact solution are both a. On the right the L1 error is the area between the
graphs, ∫|X_n − σt_n| dv ≤ (a − b)√(M·T·Δx) by Cauchy–Schwarz. For t inside a step use a cut step as in Fan 6. It differs from u^n by
Δx·Σ(λ/2)(u_{i−1}² − u_i²) = Δx·λσ(a − b) ≤ (a − b)Δx. ∎

**What the main proof uses.** Steps 1, 2 and 3, and from the second route only step 5. It uses no cited convergence theorem. Not used: κ, any rule
for choosing steps, a distance to the ends, [OS]. In Lean the growth of the squared error is `energy_step_le` and `right_energy` for a fan (Fan 4),
`shock_energy_step` and `shock_energy` for a shock (Shock 4). The rearrangement (Fan 3, Shock 3) belongs to the paper proof only: ARGUED.

## Second route, through [OS] Theorem 3 (not used by the code)
This is the older proof, kept as a second one. It gives λ_n M ≤ 1 for rarefactions too, and convergence without a rate. **The code does not
use it**, and checks neither (R) nor (F). It takes (S), (D), (E) as above, a variable step with 0 < κ ≤ `cfl_max` ≤ 1, and:
- **(R) Only if a < b.** κ < 1, and T·M·(1 + κ)/2 < d, where d is the distance from x0 to the right end if b = M, or to the left end
  if −a = M. If both hold, one of the two is enough.
- **(F) Family.** Δx → 0 on the same window, with a, b, x0, T, K and all solver settings but `max_steps` fixed. Each run has its own last
  time τ ≤ T (corrected 2026-12-23; before, τ = T was asked). For a < b also **the step control without the lengthening**: a step is
  cut to land on an output time, never lengthened to land on it. PyClaw does lengthen, by up to 1e-14·t. That adds up to 1e-14·T/Δx
  to λ_n, which has no bound as Δx → 0.

**Statement of the second route.** Under (S), (D), (E), (R), (F) the largest L1 window error over t ≤ τ tends to 0 as Δx → 0. (ARGUED, resting
on [OS] Theorem 3, CITED.) The steps keep their old numbers.

**Step 4. What the step control gives.** The labels differ by part:
- the rules: READ in PyClaw's source, `get_dt` and `accept_reject_step`; no code checks that the source follows them;
- W monotone in i: proved in Lean for a ≤ b (`run_mono_cell`), and for a > b under (E) by `run_shockCells` with step 2 and the mirror;
  p_n = c_n is ARGUED;
- λ_n M ≤ 1 as long as a window cell that starts at size M keeps size κM or more: proved in Lean for the idealised control
  (`cfl_of_end_cell`). The rules enter there as the hypotheses `accepted` and `first`.

As above, p_n = c_n = λ_n s_n. Step 0 has s_0 = M, so λ_0 M ≤ 1. For n ≥ 1 the last attempt was the accepted step n − 1, so without the lengthening
Δt_n ≤ κΔx/s_{n−1} at the first attempt. Then c_n ≤ κ and it is accepted. So λ_n M ≤ κM/s_{n−1}, and **λ_n M ≤ 1 as soon as s_{n−1} ≥ κM**.

**Step 5. Shocks, a > b** (proved in Lean for the idealised control: `shock_cfl`; of `Control` it uses only λ_k ≥ 0 and
λ_k s_k ≤ 1). By step 2 the cells that hold M in size keep it, so s_n = M and λ_n M = c_n ≤ 1 at every step, on every grid.

**Step 6. Rarefactions: one step** (proved in Lean: `rarefaction_le`, mirror `rarefaction_le_mirror`). Take b = M by the mirror, w_i as in Fan 1,
0 < η < M, y_i = max(M − w_i − η, 0). If λ_n M ≤ 1 then, with ν_n = λ_n(M − η/2) and J = max(M − max(a, 0) − η, 0),

    y_i′ ≤ (1 − ν_n) y_i + ν_n y_{i−1},   0 ≤ ν_n ≤ 1,   y_i^0 = 0 for i ≥ 1,   y_0 = J.
This is linear upwind at speed M − η/2, *below* M. (w_i′ = w_i − θ_i(w_i − w_{i−1}); y is a convex function of w; and θ_i < ν_n where y_{i−1} > 0.)

**Step 7. The linear scheme** (the bound is proved in Lean: `upwind_tail_chernoff`, from `upwind_tail`. It is a
statement on linear upwind started from 0 with inflow J ≥ 0, for ratios in [0, 1] that add up to at most m; no step control
enters). With m = (M − η/2)T/Δx, for i > m and all n up to τ: y_i^n ≤ J·exp(−(i − m)²/(i + m)).

**Step 8. The CFL bound for rarefactions** (proved in Lean for the idealised control: `rarefaction_cfl` and
`rarefaction_cfl_mirror` on a grid with an explicit inequality, `rarefaction_cfl_fine` on all fine grids; with step 3,
`rarefaction_window_fine`). By (R) choose η < (1 − κ)M with (M − η/2)T < d. With R right cells in the window, R ≥ d/Δx − 1. So there is
Δ0 > 0, depending only on a, b, κ, T, d, such that for Δx ≤ Δ0

    J · exp( −(R − m)²/(R + m) ) ≤ (1 − κ)M − η.                                   (T)
*Then λ_n M ≤ 1 at every step.* Induct. If it holds for k < n, the last window cell is w_R of W (step 3), and steps 6 and 7 give w_R ≥ κM at step
n − 1. So s_{n−1} ≥ κM, and step 4 gives λ_n M ≤ 1. Only steps before n are used, so the argument is not circular.

**Step 9. Convergence of W** (CITED + PROVEN + ARGUED). For Δx ≤ Δ0, λ_n M ≤ 1 at every step. If τ < T, let W go on to T with any steps with
λM ≤ 1. Then H10 steps 1-10 apply unchanged. They use (4.5) from c_n ≤ 1 (PROVEN, `cfl45_cells`), the weighted comparison (PROVEN,
`weighted_run_le`) and [OS] Theorem 3 for the cut-off data (CITED). Max Δt_n ≤ Δx/M → 0. So W converges to the entropy solution in L1 on
bounded sets of (x, t), t ≤ T. If x0 is not a face, the starting data are off by O(Δx) in L1, as in H10, "Cell averages". By step 3 the
bounded run is W on the window, up to τ.

**Step 10. Every time, not only on average in t** (ARGUED). F has slope at most M in each argument, so one step moves W by at most
2M|a − b|Δt_n in L1(ℝ). The Riemann solution moves by at most M|a − b| per unit time. So the L1 window error of W is, up to
O(max Δt_n), Lipschitz in t with a constant that does not depend on the grid. Its integral over [0, T] tends to 0, so its maximum
does too. ∎

**With and without the fix: the same run** (ARGUED, exact arithmetic). *Let a, b ≥ 0, or a, b ≤ 0. Then the runs with `efix=True` and with
`efix=False` are the same, on every grid.* This uses neither (R) nor steps 1 to 8. Proved in Lean, for (G) on the
window with accepted steps: the values stay in the range (`windowRun_mem_range`), and no two neighbours have l < 0 < r
(`windowRun_no_sign_change`). That the two runs of the code then coincide stays ARGUED. By Proposition B (c_n ≤ 1, copied ghost cells) the
bounded run with the fix keeps all its values in [min(a, b), max(a, b)]. So no interface ever has l < 0 < r. The fix acts only there,
and the speeds that set the steps never see it (B2). So, by induction on the steps, the run without the fix takes the same steps and
gets the same values.

## Which old steps change
The main proof uses none of the old steps of H10 and H11. In the second route:

| old step | here |
|---|---|
| H11: N ≤ constant cells on each side | replaced by step 3; no count |
| C3 and "From the whole line to the window": T·M/κ < distance | replaced by (E); (R) is for the CFL bound, and weaker |
| H10 fixed-step argument, steps 1, 2 | step 1 replaced by step 3; step 2 was already replaced by the weighted comparison |
| H10 "both cones in the window", step 5 "nothing is lost outside" | **dropped**. The claim is L1 on the window only. Waves may leave it |
| H10 "Unequal time steps", steps 1-10 | unchanged; they need λ_n M ≤ 1, now from steps 5 and 8 |
| Proposition B, c_n = p_n ≤ `cfl_max` | unchanged; its last remark (s_n = M while the end cells hold a, b) is replaced by steps 5 and 8 |
| Proposition C | needed only to size `max_steps`; max Δt_n → 0 follows from λ_n M ≤ 1 |

## The three data
Window [−1, 1], x0 = 0, T = 1/2, κ = 0.9, M = 2 in all three.

| | (2, 1) | (1, 2) | (−1, 2) |
|---|---|---|---|
| (S), READ, and (D) | hold | hold | hold |
| (E) a ≤ 0 or b ≥ 0 | holds, b ≥ 0 | holds, b ≥ 0 | holds, both |
| (A) accepted steps | PyClaw's acceptance test (READ) | same | same |
| left end; right end | cells stay 2; sign | cells stay 1; sign | sign (≤ 0); sign |
| **bound of Statement N, N = 200** | **0.115** | **0.115** | **0.345** |
| measured L1 error at T, N = 200 (TESTED) | 0.0067 | 0.0164 | 0.0377 |
| bound; measured, N = 1600 | 0.037; 0.0008 | 0.037; 0.0033 | 0.112; 0.0073 |
| second route: (R) T·M(1 + κ)/2 < d | not needed (shock) | 0.95 < 1, holds | 0.95 < 1, holds |
| second route: λ_n M ≤ 1 | every grid (step 5) | fine grids (step 8) | fine grids (step 8) |
| second route: even N enough for (T) | none needed | 7146 | 8710 |
| old condition T·M/κ < 1 | 1.11, fails | 1.11, fails | 1.11, fails |
| **verdict** | **covered**: bound proved in Lean, transcription of the code read and tested | same | same |

The N in (T) comes from a crude bound, for the second route only. Statement N does not need it. (−1, 1) is covered too, as (E) holds.

**Left out: a > 0 > b.** For a > |b| the left cells still keep a exactly, since F(a, r) = a²/2 for r ≥ −a. The right end is an
inflow end that the smeared shock can reach. A step count can still cover a single run: while N is at most the number of constant
cells on each side, the bounded run is the whole-line run (`H10_REDUCTION.md`). It fails at other sizes for the same data, and the code
does not use it. The report says NOT COVERED, which is a limit of our proof and not a finding against the run. An exact example is proved in Lean
(`windowRun_ne_run`): a = 2, b = −1, λ = 1/2, a window of the two cells 0 and 1, two steps. Cell 1 is then 1/2 on the whole line
and 47/64 on the window. TESTED: (3, −1), T = 1, N = 200 differs from the whole-line run by 0.217.

## Runs (TESTED)
Script: `notebook_runs.py`, beside this note (vendored solver, float64). "Gap" is the largest difference, over all cells and
steps, from a run on [−2, 2] with the same steps imposed. That run has a constant cell for every step, so it is the whole-line run.

| data | N | steps | cells a side | max λ_n·M | last cell at T | gap |
|---|---|---|---|---|---|---|
| (2, 1) | 200 / 400 / 800 / 1600 | 120 / 230 / 450 / 890 | 100 / 200 / 400 / 800 | 0.900 on all four | 1 on all four | 0 |
| (1, 2) | 200 / 400 / 800 / 1600 | same | same | 0.9189 / 0.9144 / 0.9104 / 0.9073 | 1.933 / 1.955 / 1.970 / 1.980 | 0 |
| (−1, 2) | 200 / 400 / 800 / 1600 | same | same | 0.9195 / 0.9147 / 0.9106 / 0.9074 | 1.932 / 1.955 / 1.970 / 1.980 | 0 |

- All runs are complete, with max c_n = 0.9. Steps exceed the constant cells every time, so a step count cannot cover these runs.
- For (2, 1) and (1, 2) the runs with and without the fix are identical, bit for bit, on all four grids. For (−1, 2) they differ.
  In exact arithmetic the first part is argued above, on every grid. In floats it is only what these runs show.
- The step control on these runs: next section. The L1 errors: "The three data".
- 200 random jumps under (E), run with random steps in exact rationals: steps 1, 2, 3 and 6 hold in every case.

## The step control on the recorded runs (TESTED)
Script: `notebook_control.py`, on the 12 runs above. The run's floats are read as exact rationals, and each excess (left side minus
right side) is computed exactly, with no tolerance. s_k is the largest |cell| of the window at step k, κ = 9/10. Four entries are
N = 200 / 400 / 800 / 1600.

| data | max λ_k·s_k − 1 | max λ_k·s_{k−1} − κ, k ≥ 1 | steps with λ_k·s_{k−1} > κ | lengthened steps | Σλ_k·Δx − T |
|---|---|---|---|---|---|
| (2, 1) | −0.1 on all four | 8.7e-17 on all four | 53 / 109 / 219 / 439 | 0 | −3.6e-16 / 2.7e-15 / 4.2e-15 / −7.3e-15 |
| (1, 2) | −0.1 on all four | 2.4e-16 / 1.4e-16 / 2.0e-16 / 2.2e-16 | 57 / 112 / 223 / 457 | 0 | −2.1e-16 / 1.9e-15 / 3.8e-15 / −6.0e-15 |
| (−1, 2) | −0.1 on all four | 1.4e-16 / 1.7e-16 / 2.6e-16 / 1.8e-16 | 56 / 114 / 227 / 455 | 0 | −2.9e-16 / 2.0e-15 / 3.7e-15 / −5.9e-15 |

- λ_k s_k ≤ 1 holds at every step.
- **Read strictly, the other two fail, by rounding only.** λ_k s_{k−1} ≤ κ fails at about half of the steps, by at most 2.6e-16;
  Σλ_k Δx ≤ T fails on 6 of 12 runs, by at most 4.2e-15. The lengthening explains none of it: no step was lengthened. The script
  repeats PyClaw's own choice in floats. Every step that does not end on an output time is that first attempt bit for bit, and
  no other step is longer than its first attempt. For the sum, PyClaw's own rounded t ends at exactly 1/2.
  Statement N needs only the first condition, λ_k s_k ≤ 1. For the second route: (R) is strict, so on a given run steps 4 to 8
  leave room for such excesses: take κ and T slightly larger (ARGUED). That covers the rounding of the steps, not of the cells. It
  is no statement for Δx → 0, where the rounding of the sum may grow with the number of steps; and these 12 grids are coarser than
  the N of (T).
- So these runs do not show what a lengthened step does ("The step rule at an output time"). The cells are floats too, not the
  exact cells of `Control`, so the table tests the hypothesis; it does not apply the theorem to a run.

What the controller uses (READ, our copy in `physverify/solvers/vendor/clawpack/pyclaw/`):
- κ and the acceptance bound, `classic/solver.py:86-87`: `self.cfl_max = 1.0`, `self.cfl_desired = 0.9`. The float 0.9 is
  2.2e-17 above 9/10. This is the κ of this note.
- Acceptance, `solver.py:526`: `if cfl > self.cfl_max:` rejects. Next step, `solver.py:533`:
  `self.dt = min(self.dt_max,self.dt * self.cfl_desired / cfl)`, with `cfl` from the last attempt, so from the cells one step earlier.
- Lengthening, `solver.py:551`: `if tend - t - self.dt < 1.e-14*t:`, then `self.dt = tend - t`.
- Cells and speed, `classic/solver.py:347-351`: `smax1 = np.max(dtdx[LL:UL]*s[mw,LL-1:UL-1])` and
  `smax2 = np.max(-dtdx[LL-1:UL-1]*s[mw,LL-1:UL-1])`, with `s[0,:] = 0.5 * (q_r[0,:] + q_l[0,:])` (`burgers_1D_py.py`). So
  PyClaw's speed is the largest |mean of two neighbours| over all interfaces, the two ends with their ghost copies included. It is
  s_k when the cells are monotone (step 4). On these 12 runs the two are equal at every step.

## The step rule at an output time
About PyClaw's source, not used by Statement N. (The rules READ, the consequences ARGUED, exact arithmetic.) A step that would end less than
ρt short of the output time is lengthened to land on it; ρ = 1e-14. Here the step is variable, 0 < κ ≤ C := `cfl_max` ≤ 1, and (S), (D), (E) hold.

**The proposals.** PyClaw proposes Δt·κ/c from the last attempt, capped by `dt_max`. So for n ≥ 1 the proposal is at most κΔx/s_{n−1} after the
accepted step n − 1, and κΔx/s_n (or `dt_max`) after a rejected attempt at step n. The cells stay in their range, so s_n ≤ s_{n−1}. Hence for n ≥ 1
a step that is not lengthened has λ_n s_n ≤ κ and is accepted. At t = 0 nothing is lengthened, since ρt = 0.

**A lengthened attempt that is rejected is never repaired.** The rejection means tend − t > C·Δx/s_n. The next proposal is not shorter than the
first one, so it is lengthened to tend − t again. The same step is rejected until the attempts run out. PyClaw then raises no error:
`solver.py:662-664` compares *accepted* steps with `max_steps`. The run stops short of that output time. If
the controller then asks for the next output, the run goes on from where it stopped.

**When a lengthened attempt can be rejected.** Let n ≥ 1. The proposal is at most κΔx/s_n, and lengthening needs tend − t − proposal < ρt.
So a lengthened attempt is rejected only if

    C·Δx/s_n  <  tend − t  <  κ·Δx/s_n + ρt.
This window is empty unless ρ·t·s_n > (C − κ)Δx. As t < T and s_n ≤ M:
- **If κ < C and Δx ≥ ρTM/(C − κ), no lengthened attempt is rejected.** Every output time is then reached while attempts last.
- For the notebook (ρ = 1e-14, T = 1/2, M = 2, C − κ = 1/10) that means Δx ≥ 1e-13, or N ≤ 2·10¹³. `max_steps` = 10000 attempts per output
  binds long before: an output interval is T/10 = 0.05 and a step about κΔx/M = 0.9/N, so it takes about N/18 steps. That reaches
  10000 near N = 180,000 (ESTIMATE, not run).
- **If κ = C, the window is open at every Δx.** "Tests of the proof" has a run that falls into it.

**So landing needs a coarse enough grid.** Take a landing step from t, not the first step of its output interval, and the step before it, from
t_prev. That one did not land, so it was not lengthened, and tend − t ≥ ρ·t_prev. Acceptance gives tend − t ≤ C·Δx/s_n. Hence
**ρ·t_prev·s_n ≤ C·Δx**.

**It fails for all small Δx**, on a fixed problem and at every output time, because s_n does not tend to 0:
- a > b: s_n = M (Shock 1).
- a < b: let d be the distance from x0 to the end on a side that carries M, and c = min(M, d/(2T)). On the outer half of that side the exact
  solution is at least c in size. So s_n < c/2 would make the error at least cd/4, which Statement N excludes on fine grids.

So every accepted step is O(Δx). A landing on the first step of an output interval is then excluded too, and t_prev tends to the output time.
So for κ < C there are two scales. For the notebook a miss is possible only below Δx = 1e-13 (N above 2·10¹³), and landing is
impossible below about 1e-14 (N above about 2·10¹⁴). *No family Δx → 0 with the literal rule has all its runs reach T.*

**What is left up to τ.** If the controller goes on to the later output times after a missed one (ours does, `logged_run`; PyClaw's own is
not in our copy) and has enough attempts, then T − τ < ρT + κΔx/s, s the last speed. The solution moves by at most M|a − b| per unit time. So the
last state is within M|a − b|·ρT, plus terms that tend to 0, of the solution at T. That is a bound of size 1e-14, not a limit 0.

**κ = 1.** Statement N covers it, whatever T·M/d is. That does not restore λ_n M ≤ 1: `rarefaction_cfl_fine_false` shows it can fail on grids as
fine as one likes for the idealised control.

## Tests of the proof (TESTED)
Script: `notebook_lengthening.py`, beside this note; a short version is `tests/test_notebook_lengthening.py`.
- 400 random jumps a < b and 400 random jumps a > b ≥ 0, half of them reflected, 6 random accepted steps each, λ_n s_n = 1 and λ_n = 0 included,
  in exact rationals. Three separate computations hold in every case: the growth of the squared error in each step (Fan 4, Shock 4); the
  rearranged levels against the scheme's step from the fluxes (Fan 3, Shock 3); the L1 error read along x against the bound, at the ends of steps
  and, with x0 off the face, inside them. For a < b, λ_n M > 1 occurs in 346 cases, up to 30. The error reaches 0.74 (fan) and 0.77
  (shock) of |a − b|√(M·t·Δx).
- The vendored solver, floats, T = 1/2, N = 200 and 1600: the errors in "The three data". At N = 200 the bound holds at every step too.
- κ = 1, (1, 2), T = 1, 10 outputs, N = 200: every output is reached; λ_n M reaches 1.88; the error at T is 0.0026, the bound 0.156.
- The same at N = 1600, with PyClaw's own cap of 10000 attempts per output: the run misses the outputs 0.2, 0.4 and 0.5. Each time it stops
  6.25e-4 = Δx/2 short and uses up the 10000 attempts, with no error. The time left is longer than Δx/s_n by 2e-15 to 4e-15, less than
  1e-14·t: the window for κ = C. After each miss it goes on, and it does reach T = 1, with error 0.00036 against the bound 0.052. With a
  cap of 400 attempts the same three outputs are missed. So reaching an output is indeed a separate fact, also in floats.
- 1000 runs of the step rule in exact rationals, with ρ from 1/100 to 1/3 and `cfl_max` equal to 1 or κ, each stopped after 7 accepted
  steps: the claims of the last section on proposals, repair and landing hold. 208 lengthened steps were accepted, and 195 output times were
  seen to be never reached.
- 3000 runs of the same rule in exact rationals, with a random nonincreasing s_n in place of the cells, ρ from 1/200 to 1/10, 4 outputs and at most
  60 attempts for each. Every rejected lengthened attempt lies in the window of the last section. With κ < C and Δx ≥ ρTM/(C − κ) (1083 runs) none
  is rejected and no output is missed. With κ < C and Δx below that (1160 runs) 278 runs miss an output; with κ = C (757 runs) 169 do.
- *A lengthened step in PyClaw itself.* The notebook's setup for (1, 2), N = 200, with one output time, moved to T = 0.45450000000000085.
  Step 100, the last, from t = 0.45, is proposed as 0.0045 and taken 5.6e-16 longer (1.2e-15·t). λ_k s_k ≤ 1 holds (0.9);
  **λ_k s_{k−1} ≤ κ fails by 1.1e-13**, about 400 times the largest rounding excess in the table above.
- To make it large we started the solver at t = 1 on 200 cells of width 1e-13. A step is then taken at 1.097 times its proposal, with
  λ_n s_n = 0.981 and λ_n M = 1.0036. At width 1e-14 and end time 1 + 4e-13, (1, 2) and (2, 1) both stop 1.2e-14 short after 1000
  attempts, 88 of them accepted, with no error.

## What the code checks, argues and is told
The code (`jump_route`) decides the hypotheses of Statement N on one run and prints the bound, with the measured L1 error of that run's last cells beside it (one run, no theorem). It uses no cited convergence theorem.

**Checked exactly, on one run.**
- (S), from the settings as read from the setup. `efix=False` is accepted only if a and b have one sign ("the same run", above). The link must
  find Burgers and Godunov's flux.
- (D), except that x0 may lie anywhere inside the window with a whole cell on each side of the jump.
- (E). For a > 0 > b the report says NOT COVERED.
- (A), from the step log: Δt_n ≥ 0 and λ_n s_n ≤ 1 at every accepted step. The log must be an unbroken run of accepted steps from t = 0: the
  binary64 sum of its Δt_n must be PyClaw's own final time, exactly, and the number of steps must agree. For a fixed step PyClaw's clock is not
  that sum, so the log and the final time must be exactly those that the settings give (`_fixed_steps`). A broken log is refused.

The report also asks for the flux hypotheses H1–H5, H8 and H9, as for a fixed step. The proof of Statement N does not need all of them.

**The time reached.** τ is the exact sum of the logged Δt_n, for a fixed and a variable step; PyClaw's float clock is not used. The run reached T
if τ ≥ T, or if τ is below T by at most T/10⁹. `JumpTime.lean` holds for any τ, so the tolerance is our choice, and its cost M|T − τ| is in the
bound. For `setup_fixed_step.py` τ = T − 6.4e-15: reached, and the bound is the one at T. Otherwise the run stopped early: the bound is the one at
τ, and nothing is claimed after τ. Then the command exits with 3, except that a fixed-step run that the cited theorem covers keeps that
result and its exit 0. If `JumpTime.check.json` does not record a clean Lean run of `pyclaw_jump_bound_near_at` on the current sources, nothing
backs the stretch from τ to T: only τ ≥ T counts as reached, the bound is the one at τ, and the report says that the record does not match.
The error measured on the run's last cells is always taken at τ.

**The number.** |a − b|(√(MτΔx) + (3/2)Δx + M|T − τ|) if the run reached T, and the same without the last term if it stopped early, as a rational
upper bound, printed rounded up. If x0 is within 1e-12 of a cell centre but not on it, the
face can be Δx/2 plus that distance away, and |a − b| times the distance is added.

**Constant data, a = b.** The bound is 0: a constant stays constant under the scheme and is the exact solution (ARGUED). Neither (D) nor (E) is needed.

**Read, tested or assumed, not proved.** The transcription of PyClaw's step and Courant number (READ and TESTED). The log holds s_n of the floating-point run; that
the scheme in exact arithmetic, with the same steps, meets λ_n s_n ≤ 1 as well is assumed, as floats are not modelled. We READ PyClaw's step rules
in our copy. The output-time controller is
not in our copy. We assume that it starts at `dt_initial` and visits K evenly spaced output times. The 12 runs above follow the rules up to rounding
(TESTED), which proves nothing about others.

**Other grids.** The same formula, with that grid's Δx, holds for any other run of the same data that meets the same conditions, with
that run's own τ (plus the term above, if x0 is that near a cell centre there). The number printed belongs to this grid's Δx. The code checks one run. With PyClaw's default `max_steps` = 10000 per output interval, a run stops short of an output near N = 180,000 (ESTIMATE, not run; see
"The step rule at an output time").

**Told by the caller.** `setup` leaves q_l and q_r without values, so they must be passed. N and `efix` have defaults (500, False)
that are *not* the notebook's (200, True). For the notebook's run pass all four: `--arg q_l=2 --arg q_r=1 --arg N=200 --arg efix=True`.
The report prints each as "given by the caller". Without q_l or q_r the setup stays UNRESOLVED. A default used for N or `efix` is
printed as "default of setup(), not given". An unknown name is an error.

## What this would decide
| claim | decided? |
|---|---|
| BA-12 part 3, "converges to the correct weak solution", (−1, 2) | **yes**, by Statement N with its labels: the L1 window error is at most 3(√(2TΔx) + (3/2)Δx), at every t the run reaches. The claim names no norm; the report names ours |
| BA-12 part 3, "a small entropy glitch remains" | no. L1 convergence allows it and does not show it |
| BA-12 part 1, reading A: runs identical with and without the fix | **yes** for (2, 1), (1, 2), argued, on every grid, N = 200 included, in exact arithmetic: the values stay in [1, 2] (Proposition B; for (G) with accepted steps proved in Lean, `windowRun_mem_range`), so the branch l < 0 < r is never taken ("the same run", above). Bit for bit in floats: TESTED on four grids |
| BA-12 part 1, reading B; part 2, "greatly improved" | no: plots, and no measure given |
| BA-05 part 1, reading B (`efix=False`, (2, 1), (1, 2)) | **yes**: the same runs as with the fix (ARGUED: "the same run", above; Proposition B, not steps 1-3), so Statement N carries over with its labels: at most √(2TΔx) + (3/2)Δx |
| BA-05 part 1, reading A ("good" at N = 200) | no: no measure |
| BA-05 parts 2 and 3 ((−1, 2) without the fix) | no: the flux is not Godunov's there |

## Built, for all three data
1. `jump_route`: Statement N decided on one run, with the bound in the report. It is the only route for a variable step; for a fixed step it
   decides when it holds and the run reached T, with the cited theorem's result beside it (`with_jump_route` has the full rule).
2. Explicit arguments for q_l, q_r, N, `efix`, as above.
3. `efix=False` with a, b ≥ 0 (or both ≤ 0) gives the same run on any grid, by Proposition B. The route accepts it then, and only then.

In Lean: Statement N as one theorem (2026-12-25), steps 1, 2, 3, 6 and the bound of step 7; steps 5, 8
and the control part of 4 (for the idealised control). Not in Lean: steps 9 and 10, and that PyClaw's control satisfies `Control`. Only the
second proof needs these.

## Doubts and open points
- **Weakest link of Statement N: from the Python source to the transcription in `JumpRun.lean`**, which is READ and
  TESTED but not proved, and floating point, which is not modelled.
- In the second route the weak point is that PyClaw's control is the idealised one: READ, and assumed for the family. That route also rests on
  [OS] Theorem 3 as printed, with the doubts listed in `VARIABLE_DT_STATEMENT.md`. Statement N uses neither.
- (R) is sufficient for λ_n M ≤ 1. We do not know that it is necessary. With κ = 1 that bound can fail: proved in Lean for the idealised control
  (`rarefaction_cfl_fine_false`; data (1, 2), T = 1/2, d = 2). The runs converge all the same, by Statement N.
- a > 0 > b beyond the step count is OPEN, and the code covers no such run. Step 3 is false there in general (`windowRun_ne_run`).
- Rounding: the zero gaps are float facts about 12 runs, not part of the proof.
