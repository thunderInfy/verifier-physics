namespace NumSpec.Edge

private theorem highGeom_outer {r a b d x y : ℚ} (pos : 0 < r) (ha : a ≤ x) (hd : d ≤ y) :
    H Paper.localFlux r (a,b,d) ≤ H Paper.localFlux r (x,b,y) :=
  sub_le_sub_left (mul_le_mul_of_nonneg_left
    (sub_le_sub (local_anti b hd) (local_mono b ha)) pos.le) b

-- On nonnegative centers the speed increases by at most the center increment.
private theorem highGeom_secant {s t z N c : ℚ} (hs : 0 ≤ s) (st : s ≤ t) (ht : t ≤ N)
    (hz : |z| ≤ N) (lo : -c ≤ z) (hc : 0 ≤ c) :
    g z t - g z s ≤ (2*N+c)*(t-s) := by
  have change : 0 ≤ speed t z - speed s z ∧ speed t z - speed s z ≤ t-s := by
    rw [speed, speed, abs_of_nonneg hs, abs_of_nonneg (hs.trans st)]
    exact ⟨sub_nonneg.mpr (max_le_max st le_rfl),
      (max_sub_max_le_max t |z| s |z|).trans
        (max_le le_rfl ((sub_self _).le.trans (sub_nonneg.mpr st)))⟩
  have upper : speed t z ≤ N := max_le (by rwa [abs_of_nonneg (hs.trans st)]) hz
  have offset : s-z ≤ N+c := by linarith only [st, ht, lo]
  have error := (mul_le_mul_of_nonneg_left offset change.1).trans
    (mul_le_mul_of_nonneg_right change.2 (add_nonneg (hs.trans (st.trans ht)) hc))
  unfold g
  linarith only [error, mul_le_mul_of_nonneg_right upper (sub_nonneg.mpr st)]

private theorem highGeom_center {r a d s t N : ℚ} (pos : 0 < r) (slope : r*(4*N+2) ≤ 2)
    (hs : 0 ≤ s) (st : s ≤ t) (ht : t ≤ N) (ha : |a| ≤ N) (hd : |d| ≤ N)
    (left : 2 < a) (right : |d| < 2) :
    H Paper.localFlux r (a,s,d) ≤ H Paper.localFlux r (a,t,d) := by
  have first := highGeom_secant hs st ht ha (c := 0) (by linarith only [left]) le_rfl
  have last := highGeom_secant hs st ht hd (abs_lt.mp right).1.le (by decide)
  have diff : 2 * (imbalance Paper.localFlux (a,t,d) - imbalance Paper.localFlux (a,s,d))
      ≤ (4*N+2)*(t-s) := by
    rw [center_increment]
    linarith only [first, last]
  unfold imbalance at diff
  simp only [H]
  linarith only [mul_le_mul_of_nonneg_left diff pos.le,
    mul_le_mul_of_nonneg_right slope (sub_nonneg.mpr st)]

-- A rounded tie transfers a strict lower bound to the other exact update.
private theorem highGeom_threshold {x y : ℚ} (large : 2^106 ≤ x)
    (tie : RN 429 x = RN 429 y) : 3*2^106/4 < y := by
  have mono := RN_monotone 429 (by decide)
  by_contra! low
  have h := (mono large).trans (tie.le.trans (mono low))
  exact (by decide +kernel : RN 429 (3*2^106/4) < RN 429 (2^106)).not_ge h

private theorem highGeom_lower {r a b d N : ℚ} (pos : 0 < r) (small : r*N ≤ 1/2)
    (size : N < 5*2^106/4) (ha : |a| ≤ N) (hb : |b| ≤ N) (hd : |d| ≤ N)
    (high : 3*2^106/4 < H Paper.localFlux r (a,b,d)) : 2^106/4 < b := by
  have top := high.trans_le (highGeom_outer pos (abs_le.mp ha).2 (abs_le.mp hd).2)
  have nonneg := (abs_nonneg b).trans hb
  simp only [H, local_formula, speed, abs_of_nonneg nonneg, max_eq_left hb,
    max_eq_right hb] at top
  linarith only [size, top, mul_le_mul_of_nonneg_right small (sub_nonneg.mpr (abs_le.mp hb).2)]

-- With a left neighbor at most two, even the upper corner falls short.
private theorem highGeom_left {r a b d N : ℚ} (pos : 0 < r) (small : r*N ≤ 1/2)
    (corner : N-r*(3*N^2-4*N-4)/4 < 2^106) (hb : b ≤ N) (hd : d ≤ N)
    (center : 2 ≤ b) (large : 2^106 ≤ H Paper.localFlux r (a,b,d)) : 2 < a := by
  by_contra! left
  have top := large.trans (highGeom_outer pos left hd)
  have nonneg : 0 ≤ b := by linarith only [center]
  simp only [H, local_formula, speed, abs_of_nonneg nonneg, abs_of_nonneg (nonneg.trans hb),
    abs_of_pos (by decide : (0 : ℚ) < 2), max_eq_right center, max_eq_right hb] at top
  have slope : 0 ≤ 1 - r*(2*b+4*N-4)/4 := by
    linarith only [small, pos, mul_le_mul_of_nonneg_left hb pos.le]
  linarith only [top, corner, mul_nonneg slope (sub_nonneg.mpr hb)]

private theorem highGeom_positive {r N : ℚ} {u v : Triple ℚ}
    (hr : r = 3/2^109) (hN : N = 10^32)
    (hu : |u.1| ≤ N ∧ |u.2.1| ≤ N ∧ |u.2.2| ≤ N)
    (hv : |v.1| ≤ N ∧ |v.2.1| ≤ N ∧ |v.2.2| ≤ N)
    (ord : ordered u v)
    (tie : RN 429 (H Paper.localFlux r u) = RN 429 (H Paper.localFlux r v))
    (exceptional : (2^106 ≤ H Paper.localFlux r u ∧ (|u.1| < 2 ∨ |u.2.2| < 2)) ∨
                   (2^106 ≤ H Paper.localFlux r v ∧ (|v.1| < 2 ∨ |v.2.2| < 2))) :
    H Paper.localFlux r u ≤ H Paper.localFlux r v := by
  have pos : 0 < r := by rw [hr]; decide +kernel
  have small : r*N ≤ 1/2 := by rw [hr, hN]; decide +kernel
  have size : N < 5*2^106/4 := by rw [hN]; decide +kernel
  have corner : N-r*(3*N^2-4*N-4)/4 < 2^106 := by rw [hr, hN]; decide +kernel
  have slope : r*(4*N+2) ≤ 2 := by rw [hr, hN]; decide +kernel
  have high : 3*2^106/4 < H Paper.localFlux r u := by
    rcases exceptional with h | h
    · exact (by decide +kernel : (3 : ℚ)*2^106/4 < 2^106).trans_le h.1
    · exact highGeom_threshold h.1 tie.symm
  have lower : 2 ≤ u.2.1 := (by decide +kernel : (2 : ℚ) ≤ 2^106/4).trans
    (highGeom_lower pos small size hu.1 hu.2.1 hu.2.2 high).le
  have move {a d : ℚ} := highGeom_center (a := a) (d := d) pos slope
    (le_trans (by decide : (0 : ℚ) ≤ 2) lower)
    ord.2.1 (abs_le.mp hv.2.1).2
  -- Move the center while the exceptional endpoint supplies both neighbors.
  rcases exceptional with ⟨large, tiny⟩ | ⟨large, tiny⟩
  · have left := highGeom_left pos small corner (abs_le.mp hu.2.1).2 (abs_le.mp hu.2.2).2
      lower large
    have right := tiny.resolve_left (left.le.trans (le_abs_self _)).not_gt
    exact (move hu.1 hu.2.2 left right).trans (highGeom_outer pos ord.1 ord.2.2)
  · have left := highGeom_left pos small corner (abs_le.mp hv.2.1).2 (abs_le.mp hv.2.2).2
      (lower.trans ord.2.1) large
    have right := tiny.resolve_left (left.le.trans (le_abs_self _)).not_gt
    exact (highGeom_outer pos ord.1 ord.2.2).trans (move hv.1 hv.2.2 left right)

private theorem highGeom_reflect (r : ℚ) (u : Triple ℚ) :
    H Paper.localFlux r (-u.2.2,-u.2.1,-u.1) = -H Paper.localFlux r u := by
  have flip (x y : ℚ) : eval (-y) (-x) Paper.localFlux = eval x y Paper.localFlux := by
    rw [local_formula, local_formula, speed, speed, abs_neg, abs_neg, max_comm]
    ring
  rcases u with ⟨a,b,d⟩
  simp only [H, flip]
  ring

/-- A high endpoint with a small neighbor prevents a rounded tie from hiding a drop. -/
theorem compactDyadic_high_order {r : ℚ} {u v : Triple ℚ}
    (hr : r = 3/2^109) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (ord : ordered u v)
    (tie : RN 429 (H Paper.localFlux r u) = RN 429 (H Paper.localFlux r v))
    (exceptional : (2^106 ≤ |H Paper.localFlux r u| ∧ (|u.1| < 2 ∨ |u.2.2| < 2)) ∨
                   (2^106 ≤ |H Paper.localFlux r v| ∧ (|v.1| < 2 ∨ |v.2.2| < 2))) :
    H Paper.localFlux r u ≤ H Paper.localFlux r v := by
  let N : ℚ := 10^32
  have bound {w : Triple ℚ} (hw : CompactDyadicStates w) :
      |w.1| ≤ N ∧ |w.2.1| ≤ N ∧ |w.2.2| ≤ N := by
    have size : ((10^32 - 1 : ℕ) : ℚ) ≤ N := by unfold N; decide +kernel
    exact ⟨(sharp_state (hw.1 _ (by simp)).1).trans size,
      (sharp_state (hw.1 _ (by simp)).1).trans size,
      (sharp_state (hw.1 _ (by simp)).1).trans size⟩
  have positive := highGeom_positive hr rfl (bound hu) (bound hv) ord tie
  have negative (h : (2^106 ≤ -H Paper.localFlux r v ∧ (|v.1| < 2 ∨ |v.2.2| < 2)) ∨
                     (2^106 ≤ -H Paper.localFlux r u ∧ (|u.1| < 2 ∨ |u.2.2| < 2))) :
      H Paper.localFlux r u ≤ H Paper.localFlux r v := by
    rw [← neg_le_neg_iff, ← highGeom_reflect, ← highGeom_reflect]
    apply highGeom_positive hr (show N = 10^32 from rfl)
    · simp only [abs_neg]
      exact ⟨(bound hv).2.2, (bound hv).2.1, (bound hv).1⟩
    · simp only [abs_neg]
      exact ⟨(bound hu).2.2, (bound hu).2.1, (bound hu).1⟩
    · exact ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩
    · simp only [highGeom_reflect, (RN_roundLaw 429 (by decide)).1, tie]
    · simp only [highGeom_reflect, abs_neg]
      exact h.imp (fun p => ⟨p.1, p.2.symm⟩) (fun p => ⟨p.1, p.2.symm⟩)
  rcases exceptional with ⟨large, tiny⟩ | ⟨large, tiny⟩
  · rcases le_total 0 (H Paper.localFlux r u) with h | h
    · rw [abs_of_nonneg h] at large
      exact positive (.inl ⟨large, tiny⟩)
    · rw [abs_of_nonpos h] at large
      exact negative (.inr ⟨large, tiny⟩)
  · rcases le_total 0 (H Paper.localFlux r v) with h | h
    · rw [abs_of_nonneg h] at large
      exact positive (.inr ⟨large, tiny⟩)
    · rw [abs_of_nonpos h] at large
      exact negative (.inl ⟨large, tiny⟩)

end NumSpec.Edge
