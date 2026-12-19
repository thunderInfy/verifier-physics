namespace NumSpec.Edge

private theorem third_index_bound (p : ℕ) :
    |3 * proposalIndex p (1/3) - (2 : ℤ)^(p + 1)| ≤ 1 := by
  simpa only [proposalIndex, pow_succ', mul_one_div, Nat.cast_pow, Nat.cast_ofNat]
    using grid_nearest_bound (2^p)

/-- Doubling the scale reverses the sign of the rounding error at one third. -/
theorem proposalIndex_third_error (p : ℕ) :
    3 * proposalIndex p (1/3) - (2 : ℤ)^(p + 1) = if p % 2 = 1 then -1 else 1 := by
  induction p with
  | zero => decide +kernel
  | succ p ih =>
    have h := abs_le.mp (third_index_bound (p + 1))
    rw [pow_succ (2 : ℤ) (p + 1)] at h ⊢
    split at ih <;> split <;> omega

private theorem binaryLevels_finer_iff {p q : ℕ} (hp : 2 ≤ p) (lt : p < q) :
    HoldsOn ⟨Paper.localFlux, proposalCell p (1/3)⟩ (binaryLevels q) ↔ p % 2 = 1 := by
  let j := proposalIndex p (1/3) * (2 : ℤ)^(q - p)
  have exps : p + 1 + (q - p) = q + 1 := by omega
  have cell : proposalCell p (1/3) = (j : ℚ) / 2^(q + 1) := by
    have scale : (2 : ℚ)^(q + 1) = 2^(p + 1) * 2^(q - p) := by rw [← pow_add, exps]
    unfold j proposalCell
    rw [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, scale, mul_div_mul_right _ _ (by positivity)]
  have hK : 3 ≤ (2 : ℕ)^q :=
    le_trans (by decide : 3 ≤ (2 : ℕ)^2) (Nat.pow_le_pow_right (by decide) (hp.trans lt.le))
  have grid : HoldsOn ⟨Paper.localFlux, (j : ℚ) / 2^(q + 1)⟩ (binaryLevels q) ↔
      j ≤ proposalIndex q (1/3) := by
    simpa only [binaryLevels, proposalIndex, pow_succ', mul_one_div, Nat.cast_pow, Nat.cast_ofNat]
      using local_three_grid_floor_iff hK j
  rw [cell, grid]
  have err : 3 * j - (2 : ℤ)^(q + 1) = (if p % 2 = 1 then -1 else 1) * (2 : ℤ)^(q - p) := by
    rw [← proposalIndex_third_error, sub_mul, mul_assoc, ← pow_add, exps]
  have large : 1 < (2 : ℤ)^(q - p) := one_lt_pow₀ (by decide) (by omega)
  have bound := abs_le.mp (third_index_bound q)
  split at err <;> simp only [neg_mul, one_mul] at err <;> omega

theorem binaryLevels_cell_third_iff {p q : ℕ} (hp : 2 ≤ p) (hq : 1 ≤ q) :
    HoldsOn ⟨Paper.localFlux, proposalCell p (1/3)⟩ (binaryLevels q) ↔
      q ≤ p ∨ p % 2 = 1 := by
  rcases le_or_gt q p with le | lt
  · have pass := (binaryLevels_cell_iff hp (1/3)).mpr le_rfl
    exact iff_of_true (local_binary_safe ((binaryLevels_states hq).mono le)
      ((binaryLevels_iff (by omega) _).mp pass)) (Or.inl le)
  · rw [binaryLevels_finer_iff hp lt, or_iff_right lt.not_ge]

/-- Every safe decoded bound in the critical binade passes after rounding the proposal. -/
theorem binaryLevels_cell_no_false_positives_iff {p q : ℕ} (hp : 2 ≤ p) (hq : 1 ≤ q) :
    (∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
      (⟨Paper.localFlux, c⟩ : Claim).holds →
        HoldsOn ⟨Paper.localFlux, proposalCell p c⟩ (binaryLevels q)) ↔
      q ≤ p ∨ p % 2 = 1 := by
  rw [← binaryLevels_cell_third_iff hp hq]
  constructor
  · intro passes
    exact passes [49, 47, 51] (1/3) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) ((local_holds_iff _).mpr le_rfl)
  · intro third _ c _ _ _ safe
    rw [binaryLevels_iff hq] at third ⊢
    have le := proposalIndex_mono p ((local_holds_iff c).mp safe)
    exact le_trans (div_le_div_of_nonneg_right (Int.cast_le.mpr le) (by positivity)) third

theorem binaryLevels_cell_108 :
    (⟨Paper.localFlux, 1/3⟩ : Claim).holds ∧
    HoldsOn ⟨Paper.localFlux, proposalCell 108 (1/3)⟩ (binaryLevels 108) ∧
    ¬ HoldsOn ⟨Paper.localFlux, proposalCell 108 (1/3)⟩ (binaryLevels 109) := by
  rw [local_holds_iff, binaryLevels_iff (p := 108) (by decide),
    binaryLevels_iff (p := 109) (by decide)]
  decide +kernel

end NumSpec.Edge
