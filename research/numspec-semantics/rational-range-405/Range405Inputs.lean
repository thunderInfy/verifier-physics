namespace NumSpec.Edge

private theorem r405InputsEarly {s x r R S F : ℚ} {e : ℤ}
    (side : e = -1 ∨ e = 1) (center : 2^82 < s) (near : |s-R| ≤ 6010)
    (small : |x| ≤ 6001) (pos : 0 < r) (step : r*R = 2/5) (top : r*s ≤ 41/100)
    (sum : S = s^2+x^2) (flux : F = (S+2*(e : ℚ)*s*(s-x))/4) :
    |5*r*|S|/4-5*R/10| ≤ 22001 ∧ |r*((e : ℚ)*F)-(2+(e : ℚ))*R/10| ≤ 15000 := by
  have sn : 0 ≤ s := le_trans (by norm_num) center.le
  have drift : |r*s^2-2*R/5| ≤ 81/100*6010 := by
    have iden : r*s^2-2*R/5 = (r*s+r*R)*(s-R) := by
      linarith only [congrArg (fun t : ℚ => t*R) step]
    rw [iden, abs_mul, step,
      abs_of_nonneg (add_nonneg (mul_nonneg pos.le sn) (by norm_num))]
    exact mul_le_mul (by linarith only [top]) near (abs_nonneg _) (by norm_num)
  have square : r*x^2 ≤ 1 := by
    have xx : x^2 ≤ 6001^2 := sq_le_sq.mpr (by norm_num; exact small)
    have xs : x^2 ≤ s := xx.trans (le_trans (by norm_num) center.le)
    exact (mul_le_mul_of_nonneg_left xs pos.le).trans (top.trans (by norm_num))
  have cross : |r*s*x| ≤ 41/100*6001 := by
    rw [abs_mul, abs_of_nonneg (mul_nonneg pos.le sn)]
    exact mul_le_mul top small (abs_nonneg _) (by norm_num)
  obtain ⟨dl, du⟩ := abs_le.mp drift
  obtain ⟨cl, cu⟩ := abs_le.mp cross
  have xn := mul_nonneg pos.le (sq_nonneg x)
  constructor
  · rw [sum, abs_of_nonneg (add_nonneg (sq_nonneg s) (sq_nonneg x)), abs_le]
    constructor <;> linarith only [dl, du, xn, square]
  · rw [flux, sum]
    rcases side with rfl | rfl <;> norm_num [abs_le] <;> constructor <;>
      linarith only [dl, du, xn, square, cl, cu]

private theorem r405InputsMagnitude {a b t : ℚ} (ht : 0 ≤ t)
    (err : |a-b| ≤ 1) (bound : |b-t| ≤ 22000) : |(|a|)-t| ≤ 22001 := by
  have rev := abs_abs_sub_abs_le_abs_sub a t
  rw [abs_of_nonneg ht] at rev
  exact rev.trans ((abs_sub_le a b t).trans ((add_le_add err bound).trans (by norm_num)))

theorem compactDyadic_405_inputs {s x y r R S A D C O : ℚ} {e : ℤ}
    (side : e = -1 ∨ e = 1) (center : 2^82 < s) (near : |s-R| ≤ 6010)
    (small : |x| ≤ 6001) (far : 0 ≤ s+y ∧ s+y ≤ 9010)
    (pos : 0 < r) (step : r*R = 2/5) (top : r*s ≤ 41/100)
    (sum : S = s^2+x^2)
    (face : |4*A-(S+2*(e : ℚ)*s*(s-x))| ≤ 1)
    (diff : |D-((e : ℚ)*A-((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4)| ≤ 1)
    (prod : |C-r*D| ≤ 1/4)
    (out : |O-(s-C)| ≤ 1/4) :
    |5*r*|S|/4-5*R/10| ≤ 22001 ∧
    |r*|A|-(2+(e : ℚ))*R/10| ≤ 22001 ∧
    |r*|D|-(6-(e : ℚ))*R/10| ≤ 22001 ∧
    |(|C|)-(6-(e : ℚ))*R/10| ≤ 22001 ∧
    |(|O|)-(4+(e : ℚ))*R/10| ≤ 22001 := by
  let F := (S+2*(e : ℚ)*s*(s-x))/4
  let G := ((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4
  let H := (e : ℚ)*F-G
  have unit : |(e : ℚ)| = 1 := by rcases side with rfl | rfl <;> norm_num
  have rp : 0 ≤ R := by
    obtain ⟨_, u⟩ := abs_le.mp near
    linarith only [center, u]
  have cap : r ≤ 1/10 := by
    have big : 10 ≤ s := le_trans (by norm_num) center.le
    linarith only [mul_le_mul_of_nonneg_left big pos.le, top]
  have af : |A-F| ≤ 1/4 := by
    rw [show A-F = (4*A-(S+2*(e : ℚ)*s*(s-x)))/4 by unfold F; ring, abs_div]
    norm_num
    linarith only [face]
  have dh : |D-H| ≤ 5/4 := by
    apply (abs_sub_le D ((e : ℚ)*A-G) H).trans
    rw [show (e : ℚ)*A-G-H = (e : ℚ)*(A-F) by unfold H; ring, abs_mul, unit, one_mul]
    exact (add_le_add diff af).trans (by norm_num)
  have rd : |r*D-r*H| ≤ 1/8 := by
    rw [← mul_sub, abs_mul, abs_of_pos pos]
    exact (mul_le_mul cap dh (abs_nonneg _) (by norm_num)).trans (by norm_num)
  have ch : |C-r*H| ≤ 3/8 :=
    (abs_sub_le C (r*D) (r*H)).trans ((add_le_add prod rd).trans (by norm_num))
  have oh : |O-(s-r*H)| ≤ 5/8 := by
    apply (abs_sub_le O (s-C) (s-r*H)).trans
    rw [show s-C-(s-r*H) = -(C-r*H) by ring, abs_neg]
    exact (add_le_add out ch).trans (by norm_num)
  have corr : 4*(r*H) = r*((e : ℚ)*(x^2-y^2)+2*s*(2*s-x-y)) := by
    unfold H F G
    rw [sum]
    rcases side with rfl | rfl <;> norm_num <;> ring
  obtain ⟨hc, ho⟩ := compactDyadic_405_templates side center near small far pos step top corr
  obtain ⟨hs, hf⟩ := r405InputsEarly side center near small pos step top sum (F := F) rfl
  have target : 0 ≤ (6-(e : ℚ))*R/10 := by
    rcases side with rfl | rfl <;> norm_num <;> positivity
  refine ⟨hs, ?_, ?_, ?_, ?_⟩
  · have err : |r*((e : ℚ)*A)-r*((e : ℚ)*F)| ≤ 1 := by
      rw [← mul_sub, ← mul_sub, abs_mul, abs_mul, abs_of_pos pos, unit, one_mul]
      exact (mul_le_mul cap af (abs_nonneg _) (by norm_num)).trans (by norm_num)
    have ta : 0 ≤ (2+(e : ℚ))*R/10 := by
      rcases side with rfl | rfl <;> norm_num <;> positivity
    have h := r405InputsMagnitude ta err (hf.trans (by norm_num))
    rwa [abs_mul r, abs_mul (e : ℚ), abs_of_pos pos, unit, one_mul] at h
  · have h := r405InputsMagnitude target (rd.trans (by norm_num)) (hc.le.trans (by norm_num))
    rwa [abs_mul r, abs_of_pos pos] at h
  · exact r405InputsMagnitude target (ch.trans (by norm_num)) (hc.le.trans (by norm_num))
  · have to' : 0 ≤ (4+(e : ℚ))*R/10 := by
      rcases side with rfl | rfl <;> norm_num <;> positivity
    exact r405InputsMagnitude to' (oh.trans (by norm_num)) ho.le

end NumSpec.Edge
