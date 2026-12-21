namespace NumSpec.Edge

example {c : ℚ} (hi : c ≤ spurious406Guard) :
    compactDyadicAgrees 405 c :=
  compactDyadic_405_through_guard hi

example {c : ℚ} (lo : spurious406Guard ≤ c) (hi : c < spurious406Guard + 1/2^215) :
    compactDyadicAgrees 405 c ∧ ¬ compactDyadicAgrees 406 c ∧
      ∃ a b : ℕ, IsLeast (compactDyadicPrecisions c) a ∧
        IsLeast (compactDyadicCutoffs c) b ∧ a ≤ 405 ∧ 407 ≤ b ∧ b ≤ 422 :=
  compactDyadic_405_distinct lo hi

example : compactDyadicAgrees 405 spurious406Guard :=
  compactDyadic_405_through_guard le_rfl

example : ∃ a b : ℕ,
    IsLeast (compactDyadicPrecisions (spurious406Guard + 1/2^216)) a ∧
    IsLeast (compactDyadicCutoffs (spurious406Guard + 1/2^216)) b ∧ a < b := by
  obtain ⟨_, _, a, b, ha, hb, low, high, _⟩ :=
    compactDyadic_405_distinct (c := spurious406Guard + 1/2^216)
      (by decide +kernel) (by decide +kernel)
  exact ⟨a, b, ha, hb, lt_of_le_of_lt low (lt_of_lt_of_le (by decide : (405 : ℕ) < 407) high)⟩

example :
    let g := spurious406Guard
    let r := g + 1/2^215
    let k := fun c : ℚ => ⌊2^215 * c⌋
    k (g - 1/2^215) = k g - 1 ∧ k (g + 1/2^216) = k g ∧
    k (r - 1/2^230) = k g ∧ k r = k g + 1 ∧
    r < first428E + first428Step := by decide +kernel

end NumSpec.Edge
