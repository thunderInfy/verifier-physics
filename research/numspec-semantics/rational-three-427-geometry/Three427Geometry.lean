namespace NumSpec.Edge

-- Charge the full allowance to the gap before estimating either increment.
set_option exponentiation.threshold 323 in
private theorem three427Geom_gap {a d s t T K : ℚ}
    (htop : T = (first428Lower : ℚ)+K)
    (hs : MarginState s) (ht : MarginState t) (lt : s < t)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    let W := 2*(H Paper.localFlux first428Step (a,s,d) -
      H Paper.localFlux first428Step (a,t,d) + 64/2^323)/first428Step
    0 ≤ W ∧ W < (threeG t a - threeG s a) + (threeG t d - threeG s d) -
      (t-s)*(5*T-5*K-4) := by
  intro W
  have err : 2*(64/2^323)/first428Step < (1/10^32 : ℚ)/3 := by decide +kernel
  have nn := sub_nonneg.mpr gap
  rw [sub_eq_add_neg, neg_sub, add_comm] at nn
  refine ⟨div_nonneg (mul_nonneg (by norm_num) nn) (by decide +kernel), ?_⟩
  unfold W
  rw [mul_add, add_div, ← neg_sub, mul_neg, neg_div, nextThreeCenters_change, htop]
  linarith only [err, (margin_spacing hs ht lt).1]

private theorem three427Geom_near {a d s t T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (sum : (t-s)*(5*T-5*K-4) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    (|a| < 5/2 ∨ |d| < 5/2) ∧ T-3*K < min |s| |t| := by
  have high : 5*T-5*K-4 < (T + min |s| |t| + |a|) + (T + min |s| |t| + |d|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    rw [mul_add (t-s)]
    exact sum.trans_le (add_le_add (sec427_neighbor lt bs bt ba) (sec427_neighbor lt bs bt bd))
  have big : 10*K < T := by rw [htop, hk]; decide +kernel
  have mid : 5/2 < min |s| |t| := by linarith only [high, big, ba, bd, hk]
  obtain ⟨lo, hi⟩ := lt_min_iff.mp mid
  have outer := small.imp_right fun h => (h.resolve_left lo.not_gt).resolve_left hi.not_gt
  refine ⟨outer, ?_⟩
  rcases outer with l | r
  · linarith only [high, bd, l, hk]
  · linarith only [high, ba, r, hk]

/-- A one-sided gap bound rules out crossing or touching zero. -/
theorem compactDyadic_three427_sign {a d s t T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    0 < s ∨ t < 0 := by
  obtain ⟨nn, upper⟩ := three427Geom_gap htop hs ht lt gap
  have sum := sub_pos.mp (nn.trans_lt upper)
  have near := (three427Geom_near hk htop ba bd bs bt lt small sum).2
  by_contra! cross
  obtain ⟨lo, hi⟩ := lt_min_iff.mp near
  rw [abs_of_nonpos cross.1] at lo
  rw [abs_of_nonneg cross.2] at hi
  have mid : |(s+t)/2| ≤ 2*K := by
    apply abs_le.mpr
    constructor <;> linarith only [lo, hi, (abs_le.mp bs).1, (abs_le.mp bt).2, hk]
  have big : 10*K < T := by rw [htop, hk]; decide +kernel
  have cap : (2*T + |(s+t)/2|) + (2*T + |(s+t)/2|) ≤ 5*T-5*K-4 := by
    linarith only [mid, big, hk]
  have both := mul_le_mul_of_nonneg_left cap (sub_nonneg.mpr lt.le)
  rw [mul_add (t-s)] at both
  exact sum.not_ge ((add_le_add (margin_neighbor lt bs bt ba)
    (margin_neighbor lt bs bt bd)).trans both)

-- The loss controls both the location of y and the missed speed increase.
private theorem three427Geom_speed {s t y T K : ℚ}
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
  have terms : 2*T*(t-s-D) + D*(T+y) < 6*K*(t-s) := by
    have last : max t |y| ≤ T := max_le top bound
    have slack := mul_nonneg dn (sub_nonneg.mpr (lt.le.trans top))
    unfold D at slack ⊢
    linarith only [cost, slack, mul_le_mul_of_nonneg_right last step.le]
  have kp : 0 < K := by linarith only [hk]
  obtain ⟨yl, yu⟩ := abs_le.mp bound
  constructor
  · apply lt_of_mul_lt_mul_left _ step.le
    linarith only [terms, mul_nonneg (sub_nonneg.mpr dh) (sub_nonneg.mpr yu), mul_pos kp step]
  have loss : T*(t-s-D) < 3*K*(t-s) := by
    linarith only [terms, mul_nonneg dn (show 0 ≤ T+y by linarith only [yl])]
  have big : 9*K^2 < T := by rw [htop, hk]; decide +kernel
  have inside : |y| < t := by
    by_contra! out
    unfold D at loss
    rw [max_eq_right out, max_eq_right (lt.le.trans out), sub_self, sub_zero] at loss
    have far : 3*K < T := by rw [htop, hk]; decide +kernel
    exact loss.not_ge (mul_le_mul_of_nonneg_right far.le step.le)
  have miss : t-s-D < 1 := by
    apply lt_of_mul_lt_mul_left _ ((pos.trans lt).trans_le top).le
    have short : t-s < 3*K := by linarith only [near, top]
    linarith only [loss, big, mul_lt_mul_of_pos_left short kp]
  unfold D at miss
  rw [max_eq_left inside.le] at miss
  linarith only [miss]

private theorem three427Geom_int {x : ℚ} (hx : MarginState x)
    (large : 10^32/2 < |x|) : ∃ j : ℤ, x = (j : ℚ) := by
  have one : x.den = 1 := by
    by_contra ne
    have pos := x.den_pos
    have den : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
    rw [abs_fraction] at large
    exact large.not_ge (div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le)
      (by positivity) den)
  exact ⟨x.num, by simpa only [one, Nat.cast_one, div_one] using (Rat.num_div_den x).symm⟩

private theorem three427Geom_inside {s y : ℚ}
    (hs : MarginState s) (hy : MarginState y) (large : 10^32/2 < s)
    (miss : max s |y| - s < 1) : |y| ≤ s := by
  by_contra! out
  rw [max_eq_right out.le] at miss
  obtain ⟨i, si⟩ := three427Geom_int hs (large.trans_le (le_abs_self s))
  obtain ⟨j, yj⟩ := three427Geom_int hy (large.trans out)
  rw [si, yj, ← Int.cast_abs] at out miss
  have ij : i < |j| := by exact_mod_cast out
  have close : |j| - i < 1 := by exact_mod_cast miss
  omega

private theorem three427Geom_pos {s t x y W T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (hs : MarginState s) (hy : MarginState y)
    (bx : |x| ≤ T) (bound : |y| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |x| < 5/2) (pos : 0 < s) (near : T-3*K < s) (nn : 0 ≤ W)
    (upper : W < (threeG t x - threeG s x) + (threeG t y - threeG s y) -
      (t-s)*(5*T-5*K-4)) :
    (first428Lower : ℚ)-K < s ∧ W < 3*K^2 ∧ y < -T+7*K ∧ |y| ≤ s := by
  have top := (le_abs_self t).trans bt
  have step := sub_pos.mpr lt
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6*K*(t-s) := by
    have cap : T + min |s| |t| + |x| ≤ 2*T+K-4 := by
      linarith only [(min_le_left |s| |t|).trans bs, small, hk]
    have first := (sec427_neighbor lt bs bt bx).trans (mul_le_mul_of_nonneg_left cap step.le)
    linarith only [nn.trans_lt upper, first]
  obtain ⟨low, miss⟩ := three427Geom_speed hk htop lt pos near top bound cost
  have large : 10^32/2 < T-3*K := by rw [htop, hk]; decide +kernel
  have inside := three427Geom_inside hs hy (large.trans near) miss
  have sx : |x| ≤ s := by linarith only [small, large, near]
  rw [nextThreeCenters_branch lt sx, nextThreeCenters_branch lt inside, ← mul_add,
    ← mul_sub] at upper
  have sharp : W < (t-s)*(5*(t-(first428Lower : ℚ))+7-3*(t-s)) := by
    refine upper.trans (mul_lt_mul_of_pos_left ?_ step)
    linarith only [htop, (abs_lt.mp small).1, (abs_le.mp inside).1]
  refine ⟨?_, ?_, low, inside⟩
  · have coeff := pos_of_mul_pos_right (nn.trans_lt sharp) step.le
    linarith only [coeff, top, htop, hk]
  · have quad : W < (t-s)*(5*K+7-3*(t-s)) :=
      sharp.trans_le (mul_le_mul_of_nonneg_left (by linarith only [top, htop]) step.le)
    have cap : (5*K+7)^2 < 36*K^2 := by rw [hk]; decide +kernel
    linarith only [quad, sq_nonneg (6*(t-s)-(5*K+7)), cap]

/-- Positive centers force one small field and one negative field within the lower speed. -/
theorem compactDyadic_three427_centers {a d s t T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323)
    (pos : 0 < s) :
    let W := 2*(H Paper.localFlux first428Step (a,s,d) -
      H Paper.localFlux first428Step (a,t,d) + 64/2^323)/first428Step
    (first428Lower : ℚ)-K < s ∧ W < 3*K^2 ∧
    ((|a| < 5/2 ∧ d < -T+7*K ∧ |d| ≤ s) ∨
     (|d| < 5/2 ∧ a < -T+7*K ∧ |a| ≤ s)) := by
  intro W
  obtain ⟨nn, upper⟩ := three427Geom_gap htop hs ht lt gap
  obtain ⟨outer, near⟩ := three427Geom_near hk htop ba bd bs bt lt small (sub_pos.mp (nn.trans_lt upper))
  have close := (lt_min_iff.mp near).1
  rw [abs_of_pos pos] at close
  rcases outer with l | r
  · obtain ⟨high, cap, low, inside⟩ :=
      three427Geom_pos hk htop hs hd ba bd bs bt lt l pos close nn upper
    exact ⟨high, cap, .inl ⟨l, low, inside⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at upper
    obtain ⟨high, cap, low, inside⟩ :=
      three427Geom_pos hk htop hs ha bd ba bs bt lt r pos close nn upper
    exact ⟨high, cap, .inr ⟨r, low, inside⟩⟩

end NumSpec.Edge
