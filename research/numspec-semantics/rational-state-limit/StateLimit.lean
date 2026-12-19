namespace NumSpec.Edge

private theorem stateLimit_abs {x : ℚ} (hx : MarginState x) : MarginState |x| := by
  rcases le_total 0 x with h | h
  · rwa [abs_of_nonneg h]
  rw [abs_of_nonpos h]
  simpa [MarginState, DyadicField] using hx

private theorem stateLimit_ratio {x y : ℚ} (hx : MarginState x) (hy : MarginState y)
    (lt : |x| < |y|) : |x| ≤ (10^32 - 1) / 10^32 * |y| := by
  have gap := (margin_spacing (stateLimit_abs hx) (stateLimit_abs hy) lt).2
  rw [abs_abs, abs_abs, max_eq_right lt.le] at gap
  rw [div_mul_eq_mul_div, le_div_iff₀ (by positivity)]
  linarith only [gap]

/-- Any list of compact dyadic states admits this bound for all positive real steps. -/
theorem compactDyadic_exact_holdsOn {xs : List ℚ} {c : ℚ}
    (states : ∀ x ∈ xs, MarginState x) (hc : c ≤ (10:ℚ)^32/(3*10^32-2)) :
    HoldsOn ⟨Paper.localFlux,c⟩ xs := by
  apply local_span_safe (ρ := (10^32 - 1) / 10^32) (by norm_num)
  · intro a ha b hb y hy hya hyb
    rw [mul_assoc, two_mul]
    exact (abs_sub a b).trans (add_le_add
      (stateLimit_ratio (states a ha) (states y hy) hya)
      (stateLimit_ratio (states b hb) (states y hy) hyb))
  · exact hc.trans_eq (by norm_num)

-- The larger center saturates the box and both neighbors attain the same secant.
private theorem stateLimit_drop {s t c : ℚ} (hs : 0 < s) (hst : s < t)
    (hc : t / (t + 2*s) < c) :
    check ⟨Paper.localFlux,c⟩ ⟨c/t, (-s,s,-s), (-s,t,-s)⟩ = true := by
  have ht := hs.trans hst
  have pos : 0 < t + 2*s := by positivity
  have hr := div_pos ((div_pos ht pos).trans hc) ht
  have bt : c/t * |t| ≤ c := by rw [abs_of_pos ht, div_mul_cancel₀ _ ht.ne']
  have bs : c/t * |s| ≤ c := by
    rw [abs_of_pos ht] at bt
    rw [abs_of_pos hs]
    exact (mul_le_mul_of_nonneg_left hst.le hr.le).trans bt
  have bn : c/t * |-s| ≤ c := by rwa [abs_neg]
  rw [check, decide_eq_true_eq]
  refine ⟨hr, ⟨bn, bs, bn⟩, ⟨bn, bt, bn⟩, ⟨le_rfl, hst.le, le_rfl⟩, ?_⟩
  change H Paper.localFlux (c/t) (-s,t,-s) < H Paper.localFlux (c/t) (-s,s,-s)
  rw [← sub_neg, center_change, upper_secant hs hst]
  have slope : 1 < c/t * (t + 2*s) := by
    rw [div_mul_eq_mul_div, lt_div_iff₀ ht, one_mul]
    exact (div_lt_iff₀ pos).mp hc
  linarith only [mul_lt_mul_of_pos_right slope (sub_pos.mpr hst)]

theorem compactDyadic_exact_safe_iff (c : ℚ) :
    (∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      check ⟨Paper.localFlux,c⟩ w = false) ↔ c ≤ (10:ℚ)^32/(3*10^32-2) := by
  constructor
  · intro safe
    by_contra! hc
    let s : ℚ := (10^32 - 1) / 2
    let t : ℚ := 10^32 / 2
    have hit := stateLimit_drop (s := s) (t := t) (by norm_num [s])
      (by norm_num [s, t]) (lt_of_eq_of_lt (by norm_num [s, t]) hc)
    have small : CompactDyadicStates (-s,s,-s) ∧ CompactDyadicStates (-s,t,-s) := by
      have neg : DyadicField (-s) := ⟨1, by decide +kernel⟩
      have mid : DyadicField s := ⟨1, by decide +kernel⟩
      have top : DyadicField t := ⟨0, by decide +kernel⟩
      simp [CompactDyadicStates, CompactStates, neg, mid, top]
      all_goals decide +kernel
    exact Bool.false_ne_true ((safe ⟨c/t, (-s,s,-s), (-s,t,-s)⟩ small.1 small.2).symm.trans hit)
  · intro hc w hu hv
    let fields (z : Triple ℚ) := [z.1, z.2.1, z.2.2]
    let xs := fields w.u ++ fields w.v
    have single {z : Triple ℚ} (hz : CompactDyadicStates z) {x : ℚ}
        (hx : x ∈ fields z) : MarginState x :=
      ⟨(hz.1 x hx).1, (hz.1 x hx).2, hz.2 x hx⟩
    have states : ∀ x ∈ xs, MarginState x := by
      intro x hx
      exact (List.mem_append.mp hx).elim (single hu) (single hv)
    have mem : OnLevels xs w.u ∧ OnLevels xs w.v := by simp [OnLevels, xs, fields]
    apply Bool.eq_false_iff.mpr
    intro hit
    exact (not_holdsOn_iff _ xs).mpr ⟨w, mem.1, mem.2, hit⟩
      (compactDyadic_exact_holdsOn states hc)

end NumSpec.Edge
