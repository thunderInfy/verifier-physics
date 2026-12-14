import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_positivity_0 : ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ ((433 : ℝ) / 500) → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((w 2) - (lam * (((((1 : ℝ) * ((w 2) + (w 3))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 3) - (w 2)))) - ((((1 : ℝ) * ((w 1) + (w 2))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 2) - (w 1)))))))) := by
  intro lam hlam hlo hhi
  refine nonnegComb_of (0) (((1 : ℝ) / 2) * ((1 : ℝ) / 1 * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) / 1 * lam) ^ 2 + ((1 : ℝ) / 8) * ((1 : ℝ) / 1 * lam) ^ 0) (((3 : ℝ) / 4) * ((1 : ℝ) / 1 * lam) ^ 0 + (-1 : ℝ) * ((1 : ℝ) / 1 * lam) ^ 2) (((-1 : ℝ) / 2) * ((1 : ℝ) / 1 * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) / 1 * lam) ^ 2 + ((1 : ℝ) / 8) * ((1 : ℝ) / 1 * lam) ^ 0) (0) ?_ ?_ ?_ ?_ ?_ ?_
  · first | (norm_num; done) | linarith | nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)]
  · first | (norm_num; done) | linarith | nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)]
  · first | (norm_num; done) | linarith | nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)]
  · first | (norm_num; done) | linarith | nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sq_nonneg (((-1 : ℝ) / 2) * ((1 : ℝ) / 1 * lam) ^ 0 + (1 : ℝ) * ((1 : ℝ) / 1 * lam) ^ 1), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg (((-1 : ℝ) / 2) * ((1 : ℝ) / 1 * lam) ^ 0 + (1 : ℝ) * ((1 : ℝ) / 1 * lam) ^ 1))]
  · first | (norm_num; done) | linarith | nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)]
  · intro w; beta_reduce
    have := hlam.ne'
    first | ring1 | (field_simp <;> ring1) | (ring_nf <;> done) | (ring_nf <;> simp <;> done) | (simp <;> ring_nf <;> done) | (ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1) | (field_simp <;> ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1)

#print axioms s0_positivity_0

