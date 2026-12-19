namespace NumSpec.Edge

private theorem scaled_cutoff_shift {a : ℝ} (ha : 0 < 9 * a - 6) :
    a / (3 * a - 2) - 1 / 3 = 2 / (9 * a - 6) := by
  have h : 3 * a - 2 ≠ 0 := by linarith
  rw [eq_div_iff ha.ne']
  linarith only [div_mul_cancel₀ a h]

/-- The square window and the two scalar cutoffs bound the scaled error. -/
theorem scaled_cutoff_squeeze {n B : ℕ} {t : ℝ}
    (hn : 2 ≤ n) (hlo : (2 * n + 2) ^ 2 ≤ B) (hhi : B < (2 * n + 4) ^ 2)
    (htlo : ((n : ℝ) + 2) * (2 * n + 3) / (3 * (((n : ℝ) + 2) * (2 * n + 3)) - 2) ≤ t)
    (hthi : t ≤ (n : ℝ) * (2 * (n : ℝ) - 1) / (3 * ((n : ℝ) * (2 * (n : ℝ) - 1)) - 2)) :
    1 / 4 < (B : ℝ) * (t - 1 / 3) ∧ (B : ℝ) * (t - 1 / 3) < 3 ∧
      |(B : ℝ) * (t - 1 / 3) - 4 / 9| < 5 / (n : ℝ) := by
  let x : ℝ := n
  let D := x * (2 * x - 1)
  let U := (x + 2) * (2 * x + 3)
  have hx : 2 ≤ x := by unfold x; exact_mod_cast hn
  have hx₀ : 0 < x := by linarith only [hx]
  have hs := sq_nonneg (x - 2)
  have hD : 0 < 9 * D - 6 := by unfold D; linarith only [hx, hs]
  have hU : 0 < 9 * U - 6 := by unfold U; linarith only [hx, hs]
  have hb : 0 ≤ (B : ℝ) := Nat.cast_nonneg B
  have lo : (2 * x + 2) ^ 2 ≤ (B : ℝ) := by unfold x; exact_mod_cast hlo
  have hi : (B : ℝ) < (2 * x + 4) ^ 2 := by unfold x; exact_mod_cast hhi
  have lower : 2 * (2 * x + 2) ^ 2 / (9 * U - 6) ≤ (B : ℝ) * (t - 1 / 3) := by
    have cut := sub_le_sub_right htlo (1 / 3)
    rw [scaled_cutoff_shift hU] at cut
    rw [mul_comm 2 ((2 * x + 2) ^ 2), mul_div_assoc]
    exact mul_le_mul lo cut (div_nonneg zero_le_two hU.le) hb
  have upper : (B : ℝ) * (t - 1 / 3) ≤ 2 * (2 * x + 4) ^ 2 / (9 * D - 6) := by
    have cut := sub_le_sub_right hthi (1 / 3)
    rw [scaled_cutoff_shift hD] at cut
    rw [mul_comm 2 ((2 * x + 4) ^ 2), mul_div_assoc]
    exact (mul_le_mul_of_nonneg_left cut hb).trans
      (mul_le_mul_of_nonneg_right hi.le (div_nonneg zero_le_two hD.le))
  refine ⟨lt_of_lt_of_le ?_ lower, lt_of_le_of_lt upper ?_, abs_lt.mpr ⟨?_, ?_⟩⟩
  · rw [lt_div_iff₀ hU]
    unfold U
    linarith only [hx, hs]
  · rw [div_lt_iff₀ hD]
    unfold D
    linarith only [hx, hs]
  · rw [← neg_sub (4 / 9), neg_lt_neg_iff]
    refine lt_of_le_of_lt (sub_le_sub_left lower (4 / 9)) ?_
    rw [lt_div_iff₀ hx₀, sub_mul, div_mul_eq_mul_div (2 * (2 * x + 2) ^ 2),
      sub_lt_comm, lt_div_iff₀ hU]
    unfold U
    linarith only [hx, hs]
  · refine lt_of_le_of_lt (sub_le_sub_right upper (4 / 9)) ?_
    rw [lt_div_iff₀ hx₀, sub_mul, div_mul_eq_mul_div, sub_lt_iff_lt_add, div_lt_iff₀ hD]
    unfold D
    linarith only [hx, hs]

/-- A budget at or above the prescribed square suffices for any positive tolerance. -/
theorem scaled_cutoff_epsilon {ε : ℝ} {m n B : ℕ} {t : ℝ}
    (hε : 0 < ε) (hm : 2 ≤ m) (hscale : 5 < ε * (m : ℝ)) (hB : (2 * m + 2) ^ 2 ≤ B)
    (hn : 2 ≤ n) (hlo : (2 * n + 2) ^ 2 ≤ B) (hhi : B < (2 * n + 4) ^ 2)
    (htlo : ((n : ℝ) + 2) * (2 * n + 3) / (3 * (((n : ℝ) + 2) * (2 * n + 3)) - 2) ≤ t)
    (hthi : t ≤ (n : ℝ) * (2 * (n : ℝ) - 1) / (3 * ((n : ℝ) * (2 * (n : ℝ) - 1)) - 2)) :
    |(B : ℝ) * (t - 1 / 3) - 4 / 9| < ε := by
  have hmn : m ≤ n := by
    by_contra h
    have hbase : 2 * n + 4 ≤ 2 * m + 2 := by omega
    exact hhi.not_ge ((Nat.pow_le_pow_left hbase 2).trans hB)
  have hn₀ : (0 : ℝ) < n := by exact_mod_cast zero_lt_two.trans_le (hm.trans hmn)
  apply (scaled_cutoff_squeeze hn hlo hhi htlo hthi).2.2.trans
  have hmn' : (m : ℝ) ≤ n := by exact_mod_cast hmn
  exact (div_lt_iff₀ hn₀).mpr (hscale.trans_le (mul_le_mul_of_nonneg_left hmn' hε.le))

end NumSpec.Edge
