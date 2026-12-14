import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_conservation_0_sqrt : ∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) := by
  intros
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> positivity

#print axioms s0_conservation_0_sqrt

