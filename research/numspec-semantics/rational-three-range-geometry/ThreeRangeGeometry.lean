namespace NumSpec.Edge

/-- Above half the numerator limit, a reduced state is a signed integer. -/
theorem compactDyadic_three_range_int {x : ℚ} (hx : MarginState x)
    (large : 10^32/2 < |x|) : ∃ j : ℤ, x = (j : ℚ) := by
  have one : x.den = 1 := by
    by_contra ne
    have pos := x.den_pos
    have den : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
    rw [abs_fraction] at large
    exact large.not_ge (div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le)
      (by positivity) den)
  exact ⟨x.num, by simpa only [one, Nat.cast_one, div_one] using (Rat.num_div_den x).symm⟩

private theorem threeRangeGeom_drop {a d s t T K : ℚ}
    (htop : T = (first428Lower : ℚ)+K)
    (gap : H Paper.localFlux first428Step (a,t,d) < H Paper.localFlux first428Step (a,s,d)) :
    let W := 2*(H Paper.localFlux first428Step (a,s,d) -
      H Paper.localFlux first428Step (a,t,d))/first428Step
    0 < W ∧ W = (threeG t a - threeG s a) + (threeG t d - threeG s d) -
      (t-s)*(5*T-5*K-11/3) := by
  intro W
  refine ⟨div_pos (mul_pos (by norm_num) (sub_pos.mpr gap)) (by decide +kernel), ?_⟩
  unfold W
  rw [← neg_sub, mul_neg, neg_div, nextThreeCenters_change, htop]
  ring

private theorem threeRangeGeom_near {a d s t T K : ℚ}
    (hk : K = 1027000)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |d| < 5/4)
    (sum : (t-s)*(5*T-5*K-11/3) <
      (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    T-3*K < min |s| |t| := by
  have high : 5*T-5*K-11/3 < (T + min |s| |t| + |a|) + (T + min |s| |t| + |d|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    rw [mul_add (t-s)]
    exact sum.trans_le (add_le_add (sec427_neighbor lt bs bt ba) (sec427_neighbor lt bs bt bd))
  rcases small with l | r
  · linarith only [high, bd, l, hk]
  · linarith only [high, ba, r, hk]

/-- A strict drop with one small neighbor keeps both centers on the same side of zero. -/
theorem compactDyadic_three_range_sign {a d s t T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux first428Step (a,t,d) < H Paper.localFlux first428Step (a,s,d)) :
    0 < s ∨ t < 0 := by
  obtain ⟨positive, eq⟩ := threeRangeGeom_drop htop gap
  rw [eq] at positive
  have sum := sub_pos.mp positive
  have near := threeRangeGeom_near hk ba bd bs bt lt small sum
  by_contra! cross
  obtain ⟨lo, hi⟩ := lt_min_iff.mp near
  rw [abs_of_nonpos cross.1] at lo
  rw [abs_of_nonneg cross.2] at hi
  have mid : |(s+t)/2| ≤ 2*K := by
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi, (abs_le.mp bs).1, (abs_le.mp bt).2, hk]
  have big : 10*K < T := by rw [htop, hk]; decide +kernel
  have cap : (2*T + |(s+t)/2|) + (2*T + |(s+t)/2|) ≤ 5*T-5*K-11/3 := by
    linarith only [mid, big, hk]
  have both := mul_le_mul_of_nonneg_left cap (sub_nonneg.mpr lt.le)
  rw [mul_add (t-s)] at both
  exact sum.not_ge ((add_le_add (margin_neighbor lt bs bt ba)
    (margin_neighbor lt bs bt bd)).trans both)

-- The speed increase misses the full center separation by less than one.
private theorem threeRangeGeom_speed {s t y T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (lt : s < t) (pos : 0 < s) (near : T-3*K < s) (top : t ≤ T) (bound : |y| ≤ T)
    (cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6*K*(t-s)) :
    y < -T+7*K ∧ max s |y| - s < 1 := by
  have step := sub_pos.mpr lt
  simp only [threeG, abs_of_pos pos, abs_of_pos (pos.trans lt)] at cost
  let D := max t |y| - max s |y|
  have dn : 0 ≤ D := sub_nonneg.mpr (max_le_max_right _ lt.le)
  have dh : D ≤ t-s := (max_sub_max_le_max t |y| s |y|).trans
    (max_le le_rfl (by rw [sub_self]; exact step.le))
  have yn : 0 ≤ T+y := by linarith only [(abs_le.mp bound).1]
  have terms : 2*T*(t-s-D) + D*(T+y) < 6*K*(t-s) := by
    have last : max t |y| ≤ T := max_le top bound
    have slack := mul_nonneg dn (sub_nonneg.mpr (lt.le.trans top))
    unfold D at slack ⊢
    linarith only [cost, slack, mul_le_mul_of_nonneg_right last step.le]
  have loss : T*(t-s-D) < 3*K*(t-s) := by linarith only [terms, mul_nonneg dn yn]
  have tp := (pos.trans lt).trans_le top
  have rise : 99/100*(t-s) < D := by
    have big : 300*K < T := by rw [htop, hk]; decide +kernel
    apply lt_of_mul_lt_mul_left _ tp.le
    linarith only [loss, mul_lt_mul_of_pos_right big step]
  have kp : 0 < K := by linarith only [hk]
  have low : y < -T+7*K := by
    apply lt_of_mul_lt_mul_left _ step.le
    linarith only [terms, mul_le_mul_of_nonneg_right rise.le yn,
      mul_nonneg tp.le (sub_nonneg.mpr dh), mul_pos kp step]
  have inside : |y| < t := by
    by_contra! out
    have up : 0 < D := by linarith only [rise, step]
    unfold D at up
    rw [max_eq_right out, max_eq_right (lt.le.trans out), sub_self] at up
    exact lt_irrefl _ up
  refine ⟨low, ?_⟩
  have big : 9*K^2 < T := by rw [htop, hk]; decide +kernel
  have short : t-s < 3*K := by linarith only [top, near]
  have miss : t-s-D < 1 := by
    apply lt_of_mul_lt_mul_left _ tp.le
    linarith only [loss, big, mul_lt_mul_of_pos_left short kp]
  unfold D at miss
  rw [max_eq_left inside.le] at miss
  linarith only [miss]

private theorem threeRangeGeom_inside {s y : ℚ}
    (hs : MarginState s) (hy : MarginState y) (large : 10^32/2 < s)
    (miss : max s |y| - s < 1) : |y| ≤ s := by
  by_contra! out
  rw [max_eq_right out.le] at miss
  obtain ⟨i, si⟩ := compactDyadic_three_range_int hs (large.trans_le (le_abs_self s))
  obtain ⟨j, yj⟩ := compactDyadic_three_range_int hy (large.trans out)
  rw [si, yj, ← Int.cast_abs] at out miss
  have ij : i < |j| := by exact_mod_cast out
  have close : |j| - i < 1 := by exact_mod_cast miss
  omega

-- Once both speeds follow the center the upper bound is a concave quadratic in h.
private theorem threeRangeGeom_bounds {s t W T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (top : t ≤ T) (lt : s < t) (positive : 0 < W)
    (sharp : W < (t-s)*(5*(t-(first428Lower : ℚ))+5-3*(t-s))) :
    (first428Lower : ℚ)-K < s ∧ t-s < 2*K ∧
    W < (t-s)*(5*K+5-3*(t-s)) ∧ W < 3*K^2 := by
  have step := sub_pos.mpr lt
  have coeff := pos_of_mul_pos_right (positive.trans sharp) step.le
  have upper : W < (t-s)*(5*K+5-3*(t-s)) :=
    sharp.trans_le (mul_le_mul_of_nonneg_left (by linarith only [top, htop]) step.le)
  have cap : (5*K+5)^2 < 36*K^2 := by rw [hk]; decide +kernel
  refine ⟨?_, ?_, upper, ?_⟩
  · linarith only [coeff, top, htop, hk]
  · linarith only [coeff, top, htop, hk]
  · linarith only [upper, sq_nonneg (6*(t-s)-(5*K+5)), cap]

private theorem threeRangeGeom_positive {s t x y W T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (hs : MarginState s) (hy : MarginState y)
    (bx : |x| ≤ T) (bound : |y| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |x| < 5/4) (pos : 0 < s) (positive : 0 < W)
    (eq : W = (threeG t x - threeG s x) + (threeG t y - threeG s y) -
      (t-s)*(5*T-5*K-11/3)) :
    (first428Lower : ℚ)-K < s ∧ t-s < 2*K ∧
    W < (t-s)*(5*K+5-3*(t-s)) ∧ W < 3*K^2 ∧ y < -T+7*K ∧ |y| ≤ s := by
  have sum := sub_pos.mp (positive.trans_eq eq)
  have near := (lt_min_iff.mp (threeRangeGeom_near hk bx bound bs bt lt (.inl small) sum)).1
  rw [abs_of_pos pos] at near
  have top := (le_abs_self t).trans bt
  have step := sub_pos.mpr lt
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6*K*(t-s) := by
    have cap : T + min |s| |t| + |x| ≤ 2*T+K-11/3 := by
      linarith only [(min_le_left |s| |t|).trans bs, small, hk]
    have first := (sec427_neighbor lt bs bt bx).trans (mul_le_mul_of_nonneg_left cap step.le)
    linarith only [sum, first]
  obtain ⟨low, miss⟩ := threeRangeGeom_speed hk htop lt pos near top bound cost
  have large : 10^32/2 < T-3*K := by rw [htop, hk]; decide +kernel
  have inside := threeRangeGeom_inside hs hy (large.trans near) miss
  have sx : |x| ≤ s := by linarith only [small, large, near]
  rw [nextThreeCenters_branch lt sx, nextThreeCenters_branch lt inside, ← mul_add,
    ← mul_sub] at eq
  have sharp : W < (t-s)*(5*(t-(first428Lower : ℚ))+5-3*(t-s)) := by
    rw [eq]
    apply mul_lt_mul_of_pos_left _ step
    linarith only [htop, (abs_lt.mp small).1, (abs_le.mp inside).1]
  obtain ⟨high, short, quad, cap⟩ := threeRangeGeom_bounds hk htop top lt positive sharp
  exact ⟨high, short, quad, cap, low, inside⟩

/-- Fixed neighbors force a short positive-center drop near the top of the range. -/
theorem compactDyadic_three_range_centers {a d s t T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux first428Step (a,t,d) < H Paper.localFlux first428Step (a,s,d))
    (pos : 0 < s) :
    let h := t-s
    let W := 2*(H Paper.localFlux first428Step (a,s,d) -
      H Paper.localFlux first428Step (a,t,d))/first428Step
    (first428Lower : ℚ)-K < s ∧ h < 2*K ∧
    W < h*(5*K+5-3*h) ∧ W < 3*K^2 ∧
    ((|a| < 5/4 ∧ d < -T+7*K ∧ |d| ≤ s) ∨
     (|d| < 5/4 ∧ a < -T+7*K ∧ |a| ≤ s)) := by
  intro h W
  obtain ⟨positive, eq⟩ := threeRangeGeom_drop htop gap
  rcases small with l | r
  · obtain ⟨high, short, quad, cap, low, inside⟩ :=
      threeRangeGeom_positive hk htop hs hd ba bd bs bt lt l pos positive eq
    exact ⟨high, short, quad, cap, .inl ⟨l, low, inside⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at eq
    obtain ⟨high, short, quad, cap, low, inside⟩ :=
      threeRangeGeom_positive hk htop hs ha bd ba bs bt lt r pos positive eq
    exact ⟨high, short, quad, cap, .inr ⟨r, low, inside⟩⟩

end NumSpec.Edge
