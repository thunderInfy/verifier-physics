namespace NumSpec.Edge

def range405Grid (p : ℕ) (k c : ℤ) : ℤ :=
  2^(range405Bits ((c*2^27 / (25*k*k)).toNat) - (p-405))

theorem compactDyadic_405_widths (p : ℕ) {k e : ℤ}
    (kl : 3 ≤ k) (side : e = -1 ∨ e = 1) :
    let a := range405Grid p k 1
    let f := range405Grid p k (2+e)
    let d := range405Grid p k (6-e)
    let w := range405Grid p k (k*(6-e))
    let o := range405Grid p k (k*(4+e))
    (0 < a ∧ a ∣ 2^24) ∧ (0 < f ∧ f ∣ 2^24) ∧
    (0 < d ∧ d ∣ 2^24) ∧ (0 < w ∧ w ∣ 2^24) ∧ (0 < o ∧ o ∣ 2^24) ∧
    a ∣ f ∧ f ∣ d ∧ d ∣ w ∧ o ∣ w := by
  have kp : 0 < k := by omega
  have den : 0 < 25*k*k := by positivity
  have divides {c b : ℤ} (h : c ≤ b) : range405Grid p k c ∣ range405Grid p k b := by
    have q := Int.toNat_le_toNat (Int.ediv_le_ediv den
      (mul_le_mul_of_nonneg_right h (by positivity : (0 : ℤ) ≤ 2^27)))
    apply pow_dvd_pow
    apply Nat.sub_le_sub_right
    rw [compactDyadic_405_bits_le]
    exact q.trans_lt ((compactDyadic_405_bits_le _ _).mp le_rfl)
  -- The largest possible coefficient is 7*k.
  have top : range405Grid p k (7*k) ∣ 2^24 := by
    apply pow_dvd_pow
    refine (Nat.sub_le _ _).trans ?_
    rw [compactDyadic_405_bits_le, Int.toNat_lt' (by positivity), Nat.cast_pow,
      Nat.cast_ofNat, Int.ediv_lt_iff_lt_mul den]
    have small : 7*2^27 < 2^24*(25*k) := by linarith only [kl]
    linarith only [mul_lt_mul_of_pos_right small kp]
  have bound (c : ℤ) (h : c ≤ 7*k) : 0 < range405Grid p k c ∧ range405Grid p k c ∣ 2^24 :=
    ⟨pow_pos (by decide) _, (divides h).trans top⟩
  refine ⟨bound _ ?_, bound _ ?_, bound _ ?_, bound _ ?_, bound _ ?_,
    divides ?_, divides ?_, divides ?_, divides ?_⟩
  all_goals rcases side with rfl | rfl <;> linarith only [kl]

private theorem r405WidthsBits (n : ℕ) : 2^range405Bits n ≤ 1 + 2*n := by
  cases h : range405Bits n with
  | zero => simp
  | succ j =>
    have lower : 2^j ≤ n := by
      rw [← not_lt, ← compactDyadic_405_bits_le, h]
      omega
    rw [pow_succ]
    omega

theorem compactDyadic_405_spread_bound (p : ℕ) {k e : ℤ}
    (kl : 3 ≤ k) (side : e = -1 ∨ e = 1) :
    let S := fun t => range405Grid t k 1 + range405Grid t k (2+e) + range405Grid t k (6-e)
    S p ≤ S 405 ∧ 25*k^2*S 405 ≤ 75*k^2 + 18*2^27 := by
  have kp : 0 < k := by omega
  have den : 0 < 25*k*k := by positivity
  have shrink (c : ℤ) : range405Grid p k c ≤ range405Grid 405 k c := by
    simp only [range405Grid, Nat.sub_self, Nat.sub_zero]
    exact pow_le_pow_right₀ (by decide) (Nat.sub_le _ _)
  have bound (c : ℤ) (hc : 0 < c) :
      25*k^2*range405Grid 405 k c ≤ 25*k^2 + 2*c*2^27 := by
    have nonneg : 0 ≤ c*2^27 / (25*k*k) := Int.ediv_nonneg (by positivity) den.le
    have bits := r405WidthsBits (c*2^27 / (25*k*k)).toNat
    have width : range405Grid 405 k c ≤ 1 + 2*(c*2^27 / (25*k*k)) := by
      simp only [range405Grid, Nat.sub_self, Nat.sub_zero]
      simpa only [Nat.cast_pow, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_one,
        Int.toNat_of_nonneg nonneg] using (Nat.cast_le (α := ℤ)).mpr bits
    linarith only [mul_le_mul_of_nonneg_left width den.le, Int.ediv_mul_le (c*2^27) den.ne']
  dsimp only
  refine ⟨add_le_add (add_le_add (shrink _) (shrink _)) (shrink _), ?_⟩
  linarith only [bound 1 (by decide), bound (2+e) (by omega), bound (6-e) (by omega)]

end NumSpec.Edge
