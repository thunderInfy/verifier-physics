namespace NumSpec.Edge

def range424Residues (k e a f d w : ℤ) (errors : List ℤ) : Bool :=
  if a = 1 ∧ f = 1 ∧ d = 1 ∧ w = 1 then
    decide (0 ∈ errors)
  else
    decide ((0 < a ∧ a ∣ 32) ∧ (0 < f ∧ f ∣ 32) ∧ (0 < d ∧ d ∣ 32) ∧
      (0 < w ∧ w ∣ 32)) &&
    (List.range 17).all fun r => decide (range424Error k e a f d w r ∈ errors)

theorem compactDyadic_424_residues {k e a f d w : ℤ} {errors : List ℤ}
    (ok : range424Residues k e a f d w errors = true) :
    (0 < a ∧ a ∣ 32) ∧ (0 < f ∧ f ∣ 32) ∧ (0 < d ∧ d ∣ 32) ∧
    (0 < w ∧ w ∣ 32) ∧ ∀ X : ℤ, range424Error k e a f d w X ∈ errors := by
  unfold range424Residues at ok
  split at ok
  · next h =>
    obtain ⟨rfl, rfl, rfl, rfl⟩ := h
    have one : (0 : ℤ) < 1 ∧ (1 : ℤ) ∣ 32 := by decide
    refine ⟨one, one, one, one, fun X => ?_⟩
    simpa [range424Error, range424Round, mul_assoc] using of_decide_eq_true ok
  · simp only [Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, List.mem_range] at ok
    obtain ⟨⟨ha, hf, hd, hw⟩, checked⟩ := ok
    refine ⟨ha, hf, hd, hw, fun X => ?_⟩
    -- Opposite residues share an error, with 0 and 16 their own opposites.
    obtain ⟨r, hr, res⟩ : ∃ r : ℕ, r < 17 ∧
        ((r : ℤ) % 32 = X % 32 ∨ (r : ℤ) % 32 = (-X) % 32) := by
      by_cases h : X % 32 ≤ 16
      · exact ⟨(X % 32).toNat, by omega, .inl (by omega)⟩
      · exact ⟨((-X) % 32).toNat, by omega, .inr (by omega)⟩
    rw [← compactDyadic_424_period ha hf hd hw res]
    exact checked r hr

end NumSpec.Edge
