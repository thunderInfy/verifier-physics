import Mathlib.Algebra.Order.Archimedean.Basic
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import PhysVerify.SSP

/-!
# Burgers, half-minmod faces, Rusanov flux: the largest step limit that keeps the range is `lam * M <= 2/3`

The scheme and the proof are in research/burgers-muscl-range/RESULT.md. `flux` is the one of
research/muscl-hancock/lean/RusanovLimit.lean; the faces are not: here there is no half step in time.
Everything is over any linearly ordered field, Archimedean for `near_root`, `rk3_fails_close`, `rk3_fails` and
`rk3_range_iff`, so the statements hold for exact rationals; tests/test_burgers_range_seam.py compares these definitions with the
checker's step there. `lam = dt/dx`, and `lam >= 0` in every statement on the range.

* `stage_local`: if `lam >= 0` and `lam * M <= 2/3`, the new value is between the least and the greatest of the three cells `i-1, i, i+1`.
* `stage_iff`: for `lam >= 0` and `M > 0`, the five-cell range is kept for all data of size at most `M` iff `lam * M <= 2/3`.
* `euler_range_iff`: for `lam >= 0`, on a periodic grid of at least five cells, one Euler stage keeps `[lo, hi]` (`lo < hi`) for
  all data in it iff `lam * max |lo| |hi| <= 2/3`. The direction `euler_range` needs neither five cells nor `lo < hi`.
* `rk3_range`: on a periodic grid, every stage of SSP-RK3 keeps `[lo, hi]` if `dx > 0`, `dt >= 0` and
  `lam * max |lo| |hi| <= 2/3`.
* `rk2_range`: the same for SSP-RK2.
* `rk2_fails`: on five or more cells, SSP-RK2 with `lam = nu` leaves the range `[0, 1]` for every `2/3 < nu < 1`. This is the case
  `M = 1`; other `M > 0` follow by `rk2Final_scale` with `nu = lam * M`.
* `rk3_fails`: on seven or more cells, SSP-RK3 with `lam = nu` leaves the range `[0, 1]` for every `2/3 < nu < 1`, over an
  Archimedean field. `rk3_fails_close` has the data in `[1-rho, 1]` for any `rho > 0`. Other `M > 0` follow by
  `rk3Final_scale`. `rk3_fails_param` holds over any ordered field, but only for `nu = 2(1+q^2)/3` with `q` in the field; over
  the rationals that leaves out most `nu`.
* `euler_step_limit`, `rk2_step_limit` (five or more cells), `rk3_step_limit` (seven or more cells): `2/3` is the largest step
  LIMIT that keeps the final value in `[lo, hi]` for all data in it, on every interval `lo < hi`.
* `rk3_range_iff`: the same for SSP-RK3 at one given `lam`, seven or more cells, over an Archimedean field: if `lam >= 0` and
  `lam * max |lo| |hi| < 1`, the final value stays in `[lo, hi]` for all data in it iff `lam * max |lo| |hi| <= 2/3`.

Not proved: anything about SSP-RK3 above `2/3` on five or six cells, and that RK2 or RK3 fails at a single `nu >= 1`. The
failures are about the final value; nothing is said about which inner stage leaves the range.
-/

namespace BurgersRange

section Scheme
variable {K : Type*} [Field K] [LinearOrder K]

/-- Zero unless `p` and `q` have the same strict sign; otherwise the one of smaller size. -/
def minmod (p q : K) : K := if p * q ≤ 0 then 0 else if 0 < p then min p q else max p q

/-- `u_i + s_i / 2`, for the cell `u` with left neighbour `ul` and right neighbour `ur`. -/
def rightFace (ul u ur : K) : K := u + minmod (u - ul) (ur - u) / 2

/-- `u_i - s_i / 2`. -/
def leftFace (ul u ur : K) : K := u - minmod (u - ul) (ur - u) / 2

/-- Rusanov (local Lax-Friedrichs) flux of `u_t + (u^2/2)_x = 0`; `a` is the value left of the face, `b` the value right
of it. The wave speed is the larger absolute value of these two face values. -/
def flux (a b : K) : K := (a ^ 2 + b ^ 2) / 4 - max |a| |b| * (b - a) / 2

/-- New value of the middle cell `u` of the five cells `ull, ul, u, ur, urr` after one Euler stage, `lam = dt/dx`. -/
def step (lam ull ul u ur urr : K) : K :=
  u - lam * (flux (rightFace ul u ur) (leftFace u ur urr) - flux (rightFace ull ul u) (leftFace ul u ur))

end Scheme

variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]

/-! ## The limiter -/

theorem minmod_comm (p q : K) : minmod p q = minmod q p := by
  unfold minmod
  rw [mul_comm q p]
  split_ifs with h h1 h2 h2
  · rfl
  · exact min_comm p q
  · exact absurd (mul_nonpos_of_nonneg_of_nonpos h1.le (not_lt.1 h2)) h
  · exact absurd (mul_nonpos_of_nonpos_of_nonneg (not_lt.1 h1) h2.le) h
  · exact max_comm p q

theorem minmod_neg (p q : K) : minmod (-p) (-q) = -minmod p q := by
  unfold minmod
  rw [neg_mul_neg]
  split_ifs with h h1 h2 h2
  · simp
  · linarith
  · exact min_neg_neg p q
  · exact max_neg_neg p q
  · have hp : p = 0 := le_antisymm (not_lt.1 h2) (by linarith [not_lt.1 h1])
    exact absurd (by simp [hp]) h

/-- With a nonnegative first argument, `minmod` is between 0 and it. -/
theorem minmod_left {p : K} (q : K) (hp : 0 ≤ p) : 0 ≤ minmod p q ∧ minmod p q ≤ p := by
  unfold minmod
  split_ifs with h h1
  · exact ⟨le_rfl, hp⟩
  · have hq : 0 < q := by
      by_contra hq
      exact h (mul_nonpos_of_nonneg_of_nonpos hp (not_lt.1 hq))
    exact ⟨le_min hp hq.le, min_le_left _ _⟩
  · have hp0 : p = 0 := le_antisymm (not_lt.1 h1) hp
    exact absurd (by simp [hp0]) h

theorem minmod_right (p : K) {q : K} (hq : 0 ≤ q) : 0 ≤ minmod p q ∧ minmod p q ≤ q := by
  rw [minmod_comm]; exact minmod_left p hq

theorem minmod_left_nonpos {p : K} (q : K) (hp : p ≤ 0) : p ≤ minmod p q ∧ minmod p q ≤ 0 := by
  have h := minmod_left (-q) (neg_nonneg.2 hp)
  rw [minmod_neg] at h
  exact ⟨by linarith [h.2], by linarith [h.1]⟩

theorem minmod_right_nonpos (p : K) {q : K} (hq : q ≤ 0) : q ≤ minmod p q ∧ minmod p q ≤ 0 := by
  rw [minmod_comm]; exact minmod_left_nonpos p hq

omit [IsStrictOrderedRing K] in
theorem minmod_opposite {p q : K} (h : p * q ≤ 0) : minmod p q = 0 := if_pos h

/-! ## Mirror image: `x -> -x`, `u -> -u` -/

theorem flux_mirror (a b : K) : flux (-b) (-a) = flux a b := by
  rw [flux, flux, abs_neg, abs_neg, max_comm]; ring

theorem rightFace_mirror (ul u ur : K) : rightFace (-ur) (-u) (-ul) = -leftFace ul u ur := by
  have e1 : -u - -ur = ur - u := by ring
  have e2 : -ul - -u = u - ul := by ring
  rw [rightFace, leftFace, e1, e2, minmod_comm]; ring

theorem leftFace_mirror (ul u ur : K) : leftFace (-ur) (-u) (-ul) = -rightFace ul u ur := by
  have e1 : -u - -ur = ur - u := by ring
  have e2 : -ul - -u = u - ul := by ring
  rw [rightFace, leftFace, e1, e2, minmod_comm]; ring

theorem step_mirror (lam ull ul u ur urr : K) :
    step lam (-urr) (-ur) (-u) (-ul) (-ull) = -step lam ull ul u ur urr := by
  rw [step, step, rightFace_mirror, rightFace_mirror, leftFace_mirror, leftFace_mirror, flux_mirror, flux_mirror]; ring

/-! ## Two-point lemma -/

/-- `A` of the two-point lemma. -/
def coefA (x y : K) : K := (x + y) / 4 + max |x| |y| / 2

/-- `B` of the two-point lemma. -/
def coefB (x y : K) : K := max |x| |y| / 2 - (x + y) / 4

theorem flux_sub_right (x y : K) : flux x y - y ^ 2 / 2 = (x - y) * coefA x y := by
  rw [flux, coefA]; ring

theorem sub_flux_left (x y : K) : x ^ 2 / 2 - flux x y = (y - x) * coefB x y := by
  rw [flux, coefB]; ring

theorem coefA_bounds {x y M : K} (hx : |x| ≤ M) (hy : |y| ≤ M) : 0 ≤ coefA x y ∧ coefA x y ≤ M := by
  have h1 := le_max_left |x| |y|
  have h2 := le_max_right |x| |y|
  have h3 := max_le hx hy
  unfold coefA
  constructor
  · linarith [neg_abs_le x, neg_abs_le y, abs_nonneg x]
  · linarith [le_abs_self x, le_abs_self y, abs_nonneg x]

theorem coefB_bounds {x y M : K} (hx : |x| ≤ M) (hy : |y| ≤ M) : 0 ≤ coefB x y ∧ coefB x y ≤ M := by
  have h1 := le_max_left |x| |y|
  have h2 := le_max_right |x| |y|
  have h3 := max_le hx hy
  unfold coefB
  constructor
  · linarith [le_abs_self x, le_abs_self y, abs_nonneg x]
  · linarith [neg_abs_le x, neg_abs_le y, abs_nonneg x]

/-- `P` of the proof: the fluxes at the two faces with the same right value `y`. -/
theorem P_eq (a a' y : K) : flux a y - flux a' y = (a - y) * coefA a y + (y - a') * coefA a' y := by
  linear_combination flux_sub_right a y - flux_sub_right a' y

/-- `N` of the proof: the fluxes at the two faces with the same left value `x`. -/
theorem N_eq (x b b' : K) : flux x b' - flux x b = (x - b') * coefB x b' + (b - x) * coefB x b := by
  linear_combination sub_flux_left x b - sub_flux_left x b'

theorem mul_bounds {d A M : K} (hd : 0 ≤ d) (hA : 0 ≤ A ∧ A ≤ M) : 0 ≤ d * A ∧ d * A ≤ M * d :=
  ⟨mul_nonneg hd hA.1, by rw [mul_comm M]; exact mul_le_mul_of_nonneg_left hA.2 hd⟩

/-- Where `lam * M <= 2/3` is used. -/
theorem scaled {lam M X e d : K} (hl : 0 ≤ lam) (hM : 0 ≤ M) (h : lam * M ≤ 2 / 3) (hd : 0 ≤ d)
    (he : e ≤ 3 / 2 * d) (hX : X ≤ M * e) : lam * X ≤ d := by
  have h1 := mul_le_mul_of_nonneg_left (hX.trans (mul_le_mul_of_nonneg_left he hM)) hl
  have h2 := mul_le_mul_of_nonneg_right h hd
  linarith

/-! ## Face values are no larger than the cells -/

theorem abs_le_of_between {x y t M : K} (hx : |x| ≤ M) (hy : |y| ≤ M) (h1 : min x y ≤ t) (h2 : t ≤ max x y) : |t| ≤ M := by
  rw [abs_le] at *
  exact ⟨(le_min hx.1 hy.1).trans h1, h2.trans (max_le hx.2 hy.2)⟩

theorem rightFace_abs {ul u ur M : K} (hu : |u| ≤ M) (hr : |ur| ≤ M) : |rightFace ul u ur| ≤ M := by
  refine abs_le_of_between hu hr ?_ ?_ <;> unfold rightFace <;> rcases le_total u ur with h | h
  · rw [min_eq_left h]; linarith [minmod_right (u - ul) (sub_nonneg.2 h)]
  · rw [min_eq_right h]; linarith [minmod_right_nonpos (u - ul) (sub_nonpos.2 h)]
  · rw [max_eq_right h]; linarith [minmod_right (u - ul) (sub_nonneg.2 h)]
  · rw [max_eq_left h]; linarith [minmod_right_nonpos (u - ul) (sub_nonpos.2 h)]

theorem leftFace_abs {ul u ur M : K} (hl : |ul| ≤ M) (hu : |u| ≤ M) : |leftFace ul u ur| ≤ M := by
  have h := rightFace_abs (M := M) (ul := -ur) (u := -u) (ur := -ul) (by rwa [abs_neg]) (by rwa [abs_neg])
  rwa [rightFace_mirror, abs_neg] at h

/-! ## The three kinds of cell -/

/-- Monotone cell, increasing. -/
theorem increasing_cell {lam M ull ul u ur urr : K} (hl : 0 ≤ lam) (h : lam * M ≤ 2 / 3)
    (h1 : |ul| ≤ M) (h2 : |u| ≤ M) (h3 : |ur| ≤ M) (hd : ul ≤ u) (hd' : u ≤ ur) :
    ul ≤ step lam ull ul u ur urr ∧ step lam ull ul u ur urr ≤ ur := by
  have hM : 0 ≤ M := (abs_nonneg u).trans h2
  have ha := rightFace_abs (ul := ul) h2 h3
  have hb := leftFace_abs (ur := urr) h2 h3
  have ha' := rightFace_abs (ul := ull) h1 h2
  have hb' := leftFace_abs (ur := ur) h1 h2
  have s1 := minmod_right (ul - ull) (sub_nonneg.2 hd)
  have s2 := minmod_left (ur - u) (sub_nonneg.2 hd)
  have s2' := minmod_right (u - ul) (sub_nonneg.2 hd')
  have s3 := minmod_left (urr - ur) (sub_nonneg.2 hd')
  have ea : rightFace ul u ur = u + minmod (u - ul) (ur - u) / 2 := rfl
  have eb : leftFace u ur urr = ur - minmod (ur - u) (urr - ur) / 2 := rfl
  have ea' : rightFace ull ul u = ul + minmod (ul - ull) (u - ul) / 2 := rfl
  have eb' : leftFace ul u ur = u - minmod (u - ul) (ur - u) / 2 := rfl
  unfold step
  generalize rightFace ul u ur = a at *
  generalize leftFace u ur urr = b at *
  generalize rightFace ull ul u = a' at *
  generalize leftFace ul u ur = b' at *
  -- the order a' <= b' <= a <= b
  have o1 : 0 ≤ b' - a' := by linarith
  have o2 : 0 ≤ a - b' := by linarith
  have o3 : 0 ≤ b - a := by linarith
  have p1 := mul_bounds o2 (coefA_bounds ha hb')
  have p2 := mul_bounds o1 (coefA_bounds ha' hb')
  have n1 := mul_bounds o2 (coefB_bounds ha hb')
  have n2 := mul_bounds o3 (coefB_bounds ha hb)
  have hP := P_eq a a' b'
  have hN := N_eq a b b'
  have P0 := mul_nonneg hl (by linarith : 0 ≤ flux a b' - flux a' b')
  have N0 := mul_nonneg hl (by linarith : 0 ≤ flux a b' - flux a b)
  have P1 : lam * (flux a b' - flux a' b') ≤ u - ul :=
    scaled (e := a - a') hl hM h (sub_nonneg.2 hd) (by linarith) (by linarith)
  have N1 : lam * (flux a b' - flux a b) ≤ ur - u :=
    scaled (e := b - b') hl hM h (sub_nonneg.2 hd') (by linarith) (by linarith)
  constructor <;> linarith

/-- Monotone cell, decreasing: the same with the order turned round. (The mirror image maps a decreasing cell to a
decreasing one, so it does not give this case.) -/
theorem decreasing_cell {lam M ull ul u ur urr : K} (hl : 0 ≤ lam) (h : lam * M ≤ 2 / 3)
    (h1 : |ul| ≤ M) (h2 : |u| ≤ M) (h3 : |ur| ≤ M) (hd : u ≤ ul) (hd' : ur ≤ u) :
    ur ≤ step lam ull ul u ur urr ∧ step lam ull ul u ur urr ≤ ul := by
  have hM : 0 ≤ M := (abs_nonneg u).trans h2
  have ha := rightFace_abs (ul := ul) h2 h3
  have hb := leftFace_abs (ur := urr) h2 h3
  have ha' := rightFace_abs (ul := ull) h1 h2
  have hb' := leftFace_abs (ur := ur) h1 h2
  have s1 := minmod_right_nonpos (ul - ull) (sub_nonpos.2 hd)
  have s2 := minmod_left_nonpos (ur - u) (sub_nonpos.2 hd)
  have s2' := minmod_right_nonpos (u - ul) (sub_nonpos.2 hd')
  have s3 := minmod_left_nonpos (urr - ur) (sub_nonpos.2 hd')
  have ea : rightFace ul u ur = u + minmod (u - ul) (ur - u) / 2 := rfl
  have eb : leftFace u ur urr = ur - minmod (ur - u) (urr - ur) / 2 := rfl
  have ea' : rightFace ull ul u = ul + minmod (ul - ull) (u - ul) / 2 := rfl
  have eb' : leftFace ul u ur = u - minmod (u - ul) (ur - u) / 2 := rfl
  unfold step
  generalize rightFace ul u ur = a at *
  generalize leftFace u ur urr = b at *
  generalize rightFace ull ul u = a' at *
  generalize leftFace ul u ur = b' at *
  -- the order b <= a <= b' <= a'
  have o1 : 0 ≤ a' - b' := by linarith
  have o2 : 0 ≤ b' - a := by linarith
  have o3 : 0 ≤ a - b := by linarith
  have p1 := mul_bounds o2 (coefA_bounds ha hb')
  have p2 := mul_bounds o1 (coefA_bounds ha' hb')
  have n1 := mul_bounds o2 (coefB_bounds ha hb')
  have n2 := mul_bounds o3 (coefB_bounds ha hb)
  have hP := P_eq a a' b'
  have hN := N_eq a b b'
  have P0 := mul_nonneg hl (by linarith : 0 ≤ -(flux a b' - flux a' b'))
  have N0 := mul_nonneg hl (by linarith : 0 ≤ -(flux a b' - flux a b))
  have P1 : lam * -(flux a b' - flux a' b') ≤ ul - u :=
    scaled (e := a' - a) hl hM h (sub_nonneg.2 hd) (by linarith) (by linarith)
  have N1 : lam * -(flux a b' - flux a b) ≤ u - ur :=
    scaled (e := b' - b) hl hM h (sub_nonneg.2 hd') (by linarith) (by linarith)
  constructor <;> linarith

/-- Extremum cell: `u` is at least both neighbours. -/
theorem max_cell {lam M ull ul u ur urr : K} (hl : 0 ≤ lam) (h : lam * M ≤ 2 / 3)
    (h1 : |ul| ≤ M) (h2 : |u| ≤ M) (h3 : |ur| ≤ M) (hd : ul ≤ u) (hd' : ur ≤ u) :
    min ul ur ≤ step lam ull ul u ur urr ∧ step lam ull ul u ur urr ≤ u := by
  have hM : 0 ≤ M := (abs_nonneg u).trans h2
  have hs : minmod (u - ul) (ur - u) = 0 :=
    minmod_opposite (mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.2 hd) (sub_nonpos.2 hd'))
  have ea : rightFace ul u ur = u := by rw [rightFace, hs]; ring
  have eb' : leftFace ul u ur = u := by rw [leftFace, hs]; ring
  have hb := leftFace_abs (ur := urr) h2 h3
  have ha' := rightFace_abs (ul := ull) h1 h2
  have s1 := minmod_right (ul - ull) (sub_nonneg.2 hd)
  have s3 := minmod_left_nonpos (urr - ur) (sub_nonpos.2 hd')
  have eb : leftFace u ur urr = ur - minmod (ur - u) (urr - ur) / 2 := rfl
  have ea' : rightFace ull ul u = ul + minmod (ul - ull) (u - ul) / 2 := rfl
  unfold step
  rw [ea, eb']
  generalize leftFace u ur urr = b at *
  generalize rightFace ull ul u = a' at *
  have m1 := min_le_left ul ur
  have m2 := min_le_right ul ur
  have hR : 0 ≤ u - min ul ur := by linarith
  have cA := coefA_bounds ha' h2
  have cB := coefB_bounds h2 hb
  -- A + B <= 3M/2
  have hAB : coefA a' u + coefB u b ≤ 3 / 2 * M := by
    have e1 := max_le ha' h2
    have e2 := max_le h2 hb
    unfold coefA coefB
    linarith [(abs_le.1 ha').2, (abs_le.1 hb).1]
  have q1 := mul_nonneg (by linarith : 0 ≤ u - a') cA.1
  have q2 := mul_nonneg (by linarith : 0 ≤ u - b) cB.1
  have r1 := mul_le_mul_of_nonneg_right (by linarith : u - a' ≤ u - min ul ur) cA.1
  have r2 := mul_le_mul_of_nonneg_right (by linarith : u - b ≤ u - min ul ur) cB.1
  have r3 := mul_le_mul_of_nonneg_left hAB hR
  have hF1 := flux_sub_right a' u
  have hF2 := sub_flux_left u b
  have X0 := mul_nonneg hl (by linarith : 0 ≤ flux u b - flux a' u)
  have X1 : lam * (flux u b - flux a' u) ≤ u - min ul ur :=
    scaled (e := 3 / 2 * (u - min ul ur)) hl hM h hR le_rfl (by linarith)
  constructor <;> linarith

/-! ## Statement 1 -/

/-- One Euler stage with `lam >= 0` and `lam * M <= 2/3`: the new value is within the range of the three cells `i-1, i, i+1`. -/
theorem stage_local {lam M ull ul u ur urr : K} (_hM : 0 ≤ M) (_h0 : |ull| ≤ M) (h1 : |ul| ≤ M) (h2 : |u| ≤ M)
    (h3 : |ur| ≤ M) (_h4 : |urr| ≤ M) (hl : 0 ≤ lam) (h : lam * M ≤ 2 / 3) :
    min ul (min u ur) ≤ step lam ull ul u ur urr ∧ step lam ull ul u ur urr ≤ max ul (max u ur) := by
  have l1 := min_le_left ul (min u ur)
  have l2 := (min_le_right ul (min u ur)).trans (min_le_left u ur)
  have l3 := (min_le_right ul (min u ur)).trans (min_le_right u ur)
  have g1 := le_max_left ul (max u ur)
  have g2 := (le_max_left u ur).trans (le_max_right ul (max u ur))
  have g3 := (le_max_right u ur).trans (le_max_right ul (max u ur))
  rcases le_total ul u with a | a <;> rcases le_total u ur with b | b
  · have := increasing_cell (ull := ull) (urr := urr) hl h h1 h2 h3 a b
    exact ⟨l1.trans this.1, this.2.trans g3⟩
  · have := max_cell (ull := ull) (urr := urr) hl h h1 h2 h3 a b
    exact ⟨(le_min l1 l3).trans this.1, this.2.trans g2⟩
  · have := max_cell (ull := -urr) (ul := -ur) (u := -u) (ur := -ul) (urr := -ull) hl h
      (by rwa [abs_neg]) (by rwa [abs_neg]) (by rwa [abs_neg]) (neg_le_neg b) (neg_le_neg a)
    rw [step_mirror] at this
    have k : -max ul (max u ur) ≤ min (-ur) (-ul) := le_min (neg_le_neg g3) (neg_le_neg g1)
    exact ⟨by linarith [this.2], by linarith [this.1]⟩
  · have := decreasing_cell (ull := ull) (urr := urr) hl h h1 h2 h3 a b
    exact ⟨l3.trans this.1, this.2.trans g1⟩

/-! ## Statement 2 -/

/-- The failing data `K, K, K+1, K+2, K+2` times `e = M / (K+2)`: the new value of the third cell. -/
theorem step_failing {lam M e : K} (he : 0 < e) (hM : 2 * e ≤ M) :
    step lam (M - 2 * e) (M - 2 * e) (M - e) M M = M - e - lam * (e * (3 / 2 * M - 15 / 8 * e)) := by
  have s1 : minmod (M - 2 * e - (M - 2 * e)) (M - e - (M - 2 * e)) = 0 := minmod_opposite (by simp)
  have s2 : minmod (M - e - (M - 2 * e)) (M - (M - e)) = e := by
    have e1 : M - e - (M - 2 * e) = e := by ring
    have e2 : M - (M - e) = e := by ring
    rw [e1, e2, minmod, if_neg (not_le.2 (mul_pos he he)), if_pos he, min_self]
  have s3 : minmod (M - (M - e)) (M - M) = 0 := minmod_opposite (by simp)
  have a1 : |M - e + e / 2| = M - e + e / 2 := abs_of_nonneg (by linarith)
  have a2 : |M - 0 / 2| = M := by rw [zero_div, sub_zero]; exact abs_of_nonneg (by linarith)
  have a3 : |M - 2 * e + 0 / 2| = M - 2 * e := by rw [zero_div, add_zero]; exact abs_of_nonneg (by linarith)
  have a4 : |M - e - e / 2| = M - e - e / 2 := abs_of_nonneg (by linarith)
  rw [step, rightFace, rightFace, leftFace, leftFace, s1, s2, s3, flux, flux, a1, a2, a3, a4,
    max_eq_right (by linarith : M - e + e / 2 ≤ M), max_eq_right (by linarith : M - 2 * e ≤ M - e - e / 2)]
  ring

/-- For `lam >= 0` and `M > 0`, one Euler stage keeps the range of the five cells, for all data of size at most `M`, exactly
when `lam * M <= 2/3`. -/
theorem stage_iff {lam M : K} (hl : 0 ≤ lam) (hM : 0 < M) :
    (∀ ull ul u ur urr : K, |ull| ≤ M → |ul| ≤ M → |u| ≤ M → |ur| ≤ M → |urr| ≤ M →
      min ull (min ul (min u (min ur urr))) ≤ step lam ull ul u ur urr ∧
      step lam ull ul u ur urr ≤ max ull (max ul (max u (max ur urr)))) ↔ lam * M ≤ 2 / 3 := by
  constructor
  · intro hs
    by_contra hc
    rw [not_le] at hc
    have hl0 : 0 < lam := by
      rcases hl.eq_or_lt with h0 | h0
      · rw [← h0, zero_mul] at hc; linarith
      · exact h0
    -- `d` is the excess over the limit; `e` is chosen so that `lam (3M/2 - 15e/8) = 1 + d/2`
    obtain ⟨d, hd⟩ : ∃ d, d = 3 / 2 * (lam * M) - 1 := ⟨_, rfl⟩
    obtain ⟨e, he⟩ : ∃ e, e = 4 * d / (15 * lam) := ⟨_, rfl⟩
    have hd0 : 0 < d := by linarith
    have he0 : 0 < e := by rw [he]; positivity
    have hle : lam * e = 4 / 15 * d := by rw [he]; field_simp
    have heM : 2 * e ≤ M := by
      refine le_of_mul_le_mul_left ?_ hl0
      linarith
    have hv := (hs (M - 2 * e) (M - 2 * e) (M - e) M M (abs_le.2 ⟨by linarith, by linarith⟩)
      (abs_le.2 ⟨by linarith, by linarith⟩) (abs_le.2 ⟨by linarith, by linarith⟩)
      (abs_of_pos hM).le (abs_of_pos hM).le).1
    have hmin : M - 2 * e ≤ min (M - 2 * e) (min (M - 2 * e) (min (M - e) (min M M))) :=
      le_min le_rfl (le_min le_rfl (le_min (by linarith) (le_min (by linarith) (by linarith))))
    rw [step_failing he0 heM] at hv
    have hv' := hmin.trans hv
    have key : lam * (e * (3 / 2 * M - 15 / 8 * e)) = e + e * (d / 2) := by
      linear_combination (-(15 / 8) * e) * hle - e * hd
    rw [key] at hv'
    linarith [mul_pos he0 hd0]
  · intro h ull ul u ur urr h0 h1 h2 h3 h4
    have hs := stage_local hM.le h0 h1 h2 h3 h4 hl h
    constructor
    · refine le_trans ?_ hs.1
      refine (min_le_right _ _).trans (min_le_min_left _ (min_le_min_left _ (min_le_left _ _)))
    · refine hs.2.trans ?_
      exact (max_le_max_left _ (max_le_max_left _ (le_max_left _ _))).trans (le_max_right _ _)

/-! ## Statement 3: SSP-RK3 on a periodic grid

The grid is `ZMod N`: `N` cells, indices modulo `N` (`N = 0` reads as the grid of all integers and is not excluded). -/

section Grid
variable {N : ℕ}

/-- One Euler stage on the whole grid. -/
def euler (lam : K) (v : ZMod N → K) : ZMod N → K := fun j =>
  step lam (v (j - 2)) (v (j - 1)) (v j) (v (j + 1)) (v (j + 2))

/-- The right-hand side `-(F_{j+1/2} - F_{j-1/2}) / dx` of the semi-discrete scheme. -/
def rhs (dx : K) (v : ZMod N → K) : ZMod N → K := fun j =>
  -(flux (rightFace (v (j - 1)) (v j) (v (j + 1))) (leftFace (v j) (v (j + 1)) (v (j + 2)))
    - flux (rightFace (v (j - 2)) (v (j - 1)) (v j)) (leftFace (v (j - 1)) (v j) (v (j + 1)))) / dx

omit [IsStrictOrderedRing K] in
theorem euler_eq (dx t : K) (v : ZMod N → K) (j : ZMod N) : v j + t * rhs dx v j = euler (t / dx) v j := by
  rw [euler, rhs, step]; ring

theorem euler_range {lam lo hi : K} (hl : 0 ≤ lam) (h : lam * max |lo| |hi| ≤ 2 / 3) {v : ZMod N → K}
    (hv : ∀ j, lo ≤ v j ∧ v j ≤ hi) (j : ZMod N) : lo ≤ euler lam v j ∧ euler lam v j ≤ hi := by
  have hb : ∀ k, |v k| ≤ max |lo| |hi| := fun k => abs_le_max_abs_abs (hv k).1 (hv k).2
  have hs := stage_local ((abs_nonneg lo).trans (le_max_left _ _)) (hb (j - 2)) (hb (j - 1)) (hb j) (hb (j + 1))
    (hb (j + 2)) hl h
  exact ⟨(le_min (hv _).1 (le_min (hv _).1 (hv _).1)).trans hs.1, hs.2.trans (max_le (hv _).2 (max_le (hv _).2 (hv _).2))⟩

/-! ### The bound is needed, for every interval with `lo < hi` -/

/-- Reversing the grid and the sign of the data reverses the new values in the same way. -/
theorem euler_mirror (lam : K) (v : ZMod N → K) (j : ZMod N) :
    euler lam (fun k => -v (-k)) j = -euler lam v (-j) := by
  have e1 : -(j - 2) = -j + 2 := by ring
  have e2 : -(j - 1) = -j + 1 := by ring
  have e3 : -(j + 1) = -j - 1 := by ring
  have e4 : -(j + 2) = -j - 2 := by ring
  simp only [euler, e1, e2, e3, e4, step_mirror]

/-- Decreasing data `M, M, M-e, M-2e, M-2e`: the new value of the third cell. -/
theorem step_failing_above {lam M e : K} (he : 0 < e) (hM : 2 * e ≤ M) :
    step lam M M (M - e) (M - 2 * e) (M - 2 * e) = M - e + lam * (e * (3 / 2 * M - 9 / 8 * e)) := by
  have s1 : minmod (M - M) (M - e - M) = 0 := minmod_opposite (by simp)
  have s2 : minmod (M - e - M) (M - 2 * e - (M - e)) = -e := by
    have e1 : M - e - M = -e := by ring
    have e2 : M - 2 * e - (M - e) = -e := by ring
    rw [e1, e2, minmod_neg, minmod, if_neg (not_le.2 (mul_pos he he)), if_pos he, min_self]
  have s3 : minmod (M - 2 * e - (M - e)) (M - 2 * e - (M - 2 * e)) = 0 := minmod_opposite (by simp)
  have a1 : |M - e + -e / 2| = M - e + -e / 2 := abs_of_nonneg (by linarith)
  have a2 : |M - 2 * e - 0 / 2| = M - 2 * e := by rw [zero_div, sub_zero]; exact abs_of_nonneg (by linarith)
  have a3 : |M + 0 / 2| = M := by rw [zero_div, add_zero]; exact abs_of_nonneg (by linarith)
  have a4 : |M - e - -e / 2| = M - e - -e / 2 := abs_of_nonneg (by linarith)
  rw [step, rightFace, rightFace, leftFace, leftFace, s1, s2, s3, flux, flux, a1, a2, a3, a4,
    max_eq_left (by linarith : M - 2 * e ≤ M - e + -e / 2), max_eq_left (by linarith : M - e - -e / 2 ≤ M)]
  ring

/-- The numbers `0, 1, 2, 3, 4` are different cells of a grid of at least five cells. -/
theorem cells_differ (hN : 5 ≤ N) {a b : ℕ} (ha : a < 5) (hb : b < 5) (h : (a : ZMod N) = (b : ZMod N)) : a = b := by
  have := congrArg ZMod.val h
  rwa [ZMod.val_natCast_of_lt (by omega), ZMod.val_natCast_of_lt (by omega)] at this

/-- The half of the bound at `hi` (`max |lo| |hi| = hi` when `|lo| <= hi`). The data are `hi, hi, hi-e, hi-2e, hi-2e, ..., hi-2e`; above the bound
the third cell goes above `hi`. -/
theorem euler_range_needs {lam lo hi : K} (hN : 5 ≤ N) (hlt : lo < hi) (hl : 0 ≤ lam)
    (hs : ∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) → ∀ j, lo ≤ euler lam v j ∧ euler lam v j ≤ hi) :
    lam * hi ≤ 2 / 3 := by
  by_contra hc
  rw [not_le] at hc
  have hl0 : 0 < lam := by
    rcases hl.eq_or_lt with h0 | h0
    · rw [← h0, zero_mul] at hc; linarith
    · exact h0
  obtain ⟨d, hd⟩ : ∃ d, d = 3 / 2 * (lam * hi) - 1 := ⟨_, rfl⟩
  have hd0 : 0 < d := by linarith
  obtain ⟨e, he⟩ : ∃ e, e = min (4 * d / (15 * lam)) ((hi - lo) / 2) := ⟨_, rfl⟩
  have he0 : 0 < e := by rw [he]; exact lt_min (by positivity) (by linarith)
  have hlo : 2 * e ≤ hi - lo := by linarith [he.le.trans (min_le_right _ _)]
  have hle : lam * e ≤ 4 / 15 * d := by
    have h1 := mul_le_mul_of_nonneg_left (he.le.trans (min_le_left _ _)) hl
    have h2 : lam * (4 * d / (15 * lam)) = 4 / 15 * d := by field_simp
    exact h1.trans h2.le
  have heM : 2 * e ≤ hi := by
    refine le_of_mul_le_mul_left ?_ hl0
    linarith
  let v : ZMod N → K := fun j => if j = 0 ∨ j = 1 then hi else if j = 2 then hi - e else hi - 2 * e
  have hv : ∀ j, lo ≤ v j ∧ v j ≤ hi := by
    intro j
    simp only [v]
    split_ifs <;> constructor <;> linarith
  have n20 : (2 : ZMod N) ≠ 0 := fun h => by
    have := cells_differ hN (a := 2) (b := 0) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n21 : (2 : ZMod N) ≠ 1 := fun h => by
    have := cells_differ hN (a := 2) (b := 1) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n30 : (3 : ZMod N) ≠ 0 := fun h => by
    have := cells_differ hN (a := 3) (b := 0) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n31 : (3 : ZMod N) ≠ 1 := fun h => by
    have := cells_differ hN (a := 3) (b := 1) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n32 : (3 : ZMod N) ≠ 2 := fun h => by
    have := cells_differ hN (a := 3) (b := 2) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n40 : (4 : ZMod N) ≠ 0 := fun h => by
    have := cells_differ hN (a := 4) (b := 0) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n41 : (4 : ZMod N) ≠ 1 := fun h => by
    have := cells_differ hN (a := 4) (b := 1) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have n42 : (4 : ZMod N) ≠ 2 := fun h => by
    have := cells_differ hN (a := 4) (b := 2) (by omega) (by omega) (by exact_mod_cast h)
    omega
  have c0 : v (2 - 2) = hi := by simp [v]
  have c1 : v (2 - 1) = hi := by
    have : (2 : ZMod N) - 1 = 1 := by ring
    simp [v, this]
  have c2 : v 2 = hi - e := by simp [v, n20, n21]
  have c3 : v (2 + 1) = hi - 2 * e := by
    have : (2 : ZMod N) + 1 = 3 := by ring
    simp [v, this, n30, n31, n32]
  have c4 : v (2 + 2) = hi - 2 * e := by
    have : (2 : ZMod N) + 2 = 4 := by ring
    simp [v, this, n40, n41, n42]
  have key := (hs v hv 2).2
  rw [euler, c0, c1, c2, c3, c4, step_failing_above he0 heM] at key
  have k1 : e * (lam * e) ≤ e * (4 / 15 * d) := mul_le_mul_of_nonneg_left hle he0.le
  have k2 : lam * (e * (3 / 2 * hi - 9 / 8 * e)) = e + e * d - 9 / 8 * (e * (lam * e)) := by
    linear_combination -e * hd
  rw [k2] at key
  linarith [mul_pos he0 hd0]

/-- For `lam >= 0`, one Euler stage on a periodic grid of at least five cells keeps `[lo, hi]`, `lo < hi`, for all data in `[lo, hi]`,
exactly when `lam * max |lo| |hi| <= 2/3`. -/
theorem euler_range_iff {lam lo hi : K} (hN : 5 ≤ N) (hlt : lo < hi) (hl : 0 ≤ lam) :
    (∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) → ∀ j, lo ≤ euler lam v j ∧ euler lam v j ≤ hi)
      ↔ lam * max |lo| |hi| ≤ 2 / 3 := by
  refine ⟨fun hs => ?_, fun h v hv j => euler_range hl h hv j⟩
  rcases le_total (-lo) hi with hc | hc
  · have h1 : |lo| ≤ hi := abs_le.2 ⟨by linarith, hlt.le⟩
    rw [abs_of_nonneg ((abs_nonneg lo).trans h1), max_eq_right h1]
    exact euler_range_needs hN hlt hl hs
  · have h1 : |hi| ≤ -lo := abs_le.2 ⟨by linarith, hc⟩
    have h2 : |lo| = -lo := abs_of_nonpos (by linarith [(abs_nonneg hi).trans h1])
    rw [h2, max_eq_left h1]
    refine euler_range_needs (lo := -hi) hN (by linarith) hl (fun v hv j => ?_)
    have k := hs (fun i => -v (-i)) (fun i => ⟨by linarith [(hv (-i)).2], by linarith [(hv (-i)).1]⟩) (-j)
    rw [euler_mirror, neg_neg] at k
    exact ⟨by linarith [k.2], by linarith [k.1]⟩

/-- Every stage of SSP-RK3 (`ssprk33` of PhysVerify/SSP.lean; stage 3 is the new time level) keeps `[lo, hi]` when
`dx > 0`, `dt >= 0` and `dt/dx * max |lo| |hi| <= 2/3`. -/
theorem rk3_range {dx dt lo hi : K} (hdx : 0 < dx) (hdt : 0 ≤ dt) (h : dt / dx * max |lo| |hi| ≤ 2 / 3)
    {u : ℕ → ZMod N → K} (hu : (PhysVerify.SSP.ssprk33 : PhysVerify.SSP.ShuOsher K).Stages (rhs dx) dt u)
    (h0 : ∀ j, lo ≤ u 0 j ∧ u 0 j ≤ hi) : ∀ i ≤ 3, ∀ j, lo ≤ u i j ∧ u i j ≤ hi := by
  refine PhysVerify.SSP.ssp_bounds (τ := dt) (c := 1) hdt lo hi (fun v hv t ht0 ht j => ?_)
    PhysVerify.SSP.ssprk33_admissible PhysVerify.SSP.ssprk33_ratio hdt (by rw [one_mul]) hu h0
  rw [euler_eq]
  refine euler_range (div_nonneg ht0 hdx.le) (le_trans ?_ h) hv j
  exact mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right ht hdx.le) ((abs_nonneg lo).trans (le_max_left _ _))

/-- The same with the three stages written out, `lam = dt/dx`. -/
theorem rk3_range_written {lam lo hi : K} (hl : 0 ≤ lam) (h : lam * max |lo| |hi| ≤ 2 / 3) {v u1 u2 u3 : ZMod N → K}
    (hv : ∀ j, lo ≤ v j ∧ v j ≤ hi) (e1 : ∀ j, u1 j = euler lam v j)
    (e2 : ∀ j, u2 j = 3 / 4 * v j + 1 / 4 * euler lam u1 j) (e3 : ∀ j, u3 j = 1 / 3 * v j + 2 / 3 * euler lam u2 j) :
    ∀ j, (lo ≤ u1 j ∧ u1 j ≤ hi) ∧ (lo ≤ u2 j ∧ u2 j ≤ hi) ∧ (lo ≤ u3 j ∧ u3 j ≤ hi) := by
  let u : ℕ → ZMod N → K := fun i => match i with
    | 0 => v | 1 => u1 | 2 => u2 | _ => u3
  have hE : ∀ (w : ZMod N → K) j, euler lam w j = w j + lam * rhs 1 w j := fun w j => by rw [euler_eq, div_one]
  have hu : (PhysVerify.SSP.ssprk33 : PhysVerify.SSP.ShuOsher K).Stages (rhs 1) lam u := by
    intro i hi0 hi
    change i ≤ 3 at hi
    interval_cases i <;> funext j <;> simp [u, PhysVerify.SSP.ssprk33, Finset.sum_range_succ, e1, e2, e3, hE] <;> ring
  have k := rk3_range (u := u) one_pos hl (by rwa [div_one]) hu hv
  exact fun j => ⟨k 1 (by norm_num) j, k 2 (by norm_num) j, k 3 le_rfl j⟩

end Grid

/-! ## Statement 4: the final value of SSP-RK2 and SSP-RK3 above `2/3`

The failures above `2/3` are about the value after the whole step; the lemmas on single stages lead to it. The statements up
to `2/3` are for all data in the range. The failing data are one dip of two cells in the constant 1. On a periodic grid they
step down and also step back up. `step_flat` and `step_flat_le` are facts about one stencil only: a cell in the middle of
three cells equal to 1 keeps its value, and the first of three cells equal to 1 does not go above 1 when its left neighbour is
at most 1. The proofs for the dip use them, stage by stage, to show that the rise does not reach the cell looked at. The hand
proofs are in research/burgers-muscl-range/. -/

theorem minmod_down {p q : K} (hp : 0 ≤ p) (h : p ≤ q) : minmod (-p) (-q) = -p := by
  rcases hp.eq_or_lt with h0 | h0
  · rw [← h0]; exact (minmod_opposite (by simp)).trans (by simp)
  · rw [minmod_neg, minmod, if_neg (not_le.2 (mul_pos h0 (h0.trans_le h))), if_pos h0, min_eq_left h]

theorem flux_down {a b : K} (hb : 0 ≤ b) (h : b ≤ a) : flux a b = a ^ 2 / 2 + (a - b) ^ 2 / 4 := by
  rw [flux, abs_of_nonneg (hb.trans h), abs_of_nonneg hb, max_eq_left h]; ring

theorem flux_one_one : flux (1 : K) 1 = 1 / 2 := by
  rw [flux_down zero_le_one le_rfl]; ring

theorem rightFace_flat (a : K) : rightFace a 1 1 = 1 := by
  rw [rightFace, minmod_opposite (by simp)]; ring

theorem rightFace_flat' (b : K) : rightFace 1 1 b = 1 := by
  rw [rightFace, minmod_opposite (by simp)]; ring

theorem leftFace_flat (a : K) : leftFace a 1 1 = 1 := by
  rw [leftFace, minmod_opposite (by simp)]; ring

theorem leftFace_flat' (b : K) : leftFace 1 1 b = 1 := by
  rw [leftFace, minmod_opposite (by simp)]; ring

/-- Three cells equal to 1: the middle one does not change, whatever the outer two are. -/
theorem step_flat (lam a b : K) : step lam a 1 1 1 b = 1 := by
  rw [step, rightFace_flat, rightFace_flat, leftFace_flat', leftFace_flat]; ring

/-- The flux into the constant 1 is at most `1/2` when the left value is at most 1. -/
theorem flux_into_one {x : K} (hx : x ≤ 1) : flux x 1 ≤ 1 / 2 := by
  have h2 := mul_le_mul_of_nonneg_right ((neg_le_abs x).trans (le_max_left |x| |1|)) (sub_nonneg.2 hx)
  have h4 : flux x 1 = (x ^ 2 + 1) / 4 - max |x| |1| * (1 - x) / 2 := by unfold flux; ring
  rw [h4]
  generalize max |x| |1| = m at h2 ⊢
  clear h4
  linarith [sq_nonneg (x - 1)]

/-- The first cell after a rise to 1 does not go above 1, for any `lam >= 0`. -/
theorem step_flat_le {lam b : K} (a : K) (hl : 0 ≤ lam) (hb : b ≤ 1) : step lam a b 1 1 1 ≤ 1 := by
  rw [step, rightFace_flat, leftFace_flat, leftFace_flat, flux_one_one]
  have hx := (minmod_right (b - a) (sub_nonneg.2 hb)).2
  have hx1 : rightFace a b 1 ≤ 1 := by unfold rightFace; linarith
  have hF := flux_into_one hx1
  have := mul_nonneg hl (sub_nonneg.2 hF)
  linarith

/-- The last cell before a fall from 1 to `1-e`; `-s` is the slope of the cell `1-e`. -/
theorem step_before {lam e s c : K} (a : K) (hs : minmod (1 - e - 1) (c - (1 - e)) = -s) (h0 : 0 ≤ e - s / 2)
    (h1 : e - s / 2 ≤ 1) : step lam a 1 1 (1 - e) c = 1 - lam * (e - s / 2) ^ 2 / 4 := by
  have hb : leftFace 1 (1 - e) c = 1 - (e - s / 2) := by rw [leftFace, hs]; ring
  rw [step, rightFace_flat, rightFace_flat', leftFace_flat', hb, flux_one_one, flux_down (by linarith) (by linarith)]
  ring

/-- The cell `1-d` between `1` and `1-y`, `2d <= y`; `-s` is the slope of the cell `1-y`. An identity: the
value is above 1 exactly when the gain `d (3/2 lam - 1)` is larger than the term subtracted after it. -/
theorem step_after {lam a d y s c : K} (ha : a ≤ 1) (hd : 0 ≤ d) (hdy : 2 * d ≤ y) (hy : y ≤ 1)
    (hs : minmod (1 - y - (1 - d)) (c - (1 - y)) = -s) (h0 : 0 ≤ s) (h1 : s ≤ y - d) :
    step lam a 1 (1 - d) (1 - y) c
      = 1 + d * (3 / 2 * lam - 1) - lam * (17 / 16 * d ^ 2 + (y - s / 2 - 3 / 2 * d) ^ 2 / 4) := by
  have sP : minmod (1 - d - 1) (1 - y - (1 - d)) = -d := by
    have e1 : 1 - d - 1 = -d := by ring
    have e2 : 1 - y - (1 - d) = -(y - d) := by ring
    rw [e1, e2, minmod_down hd (by linarith)]
  have sQ : minmod (1 - a) (1 - d - 1) = 0 :=
    minmod_opposite (mul_nonpos_of_nonneg_of_nonpos (by linarith) (by linarith))
  have f1 : rightFace 1 (1 - d) (1 - y) = 1 - 3 / 2 * d := by rw [rightFace, sP]; ring
  have f2 : leftFace (1 - d) (1 - y) c = 1 - y + s / 2 := by rw [leftFace, hs]; ring
  have f3 : rightFace a 1 (1 - d) = 1 := by rw [rightFace, sQ]; ring
  have f4 : leftFace 1 (1 - d) (1 - y) = 1 - d / 2 := by rw [leftFace, sP]; ring
  rw [step, f1, f2, f3, f4, flux_down (by linarith) (by linarith), flux_down (by linarith) (by linarith)]
  ring

/-- The two slopes at the dip `1, 1-e, 1-(e+s), >= 1-(e+s)`. -/
theorem dip_slopes {e s c : K} (hs : 0 ≤ s) (hse : s ≤ e) (hc : 1 - (e + s) ≤ c) :
    minmod (1 - e - 1) (1 - (e + s) - (1 - e)) = -s ∧ minmod (1 - (e + s) - (1 - e)) (c - (1 - (e + s))) = 0 := by
  constructor
  · have e1 : 1 - e - 1 = -e := by ring
    have e2 : 1 - (e + s) - (1 - e) = -s := by ring
    rw [e1, e2, minmod_comm, minmod_down hs hse]
  · exact minmod_opposite (mul_nonpos_of_nonpos_of_nonneg (by linarith) (by linarith))

/-- The first cell of the dip. -/
theorem step_dip_first {lam e s c : K} (hs : 0 ≤ s) (hse : s ≤ e) (hz : e + s ≤ 1) (hc : 1 - (e + s) ≤ c) :
    step lam 1 1 (1 - e) (1 - (e + s)) c
      = 1 - (e - lam * (e + s / 2) + lam * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4)) := by
  obtain ⟨s1, s2⟩ := dip_slopes hs hse hc
  have f1 : rightFace 1 (1 - e) (1 - (e + s)) = 1 - e - s / 2 := by rw [rightFace, s1]; ring
  have f2 : leftFace (1 - e) (1 - (e + s)) c = 1 - (e + s) := by rw [leftFace, s2]; ring
  have f3 : leftFace 1 (1 - e) (1 - (e + s)) = 1 - e + s / 2 := by rw [leftFace, s1]; ring
  rw [step, f1, f2, f3, rightFace_flat', flux_down (by linarith) (by linarith), flux_down (by linarith) (by linarith)]
  ring

/-- The second cell of the dip, next to the rise back to 1. The flux through the rise is `F(1-z, 1) = 1/2 - z + z^2/4`. -/
theorem step_dip_second {lam e s : K} (hs : 0 ≤ s) (hse : s ≤ e) (hz : e + s ≤ 1) :
    step lam 1 (1 - e) (1 - (e + s)) 1 1
      = 1 - (e + s - lam * (s / 2) + lam * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16)) := by
  obtain ⟨s1, s2⟩ := dip_slopes (c := 1) hs hse (by linarith)
  have f1 : rightFace (1 - e) (1 - (e + s)) 1 = 1 - (e + s) := by rw [rightFace, s2]; ring
  have f3 : rightFace 1 (1 - e) (1 - (e + s)) = 1 - e - s / 2 := by rw [rightFace, s1]; ring
  have f4 : leftFace (1 - e) (1 - (e + s)) 1 = 1 - (e + s) := by rw [leftFace, s2]; ring
  have hF : flux (1 - (e + s)) 1 = 1 / 2 - (e + s) + (e + s) ^ 2 / 4 := by
    rw [flux, abs_one, abs_of_nonneg (by linarith), max_eq_right (by linarith)]; ring
  rw [step, f1, f3, f4, leftFace_flat, hF, flux_down (by linarith) (by linarith)]
  ring

section Final
variable {N : ℕ}

/-- The new value of SSP-RK2, from two Euler stages. `rk2Final_of_stages`: it is stage 2 of `ssprk22`. -/
def rk2Final (lam : K) (v : ZMod N → K) : ZMod N → K := fun j => 1 / 2 * v j + 1 / 2 * euler lam (euler lam v) j

/-- The new value of SSP-RK3, from three Euler stages. `rk3Final_of_stages`: it is stage 3 of `ssprk33`. -/
def rk3Final (lam : K) (v : ZMod N → K) : ZMod N → K := fun j =>
  1 / 3 * v j + 2 / 3 * euler lam (fun k => 3 / 4 * v k + 1 / 4 * euler lam (euler lam v) k) j

omit [IsStrictOrderedRing K] in
/-- `rk2Final` is the last of the written stages. -/
theorem rk2Final_eq {lam : K} {v w1 w2 : ZMod N → K} (h1 : ∀ j, w1 j = euler lam v j)
    (h2 : ∀ j, w2 j = 1 / 2 * v j + 1 / 2 * euler lam w1 j) : w2 = rk2Final lam v := by
  obtain rfl : w1 = euler lam v := funext h1
  exact funext h2

omit [IsStrictOrderedRing K] in
/-- `rk3Final` is the last of the written stages. -/
theorem rk3Final_eq {lam : K} {v w1 w2 w3 : ZMod N → K} (h1 : ∀ j, w1 j = euler lam v j)
    (h2 : ∀ j, w2 j = 3 / 4 * v j + 1 / 4 * euler lam w1 j)
    (h3 : ∀ j, w3 j = 1 / 3 * v j + 2 / 3 * euler lam w2 j) : w3 = rk3Final lam v := by
  obtain rfl : w1 = euler lam v := funext h1
  obtain rfl : w2 = fun k => 3 / 4 * v k + 1 / 4 * euler lam (euler lam v) k := funext h2
  exact funext h3

/-- Stage 2 of `ssprk22` with the right-hand side `rhs dx` is `rk2Final` at `lam = dt/dx`. -/
theorem rk2Final_of_stages {dx dt : K} {u : ℕ → ZMod N → K}
    (hu : (PhysVerify.SSP.ssprk22 : PhysVerify.SSP.ShuOsher K).Stages (rhs dx) dt u) : u 2 = rk2Final (dt / dx) (u 0) := by
  refine rk2Final_eq (w1 := u 1) (fun j => ?_) (fun j => ?_)
  · have k := congrFun (hu 1 (by norm_num) (by change 1 ≤ 2; norm_num)) j
    simp [PhysVerify.SSP.ssprk22] at k
    rw [k, euler_eq]
  · have k := congrFun (hu 2 (by norm_num) (by change 2 ≤ 2; norm_num)) j
    simp [PhysVerify.SSP.ssprk22, Finset.sum_range_succ] at k
    rw [k, ← euler_eq]
    ring

/-- Stage 3 of `ssprk33` with the right-hand side `rhs dx` is `rk3Final` at `lam = dt/dx`. -/
theorem rk3Final_of_stages {dx dt : K} {u : ℕ → ZMod N → K}
    (hu : (PhysVerify.SSP.ssprk33 : PhysVerify.SSP.ShuOsher K).Stages (rhs dx) dt u) : u 3 = rk3Final (dt / dx) (u 0) := by
  refine rk3Final_eq (w1 := u 1) (w2 := u 2) (fun j => ?_) (fun j => ?_) (fun j => ?_)
  · have k := congrFun (hu 1 (by norm_num) (by change 1 ≤ 3; norm_num)) j
    simp [PhysVerify.SSP.ssprk33] at k
    rw [k, euler_eq]
  · have k := congrFun (hu 2 (by norm_num) (by change 2 ≤ 3; norm_num)) j
    simp [PhysVerify.SSP.ssprk33, Finset.sum_range_succ] at k
    rw [k, ← euler_eq]
    ring
  · have k := congrFun (hu 3 (by norm_num) (by change 3 ≤ 3; norm_num)) j
    simp [PhysVerify.SSP.ssprk33, Finset.sum_range_succ] at k
    rw [k, ← euler_eq]
    ring

/-! ### Up to `2/3` the range is kept -/

/-- Every stage of SSP-RK2 (`ssprk22` of PhysVerify/SSP.lean; stage 2 is the new time level) keeps `[lo, hi]` when
`dx > 0`, `dt >= 0` and `dt/dx * max |lo| |hi| <= 2/3`. -/
theorem rk2_range {dx dt lo hi : K} (hdx : 0 < dx) (hdt : 0 ≤ dt) (h : dt / dx * max |lo| |hi| ≤ 2 / 3)
    {u : ℕ → ZMod N → K} (hu : (PhysVerify.SSP.ssprk22 : PhysVerify.SSP.ShuOsher K).Stages (rhs dx) dt u)
    (h0 : ∀ j, lo ≤ u 0 j ∧ u 0 j ≤ hi) : ∀ i ≤ 2, ∀ j, lo ≤ u i j ∧ u i j ≤ hi := by
  refine PhysVerify.SSP.ssp_bounds (τ := dt) (c := 1) hdt lo hi (fun v hv t ht0 ht j => ?_)
    PhysVerify.SSP.ssprk22_admissible PhysVerify.SSP.ssprk22_ratio hdt (by rw [one_mul]) hu h0
  rw [euler_eq]
  refine euler_range (div_nonneg ht0 hdx.le) (le_trans ?_ h) hv j
  exact mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right ht hdx.le) ((abs_nonneg lo).trans (le_max_left _ _))

/-- The same with the two stages written out, `lam = dt/dx`. -/
theorem rk2_range_written {lam lo hi : K} (hl : 0 ≤ lam) (h : lam * max |lo| |hi| ≤ 2 / 3) {v w1 w2 : ZMod N → K}
    (hv : ∀ j, lo ≤ v j ∧ v j ≤ hi) (h1 : ∀ j, w1 j = euler lam v j)
    (h2 : ∀ j, w2 j = 1 / 2 * v j + 1 / 2 * euler lam w1 j) :
    ∀ j, (lo ≤ w1 j ∧ w1 j ≤ hi) ∧ (lo ≤ w2 j ∧ w2 j ≤ hi) := by
  let u : ℕ → ZMod N → K := fun i => match i with
    | 0 => v | 1 => w1 | _ => w2
  have hE : ∀ (w : ZMod N → K) j, euler lam w j = w j + lam * rhs 1 w j := fun w j => by rw [euler_eq, div_one]
  have hu : (PhysVerify.SSP.ssprk22 : PhysVerify.SSP.ShuOsher K).Stages (rhs 1) lam u := by
    intro i hi0 hi
    change i ≤ 2 at hi
    interval_cases i <;> funext j
    · simp [u, PhysVerify.SSP.ssprk22, h1, hE]
    · simp [u, PhysVerify.SSP.ssprk22, Finset.sum_range_succ, h1, h2, hE]
      ring
  have k := rk2_range (u := u) one_pos hl (by rwa [div_one]) hu hv
  exact fun j => ⟨k 1 (by norm_num) j, k 2 le_rfl j⟩

/-! ### The data -/

/-- The constant 1 with a dip of two cells: `1-e` in cell 0 and `1-z` in cell 1. -/
def dip (e z : K) : ZMod N → K := fun j => if j = 0 then 1 - e else if j = 1 then 1 - z else 1

theorem dip_bounds {e z : K} (he : 0 ≤ e) (hz : e ≤ z) (j : ZMod N) : 1 - z ≤ dip e z j ∧ dip e z j ≤ 1 := by
  unfold dip
  split_ifs <;> constructor <;> linarith

theorem average_le {t : K} (h : t ≤ 1) : 3 / 4 * 1 + 1 / 4 * t ≤ 1 := by linarith

theorem cell_ne_zero {i : ℤ} (h0 : i ≠ 0) (h : |i| < N) : ((i : ℤ) : ZMod N) ≠ 0 := fun hi =>
  h0 (Int.eq_zero_of_abs_lt_dvd ((ZMod.intCast_zmod_eq_zero_iff_dvd i N).1 hi) h)

omit [LinearOrder K] [IsStrictOrderedRing K] in
/-- Away from cells 0 and 1 the data are 1. -/
theorem dip_one {i : ℤ} (e z : K) (h0 : i ≠ 0) (h1 : i ≠ 1) (h : |i| < N) (h' : |i - 1| < N) :
    dip e z ((i : ℤ) : ZMod N) = 1 := by
  have a := cell_ne_zero h0 h
  have b : ((i : ℤ) : ZMod N) ≠ 1 := fun hi => cell_ne_zero (sub_ne_zero.2 h1) h' (by push_cast; rw [hi, sub_self])
  rw [dip, if_neg a, if_neg b]

omit [LinearOrder K] [IsStrictOrderedRing K] in
theorem dip_zero (e z : K) : dip e z ((0 : ℤ) : ZMod N) = 1 - e := by simp [dip]

omit [LinearOrder K] [IsStrictOrderedRing K] in
theorem dip_first (hN : 5 ≤ N) (e z : K) : dip e z ((1 : ℤ) : ZMod N) = 1 - z := by
  have := cell_ne_zero (N := N) (i := 1) one_ne_zero (by rw [abs_one]; exact_mod_cast (by omega : 1 < N))
  rw [dip, if_neg this, if_pos (by simp)]

omit [IsStrictOrderedRing K] in
theorem euler_at (lam : K) (v : ZMod N → K) (i : ℤ) : euler lam v ((i : ℤ) : ZMod N) = step lam (v ((i - 2 : ℤ) : ZMod N))
    (v ((i - 1 : ℤ) : ZMod N)) (v (i : ZMod N)) (v ((i + 1 : ℤ) : ZMod N)) (v ((i + 2 : ℤ) : ZMod N)) := by
  simp [euler]

/-! ### SSP-RK2 -/

/-- The final value of the last cell before the dip, on five or more cells. `d` and `y` are distances below 1
after stage 1, in the cells `-1` and `0`. -/
theorem rk2_dip {nu e s d y : K} (hN : 5 ≤ N) (hnu : 0 ≤ nu) (hs : 0 ≤ s) (hse : s ≤ e) (hz : e + s ≤ 1)
    (hd : d = nu * (e - s / 2) ^ 2 / 4)
    (hy : y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4))
    (hdy : 2 * d ≤ y) (hy1 : y ≤ 1) (hpos : nu * (17 / 16 * d ^ 2 + y ^ 2 / 4) < d * (3 / 2 * nu - 1)) :
    1 < rk2Final nu (dip e (e + s) : ZMod N → K) ((-1 : ℤ) : ZMod N) := by
  have hN' : (5 : ℤ) ≤ N := by exact_mod_cast hN
  have hd0 : 0 ≤ d := by rw [hd]; positivity
  have v0 : dip e (e + s) ((0 : ℤ) : ZMod N) = 1 - e := dip_zero _ _
  have v1 : dip e (e + s) ((1 : ℤ) : ZMod N) = 1 - (e + s) := dip_first hN _ _
  have v2 : dip e (e + s) ((2 : ℤ) : ZMod N) = 1 := dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m1 : dip e (e + s) ((-1 : ℤ) : ZMod N) = 1 := dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m2 : dip e (e + s) ((-2 : ℤ) : ZMod N) = 1 := dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m3 : dip e (e + s) ((-3 : ℤ) : ZMod N) = 1 := dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have hle : ∀ j : ZMod N, dip e (e + s) j ≤ 1 := fun j => (dip_bounds (hs.trans hse) (by linarith) j).2
  generalize dip e (e + s) = v at *
  -- stage 1
  have a3 : euler nu v ((-3 : ℤ) : ZMod N) ≤ 1 := by
    have h : euler nu v ((-3 : ℤ) : ZMod N) = step nu (v ((-5 : ℤ) : ZMod N)) (v ((-4 : ℤ) : ZMod N)) (v ((-3 : ℤ) : ZMod N))
      (v ((-2 : ℤ) : ZMod N)) (v ((-1 : ℤ) : ZMod N)) := euler_at nu v (-3)
    rw [h, m1, m2, m3]
    exact step_flat_le _ hnu (hle _)
  have a2 : euler nu v ((-2 : ℤ) : ZMod N) = 1 := by
    have h : euler nu v ((-2 : ℤ) : ZMod N) = step nu (v ((-4 : ℤ) : ZMod N)) (v ((-3 : ℤ) : ZMod N)) (v ((-2 : ℤ) : ZMod N))
      (v ((-1 : ℤ) : ZMod N)) (v ((0 : ℤ) : ZMod N)) := euler_at nu v (-2)
    rw [h, m1, m2, m3]
    exact step_flat _ _ _
  have a1 : euler nu v ((-1 : ℤ) : ZMod N) = 1 - d := by
    have h : euler nu v ((-1 : ℤ) : ZMod N) = step nu (v ((-3 : ℤ) : ZMod N)) (v ((-2 : ℤ) : ZMod N)) (v ((-1 : ℤ) : ZMod N))
      (v ((0 : ℤ) : ZMod N)) (v ((1 : ℤ) : ZMod N)) := euler_at nu v (-1)
    rw [h, m1, m2, v0, v1, step_before _ (dip_slopes hs hse le_rfl).1 (by linarith) (by linarith), hd]
  have a0 : euler nu v ((0 : ℤ) : ZMod N) = 1 - y := by
    have h : euler nu v ((0 : ℤ) : ZMod N) = step nu (v ((-2 : ℤ) : ZMod N)) (v ((-1 : ℤ) : ZMod N)) (v ((0 : ℤ) : ZMod N))
      (v ((1 : ℤ) : ZMod N)) (v ((2 : ℤ) : ZMod N)) := euler_at nu v 0
    rw [h, m1, m2, v0, v1, v2, step_dip_first hs hse hz (by linarith), hy]
  -- stage 2
  have h : euler nu (euler nu v) ((-1 : ℤ) : ZMod N) = step nu (euler nu v ((-3 : ℤ) : ZMod N)) (euler nu v ((-2 : ℤ) : ZMod N))
    (euler nu v ((-1 : ℤ) : ZMod N)) (euler nu v ((0 : ℤ) : ZMod N)) (euler nu v ((1 : ℤ) : ZMod N)) := euler_at nu _ (-1)
  have hsl := minmod_left_nonpos (euler nu v ((1 : ℤ) : ZMod N) - (1 - y)) (by linarith : 1 - y - (1 - d) ≤ 0)
  obtain ⟨r, hr⟩ : ∃ r, r = -minmod (1 - y - (1 - d)) (euler nu v ((1 : ℤ) : ZMod N) - (1 - y)) := ⟨_, rfl⟩
  have hr' : minmod (1 - y - (1 - d)) (euler nu v ((1 : ℤ) : ZMod N) - (1 - y)) = -r := by rw [hr, neg_neg]
  rw [a2, a1, a0, step_after a3 hd0 hdy hy1 hr' (by linarith) (by linarith)] at h
  have g0 : 0 ≤ y - r / 2 - 3 / 2 * d := by linarith
  have g1 : (y - r / 2 - 3 / 2 * d) ^ 2 ≤ y ^ 2 := pow_le_pow_left₀ g0 (by linarith) 2
  have g2 := mul_le_mul_of_nonneg_left g1 hnu
  rw [rk2Final, m1, h]
  linarith

/-- The numbers of SSP-RK2 for `2/3 < nu <= 4/5`. -/
theorem rk2_numbers {nu e : K} (he : 0 < e) (he1 : e ≤ 1 / 10) (hnu : 3 * nu = 2 + 4 * e) :
    ∃ s d y, 0 ≤ s ∧ s ≤ e ∧ d = nu * (e - s / 2) ^ 2 / 4 ∧
      y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4) ∧
      2 * d ≤ y ∧ y ≤ 1 ∧ nu * (17 / 16 * d ^ 2 + y ^ 2 / 4) < d * (3 / 2 * nu - 1) := by
  have n1 : 2 / 3 < nu := by linarith
  have n2 : nu ≤ 4 / 5 := by linarith
  have n0 : 0 < nu := by linarith
  -- `k` solves `nu * (2 - k) = 1`
  obtain ⟨k, hk⟩ : ∃ k, k = 2 - 1 / nu := ⟨_, rfl⟩
  have hk' : nu * (2 - k) = 1 := by rw [hk]; field_simp; ring
  have k1 : 1 / 2 < k := by
    by_contra h
    linarith [mul_le_mul_of_nonneg_left (not_lt.1 h) n0.le]
  have k2 : k ≤ 3 / 4 := by
    by_contra h
    linarith [mul_lt_mul_of_pos_left (not_le.1 h) n0]
  have k3 : (1 / 2) ^ 2 ≤ k ^ 2 := pow_le_pow_left₀ (by norm_num) k1.le 2
  have k4 : k ^ 2 ≤ (3 / 4) ^ 2 := pow_le_pow_left₀ (by linarith) k2 2
  have k5 := mul_nonneg (sub_nonneg.2 k1.le) (sub_nonneg.2 k2)
  obtain ⟨X, hX⟩ : ∃ X, X = nu * e ^ 2 := ⟨_, rfl⟩
  have X0 : 0 < X := by rw [hX]; positivity
  have X1 : X ≤ 4 / 5 * e ^ 2 := by rw [hX]; exact mul_le_mul_of_nonneg_right n2 (by positivity)
  have e2 : e ^ 2 ≤ 1 / 10 * e := by rw [sq]; exact mul_le_mul_of_nonneg_right he1 he.le
  obtain ⟨d, hdX⟩ : ∃ d, d = X * (k ^ 2 / 4) := ⟨_, rfl⟩
  obtain ⟨y, hyX⟩ : ∃ y, y = X * (9 / 4 - 5 / 2 * k + k ^ 2 / 2) := ⟨_, rfl⟩
  have d1 : X * (1 / 16) ≤ d := by rw [hdX]; exact mul_le_mul_of_nonneg_left (by linarith) X0.le
  have d2 : d ≤ X * (9 / 64) := by rw [hdX]; exact mul_le_mul_of_nonneg_left (by linarith) X0.le
  have y1 : y ≤ X * (9 / 8) := by rw [hyX]; exact mul_le_mul_of_nonneg_left (by linarith) X0.le
  have hdy : 2 * d ≤ y := by
    have := mul_nonneg X0.le (by linarith : 0 ≤ 9 / 4 - 5 / 2 * k)
    rw [hdX, hyX]; linarith
  have d0 : 0 ≤ d := le_trans (by linarith) d1
  refine ⟨2 * (1 - k) * e, d, y, mul_nonneg (by linarith) he.le, ?_, by rw [hdX, hX]; ring, ?_, hdy, by linarith, ?_⟩
  · linarith [mul_nonneg (sub_nonneg.2 k1.le) he.le]
  · rw [hyX, hX]; linear_combination e * hk'
  · have p1 : d ^ 2 ≤ (X * (9 / 64)) ^ 2 := pow_le_pow_left₀ d0 d2 2
    have p2 : y ^ 2 ≤ (X * (9 / 8)) ^ 2 := pow_le_pow_left₀ (by linarith) y1 2
    have p3 : 17 / 16 * d ^ 2 + y ^ 2 / 4 ≤ 7 / 20 * X ^ 2 := by linarith [sq_nonneg X]
    have p4 : nu * (17 / 16 * d ^ 2 + y ^ 2 / 4) ≤ 4 / 5 * (7 / 20 * X ^ 2) :=
      mul_le_mul n2 p3 (by positivity) (by norm_num)
    have p5 : d * (3 / 2 * nu - 1) = d * (2 * e) := by linear_combination d / 2 * hnu
    have p6 : X * (1 / 16) * (2 * e) ≤ d * (2 * e) := mul_le_mul_of_nonneg_right d1 (by linarith)
    have p7 : X ^ 2 ≤ X * (4 / 50 * e) := by rw [sq]; exact mul_le_mul_of_nonneg_left (by linarith) X0.le
    have p8 := mul_pos X0 he
    rw [p5]
    linarith

/-- SSP-RK2 for `2/3 < nu <= 4/5`: with `nu = 2/3 + 4e/3` the data reach down to `1-2e` at most. -/
theorem rk2_fails_near {nu e : K} (hN : 5 ≤ N) (he : 0 < e) (he1 : e ≤ 1 / 10) (hnu : 3 * nu = 2 + 4 * e) :
    ∃ v : ZMod N → K, (∀ j, 1 - 2 * e ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk2Final nu v j := by
  have hN' : (5 : ℤ) ≤ N := by exact_mod_cast hN
  obtain ⟨s, d, y, s0, s1, hd, hy, hdy, hy1, hpos⟩ := rk2_numbers he he1 hnu
  refine ⟨dip e (e + s), fun j => ?_, ⟨((-1 : ℤ) : ZMod N), ?_⟩, ((-1 : ℤ) : ZMod N), ?_⟩
  · have := dip_bounds he.le (by linarith : e ≤ e + s) j
    exact ⟨by linarith [this.1], this.2⟩
  · exact dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  · exact rk2_dip hN (by linarith) s0 s1 (by linarith) hd hy hdy hy1 hpos

/-- SSP-RK2 leaves the range for every `2/3 < nu < 1`: data in `[0, 1]` whose largest value is 1, and a final value above 1. -/
theorem rk2_fails {nu : K} (hN : 5 ≤ N) (h : 2 / 3 < nu) (h1 : nu < 1) :
    ∃ v : ZMod N → K, (∀ j, 0 ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk2Final nu v j := by
  have hN' : (5 : ℤ) ≤ N := by exact_mod_cast hN
  rcases le_total nu (4 / 5) with hc | hc
  · obtain ⟨v, hv, h2, h3⟩ := rk2_fails_near (nu := nu) (e := (3 * nu - 2) / 4) hN (by linarith) (by linarith) (by ring)
    exact ⟨v, fun j => ⟨by linarith [(hv j).1], (hv j).2⟩, h2, h3⟩
  · -- `s = 0`, `e = 2r`, `r = 1 - nu`
    obtain ⟨r, hr⟩ : ∃ r, r = 1 - nu := ⟨_, rfl⟩
    have r0 : 0 < r := by linarith
    have r1 : r ≤ 1 / 5 := by linarith
    have hn : nu = 1 - r := by linarith
    have R0 : 0 < r ^ 2 := by positivity
    have R1 : r ^ 2 ≤ 1 / 25 := (pow_le_pow_left₀ r0.le r1 2).trans (by norm_num)
    have R2 := mul_nonneg (by linarith : 0 ≤ 1 - nu) R0.le
    refine ⟨dip (2 * r) (2 * r + 0), fun j => ?_, ⟨((-1 : ℤ) : ZMod N), ?_⟩, ((-1 : ℤ) : ZMod N), ?_⟩
    · have := dip_bounds (by linarith : 0 ≤ 2 * r) (by linarith : 2 * r ≤ 2 * r + 0) j
      exact ⟨by linarith [this.1], this.2⟩
    · exact dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
    · refine rk2_dip (d := nu * r ^ 2) (y := (2 + nu) * r ^ 2) hN (by linarith) le_rfl (by linarith) (by linarith)
        (by ring) (by rw [hn]; ring) (by linarith) (by linarith) ?_
      have q1 : 17 / 16 * (nu * r ^ 2) ^ 2 + ((2 + nu) * r ^ 2) ^ 2 / 4 ≤ r ^ 2 * (1 / 25 * (17 / 16 + 9 / 4)) := by
        have q2 : nu ^ 2 ≤ 1 := pow_le_one₀ (by linarith) h1.le
        have q3 : (2 + nu) ^ 2 ≤ 9 := (pow_le_pow_left₀ (by linarith) (by linarith : 2 + nu ≤ 3) 2).trans (by norm_num)
        have q4 : r ^ 2 * r ^ 2 ≤ r ^ 2 * (1 / 25) := mul_le_mul_of_nonneg_left R1 R0.le
        have q5 : 17 / 16 * nu ^ 2 + (2 + nu) ^ 2 / 4 ≤ 17 / 16 + 9 / 4 := by linarith
        have q6 := mul_le_mul q4 q5 (by positivity) (by positivity)
        linarith
      have q7 := mul_le_mul_of_nonneg_left q1 (by linarith : 0 ≤ nu)
      have q8 : r ^ 2 * (1 / 25 * (17 / 16 + 9 / 4)) < r ^ 2 * (3 / 2 * nu - 1) :=
        mul_lt_mul_of_pos_left (by linarith) R0
      have q9 := mul_lt_mul_of_pos_left q8 (by linarith : 0 < nu)
      linarith

/-! ### SSP-RK3 -/

/-- What `rk3_dip` and `rk3_dip_low` share, for the data `v = dip e (e + s)` on seven or more cells: `v` before the dip, the
first Euler stage in the cells `-3` to `1`, and the second one, before the average with `v`: at most 1 in the cell `-4`, equal
to 1 in the cell `-3`. -/
theorem rk3_dip_stages {nu e s d y w : K} (hN : 7 ≤ N) (hnu : 0 ≤ nu) (hs : 0 ≤ s) (hse : s ≤ e) (hz : e + s ≤ 1)
    (hd : d = nu * (e - s / 2) ^ 2 / 4)
    (hy : y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4))
    (hw : w = e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16))
    {v : ZMod N → K} (hv : v = dip e (e + s)) :
    (v ((-1 : ℤ) : ZMod N) = 1 ∧ v ((-2 : ℤ) : ZMod N) = 1 ∧ v ((-3 : ℤ) : ZMod N) = 1 ∧ v ((-4 : ℤ) : ZMod N) = 1) ∧
      (euler nu v ((-3 : ℤ) : ZMod N) = 1 ∧ euler nu v ((-2 : ℤ) : ZMod N) = 1 ∧ euler nu v ((-1 : ℤ) : ZMod N) = 1 - d ∧
        euler nu v ((0 : ℤ) : ZMod N) = 1 - y ∧ euler nu v ((1 : ℤ) : ZMod N) = 1 - w) ∧
      euler nu (euler nu v) ((-4 : ℤ) : ZMod N) ≤ 1 ∧ euler nu (euler nu v) ((-3 : ℤ) : ZMod N) = 1 := by
  have hN' : (7 : ℤ) ≤ N := by exact_mod_cast hN
  have v0 : v ((0 : ℤ) : ZMod N) = 1 - e := by rw [hv]; exact dip_zero _ _
  have v1 : v ((1 : ℤ) : ZMod N) = 1 - (e + s) := by rw [hv]; exact dip_first (by omega) _ _
  have flat : ∀ i : ℤ, i ≠ 0 → i ≠ 1 → |i| < N → |i - 1| < N → v ((i : ℤ) : ZMod N) = 1 := fun i h0 h1 h h' => by
    rw [hv]; exact dip_one _ _ h0 h1 h h'
  have v2 := flat 2 (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have v3 := flat 3 (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m1 := flat (-1) (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m2 := flat (-2) (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m3 := flat (-3) (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m4 := flat (-4) (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have m5 := flat (-5) (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  have hle : ∀ j : ZMod N, v j ≤ 1 := fun j => by rw [hv]; exact (dip_bounds (hs.trans hse) (by linarith) j).2
  -- stage 1
  have a5 : euler nu v ((-5 : ℤ) : ZMod N) ≤ 1 := by
    have h : euler nu v ((-5 : ℤ) : ZMod N) = step nu (v ((-7 : ℤ) : ZMod N)) (v ((-6 : ℤ) : ZMod N)) (v ((-5 : ℤ) : ZMod N))
      (v ((-4 : ℤ) : ZMod N)) (v ((-3 : ℤ) : ZMod N)) := euler_at nu v (-5)
    rw [h, m3, m4, m5]
    exact step_flat_le _ hnu (hle _)
  have a4 : euler nu v ((-4 : ℤ) : ZMod N) = 1 := by
    have h : euler nu v ((-4 : ℤ) : ZMod N) = step nu (v ((-6 : ℤ) : ZMod N)) (v ((-5 : ℤ) : ZMod N)) (v ((-4 : ℤ) : ZMod N))
      (v ((-3 : ℤ) : ZMod N)) (v ((-2 : ℤ) : ZMod N)) := euler_at nu v (-4)
    rw [h, m3, m4, m5]
    exact step_flat _ _ _
  have a3 : euler nu v ((-3 : ℤ) : ZMod N) = 1 := by
    have h : euler nu v ((-3 : ℤ) : ZMod N) = step nu (v ((-5 : ℤ) : ZMod N)) (v ((-4 : ℤ) : ZMod N)) (v ((-3 : ℤ) : ZMod N))
      (v ((-2 : ℤ) : ZMod N)) (v ((-1 : ℤ) : ZMod N)) := euler_at nu v (-3)
    rw [h, m2, m3, m4]
    exact step_flat _ _ _
  have a2 : euler nu v ((-2 : ℤ) : ZMod N) = 1 := by
    have h : euler nu v ((-2 : ℤ) : ZMod N) = step nu (v ((-4 : ℤ) : ZMod N)) (v ((-3 : ℤ) : ZMod N)) (v ((-2 : ℤ) : ZMod N))
      (v ((-1 : ℤ) : ZMod N)) (v ((0 : ℤ) : ZMod N)) := euler_at nu v (-2)
    rw [h, m1, m2, m3]
    exact step_flat _ _ _
  have a1 : euler nu v ((-1 : ℤ) : ZMod N) = 1 - d := by
    have h : euler nu v ((-1 : ℤ) : ZMod N) = step nu (v ((-3 : ℤ) : ZMod N)) (v ((-2 : ℤ) : ZMod N)) (v ((-1 : ℤ) : ZMod N))
      (v ((0 : ℤ) : ZMod N)) (v ((1 : ℤ) : ZMod N)) := euler_at nu v (-1)
    rw [h, m1, m2, m3, v0, v1, step_before _ (dip_slopes hs hse le_rfl).1 (by linarith) (by linarith), hd]
  have a0 : euler nu v ((0 : ℤ) : ZMod N) = 1 - y := by
    have h : euler nu v ((0 : ℤ) : ZMod N) = step nu (v ((-2 : ℤ) : ZMod N)) (v ((-1 : ℤ) : ZMod N)) (v ((0 : ℤ) : ZMod N))
      (v ((1 : ℤ) : ZMod N)) (v ((2 : ℤ) : ZMod N)) := euler_at nu v 0
    rw [h, m1, m2, v0, v1, v2, step_dip_first hs hse hz (by linarith), hy]
  have b1 : euler nu v ((1 : ℤ) : ZMod N) = 1 - w := by
    have h : euler nu v ((1 : ℤ) : ZMod N) = step nu (v ((-1 : ℤ) : ZMod N)) (v ((0 : ℤ) : ZMod N)) (v ((1 : ℤ) : ZMod N))
      (v ((2 : ℤ) : ZMod N)) (v ((3 : ℤ) : ZMod N)) := euler_at nu v 1
    rw [h, m1, v0, v1, v2, v3, step_dip_second hs hse hz, hw]
  -- stage 2
  refine ⟨⟨m1, m2, m3, m4⟩, ⟨a3, a2, a1, a0, b1⟩, ?_, ?_⟩
  · have h : euler nu (euler nu v) ((-4 : ℤ) : ZMod N) = step nu (euler nu v ((-6 : ℤ) : ZMod N)) (euler nu v ((-5 : ℤ) : ZMod N))
      (euler nu v ((-4 : ℤ) : ZMod N)) (euler nu v ((-3 : ℤ) : ZMod N)) (euler nu v ((-2 : ℤ) : ZMod N)) := euler_at nu _ (-4)
    rw [h, a2, a3, a4]
    exact step_flat_le _ hnu a5
  · have h : euler nu (euler nu v) ((-3 : ℤ) : ZMod N) = step nu (euler nu v ((-5 : ℤ) : ZMod N)) (euler nu v ((-4 : ℤ) : ZMod N))
      (euler nu v ((-3 : ℤ) : ZMod N)) (euler nu v ((-2 : ℤ) : ZMod N)) (euler nu v ((-1 : ℤ) : ZMod N)) := euler_at nu _ (-3)
    rw [h, a2, a3, a4]
    exact step_flat _ _ _

/-- The final value of the cell two before the dip is above 1, on seven or more cells. All five letters are distances below 1:
`d`, `y`, `w` after stage 1 in the cells `-1`, `0`, `1`, and `D`, `Y` after stage 2 (averaged) in the cells `-2`, `-1`. -/
theorem rk3_dip {nu e s d y w D Y : K} (hN : 7 ≤ N) (hnu : 0 ≤ nu) (hs : 0 ≤ s) (hse : s ≤ e) (hz : e + s ≤ 1)
    (hd : d = nu * (e - s / 2) ^ 2 / 4)
    (hy : y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4))
    (hw : w = e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16))
    (hdy : 2 * d ≤ y) (hy1 : y ≤ 1) (hyw : 2 * y - d ≤ w)
    (hD : D = nu * d ^ 2 / 64)
    (hY : 4 * Y = nu * (17 / 16 * d ^ 2 + (y / 2 - d) ^ 2 / 4) - d * (3 / 2 * nu - 1))
    (hDY : 2 * D ≤ Y) (hY1 : Y ≤ 1) (hpos : nu * (17 / 16 * D ^ 2 + Y ^ 2 / 4) < D * (3 / 2 * nu - 1)) :
    1 < rk3Final nu (dip e (e + s) : ZMod N → K) ((-2 : ℤ) : ZMod N) := by
  have hd0 : 0 ≤ d := by rw [hd]; positivity
  have hD0 : 0 ≤ D := by rw [hD]; positivity
  obtain ⟨v, hv⟩ : ∃ v : ZMod N → K, v = dip e (e + s) := ⟨_, rfl⟩
  obtain ⟨⟨m1, m2, m3, m4⟩, ⟨a3, a2, a1, a0, b1⟩, e4, e3⟩ := rk3_dip_stages hN hnu hs hse hz hd hy hw hv
  rw [← hv]
  -- stage 2
  have sd : minmod (1 - d - 1) (1 - y - (1 - d)) = -d := by
    have e1 : 1 - d - 1 = -d := by ring
    have e2 : 1 - y - (1 - d) = -(y - d) := by ring
    rw [e1, e2, minmod_down hd0 (by linarith)]
  have sy : minmod (1 - y - (1 - d)) (1 - w - (1 - y)) = -(y - d) := by
    have e1 : 1 - y - (1 - d) = -(y - d) := by ring
    have e2 : 1 - w - (1 - y) = -(w - y) := by ring
    rw [e1, e2, minmod_down (by linarith) (by linarith)]
  obtain ⟨W, hW⟩ : ∃ W : ZMod N → K, W = fun k => 3 / 4 * v k + 1 / 4 * euler nu (euler nu v) k := ⟨_, rfl⟩
  have c4 : W ((-4 : ℤ) : ZMod N) ≤ 1 := by
    simp only [hW, m4]
    exact average_le e4
  have c3 : W ((-3 : ℤ) : ZMod N) = 1 := by
    simp only [hW, m3, e3]; ring
  have c2 : W ((-2 : ℤ) : ZMod N) = 1 - D := by
    have h : euler nu (euler nu v) ((-2 : ℤ) : ZMod N) = step nu (euler nu v ((-4 : ℤ) : ZMod N)) (euler nu v ((-3 : ℤ) : ZMod N))
      (euler nu v ((-2 : ℤ) : ZMod N)) (euler nu v ((-1 : ℤ) : ZMod N)) (euler nu v ((0 : ℤ) : ZMod N)) := euler_at nu _ (-2)
    rw [a2, a3, a1, a0, step_before _ sd (by linarith) (by linarith)] at h
    simp only [hW, m2, h, hD]; ring
  have c1 : W ((-1 : ℤ) : ZMod N) = 1 - Y := by
    have h : euler nu (euler nu v) ((-1 : ℤ) : ZMod N) = step nu (euler nu v ((-3 : ℤ) : ZMod N)) (euler nu v ((-2 : ℤ) : ZMod N))
      (euler nu v ((-1 : ℤ) : ZMod N)) (euler nu v ((0 : ℤ) : ZMod N)) (euler nu v ((1 : ℤ) : ZMod N)) := euler_at nu _ (-1)
    rw [a2, a3, a1, a0, b1, step_after le_rfl hd0 hdy hy1 sy (by linarith) le_rfl] at h
    simp only [hW, m1, h]
    linear_combination hY / 4
  -- stage 3; nothing is needed about the cell 0 of `W`
  have h : euler nu W ((-2 : ℤ) : ZMod N) = step nu (W ((-4 : ℤ) : ZMod N)) (W ((-3 : ℤ) : ZMod N)) (W ((-2 : ℤ) : ZMod N))
    (W ((-1 : ℤ) : ZMod N)) (W ((0 : ℤ) : ZMod N)) := euler_at nu _ (-2)
  have hsl := minmod_left_nonpos (W ((0 : ℤ) : ZMod N) - (1 - Y)) (by linarith : 1 - Y - (1 - D) ≤ 0)
  obtain ⟨r, hr⟩ : ∃ r, r = -minmod (1 - Y - (1 - D)) (W ((0 : ℤ) : ZMod N) - (1 - Y)) := ⟨_, rfl⟩
  have hr' : minmod (1 - Y - (1 - D)) (W ((0 : ℤ) : ZMod N) - (1 - Y)) = -r := by rw [hr, neg_neg]
  rw [c3, c2, c1, step_after c4 hD0 hDY hY1 hr' (by linarith) (by linarith)] at h
  have g0 : 0 ≤ Y - r / 2 - 3 / 2 * D := by linarith
  have g1 : (Y - r / 2 - 3 / 2 * D) ^ 2 ≤ Y ^ 2 := pow_le_pow_left₀ g0 (by linarith) 2
  have g2 := mul_le_mul_of_nonneg_left g1 hnu
  have hf : rk3Final nu v ((-2 : ℤ) : ZMod N) = 1 / 3 * v ((-2 : ℤ) : ZMod N) + 2 / 3 * euler nu W ((-2 : ℤ) : ZMod N) := by
    rw [hW]; rfl
  rw [hf, m2, h]
  linarith

/-- `k` solves `nu * (2 - k) = 1 - 2q`. -/
theorem rk3_slope {nu q : K} (hq : 0 < q) (hq1 : q ≤ 1 / 16) (n1 : 2 / 3 < nu) (n2 : nu ≤ 171 / 255) :
    ∃ k, nu * (2 - k) = 1 - 2 * q ∧ 1 / 2 < k ∧ k ≤ 7 / 10 := by
  have n0 : 0 < nu := by linarith
  have hk' : nu * (2 - (2 - (1 - 2 * q) / nu)) = 1 - 2 * q := by field_simp; ring
  generalize 2 - (1 - 2 * q) / nu = k at hk'
  refine ⟨k, hk', ?_, ?_⟩
  · by_contra h
    linarith [mul_le_mul_of_nonneg_left (not_lt.1 h) n0.le]
  · by_contra h
    linarith [mul_lt_mul_of_pos_left (not_le.1 h) n0]

/-- After stage 1 the cell before the rise is at least `e` below 1 (`e <= w` in `rk3_dip`). -/
theorem rk3_second_cell {nu e s : K} (n0 : 0 < nu) (n2 : nu ≤ 171 / 255) (he : 0 < e) (he1 : e ≤ 1 / 16) (s0 : 0 ≤ s)
    (s1 : s ≤ e) (s2 : 3 / 5 * e ≤ s) :
    e ≤ e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16) := by
  have a1 : nu * (s / 2) ≤ 171 / 255 * (e / 2) := mul_le_mul n2 (by linarith) (by linarith) (by norm_num)
  have a2 : (e + s / 2) ^ 2 / 2 + s ^ 2 / 16 ≤ 19 / 16 * e ^ 2 := by
    have b1 : s ^ 2 ≤ e ^ 2 := pow_le_pow_left₀ s0 s1 2
    have b2 := mul_le_mul_of_nonneg_left s1 he.le
    linarith
  have a3 := mul_le_mul n2 a2 (by positivity) (by norm_num)
  have a4 := mul_nonneg n0.le (by positivity : 0 ≤ (e + s) ^ 2 / 4)
  have a5 : e ^ 2 ≤ 1 / 16 * e := by rw [sq]; exact mul_le_mul_of_nonneg_right he1 he.le
  linarith

/-- The numbers of the first stage of SSP-RK3 just above `2/3`. -/
theorem rk3_numbers_first {nu q e : K} (hq : 0 < q) (hq1 : q ≤ 1 / 16) (n1 : 2 / 3 < nu) (n2 : nu ≤ 171 / 255) (he : 0 < e)
    (heq : e ≤ q) :
    ∃ s d y w, 0 ≤ s ∧ s ≤ e ∧ d = nu * (e - s / 2) ^ 2 / 4 ∧
      y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4) ∧
      w = e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16) ∧
      2 * d ≤ y ∧ y ≤ 1 ∧ 2 * y - d ≤ w ∧
      1 / 24 * e ^ 2 ≤ d ∧ d ≤ nu * e ^ 2 * (49 / 400) ∧ q * e ≤ y / 2 - d ∧ y / 2 - d ≤ 27 / 20 * (q * e) := by
  have n0 : 0 < nu := by linarith
  obtain ⟨k, hk', k1, k2⟩ := rk3_slope hq hq1 n1 n2
  have k3 : (1 / 2) ^ 2 ≤ k ^ 2 := pow_le_pow_left₀ (by norm_num) k1.le 2
  have k4 : k ^ 2 ≤ (7 / 10) ^ 2 := pow_le_pow_left₀ (by linarith) k2 2
  obtain ⟨s, hs⟩ : ∃ s, s = 2 * (1 - k) * e := ⟨_, rfl⟩
  have s0 : 0 ≤ s := by rw [hs]; exact mul_nonneg (by linarith) he.le
  have s1 : s ≤ e := by rw [hs]; linarith [mul_nonneg (sub_nonneg.2 k1.le) he.le]
  have s2 : 3 / 5 * e ≤ s := by rw [hs]; linarith [mul_nonneg (sub_nonneg.2 k2) he.le]
  have E0 : 0 < e ^ 2 := by positivity
  have E1 : e ^ 2 ≤ q * e := by rw [sq]; exact mul_le_mul_of_nonneg_right heq he.le
  have qe : q * e ≤ 1 / 16 * e := mul_le_mul_of_nonneg_right hq1 he.le
  have qe0 : 0 < q * e := mul_pos hq he
  have hnE : nu * e ^ 2 ≤ 171 / 255 * e ^ 2 := mul_le_mul_of_nonneg_right n2 E0.le
  have hnE' : 2 / 3 * e ^ 2 ≤ nu * e ^ 2 := mul_le_mul_of_nonneg_right n1.le E0.le
  have hnE0 : 0 < nu * e ^ 2 := mul_pos n0 E0
  obtain ⟨d, hd⟩ : ∃ d, d = nu * e ^ 2 * (k ^ 2 / 4) := ⟨_, rfl⟩
  obtain ⟨y, hy⟩ : ∃ y, y = 2 * (q * e) + nu * e ^ 2 * (9 / 4 - 5 / 2 * k + k ^ 2 / 2) := ⟨_, rfl⟩
  have hg : y / 2 - d = q * e + nu * e ^ 2 * (9 / 8 - 5 / 4 * k) := by rw [hy, hd]; ring
  have d1 : 1 / 24 * e ^ 2 ≤ d := by
    have := mul_le_mul_of_nonneg_left (by linarith : (1 : K) / 16 ≤ k ^ 2 / 4) hnE0.le
    rw [hd]; linarith
  have d2 : d ≤ nu * e ^ 2 * (49 / 400) := by rw [hd]; exact mul_le_mul_of_nonneg_left (by linarith) hnE0.le
  have g1 : q * e ≤ y / 2 - d := by
    rw [hg]; linarith [mul_nonneg hnE0.le (by linarith : 0 ≤ 9 / 8 - 5 / 4 * k)]
  have g2 : y / 2 - d ≤ 27 / 20 * (q * e) := by
    have := mul_le_mul_of_nonneg_left (by linarith : 9 / 8 - 5 / 4 * k ≤ (1 : K) / 2) hnE0.le
    rw [hg]; linarith
  have y1 : y ≤ 3 * (q * e) := by linarith
  refine ⟨s, d, y, _, s0, s1, by rw [hd, hs]; ring, by rw [hy, hs]; linear_combination e * hk', rfl, by linarith, by linarith,
    ?_, d1, d2, g1, g2⟩
  exact le_trans (by linarith) (rk3_second_cell n0 n2 he (heq.trans hq1) s0 s1 s2)

/-- Sizes of `d` and `g` against `E = e^2` and `Z = q^2 e^2`. -/
theorem rk3_squares {nu q e E d g : K} (n2 : nu ≤ 171 / 255) (hE : E = e ^ 2) (E0 : 0 < E) (E2 : E ≤ q ^ 2)
    (qe0 : 0 < q * e) (d1 : 1 / 24 * E ≤ d) (d2 : d ≤ nu * E * (49 / 400)) (g1 : q * e ≤ g) (g2 : g ≤ 27 / 20 * (q * e)) :
    (1 / 24 * E) ^ 2 ≤ d ^ 2 ∧ d ^ 2 ≤ 7 / 1000 * (q ^ 2 * E) ∧ q ^ 2 * E ≤ g ^ 2 ∧ g ^ 2 ≤ (27 / 20) ^ 2 * (q ^ 2 * E) := by
  have hnE : nu * E ≤ 171 / 255 * E := mul_le_mul_of_nonneg_right n2 E0.le
  have d3 : d ≤ 83 / 1000 * E := by linarith
  have d0 : 0 < d := lt_of_lt_of_le (by linarith) d1
  have hZ' : q ^ 2 * E = (q * e) ^ 2 := by rw [hE]; ring
  have EZ : E ^ 2 ≤ q ^ 2 * E := by rw [sq]; exact mul_le_mul_of_nonneg_right E2 E0.le
  refine ⟨pow_le_pow_left₀ (by linarith) d1 2, ?_, ?_, ?_⟩
  · have := pow_le_pow_left₀ d0.le d3 2
    linarith [sq_nonneg E]
  · rw [hZ']; exact pow_le_pow_left₀ qe0.le g1 2
  · rw [hZ', ← mul_pow]; exact pow_le_pow_left₀ (qe0.le.trans g1) g2 2

/-- The distances below 1 after stage 2 in the last two cells before the dip: `2D <= Y <= 0.08 Z`. -/
theorem rk3_second_loss {nu Q E Z d g D Y : K} (n0 : 0 < nu) (n2 : nu ≤ 171 / 255) (hZ : Z = Q * E) (Z0 : 0 < Z)
    (d0 : 0 ≤ d) (h1 : 0 ≤ 3 / 2 * nu - 1) (h2 : 3 / 2 * nu - 1 ≤ 3 / 2 * Q) (d2 : d ≤ nu * E * (49 / 400))
    (E0 : 0 < E) (dd2 : d ^ 2 ≤ 7 / 1000 * Z) (gg1 : Z ≤ g ^ 2) (gg2 : g ^ 2 ≤ (27 / 20) ^ 2 * Z)
    (hD : D = nu * d ^ 2 / 64) (hY : 4 * Y = nu * (17 / 16 * d ^ 2 + g ^ 2 / 4) - d * (3 / 2 * nu - 1)) :
    2 * D ≤ Y ∧ Y ≤ 2 / 25 * Z := by
  have dq0 : 0 ≤ d * (3 / 2 * nu - 1) := mul_nonneg d0 h1
  have dq1 : d * (3 / 2 * nu - 1) ≤ nu * (147 / 800 * Z) := by
    have := mul_le_mul d2 h2 h1 (by positivity)
    rw [hZ]; linarith
  have nZ := mul_pos n0 Z0
  have b3 := mul_le_mul_of_nonneg_left dd2 n0.le
  constructor
  · have b2 := mul_le_mul_of_nonneg_left (by linarith [sq_nonneg d] : 1 / 4 * Z ≤ 17 / 16 * d ^ 2 + g ^ 2 / 4) n0.le
    rw [hD]; linarith
  · have := mul_le_mul n2 (by linarith : 17 / 16 * d ^ 2 + g ^ 2 / 4 ≤ 47 / 100 * Z) (by positivity) (by norm_num)
    linarith

/-- The gain of the third stage beats its losses; everything is compared with `nu * (Z * E)`. -/
theorem rk3_third_gain {nu Q E Z d D Y : K} (n0 : 0 < nu) (n2 : nu ≤ 171 / 255) (Q0 : 0 < Q) (Q1 : Q ≤ 1 / 256)
    (h1 : Q ≤ 3 / 2 * nu - 1) (E0 : 0 < E) (hZ : Z = Q * E) (Z0 : 0 < Z) (dd1 : (1 / 24 * E) ^ 2 ≤ d ^ 2)
    (dd2 : d ^ 2 ≤ 7 / 1000 * Z) (hD : D = nu * d ^ 2 / 64) (Y0 : 0 ≤ Y) (Y1 : Y ≤ 2 / 25 * Z) :
    nu * (17 / 16 * D ^ 2 + Y ^ 2 / 4) < D * (3 / 2 * nu - 1) := by
  have D0 : 0 ≤ D := by rw [hD]; positivity
  have Z1 : Z ≤ 1 / 256 * E := by rw [hZ]; exact mul_le_mul_of_nonneg_right Q1 E0.le
  have c1 : D * Q ≤ D * (3 / 2 * nu - 1) := mul_le_mul_of_nonneg_left h1 D0
  have ZE : 0 < Z * E := mul_pos Z0 E0
  have ZZ : Z * Z ≤ Z * (1 / 256 * E) := mul_le_mul_of_nonneg_left Z1 Z0.le
  have c2 : nu * (Z * E / 36864) ≤ D * Q := by
    have := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right dd1 Q0.le) n0.le
    rw [hD, hZ]; linarith
  have c3 : Y ^ 2 ≤ (2 / 25 * Z) ^ 2 := pow_le_pow_left₀ Y0 Y1 2
  have c4 : D ≤ 1 / 12500 * Z := by
    have := mul_le_mul n2 dd2 (by positivity) (by norm_num)
    rw [hD]; linarith
  have c5 : D ^ 2 ≤ (1 / 12500 * Z) ^ 2 := pow_le_pow_left₀ D0 c4 2
  have c6 : 17 / 16 * D ^ 2 + Y ^ 2 / 4 < Z * E / 36864 := by
    clear c1 c2 dd1 dd2 h1
    linarith
  exact ((mul_lt_mul_of_pos_left c6 n0).trans_le c2).trans_le c1

/-- The numbers of the second and third stage of SSP-RK3 just above `2/3`; `g = y/2 - d`. -/
theorem rk3_numbers_second {nu q e d g D Y : K} (hq : 0 < q) (hq1 : q ≤ 1 / 16) (n1 : 2 / 3 < nu) (n2 : nu ≤ 171 / 255)
    (h1 : q ^ 2 ≤ 3 / 2 * nu - 1) (h2 : 3 / 2 * nu - 1 ≤ 3 / 2 * q ^ 2) (he : 0 < e) (heq : e ≤ q)
    (d1 : 1 / 24 * e ^ 2 ≤ d) (d2 : d ≤ nu * e ^ 2 * (49 / 400)) (g1 : q * e ≤ g) (g2 : g ≤ 27 / 20 * (q * e))
    (hD : D = nu * d ^ 2 / 64) (hY : 4 * Y = nu * (17 / 16 * d ^ 2 + g ^ 2 / 4) - d * (3 / 2 * nu - 1)) :
    2 * D ≤ Y ∧ Y ≤ 1 ∧ nu * (17 / 16 * D ^ 2 + Y ^ 2 / 4) < D * (3 / 2 * nu - 1) := by
  have n0 : 0 < nu := by linarith
  have Q0 : 0 < q ^ 2 := by positivity
  have Q1 : q ^ 2 ≤ 1 / 256 := (pow_le_pow_left₀ hq.le hq1 2).trans (by norm_num)
  have E2 : e ^ 2 ≤ q ^ 2 := pow_le_pow_left₀ he.le heq 2
  have E0 : 0 < e ^ 2 := by positivity
  have Z0 : 0 < q ^ 2 * e ^ 2 := mul_pos Q0 E0
  have d0 : 0 ≤ d := le_trans (by positivity) d1
  have D0 : 0 ≤ D := by rw [hD]; positivity
  obtain ⟨dd1, dd2, gg1, gg2⟩ := rk3_squares n2 rfl E0 E2 (mul_pos hq he) d1 d2 g1 g2
  obtain ⟨y1, y2⟩ := rk3_second_loss n0 n2 rfl Z0 d0 (by linarith) h2 d2 E0 dd2 gg1 gg2 hD hY
  have Z1 : q ^ 2 * e ^ 2 ≤ 1 / 256 * (1 / 256) := mul_le_mul Q1 (E2.trans Q1) E0.le (by norm_num)
  exact ⟨y1, by linarith, rk3_third_gain n0 n2 Q0 Q1 h1 E0 rfl Z0 dd1 dd2 hD (by linarith) y2⟩

/-- SSP-RK3 just above `2/3`, with `q` near the root of `3 nu / 2 - 1`: `q^2 <= 3 nu / 2 - 1 <= 3/2 q^2`. Every size
`0 < e <= q` of the dip works, and the data reach down to `1-2e` at most. -/
theorem rk3_fails_near {nu q e : K} (hN : 7 ≤ N) (hq : 0 < q) (hq1 : q ≤ 1 / 16) (h1 : q ^ 2 ≤ 3 / 2 * nu - 1)
    (h2 : 3 / 2 * nu - 1 ≤ 3 / 2 * q ^ 2) (he : 0 < e) (heq : e ≤ q) :
    ∃ v : ZMod N → K, (∀ j, 1 - 2 * e ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk3Final nu v j := by
  have hN' : (7 : ℤ) ≤ N := by exact_mod_cast hN
  have Q0 : 0 < q ^ 2 := by positivity
  have Q1 : q ^ 2 ≤ 1 / 256 := (pow_le_pow_left₀ hq.le hq1 2).trans (by norm_num)
  have n1 : 2 / 3 < nu := by linarith
  have n2 : nu ≤ 171 / 255 := by linarith
  obtain ⟨s, d, y, w, s0, s1, hd, hy, hw, hdy, hy1, hyw, d1, d2, g1, g2⟩ := rk3_numbers_first hq hq1 n1 n2 he heq
  obtain ⟨Y, hY⟩ : ∃ Y, 4 * Y = nu * (17 / 16 * d ^ 2 + (y / 2 - d) ^ 2 / 4) - d * (3 / 2 * nu - 1) :=
    ⟨(nu * (17 / 16 * d ^ 2 + (y / 2 - d) ^ 2 / 4) - d * (3 / 2 * nu - 1)) / 4, by ring⟩
  obtain ⟨hDY, hY1, hpos⟩ := rk3_numbers_second hq hq1 n1 n2 h1 h2 he heq d1 d2 g1 g2 rfl hY
  refine ⟨dip e (e + s), fun j => ?_, ⟨((-2 : ℤ) : ZMod N), ?_⟩, ((-2 : ℤ) : ZMod N), ?_⟩
  · have := dip_bounds he.le (by linarith : e ≤ e + s) j
    exact ⟨by linarith [this.1], this.2⟩
  · exact dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)
  · exact rk3_dip hN (by linarith) s0 s1 (by linarith) hd hy hw hdy hy1 hyw rfl hY hDY hY1 hpos

/-- SSP-RK3 leaves the range at `nu = 2(1+q^2)/3` for every `0 < q <= 1/16`, over any ordered field. Every `0 < e <= q`
works, with data in `[1-2e, 1]`. -/
theorem rk3_fails_param {q e : K} (hN : 7 ≤ N) (hq : 0 < q) (hq1 : q ≤ 1 / 16) (he : 0 < e) (heq : e ≤ q) :
    ∃ v : ZMod N → K, (∀ j, 1 - 2 * e ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk3Final (2 * (1 + q ^ 2) / 3) v j :=
  rk3_fails_near hN hq hq1 (by linarith) (by linarith [sq_nonneg q]) he heq

/-- In an Archimedean field a positive `x` has `q` with `q^2 <= x <= 3/2 q^2`: no root is needed. -/
theorem near_root [Archimedean K] {x : K} (hx : 0 < x) : ∃ q : K, 0 < q ∧ q ^ 2 ≤ x ∧ x ≤ 3 / 2 * q ^ 2 := by
  -- `n^2 x >= 25`, and `m` is the last whole number with `m^2 <= n^2 x`, so `m >= 5`
  obtain ⟨n, hn⟩ := exists_nat_gt (25 / x)
  have n0 : 0 < (n : K) := lt_trans (by positivity) hn
  have n1 : (1 : K) ≤ n := by exact_mod_cast Nat.pos_of_ne_zero (by rintro rfl; simp at n0)
  have hnx : 25 ≤ (n : K) ^ 2 * x := by
    have a1 : 25 < n * x := (div_lt_iff₀ hx).1 hn
    nlinarith [mul_le_mul_of_nonneg_right n1 (by linarith : 0 ≤ (n : K) * x)]
  have hex : ∃ m : ℕ, (n : K) ^ 2 * x < ((m : K) + 1) ^ 2 := by
    obtain ⟨m, hm⟩ := exists_nat_gt ((n : K) ^ 2 * x)
    exact ⟨m, by nlinarith [(Nat.cast_nonneg m : (0 : K) ≤ m)]⟩
  classical
  obtain ⟨m, hm, hmin⟩ : ∃ m : ℕ, (n : K) ^ 2 * x < ((m : K) + 1) ^ 2 ∧
      ∀ i < m, ¬(n : K) ^ 2 * x < ((i : K) + 1) ^ 2 := ⟨Nat.find hex, Nat.find_spec hex, fun i hi => Nat.find_min hex hi⟩
  have m5 : 5 ≤ m := by
    by_contra h
    have : (m : K) ≤ 4 := by exact_mod_cast (by omega : m ≤ 4)
    nlinarith [(Nat.cast_nonneg m : (0 : K) ≤ m)]
  have m5' : (5 : K) ≤ m := by exact_mod_cast m5
  have hm' : (m : K) ^ 2 ≤ (n : K) ^ 2 * x := by
    have := not_lt.1 (hmin (m - 1) (by omega))
    rwa [Nat.cast_sub (by omega), Nat.cast_one, sub_add_cancel] at this
  have N0 : 0 < (n : K) ^ 2 := by positivity
  refine ⟨m / n, by positivity, ?_, ?_⟩
  · rw [div_pow, div_le_iff₀ N0]; linarith
  · rw [div_pow, ← mul_div_assoc, le_div_iff₀ N0]
    nlinarith

/-! #### Every `nu` between `2/3` and 1, both excluded

Three ranges: up to `2/3 + 1/384` (`rk3_fails_near`), from there to `17/25` (`rk3_fails_mid`, the first pattern with two equal
cells) and from `17/25` to 1, 1 excluded (`rk3_fails_high`, the second pattern). -/

/-- SSP-RK3 for `2/3 + 1/384 <= nu <= 17/25`: two equal cells `1-e`, any `0 < e <= 1/50`. -/
theorem rk3_fails_mid {nu e : K} (hN : 7 ≤ N) (h1 : 2 / 3 + 1 / 384 ≤ nu) (h2 : nu ≤ 17 / 25) (he : 0 < e) (he1 : e ≤ 1 / 50) :
    1 < rk3Final nu (dip e (e + 0) : ZMod N → K) ((-2 : ℤ) : ZMod N) := by
  have n0 : 0 < nu := by linarith
  have E0 : 0 < e ^ 2 := by positivity
  have E1 : e ^ 2 ≤ 1 / 50 * e := by rw [sq]; exact mul_le_mul_of_nonneg_right he1 he.le
  -- `x = nu e` and `X = nu e^2`
  obtain ⟨x, hx⟩ : ∃ x, x = nu * e := ⟨_, rfl⟩
  have x0 : 0 < x := by rw [hx]; exact mul_pos n0 he
  have x1 : x ≤ 17 / 25 * e := by rw [hx]; exact mul_le_mul_of_nonneg_right h2 he.le
  have x2 : (2 / 3 + 1 / 384) * e ≤ x := by rw [hx]; exact mul_le_mul_of_nonneg_right h1 he.le
  obtain ⟨X, hX⟩ : ∃ X, X = nu * e ^ 2 := ⟨_, rfl⟩
  have X0 : 0 < X := by rw [hX]; exact mul_pos n0 E0
  have X1 : X ≤ 17 / 25 * (1 / 50 * e) := by rw [hX]; exact mul_le_mul h2 E1 E0.le (by norm_num)
  have xx : x ^ 2 ≤ (17 / 1250) ^ 2 := pow_le_pow_left₀ x0.le (by linarith) 2
  -- `4Y = X T`, and `T` is between `1/1000` and `6/1000`
  obtain ⟨T, hT⟩ : ∃ T, T = 17 / 256 * x ^ 2 + ((1 - nu) / 2 - x / 8) ^ 2 / 4 - (3 / 2 * nu - 1) / 4 := ⟨_, rfl⟩
  have t1 : (79 / 500) ^ 2 ≤ ((1 - nu) / 2 - x / 8) ^ 2 := pow_le_pow_left₀ (by norm_num) (by linarith) 2
  have t2 : ((1 - nu) / 2 - x / 8) ^ 2 ≤ (1 / 6 - 1 / 768) ^ 2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
  have T1 : 1 / 1000 ≤ T := by rw [hT]; linarith [sq_nonneg x]
  have T2 : T ≤ 6 / 1000 := by rw [hT]; linarith
  have TT : T ^ 2 ≤ (6 / 1000) ^ 2 := pow_le_pow_left₀ (by linarith) T2 2
  have XT : X * T ≤ X * (6 / 1000) := mul_le_mul_of_nonneg_left T2 X0.le
  have XT' : X * (1 / 1000) ≤ X * T := mul_le_mul_of_nonneg_left T1 X0.le
  have Xx := mul_le_mul_of_nonneg_left xx X0.le
  refine rk3_dip (d := X / 4) (y := e - x + X / 4) (w := e - X / 4) (D := X * x ^ 2 / 1024) (Y := X * T / 4) hN n0.le le_rfl he.le
    (by linarith) (by rw [hX]; ring) (by rw [hX, hx]; ring) (by rw [hX]; ring) (by linarith) (by linarith) (by linarith)
    (by rw [hX, hx]; ring) (by rw [hT, hX, hx]; ring) (by linarith) (by linarith) ?_
  -- take the common factor `X x^2` out of both sides
  have k1 : nu * (17 / 16 * (X * x ^ 2 / 1024) ^ 2 + (X * T / 4) ^ 2 / 4)
      = X * x ^ 2 * (17 / 16 * (X * nu * x ^ 2 / 1024 ^ 2) + T ^ 2 / 64) := by rw [hX, hx]; ring
  have k2 : X * nu * x ^ 2 ≤ 1 * 1 * (17 / 1250) ^ 2 :=
    mul_le_mul (mul_le_mul (by linarith) (by linarith) n0.le zero_le_one) xx (by positivity) (by norm_num)
  have k3 : X * x ^ 2 / 1024 * (3 / 2 * nu - 1) = X * x ^ 2 * ((3 / 2 * nu - 1) / 1024) := by ring
  rw [k1, k3]
  exact mul_lt_mul_of_pos_left (by linarith) (by positivity)

/-! #### The second pattern: `u_R` is at least as high as `u_P` after stage 1

`rk3_dip` needs `2d <= y`. For larger `nu` we choose the dip so that `0 <= y <= d` and `y <= w` instead: after stage 1 the cell 0
is at least as high as the cells `-1` and `1`, the cells `-1` and `0` have slope 0, and stage 2 takes four times as much from the
cell `-2` as in `rk3_dip` at the same `nu` and `d`. -/

/-- Flux at a rise `0 <= a <= b`. -/
theorem flux_up {a b : K} (ha : 0 ≤ a) (h : a ≤ b) : flux a b = (a ^ 2 + b ^ 2) / 4 - b * (b - a) / 2 := by
  rw [flux, abs_of_nonneg ha, abs_of_nonneg (ha.trans h), max_eq_right h]

/-- One stage in the cell `1-d` that is not above its neighbours. -/
theorem step_low {lam d y w : K} (hd : 0 ≤ d) (hd1 : d ≤ 1) (hyd : y ≤ d) (hyw : y ≤ w) :
    step lam 1 1 (1 - d) (1 - y) (1 - w) = 1 - ((1 - lam) * d + lam * (y * (2 * d - y)) / 4) := by
  have sP : minmod (1 - d - 1) (1 - y - (1 - d)) = 0 := minmod_opposite (mul_nonpos_of_nonpos_of_nonneg (by linarith) (by linarith))
  have sR : minmod (1 - y - (1 - d)) (1 - w - (1 - y)) = 0 :=
    minmod_opposite (mul_nonpos_of_nonneg_of_nonpos (by linarith) (by linarith))
  rw [step, rightFace_flat', rightFace, leftFace, leftFace, sP, sR, zero_div, sub_zero, sub_zero, add_zero,
    flux_up (by linarith) (by linarith), flux_down (by linarith) (by linarith)]
  ring

/-- One stage in the cell `1-y` that is not below its neighbours: its value does not grow. -/
theorem step_top {lam d y w : K} (c : K) (hl : 0 ≤ lam) (hd1 : d ≤ 1) (hyd : y ≤ d) (hyw : y ≤ w) (hw1 : w ≤ 1) :
    step lam 1 (1 - d) (1 - y) (1 - w) c ≤ 1 - y := by
  have sR : minmod (1 - y - (1 - d)) (1 - w - (1 - y)) = 0 :=
    minmod_opposite (mul_nonpos_of_nonneg_of_nonpos (by linarith) (by linarith))
  obtain ⟨L, hL⟩ : ∃ L, L = leftFace (1 - y) (1 - w) c := ⟨_, rfl⟩
  have sW := minmod_left_nonpos (c - (1 - w)) (by linarith : 1 - w - (1 - y) ≤ 0)
  have L0 : 0 ≤ L := by rw [hL, leftFace]; linarith
  have L1 : L ≤ 1 - y := by rw [hL, leftFace]; linarith
  -- the right face `F` of the cell `1-d` is at most `1-y`: the slope is 0 for `d >= 0`, and at most `d-y` for `d <= 0`
  obtain ⟨F, hF⟩ : ∃ F, F = rightFace 1 (1 - d) (1 - y) := ⟨_, rfl⟩
  have fl : flux F (1 - y) ≤ (1 - y) ^ 2 / 2 := by
    rcases le_total 0 d with hd | hd
    · have sP : minmod (1 - d - 1) (1 - y - (1 - d)) = 0 :=
        minmod_opposite (mul_nonpos_of_nonpos_of_nonneg (by linarith) (by linarith))
      rw [hF, rightFace, sP, zero_div, add_zero, flux_up (by linarith) (by linarith)]
      nlinarith [mul_nonneg (by linarith : 0 ≤ 1 - d) (sub_nonneg.2 hyd), mul_nonneg (by linarith : 0 ≤ 1 - y) (sub_nonneg.2 hyd)]
    · have sP := minmod_left (1 - y - (1 - d)) (by linarith : 0 ≤ 1 - d - 1)
      have sP' := minmod_right (1 - d - 1) (by linarith : 0 ≤ 1 - y - (1 - d))
      have F0 : 0 ≤ F := by rw [hF, rightFace]; linarith
      have F1 : F ≤ 1 - y := by rw [hF, rightFace]; linarith
      rw [flux_up F0 F1]
      nlinarith [mul_nonneg F0 (sub_nonneg.2 F1), mul_nonneg (by linarith : 0 ≤ 1 - y) (sub_nonneg.2 F1)]
  have fr : (1 - y) ^ 2 / 2 ≤ flux (rightFace (1 - d) (1 - y) (1 - w)) L := by
    rw [rightFace, sR, zero_div, add_zero, flux_down L0 L1]
    linarith [sq_nonneg (1 - y - L)]
  have hf : leftFace (1 - d) (1 - y) (1 - w) = 1 - y := by rw [leftFace, sR, zero_div, sub_zero]
  rw [step, ← hL, ← hF, hf]
  linarith [mul_le_mul_of_nonneg_left (fl.trans fr) hl]

/-- `rk3_dip` for the second pattern, `0 <= y <= d`, with the same letters (distances below 1). The bound on
`2Y - D` gives the exact slope of the cell `-1` in stage 3. -/
theorem rk3_dip_low {nu e s d y w D Y : K} (hN : 7 ≤ N) (hnu : 0 ≤ nu) (hs : 0 ≤ s) (hse : s ≤ e) (hz : e + s ≤ 1)
    (hd : d = nu * (e - s / 2) ^ 2 / 4)
    (hy : y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4))
    (hw : w = e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16))
    (hy0 : 0 ≤ y) (hyd : y ≤ d) (hd1 : d ≤ 1) (hyw : y ≤ w) (hw1 : w ≤ 1)
    (hD : D = nu * d ^ 2 / 16) (hY : 4 * Y = (1 - nu) * d + nu * (y * (2 * d - y)) / 4)
    (hDY : 2 * D ≤ Y) (hY1 : Y ≤ 1) (hYe : 2 * Y - D ≤ 3 / 4 * e)
    (hpos : nu * (17 / 16 * D ^ 2 + (Y / 2 - D) ^ 2 / 4) < D * (3 / 2 * nu - 1)) :
    1 < rk3Final nu (dip e (e + s) : ZMod N → K) ((-2 : ℤ) : ZMod N) := by
  have hd0 : 0 ≤ d := by rw [hd]; positivity
  have hD0 : 0 ≤ D := by rw [hD]; positivity
  obtain ⟨v, hv⟩ : ∃ v : ZMod N → K, v = dip e (e + s) := ⟨_, rfl⟩
  have v0 : v ((0 : ℤ) : ZMod N) = 1 - e := by rw [hv]; exact dip_zero _ _
  obtain ⟨⟨m1, m2, m3, m4⟩, ⟨a3, a2, a1, a0, b1⟩, e4, e3⟩ := rk3_dip_stages hN hnu hs hse hz hd hy hw hv
  rw [← hv]
  -- stage 2
  have sd : minmod (1 - d - 1) (1 - y - (1 - d)) = -0 := by
    rw [neg_zero]; exact minmod_opposite (mul_nonpos_of_nonpos_of_nonneg (by linarith) (by linarith))
  obtain ⟨W, hW⟩ : ∃ W : ZMod N → K, W = fun k => 3 / 4 * v k + 1 / 4 * euler nu (euler nu v) k := ⟨_, rfl⟩
  have c4 : W ((-4 : ℤ) : ZMod N) ≤ 1 := by
    simp only [hW, m4]
    exact average_le e4
  have c3 : W ((-3 : ℤ) : ZMod N) = 1 := by
    simp only [hW, m3, e3]; ring
  have c2 : W ((-2 : ℤ) : ZMod N) = 1 - D := by
    have h : euler nu (euler nu v) ((-2 : ℤ) : ZMod N) = step nu (euler nu v ((-4 : ℤ) : ZMod N)) (euler nu v ((-3 : ℤ) : ZMod N))
      (euler nu v ((-2 : ℤ) : ZMod N)) (euler nu v ((-1 : ℤ) : ZMod N)) (euler nu v ((0 : ℤ) : ZMod N)) := euler_at nu _ (-2)
    rw [a2, a3, a1, a0, step_before _ sd (by linarith) (by linarith)] at h
    simp only [hW, m2, h, hD]; ring
  have c1 : W ((-1 : ℤ) : ZMod N) = 1 - Y := by
    have h : euler nu (euler nu v) ((-1 : ℤ) : ZMod N) = step nu (euler nu v ((-3 : ℤ) : ZMod N)) (euler nu v ((-2 : ℤ) : ZMod N))
      (euler nu v ((-1 : ℤ) : ZMod N)) (euler nu v ((0 : ℤ) : ZMod N)) (euler nu v ((1 : ℤ) : ZMod N)) := euler_at nu _ (-1)
    rw [a2, a3, a1, a0, b1, step_low hd0 hd1 hyd hyw] at h
    simp only [hW, m1, h]
    linear_combination hY / 4
  have c0 : W ((0 : ℤ) : ZMod N) ≤ 1 - 3 / 4 * e := by
    have h : euler nu (euler nu v) ((0 : ℤ) : ZMod N) = step nu (euler nu v ((-2 : ℤ) : ZMod N)) (euler nu v ((-1 : ℤ) : ZMod N))
      (euler nu v ((0 : ℤ) : ZMod N)) (euler nu v ((1 : ℤ) : ZMod N)) (euler nu v ((2 : ℤ) : ZMod N)) := euler_at nu _ 0
    have h' := step_top (euler nu v ((2 : ℤ) : ZMod N)) hnu hd1 hyd hyw hw1
    rw [a2, a1, a0, b1] at h
    rw [← h] at h'
    have g : ∀ E, E ≤ 1 - y → 3 / 4 * (1 - e) + 1 / 4 * E ≤ 1 - 3 / 4 * e := fun E hE => by linarith only [hE, hy0]
    simp only [hW, v0]
    exact g _ h'
  -- stage 3
  have h : euler nu W ((-2 : ℤ) : ZMod N) = step nu (W ((-4 : ℤ) : ZMod N)) (W ((-3 : ℤ) : ZMod N)) (W ((-2 : ℤ) : ZMod N))
    (W ((-1 : ℤ) : ZMod N)) (W ((0 : ℤ) : ZMod N)) := euler_at nu _ (-2)
  have g0 : ∀ x, x ≤ 1 - 3 / 4 * e → Y - D ≤ 1 - Y - x := fun x hx => by linarith only [hx, hYe]
  have hr' : minmod (1 - Y - (1 - D)) (W ((0 : ℤ) : ZMod N) - (1 - Y)) = -(Y - D) := by
    have e1 : 1 - Y - (1 - D) = -(Y - D) := by ring
    have e2 : W ((0 : ℤ) : ZMod N) - (1 - Y) = -(1 - Y - W ((0 : ℤ) : ZMod N)) := by ring
    rw [e1, e2, minmod_down (by linarith only [hDY, hD0]) (g0 _ c0)]
  rw [c3, c2, c1, step_after c4 hD0 hDY hY1 hr' (by linarith only [hDY, hD0]) le_rfl] at h
  have g : Y - (Y - D) / 2 - 3 / 2 * D = Y / 2 - D := by ring
  have hf : rk3Final nu v ((-2 : ℤ) : ZMod N) = 1 / 3 * v ((-2 : ℤ) : ZMod N) + 2 / 3 * euler nu W ((-2 : ℤ) : ZMod N) := by
    rw [hW]; rfl
  rw [g] at h
  rw [hf, m2, h]
  linarith

/-- The slope ratio for `17/25 <= nu < 1`: `k = p - t` with `p = 2 nu - 1` and `t = nu a (1 + (1-nu)^2/2 - 3p^2/4)`. The last two
bounds become `0 <= y <= d`. -/
theorem high_ratio {nu a : K} (h1 : 17 / 25 ≤ nu) (h2 : nu < 1) (ha : 0 < a) (ha1 : a ≤ 2 / 125) :
    ∃ k p t : K, p = 2 * nu - 1 ∧ t = nu * a * (1 + (1 - nu) ^ 2 / 2 - 3 / 4 * p ^ 2) ∧ k = p - t ∧ 1 / 3 ≤ k ∧ k ≤ 1 ∧
      0 ≤ p ^ 2 / 8 + (t + 3 * (t * p)) / 8 - 3 / 16 * t ^ 2 ∧
      p ^ 2 / 8 + (t + 3 * (t * p)) / 8 - 3 / 16 * t ^ 2 ≤ k ^ 2 / 4 := by
  have n0 : 0 < nu := by linarith
  obtain ⟨p, hp⟩ : ∃ p, p = 2 * nu - 1 := ⟨_, rfl⟩
  have p1 : 9 / 25 ≤ p := by linarith
  have p2 : p < 1 := by linarith
  have pp1 : (9 / 25) ^ 2 ≤ p ^ 2 := pow_le_pow_left₀ (by norm_num) p1 2
  have pp2 : p ^ 2 ≤ 1 := pow_le_one₀ (by linarith) p2.le
  obtain ⟨C, hC⟩ : ∃ C, C = 1 + (1 - nu) ^ 2 / 2 - 3 / 4 * p ^ 2 := ⟨_, rfl⟩
  have rr : (1 - nu) ^ 2 ≤ (8 / 25) ^ 2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
  have C0 : 0 ≤ C := by rw [hC]; linarith only [sq_nonneg (1 - nu), pp2]
  have C1 : C ≤ 1 := by rw [hC]; linarith only [rr, pp1]
  have na : nu * a ≤ 2 / 125 := by linarith only [mul_le_mul_of_nonneg_right h2.le ha.le, ha1]
  have na0 : 0 ≤ nu * a := (mul_pos n0 ha).le
  obtain ⟨t, ht⟩ : ∃ t, t = nu * a * C := ⟨_, rfl⟩
  have t0 : 0 ≤ t := by rw [ht]; exact mul_nonneg na0 C0
  have t1 : t ≤ 2 / 125 := by
    rw [ht]; linarith only [mul_le_mul_of_nonneg_left C1 na0, na]
  have tt : t ^ 2 ≤ 2 / 125 * t := by rw [sq]; exact mul_le_mul_of_nonneg_right t1 t0
  have tp : t * p ≤ t * 1 := mul_le_mul_of_nonneg_left p2.le t0
  have tp0 : 0 ≤ t * p := mul_nonneg t0 (by linarith)
  refine ⟨p - t, p, t, hp, by rw [ht, hC], rfl, by linarith only [p1, t1], by linarith only [p2, t0], ?_, ?_⟩
  · linarith only [pp1, t0, tp0, tt, t1]
  · have : (p - t) ^ 2 = p ^ 2 - 2 * (t * p) + t ^ 2 := by ring
    rw [this]
    linarith only [pp1, tp, t1, sq_nonneg t]

/-- The distance `w` of the cell 1 below 1 after stage 1 is between `a^2/4` and 1, for `0 <= nu <= 1`; `a = e + s/2`. -/
theorem high_second {nu a e s : K} (n0 : 0 ≤ nu) (h2 : nu ≤ 1) (ha : 0 < a) (ha1 : a ≤ 2 / 125) (s0 : 0 ≤ s) (s1 : s ≤ a)
    (es : e + s / 2 = a) :
    a ^ 2 / 4 ≤ e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16) ∧
      e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16) ≤ 1 := by
  have A1 : a ^ 2 ≤ 2 / 125 * a := by rw [sq]; exact mul_le_mul_of_nonneg_right ha1 ha.le
  have ns : nu * (s / 2) ≤ 1 * (s / 2) := mul_le_mul_of_nonneg_right h2 (by linarith only [s0])
  have ns0 : 0 ≤ nu * (s / 2) := mul_nonneg n0 (by linarith only [s0])
  have e0 : e + s = a + s / 2 := by linarith only [es]
  have ss : s ^ 2 ≤ a ^ 2 := pow_le_pow_left₀ s0 s1 2
  have as : (a + s / 2) ^ 2 ≤ (2 * a) ^ 2 := pow_le_pow_left₀ (by linarith only [ha, s0]) (by linarith only [ha, s1]) 2
  have w1 : nu * (a ^ 2 / 2 + s ^ 2 / 16) ≤ 1 * (a ^ 2 / 2 + s ^ 2 / 16) := mul_le_mul_of_nonneg_right h2 (by positivity)
  have w2 : 0 ≤ nu * ((a + s / 2) ^ 2 / 4) := by positivity
  have w3 : nu * ((a + s / 2) ^ 2 / 4) ≤ 1 * ((a + s / 2) ^ 2 / 4) := mul_le_mul_of_nonneg_right h2 (by positivity)
  have w4 : 0 ≤ nu * (a ^ 2 / 2 + s ^ 2 / 16) := by positivity
  rw [es, e0]
  constructor
  · linarith only [A1, ns, ss, w1, w2, ha]
  · linarith only [A1, ns0, as, w3, w4, ha, ha1, s1]

/-- The numbers of the first stage of SSP-RK3 for `17/25 <= nu < 1` and any `0 < a <= 2/125` (`rk3_fails_high` asks for
`a <= (1-nu)/20`, which is at most that). The proof chooses `e + s/2 = a` and `e - s/2 = a k` with the `k`, `p`, `t` of `high_ratio`;
then `y = nu a^2 (p^2/8 + t (1+3p)/8 - 3t^2/16)`. -/
theorem rk3_numbers_high {nu a : K} (h1 : 17 / 25 ≤ nu) (h2 : nu < 1) (ha : 0 < a) (ha1 : a ≤ 2 / 125) :
    ∃ e s d y w, 0 ≤ s ∧ s ≤ e ∧ e + s ≤ 2 * a ∧ 2 / 3 * a ≤ e ∧ d = nu * (e - s / 2) ^ 2 / 4 ∧
      y = e - nu * (e + s / 2) + nu * ((e + s / 2) ^ 2 / 2 + s ^ 2 / 16 - (e - s / 2) ^ 2 / 4) ∧
      w = e + s - nu * (s / 2) + nu * ((e + s) ^ 2 / 4 - (e + s / 2) ^ 2 / 2 - s ^ 2 / 16) ∧
      0 ≤ y ∧ y ≤ d ∧ 0 < d ∧ d ≤ a ^ 2 / 4 ∧ y ≤ w ∧ w ≤ 1 := by
  have n0 : 0 < nu := by linarith
  have A0 : 0 < a ^ 2 := by positivity
  obtain ⟨k, p, t, hp, ht, hk, k0, k1, q0, q1⟩ := high_ratio h1 h2 ha ha1
  have kk : k ^ 2 ≤ 1 := pow_le_one₀ (by linarith only [k0]) k1
  have ak0 : a * (1 / 3) ≤ a * k := mul_le_mul_of_nonneg_left k0 ha.le
  have ak1 : a * k ≤ a * 1 := mul_le_mul_of_nonneg_left k1 ha.le
  have nA : 0 < nu * a ^ 2 := mul_pos n0 A0
  have d1 : nu * a ^ 2 * (k ^ 2 / 4) ≤ a ^ 2 / 4 := by
    have := mul_le_mul (mul_le_mul_of_nonneg_right h2.le A0.le) kk (sq_nonneg k) (by positivity)
    linarith only [this]
  have yd := mul_le_mul_of_nonneg_left q1 nA.le
  obtain ⟨g1, g2⟩ := high_second (e := (a + a * k) / 2) (s := a - a * k) n0.le h2.le ha ha1 (by linarith only [ak1])
    (by linarith only [ak0, ha]) (by ring)
  refine ⟨(a + a * k) / 2, a - a * k, nu * a ^ 2 * (k ^ 2 / 4),
    nu * a ^ 2 * (p ^ 2 / 8 + (t + 3 * (t * p)) / 8 - 3 / 16 * t ^ 2), _, by linarith only [ak1], by linarith only [ak0],
    by linarith only [ak0, ha], by linarith only [ak0], by ring, ?_, rfl, mul_nonneg nA.le q0, yd,
    mul_pos nA (by have : 0 < k := by linarith only [k0]
                   positivity), d1, (yd.trans d1).trans g1, g2⟩
  rw [hp] at ht
  rw [hk, hp]
  linear_combination a / 2 * ht

/-- The last inequality of `rk3_dip_low` for `17/25 <= nu < 1`, with `r = 1 - nu`. -/
theorem high_overshoot {nu r c d D Y : K} (n0 : 0 < nu) (hr : r = 1 - nu) (r0 : 0 < r) (r1 : r ≤ 8 / 25) (d0 : 0 < d)
    (c0 : 0 ≤ c) (c1 : c ≤ 1 / 100) (hD : D = d * c / 16) (hDY : 2 * D ≤ Y) (hY : Y ≤ d * (r * (2 / 7))) (hc : c = nu * d) :
    nu * (17 / 16 * D ^ 2 + (Y / 2 - D) ^ 2 / 4) < D * (3 / 2 * nu - 1) := by
  have D0 : 0 ≤ D := by rw [hD]; positivity
  have g1 : (Y / 2 - D) ^ 2 ≤ (d * (r / 7)) ^ 2 :=
    pow_le_pow_left₀ (by linarith only [hDY]) (by linarith only [hY, D0]) 2
  have rr : r ^ 2 ≤ (8 / 25) ^ 2 := pow_le_pow_left₀ r0.le r1 2
  have cc : c ^ 2 ≤ (1 / 100) ^ 2 := pow_le_pow_left₀ c0 c1 2
  have g2 : 17 / 16 * D ^ 2 + (Y / 2 - D) ^ 2 / 4 ≤ d ^ 2 / 16 * (17 / 256 * c ^ 2 + 4 / 49 * r ^ 2) := by
    have e1 : d ^ 2 / 16 * (17 / 256 * c ^ 2 + 4 / 49 * r ^ 2) = 17 / 16 * D ^ 2 + (d * (r / 7)) ^ 2 / 4 := by rw [hD]; ring
    rw [e1]; linarith only [g1]
  have g3 : d ^ 2 / 16 * (17 / 256 * c ^ 2 + 4 / 49 * r ^ 2) < d ^ 2 / 16 * (3 / 2 * nu - 1) :=
    mul_lt_mul_of_pos_left (by linarith only [rr, cc, hr, r1]) (by positivity)
  have g4 := mul_lt_mul_of_pos_left (g2.trans_lt g3) n0
  have e2 : D * (3 / 2 * nu - 1) = nu * (d ^ 2 / 16 * (3 / 2 * nu - 1)) := by rw [hD, hc]; ring
  rw [e2]; exact g4

/-- SSP-RK3 for `17/25 <= nu < 1`: every `0 < a <= (1-nu)/20` works, with data in `[1-2a, 1]`. -/
theorem rk3_fails_high {nu a : K} (hN : 7 ≤ N) (h1 : 17 / 25 ≤ nu) (h2 : nu < 1) (ha : 0 < a) (ha1 : a ≤ (1 - nu) / 20) :
    ∃ e z : K, 0 ≤ e ∧ e ≤ z ∧ z ≤ 2 * a ∧ 1 < rk3Final nu (dip e z : ZMod N → K) ((-2 : ℤ) : ZMod N) := by
  have n0 : 0 < nu := by linarith
  have a1 : a ≤ 2 / 125 := by linarith
  obtain ⟨e, s, d, y, w, s0, s1, z1, e1, hd, hy, hw, y0, yd, d0, dA, yw, w1⟩ := rk3_numbers_high h1 h2 ha a1
  refine ⟨e, e + s, s0.trans s1, by linarith only [s0], z1, ?_⟩
  obtain ⟨r, hr⟩ : ∃ r, r = 1 - nu := ⟨_, rfl⟩
  have r0 : 0 < r := by linarith only [hr, h2]
  have r1 : r ≤ 8 / 25 := by linarith only [hr, h1]
  have A1 : a ^ 2 ≤ r / 20 * a := by rw [sq, hr]; exact mul_le_mul_of_nonneg_right ha1 ha.le
  have ar : r / 20 * a ≤ r / 20 * (2 / 125) := mul_le_mul_of_nonneg_left a1 (by linarith only [r0])
  have ar' : r * a ≤ 8 / 25 * a := mul_le_mul_of_nonneg_right r1 ha.le
  have dr : d ≤ r / 5000 := by linarith only [dA, A1, ar]
  have da : d ≤ a / 50 := by linarith only [dA, A1, ar', ha]
  -- `c = nu d`
  obtain ⟨c, hc⟩ : ∃ c, c = nu * d := ⟨_, rfl⟩
  have c0 : 0 < c := by rw [hc]; exact mul_pos n0 d0
  have c1 : c ≤ 1 * d := by rw [hc]; exact mul_le_mul_of_nonneg_right h2.le d0.le
  have q1 : y * (2 * d - y) ≤ d ^ 2 := by linarith only [sq_nonneg (d - y)]
  have q2 : nu * (y * (2 * d - y)) ≤ d * c := by
    have := mul_le_mul_of_nonneg_left q1 n0.le
    rw [hc]; linarith only [this]
  have q3 : 0 ≤ nu * (y * (2 * d - y)) := mul_nonneg n0.le (mul_nonneg y0 (by linarith only [yd, d0]))
  have dcr : d * c ≤ d * (r / 5000) := mul_le_mul_of_nonneg_left (by linarith only [c1, dr]) d0.le
  have dc0 : 0 < d * c := mul_pos d0 c0
  have drd : d * r ≤ d * (8 / 25) := mul_le_mul_of_nonneg_left r1 d0.le
  have dr0 : 0 < d * r := mul_pos d0 r0
  obtain ⟨Y, hY⟩ : ∃ Y, 4 * Y = d * r + nu * (y * (2 * d - y)) / 4 := ⟨(d * r + nu * (y * (2 * d - y)) / 4) / 4, by ring⟩
  obtain ⟨D, hD⟩ : ∃ D, D = d * c / 16 := ⟨_, rfl⟩
  have Y1 : Y ≤ d * (r * (2 / 7)) := by linarith only [hY, q2, dcr, dr0]
  have DY : 2 * D ≤ Y := by linarith only [hY, hD, q3, dcr, dr0]
  have D0 : 0 < D := by linarith only [hD, dc0]
  exact rk3_dip_low hN n0.le s0 s1 (by linarith only [z1, a1]) hd hy hw y0 yd (by linarith only [da, a1]) yw w1
    (by rw [hD, hc]; ring) (by rw [hY, hr]; ring) DY (by linarith only [Y1, drd, da, a1])
    (by linarith only [Y1, drd, da, e1, D0, ha])
    (high_overshoot n0 hr r0 r1 d0 c0.le (by linarith only [c1, dr, r1]) hD DY Y1 hc)

/-- SSP-RK3 at every single `2/3 < nu < 1`, with data as close to 1 as we like: for every `rho > 0` there are data in
`[1-rho, 1]` whose largest value is 1, and a final value above 1. Seven or more cells, any Archimedean ordered field. -/
theorem rk3_fails_close [Archimedean K] {nu rho : K} (hN : 7 ≤ N) (h : 2 / 3 < nu) (h1 : nu < 1) (hr : 0 < rho) :
    ∃ v : ZMod N → K, (∀ j, 1 - rho ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk3Final nu v j := by
  have hN' : (7 : ℤ) ≤ N := by exact_mod_cast hN
  have of_dip : ∀ e z : K, 0 ≤ e → e ≤ z → z ≤ rho → 1 < rk3Final nu (dip e z : ZMod N → K) ((-2 : ℤ) : ZMod N) →
      ∃ v : ZMod N → K, (∀ j, 1 - rho ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk3Final nu v j := fun e z e0 ez zr hf =>
    ⟨dip e z, fun j => ⟨by linarith [(dip_bounds e0 ez j).1], (dip_bounds e0 ez j).2⟩, ⟨((-2 : ℤ) : ZMod N),
      dip_one _ _ (by norm_num) (by norm_num) (by norm_num; omega) (by norm_num; omega)⟩, _, hf⟩
  rcases le_total nu (2 / 3 + 1 / 384) with c1 | c1
  · obtain ⟨q, q0, q1, q2⟩ := near_root (by linarith : 0 < 3 / 2 * nu - 1)
    have q3 : q ≤ 1 / 16 := by
      by_contra hc
      nlinarith [not_le.1 hc]
    obtain ⟨v, hv, h2, h3⟩ := rk3_fails_near hN q0 q3 q1 q2 (lt_min q0 (by linarith : 0 < rho / 2)) (min_le_left _ _)
    exact ⟨v, fun j => ⟨by linarith [(hv j).1, min_le_right q (rho / 2)], (hv j).2⟩, h2, h3⟩
  rcases le_total nu (17 / 25) with c2 | c2
  · have e0 : 0 < min (1 / 50) rho := lt_min (by norm_num) hr
    exact of_dip _ _ e0.le (by rw [add_zero]) (by rw [add_zero]; exact min_le_right _ _)
      (rk3_fails_mid hN c1 c2 e0 (min_le_left _ _))
  · obtain ⟨e, z, e0, ez, za, hf⟩ := rk3_fails_high (N := N) hN c2 h1 (lt_min (by linarith : 0 < (1 - nu) / 20)
      (by linarith : 0 < rho / 2)) (min_le_left _ _)
    exact of_dip e z e0 ez (by linarith [min_le_right ((1 - nu) / 20) (rho / 2)]) hf

/-- SSP-RK3 leaves the range for every `2/3 < nu < 1`, on seven or more cells, over any Archimedean ordered field (the rationals
and the reals among them): data in `[0, 1]` whose largest value is 1, and a final value above 1. -/
theorem rk3_fails [Archimedean K] {nu : K} (hN : 7 ≤ N) (h : 2 / 3 < nu) (h1 : nu < 1) :
    ∃ v : ZMod N → K, (∀ j, 0 ≤ v j ∧ v j ≤ 1) ∧ (∃ j, v j = 1) ∧ ∃ j, 1 < rk3Final nu v j := by
  obtain ⟨v, hv, h2, h3⟩ := rk3_fails_close (N := N) hN h h1 one_pos
  exact ⟨v, fun j => ⟨by linarith [(hv j).1], (hv j).2⟩, h2, h3⟩

/-! ### The step limit -/

theorem minmod_scale {M : K} (hM : 0 < M) (p q : K) : minmod (M * p) (M * q) = M * minmod p q := by
  have h1 : M * p * (M * q) ≤ 0 ↔ p * q ≤ 0 := by
    have : M * p * (M * q) = M ^ 2 * (p * q) := by ring
    rw [this]
    refine ⟨fun h => ?_, mul_nonpos_of_nonneg_of_nonpos (by positivity)⟩
    by_contra hc
    exact absurd (mul_pos (pow_pos hM 2) (not_le.1 hc)) (not_lt.2 h)
  have h2 : 0 < M * p ↔ 0 < p := mul_pos_iff_of_pos_left hM
  unfold minmod
  simp only [h1, h2]
  split_ifs
  · rw [mul_zero]
  · exact (mul_min_of_nonneg _ _ hM.le).symm
  · exact (mul_max_of_nonneg _ _ hM.le).symm

theorem flux_scale {M : K} (hM : 0 < M) (a b : K) : flux (M * a) (M * b) = M ^ 2 * flux a b := by
  rw [flux, flux, abs_mul, abs_mul, abs_of_pos hM, ← mul_max_of_nonneg _ _ hM.le]; ring

theorem rightFace_scale {M : K} (hM : 0 < M) (a b c : K) : rightFace (M * a) (M * b) (M * c) = M * rightFace a b c := by
  rw [rightFace, rightFace, ← mul_sub, ← mul_sub, minmod_scale hM]; ring

theorem leftFace_scale {M : K} (hM : 0 < M) (a b c : K) : leftFace (M * a) (M * b) (M * c) = M * leftFace a b c := by
  rw [leftFace, leftFace, ← mul_sub, ← mul_sub, minmod_scale hM]; ring

/-- Data `M` times as large behave like the old data at `M` times the step. -/
theorem euler_scale {M : K} (hM : 0 < M) (lam : K) (v : ZMod N → K) :
    euler lam (fun j => M * v j) = fun j => M * euler (lam * M) v j := by
  funext j
  simp only [euler, step, rightFace_scale hM, leftFace_scale hM, flux_scale hM]
  ring

theorem rk2Final_scale {M : K} (hM : 0 < M) (lam : K) (v : ZMod N → K) (j : ZMod N) :
    rk2Final lam (fun j => M * v j) j = M * rk2Final (lam * M) v j := by
  simp only [rk2Final, euler_scale hM]; ring

theorem rk3Final_scale {M : K} (hM : 0 < M) (lam : K) (v : ZMod N → K) (j : ZMod N) :
    rk3Final lam (fun j => M * v j) j = M * rk3Final (lam * M) v j := by
  have h : (fun k => 3 / 4 * (M * v k) + 1 / 4 * (M * euler (lam * M) (euler (lam * M) v) k))
      = fun k => M * (3 / 4 * v k + 1 / 4 * euler (lam * M) (euler (lam * M) v) k) := by funext k; ring
  simp only [rk3Final, euler_scale hM, h]; ring

theorem rk2Final_mirror (lam : K) (v : ZMod N → K) (j : ZMod N) :
    rk2Final lam (fun k => -v (-k)) j = -rk2Final lam v (-j) := by
  have h : ∀ w : ZMod N → K, euler lam (fun k => -w (-k)) = fun k => -euler lam w (-k) := fun w =>
    funext (euler_mirror lam w)
  simp only [rk2Final, h]; ring

theorem rk3Final_mirror (lam : K) (v : ZMod N → K) (j : ZMod N) :
    rk3Final lam (fun k => -v (-k)) j = -rk3Final lam v (-j) := by
  have h : ∀ w : ZMod N → K, euler lam (fun k => -w (-k)) = fun k => -euler lam w (-k) := fun w =>
    funext (euler_mirror lam w)
  have h' : ∀ w : ZMod N → K, (∀ i, w i = 3 / 4 * v i + 1 / 4 * euler lam (euler lam v) i) →
      (fun k => 3 / 4 * -v (-k) + 1 / 4 * euler lam (euler lam (fun k => -v (-k))) k) = fun k => -w (-k) := by
    intro w hw
    funext k; rw [h, h, hw]; ring
  obtain ⟨w, hw⟩ : ∃ w : ZMod N → K, w = fun i => 3 / 4 * v i + 1 / 4 * euler lam (euler lam v) i := ⟨_, rfl⟩
  rw [rk3Final, h' w (fun i => by rw [hw]), h, rk3Final, ← hw]; ring

theorem max_abs_pos {lo hi : K} (hlt : lo < hi) : 0 < max |lo| |hi| := by
  rcases eq_or_ne lo 0 with h0 | h0
  · exact lt_max_of_lt_right (abs_pos.2 (by rw [← h0]; exact hlt.ne'))
  · exact lt_max_of_lt_left (abs_pos.2 h0)

/-- From failing data near 1 to a given interval, at one given `lam`. `T` scales and mirrors like the Euler stage (`scale`,
`mirror`). If at `nu = lam * M`, `M = max |lo| |hi|`, there are data in `[1-(hi-lo)/M, 1]` with a value above 1, then `T lam` does
not keep `[lo, hi]`. -/
theorem leaves_of_failure {T : K → (ZMod N → K) → ZMod N → K} {lo hi lam : K} (hlt : lo < hi)
    (scale : ∀ M : K, 0 < M → ∀ lam v j, T lam (fun i => M * v i) j = M * T (lam * M) v j)
    (mirror : ∀ lam v j, T lam (fun k => -v (-k)) j = -T lam v (-j))
    (fails : ∃ v : ZMod N → K, (∀ j, 1 - (hi - lo) / max |lo| |hi| ≤ v j ∧ v j ≤ 1) ∧ ∃ j, 1 < T (lam * max |lo| |hi|) v j) :
    ¬∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) → ∀ j, lo ≤ T lam v j ∧ T lam v j ≤ hi := by
  intro hs
  obtain ⟨M, hMe⟩ : ∃ M, M = max |lo| |hi| := ⟨_, rfl⟩
  have hM : 0 < M := by rw [hMe]; exact max_abs_pos hlt
  -- data in `[M - (hi-lo), M]` with a value above `M`
  obtain ⟨v, hv, j, hj⟩ : ∃ v : ZMod N → K, (∀ j, M - (hi - lo) ≤ v j ∧ v j ≤ M) ∧ ∃ j, M < T lam v j := by
    rw [← hMe] at fails
    obtain ⟨v, hv, j, hj⟩ := fails
    refine ⟨fun i => M * v i, fun i => ⟨?_, ?_⟩, j, ?_⟩
    · have a := mul_le_mul_of_nonneg_left (hv i).1 hM.le
      rw [mul_sub, mul_one, mul_div_cancel₀ _ hM.ne'] at a
      exact a
    · have a := mul_le_mul_of_nonneg_left (hv i).2 hM.le
      rwa [mul_one] at a
    · rw [scale M hM]
      have a := mul_lt_mul_of_pos_left hj hM
      rwa [mul_one] at a
  rcases le_total (-lo) hi with h | h
  · have h1 : |lo| ≤ hi := abs_le.2 ⟨by linarith, hlt.le⟩
    rw [abs_of_nonneg ((abs_nonneg lo).trans h1), max_eq_right h1] at hMe
    exact absurd (hs v (fun i => ⟨by linarith [(hv i).1], (hv i).2.trans hMe.le⟩) j).2 (not_le.2 (by rw [← hMe]; exact hj))
  · have h1 : |hi| ≤ -lo := abs_le.2 ⟨by linarith, h⟩
    rw [abs_of_nonpos (by linarith [(abs_nonneg hi).trans h1] : lo ≤ 0), max_eq_left h1] at hMe
    have := hs (fun k => -v (-k)) (fun i => ⟨by linarith [(hv (-i)).2], by linarith [(hv (-i)).1]⟩) (-j)
    rw [mirror, neg_neg] at this
    linarith [this.1]

/-- From failing data near 1 to every interval, for one given `c`. Hypotheses: `T` scales and mirrors like the Euler stage
(`scale`, `mirror`); if this `c` is above `2/3`, then for every `r > 0` some `0 <= nu <= c` has data in `[1-r, 1]` with a value
above 1 (`fails`); and `T` keeps `[lo, hi]` up to the limit `c` (`hs`). Then `c <= 2/3`. The failure is assumed here; the step
limits below prove it for their `T`. -/
theorem limit_of_failure {T : K → (ZMod N → K) → ZMod N → K} {lo hi c : K} (hlt : lo < hi)
    (scale : ∀ M : K, 0 < M → ∀ lam v j, T lam (fun i => M * v i) j = M * T (lam * M) v j)
    (mirror : ∀ lam v j, T lam (fun k => -v (-k)) j = -T lam v (-j))
    (fails : 2 / 3 < c → ∀ r : K, 0 < r → ∃ nu, 0 ≤ nu ∧ nu ≤ c ∧ ∃ v : ZMod N → K, (∀ j, 1 - r ≤ v j ∧ v j ≤ 1) ∧
      ∃ j, 1 < T nu v j)
    (hs : ∀ lam, 0 ≤ lam → lam * max |lo| |hi| ≤ c → ∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) →
      ∀ j, lo ≤ T lam v j ∧ T lam v j ≤ hi) : c ≤ 2 / 3 := by
  by_contra hc
  rw [not_le] at hc
  have hM := max_abs_pos hlt
  obtain ⟨nu, n0, n1, v, hv, hj⟩ := fails hc ((hi - lo) / max |lo| |hi|) (div_pos (sub_pos.2 hlt) hM)
  have e1 : nu / max |lo| |hi| * max |lo| |hi| = nu := div_mul_cancel₀ _ hM.ne'
  exact leaves_of_failure hlt scale mirror ⟨v, hv, by rw [e1]; exact hj⟩ (hs _ (div_nonneg n0 hM.le) (e1.le.trans n1))

/-- Forward Euler, at least five cells: the largest step limit is `2/3`, on every interval `lo < hi`. -/
theorem euler_step_limit {lo hi c : K} (hN : 5 ≤ N) (hlt : lo < hi) (hc : 0 < c) :
    (∀ lam, 0 ≤ lam → lam * max |lo| |hi| ≤ c → ∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) →
      ∀ j, lo ≤ euler lam v j ∧ euler lam v j ≤ hi) ↔ c ≤ 2 / 3 := by
  refine ⟨fun hs => ?_, fun h lam hl hM v hv j => euler_range hl (hM.trans h) hv j⟩
  have hM := max_abs_pos hlt
  have e1 : c / max |lo| |hi| * max |lo| |hi| = c := div_mul_cancel₀ _ hM.ne'
  have hl := div_nonneg hc.le hM.le
  have := (euler_range_iff hN hlt hl).1 (hs _ hl e1.le)
  rwa [e1] at this

/-- The final value of SSP-RK2, at least five cells: the largest step limit is `2/3`, on every interval `lo < hi`. -/
theorem rk2_step_limit {lo hi c : K} (hN : 5 ≤ N) (hlt : lo < hi) (_hc : 0 < c) :
    (∀ lam, 0 ≤ lam → lam * max |lo| |hi| ≤ c → ∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) →
      ∀ j, lo ≤ rk2Final lam v j ∧ rk2Final lam v j ≤ hi) ↔ c ≤ 2 / 3 := by
  refine ⟨limit_of_failure hlt (fun M hM => rk2Final_scale hM) rk2Final_mirror (fun h r hr => ?_), fun h lam hl hM v hv j =>
    (rk2_range_written hl (hM.trans h) hv (fun _ => rfl) (fun _ => rfl) j).2⟩
  obtain ⟨e, he⟩ : ∃ e, e = min ((3 * c - 2) / 4) (min (1 / 10) (r / 2)) := ⟨_, rfl⟩
  have e0 : 0 < e := by rw [he]; exact lt_min (by linarith) (lt_min (by norm_num) (by linarith))
  have e1 : e ≤ (3 * c - 2) / 4 := he.le.trans (min_le_left _ _)
  have e2 : e ≤ 1 / 10 := he.le.trans ((min_le_right _ _).trans (min_le_left _ _))
  have e3 : e ≤ r / 2 := he.le.trans ((min_le_right _ _).trans (min_le_right _ _))
  obtain ⟨v, hv, -, hj⟩ := rk2_fails_near (N := N) (nu := (2 + 4 * e) / 3) hN e0 e2 (by ring)
  exact ⟨(2 + 4 * e) / 3, by linarith, by linarith, v, fun j => ⟨by linarith [(hv j).1], (hv j).2⟩, hj⟩

/-- The final value of SSP-RK3, at least seven cells: the largest step limit is `2/3`, on every interval `lo < hi`.

This is about a limit: above `2/3` some step within the limit fails for some data. That every single `nu = lam * M` in
`(2/3, 1)` fails is `rk3_range_iff`, over an Archimedean field. Grids of five and six cells are not covered. -/
theorem rk3_step_limit {lo hi c : K} (hN : 7 ≤ N) (hlt : lo < hi) (_hc : 0 < c) :
    (∀ lam, 0 ≤ lam → lam * max |lo| |hi| ≤ c → ∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) →
      ∀ j, lo ≤ rk3Final lam v j ∧ rk3Final lam v j ≤ hi) ↔ c ≤ 2 / 3 := by
  refine ⟨limit_of_failure hlt (fun M hM => rk3Final_scale hM) rk3Final_mirror (fun h r hr => ?_), fun h lam hl hM v hv j =>
    (rk3_range_written hl (hM.trans h) hv (fun _ => rfl) (fun _ => rfl) (fun _ => rfl) j).2.2⟩
  obtain ⟨q, hq⟩ : ∃ q, q = min (1 / 16) (3 / 2 * c - 1) := ⟨_, rfl⟩
  have q0 : 0 < q := by rw [hq]; exact lt_min (by norm_num) (by linarith)
  have q1 : q ≤ 1 / 16 := hq.le.trans (min_le_left _ _)
  have q2 : q ≤ 3 / 2 * c - 1 := hq.le.trans (min_le_right _ _)
  have q3 : q ^ 2 ≤ q := by nlinarith
  obtain ⟨v, hv, -, hj⟩ := rk3_fails_param (N := N) (q := q) (e := min q (r / 2)) hN q0 q1 (lt_min q0 (by linarith))
    (min_le_left _ _)
  have e3 := min_le_right q (r / 2)
  exact ⟨2 * (1 + q ^ 2) / 3, by positivity, by linarith, v, fun j => ⟨by linarith [(hv j).1], (hv j).2⟩, hj⟩

/-- SSP-RK3 at one given step, at least seven cells, any Archimedean ordered field, `lo < hi`: for `0 <= lam` and
`lam * max |lo| |hi| < 1`, the final value stays in `[lo, hi]` for all data in it iff `lam * max |lo| |hi| <= 2/3`. So every
single step number in `(2/3, 1)` fails, on every such interval. Nothing is said from 1 on, or on five or six cells. -/
theorem rk3_range_iff [Archimedean K] {lam lo hi : K} (hN : 7 ≤ N) (hlt : lo < hi) (hl : 0 ≤ lam) (h1 : lam * max |lo| |hi| < 1) :
    (∀ v : ZMod N → K, (∀ j, lo ≤ v j ∧ v j ≤ hi) → ∀ j, lo ≤ rk3Final lam v j ∧ rk3Final lam v j ≤ hi)
      ↔ lam * max |lo| |hi| ≤ 2 / 3 := by
  refine ⟨fun hs => ?_, fun h v hv j => (rk3_range_written hl h hv (fun _ => rfl) (fun _ => rfl) (fun _ => rfl) j).2.2⟩
  by_contra hc
  obtain ⟨v, hv, -, hj⟩ := rk3_fails_close (N := N) hN (not_le.1 hc) h1 (div_pos (sub_pos.2 hlt) (max_abs_pos hlt))
  exact leaves_of_failure hlt (fun M hM => rk3Final_scale hM) rk3Final_mirror ⟨v, hv, hj⟩ hs

end Final

end BurgersRange
