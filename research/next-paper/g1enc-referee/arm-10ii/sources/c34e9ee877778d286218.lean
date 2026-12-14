import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000
theorem s0_tvd_harten : ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((((1 : ℝ) * (w 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - (((1 : ℝ) * (w 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))))))) := by
  intro lam hlam hlo hhi
  have hlam' := hlam.ne'
  have z1 : ∀ x y : ℝ, ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((y - y) + (y - x)) - (Real.sqrt (((y - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((y - y) + (y - x)) - (Real.sqrt (((y - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((y - y) + (y - x)) + (Real.sqrt (((y - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((y - y) + (y - x)) + (Real.sqrt (((y - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (y - y)))) = 0 := by
    clear * -
    intro x y
    generalize e0 : Real.sqrt ((((y - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((y - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((y - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * y) = (0) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 2) * a0 + b0 + b1) (lt_irrefl 0)
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 2) * a0 + b0 + b2) (lt_irrefl 0)
        · linear_combination ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 2) * a0 + b1) (lt_irrefl 0)
  have z2 : ∀ y z : ℝ, ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - y)) - (Real.sqrt (((z - y) - (y - y)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - y)) - (Real.sqrt (((z - y) - (y - y)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - y)) + (Real.sqrt (((z - y) - (y - y)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - y)) + (Real.sqrt (((z - y) - (y - y)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) = 0 := by
    clear * -
    intro y z
    generalize e0 : Real.sqrt ((((z - y) - (y - y))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - y)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - y)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * y + ((1 : ℝ) / 4) * z) = (0) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linarith only [a0, b0, a1, b1, a2, b2]
        · linear_combination ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 2) * a0 + b1) (lt_irrefl 0)
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
  have hn_0_1_m1 : 0 ≤ ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (-1 : ℝ) * ((1 : ℝ) * lam) ^ 2) := by
    first | (positivity) | (linarith) | (nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sub_nonneg.2 hlo, sub_nonneg.2 hhi, sq_nonneg ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hlo) (sq_nonneg ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hhi) (sq_nonneg ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2))]) | (exact nonneg_of_bernstein (x := ((1 : ℝ) * lam)) (lo := (0 : ℝ)) (hi := (1 : ℝ)) [(0 : ℝ), ((1 : ℝ) / 2), (0 : ℝ)] (by norm_num) (by norm_num) hlo hhi (by simp [bernsteinSum, Fin.sum_univ_succ] <;> ring1))
  have hf_xip_lo : ∀ x y z : ℝ, 0 < y - x → (0 : ℝ) * (y - x) ≤ ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (0) ≤ (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((1 : ℝ) / 2) * a0 + b1) (lt_irrefl 0)
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b0 + b2) (lt_irrefl 0)
        · linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 2) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b1 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 2) * b1 + ((1 : ℝ) / 4) * a2
  have hf_phip_hi : ∀ x y z : ℝ, 0 < z - y → ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) ≤ ((1 : ℝ) / 2) * (z - y) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) ≤ (((-1 : ℝ) / 2) * y + ((1 : ℝ) / 2) * z) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
        · linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((1 : ℝ) / 2) * a0 + b1) (lt_irrefl 0)
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
  have hn_0_1d2_1d2 : 0 ≤ (((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) := by
    first | (positivity) | (linarith) | (nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sub_nonneg.2 hlo, sub_nonneg.2 hhi, sq_nonneg ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hlo) (sq_nonneg ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hhi) (sq_nonneg ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2))]) | (exact nonneg_of_bernstein (x := ((1 : ℝ) * lam)) (lo := (0 : ℝ)) (hi := (1 : ℝ)) [(0 : ℝ), ((1 : ℝ) / 4), (1 : ℝ)] (by norm_num) (by norm_num) hlo hhi (by simp [bernsteinSum, Fin.sum_univ_succ] <;> ring1))
  have hf_xim_lo : ∀ x y z : ℝ, y - x < 0 → ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) ≤ (0 : ℝ) * (y - x) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) ≤ (0) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2 + ((1 : ℝ) / 2) * b2
        · linear_combination ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 3) * h + ((-1 : ℝ) / 6) * a0 + ((1 : ℝ) / 3) * b0 + ((1 : ℝ) / 3) * b1) (lt_irrefl 0)
  have hf_phim_hi : ∀ x y z : ℝ, z - y < 0 → ((1 : ℝ) / 2) * (z - y) ≤ ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((-1 : ℝ) / 2) * y + ((1 : ℝ) / 2) * z) ≤ (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
        · linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
  have hf_xip_hi : ∀ x y z : ℝ, 0 < y - x → ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) ≤ ((1 : ℝ) / 2) * (y - x) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) ≤ (((1 : ℝ) / 2) * y + ((-1 : ℝ) / 2) * x) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((1 : ℝ) / 2) * a0 + b1) (lt_irrefl 0)
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b0 + b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
        · linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((-1 : ℝ) / 2) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b1 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
  have hf_phip_lo : ∀ x y z : ℝ, 0 < z - y → (0 : ℝ) * (z - y) ≤ ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (0) ≤ (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((-1 : ℝ) / 2) * a0 + b2) (lt_irrefl 0)
        · linear_combination ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 2) * b1 + ((1 : ℝ) / 4) * a2
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · exact absurd (show (0 : ℝ) < 0 by linear_combination h + ((1 : ℝ) / 2) * a0 + b1) (lt_irrefl 0)
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
        · linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
  have hn_1_m3d2_1d2 : 0 ≤ ((1 : ℝ) + ((-3 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 1 + ((1 : ℝ) / 2) * ((1 : ℝ) * lam) ^ 2) := by
    first | (positivity) | (linarith) | (nlinarith [mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi), sub_nonneg.2 hlo, sub_nonneg.2 hhi, sq_nonneg ((2 : ℝ) + (-3 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2), mul_nonneg (mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)) (sq_nonneg ((2 : ℝ) + (-3 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hlo) (sq_nonneg ((2 : ℝ) + (-3 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2)), mul_nonneg (sub_nonneg.2 hhi) (sq_nonneg ((2 : ℝ) + (-3 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2))]) | (exact nonneg_of_bernstein (x := ((1 : ℝ) * lam)) (lo := (0 : ℝ)) (hi := (1 : ℝ)) [(1 : ℝ), ((1 : ℝ) / 4), (0 : ℝ)] (by norm_num) (by norm_num) hlo hhi (by simp [bernsteinSum, Fin.sum_univ_succ] <;> ring1))
  have hf_xim_hi : ∀ x y z : ℝ, y - x < 0 → ((1 : ℝ) / 2) * (y - x) ≤ ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 2) * y + ((-1 : ℝ) / 2) * x) ≤ (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
        · linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((-1 : ℝ) / 4) * a0 + ((-1 : ℝ) / 4) * a1 + ((1 : ℝ) / 4) * a2
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 3) * h + ((-1 : ℝ) / 6) * a0 + ((1 : ℝ) / 3) * b0 + ((1 : ℝ) / 3) * b1) (lt_irrefl 0)
  have hf_phim_lo : ∀ x y z : ℝ, z - y < 0 → ((2 : ℝ) * (((((1 : ℝ) * y) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) - (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((z - y) + (y - x)) + (Real.sqrt (((z - y) - (y - x)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * y)) - ((0 : ℝ) * (z - y)))) ≤ (0 : ℝ) * (z - y) := by
    clear * -
    intro x y z h
    generalize e0 : Real.sqrt ((((z - y) - (y - x))) ^ 2) = s0
    generalize e1 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) - s0) / (2 : ℝ)))) ^ 2) = s1
    generalize e2 : Real.sqrt ((((0 : ℝ) - ((((z - y) + (y - x)) + s0) / (2 : ℝ)))) ^ 2) = s2
    suffices H : (((1 : ℝ) / 4) * s1 + ((-1 : ℝ) / 4) * s2 + ((-1 : ℝ) / 4) * x + ((1 : ℝ) / 4) * z) ≤ (0) by linear_combination H
    rcases sqrt_sq_cases e0 with ⟨a0, b0⟩ | ⟨a0, b0⟩
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
        · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b2) (lt_irrefl 0)
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
    · rcases sqrt_sq_cases e1 with ⟨a1, b1⟩ | ⟨a1, b1⟩
      · rcases sqrt_sq_cases e2 with ⟨a2, b2⟩ | ⟨a2, b2⟩
        · linear_combination ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2 + ((1 : ℝ) / 2) * b2
        · linear_combination ((1 : ℝ) / 4) * a1 + ((-1 : ℝ) / 4) * a2
      · exact absurd (show (0 : ℝ) < 0 by linear_combination ((1 : ℝ) / 2) * h + ((-1 : ℝ) / 4) * a0 + ((1 : ℝ) / 2) * b1) (lt_irrefl 0)
  refine tvd_of_incremental _ (fun x0 x1 x2 x3 x4 => 0) (fun x0 x1 x2 x3 x4 => (((1 : ℝ) * lam) * (x2 - x1) + ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (-1 : ℝ) * ((1 : ℝ) * lam) ^ 2) * ((2 : ℝ) * (((((1 : ℝ) * x2) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((x3 - x2) + (x2 - x1)) - (Real.sqrt (((x3 - x2) - (x2 - x1)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((x3 - x2) + (x2 - x1)) - (Real.sqrt (((x3 - x2) - (x2 - x1)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((x3 - x2) + (x2 - x1)) + (Real.sqrt (((x3 - x2) - (x2 - x1)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((x3 - x2) + (x2 - x1)) + (Real.sqrt (((x3 - x2) - (x2 - x1)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * x2)) - ((0 : ℝ) * (x3 - x2)))) + ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2) * ((2 : ℝ) * (((((1 : ℝ) * x1) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + ((((x2 - x1) + (x1 - x0)) - (Real.sqrt (((x2 - x1) - (x1 - x0)) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - ((((x2 - x1) + (x1 - x0)) - (Real.sqrt (((x2 - x1) - (x1 - x0)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + ((((x2 - x1) + (x1 - x0)) + (Real.sqrt (((x2 - x1) - (x1 - x0)) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - ((((x2 - x1) + (x1 - x0)) + (Real.sqrt (((x2 - x1) - (x1 - x0)) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * x1)) - ((0 : ℝ) * (x2 - x1))))) / (x2 - x1)) ?_ ?_ ?_ ?_
  · intro w
    try beta_reduce
    have hd : (((1 : ℝ) * lam) * ((w 2) - (w 1)) + ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (-1 : ℝ) * ((1 : ℝ) * lam) ^ 2) * ((2 : ℝ) * (((((1 : ℝ) * (w 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * (w 2))) - ((0 : ℝ) * ((w 3) - (w 2))))) + ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2) * ((2 : ℝ) * (((((1 : ℝ) * (w 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * (w 1))) - ((0 : ℝ) * ((w 2) - (w 1)))))) / ((w 2) - (w 1)) * ((w 2) - (w 1)) = (((1 : ℝ) * lam) * ((w 2) - (w 1)) + ((1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (-1 : ℝ) * ((1 : ℝ) * lam) ^ 2) * ((2 : ℝ) * (((((1 : ℝ) * (w 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * (w 2))) - ((0 : ℝ) * ((w 3) - (w 2))))) + ((-1 : ℝ) * ((1 : ℝ) * lam) ^ 1 + (1 : ℝ) * ((1 : ℝ) * lam) ^ 2) * ((2 : ℝ) * (((((1 : ℝ) * (w 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * ((1 : ℝ) / 2)))) * (((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - ((1 : ℝ) * (w 1))) - ((0 : ℝ) * ((w 2) - (w 1)))))) := Harten.div_mul_of_zero (fun h => by
        have e : w 2 = w 1 := by linarith
        rw [e, z1 (w 0) (w 1), z2 (w 1) (w 3)]
        ring)
    rw [hd]
    generalize Real.sqrt (((((w 3) - (w 2)) - ((w 2) - (w 1)))) ^ 2) = sp0
    generalize Real.sqrt ((((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - sp0) / (2 : ℝ)))) ^ 2) = sp1
    generalize Real.sqrt ((((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + sp0) / (2 : ℝ)))) ^ 2) = sp2
    generalize Real.sqrt (((((w 2) - (w 1)) - ((w 1) - (w 0)))) ^ 2) = sm0
    generalize Real.sqrt ((((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - sm0) / (2 : ℝ)))) ^ 2) = sm1
    generalize Real.sqrt ((((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + sm0) / (2 : ℝ)))) ^ 2) = sm2
    first | ring1 | (field_simp <;> ring1) | (ring_nf <;> done) | (ring_nf <;> simp <;> done) | (simp <;> ring_nf <;> done) | (ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1) | (field_simp <;> ring_nf <;> simp only [Real.sq_sqrt, sq_nonneg, Real.sqrt_zero] <;> ring1)
  · intro x0 x1 x2 x3 x4
    exact le_refl 0
  · intro x0 x1 x2 x3 x4
    try beta_reduce
    apply Harten.div_nonneg_of_sign
    · intro hd
      linarith [mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_xip_lo x1 x2 x3 hd)), mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_phip_hi x0 x1 x2 hd)), mul_nonneg hn_0_1d2_1d2 hd.le]
    · intro hd
      linarith [mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_xim_lo x1 x2 x3 hd)), mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_phim_hi x0 x1 x2 hd)), mul_nonneg hn_0_1d2_1d2 (neg_nonneg.2 hd.le)]
  · intro x0 x1 x2 x3 x4 x5
    try beta_reduce
    rw [zero_add]
    apply Harten.div_le_one_of_sign
    · intro hd
      linarith [mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_xip_hi x2 x3 x4 hd)), mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_phip_lo x1 x2 x3 hd)), mul_nonneg hn_1_m3d2_1d2 hd.le]
    · intro hd
      linarith [mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_xim_hi x2 x3 x4 hd)), mul_nonneg hn_0_1_m1 (sub_nonneg.2 (hf_phim_lo x1 x2 x3 hd)), mul_nonneg hn_1_m3d2_1d2 (neg_nonneg.2 hd.le)]

#print axioms s0_tvd_harten

