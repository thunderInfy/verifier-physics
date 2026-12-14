import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_tvd_harten_sqrt : ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → ∀ w : Fin 5 → ℝ, 0 ≤ ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) := by
  intros
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> positivity

#print axioms s0_tvd_harten_sqrt

