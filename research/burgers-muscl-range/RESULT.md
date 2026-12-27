# Burgers, half-minmod faces, Rusanov flux: one Euler stage keeps the range of all data with max|u| ≤ M iff λM ≤ 2/3

**Status.** Proved in Lean 4 with Mathlib (`lean/PhysVerify/BurgersRange.lean` of the repository: no `sorry`, standard axioms
only; `lean/BurgersRange.check.txt` here records the run of the file before it moved there). The checker cites it for specs with
`claims.ssp.state_range` (`physverify/schemes/state_range.py`, `docs/schemes.md`). The constant 2/3 is known, and so is the maximum principle at a smaller step, see "What is known
already". `check.py` tests the inequalities of the hand proof in exact arithmetic; it supports the proof and is not part of it.

## Scheme

u_t + (u²/2)_x = 0, λ = dt/dx, and M a bound on |u| over the cells.

    s_i = minmod(u_i − u_{i−1}, u_{i+1} − u_i)                    (0 unless both have the same strict sign, else the smaller in size)
    right face of cell i: u_i + s_i/2,   left face: u_i − s_i/2
    F(a, b) = (a² + b²)/4 − m(a, b)(b − a)/2,   m(a, b) = max(|a|, |b|)            (Rusanov flux)
    v = u_i − λ[F(a, b) − F(a', b')]                              (one Euler stage)

with a = u_i + s_i/2 and b = u_{i+1} − s_{i+1}/2 on the two sides of the right face of cell i, a' = u_{i−1} + s_{i−1}/2 and
b' = u_i − s_i/2 on the two sides of its left face. The wave speed uses the two face values, not the cell values. There is no half
step in time: this is not the MUSCL-Hancock scheme of `research/muscl-hancock/`, and the limit is a different one.

## Statements

All over any linearly ordered field (so ℚ and ℝ), except `rk3_fails`, `rk3_fails_close` and `rk3_range_iff`, where the field is also
Archimedean (ℚ and ℝ are).

1. `stage_local`: if M ≥ 0, the five cells i−2, ..., i+2 are at most M in size, λ ≥ 0 and λM ≤ 2/3, then
   min(u_{i−1}, u_i, u_{i+1}) ≤ v ≤ max(u_{i−1}, u_i, u_{i+1}).
2. `stage_iff`: for λ ≥ 0 and M > 0, v stays in the range of its five cells for all cells of size at most M if and only if λM ≤ 2/3.
3. `rk3_range`: on a periodic grid of N cells, with data in [lo, hi] and (dt/dx) max(|lo|, |hi|) ≤ 2/3, all stages of SSP-RK3 (the
   last one is the new time level) stay in [lo, hi]. The method is `ssprk33` of `lean/PhysVerify/SSP.lean`, and the step from one
   stage to three is `ssp_bounds` there. `rk3_range_written` is the same with the three stages written out.
4. `euler_range`: the same for one Euler stage on the periodic grid.
5. `euler_range_iff`: for N ≥ 5 cells, lo < hi and λ ≥ 0, one Euler stage keeps all data of [lo, hi] in [lo, hi] if and only if
   λ max(|lo|, |hi|) ≤ 2/3.
6. `rk2_range`, `rk2_range_written`: statement 3 for SSP-RK2 (`ssprk22`).
7. `rk2_fails`: for N ≥ 5 and every ν with 2/3 < ν < 1 there are data in [0, 1], with 1 taken, whose value after one whole step of
   SSP-RK2 with λ = ν is above 1 in some cell.
8. `rk3_fails`: the same for SSP-RK3, N ≥ 7 and every ν with 2/3 < ν < 1, over an Archimedean field. `rk3_fails_close`: the data can
   be taken in [1 − ρ, 1] for any ρ > 0. `rk3_fails_param` covers only ν = 2(1 + q²)/3 with q in the field, 0 < q ≤ 1/16, over any
   ordered field, with data in [1 − 2e, 1] for any 0 < e ≤ q.
9. `euler_step_limit`, `rk2_step_limit` (N ≥ 5), `rk3_step_limit` (N ≥ 7): for lo < hi and c > 0, the final value stays in [lo, hi]
   for all data in [lo, hi] and all λ ≥ 0 with λ max(|lo|, |hi|) ≤ c, if and only if c ≤ 2/3.
10. `rk3_range_iff`: one given λ. For N ≥ 7, lo < hi, λ ≥ 0 and λ max(|lo|, |hi|) < 1, the final value of SSP-RK3 stays in [lo, hi]
    for all data in [lo, hi] if and only if λ max(|lo|, |hi|) ≤ 2/3.

For this scheme on Burgers, with ν = λ max|u| of the initial data, 2/3 is the largest step limit that keeps the final value in range
for all data, for forward Euler, SSP-RK2 and SSP-RK3. RK2 (N ≥ 5) and RK3 (N ≥ 7) fail at every ν in
(2/3, 1). Statements 7 to 10 are about the final value, and say nothing about which inner stage leaves the range.

## Proof

**Two-point lemma.** F(x, y) − y²/2 = (x − y)A with A = (x + y)/4 + m(x, y)/2, and x²/2 − F(x, y) = (y − x)B with
B = m(x, y)/2 − (x + y)/4. As |x + y| ≤ 2m, both A and B are in [0, m(x, y)]. Every face value is between two neighbouring cell
values, so m ≤ M throughout.

Write v = u_i − λ(P − N), P = F(a, b') − F(a', b'), N = F(a, b') − F(a, b).

**Monotone cell**, u_{i−1} ≤ u_i ≤ u_{i+1}. Then a' ≤ b' ≤ a ≤ b. By the lemma P = (a − b')A(a, b') + (b' − a')A(a', b'), so
0 ≤ P ≤ M(a − a') ≤ (3/2)M(u_i − u_{i−1}). In the same way N = (a − b')B(a, b') + (b − a)B(a, b), so
0 ≤ N ≤ M(b − b') ≤ (3/2)M(u_{i+1} − u_i). With λM ≤ 2/3, v ≥ u_i − λP ≥ u_{i−1} and v ≤ u_i + λN ≤ u_{i+1}. A decreasing cell is the
same with the order turned round. It needs its own few lines: the mirror image x → −x, u → −u maps decreasing cells to
decreasing cells.

**Extremum cell**, u_i at least both neighbours. Then s_i = 0, a = b' = u_i, and
v = u_i − λ[(u_i − a')A(a', u_i) + (u_i − b)B(u_i, b)] ≤ u_i. Here A + B = (a' − b)/4 + (m(a', u_i) + m(u_i, b))/2 ≤ 3M/2, and both
differences are in [0, R] with R = u_i − min(u_{i−1}, u_{i+1}). So v ≥ u_i − (3/2)λMR ≥ u_i − R. A minimum is the mirror image.

**Necessity, one stage.** Take the cells (K, K, K+1, K+2, K+2) times e = M/(K+2), that is (M−2e, M−2e, M−e, M, M) with 0 < 2e ≤ M. The
new value of the third cell is exactly

    v = M − e − λe(3M/2 − 15e/8).

It is below the least cell M − 2e when λ(3M/2 − 15e/8) > 1. If λM > 2/3, put d = (3/2)λM − 1 > 0 and e = 4d/(15λ): the left side is
1 + d/2, and e ≤ 2M/5. Choosing e directly, not a whole number K, is why no Archimedean property is needed.

**Necessity on an interval.** Statement 5 needs data inside [lo, hi], which the cells above need not be. For hi ≥ |lo| take M = hi
and the decreasing cells (M, M, M−e, M−2e, M−2e), with M−2e on every further cell. The third cell becomes exactly

    v = M − e + λe(3M/2 − 9e/8),

above hi when λ(3M/2 − 9e/8) > 1. With d as above and e = min(4d/(15λ), (hi − lo)/2) that holds, and all cells are in [lo, hi]. If
|lo| > hi, the mirror image x → −x, u → −u goes below lo.

**SSP-RK3.** Each stage is a convex combination of Euler stages with the same or a smaller λ from data in [lo, hi], and
max(|lo|, |hi|) bounds that data at every stage. SSP-RK2 is the same. This argument is standard: Higueras (2005), Proposition 2.1
and Example 3 (pp. 929–932), gives it for norms and convex functionals, with SSP-RK3 as an example, and credits the idea to Shu and
Osher (we have not read those papers). That proposition assumes the Euler bound for every vector; ours holds for data in [lo, hi].

**Statements 7 to 10.** The hand proofs are in `ABOVE_TWO_THIRDS.md`, with what the Lean proofs do differently.

## What is known already

T. Barth, R. Herbin and M. Ohlberger, *Finite Volume Methods: Foundation and Analysis*, Encyclopedia of Computational Mechanics
(2nd ed.), Theorem 18 (MUSCL TVD), checked on the page image, p. 29 of the authors' PDF. It covers any monotone Lipschitz flux g and the
κ family of faces, and gives TVD if

    1 − λ (2 − (2 + α)κ)/(1 − κ) |||∂g/∂u||| ≥ 0.

Our faces are κ = −1 with minmod, α = −1. The factor is then 3/2, so the condition is λ|||∂g/∂u||| ≤ 2/3. **The constant 2/3 is
therefore known.**

What differs is the wave speed. |||∂g/∂u||| is a supremum of ∂₁g − ∂₂g over the face values, not max|u|, and for this Rusanov flux
it can be larger: at (a, b) = (1, −1) the one-sided derivative ∂₁F, taken with |a| the larger, is a/2 + |a|/2 + (a − b)/2 = 2 while
max|u| = 1. There that theorem gives a smaller step, and it does not by itself give λ max|u| ≤ 2/3. It gives TVD, which we do not
claim.

Two theorems of the same chapter are closer in kind: they are maximum principles. Both were checked on the page images.

- Theorem 21 (pp. 36–37, credited there to Spekreijse 1987): for 2-D MUSCL, the new value is within the cell and its direct
  neighbours if 1 − (1 + β)λ(|||∂g/∂u||| + |||∂h/∂u|||) ≥ 0. Minmod has β = 1, so the factor is 2, not 3/2. The theorem also asks
  Ψ ∈ C² near R = 1, which minmod is not.
- Theorem 22 (p. 40): on any mesh, the new value is between the least and greatest of the cell and its neighbours, if its
  condition (94) and its step condition hold. Half-minmod faces satisfy (94), because each lies between the cell value and the
  neighbour's. In 1-D its Γ is 2, so near a constant state K > 0 the step condition is 2λK ≤ 1.

**The three-cell maximum principle is therefore known for this scheme at a smaller step** (at best 1/2 in these terms). What this
file adds is the step 2/3 in max|u| for this flux, and data showing that 2/3 cannot be raised. For SSP-RK2 and SSP-RK3 the closest
work is in the next section. We make no claim of novelty for any statement here.

### Range of the final value above the SSP step

What we read, and how far:

- I. Fekete, D. I. Ketcheson and L. Lóczi, *Positivity for convective semi-discretizations*, Journal of Scientific Computing 74(1),
  244–266 (2018), doi 10.1007/s10915-017-0432-9, arXiv 1610.00228. The closest. We read the abstract and Sections 1 to 2.3. They take
  limited upwind semi-discretizations of u_t + f(u)_x = 0 with f' ≥ 0 and ask for which step the new value of a Runge–Kutta method
  stays positive, or in the interval of the initial data. The answer is a step-size coefficient of the method; the abstract calls the
  conditions "more relaxed" and "sharp in a certain sense". The sense is a class: the coefficients q_k of the problems are free in
  their bounds at each stage, and for a larger step some problem of the class fails (they show it for non-confluent methods). They
  say that a given problem need not fail there. Ours is one fixed scheme, with the
  Rusanov flux, on one equation; its limiter values and wave speeds follow from the data.
- D. I. Ketcheson and A. C. Robinson, *On the practical importance of the SSP property for Runge–Kutta time integrators for some common
  Godunov-type schemes*, International Journal for Numerical Methods in Fluids 48, 271–303 (2005). Read in full. For **linear**
  advection it states, without a proof there, that forward Euler with this limiter is TVD for CFL < 2/3.
- A. Giuliani and L. Krivodonova, *On the optimal CFL number of SSP methods for hyperbolic problems*, Applied Numerical Mathematics 135,
  165–172 (2019; online 2018), doi 10.1016/j.apnum.2018.08.015. Read in full. Linear upwind, SSP-RK2 above the SSP limit; its limits
  are sufficient only.
- I. Higueras, *Representations of Runge–Kutta methods and strong stability preserving methods*, SIAM Journal on Numerical Analysis
  43(3), 924–948 (2005), doi 10.1137/S0036142903427068. Proposition 2.1 and Example 3 (pp. 929–932): the convex-combination argument
  above, for norms and convex functionals.
- L. Ferracina and M. N. Spijker, *Stepsize restrictions for the total-variation-diminishing property in general Runge–Kutta methods*,
  SIAM Journal on Numerical Analysis 42(3), 1073–1093 (2004), doi 10.1137/S0036142902415584. Theorem 2.5 (p. 1079) and Theorem 4.3
  (p. 1083, credited there to Kraaijevanger 1991): for SSP-RK2 and SSP-RK3 no larger step works for all problems whose Euler step
  does not increase the maximum norm. The proof chooses the problem F to make the step fail (p. 1091).
- Z. Horváth, *On the positivity step size threshold of Runge–Kutta methods*, Applied Numerical Mathematics 53, 341–356 (2005),
  doi 10.1016/j.apnum.2004.08.026. Theorem 8 (p. 348, proof p. 349): a similar statement for positivity, over a class of
  time-dependent linear problems. The proof again chooses the problem.

The last three were read in full by a language-model reader; the statements used were checked on the page images. Since the last two
choose the problem, they do not say whether the fixed scheme here fails above 2/3.

We have not found this statement for this scheme in what we read.

## Tested, not proved

- `check.py` (exact rationals, λM = 2/3) finds no failure of any inequality above on the 59049 cell sets with entries −4..4
  (`grid`) and on 100000 random ones for each of the seeds 1 and 2 (`random SEED`). `need` finds the failing K for three values of λM
  just above 2/3.
- `tests/test_burgers_range_seam.py` transcribes the Lean step and the three stages in fractions and finds them equal to what the
  checker computes, on ties, sign changes, faces of equal size, zero data and seeded random states.
- SSP-RK3 above 2/3: exact replays of the whole step find data in [lo, hi] with a value of the new time level outside it, at
  λM = 43/50, 9/10, 19/20, 1, 11/10 and 6/5. They come from a limited search and say nothing about the values in between.
  Below 1 statement 8 covers every value; at 1, 11/10 and 6/5 we have only these replays.
- The same test file replays the data of the RK3 proof for 2/3 + 1/384 ≤ ν < 1 on seven cells, at a spread of ν, and compares the
  stages with the formulas of `ABOVE_TWO_THIRDS.md`.
- SSP-RK3 above 2/3 on 5 or 6 cells, and SSP-RK2 on 4: open. The data of the proofs do not overshoot there for the values tried.

## Not claimed

- That SSP-RK2 or SSP-RK3 leaves the range at each single λM ≥ 1. The step limits are about a limit on λM.
- That a given run with λM > 2/3 leaves its range. The failures are for data made for the purpose, and just above 2/3 the overshoot
  can be far below the rounding of double precision.
- TVD.
- Anything about rounding: the arithmetic is exact.
- Other limiters or other fluxes.
- Anything about a program: this is about the scheme as written above.

## Run it again

    python3 -I research/burgers-muscl-range/check.py grid        (also: random 1, random 2, need)
    from lean/:  lake build PhysVerify.BurgersRange
