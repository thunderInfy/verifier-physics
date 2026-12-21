namespace NumSpec.Edge

private theorem r405PerturbRound {p : ℕ} (hp : 405 ≤ p) {z b : ℚ}
    (hz : |z| ≤ b) (hb : b ≤ 2^230) :
    |RN p z-z| ≤ 1/4 ∧ |RN p z| ≤ b+1/4 := by
  have scale : (1 : ℚ)/2^p ≤ 1/2^405 :=
    one_div_le_one_div_of_le (by norm_num) (pow_le_pow_right₀ (by norm_num) hp)
  have err : |RN p z-z| ≤ 1/4 := by
    apply (RN_relative p (by omega) z).trans
    apply (mul_le_mul scale (hz.trans hb) (abs_nonneg _) (by positivity)).trans
    rw [div_mul_eq_mul_div, one_mul, div_le_div_iff₀ (by positivity) (by norm_num),
      one_mul, show (4 : ℚ) = 2^2 by norm_num, ← pow_add]
    exact pow_le_pow_right₀ (by norm_num) (by decide)
  refine ⟨err, ?_⟩
  calc
    |RN p z| = |z+(RN p z-z)| := by rw [add_comm, sub_add_cancel]
    _ ≤ |z|+|RN p z-z| := abs_add_le _ _
    _ ≤ b+1/4 := add_le_add hz err

private theorem r405PerturbTerms {s z : ℚ} (hs : |s| ≤ 2^107) (hz : |z| ≤ 2^107) :
    |s^2+z^2| ≤ 2^215 ∧ |2*s*(s-z)| ≤ 2^216 := by
  constructor
  · apply (abs_add_le _ _).trans
    rw [abs_pow, abs_pow]
    have ss := pow_le_pow_left₀ (abs_nonneg _) hs 2
    have zz := pow_le_pow_left₀ (abs_nonneg _) hz 2
    exact (add_le_add ss zz).trans (by norm_num)
  · have jump := (abs_sub s z).trans (add_le_add hs hz)
    rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 2)]
    exact (mul_le_mul (mul_le_mul_of_nonneg_left hs (by norm_num : (0 : ℚ) ≤ 2))
      jump (abs_nonneg _) (by norm_num)).trans (by norm_num)

theorem compactDyadic_405_perturb {p : ℕ} (hp : 405 ≤ p)
    {s x y r R S A D C O : ℚ} {e : ℤ}
    (side : e = -1 ∨ e = 1) (center : 2^82 < s) (bound : s ≤ 11/10*2^106)
    (near : |s-R| ≤ 6010) (small : |x| ≤ 6001) (far : 0 ≤ s+y ∧ s+y ≤ 9010)
    (pos : 0 < r) (step : r*R = 2/5) (top : r*s ≤ 41/100)
    (sum : S = s^2+x^2)
    (face : A = (RN p S+2*(e : ℚ)*s*(s-x))/4)
    (diff : D = (e : ℚ)*RN p A-((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4)
    (prod : C = r*RN p D)
    (out : O = s-RN p C) :
    |5*r*|S|/4-5*R/10| ≤ 22001 ∧
    |r*|A|-(2+(e : ℚ))*R/10| ≤ 22001 ∧
    |r*|D|-(6-(e : ℚ))*R/10| ≤ 22001 ∧
    |(|C|)-(6-(e : ℚ))*R/10| ≤ 22001 ∧
    |(|O|)-(4+(e : ℚ))*R/10| ≤ 22001 := by
  have unit : |(e : ℚ)| = 1 := by rcases side with rfl | rfl <;> norm_num
  have big : 1 ≤ s := le_trans (by norm_num) center.le
  have cap : r ≤ 1 := by
    linarith only [mul_le_mul_of_nonneg_left big pos.le, top]
  have hs : |s| ≤ 2^107 := by
    rw [abs_of_nonneg (le_trans zero_le_one big)]
    exact bound.trans (by norm_num)
  have hy : |y| ≤ 2^107 := by
    rw [abs_le]
    constructor <;> linarith only [far.1, far.2, big, bound]
  obtain ⟨sx, jump⟩ := r405PerturbTerms hs (small.trans (by norm_num))
  obtain ⟨sy, drag⟩ := r405PerturbTerms hs hy
  rw [← sum] at sx
  obtain ⟨errS, rnS⟩ := r405PerturbRound hp sx (by norm_num)
  have ha : |A| ≤ 2^215 := by
    have cross : |2*(e : ℚ)*s*(s-x)| ≤ 2^216 := by
      rw [mul_comm 2, mul_assoc (e : ℚ), mul_assoc (e : ℚ), abs_mul, unit, one_mul]
      exact jump
    rw [face, abs_div, div_le_iff₀ (by norm_num : (0 : ℚ) < |4|)]
    exact (abs_add_le _ _).trans ((add_le_add rnS cross).trans (by norm_num))
  obtain ⟨errA, rnA⟩ := r405PerturbRound hp ha (by norm_num)
  have hd : |D| ≤ 2^217 := by
    have flux : |((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4| ≤ 2^215 := by
      rw [abs_div, div_le_iff₀ (by norm_num : (0 : ℚ) < |4|)]
      apply (abs_sub _ _).trans
      rw [abs_mul (e : ℚ), unit, one_mul]
      exact (add_le_add sy drag).trans (by norm_num)
    rw [diff]
    apply (abs_sub _ _).trans
    rw [abs_mul (e : ℚ), unit, one_mul]
    exact (add_le_add rnA flux).trans (by norm_num)
  obtain ⟨errD, rnD⟩ := r405PerturbRound hp hd (by norm_num)
  have hc : |C| ≤ 2^230 := by
    rw [prod, abs_mul, abs_of_pos pos]
    exact (mul_le_mul cap rnD (abs_nonneg _) zero_le_one).trans (by norm_num)
  have errC := (r405PerturbRound hp hc le_rfl).1
  refine compactDyadic_405_inputs side center near small far pos step top sum ?_ ?_ ?_ ?_
  · rw [show 4*A-(S+2*(e : ℚ)*s*(s-x)) = RN p S-S by rw [face]; ring]
    exact errS.trans (by norm_num)
  · rw [diff, sub_sub_sub_cancel_right, ← mul_sub, abs_mul, unit, one_mul]
    exact errA.trans (by norm_num)
  · rw [prod, ← mul_sub, abs_mul, abs_of_pos pos]
    exact (mul_le_mul cap errD (abs_nonneg _) zero_le_one).trans (by norm_num)
  · rwa [out, sub_sub_sub_cancel_left, abs_sub_comm]

end NumSpec.Edge
