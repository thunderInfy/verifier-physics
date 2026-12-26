# SSP-RK2 and SSP-RK3 above λM = 2/3: the two hand proofs

The scheme and the notation of `RESULT.md`. Data in [0, 1] with largest value 1, so ν = λM = λ. The proofs give, for ν above 2/3,
data whose **final** value after one whole step is above 1. Nothing is said about which inner stage leaves the range.

The Lean proofs are in `lean/PhysVerify/BurgersRange.lean`: `rk2_fails`, `rk3_fails` and the step limits. They follow the text below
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

## From one ν to the step limit

Take a claimed limit c > 2/3 on an interval lo < hi, and M = max(|lo|, |hi|). It is enough to break the range at one ν in (2/3, c].
Take ν close enough to 2/3 that the least value 1 − (1 + t)e of the data, times M, is in the interval when hi = M. A step
scales, euler λ (Mv) = M · euler (λM) v for M > 0, so the data times M overshoot hi. If |lo| > hi, the mirror image x → −x,
u → −u goes below lo.

This is a statement about a limit. For RK3 it does not say that every single ν in (2/3, 1) fails.

## What the Lean proofs do differently

- **No square root.** Over a general ordered field ν = 2(1 + q²)/3 may have no solution q. `rk3_fails_near` asks only for
  q² ≤ 3ν/2 − 1 ≤ (3/2)q², with the same data. `rk3_fails_param` is the case of equality, over any ordered field. `rk3_fails` takes ν
  itself, 2/3 < ν ≤ 2/3 + 1/384, over any Archimedean ordered field, so over ℚ and ℝ; `near_root` finds the q. The step
  limits need no such assumption.
- **The second cell of the dip.** Lean bounds 1 − v_{R+1} from below by e, with the flux F(1 − z, 1) of the rise in it
  (`step_dip_second`). That is enough for the slope at R in stage 2.
- **Stage 3 of RK3 needs nothing about the value at R.** minmod lies between 0 and its first argument, so the slope at P is between
  −(y₂ − D) and 0 whatever that value is. The bound "0.7e below 1", and the estimate of the flux at R + 1/2 behind it, are not in
  the Lean proof.
- **RK2.** Case A is stated with e: 3ν = 2 + 4e, e ≤ 1/10.
