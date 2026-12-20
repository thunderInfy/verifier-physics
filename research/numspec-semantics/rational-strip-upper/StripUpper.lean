namespace NumSpec.Edge

private theorem stripUpper_oriented {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r)
    (box : r * max (max |s| |t|) (max |a| |c|) ≤ (10:ℚ)^32/(3*10^32-2))
    (orient : 0 ≤ s+t) :
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  rcases le_or_gt (max |s| |t|) (max (max |s| |t|) (max |a| |c|) / 2) with far | near
  · have cap : (10:ℚ)^32/(3*10^32-2) ≤ 33335/100000 := by decide +kernel
    exact strip214_far hp ha hs ht hc lt hr (box.trans cap) far
  refine strip214_near hp ?_ ha hs ht hc lt hr box near orient
  intro r' a' s' t' c' ia is' it ic step lo hi high left right sa sc pos bound spacing
  apply strip214_integer hp ia is' it ic step lo hi high left right sa sc pos bound spacing
  intro unit few
  exact strip214_quarters hp ia is' it ic unit lo hi high left right sa sc few

private theorem stripUpper_center {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (le : s ≤ t) (hr : 0 < r)
    (box : r * max (max |s| |t|) (max |a| |c|) ≤ (10:ℚ)^32/(3*10^32-2)) :
    HRounded p Paper.localFlux r (a,s,c) ≤ HRounded p Paper.localFlux r (a,t,c) := by
  rcases le.eq_or_lt with rfl | lt
  · exact le_rfl
  have changeJ : center214J p r a t c - center214J p r a s c ≤ t-s := by
    rcases le_or_gt 0 (s+t) with orient | rev
    · exact stripUpper_oriented hp ha hs ht hc lt hr box orient
    have neg {x : ℚ} (hx : MarginState x) : MarginState (-x) := by
      simpa [MarginState, DyadicField] using hx
    have reflected := stripUpper_oriented hp (neg hc) (neg ht) (neg hs) (neg ha)
      (neg_lt_neg lt) hr (by rwa [abs_neg, abs_neg, abs_neg, abs_neg, max_comm |t| |s|,
        max_comm |c| |a|]) (by linarith only [rev])
    rwa [verdict214_reflect hp, verdict214_reflect hp, neg_sub_neg, neg_sub_neg] at reflected
  change RN p (s - center214J p r a s c) ≤ RN p (t - center214J p r a t c)
  apply RN_monotone p (by omega)
  linarith only [changeJ]

/-- Increase the center first and then both neighbors within the closed box. -/
theorem compactDyadic_strip_rounded_mono {p : ℕ} (hp : 214 ≤ p) {r : ℚ} {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v) (hr : 0 < r)
    (bu : inBox r ((10:ℚ)^32/(3*10^32-2)) u) (bv : inBox r ((10:ℚ)^32/(3*10^32-2)) v)
    (ord : ordered u v) :
    HRounded p Paper.localFlux r u ≤ HRounded p Paper.localFlux r v := by
  have fields {w : Triple ℚ} (hw : CompactDyadicStates w) :
      ∀ x ∈ [w.1, w.2.1, w.2.2], MarginState x := by
    intro x hx
    exact ⟨(hw.1 x hx).1, (hw.1 x hx).2, hw.2 x hx⟩
  have a := fields hu u.1 (by simp)
  have c := fields hu u.2.2 (by simp)
  have t := fields hv v.2.1 (by simp)
  have box : r * max (max |u.2.1| |v.2.1|) (max |u.1| |u.2.2|) ≤ (10:ℚ)^32/(3*10^32-2) := by
    simp only [mul_max_of_nonneg _ _ hr.le, max_le_iff]
    exact ⟨⟨bu.2.1, bv.2.1⟩, bu.1, bu.2.2⟩
  apply (stripUpper_center hp a (fields hu u.2.1 (by simp)) t c ord.2.1 hr box).trans
  have left := (compactDyadic_flux_order hp a (fields hv v.1 (by simp)) t ord.1).1
  have right := (compactDyadic_flux_order hp c (fields hv v.2.2 (by simp)) t ord.2.2).2
  have mono := RN_monotone p (by omega)
  exact mono (sub_le_sub le_rfl (mono (mul_le_mul_of_nonneg_left
    (mono (sub_le_sub right left)) hr.le)))

/-- A rounded refutation is impossible for any rational step through the endpoint. -/
theorem compactDyadic_strip_rounded_false {p : ℕ} (hp : 214 ≤ p) {c : ℚ}
    (hc : c ≤ (10:ℚ)^32/(3*10^32-2)) {w : Witness}
    (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  rw [checkRounded, decide_eq_false_iff_not]
  rintro ⟨hr, bu, bv, ord, drop⟩
  have widen {z : Triple ℚ} (h : inBox w.lam c z) :
      inBox w.lam ((10:ℚ)^32/(3*10^32-2)) z :=
    ⟨h.1.trans hc, h.2.1.trans hc, h.2.2.trans hc⟩
  exact drop.not_ge (compactDyadic_strip_rounded_mono hp hu hv hr (widen bu) (widen bv) ord)

end NumSpec.Edge
