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

All over any linearly ordered field (so ℚ and ℝ).

1. `stage_local`: if M ≥ 0, the five cells i−2, ..., i+2 are at most M in size, λ ≥ 0 and λM ≤ 2/3, then
   min(u_{i−1}, u_i, u_{i+1}) ≤ v ≤ max(u_{i−1}, u_i, u_{i+1}).
2. `stage_iff`: for λ ≥ 0 and M > 0, v stays in the range of its five cells for all cells of size at most M if and only if λM ≤ 2/3.
3. `rk3_range`: on a periodic grid of N cells, with data in [lo, hi] and (dt/dx) max(|lo|, |hi|) ≤ 2/3, all stages of SSP-RK3 (the
   last one is the new time level) stay in [lo, hi]. The method is `ssprk33` of `lean/PhysVerify/SSP.lean`, and the step from one
   stage to three is `ssp_bounds` there. `rk3_range_written` is the same with the three stages written out.
4. `euler_range`: the same for one Euler stage on the periodic grid.
5. `euler_range_iff`: for N ≥ 5 cells, lo < hi and λ ≥ 0, one Euler stage keeps all data of [lo, hi] in [lo, hi] if and only if
   λ max(|lo|, |hi|) ≤ 2/3.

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
max(|lo|, |hi|) bounds that data at every stage.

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
file adds is the step 2/3 in max|u| for this flux, and data showing that 2/3 cannot be raised for one stage. We have not searched
the literature for that sharper statement. We make no claim of novelty for any statement here.

## Tested, not proved

- `check.py` (exact rationals, λM = 2/3) finds no failure of any inequality above on the 59049 cell sets with entries −4..4
  (`grid`) and on 100000 random ones for each of the seeds 1 and 2 (`random SEED`). `need` finds the failing K for three values of λM
  just above 2/3.
- `tests/test_burgers_range_seam.py` transcribes the Lean step and the three stages in fractions and finds them equal to what the
  checker computes, on ties, sign changes, faces of equal size, zero data and seeded random states.
- SSP-RK3 above 2/3: exact replays of the whole step find data in [lo, hi] with a value of the new time level outside it, at
  λM = 43/50, 9/10, 19/20, 1, 11/10 and 6/5. They come from a limited search and say nothing about the values in between or below.

## Not claimed

- That λM ≤ 2/3 is necessary for SSP-RK3 as a whole. `stage_iff` and `euler_range_iff` are about one Euler stage.
- TVD.
- Anything about rounding: the arithmetic is exact.
- Other limiters or other fluxes.
- Anything about a program: this is about the scheme as written above.

## Run it again

    python3 -I research/burgers-muscl-range/check.py grid        (also: random 1, random 2, need)
    from lean/:  lake build PhysVerify.BurgersRange
