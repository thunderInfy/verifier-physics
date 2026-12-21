namespace NumSpec.Edge

-- Move a strict raw magnitude bound to the scale of the shared threshold.
set_option exponentiation.threshold 405 in
private theorem r405QuotientCompare {t Z : ℤ} (tp : 0 < t) (j : ℕ) :
    Z.natAbs / 2^405 < j ↔
      (t : ℚ)*|(Z : ℚ)|/2^323 < ((t*j : ℤ) : ℚ)*2^82 := by
  have pos : 0 < (t : ℚ) := by exact_mod_cast tp
  rw [Nat.div_lt_iff_lt_mul (by positivity), div_lt_iff₀ (by positivity),
    show ((t*j : ℤ) : ℚ)*2^82*2^323 = (t : ℚ)*((j : ℚ)*2^405) by push_cast; ring,
    mul_lt_mul_iff_right₀ pos, ← Int.cast_abs, ← Nat.cast_natAbs]
  exact_mod_cast Iff.rfl

set_option exponentiation.threshold 405 in
theorem compactDyadic_405_quotient {k a t Z : ℤ} {R : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (tp : 0 < t)
    (ha : a = 3 ∨ a = 5 ∨ a = 7 ∨ a = 1)
    (scale : 5*(k : ℚ)*R = 16*2^106)
    (near : |(t : ℚ)*|(Z : ℚ)|/2^323-(a : ℚ)*R/10| ≤ 22001) :
    Z.natAbs / 2^405 = (a*2^27 / (25*k*t)).toNat := by
  have kp : 0 < k := by omega
  have ap : 0 < a := by omega
  have den : 0 < 25*k*t := by positivity
  have nn : 0 ≤ a*2^27 / (25*k*t) := Int.ediv_nonneg (by positivity) den.le
  apply eq_of_forall_gt_iff
  intro j
  rw [r405QuotientCompare tp, (compactDyadic_405_threshold (J := t*j) kl ku ha scale near).1,
    Int.toNat_lt nn, Int.ediv_lt_iff_lt_mul den, mul_comm (j : ℤ), mul_assoc (25*k)]

set_option exponentiation.threshold 405 in
theorem compactDyadic_405_early_quotient {k c d Z : ℤ} {R r : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (dp : 0 < d)
    (ha : d*c = 3 ∨ d*c = 5 ∨ d*c = 7 ∨ d*c = 1)
    (scale : 5*(k : ℚ)*R = 16*2^106) (hr : r = (k : ℚ)/2^109)
    (near : |(d : ℚ)*r*(|(Z : ℚ)|/2^212)/4-((d*c : ℤ) : ℚ)*R/10| ≤ 22001) :
    Z.natAbs / 2^405 = (c*2^27 / (25*k*k)).toNat := by
  have tp := mul_pos dp (show 0 < k by omega)
  rw [hr, show (d : ℚ)*((k : ℚ)/2^109)*(|(Z : ℚ)|/2^212)/4 =
      ((d*k : ℤ) : ℚ)*|(Z : ℚ)|/2^323 by push_cast; ring] at near
  rw [compactDyadic_405_quotient kl ku tp ha scale near, mul_assoc d c,
    show 25*k*(d*k) = d*(25*k*k) by ring, Int.mul_ediv_mul_of_pos _ _ dp]

set_option exponentiation.threshold 405 in
theorem compactDyadic_405_late_quotient {k a Z : ℤ} {R : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091)
    (ha : a = 3 ∨ a = 5 ∨ a = 7)
    (scale : 5*(k : ℚ)*R = 16*2^106)
    (near : |(|(Z : ℚ)|/2^323)-(a : ℚ)*R/10| ≤ 22001) :
    Z.natAbs / 2^405 = (k*a*2^27 / (25*k*k)).toNat := by
  have kp : 0 < k := by omega
  have bound := compactDyadic_405_quotient (Z := Z) kl ku (by decide : (0 : ℤ) < 1)
    (ha.imp_right (Or.imp_right Or.inl)) scale (by simpa using near)
  rw [bound, mul_one, mul_assoc k a, show 25*k*k = k*(25*k) by ring,
    Int.mul_ediv_mul_of_pos _ _ kp]

end NumSpec.Edge
