namespace NumSpec.Edge

/-- At the same bound, the canonical list passes exactly when every list in budget passes. -/
theorem binaryLevels_iff_forall {q : ℕ} (hq : 1 ≤ q) (b : ℚ) :
    HoldsOn ⟨Paper.localFlux, b⟩ (binaryLevels q) ↔
      ∀ xs, BinaryStates xs q → HoldsOn ⟨Paper.localFlux, b⟩ xs := by
  constructor
  · intro pass xs states
    exact local_binary_safe states ((binaryLevels_iff hq b).mp pass)
  · exact fun allLists => allLists _ (binaryLevels_states hq)

/-- Exact state precisions for the canonical list after nearest proposal rounding. -/
theorem canonicalPrecision_iff {p q : ℕ} (hp : 1 ≤ p) (hq : 1 ≤ q) {R : ℚ → ℤ}
    (nearest : NearestProposal p R) :
    (∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
      (HoldsOn ⟨Paper.localFlux, (R c : ℚ) / 2^(p + 1)⟩ (binaryLevels q) ↔
        (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔
      ((p = 105 ∧ 105 ≤ q) ∨ (p = 107 ∧ 107 ≤ q) ∨ (108 ≤ p ∧ 106 ≤ q)) ∧
        (q ≤ p ∨ p % 2 = 1) := by
  constructor
  · intro correct
    have budget := (mixedPrecision_iff hp hq nearest).mp
      ⟨binaryLevels q, binaryLevels_states hq, correct⟩
    have large : 105 ≤ p := by omega
    refine ⟨budget, (binaryLevels_cell_third_iff (p := p) (by omega) hq).mp ?_⟩
    have third : unpackProposal [49, 47, 51] = some (1/3) := by decide +kernel
    have pass := (correct _ _ third (by decide +kernel) (by decide +kernel)).mpr
      ((local_holds_iff _).mpr le_rfl)
    rw [nearest.agrees large third (by decide +kernel) (by decide +kernel)] at pass
    exact pass
  · rintro ⟨budget, limit⟩
    obtain ⟨xs, states, correct⟩ := (mixedPrecision_iff hp hq nearest).mpr budget
    intro arg c decoded lo hi
    constructor
    · intro pass
      exact (correct arg c decoded lo hi).mp ((binaryLevels_iff_forall hq _).mp pass xs states)
    · rw [nearest.agrees (by omega) decoded lo hi]
      exact (binaryLevels_cell_no_false_positives_iff (p := p) (by omega) hq).mpr limit
        arg c decoded lo hi

end NumSpec.Edge
