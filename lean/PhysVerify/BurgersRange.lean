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
# Burgers, half-minmod faces, Rusanov flux: one Euler stage keeps the range iff `lam * M <= 2/3`

The scheme and the proof are in research/burgers-muscl-range/RESULT.md. `flux` is the one of
research/muscl-hancock/lean/RusanovLimit.lean; the faces are not: here there is no half step in time.
Everything is over any linearly ordered field, so the statements hold for exact rationals; tests/test_burgers_range_seam.py
compares these definitions with the checker's step there.

* `stage_local`: if `lam * M <= 2/3`, the new value is between the least and the greatest of the three cells `i-1, i, i+1`.
* `stage_iff`: the five-cell range is kept for all data of size at most `M` iff `lam * M <= 2/3`.
* `euler_range_iff`: on a periodic grid of at least five cells, one Euler stage keeps `[lo, hi]` (`lo < hi`) for all data in it
  iff `lam * max |lo| |hi| <= 2/3`. The direction `euler_range` needs neither five cells nor `lo < hi`.
* `rk3_range`: on a periodic grid, every stage of SSP-RK3 keeps `[lo, hi]` if `lam * max |lo| |hi| <= 2/3`. Only this direction.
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

/-- One Euler stage with `lam * M <= 2/3`: the new value is within the range of the three cells `i-1, i, i+1`. -/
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

/-- One Euler stage keeps the range of the five cells, for all data of size at most `M`, exactly when `lam * M <= 2/3`. -/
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

/-- One Euler stage on a periodic grid of at least five cells keeps `[lo, hi]`, `lo < hi`, for all data in `[lo, hi]`,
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
`dt/dx * max |lo| |hi| <= 2/3`. -/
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

end BurgersRange
