namespace NumSpec.Edge

/-- Ties go up, so a midpoint separates the indices exactly when it lies in (b, a]. -/
theorem proposalIndex_lt_iff_boundary (p : ℕ) (a b : ℚ) :
    proposalIndex p b < proposalIndex p a ↔
      ∃ j : ℤ, 2^(p+2) * b < 2*(j : ℚ) + 1 ∧ 2*(j : ℚ) + 1 ≤ 2^(p+2) * a := by
  rw [pow_succ (2 : ℚ) (p+1)]
  constructor
  · intro drop
    have lo : 2^(p+1) * b + 1/2 < (proposalIndex p a : ℚ) := Int.floor_lt.mp drop
    have hi : (proposalIndex p a : ℚ) ≤ 2^(p+1) * a + 1/2 := Int.floor_le _
    refine ⟨proposalIndex p a - 1, ?_, ?_⟩
    · push_cast
      linarith only [lo]
    · push_cast
      linarith only [hi]
  · rintro ⟨j, lo, hi⟩
    unfold proposalIndex
    refine lt_of_lt_of_le (b := j + 1) (Int.floor_lt.mpr ?_) (Int.le_floor.mpr ?_)
    · push_cast
      linarith only [lo]
    · push_cast
      linarith only [hi]

theorem checkOutput_iff_boundary (p : ℕ) (s : Claim) (w : Witness) :
    checkOutput p s w = true ↔ check s w = true ∧
      ∃ j : ℤ, 2^(p+2) * H s.flux w.lam w.v < 2*(j : ℚ) + 1 ∧
        2*(j : ℚ) + 1 ≤ 2^(p+2) * H s.flux w.lam w.u := by
  rw [← proposalIndex_lt_iff_boundary]
  constructor
  · intro hit
    refine ⟨checkOutput_implies_check hit, ?_⟩
    rw [checkOutput, decide_eq_true_eq] at hit
    exact hit.2.2.2.2
  · rintro ⟨exactCheck, drop⟩
    rw [check, decide_eq_true_eq] at exactCheck
    obtain ⟨pos, hu, hv, ord, _⟩ := exactCheck
    rw [checkOutput, decide_eq_true_eq]
    exact ⟨pos, hu, hv, ord, drop⟩

theorem midpointWitness_checkOutput_iff {p : ℕ} (hp : 1 ≤ p) {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c) :
    checkOutput p ⟨Paper.localFlux, c⟩ midpointWitness = true ↔
      (p = 1 ∨ 218 ≤ p) ∧ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  rw [checkOutput_iff_boundary, ← proposalIndex_lt_iff_boundary,
    midpointWitness_check_iff decoded, midpointWitness_output_iff hp, and_comm]

theorem midpointWitness_output_correct_iff {p : ℕ} (hp : 1 ≤ p) :
    (∀ arg c, unpackProposal arg = some c →
      (checkOutput p ⟨Paper.localFlux, c⟩ midpointWitness = true ↔
        ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔ p = 1 ∨ 218 ≤ p := by
  constructor
  · intro correct
    have half : unpackProposal [49, 47, 50] = some (1/2) := by decide +kernel
    have hit := (correct _ _ half).mpr Paper.refuted
    exact ((midpointWitness_checkOutput_iff hp half).mp hit).1
  · intro good arg c decoded
    rw [midpointWitness_checkOutput_iff hp decoded, and_iff_right good]

theorem fixedWitness_checkOutput_implies_midpoint (p : ℕ) {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c)
    (hit : checkOutput p ⟨Paper.localFlux, c⟩ fixedWitness = true) :
    checkOutput p ⟨Paper.localFlux, c⟩ midpointWitness = true := by
  obtain ⟨large, fail⟩ := (fixedWitness_checkOutput_iff p decoded).mp hit
  exact (midpointWitness_checkOutput_iff (p := p) (by omega) decoded).mpr ⟨.inr (by omega), fail⟩

theorem checkOutput_one_bit_strict :
    unpackProposal [49, 47, 50] = some (1/2) ∧
    checkOutput 1 ⟨Paper.localFlux, 1/2⟩ fixedWitness = false ∧
    checkOutput 1 ⟨Paper.localFlux, 1/2⟩ midpointWitness = true := by
  decide +kernel

end NumSpec.Edge
