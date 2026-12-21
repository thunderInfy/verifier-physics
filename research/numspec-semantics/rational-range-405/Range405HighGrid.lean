namespace NumSpec.Edge

theorem compactDyadic_405_high_grid (p : ℕ) {k e g : ℤ}
    (kl : 3 ≤ k) (side : e = -1 ∨ e = 1)
    (factor : g = 1 ∨ g = 2) (high : 10889036 ≤ k*g) :
    let w := range405Grid p k (k*(6-e))
    range405Grid p k 1 = 1 ∧ range405Grid p k (2+e) = 1 ∧
    range405Grid p k (6-e) = 1 ∧ 0 < w ∧ w ∣ 4*g^2 ∧
    (2*g^2 ∣ w → 25*k*g^2 ≤ (6-e)*2^27) := by
  obtain ⟨⟨ap, _⟩, ⟨fp, _⟩, _, ⟨wp, _⟩, _, af, fd, _⟩ :=
    compactDyadic_405_widths p kl side
  have large : 5444518 ≤ k := by rcases factor with rfl | rfl <;> omega
  have kp : 0 < k := by omega
  have early : range405Grid p k (6-e) = 1 := by
    have small : (6-e)*2^27 < 25*k*k := by
      linarith only [show 6-e ≤ 7 by omega, mul_self_le_mul_self (by decide) large]
    have pos : 0 < 6-e := by omega
    rw [range405Grid, Int.ediv_eq_zero_of_lt (by positivity) small]
    simp [range405Bits]
  rw [early] at fd
  -- Cancel k before bounding the bit count. Truncation can only reduce the exponent.
  have cap (j : ℕ) (small : (6-e)*2^27 < 2^j*(25*k)) :
      range405Grid p k (k*(6-e)) ∣ 2^j := by
    rw [range405Grid, mul_assoc k, mul_comm (25*k) k, Int.mul_ediv_mul_of_pos _ _ kp]
    apply pow_dvd_pow
    refine (Nat.sub_le _ _).trans ?_
    rw [compactDyadic_405_bits_le, Int.toNat_lt' (by positivity), Nat.cast_pow,
      Nat.cast_ofNat, Int.ediv_lt_iff_lt_mul (by positivity)]
    exact small
  refine ⟨Int.eq_one_of_dvd_one ap.le (af.trans fd), Int.eq_one_of_dvd_one fp.le fd,
    early, wp, ?_, ?_⟩
  · have small : (6-e)*2^27 < 4*g*(25*k) := by
      linarith only [high, show 6-e ≤ 7 by omega]
    rcases factor with rfl | rfl
    · exact cap 2 small
    · exact (cap 3 small).trans (by decide)
  · intro needed
    have lower := Int.le_of_dvd wp needed
    by_contra! small
    rcases factor with rfl | rfl
    · have upper := Int.le_of_dvd (by decide) (cap 0 (by linarith only [small]))
      linarith only [lower, upper]
    · have upper := Int.le_of_dvd (by decide) (cap 2 (by linarith only [small]))
      linarith only [lower, upper]

end NumSpec.Edge
