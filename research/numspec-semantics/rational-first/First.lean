namespace NumSpec.Edge

example : levels 12 = [0, 0, 0, -1, 0, -1/2, 0, 1, 1/2, 0, -1/3, 1/3] := by decide +kernel

-- Decreasing magnitude lets the kernel check the second sort by pairwise order.
private theorem paper_prefix_eleven : HoldsOn Paper.spec (levels 11) := by
  have sub : levels 11 ⊆ [-1, 1, -1/2, 1/2, -1/3, 0] := by decide +kernel
  apply refineBound_restrict sub
  apply (searchQuadratic_none_iff _ _).mp
  simp only [searchQuadratic, List.mergeSort_eq_insertionSort (· ≤ ·)]
  rw [List.mergeSort_of_pairwise] <;> decide +kernel

private theorem paper_prefix_twelve : ¬ HoldsOn Paper.spec (levels 12) := by
  have sub : [-(1/3), 1/3, 1/2] ⊆ levels 12 := by decide +kernel
  intro safe
  have h := refineBound_restrict sub safe
  rw [Paper.spec, local_three_iff (by norm_num) (by norm_num)] at h
  norm_num at h

theorem paper_first_prefix_iff (B : ℕ) :
    (∃ w, searchQuadratic Paper.spec (levels B) = some w ∧ check Paper.spec w = true) ↔
      12 ≤ B := by
  constructor
  · rintro ⟨w, hit, _⟩
    by_contra h
    have safe := refineBound_restrict (levels_subset (show B ≤ 11 by omega)) paper_prefix_eleven
    rw [(searchQuadratic_none_iff _ _).mpr safe] at hit
    contradiction
  · intro h
    have fail : ¬ HoldsOn Paper.spec (levels B) :=
      fun safe => paper_prefix_twelve (refineBound_restrict (levels_subset h) safe)
    obtain ⟨w, hit⟩ := Option.ne_none_iff_exists'.mp (mt (searchQuadratic_none_iff _ _).mp fail)
    exact ⟨w, hit, searchQuadratic_sound hit⟩

/-- State height and decoder prefix length are independent budgets. -/
theorem paper_height_and_prefix_iff (H B : ℕ) :
    ((∃ xs : List ℚ, HeightBound xs H ∧ ¬ HoldsOn Paper.spec xs) ↔ 3 ≤ H) ∧
    ((∃ w, searchQuadratic Paper.spec (levels B) = some w ∧ check Paper.spec w = true) ↔
      12 ≤ B) :=
  ⟨paper_min_height_iff H, paper_first_prefix_iff B⟩

end NumSpec.Edge
