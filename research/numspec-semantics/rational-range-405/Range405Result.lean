namespace NumSpec.Edge

theorem compactDyadic_405_through_guard {c : ℚ} (hi : c ≤ spurious406Guard) :
    compactDyadicAgrees 405 c :=
  compactDyadic_405_agree Direct.check_closed compactDyadic_405_exhaust hi

theorem compactDyadic_405_distinct {c : ℚ}
    (lo : spurious406Guard ≤ c) (hi : c < spurious406Guard + 1/2^215) :
    compactDyadicAgrees 405 c ∧ ¬ compactDyadicAgrees 406 c ∧
      ∃ a b : ℕ, IsLeast (compactDyadicPrecisions c) a ∧
        IsLeast (compactDyadicCutoffs c) b ∧ a ≤ 405 ∧ 407 ≤ b ∧ b ≤ 422 :=
  compactDyadic_405_separation (compactDyadic_405_through_guard le_rfl)
    ⟨by decide, fun _ hp => compactDyadic_422_through_range hp spurious406_gaps.2.2.1⟩ lo hi

end NumSpec.Edge
