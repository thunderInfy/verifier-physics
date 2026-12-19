namespace NumSpec.Edge

/-- One reduced state field, with the same bounds as in CompactDyadicStates. -/
abbrev MarginState (x : ℚ) : Prop :=
  x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ DyadicField x

private theorem margin_size {x : ℚ} (hx : MarginState x) : |x| < 10^32 :=
  (sharp_state hx.1).trans_lt (by norm_num)

private theorem margin_grid {x : ℚ} {d : ℕ} (hd : x.den ∣ d) :
    ∃ n : ℤ, x * d = (n : ℚ) := by
  obtain ⟨k, rfl⟩ := hd
  have eq := (eq_div_iff (by exact_mod_cast x.den_ne_zero)).mp (Rat.num_div_den x).symm
  exact ⟨x.num * k, by rw [Nat.cast_mul, ← mul_assoc, eq, Int.cast_mul, Int.cast_natCast]⟩

/-- At the finer grid one numerator still fits, leaving one unit for the gap. -/
theorem margin_spacing {s t : ℚ} (hs : MarginState s) (ht : MarginState t) (lt : s < t) :
    1 / 10^32 < t - s ∧ max |s| |t| ≤ 10^32 * (t - s) := by
  obtain ⟨i, hi⟩ := hs.2.2
  obtain ⟨j, hj⟩ := ht.2.2
  obtain ⟨d, ds, dt, endpoint⟩ :
      ∃ d : ℕ, s.den ∣ d ∧ t.den ∣ d ∧ (d = s.den ∨ d = t.den) := by
    rw [hi, hj]
    rcases le_total i j with h | h
    · exact ⟨2^j, pow_dvd_pow _ h, dvd_refl _, Or.inr rfl⟩
    · exact ⟨2^i, dvd_refl _, pow_dvd_pow _ h, Or.inl rfl⟩
  have pos : (0 : ℚ) < d := by
    rcases endpoint with rfl | rfl
    · exact_mod_cast s.den_pos
    · exact_mod_cast t.den_pos
  obtain ⟨m, hm⟩ := margin_grid ds
  obtain ⟨n, hn⟩ := margin_grid dt
  have gap : 1 / (d : ℚ) ≤ t - s := by
    have ord := mul_lt_mul_of_pos_right lt pos
    rw [hm, hn] at ord
    have ints : m < n := by exact_mod_cast ord
    rw [div_le_iff₀ pos, sub_mul, hm, hn]
    exact_mod_cast (show (1 : ℤ) ≤ n - m by omega)
  have small : (d : ℚ) < 10^32 := by
    rcases endpoint with rfl | rfl
    · exact_mod_cast hs.2.1
    · exact_mod_cast ht.2.1
  refine ⟨(one_div_lt_one_div_of_lt pos small).trans_le gap, ?_⟩
  have bounded {x : ℚ} (hx : MarginState x) (hd : d = x.den) :
      |x| ≤ (10^32 - 1) * (t - s) := by
    have num : (x.num.natAbs : ℚ) ≤ 10^32 - 1 := by
      rw [le_sub_iff_add_le]
      exact_mod_cast Nat.succ_le_of_lt hx.1
    rw [abs_fraction, ← hd]
    apply (div_le_div_of_nonneg_right num pos.le).trans
    rw [← mul_one_div]
    exact mul_le_mul_of_nonneg_left gap (by norm_num)
  have dist := abs_sub_abs_le_abs_sub t s
  have rev := abs_sub_abs_le_abs_sub s t
  rw [abs_of_pos (sub_pos.mpr lt)] at dist
  rw [abs_sub_comm, abs_of_pos (sub_pos.mpr lt)] at rev
  rcases endpoint with h | h
  · exact max_le (by linarith only [bounded hs h, lt]) (by linarith only [bounded hs h, dist])
  · exact max_le (by linarith only [bounded ht h, rev]) (by linarith only [bounded ht h, lt])

-- Combine the absolute and relative gaps without splitting on the size of B.
private theorem margin_weight {s t M : ℚ} (hs : MarginState s) (ht : MarginState t)
    (lt : s < t) (lo : max |s| |t| ≤ M) (hi : M < 10^32) :
    M^2 / (18 * 10^64) ≤ (t - s) * (M - max |s| |t| + (t - s)/2) / 4 := by
  obtain ⟨gap, rel⟩ := margin_spacing hs ht lt
  have combine {B h N : ℚ} (hn : 0 < N) (hb : 0 ≤ B) (bm : B ≤ M)
      (mh : M < N) (g : 1/N < h) (b : B ≤ N*h) :
      M^2 / (18 * N^2) ≤ h * (M - B + h/2) / 4 := by
    have big : M ≤ N^2 * h := by
      apply mh.le.trans
      linarith only [mul_le_mul_of_nonneg_left ((div_lt_iff₀ hn).mp g).le hn.le]
    rw [div_le_iff₀ (by positivity)]
    linarith only [pow_le_pow_left₀ hb b 2, mul_le_mul_of_nonneg_right big
      (sub_nonneg.mpr bm), sq_nonneg (M - B), sq_nonneg M]
  rw [show (10 : ℚ)^64 = (10^32)^2 by norm_num]
  exact combine (by positivity) ((abs_nonneg s).trans (le_max_left _ _)) lo hi gap rel

-- Remove the signed square centered at the left sonic point.
private theorem margin_residual {s t : ℚ} (y : ℚ) (lt : s < t) :
    4 * eval s y Paper.localFlux - (s + |y|) * |s + (|y|)| ≤
    4 * eval t y Paper.localFlux - (t + |y|) * |t + (|y|)| := by
  let f (x : ℚ) := 4 * eval x y Paper.localFlux - (x + |y|) * |x + (|y|)|
  have lo (x : ℚ) (hx : x ≤ -|y|) : speed x y = -x := by
    rw [speed, abs_of_nonpos (hx.trans (neg_nonpos.mpr (abs_nonneg y))),
      max_eq_left (le_neg.mpr hx)]
  have hi (x : ℚ) (hx : |y| ≤ x) : speed x y = x := by
    rw [speed, abs_of_nonneg ((abs_nonneg y).trans hx), max_eq_left hx]
  refine split_at (f := f) lt.le (-|y|) ?_ ?_
  · intro q hsq hq
    simp only [f, local_formula, lo s (hsq.trans hq), lo q hq,
      abs_of_nonpos (show s + |y| ≤ 0 by linarith),
      abs_of_nonpos (show q + |y| ≤ 0 by linarith)]
    linarith only [mul_nonneg (sub_nonneg.mpr hsq)
      (show 0 ≤ y + |y| by linarith [neg_abs_le y])]
  intro l hl hlt
  refine split_at (f := f) hlt |y| ?_ ?_
  · intro q hlq hq
    have mid (x : ℚ) (a : -|y| ≤ x) (b : x ≤ |y|) : speed x y = |y| :=
      max_eq_right (abs_le.mpr ⟨a, b⟩)
    simp only [f, local_formula, mid l hl (hlq.trans hq), mid q (hl.trans hlq) hq,
      abs_of_nonneg (show 0 ≤ l + |y| by linarith),
      abs_of_nonneg (show 0 ≤ q + |y| by linarith)]
    exact le_of_eq (by ring)
  · intro q hq hqt
    simp only [f, local_formula, hi q hq, hi t (hq.trans hqt),
      abs_of_nonneg (show 0 ≤ q + |y| by linarith [abs_nonneg y]),
      abs_of_nonneg (show 0 ≤ t + |y| by linarith [abs_nonneg y])]
    linarith only [mul_nonneg (sub_nonneg.mpr hqt)
      (show 0 ≤ q + t - y - |y| by linarith [le_abs_self y])]

private theorem margin_signed_square {s t k : ℚ} (lt : s < t) :
    (t - s) * (max (max |s| |t|) k - max |s| |t| + (t - s)/2) ≤
      (t + k) * |t + k| - (s + k) * |s + k| := by
  have pos (h : 0 ≤ s + k) :
      (t + k) * |t + k| - (s + k) * |s + k| = (t - s) * (s + t + 2*k) := by
    rw [abs_of_nonneg h, abs_of_nonneg (show 0 ≤ t + k by linarith)]
    ring
  rcases le_total (max |s| |t|) k with big | small
  · have hs := (abs_le.mp (le_max_left |s| |t|)).1
    rw [max_eq_right big, pos (by linarith)]
    exact mul_le_mul_of_nonneg_left (by linarith) (sub_nonneg.mpr lt.le)
  rw [max_eq_left small, sub_self, zero_add]
  rcases le_total 0 (s + k) with h | h
  · rw [pos h]
    exact mul_le_mul_of_nonneg_left (by linarith) (sub_nonneg.mpr lt.le)
  rw [abs_of_nonpos h]
  rcases le_total (t + k) 0 with ht | ht
  · rw [abs_of_nonpos ht]
    linarith only [mul_nonneg (sub_nonneg.mpr lt.le) (neg_nonneg.mpr ht), sq_nonneg (t-s)]
  rw [abs_of_nonneg ht]
  linarith only [sq_nonneg (s + t + 2*k)]

theorem margin_outer {s t y : ℚ} (hs : MarginState s) (ht : MarginState t)
    (hy : MarginState y) (lt : s < t) :
    let M := max (max |s| |t|) |y|
    M^2 / (18 * 10^64) ≤ eval t y Paper.localFlux - eval s y Paper.localFlux := by
  have top := max_lt (max_lt (margin_size hs) (margin_size ht)) (margin_size hy)
  apply (margin_weight hs ht lt (le_max_left _ _) top).trans
  linarith only [margin_residual y lt, margin_signed_square (k := |y|) lt]

private theorem margin_neighbor {s t y M : ℚ} (lt : s < t)
    (hs : |s| ≤ M) (ht : |t| ≤ M) (hy : |y| ≤ M) :
    threeG t y - threeG s y ≤ (t - s) * (2*M + |(s+t)/2|) := by
  have diff (x z : ℚ) : speed x y - speed z y ≤ |x - z| :=
    (max_sub_max_le_max |x| |y| |z| |y|).trans
      (max_le (abs_sub_abs_le_abs_sub x z) ((sub_self _).le.trans (abs_nonneg _)))
  have step := sub_nonneg.mpr lt.le
  have lip : |speed t y - speed s y| ≤ t - s := by
    have lo := diff s t
    have hi := diff t s
    rw [abs_sub_comm, abs_of_nonneg step] at lo
    rw [abs_of_nonneg step] at hi
    exact abs_le.mpr ⟨by linarith only [lo], hi⟩
  have err : (speed t y - speed s y) * ((s+t)/2 - y) ≤ (t-s) * (|(s+t)/2| + M) := by
    apply (le_abs_self _).trans
    rw [abs_mul]
    exact mul_le_mul lip ((abs_sub _ _).trans (add_le_add le_rfl hy)) (abs_nonneg _) step
  have avg : speed t y + speed s y ≤ M + M := add_le_add (max_le ht hy) (max_le hs hy)
  change speed t y * (t-y) - speed s y * (s-y) ≤ _
  linarith only [err, mul_le_mul_of_nonneg_left avg step]

private theorem margin_center_bound {s t a c r M : ℚ} (lt : s < t) (hr : 0 < r)
    (lo : max |s| |t| ≤ M) (ha : |a| ≤ M) (hc : |c| ≤ M) (box : r * M ≤ 1/3) :
    (t-s) * (M - max |s| |t| + (t-s)/2) ≤
      3*M * (H Paper.localFlux r (a,t,c) - H Paper.localFlux r (a,s,c)) := by
  obtain ⟨hs, ht⟩ := max_le_iff.mp lo
  have step := sub_nonneg.mpr lt.le
  have nonneg := (abs_nonneg s).trans hs
  have mid : |(s+t)/2| ≤ max |s| |t| - (t-s)/2 := by
    apply abs_le.mpr
    constructor
    · linarith only [(abs_le.mp (le_max_left |s| |t|)).1]
    · linarith only [(abs_le.mp (le_max_right |s| |t|)).2]
  have bound {y : ℚ} (hy : |y| ≤ M) :
      M * (r * (threeG t y - threeG s y)) ≤ 1/3 * ((t-s) * (2*M + |(s+t)/2|)) := by
    rw [← mul_assoc, mul_comm M r]
    exact (mul_le_mul_of_nonneg_left (margin_neighbor lt hs ht hy)
      (mul_nonneg hr.le nonneg)).trans (mul_le_mul_of_nonneg_right box (by positivity))
  rw [center_change]
  linarith only [bound ha, bound hc, mul_le_mul_of_nonneg_left mid step]

theorem margin_center {s t a c r : ℚ} (hs : MarginState s) (ht : MarginState t)
    (ha : MarginState a) (hc : MarginState c) (lt : s < t) (hr : 0 < r)
    (box : r * max (max |s| |t|) (max |a| |c|) ≤ 1/3) :
    let M := max (max |s| |t|) (max |a| |c|)
    M / (18 * 10^64) ≤ H Paper.localFlux r (a,t,c) - H Paper.localFlux r (a,s,c) := by
  let M := max (max |s| |t|) (max |a| |c|)
  have lo : max |s| |t| ≤ M := le_max_left _ _
  have top : M < 10^32 := max_lt (max_lt (margin_size hs) (margin_size ht))
    (max_lt (margin_size ha) (margin_size hc))
  have pos : 0 < M := by
    obtain ⟨u, v⟩ := max_le_iff.mp lo
    linarith only [lt, (abs_le.mp u).1, (abs_le.mp v).2]
  have bound := margin_center_bound lt hr lo (le_max_of_le_right (le_max_left _ _))
    (le_max_of_le_right (le_max_right _ _)) box
  have weight := margin_weight hs ht lt lo top
  apply le_of_mul_le_mul_left _ pos
  linarith only [bound, weight, sq_nonneg M]

end NumSpec.Edge
