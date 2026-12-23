import Face

/-!
# One step of one cell, and of a row

At a CFL number of at most 2/3 for the three cells of the update, the new depth is positive.
-/

namespace OneStep

/-- **One step of one cell**: `S` bounds the speed of the file in the three cells, and `lam * S <= 2/3`. -/
theorem update_pos {g lam S : ℝ} {A B C : State} (hg : 0 < g) (hA : 0 < A.1) (hB : 0 < B.1) (hC : 0 < C.1)
    (hl : 0 < lam) (sA : hh1.speedAt g A ≤ S) (sB : hh1.speedAt g B ≤ S) (sC : hh1.speedAt g C ≤ S)
    (cfl : lam * S ≤ 2 / 3) : 0 < (hh1.update g lam A B C).1 := by
  rw [speed_eq] at sA sB sC
  have loss : hh1.numericalFlux.1.value (pairEnv g B C) - hh1.numericalFlux.1.value (pairEnv g A B) <
      3 / 2 * S * B.1 := by
    linarith [flux_upper hg hB hC sB sC, flux_lower hg hA hB sA sB]
  have h1 := mul_lt_mul_of_pos_left loss hl
  have h2 := mul_le_mul_of_nonneg_right cfl hB.le
  change 0 < B.1 - lam * _
  linarith

/-- The neighbours of a cell of the row are cells of the row. -/
theorem neighbours {n i : ℕ} (hi : i < n) : i - 1 < n ∧ min (i + 1) (n - 1) < n := by omega

/-- **One step of a row**: positive depths stay positive when every cell has a CFL number of at most 2/3. -/
theorem rowStep_pos {g lam : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) (hl : 0 < lam)
    (cfl : ∀ i < n, lam * hh1.speedAt g (W i) ≤ 2 / 3) : ∀ i < n, 0 < (hh1.rowStep g n lam W i).1 := by
  intro i hi
  obtain ⟨h1, h2⟩ := neighbours hi
  have s : ∀ j < n, hh1.speedAt g (W j) ≤ 2 / 3 / lam := fun j hj => by
    rw [le_div_iff₀ hl, mul_comm]
    exact cfl j hj
  exact update_pos hg (hW _ h1) (hW _ hi) (hW _ h2) hl (s _ h1) (s _ hi) (s _ h2) (mul_div_cancel₀ _ hl.ne').le

/-- All formulas of the file are defined on a row of positive depths. -/
theorem definedRow {g : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) : hh1.DefinedRow g n W := by
  intro i hi
  obtain ⟨h1, h2⟩ := neighbours hi
  exact ⟨defined_cell hg (hW _ h1), defined_cell hg (hW _ hi), defined_cell hg (hW _ h2),
    defined_pair hg (hW _ h1) (hW _ hi), defined_pair hg (hW _ hi) (hW _ h2)⟩

end OneStep
