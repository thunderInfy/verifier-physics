namespace NumSpec.Edge

-- The smallest step controls the excess above R, the largest the mesh threshold.
private theorem r424Geom_range {k R T : ℚ} (kl : 3 ≤ k) (ku : k ≤ 102)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3333210/k) :
    10^32/64 < T-6000000 ∧ 5*(T-R)+6 < 6000000 := by
  have kp : 0 < k := by linarith only [kl]
  have lower : 10^32/64+6000000 < R := by
    rw [hR, lt_div_iff₀ (by positivity)]
    linarith only [ku]
  have width : 3333210/k ≤ 1111111 := by
    rw [div_le_iff₀ kp]
    linarith only [kl]
  rw [hT]
  constructor
  · linarith only [lower, show 0 < 3333210/k by positivity]
  · linarith only [width]

-- Even a positive gap leaves a nonnegative budget after charging the allowance.
set_option exponentiation.threshold 299 in
private theorem r424Geom_gap {a d s t k r R : ℚ}
    (kl : 3 ≤ k) (hr : r = k/2^109) (hR : R = 16*2^106/(5*k))
    (hs : MarginState s) (ht : MarginState t) (lt : s < t)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    let C := 2*(H Paper.localFlux r (a,s,d) - H Paper.localFlux r (a,t,d) + 1/2^299)/r
    0 ≤ C ∧ C < (threeG t a - threeG s a) + (threeG t d - threeG s d) -
      (t-s)*(5*R-1) := by
  intro C
  have kp : 0 < k := by linarith only [kl]
  have rp : 0 < r := by rw [hr]; positivity
  have scale : 5*R = 2/r := by
    rw [hr, hR]
    field_simp
    ring
  have err : 2*(1/2^299)/r < 1/10^32 := by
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

private theorem r424Geom_near {a d s t R T : ℚ}
    (big : 10^32/64 < T-6000000) (width : 5*(T-R)+6 < 6000000)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5 ∨ |s| < 5 ∨ |t| < 5 ∨ |d| < 5)
    (sum : (t-s)*(5*R-1) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    (|a| < 5 ∨ |d| < 5) ∧ T-6000000 < min |s| |t| := by
  have high : 5*R-1 < (T + min |s| |t| + |a|) + (T + min |s| |t| + |d|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    rw [mul_add (t-s)]
    exact sum.trans_le (add_le_add (sec427_neighbor lt bs bt ba) (sec427_neighbor lt bs bt bd))
  have mid : 5 < min |s| |t| := by linarith only [high, big, width, ba, bd]
  obtain ⟨lo, hi⟩ := lt_min_iff.mp mid
  have outer := small.imp_right fun h => (h.resolve_left lo.not_gt).resolve_left hi.not_gt
  refine ⟨outer, ?_⟩
  rcases outer with l | r
  · linarith only [high, bd, l, width]
  · linarith only [high, ba, r, width]

/-- Under the signed gap bound the two centers have the same strict sign. -/
theorem compactDyadic_424_sign {a d s t k r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3333210/k)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5 ∨ |s| < 5 ∨ |t| < 5 ∨ |d| < 5)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    0 < s ∨ t < 0 := by
  obtain ⟨big, width⟩ := r424Geom_range kl ku hR hT
  obtain ⟨nn, upper⟩ := r424Geom_gap kl hr hR hs ht lt gap
  have sum := sub_pos.mp (nn.trans_lt upper)
  have near := (r424Geom_near big width ba bd bs bt lt small sum).2
  by_contra! cross
  rw [abs_of_nonpos cross.1, abs_of_nonneg cross.2, lt_min_iff] at near
  have mid : |(s+t)/2| ≤ 3000000 := by
    apply abs_le.mpr
    constructor <;> linarith only [near.1, near.2, (abs_le.mp bs).1, (abs_le.mp bt).2]
  have high : 5*R-1 < 2*(2*T + |(s+t)/2|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    linarith only [sum, margin_neighbor lt bs bt ba, margin_neighbor lt bs bt bd]
  linarith only [high, mid, big, width]

-- D measures how much of the center separation the far speed follows.
private theorem r424Geom_speed {s t y T : ℚ}
    (big : 10^32/64 < T-6000000)
    (lt : s < t) (pos : 0 < s) (near : T-6000000 < s) (top : t ≤ T) (bound : |y| ≤ T)
    (cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6000000*(t-s)) :
    y < -T+6000000 ∧ |y|-s < 1/32 := by
  have h := sub_pos.mpr lt
  simp only [threeG, abs_of_pos pos, abs_of_pos (pos.trans lt)] at cost
  let D := max t |y| - max s |y|
  have dn : 0 ≤ D := sub_nonneg.mpr (max_le_max_right _ lt.le)
  have dh : D ≤ t-s := (max_sub_max_le_max t |y| s |y|).trans
    (max_le le_rfl (by rw [sub_self]; exact h.le))
  have terms : 2*T*(t-s-D) + D*(T+y) < 6000000*(t-s) := by
    have last : max t |y| ≤ T := max_le top bound
    have slack := mul_nonneg dn (sub_nonneg.mpr (lt.le.trans top))
    unfold D at slack ⊢
    linarith only [cost, slack, mul_le_mul_of_nonneg_right last h.le]
  obtain ⟨yl, yu⟩ := abs_le.mp bound
  constructor
  · apply lt_of_mul_lt_mul_left _ h.le
    linarith only [terms, mul_nonneg (sub_nonneg.mpr dh) (sub_nonneg.mpr yu), h]
  have loss : 2*T*(t-s-D) < 6000000*(t-s) := by
    linarith only [terms, mul_nonneg dn (show 0 ≤ T+y by linarith only [yl])]
  have inside : |y| < t := by
    by_contra! out
    unfold D at loss
    rw [max_eq_right out, max_eq_right (lt.le.trans out), sub_self, sub_zero] at loss
    exact loss.not_ge (mul_le_mul_of_nonneg_right (by linarith only [big]) h.le)
  have miss : t-s-D < 1/32 := by
    -- The loss is below 6000000² since the centers are less than 6000000 apart.
    apply lt_of_mul_lt_mul_left _ (show 0 ≤ 2*T by linarith only [big])
    linarith only [loss, big, near, top]
  unfold D at miss
  rw [max_eq_left inside.le] at miss
  linarith only [miss, le_max_right s |y|]

-- Above this threshold the reduced dyadic denominator divides 32.
private theorem r424Geom_mesh {x : ℚ} (hx : MarginState x) (large : 10^32/64 < |x|) :
    ∃ n : ℤ, |x| * 32 = (n : ℚ) := by
  have size : x.den < 2^(5+1) := by
    by_contra! den
    apply large.not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast (show 64 ≤ x.den from den))
  obtain ⟨i, hi⟩ := margin_grid (compactExact_dvd (j := 5) hx.2.2 size)
  norm_num at hi
  exact ⟨|i|, by rw [Int.cast_abs, ← hi, abs_mul, abs_of_pos (show (0 : ℚ) < 32 by norm_num)]⟩

private theorem r424Geom_inside {s y : ℚ} (hs : MarginState s) (hy : MarginState y)
    (large : 10^32/64 < s) (miss : |y|-s < 1/32) : |y| ≤ s := by
  by_contra! out
  obtain ⟨i, si⟩ := r424Geom_mesh hs (large.trans_le (le_abs_self s))
  obtain ⟨j, yj⟩ := r424Geom_mesh hy (large.trans out)
  rw [abs_of_pos (show 0 < s by linarith only [large])] at si
  have ij : i < j := by
    exact_mod_cast (show (i : ℚ) < j by linarith only [si, yj, out])
  have close : j - i < 1 := by
    exact_mod_cast (show (j : ℚ) - i < 1 by linarith only [si, yj, miss])
  omega

private theorem r424Geom_bounds {s t k R T C : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hT : T = R+3333210/k) (lt : s < t) (top : t ≤ T)
    (nn : 0 ≤ C) (sharp : C < (t-s)*(3*s+2*t-5*R+6)) :
    |k*(s-R)| ≤ 3333333 ∧ |k*(t-R)| ≤ 3333333 ∧
    C < 3*10^12 ∧ C ≤ (t-s)*(5*3333333/k-3*(t-s)) := by
  have h := sub_pos.mpr lt
  have coeff := pos_of_mul_pos_right (nn.trans_lt sharp) h.le
  have kp : 0 < k := by linarith only [kl]
  have cap : k*(t-R) ≤ 3333210 :=
    (le_div_iff₀' kp).mp (by linarith only [top, hT])
  have lower : -3333333 ≤ k*(s-R) := by
    linarith only [mul_pos kp coeff, cap, ku]
  have ord := mul_le_mul_of_nonneg_left (sub_le_sub_right lt.le R) kp.le
  -- At k = 102 this excess leaves 5*(3333333-3333210) - 6*102 = 3 after clearing k.
  have slope : 5*(3333210/k)+6 < 5*3333333/k := by
    field_simp
    linarith only [ku]
  have maxSlope : 5*3333333/k ≤ 5555555 := by
    rw [div_le_iff₀ kp]
    linarith only [kl]
  have quad : C ≤ (t-s)*(5*3333333/k-3*(t-s)) :=
    sharp.le.trans (mul_le_mul_of_nonneg_left (by linarith only [top, hT, slope]) h.le)
  have upper : k*(t-R) ≤ 3333333 := by linarith only [cap]
  refine ⟨abs_le.mpr ⟨lower, ord.trans upper⟩, abs_le.mpr ⟨lower.trans ord, upper⟩, ?_, quad⟩
  -- Completing the square bounds the cost by 5555555² / 12.
  linarith only [quad, mul_le_mul_of_nonneg_left maxSlope h.le, sq_nonneg (6*(t-s)-5555555)]

private theorem r424Geom_pos {s t x y k R T C : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hT : T = R+3333210/k)
    (big : 10^32/64 < T-6000000) (width : 5*(T-R)+6 < 6000000)
    (hs : MarginState s) (hy : MarginState y)
    (bx : |x| ≤ T) (bound : |y| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |x| < 5) (pos : 0 < s) (near : T-6000000 < s) (nn : 0 ≤ C)
    (upper : C < (threeG t x - threeG s x) + (threeG t y - threeG s y) -
      (t-s)*(5*R-1)) :
    |k*(s-R)| ≤ 3333333 ∧ |k*(t-R)| ≤ 3333333 ∧
    C < 3*10^12 ∧ C ≤ (t-s)*(5*3333333/k-3*(t-s)) ∧ y < -T+6000000 ∧ |y| ≤ s := by
  have top := (le_abs_self t).trans bt
  have h := sub_pos.mpr lt
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) < 6000000*(t-s) := by
    have cap : T + min |s| |t| + |x| ≤ 5*R-1-3*T+6000000 := by
      linarith only [(min_le_left |s| |t|).trans bs, small, width]
    have first := (sec427_neighbor lt bs bt bx).trans (mul_le_mul_of_nonneg_left cap h.le)
    linarith only [nn.trans_lt upper, first]
  obtain ⟨low, miss⟩ := r424Geom_speed big lt pos near top bound cost
  have inside := r424Geom_inside hs hy (big.trans near) miss
  have sx : |x| ≤ s := by linarith only [small, big, near]
  rw [nextThreeCenters_branch lt sx, nextThreeCenters_branch lt inside, ← mul_add,
    ← mul_sub] at upper
  have sharp : C < (t-s)*(3*s+2*t-5*R+6) := by
    refine upper.trans (mul_lt_mul_of_pos_left ?_ h)
    linarith only [(abs_lt.mp small).1, (abs_le.mp inside).1]
  obtain ⟨l, u, cap, quad⟩ := r424Geom_bounds kl ku hT lt top nn sharp
  exact ⟨l, u, cap, quad, low, inside⟩

/-- For positive centers the far field is negative and both speeds follow the center. -/
theorem compactDyadic_424_centers {a d s t k r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3333210/k)
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5 ∨ |s| < 5 ∨ |t| < 5 ∨ |d| < 5)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299)
    (pos : 0 < s) :
    let C := 2*(H Paper.localFlux r (a,s,d) - H Paper.localFlux r (a,t,d) + 1/2^299)/r
    T-6000000 < s ∧ |k*(s-R)| ≤ 3333333 ∧ |k*(t-R)| ≤ 3333333 ∧
    C < 3*10^12 ∧ C ≤ (t-s)*(5*3333333/k-3*(t-s)) ∧
    ((|a| < 5 ∧ d < -T+6000000 ∧ |d| ≤ s) ∨
     (|d| < 5 ∧ a < -T+6000000 ∧ |a| ≤ s)) := by
  intro C
  obtain ⟨big, width⟩ := r424Geom_range kl ku hR hT
  obtain ⟨nn, upper⟩ := r424Geom_gap kl hr hR hs ht lt gap
  obtain ⟨outer, near⟩ :=
    r424Geom_near big width ba bd bs bt lt small (sub_pos.mp (nn.trans_lt upper))
  have close := (lt_min_iff.mp near).1
  rw [abs_of_pos pos] at close
  rcases outer with l | r
  · obtain ⟨lo, hi, cap, quad, far⟩ :=
      r424Geom_pos kl ku hT big width hs hd ba bd bs bt lt l pos close nn upper
    exact ⟨close, lo, hi, cap, quad, .inl ⟨l, far⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at upper
    obtain ⟨lo, hi, cap, quad, far⟩ :=
      r424Geom_pos kl ku hT big width hs ha bd ba bs bt lt r pos close nn upper
    exact ⟨close, lo, hi, cap, quad, .inr ⟨r, far⟩⟩

end NumSpec.Edge
