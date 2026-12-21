namespace NumSpec.Edge

theorem compactDyadic_424_adjacent_iff {i j : ℕ} {c : ℚ}
    (lo : first428E + 2 * first428Step ≤ c) (hi : c ≤ 1/2)
    (individual : IsLeast (compactDyadicPrecisions c) i)
    (uniform : IsLeast (compactDyadicCutoffs c) j) :
    i ≠ j ↔ ∃ p : ℕ, 424 ≤ p ∧ p ≤ 426 ∧ compactDyadicAgrees p c ∧ ¬ compactDyadicAgrees (p+1) c := by
  constructor
  · intro ne
    by_contra noDrop
    have ij : i ≤ j := individual.2 ⟨uniform.1.1, uniform.1.2 j le_rfl⟩
    apply ne
    apply le_antisymm ij
    apply uniform.2
    refine ⟨individual.1.1, ?_⟩
    have lower := compactDyadic_three_two_lower individual.1.1 lo individual.1.2
    intro q hq
    induction q, hq using Nat.le_induction with
    | base => exact individual.1.2
    | succ p hp agree =>
      by_cases high : 427 ≤ p
      · have cutoff := (compactDyadic_paired_cutoffs hi high).mp ⟨by omega, agree⟩
        exact cutoff.2 _ (Nat.le_succ p)
      · by_contra fail
        exact noDrop ⟨p, lower.trans hp, by omega, agree, fail⟩
  · rintro ⟨p, pl, _, agree, fail⟩
    have ip : i ≤ p := individual.2 ⟨by omega, agree⟩
    have pj : p+1 < j := lt_of_not_ge fun le => fail (uniform.1.2 _ le)
    omega

private theorem r424IntervalCases (P : ℕ → Prop) :
    (∃ p : ℕ, 424 ≤ p ∧ p ≤ 426 ∧ P p ∧ ¬ P (p+1)) ↔
      ((P 424 ∧ ¬ P 425) ∨ (P 425 ∧ ¬ P 426)) ∨ (P 426 ∧ ¬ P 427) := by
  constructor
  · rintro ⟨p, pl, pu, drop⟩
    rcases (show p = 424 ∨ p = 425 ∨ p = 426 by omega) with rfl | rfl | rfl
    · exact Or.inl (Or.inl drop)
    · exact Or.inl (Or.inr drop)
    · exact Or.inr drop
  · rintro ((h | h) | h)
    · exact ⟨424, le_rfl, by decide, h⟩
    · exact ⟨425, by decide, by decide, h⟩
    · exact ⟨426, by decide, le_rfl, h⟩

private theorem r424IntervalCompress (A B D c : ℚ) :
    ((c < A ∧ ¬ c < B) ∨ (c < B ∧ ¬ c < D)) ↔ c ∈ Set.Ico (min B D) (max A B) := by
  simp only [Set.mem_Ico, min_le_iff, lt_max_iff, not_lt]
  by_cases h : c < B
  · simp [h, h.not_ge]
  · simp [h, le_of_not_gt h]

theorem compactDyadic_424_different_iff {a b d m i j : ℕ}
    (ha : FirstRange424 424 a) (hb : FirstRange424 425 b) (hd : FirstRange424 426 d)
    (hm : First427 m) {c : ℚ} (lo : first428E + 2 * first428Step ≤ c) (hi : c ≤ 1/2)
    (individual : IsLeast (compactDyadicPrecisions c) i)
    (uniform : IsLeast (compactDyadicCutoffs c) j) :
    let A := (a : ℚ)/2^114
    let B := (b : ℚ)/2^114
    let D := (d : ℚ)/2^114
    let M := (m : ℚ)/2^110
    i ≠ j ↔ c ∈ (Set.Ico (min B D) (max A B) ∪ Set.Ico M D) := by
  dsimp only
  rw [compactDyadic_424_adjacent_iff lo hi individual uniform,
    r424IntervalCases (fun p => compactDyadicAgrees p c),
    ha.agree_iff, hb.agree_iff, hd.agree_iff, hm.agree_iff, r424IntervalCompress,
    Set.mem_union, not_lt]
  exact or_congr Iff.rfl and_comm

end NumSpec.Edge
