namespace NumSpec.Edge

private theorem verdict214_reflect {p : ℕ} (hp : 214 ≤ p) (r a b c : ℚ) :
    center214J p r (-c) (-b) (-a) = -center214J p r a b c := by
  have flip (x y : ℚ) :
      evalRounded p (-y) (-x) Paper.localFlux = evalRounded p x y Paper.localFlux := by
    change RN p (verdictFluxPre p (-y) (-x)) = RN p (verdictFluxPre p x y)
    rw [verdictFluxPre, verdictFluxPre, neg_mul_neg, neg_mul_neg, abs_neg, abs_neg,
      neg_sub_neg, max_comm, add_comm]
  have odd := (RN_roundLaw p (by omega)).1
  unfold center214J center214D
  rw [flip, flip, ← neg_sub (evalRounded p b c Paper.localFlux) (evalRounded p a b Paper.localFlux),
    odd, mul_neg, odd]

private theorem verdict214_oriented {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) (box : r * max (max |s| |t|) (max |a| |c|) ≤ 1/3)
    (orient : 0 ≤ s+t) :
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  rcases le_or_gt (max |s| |t|) (max (max |s| |t|) (max |a| |c|) / 2) with far | near
  · exact center214_far hp ha hs ht hc lt hr box far
  · exact center214_near hp ha hs ht hc lt hr box near orient

private theorem verdict214_center {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (le : s ≤ t) (hr : 0 < r) (box : r * max (max |s| |t|) (max |a| |c|) ≤ 1/3) :
    HRounded p Paper.localFlux r (a,s,c) ≤ HRounded p Paper.localFlux r (a,t,c) := by
  rcases le.eq_or_lt with rfl | lt
  · exact le_rfl
  have changeJ : center214J p r a t c - center214J p r a s c ≤ t-s := by
    rcases le_or_gt 0 (s+t) with orient | rev
    · exact verdict214_oriented hp ha hs ht hc lt hr box orient
    have neg {x : ℚ} (hx : MarginState x) : MarginState (-x) := by
      simpa [MarginState, DyadicField] using hx
    have reflected := verdict214_oriented hp (neg hc) (neg ht) (neg hs) (neg ha)
      (neg_lt_neg lt) hr (by rwa [abs_neg, abs_neg, abs_neg, abs_neg, max_comm |t| |s|,
        max_comm |c| |a|]) (by linarith only [rev])
    rwa [verdict214_reflect hp, verdict214_reflect hp, neg_sub_neg, neg_sub_neg] at reflected
  change RN p (s - center214J p r a s c) ≤ RN p (t - center214J p r a t c)
  apply RN_monotone p (by omega)
  linarith only [changeJ]

/-- Move the center first, then increase both neighbors at the new center. -/
theorem compactDyadic_rounded_mono_214 {p : ℕ} (hp : 214 ≤ p) {r : ℚ} {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v) (hr : 0 < r)
    (bu : inBox r (1/3) u) (bv : inBox r (1/3) v) (ord : ordered u v) :
    HRounded p Paper.localFlux r u ≤ HRounded p Paper.localFlux r v := by
  have fields {w : Triple ℚ} (hw : CompactDyadicStates w) :
      ∀ x ∈ [w.1, w.2.1, w.2.2], MarginState x := by
    intro x hx
    exact ⟨(hw.1 x hx).1, (hw.1 x hx).2, hw.2 x hx⟩
  have a := fields hu u.1 (by simp)
  have c := fields hu u.2.2 (by simp)
  have t := fields hv v.2.1 (by simp)
  have box : r * max (max |u.2.1| |v.2.1|) (max |u.1| |u.2.2|) ≤ 1/3 := by
    simp only [mul_max_of_nonneg _ _ hr.le, max_le_iff]
    exact ⟨⟨bu.2.1, bv.2.1⟩, bu.1, bu.2.2⟩
  apply (verdict214_center hp a (fields hu u.2.1 (by simp)) t c ord.2.1 hr box).trans
  have left := (compactDyadic_flux_order hp a (fields hv v.1 (by simp)) t ord.1).1
  have right := (compactDyadic_flux_order hp c (fields hv v.2.2 (by simp)) t ord.2.2).2
  have mono := RN_monotone p (by omega)
  exact mono (sub_le_sub le_rfl (mono (mul_le_mul_of_nonneg_left
    (mono (sub_le_sub right left)) hr.le)))

/-- The step is unrestricted. A failed guard already excludes a refutation. -/
theorem compactDyadic_true_verdict_214 {p : ℕ} (hp : 214 ≤ p) {c : ℚ} (hc : c ≤ 1/3)
    {w : Witness} (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w ∧
    checkRounded p ⟨Paper.localFlux,c⟩ w = false ∧ check ⟨Paper.localFlux,c⟩ w = false := by
  have exactFalse : check ⟨Paper.localFlux,c⟩ w = false :=
    Bool.eq_false_iff.mpr fun hit => sound _ w hit ((local_holds_iff c).mpr hc)
  have roundedFalse : checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
    rw [checkRounded, decide_eq_false_iff_not]
    rintro ⟨hr, bu, bv, ord, drop⟩
    have widen {u : Triple ℚ} (h : inBox w.lam c u) : inBox w.lam (1/3) u :=
      ⟨h.1.trans hc, h.2.1.trans hc, h.2.2.trans hc⟩
    exact drop.not_ge (compactDyadic_rounded_mono_214 hp hu hv hr (widen bu) (widen bv) ord)
  exact ⟨roundedFalse.trans exactFalse.symm, roundedFalse, exactFalse⟩

/-- Sharp verdict agreement at each positive precision on compact dyadic witnesses. -/
theorem compactDyadic_verdict_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (lo : 1/4 ≤ c) (hi : c ≤ 1/3) :
    (∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ p :=
  ⟨compactDyadic_quarter_lower hp c lo,
    fun high _ hw => (compactDyadic_true_verdict_214 high hi hw.2.1 hw.2.2).1⟩

/-- Requiring compact dyadic states alone gives the same threshold. -/
theorem compactDyadic_states_verdict_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (lo : 1/4 ≤ c) (hi : c ≤ 1/3) :
    (∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ p :=
  ⟨fun agree => compactDyadic_quarter_lower hp c lo fun w hw => agree w hw.2.1 hw.2.2,
    fun high _ hu hv => (compactDyadic_true_verdict_214 high hi hu hv).1⟩

end NumSpec.Edge
