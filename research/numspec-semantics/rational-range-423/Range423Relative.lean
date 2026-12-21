namespace NumSpec.Edge

private theorem r423RelTiny {p : ℕ} (hp : 422 ≤ p) : (1 : ℚ)/2^p ≤ 1/100 := by
  apply one_div_le_one_div_of_le (by norm_num)
  exact (by norm_num : (100 : ℚ) ≤ 2^7).trans (pow_le_pow_right₀ (by decide) (by omega))

/-- Error in the last three rounds, given a bound on the incoming face difference. -/
private theorem r423RelBound {p : ℕ} (hp : 422 ≤ p)
    {b r D F : ℚ} (pos : 0 < b) (rp : 0 < r)
    (cfl : r*b ≤ 41/100) (cap : b ≤ 11/10*2^106)
    (lo : b^2/5 ≤ D) (hi : D ≤ 9/5*b^2)
    (near : |F-D| ≤ 11/10*(1/2^p)*b^2) :
    |RN p (b - RN p (r * RN p F)) - (b-r*D)| ≤ 9/4*(1/2^p)*(11/10*2^106) := by
  generalize hu : (1 : ℚ)/2^p = u at near ⊢
  have up : 0 ≤ u := by rw [← hu]; positivity
  have small : u ≤ 1/100 := by rw [← hu]; exact r423RelTiny hp
  have rel (x : ℚ) (hx : 0 ≤ x) : |RN p x - x| ≤ u*x := by
    simpa only [hu, abs_of_nonneg hx] using RN_relative p (by omega) x
  have ub := mul_le_mul_of_nonneg_right small (sq_nonneg b)
  have f0 : 0 ≤ F := by linarith only [lo, (abs_le.mp near).1, ub, sq_nonneg b]
  have f1 : F ≤ 19/10*b^2 := by linarith only [hi, (abs_le.mp near).2, ub, sq_nonneg b]
  have diff : |RN p F - D| ≤ 3*u*b^2 := by
    apply (abs_sub_le _ F _).trans
    linarith only [rel F f0, near, mul_le_mul_of_nonneg_left f1 up]
  let C := r * RN p F
  have c0 : 0 ≤ C := mul_nonneg rp.le (by
    linarith only [(abs_le.mp diff).1, lo, ub, sq_nonneg b])
  have c1 : C ≤ 4/5*b := by
    have bound : RN p F ≤ 19/10*b^2 := by
      linarith only [(abs_le.mp diff).2, hi, ub, sq_nonneg b]
    unfold C
    linarith only [mul_le_mul_of_nonneg_left bound rp.le,
      mul_le_mul_of_nonneg_right cfl pos.le, pos]
  -- The correction and final subtraction share a single roundoff budget.
  have ec := rel C c0
  have uc := mul_le_mul_of_nonneg_left (show C ≤ b by linarith only [c1, pos]) up
  have last : 0 ≤ b - RN p C := by
    linarith only [(abs_le.mp ec).2, uc, mul_le_mul_of_nonneg_right small pos.le, c1, pos]
  have joint : C + (b - RN p C) ≤ (1+u)*b := by
    linarith only [(abs_le.mp ec).1, uc]
  have tail : |RN p (b - RN p C) - (b-C)| ≤ u*((1+u)*b) := by
    apply (abs_sub_le _ (b - RN p C) _).trans
    rw [sub_sub_sub_cancel_left, abs_sub_comm C]
    linarith only [rel _ last, ec, mul_le_mul_of_nonneg_left joint up]
  calc
    _ ≤ |RN p (b - RN p C) - (b-C)| + |(b-C) - (b-r*D)| := abs_sub_le _ _ _
    _ ≤ u*((1+u)*b) + r*(3*u*b^2) := by
      apply add_le_add tail
      unfold C
      rw [sub_sub_sub_cancel_left, abs_sub_comm, ← mul_sub, abs_mul, abs_of_pos rp]
      exact mul_le_mul_of_nonneg_left diff rp.le
    _ ≤ 9/4*u*b := by
      linarith only [mul_le_mul_of_nonneg_right cfl (mul_nonneg up pos.le),
        mul_le_mul_of_nonneg_right small (mul_nonneg up pos.le), mul_nonneg up pos.le]
    _ ≤ 9/4*u*(11/10*2^106) := mul_le_mul_of_nonneg_left cap (by positivity)

set_option exponentiation.threshold 423 in
theorem compactDyadic_423_relative {b r D F : ℚ} (pos : 0 < b) (rp : 0 < r)
    (cfl : r*b ≤ 41/100) (cap : b ≤ 11/10*2^106)
    (lo : b^2/5 ≤ D) (hi : D ≤ 9/5*b^2)
    (near : |F-D| ≤ 11/10*(1/2^423)*b^2) :
    |RN 423 (b - RN 423 (r * RN 423 F)) - (b-r*D)| ≤ 160/2^323 := by
  exact (r423RelBound (by decide) pos rp cfl cap lo hi near).trans (by norm_num)

set_option exponentiation.threshold 423 in
theorem compactDyadic_422_relative {b r D F : ℚ} (pos : 0 < b) (rp : 0 < r)
    (cfl : r*b ≤ 41/100) (cap : b ≤ 11/10*2^106)
    (lo : b^2/5 ≤ D) (hi : D ≤ 9/5*b^2)
    (near : |F-D| ≤ 11/10*(1/2^422)*b^2) :
    |RN 422 (b - RN 422 (r * RN 422 F)) - (b-r*D)| ≤ 320/2^323 := by
  exact (r423RelBound (by decide) pos rp cfl cap lo hi near).trans (by norm_num)

end NumSpec.Edge
