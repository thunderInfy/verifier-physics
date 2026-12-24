import Mathlib.Data.Real.Basic
import Mathlib.Order.Interval.Set.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Algebra.Polynomial
import Mathlib.Topology.Instances.Real.Lemmas

/-!
# MUSCL-Hancock with the Godunov flux on Burgers: the step limit

The definitions copy section 1 of research/muscl-hancock/GODUNOV_LIMIT.md. They are over any ordered field, so the
same definition is run on rationals (against blind/scheme.py) and reasoned about on reals.

The proof follows `flux_B.proof` in research/muscl-hancock/blind/answer.json; "step n" below is its numbered step n.
Check it with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library,
so it does not move the Lean key. The output is in GodunovLimit.check.txt.
-/

namespace MusclHancock

section Scheme
variable {K : Type*} [Field K] [LinearOrder K]

/-- Half slope `h` of the cell with value `w`, left neighbour `v`, right neighbour `u`: zero unless the two differences
have the same strict sign; otherwise that sign times half the least of `theta |w - v|`, `theta |u - w|`, `|u - v| / 2`. -/
def halfSlope (theta v w u : K) : K :=
  if 0 < w - v ∧ 0 < u - w then
    min (min (theta * (w - v)) (theta * (u - w))) ((u - v) / 2) / 2
  else if w - v < 0 ∧ u - w < 0 then
    -(min (min (theta * (v - w)) (theta * (w - u))) ((v - u) / 2) / 2)
  else 0

/-- Value at the right face of the cell, after the half step. -/
def rightFace (theta lam v w u : K) : K := w + halfSlope theta v w u * (1 - lam * w)

/-- Value at the left face of the cell, after the half step. -/
def leftFace (theta lam v w u : K) : K := w - halfSlope theta v w u * (1 + lam * w)

/-- Godunov flux of `u_t + (u^2/2)_x = 0`; `a` is the value left of the face, `b` the value right of it. -/
def flux (a b : K) : K := max (max a 0 ^ 2) (min b 0 ^ 2) / 2

/-- New value of the middle cell `w` of the stencil `a, v, w, u, z`. -/
def step (theta lam a v w u z : K) : K :=
  w - lam * (flux (rightFace theta lam v w u) (leftFace theta lam w u z)
           - flux (rightFace theta lam a v w) (leftFace theta lam v w u))

end Scheme

/-- At this `theta` and `lam`, every stencil with values in `[-1, 1]` keeps the new value between its own least and
greatest value. -/
def StaysInRange (theta lam : ℝ) : Prop :=
  ∀ a v w u z : ℝ, |a| ≤ 1 → |v| ≤ 1 → |w| ≤ 1 → |u| ≤ 1 → |z| ≤ 1 →
    min a (min v (min w (min u z))) ≤ step theta lam a v w u z ∧
    step theta lam a v w u z ≤ max a (max v (max w (max u z)))

/-- `t` solves the equation that defines `t0`, in `[0, 1/4)`. -/
def IsT0 (theta t : ℝ) : Prop :=
  0 ≤ t ∧ t < 1 / 4 ∧ (1 + 2 * t - t ^ 2) * (1 + t) ^ 2 = theta * (1 + t ^ 2)

/-- The short form of beta. -/
noncomputable def D (t : ℝ) : ℝ := 1 - 4 * t ^ 2 / ((1 + 2 * t - t ^ 2) * (1 + t))

/-- The exact step limit. The root `t` exists, is unique, and gives the limit; nothing about it is assumed. -/
def ExactLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∃ t : ℝ, IsT0 theta t ∧ (∀ s, IsT0 theta s → s = t) ∧
      ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ min (D t) (4 - 2 * theta))

/-! ## The root t0 (step 4) -/

theorem sq_small {t : ℝ} (h0 : 0 ≤ t) (h4 : t < 1 / 4) : t ^ 2 ≤ 1 / 16 := by nlinarith

theorem one_le_q {t : ℝ} (h0 : 0 ≤ t) (h4 : t < 1 / 4) : 1 ≤ 1 + 2 * t - t ^ 2 := by
  linarith [mul_nonneg h0 (by linarith : 0 ≤ 2 - t)]

theorem exists_t0 {theta : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) : ∃ t, IsT0 theta t := by
  let p : ℝ → ℝ := fun t => (1 + 2 * t - t ^ 2) * (1 + t) ^ 2 - theta * (1 + t ^ 2)
  have hp : ContinuousOn p (Set.Icc 0 (1 / 4)) := by
    apply Continuous.continuousOn
    fun_prop
  have h0 : p 0 ≤ 0 := by simp only [p]; linarith
  have h4 : 0 < p (1 / 4) := by simp only [p]; linarith
  obtain ⟨t, ⟨ht0, ht4⟩, ht⟩ := intermediate_value_Icc (by norm_num) hp ⟨h0, h4.le⟩
  refine ⟨t, ht0, lt_of_le_of_ne ht4 ?_, by simp only [p] at ht; linarith⟩
  rintro rfl
  exact h4.ne' ht

theorem t0_unique {theta s t : ℝ} (hs : IsT0 theta s) (ht : IsT0 theta t) : s = t := by
  obtain ⟨s0, s4, es⟩ := hs
  obtain ⟨t0, t4, et⟩ := ht
  have key : (t - s) * (4 + 3 * (t + s) - (t + s) * (t ^ 2 + s ^ 2) - 4 * (t * s) - (t * s) ^ 2 * (t + s)) = 0 := by
    linear_combination (1 + s ^ 2) * et - (1 + t ^ 2) * es
  have hts : t * s ≤ 1 / 16 := by
    linarith [mul_le_mul t4.le s4.le s0 (by norm_num : (0 : ℝ) ≤ 1 / 4)]
  have hts0 : 0 ≤ t * s := by positivity
  have h1 : (t + s) * (t ^ 2 + s ^ 2) ≤ t + s := mul_le_of_le_one_right (by linarith)
    (by linarith [sq_small t0 t4, sq_small s0 s4])
  have h2 : (t * s) ^ 2 * (t + s) ≤ t + s := mul_le_of_le_one_left (by linarith) (pow_le_one₀ hts0 (by linarith))
  rcases mul_eq_zero.1 key with h | h <;> linarith

/-! ## The bound D (step 4, without derivatives) -/

/-- `D t` is the largest value of `1 - f`, in cleared form: the difference is a square times a positive factor. This
replaces the derivative of `f` in step 4. -/
theorem D_identity {theta t : ℝ} (ht : IsT0 theta t) (s : ℝ) :
    2 - (1 - 2 * s / theta) * (1 + s) ^ 2 - D t * (1 - s ^ 2) =
      2 / theta * (s - t) ^ 2 * (s + 2 * (1 + t) / (1 + t ^ 2)) := by
  obtain ⟨t0, t4, et⟩ := ht
  have hq : 0 < 1 + 2 * t - t ^ 2 := by linarith [one_le_q t0 t4]
  have h1 : 0 < 1 + t := by linarith
  have h2 : 0 < 1 + t ^ 2 := by positivity
  have e : theta = (1 + 2 * t - t ^ 2) * (1 + t) ^ 2 / (1 + t ^ 2) := by
    rw [eq_div_iff h2.ne']; exact et.symm
  have hq' := hq.ne'
  have h1' := h1.ne'
  have h2' := h2.ne'
  rw [e, D]
  field_simp
  ring

theorem D_le {theta t : ℝ} (hth : 0 < theta) (ht : IsT0 theta t) {s : ℝ} (hs : 0 ≤ s) :
    D t * (1 - s ^ 2) ≤ 2 - (1 - 2 * s / theta) * (1 + s) ^ 2 := by
  have h := D_identity ht s
  have t0 := ht.1
  have : 0 ≤ 2 / theta * (s - t) ^ 2 * (s + 2 * (1 + t) / (1 + t ^ 2)) := by positivity
  linarith

theorem D_at {theta t : ℝ} (ht : IsT0 theta t) :
    D t * (1 - t ^ 2) = 2 - (1 - 2 * t / theta) * (1 + t) ^ 2 := by
  have h := D_identity ht t
  rw [sub_self] at h
  linarith

theorem D_le_one {t : ℝ} (h0 : 0 ≤ t) (h4 : t < 1 / 4) : D t ≤ 1 := by
  have hq : 0 < 1 + 2 * t - t ^ 2 := by linarith [one_le_q h0 h4]
  have : 0 ≤ 4 * t ^ 2 / ((1 + 2 * t - t ^ 2) * (1 + t)) := by positivity
  unfold D; linarith

theorem half_le_D {t : ℝ} (h0 : 0 ≤ t) (h4 : t < 1 / 4) : 1 / 2 ≤ D t := by
  have hq : 1 ≤ 1 + 2 * t - t ^ 2 := one_le_q h0 h4
  have hb : 1 ≤ (1 + 2 * t - t ^ 2) * (1 + t) := one_le_mul_of_one_le_of_one_le hq (by linarith)
  have : 4 * t ^ 2 / ((1 + 2 * t - t ^ 2) * (1 + t)) ≤ 1 / 2 := by
    rw [div_le_iff₀ (by linarith)]; linarith [sq_small h0 h4]
  unfold D; linarith

/-- `1 - t0 / r < D` for `t0 > 0`, with `r = theta / 2`. -/
theorem lt_D {theta t : ℝ} (hth : 0 < theta) (h2 : theta ≤ 2) (ht : IsT0 theta t) (hpos : 0 < t) :
    1 - 2 * t / theta < D t := by
  have h := D_at ht
  have t4 := ht.2.1
  have hX : t ≤ 2 * t / theta := by rw [le_div_iff₀ hth]; linarith [mul_le_mul_of_nonneg_left h2 hpos.le]
  have hm : 0 < 1 - t ^ 2 := by linarith [sq_small ht.1 t4]
  have e : (D t - (1 - 2 * t / theta)) * (1 - t ^ 2) = 2 * (2 * t / theta * (1 + t) - t) := by linear_combination h
  have hr : 0 < 2 * t / theta * (1 + t) - t := by
    linarith [mul_pos (hpos.trans_le hX) hpos]
  have := pos_of_mul_pos_left (e ▸ (by linarith : 0 < 2 * (2 * t / theta * (1 + t) - t))) hm.le
  linarith

/-! ## Mirror and scaling (steps 2 and 3) -/

theorem halfSlope_mirror (theta v w u : ℝ) : halfSlope theta (-u) (-w) (-v) = halfSlope theta v w u := by
  have e1 : -w - -u = u - w := by ring
  have e2 : -v - -w = w - v := by ring
  have e3 : -v - -u = u - v := by ring
  have e4 : -u - -w = w - u := by ring
  have e5 : -w - -v = v - w := by ring
  have e6 : -u - -v = v - u := by ring
  simp only [halfSlope, e1, e2, e3, e4, e5, e6, and_comm (a := 0 < u - w), and_comm (a := u - w < 0),
    min_comm (theta * (u - w)), min_comm (theta * (w - u))]

theorem flux_mirror (a b : ℝ) : flux (-b) (-a) = flux a b := by
  have e1 : max (-b) 0 = -min b 0 := by rw [← neg_zero, max_neg_neg, neg_zero]
  have e2 : min (-a) 0 = -max a 0 := by rw [← neg_zero, min_neg_neg, neg_zero]
  rw [flux, flux, e1, e2, neg_sq, neg_sq, max_comm]

theorem step_mirror (theta lam a v w u z : ℝ) :
    step theta lam (-z) (-u) (-w) (-v) (-a) = -step theta lam a v w u z := by
  have hr : ∀ p q r : ℝ, rightFace theta lam (-r) (-q) (-p) = -leftFace theta lam p q r := by
    intro p q r; rw [rightFace, leftFace, halfSlope_mirror]; ring
  have hl : ∀ p q r : ℝ, leftFace theta lam (-r) (-q) (-p) = -rightFace theta lam p q r := by
    intro p q r; rw [rightFace, leftFace, halfSlope_mirror]; ring
  rw [step, step, hr, hr, hl, hl, flux_mirror, flux_mirror]; ring

theorem halfSlope_scale {c : ℝ} (hc : 0 < c) (theta v w u : ℝ) :
    halfSlope theta (c * v) (c * w) (c * u) = c * halfSlope theta v w u := by
  have e : ∀ p q : ℝ, c * p - c * q = c * (p - q) := fun p q => by ring
  have e1 : ∀ p : ℝ, theta * (c * p) = c * (theta * p) := fun p => by ring
  have e2 : ∀ p : ℝ, c * p / 2 = c * (p / 2) := fun p => by ring
  have hpos : ∀ p : ℝ, 0 < c * p ↔ 0 < p := fun p => mul_pos_iff_of_pos_left hc
  have hneg : ∀ p : ℝ, c * p < 0 ↔ p < 0 := fun p => by
    rw [← not_le, ← not_le, mul_nonneg_iff_of_pos_left hc]
  simp only [halfSlope, e, e1, e2, hpos, hneg, ← mul_min_of_nonneg _ _ hc.le]
  split_ifs <;> ring

theorem flux_scale {c : ℝ} (hc : 0 < c) (a b : ℝ) : flux (c * a) (c * b) = c ^ 2 * flux a b := by
  have e1 : max (c * a) 0 = c * max a 0 := by rw [mul_max_of_nonneg _ _ hc.le, mul_zero]
  have e2 : min (c * b) 0 = c * min b 0 := by rw [mul_min_of_nonneg _ _ hc.le, mul_zero]
  rw [flux, flux, e1, e2, mul_pow, mul_pow, ← mul_max_of_nonneg _ _ (sq_nonneg c)]; ring

/-- Step 2: on the data times `lam` the scheme runs with the step ratio 1. -/
theorem step_scale {lam : ℝ} (hl : 0 < lam) (theta a v w u z : ℝ) :
    step theta 1 (lam * a) (lam * v) (lam * w) (lam * u) (lam * z) = lam * step theta lam a v w u z := by
  have hr : ∀ p q r : ℝ, rightFace theta 1 (lam * p) (lam * q) (lam * r) = lam * rightFace theta lam p q r := by
    intro p q r; rw [rightFace, rightFace, halfSlope_scale hl]; ring
  have hf : ∀ p q r : ℝ, leftFace theta 1 (lam * p) (lam * q) (lam * r) = lam * leftFace theta lam p q r := by
    intro p q r; rw [leftFace, leftFace, halfSlope_scale hl]; ring
  rw [step, step, hr, hr, hf, hf, flux_scale hl, flux_scale hl]; ring

/-! ## At or below the limit: the parts (steps 3 and 6 to 10), at step ratio 1 -/

/-- The bounds on a half slope (step 3, last sentence), with the centred bound of step 8. -/
theorem halfSlope_cases {theta : ℝ} (hth : 0 ≤ theta) (v w u : ℝ) :
    halfSlope theta v w u = 0 ∨
    (v < w ∧ w < u ∧ 0 ≤ halfSlope theta v w u ∧ halfSlope theta v w u ≤ theta / 2 * (w - v) ∧
      halfSlope theta v w u ≤ theta / 2 * (u - w) ∧ halfSlope theta v w u ≤ (u - v) / 4) ∨
    (w < v ∧ u < w ∧ halfSlope theta v w u ≤ 0 ∧ -halfSlope theta v w u ≤ theta / 2 * (v - w) ∧
      -halfSlope theta v w u ≤ theta / 2 * (w - u) ∧ -halfSlope theta v w u ≤ (v - u) / 4) := by
  have aux : ∀ p q s : ℝ, 0 < p → 0 < q → 0 < s → 0 ≤ min (min (theta * p) (theta * q)) (s / 2) / 2 ∧
      min (min (theta * p) (theta * q)) (s / 2) / 2 ≤ theta / 2 * p ∧
      min (min (theta * p) (theta * q)) (s / 2) / 2 ≤ theta / 2 * q ∧
      min (min (theta * p) (theta * q)) (s / 2) / 2 ≤ s / 4 := by
    intro p q s hp hq hs
    have h0 : 0 ≤ min (min (theta * p) (theta * q)) (s / 2) :=
      le_min (le_min (by positivity) (by positivity)) (by positivity)
    have h1 := min_le_left (min (theta * p) (theta * q)) (s / 2)
    have h2 := min_le_right (min (theta * p) (theta * q)) (s / 2)
    have h3 := min_le_left (theta * p) (theta * q)
    have h4 := min_le_right (theta * p) (theta * q)
    refine ⟨by linarith, by linarith, by linarith, by linarith⟩
  unfold halfSlope
  split_ifs with h1 h2
  · obtain ⟨a, b, c, d⟩ := aux (w - v) (u - w) (u - v) h1.1 h1.2 (by linarith [h1.1, h1.2])
    exact Or.inr (Or.inl ⟨by linarith [h1.1], by linarith [h1.2], a, b, c, d⟩)
  · obtain ⟨a, b, c, d⟩ := aux (v - w) (w - u) (v - u) (by linarith [h2.1]) (by linarith [h2.2])
      (by linarith [h2.1, h2.2])
    exact Or.inr (Or.inr ⟨by linarith [h2.1], by linarith [h2.2], by linarith, by linarith, by linarith,
      by linarith⟩)
  · exact Or.inl rfl

/-- Step 6. -/
theorem left_neighbour_ge {theta a v w : ℝ} (hth : 0 ≤ theta) (hv : v ≤ 1) (hvw : w ≤ v) :
    rightFace theta 1 a v w ≤ v := by
  unfold rightFace
  rcases halfSlope_cases hth a v w with h | h | h
  · rw [h]; linarith
  · linarith [h.2.1]
  · linarith [mul_nonneg (neg_nonneg.2 h.2.2.1) (by linarith : 0 ≤ 1 - 1 * v)]

/-- Steps 7 and 8. The bound `c <= 4 - 2 theta` is used here and nowhere else. -/
theorem left_neighbour_lt {theta c a v w : ℝ} (h0 : 0 ≤ theta) (h2 : theta ≤ 2) (hc1 : c ≤ 1)
    (hc : c ≤ 4 - 2 * theta) (ha : -c ≤ a) (hv : -c ≤ v) (hw : w ≤ c) (hvw : v < w) :
    rightFace theta 1 a v w ≤ |w| := by
  set g := halfSlope theta a v w with hg
  have hP : rightFace theta 1 a v w = v + g * (1 - v) := by rw [rightFace, one_mul]
  have hs : 0 ≤ g ∧ g ≤ theta / 2 * (w - v) ∧ g ≤ (w + c) / 4 := by
    rcases halfSlope_cases h0 a v w with h | h | h
    · rw [← hg] at h; rw [h]
      exact ⟨le_rfl, mul_nonneg (by linarith) (by linarith), by linarith⟩
    · exact ⟨h.2.2.1, h.2.2.2.2.1, by linarith [h.2.2.2.2.2]⟩
    · linarith [h.2.1]
  obtain ⟨g0, g1, g2⟩ := hs
  have hv1 : 0 ≤ 1 - v := by linarith
  rw [hP]
  rcases le_or_gt (theta / 2 * (1 - v)) 1 with h | h
  · have e1 := mul_le_mul_of_nonneg_right g1 hv1
    have e2 := mul_le_mul_of_nonneg_right h (by linarith : 0 ≤ w - v)
    linarith [le_abs_self w]
  · have hv0 : v < 0 := by linarith [mul_le_mul_of_nonneg_right (by linarith : theta / 2 ≤ 1) hv1]
    have e1 := mul_le_mul_of_nonneg_right g2 hv1
    have e2 := mul_le_mul_of_nonneg_right hc hv1
    have e3 : v + g * (1 - v) ≤ w * (1 - v) / 4 := by linarith
    have e4 := mul_le_mul_of_nonneg_right (le_abs_self w) hv1
    have e5 : |w| * (1 - v) ≤ |w| * 2 := mul_le_mul_of_nonneg_left (by linarith) (abs_nonneg w)
    linarith [abs_nonneg w]

/-- Step 9. -/
theorem right_neighbour_ge {theta w u z : ℝ} (hth : 0 ≤ theta) (hu : -1 ≤ u) (hwu : w ≤ u) :
    leftFace theta 1 w u z ≤ u := by
  unfold leftFace
  rcases halfSlope_cases hth w u z with h | h | h
  · rw [h]; linarith
  · linarith [mul_nonneg h.2.2.1 (by linarith : 0 ≤ 1 + 1 * u)]
  · linarith [h.1]

/-- Step 10. -/
theorem right_neighbour_lt {theta w u z : ℝ} (h0 : 0 ≤ theta) (h2 : theta ≤ 2) (hu : -1 ≤ u) (hwu : u < w) :
    min (leftFace theta 1 w u z) 0 ≤ min w 0 := by
  rcases le_or_gt w 0 with hw | hw
  · rw [min_eq_left hw]
    refine le_trans (min_le_left _ _) ?_
    unfold leftFace
    set j := halfSlope theta w u z with hj
    have hs : -j ≤ w - u := by
      rcases halfSlope_cases h0 w u z with h | h | h
      · rw [← hj] at h; rw [h]; linarith
      · linarith [h.1]
      · have := h.2.2.2.1
        rw [← hj] at this
        linarith [mul_le_mul_of_nonneg_right (by linarith : theta / 2 ≤ 1) (by linarith : 0 ≤ w - u)]
    linarith [mul_le_mul_of_nonneg_right hs (by linarith : 0 ≤ 1 + 1 * u),
      mul_nonneg (by linarith : 0 ≤ w - u) (by linarith : 0 ≤ -u)]
  · rw [min_eq_right hw.le]; exact min_le_right _ _

/-! ## At or below the limit the range is kept (steps 11 to 18), at step ratio 1

`M` is any upper bound of the middle three values with `M <= c`; `d = M - w`. -/

/-- The two flux values compared entry by entry (step 5). -/
theorem flux_diff_le {P L R Q d : ℝ}
    (hp : max P 0 ^ 2 ≤ max (max R 0 ^ 2) (min Q 0 ^ 2) + 2 * d)
    (hl : min L 0 ^ 2 ≤ max (max R 0 ^ 2) (min Q 0 ^ 2) + 2 * d) : flux P L - flux R Q ≤ d := by
  unfold flux
  linarith [max_le hp hl]

/-- Step 11: the squares of the positive parts differ by at most twice the difference. -/
theorem pos_sq_le {x y : ℝ} (hxy : x ≤ y) (hy : y ≤ 1) : max y 0 ^ 2 ≤ max x 0 ^ 2 + 2 * (y - x) := by
  rcases le_total y 0 with h | h
  · rw [max_eq_right h, max_eq_right (hxy.trans h)]; linarith
  · rw [max_eq_left h]
    rcases le_total x 0 with h' | h'
    · rw [max_eq_right h']; linarith [mul_nonneg (by linarith : 0 ≤ y) (by linarith : 0 ≤ 1 - y)]
    · rw [max_eq_left h']; linarith [mul_nonneg (by linarith : 0 ≤ y - x) (by linarith : 0 ≤ 2 - x - y)]

/-- Step 11, for the negative parts. -/
theorem neg_sq_le {x y : ℝ} (hxy : x ≤ y) (hx : -1 ≤ x) : min x 0 ^ 2 ≤ min y 0 ^ 2 + 2 * (y - x) := by
  rcases le_total x 0 with h | h
  · rw [min_eq_left h]
    rcases le_total y 0 with h' | h'
    · rw [min_eq_left h']; linarith [mul_nonneg (by linarith : 0 ≤ y - x) (by linarith : 0 ≤ 2 + x + y)]
    · rw [min_eq_right h']; linarith [mul_nonneg (by linarith : 0 ≤ -x) (by linarith : 0 ≤ 1 + x)]
  · rw [min_eq_right h, min_eq_right (h.trans hxy)]; linarith

theorem pos_sq_mono {x y : ℝ} (hxy : x ≤ y) : max x 0 ^ 2 ≤ max y 0 ^ 2 :=
  pow_le_pow_left₀ (le_max_right _ _) (max_le_max_right 0 hxy) 2

theorem neg_sq_anti {x y : ℝ} (hxy : min x 0 ≤ min y 0) : min y 0 ^ 2 ≤ min x 0 ^ 2 := by
  have := min_le_right y 0
  linarith [mul_nonneg (by linarith : 0 ≤ min y 0 - min x 0) (by linarith : 0 ≤ -(min x 0 + min y 0))]

/-- A left neighbour's face value of at most `|w|` contributes at most the positive or the negative part of `w`. -/
theorem pos_sq_le_of_abs {P w : ℝ} (h : P ≤ |w|) : max P 0 ^ 2 ≤ max (max w 0 ^ 2) (min w 0 ^ 2) := by
  rcases le_total 0 w with hw | hw
  · rw [abs_of_nonneg hw] at h
    exact (pos_sq_mono h).trans (le_max_left _ _)
  · rw [abs_of_nonpos hw] at h
    refine le_trans ?_ (le_max_right _ _)
    rw [min_eq_left hw, ← neg_sq w]
    exact pow_le_pow_left₀ (le_max_right _ _) (max_le h (by linarith)) 2

/-- Steps 13 to 15: positive slope, the left face of the middle cell. -/
theorem pos_slope {theta v w u M h : ℝ} (h2 : theta ≤ 2) (hv : -1 ≤ v) (hvw : v < w)
    (hwu : w < u) (huM : u ≤ M) (hM : M ≤ 1) (h0 : 0 ≤ h) (hh1 : h ≤ theta / 2 * (w - v))
    (hh2 : h ≤ theta / 2 * (u - w)) : min (w - h * (1 + w)) 0 ^ 2 ≤ min M 0 ^ 2 + 2 * (M - w) := by
  obtain ⟨d, hd⟩ : ∃ d, d = M - w := ⟨_, rfl⟩
  have hd0 : 0 < d := by linarith
  have hhd : h ≤ d := by linarith [mul_le_mul_of_nonneg_right (by linarith : theta / 2 ≤ 1) (by linarith : 0 ≤ u - w)]
  have hhv : h ≤ 1 + w := by
    linarith [mul_le_mul_of_nonneg_right (by linarith : theta / 2 ≤ 1) (by linarith : 0 ≤ w - v)]
  have hw1 : 0 ≤ 1 + w := by linarith
  have e1 : h * (1 + w) ≤ d * (1 + w) := mul_le_mul_of_nonneg_right hhd hw1
  have hh0 : 0 ≤ h * (1 + w) := mul_nonneg h0 hw1
  rw [← hd]
  rcases le_total 0 (w - h * (1 + w)) with hL | hL
  · rw [min_eq_right hL]; linarith [sq_nonneg (min M 0)]
  rw [min_eq_left hL]
  rcases le_or_gt 0 w with hw | hw
  · -- step 13
    have hd1 : d ≤ 1 := by linarith
    have : -(w - h * (1 + w)) ≤ d := by
      linarith [mul_nonneg hw (by linarith : 0 ≤ 1 - d)]
    linarith [sq_nonneg (min M 0), mul_le_mul this this (by linarith) hd0.le,
      mul_nonneg hd0.le (by linarith : 0 ≤ 1 - d)]
  rcases le_or_gt d (-w) with hdn | hdn
  · -- step 14
    rw [min_eq_left (by linarith : M ≤ 0)]
    obtain rfl : M = w + d := by linarith
    have e2 : 0 ≤ -(w - h * (1 + w)) := by linarith
    have e3 : -(w - h * (1 + w)) ≤ -w + (1 + w) * d := by linarith
    have e4 : (-(w - h * (1 + w))) ^ 2 ≤ (-w + (1 + w) * d) ^ 2 := pow_le_pow_left₀ e2 e3 2
    have e5 : (-w + (1 + w) * d) ^ 2 - (w + d) ^ 2 = (1 - (1 + w) ^ 2) * (d * (2 - d)) := by ring
    have e6 : (1 - (1 + w) ^ 2) * (d * (2 - d)) ≤ 1 * (d * (2 - d)) :=
      mul_le_mul_of_nonneg_right (by linarith [sq_nonneg (1 + w)]) (mul_nonneg hd0.le (by linarith))
    linarith [sq_nonneg d]
  · -- step 15
    have e2 : h * (1 + w) ≤ (1 + w) * (1 + w) := mul_le_mul_of_nonneg_right hhv hw1
    have e3 : -(w - h * (1 + w)) ≤ 1 := by linarith [mul_nonneg (by linarith : 0 ≤ -w) hw1]
    have e4 : -(w - h * (1 + w)) ≤ 2 * d := by linarith [mul_nonneg hd0.le (by linarith : 0 ≤ -w)]
    have e5 : 0 ≤ -(w - h * (1 + w)) := by linarith
    linarith [sq_nonneg (min M 0), mul_le_mul e4 e3 e5 (by linarith)]

/-- Steps 16 to 18: negative slope, the left neighbour. The bound `M <= D t0` is used here and nowhere else. `k` is
minus the half slope. -/
theorem neg_slope {theta t v w M k : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (ht : IsT0 theta t)
    (hwv : w < v) (hvM : v ≤ M) (hM : M ≤ 1) (hMD : M ≤ D t) (hk : k ≤ theta / 2 * (v - w)) :
    max M 0 ^ 2 ≤ max (w - k * (1 - w)) 0 ^ 2 + 2 * (M - w) := by
  rcases le_total M 0 with hM0 | hM0
  · rw [max_eq_right hM0]; linarith [sq_nonneg (max (w - k * (1 - w)) 0)]
  rw [max_eq_left hM0]
  rcases le_or_gt w (M - w) with hdw | hdw
  · -- step 17
    linarith [mul_nonneg hM0 (by linarith : 0 ≤ 1 - M), sq_nonneg (max (w - k * (1 - w)) 0)]
  -- step 18
  obtain ⟨d, hd⟩ : ∃ d, d = M - w := ⟨_, rfl⟩
  obtain ⟨s, hs⟩ : ∃ s, s = theta / 2 * (1 - w) := ⟨_, rfl⟩
  have hd0 : 0 < d := by linarith
  have hw1 : 0 < 1 - w := by linarith
  have hw0 : 0 < w := by linarith
  have hs0 : 0 ≤ s := by rw [hs]; positivity
  have hs1 : s < 1 := by linarith [mul_le_mul_of_nonneg_right (by linarith : theta / 2 ≤ 1) hw1.le]
  have hkd : k ≤ theta / 2 * d := by
    linarith [mul_le_mul_of_nonneg_left (by linarith : v - w ≤ d) (by linarith : 0 ≤ theta / 2)]
  have hR : w - s * d ≤ w - k * (1 - w) := by
    have := mul_le_mul_of_nonneg_right hkd hw1.le
    rw [hs]; linarith
  have hR0 : 0 < w - s * d := by linarith [mul_le_mul_of_nonneg_right hs1.le hd0.le]
  have hsq : (w - s * d) ^ 2 ≤ max (w - k * (1 - w)) 0 ^ 2 :=
    pow_le_pow_left₀ hR0.le (hR.trans (le_max_left _ _)) 2
  have hD := D_le (by linarith : 0 < theta) ht hs0
  have ew : 1 - 2 * s / theta = w := by
    have : theta ≠ 0 := by linarith
    rw [hs]; field_simp; ring
  rw [ew] at hD
  have hs2 : 0 ≤ 1 - s ^ 2 := by linarith [mul_nonneg (by linarith : 0 ≤ 1 - s) (by linarith : 0 ≤ 1 + s)]
  have hMs := mul_le_mul_of_nonneg_right hMD hs2
  have key : 0 ≤ d * (2 - w * (1 + s) ^ 2 - M * (1 - s ^ 2)) := mul_nonneg hd0.le (by linarith)
  have e : (w - s * d) ^ 2 + 2 * (M - w) - M ^ 2 = d * (2 - w * (1 + s) ^ 2 - M * (1 - s ^ 2)) := by
    rw [hd]; ring
  linarith

/-- Steps 5 to 18 put together: the upper bound at step ratio 1 for data in `[-c, c]`. -/
theorem upper_scaled {theta t c M a v w u z : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (ht : IsT0 theta t)
    (hcD : c ≤ D t) (hcC : c ≤ 4 - 2 * theta) (hMc : M ≤ c)
    (ha : -c ≤ a) (hv : -c ≤ v) (hw : -c ≤ w) (hu : -c ≤ u)
    (hvM : v ≤ M) (hwM : w ≤ M) (huM : u ≤ M) : step theta 1 a v w u z ≤ M := by
  have h0 : 0 ≤ theta := by linarith
  have hc1 : c ≤ 1 := hcD.trans (D_le_one ht.1 ht.2.1)
  have hQM : min (leftFace theta 1 w u z) 0 ≤ min M 0 := by
    rcases le_or_gt w u with h | h
    · exact min_le_min_right 0 ((right_neighbour_ge h0 (by linarith) h).trans huM)
    · exact (right_neighbour_lt h0 h2 (by linarith) h).trans (min_le_min_right 0 hwM)
  have hQsq := neg_sq_anti hQM
  have hP : rightFace theta 1 a v w ≤ M ∨ rightFace theta 1 a v w ≤ |w| := by
    rcases le_or_gt w v with h | h
    · exact Or.inl ((left_neighbour_ge h0 (by linarith) h).trans hvM)
    · exact Or.inr (left_neighbour_lt h0 h2 hc1 hcC ha hv (by linarith) h)
  have hwneg := neg_sq_le hwM (by linarith : -1 ≤ w)
  suffices flux (rightFace theta 1 a v w) (leftFace theta 1 v w u) -
      flux (rightFace theta 1 v w u) (leftFace theta 1 w u z) ≤ M - w by
    unfold step; linarith
  have b1 := le_max_left (max (rightFace theta 1 v w u) 0 ^ 2) (min (leftFace theta 1 w u z) 0 ^ 2)
  have b2 := le_max_right (max (rightFace theta 1 v w u) 0 ^ 2) (min (leftFace theta 1 w u z) 0 ^ 2)
  rcases halfSlope_cases h0 v w u with h | h | h
  · -- step 11
    have eR : rightFace theta 1 v w u = w := by rw [rightFace, h]; ring
    have eL : leftFace theta 1 v w u = w := by rw [leftFace, h]; ring
    rw [eR] at b1 b2 ⊢
    rw [eL]
    refine flux_diff_le ?_ (by linarith)
    rcases hP with hP | hP
    · linarith [pos_sq_mono hP, pos_sq_le hwM (by linarith : M ≤ 1)]
    · exact (pos_sq_le_of_abs hP).trans (max_le (by linarith) (by linarith))
  · -- steps 12 to 15
    obtain ⟨hvw, hwu, hh, hh1, hh2, -⟩ := h
    have hP' := left_neighbour_lt h0 h2 hc1 hcC ha hv (by linarith) hvw
    have hR : w ≤ rightFace theta 1 v w u := by
      unfold rightFace; linarith [mul_nonneg hh (by linarith : 0 ≤ 1 - 1 * w)]
    have hL := pos_slope h2 (by linarith) hvw hwu huM (by linarith) hh hh1 hh2
    have eL : leftFace theta 1 v w u = w - halfSlope theta v w u * (1 + w) := by rw [leftFace, one_mul]
    rw [← eL] at hL
    refine flux_diff_le ?_ (by linarith)
    exact (pos_sq_le_of_abs hP').trans (max_le (by linarith [pos_sq_mono hR]) (by linarith))
  · -- steps 16 to 18
    obtain ⟨hwv, huw, hh, hh1, -, -⟩ := h
    have hP' := (left_neighbour_ge (a := a) h0 (by linarith : v ≤ 1) hwv.le).trans hvM
    have hL : w ≤ leftFace theta 1 v w u := by
      unfold leftFace; linarith [mul_nonneg (neg_nonneg.2 hh) (by linarith : 0 ≤ 1 + 1 * w)]
    have hQ' := neg_sq_anti (right_neighbour_lt (z := z) h0 h2 (by linarith) huw)
    have hR := neg_slope h1 h2 ht hwv hvM (by linarith) (hMc.trans hcD) hh1
    have eR : rightFace theta 1 v w u = w - -halfSlope theta v w u * (1 - w) := by rw [rightFace]; ring
    rw [← eR] at hR
    exact flux_diff_le (by linarith [pos_sq_mono hP']) (by linarith [neg_sq_anti (min_le_min_right 0 hL)])

/-- The upper bound for the step as defined, by scaling. -/
theorem upper_of_le {theta t lam M a v w u z : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (ht : IsT0 theta t)
    (hl : 0 < lam) (hle : lam ≤ min (D t) (4 - 2 * theta)) (hM : M ≤ 1)
    (ha : -1 ≤ a) (hv : -1 ≤ v) (hw : -1 ≤ w) (hu : -1 ≤ u)
    (hvM : v ≤ M) (hwM : w ≤ M) (huM : u ≤ M) : step theta lam a v w u z ≤ M := by
  have low : ∀ {x : ℝ}, -1 ≤ x → -lam ≤ lam * x := fun h => by linarith [mul_le_mul_of_nonneg_left h hl.le]
  have h := upper_scaled (a := lam * a) (v := lam * v) (w := lam * w) (u := lam * u) (z := lam * z) (M := lam * M)
    h1 h2 ht (hle.trans (min_le_left _ _)) (hle.trans (min_le_right _ _))
    (by linarith [mul_le_mul_of_nonneg_left hM hl.le])
    (low ha) (low hv) (low hw) (low hu) (mul_le_mul_of_nonneg_left hvM hl.le)
    (mul_le_mul_of_nonneg_left hwM hl.le) (mul_le_mul_of_nonneg_left huM hl.le)
  rw [step_scale hl] at h
  exact le_of_mul_le_mul_left h hl

/-- Sufficiency (steps 5 to 18, and step 3 for the lower bound). -/
theorem safe_of_le {theta t lam : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (ht : IsT0 theta t)
    (hl : 0 < lam) (hle : lam ≤ min (D t) (4 - 2 * theta)) : StaysInRange theta lam := by
  intro a v w u z ha hv hw hu hz
  rw [abs_le] at ha hv hw hu hz
  constructor
  · have h := upper_of_le (a := -z) (v := -u) (w := -w) (u := -v) (z := -a)
      (M := -min a (min v (min w (min u z)))) h1 h2 ht hl hle
      (by linarith [le_min ha.1 (le_min hv.1 (le_min hw.1 (le_min hu.1 hz.1)))])
      (by linarith) (by linarith) (by linarith) (by linarith)
      (neg_le_neg (by simp)) (neg_le_neg (by simp)) (neg_le_neg (by simp))
    rw [step_mirror] at h
    linarith
  · exact upper_of_le h1 h2 ht hl hle (max_le ha.2 (max_le hv.2 (max_le hw.2 (max_le hu.2 hz.2))))
      ha.1 hv.1 hw.1 hu.1 (by simp) (by simp) (by simp)

/-! ## Above the limit the range is left (steps 19 to 21): explicit data -/

theorem halfSlope_left_eq (theta w u : ℝ) : halfSlope theta w w u = 0 := by simp [halfSlope]

theorem halfSlope_right_eq (theta v w : ℝ) : halfSlope theta v w w = 0 := by simp [halfSlope]

theorem flux_of_nonneg {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) : flux a b = a ^ 2 / 2 := by
  rw [flux, max_eq_left ha, min_eq_right hb, max_eq_left (by simpa using sq_nonneg a)]

/-- Step 19: data `-1, -1/(2 theta), 0, 0, 0`, for `lam > 4 - 2 theta`. -/
theorem not_safe_of_gt_C {theta lam : ℝ} (h1 : 1 ≤ theta) (hl : 0 < lam) (h : 4 - 2 * theta < lam) :
    ¬ StaysInRange theta lam := by
  intro hs
  obtain ⟨q, hq⟩ : ∃ q, q = 1 / (2 * theta) := ⟨_, rfl⟩
  have hth : 0 < theta := by linarith
  have e : theta * q = 1 / 2 := by rw [hq]; field_simp
  have hq0 : 0 < q := by rw [hq]; positivity
  have hq1 : q ≤ 1 / 2 := by linarith [mul_le_mul_of_nonneg_right h1 hq0.le]
  have hslope : halfSlope theta (-1) (-q) 0 = 1 / 4 := by
    rw [halfSlope, if_pos ⟨by linarith, by linarith⟩, min_eq_right (le_min (by linarith) (by linarith))]
    norm_num
  have hP : 0 < rightFace theta lam (-1) (-q) 0 := by
    rw [rightFace, hslope]
    have : q * 4 < q * (2 * theta + lam) := mul_lt_mul_of_pos_left (by linarith) hq0
    linarith
  have hstep : step theta lam (-1) (-q) 0 0 0 = lam * (rightFace theta lam (-1) (-q) 0 ^ 2 / 2) := by
    have eR : rightFace theta lam (-q) 0 0 = 0 := by rw [rightFace, halfSlope_right_eq]; ring
    have eL : leftFace theta lam (-q) 0 0 = 0 := by rw [leftFace, halfSlope_right_eq]; ring
    have eQ : leftFace theta lam 0 0 0 = 0 := by rw [leftFace, halfSlope_right_eq]; ring
    rw [step, eR, eL, eQ, flux_of_nonneg le_rfl le_rfl, flux_of_nonneg hP.le le_rfl]; ring
  have hmax : max (-1) (max (-q) (max 0 (max 0 0))) ≤ (0 : ℝ) :=
    max_le (by norm_num) (max_le (by linarith) (by simp))
  have := (hs (-1) (-q) 0 0 0 (by norm_num) (by rw [abs_neg, abs_of_pos hq0]; linarith)
    (by norm_num) (by norm_num) (by norm_num)).2
  rw [hstep] at this
  have : 0 < lam * (rightFace theta lam (-1) (-q) 0 ^ 2 / 2) := by positivity
  linarith

/-- Step 20: data `1, 1, x, x, x` with `x = (1 + lam) / (2 lam)`, for `lam > 1` and every `theta`. -/
theorem not_safe_of_gt_one {theta lam : ℝ} (h : 1 < lam) : ¬ StaysInRange theta lam := by
  intro hs
  obtain ⟨x, hx⟩ : ∃ x, x = (1 + lam) / (2 * lam) := ⟨_, rfl⟩
  have hl : 0 < lam := by linarith
  have e : lam * x = (1 + lam) / 2 := by rw [hx]; field_simp
  have hx0 : 0 < x := by rw [hx]; positivity
  have hx1 : x < 1 := lt_of_mul_lt_mul_left (by linarith : lam * x < lam * 1) hl.le
  have hstep : step theta lam 1 1 x x x = x - lam * (x ^ 2 / 2 - 1 ^ 2 / 2) := by
    have eR : rightFace theta lam 1 x x = x := by rw [rightFace, halfSlope_right_eq]; ring
    have eL : leftFace theta lam 1 x x = x := by rw [leftFace, halfSlope_right_eq]; ring
    have eQ : leftFace theta lam x x x = x := by rw [leftFace, halfSlope_right_eq]; ring
    have eP : rightFace theta lam 1 1 x = 1 := by rw [rightFace, halfSlope_left_eq]; ring
    rw [step, eR, eL, eQ, eP, flux_of_nonneg hx0.le hx0.le, flux_of_nonneg zero_le_one hx0.le]
  have hmax : max 1 (max 1 (max x (max x x))) = 1 := by
    rw [max_self, max_self, max_eq_left hx1.le, max_self]
  have hax : |x| ≤ 1 := by rw [abs_of_pos hx0]; exact hx1.le
  have := (hs 1 1 x x x (by norm_num) (by norm_num) hax hax hax).2
  rw [hstep, hmax] at this
  have : 0 < (1 - x) * (lam * (1 + x) / 2 - 1) := mul_pos (by linarith) (by linarith)
  linarith

/-- Step 21, with `M = lam` instead of a value between `D` and `lam`: data `1, 1, x/lam, z/lam, z/lam`, where
`x = 1 - 2 t / theta`, `d = lam - x`, `z = x - (2 theta - 1) d`, for `D t < lam <= 1`. -/
theorem not_safe_of_gt_D {theta t lam : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (ht : IsT0 theta t)
    (h : D t < lam) (hl1 : lam ≤ 1) : ¬ StaysInRange theta lam := by
  intro hs
  have hth : 0 < theta := by linarith
  have t4 := ht.2.1
  have hl : 0 < lam := by linarith [half_le_D ht.1 t4]
  have htpos : 0 < t := by
    refine lt_of_le_of_ne ht.1 ?_
    rintro rfl
    norm_num [D] at h
    linarith
  have hD := D_at ht
  have hxD := lt_D hth h2 ht htpos
  obtain ⟨x, hx⟩ : ∃ x, x = 1 - 2 * t / theta := ⟨_, rfl⟩
  rw [← hx] at hD hxD
  obtain ⟨d, hd⟩ : ∃ d, d = lam - x := ⟨_, rfl⟩
  obtain ⟨z, hz⟩ : ∃ z, z = x - (2 * theta - 1) * d := ⟨_, rfl⟩
  have ex : theta * (1 - x) = 2 * t := by rw [hx]; field_simp; ring
  have hd0 : 0 < d := by linarith
  have hd1 : theta * d ≤ 2 * t := by rw [← ex]; exact mul_le_mul_of_nonneg_left (by linarith) hth.le
  have hdh : d < 1 / 2 := by linarith [mul_le_mul_of_nonneg_right h1 hd0.le]
  have hxh : 1 / 2 < x := by linarith [mul_le_mul_of_nonneg_right h1 (by linarith : 0 ≤ 1 - x)]
  have hz0 : 0 < z := by
    refine (mul_pos_iff_of_pos_left hth).1 ?_
    rw [hz]
    linarith [mul_le_mul_of_nonneg_left hd1 (by linarith : 0 ≤ 2 * theta - 1),
      mul_pos hth (by linarith : 0 < 1 - 4 * t)]
  have hzx : z < x := by linarith [mul_pos (by linarith : 0 < 2 * theta - 1) hd0]
  have hslope : halfSlope theta lam x z = -(theta * d / 2) := by
    have e1 : lam - x = d := hd.symm
    have e2 : x - z = (2 * theta - 1) * d := by rw [hz]; ring
    have e3 : (lam - z) / 2 = theta * d := by rw [hz, hd]; ring
    have e4 : theta * d ≤ theta * ((2 * theta - 1) * d) :=
      mul_le_mul_of_nonneg_left (by linarith [mul_le_mul_of_nonneg_right h1 hd0.le]) hth.le
    rw [halfSlope, if_neg (fun hc => by linarith [hc.1]), if_pos ⟨by linarith, by linarith⟩, e1, e2, e3,
      min_eq_left e4, min_self]
  have hstep : step theta 1 lam lam x z z = x - ((x - t * d) ^ 2 / 2 - lam ^ 2 / 2) := by
    have eR : rightFace theta 1 lam x z = x - t * d := by
      rw [rightFace, hslope]; linear_combination (-d / 2) * ex
    have hL : 0 ≤ leftFace theta 1 lam x z := by
      rw [leftFace, hslope]
      have : 0 ≤ theta * d / 2 * (1 + 1 * x) := by positivity
      linarith
    have eQ : leftFace theta 1 x z z = z := by rw [leftFace, halfSlope_right_eq]; ring
    have eP : rightFace theta 1 lam lam x = lam := by rw [rightFace, halfSlope_left_eq]; ring
    rw [step, eR, eQ, eP,
      flux_of_nonneg (by linarith [mul_le_mul_of_nonneg_right (by linarith : t ≤ 1) hd0.le]) hz0.le, flux_of_nonneg hl.le hL]; ring
  have hgt : lam < step theta 1 lam lam x z z := by
    have hm : 0 < 1 - t ^ 2 := by linarith [sq_small ht.1 t4]
    have k1 : D t * (1 - t ^ 2) < lam * (1 - t ^ 2) := mul_lt_mul_of_pos_right h hm
    have k2 : 0 < d * (lam * (1 - t ^ 2) - (2 - x * (1 + t) ^ 2)) := mul_pos hd0 (by linarith)
    have k3 : lam ^ 2 - (x - t * d) ^ 2 - 2 * (lam - x) = d * (lam * (1 - t ^ 2) - (2 - x * (1 + t) ^ 2)) := by
      rw [hd]; ring
    rw [hstep]; linarith
  have cancel : ∀ y : ℝ, lam * (y / lam) = y := fun y => by field_simp
  have hsc := step_scale hl theta 1 1 (x / lam) (z / lam) (z / lam)
  rw [cancel, cancel, mul_one] at hsc
  have ax : 0 < x / lam ∧ x / lam ≤ 1 := ⟨by positivity, by rw [div_le_one hl]; linarith⟩
  have az : 0 < z / lam ∧ z / lam ≤ 1 := ⟨by positivity, by rw [div_le_one hl]; linarith⟩
  have := (hs 1 1 (x / lam) (z / lam) (z / lam) (by norm_num) (by norm_num) (by rw [abs_of_pos ax.1]; exact ax.2)
    (by rw [abs_of_pos az.1]; exact az.2) (by rw [abs_of_pos az.1]; exact az.2)).2
  have := mul_le_mul_of_nonneg_left
    (this.trans (max_le le_rfl (max_le le_rfl (max_le ax.2 (max_le az.2 az.2))))) hl.le
  rw [← hsc] at this
  linarith

/-- Necessity (steps 19 to 21). -/
theorem not_safe_of_gt {theta t lam : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (ht : IsT0 theta t) (hl : 0 < lam)
    (h : min (D t) (4 - 2 * theta) < lam) : ¬ StaysInRange theta lam := by
  rcases min_lt_iff.1 h with h | h
  · rcases le_or_gt lam 1 with hl1 | hl1
    · exact not_safe_of_gt_D h1 h2 ht h hl1
    · exact not_safe_of_gt_one hl1
  · exact not_safe_of_gt_C h1 hl h

/-- The step limit: the statement `ExactLimit`, with no hypothesis added. -/
theorem exact_limit : ExactLimit := by
  intro theta h1 h2
  obtain ⟨t, ht⟩ := exists_t0 h1 h2
  exact ⟨t, ht, fun s hs => t0_unique hs ht, fun lam hl =>
    ⟨fun hs => not_lt.1 fun h => not_safe_of_gt h1 h2 ht hl h hs, safe_of_le h1 h2 ht hl⟩⟩

/-! ## Controls: two altered statements, each proved false from explicit data -/

/-- Control 1: `ExactLimit` with `5 - 2 theta` for `4 - 2 theta`. -/
def AlteredLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∃ t : ℝ, IsT0 theta t ∧ (∀ s, IsT0 theta s → s = t) ∧
      ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ min (D t) (5 - 2 * theta))

/-- `theta = 2`, `lam = 1/200`: the new value is above the maximum 0 of the data. -/
theorem altered_step : step (2 : ℝ) (1 / 200) (-1) (-1 / 4) 0 0 0 = 1 / 4096000000 := by
  norm_num [step, flux, rightFace, leftFace, halfSlope]

/-- The altered limit allows `lam = 1/200` at `theta = 2`. -/
theorem altered_allows {t : ℝ} (ht : IsT0 2 t) : (1 / 200 : ℝ) ≤ min (D t) (5 - 2 * 2) :=
  le_min (by linarith [half_le_D ht.1 ht.2.1]) (by norm_num)

theorem not_alteredLimit : ¬ AlteredLimit := by
  intro h
  obtain ⟨t, ht, -, hiff⟩ := h 2 (by norm_num) le_rfl
  have := ((hiff (1 / 200) (by norm_num)).2 (altered_allows ht) (-1) (-1 / 4) 0 0 0
    (by norm_num) (by norm_num [abs_le]) (by norm_num) (by norm_num) (by norm_num)).2
  rw [altered_step] at this
  norm_num at this

end MusclHancock

/-! Control 2: the final `/ 2` in both branches of `halfSlope` is dropped; everything else is a copy. -/

namespace MusclHancockAltered
open MusclHancock (flux IsT0 D)

noncomputable def halfSlope (theta v w u : ℝ) : ℝ :=
  if 0 < w - v ∧ 0 < u - w then
    min (min (theta * (w - v)) (theta * (u - w))) ((u - v) / 2)
  else if w - v < 0 ∧ u - w < 0 then
    -(min (min (theta * (v - w)) (theta * (w - u))) ((v - u) / 2))
  else 0

noncomputable def rightFace (theta lam v w u : ℝ) : ℝ := w + halfSlope theta v w u * (1 - lam * w)

noncomputable def leftFace (theta lam v w u : ℝ) : ℝ := w - halfSlope theta v w u * (1 + lam * w)

noncomputable def step (theta lam a v w u z : ℝ) : ℝ :=
  w - lam * (flux (rightFace theta lam v w u) (leftFace theta lam w u z)
           - flux (rightFace theta lam a v w) (leftFace theta lam v w u))

def StaysInRange (theta lam : ℝ) : Prop :=
  ∀ a v w u z : ℝ, |a| ≤ 1 → |v| ≤ 1 → |w| ≤ 1 → |u| ≤ 1 → |z| ≤ 1 →
    min a (min v (min w (min u z))) ≤ step theta lam a v w u z ∧
    step theta lam a v w u z ≤ max a (max v (max w (max u z)))

def ExactLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∃ t : ℝ, IsT0 theta t ∧ (∀ s, IsT0 theta s → s = t) ∧
      ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ min (D t) (4 - 2 * theta))

/-- `theta = 3/2`, `lam = 1/2`: `1/320` above the maximum `1/10` of the data. -/
theorem altered_step : step (3 / 2) (1 / 2) (-1) 0 (1 / 10) (1 / 10) (1 / 10) = 1 / 10 + 1 / 320 := by
  norm_num [step, flux, rightFace, leftFace, halfSlope]

/-- With the right half slope the same data give a value `7/6400` below that maximum. -/
theorem right_step :
    MusclHancock.step (3 / 2 : ℝ) (1 / 2) (-1) 0 (1 / 10) (1 / 10) (1 / 10) = 1 / 10 - 7 / 6400 := by
  norm_num [MusclHancock.step, flux, MusclHancock.rightFace, MusclHancock.leftFace, MusclHancock.halfSlope]

/-- `lam = 1/2` is within the limit at `theta = 3/2`. -/
theorem limit_allows {t : ℝ} (ht : IsT0 (3 / 2) t) : (1 / 2 : ℝ) ≤ min (D t) (4 - 2 * (3 / 2)) :=
  le_min (MusclHancock.half_le_D ht.1 ht.2.1) (by norm_num)

theorem not_exactLimit : ¬ ExactLimit := by
  intro h
  obtain ⟨t, ht, -, hiff⟩ := h (3 / 2) (by norm_num) (by norm_num)
  have := ((hiff (1 / 2) (by norm_num)).2 (limit_allows ht) (-1) 0 (1 / 10) (1 / 10) (1 / 10)
    (by norm_num) (by norm_num) (by norm_num [abs_le]) (by norm_num [abs_le]) (by norm_num [abs_le])).2
  rw [altered_step] at this
  norm_num at this

end MusclHancockAltered

#print axioms MusclHancock.exact_limit
#print axioms MusclHancock.not_alteredLimit
#print axioms MusclHancockAltered.not_exactLimit
