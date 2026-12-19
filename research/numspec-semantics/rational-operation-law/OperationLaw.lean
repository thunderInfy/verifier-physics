namespace NumSpec.Edge

private theorem log2_bounds_rat (n : ℕ) (hn : n ≠ 0) :
    (2 : ℚ) ^ (n.log2 : ℤ) ≤ n ∧ (n : ℚ) < 2 ^ ((n.log2 : ℤ) + 1) := by
  rw [Nat.log2_eq_log_two, zpow_add_one₀ (by norm_num : (2 : ℚ) ≠ 0), zpow_natCast,
    ← pow_succ]
  constructor
  · exact_mod_cast Nat.pow_log_le_self 2 hn
  · exact_mod_cast Nat.lt_pow_succ_log_self (by decide : 1 < 2) n

/-- The corrected exponent selects the unique binade containing the magnitude. -/
theorem binaryExponent_bounds (t : ℚ) (ht : t ≠ 0) :
    (2 : ℚ) ^ binaryExponent t ≤ |t| ∧ |t| < 2 ^ (binaryExponent t + 1) := by
  let a : ℤ := t.num.natAbs.log2
  let b : ℤ := t.den.log2
  have hn := log2_bounds_rat _ (Int.natAbs_ne_zero.mpr (Rat.num_ne_zero.mpr ht))
  have hd := log2_bounds_rat _ t.den_ne_zero
  have htwo : (2 : ℚ) ≠ 0 := by norm_num
  have pos (e : ℤ) := zpow_pos (by norm_num : (0 : ℚ) < 2) e
  have lower : (2 : ℚ) ^ (a - b - 1) < |t| := by
    rw [sub_sub, zpow_sub₀ htwo, abs_fraction]
    exact (div_lt_div_of_pos_left (pos a) (by exact_mod_cast t.pos) hd.2).trans_le
      (div_le_div_of_nonneg_right hn.1 (by positivity))
  have upper : |t| < (2 : ℚ) ^ (a - b + 1) := by
    rw [show a - b + 1 = a + 1 - b by omega, zpow_sub₀ htwo, abs_fraction]
    exact div_lt_div₀ hn.2 hd.1 (pos (a + 1)).le (pos b)
  unfold binaryExponent
  dsimp only
  split
  · next h =>
    rw [sub_add_cancel]
    exact ⟨lower.le, h⟩
  · next h => exact ⟨le_of_not_gt h, upper⟩

private theorem binaryExponent_eq (t : ℚ) (ht : t ≠ 0) (e : ℤ)
    (lo : (2 : ℚ) ^ e ≤ |t|) (hi : |t| < 2 ^ (e + 1)) : binaryExponent t = e := by
  obtain ⟨lower, upper⟩ := binaryExponent_bounds t ht
  have h := (zpow_lt_zpow_iff_right₀ (by norm_num : (1 : ℚ) < 2)).mp (lo.trans_lt upper)
  have k := (zpow_lt_zpow_iff_right₀ (by norm_num : (1 : ℚ) < 2)).mp (lower.trans_lt hi)
  omega

private theorem nearestEvenInt_spec (t : ℚ) :
    |t - nearestEvenInt t| < 1/2 ∨
      (|t - nearestEvenInt t| = 1/2 ∧ Even (nearestEvenInt t)) := by
  have lo := Int.floor_le t
  have hi := Int.lt_floor_add_one t
  unfold nearestEvenInt
  dsimp only
  rw [show t.floor = ⌊t⌋ from rfl]
  split
  · rw [abs_of_nonneg (sub_nonneg.mpr lo), Int.even_iff]
    assumption
  · next h =>
    rw [Int.cast_add, Int.cast_one, abs_of_neg (sub_neg.mpr hi), Int.even_iff]
    by_cases he : t - ↑⌊t⌋ = (1 : ℚ)/2
    · have odd : ⌊t⌋ % 2 ≠ 0 := fun h0 => h (.inr ⟨he, h0⟩)
      exact .inr ⟨by linarith, by omega⟩
    · have hge := le_of_not_gt (fun hlt => h (.inl hlt))
      exact .inl (by linarith [hge.lt_of_ne (Ne.symm he)])

private theorem nearestEvenInt_eq (t : ℚ) (i : ℤ)
    (h : |t - i| < 1/2 ∨ (|t - i| = 1/2 ∧ Even i)) : nearestEvenInt t = i := by
  rw [Int.even_iff] at h
  have bound := abs_le.mp (h.elim le_of_lt (fun h => h.1.le))
  unfold nearestEvenInt
  dsimp only
  rw [show t.floor = ⌊t⌋ from rfl]
  rcases le_or_gt (i : ℚ) t with hi | hi
  · have hf : ⌊t⌋ = i := Int.floor_eq_iff.mpr ⟨hi, by linarith [bound.2]⟩
    rw [hf, if_pos]
    rwa [abs_of_nonneg (sub_nonneg.mpr hi)] at h
  · have hf : ⌊t⌋ = i - 1 := by
      rw [Int.floor_eq_iff, Int.cast_sub, Int.cast_one]
      constructor <;> linarith [bound.1]
    rw [hf, if_neg, sub_add_cancel]
    rw [Int.cast_sub, Int.cast_one]
    rw [abs_of_neg (sub_neg.mpr hi)] at h
    rintro (hlt | ⟨he, hp⟩)
    · linarith [bound.1]
    · rcases h with hlt | ⟨_, heven⟩
      · linarith
      · omega

private theorem nearestEvenInt_neg (t : ℚ) : nearestEvenInt (-t) = -nearestEvenInt t := by
  apply nearestEvenInt_eq
  rw [Int.cast_neg, neg_sub_neg, abs_sub_comm]
  exact (nearestEvenInt_spec t).imp_right fun h => ⟨h.1, h.2.neg⟩

/-- Sign symmetry and nearest-even rounding throughout each positive binade. -/
theorem RN_roundLaw (p : ℕ) (_hp : 3 ≤ p) :
    (∀ z : ℚ, RN p (-z) = -RN p z) ∧
    ∀ (e : ℤ) (z : ℚ) (n : ℕ),
      let L := (2 : ℚ) ^ e
      let h := 2 * (1 / (2 : ℚ) ^ p) * L
      L ≤ z → z < 2 * L →
      (|z - n*h| < h/2 ∨ (|z - n*h| = h/2 ∧ Even n)) →
      RN p z = n*h := by
  have two : (0 : ℚ) < 2 := by norm_num
  constructor
  · intro z
    by_cases hz : z = 0
    · simp [hz, RN]
    obtain ⟨lo, hi⟩ := binaryExponent_bounds z hz
    have he := binaryExponent_eq (-z) (neg_ne_zero.mpr hz) (binaryExponent z)
      (by rwa [abs_neg]) (by rwa [abs_neg])
    simp only [RN, if_neg hz, if_neg (neg_ne_zero.mpr hz), he, neg_div, nearestEvenInt_neg,
      Int.cast_neg, neg_mul]
  · intro e z n L h lo hi near
    have hz : 0 < z := (zpow_pos two e).trans_le lo
    have hh : 0 < h := mul_pos (mul_pos two (one_div_pos.mpr (pow_pos two p))) (zpow_pos two e)
    have he : binaryExponent z = e := by
      apply binaryExponent_eq z hz.ne'
      · rwa [abs_of_pos hz]
      · rwa [abs_of_pos hz, zpow_add_one₀ two.ne', mul_comm]
    have spacing : (2 : ℚ) ^ (binaryExponent z + 1 - (p : ℤ)) = h := by
      rw [he, zpow_sub₀ two.ne', zpow_add_one₀ two.ne', zpow_natCast]
      dsimp [h, L]
      ring
    have dist : |z / h - ((n : ℤ) : ℚ)| = |z - n*h| / h := by
      calc
        _ = |(z - n*h) / h| := by rw [Int.cast_natCast, sub_div, mul_div_cancel_right₀ _ hh.ne']
        _ = _ := by rw [abs_div, abs_of_pos hh]
    have hn : nearestEvenInt (z / h) = (n : ℤ) := by
      apply nearestEvenInt_eq
      rw [dist, div_lt_iff₀ hh, div_eq_iff hh.ne', Int.even_coe_nat, one_div, inv_mul_eq_div]
      exact near
    simp only [RN, if_neg hz.ne', spacing, hn, Int.cast_natCast]

end NumSpec.Edge
