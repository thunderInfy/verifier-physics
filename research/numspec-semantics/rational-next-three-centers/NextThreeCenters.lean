namespace NumSpec.Edge

-- Keep the gap signed throughout. The two endpoints share both neighbors.
private theorem nextThreeCenters_change (a d s t : ℚ) :
    let T := (first428Lower : ℚ)+1
    let h := H Paper.localFlux first428Step
    2*(h (a,t,d) - h (a,s,d))/first428Step =
      (t-s)*(5*T-26/3) - ((threeG t a - threeG s a) + (threeG t d - threeG s d)) := by
  intro T h
  have step : 0 < first428Step := by decide +kernel
  have scale : 5*T-26/3 = 2/first428Step := by decide +kernel
  rw [scale, ← center214_change]
  change 2*((t - first428Step * center214Delta a t d) -
    (s - first428Step * center214Delta a s d))/first428Step = _
  field_simp
  ring

private theorem nextThreeCenters_sum {a d s t : ℚ} (hs : MarginState s) (ht : MarginState t)
    (lt : s < t)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    (t-s)*(5*((first428Lower : ℚ)+1)-9) <
      (threeG t a - threeG s a) + (threeG t d - threeG s d) := by
  have err : 2*(64/2^323)/first428Step < (1/10^32 : ℚ)/3 := by decide +kernel
  have bound := (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left gap
    (by decide : (0 : ℚ) ≤ 2)) (by decide +kernel : 0 ≤ first428Step)).trans_lt err
  rw [nextThreeCenters_change] at bound
  linarith only [bound, (margin_spacing hs ht lt).1]

private theorem nextThreeCenters_near {a d s t T : ℚ}
    (ha : MarginState a) (hd : MarginState d)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (big : 100 < T) (lt : s < t)
    (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (sum : (t-s)*(5*T-9) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    ((|a| < 5/2 ∧ MarginState d) ∨ (|d| < 5/2 ∧ MarginState a)) ∧ T-6 < min |s| |t| := by
  have high : 5*T-9 < (T + min |s| |t| + |a|) + (T + min |s| |t| + |d|) := by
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
theorem compactDyadic_next_three_sign {a d s t : ℚ}
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ (first428Lower : ℚ)+1) (bd : |d| ≤ (first428Lower : ℚ)+1)
    (bs : |s| ≤ (first428Lower : ℚ)+1) (bt : |t| ≤ (first428Lower : ℚ)+1)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    0 < s ∨ t < 0 := by
  let T := (first428Lower : ℚ)+1
  have big : 100 < T := by decide +kernel
  have sum := nextThreeCenters_sum hs ht lt gap
  obtain ⟨_, near⟩ := nextThreeCenters_near ha hd ba bd bs bt big lt small sum
  by_contra! cross
  obtain ⟨lo, hi⟩ := lt_min_iff.mp near
  rw [abs_of_nonpos cross.1] at lo
  rw [abs_of_nonneg cross.2] at hi
  have mid : |(s+t)/2| ≤ 3 := by
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi, (abs_le.mp bs).1, (abs_le.mp bt).2]
  have cap : (2*T + |(s+t)/2|) + (2*T + |(s+t)/2|) ≤ 5*T-9 := by
    linarith only [mid, big]
  have both := mul_le_mul_of_nonneg_left cap (sub_nonneg.mpr lt.le)
  rw [mul_add (t-s)] at both
  exact sum.not_ge ((add_le_add (margin_neighbor lt bs bt ba)
    (margin_neighbor lt bs bt bd)).trans both)

-- Every magnitude above half the numerator limit has denominator one.
private theorem nextThreeCenters_deficit {x : ℚ} (hx : MarginState x)
    (large : 10^32/2 < |x|) (box : |x| ≤ (first428Lower : ℚ)+1) :
    ∃ n : ℕ, |x| = ((first428Lower : ℚ)+1) - n := by
  have one : x.den = 1 := by
    by_contra ne
    have pos := x.den_pos
    have den : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
    rw [abs_fraction] at large
    exact large.not_ge (div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le)
      (by positivity) den)
  rw [abs_fraction, one, Nat.cast_one, div_one] at box ⊢
  have le : x.num.natAbs ≤ first428Lower + 1 := by exact_mod_cast box
  exact ⟨first428Lower + 1 - x.num.natAbs, by rw [Nat.cast_sub le, Nat.cast_add, Nat.cast_one,
    sub_sub_cancel]⟩

-- The far neighbor loses less than 12 times the center difference.
private theorem nextThreeCenters_inside {s t x y : ℚ} (hs : MarginState s) (hy : MarginState y)
    (lt : s < t) (near : ((first428Lower : ℚ)+1)-6 < s) (top : t ≤ (first428Lower : ℚ)+1)
    (small : |x| < 5/2) (by' : |y| ≤ (first428Lower : ℚ)+1)
    (sum : (t-s)*(5*((first428Lower : ℚ)+1)-9) <
      (threeG t x - threeG s x) + (threeG t y - threeG s y)) :
    y < -(99/100)*((first428Lower : ℚ)+1) ∧ |y| ≤ s := by
  let T := (first428Lower : ℚ)+1
  change T-6 < s at near
  change t ≤ T at top
  change |y| ≤ T at by'
  change (t-s)*(5*T-9) < _ at sum
  have big : 10^31 < T := by decide +kernel
  have step := sub_pos.mpr lt
  have bs : |s| ≤ T := abs_le.mpr ⟨by linarith only [big, near], lt.le.trans top⟩
  have bt : |t| ≤ T := abs_le.mpr ⟨by linarith only [big, near, lt], top⟩
  have bound := sec427_neighbor lt bs bt (small.le.trans (show 5/2 ≤ T by linarith only [big]))
  have cap : T + min |s| |t| + |x| ≤ 2*T + 3 := by
    linarith only [(min_le_left |s| |t|).trans bs, small]
  have first : 6*(t-s) < T * (T / 10^62) := by
    have size : 36 < T * (T / 10^62) := by decide +kernel
    linarith only [near, top, size]
  have second : 6*(t-s) < T * ((t-s) / 10^29) := by
    linarith only [mul_lt_mul_of_pos_right (show 6*10^29 < T by linarith only [big]) step]
  apply center214_neighbor hs hy lt (by linarith only [big] : 0 < T)
    (by linarith only [near, big]) top by' first second
  linarith only [sum, bound.trans (mul_le_mul_of_nonneg_left cap step.le), step]

private theorem nextThreeCenters_branch {s t y : ℚ} (lt : s < t) (inside : |y| ≤ s) :
    threeG t y - threeG s y = (t-s)*(s+t-y) := by
  have sp := (abs_nonneg _).trans inside
  simp only [threeG, abs_of_nonneg sp, abs_of_nonneg (sp.trans lt.le),
    max_eq_left inside, max_eq_left (inside.trans lt.le)]
  ring

-- For each center separation the coefficient is smallest at u = 0 and j = i.
private theorem nextThreeCenters_floor {i u j : ℕ} {x : ℚ}
    (ui : u < i) (ij : i ≤ j) (cap : 2*(i+u)+j ≤ 11) (low : -(5/2) < x) :
    (-(31 : ℚ)/3) ≤ ((i : ℚ)-u)*(2*(i+u)+j+x-26/3) := by
  have bound : 3*((i : ℚ)-u) ≤ 2*(i+u)+j := by
    linarith only [show (i : ℚ) ≤ j by exact_mod_cast ij, Nat.cast_nonneg (α := ℚ) u]
  have steps : (i : ℚ)-u = 1 ∨ (i : ℚ)-u = 2 ∨ (i : ℚ)-u = 3 := by
    rw [← Nat.cast_sub ui.le]
    exact_mod_cast (show i-u = 1 ∨ i-u = 2 ∨ i-u = 3 by omega)
  rcases steps with h | h | h <;> rw [h] at bound ⊢ <;> linarith only [bound, low]

private theorem nextThreeCenters_rows {s t x y W : ℚ}
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y)
    (bs : |s| ≤ (first428Lower : ℚ)+1) (bt : |t| ≤ (first428Lower : ℚ)+1)
    (by' : |y| ≤ (first428Lower : ℚ)+1) (lt : s < t)
    (near : ((first428Lower : ℚ)+1)-6 < s) (small : |x| < 5/2)
    (sum : (t-s)*(5*((first428Lower : ℚ)+1)-9) <
      (threeG t x - threeG s x) + (threeG t y - threeG s y))
    (change : W = (t-s)*(5*((first428Lower : ℚ)+1)-26/3) -
      ((threeG t x - threeG s x) + (threeG t y - threeG s y))) :
    let T := (first428Lower : ℚ)+1
    (-(31 : ℚ)/3) ≤ W ∧ ∃ i u j : ℕ, u < i ∧ i ≤ j ∧ 2*(i+u)+j ≤ 11 ∧
      s = T-i ∧ t = T-u ∧ y = (j : ℚ)-T := by
  intro T
  obtain ⟨neg, inside⟩ := nextThreeCenters_inside hs hy lt near ((le_abs_self t).trans bt) small by' sum
  change T-6 < s at near
  change y < -(99/100)*T at neg
  change (t-s)*(5*T-9) < _ at sum
  change W = (t-s)*(5*T-26/3) - _ at change
  have large : 10^32/2 < T-6 := by decide +kernel
  have sp : 5/2 < s := by linarith only [near, large]
  have sy : |y| = -y := abs_of_neg (by linarith only [neg, large])
  have ss := abs_of_pos (show 0 < s by linarith only [sp])
  have st := abs_of_pos ((show 0 < s by linarith only [sp]).trans lt)
  obtain ⟨i, si⟩ := nextThreeCenters_deficit hs (by rw [ss]; exact large.trans near) bs
  obtain ⟨u, tu⟩ := nextThreeCenters_deficit ht (by rw [st]; exact (large.trans near).trans lt) bt
  obtain ⟨j, yj⟩ := nextThreeCenters_deficit hy (by
    rw [sy]
    linarith only [neg, (show (10 : ℚ)^32/2 < 99/100*T by decide +kernel)]) by'
  change |s| = T-i at si
  change |t| = T-u at tu
  change |y| = T-j at yj
  rw [ss] at si
  rw [st] at tu
  rw [sy] at yj inside
  have ui : u < i := by exact_mod_cast (show (u : ℚ) < i by linarith only [si, tu, lt])
  have ij : i ≤ j := by exact_mod_cast (show (i : ℚ) ≤ j by linarith only [si, yj, inside])
  rw [← sy] at inside
  rw [nextThreeCenters_branch lt (small.trans sp).le, nextThreeCenters_branch lt inside,
    ← mul_add] at sum change
  have coeff := lt_of_mul_lt_mul_left sum (sub_nonneg.mpr lt.le)
  have low := (abs_lt.mp small).1
  have cap : 2*(i+u)+j < 12 := by
    exact_mod_cast (show 2*((i : ℚ)+u)+j < 12 by linarith only [coeff, si, tu, yj, low])
  have eq : y = (j : ℚ)-T := by linarith only [yj]
  refine ⟨?_, i, u, j, ui, ij, by omega, si, tu, eq⟩
  have value : W = ((i : ℚ)-u)*(2*(i+u)+j+x-26/3) := by
    rw [change, si, tu, eq]
    ring
  rw [value]
  exact nextThreeCenters_floor ui ij (by omega) low

/-- Positive centers leave 23 possible triples of integer deficits. -/
theorem compactDyadic_next_three_centers {a d s t : ℚ}
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ (first428Lower : ℚ)+1) (bd : |d| ≤ (first428Lower : ℚ)+1)
    (bs : |s| ≤ (first428Lower : ℚ)+1) (bt : |t| ≤ (first428Lower : ℚ)+1)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323)
    (pos : 0 < s) :
    let T := (first428Lower : ℚ)+1
    let h := H Paper.localFlux first428Step
    (-(31 : ℚ)/3) ≤ 2*(h (a,t,d) - h (a,s,d))/first428Step ∧
    ∃ i u j : ℕ, u < i ∧ i ≤ j ∧ 2*(i+u)+j ≤ 11 ∧
      s = T-i ∧ t = T-u ∧
      ((|a| < 5/2 ∧ d = (j : ℚ)-T) ∨ (|d| < 5/2 ∧ a = (j : ℚ)-T)) := by
  intro T h
  have sum := nextThreeCenters_sum hs ht lt gap
  have change := nextThreeCenters_change a d s t
  obtain ⟨outer, near⟩ := nextThreeCenters_near ha hd ba bd bs bt (by decide +kernel) lt small sum
  have high := (lt_min_iff.mp near).1
  rw [abs_of_pos pos] at high
  rcases outer with ⟨l, dy⟩ | ⟨r, ay⟩
  · obtain ⟨floor, i, u, j, ui, ij, cap, si, tu, dj⟩ :=
      nextThreeCenters_rows hs ht dy bs bt bd lt high l sum change
    exact ⟨floor, i, u, j, ui, ij, cap, si, tu, .inl ⟨l, dj⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at sum change
    obtain ⟨floor, i, u, j, ui, ij, cap, si, tu, aj⟩ :=
      nextThreeCenters_rows hs ht ay bs bt ba lt high r sum change
    exact ⟨floor, i, u, j, ui, ij, cap, si, tu, .inr ⟨r, aj⟩⟩

end NumSpec.Edge
