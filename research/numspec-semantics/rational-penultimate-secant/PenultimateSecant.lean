namespace NumSpec.Edge

-- The next integer misses the box. The two floors leave a positive slope.
private theorem penSec_limits {r : ℚ} (step : r = 3/2^109 ∨ r = 5/2^109) :
    ∃ S : ℕ, 0 < r ∧ 10^32 / 2 ≤ (S : ℚ) ∧ 2/5 < r * (S + 1) ∧
      1 / (64 * 2^106) ≤ 1 - r * (5*S + 5/4) / 2 := by
  rcases step with rfl | rfl
  · exact ⟨86538280975580460475508272153668, by decide +kernel⟩
  · exact ⟨51922968585348276285304963292200, by decide +kernel⟩

private theorem penSec_bound {r x : ℚ} {S : ℕ} (hr : 0 < r)
    (large : 10^32 / 2 ≤ (S : ℚ)) (next : 2/5 < r * (S + 1))
    (num : x.num.natAbs < 10^32) (box : r * |x| ≤ 2/5) : |x| ≤ (S : ℚ) := by
  have below := lt_of_mul_lt_mul_left (box.trans_lt next) hr.le
  rw [abs_fraction] at below ⊢
  by_cases one : x.den = 1
  · rw [one, Nat.cast_one, div_one] at below ⊢
    have h : x.num.natAbs < S + 1 := by exact_mod_cast below
    exact_mod_cast Nat.le_of_lt_succ h
  have pos := x.den_pos
  have den : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
  apply le_trans _ large
  exact div_le_div₀ (by positivity) (by exact_mod_cast num.le) (by positivity) den

-- Keep the outer magnitude explicit in the error from varying the speed.
private theorem penSec_neighbor {s t y S : ℚ} (lt : s < t)
    (hs : |s| ≤ S) (ht : |t| ≤ S) (hy : |y| ≤ S) :
    threeG t y - threeG s y ≤ (t-s) * (2*S + |y|) := by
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
  have err : (speed t y - speed s y) * (s-y) ≤ (t-s) * (S + |y|) := by
    apply (le_abs_self _).trans
    rw [abs_mul]
    exact mul_le_mul lip ((abs_sub _ _).trans (add_le_add hs le_rfl)) (abs_nonneg _) step
  have top : speed t y ≤ S := max_le ht hy
  change speed t y * (t-y) - speed s y * (s-y) ≤ _
  linarith only [err, mul_le_mul_of_nonneg_left top step]

private theorem penSec_center {r a s t c S : ℚ} (hr : 0 < r)
    (slope : 1 / (64 * 2^106) ≤ 1 - r * (5*S + 5/4) / 2)
    (lt : s < t) (gap : 1 / 10^32 < t-s)
    (hs : |s| ≤ S) (ht : |t| ≤ S) (ha : |a| ≤ S) (hc : |c| ≤ S)
    (small : |a| < 5/4 ∨ |c| < 5/4) :
    1/2^219 ≤ H Paper.localFlux r (a,t,c) - H Paper.localFlux r (a,s,c) := by
  have step := sub_nonneg.mpr lt.le
  have outer : |a| + |c| ≤ S + 5/4 := by
    rcases small with h | h
    · rw [add_comm]
      exact add_le_add hc h.le
    · exact add_le_add ha h.le
  have both : 2 * (center214Delta a t c - center214Delta a s c) ≤ (t-s) * (5*S + 5/4) := by
    rw [center214_change]
    linarith only [penSec_neighbor lt hs ht ha, penSec_neighbor lt hs ht hc,
      mul_le_mul_of_nonneg_left outer step]
  change _ ≤ (t - r * center214Delta a t c) - (s - r * center214Delta a s c)
  calc
    1/2^219 ≤ (1 / 10^32 : ℚ) * (1 / (64 * 2^106)) := by decide +kernel
    _ ≤ (t-s) * (1 - r * (5*S + 5/4) / 2) := mul_le_mul gap.le slope (by positivity) step
    _ ≤ _ := by linarith only [mul_le_mul_of_nonneg_left both hr.le]

/-- A small outer state at either endpoint gives an exact gap at both exceptional steps. -/
theorem compactDyadic_penultimate_gap {r : ℚ} {u v : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 5/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (2/5) u) (bv : inBox r (2/5) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : (|u.1| < 5/4 ∨ |u.2.2| < 5/4) ∨ (|v.1| < 5/4 ∨ |v.2.2| < 5/4)) :
    1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
  obtain ⟨S, hr, large, next, slope⟩ := penSec_limits step
  have bounds {w : Triple ℚ} (hw : CompactDyadicStates w) (box : inBox r (2/5) w) :
      MarginState w.2.1 ∧ |w.1| ≤ (S : ℚ) ∧ |w.2.1| ≤ (S : ℚ) ∧ |w.2.2| ≤ (S : ℚ) := by
    have mid := hw.1 w.2.1 (by simp)
    exact ⟨⟨mid.1, mid.2, hw.2 _ (by simp)⟩,
      penSec_bound hr large next (hw.1 _ (by simp)).1 box.1,
      penSec_bound hr large next mid.1 box.2.1,
      penSec_bound hr large next (hw.1 _ (by simp)).1 box.2.2⟩
  obtain ⟨su, au, cu, du⟩ := bounds hu bu
  obtain ⟨sv, av, cv, dv⟩ := bounds hv bv
  have gap := (margin_spacing su sv lt).1
  rcases small with h | h
  · apply (penSec_center hr slope lt gap cu cv au du h).trans
    exact sub_le_sub (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl) le_rfl
  · apply (penSec_center hr slope lt gap cu cv av dv h).trans
    exact sub_le_sub le_rfl (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl)

end NumSpec.Edge
