namespace NumSpec.Edge

-- When the distances are large, both viscosity terms point away from the neighbors.
private theorem eleven427_positive {r S a e d : ℚ} (hr : 0 < r) (scale : r*S = 13/32)
    (ha : |a| ≤ S) (he : |e| ≤ S) (hd : |d| ≤ S) (pos : 0 ≤ e)
    (small : |a| ≤ S/100 ∨ |e| ≤ S/100 ∨ |d| ≤ S/100)
    (far : 29/10*S < |e-a| + |e-d|) :
    |H Paper.localFlux r (a,e,d)| ≤ 19/32*S := by
  have hs := (abs_nonneg e).trans he
  have left := abs_sub e a
  have right := abs_sub e d
  have large : 89/100*S < e := by
    rw [abs_of_nonneg pos] at left right small
    rcases small with h | h | h
    · linarith only [left, right, h, hd, far, hs]
    · linarith only [left, right, ha, hd, h, far, hs]
    · linarith only [left, right, h, ha, far, hs]
  have term {y : ℚ} (hy : |y| ≤ S) (dist : 9/10*S < |e-y|) :
      89/100*S * |e-y| ≤ threeG e y := by
    have sign : 0 ≤ e-y := by
      by_contra! neg
      rw [abs_of_neg neg] at dist
      linarith only [dist, large, (abs_le.mp hy).2, hs]
    rw [threeG, abs_of_nonneg sign]
    exact mul_le_mul_of_nonneg_right
      (large.le.trans ((le_abs_self e).trans (le_max_left _ _))) sign
  have la := term ha (by linarith only [far, right, he, hd])
  have ld := term hd (by linarith only [far, left, he, ha])
  have sq := pow_le_pow_left₀ (abs_nonneg a) ha 2
  rw [sq_abs] at sq
  have lower : S^2 ≤ center214Delta a e d := by
    rw [center214Delta, local_eval, local_eval, g_flip a]
    linarith only [sq, sq_nonneg d, la, ld, mul_le_mul_of_nonneg_left far.le hs, sq_nonneg S]
  have upper : center214Delta a e d ≤ 2*S^2 := (abs_le.mp (highArithDiff ha he hd)).2
  have scaled := congrArg (fun x => x*S) scale
  change |e - r * center214Delta a e d| ≤ _
  have nonneg : 0 ≤ e - r * center214Delta a e d := by
    linarith only [large, scaled, mul_le_mul_of_nonneg_left upper hr.le, hs]
  rw [abs_of_nonneg nonneg]
  linarith only [(abs_le.mp he).2, scaled, mul_le_mul_of_nonneg_left lower hr.le]

private theorem eleven427_distance {r S a e d : ℚ} (hr : 0 < r) (scale : r*S = 13/32)
    (ha : |a| ≤ S) (he : |e| ≤ S) (hd : |d| ≤ S)
    (small : |a| ≤ S/100 ∨ |e| ≤ S/100 ∨ |d| ≤ S/100)
    (high : 19/32*S < |H Paper.localFlux r (a,e,d)|) :
    |e-a| + |e-d| ≤ 29/10*S := by
  by_contra! far
  apply high.not_ge
  rcases le_total 0 e with pos | neg
  · exact eleven427_positive hr scale ha he hd pos small far
  rw [← abs_neg, ← highGeom_reflect]
  apply eleven427_positive hr scale
  · simpa only [abs_neg] using hd
  · simpa only [abs_neg] using he
  · simpa only [abs_neg] using ha
  · exact neg_nonneg.mpr neg
  · simp only [abs_neg]
    exact or_assoc.mp (small.symm.imp_left Or.symm)
  · simpa only [neg_sub_neg, abs_sub_comm d e, abs_sub_comm a e, add_comm] using far

-- Expand at the endpoint with the high output, regardless of the other center's sign.
private theorem eleven427_neighbor {s t e y S : ℚ} (lt : s < t) (atEnd : e = s ∨ e = t)
    (hs : |s| ≤ S) (ht : |t| ≤ S) (hy : |y| ≤ S) :
    threeG t y - threeG s y ≤ (t-s) * (S + |e-y|) := by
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
  have err : (speed t y - speed s y) * (e-y) ≤ (t-s) * |e-y| := by
    apply (le_abs_self _).trans
    rw [abs_mul]
    exact mul_le_mul_of_nonneg_right lip (abs_nonneg _)
  change speed t y * (t-y) - speed s y * (s-y) ≤ _
  rcases atEnd with rfl | rfl
  · linarith only [err, mul_le_mul_of_nonneg_left (show speed t y ≤ S from max_le ht hy) step]
  · linarith only [err, mul_le_mul_of_nonneg_left (show speed s y ≤ S from max_le hs hy) step]

private theorem eleven427_sum {r S s t a e d : ℚ} (hr : 0 < r) (scale : r*S = 13/32)
    (tiny : 5/4 ≤ S/100) (low : 19/32*S < 2^104) (cap : 49/10*S < 2/r - 1/11)
    (lt : s < t) (hs : |s| ≤ S) (ht : |t| ≤ S) (atEnd : e = s ∨ e = t)
    (ha : |a| ≤ S) (he : |e| ≤ S) (hd : |d| ≤ S)
    (changed : (|a| < 5/4 ∨ |e| < 5/4 ∨ |d| < 5/4) ∧
      2^104 < |H Paper.localFlux r (a,e,d)|) :
    2 * (center214Delta a t d - center214Delta a s d) ≤ (t-s)*(2/r - 1/11) := by
  have small {x : ℚ} (h : |x| < 5/4) := h.le.trans tiny
  have dist := eleven427_distance hr scale ha he hd
    (changed.1.imp small (Or.imp small small)) (low.trans changed.2)
  have coeff : (S + |e-a|) + (S + |e-d|) ≤ 2/r - 1/11 := by
    exact le_trans (by linarith only [dist]) cap.le
  rw [center214_change]
  apply (add_le_add (eleven427_neighbor lt atEnd hs ht ha)
    (eleven427_neighbor lt atEnd hs ht hd)).trans
  rw [← mul_add]
  exact mul_le_mul_of_nonneg_left coeff (sub_nonneg.mpr lt.le)

/-- A small field and a large exact update at the same endpoint separate the centers. -/
theorem compactDyadic_427_eleven_gap {r : ℚ} {u v : Triple ℚ}
    (step : r = 11/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (13/32) u) (bv : inBox r (13/32) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (changed : ((|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) ∧
       2^104 < |H Paper.localFlux r u|) ∨
      ((|v.1| < 5/4 ∨ |v.2.1| < 5/4 ∨ |v.2.2| < 5/4) ∧
       2^104 < |H Paper.localFlux r v|)) :
    1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
  obtain ⟨S, hr, lower, scale, tiny, low, cap⟩ :
      ∃ S : ℚ, 0 < r ∧ 3/2^109 ≤ r ∧ r*S = 13/32 ∧ 5/4 ≤ S/100 ∧
        19/32*S < 2^104 ∧ 49/10*S < 2/r - 1/11 := by
    rw [step]
    exact ⟨13*2^106/44, by decide +kernel⟩
  have bounds {w : Triple ℚ} (hw : CompactDyadicStates w) (box : inBox r (13/32) w) :
      MarginState w.2.1 ∧ |w.1| ≤ S ∧ |w.2.1| ≤ S ∧ |w.2.2| ≤ S := by
    have fit {x : ℚ} (h : r*|x| ≤ 13/32) : |x| ≤ S :=
      le_of_mul_le_mul_left (h.trans_eq scale.symm) hr
    have mem : w.2.1 ∈ [w.1, w.2.1, w.2.2] := by simp
    exact ⟨⟨(hw.1 _ mem).1, (hw.1 _ mem).2, hw.2 _ mem⟩,
      fit box.1, fit box.2.1, fit box.2.2⟩
  obtain ⟨su, au, cu, du⟩ := bounds hu bu
  obtain ⟨sv, av, cv, dv⟩ := bounds hv bv
  have gap := (margin_spacing su sv lt).1
  have bound {a e d : ℚ} := eleven427_sum (a := a) (e := e) (d := d) hr scale tiny low cap lt cu cv
  rcases changed with h | h
  · apply (sec427_center hr lower lt gap (bound (.inl rfl) au cu du h)).trans
    exact sub_le_sub (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl) le_rfl
  · apply (sec427_center hr lower lt gap (bound (.inr rfl) av cv dv h)).trans
    exact sub_le_sub le_rfl (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl)

end NumSpec.Edge
