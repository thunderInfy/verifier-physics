# The notebook's own runs: does the [OS] Theorem 3 route cover them?
Note, 2026-12-22, corrected and built 2026-12-23 (`os_route` in `physverify/solvers/clawpack.py`, "end signs"). Real arithmetic;
**float rounding is not modelled**. No rate is claimed. We have not looked for a printed version of our own steps.

**Answer.** Yes, for all three data (2, 1), (1, 2), (−1, 2), with the entropy fix. The condition T·M/κ < distance to the ends is
not needed. A sign argument replaces the step count at an outflow end, and an exact constant replaces it at an inflow end. A
rarefaction still needs a weaker distance condition, **T·M·(1 + κ)/2 < distance**, only on the side that carries M. For the
notebook it reads 0.95 < 1. It is used for the CFL bound, not for the ends. The one case left out is a > 0 > b.

Labels: CITED (published theorem), PROVEN (in Lean already), ARGUED (our proof on paper), READ (from the source code), TESTED (runs,
which prove nothing), OPEN. Two more since 2026-12-23, both over the real numbers, with the theorem named beside the label:
- **proved in Lean**: `NotebookRuns.lean`, about the scheme (G) with given steps;
- **proved in Lean for the idealised control**: `NotebookCfl.lean`. Its structure `Control` assumes λ_k ≥ 0, λ_k s_k ≤ 1,
  λ_k s_{k−1} ≤ κ for k ≥ 1, and Σλ_k Δx ≤ T.

Not covered by either file: steps 9 and 10 (convergence), Statement N, that PyClaw's control satisfies `Control`, that the code
takes the same path, and floats. The verdict of this note is therefore "covered", not VERIFIED.

Symbols, Theorem A, Propositions B and C, and [OS] are those of `VARIABLE_DT_STATEMENT.md`; "H10" is
`H10_REDUCTION.md`, "Unequal time steps". In short: F(l, r) = max(max(l,0)²/2, min(r,0)²/2); (G) is u_i' = u_i − λ_n[F(u_i, u_{i+1}) −
F(u_{i−1}, u_i)]; s_n = max|u_i^n| on the window; M = max(|a|, |b|); κ = `cfl_desired`; K = number of output times.

**The runs** (READ, notebook cells 10, 11 and 17). `setup(q_l, q_r, N=N, efix=True)` with N = 200 set in the cell; `setup`'s own
defaults are N = 500 and `efix=False`. x in [−1, 1], a = q_l where the cell centre is ≤ 0, b = q_r elsewhere, T = 1/2, order 1,
Python kernel, `extrap` at both ends. The time-step settings are PyClaw's defaults: κ = 0.9, `cfl_max` = 1, K = 10.

## The statement
**Hypotheses.**
- **(S) Settings.** Those of Proposition B: order 1, Python kernel, `efix=True`, `extrap` at both ends, variable step, no source,
  capacity function or hook, 0 < κ ≤ `cfl_max` ≤ 1.
- **(D) Data.** a left of x0, b right of x0, a ≠ b, x0 inside the window, at least one cell on each side.
- **(E) Ends.** a ≤ 0 or b ≥ 0.
- **(R) Only if a < b.** κ < 1, and T·M·(1 + κ)/2 < d, where d is the distance from x0 to the right end if b = M, or to the left end
  if −a = M. If both hold, one of the two is enough.
- **(F) Family.** Δx → 0 on the same window, with a, b, x0, T, K and all solver settings fixed, except that `max_steps` is large
  enough for every run to reach T. For a < b also **the step control without the lengthening**: a step is cut to land on an output
  time, never lengthened to land on it. PyClaw does lengthen, by up to 1e-14·t. That adds up to 1e-14·T/Δx to λ_n, which has no
  bound as Δx → 0. So this is a hypothesis about the family, not a rounding remark. On one run the step log decides instead.

**Statement N.** Under (S), (D), (E), (R), (F), the bounded PyClaw runs converge to the entropy solution in L1 of the window, uniformly
for t in [0, T]. In particular they converge at T and at every output time. (ARGUED, resting on [OS] Theorem 3, CITED.)

## The proof
Assume a ≠ b, so M > 0. The reflection x → −x, u → −u maps (G) to itself and (a, b) to (−b, −a). "Mirror" means this.
Let W be the run of (G) on the whole line, from a left of x0 and b right of it, **with the steps Δt_n the bounded run took**.
"Left cells" and "right cells" are those left and right of the jump in the starting data.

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

**Step 4. What the step control gives.** The labels differ by part:
- the rules: READ in PyClaw's source, `get_dt` and `accept_reject_step`; no code checks that the source follows them;
- W monotone in i: proved in Lean for a ≤ b (`run_mono_cell`); for a > b, and for p_n = c_n, ARGUED;
- λ_n M ≤ 1 as long as a window cell that starts at size M keeps size κM or more: proved in Lean for the idealised control
  (`cfl_of_end_cell`). The rules enter there as the hypotheses `accepted` and `first`.

W is monotone in i (Proposition B's proof), so on the window p_n = c_n = λ_n s_n. The first
accepted step has s_0 = M, so λ_0 M = c_0 ≤ `cfl_max` ≤ 1. Take n ≥ 1. The last attempt was the accepted step n − 1, so without the
lengthening (F) the first attempt has Δt_n ≤ κΔx/s_{n−1}. It gives c_n ≤ κ s_n/s_{n−1} ≤ κ, so it is accepted. Hence

    λ_n M ≤ κ M / s_{n−1}   for n ≥ 1,   and   λ_n M ≤ 1 as soon as s_{n−1} ≥ κM.
The value s_{n−1} depends on steps before n − 1 only. This is what makes the induction in step 8 honest. With the lengthening only the
acceptance test is left. It gives λ_n ≤ 1/s_n, and s_n may be below M, so λ_n M ≤ 1 would be lost.

**Step 5. Shocks, a > b** (proved in Lean for the idealised control: `shock_cfl`; of `Control` it uses only λ_k ≥ 0 and
λ_k s_k ≤ 1). By (E), a > b ≥ 0 or b < a ≤ 0. By step 2 the cells that hold M in size keep it, so s_n = M and
λ_n M = c_n ≤ 1 at every step, on every grid. This uses the acceptance test only, so the lengthening does no harm here.

**Step 6. Rarefactions, a < b: one step** (proved in Lean: `rarefaction_le`, mirror `rarefaction_le_mirror`). By the mirror, take b = M. So b > 0. Number the right cells i = 1, 2, …, with
values w_i, 0 ≤ w_1 ≤ w_2 ≤ … ≤ M. Set w_0 = max(a, 0). The flux into cell 1 is w_0²/2: by step 2 if a > 0, and because
F(l, r) = 0 for l ≤ 0 ≤ r if a ≤ 0. Let z_i = M − w_i ≥ 0. For i ≥ 1,

    w_i' = w_i − θ_i (w_i − w_{i−1}),   z_i' = (1 − θ_i) z_i + θ_i z_{i−1},   θ_i = λ_n (w_i + w_{i−1})/2 ≤ λ_n M ≤ 1.
Fix η in (0, M) and let y_i = max(z_i − η, 0). This is a convex function of z_i, so y_i' ≤ (1 − θ_i) y_i + θ_i y_{i−1}. If y_{i−1} = 0 then
y_i = 0 too, and y_i' = 0. If y_{i−1} > 0 then w_{i−1} < M − η, so θ_i < ν_n := λ_n (M − η/2). As y_{i−1} ≥ y_i, raising θ_i to ν_n only
raises the bound. In both cases

    y_i' ≤ (1 − ν_n) y_i + ν_n y_{i−1},   0 ≤ ν_n ≤ 1,   y_i^0 = 0 for i ≥ 1,   y_0 = J := max(M − max(a, 0) − η, 0).
This is linear upwind at speed M − η/2, *below* M. The gap between M − η/2 and M is what makes room at the end.

**Step 7. The linear scheme, solved** (the bound below is proved in Lean: `upwind_tail_chernoff`, from `upwind_tail`. It is a
statement on linear upwind started from 0 with inflow J ≥ 0, for ratios in [0, 1] that add up to at most m; no step control
enters. The formula with the B_k is ARGUED; the Lean proof does not use it). With equality, its solution is J·P(B_0 + … + B_{n−1} ≥ i), where the B_k are independent and
B_k is 1 with probability ν_k, else 0. (Condition on the last one. The scheme is monotone, so y is below it.) The mean is
Σν_k ≤ m := (M − η/2)T/Δx. Chernoff's bound gives, for i > m and all n up to T,

    y_i^n ≤ J · exp( −(i − m)²/(i + m) ).

**Step 8. The CFL bound for rarefactions, by forward induction** (proved in Lean for the idealised control: `rarefaction_cfl` and
`rarefaction_cfl_mirror` on a grid with an explicit inequality, `rarefaction_cfl_fine` on all fine grids; with step 3,
`rarefaction_window_fine`). By (R) we can choose η < (1 − κ)M with (M − η/2)T < d: as
η → (1 − κ)M the left side tends to T·M(1 + κ)/2. Let R be the number of right cells in the window; R ≥ d/Δx − 1. Then R − m ≥
(d − (M − η/2)T)/Δx − 1, so the exponent in step 7 at i = R tends to −∞ like −1/Δx. So there is Δ0 > 0, depending only on
a, b, κ, T, d, such that for Δx ≤ Δ0

    J · exp( −(R − m)²/(R + m) ) ≤ (1 − κ)M − η.                                   (T)
*Claim: λ_n M ≤ 1 at every step when Δx ≤ Δ0.* n = 0 is step 4. Let n ≥ 1 and λ_k M ≤ 1 for all k < n. By step 3 the last window cell is
w_R of W at step n − 1. By steps 6 and 7, using only steps k < n − 1, M − w_R ≤ η + y_R ≤ (1 − κ)M. So s_{n−1} ≥ w_R ≥ κM, and step 4 gives
λ_n M ≤ 1. ∎ Nothing about later steps, and no convergence, is assumed. The argument is not circular.

**Remark: a second proof of the CFL bound on fine grids** (ARGUED; the code uses (R), not this). It needs only κ < 1 and κMT < d (0.90 < 1
for the notebook), which is weaker than (R). But it names no grid and it uses [OS]. Take b = M by the mirror, and (F).

1. Suppose the bound fails on grids with Δx → 0. On each take the first n with λ_n M > 1. By step 4, n ≥ 1 and s_n ≤ s_{n−1} < κM.
   So every window cell is below κM at time t_n.
2. Let W run on the whole line with the same steps before n, then with any steps with λM ≤ 1 up to T. All its steps have λM ≤ 1. By
   step 3 it equals the bounded run on the window at step n. By steps 9 and 10, which ask nothing else, its L1 window error goes to 0
   uniformly in t ≤ T.
3. On [x0, x0 + d] the exact solution at time t is at least min((x − x0)/t, M), which falls as t grows. So for t ≤ T its excess over κM,
   integrated over [x0, x0 + d], is at least the value at T of that integral:

       (d − κMT)²/(2T)                  if MT ≥ d,
       (1 − κ)M·(d − MT(1 + κ)/2)       if MT < d.
   Both are positive and do not depend on the grid. For MT < d the first formula would be too large, because the fan stops at M.
4. At t_n the error is at least this number, against 2. So the bound holds on every fine enough grid. ∎

**Step 9. Convergence of W** (CITED + PROVEN + ARGUED). Drop the grids with Δx > Δ0. On the rest λ_n M ≤ 1 at every step, so H10 steps 1-10
apply unchanged. They use (4.5) from c_n ≤ 1 (PROVEN, `cfl45_cells`), the weighted comparison (PROVEN, `weighted_run_le`) and [OS]
Theorem 3 for the cut-off data (CITED). Max Δt_n ≤ Δx/M → 0. So W converges to the entropy solution u in L1 on bounded sets of
(x, t), t ≤ T. If x0 is not a face, the starting data are off by O(Δx) in L1, as in H10, "Cell averages". By step 3 the bounded run is W
on the window.

**Step 10. Every time, not only on average in t** (ARGUED). F has slope at most M in each argument, so one step moves W by at most
2M|a − b|Δt_n in L1(ℝ). The Riemann solution moves by at most M|a − b| per unit time. So the L1 window error is, up to
O(max Δt_n), Lipschitz in t with a constant that does not depend on the grid. Its integral over [0, T] tends to 0, so its maximum
does too. ∎

**What we know of the source.** The step control (`get_dt`, `accept_reject_step`, `evolve_to_time`) is in our copy. We READ it, and no
code checks it. The output-time controller is not in our copy. We assume that it starts at `dt_initial` and visits K evenly spaced
output times. The lengthening is excluded by hypothesis in (F).

**With and without the fix: the same run** (ARGUED, exact arithmetic). *Let a, b ≥ 0, or a, b ≤ 0. Then the runs with `efix=True` and with
`efix=False` are the same, on every grid.* This uses neither (R) nor steps 1 to 8. Proved in Lean, for (G) on the
window with accepted steps: the values stay in the range (`windowRun_mem_range`), and no two neighbours have l < 0 < r
(`windowRun_no_sign_change`). That the two runs of the code then coincide stays ARGUED. By Proposition B (c_n ≤ 1, copied ghost cells) the
bounded run with the fix keeps all its values in [min(a, b), max(a, b)]. So no interface ever has l < 0 < r. The fix acts only there,
and the speeds that set the steps never see it (B2). So, by induction on the steps, the run without the fix takes the same steps and
gets the same values.

## Which old steps change
| old step | here |
|---|---|
| H11: N ≤ constant cells on each side | replaced by step 3; no count |
| C3 and "From the whole line to the window": T·M/κ < distance | replaced by (E); (R) is new, for the CFL bound, and weaker |
| H10 fixed-step argument, steps 1, 2 | step 1 replaced by step 3; step 2 was already replaced by the weighted comparison |
| H10 "both cones in the window", step 5 "nothing is lost outside" | **dropped**. The claim is L1 on the window only. Waves may leave it |
| H10 "Unequal time steps", steps 1-10 | unchanged; they need λ_n M ≤ 1, now from steps 5 and 8 |
| Proposition B, c_n = p_n ≤ `cfl_max` | unchanged; its last remark (s_n = M while the end cells hold a, b) is replaced by steps 5 and 8 |
| Proposition C | needed only to size `max_steps`; max Δt_n → 0 follows from λ_n M ≤ 1 |

## The three data
Window [−1, 1], x0 = 0, T = 1/2, κ = 0.9, M = 2 in all three.

| hypothesis | (2, 1) | (1, 2) | (−1, 2) |
|---|---|---|---|
| (S) settings | holds (READ) | holds (READ) | holds (READ) |
| (D) data | holds | holds | holds |
| (E) a ≤ 0 or b ≥ 0 | holds, b ≥ 0 | holds, b ≥ 0 | holds, both |
| left end | inflow, cells stay 2 | inflow, cells stay 1 | sign, cells ≤ 0 |
| right end | sign | sign | sign |
| (R) T·M(1 + κ)/2 < d | not needed (shock) | 0.95 < 1, holds | 0.95 < 1, holds |
| λ_n M ≤ 1 | every grid (step 5) | fine grids (step 8) | fine grids (step 8) |
| even N enough for (T) | none needed | 7146 | 8710 |
| old condition T·M/κ < 1 | 1.11, fails | 1.11, fails | 1.11, fails |
| (F) family | assumed; raise `max_steps` | assumed; same, and no lengthening | assumed; same, and no lengthening |
| **verdict** | **covered (argued)** | **covered (argued)** | **covered (argued)** |

The N in (T) comes from a crude bound. Convergence does not care. Below it, λ_n M ≤ 1 is read from the log of each run. (−1, 1) is included too:
(E) holds and (R) reads 0.475 < 1.

**Left out: a > 0 > b.** For a > |b| the left cells still keep a exactly, since F(a, r) = a²/2 for r ≥ −a. The right end is an
inflow end that the smeared shock can reach, so it needs the old step count. An exact example is proved in Lean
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

- All runs are complete, with max c_n = 0.9. Steps exceed the constant cells every time, so the old route does refuse these runs.
- For (2, 1) and (1, 2) the runs with and without the fix are identical, bit for bit, on all four grids. For (−1, 2) they differ.
  In exact arithmetic the first part is argued above, on every grid. In floats it is only what these runs show.
- The step control on these runs: next section.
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
  (R) is strict, so on a given run steps 4 to 8 leave room for such excesses: take κ and T slightly larger (ARGUED). That covers
  the rounding of the steps, not of the cells. It is no statement for Δx → 0, where the rounding of the sum may grow with the
  number of steps; and these 12 grids are coarser than the N of (T).
- So these runs do not show what a lengthened step does (next section). The cells are floats too, not the exact cells of `Control`, so the
  table tests the hypothesis; it does not apply the theorem to a run.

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

## Lengthened steps
Added 2026-12-23. **Not yet used**: Statement N, (F), the tables and the route above are unchanged. Question: does Statement N need the
part of (F) that forbids lengthened steps for a < b? **No** (ARGUED, in two ways). Steps L1 to L4 adapt the proof above. Step L6 is a
shorter, direct proof, which needs neither (R) nor [OS] nor the step rule; it was found by the reader of the first draft of this section
(an AI model), checked by us, and confirmed by a second reading of the written-out proof (the same model, afresh). But PyClaw's literal
rule has a second effect, step L5: below Δx ≈ 1e-14·T·M a run does not reach T at all. So the clause cannot simply be deleted; the
statement has to allow runs that stop short.

Setting: (S), (D), a < b, and b = M by the mirror, so (E) holds. ρ ≥ 0 is the lengthening factor, 1e-14 in PyClaw. "The run" is the
bounded run on the window with its own accepted steps. *Lengthened* means longer than the attempt proposed before the cut to the output
time. Changed hypotheses:
- **(R′)** κ ≤ 1 and T·M·(1 + κ)/2 ≤ d. Weaker than (R): equality and κ = 1 are allowed.
- **(F′)** as (F), with the lengthening in the rule. A run may stop at a time τ ≤ T.

**Claim.** Under (S), (D), (R′), (F′): the supremum over t ≤ τ of the L1 window error tends to 0 as Δx → 0. If TM ≤ d the rule is not needed
at all: accepted steps (λ_n s_n ≤ 1) with Σλ_n Δx ≤ T are enough. (ARGUED, resting on [OS] Theorem 3, CITED.)

**Step L1. The last cell, from acceptance alone** (ARGUED; the parts in Lean are named). Assume only λ_n s_n ≤ 1. Here λ_n M may exceed 1,
so the run need not equal a whole-line run, and steps 1, 2, 3 and 6 cannot be quoted. Work on the bounded run itself, by induction on n.
- The cells stay in [a, b] (proved in Lean: `windowRun_mem_range`) and sorted (Proposition B, ARGUED).
- Right cells stay ≥ 0: step 1 needs only λ_n q ≤ 2. If a > 0, left cells stay a: all cells are ≥ 0, and `extrap` copies a. If a ≤ 0,
  left cells stay ≤ 0 (mirror of step 1). So the flux into right cell 1 is w_0²/2 with w_0 = max(a, 0). The last flux is w_R²/2.
- So the first display of step 6 holds with θ_i = λ_n(w_i + w_{i−1})/2 ≤ λ_n s_n ≤ 1. Its last bound, λ_n M ≤ 1, is not available.
- Put ν_n := min(1, λ_n(M − η/2)), 0 < η < M. If y_{i−1} > 0, then θ_i ≤ λ_n(M − η/2), and θ_i ≤ 1, so θ_i ≤ ν_n. If y_{i−1} = 0, then
  y_i' = 0. In both cases y_i' ≤ (1 − ν_n)y_i + ν_n y_{i−1}, also for i = 1.
- Σν_n ≤ (M − η/2)T/Δx = m. Step 7 asks nothing else (`upwind_tail_chernoff`, proved in Lean).

So **if (M − η/2)T < d and the grid is so fine that m < R**, then M − u_R^n ≤ η + J·exp(−(R − m)²/(R + m)) for every n. As
R − m ≥ (d − (M − η/2)T)/Δx − 1, fine grids have m < R, and the last term tends to 0 with Δx, uniformly in n. On a coarse grid m < R can
fail and the bound with it: Δx = 1, one right cell, d = T = 1.4, (a, b) = (0.99, 1), η = 0.005, one step λ = 1.

**Step L2. The rule** (READ; consequences ARGUED). No step is lengthened at t = 0, since ρt = 0. So λ_0 M = λ_0 s_0 ≤ 1. Take n ≥ 1.
PyClaw proposes Δt·κ/c from the last attempt, capped by `dt_max`. So the proposal is at most κΔx/s_{n−1} after the accepted step n − 1,
lengthened or cut or not, and κΔx/s_n after a rejected attempt at step n. As s_n ≤ s_{n−1}, a step that is not lengthened has λ_n ≤ κ/s_n
and λ_n s_n ≤ κ. A lengthened step ends on the output time, so there are **at most K** accepted ones. For them only λ_n s_n ≤ `cfl_max` ≤
1 is known.

**Step L3. The total excess is small** (ARGUED). Let X := Σ_n max(λ_n − 1/M, 0)·Δx. *X → 0.* A term is positive only if λ_n > 1/M, and
Σλ_n Δx ≤ T, so (number of positive terms)·Δx < MT. Step 0 has none.
- *TM ≤ d.* Take any small δ > 0 and η = δ in L1. On fine grids s_n ≥ M − δ′ with δ′ = 2δ. So λ_n − 1/M ≤ δ′/(M(M − δ′)), and
  X ≤ Tδ′/(M − δ′). Let Δx → 0, then δ → 0.
- *(R′) with κ < 1.* Take η = (1 − κ)M + δ. Then (M − η/2)T < d, and on fine grids s_n ≥ κM − δ′ for every n. Steps not lengthened have
  λ_n ≤ κ/(κM − δ′), so together they give at most Tδ′/(κM − δ′). The lengthened ones give at most KΔx/(κM − δ′). For κ = 1, (R′) is the
  first case.

**Step L4. Compare with a clipped run** (ARGUED; the parts in Lean are named). Let λ′_n = min(λ_n, 1/M), and let V be the bounded run with
the steps λ′_n from the same data. As λ′_n M ≤ 1, V is the whole-line run on the window (`windowRun_eq_run`, proved in Lean), and steps 9
and 10 apply to it, after steps with λM ≤ 1 are added up to T. Write u for the run, H_λ for one step on the window, ‖·‖ for the L1
window norm.
1. *Cost of clipping.* H_λ u − H_λ′ u = −(λ − λ′)(difference of the fluxes of u), so ‖H_λ u − H_λ′ u‖ = (λ − λ′)Δx·Σ|F_{i+1/2} − F_{i−1/2}|.
   For a > 0 the fluxes grow with i and the sum is at most (b² − a²)/2. For a ≤ 0 they fall to 0 and then grow: at most (a² + b²)/2.
   Both are **≤ M(b − a)**. This constant does not depend on the grid.
2. *Contraction on the window* for H_λ′, u against V. Both have cells bounded by M and λ′M ≤ 1. Extend both by their copied ghost cells and
   set d_i = |u_i − V_i|, G = F(max(u, V)) − F(min(u, V)) at each interface. Then d_i′ ≤ d_i − λ′(G_{i+1/2} − G_{i−1/2})
   (`abs_step_sub_step_le`, proved in Lean). Sum over the window: only the two end terms stay.
   - Right end: both last cells are ≥ 0, so G = |u_R² − V_R²|/2 ≥ 0. It enters with a minus sign: a loss.
   - Left end, a > 0: both first cells equal a, so G = 0.
   - Left end, a ≤ 0: both first cells are ≤ 0. There F(u, u) = u²/2 falls as u grows, so G ≤ 0. It enters with a plus sign: a loss.

   So ‖H_λ′ u − H_λ′ V‖ ≤ ‖u − V‖.
3. *Sum.* ‖u^n − V^n‖ ≤ M(b − a)·X for every n. The times t_n of u and t′_n of V differ by at most X.
4. *Time.* The exact solution moves by at most M(b − a) per unit time in L1 (step 10). For t in [t_n, t_{n+1}) the error of the run is at
   most M(b − a)X + (largest error of V up to T) + M(b − a)(X + max Δt_n). Every Δt_n ≤ Δx/s_n, and s_n is bounded below by L3. All terms
   tend to 0, uniformly in t ≤ τ. ∎

**Step L5. PyClaw's literal rule does not reach T on extremely fine grids** (ARGUED from the source as READ; exact arithmetic; ρ > 0; also
for a > b).
- *A lengthened attempt that is rejected is never repaired.* The rejection means tend − t > C·Δx/s_n, C = `cfl_max`. The next proposal,
  κΔx/s_n (or `dt_max`), is not shorter than the first one, so it is lengthened to tend − t again. The same step is rejected until the
  attempts run out. PyClaw then raises no error: `solver.py:662-664` compares *accepted* steps with `max_steps`. The run stops short of
  the output time.
- *So landing needs a coarse enough grid.* Take a landing step from t, not the first step of its output interval, and the step before it,
  from t_prev. That one was not lengthened, so tend − t ≥ ρ·t_prev. Acceptance gives tend − t ≤ C·Δx/s_n. Hence **ρ·t_prev·s_n ≤ C·Δx**. On a
  fixed problem this fails for all small Δx, at every output time: t_prev tends to that time, and s_n does not tend to 0 (L3 or L6 for
  a < b, step 5 for a > b). From L6: on the outer half of the side that carries M the exact solution is at least c = min(M, d/(2T)) in
  size, so s_n < c/2 would make the error at least cd/4, which L6 excludes on fine grids. So every accepted step is O(Δx), and a landing
  on the first step of an output interval is excluded too. For the notebook the scale is Δx ~ 1e-14, that is N ~ 2·10¹⁴.
- *So no family Δx → 0 with the literal rule satisfies "every run reaches T" in (F).* With the bare clause deleted, Statement N would be
  true and empty. The same holds for a > b, where (F) keeps the lengthening: there read Statement N with exact landing, or up to τ.
- *What is left up to τ.* If the controller goes on to the later output times after a missed one (ours does, `logged_run`; PyClaw's own is
  not in our copy) and has enough attempts, then T − τ < ρT + κΔx/s, s the last speed. The last state is then within M|a − b|·ρT, plus terms
  that tend to 0, of the solution at T. That is a bound of size 1e-14, not a limit 0.

**Step L6. A direct proof for a < b** (ARGUED). *Assume (S) without its κ, (D), a < b, and accepted steps: λ_n s_n ≤ 1, ΣΔt_n ≤ T. Then for all
t up to the last time of the run, on every grid,*

    L1 window error at t  ≤  (b − a)·( √(M·T·Δx) + (3/2)·Δx ).
Neither (R), (E), a lower bound on s_n, the step rule nor [OS] is used, and λ_n M ≤ 1 may fail. Only the exact fan is used.
1. *Setting.* Start from the jump at the cell face nearest to the data's jump. That moves the exact solution by at most (b − a)Δx/2. If b > 0,
   take the right cells as in L1: 0 ≤ w_0 ≤ w_1 ≤ … ≤ w_R, w_0 = max(a, 0), w_i′ = w_i − (λ_n/2)(w_i² − w_{i−1}²). If a < 0, the left
   cells are the mirror, with levels from max(−b, 0) to −a. If a ≥ 0 the left cells stay a; if b ≤ 0 the right cells stay b (mirror). There
   the exact solution is the same constant.
2. *Positions.* Put D = RΔx. For a level v in (w_0, b) let X_n(v) = Δx·#{i ≤ R : w_i^n < v} be where the run passes v, measured from the
   face, and Y_n(v) = min(v·t_n, D) where the exact fan does. Both grow with v, and at t = 0 both are 0.
3. *One step moves levels.* Split each level: of a level v with X_n(v) < D, the share λ_n v moves one cell to the right and the rest
   stays. Formally, on (w_0, b) × (0, 1) with area as the measure, Z(v, r) = X_n(v) + Δx if X_n(v) < D and r < λ_n v, else Z = X_n(v).
   The share is at most 1: X_n(v) < D means v ≤ w_R ≤ s_n. Before the step the mass at positions below iΔx is w_i − w_0. A move is one
   cell long, so what crosses to iΔx comes from the levels in (w_{i−1}, w_i): the mass ∫λ_n v dv = (λ_n/2)(w_i² − w_{i−1}²). So the
   mass of {Z < iΔx} is w_i′ − w_0, for every i = 1, …, R. That fixes the distribution of Z: **the increasing rearrangement of Z is
   X_{n+1}**. (This is a statement about the distribution. One random draw of the moves would not give the scheme's step.)
4. *The squared error.* For fixed v, Z − X_n has mean v·Δt_n and variance at most Δx·v·Δt_n over r. So the mean of (Z − (Y_n + vΔt_n))² is
   at most (X_n − Y_n)² + Δx·v·Δt_n. Capping Y at D does not raise it, as positions are ≤ D. For a level already at D the error does not
   grow. Rearranging Z in increasing order does not raise the integral, because Y_{n+1} grows with v. Sum over the steps:
   ∫(X_n − Y_n)² dv ≤ Δx·T·(b² − w_0²)/2 ≤ (b − w_0)·M·T·Δx.
5. *L1.* The area between two sorted graphs is the same read along x or along v, so the L1 error on the right cells is ∫|X_n − Y_n| dv, at
   most (b − w_0)√(M·T·Δx) by Cauchy–Schwarz. The left side adds the same with its own levels, and the two level ranges together have
   length at most b − a.
6. *Between steps.* For t in (t_n, t_{n+1}) apply 1 to 5 to a last step cut to end at t; it is accepted too. It differs from u^n by
   Δx·Σθ_i(difference of neighbours) ≤ (b − a)Δx. ∎

This is a rate, √Δx, for rarefactions, in exact arithmetic. We make no claim that it is new or sharp. If it stands in review, it replaces
steps 6 to 10 and L1 to L4 for a < b. (R) and the clause on lengthening in (F) can then go. L5 stays.

**What this says about κ = 1** (ARGUED, exact arithmetic). By L6 the runs converge at κ = 1 for a < b, whatever T·M/d is. For TM ≤ d, L1
to L4 give it too. That does not restore λ_n M ≤ 1: `rarefaction_cfl_fine_false` shows it can fail on grids as fine as one likes for the
idealised control (its many small steps are allowed by `Control`; PyClaw's rule need not produce them). In the runs below, with TM = 2 > d
= 1, it does fail, and X does not tend to 0: X ≥ 1 − √3/2 − o(1) > 0.13. (By L6 and conservation on the right half, Σ Δt_n s_n² → 3. All
but a fixed number of steps have Δx = Δt_n s_{n−1}. So mΔx ≤ √3 + o(1), m the number of steps, by Cauchy–Schwarz, and X ≥ T − mΔx/M.) So
L3 does not extend there. Part L1 alone weakens (R) only together with L3 and L4.

**Difference from replacing a lengthened step by two half steps.** That was our first plan. It needs λ_n M/2 ≤ 1. Acceptance gives that if
s_n ≥ M/2, which L1 gives only for κ > 1/2. It also changes the number of steps. Clipping has neither problem, and it treats the small
excess of ordinary steps as well.

**Tests** (TESTED). Script: `notebook_lengthening.py`, beside this note; a short version is `tests/test_notebook_lengthening.py`.
- 1500 random jumps, 6 random accepted steps each, in exact rationals. The one-step claims of L1, its comparison with linear upwind, L4,
  and in L6 the growth of the squared error in each step (both sides) hold in every case. λ_n M > 1 occurs in 1396 cases, up to 32. The
  distance to V reaches 0.94 of the bound M(b − a)X. The exponential bound of L1 is not evaluated: it is the theorem in Lean.
- 3000 runs of the step rule in exact rationals, with ρ from 1/100 to 1/3 and `cfl_max` equal to 1 or κ, each stopped after 7 accepted
  steps: the claims of L2 and L5 hold. 495 lengthened steps were accepted, and 662 output times were seen to be never reached.
- κ = 1 without lengthening, floats, N = 200 and 1600. "Error" is the L1 distance at T to the cell averages of the exact fan.

| data, T | TM against d = 1 | max λ_n M | X | error | bound of L6 |
|---|---|---|---|---|---|
| (1, 2), 1/2 | 1 | 1.0000 / 1.0000 | 0 / 3e-17 | 0.0150 / 0.0030 | 0.115 / 0.037 |
| (−1, 2), 1/2 | 1 | 1.0000 / 1.0000 | 0 / 3e-17 | 0.0361 / 0.0069 | 0.345 / 0.112 |
| (1, 2), 1 | 2 | 1.879 / 1.962 | 0.148 / 0.152 | 0.0026 / 0.0004 | 0.156 / 0.052 |
| (−1, 2), 1 | 2 | 1.961 / 1.996 | 0.149 / 0.153 | 0.0260 / 0.0050 | 0.469 / 0.156 |

- *A lengthened step in PyClaw itself.* The notebook's setup for (1, 2), N = 200, with one output time, moved to T = 0.45450000000000085.
  Step 100, the last, from t = 0.45, is proposed as 0.0045 and taken 5.6e-16 longer (1.2e-15·t). The three conditions of `Control` there:
  λ_k s_k ≤ 1 holds (0.9); **λ_k s_{k−1} ≤ κ fails by 1.1e-13**, about 400 times the largest rounding excess in the table above;
  Σλ_k Δx ≤ T holds (−2.8e-16). λ_k M = 0.9000.
- To make it large we started the solver at t = 1 on 200 cells of width 1e-13. A step is then taken at 1.097 times its proposal, with
  λ_n s_n = 0.981 and λ_n M = 1.0036. At width 1e-14 and end time 1 + 4e-13, (1, 2) and (2, 1) both stop 1.2e-14 short after 1000
  attempts, 88 of them accepted, with no error.

**Weakest step.** In L1 to L4: the lower bound on s_n for every step (L1, L3) and the two end terms in L4. In L6: part 3, that the
rearranged levels are exactly the scheme's step. Not in Lean: the induction of L1 with ν_n = min(1, ·), L2, L3, the sums in L4, L5, L6.
Floats are not modelled.

## What the code checks, assumes and is told
**Checked exactly, on one run.** (S), as read from the setup. (D), (E) and (R) as comparisons of rationals. From the log: run complete,
c_n ≤ 1 and λ_n M ≤ 1 at every step. With these, step 3 makes this run the whole-line run; H11's count is not asked. The signs, the
constant inflow cells and s_{n−1} ≥ κM would test the argument. They are not needed, and the route does not look at them.

**Assumed of the family.** (F). The report says so. PyClaw's default `max_steps` = 10000 per output interval does not satisfy it for
ever: here it is reached near N = 180,000 (ARGUED, from Proposition C).

**Not checked.** That PyClaw's step control follows the rules of step 4: we read them in the source. The 12 runs above follow them
up to rounding (TESTED), which proves nothing about others.

**Told by the caller.** `setup` leaves q_l and q_r without values, so they must be passed. N and `efix` have defaults (500, False)
that are *not* the notebook's (200, True). For the notebook's run pass all four: `--arg q_l=2 --arg q_r=1 --arg N=200 --arg efix=True`.
The report prints each as "given by the caller". Without q_l or q_r the setup stays UNRESOLVED. A default used for N or `efix` is
printed as "default of setup(), not given". An unknown name is an error. N matters to one logged run only, not to the family.

## What this would decide
| claim | decided? |
|---|---|
| BA-12 part 3, "converges to the correct weak solution", (−1, 2) | **yes**, argued: L1 on the window, at every t ≤ T. The claim names no norm; the report must name ours |
| BA-12 part 3, "a small entropy glitch remains" | no. L1 convergence allows it and does not show it |
| BA-12 part 1, reading A: runs identical with and without the fix | **yes** for (2, 1), (1, 2), argued, on every grid, N = 200 included, in exact arithmetic: the values stay in [1, 2] (Proposition B; for (G) with accepted steps proved in Lean, `windowRun_mem_range`), so the branch l < 0 < r is never taken ("the same run", above). Bit for bit in floats: TESTED on four grids |
| BA-12 part 1, reading B; part 2, "greatly improved" | no: plots, and no measure given |
| BA-05 part 1, reading B (`efix=False`, (2, 1), (1, 2)) | **yes**, argued: the same runs as with the fix ("the same run", above; Proposition B, not steps 1-3), so Statement N carries over |
| BA-05 part 1, reading A ("good" at N = 200) | no: no measure |
| BA-05 parts 2 and 3 ((−1, 2) without the fix) | no: the flux is not Godunov's there |

## Built, for all three data
1. A second way to meet the end-of-domain part of `os_route`: (E), and (R) for a < b. The step count stays as the other way, for a > 0 > b.
2. Explicit arguments for q_l, q_r, N, `efix`, as above.
3. `efix=False` with a, b ≥ 0 (or both ≤ 0) gives the same run on any grid, by Proposition B. The route accepts it then, and only then.

In Lean since 2026-12-23: steps 1, 2, 3, 6 and the bound of step 7 (proved in Lean); steps 5, 8 and the control part of 4 (proved in
Lean for the idealised control). Not in Lean: steps 9 and 10, Statement N, and that PyClaw's control satisfies `Control`.

## Doubts and open points
- **Weakest step: 8 with 6 and 7**, the CFL bound for (1, 2) and (−1, 2). It is new here: checked by hand by the team, and
  now proved in Lean for the idealised control. What stays weak is that PyClaw's control is that control: READ, and assumed for the
  family. (2, 1) does not use step 8.
- (R) is sufficient. We do not know that it is necessary. Between the old condition and (R), and beyond (R), nothing is refuted.
- With κ = 1 the CFL bound for a rarefaction can fail, on grids as fine as one likes: proved in Lean for the idealised control
  (`rarefaction_cfl_fine_false`; data (1, 2), T = 1/2, d = 2). The last cell drops below M, so step 4 no longer gives λ_n M ≤ 1.
  Whether the runs converge there: yes, ARGUED in "Lengthened steps", step L6.
- a > 0 > b beyond the step count is OPEN for this route. Step 3 is false there in general (`windowRun_ne_run`).
- Everything rests on [OS] Theorem 3 as printed, with the doubts listed in `VARIABLE_DT_STATEMENT.md`. The step control
  was read in the source; the code does not check it. The output-time controller is not in our copy and is assumed.
- Rounding: the zero gaps are float facts about 12 runs, not part of the proof.
