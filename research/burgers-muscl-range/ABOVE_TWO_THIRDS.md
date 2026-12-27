# SSP-RK2 and SSP-RK3 above λM = 2/3: the two hand proofs

The scheme and the notation of `RESULT.md`. Data in [0, 1] with largest value 1, so ν = λM = λ. The proofs give, for ν above 2/3,
data whose **final** value after one whole step is above 1. Nothing is said about which inner stage leaves the range.

The Lean proofs are in `lean/PhysVerify/BurgersRange.lean`: `rk2_fails` and `rk3_fails` (every ν in (2/3, 1)), the step limits, and
`rk3_range_iff`. RK3 is done in three ranges of ν, one section each. The derivations below are by hand; the Lean proofs follow them
with the changes listed at the end. Where the two differ, the Lean file is the proof. The checker cites the range theorems and the
step limits, not `rk2_fails` and `rk3_fails`; above 2/3 it refutes by an exact replay of the data.

## Data and grid

All cells are 1 except two neighbours, v_R = 1 − e and v_{R+1} = 1 − (1 + t)e, with 0 ≤ t ≤ 1. The grid is periodic, so the data also
step back up, from cell R+1 to cell R+2, where v = 1. Put P = R − 1, the last 1 before the step down, and Q = P − 1. The overshoot is at
P for RK2 (5 or more cells) and at Q for RK3 (7 or more cells).

For a ≥ b ≥ 0, F(a, b) = a²/2 + (a − b)²/4.   (F)

**The rise does no harm.** The flux out of cell R+1 is F(1 − z, 1) = 1/2 − z + z²/4 with z = (1 + t)e; on a line where the data stay
low it would be 1/2 − z + z²/2. If a cell and both its neighbours are 1, one step leaves the cell at 1, whatever the next cells
are (`step_flat`). So the change that the rise makes moves one cell right per stage. With 5 (RK2) or 7 (RK3) cells it does not
reach the overshooting cell from the other side before the last stage. Three facts are used there:

- Stage 1 at the cell after the rise is 1 − ν(z − z²/4) ≤ 1. For RK2 on 5 cells this makes s_{P−1} = 0 in stage 2. For RK3 on 7 cells
  the same role is played by the bound ≤ 1 on the second stage's value there.
- After stage 1 the value at R+2 need **not** be below the value at R+1.
- So in stage 2 of RK3 the slope at R+1 may be 0 or negative. Neither case is a problem.

With these data there is no overshoot on 4 cells (RK2, 14 values of ν tried) or on 5 or 6 cells (RK3, 11 values tried). That is
a test of this one family, not a proof for those grids.

## RK2, 2/3 < ν < 1

- Case A, 2/3 < ν ≤ 4/5: t = 2(1/ν − 1), e = (3ν − 2)/4.
- Case B, 4/5 ≤ ν < 1: t = 0, e = 2(1 − ν).

Let k = 1 − t/2, m = 1 + t/2, d = νk²e²/4.

**Stage 1.** s_P = 0 and s_R = −te. So v_P = 1 − d and v_R = 1 − y with y = (1 − νm)e + νe²L, L = m²/2 + t²/16 − k²/4.
Then y ≥ 2d: in A, νm = 1 and L − k²/2 = (5t − 1)/4 > 0; in B, y − 2d = (1 − ν)e(1 − ν/2) > 0.

**Stage 2.** s_{P−1} = 0, s_P = −d, s_R = −σ with 0 ≤ σ ≤ y − d. Put g = y − σ/2 − 3d/2, which is in [0, y − 3d/2]. By (F)

    E(v)_P − 1 = d(3ν/2 − 1) − ν(17d²/16 + g²/4),

and the final overshoot is half of it. It is positive:

- A: g ≤ y = νe²L with L ≤ 9/8 and 1/2 < k ≤ 3/4. It is enough that e²(17/256 + 81/256) < (3ν − 2)/32. With p = 3ν − 2 ≤ 2/5,
  e² = p²/16 ≤ p/40.
- B: g ≤ (1 − ν)e. Divide by νe²/4: it is enough that 3ν/2 − 1 − (1 − ν)² > 17ν²e²/64. The left side is at least 0.16, the right side
  below 0.043.

## RK3, ν = 2(1 + q²)/3 with 0 < q ≤ 1/16

Any 0 < e ≤ q works. Let t = (1 − 6q − 2q²)/(1 + q²), m = 1 + t/2, k = 1 − t/2. Then 3ν/2 − 1 = q², νm = 1 − 2q,
k = (1 + 6q + 4q²)/(2(1 + q²)), 1/2 < k < 7/10, 0.61 < t < 1 and ν < 0.6693.

**Stage 1.** s_P = 0, s_R = −te, s_{R+1} = 0. With d = νk²e²/4 and L as above: v_Q = 1, v_P = 1 − d, v_R = 1 − y with
y = 2qe + νLe², and v_{R+1} = 1 − w with

    w = (1 + t)e − νte/2 + νe²(t/2 + 5t²/16) − νz²/4.

The last term comes from the rise. It is at most 0.7e², and the bounds have room for it: without it w > 1.4e, and 2y − d ≤ 0.36e is
needed. As L − k²/2 = (5t − 1)/4 > 0, y ≥ 2d; as L ≤ 9/8, y ≤ 2.76qe ≤ 0.18e. So w > 2y − d.

**Stage 2**, a step from v. s_Q = 0, s_P = −d, s_R = −(y − d). Put g = y/2 − d = qe + νe²(5t − 1)/8, so qe ≤ g ≤ 1.34qe.

- E(v)_Q = 1 − νd²/16. The second stage's values are 1 at Q − 1 and 1 − D at Q, D = νd²/64.
- E(v)_P = 1 + dq² − ν(17d²/16 + g²/4). The second stage's value at P is 1 − y₂, 4y₂ = ν(17d²/16 + g²/4) − dq².
- The value at R stays at least 0.7e below 1.

**Bounds.** e²/24 < d ≤ 0.1225νe². 4y₂ ≥ νq²e²(1 − k²)/4 ≥ 0.127νq²e² and 8D < 0.001νq²e², so y₂ ≥ 2D. And y₂ ≤ 0.071q²e².

**Stage 3.** s_{Q−1} = 0, s_Q = −D, s_P = −σ with 0 ≤ σ ≤ y₂ − D. With g₂ = y₂ − σ/2 − 3D/2 in [0, y₂ − 3D/2],

    E(w₂)_Q − 1 = Dq² − ν(17D²/16 + g₂²/4),

and the final overshoot is 2/3 of it. It is positive: Dq² > 2.7·10⁻⁵νe⁴q², while νg₂²/4 ≤ 5.0·10⁻⁶νe⁴q² and 17νD²/16 < 5.4·10⁻⁹νe⁸.

The overshoot is tiny: at q = e = 1/100, that is ν = 2/3 + 1/15000, it is about 1.5·10⁻¹⁷.

## RK3, 2/3 + 1/384 ≤ ν ≤ 17/25

Two equal cells: t = 0, and any 0 < e ≤ 1/50 works. This is the pattern of the last section with k = m = 1, and the three stages are
the same step by step; only the numbers differ. Lean: `rk3_fails_mid`, on the same lemma `rk3_dip`. The bounds below are the ones
Lean checks. Write x = νe ≤ 17/1250 and X = νe².

**Stage 1.** d = X/4, y = (1 − ν)e + X/4, w = e − X/4. As 1 − ν ≥ 8/25, y ≥ 2d; as 2(1 − ν) < 0.662, w ≥ 2y − d.

**Stage 2.** D = νd²/64 = Xx²/1024, and 4y₂ = XT with

    T = 17x²/256 + ((1 − ν)/2 − x/8)²/4 − (3ν/2 − 1)/4.

Here 0.158 ≤ (1 − ν)/2 − x/8 ≤ 1/6 − 1/768 and 1/256 ≤ 3ν/2 − 1 ≤ 1/50, so 1/1000 ≤ T ≤ 6/1000. As x² < 0.0002, y₂ ≥ 2D.

**Stage 3.** As before, with 0 ≤ g₂ ≤ y₂, the overshoot is positive if D(3ν/2 − 1) > ν(17D²/16 + y₂²/4). Divide by Xx²:

    (3ν/2 − 1)/1024 > 17Xνx²/(16·1024²) + T²/64.

The left side is at least 3.8·10⁻⁶. On the right T²/64 ≤ 5.7·10⁻⁷ and the other term is below 2·10⁻¹⁰.

## RK3, 17/25 ≤ ν < 1

A second pattern. Above, u_R stays well below u_P after stage 1. Here the dip is chosen so that after stage 1 the value at R is
at least the value at P. Then both cells have slope 0, and stage 2 takes four times as much from Q. Lean: `rk3_fails_high`, on the
lemma `rk3_dip_low`. The formulas and the bounds below are the ones Lean checks.

Let r = 1 − ν ≤ 8/25 and p = 2ν − 1 ≥ 9/25. Any 0 < a ≤ r/20 works, so a ≤ 2/125. Put

    C = 1 + r²/2 − 3p²/4,   η = νaC,   b = (p − η)a,   e = (a + b)/2,   s = a − b,

and take the data v_R = 1 − e, v_{R+1} = 1 − (e + s), all other cells 1. So a = e + s/2 and b = e − s/2 are the losses at the two
faces of R. As 0 ≤ C ≤ 1, we have 0 ≤ η ≤ 2/125 and 1/3 ≤ p − η ≤ 1, so 0 ≤ s ≤ e, e ≥ 2a/3 and e + s ≤ 2a.

**Stage 1.** v_Q = 1, v_P = 1 − d, v_R = 1 − y with d = νb²/4 and

    y = e − νa + ν(a²/2 + s²/16 − b²/4) = νa²(p²/8 + η(1 + 3p)/8 − 3η²/16).

b is chosen so that the terms of first order in a cancel. Then 0 ≤ y ≤ d: the first since 3η²/16 ≤ η/8, the second since

    d − y = νa²(p²/8 − η(1 + 7p)/8 + 7η²/16),   p²/8 ≥ 0.0162,   η(1 + 7p)/8 ≤ 0.016.

At R+1 the value is 1 − w with a²/4 ≤ w ≤ 1, and d ≤ a²/4, so y ≤ w.

**Stage 2**, a step from v. P is a minimum and R a maximum of its three cells, so s_P = s_R = 0. With W the second stage's values:

- W = 1 at Q − 1, and W_Q = 1 − D with D = νd²/16.
- W_P = 1 − Y with 4Y = (1 − ν)d + νy(2d − y)/4.
- E(v)_R ≤ 1 − y, so W_R ≤ 1 − 3e/4.

**Bounds.** νd ≤ d ≤ a²/4 ≤ r/5000 and d ≤ a/50. As 0 ≤ y(2d − y) ≤ d², rd ≤ 4Y ≤ rd + νd²/4. So Y ≥ 2D, Y ≤ 2rd/7 and
2Y − D ≤ 3e/4.

**Stage 3**, a step from W. s_{Q−1} = 0 and s_Q = −D, since Y − D ≥ D. By 2Y − D ≤ 3e/4 the drop from P to R is at least Y − D, so
s_P = −(Y − D). With g = Y − (Y − D)/2 − 3D/2 = Y/2 − D, which is in [0, rd/7],

    E(W)_Q − 1 = D(3ν/2 − 1) − ν(17D²/16 + g²/4),

and the final overshoot is 2/3 of it. Divide by νd²/16: it is positive if

    3ν/2 − 1 > 17(νd)²/256 + 4r²/49.

The left side is 1/2 − 3r/2 ≥ 1/50, the right side is below 0.0084.

The argument stops at ν = 1: a ≤ r/20 leaves no data there. We claim nothing for a single ν ≥ 1.

## From one ν to the step limit

Take a claimed limit c > 2/3 on an interval lo < hi, and M = max(|lo|, |hi|). It is enough to break the range at one ν in (2/3, c].
Take ν close enough to 2/3 that the least value 1 − (1 + t)e of the data, times M, is in the interval when hi = M. A step
scales, euler λ (Mv) = M · euler (λM) v for M > 0, so the data times M overshoot hi. If |lo| > hi, the mirror image x → −x,
u → −u goes below lo.

This is a statement about a limit. For one given λ with ν = λM in (2/3, 1), the data of the three RK3 sections can be put as close to
1 as we like (`rk3_fails_close`), so times M they fit in [lo, hi] and the same scaling applies. This gives `rk3_range_iff`: for λ ≥ 0
and λM < 1, on 7 or more cells, SSP-RK3 keeps the final value of all data of [lo, hi] in [lo, hi] if and only if λM ≤ 2/3.

## What the Lean proofs do differently

- **No square root.** Over a general ordered field ν = 2(1 + q²)/3 may have no solution q. `rk3_fails_near` asks only for
  q² ≤ 3ν/2 − 1 ≤ (3/2)q², with the same data. `rk3_fails_param` is the case of equality, over any ordered field. `rk3_fails` takes ν
  itself over any Archimedean ordered field, so over ℚ and ℝ; for ν ≤ 2/3 + 1/384 `near_root` finds the q. The other two ranges
  and the step limits need no such assumption.
- **The second cell of the dip.** Lean bounds 1 − v_{R+1} from below by e, with the flux F(1 − z, 1) of the rise in it
  (`step_dip_second`). That is enough for the slope at R in stage 2.
- **For ν ≤ 17/25, stage 3 of RK3 needs nothing about the value at R.** minmod lies between 0 and its first argument, so the slope
  at P is between −(y₂ − D) and 0 whatever that value is. The bound "0.7e below 1", and the estimate of the flux at R + 1/2 behind
  it, are not in the Lean proof. For ν ≥ 17/25 Lean does use W_R ≤ 1 − 3e/4, for the exact slope at P.
- **RK2.** Case A is stated with e: 3ν = 2 + 4e, e ≤ 1/10.
