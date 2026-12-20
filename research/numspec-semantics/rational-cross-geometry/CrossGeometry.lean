namespace NumSpec.Edge

-- The center may start negative. Only its final magnitude needs to dominate.
private theorem crossGeom_secant {s t y M k : ℚ} (orient : |s| ≤ t)
    (ht : t ≤ M) (hy : |y| ≤ M) (hs : s ≤ k) (hk : 0 ≤ k) :
    g y t - g y s ≤ (M + k + |y|)*(t-s) := by
  have pos := (abs_nonneg s).trans orient
  have st := (le_abs_self s).trans orient
  have change : 0 ≤ speed t y - speed s y ∧ speed t y - speed s y ≤ t-s := by
    rw [speed, speed, abs_of_nonneg pos]
    exact ⟨sub_nonneg.mpr (max_le_max orient le_rfl),
      (max_sub_max_le_max t |y| |s| |y|).trans
        (max_le (sub_le_sub_left (le_abs_self s) t) ((sub_self _).le.trans (sub_nonneg.mpr st)))⟩
  have top : speed t y ≤ M := max_le (by rwa [abs_of_nonneg pos]) hy
  have offset : s-y ≤ k+|y| := by linarith only [hs, neg_abs_le y]
  have err := (mul_le_mul_of_nonneg_left offset change.1).trans
    (mul_le_mul_of_nonneg_right change.2 (add_nonneg hk (abs_nonneg y)))
  unfold g
  linarith only [err, mul_le_mul_of_nonneg_right top (sub_nonneg.mpr st)]

-- If the speed changes partway through the interval, its shorter rise offsets
-- the larger possible distance from the neighbor.
private theorem crossGeom_sharp {s t y M : ℚ} (hs : 0 ≤ s) (st : s ≤ t)
    (ht : t ≤ M) (hy : |y| ≤ M) (short : t ≤ 3*s) :
    g y t - g y s ≤ (M + 2*s)*(t-s) := by
  have gap := sub_nonneg.mpr st
  rcases le_total |y| s with low | high
  · have orient : |s| ≤ t := by rwa [abs_of_nonneg hs]
    exact (crossGeom_secant orient ht hy le_rfl hs).trans
      (mul_le_mul_of_nonneg_right (by linarith only [low]) gap)
  simp only [g, speed, abs_of_nonneg hs, abs_of_nonneg (hs.trans st), max_eq_right high]
  rcases le_total t |y| with above | below
  · rw [max_eq_right above]
    have cap : |y| ≤ M+2*s := by linarith only [hs, hy]
    linarith only [mul_le_mul_of_nonneg_right cap gap]
  rw [max_eq_left below]
  have factor : 0 ≤ |y|+2*s-t := by linarith only [high, short]
  have offset : s-y ≤ s+|y| := by linarith only [neg_abs_le y]
  linarith only [mul_nonneg (sub_nonneg.mpr high) factor,
    mul_le_mul_of_nonneg_left offset (sub_nonneg.mpr below),
    mul_le_mul_of_nonneg_right ht gap]

private theorem crossGeom_center {r B M e a d s t : ℚ} (pos : 0 < r)
    (scale : r*(16*B/3) = 2) (hB : 0 < B) (hM : M = 28*B/25) (he : e = B/100)
    (orient : |s| ≤ t) (lt : s < t) (ht : t ≤ M) (ha : |a| ≤ M) (hd : |d| ≤ M)
    (tiny : |a| ≤ e ∨ |d| ≤ e)
    (fall : H Paper.localFlux r (a,t,d) ≤ H Paper.localFlux r (a,s,d)) : B < s := by
  have lower : (16*B/3)*(t-s) ≤ (g a t - g a s) + (g d t - g d s) := by
    rw [← center_increment]
    apply le_of_mul_le_mul_left _ pos
    rw [← mul_assoc, scale]
    unfold imbalance
    simp only [H] at fall
    linarith only [fall]
  have gap := sub_pos.mpr lt
  have half : B/2 < s := by
    by_contra! low
    have aux {y : ℚ} (hy : |y| ≤ M) :=
      crossGeom_secant orient ht hy low (half_pos hB).le
    have sum : |a| + |d| ≤ M + e := by
      rcases tiny with h | h <;> linarith only [ha, hd, h]
    have bound : 16*B/3 ≤ 3*M+B+e := by
      apply le_of_mul_le_mul_right _ gap
      linarith only [lower, aux ha, aux hd, mul_le_mul_of_nonneg_right sum gap.le]
    linarith only [bound, hB, hM, he]
  have hs := ((half_pos hB).trans half).le
  have short : t ≤ 3*s := by linarith only [half, ht, hM, hB]
  have full {y : ℚ} (hy : |y| ≤ M) := crossGeom_sharp hs lt.le ht hy short
  have small {y : ℚ} (hy : |y| ≤ M) (h : |y| ≤ e) :
      g y t - g y s ≤ (M+s+e)*(t-s) :=
    (crossGeom_secant orient ht hy le_rfl hs).trans
      (mul_le_mul_of_nonneg_right (add_le_add_right h _) gap.le)
  have bound : 16*B/3 ≤ 2*M+3*s+e := by
    apply le_of_mul_le_mul_right _ gap
    rcases tiny with h | h
    · linarith only [lower, small ha h, full hd]
    · linarith only [lower, full ha, small hd h]
  linarith only [bound, hM, he, hB]

private theorem crossGeom_correction {r B M a b d : ℚ} (pos : 0 < r)
    (box : r*M = 21/50) (hM : M = 28*B/25) (hB : 0 < B)
    (ha : |a| ≤ M) (hb : |b| ≤ M) (hd : |d| ≤ M) (large : B < b) :
    -(B/2) < b - H Paper.localFlux r (a,b,d) := by
  have top := highGeom_outer (b := b) pos (abs_le.mp ha).2 (abs_le.mp hd).2
  have corner : b - H Paper.localFlux r (M,b,M) = r*M*(b-M) := by
    simp only [H, local_formula, speed, abs_of_nonneg ((abs_nonneg b).trans hb),
      max_eq_left hb, max_eq_right hb]
    ring
  apply lt_of_lt_of_le _ (sub_le_sub_left top b)
  rw [corner, box]
  linarith only [large, hM, hB]

private theorem crossGeom_positive {r B M e : ℚ} {u v : Triple ℚ} (pos : 0 < r)
    (scale : r*(16*B/3) = 2) (box : r*M = 21/50) (hB : 0 < B)
    (hM : M = 28*B/25) (he : e = B/100) (size : 5/4 ≤ e)
    (hu : |u.1| ≤ M ∧ |u.2.1| ≤ M ∧ |u.2.2| ≤ M)
    (hv : |v.1| ≤ M ∧ |v.2.1| ≤ M ∧ |v.2.2| ≤ M)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) (orient : |u.2.1| ≤ v.2.1)
    (small : (|u.1| < 5/4 ∨ |u.2.2| < 5/4) ∨ (|v.1| < 5/4 ∨ |v.2.2| < 5/4))
    (eq : H Paper.localFlux r u = H Paper.localFlux r v)
    (mixed : (|u.2.1 - H Paper.localFlux r u| ≤ B/2) ↔ ¬ (|v.2.1 - H Paper.localFlux r v| ≤ B/2)) :
    B/2 < |H Paper.localFlux r u| ∧ |H Paper.localFlux r u| < B := by
  have large : B < u.2.1 := by
    have center {a d : ℚ} (ha : |a| ≤ M) (hd : |d| ≤ M) (h : |a| < 5/4 ∨ |d| < 5/4) :=
      crossGeom_center pos scale hB hM he orient lt (abs_le.mp hv.2.1).2 ha hd
        (h.imp (fun p => p.le.trans size) (fun p => p.le.trans size))
    rcases small with h | h
    · exact center hu.1 hu.2.2 h ((highGeom_outer pos ord.1 ord.2.2).trans eq.ge)
    · exact center hv.1 hv.2.2 h (eq.ge.trans (highGeom_outer pos ord.1 ord.2.2))
  have cu := crossGeom_correction pos box hM hB hu.1 hu.2.1 hu.2.2 large
  have cv := crossGeom_correction pos box hM hB hv.1 hv.2.1 hv.2.2 (large.trans lt)
  rw [← eq] at cv mixed
  have left : |u.2.1 - H Paper.localFlux r u| ≤ B/2 := by
    by_contra bad
    have right := abs_le.mp (not_not.mp (mt mixed.mpr bad))
    exact bad (abs_le.mpr ⟨cu.le, (sub_le_sub_right lt.le _).trans right.2⟩)
  have right : B/2 < v.2.1 - H Paper.localFlux r u := by
    exact lt_of_not_ge fun h => mixed.mp left (abs_le.mpr ⟨cv.le, h⟩)
  have lo : B/2 < H Paper.localFlux r u := by linarith only [large, (abs_le.mp left).2]
  rw [abs_of_pos ((half_pos hB).trans lo)]
  exact ⟨lo, by linarith only [right, (abs_le.mp hv.2.1).2, hM, hB]⟩

/-- Equal local updates with corrections on opposite sides of the threshold
have common magnitude strictly between the threshold and its double. -/
theorem compactDyadic_cross_geometry {r : ℚ} {u v : Triple ℚ}
    (step : r = 3/2^109) (bu : inBox r (21/50) u) (bv : inBox r (21/50) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : (|u.1| < 5/4 ∨ |u.2.2| < 5/4) ∨ (|v.1| < 5/4 ∨ |v.2.2| < 5/4))
    (eq : H Paper.localFlux r u = H Paper.localFlux r v)
    (mixed : (|u.2.1 - H Paper.localFlux r u| ≤ 2^105) ↔ ¬ (|v.2.1 - H Paper.localFlux r v| ≤ 2^105)) :
    2^105 < |H Paper.localFlux r u| ∧ |H Paper.localFlux r u| < 2^106 := by
  let B : ℚ := 2^106
  let M := 28*B/25
  let e := B/100
  have pos : 0 < r := by rw [step]; decide +kernel
  have scale : r*(16*B/3) = 2 := by rw [step]; unfold B; decide +kernel
  have box : r*M = 21/50 := by rw [step]; unfold M B; decide +kernel
  have hB : 0 < B := by unfold B; decide +kernel
  have size : 5/4 ≤ e := by unfold e B; decide +kernel
  have half : (2 : ℚ)^105 = B/2 := by unfold B; decide +kernel
  rw [half] at mixed ⊢
  have bounds {w : Triple ℚ} (hw : inBox r (21/50) w) :
      |w.1| ≤ M ∧ |w.2.1| ≤ M ∧ |w.2.2| ≤ M := by
    have coord {x : ℚ} (h : r*|x| ≤ 21/50) := le_of_mul_le_mul_left (h.trans box.ge) pos
    exact ⟨coord hw.1, coord hw.2.1, coord hw.2.2⟩
  have hu := bounds bu
  have hv := bounds bv
  rcases le_total (-u.2.1) v.2.1 with h | h
  · exact crossGeom_positive pos scale box hB rfl rfl size hu hv ord lt
      (abs_le.mpr ⟨by linarith only [h], lt.le⟩) small eq mixed
  rw [eq, ← abs_neg, ← highGeom_reflect]
  apply crossGeom_positive (v := (-u.2.2,-u.2.1,-u.1)) pos scale box hB rfl rfl size
  · simp only [abs_neg]
    exact ⟨hv.2.2, hv.2.1, hv.1⟩
  · simp only [abs_neg]
    exact ⟨hu.2.2, hu.2.1, hu.1⟩
  · exact ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩
  · exact neg_lt_neg lt
  · rw [abs_neg]
    exact abs_le.mpr ⟨by simpa only [neg_neg] using lt.le, h⟩
  · simp only [abs_neg]
    exact small.symm.imp Or.symm Or.symm
  · rw [highGeom_reflect, highGeom_reflect, eq]
  · simp only [highGeom_reflect, neg_sub_neg, abs_sub_comm (H Paper.localFlux r v),
      abs_sub_comm (H Paper.localFlux r u)]
    exact ⟨fun hv' hu' => mixed.mp hu' hv', fun hu' => not_not.mp (mt mixed.mpr hu')⟩

end NumSpec.Edge
