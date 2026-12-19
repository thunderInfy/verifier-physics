namespace NumSpec.Edge

private theorem stripInt_increment {a s t c : ℚ} (lt : s < t) (sa : |a| ≤ s) (sc : |c| ≤ s) :
    (eval t c Paper.localFlux - eval a t Paper.localFlux) -
    (eval s c Paper.localFlux - eval a s Paper.localFlux) =
      3*t*(t-s) - 2*(t-s)^2 - (t-s)*((a+s)+(c+s))/2 := by
  have hs := (abs_nonneg a).trans sa
  simp only [local_eval, threeG, abs_of_nonneg hs, abs_of_nonneg (hs.trans lt.le),
    max_eq_right sa, max_eq_left sc, max_eq_right (sa.trans lt.le), max_eq_left (sc.trans lt.le)]
  ring

private theorem stripInt_product {p : ℕ} (hp : 214 ≤ p) {r t d : ℚ} (hr : 0 < r)
    (hd : 19/10*t^2 ≤ d ∧ d ≤ 201/100*t^2) :
    |RN p (r*d) - r*d| ≤ r * (4/5 * (t/10^32)^2) := by
  have pos : 0 ≤ d := le_trans (by positivity) hd.1
  have rel := RN_relative p (by omega) (r*d)
  rw [abs_of_nonneg (mul_nonneg hr.le pos), ← mul_assoc, mul_comm _ r, mul_assoc] at rel
  apply rel.trans
  apply mul_le_mul_of_nonneg_left _ hr.le
  have unit : 1 / (2 : ℚ)^p ≤ 1 / 2^214 :=
    one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by norm_num) hp)
  apply (mul_le_mul_of_nonneg_right unit pos).trans
  linarith only [hd.2, sq_nonneg t]

private theorem stripInt_binade {r t d : ℚ} (hr : 0 < r)
    (big : 65/100 * 10^32 < t) (top : t ≤ 10^32)
    (tight : 99/100 < 3*t*r) (box : r*t ≤ (10:ℚ)^32/(3*10^32-2))
    (hd : 19/10*t^2 ≤ d ∧ d ≤ 201/100*t^2) :
    (2 : ℚ)^105 ≤ r*d ∧ r*d < (2 : ℚ)^106 := by
  have ht : 0 < t := by linarith only [big]
  constructor
  · linarith only [big, mul_le_mul_of_nonneg_left hd.1 hr.le,
      mul_le_mul_of_nonneg_right tight.le ht.le]
  · linarith only [top, mul_le_mul_of_nonneg_left hd.2 hr.le,
      mul_le_mul_of_nonneg_right box ht.le]

private theorem stripInt_compare {p : ℕ} (hp : 214 ≤ p) {r t h x y : ℚ}
    (hr : 0 < r) (ht : 0 < t) (hi : t ≤ 102/100 * 10^32)
    (box : r*t ≤ (10:ℚ)^32/(3*10^32-2)) (spacing : t ≤ 10^32*h)
    (steps : h = 1 ∨ 2 ≤ h)
    (hx : 19/10*t^2 ≤ x ∧ x ≤ 201/100*t^2)
    (hy : 19/10*t^2 ≤ y ∧ y ≤ 201/100*t^2)
    (gap : y-x ≤ 3*t*h - 2*h^2 + 2) (unit : h = 1 → y-x ≤ 3*t-2) :
    RN p (r*y) - RN p (r*x) ≤ h := by
  have hh : 0 ≤ h := by rcases steps with he | he <;> linarith only [he]
  have budget : r * ((3*t - 2*(t/10^32))*h) ≤ h := by
    linarith only [mul_le_mul_of_nonneg_right box hh]
  have products : RN p (r*y) - RN p (r*x) ≤ r * (y-x + 8/5*(t/10^32)^2) := by
    linarith only [(abs_le.mp (stripInt_product hp hr hx)).1,
      (abs_le.mp (stripInt_product hp hr hy)).2]
  rcases steps with rfl | two
  · have top : t ≤ 10^32 := by simpa using spacing
    have rise := unit rfl
    rcases le_or_gt t (65/100 * 10^32) with small | big
    · apply products.trans
      apply le_trans _ budget
      apply mul_le_mul_of_nonneg_left _ hr.le
      linarith only [rise, small, pow_le_pow_left₀ ht.le small 2]
    rcases le_or_gt (3*t*r) (99/100) with room | tight
    · apply products.trans
      have bound : y-x + 8/5*(t/10^32)^2 ≤ 3*t := by
        linarith only [rise, pow_le_pow_left₀ ht.le top 2]
      linarith only [mul_le_mul_of_nonneg_left bound hr.le, room]
    obtain ⟨xl, xu⟩ := stripInt_binade hr big top tight box hx
    obtain ⟨yl, yu⟩ := stripInt_binade hr big top tight box hy
    apply RN_binade_gap_105 hp xl xu yl yu _ ⟨1, by norm_num⟩
    rw [← mul_sub]
    apply le_trans _ budget
    apply mul_le_mul_of_nonneg_left _ hr.le
    linarith only [rise, top]
  · apply products.trans
    apply le_trans _ budget
    apply mul_le_mul_of_nonneg_left _ hr.le
    linarith only [gap, two, pow_le_pow_left₀ ht.le hi 2,
      mul_le_mul_of_nonneg_right hi hh, mul_le_mul_of_nonneg_right two hh]

/-- Compare scaled center products at the closed CFL bound, given the small-offset unit gap. -/
theorem strip214_integer {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ia : ∃ n : ℤ, a = (n : ℚ)) (is' : ∃ n : ℤ, s = (n : ℚ))
    (it : ∃ n : ℤ, t = (n : ℚ)) (ic : ∃ n : ℤ, c = (n : ℚ))
    (lt : s < t) (lo : (10 : ℚ)^28 < t) (hi : t ≤ 102/100 * (10 : ℚ)^32)
    (high : 99/100*t < s) (left : a < -(99/100)*t) (right : c < -(99/100)*t)
    (sa : |a| ≤ s) (sc : |c| ≤ s) (hr : 0 < r)
    (box : r*t ≤ (10:ℚ)^32/(3*10^32-2)) (spacing : t ≤ 10^32*(t-s))
    (quarters : t-s = 1 → (a+s)+(c+s) < 4 →
      let D := fun b : ℚ => RN p (RN p (eval b c Paper.localFlux) - RN p (eval a b Paper.localFlux))
      D t - D s ≤ 3*t - 2) :
    center214GridStep p r a t c - center214GridStep p r a s c ≤ t-s := by
  obtain ⟨_, _⟩ := ic
  have ht : 0 < t := by linarith only [lo]
  have steps : t-s = 1 ∨ 2 ≤ t-s := by
    obtain ⟨i, hi'⟩ := it
    obtain ⟨j, hj⟩ := is'
    rw [hi', hj] at lt ⊢
    have ji : j < i := by exact_mod_cast lt
    exact_mod_cast (show i-j = 1 ∨ 2 ≤ i-j by omega)
  obtain ⟨cap, q, hq, _, cost⟩ := grid214_cost hp (RN_abs_pow (by omega : 3 ≤ p)) ht hi
  obtain ⟨es, ds⟩ := grid214_endpoint hp lo cap ia is' high lt.le left right sa sc hq cost
  obtain ⟨et, dt⟩ := grid214_endpoint hp lo cap ia it (high.trans lt) le_rfl left right
    (sa.trans lt.le) (sc.trans lt.le) hq cost
  let D := fun b : ℚ => RN p (RN p (eval b c Paper.localFlux) - RN p (eval a b Paper.localFlux))
  have rise : D t - D s ≤ 3*t*(t-s) - 2*(t-s)^2 - (t-s)*((a+s)+(c+s))/2 + 2 := by
    unfold D
    linarith only [stripInt_increment lt sa sc, (abs_le.mp es).1, (abs_le.mp et).2, hq]
  apply stripInt_compare hp hr ht hi box spacing steps ds dt
  · have offsets : 0 ≤ (a+s)+(c+s) := by
      linarith only [(abs_le.mp sa).1, (abs_le.mp sc).1]
    exact rise.trans (by linarith only [mul_nonneg (sub_pos.mpr lt).le offsets])
  · intro one
    rcases lt_or_ge ((a+s)+(c+s)) 4 with few | many
    · exact quarters one few
    rw [one] at rise
    exact rise.trans (by linarith only [many])

end NumSpec.Edge
