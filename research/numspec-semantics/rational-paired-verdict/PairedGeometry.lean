namespace NumSpec.Edge

private theorem pairedGeom_near {a d s t T K : ℚ} (hk : 7 ≤ K) (big : 10*K < T)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (sum : (t-s)*(5*T-5*K-4) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    (|a| < 5/2 ∨ |d| < 5/2) ∧ T-3*K < min |s| |t| := by
  have high : 3*T-5*K-4 < 2*min |s| |t| + |a| + |d| := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    linarith only [sum, sec427_neighbor lt bs bt ba, sec427_neighbor lt bs bt bd]
  have mid : 5/2 < min |s| |t| := by linarith only [high, big, ba, bd, hk]
  obtain ⟨lo, hi⟩ := lt_min_iff.mp mid
  have outer := small.imp_right fun h => (h.resolve_left lo.not_gt).resolve_left hi.not_gt
  refine ⟨outer, ?_⟩
  rcases outer with l | r
  · linarith only [high, bd, l, hk]
  · linarith only [high, ba, r, hk]

/-- With either endpoint frozen, the gap bound excludes crossing or touching zero. -/
theorem compactDyadic_paired_sign {a d s t T K : ℚ}
    (hk : K = 305989458170013) (htop : T = (first428Lower : ℚ)+K)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323) :
    0 < s ∨ t < 0 := by
  obtain ⟨nn, upper⟩ := three427Geom_gap htop hs ht lt gap
  have sum := sub_pos.mp (nn.trans_lt upper)
  have big : 10*K < T := by rw [htop, hk]; decide +kernel
  have near := (pairedGeom_near (by linarith only [hk]) big ba bd bs bt lt small sum).2
  have high : T-5*K-4 < 2*|(s+t)/2| := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    linarith only [sum, margin_neighbor lt bs bt ba, margin_neighbor lt bs bt bd]
  by_contra! cross
  rw [abs_of_nonpos cross.1, abs_of_nonneg cross.2, lt_min_iff] at near
  rcases le_total 0 ((s+t)/2) with h | h
  · rw [abs_of_nonneg h] at high
    linarith only [high, near.1, (abs_le.mp bt).2, big, hk]
  · rw [abs_of_nonpos h] at high
    linarith only [high, near.2, (abs_le.mp bs).1, big, hk]

-- The speed must rise. Its shortfall from the center separation is less than one
-- grid unit, so the lower center already controls the speed.
private theorem pairedGeom_inside {s t y T K : ℚ} (hs : MarginState s) (hy : MarginState y)
    (large : 10^32/2 < s) (big : 9*K^2 < T) (far : 3*K < T)
    (lt : s < t) (short : t-s < 3*K) (top : t ≤ T) (bound : |y| ≤ T)
    (cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6*K*(t-s)) :
    |y| ≤ s := by
  have pos : 0 < s := by linarith only [large]
  have step := sub_pos.mpr lt
  have last : |y| ≤ t := by
    by_contra! out
    have fixed : max |s| |t| ≤ |y| := by
      rw [abs_of_pos pos, abs_of_pos (pos.trans lt)]
      exact max_le (lt.trans out).le out.le
    rw [center214_fixed fixed] at cost
    linarith only [cost, mul_le_mul_of_nonneg_right bound step.le, mul_lt_mul_of_pos_right far step]
  simp only [threeG, abs_of_pos pos, abs_of_pos (pos.trans lt), max_eq_left last] at cost
  have rise := sub_nonneg.mpr (max_le lt.le last)
  have offset : s-y ≤ 2*T := by linarith only [lt, top, (abs_le.mp bound).1]
  have loss : T*(max s |y| - s) < 3*K*(t-s) := by
    linarith only [cost, mul_le_mul_of_nonneg_left offset rise, mul_le_mul_of_nonneg_right top step.le]
  apply three427Geom_inside hs hy large
  apply lt_of_mul_lt_mul_left _ ((pos.trans lt).trans_le top).le
  linarith only [loss, big, mul_lt_mul_of_pos_left short (step.trans short)]

private theorem pairedGeom_pos {s t x y T K : ℚ}
    (hk : K = 305989458170013) (htop : T = (first428Lower : ℚ)+K)
    (hs : MarginState s) (hy : MarginState y) (bound : |y| ≤ T)
    (lt : s < t) (near : T-3*K < s) (top : t ≤ T) (small : |x| < 5/2)
    (sum : (t-s)*(5*T-5*K-4) < (threeG t x - threeG s x) + (threeG t y - threeG s y)) :
    (first428Lower : ℚ)-K < s ∧ y < -T+7*K ∧ |y| ≤ s := by
  have large : 10^32/2 < T-3*K := by rw [htop, hk]; decide +kernel
  have big : 9*K^2 < T := by rw [htop, hk]; decide +kernel
  have step := sub_pos.mpr lt
  have sx : |x| ≤ s := by linarith only [small, large, near]
  rw [nextThreeCenters_branch lt sx] at sum
  have inside : |y| ≤ s := by
    apply pairedGeom_inside hs hy (large.trans near) big (by linarith only [large]) lt
      (by linarith only [near, top]) top bound
    have cap : s+t-x ≤ 2*T+K-4 := by linarith only [lt, top, (abs_lt.mp small).1, hk]
    linarith only [sum, mul_le_mul_of_nonneg_left cap step.le]
  rw [nextThreeCenters_branch lt inside, ← mul_add] at sum
  have coeff := lt_of_mul_lt_mul_left sum step.le
  refine ⟨?_, ?_, inside⟩
  · linarith only [coeff, top, (abs_lt.mp small).1, (abs_le.mp inside).1, htop, hk]
  · linarith only [coeff, lt, top, (abs_lt.mp small).1, hk]

/-- For positive centers one neighbor is small and the other lies in [−s, −T+7K). -/
theorem compactDyadic_paired_centers {a d s t T K : ℚ}
    (hk : K = 305989458170013) (htop : T = (first428Lower : ℚ)+K)
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |d| < 5/2)
    (gap : H Paper.localFlux first428Step (a,t,d) - H Paper.localFlux first428Step (a,s,d) ≤ 64/2^323)
    (pos : 0 < s) :
    (first428Lower : ℚ)-K < s ∧
    ((|a| < 5/2 ∧ d < -T+7*K ∧ |d| ≤ s) ∨
     (|d| < 5/2 ∧ a < -T+7*K ∧ |a| ≤ s)) := by
  obtain ⟨nn, upper⟩ := three427Geom_gap htop hs ht lt gap
  have sum := sub_pos.mp (nn.trans_lt upper)
  have big : 10*K < T := by rw [htop, hk]; decide +kernel
  obtain ⟨outer, near⟩ := pairedGeom_near (by linarith only [hk]) big ba bd bs bt lt small sum
  have close := (lt_min_iff.mp near).1
  rw [abs_of_pos pos] at close
  have top := (le_abs_self t).trans bt
  rcases outer with l | r
  · obtain ⟨high, low⟩ := pairedGeom_pos hk htop hs hd bd lt close top l sum
    exact ⟨high, .inl ⟨l, low⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at sum
    obtain ⟨high, low⟩ := pairedGeom_pos hk htop hs ha ba lt close top r sum
    exact ⟨high, .inr ⟨r, low⟩⟩

end NumSpec.Edge
