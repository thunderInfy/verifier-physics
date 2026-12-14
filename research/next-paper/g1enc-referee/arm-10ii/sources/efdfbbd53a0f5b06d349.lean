import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_consistency_0_sqrt : ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) := by
  intros
  refine ⟨?_, ?_, ?_⟩ <;> positivity

#print axioms s0_consistency_0_sqrt

