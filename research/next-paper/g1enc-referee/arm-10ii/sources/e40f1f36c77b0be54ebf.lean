import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_positivity_0 : ¬ (∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((w 2) - (lam * (((((1 : ℝ) * ((w 2) + (w 3))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((w 3) - (w 2))) / (2 : ℝ))) - ((((1 : ℝ) * ((w 1) + (w 2))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((w 2) - (w 1))) / (2 : ℝ)))))))) := by
  intro h
  exact not_nonnegComb 3 (by norm_num [unitVec, Fin.ext_iff]) (h ((1 : ℝ) / 64) (by norm_num) (by norm_num) (by norm_num))

#print axioms s0_positivity_0

