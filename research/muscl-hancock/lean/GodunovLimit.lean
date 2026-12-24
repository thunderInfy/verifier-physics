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
Check it with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library, so
it does not move the Lean key. The output is in GodunovLimit.check.txt.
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
  have hts : t * s ≤ 1 / 16 := by nlinarith
  have hts0 : 0 ≤ t * s := by positivity
  have h1 : (t + s) * (t ^ 2 + s ^ 2) ≤ t + s := mul_le_of_le_one_right (by linarith) (by nlinarith)
  have h2 : (t * s) ^ 2 * (t + s) ≤ t + s := mul_le_of_le_one_left (by linarith) (by nlinarith)
  rcases mul_eq_zero.1 key with h | h <;> linarith

/-! ## The bound D (step 4, without derivatives) -/

/-- `D t` is the largest value of `1 - f`, in cleared form: the difference is a square times a positive factor. This
replaces the derivative of `f` in step 4. -/
theorem D_identity {theta t : ℝ} (ht : IsT0 theta t) (s : ℝ) :
    2 - (1 - 2 * s / theta) * (1 + s) ^ 2 - D t * (1 - s ^ 2) =
      2 / theta * (s - t) ^ 2 * (s + 2 * (1 + t) / (1 + t ^ 2)) := by
  obtain ⟨t0, t4, et⟩ := ht
  have hq : 0 < 1 + 2 * t - t ^ 2 := by nlinarith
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
  have hq : 0 < 1 + 2 * t - t ^ 2 := by nlinarith
  have : 0 ≤ 4 * t ^ 2 / ((1 + 2 * t - t ^ 2) * (1 + t)) := by positivity
  unfold D; linarith

theorem half_le_D {t : ℝ} (h0 : 0 ≤ t) (h4 : t < 1 / 4) : 1 / 2 ≤ D t := by
  have hq : 1 ≤ 1 + 2 * t - t ^ 2 := by nlinarith
  have hb : 1 ≤ (1 + 2 * t - t ^ 2) * (1 + t) := by nlinarith
  have : 4 * t ^ 2 / ((1 + 2 * t - t ^ 2) * (1 + t)) ≤ 1 / 2 := by
    rw [div_le_iff₀ (by linarith)]; nlinarith
  unfold D; linarith

/-- `1 - t0 / r < D` for `t0 > 0`, with `r = theta / 2`. -/
theorem lt_D {theta t : ℝ} (hth : 0 < theta) (h2 : theta ≤ 2) (ht : IsT0 theta t) (hpos : 0 < t) :
    1 - 2 * t / theta < D t := by
  have h := D_at ht
  have t4 := ht.2.1
  have hX : t ≤ 2 * t / theta := by rw [le_div_iff₀ hth]; nlinarith
  have hm : 0 < 1 - t ^ 2 := by nlinarith
  have e : (D t - (1 - 2 * t / theta)) * (1 - t ^ 2) = 2 * (2 * t / theta * (1 + t) - t) := by linear_combination h
  have hr : 0 < 2 * t / theta * (1 + t) - t := by nlinarith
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
  · nlinarith [h.2.2.1]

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
  · have hv0 : v < 0 := by nlinarith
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
  · nlinarith [h.2.2.1]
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
        nlinarith
    nlinarith
  · rw [min_eq_right hw.le]; exact min_le_right _ _

end MusclHancock
