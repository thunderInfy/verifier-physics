namespace NumSpec.Edge

/-- Width one also covers zero and binades with subunit spacing. -/
def range424Band (p : ℕ) (u x : ℤ) : Prop :=
  0 < u ∧ u ∣ 32 ∧ (u = 1 ∨ u * 2^(p-1) ≤ |x|) ∧ |x| < u * 2^p

theorem compactDyadic_424_pad {u x : ℤ} (hu : 0 < u) :
    2 * |range424Round u x - x| ≤ u := by
  have rem := Int.emod_add_mul_ediv x u
  have lo := Int.emod_nonneg x hu.ne'
  have hi := Int.emod_lt_of_pos x hu
  unfold range424Round
  dsimp only
  split
  · rw [abs_of_nonpos (by omega)]
    omega
  · rw [mul_add, mul_one, abs_of_nonneg (by omega)]
    omega

theorem compactDyadic_424_fixed {u x : ℤ} (hu : 0 < u) (hx : u ∣ x) :
    range424Round u x = x := by
  simp only [range424Round, Int.emod_eq_zero_of_dvd hx, mul_zero, if_pos (Or.inl hu),
    Int.mul_ediv_cancel' hx]

private theorem r424Band_scaled {p : ℕ} (hp : 3 ≤ p) {x : ℤ} (bound : |x| < 2^p) (s : ℕ) :
    RN p ((x : ℚ)/2^s) = (x : ℚ)/2^s := by
  apply RN_fixed_scaled_int hp
  rwa [← Nat.cast_lt (α := ℤ), Int.natCast_natAbs, Nat.cast_pow, Nat.cast_ofNat]

theorem compactDyadic_424_band {p : ℕ} (hp : 3 ≤ p) {u x : ℤ}
    (band : range424Band p u x) (s : ℕ) :
    RN p ((x : ℚ)/2^s) = (↑(range424Round u x) : ℚ)/2^s := by
  obtain ⟨hu, dvd, unit | lo, hi⟩ := band
  · subst u
    rw [one_mul] at hi
    rw [compactDyadic_424_fixed hu (one_dvd x)]
    exact r424Band_scaled hp hi s
  have hd : u.natAbs ∣ 2^5 := Int.natAbs_dvd_natAbs.mpr dvd
  obtain ⟨j, _, hj⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp hd
  have width : (u : ℚ) = 2^j := by
    rw [← abs_of_pos hu, ← Int.natCast_natAbs, hj]
    norm_cast
  -- Determine the spacing from the input, even if rounding carries into the next binade.
  let e : ℤ := j + ((p - 1 : ℕ) : ℤ)
  have nextExp : e + 1 = (j : ℤ) + p := by unfold e; omega
  have lower : (2 : ℚ)^e ≤ |(x : ℚ)| := by
    unfold e
    rw [zpow_add₀ (by norm_num), zpow_natCast, zpow_natCast, ← width]
    exact_mod_cast lo
  have upper : |(x : ℚ)| < 2^(e+1) := by
    rw [nextExp, zpow_add₀ (by norm_num), zpow_natCast, zpow_natCast, ← width]
    exact_mod_cast hi
  have nz : (x : ℚ) ≠ 0 :=
    abs_pos.mp ((zpow_pos (by norm_num : (0 : ℚ) < 2) e).trans_le lower)
  have spacing : (2 : ℚ)^(binaryExponent x + 1 - (p : ℤ)) = u := by
    rw [binaryExponent_eq _ nz e lower upper, nextExp, add_sub_cancel_right, zpow_natCast, width]
  have rounded : RN p x = (range424Round u x : ℚ) := by
    simp only [RN, if_neg nz, spacing, compactDyadic_424_round hu, Int.cast_mul]
    exact mul_comm _ _
  simpa only [zpow_neg, zpow_natCast, ← div_eq_mul_inv, rounded] using
    fluxGrid_scale p x (-(s : ℤ))

theorem compactDyadic_424_exact {p : ℕ} (hp : 3 ≤ p) {x : ℤ}
    (grid : 64 ∣ x) (bound : |x| < 64 * 2^p) (s : ℕ) :
    RN p ((x : ℚ)/2^s) = (x : ℚ)/2^s := by
  obtain ⟨n, rfl⟩ := grid
  rw [abs_mul, abs_of_pos (by decide : (0 : ℤ) < 64)] at bound
  have small : |n| < 2^p := (mul_lt_mul_iff_right₀ (by decide : (0 : ℤ) < 64)).mp bound
  have factor : (↑(64 * n) : ℚ)/2^s = ((n : ℚ)/2^s) * 2^(6 : ℤ) := by
    rw [Int.cast_mul, Int.cast_ofNat, div_mul_eq_mul_div, mul_comm (n : ℚ)]
    norm_num
  rw [factor, fluxGrid_scale, r424Band_scaled hp small]

end NumSpec.Edge
