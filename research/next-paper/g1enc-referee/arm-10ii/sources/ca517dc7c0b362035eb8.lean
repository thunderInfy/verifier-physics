import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_positivity_0 : ¬ (∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((w 2) - (lam * (((1 : ℝ) * (w 3)) - ((1 : ℝ) * (w 2))))))) := by
  intro h
  exact not_nonnegComb 3 (by norm_num [unitVec, Fin.ext_iff]) (h (1 : ℝ) (by norm_num) (by norm_num) (by norm_num))

#print axioms s0_positivity_0

