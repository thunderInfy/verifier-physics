namespace NumSpec.Invisible

/-- Axis and diagonal generators, then the sum of the generators in each sector. -/
def positions : List (ℚ × ℚ) :=
  [(1, 0), (-1, 0), (0, 1), (0, -1),
   (1, 1), (1, -1), (-1, 1), (-1, -1),
   (2, 1), (2, -1), (-2, 1), (-2, -1),
   (1, 2), (1, -2), (-1, 2), (-1, -2)]

theorem sixteen : ∀ z ∈ positions,
    eval z.1 z.2 (flux (1/2)) = eval z.1 z.2 Paper.localFlux := by
  have h : positions.all (fun z =>
      decide (eval z.1 z.2 (flux (1/2)) = eval z.1 z.2 Paper.localFlux)) = true := by
    decide +kernel
  simpa only [List.all_eq_true, decide_eq_true_eq] using h

theorem unit_gap :
    eval (1 : ℚ) (1/4) (flux (1/2)) - eval 1 0 (flux (1/2)) = 1/64 := by
  decide +kernel

/-- Forward sector with p ≥ q ≥ 0. -/
theorem unresolved :
    Sectors.coefficients (flux (1/2)) false true true true = none := by
  decide +kernel

#print axioms sixteen
#print axioms unit_gap
#print axioms unresolved

end NumSpec.Invisible
