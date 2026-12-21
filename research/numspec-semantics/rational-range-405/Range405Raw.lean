namespace NumSpec.Edge

theorem compactDyadic_405_raw_sum {p : ℕ} (hp : 405 ≤ p) {k Z : ℤ} {r R : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091)
    (scale : 5*(k : ℚ)*R = 16*2^106) (hr : r = (k : ℚ)/2^109)
    (near : |5*r*|(Z : ℚ)/2^212|/4-5*R/10| ≤ 22001) :
    RN p ((Z : ℚ)/2^212) = (range424Round (range405Grid p k 1) Z : ℚ)/2^212 := by
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^212)] at near
  have q := compactDyadic_405_early_quotient (Z := Z) (d := 5) (c := 1)
    kl ku (by decide) (by decide) scale hr (by simpa using near)
  exact compactDyadic_405_band (by omega) hp q 212

theorem compactDyadic_405_raw_flux {p : ℕ} (hp : 405 ≤ p) {k c Z : ℤ} {r R : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hc : c = 3 ∨ c = 5 ∨ c = 7 ∨ c = 1)
    (scale : 5*(k : ℚ)*R = 16*2^106) (hr : r = (k : ℚ)/2^109)
    (near : |r*|(Z : ℚ)/2^214|-(c : ℚ)*R/10| ≤ 22001) :
    RN p ((Z : ℚ)/2^214) = (range424Round (range405Grid p k c) Z : ℚ)/2^214 := by
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^214),
    show (2 : ℚ)^214 = 2^212*4 by ring, ← div_div, ← mul_div_assoc] at near
  have q := compactDyadic_405_early_quotient (Z := Z) (d := 1) (c := c)
    kl ku (by decide) (by simpa using hc) scale hr (by simpa using near)
  exact compactDyadic_405_band (by omega) hp q 214

theorem compactDyadic_405_raw_late {p : ℕ} (hp : 405 ≤ p) {k a Z : ℤ} {R : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (ha : a = 3 ∨ a = 5 ∨ a = 7)
    (scale : 5*(k : ℚ)*R = 16*2^106)
    (near : |(|(Z : ℚ)/2^323|)-(a : ℚ)*R/10| ≤ 22001) :
    RN p ((Z : ℚ)/2^323) = (range424Round (range405Grid p k (k*a)) Z : ℚ)/2^323 := by
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^323)] at near
  have q := compactDyadic_405_late_quotient (Z := Z) kl ku ha scale near
  exact compactDyadic_405_band (by omega) hp q 323

end NumSpec.Edge
