namespace NumSpec.Edge

/-- Rounding the index of 1/3 to nearest, with half ties upward. -/
theorem grid_nearest_bound (K : ℕ) :
    |3 * ⌊2 * (K : ℚ) / 3 + 1 / 2⌋ - 2 * (K : ℤ)| ≤ 1 := by
  let q := 2 * (K : ℚ) / 3 + 1 / 2
  have upper : 6 * ⌊q⌋ ≤ 4 * (K : ℤ) + 3 := by
    have h : 6 * (⌊q⌋ : ℚ) ≤ 4 * (K : ℚ) + 3 := by
      have hle : (⌊q⌋ : ℚ) ≤ 2 * (K : ℚ) / 3 + 1 / 2 := Int.floor_le q
      linarith only [hle]
    exact_mod_cast h
  have lower : 4 * (K : ℤ) < 6 * ⌊q⌋ + 3 := by
    have h : 4 * (K : ℚ) < 6 * (⌊q⌋ : ℚ) + 3 := by
      have hlt : 2 * (K : ℚ) / 3 + 1 / 2 < (⌊q⌋ : ℚ) + 1 := Int.lt_floor_add_one q
      linarith only [hlt]
    exact_mod_cast h
  change |3 * ⌊q⌋ - 2 * (K : ℤ)| ≤ 1
  rw [abs_le]
  omega

/-- The three-level cutoff lies in the cell starting at the rounded third. -/
theorem grid_cut {K : ℕ} (hK : 3 ≤ K) {m : ℤ} (hm : |3 * m - 2 * (K : ℤ)| ≤ 1) :
    (m : ℚ) / (2 * (K : ℚ)) ≤ (K : ℚ) / (3 * (K : ℚ) - 2) ∧
    (K : ℚ) / (3 * (K : ℚ) - 2) < ((m : ℚ) + 1) / (2 * (K : ℚ)) := by
  have hk : (3 : ℚ) ≤ K := by exact_mod_cast hK
  have hd : 0 < 3 * (K : ℚ) - 2 := by linarith
  have hg : 0 < 2 * (K : ℚ) := by linarith
  obtain ⟨lo, hi⟩ := abs_le.mp hm
  have low : -1 ≤ 3 * (m : ℚ) - 2 * (K : ℚ) := by exact_mod_cast lo
  have high : 3 * (m : ℚ) - 2 * (K : ℚ) ≤ 1 := by exact_mod_cast hi
  rw [div_le_div_iff₀ hg hd, div_lt_div_iff₀ hd hg]
  constructor
  · linarith only [hk, mul_le_mul_of_nonneg_right high hd.le]
  · linarith only [hk, mul_le_mul_of_nonneg_right low hd.le]

theorem local_three_grid_iff {K : ℕ} (hK : 3 ≤ K) {m : ℤ}
    (hm : |3 * m - 2 * (K : ℤ)| ≤ 1) (j : ℤ) :
    let x := 1 - 1 / (K : ℚ)
    HoldsOn ⟨Paper.localFlux, (j : ℚ) / (2 * (K : ℚ))⟩ [-x, x, 1] ↔ j ≤ m := by
  intro x
  have hk : (3 : ℚ) ≤ K := by exact_mod_cast hK
  have pos : 0 < (K : ℚ) := by linarith
  have hx : 0 < x := sub_pos.mpr ((div_lt_iff₀ pos).mpr (by linarith))
  have hxy : x < 1 := sub_lt_self _ (div_pos zero_lt_one pos)
  have cut : 1 / (1 + 2 * x) = (K : ℚ) / (3 * (K : ℚ) - 2) := by
    rw [div_eq_div_iff (by linarith : 1 + 2 * x ≠ 0) (by linarith : 3 * (K : ℚ) - 2 ≠ 0)]
    dsimp only [x]
    linarith only [div_mul_cancel₀ (1 : ℚ) pos.ne']
  rw [local_three_iff hx hxy, cut]
  obtain ⟨lo, hi⟩ := grid_cut hK hm
  have hg : 0 < 2 * (K : ℚ) := by linarith
  constructor
  · intro h
    have step : (j : ℚ) < (m : ℚ) + 1 := (div_lt_div_iff_of_pos_right hg).mp (h.trans_lt hi)
    have : j < m + 1 := by exact_mod_cast step
    omega
  · intro h
    exact (div_le_div_of_nonneg_right (by exact_mod_cast h) hg.le).trans lo

theorem local_three_grid_floor_iff {K : ℕ} (hK : 3 ≤ K) (j : ℤ) :
    let x := 1 - 1 / (K : ℚ)
    HoldsOn ⟨Paper.localFlux, (j : ℚ) / (2 * (K : ℚ))⟩ [-x, x, 1] ↔
      j ≤ ⌊2 * (K : ℚ) / 3 + 1 / 2⌋ :=
  local_three_grid_iff hK (grid_nearest_bound K) j

/-- At K = 2 the next proposal equals the cutoff and still preserves order. -/
theorem local_three_grid_two :
    ⌊2 * (2 : ℚ) / 3 + 1 / 2⌋ = 1 ∧ |3 * (1 : ℤ) - 2 * 2| ≤ 1 ∧
    (2 : ℚ) / (3 * 2 - 2) = (2 : ℚ) / (2 * 2) ∧
    HoldsOn ⟨Paper.localFlux, 2 / (2 * 2)⟩ [-(1 - 1 / 2), 1 - 1 / 2, 1] ∧
    ¬ (2 : ℤ) ≤ 1 := by
  rw [local_three_iff (x := 1 - 1 / 2) (y := 1) (by decide +kernel) (by decide +kernel)]
  decide +kernel

end NumSpec.Edge
