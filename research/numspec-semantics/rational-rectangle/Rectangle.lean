namespace NumSpec.Edge

theorem rectangle_magnitudeGap {xs : List ℚ} {P Q : ℕ}
    (hp : 0 < P) (hq : 0 < Q)
    (levels : ∀ a ∈ xs, ∃ p q : ℕ, p ≤ P ∧ 0 < q ∧ q ≤ Q ∧ |a| = (p : ℚ) / q) :
    MagnitudeGap xs (1 - 1 / ((P : ℚ) * Q)) := by
  intro a ha b hb hab
  obtain ⟨p, q, _, hq₀, hqQ, ea⟩ := levels a ha
  obtain ⟨r, s, hrP, hs₀, _, eb⟩ := levels b hb
  have hq' : (0 : ℚ) < q := by exact_mod_cast hq₀
  have hs' : (0 : ℚ) < s := by exact_mod_cast hs₀
  rw [ea, eb, div_lt_div_iff₀ hq' hs'] at hab
  have cross : p * s < r * q := by exact_mod_cast hab
  have step : (p : ℚ) * s + 1 ≤ (r : ℚ) * q := by exact_mod_cast Nat.succ_le_of_lt cross
  have top : (r : ℚ) * q ≤ (P : ℚ) * Q := by exact_mod_cast Nat.mul_le_mul hrP hqQ
  have pos : (0 : ℚ) < (P : ℚ) * Q := by exact_mod_cast Nat.mul_pos hp hq
  rw [ea, eb, ← mul_div_assoc, div_le_div_iff₀ hq' hs', mul_assoc _ (r : ℚ),
    sub_mul, one_mul, div_mul_eq_mul_div, one_mul, le_sub_iff_add_le]
  exact (add_le_add le_rfl ((div_le_one pos).mpr top)).trans step

theorem local_rectangle_safe {xs : List ℚ} {P Q : ℕ} {c : ℚ}
    (hp : 0 < P) (hq : 0 < Q)
    (levels : ∀ a ∈ xs, ∃ p q : ℕ, p ≤ P ∧ 0 < q ∧ q ≤ Q ∧ |a| = (p : ℚ) / q)
    (hc : c ≤ ((P : ℚ) * Q) / (3 * ((P : ℚ) * Q) - 2)) :
    HoldsOn ⟨Paper.localFlux, c⟩ xs := by
  have one : (1 : ℚ) ≤ (P : ℚ) * Q := by
    exact_mod_cast (show 1 ≤ P * Q from Nat.mul_pos hp hq)
  have pos := zero_lt_one.trans_le one
  apply local_spacing_safe (sub_nonneg.mpr ((div_le_one pos).mpr one))
    (rectangle_magnitudeGap hp hq levels)
  have eq : 1 + 2 * (1 - 1 / ((P : ℚ) * Q)) = (3 * ((P : ℚ) * Q) - 2) / ((P : ℚ) * Q) := by
    rw [sub_div, mul_div_cancel_right₀ _ pos.ne']
    ring
  rw [eq, div_div_eq_mul_div, one_mul]
  exact hc

end NumSpec.Edge
