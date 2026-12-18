namespace NumSpec.Pick

open Sectors (coefficients polynomial slope sign)
open Rays (quadratic)

variable {f : Flux}

/-- On p ≥ q ≥ 0 the forward and reversed interfaces use the same polynomial
    in (p-q, q), with opposite signs. The diagonal slopes differ by twice
    the coefficient of q², which is fixed by consistency at (1,1). -/
theorem diagonal (h : Good f) (cons : eval (1 : ℚ) 1 f = 1/2) :
    ∃ a b c d : ℚ, coefficients f false true true true = some (a, b) ∧
      coefficients f true true true false = some (c, d) ∧ b - d = 1 := by
  obtain ⟨u, v, hc, _⟩ := h false true true true
  change (quadratic (1, 1) (0, 1) f).map (slope true true) = some (u, v) at hc
  obtain ⟨⟨A, B, D⟩, hp, _⟩ := Option.map_eq_some_iff.mp hc
  have hd : (D : ℝ) = ((1/2 : ℚ) : ℝ) := by
    have value := Rays.quadratic_sound (x := 0) (y := 1) le_rfl zero_le_one hp
    have eq : eval (1 : ℝ) 1 f = D := by simpa [Rays.blend, Rays.form] using value
    rw [← eq]
    simpa [cons] using eval_cast 1 1 f
  have hD : D = 1/2 := Rat.cast_injective hd
  refine ⟨2*A, B, -B - 2*(-A), 2*(-D) - (-B), ?_, ?_, ?_⟩
  · simp [coefficients, polynomial, Sectors.generators, slope, sign, hp]
  · simp [coefficients, polynomial, Sectors.generators, slope, sign, hp]
  · rw [hD]
    ring

theorem one_le_M (h : Good f) (cons : eval (1 : ℚ) 1 f = 1/2) :
    1 ≤ (select f).M := by
  obtain ⟨a, b, c, d, hf, hr, diff⟩ := diagonal h cons
  have hb := (coefficient_bounds h false true true true hf).2.2.2
  obtain ⟨hd, he⟩ := (coefficient_bounds h true true true false hr).2.2
  apply le_trans _ (dominates h true true)
  linarith only [diff, hb, hd, he]

theorem positive (h : Good f) (cons : eval (1 : ℚ) 1 f = 1/2) :
    0 < (select f).M :=
  zero_lt_one.trans_le (one_le_M h cons)

#print axioms diagonal
#print axioms one_le_M
#print axioms positive

end NumSpec.Pick
