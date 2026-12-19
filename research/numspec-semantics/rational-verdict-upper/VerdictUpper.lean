namespace NumSpec.Edge

private theorem verdict_budget {m : ℚ} (hm : 0 ≤ m) :
    81 * (1/(2:ℚ)^219) * m ≤ m / 10^64 := by
  have small : (81 : ℚ) * 10^64 < 2^219 := by decide +kernel
  rw [← mul_div_assoc, mul_one, div_mul_eq_mul_div, mul_comm 81,
    div_le_div_iff₀ (by positivity) (by positivity), mul_assoc]
  exact mul_le_mul_of_nonneg_left small.le hm

-- The two endpoint errors are charged before the common monotone rounding.
private theorem verdict_compare {p : ℕ} (hp : 219 ≤ p) {x y u v e : ℚ}
    (left : |u-x| ≤ e) (right : |v-y| ≤ e) (gap : 2*e ≤ y-x) :
    RN p u ≤ RN p v := by
  apply RN_monotone p (by omega)
  linarith only [(abs_le.mp left).2, (abs_le.mp right).1, gap]

private theorem verdict_flux_order {p : ℕ} (hp : 219 ≤ p) {s t y : ℚ}
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y) (le : s ≤ t) :
    evalRounded p s y Paper.localFlux ≤ evalRounded p t y Paper.localFlux ∧
    evalRounded p y t Paper.localFlux ≤ evalRounded p y s Paper.localFlux := by
  rcases le.eq_or_lt with rfl | lt
  · exact ⟨le_rfl, le_rfl⟩
  let M := max (max |s| |t|) |y|
  have sm : |s| ≤ M := le_max_of_le_left (le_max_left _ _)
  have tm : |t| ≤ M := le_max_of_le_left (le_max_right _ _)
  have ym : |y| ≤ M := le_max_right _ _
  have err {x z : ℚ} (hx : |x| ≤ M) (hz : |z| ≤ M) :=
    verdict_flux_pre_error hp (RN_relative p (by omega)) hx hz
  have cost : 2 * (81/16 * (1/(2:ℚ)^219) * M^2) ≤ M^2 / (8 * 10^64) := by
    linarith only [verdict_budget (sq_nonneg M)]
  constructor
  · exact verdict_compare hp (err sm ym) (err tm ym) (cost.trans (margin_outer hs ht hy lt))
  · have neg {x : ℚ} (hx : MarginState x) : MarginState (-x) := by
      simpa [MarginState, DyadicField] using hx
    have reflect (x : ℚ) : eval y x Paper.localFlux = eval (-x) (-y) Paper.localFlux := by
      rw [local_formula, local_formula, speed, speed, abs_neg, abs_neg, max_comm]
      ring
    have gap := margin_outer (neg ht) (neg hs) (neg hy) (neg_lt_neg lt)
    simp only [abs_neg, max_comm |t| |s|, ← reflect] at gap
    exact verdict_compare hp (err ym tm) (err ym sm) (cost.trans gap)

private theorem verdict_center_order {p : ℕ} (hp : 219 ≤ p) {a c s t r : ℚ}
    (ha : MarginState a) (hc : MarginState c) (hs : MarginState s) (ht : MarginState t)
    (le : s ≤ t) (hr : 0 < r) (box : r * max (max |s| |t|) (max |a| |c|) ≤ 1/3) :
    HRounded p Paper.localFlux r (a,s,c) ≤ HRounded p Paper.localFlux r (a,t,c) := by
  rcases le.eq_or_lt with rfl | lt
  · exact le_rfl
  let M := max (max |s| |t|) (max |a| |c|)
  have sm : |s| ≤ M := le_max_of_le_left (le_max_left _ _)
  have tm : |t| ≤ M := le_max_of_le_left (le_max_right _ _)
  have am : |a| ≤ M := le_max_of_le_right (le_max_left _ _)
  have cm : |c| ≤ M := le_max_of_le_right (le_max_right _ _)
  have err {x : ℚ} (hx : |x| ≤ M) :=
    verdict_update_pre_error hp (RN_relative p (by omega)) am hx cm hr box
  have cost : 2 * (27/4 * (1/(2:ℚ)^219) * M) ≤ M / (6 * 10^64) := by
    linarith only [verdict_budget ((abs_nonneg s).trans sm)]
  exact verdict_compare hp (err sm) (err tm)
    (cost.trans (margin_center hs ht ha hc lt hr box))

/-- Move the center first, then both outside states with that center fixed. -/
theorem compactDyadic_rounded_mono {p : ℕ} (hp : 219 ≤ p) {r : ℚ} {u v : Triple ℚ}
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
  apply (verdict_center_order hp a c (fields hu u.2.1 (by simp)) t ord.2.1 hr box).trans
  have left := (verdict_flux_order hp a (fields hv v.1 (by simp)) t ord.1).1
  have right := (verdict_flux_order hp c (fields hv v.2.2 (by simp)) t ord.2.2).2
  have mono := RN_monotone p (by omega)
  exact mono (sub_le_sub le_rfl (mono (mul_le_mul_of_nonneg_left
    (mono (sub_le_sub right left)) hr.le)))

/-- On the true side of the CFL boundary both checkers return false. -/
theorem compactDyadic_true_verdict {p : ℕ} (hp : 219 ≤ p) {c : ℚ} (hc : c ≤ 1/3)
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
    exact drop.not_ge (compactDyadic_rounded_mono hp hu hv hr (widen bu) (widen bv) ord)
  exact ⟨roundedFalse.trans exactFalse.symm, roundedFalse, exactFalse⟩

end NumSpec.Edge
