namespace NumSpec.Edge

theorem compactDyadic_405_least {c : ℚ} (lo : earlySpuriousGuard ≤ c)
    (hi : c < spurious406Guard + 1/2^215) :
    IsLeast (compactDyadicPrecisions c) 405 := by
  have agree : compactDyadicAgrees 405 c := by
    rcases le_total c spurious406Guard with h | h
    · exact compactDyadic_405_through_guard h
    · exact (compactDyadic_405_distinct h hi).1
  refine ⟨⟨by decide, agree⟩, ?_⟩
  intro p hp
  exact compactDyadic_spurious_lower (p := p) hp.1 lo hp.2

theorem compactDyadic_405_minima {c : ℚ} (lo : spurious406Guard ≤ c)
    (hi : c < spurious406Guard + 1/2^215) :
    IsLeast (compactDyadicPrecisions c) 405 ∧ ¬ compactDyadicAgrees 406 c ∧
      ∃ b : ℕ, IsLeast (compactDyadicCutoffs c) b ∧ 407 ≤ b ∧ b ≤ 422 := by
  have guard : earlySpuriousGuard ≤ spurious406Guard := by decide +kernel
  obtain ⟨_, fail406, _, b, _, hb, _, lower, upper⟩ := compactDyadic_405_distinct lo hi
  exact ⟨compactDyadic_405_least (guard.trans lo) hi, fail406, b, hb, lower, upper⟩

example : IsLeast (compactDyadicPrecisions earlySpuriousGuard) 405 :=
  compactDyadic_405_least (c := earlySpuriousGuard) le_rfl (by decide +kernel)

example : IsLeast (compactDyadicPrecisions spurious406Guard) 405 ∧
    ¬ compactDyadicAgrees 406 spurious406Guard ∧
    ∃ b : ℕ, IsLeast (compactDyadicCutoffs spurious406Guard) b ∧ 407 ≤ b ∧ b ≤ 422 :=
  compactDyadic_405_minima (c := spurious406Guard) le_rfl (by decide +kernel)

example : IsLeast (compactDyadicPrecisions (spurious406Guard + 1/2^216)) 405 :=
  (compactDyadic_405_minima (c := spurious406Guard + 1/2^216)
    (by decide +kernel) (by decide +kernel)).1

end NumSpec.Edge
