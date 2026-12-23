# Convergence with a variable time step: what theorem, and do its hypotheses hold?
Note, 2026-12-22. Real arithmetic; **rounding is not modelled**. **Not used by the code.** This is a second proof, through [OS]
Theorem 3 and a step count, with no rate. The convergence report decides variable-step runs by Statement N of
`NOTEBOOK_RUNS_STATEMENT.md` (`jump_route` in `physverify/solvers/clawpack.py`), which gives an error bound and asks for less. Where this
note says what "the route" or the recommendation checks, it means this second proof.

**Answer.** For Riemann data (one jump), first order, with the entropy fix: **build it**. PyClaw's step control then gives exactly
the CFL bound the theorem needs. For general data: **state the limit**. The CFL bound is not guaranteed there: PyClaw's Courant
number can be smaller than the theorem's, even zero. One family of data breaks the bound; for fixed data on fine grids the
question is open (B5).

Labels: CITED (a published theorem, read on page images), PROVEN (a Lean theorem in `VariableDt.lean`, real arithmetic), ARGUED
(our proof on paper, no machine check), READ (from the source code), TESTED (float runs, which prove nothing about the source),
OPEN.

## Symbols
- Equation: u_t + (u²/2)_x = 0, initial data u0, end time T. Grid: cells of width Δx. Steps Δt_n, λ_n = Δt_n/Δx.
- u_i^n: value in cell i before step n. s_n = max_i |u_i^n|. M = max |u0|.
- Godunov flux: F(l, r) = max( max(l,0)²/2, min(r,0)²/2 ), l the left value and r the right one.
- Scheme (G): u_i^{n+1} = u_i^n − λ_n [F(u_i^n, u_{i+1}^n) − F(u_{i−1}^n, u_i^n)].
- Local CFL number c_n = λ_n s_n. Global CFL number c_n* = λ_n M.
- PyClaw's number p_n = λ_n σ_n, with σ_n = max over interfaces of |u_i^n + u_{i+1}^n|/2. Always σ_n ≤ s_n. κ = `cfl_desired`, K =
  the number of output times, N = the number of accepted steps up to T.
- [OS] Osher & Sanders, Math. Comp. 41 (1983) 321-336. [Sa] Sanders, Math. Comp. 40 (1983) 91-106.

## A. The theorem
**Theorem A.** Let u0 ∈ L1 ∩ L∞ ∩ BV(ℝ). Take a family of uniform grids on the whole line with Δx → 0. On each, start (G) from the
cell averages of u0 and use any positive steps Δt_n that reach T, with max_n Δt_n → 0 over the family and

    c_n = λ_n · max_i |u_i^n| ≤ 1   at every step n   (local CFL).
Then the piecewise constant solutions converge in L1_loc(ℝ) on the strip [0, T] to the entropy solution. No lower bound on Δt_n
and no bound on N·Δx is asked.
- The convergence: **CITED**, [OS] Theorem 3 (p. 331), scalar, one space dimension, for monotone locally Lipschitz consistent
  fluxes and data in L∞ ∩ L1 ∩ BV (p. 330).
- c_n ≤ 1 implies [OS]'s own CFL condition (4.5): **PROVEN** in Lean, see C1.
- **Theorem A'.** The same holds for u0 = a left of x0 and b right of x0, although u0 is not in L1: **ARGUED** (C2).

*Local or global.* If c_n ≤ 1 at every step, the scheme is monotone at every step, so s_{n+1} ≤ s_n ≤ M. Hence c_n ≤ c_n*: the
global bound is the stronger demand. When the solution decays, a step control that follows the current solution can have c_n* > 1
with c_n ≤ 1. Then [Sa], whose condition is global, does not apply, and [OS] still does. TESTED: a box of height 1 and width 0.2,
Δx = 0.02, T = 3, gave max c_n ≈ 0.918 and max c_n* ≈ 2.54.

## B. What PyClaw's accepted steps satisfy
Version: Clawpack 5.15.0, the copy in `physverify/solvers/vendor/clawpack/` (checksums in its `PINS.json`). Below, `S` =
`pyclaw/solver.py`, `C` = `pyclaw/classic/solver.py`, `R` = `riemann/burgers_1D_py.py`. "Default" means the time-step defaults.
PyClaw also defaults to order 2 and the Fortran kernel (C:80, C:84), and neither is treated here. The step control
(`get_dt`, `accept_reject_step`, `evolve_to_time`) is in S: we read it, and the code of the route does not check it. The output-time
controller is not in our copy: we assume it starts at `dt_initial` and visits evenly spaced output times.

**B1. Accept or reject** (READ).
- `accept_reject_step` (S:524-529) rejects if and only if p_n > `cfl_max` (default 1.0, C:86). So p_n = 1 is accepted (TESTED; one
  float more is rejected). `C:134` uses `>=`, but it only skips the source term; `evolve_to_time` ignores its return value.
- A rejected step restores q and t from copies made before the attempt (S:611-612, S:645-646). Ghost cells are not saved, but
  every attempt refills them from q (C:292). dt is not restored: the next attempt computes a new one.
- A user hook, boundary function or auxiliary data with memory is not rolled back. A fixed-dt rejection raises (S:651).

**B2. Which speeds are counted** (READ).
- The speed at an interface is (l + r)/2 (R:47). The entropy fix changes the two fluctuations only (R:55-58), never the speed. So
  p_n is the same with and without the fix. With `efix=False` the flux is not Godunov's and Theorem A is out.
- The maximum (C:347-351) runs over every interface of the domain, both end interfaces included. With `BC.extrap`, the end ghost
  cells copy the end cells, so those two interfaces have speeds exactly |u_first| and |u_last|.
- **p_n does not bound c_n in general.** A wave of speed zero hides its values: l = −1, r = 1 counts 0. An isolated peak 1 between
  zeros counts 1/2. So p_n ≤ 1 allows c_n = 2 at a peak, and any c_n at all next to transonic pairs.
- **p_n = c_n when the cell values are monotone in i, with `extrap` at both ends** (ARGUED). For monotone values the largest |u_i|
  sits in the first or last cell, and the end interface there counts it in full: σ_n ≥ s_n.

**B3. The next step** (READ; `get_dt`, S:531-552).
- The very first attempt uses `dt_initial` (default 0.1, S:167). It is checked like any other.
- Later: if the last number was positive, dt = min(`dt_max`, dt·κ/p), κ = 0.9 by default (C:87). Since p = dt·σ/Δx, this is
  **min(`dt_max`, κΔx/σ)**, σ taken from the last attempt. The old dt cancels: a tiny first or clipped step leaves no trace
  (TESTED with `dt_initial` 1e-9). If the last number was 0, dt = `dt_max` (default 1e99).
- Then dt is cut to land on the next output time, and lengthened by at most 1e-14·t if that lands on it. The lengthening adds up to
  1e-14·T/Δx to λ_n, unbounded as Δx → 0. The acceptance test still gives c_n ≤ `cfl_max`. A bound that rests on the *proposed* dt
  needs the step control without the lengthening as a hypothesis (`NOTEBOOK_RUNS_STATEMENT.md`, (F) of the second route).
- After a rejection q is unchanged, so the retry has number at most κ ≤ `cfl_max` (κ > `cfl_max` raises, S:595). So there is at
  most one rejection per accepted step, apart from the 1e-14·t lengthening.
- `max_steps` (default 10000) counts attempts, separately for each output interval (S:605). The error at its end fires only if
  accepted steps equal `max_steps` (S:662-664). **After any rejection the run can stop short of T without an error.**

**B4. The property.** With the Python kernel and `extrap`, every accepted step has λ_n·max_i |u_i^n + u_{i+1}^n|/2 ≤ `cfl_max`.
That is all. For Riemann data it becomes what Theorem A needs:

**Proposition B** (ARGUED, from the READ facts). Settings: order 1, Python kernel, `efix=True`, `extrap` at both ends, no source,
capacity function or `before_step`, 0 < κ ≤ `cfl_max` ≤ 1. Cell values monotone in i at the start (Riemann data are, also with an
average in the cell holding x0). Then every accepted step has

    c_n = p_n ≤ cfl_max ≤ 1,   the values stay monotone in i, and s_{n+1} ≤ s_n ≤ M.
*Proof.* If u^n is monotone, B2 gives p_n = c_n, and acceptance gives c_n ≤ 1. Then (G) is a monotone scheme on these values. It
commutes with a shift by one cell, so it maps a monotone sequence to a monotone sequence, and values stay in the range. The copied
ghost cells extend u^n to a monotone sequence on the whole line, so the ends are no exception. Rejected attempts change nothing.
Induct on n. ∎ While the end cells still hold a and b, s_n = M, so also **c_n* = c_n**: local and global bounds agree.

**Settings that break it.** `cfl_max` > 1 (bound lost; the 1D solver does not even warn, C:148); `efix=False`; `order=2`;
boundaries other than `extrap`; hooks or sources; data not monotone. `dt_max` and `dt_initial` cannot break the CFL bound.

**B5. Runs** (TESTED, vendored solver, order 1, float64, `cfl_max` 1, κ 0.9 unless said).

| run | result |
|---|---|
| six Riemann pairs (a, b), 100 to 800 cells on [−1, 1], T = 1/2, K = 10 | p_n and c_n equal at every step, bit for bit; max 0.9; one rejection each |
| one cell of height 1 among zeros, Δx = 0.05, `dt_initial` 0.1 | accepted: p = 1.0 with c = 2.0, then p = 0.9 with c = 1.8 |
| cells alternating 1, −1, periodic, Δx = 0.1, `dt_initial` 0.3 | accepted: p = 0 with c = 3.0 |
| `max_steps` = 10, first attempt rejected | 9 steps, stops at t = 0.162 of 0.5, **no error** |
| κ = `cfl_max` = 1, −1/1 data, 200 cells, `max_steps` 2000 | 7983 rejections: rounding puts the retry just above 1, again and again |
| six fixed integrable data, 80, 320 and 1280 cells | max c_n ≤ 1.0 (four digits) on every grid, ≤ 0.91 on the finest |

The failures above use data that change with the grid. For *fixed* BV data, cells beside a point where |u0| nears its maximum have
nearly equal values, so σ_0/s_0 → 1 as Δx → 0 (ARGUED). Whether c_n ≤ 1 then follows at all later steps on fine grids is **OPEN**.

## C. Hypothesis by hypothesis
PyClaw run as in Proposition B with Riemann data. "General" = other L1 ∩ L∞ ∩ BV data.

| hypothesis of [OS] Theorem 3 | supplied by | verdict | reason |
|---|---|---|---|
| f and flux locally Lipschitz; flux monotone, consistent | formula of F | holds | with `efix=True` the code's update is (G) |
| CFL (4.5) at a step, from c_n ≤ 1 | C1 | **proven** in Lean | `cfl45_cells` |
| c_n ≤ 1 at every step (Riemann) | step log; Prop. B | exact on the log for one run; **argued** for the family | c_n = p_n ≤ 1 |
| the same, general data | p_n ≤ `cfl_max` | **not guaranteed** | p_n can be 0 while c_n is large; one family of data breaks it, fixed data on fine grids: OPEN (B5) |
| Δx → 0 and max Δt_n → 0 | the family; Prop. B | argued | Δt_n ≤ Δx/M; for M = 0 the solution is 0 |
| data in L1 ∩ L∞ ∩ BV | reduction, C2 | argued | Riemann data are not in L1 |
| start from cell averages | setup | holds / argued | exact if x0 is a face; else an O(Δx) change in L1, which the scheme does not enlarge |
| whole line | domain ends, C3 | argued | needs N ≤ the constant cells on each side |
| every run reaches T | `max_steps` | **fails for the default** | fixed 10000 attempts, while N grows like 1/Δx: raise it with the grid |

| side by side | [OS] Theorem 3 | [Sa] Theorem III |
|---|---|---|
| dimension printed | one | two; "We lose no generality by doing this" (p. 92) |
| CFL | local, values of the three neighbours at step n (4.5) | global, values up to the maximum of u0 (2.4) |
| variable Δt_n; data | yes, no lower bound; L1 ∩ L∞ ∩ BV | the same |
| convergence | L1_loc(ℝ) on [0, T] | L∞ in time, L1 in space; Theorem IV adds a rate K√δ, δ the grid size |
| gaps in the printed proof | one estimate (4.8.4) outlined; compactness and the final limit cited | several parts "routine and will be omitted" |

**Recommendation: cite [OS] Theorem 3.** It is stated in our dimension, its CFL bound is the one a step control can meet, and C1
removes our dependence on its Remark 2. [Sa] is a second source: for Riemann data its global bound holds too.

### C1. One dimension
**[OS]: (4.5) for the Godunov flux, directly** (PROVEN in Lean: `cfl45_cells` in `VariableDt.lean`, for real numbers, any λ_n ≥ 0
with λ_n·|u_i^n| ≤ 1 for all i, and every u, w. It does not cover that a run has c_n ≤ 1, nor [OS] Theorem 3).
[OS] writes h(r, l) for the flux, right value first, so h(r, l) = F(l, r). At step n, (4.5) asks, for all u, w, v1 ≠ v2 between the values of u_{i−1}^n, u_i^n, u_{i+1}^n,

    λ_n · [ (F(v1, u) − F(v2, u))/(v1 − v2) − (F(w, v1) − F(w, v2))/(v1 − v2) ] ≤ 1.
(The page prints "v_w" for one v2, a misprint: the proof uses v2.) Bounding each quotient by max|v| would lose a factor 2.
Instead:
1. F is locally Lipschitz. For almost every v, 0 ≤ ∂F/∂l(v, u) ≤ max(v, 0) and −max(−v, 0) ≤ ∂F/∂r(w, v) ≤ 0. Each holds because F
   is a maximum of two terms, only one of which depends on v.
2. So the bracket is the average, over v between v1 and v2, of ∂F/∂l(v, u) − ∂F/∂r(w, v) ≤ max(v,0) + max(−v,0) = |v|.
3. |v| is at most the largest of |u_{i−1}^n|, |u_i^n|, |u_{i+1}^n|, so at most s_n. Hence c_n ≤ 1 gives (4.5), for every u and w.
   ∎ The argument is complete; what stays CITED is the theorem itself. The Lean proof replaces steps 1-2 by an inequality for
   differences (`F_middle` in `Godunov.lean`), with no derivative.

**[Sa]: data constant in y** (ARGUED). Constant-in-y data are not in L1 of the plane, so cut them: use u0(x)·1{|y| < 1/2} with
second flux 0, which [Sa]'s conditions (2.2) allow. With grid lines on y = ±1/2, rows do not interact: each row inside the strip
is the 1D scheme, each row outside is 0. The same holds for the entropy solution. So [Sa]'s L1(ℝ²) error is the 1D error times the
strip width 1, and the 1D statement follows. His (2.4) becomes c_n* ≤ 1 by steps 1-3 with M for s_n. His own proof also restricts
itself "to one space dimension" for the explicit scheme (p. 99). This route is complete too.

### C2. Is N·Δx bounded, and do we need it?
**Proposition C** (ARGUED). Assume Proposition B's settings, `max_steps` never exhausted, M > 0, `dt_max` > 0, and δ :=
min(`dt_max`, κΔx/M). The 1e-14·t lengthening is allowed: a longer step only lowers N. Then

    N ≤ K + 1 + T/δ,   so   N·Δx ≤ (K + 1)Δx + max( T·M/κ, T·Δx/dt_max ).
*Proof.* Every attempt but the first of the run proposes min(`dt_max`, κΔx/σ) ≥ δ, as σ ≤ M (a zero number proposes `dt_max` ≥ δ).
An accepted step is shorter than δ only if it is the first of the run or was cut to an output time. Cut steps number at most K,
one per output interval. The other steps total at most T. ∎

So N·Δx **is** bounded over the family if `dt_max`, κ and K are fixed (K·Δx bounded is enough). A short first step costs one step;
output times cost at most K; a speed near 0 gives large steps, capped by `dt_max` and the output times. A growing speed is
excluded by s_n ≤ M, which uses the true CFL bound; p_n ≤ 1 alone does not give it. **Counterexamples by settings:** `dt_max` =
Δx², or κ ~ Δx², or K ~ 1/Δx². Each gives N·Δx → ∞. TESTED: (−1, 1), T = 1/2, K = 10: N = 30, 60, 120, 230 for 100 to 800 cells;
bounds 38.8, 66.6, 122.1, 233.2.

**We do not need it for the reduction from Riemann to integrable data** (ARGUED). Let v0 = u0 within distance R of x0, and 0
beyond. Run (G) from both data with the *same* steps Δt_n. Since |v0| ≤ M and λ_n M ≤ 1, both runs are monotone. Let d_i ≥ 0 be
the size of their difference and g_i = exp(−α|x_i − x0|), α > 0. The usual comparison of two runs of a monotone scheme gives

    d_i^{n+1} ≤ d_i^n − λ_n (G_{i+1/2} − G_{i−1/2}),   |G_{i+1/2}| ≤ M (d_i^n + d_{i+1}^n).
Multiply by g_i, sum by parts, use |g_{i+1} − g_i| ≤ αΔx·e^{αΔx}·min(g_i, g_{i+1}): the sum Σ g_i d_i grows per step by a factor
at most 1 + 2αM·e^{αΔx}·Δt_n. Over [0, T] the factor is at most exp(2αM·e^{αΔx}·T). **Only ΣΔt_n = T enters, not N.** These two
bounds are **PROVEN** in Lean (`weighted_step_le` and `weighted_run_le` in `VariableDt.lean`), for any two starting data bounded by
M, x_i = iΔx (x0 is any real), the same steps in both runs and λ_n M ≤ 1; the sums converge (`summable_weighted_run`).
Rounding is not covered. Everything from here to the end of this paragraph is not covered either, and stays ARGUED or CITED. The
starting sum times Δx is O(e^{−αR}). So on any fixed interval the two runs differ by an amount that goes to 0 as R → ∞, uniformly in the
grid. [OS] applies to v0 for each R, and the two entropy solutions agree on the interval for R large (finite speed). Let Δx → 0,
then R → ∞. This needs λ_n M ≤ 1, the *global* bound, which holds for Riemann data on the whole line. (`H10_REDUCTION.md` step 2
also works, given Proposition C.)

### C3. The finite domain
The bounded run equals the whole-line run while N is at most the number of constant cells between x0 and each end. The steps need
not be equal. For a family this follows for all small Δx from Proposition C if

    T·M/κ < distance from x0 to each end   (with dt_max and K fixed).
Our variable-step fixture (a = −1, b = 1, ends at distance 1, T = 1/2, κ = 0.9): 0.556 < 1, and N = 60 ≤ 100 cells. For (2, 0.5)
the left side is 1.11 and the condition fails; the test run took 450 steps against 400 cells a side.

**The other way.** When a ≤ 0 or b ≥ 0 no count is needed: signs settle both ends, for (2, 0.5) too. A rarefaction then asks κ < 1 and
T·M(1 + κ)/2 < the distance on the side that carries M, for λ_n·M ≤ 1. See the second route in `NOTEBOOK_RUNS_STATEMENT.md`.
Statement N there needs neither condition on κ nor on the distance: it bounds the L1 error directly. It leaves out a > 0 > b. There the count covers single runs on paper, and the code covers none.

## Recommendation: build it, for Riemann data; state the limit for the rest
Smallest list, with the grade each item could reach:
1. From the step log: every c_n ≤ 1, run complete, N ≤ constant cells each side: **EXACT** on the logged numbers. The log exists;
   the end-of-domain check must accept a logged N.
2. The reduction in C2 for unequal Δt_n: **ARGUED** as a whole, a rewrite of `H10_REDUCTION.md` step 2. Its weighted comparison is
   **PROVEN** (C2).
3. A named route "[OS] Theorem 3" in the report: **CITED**, the family stated as an assumption (Δx → 0, fixed settings,
   `max_steps` raised).
4. Optional, each could be **PROVEN**: (4.5) from c_n ≤ 1 (C1), done; one step of Proposition B, and Proposition C as arithmetic
   about min(`dt_max`, κΔx/σ) with cuts, not done. That the source follows these rules stays **ARGUED**.

**Built 2026-12-22: items 1 to 3.** The route also checks λ_n·M ≤ 1 at every logged step (C2 needs it), the family condition of
C3, κ ≤ `cfl_max` ≤ 1, and M > 0 (for M = 0 the step control does not shrink Δt_n). C2 is written out step by step in
`H10_REDUCTION.md`, "Unequal time steps". Of item 4, (4.5) from c_n ≤ 1 is proven in Lean (`cfl45_cells`). One step of
Proposition B and Proposition C are not; both stay argued.

Items 1 to 3 are enough for one argued route. The limit to state for general data: *PyClaw's accepted Courant number does not
bound λ_n·max|u^n|, so its step control does not guarantee the CFL hypothesis of the theorem.* Item 1's first test can still
check one such run. This says the hypothesis is not guaranteed. It says neither that it fails for given data on fine grids
(OPEN, B5) nor that convergence fails.

## Doubts
- [OS]'s proof is partly outlined and partly cited, and (4.5) has a misprint. We rely on the statement as printed. "On any bounded
  strip" leaves the sense in time loose. We claim only L1 on bounded sets of (x, t).
- Not read: the output-time controller (not in our copy) and the Fortran kernel. The step control was read, but no code checks it.
  Other Clawpack versions may differ.
- Rounding can push a retry above `cfl_max` when κ = `cfl_max` (B5).
- The weighted comparison in C2 is ours; we have not looked for a printed version.
