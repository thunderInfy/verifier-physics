import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_conservation_0 : ∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * ((((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((q0 0) ^ (2 : ℕ))) + (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((q0 0) ^ (2 : ℕ))) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((qp1 0) - (q0 0)))) - (((((qm1 0) ^ (2 : ℕ)) + ((q0 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((qm1 0) ^ (2 : ℕ))) + (Real.sqrt ((q0 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((qm1 0) ^ (2 : ℕ))) - (Real.sqrt ((q0 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((q0 0) - (qm1 0))))))) - q0 0) := by
  intro lam h_lam
  refine conserves_of_telescoping (fun qm1 q0 qp1 qp2 : Fin 1 → ℝ => (-lam * (((((q0 0) ^ (2 : ℕ)) + ((qp1 0) ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt ((q0 0) ^ (2 : ℕ))) + (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt ((q0 0) ^ (2 : ℕ))) - (Real.sqrt ((qp1 0) ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * ((qp1 0) - (q0 0)))))) ?_
  intro qm2 qm1 q0 qp1 qp2 _ _ _ _ _
  beta_reduce
  first | ring1 | (field_simp <;> ring1) | (ring_nf <;> done) | (ring_nf <;> simp <;> done) | (simp <;> ring_nf <;> done) | (ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1) | (field_simp <;> ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1)

#print axioms s0_conservation_0

