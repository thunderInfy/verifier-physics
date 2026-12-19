namespace NumSpec.Edge

private theorem prefix_cutoff {x y D : ℚ} (hy : 0 < y) (hD : 0 < D)
    (ratio : x / y = 1 - 1 / D) :
    y / (y + 2 * x) = D / (3 * D - 2) := by
  have eq : (y + 2 * x) / y = (3 * D - 2) / D := by
    rw [add_div, div_self hy.ne', mul_div_assoc, ratio, sub_div, mul_div_cancel_right₀ _ hD.ne']
    ring
  calc
    y / (y + 2 * x) = 1 / ((y + 2 * x) / y) := by rw [div_div_eq_mul_div, one_mul]
    _ = D / (3 * D - 2) := by rw [eq, div_div_eq_mul_div, one_mul]

/-- The outer rectangle bounds the optimum below and the included triple bounds it above. -/
theorem local_levelOptimum_window {n B : ℕ} (hn : 2 ≤ n)
    (lo : (2 * n + 2) ^ 2 ≤ B) (hi : B < (2 * n + 4) ^ 2) :
    let U := ((n : ℚ) + 2) * (2 * n + 3)
    let D := (n : ℚ) * (2 * (n : ℚ) - 1)
    ∃ (t : ℚ) (w : Witness), levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      U / (3 * U - 2) ≤ t ∧ t ≤ D / (3 * D - 2) := by
  intro U D
  have hx := windowX_pos hn
  have hxy := windowX_lt_windowY hn
  obtain ⟨_, triple⟩ := local_levelOptimum_three hx hxy
  obtain ⟨t, w, hit, upper⟩ := levelOptimum_refine (window_subset_levels hn lo) triple
  obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec hit
  refine ⟨t, w, hit, (spec _).1.mp ?_, upper.trans_eq ?_⟩
  · have safe := local_rectangle_safe (P := n + 2) (Q := 2 * n + 3)
      (by omega) (by omega) (rectangle_of_mem_levels hi.le) le_rfl
    simpa only [Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat] using safe
  · have hn' : (2 : ℚ) ≤ n := by exact_mod_cast hn
    have hD : 0 < D := mul_pos (by linarith only [hn']) (by linarith only [hn'])
    exact prefix_cutoff (hx.trans hxy) hD (window_ratio hn)

theorem local_levelOptimum_window_real {n B : ℕ} (hn : 2 ≤ n)
    (lo : (2 * n + 2) ^ 2 ≤ B) (hi : B < (2 * n + 4) ^ 2) :
    let U := ((n : ℝ) + 2) * (2 * n + 3)
    let D := (n : ℝ) * (2 * (n : ℝ) - 1)
    ∃ (t : ℚ) (w : Witness), levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      U / (3 * U - 2) ≤ (t : ℝ) ∧ (t : ℝ) ≤ D / (3 * D - 2) := by
  obtain ⟨t, w, hit, lower, upper⟩ := local_levelOptimum_window hn lo hi
  exact ⟨t, w, hit, by exact_mod_cast lower, by exact_mod_cast upper⟩

theorem local_levelOptimum_prefix {B : ℕ} (hB : 36 ≤ B) :
    let n := windowIndex B
    let U := ((n : ℚ) + 2) * (2 * n + 3)
    let D := (n : ℚ) * (2 * (n : ℚ) - 1)
    ∃ (t : ℚ) (w : Witness), levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      U / (3 * U - 2) ≤ t ∧ t ≤ D / (3 * D - 2) := by
  obtain ⟨hn, lo, hi⟩ := windowIndex_spec hB
  exact local_levelOptimum_window hn lo hi

theorem local_levelOptimum_prefix_real {B : ℕ} (hB : 36 ≤ B) :
    let n := windowIndex B
    let U := ((n : ℝ) + 2) * (2 * n + 3)
    let D := (n : ℝ) * (2 * (n : ℝ) - 1)
    ∃ (t : ℚ) (w : Witness), levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      U / (3 * U - 2) ≤ (t : ℝ) ∧ (t : ℝ) ≤ D / (3 * D - 2) := by
  obtain ⟨hn, lo, hi⟩ := windowIndex_spec hB
  exact local_levelOptimum_window_real hn lo hi

end NumSpec.Edge
