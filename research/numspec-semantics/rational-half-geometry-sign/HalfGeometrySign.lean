namespace NumSpec.Edge

-- The center may be very negative. Bound the signed jump before using the speed cap.
private theorem halfSign_low {a t d T : ℚ} (ha : |a| ≤ T) (ht : |t| ≤ T) (hd : |d| ≤ T)
    (low : t ≤ 2) (small : |a| ≤ 2 ∨ |d| ≤ 2) :
    4 * center214Delta a t d ≤ 3*T^2 + 12*T := by
  have nn := (abs_nonneg t).trans ht
  have jump {y : ℚ} (hy : |y| ≤ T) : threeG t y ≤ T * (2 + |y|) := by
    have cap : t-y ≤ 2 + |y| := by linarith only [low, neg_abs_le y]
    exact (mul_le_mul_of_nonneg_left cap (le_max_of_le_left (abs_nonneg t) :
      0 ≤ max |t| |y|)).trans (mul_le_mul_of_nonneg_right (max_le ht hy) (by positivity))
  have total : |a| + |d| ≤ T + 2 := by
    rcases small with h | h
    · rw [add_comm]
      exact add_le_add hd h
    exact add_le_add ha h
  have sq := pow_le_pow_left₀ (abs_nonneg d) hd 2
  rw [sq_abs] at sq
  rw [center214Delta, local_eval, local_eval, g_flip a]
  linarith only [sq, sq_nonneg a, jump ha, jump hd, mul_le_mul_of_nonneg_left total nn]

-- Move both neighbors down to the corner (-T,-2) at the same center.
private theorem halfSign_corner {a t d T : ℚ} (high : 2 ≤ t) (ht : t ≤ T)
    (ha : -T ≤ a) (hd : -2 ≤ d) :
    4 * center214Delta a t d ≤ 5*T^2 + 4*T + 4 := by
  have nn : 0 ≤ t := le_trans (by decide : (0 : ℚ) ≤ 2) high
  have bound : center214Delta a t d ≤ center214Delta (-T) t (-2) :=
    sub_le_sub (local_anti t hd) (local_mono t ha)
  unfold center214Delta at bound ⊢
  rw [local_formula t (-2), local_formula (-T) t] at bound
  simp only [speed, abs_neg, abs_of_nonneg nn,
    abs_of_nonneg (nn.trans ht), abs_of_pos (by decide : (0 : ℚ) < 2),
    max_eq_left high, max_eq_left ht] at bound
  linarith only [bound, ht, pow_le_pow_left₀ nn ht 2, mul_le_mul_of_nonneg_left ht (nn.trans ht)]

-- To the left of -t the upper speed is |a|. At s < a use the cap on the negative jump.
private theorem halfSign_far {a s t T : ℚ} (hs : |s| ≤ T) (ha : |a| ≤ T)
    (pos : 0 ≤ t) (far : a ≤ -t) (lt : s < t) :
    threeG t a - threeG s a ≤ T * (t-s) := by
  have big : |t| ≤ |a| := by
    rw [abs_of_nonneg pos]
    linarith only [far, neg_abs_le a]
  unfold threeG
  rw [max_eq_right big]
  rcases le_total s a with h | h
  · linarith only [mul_le_mul_of_nonpos_right (max_le hs ha) (sub_nonpos.mpr h),
      mul_le_mul_of_nonneg_right ha (sub_nonneg.mpr (far.trans (neg_le_self pos)))]
  · linarith only [mul_le_mul_of_nonneg_right (le_max_right |s| |a|) (sub_nonneg.mpr h),
      mul_le_mul_of_nonneg_right ha (sub_nonneg.mpr lt.le)]

private theorem halfSign_strict {r a s t d T : ℚ} (hr : 0 < r) (slope : r*(3*T+2) < 2)
    (hs : |s| ≤ T) (ht : |t| ≤ T) (ha : |a| ≤ T) (hd : |d| ≤ T)
    (pos : 0 ≤ t) (far : a ≤ -t) (tiny : |d| ≤ 2) (lt : s < t) :
    H Paper.localFlux r (a,s,d) < H Paper.localFlux r (a,t,d) := by
  have diff : 2 * (center214Delta a t d - center214Delta a s d) ≤ (3*T+2)*(t-s) := by
    rw [center214_change]
    linarith only [halfSign_far hs ha pos far lt, penSec_neighbor lt hs ht hd,
      mul_le_mul_of_nonneg_left tiny (sub_nonneg.mpr lt.le)]
  change s - r * center214Delta a s d < t - r * center214Delta a t d
  linarith only [mul_le_mul_of_nonneg_left diff hr.le,
    mul_lt_mul_of_pos_right slope (sub_pos.mpr lt)]

-- Above B the chord of the quadratic gives a lower bound for the update.
private theorem halfSign_interval {r t D T B L : ℚ} (hr : 0 < r) (ht : t ≤ T)
    (above : B < t) (quad : 4*D ≤ 5*t^2 + 4*t + 4) (large : L < t - (t-r*D))
    (slope : 4 ≤ r*(5*(B+T)+4)) (endpt : L < T - r*(5*T^2+4*T+4)/4)
    (size : T-L < B) : L < t-r*D ∧ t-r*D < B := by
  have chord := mul_nonneg (sub_nonneg.mpr above.le) (sub_nonneg.mpr ht)
  constructor
  · linarith only [endpt, mul_le_mul_of_nonneg_right slope (sub_nonneg.mpr ht),
      mul_nonneg hr.le chord, mul_le_mul_of_nonneg_left quad hr.le]
  · linarith only [ht, large, size]

/-- An oriented exact tie with a large positive correction has intermediate magnitude. -/
theorem compactDyadic_half_geometry_sign {r : ℚ} {u v : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 7/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (1/2) u) (bv : inBox r (1/2) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (eq : H Paper.localFlux r u = H Paper.localFlux r v)
    (large : 2^105 < v.2.1 - H Paper.localFlux r v)
    (small : (|v.1| < 5/4 ∨ |v.2.2| < 5/4) ∧ (2 < v.2.1 → |v.2.2| < 5/4)) :
    2^105 < |H Paper.localFlux r v| ∧ |H Paper.localFlux r v| < 2^106 := by
  let T := min (10^32 : ℚ) ((1/2)/r)
  have hr : 0 < r := by rcases step with h | h <;> rw [h] <;> decide +kernel
  have bound {w : Triple ℚ} (hw : CompactDyadicStates w) {x : ℚ}
      (mem : x ∈ [w.1, w.2.1, w.2.2]) (box : r*|x| ≤ 1/2) : |x| ≤ T :=
    le_min ((sharp_state (hw.1 x mem).1).trans (by decide +kernel))
      ((le_div_iff₀ hr).mpr ((mul_comm _ _).le.trans box))
  have hs := bound hu (by simp) bu.2.1
  have ha := bound hv (by simp) bv.1
  have ht := bound hv (by simp) bv.2.1
  have hd := bound hv (by simp) bv.2.2
  have must {q : ℚ} (upper : 4 * center214Delta v.1 v.2.1 v.2.2 ≤ q) :
      2^105 < r*q/4 := by
    change _ < v.2.1 - (v.2.1 - r * center214Delta v.1 v.2.1 v.2.2) at large
    rw [sub_sub_cancel] at large
    exact large.trans_le (by linarith only [mul_le_mul_of_nonneg_left upper hr.le])
  have relax {x : ℚ} (h : |x| < 5/4) : |x| ≤ 2 := h.le.trans (by decide +kernel)
  have high : 2 < v.2.1 := by
    by_contra! low
    have h := must (halfSign_low ha ht hd low (small.1.imp relax relax))
    apply h.not_ge
    unfold T
    rcases step with h | h <;> rw [h] <;> decide +kernel
  have tiny := relax (small.2 high)
  have right := (abs_le.mp tiny).1
  have top := (abs_le.mp ht).2
  rcases step with three | seven
  · have slope : r*(3*T+2) < 2 := by unfold T; rw [three]; decide +kernel
    have left : -v.2.1 ≤ v.1 := by
      by_contra! far
      have strict := halfSign_strict hr slope hs ht ha hd
        ((by decide : (0 : ℚ) ≤ 2).trans high.le) far.le tiny lt
      exact eq.not_lt ((highGeom_outer hr ord.1 ord.2.2).trans_lt strict)
    have above : 2^106 < v.2.1 := by
      by_contra! low
      have h := must (halfSign_corner high.le low ((neg_le_neg low).trans left) right)
      apply h.not_ge
      rw [three]
      decide +kernel
    have range : 2^105 < H Paper.localFlux r v ∧ H Paper.localFlux r v < 2^106 := by
      refine halfSign_interval hr top above (halfSign_corner high.le le_rfl left right)
        large ?_ ?_ ?_ <;> unfold T <;> rw [three] <;> decide +kernel
    rw [abs_of_pos ((by decide +kernel : (0 : ℚ) < 2^105).trans range.1)]
    exact range
  · have h := must (halfSign_corner high.le top (abs_le.mp ha).1 right)
    exfalso
    apply h.not_ge
    unfold T
    rw [seven]
    decide +kernel

end NumSpec.Edge
