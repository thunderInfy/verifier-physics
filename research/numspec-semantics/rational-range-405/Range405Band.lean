namespace NumSpec.Edge

def range405Bits (z : ℕ) : ℕ := if z == 0 then 0 else z.log2 + 1

theorem compactDyadic_405_bits_le (n j : ℕ) :
    range405Bits n ≤ j ↔ n < 2^j := by
  by_cases hn : n = 0
  · subst n
    rw [range405Bits, if_pos (by decide)]
    exact iff_of_true (Nat.zero_le j) (Nat.two_pow_pos j)
  simp only [range405Bits, beq_iff_eq, if_neg hn]
  exact Nat.log2_lt hn

theorem compactDyadic_405_width {x : ℤ} {b n : ℕ}
    (q : x.natAbs / 2^b = n) (j : ℕ) :
    range405Bits n ≤ j ↔ x.natAbs < 2^(b+j) := by
  rw [compactDyadic_405_bits_le, ← q, Nat.div_lt_iff_lt_mul (Nat.two_pow_pos b),
    pow_add, Nat.mul_comm]

theorem compactDyadic_405_band {p b n : ℕ} (hp : 3 ≤ p) (base : b ≤ p)
    {x : ℤ} (q : x.natAbs / 2^b = n) (s : ℕ) :
    RN p ((x : ℚ)/2^s) =
      (↑(range424Round (2^(range405Bits n - (p-b))) x) : ℚ)/2^s := by
  let t := p - b
  let d := range405Bits n - t
  change RN p ((x : ℚ)/2^s) = (↑(range424Round (2^d) x) : ℚ)/2^s
  have hi : x.natAbs < 2^(p+d) := by
    rw [show p+d = b+(t+d) by omega, ← compactDyadic_405_width q]
    omega
  by_cases hd : d = 0
  · rw [hd, pow_zero, compactDyadic_424_fixed (by decide : (0 : ℤ) < 1) (one_dvd x)]
    rw [hd, Nat.add_zero] at hi
    exact RN_fixed_scaled_int hp x s hi
  -- The input determines the spacing even when rounding carries into the next binade.
  have lo : 2^(p+d-1) ≤ x.natAbs := by
    rw [← not_lt, show p+d-1 = b+(t+d-1) by omega, ← compactDyadic_405_width q]
    omega
  let e : ℤ := ↑(p+d-1 : ℕ)
  have nextExp : e + 1 = ↑(p+d : ℕ) := by omega
  have lower : (2 : ℚ)^e ≤ |(x : ℚ)| := by
    rw [← Nat.cast_le (α := ℤ), Int.natCast_natAbs, Nat.cast_pow, Nat.cast_ofNat] at lo
    unfold e
    rw [zpow_natCast]
    exact_mod_cast lo
  have upper : |(x : ℚ)| < 2^(e+1) := by
    rw [← Nat.cast_lt (α := ℤ), Int.natCast_natAbs, Nat.cast_pow, Nat.cast_ofNat] at hi
    rw [nextExp, zpow_natCast]
    exact_mod_cast hi
  have nz : (x : ℚ) ≠ 0 :=
    abs_pos.mp ((zpow_pos (by norm_num : (0 : ℚ) < 2) e).trans_le lower)
  have spacing : (2 : ℚ)^(binaryExponent x + 1 - (p : ℤ)) = ↑((2 : ℤ)^d) := by
    rw [binaryExponent_eq _ nz e lower upper, nextExp, Nat.cast_add, add_comm (p : ℤ),
      add_sub_cancel_right, zpow_natCast, Int.cast_pow, Int.cast_ofNat]
  have hu : (0 : ℤ) < 2^d := pow_pos (by decide) _
  have rounded : RN p x = (range424Round (2^d) x : ℚ) := by
    simp only [RN, if_neg nz, spacing, compactDyadic_424_round hu, Int.cast_mul]
    exact mul_comm _ _
  simpa only [zpow_neg, zpow_natCast, ← div_eq_mul_inv, rounded] using
    fluxGrid_scale p x (-(s : ℤ))

end NumSpec.Edge
