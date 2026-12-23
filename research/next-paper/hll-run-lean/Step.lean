import Face

/-!
# One step of one cell, and of a row

At a CFL number of at most 1 for the three cells of the update, the new depth is positive.
-/

namespace OneStep

theorem momentum {U : State} (h : 0 < U.1) : U.2 = U.1 * vel U := by rw [vel, mul_div_cancel₀ _ h.ne']

/-- **One step of one cell**: `S` bounds the speed of the file in the three cells, and `lam * S <= 1`. -/
theorem update_pos {g lam S : ℝ} {A B C : State} (hg : 0 < g) (hA : 0 < A.1) (hB : 0 < B.1) (hC : 0 < C.1)
    (hl : 0 < lam) (sA : hll.speedAt g A ≤ S) (sB : hll.speedAt g B ≤ S) (sC : hll.speedAt g C ≤ S)
    (cfl : lam * S ≤ 1) : 0 < (hll.update g lam A B C).1 := by
  rw [speed_eq] at sA sB sC
  have cA : 0 < √(g * A.1) := Real.sqrt_pos.2 (mul_pos hg hA)
  have cB : 0 < √(g * B.1) := Real.sqrt_pos.2 (mul_pos hg hB)
  have cC : 0 < √(g * C.1) := Real.sqrt_pos.2 (mul_pos hg hC)
  have uB : |vel B| ≤ S := by linarith
  have hS : 0 < S := by linarith [abs_nonneg (vel B)]
  -- the speeds of the cells are among those in p and q
  have right : ∀ U V : State, vel V + √(g * V.1) ≤ toRight g U V := fun _ _ =>
    (le_max_right _ _).trans (le_max_left _ _)
  have left : ∀ U V : State, √(g * U.1) - vel U ≤ toLeft g U V := fun _ _ =>
    (le_max_right _ _).trans (le_max_left _ _)
  have R := flux_upper hS (toRight_nonneg g B C) (toLeft_nonneg g B C) (divisor_pos hg hB hC)
    (toRight_le hg hB hC sB sC) (toLeft_le hg hB hC sB sC) uB hB hC (by linarith [right B C] : vel C < _)
  have L := flux_lower hS (toRight_nonneg g A B) (toLeft_nonneg g A B) (divisor_pos hg hA hB)
    (toRight_le hg hA hB sA sB) (toLeft_le hg hA hB sA sB) uB hA hB (by linarith [left A B] : -vel A < _)
  rw [← momentum hB, ← momentum hC, ← flux_fst] at R
  rw [← momentum hA, ← momentum hB, ← flux_fst] at L
  have loss : hll.numericalFlux.1.value (pairEnv g B C) - hll.numericalFlux.1.value (pairEnv g A B) < S * B.1 := by
    rcases (toLeft_nonneg g B C).eq_or_lt with q0 | q0
    · -- nothing comes from the right: `u >= c > 0`, so something comes from the left
      have p0 : 0 < toRight g A B := by linarith [left B C, right A B]
      linarith [R.1, L.2 p0]
    · linarith [R.2 q0, L.1]
  have h1 := mul_lt_mul_of_pos_left loss hl
  have h2 := mul_le_mul_of_nonneg_right cfl hB.le
  change 0 < B.1 - lam * _
  linarith

/-- The neighbours of a cell of the row are cells of the row. -/
theorem neighbours {n i : ℕ} (hi : i < n) : i - 1 < n ∧ min (i + 1) (n - 1) < n := by omega

/-- **One step of a row**: positive depths stay positive when every cell has a CFL number of at most 1. -/
theorem rowStep_pos {g lam : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) (hl : 0 < lam)
    (cfl : ∀ i < n, lam * hll.speedAt g (W i) ≤ 1) : ∀ i < n, 0 < (hll.rowStep g n lam W i).1 := by
  intro i hi
  obtain ⟨h1, h2⟩ := neighbours hi
  have s : ∀ j < n, hll.speedAt g (W j) ≤ 1 / lam := fun j hj => by
    rw [le_div_iff₀ hl, mul_comm]
    exact cfl j hj
  exact update_pos hg (hW _ h1) (hW _ hi) (hW _ h2) hl (s _ h1) (s _ hi) (s _ h2) (mul_one_div_cancel hl.ne').le

/-- All formulas of the file are defined on a row of positive depths. -/
theorem definedRow {g : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) : hll.DefinedRow g n W := by
  intro i hi
  obtain ⟨h1, h2⟩ := neighbours hi
  exact ⟨defined_cell hg (hW _ h1), defined_cell hg (hW _ hi), defined_cell hg (hW _ h2),
    defined_pair hg (hW _ h1) (hW _ hi), defined_pair hg (hW _ hi) (hW _ h2)⟩

end OneStep
