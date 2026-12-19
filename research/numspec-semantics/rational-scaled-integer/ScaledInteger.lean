namespace NumSpec.Edge

private theorem RN_fixed_scaled_nat {p : ℕ} (hp : 3 ≤ p) (m k : ℕ)
    (hm : m ≠ 0) (bound : m < 2^p) :
    RN p ((m : ℚ) / 2^k) = (m : ℚ) / 2^k := by
  let a := m.log2
  have ha : a + 1 ≤ p := by
    change m.log2 < p
    rw [Nat.log2_eq_log_two]
    exact Nat.log_lt_of_lt_pow hm bound
  let e := (a : ℤ) - k
  let L := (2 : ℚ) ^ e
  let h := 2 * (1 / (2 : ℚ) ^ p) * L
  let z := (m : ℚ) / 2^k
  let i := m * 2^(p - (a + 1))
  have two : (0 : ℚ) < 2 := by norm_num
  obtain ⟨lower, upper⟩ := log2_bounds_rat m hm
  rw [zpow_natCast] at lower
  rw [zpow_add_one₀ two.ne', zpow_natCast, mul_comm] at upper
  have lo : L ≤ z := by
    unfold L e z
    rw [zpow_sub₀ two.ne', zpow_natCast, zpow_natCast]
    exact div_le_div_of_nonneg_right lower (by positivity)
  have hi : z < 2 * L := by
    unfold L e z
    rw [zpow_sub₀ two.ne', zpow_natCast, zpow_natCast, ← mul_div_assoc]
    exact div_lt_div_of_pos_right upper (by positivity)
  have aligned : (i : ℚ) * h = z := by
    have split : (2 : ℚ)^p = 2^(p - (a + 1)) * (2^a * 2) := by
      rw [← pow_succ, ← pow_add, Nat.sub_add_cancel ha]
    unfold i h L e z
    rw [Nat.cast_mul, Nat.cast_pow, Nat.cast_ofNat, zpow_sub₀ two.ne', zpow_natCast,
      zpow_natCast, split]
    field_simp
  have near : |z - i*h| < h/2 := by
    rw [aligned, sub_self, abs_zero]
    have hL : 0 < L := zpow_pos two e
    unfold h
    positivity
  exact ((RN_roundLaw p hp).2 e z i lo hi (.inl near)).trans aligned

/-- A signed numerator with at most p bits rounds exactly at every binary scale. -/
theorem RN_fixed_scaled_int {p : ℕ} (hp : 3 ≤ p) (n : ℤ) (k : ℕ)
    (hn : n.natAbs < 2^p) :
    RN p ((n : ℚ) / 2^k) = (n : ℚ) / 2^k := by
  by_cases hz : n = 0
  · simp [hz, RN]
  have fixed := RN_fixed_scaled_nat hp n.natAbs k (Int.natAbs_ne_zero.mpr hz) hn
  rcases Int.natAbs_eq n with h | h
  · rw [h, Int.cast_natCast]
    exact fixed
  · rw [h, Int.cast_neg, Int.cast_natCast, neg_div, (RN_roundLaw p hp).1, fixed]

end NumSpec.Edge
