namespace NumSpec.Edge

theorem compactDyadic_424_through_range {p : ℕ} (hp : 424 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    compactDyadicAgrees p c := by
  rcases lt_or_ge p 427 with low | high
  · exact compactDyadic_424_426_agree hp (Nat.le_of_lt_succ low) hi
  · exact compactDyadic_427_through_range high hi

theorem compactDyadic_first_range424 {p : ℕ} (pl : 424 ≤ p) (pu : p ≤ 426) :
    ∃ m : ℕ, FirstRange424 p m ∧ 96*(first428Lower+1027001) ≤ m ∧
      (m : ℚ)/2^114 ≤ movingLowB :=
  (compactDyadic_424_first_iff pl pu).mp fun _ hi => compactDyadic_424_through_range pl hi

theorem compactDyadic_424_range_iff {c : ℚ}
    (lo : first428E + 2 * first428Step ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) {p : ℕ} (hp : 1 ≤ p) :
    compactDyadicAgrees p c ↔ 424 ≤ p :=
  ⟨compactDyadic_three_two_lower hp lo, fun h => compactDyadic_424_through_range h hi⟩

theorem compactDyadic_424_range_least {c : ℚ}
    (lo : first428E + 2 * first428Step ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    IsLeast (compactDyadicPrecisions c) 424 ∧ IsLeast (compactDyadicCutoffs c) 424 := by
  have least : IsLeast (compactDyadicPrecisions c) 424 :=
    ⟨⟨by decide, compactDyadic_424_through_range le_rfl hi⟩,
      fun _ mem => (compactDyadic_424_range_iff lo hi mem.1).mp mem.2⟩
  exact ⟨least, ⟨by decide, fun _ hp => compactDyadic_424_through_range hp hi⟩,
    fun p mem => least.2 ⟨mem.1, mem.2 p le_rfl⟩⟩

end NumSpec.Edge
