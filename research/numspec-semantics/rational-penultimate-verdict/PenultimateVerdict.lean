namespace NumSpec.Edge

/-- With increasing centers, a changed endpoint forces a gap larger than both errors. -/
private theorem penultimateVerdict_drop {r : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (lo : 2/2^109 < r) (bu : inBox r (2/5) u) (bv : inBox r (2/5) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 428 Paper.localFlux r v < HRounded 428 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_cases fixed : HRounded 428 Paper.localFlux r u = H Paper.localFlux r u ∧
      HRounded 428 Paper.localFlux r v = H Paper.localFlux r v
  · rw [fixed.1, fixed.2]
  have gap : 1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
    by_cases same : HRounded 428 Paper.localFlux r u = H Paper.localFlux r u
    · obtain ⟨step, small⟩ :=
        compactDyadic_penultimate_small hr hv lo bv (fun h => fixed ⟨same, h⟩)
      exact compactDyadic_penultimate_gap step hu hv bu bv ord lt (.inr small)
    · obtain ⟨step, small⟩ := compactDyadic_penultimate_small hr hu lo bu same
      exact compactDyadic_penultimate_gap step hu hv bu bv ord lt (.inl small)
  have half : (2/5 : ℚ) ≤ 1/2 := by decide +kernel
  have eu := compactDyadic_penultimate_error hr hu lo (guard_widen bu half)
  have ev := compactDyadic_penultimate_error hr hv lo (guard_widen bv half)
  have margin : (1/2^300 : ℚ) + 1/2^300 < 1/2^219 := by decide +kernel
  have separate {x y a b e : ℚ} (rise : e + e < y - x)
      (left : |a - x| ≤ e) (right : |b - y| ≤ e) : a ≤ b := by
    linarith only [rise, (abs_le.mp left).2, (abs_le.mp right).1]
  exact iff_of_false (not_lt_of_ge (separate (margin.trans_le gap) eu ev))
    (not_lt_of_ge (sub_nonneg.mp (le_trans (by decide +kernel) gap)))

theorem compactDyadic_penultimate_verdict {p : ℕ} (hp : 428 ≤ p) {c : ℚ} (hi : c ≤ 2/5)
    {w : Witness} (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_high_verdict (Nat.succ_le_of_lt high) (hi.trans (by decide +kernel)) hw
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases le_or_gt w.lam (2/2^109) with small | large
  · have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 428) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩)
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 428) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  exact penultimateVerdict_drop hw.1 hw.2.1 hw.2.2 large (guard_widen bu hi)
    (guard_widen bv hi) ord lt

theorem compactDyadic_penultimate_mem {c : ℚ} (hi : c ≤ 2/5) :
    428 ∈ compactDyadicPrecisions c :=
  ⟨by decide, fun _ hw => compactDyadic_penultimate_verdict le_rfl hi hw⟩

theorem compactDyadic_penultimate_bracket {c : ℚ} (lo : compactMissB ≤ c) (hi : c ≤ 2/5) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 428 := by
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.trans (by decide +kernel))
  exact ⟨p, least, lower, least.2 (compactDyadic_penultimate_mem hi)⟩

theorem compactDyadic_penultimate_guard_order :
    2/5 < asymmetricGuard ∧ asymmetricGuard < macroMissOneB ∧
    macroMissOneB < macroMissB ∧ macroMissB < 1/2 :=
  ⟨by decide +kernel, by decide +kernel, by decide +kernel, macroMissB_lt_half⟩

theorem compactDyadic_penultimate_miss {c : ℚ} (lo : macroMissOneB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded 428 ⟨Paper.localFlux,c⟩ w = false :=
  ⟨macroMissOne, macroMissOne_compact,
    macroMiss_verdicts macroMissOne_exact.2.2.2.2 lo macroMissOne_equal⟩

/-- A single miss at 428 rules out every smaller starting precision. -/
theorem compactDyadic_penultimate_cutoff_iff {c : ℚ} (lo : macroMissOneB ≤ c) (hi : c ≤ 1/2)
    {p₀ : ℕ} (_hp₀ : 1 ≤ p₀) :
    (∀ p : ℕ, p₀ ≤ p → ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 429 ≤ p₀ := by
  constructor
  · intro agree
    by_contra! low
    obtain ⟨w, hw, hit, miss⟩ := compactDyadic_penultimate_miss lo
    exact Bool.false_ne_true (miss.symm.trans ((agree 428 (by omega) w hw).trans hit))
  · exact fun h _ hp _ hw => compactDyadic_high_verdict (h.trans hp) hi hw

end NumSpec.Edge
