namespace NumSpec.Edge

private theorem r424ParityCoprime {b : ℤ} (odd : b % 2 = 1) (m : ℕ) :
    b.natAbs.Coprime ((2 : ℤ)^m).natAbs := by
  rw [Int.natAbs_pow]
  have h : b.natAbs.Coprime 2 := Nat.coprime_two_right.mpr (Nat.odd_iff.mpr (by omega))
  exact h.pow_right m

-- Every factor of two beyond the size bound on a must divide b.
private theorem r424ParityDvd {a b : ℤ} (pos : 0 < a) (small : a < 2^101)
    (m : ℕ) (d : (2 : ℤ)^(101+m) ∣ a*b) : (2 : ℤ)^m ∣ b := by
  induction m generalizing b with
  | zero => simp
  | succ m ih =>
    have even : 2 ∣ b := by
      by_contra h
      have cop := r424ParityCoprime (b := b) (by omega) 101
      have base : (2 : ℤ)^101 ∣ a*b := dvd_trans (pow_dvd_pow _ (by omega)) d
      have da := Int.dvd_of_dvd_mul_left_of_gcd_one base cop.symm
      exact (not_le_of_gt small) (Int.le_of_dvd pos da)
    obtain ⟨c, rfl⟩ := even
    rw [← Nat.add_assoc, pow_succ', mul_left_comm,
      mul_dvd_mul_iff_left (by decide : (2 : ℤ) ≠ 0)] at d
    rw [pow_succ']
    exact mul_dvd_mul_left _ (ih d)

theorem compactDyadic_424_tie {k M P h n e X A β : ℤ}
    (kp : 0 < k) (mp : 0 < M) (mu : M ≤ 32)
    (scale : M*P = 2^106) (side : e = -1 ∨ e = 1)
    (np : 0 < n) (cap : k*n < 7500000000000)
    (gap : 0 = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X) :
    (X+n) % 32 = (-X) % 32 := by
  have d : (2 : ℤ)^106 ∣ 5*M*(k*n)*(2*X+n) := by
    refine ⟨e*(A*P + 2*n*β + 10*k*h*X), ?_⟩
    rw [← scale]
    have eq := congrArg (fun z => M*e*z) gap
    rcases side with rfl | rfl <;> linarith only [eq]
  have small : 5*M*(k*n) < 2^101 := by
    have bound := mul_le_mul_of_nonneg_right mu (mul_pos kp np).le
    linarith only [bound, cap]
  have res : (32 : ℤ) ∣ 2*X+n := r424ParityDvd (by positivity) small 5 d
  omega

-- An odd grid index is already the reduced numerator.
private theorem r424ParityNum {x : ℚ} {X : ℤ} (sx : MarginState x)
    (gx : x * 2^106 = (X : ℚ)) (odd : X % 2 = 1) : |X| < 10^32 := by
  have frac : x = (X : ℚ) / (↑((2 : ℤ)^106) : ℚ) := by
    rw [Int.cast_pow, Int.cast_ofNat]
    exact (eq_div_iff (by positivity)).mpr gx
  have bound := sx.1
  rw [frac, Rat.num_div_eq_of_coprime (by positivity) (r424ParityCoprime odd 106)] at bound
  rw [← Int.natCast_natAbs]
  exact_mod_cast bound

theorem compactDyadic_424_odd {x y : ℚ} {X n : ℤ}
    (sx : MarginState x) (sy : MarginState y)
    (gx : x * 2^106 = (X : ℚ)) (gy : y * 2^106 = (↑(X+n : ℤ) : ℚ))
    (np : 0 < n) (cap : n < 7500000000000) (odd : n % 2 = 1) :
    4*|X| ≤ 5*(2:ℤ)^106 := by
  by_cases hx : X % 2 = 1
  · have bound := r424ParityNum sx gx hx
    omega
  · have bound := r424ParityNum sy gy (by omega)
    have dist := abs_sub_abs_le_abs_sub X (X+n)
    rw [show X - (X+n) = -n by ring, abs_neg, abs_of_pos np] at dist
    omega

end NumSpec.Edge
