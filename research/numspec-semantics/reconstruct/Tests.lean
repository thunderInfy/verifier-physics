namespace NumSpec.Fan

/-- Opposite signs distinguish the two mixed coefficients for this asymmetric form. -/
theorem oracle_samples :
    let t := samples fun p q => p^2 - p*q + 2*q^2
    t.A true false = 1 ∧ t.A false true = 2 ∧ t.D false true = 4 ∧
      t.B false true true = 3 ∧ t.B false true false = 5 := by
  decide +kernel

/-- Check both magnitude orders and evaluate the result away from all sample positions. -/
theorem localFlux_samples :
    (sampleFlux Paper.localFlux).A true false = -1/4 ∧
    (sampleFlux Paper.localFlux).D true false = 3/2 ∧
    (sampleFlux Paper.localFlux).B true true true = 1 ∧
    (sampleFlux Paper.localFlux).B true true false = 0 ∧
    eval (3 : ℚ) (-2) (normalize Paper.localFlux) = 43/4 := by
  decide +kernel

/-- Adding a literal zero defeats resolution but leaves the square's formulas valid. -/
theorem literal_zero_test :
    let f : Flux := .add (.lit 0) (.square .L)
    ¬ Language.Resolved f ∧ ∀ p q : ℝ, eval p q (normalize f) = eval p q f := by
  constructor
  · intro hf
    obtain ⟨u, v, h⟩ := hf false true true true
    cases h
  · apply eval_normalize_of_coneQuadratic
    have hs : Language.Quadratic (.square .L) := .square (.atom .L)
    simpa [eval] using resolved_coneQuadratic hs.resolved

#print axioms oracle_samples
#print axioms localFlux_samples
#print axioms literal_zero_test

end NumSpec.Fan
