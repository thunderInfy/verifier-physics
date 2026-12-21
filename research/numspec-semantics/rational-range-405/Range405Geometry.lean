namespace NumSpec.Edge

private theorem r405Geom_range {k R T : ℚ} (kl : 3 ≤ k) (ku : k ≤ 53687091)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+89/(20*k)) :
    10^32/2^25 < T-9010 ∧ 5*(T-R)+6001 < 6010 := by
  have kp : 0 < k := by linarith only [kl]
  have lower : 10^32/2^25+9010 < R := by
    rw [hR, lt_div_iff₀ (by positivity)]
    linarith only [ku]
  have width : 89/(20*k) < 8/5 := by
    rw [div_lt_iff₀ (by positivity)]
    linarith only [kl]
  have extra : 0 < 89/(20*k) := by positivity
  constructor <;> linarith only [lower, width, extra, hT]

-- The one-sided allowance contributes less than one center separation.
set_option exponentiation.threshold 293 in
private theorem r405Geom_gap {a d s t k r R : ℚ}
    (kl : 3 ≤ k) (hr : r = k/2^109) (hR : R = 16*2^106/(5*k))
    (hs : MarginState s) (ht : MarginState t) (lt : s < t)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^293) :
    let C := 2*(H Paper.localFlux r (a,s,d) - H Paper.localFlux r (a,t,d) + 1/2^293)/r
    0 ≤ C ∧ C < (threeG t a - threeG s a) + (threeG t d - threeG s d) -
      (t-s)*(5*R-1) := by
  intro C
  have kp : 0 < k := by linarith only [kl]
  have rp : 0 < r := by rw [hr]; positivity
  have scale : 5*R = 2/r := by
    rw [hr, hR]
    field_simp
    ring
  have err : 2*(1/2^293)/r < 1/10^32 := by
    rw [div_lt_iff₀ rp, hr]
    linarith only [kl]
  have nn := sub_nonneg.mpr gap
  rw [sub_eq_add_neg, neg_sub, add_comm] at nn
  refine ⟨div_nonneg (mul_nonneg (by norm_num) nn) rp.le, ?_⟩
  have change : 2*(H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d))/r =
      (t-s)*(5*R) - ((threeG t a - threeG s a) + (threeG t d - threeG s d)) := by
    rw [center_change, scale]
    field_simp
  unfold C
  rw [mul_add, add_div, ← neg_sub, mul_neg, neg_div, change]
  linarith only [err, (margin_spacing hs ht lt).1]

private theorem r405Geom_near {a d s t R T : ℚ}
    (big : 10^32/2^25 < T-6010) (width : 5*(T-R)+6001 < 6010)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 6000 ∨ |s| < 6000 ∨ |t| < 6000 ∨ |d| < 6000)
    (sum : (t-s)*(5*R-1) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    (|a| < 6000 ∨ |d| < 6000) ∧ T-6010 < min |s| |t| := by
  have high : 5*R-1 < (T + min |s| |t| + |a|) + (T + min |s| |t| + |d|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    rw [mul_add (t-s)]
    exact sum.trans_le (add_le_add (sec427_neighbor lt bs bt ba) (sec427_neighbor lt bs bt bd))
  have mid : 6000 < min |s| |t| := by linarith only [high, big, width, ba, bd]
  obtain ⟨lo, hi⟩ := lt_min_iff.mp mid
  have outer := small.imp_right fun h => (h.resolve_left lo.not_gt).resolve_left hi.not_gt
  refine ⟨outer, ?_⟩
  rcases outer with l | r
  · linarith only [high, bd, l, width]
  · linarith only [high, ba, r, width]

private theorem r405Geom_mesh {x : ℚ} (hx : MarginState x) (large : 10^32/2^25 < |x|) :
    ∃ n : ℤ, x * 2^24 = (n : ℚ) := by
  have size : x.den < 2^(24+1) := by
    by_contra! den
    apply large.not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)
  obtain ⟨n, hn⟩ := guardGrid_scaled (k := 24) hx.2.2 size
  exact ⟨n, by rw [mul_comm, hn]⟩

-- Outside the lower speed switch, at least one mesh cell of the center
-- separation is lost, even when the far field dominates both speeds.
private theorem r405Geom_inside {s t y T : ℚ}
    (big : 10^32/2^25 < T-6010)
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y)
    (lt : s < t) (pos : 0 < s) (near : T-6010 < s) (top : t ≤ T) (bound : |y| ≤ T)
    (cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6010*(t-s)) :
    |y| ≤ s := by
  by_contra! out
  have large := big.trans near
  obtain ⟨i, si⟩ := r405Geom_mesh hs (large.trans_le (le_abs_self s))
  have cell (z : ℚ) (hz : MarginState z) (above : s < |z|) : s + 1/2^24 ≤ |z| := by
    obtain ⟨j, zj⟩ := r405Geom_mesh hz (large.trans above)
    have scaled : |z| * 2^24 = (↑|j| : ℚ) := by
      rw [Int.cast_abs, ← zj, abs_mul, abs_of_pos (show (0 : ℚ) < 2^24 by positivity)]
    have ij : (i : ℚ) < ↑|j| := by linarith only [si, scaled, above]
    linarith only [r424MotionUnit ij, si, scaled]
  let D := max t |y| - max s |y|
  have loss : 1/2^24 ≤ t-s-D := by
    unfold D
    rw [max_eq_right out.le]
    rcases le_total |y| t with h | h
    · rw [max_eq_left h]
      linarith only [cell y hy out]
    · rw [max_eq_right h]
      have step := cell t ht (lt.trans_le (le_abs_self t))
      rw [abs_of_pos (pos.trans lt)] at step
      linarith only [step]
  have dn : 0 ≤ D := sub_nonneg.mpr (max_le_max_right _ lt.le)
  have cap : s-y ≤ 2*T := by linarith only [lt, top, (abs_le.mp bound).1]
  have upper : threeG t y - threeG s y ≤ T*(t-s) + 2*T*D := by
    simp only [threeG, abs_of_pos pos, abs_of_pos (pos.trans lt)]
    have slack := mul_le_mul_of_nonneg_left cap dn
    unfold D at slack ⊢
    linarith only [slack, mul_le_mul_of_nonneg_right (max_le top bound) (sub_nonneg.mpr lt.le)]
  have missed := mul_le_mul_of_nonneg_left loss (show 0 ≤ 2*T by linarith only [big])
  linarith only [missed, upper, cost, big, near, top]

private theorem r405Geom_pos {s t x y R T C : ℚ}
    (big : 10^32/2^25 < T-6010) (width : 5*(T-R)+6001 < 6010)
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y)
    (bx : |x| ≤ T) (bound : |y| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |x| < 6000) (pos : 0 < s) (near : T-6010 < s) (nn : 0 ≤ C)
    (upper : C < (threeG t x - threeG s x) + (threeG t y - threeG s y) -
      (t-s)*(5*R-1)) :
    C < 3100000 ∧ y < -T+6010 ∧ |y| ≤ s := by
  have top := (le_abs_self t).trans bt
  have h := sub_pos.mpr lt
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6010*(t-s) := by
    have cap : T + min |s| |t| + |x| ≤ 5*R-1-3*T+6010 := by
      linarith only [(min_le_left |s| |t|).trans bs, small, width]
    have first := (sec427_neighbor lt bs bt bx).trans (mul_le_mul_of_nonneg_left cap h.le)
    linarith only [nn.trans_lt upper, first]
  have inside := r405Geom_inside big hs ht hy lt pos near top bound cost
  rw [nextThreeCenters_branch lt inside] at cost
  have low : y < -T+6010 := by
    apply lt_of_mul_lt_mul_left _ h.le
    linarith only [cost, mul_le_mul_of_nonneg_left (show s+t ≤ 2*T by linarith only [lt, top]) h.le]
  have sx : |x| ≤ s := by linarith only [small, big, near]
  rw [nextThreeCenters_branch lt sx, nextThreeCenters_branch lt inside, ← mul_add,
    ← mul_sub] at upper
  have sharp : C < (t-s)*(3*s+2*t-5*R+6001) := by
    refine upper.trans (mul_lt_mul_of_pos_left ?_ h)
    linarith only [(abs_lt.mp small).1, (abs_le.mp inside).1]
  have quad : C < (t-s)*(6010-3*(t-s)) :=
    sharp.trans_le (mul_le_mul_of_nonneg_left (by linarith only [top, width]) h.le)
  have cap : (t-s)*(6010-3*(t-s)) ≤ 6010^2/12 := by
    linarith only [sq_nonneg (6*(t-s)-6010)]
  exact ⟨quad.trans_le (cap.trans (by norm_num)), low, inside⟩

/-- With frozen neighbors, a small field and a one-sided gap force the centers
to the same side. For positive centers both speeds follow the center. -/
theorem compactDyadic_405_geometry {a d s t k r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+89/(20*k))
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 6000 ∨ |s| < 6000 ∨ |t| < 6000 ∨ |d| < 6000)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^293) :
    let C := 2*(H Paper.localFlux r (a,s,d) - H Paper.localFlux r (a,t,d) + 1/2^293)/r
    (0 < s ∨ t < 0) ∧
    (0 < s → T-6010 < s ∧ 0 ≤ C ∧ C < 3100000 ∧
      ((|a| < 6000 ∧ d < -T+6010 ∧ |d| ≤ s) ∨
       (|d| < 6000 ∧ a < -T+6010 ∧ |a| ≤ s))) := by
  intro C
  obtain ⟨large, width⟩ := r405Geom_range kl ku hR hT
  have big : 10^32/2^25 < T-6010 := by linarith only [large]
  obtain ⟨nn, upper⟩ := r405Geom_gap kl hr hR hs ht lt gap
  have sum := sub_pos.mp (nn.trans_lt upper)
  obtain ⟨outer, near⟩ := r405Geom_near big width ba bd bs bt lt small sum
  constructor
  · by_contra! cross
    rw [abs_of_nonpos cross.1, abs_of_nonneg cross.2, lt_min_iff] at near
    have mid : |(s+t)/2| ≤ 6010/2 := by
      apply abs_le.mpr
      constructor <;> linarith only [near.1, near.2, (abs_le.mp bs).1, (abs_le.mp bt).2]
    have high : 5*R-1 < 2*(2*T + |(s+t)/2|) := by
      apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
      linarith only [sum, margin_neighbor lt bs bt ba, margin_neighbor lt bs bt bd]
    linarith only [high, mid, big, width]
  intro pos
  have close := (lt_min_iff.mp near).1
  rw [abs_of_pos pos] at close
  refine ⟨close, nn, ?_⟩
  rcases outer with l | r
  · obtain ⟨cap, far⟩ := r405Geom_pos big width hs ht hd ba bd bs bt lt l pos close nn upper
    exact ⟨cap, .inl ⟨l, far⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at upper
    obtain ⟨cap, far⟩ := r405Geom_pos big width hs ht ha bd ba bs bt lt r pos close nn upper
    exact ⟨cap, .inr ⟨r, far⟩⟩

end NumSpec.Edge
