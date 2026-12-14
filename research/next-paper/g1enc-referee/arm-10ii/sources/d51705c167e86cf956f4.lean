import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_max_principle_violation_ref : ¬ (∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.LocalMaxPrinciple (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((((1 : ℝ) * (w 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * ((w 3) - (w 2)))) - (((1 : ℝ) * (w 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * ((w 2) - (w 1))))))))) := by
  intro h
  have := h ((1 : ℝ) / 2) (by norm_num) (by norm_num) (by norm_num) ![(0 : ℝ), (0 : ℝ), (0 : ℝ), (1 : ℝ), (0 : ℝ)] (0 : ℝ) (1 : ℝ) (by intro k; fin_cases k <;> norm_num)
  simp only [Matrix.cons_val] at this
  norm_num at this

#print axioms s0_max_principle_violation_ref

