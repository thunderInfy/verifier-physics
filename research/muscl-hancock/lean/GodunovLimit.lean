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
Checked with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library, so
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

end MusclHancock
