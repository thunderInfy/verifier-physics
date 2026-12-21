namespace NumSpec.Edge

-- With b = s+y the large quadratic term is (6-e)s² in either orientation.
private theorem r405ThresholdOuter {s x b : ℚ} {e : ℤ}
    (side : e = -1 ∨ e = 1) (center : 2^82 < s)
    (small : |x| ≤ 6001) (far : 0 ≤ b ∧ b ≤ 9010) :
    |(e : ℚ)*(x^2-b^2)-2*s*x-2*(1-(e : ℚ))*s*b| ≤ 50000*s := by
  have big : 1000000 ≤ s := le_trans (by norm_num) center.le
  have sn : 0 ≤ s := le_trans (by norm_num) big
  have xx : x^2 ≤ 6001^2 := sq_le_sq.mpr (by norm_num; exact small)
  have bb : b^2 ≤ 9010^2 := sq_le_sq.mpr (by
    rw [abs_of_nonneg far.1, abs_of_nonneg (by norm_num : (0 : ℚ) ≤ 9010)]
    exact far.2)
  obtain ⟨xl, xu⟩ := abs_le.mp small
  have l := mul_le_mul_of_nonneg_left xl sn
  have u := mul_le_mul_of_nonneg_left xu sn
  have bl := mul_nonneg sn far.1
  have bu := mul_le_mul_of_nonneg_left far.2 sn
  rcases side with rfl | rfl <;> norm_num [abs_le] <;> constructor <;>
    linarith only [big, xx, bb, sq_nonneg x, sq_nonneg b, l, u, bl, bu]

theorem compactDyadic_405_templates {s x y r R C : ℚ} {e : ℤ}
    (side : e = -1 ∨ e = 1) (center : 2^82 < s) (near : |s-R| ≤ 6010)
    (small : |x| ≤ 6001) (far : 0 ≤ s+y ∧ s+y ≤ 9010)
    (pos : 0 < r) (step : r*R = 2/5) (top : r*s ≤ 41/100)
    (corr : 4*C = r*((e : ℚ)*(x^2-y^2)+2*s*(2*s-x-y))) :
    |C-(6-(e : ℚ))*R/10| < 15000 ∧
    |s-C-(4+(e : ℚ))*R/10| < 22000 := by
  have outer := r405ThresholdOuter side center small far
  have scaled := mul_le_mul_of_nonneg_left outer pos.le
  rw [← abs_of_pos pos, ← abs_mul, abs_of_pos pos] at scaled
  have drift : |r*(s^2-R^2)| ≤ 81/100*6010 := by
    have sn : 0 ≤ s := le_trans (by norm_num) center.le
    rw [show r*(s^2-R^2) = (r*s+r*R)*(s-R) by ring, abs_mul, step,
      abs_of_nonneg (add_nonneg (mul_nonneg pos.le sn) (by norm_num))]
    exact mul_le_mul (by linarith only [top]) near (abs_nonneg _) (by norm_num)
  have coeff : |6-(e : ℚ)| ≤ 7 := by rcases side with rfl | rfl <;> norm_num
  have change := mul_le_mul coeff drift (abs_nonneg _) (by norm_num)
  rw [← abs_mul] at change
  have bound : |C-(6-(e : ℚ))*R/10| < 15000 := by
    have identity : 4*(C-(6-(e : ℚ))*R/10) =
        r*((e : ℚ)*(x^2-(s+y)^2)-2*s*x-2*(1-(e : ℚ))*s*(s+y)) +
        (6-(e : ℚ))*(r*(s^2-R^2)) := by
      linarith only [corr, congrArg (fun t : ℚ => (6-(e : ℚ))*R*t) step]
    have total := (abs_add_le _ _).trans (add_le_add scaled change)
    rw [← identity, abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 4)] at total
    linarith only [total, top]
  refine ⟨bound, ?_⟩
  rw [abs_lt]
  obtain ⟨cl, cu⟩ := abs_lt.mp bound
  obtain ⟨sl, su⟩ := abs_le.mp near
  constructor <;> linarith only [cl, cu, sl, su]

-- A displacement smaller than one unit preserves both comparisons at a distinct integer.
private theorem r405ThresholdCompare {m n : ℤ} {w : ℚ}
    (diff : m ≠ n) (close : |w-(m : ℚ)*2^82| < 2^82) :
    (w < (n : ℚ)*2^82 ↔ m < n) ∧ ((n : ℚ)*2^82 < w ↔ n < m) := by
  obtain ⟨l, u⟩ := abs_lt.mp close
  rcases lt_or_gt_of_ne diff with h | h
  · have gap : (m : ℚ)+1 ≤ n := by exact_mod_cast (show m+1 ≤ n by omega)
    have lt : w < (n : ℚ)*2^82 := by linarith only [u, gap]
    exact ⟨iff_of_true lt h, iff_of_false lt.not_gt h.not_gt⟩
  · have gap : (n : ℚ)+1 ≤ m := by exact_mod_cast (show n+1 ≤ m by omega)
    have lt : (n : ℚ)*2^82 < w := by linarith only [l, gap]
    exact ⟨iff_of_false lt.not_gt h.not_gt, iff_of_true lt h⟩

theorem compactDyadic_405_threshold {k a J : ℤ} {R z : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091)
    (ha : a = 3 ∨ a = 5 ∨ a = 7 ∨ a = 1)
    (scale : 5*(k : ℚ)*R = 16*2^106)
    (near : |z-(a : ℚ)*R/10| ≤ 22001) :
    (z < (J : ℚ)*2^82 ↔ a*2^27 < 25*k*J) ∧
    ((J : ℚ)*2^82 < z ↔ 25*k*J < a*2^27) := by
  have diff : a*2^27 ≠ 25*k*J := by
    rw [mul_assoc]
    rcases ha with rfl | rfl | rfl | rfl <;> omega
  have kp : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have pos : 0 < 25*(k : ℚ) := mul_pos (by norm_num) kp
  have cap : (k : ℚ) ≤ 53687091 := by exact_mod_cast ku
  have close : |25*(k : ℚ)*z-((a*2^27 : ℤ) : ℚ)*2^82| < 2^82 := by
    have iden : ((a*2^27 : ℤ) : ℚ)*2^82 = 25*(k : ℚ)*((a : ℚ)*R/10) := by
      push_cast
      linarith only [congrArg (fun t : ℚ => (a : ℚ)*t) scale]
    rw [iden, ← mul_sub, abs_mul, abs_of_pos pos]
    exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left near pos.le) (by linarith only [cap])
  have test := r405ThresholdCompare diff close
  rw [show ((25*k*J : ℤ) : ℚ)*2^82 = 25*(k : ℚ)*((J : ℚ)*2^82) by push_cast; ring,
    mul_lt_mul_iff_right₀ pos, mul_lt_mul_iff_right₀ pos] at test
  exact test

end NumSpec.Edge
