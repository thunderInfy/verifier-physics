namespace NumSpec.Edge

/-- The only rounding in the test is on the proposal in the critical binade. -/
def proposalCell (p : ℕ) (c : ℚ) : ℚ :=
  (proposalIndex p c : ℚ) / 2^(p + 1)

theorem binaryLevels_cell_iff {p : ℕ} (hp : 2 ≤ p) (c : ℚ) :
    HoldsOn ⟨Paper.localFlux, proposalCell p c⟩ (binaryLevels p) ↔
      proposalIndex p c ≤ proposalIndex p (1/3) := by
  have hK : 3 ≤ (2 : ℕ)^p :=
    le_trans (by decide : 3 ≤ (2 : ℕ)^2) (Nat.pow_le_pow_right (by decide) hp)
  simpa only [binaryLevels, proposalCell, proposalIndex, pow_succ', mul_one_div,
    Nat.cast_pow, Nat.cast_ofNat] using local_three_grid_floor_iff hK (proposalIndex p c)

/-- One fixed list works for all the decoded inputs at this precision. -/
theorem binaryLevels_shared {p : ℕ} (good : p = 105 ∨ 107 ≤ p) :
    BinaryStates (binaryLevels p) p ∧
    ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
      (HoldsOn ⟨Paper.localFlux, proposalCell p c⟩ (binaryLevels p) ↔
        (⟨Paper.localFlux, c⟩ : Claim).holds) := by
  refine ⟨binaryLevels_states (by omega), ?_⟩
  intro arg c decoded _ _
  rw [binaryLevels_cell_iff (by omega), local_holds_iff]
  have calibrated := roundedRefutes_iff good decoded
  rw [roundedRefutes, decide_eq_true_eq, local_holds_iff, not_le] at calibrated
  simpa only [not_lt] using not_congr calibrated

/-- Compare the finite test at the cell with the real claim at the original bound. -/
theorem sharedPrecision_iff {p : ℕ} (hp : 1 ≤ p) :
    (∃ xs, BinaryStates xs p ∧
      ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
        (HoldsOn ⟨Paper.localFlux, proposalCell p c⟩ xs ↔
          (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔ p = 105 ∨ 107 ≤ p := by
  constructor
  · rintro ⟨xs, _, correct⟩
    by_contra bad
    have same : proposalCell p (1/3) = proposalCell p heightProposal := by
      rw [proposalCell, proposalCell, proposalIndex_collision hp (by omega)]
    have third : unpackProposal [49, 47, 51] = some (1/3) := by decide +kernel
    have pass := (correct _ _ third (by decide +kernel) (by decide +kernel)).mpr
      ((local_holds_iff _).mpr le_rfl)
    rw [same] at pass
    obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
    exact fail ((correct _ _ decoded (by decide +kernel) (by decide +kernel)).mp pass)
  · exact fun good => ⟨binaryLevels p, binaryLevels_shared good⟩

theorem exactAndPredictor_iff {p : ℕ} (hp : 1 ≤ p) :
    ((∃ xs, CapturesLocal xs ∧ BinaryStates xs p) ∧
      (∃ predict : ℤ → Bool, ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
        (predict (proposalIndex p c) = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds))) ↔
      107 ≤ p := by
  rw [proposalPredictor_iff hp]
  constructor
  · rintro ⟨states, good⟩
    have bound : 106 ≤ p := capturesLocal_binary_isLeast.2 states
    omega
  · intro large
    exact ⟨⟨binaryLevels 106, binaryLevels_captures,
      (binaryLevels_states (p := 106) (by decide)).mono (by omega)⟩, Or.inr large⟩

theorem heightProposal_reversal :
    ¬ (⟨Paper.localFlux, heightProposal⟩ : Claim).holds ∧
    HoldsOn ⟨Paper.localFlux, heightProposal⟩ (binaryLevels 105) ∧
    ¬ HoldsOn ⟨Paper.localFlux, proposalCell 105 heightProposal⟩ (binaryLevels 105) ∧
    ¬ HoldsOn ⟨Paper.localFlux, heightProposal⟩ (binaryLevels 106) ∧
    HoldsOn ⟨Paper.localFlux, proposalCell 106 heightProposal⟩ (binaryLevels 106) := by
  simp only [local_holds_iff, binaryLevels_iff (p := 105) (by decide),
    binaryLevels_iff (p := 106) (by decide)]
  decide +kernel

end NumSpec.Edge
