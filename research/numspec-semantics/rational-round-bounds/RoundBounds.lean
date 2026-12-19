namespace NumSpec.Edge

private theorem nearestEvenInt_error (x : ℚ) : |x - nearestEvenInt x| ≤ 1/2 :=
  (nearestEvenInt_spec x).elim le_of_lt (fun h => h.1.le)

private theorem nearestEvenInt_mono : Monotone nearestEvenInt := by
  intro x y hxy
  rcases hxy.eq_or_lt with rfl | hlt
  · exact le_rfl
  by_contra! h
  have gap : (nearestEvenInt y : ℚ) + 1 ≤ nearestEvenInt x := by
    exact_mod_cast Int.add_one_le_of_lt h
  linarith [(abs_le.mp (nearestEvenInt_error x)).1, (abs_le.mp (nearestEvenInt_error y)).2]

private theorem roundGrid_mono {h : ℚ} (hh : 0 < h) :
    Monotone (fun x : ℚ => (nearestEvenInt (x / h) : ℚ) * h) := by
  intro x y hxy
  exact mul_le_mul_of_nonneg_right
    (Int.cast_le.mpr (nearestEvenInt_mono (div_le_div_of_nonneg_right hxy hh.le))) hh.le

/-- Compare both endpoints on the input grid, including a possible carry. -/
private theorem RN_binade (p : ℕ) (hp : 3 ≤ p) {x : ℚ} (hx : 0 < x) :
    (2 : ℚ) ^ binaryExponent x ≤ RN p x ∧ RN p x ≤ 2 ^ (binaryExponent x + 1) := by
  let e := binaryExponent x
  let h := (2 : ℚ) ^ (e + 1 - (p : ℤ))
  have two : (0 : ℚ) < 2 := by norm_num
  have hh : 0 < h := zpow_pos two _
  let grid := fun t : ℚ => (nearestEvenInt (t / h) : ℚ) * h
  have fixed (n : ℕ) : grid (n * h) = n * h := by
    have hn : nearestEvenInt (n : ℚ) = (n : ℤ) := by
      apply nearestEvenInt_eq
      left
      norm_num
    unfold grid
    rw [mul_div_cancel_right₀ _ hh.ne', hn, Int.cast_natCast]
  have lo : grid (2 ^ e) = 2 ^ e := by
    have eq : ((2^(p - 1) : ℕ) : ℚ) * h = 2 ^ e := by
      unfold h
      rw [Nat.cast_pow, Nat.cast_ofNat, ← zpow_natCast, ← zpow_add₀ two.ne']
      congr 1
      omega
    rw [← eq, fixed]
  have hi : grid (2 ^ (e + 1)) = 2 ^ (e + 1) := by
    have eq : ((2^p : ℕ) : ℚ) * h = 2 ^ (e + 1) := by
      unfold h
      rw [Nat.cast_pow, Nat.cast_ofNat, ← zpow_natCast, ← zpow_add₀ two.ne', add_sub_cancel]
    rw [← eq, fixed]
  have bounds := binaryExponent_bounds x hx.ne'
  rw [abs_of_pos hx] at bounds
  have rounded : RN p x = grid x := by rw [RN, if_neg hx.ne']
  rw [rounded]
  exact ⟨lo.ge.trans (roundGrid_mono hh bounds.1), (roundGrid_mono hh bounds.2.le).trans hi.le⟩

private theorem RN_mono_nonneg (p : ℕ) (hp : 3 ≤ p) {x y : ℚ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    RN p x ≤ RN p y := by
  rcases hxy.eq_or_lt with rfl | hlt
  · exact le_rfl
  have hy := hx.trans_lt hlt
  have lower := (RN_binade p hp hy).1
  rcases hx.eq_or_lt with rfl | hx
  · rw [show RN p 0 = 0 by simp [RN]]
    exact (zpow_pos (by norm_num : (0 : ℚ) < 2) _).le.trans lower
  have ex := binaryExponent_bounds x hx.ne'
  have ey := binaryExponent_bounds y hy.ne'
  rw [abs_of_pos hx] at ex
  rw [abs_of_pos hy] at ey
  have two : (1 : ℚ) < 2 := by norm_num
  have he := (zpow_lt_zpow_iff_right₀ two).mp ((ex.1.trans_lt hlt).trans ey.2)
  by_cases same : binaryExponent x = binaryExponent y
  · rw [RN, if_neg hx.ne', RN, if_neg hy.ne', same]
    exact roundGrid_mono (zpow_pos (by norm_num : (0 : ℚ) < 2) _) hlt.le
  · have step : binaryExponent x + 1 ≤ binaryExponent y := by omega
    exact (RN_binade p hp hx).2.trans ((zpow_le_zpow_right₀ two.le step).trans lower)

/-- Binary nearest-even rounding preserves weak order on the rationals. -/
theorem RN_monotone (p : ℕ) (hp : 3 ≤ p) : Monotone (RN p) := by
  intro x y hxy
  have odd := (RN_roundLaw p hp).1
  rcases le_total 0 x with hx | hx
  · exact RN_mono_nonneg p hp hx hxy
  rcases le_total y 0 with hy | hy
  · have h := RN_mono_nonneg p hp (neg_nonneg.mpr hy) (neg_le_neg hxy)
    rwa [odd, odd, neg_le_neg_iff] at h
  · have h := RN_mono_nonneg p hp (le_refl 0) (neg_nonneg.mpr hx)
    have zero : RN p 0 = 0 := by simp [RN]
    rw [odd, zero, le_neg] at h
    exact h.trans (zero.ge.trans (RN_mono_nonneg p hp (le_refl 0) hy))

/-- The absolute error is at most one unit roundoff times the input magnitude. -/
theorem RN_relative (p : ℕ) (hp : 3 ≤ p) (x : ℚ) :
    |RN p x - x| ≤ (1 / (2 : ℚ)^p) * |x| := by
  have pos (t : ℚ) (ht : 0 < t) : |RN p t - t| ≤ (1 / (2 : ℚ)^p) * t := by
    let h := (2 : ℚ) ^ (binaryExponent t + 1 - (p : ℤ))
    have two : (0 : ℚ) < 2 := by norm_num
    have hh : 0 < h := zpow_pos two _
    have lo := (binaryExponent_bounds t ht.ne').1
    rw [abs_of_pos ht] at lo
    calc
      |RN p t - t| = |(t / h - nearestEvenInt (t / h)) * h| := by
        rw [RN, if_neg ht.ne', abs_sub_comm, sub_mul, div_mul_cancel₀ _ hh.ne']
      _ = |t / h - nearestEvenInt (t / h)| * h := by rw [abs_mul, abs_of_pos hh]
      _ ≤ 1/2 * h := mul_le_mul_of_nonneg_right (nearestEvenInt_error _) hh.le
      _ = 1 / (2 : ℚ)^p * 2 ^ binaryExponent t := by
        unfold h
        rw [zpow_sub₀ two.ne', zpow_add_one₀ two.ne', zpow_natCast]
        ring
      _ ≤ _ := mul_le_mul_of_nonneg_left lo (by positivity)
  rcases lt_trichotomy x 0 with hx | rfl | hx
  · have bound := pos (-x) (neg_pos.mpr hx)
    rwa [(RN_roundLaw p hp).1, neg_sub_neg, abs_sub_comm, ← abs_of_neg hx] at bound
  · simp [RN]
  · rw [abs_of_pos hx]
    exact pos x hx

end NumSpec.Edge
