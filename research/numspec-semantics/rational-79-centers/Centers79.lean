namespace NumSpec.Edge

private theorem centers79_limits {r T : ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2)) :
    0 < r ∧ 28*10^30 < T ∧ 5*T - 2/r + 2*10^32/(r*2^299) < 21/10 ∧
      ∃ n : ℤ, T*2 = (n : ℚ) := by
  rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact ⟨by decide +kernel, by decide +kernel, by decide +kernel,
      74175669407640394693292804703145, by decide +kernel⟩
  · exact ⟨by decide +kernel, by decide +kernel, by decide +kernel,
      57692187317053640317005514769113, by decide +kernel⟩

private theorem centers79_change {r : ℚ} (hr : 0 < r) (a d s t : ℚ) :
    2*(H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d))/r =
      (t-s)*(2/r) - ((threeG t a - threeG s a) + (threeG t d - threeG s d)) := by
  rw [← center214_change]
  change 2*((t-r*center214Delta a t d) - (s-r*center214Delta a s d))/r = _
  field_simp
  ring

-- The one-sided bound gives a strict lower bound on the sum of increments.
private theorem centers79_localize {r T a d s t : ℚ} (hr : 0 < r)
    (large : 28*10^30 < T) (budget : 5*T - 2/r + 2*10^32/(r*2^299) < 21/10)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    (t-s)*(5*T-21/10) < (threeG t a - threeG s a) + (threeG t d - threeG s d) ∧
      (|a| < 5/4 ∨ |d| < 5/4) ∧ T-2 < min |s| |t| := by
  have h := sub_pos.mpr lt
  have err := mul_lt_mul_of_pos_right (margin_spacing hs ht lt).1
    (show 0 < 2*10^32/(r*2^299) by positivity)
  have bound := div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_left gap (show (0 : ℚ) ≤ 2 by norm_num)) hr.le
  rw [centers79_change hr] at bound
  have cancel : (1/10^32)*(2*10^32/(r*2^299)) = 2*(1/2^299)/r := by
    generalize (2 : ℚ)^299 = q
    ring
  rw [cancel] at err
  generalize (2 : ℚ)^299 = q at err bound budget
  have lower : (t-s)*(5*T-21/10) <
      (threeG t a - threeG s a) + (threeG t d - threeG s d) := by
    linarith only [bound, err, mul_lt_mul_of_pos_left budget h]
  have total : 5*T-21/10 < 2*T + 2*min |s| |t| + |a| + |d| := by
    apply lt_of_mul_lt_mul_left _ h.le
    linarith only [lower, sec427_neighbor lt bs bt ba, sec427_neighbor lt bs bt bd]
  have outer : |a| < 5/4 ∨ |d| < 5/4 := by
    rcases small with ha | hs' | ht' | hd
    · exact Or.inl ha
    · linarith only [total, ba, bd, (min_le_left |s| |t|).trans_lt hs', large]
    · linarith only [total, ba, bd, (min_le_right |s| |t|).trans_lt ht', large]
    · exact Or.inr hd
  refine ⟨lower, outer, ?_⟩
  rcases outer with ha | hd
  · linarith only [total, ha, bd]
  · linarith only [total, hd, ba]

/-- A fixed-neighbor gap this small excludes a center interval meeting zero. -/
theorem compactDyadic_79_sign {r T a d s t : ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    0 < s ∨ t < 0 := by
  obtain ⟨hr, large, budget, _⟩ := centers79_limits step
  obtain ⟨lower, _, near⟩ := centers79_localize hr large budget hs ht ba bd bs bt lt small gap
  by_contra! cross
  have mid : |(s+t)/2| ≤ 1 := by
    rw [abs_of_nonpos cross.1, abs_of_nonneg cross.2, lt_min_iff] at near
    exact abs_le.mpr ⟨by linarith only [near.2, (abs_le.mp bs).1],
      by linarith only [near.1, (abs_le.mp bt).2]⟩
  have high : 5*T-21/10 < 2*(2*T + |(s+t)/2|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    linarith only [lower, margin_neighbor lt bs bt ba, margin_neighbor lt bs bt bd]
  linarith only [high, mid, large]

-- Measure the distance from the cap in half units.
private theorem centers79_grid {T z : ℚ} (top : ∃ n : ℤ, T*2 = (n : ℚ))
    (hz : MarginState z) (big : 10^32/4 < |z|) (box : |z| ≤ T) :
    ∃ k : ℕ, |z| = T - (k : ℚ)/2 := by
  have size : z.den < 2^(1+1) := by
    by_contra! den
    apply big.not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hz.1.le) (by positivity)
      (by exact_mod_cast (show 4 ≤ z.den from den))
  obtain ⟨n, hn⟩ := top
  obtain ⟨i, hi⟩ := margin_grid (compactExact_dvd (j := 1) hz.2.2 size)
  norm_num at hi
  have eq : |z| * 2 = ((|i| : ℤ) : ℚ) := by
    rw [Int.cast_abs, ← hi, abs_mul, abs_of_pos (show (0 : ℚ) < 2 by norm_num)]
  have le : |i| ≤ n := by
    have h : ((|i| : ℤ) : ℚ) ≤ (n : ℚ) := by linarith only [box, hn, eq]
    exact_mod_cast h
  refine ⟨(n-|i|).toNat, ?_⟩
  rw [← Int.cast_natCast, Int.toNat_of_nonneg (sub_nonneg.mpr le), Int.cast_sub]
  linarith only [eq, hn]

private theorem centers79_increment {s t z : ℚ} (lt : s < t) (inside : |z| ≤ s) :
    threeG t z - threeG s z = (t-s)*(s+t-z) := by
  have sp := (abs_nonneg _).trans inside
  simp only [threeG, abs_of_nonneg sp, abs_of_nonneg (sp.trans lt.le),
    max_eq_left inside, max_eq_left (inside.trans lt.le)]
  ring

-- Once both speeds follow the center, the integer deficit leaves five rows.
private theorem centers79_rows {r T x y s t : ℚ}
    (cap : 5*T - 2/r ≤ 21/10) (small : |x| < 5/4)
    (lt : s < t) (inside : -y ≤ s) (high : 5*T-21/10 < 2*(s+t)-x-y)
    {m u j : ℕ} (sm : s = T-(m : ℚ)/2) (tu : t = T-(u : ℚ)/2)
    (yj : y = (j : ℚ)/2-T) :
    -(19 : ℚ)/20 ≤ (t-s)*(2/r - (2*(s+t)-x-y)) ∧
      ((m = 1 ∧ 1 ≤ j ∧ j ≤ 4) ∨ (m = 2 ∧ j = 2)) ∧ t = T := by
  have lo := (abs_lt.mp small).1
  have um : u < m := by
    exact_mod_cast (show (u : ℚ) < m by linarith only [lt, sm, tu])
  have mj : m ≤ j := by
    exact_mod_cast (show (m : ℚ) ≤ j by linarith only [inside, sm, yj])
  have deficit : 2*(m+u)+j < 7 := by
    exact_mod_cast (show 2*((m : ℚ)+u)+j < 7 by linarith only [high, lo, sm, tu, yj])
  have top : t = T := by rw [tu, show u = 0 by omega, Nat.cast_zero, zero_div, sub_zero]
  refine ⟨?_, by omega, top⟩
  rw [top, sm, yj]
  rcases (show m = 1 ∨ m = 2 by omega) with one | two
  · have low : (1 : ℚ) ≤ j := by exact_mod_cast (show 1 ≤ j by omega)
    rw [one, Nat.cast_one]
    linarith only [low, cap, lo]
  · have low : (2 : ℚ) ≤ j := by exact_mod_cast (show 2 ≤ j by omega)
    rw [two, Nat.cast_ofNat]
    linarith only [low, cap, lo]

private theorem centers79_positive {r T x y s t : ℚ}
    (large : 28*10^30 < T) (cap : 5*T - 2/r ≤ 21/10) (top : ∃ n : ℤ, T*2 = (n : ℚ))
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y)
    (bs : |s| ≤ T) (bt : |t| ≤ T) (by' : |y| ≤ T)
    (lt : s < t) (pos : 0 < s) (near : T-2 < min |s| |t|) (small : |x| < 5/4)
    (lower : (t-s)*(5*T-21/10) < (threeG t x - threeG s x) + (threeG t y - threeG s y)) :
    -(19 : ℚ)/20 ≤ (t-s)*(2/r) - ((threeG t x - threeG s x) + (threeG t y - threeG s y)) ∧
    ∃ m j : ℕ, 1 ≤ m ∧ m ≤ 2 ∧ m ≤ j ∧ j ≤ 4 ∧
      s = T-(m : ℚ)/2 ∧ t = T ∧ y = (j : ℚ)/2-T := by
  have h := sub_pos.mpr lt
  have tm := (abs_le.mp bt).2
  have close := near.trans_le (min_le_left _ _)
  rw [abs_of_pos pos] at close
  have high : 99/100*T < s := by linarith only [large, close]
  have big : 10^32/4 < 99/100*T := by linarith only [large]
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) ≤ 2*(2*(t-s)) := by
    have bx : |x| ≤ T := by linarith only [small, large]
    have upper : T + min |s| |t| + |x| ≤ 2*T+5/4 := by
      linarith only [small, (min_le_left |s| |t|).trans bs]
    linarith only [lower, h, (sec427_neighbor lt bs bt bx).trans
      (mul_le_mul_of_nonneg_left upper h.le)]
  have first : 2*(t-s) < T*(T/10^62) := by
    have sq := sq_nonneg (T-28*10^30)
    linarith only [sq, large, tm, close]
  have second : 2*(t-s) < T*((t-s)/10^29) := by
    linarith only [mul_lt_mul_of_pos_right large h, h]
  obtain ⟨low, inside⟩ := center214_neighbor hs hy lt (by linarith only [large]) high
    tm by' first second cost
  have neg : y < 0 := by linarith only [large, low]
  have ix : |x| ≤ s := by linarith only [small, big, high]
  rw [centers79_increment lt ix, centers79_increment lt inside, ← mul_add,
    show s+t-x+(s+t-y) = 2*(s+t)-x-y by ring] at lower ⊢
  rw [← mul_sub]
  rw [abs_of_neg neg] at inside
  obtain ⟨m, sm⟩ := centers79_grid top hs ((big.trans high).trans_le (le_abs_self s)) bs
  obtain ⟨u, tu⟩ := centers79_grid top ht (((big.trans high).trans lt).trans_le (le_abs_self t)) bt
  obtain ⟨j, yj⟩ := centers79_grid top hy
    (by rw [abs_of_neg neg]; linarith only [big, low]) by'
  rw [abs_of_pos pos] at sm
  rw [abs_of_pos (pos.trans lt)] at tu
  rw [abs_of_neg neg] at yj
  have eq : y = (j : ℚ)/2-T := by linarith only [yj]
  obtain ⟨bound, rows, atTop⟩ := centers79_rows cap small lt inside
    (lt_of_mul_lt_mul_left lower h.le) sm tu eq
  exact ⟨bound, m, j, by omega, by omega, by omega, by omega, sm, atTop, eq⟩

/-- Positive centers with fixed neighbors at either transition lie on the half grid. -/
theorem compactDyadic_79_centers {r T a d s t : ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299)
    (pos : 0 < s) :
    let h := H Paper.localFlux r;
    -(19 : ℚ)/20 ≤ 2*(h (a,t,d) - h (a,s,d))/r ∧
    ∃ m j : ℕ, 1 ≤ m ∧ m ≤ 2 ∧ m ≤ j ∧ j ≤ 4 ∧
      s = T-(m : ℚ)/2 ∧ t = T ∧
      ((|a| < 5/4 ∧ d = (j : ℚ)/2-T) ∨ (|d| < 5/4 ∧ a = (j : ℚ)/2-T)) := by
  obtain ⟨hr, large, budget, top⟩ := centers79_limits step
  have cap : 5*T - 2/r ≤ 21/10 := by
    exact le_trans (le_add_of_nonneg_right (by positivity)) budget.le
  obtain ⟨lower, outer, near⟩ := centers79_localize hr large budget hs ht ba bd bs bt lt small gap
  dsimp only
  rw [centers79_change hr]
  rcases outer with left | right
  · obtain ⟨bound, m, j, one, two, mj, four, sm, eq, dj⟩ :=
      centers79_positive large cap top hs ht hd bs bt bd lt pos near left lower
    exact ⟨bound, m, j, one, two, mj, four, sm, eq, Or.inl ⟨left, dj⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at lower ⊢
    obtain ⟨bound, m, j, one, two, mj, four, sm, eq, aj⟩ :=
      centers79_positive large cap top hs ht ha bs bt ba lt pos near right lower
    exact ⟨bound, m, j, one, two, mj, four, sm, eq, Or.inr ⟨right, aj⟩⟩

end NumSpec.Edge
