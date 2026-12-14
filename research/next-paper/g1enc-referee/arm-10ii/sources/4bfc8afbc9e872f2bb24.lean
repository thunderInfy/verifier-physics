import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_consistency_0 : ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((((((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) - (((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((((q 0) + (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ)) + (((q 0) - (Real.sqrt ((q 0) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) ^ (2 : ℕ)) / (2 : ℝ)) = (((q 0) ^ (2 : ℕ)) / (2 : ℝ)) := by
  intro lam h_lam q hq
  first | ring1 | (field_simp <;> ring1) | (ring_nf <;> done) | (ring_nf <;> simp <;> done) | (simp <;> ring_nf <;> done) | (ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1) | (field_simp <;> ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1)

#print axioms s0_consistency_0

