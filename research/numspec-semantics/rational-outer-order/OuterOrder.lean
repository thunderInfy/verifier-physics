namespace NumSpec.Edge

/-- The rounded local flux increases weakly on the left and decreases weakly on the right. -/
theorem compactDyadic_flux_order {p : ℕ} (hp : 214 ≤ p) {s t y : ℚ}
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y) (le : s ≤ t) :
    evalRounded p s y Paper.localFlux ≤ evalRounded p t y Paper.localFlux ∧
    evalRounded p y t Paper.localFlux ≤ evalRounded p y s Paper.localFlux :=
  flux214_order hp (flux214_error hp) (flux214_exact hp) hs ht hy le

/-- With a common center the rounded update needs only positivity of the rational step. -/
theorem compactDyadic_outer_mono {p : ℕ} (hp : 214 ≤ p) {r : ℚ} {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v) (hr : 0 < r)
    (ord : ordered u v) (center : u.2.1 = v.2.1) :
    HRounded p Paper.localFlux r u ≤ HRounded p Paper.localFlux r v := by
  have fields {w : Triple ℚ} (hw : CompactDyadicStates w) :
      ∀ x ∈ [w.1, w.2.1, w.2.2], MarginState x := by
    intro x hx
    exact ⟨(hw.1 x hx).1, (hw.1 x hx).2, hw.2 x hx⟩
  rcases u with ⟨a, b, c⟩
  rcases v with ⟨d, f, e⟩
  change b = f at center
  subst f
  exact flux214_outer hp (flux214_error hp) (flux214_exact hp)
    (fields hu a (by simp)) (fields hu b (by simp)) (fields hu c (by simp))
    (fields hv d (by simp)) (fields hv e (by simp)) ord.1 ord.2.2 hr

/-- Exact outer order holds for arbitrary rational states. -/
theorem exact_outer_mono {r : ℚ} {u v : Triple ℚ} (hr : 0 < r)
    (ord : ordered u v) (center : u.2.1 = v.2.1) :
    H Paper.localFlux r u ≤ H Paper.localFlux r v := by
  have first {s t : ℚ} (y : ℚ) (le : s ≤ t) :
      eval s y Paper.localFlux ≤ eval t y Paper.localFlux := by
    rcases le.eq_or_lt with rfl | lt
    · exact le_rfl
    linarith only [flux214_quadratic y lt, sq_nonneg (t-s)]
  rcases u with ⟨a, b, c⟩
  rcases v with ⟨d, f, e⟩
  change b = f at center
  subst f
  have reflect (x : ℚ) : eval b x Paper.localFlux = eval (-x) (-b) Paper.localFlux := by
    rw [local_formula, local_formula, speed, speed, abs_neg, abs_neg, max_comm]
    ring
  have right : eval b e Paper.localFlux ≤ eval b c Paper.localFlux := by
    rw [reflect e, reflect c]
    exact first (-b) (neg_le_neg ord.2.2)
  exact sub_le_sub le_rfl (mul_le_mul_of_nonneg_left (sub_le_sub right (first b ord.1)) hr.le)

/-- No bound on the proposal or the step is needed to rule out an equal-center hit. -/
theorem compactDyadic_outer_verdict {p : ℕ} (hp : 214 ≤ p) {c : ℚ} {w : Witness}
    (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v)
    (center : w.u.2.1 = w.v.2.1) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w ∧
    checkRounded p ⟨Paper.localFlux,c⟩ w = false ∧ check ⟨Paper.localFlux,c⟩ w = false := by
  have miss : check ⟨Paper.localFlux,c⟩ w = false := by
    rw [check, decide_eq_false_iff_not]
    rintro ⟨hr, _, _, ord, drop⟩
    exact drop.not_ge (exact_outer_mono hr ord center)
  have rounded : checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
    rw [checkRounded, decide_eq_false_iff_not]
    rintro ⟨hr, _, _, ord, drop⟩
    exact drop.not_ge (compactDyadic_outer_mono hp hu hv hr ord center)
  exact ⟨rounded.trans miss.symm, rounded, miss⟩

/-- Agreement at all precisions starting at P on compact dyadic witnesses with equal centers. -/
theorem compactDyadic_outer_cutoff_iff (P : ℕ) (c : ℚ) (lo : 19/64 ≤ c) :
    (∀ p : ℕ, P ≤ p → ∀ w : Witness, CompactDyadicWitness w → w.u.2.1 = w.v.2.1 →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ P := by
  constructor
  · intro agree
    by_contra! low
    have same := agree 213 (by omega) compactOuter compactOuter_fields rfl
    obtain ⟨_, _, _, _, pos, hu, hv, ord⟩ := compactOuter_inputs
    obtain ⟨gap, up, drop, down⟩ := compactOuter_gaps
    rw [← gap] at up
    have widen {t : Triple ℚ} (box : inBox compactOuter.lam (19/64) t) :
        inBox compactOuter.lam c t :=
      ⟨box.1.trans lo, box.2.1.trans lo, box.2.2.trans lo⟩
    have hit : checkRounded 213 ⟨Paper.localFlux,c⟩ compactOuter = true := by
      rw [checkRounded, decide_eq_true_eq]
      exact ⟨pos, widen hu, widen hv, ord, sub_pos.mp (drop.symm ▸ down)⟩
    rw [same, check, decide_eq_true_eq] at hit
    exact (sub_pos.mp up).not_ge hit.2.2.2.2.le
  · intro start p hp w hw center
    exact (compactDyadic_outer_verdict (c := c) (start.trans hp) hw.2.1 hw.2.2 center).1

end NumSpec.Edge
