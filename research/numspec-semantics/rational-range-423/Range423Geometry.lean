namespace NumSpec.Edge

-- The smallest step controls the excess above R, the largest the mesh threshold.
private theorem r423Geom_range {k R T : ℚ} (kl : 3 ≤ k) (ku : k ≤ 204)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+41/(5*k)) :
    10^32/128 < T-25 ∧ 5*(T-R)+11 < 25 := by
  have kp : 0 < k := by linarith only [kl]
  have lower : 10^32/128+25 < R := by
    rw [hR, lt_div_iff₀ (by positivity)]
    linarith only [ku]
  have width : 41/(5*k) < 14/5 := by
    rw [div_lt_iff₀ (by positivity)]
    linarith only [kl]
  rw [hT]
  constructor
  · linarith only [lower, show 0 < 41/(5*k) by positivity]
  · linarith only [width]

private theorem r423Geom_near {a d s t R T : ℚ}
    (big : 10^32/128 < T-25) (width : 5*(T-R)+11 < 25)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 10 ∨ |s| < 10 ∨ |t| < 10 ∨ |d| < 10)
    (sum : (t-s)*(5*R-1) < (threeG t a - threeG s a) + (threeG t d - threeG s d)) :
    (|a| < 10 ∨ |d| < 10) ∧ T-25 < min |s| |t| := by
  have high : 5*R-1 < (T + min |s| |t| + |a|) + (T + min |s| |t| + |d|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    rw [mul_add (t-s)]
    exact sum.trans_le (add_le_add (sec427_neighbor lt bs bt ba) (sec427_neighbor lt bs bt bd))
  have mid : 10 < min |s| |t| := by linarith only [high, big, width, ba, bd]
  obtain ⟨lo, hi⟩ := lt_min_iff.mp mid
  have outer := small.imp_right fun h => (h.resolve_left lo.not_gt).resolve_left hi.not_gt
  refine ⟨outer, ?_⟩
  rcases outer with l | r
  · linarith only [high, bd, l, width]
  · linarith only [high, ba, r, width]

-- D measures how much of the center separation the far speed follows.
private theorem r423Geom_speed {s t y T : ℚ}
    (big : 10^32/128 < T-25)
    (lt : s < t) (pos : 0 < s) (near : T-25 < s) (top : t ≤ T) (bound : |y| ≤ T)
    (cost : 3*T*(t-s) - (threeG t y - threeG s y) < 25*(t-s)) :
    y < -T+25 ∧ |y|-s < 1/64 := by
  have h := sub_pos.mpr lt
  simp only [threeG, abs_of_pos pos, abs_of_pos (pos.trans lt)] at cost
  let D := max t |y| - max s |y|
  have dn : 0 ≤ D := sub_nonneg.mpr (max_le_max_right _ lt.le)
  have dh : D ≤ t-s := (max_sub_max_le_max t |y| s |y|).trans
    (max_le le_rfl (by rw [sub_self]; exact h.le))
  have terms : 2*T*(t-s-D) + D*(T+y) < 25*(t-s) := by
    have last : max t |y| ≤ T := max_le top bound
    have slack := mul_nonneg dn (sub_nonneg.mpr (lt.le.trans top))
    unfold D at slack ⊢
    linarith only [cost, slack, mul_le_mul_of_nonneg_right last h.le]
  obtain ⟨yl, yu⟩ := abs_le.mp bound
  constructor
  · apply lt_of_mul_lt_mul_left _ h.le
    linarith only [terms, mul_nonneg (sub_nonneg.mpr dh) (sub_nonneg.mpr yu), h]
  have loss : 2*T*(t-s-D) < 25*(t-s) := by
    linarith only [terms, mul_nonneg dn (show 0 ≤ T+y by linarith only [yl])]
  have inside : |y| < t := by
    by_contra! out
    unfold D at loss
    rw [max_eq_right out, max_eq_right (lt.le.trans out), sub_self, sub_zero] at loss
    exact loss.not_ge (mul_le_mul_of_nonneg_right (by linarith only [big]) h.le)
  have miss : t-s-D < 1/64 := by
    -- The loss is below 25² since the centers are less than 25 apart.
    apply lt_of_mul_lt_mul_left _ (show 0 ≤ 2*T by linarith only [big])
    linarith only [loss, big, near, top]
  unfold D at miss
  rw [max_eq_left inside.le] at miss
  linarith only [miss, le_max_right s |y|]

-- Above this threshold the reduced dyadic denominator divides 64.
private theorem r423Geom_mesh {x : ℚ} (hx : MarginState x) (large : 10^32/128 < |x|) :
    ∃ n : ℤ, |x| * 64 = (n : ℚ) := by
  have size : x.den < 2^(6+1) := by
    by_contra! den
    apply large.not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast (show 128 ≤ x.den from den))
  obtain ⟨i, hi⟩ := margin_grid (compactExact_dvd (j := 6) hx.2.2 size)
  norm_num at hi
  exact ⟨|i|, by rw [Int.cast_abs, ← hi, abs_mul, abs_of_pos (show (0 : ℚ) < 64 by norm_num)]⟩

private theorem r423Geom_inside {s y : ℚ} (hs : MarginState s) (hy : MarginState y)
    (large : 10^32/128 < s) (miss : |y|-s < 1/64) : |y| ≤ s := by
  by_contra! out
  obtain ⟨i, si⟩ := r423Geom_mesh hs (large.trans_le (le_abs_self s))
  obtain ⟨j, yj⟩ := r423Geom_mesh hy (large.trans out)
  rw [abs_of_pos (show 0 < s by linarith only [large])] at si
  have ij : i < j := by
    exact_mod_cast (show (i : ℚ) < j by linarith only [si, yj, out])
  have close : j - i < 1 := by
    exact_mod_cast (show (j : ℚ) - i < 1 by linarith only [si, yj, miss])
  omega

private theorem r423Geom_pos {s t x y R T C : ℚ}
    (big : 10^32/128 < T-25) (width : 5*(T-R)+11 < 25)
    (hs : MarginState s) (hy : MarginState y)
    (bx : |x| ≤ T) (bound : |y| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |x| < 10) (pos : 0 < s) (near : T-25 < s) (nn : 0 ≤ C)
    (upper : C < (threeG t x - threeG s x) + (threeG t y - threeG s y) -
      (t-s)*(5*R-1)) :
    C < 60 ∧ y < -T+25 ∧ |y| ≤ s := by
  have top := (le_abs_self t).trans bt
  have h := sub_pos.mpr lt
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) < 25*(t-s) := by
    have cap : T + min |s| |t| + |x| ≤ 5*R-1-3*T+25 := by
      linarith only [(min_le_left |s| |t|).trans bs, small, width]
    have first := (sec427_neighbor lt bs bt bx).trans (mul_le_mul_of_nonneg_left cap h.le)
    linarith only [nn.trans_lt upper, first]
  obtain ⟨low, miss⟩ := r423Geom_speed big lt pos near top bound cost
  have inside := r423Geom_inside hs hy (big.trans near) miss
  have sx : |x| ≤ s := by linarith only [small, big, near]
  rw [nextThreeCenters_branch lt sx, nextThreeCenters_branch lt inside, ← mul_add,
    ← mul_sub] at upper
  have sharp : C < (t-s)*(3*s+2*t-5*R+11) := by
    refine upper.trans (mul_lt_mul_of_pos_left ?_ h)
    linarith only [(abs_lt.mp small).1, (abs_le.mp inside).1]
  have quad : C < (t-s)*(25-3*(t-s)) :=
    sharp.trans_le (mul_le_mul_of_nonneg_left (by linarith only [top, width]) h.le)
  have cap : (t-s)*(25-3*(t-s)) ≤ 625/12 := by
    linarith only [sq_nonneg (6*(t-s)-25)]
  exact ⟨quad.trans_le (cap.trans (by norm_num)), low, inside⟩

/-- A small frozen field and a one-sided gap bound force both centers near the same edge.
For positive centers the other neighbor is negative and both speeds follow the center. -/
theorem compactDyadic_423_geometry {a d s t k r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+41/(5*k))
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 10 ∨ |s| < 10 ∨ |t| < 10 ∨ |d| < 10)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    let C := 2*(H Paper.localFlux r (a,s,d) - H Paper.localFlux r (a,t,d) + 1/2^299)/r
    (0 < s ∨ t < 0) ∧
    (0 < s → T-25 < s ∧ 0 ≤ C ∧ C < 60 ∧
      ((|a| < 10 ∧ d < -T+25 ∧ |d| ≤ s) ∨
       (|d| < 10 ∧ a < -T+25 ∧ |a| ≤ s))) := by
  intro C
  obtain ⟨big, width⟩ := r423Geom_range kl ku hR hT
  obtain ⟨nn, upper⟩ := r424Geom_gap kl hr hR hs ht lt gap
  have sum := sub_pos.mp (nn.trans_lt upper)
  obtain ⟨outer, near⟩ := r423Geom_near big width ba bd bs bt lt small sum
  constructor
  · by_contra! cross
    rw [abs_of_nonpos cross.1, abs_of_nonneg cross.2, lt_min_iff] at near
    have mid : |(s+t)/2| ≤ 25/2 := by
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
  · obtain ⟨cap, far⟩ := r423Geom_pos big width hs hd ba bd bs bt lt l pos close nn upper
    exact ⟨cap, .inl ⟨l, far⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at upper
    obtain ⟨cap, far⟩ := r423Geom_pos big width hs ha bd ba bs bt lt r pos close nn upper
    exact ⟨cap, .inr ⟨r, far⟩⟩

end NumSpec.Edge
