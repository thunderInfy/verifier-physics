namespace NumSpec.Edge

/-- A power of two scales the input and its spacing by the same factor. -/
theorem RN_mul_zpow (p : ℕ) (hp : 3 ≤ p) (x : ℚ) (k : ℤ) :
    RN p ((2 : ℚ)^k * x) = (2 : ℚ)^k * RN p x := by
  by_cases hx : x = 0
  · have zero : RN p 0 = 0 := by simpa using RN_relative p hp 0
    simp [hx, zero]
  have two : (0 : ℚ) < 2 := by norm_num
  have hk := zpow_pos two k
  have hn := mul_ne_zero hk.ne' hx
  obtain ⟨lo, hi⟩ := binaryExponent_bounds x hx
  have he : binaryExponent (2^k * x) = k + binaryExponent x := by
    apply binaryExponent_eq _ hn
    · rw [abs_mul, abs_of_pos hk, zpow_add₀ two.ne']
      exact mul_le_mul_of_nonneg_left lo hk.le
    · rw [abs_mul, abs_of_pos hk, add_assoc, zpow_add₀ two.ne']
      exact mul_lt_mul_of_pos_left hi hk
  have spacing : (2 : ℚ)^(binaryExponent (2^k * x) + 1 - (p : ℤ)) =
      2^k * (2 : ℚ)^(binaryExponent x + 1 - (p : ℤ)) := by
    rw [he, ← zpow_add₀ two.ne']
    congr 1
    omega
  simp only [RN, if_neg hn, if_neg hx, spacing, mul_div_mul_left _ _ hk.ne']
  ring

/-- The closed magnitude bound includes two exactly representable endpoints. -/
theorem RN_abs_pow {p : ℕ} (hp : 3 ≤ p) {x : ℚ} {k : ℤ} (hx : |x| ≤ (2 : ℚ)^k) :
    |RN p x - x| ≤ (2 : ℚ)^(k - (p : ℤ) - 1) := by
  have two : (0 : ℚ) < 2 := by norm_num
  have bound := (zpow_pos two (k - (p : ℤ) - 1)).le
  by_cases hz : x = 0
  · simpa [hz, RN] using bound
  rcases hx.eq_or_lt with he | lt
  · have one : RN p 1 = 1 := by
      have small : 1 < (2 : ℕ)^p := one_lt_pow₀ (by decide) (by omega)
      simpa using RN_fixed_scaled_int hp 1 0 (by simpa using small)
    have fixed : RN p (2^k) = 2^k := by simpa [one] using RN_mul_zpow p hp 1 k
    rcases (abs_eq (zpow_pos two k).le).mp he with rfl | rfl
    · rwa [fixed, sub_self, abs_zero]
    · rwa [(RN_roundLaw p hp).1, fixed, sub_self, abs_zero]
  have step := (zpow_lt_zpow_iff_right₀ (by norm_num : (1 : ℚ) < 2)).mp
    ((binaryExponent_bounds x hz).1.trans_lt lt)
  let w := (2 : ℚ)^(binaryExponent x + 1 - (p : ℤ))
  have hw : 0 < w := zpow_pos two _
  calc
    |RN p x - x| = |(x / w - nearestEvenInt (x / w)) * w| := by
      rw [RN, if_neg hz, abs_sub_comm, sub_mul, div_mul_cancel₀ _ hw.ne']
    _ = |x / w - nearestEvenInt (x / w)| * w := by rw [abs_mul, abs_of_pos hw]
    _ ≤ 1/2 * w := mul_le_mul_of_nonneg_right (nearestEvenInt_error _) hw.le
    _ = (2 : ℚ)^(binaryExponent x - (p : ℤ)) := by
      unfold w
      rw [show binaryExponent x + 1 - (p : ℤ) = binaryExponent x - (p : ℤ) + 1 by omega,
        zpow_add_one₀ two.ne']
      ring
    _ ≤ _ := zpow_le_zpow_right₀ (by norm_num) (by omega)

private theorem nearestEvenInt_add_even (v : ℚ) (n : ℤ) :
    nearestEvenInt (v + 2 * (n : ℚ)) = nearestEvenInt v + 2 * n := by
  apply nearestEvenInt_eq
  rw [Int.cast_add, Int.cast_mul, Int.cast_ofNat, add_sub_add_right_eq_sub]
  exact (nearestEvenInt_spec v).imp_right fun h => ⟨h.1, h.2.add (even_two_mul n)⟩

/-- Only the two inputs must lie in the binade. The gap can be signed. -/
theorem RN_binade_gap {p : ℕ} (hp : 3 ≤ p) {x y h : ℚ} {k : ℤ}
    (lx : (2 : ℚ)^k ≤ x) (ux : x < (2 : ℚ)^(k+1))
    (ly : (2 : ℚ)^k ≤ y) (uy : y < (2 : ℚ)^(k+1))
    (gap : y - x ≤ h) (grid : ∃ n : ℤ, h = (2 * (n : ℚ)) * (2 : ℚ)^(k+1-(p : ℤ))) :
    RN p y - RN p x ≤ h := by
  by_cases hz : h = 0
  · rw [hz, sub_nonpos] at gap ⊢
    exact RN_monotone p hp gap
  let w := (2 : ℚ)^(k+1-(p : ℤ))
  have two : (0 : ℚ) < 2 := by norm_num
  have hw : 0 < w := zpow_pos two _
  have grid_eq (t : ℚ) (lo : (2 : ℚ)^k ≤ t) (hi : t < (2 : ℚ)^(k+1)) :
      RN p t = nearestEvenInt (t / w) * w := by
    have ht := (zpow_pos two k).trans_le lo
    have he := binaryExponent_eq t ht.ne' k (by rwa [abs_of_pos ht]) (by rwa [abs_of_pos ht])
    simp only [RN, if_neg ht.ne', he, w]
  obtain ⟨n, rfl⟩ := grid
  have scaled : y / w ≤ x / w + 2 * (n : ℚ) := by
    rw [← sub_le_iff_le_add', ← sub_div, div_le_iff₀ hw]
    exact gap
  have rounded := nearestEvenInt_mono scaled
  rw [nearestEvenInt_add_even] at rounded
  rw [grid_eq y ly uy, grid_eq x lx ux, ← sub_mul]
  apply mul_le_mul_of_nonneg_right _ hw.le
  exact_mod_cast sub_le_iff_le_add'.mpr rounded

/-- At exponent 105 each integer is an even multiple of the input spacing. -/
theorem RN_binade_gap_105 {p : ℕ} (hp : 214 ≤ p) {x y h : ℚ}
    (lx : (2 : ℚ)^105 ≤ x) (ux : x < (2 : ℚ)^106)
    (ly : (2 : ℚ)^105 ≤ y) (uy : y < (2 : ℚ)^106)
    (gap : y - x ≤ h) (grid : ∃ n : ℤ, h = (n : ℚ)) :
    RN p y - RN p x ≤ h := by
  apply RN_binade_gap (k := 105) (by omega) (by norm_cast) (by norm_cast)
    (by norm_cast) (by norm_cast) gap
  obtain ⟨n, rfl⟩ := grid
  refine ⟨n * 2^(p - 107), ?_⟩
  rw [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, ← zpow_natCast]
  have cancel : (2 : ℚ)^((p - 107 : ℕ) : ℤ) * 2^(105 + 1 - (p : ℤ)) = 2^(-1 : ℤ) := by
    rw [← zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0)]
    congr 1
    omega
  rw [mul_assoc, mul_assoc, cancel]
  norm_num
  ring

end NumSpec.Edge
