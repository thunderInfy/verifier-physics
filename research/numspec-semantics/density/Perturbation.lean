namespace NumSpec.Density

open Adaptive (Admissible local_admissible)

/-- Fixing any left state, continuity in the right state follows from the syntax. -/
theorem continuous_right (f : Flux) (p : ℝ) : Continuous (fun q : ℝ => eval p q f) := by
  induction f <;> simp only [eval]
  case lit | L => exact continuous_const
  case R => exact continuous_id
  case add ih₁ ih₂ => exact ih₁.add ih₂
  case sub ih₁ ih₂ => exact ih₁.sub ih₂
  case mul ih₁ ih₂ => exact ih₁.mul ih₂
  case square ih => exact ih.pow 2
  case scale ih => exact continuous_const.mul ih
  case abs ih => exact ih.abs
  case max ih₁ ih₂ => exact ih₁.max ih₂

/-- Set the height at p = 1 independently of the cut slope e. -/
def perturb (f : Flux) (t e : ℚ) : Flux :=
  .add f (.scale (4*t/e) (.sub (Invisible.flux e) Paper.localFlux))

variable {f : Flux} {t e : ℚ}

theorem eval_perturb (f : Flux) (t e : ℚ) (p q : ℝ) :
    eval p q (perturb f t e) = eval p q f +
      (4 * (t : ℝ) / e) * (eval p q (Invisible.flux e) - eval p q Paper.localFlux) := by
  simp only [perturb, eval, Rat.cast_div, Rat.cast_mul, Rat.cast_ofNat]

theorem admissible (hf : Admissible f) (t : ℚ) (hb : (e : ℝ) ≤ 1/2) :
    Admissible (perturb f t e) := by
  constructor
  · intro x
    rw [eval_perturb, hf.1, Invisible.consistent hb, local_admissible.1,
      sub_self, mul_zero, add_zero]
  · intro a p q ha
    rw [eval_perturb, eval_perturb, hf.2 a p q ha, Invisible.homogeneous e a p q ha,
      local_admissible.2 a p q ha]
    ring

theorem outside (f : Flux) (t : ℚ) {p q : ℝ} (h : q ≤ 0 ∨ e*p ≤ q) :
    eval p q (perturb f t e) = eval p q f := by
  rw [eval_perturb, Invisible.outside e p q h, sub_self, mul_zero, add_zero]

theorem peak_scale (t : ℚ) (he : 0 < (e : ℝ)) :
    4 * (t : ℝ) / e * (e / 4) = t := by
  rw [← mul_div_assoc, div_mul_cancel₀ _ he.ne']
  ring

/-- The perturbation is bounded by t on the entire strip |p| ≤ 1. -/
theorem strip_bound (f : Flux) (ht : 0 < (t : ℝ)) (he : 0 < (e : ℝ))
    {p : ℝ} (hp : |p| ≤ 1) (q : ℝ) :
    |eval p q (perturb f t e) - eval p q f| ≤ (t : ℝ) := by
  have hscale : 0 ≤ 4 * (t : ℝ) / e := div_nonneg (mul_nonneg (by norm_num) ht.le) he.le
  rw [eval_perturb, add_sub_cancel_left, abs_mul, abs_of_nonneg hscale]
  exact (mul_le_mul_of_nonneg_left (Adaptive.unit_box_bound he hp q) hscale).trans_eq
    (peak_scale t he)

theorem peak (f : Flux) (t : ℚ) (he : 0 < (e : ℝ)) :
    eval (1 : ℝ) (e/2) (perturb f t e) = eval (1 : ℝ) (e/2) f + t := by
  have half : 0 ≤ (e : ℝ)/2 := half_pos he |>.le
  have height : ((e : ℝ)/2)^2 / e = (e : ℝ)/4 := by
    apply (div_eq_iff he.ne').mpr
    ring
  rw [eval_perturb, Invisible.perturbation, add_sub_cancel_left, mul_one,
    show (e : ℝ) - e/2 = (e : ℝ)/2 by ring, min_self, max_eq_right half, height,
    peak_scale t he]

#print axioms continuous_right
#print axioms eval_perturb
#print axioms admissible
#print axioms outside
#print axioms peak_scale
#print axioms strip_bound
#print axioms peak

end NumSpec.Density
