namespace NumSpec.Edge

-- The last grid point, mesh and three bounds on the sum of the secant coefficients.
private theorem sec427_limits {r L : ℚ}
    (step : (r = 3/2^109 ∧ L = 5/2) ∨
      ((r = 5/2^109 ∨ r = 6/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109 ∨ r = 11/2^109) ∧
        L = 5/4)) :
    ∃ (q n : ℕ) (S h : ℚ), (∃ j : ℕ, q = 2^j) ∧
      3/2^109 ≤ r ∧ 0 < (q : ℚ) ∧ h*q = 1 ∧ S*q = n ∧
      10^32/(2*q) < S-h ∧ r*S ≤ 2/5 ∧ 2/5 < r*(S+h) ∧
      4*S + 2*L ≤ 2/r - 1/11 ∧ 2*S ≤ 2/r - 1/11 ∧
      5*S - 3*h + L ≤ 2/r - 1/11 := by
  rcases step with ⟨rfl, rfl⟩ | ⟨rfl | rfl | rfl | rfl | rfl, rfl⟩
  · exact ⟨1, 86538280975580460475508272153668, 86538280975580460475508272153668,
      1, ⟨0, rfl⟩, by decide +kernel⟩
  · exact ⟨1, 51922968585348276285304963292200, 51922968585348276285304963292200,
      1, ⟨0, rfl⟩, by decide +kernel⟩
  · exact ⟨2, 86538280975580460475508272153668, 86538280975580460475508272153668/2,
      1/2, ⟨1, rfl⟩, by decide +kernel⟩
  · exact ⟨2, 74175669407640394693292804703144, 74175669407640394693292804703144/2,
      1/2, ⟨1, rfl⟩, by decide +kernel⟩
  · exact ⟨2, 57692187317053640317005514769112, 57692187317053640317005514769112/2,
      1/2, ⟨1, rfl⟩, by decide +kernel⟩
  · exact ⟨4, 94405397427905956882372660531274, 94405397427905956882372660531274/4,
      1/4, ⟨2, rfl⟩, by decide +kernel⟩

private theorem sec427_grid {x r S h : ℚ} {q n : ℕ}
    (grid : ∃ j : ℕ, q = 2^j) (hr : 0 < r) (hq : 0 < (q : ℚ))
    (mesh : h*q = 1) (top : S*q = n) (large : 10^32/(2*q) < S-h)
    (next : 2/5 < r*(S+h)) (hx : MarginState x) (box : r*|x| ≤ 2/5) :
    |x| ≤ S ∧ (|x| = S ∨ |x| ≤ S-h) := by
  have hp : 0 < h := pos_of_mul_pos_left (mesh.symm ▸ zero_lt_one : 0 < h*(q : ℚ)) hq.le
  suffices split : |x| = S ∨ |x| ≤ S-h from
    ⟨split.elim Eq.le (fun b => b.trans (sub_le_self _ hp.le)), split⟩
  obtain ⟨i, hi⟩ := hx.2.2
  obtain ⟨j, hj⟩ := grid
  rcases le_or_gt i j with le | gt
  · obtain ⟨z, hz⟩ := margin_grid (show x.den ∣ q by
      rw [hi, hj]
      exact pow_dvd_pow _ le)
    have scaled : |x| * q = (|z| : ℤ) := by
      rw [Int.cast_abs, ← hz, abs_mul, abs_of_pos hq]
    have below := lt_of_mul_lt_mul_left (box.trans_lt next) hr.le
    have upper := mul_lt_mul_of_pos_right below hq
    rw [scaled, add_mul, top, mesh] at upper
    have ints : |z| < (n : ℤ) + 1 := by exact_mod_cast upper
    rcases (show |z| ≤ (n : ℤ) by omega).eq_or_lt with eq | lt
    · left
      apply mul_right_cancel₀ hq.ne'
      rw [scaled, top, eq, Int.cast_natCast]
    · right
      apply le_of_mul_le_mul_right _ hq
      rw [scaled, sub_mul, top, mesh]
      exact_mod_cast (show |z| ≤ (n : ℤ) - 1 by omega)
  · right
    have den : 2*q ≤ x.den := by
      rw [hi, hj, mul_comm, ← pow_succ]
      exact Nat.pow_le_pow_right (by decide) gt
    rw [abs_fraction]
    exact (div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)).trans large.le

-- Expand at whichever center has smaller magnitude.
private theorem sec427_neighbor {s t y S : ℚ} (lt : s < t)
    (hs : |s| ≤ S) (ht : |t| ≤ S) (hy : |y| ≤ S) :
    threeG t y - threeG s y ≤ (t-s) * (S + min |s| |t| + |y|) := by
  have diff (x z : ℚ) : speed x y - speed z y ≤ |x-z| :=
    (max_sub_max_le_max |x| |y| |z| |y|).trans
      (max_le (abs_sub_abs_le_abs_sub x z) ((sub_self _).le.trans (abs_nonneg _)))
  have step := sub_nonneg.mpr lt.le
  have lip : |speed t y - speed s y| ≤ t-s := by
    have lo := diff s t
    have hi := diff t s
    rw [abs_sub_comm, abs_of_nonneg step] at lo
    rw [abs_of_nonneg step] at hi
    exact abs_le.mpr ⟨by linarith only [lo], hi⟩
  have err (e : ℚ) : (speed t y - speed s y) * (e-y) ≤ (t-s) * (|e| + |y|) := by
    apply (le_abs_self _).trans
    rw [abs_mul]
    exact mul_le_mul lip (abs_sub _ _) (abs_nonneg _) step
  change speed t y * (t-y) - speed s y * (s-y) ≤ _
  rcases le_total |s| |t| with le | le
  · rw [min_eq_left le]
    linarith only [err s, mul_le_mul_of_nonneg_left (show speed t y ≤ S from max_le ht hy) step]
  · rw [min_eq_right le]
    linarith only [err t, mul_le_mul_of_nonneg_left (show speed s y ≤ S from max_le hs hy) step]

private theorem sec427_fixed {s t y S : ℚ} (hs : |s| ≤ S) (ht : |t| ≤ S) (hy : |y| ≤ S)
    (edge : |y| = S ∨ min |s| |t| = S) :
    threeG t y - threeG s y = (t-s)*S := by
  have fixed {x : ℚ} (hx : |x| ≤ S) (lo : min |s| |t| ≤ |x|) : max |x| |y| = S := by
    apply le_antisymm (max_le hx hy)
    rcases edge with eq | eq
    · exact eq.ge.trans (le_max_right _ _)
    · exact eq.ge.trans (lo.trans (le_max_left _ _))
  rw [threeG, threeG, fixed ht (min_le_right _ _), fixed hs (min_le_left _ _)]
  ring

private theorem sec427_sum {s t a d S h L K : ℚ} (lt : s < t)
    (hs : |s| ≤ S ∧ (|s| = S ∨ |s| ≤ S-h))
    (ht : |t| ≤ S ∧ (|t| = S ∨ |t| ≤ S-h))
    (ha : |a| ≤ S ∧ (|a| = S ∨ |a| ≤ S-h))
    (hd : |d| ≤ S ∧ (|d| = S ∨ |d| ≤ S-h))
    (mid : 4*S + 2*L ≤ K) (edge : 2*S ≤ K) (outer : 5*S - 3*h + L ≤ K)
    (small : |a| < L ∨ min |s| |t| < L ∨ |d| < L) :
    2 * (center214Delta a t d - center214Delta a s d) ≤ (t-s)*K := by
  rw [center214_change]
  have step := sub_nonneg.mpr lt.le
  have bound {y B : ℚ} (hy : |y| ≤ S) (coeff : S + min |s| |t| + |y| ≤ B) :
      threeG t y - threeG s y ≤ (t-s)*B :=
    (sec427_neighbor lt hs.1 ht.1 hy).trans (mul_le_mul_of_nonneg_left coeff step)
  by_cases center : min |s| |t| < L
  · have both {y : ℚ} (hy : |y| ≤ S) : threeG t y - threeG s y ≤ (t-s)*(2*S+L) :=
      bound hy (by linarith only [hy, center])
    linarith only [both ha.1, both hd.1, mul_le_mul_of_nonneg_left mid step]
  have split : min |s| |t| = S ∨ min |s| |t| ≤ S-h := by
    rcases le_total |s| |t| with le | le
    · rw [min_eq_left le]
      exact hs.2
    · rw [min_eq_right le]
      exact ht.2
  rcases split with eq | below
  · rw [sec427_fixed hs.1 ht.1 ha.1 (.inr eq), sec427_fixed hs.1 ht.1 hd.1 (.inr eq)]
    linarith only [mul_le_mul_of_nonneg_left edge step]
  have near {y : ℚ} (hy : |y| ≤ S) (low : |y| < L) :
      threeG t y - threeG s y ≤ (t-s)*(2*S-h+L) :=
    bound hy (by linarith only [below, low])
  have far {y : ℚ} (hy : |y| ≤ S ∧ (|y| = S ∨ |y| ≤ S-h)) :
      threeG t y - threeG s y ≤ (t-s)*(3*S-2*h) := by
    rcases hy.2 with eq | low
    · rw [sec427_fixed hs.1 ht.1 hy.1 (.inl eq)]
      exact mul_le_mul_of_nonneg_left (by
        linarith only [below, le_min (abs_nonneg s) (abs_nonneg t)]) step
    exact bound hy.1 (by linarith only [below, low])
  have total := mul_le_mul_of_nonneg_left outer step
  rcases small with low | low | low
  · linarith only [near ha.1 low, far hd, total]
  · exact (center low).elim
  · linarith only [far ha, near hd.1 low, total]

private theorem sec427_center {r s t a d : ℚ} (hr : 0 < r) (lower : 3/2^109 ≤ r)
    (lt : s < t) (gap : 1/10^32 < t-s)
    (both : 2 * (center214Delta a t d - center214Delta a s d) ≤ (t-s)*(2/r - 1/11)) :
    1/2^219 ≤ H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) := by
  have scale : r*((t-s)*(2/r - 1/11)) = (t-s)*(2-r/11) := by
    field_simp
  have change := mul_le_mul_of_nonneg_left both hr.le
  rw [scale] at change
  change _ ≤ (t - r * center214Delta a t d) - (s - r * center214Delta a s d)
  calc
    1/2^219 ≤ (1/10^32 : ℚ) * (3/2^109) / 22 := by decide +kernel
    _ ≤ (t-s)*r/22 := div_le_div_of_nonneg_right
      (mul_le_mul gap.le lower (by positivity) (sub_nonneg.mpr lt.le)) (by decide)
    _ ≤ _ := by linarith only [change]

/-- A small field at either endpoint separates exact updates at six dyadic steps. -/
theorem compactDyadic_427_gap {r L : ℚ} {u v : Triple ℚ}
    (step : (r = 3/2^109 ∧ L = 5/2) ∨
      ((r = 5/2^109 ∨ r = 6/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109 ∨ r = 11/2^109) ∧
        L = 5/4))
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (2/5) u) (bv : inBox r (2/5) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : (|u.1| < L ∨ |u.2.1| < L ∨ |u.2.2| < L) ∨
             (|v.1| < L ∨ |v.2.1| < L ∨ |v.2.2| < L)) :
    1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
  obtain ⟨q, n, S, h, grid, lower, hq, mesh, top, large, _, next, mid, edge, outer⟩ :=
    sec427_limits step
  have hr : 0 < r := lt_of_lt_of_le (by decide +kernel) lower
  let fits (x : ℚ) := |x| ≤ S ∧ (|x| = S ∨ |x| ≤ S-h)
  have bounds {w : Triple ℚ} (hw : CompactDyadicStates w) (box : inBox r (2/5) w) :
      MarginState w.2.1 ∧ fits w.1 ∧ fits w.2.1 ∧ fits w.2.2 := by
    have field (x : ℚ) (mem : x ∈ [w.1, w.2.1, w.2.2]) : MarginState x :=
      ⟨(hw.1 x mem).1, (hw.1 x mem).2, hw.2 x mem⟩
    have fit (x : ℚ) (mem : x ∈ [w.1, w.2.1, w.2.2]) (b : r*|x| ≤ 2/5) : fits x :=
      sec427_grid grid hr hq mesh top large next (field x mem) b
    exact ⟨field _ (by simp), fit _ (by simp) box.1, fit _ (by simp) box.2.1,
      fit _ (by simp) box.2.2⟩
  obtain ⟨su, au, cu, du⟩ := bounds hu bu
  obtain ⟨sv, av, cv, dv⟩ := bounds hv bv
  have gap := (margin_spacing su sv lt).1
  rcases small with low | low
  · apply (sec427_center hr lower lt gap (sec427_sum lt cu cv au du mid edge outer
      (low.imp_right (Or.imp_left (lt_of_le_of_lt (min_le_left _ _)))))).trans
    exact sub_le_sub (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl) le_rfl
  · apply (sec427_center hr lower lt gap (sec427_sum lt cu cv av dv mid edge outer
      (low.imp_right (Or.imp_left (lt_of_le_of_lt (min_le_right _ _)))))).trans
    exact sub_le_sub le_rfl (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl)

end NumSpec.Edge
