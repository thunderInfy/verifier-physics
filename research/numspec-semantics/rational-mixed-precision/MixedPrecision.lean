namespace NumSpec.Edge

private theorem proposalCell_mono (p : ℕ) : Monotone (proposalCell p) := by
  intro a b h
  exact div_le_div_of_nonneg_right (Int.cast_le.mpr (proposalIndex_mono p h)) (by positivity)

/-- Half a cell at 109 bits bounds every subsequent rounding error. -/
private theorem proposalCell_error {p : ℕ} (hp : 109 ≤ p) (c : ℚ) :
    |c - proposalCell p c| ≤ 1 / 2^111 := by
  have near := proposalIndex_nearest p c
  have scale : (2 : ℚ)^110 ≤ 2^(p + 1) := pow_le_pow_right₀ (by decide) (by omega)
  rw [show 2^(p + 1) * c - (proposalIndex p c : ℚ) =
      2^(p + 1) * (c - proposalCell p c) by
        rw [mul_sub, proposalCell, mul_div_cancel₀ _ (by positivity)],
    abs_mul, abs_of_pos (by positivity : (0 : ℚ) < 2^(p + 1))] at near
  apply (mul_le_mul_iff_right₀ (by positivity : (0 : ℚ) < 2^110)).mp
  exact (mul_le_mul_of_nonneg_right scale (abs_nonneg _)).trans
    (near.trans (by decide +kernel))

private theorem proposalCell_bounds {p : ℕ} (hp : 108 ≤ p) :
    proposalCell p (1/3) ≤ binaryCutoff 106 ∧
    binaryCutoff 106 < proposalCell p ((1 + 1 / refutationLimit) / 3) ∧
    proposalCell p heightProposal ≤ binaryCutoff 105 := by
  rcases hp.eq_or_lt with rfl | large
  · decide +kernel
  have error := fun c => abs_le.mp (proposalCell_error large c)
  refine ⟨?_, ?_, ?_⟩
  · exact le_trans (by linarith only [(error (1/3)).1] :
      proposalCell p (1/3) ≤ 1/3 + 1/2^111) (by decide +kernel)
  · exact lt_of_lt_of_le (by decide +kernel :
      binaryCutoff 106 < (1 + 1 / refutationLimit) / 3 - 1/2^111)
      (by linarith only [(error ((1 + 1 / refutationLimit) / 3)).2])
  · exact le_trans (by linarith only [(error heightProposal).1] :
      proposalCell p heightProposal ≤ heightProposal + 1/2^111) (by decide +kernel)

/-- The same three states work at every proposal precision from 108 onward. -/
private theorem binaryLevels106_cell {p : ℕ} (hp : 108 ≤ p) {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c) :
    HoldsOn ⟨Paper.localFlux, proposalCell p c⟩ (binaryLevels 106) ↔
      (⟨Paper.localFlux, c⟩ : Claim).holds := by
  obtain ⟨pass, fail, _⟩ := proposalCell_bounds hp
  rw [binaryLevels_iff (by decide), local_holds_iff]
  constructor
  · intro safe
    by_contra! above
    have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
      rw [div_le_iff₀ (by norm_num), mul_comm]
      exact refutation_gap ((unpackProposal_iff _ _).mp decoded).2.2.1 above
    exact (fail.trans_le (proposalCell_mono p gap)).not_ge safe
  · exact fun below => (proposalCell_mono p below).trans pass

/-- Explicit three-state witnesses at each minimum state precision. -/
theorem binaryLevels_mixed {p r : ℕ} {R : ℚ → ℤ} (nearest : NearestProposal p R)
    (minimum : (p = 105 ∧ r = 105) ∨ (p = 107 ∧ r = 107) ∨ (108 ≤ p ∧ r = 106)) :
    BinaryStates (binaryLevels r) r ∧
    ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
      (HoldsOn ⟨Paper.localFlux, (R c : ℚ) / 2^(p + 1)⟩ (binaryLevels r) ↔
        (⟨Paper.localFlux, c⟩ : Claim).holds) := by
  refine ⟨binaryLevels_states (by omega), ?_⟩
  intro arg c decoded lo hi
  rw [nearest.agrees (by omega) decoded lo hi]
  by_cases large : 108 ≤ p
  · rw [show r = 106 by omega]
    exact binaryLevels106_cell large decoded
  rw [show r = p by omega]
  exact (binaryLevels_shared (p := p) (by omega)).2 arg c decoded lo hi

/-- A state precision budget permits any fixed list representable within it. -/
theorem mixedPrecision_iff {p q : ℕ} (hp : 1 ≤ p) (_hq : 1 ≤ q) {R : ℚ → ℤ}
    (nearest : NearestProposal p R) :
    (∃ xs, BinaryStates xs q ∧
      ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
        (HoldsOn ⟨Paper.localFlux, (R c : ℚ) / 2^(p + 1)⟩ xs ↔
          (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔
      (p = 105 ∧ 105 ≤ q) ∨ (p = 107 ∧ 107 ≤ q) ∨ (108 ≤ p ∧ 106 ≤ q) := by
  constructor
  · rintro ⟨xs, states, correct⟩
    obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
    have reject := mt (correct _ _ decoded (by decide +kernel) (by decide +kernel)).mp fail
    have good : p = 105 ∨ p = 107 ∨ 108 ≤ p := by
      by_contra bad
      have third : unpackProposal [49, 47, 51] = some (1/3) := by decide +kernel
      have pass := (correct _ _ third (by decide +kernel) (by decide +kernel)).mpr
        ((local_holds_iff _).mpr le_rfl)
      rw [nearestProposal_collision hp nearest (by omega)] at pass
      exact reject pass
    rw [nearest.agrees (by omega) decoded (by decide +kernel) (by decide +kernel)] at reject
    have bound (s : ℕ) (safe : proposalCell p heightProposal ≤ binaryCutoff s) : s < q :=
      lt_of_not_ge fun le => reject (local_binary_safe (states.mono le) safe)
    rcases good with rfl | rfl | large
    · exact .inl ⟨rfl, bound 104 (by decide +kernel)⟩
    · exact .inr (.inl ⟨rfl, bound 106 (by decide +kernel)⟩)
    · exact .inr (.inr ⟨large, bound 105 (proposalCell_bounds large).2.2⟩)
  · intro good
    obtain ⟨r, fits, minimum⟩ : ∃ r ≤ q,
        (p = 105 ∧ r = 105) ∨ (p = 107 ∧ r = 107) ∨ (108 ≤ p ∧ r = 106) := by
      rcases good with h | h | h
      · exact ⟨105, h.2, .inl ⟨h.1, rfl⟩⟩
      · exact ⟨107, h.2, .inr (.inl ⟨h.1, rfl⟩)⟩
      · exact ⟨106, h.2, .inr (.inr ⟨h.1, rfl⟩)⟩
    obtain ⟨states, correct⟩ := binaryLevels_mixed nearest minimum
    exact ⟨binaryLevels r, states.mono fits, correct⟩

theorem nearestSharedPrecision_iff {p : ℕ} (hp : 1 ≤ p) {R : ℚ → ℤ}
    (nearest : NearestProposal p R) :
    (∃ xs, BinaryStates xs p ∧
      ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
        (HoldsOn ⟨Paper.localFlux, (R c : ℚ) / 2^(p + 1)⟩ xs ↔
          (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔ p = 105 ∨ 107 ≤ p := by
  rw [mixedPrecision_iff hp hp nearest]
  omega

theorem binaryLevels_overspecified {R : ℚ → ℤ} (nearest : NearestProposal 108 R) :
    (⟨Paper.localFlux, 1/3⟩ : Claim).holds ∧
    HoldsOn ⟨Paper.localFlux, (R (1/3) : ℚ) / 2^109⟩ (binaryLevels 106) ∧
    ¬ HoldsOn ⟨Paper.localFlux, (R (1/3) : ℚ) / 2^109⟩ (binaryLevels 109) := by
  have third : unpackProposal [49, 47, 51] = some (1/3) := by decide +kernel
  have real := (local_holds_iff (1/3)).mpr le_rfl
  have works := (binaryLevels_mixed (r := 106) nearest (by decide)).2
    _ _ third (by decide +kernel) (by decide +kernel)
  refine ⟨real, works.mpr real, ?_⟩
  rw [nearest.agrees (by decide) third (by decide +kernel) (by decide +kernel),
    binaryLevels_iff (by decide)]
  decide +kernel

end NumSpec.Edge
