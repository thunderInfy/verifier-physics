namespace NumSpec.Edge

-- Keep the gap signed throughout. Both neighbors come from the same endpoint.
private theorem eCenters_change (a d s t : ℚ) :
    let S : ℚ := first428Lower
    let h := H Paper.localFlux first428Step
    2*(h (a,t,d) - h (a,s,d))/first428Step =
      (t-s)*(5*S-11/3) - ((threeG t a - threeG s a) + (threeG t d - threeG s d)) := by
  intro S h
  have step : 0 < first428Step := by decide +kernel
  have scale : 5*S-11/3 = 2/first428Step := by decide +kernel
  rw [scale, ← center214_change]
  change 2*((t - first428Step * center214Delta a t d) -
    (s - first428Step * center214Delta a s d))/first428Step = _
  field_simp
  ring

private theorem eCenters_sum {a d s t : ℚ} (hs : MarginState s) (ht : MarginState t)
    (lt : s < t)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    (t-s)*(5*(first428Lower : ℚ)-4) <
      (threeG t a - threeG s a) + (threeG t d - threeG s d) := by
  have err : 2*(64/2^323)/first428Step < (1/10^32 : ℚ)/3 := by decide +kernel
  have bound := (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left gap
    (by decide : (0 : ℚ) ≤ 2)) (by decide +kernel : 0 ≤ first428Step)).trans_lt err
  rw [eCenters_change] at bound
  linarith only [bound, (margin_spacing hs ht lt).1]

private theorem eCenters_near {a d s t S : ℚ}
    (ha : MarginState a) (hd : MarginState d)
    (ba : |a| ≤ S) (bd : |d| ≤ S) (bs : |s| ≤ S) (bt : |t| ≤ S)
    (big : 100 < S) (lt : s < t)
    (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (sum : (t-s)*(5*S-4) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    ((|a| < 5/2 ∧ MarginState d) ∨ (|d| < 5/2 ∧ MarginState a)) ∧ S-4 < min |s| |t| := by
  have high : 5*S-4 < (S + min |s| |t| + |a|) + (S + min |s| |t| + |d|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    rw [mul_add (t-s)]
    exact sum.trans_le (add_le_add (sec427_neighbor lt bs bt ba) (sec427_neighbor lt bs bt bd))
  have mid : 5/2 < min |s| |t| := by linarith only [high, big, ba, bd]
  have outer : |a| < 5/2 ∨ |d| < 5/2 := by
    obtain ⟨lo, hi⟩ := lt_min_iff.mp mid
    exact small.imp_right fun h => (h.resolve_left lo.not_gt).resolve_left hi.not_gt
  refine ⟨outer.imp (fun l => ⟨l, hd⟩) (fun r => ⟨r, ha⟩), ?_⟩
  rcases outer with l | r
  · linarith only [high, bd, l]
  · linarith only [high, ba, r]

/-- With a small field and a one-sided gap bound the centers have the same strict sign. -/
theorem compactDyadic_E_sign {a d s t : ℚ}
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ (first428Lower : ℚ)) (bd : |d| ≤ (first428Lower : ℚ))
    (bs : |s| ≤ (first428Lower : ℚ)) (bt : |t| ≤ (first428Lower : ℚ))
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    0 < s ∨ t < 0 := by
  let S : ℚ := first428Lower
  have big : 100 < S := by decide +kernel
  have sum := eCenters_sum hs ht lt gap
  obtain ⟨_, near⟩ := eCenters_near ha hd ba bd bs bt big lt small sum
  by_contra! cross
  obtain ⟨lo, hi⟩ := lt_min_iff.mp near
  rw [abs_of_nonpos cross.1] at lo
  rw [abs_of_nonneg cross.2] at hi
  have mid : |(s+t)/2| ≤ 2 := by
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi, (abs_le.mp bs).1, (abs_le.mp bt).2]
  have cap : (2*S + |(s+t)/2|) + (2*S + |(s+t)/2|) ≤ 5*S-4 := by
    linarith only [mid, big]
  have both := mul_le_mul_of_nonneg_left cap (sub_nonneg.mpr lt.le)
  rw [mul_add (t-s)] at both
  exact sum.not_ge ((add_le_add (margin_neighbor lt bs bt ba)
    (margin_neighbor lt bs bt bd)).trans both)

-- Every magnitude above half the numerator limit has denominator one.
private theorem eCenters_deficit {x : ℚ} (hx : MarginState x)
    (large : 10^32/2 < |x|) (box : |x| ≤ (first428Lower : ℚ)) :
    ∃ n : ℕ, |x| = (first428Lower : ℚ) - n := by
  have one : x.den = 1 := by
    by_contra ne
    have pos := x.den_pos
    have den : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
    rw [abs_fraction] at large
    exact large.not_ge (div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le)
      (by positivity) den)
  rw [abs_fraction, one, Nat.cast_one, div_one] at box ⊢
  have le : x.num.natAbs ≤ first428Lower := by exact_mod_cast box
  exact ⟨first428Lower - x.num.natAbs, by rw [Nat.cast_sub le, sub_sub_cancel]⟩

-- The far neighbor loses less than seven units per unit of center motion.
private theorem eCenters_inside {s t x y : ℚ} (hs : MarginState s) (hy : MarginState y)
    (lt : s < t) (near : (first428Lower : ℚ)-4 < s) (top : t ≤ (first428Lower : ℚ))
    (small : |x| < 5/2) (by' : |y| ≤ (first428Lower : ℚ))
    (sum : (t-s)*(5*(first428Lower : ℚ)-4) <
      (threeG t x - threeG s x) + (threeG t y - threeG s y)) :
    y < -(99/100)*(first428Lower : ℚ) ∧ |y| ≤ s := by
  let S : ℚ := first428Lower
  have big : 10^31 < S := by decide +kernel
  have step := sub_pos.mpr lt
  have bs : |s| ≤ S := abs_le.mpr ⟨by linarith only [big, near], lt.le.trans top⟩
  have bt : |t| ≤ S := abs_le.mpr ⟨by linarith only [big, near, lt], top⟩
  have bound := sec427_neighbor lt bs bt (small.le.trans (show 5/2 ≤ S by linarith only [big]))
  have cap : S + min |s| |t| + |x| ≤ 2*S + 3 := by
    linarith only [(min_le_left |s| |t|).trans bs, small]
  have first : 4*(t-s) < S * (S / 10^62) := by
    have size : 16 < S * (S / 10^62) := by decide +kernel
    linarith only [near, top, size]
  have second : 4*(t-s) < S * ((t-s) / 10^29) := by
    linarith only [mul_lt_mul_of_pos_right (show 4*10^29 < S by linarith only [big]) step]
  apply center214_neighbor hs hy lt (by linarith only [big] : 0 < S)
    (by linarith only [near, big]) top by' first second
  linarith only [sum, bound.trans (mul_le_mul_of_nonneg_left cap step.le), step]

private theorem eCenters_branch {s t y : ℚ} (lt : s < t) (inside : |y| ≤ s) :
    threeG t y - threeG s y = (t-s)*(s+t-y) := by
  have sp := (abs_nonneg _).trans inside
  simp only [threeG, abs_of_nonneg sp, abs_of_nonneg (sp.trans lt.le),
    max_eq_left inside, max_eq_left (inside.trans lt.le)]
  ring

private theorem eCenters_rows {s t x y W : ℚ}
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y)
    (bs : |s| ≤ (first428Lower : ℚ)) (bt : |t| ≤ (first428Lower : ℚ))
    (by' : |y| ≤ (first428Lower : ℚ)) (lt : s < t)
    (near : (first428Lower : ℚ)-4 < s) (small : |x| < 5/2)
    (sum : (t-s)*(5*(first428Lower : ℚ)-4) <
      (threeG t x - threeG s x) + (threeG t y - threeG s y))
    (change : W = (t-s)*(5*(first428Lower : ℚ)-11/3) -
      ((threeG t x - threeG s x) + (threeG t y - threeG s y))) :
    let S : ℚ := first428Lower
    (-6 : ℚ) ≤ W ∧ ∃ i k : ℕ, 1 ≤ i ∧ i ≤ 2 ∧ i ≤ k ∧ 2*i+k ≤ 6 ∧
      s = S-i ∧ t = S ∧ y = (k : ℚ)-S := by
  intro S
  obtain ⟨neg, inside⟩ := eCenters_inside hs hy lt near ((le_abs_self t).trans bt) small by' sum
  have large : 10^32/2 < S-4 := by decide +kernel
  have sp : 5/2 < s := by linarith only [near, large]
  have sy : |y| = -y := abs_of_neg (by linarith only [neg, large])
  have ss := abs_of_pos (show 0 < s by linarith only [sp])
  have st := abs_of_pos ((show 0 < s by linarith only [sp]).trans lt)
  obtain ⟨i, si⟩ := eCenters_deficit hs (by rw [ss]; exact large.trans near) bs
  obtain ⟨j, tj⟩ := eCenters_deficit ht (by rw [st]; exact (large.trans near).trans lt) bt
  obtain ⟨k, yk⟩ := eCenters_deficit hy (by
    rw [sy]
    linarith only [neg, (show (10 : ℚ)^32/2 < 99/100*S by decide +kernel)]) by'
  rw [ss] at si
  rw [st] at tj
  rw [sy] at yk inside
  have ji : j < i := by exact_mod_cast (show (j : ℚ) < i by linarith only [si, tj, lt])
  have ik : i ≤ k := by exact_mod_cast (show (i : ℚ) ≤ k by linarith only [si, yk, inside])
  rw [← sy] at inside
  rw [eCenters_branch lt (small.trans sp).le, eCenters_branch lt inside,
    ← mul_add] at sum change
  have coeff := lt_of_mul_lt_mul_left sum (sub_nonneg.mpr lt.le)
  have low := (abs_lt.mp small).1
  have cap : 2*(i+j)+k < 7 := by
    exact_mod_cast (show 2*((i : ℚ)+j)+k < 7 by linarith only [coeff, si, tj, yk, low])
  have zero : j = 0 := by omega
  rw [zero, Nat.cast_zero, sub_zero] at tj
  have value : W = (i : ℚ)*(2*i+k-11/3+x) := by
    rw [change, si, tj, show y = (k : ℚ)-S by linarith only [yk]]
    ring
  refine ⟨?_, i, k, by omega, by omega, ik, by omega, si, tj, by linarith only [yk]⟩
  rw [value]
  have ki : (i : ℚ) ≤ k := by exact_mod_cast ik
  rcases (show i = 1 ∨ i = 2 by omega) with rfl | rfl
  · push_cast at ki ⊢
    linarith only [ki, low]
  · push_cast at ki ⊢
    linarith only [ki, low]

/-- Positive centers leave five possible pairs of integer deficits at the fixed neighbors. -/
theorem compactDyadic_E_centers {a d s t : ℚ}
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ (first428Lower : ℚ)) (bd : |d| ≤ (first428Lower : ℚ))
    (bs : |s| ≤ (first428Lower : ℚ)) (bt : |t| ≤ (first428Lower : ℚ))
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323)
    (pos : 0 < s) :
    let S : ℚ := first428Lower
    let h := H Paper.localFlux first428Step
    (-(6 : ℚ)) ≤ 2*(h (a,t,d) - h (a,s,d))/first428Step ∧
    ∃ i k : ℕ, 1 ≤ i ∧ i ≤ 2 ∧ i ≤ k ∧ 2*i+k ≤ 6 ∧
      s = S-i ∧ t = S ∧
      ((|a| < 5/2 ∧ d = (k : ℚ)-S) ∨ (|d| < 5/2 ∧ a = (k : ℚ)-S)) := by
  intro S h
  have sum := eCenters_sum hs ht lt gap
  have change := eCenters_change a d s t
  obtain ⟨outer, near⟩ := eCenters_near ha hd ba bd bs bt (by decide +kernel) lt small sum
  have high := (lt_min_iff.mp near).1
  rw [abs_of_pos pos] at high
  rcases outer with ⟨l, dy⟩ | ⟨r, ay⟩
  · obtain ⟨floor, i, k, hi, hi', ik, cap, si, top, dk⟩ :=
      eCenters_rows hs ht dy bs bt bd lt high l sum change
    exact ⟨floor, i, k, hi, hi', ik, cap, si, top, .inl ⟨l, dk⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at sum change
    obtain ⟨floor, i, k, hi, hi', ik, cap, si, top, ak⟩ :=
      eCenters_rows hs ht ay bs bt ba lt high r sum change
    exact ⟨floor, i, k, hi, hi', ik, cap, si, top, .inr ⟨r, ak⟩⟩

end NumSpec.Edge
