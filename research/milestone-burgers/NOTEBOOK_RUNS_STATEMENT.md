# The notebook's own runs: does the [OS] Theorem 3 route cover them?
Note, 2026-12-22. Paper only: nothing here is built. Real arithmetic; **float rounding is not modelled**. No rate is claimed.
We have not looked for a printed version of our own steps.

**Answer.** Yes, for all three data (2, 1), (1, 2), (−1, 2), with the entropy fix. The condition T·M/κ < distance to the ends is
not needed. A sign argument replaces the step count at an outflow end, and an exact constant replaces it at an inflow end. A
rarefaction still needs a weaker distance condition, **T·M·(1 + κ)/2 < distance**, only on the side that carries M. For the
notebook it reads 0.95 < 1. It is used for the CFL bound, not for the ends. The one case left out is a > 0 > b.

Labels: CITED (published theorem), PROVEN (in Lean already), ARGUED (our proof on paper), READ (from the source code), TESTED (runs,
which prove nothing), OPEN. Symbols, Theorem A, Propositions B and C, and [OS] are those of `VARIABLE_DT_STATEMENT.md`; "H10" is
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
  enough for every run to reach T.

**Statement N.** Under (S), (D), (E), (R), (F), the bounded PyClaw runs converge to the entropy solution in L1 of the window, uniformly
for t in [0, T]. In particular they converge at T and at every output time. (ARGUED, resting on [OS] Theorem 3, CITED.)

## The proof
Assume a ≠ b, so M > 0. The reflection x → −x, u → −u maps (G) to itself and (a, b) to (−b, −a). "Mirror" means this.
Let W be the run of (G) on the whole line, from a left of x0 and b right of it, **with the steps Δt_n the bounded run took**.
"Left cells" and "right cells" are those left and right of the jump in the starting data.

**Step 1. Signs** (ARGUED). *If b ≥ 0 and λ_k M ≤ 1 for all k < n, all right cells of W are ≥ 0 at step n.* Take a right cell with value
q ≥ 0, right neighbour r ≥ 0 and left neighbour p of any sign. Then F(q, r) = q²/2 and F(p, q) ≥ 0, so
q' = q − λq²/2 + λF(p, q) ≥ q(1 − λq/2) ≥ 0. The last part needs only λq ≤ 2. Mirror: if a ≤ 0, all left cells stay ≤ 0.

**Step 2. Inflow** (ARGUED). *If a > 0 and b ≥ 0, every left cell of W equals a at every step.* All values stay ≥ 0, so F(l, r) = l²/2
at every interface. A left cell and its left neighbour both hold a, so in-flux and out-flux are both a²/2. Mirror: if a ≤ 0 and
b < 0, every right cell equals b at every step.

**Step 3. Both ends** (ARGUED). *Under (E), if λ_k M ≤ 1 for k < n, the bounded run equals W on the window at step n.* The two can differ
only through the flux at an end, so induct on the step. Under `extrap` the right-end flux is F(u, u) = u²/2, with u the last cell.
- b ≥ 0: in W the flux there is F(u, w), w the next cell. Both are ≥ 0 (step 1), so it is u²/2 as well.
- b < 0, so a ≤ 0: u = w = b (step 2), and the fluxes agree.

The left end is the mirror. **No step count and no distance enters.** For a > 0 > b neither lemma applies on both sides.

**Step 4. What the step control gives** (READ + ARGUED). W is monotone in i (Proposition B's proof), so on the window p_n = c_n =
λ_n s_n. The first accepted step has s_0 = M, so λ_0 M = c_0 ≤ `cfl_max` ≤ 1. Take n ≥ 1. The first attempt has Δt_n ≤ κΔx/s_{n−1}, as the
last attempt was the accepted step n − 1. It gives c_n ≤ κ s_n/s_{n−1} ≤ κ, so it is accepted. Hence

    λ_n M ≤ κ M / s_{n−1}   for n ≥ 1,   and   λ_n M ≤ 1 as soon as s_{n−1} ≥ κM.
The value s_{n−1} depends on steps before n − 1 only. This is what makes the induction in step 8 honest.

**Step 5. Shocks, a > b** (ARGUED). By (E), a > b ≥ 0 or b < a ≤ 0. By step 2 the cells that hold M in size keep it, so s_n = M and
λ_n M = c_n ≤ 1 at every step, on every grid.

**Step 6. Rarefactions, a < b: one step** (ARGUED). By the mirror, take b = M. So b > 0. Number the right cells i = 1, 2, …, with
values w_i, 0 ≤ w_1 ≤ w_2 ≤ … ≤ M. Set w_0 = max(a, 0). The flux into cell 1 is w_0²/2: by step 2 if a > 0, and because
F(l, r) = 0 for l ≤ 0 ≤ r if a ≤ 0. Let z_i = M − w_i ≥ 0. For i ≥ 1,

    w_i' = w_i − θ_i (w_i − w_{i−1}),   z_i' = (1 − θ_i) z_i + θ_i z_{i−1},   θ_i = λ_n (w_i + w_{i−1})/2 ≤ λ_n M ≤ 1.
Fix η in (0, M) and let y_i = max(z_i − η, 0). This is a convex function of z_i, so y_i' ≤ (1 − θ_i) y_i + θ_i y_{i−1}. If y_{i−1} = 0 then
y_i = 0 too, and y_i' = 0. If y_{i−1} > 0 then w_{i−1} < M − η, so θ_i < ν_n := λ_n (M − η/2). As y_{i−1} ≥ y_i, raising θ_i to ν_n only
raises the bound. In both cases

    y_i' ≤ (1 − ν_n) y_i + ν_n y_{i−1},   0 ≤ ν_n ≤ 1,   y_i^0 = 0 for i ≥ 1,   y_0 = J := max(M − max(a, 0) − η, 0).
This is linear upwind at speed M − η/2, *below* M. The gap between M − η/2 and M is what makes room at the end.

**Step 7. The linear scheme, solved** (ARGUED). With equality, its solution is J·P(B_0 + … + B_{n−1} ≥ i), where the B_k are independent and
B_k is 1 with probability ν_k, else 0. (Condition on the last one. The scheme is monotone, so y is below it.) The mean is
Σν_k ≤ m := (M − η/2)T/Δx. Chernoff's bound gives, for i > m and all n up to T,

    y_i^n ≤ J · exp( −(i − m)²/(i + m) ).

**Step 8. The CFL bound for rarefactions, by forward induction** (ARGUED). By (R) we can choose η < (1 − κ)M with (M − η/2)T < d: as
η → (1 − κ)M the left side tends to T·M(1 + κ)/2. Let R be the number of right cells in the window; R ≥ d/Δx − 1. Then R − m ≥
(d − (M − η/2)T)/Δx − 1, so the exponent in step 7 at i = R tends to −∞ like −1/Δx. So there is Δ0 > 0, depending only on
a, b, κ, T, d, such that for Δx ≤ Δ0

    J · exp( −(R − m)²/(R + m) ) ≤ (1 − κ)M − η.                                   (T)
*Claim: λ_n M ≤ 1 at every step when Δx ≤ Δ0.* n = 0 is step 4. Let n ≥ 1 and λ_k M ≤ 1 for all k < n. By step 3 the last window cell is
w_R of W at step n − 1. By steps 6 and 7, using only steps k < n − 1, M − w_R ≤ η + y_R ≤ (1 − κ)M. So s_{n−1} ≥ w_R ≥ κM, and step 4 gives
λ_n M ≤ 1. ∎ Nothing about later steps, and no convergence, is assumed. The argument is not circular.

**Step 9. Convergence of W** (CITED + PROVEN + ARGUED). Drop the grids with Δx > Δ0. On the rest λ_n M ≤ 1 at every step, so H10 steps 1-10
apply unchanged. They use (4.5) from c_n ≤ 1 (PROVEN, `cfl45_cells`), the weighted comparison (PROVEN, `weighted_run_le`) and [OS]
Theorem 3 for the cut-off data (CITED). Max Δt_n ≤ Δx/M → 0. So W converges to the entropy solution u in L1 on bounded sets of
(x, t), t ≤ T. If x0 is not a face, the starting data are off by O(Δx) in L1, as in H10, "Cell averages". By step 3 the bounded run is W
on the window.

**Step 10. Every time, not only on average in t** (ARGUED). F has slope at most M in each argument, so one step moves W by at most
2M|a − b|Δt_n in L1(ℝ). The Riemann solution moves by at most M|a − b| per unit time. So the L1 window error is, up to
O(max Δt_n), Lipschitz in t with a constant that does not depend on the grid. Its integral over [0, T] tends to 0, so its maximum
does too. ∎

**One caveat on the source** (READ). PyClaw may lengthen a step by up to 1e-14·t to land on an output time. We ignore this, as
Proposition C does.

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
| (F) family | assumed; raise `max_steps` | assumed; same | assumed; same |
| **verdict** | **covered (argued)** | **covered (argued)** | **covered (argued)** |

The N in (T) comes from a crude bound. Convergence does not care. Below it, λ_n M ≤ 1 is read from the log of each run. (−1, 1) is included too:
(E) holds and (R) reads 0.475 < 1.

**Left out: a > 0 > b.** For a > |b| the left cells still keep a exactly, since F(a, r) = a²/2 for r ≥ −a. The right end is an
inflow end that the smeared shock can reach, so it needs the old step count. TESTED: (3, −1), T = 1, N = 200 differs from the whole-line run by 0.217.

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
- 200 random jumps under (E), run with random steps in exact rationals: steps 1, 2, 3 and 6 hold in every case.

## What code would check, assume and be told
**Check exactly, on one run.** (S) as `os_route` does today. (D), (E) and (R) as comparisons of rationals. From the log: run complete,
c_n ≤ 1 and λ_n M ≤ 1 at every step. With these, step 3 makes this run the whole-line run; H11's count is not asked. If the cells
are kept, it can also check the signs, the constant inflow cells and s_{n−1} ≥ κM. These test the argument; they are not needed.

**Assume of the family.** (F). The report must say so, and that PyClaw's default `max_steps` = 10000 per output interval does not
satisfy it for ever: here it is reached near N = 180,000 (ARGUED, from Proposition C).

**Be told by the caller.** `setup` leaves q_l and q_r without values, so they must be passed. N and `efix` have defaults (500, False)
that are *not* the notebook's (200, True). The caller should pass all four, for example `{"q_l": 2, "q_r": 1, "N": 200, "efix": True}`.
The report should print each as "given by the caller". If one is missing: no value for q_l or q_r gives UNRESOLVED. A default used for N
or `efix` must be printed as "default of setup(), not given". An unknown name is an error. N matters to one logged run only, not to the family.

## What this would decide
| claim | decided? |
|---|---|
| BA-12 part 3, "converges to the correct weak solution", (−1, 2) | **yes**, argued: L1 on the window, at every t ≤ T. The claim names no norm; the report must name ours |
| BA-12 part 3, "a small entropy glitch remains" | no. L1 convergence allows it and does not show it |
| BA-12 part 1, reading A: runs identical with and without the fix | **yes** for (2, 1), (1, 2), argued: all values stay ≥ 0 (steps 1-3), so the branch l < 0 < r is never taken, and the step control does not see the fix (B2) |
| BA-12 part 1, reading B; part 2, "greatly improved" | no: plots, and no measure given |
| BA-05 part 1, reading B (`efix=False`, (2, 1), (1, 2)) | **yes**, argued: the same runs as with the fix, so Statement N carries over. `os_route` refuses `efix=False` today, so this needs its own line |
| BA-05 part 1, reading A ("good" at N = 200) | no: no measure |
| BA-05 parts 2 and 3 ((−1, 2) without the fix) | no: the flux is not Godunov's there |

## Recommendation: build it, for all three data
1. A second way to meet the end-of-domain part of `os_route`: (E), and (R) for a < b. Keep the step count as the other way, for a > 0 > b.
2. Explicit arguments for q_l, q_r, N, `efix`, as above.
3. The line for BA-05: `efix=False` with a, b ≥ 0 (or both ≤ 0) gives the same run.
4. Before relying on it, put steps 1, 2, 3 and 6 in Lean. They are short and purely algebraic. Step 7 is harder (a Chernoff bound).

## Doubts and open points
- **Weakest step: 8 with 6 and 7**, the CFL bound for (1, 2) and (−1, 2). It is new here and unreviewed. (2, 1) does not use it.
- (R) is sufficient. We do not know that it is necessary. Between the old condition and (R), and beyond (R), nothing is refuted.
- With κ = 1 a rarefaction is OPEN: the last cell drops below M, so step 4 no longer gives λ_n M ≤ 1.
- a > 0 > b beyond the step count is OPEN for this route.
- Everything rests on [OS] Theorem 3 as printed, with the doubts listed in `VARIABLE_DT_STATEMENT.md`. The controller is assumed, not read.
- Rounding: the zero gaps are float facts about 12 runs, not part of the proof.
