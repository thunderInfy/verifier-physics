import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_tvd_harten : ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ ((433 : ℝ) / 500) → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => ((w 2) - (lam * (((((1 : ℝ) * ((w 2) + (w 3))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 3) - (w 2)))) - ((((1 : ℝ) * ((w 1) + (w 2))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 2) - (w 1)))))))) := by
  intro lam hlam hlo hhi
  have hlam' := hlam.ne'
  have hn_1d8_m1d2_1d2 : 0 ≤ (((1 : ℝ) / 8) + ((-1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) := by
    first | (positivity) | (linarith) | (nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sub_nonneg.2 hlo, sub_nonneg.2 hhi, sq_nonneg (((-1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg (((-1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1)), mul_nonneg (sub_nonneg.2 hlo) (sq_nonneg (((-1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1)), mul_nonneg (sub_nonneg.2 hhi) (sq_nonneg (((-1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1))])
  have hn_1d8_1d2_1d2 : 0 ≤ (((1 : ℝ) / 8) + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) := by
    first | (positivity) | (linarith) | (nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sub_nonneg.2 hlo, sub_nonneg.2 hhi, sq_nonneg (((1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg (((1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1)), mul_nonneg (sub_nonneg.2 hlo) (sq_nonneg (((1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1)), mul_nonneg (sub_nonneg.2 hhi) (sq_nonneg (((1 : ℝ) / 2) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 1))]) | (exact nonneg_of_bernstein (x := ((1 : ℝ) * lam)) (lo := (0 : ℝ)) (hi := ((433 : ℝ) / 500)) [((1 : ℝ) / 8), ((683 : ℝ) / 2000), ((466489 : ℝ) / 500000)] (by norm_num) (by norm_num) hlo hhi (by simp [bernsteinSum, Fin.sum_univ_succ] <;> ring1))
  have hn_3d4_0_m1 : 0 ≤ (((3 : ℝ) / 4) + (-1 : ℝ) * ((1 : ℝ) * lam) ^ 2) := by
    first | (positivity) | (linarith) | (nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sub_nonneg.2 hlo, sub_nonneg.2 hhi, sq_nonneg (((-3 : ℝ) / 4) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg (((-3 : ℝ) / 4) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hlo) (sq_nonneg (((-3 : ℝ) / 4) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hhi) (sq_nonneg (((-3 : ℝ) / 4) + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2))]) | (exact nonneg_of_bernstein (x := ((1 : ℝ) * lam)) (lo := (0 : ℝ)) (hi := ((433 : ℝ) / 500)) [((3 : ℝ) / 4), ((3 : ℝ) / 4), ((11 : ℝ) / 250000)] (by norm_num) (by norm_num) hlo hhi (by simp [bernsteinSum, Fin.sum_univ_succ] <;> ring1))
  refine tvd_of_incremental _ (fun x0 x1 x2 x3 x4 => ((((1 : ℝ) / 8) + ((-1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) * (x3 - x2)) / (x3 - x2)) (fun x0 x1 x2 x3 x4 => ((((1 : ℝ) / 8) + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) * (x2 - x1)) / (x2 - x1)) ?_ ?_ ?_ ?_
  · intro w
    try beta_reduce
    have hc : ((((1 : ℝ) / 8) + ((-1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) * ((w 3) - (w 2))) / ((w 3) - (w 2)) * ((w 3) - (w 2)) = ((((1 : ℝ) / 8) + ((-1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) * ((w 3) - (w 2))) := Harten.div_mul_of_zero (fun h => by
        have e : w 3 = w 2 := by linarith
        rw [e]
        ring)
    have hd : ((((1 : ℝ) / 8) + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) * ((w 2) - (w 1))) / ((w 2) - (w 1)) * ((w 2) - (w 1)) = ((((1 : ℝ) / 8) + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) * ((w 2) - (w 1))) := Harten.div_mul_of_zero (fun h => by
        have e : w 2 = w 1 := by linarith
        rw [e]
        ring)
    rw [hc, hd]
    first | ring1 | (field_simp <;> ring1) | (ring_nf <;> done) | (ring_nf <;> simp <;> done) | (simp <;> ring_nf <;> done) | (ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1) | (field_simp <;> ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1)
  · intro x0 x1 x2 x3 x4
    try beta_reduce
    apply Harten.div_nonneg_of_sign
    · intro hd
      linarith [mul_nonneg hn_1d8_m1d2_1d2 hd.le]
    · intro hd
      linarith [mul_nonneg hn_1d8_m1d2_1d2 (neg_nonneg.2 hd.le)]
  · intro x0 x1 x2 x3 x4
    try beta_reduce
    apply Harten.div_nonneg_of_sign
    · intro hd
      linarith [mul_nonneg hn_1d8_1d2_1d2 hd.le]
    · intro hd
      linarith [mul_nonneg hn_1d8_1d2_1d2 (neg_nonneg.2 hd.le)]
  · intro x0 x1 x2 x3 x4 x5
    try beta_reduce
    rw [← add_div]
    apply Harten.div_le_one_of_sign
    · intro hd
      linarith [mul_nonneg hn_3d4_0_m1 hd.le]
    · intro hd
      linarith [mul_nonneg hn_3d4_0_m1 (neg_nonneg.2 hd.le)]

#print axioms s0_tvd_harten

