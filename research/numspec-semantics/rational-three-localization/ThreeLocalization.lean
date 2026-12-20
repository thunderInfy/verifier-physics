namespace NumSpec.Edge

private theorem threeLocAnd {p q r : Prop} (bad : ¬ (p ∧ q ↔ p ∧ r)) :
    p ∧ ¬ (q ↔ r) := by
  by_cases h : p
  · exact ⟨h, fun same => bad (and_congr Iff.rfl same)⟩
  · exact (bad (iff_of_false (fun a => h a.1) (fun b => h b.1))).elim

/-- Either comparison can be the strict one. The other side allows equality. -/
private theorem threeLocGap {x y a b e : ℚ} (left : |a - x| ≤ e) (right : |b - y| ≤ e)
    (bad : ¬ (b < a ↔ y < x)) : |x - y| ≤ e + e := by
  rcases lt_or_ge y x with drop | rise
  · have weak : a ≤ b := le_of_not_gt fun h => bad (iff_of_true h drop)
    rw [abs_of_pos (sub_pos.mpr drop)]
    linarith only [weak, (abs_le.mp left).1, (abs_le.mp right).2]
  · have strict : b < a := by
      by_contra h
      exact bad (iff_of_false h rise.not_gt)
    rw [abs_of_nonpos (sub_nonpos.mpr rise)]
    linarith only [strict, (abs_le.mp left).2, (abs_le.mp right).1]

private theorem threeLocEndpoint {r : ℚ} {z : Triple ℚ}
    (hr : CompactDyadicStep r) (hz : CompactDyadicStates z) (lo : 2/2^109 < r)
    (box : inBox r (21/50) z) (five : r ≠ 5/2^109)
    (ne : HRounded 428 Paper.localFlux r z ≠ H Paper.localFlux r z) :
    r = 3/2^109 ∧ (|z.1| < 5/4 ∨ |z.2.2| < 5/4) := by
  obtain ⟨steps, small, big⟩ := compactDyadic_penultimate_arithmetic hr hz lo
    (guard_widen box (by decide +kernel)) ne
  refine ⟨?_, small⟩
  rcases steps with three | h | seven
  · exact three
  · exact (five h).elim
  · have sizes := penultimateArithGuard (lt_trans (by decide +kernel) lo) box
      (by decide +kernel) (by rw [seven]; decide +kernel)
    exact (big.elim (not_lt_of_ge sizes.1) (not_lt_of_ge sizes.2)).elim

theorem compactDyadic_three_localization {c : ℚ} (hi : c ≤ 21/50) {w : Witness}
    (hw : CompactDyadicWitness w)
    (bad : checkRounded 428 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    let f := Paper.localFlux
    let changed := fun z : Triple ℚ =>
      HRounded 428 f w.lam z ≠ H f w.lam z ∧ (|z.1| < 5/4 ∨ |z.2.2| < 5/4)
    w.lam = 3/2^109 ∧ 0 < w.lam ∧ inBox w.lam c w.u ∧ inBox w.lam c w.v ∧
    ordered w.u w.v ∧ w.u.2.1 < w.v.2.1 ∧ (changed w.u ∨ changed w.v) ∧
    |H f w.lam w.u - H f w.lam w.v| ≤ 2/2^300 := by
  intro f changed
  have five : w.lam ≠ 5/2^109 := fun h => bad (compactDyadic_five_verdict hi hw h)
  rw [ne_eq, Bool.eq_iff_iff] at bad
  simp only [checkRounded, check, decide_eq_true_iff] at bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro small
    have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 428) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact diff (iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩))
  have lt : w.u.2.1 < w.v.2.1 := by
    rcases ord.2.1.eq_or_lt with same | lt
    · exact (diff (iff_of_false
        (not_lt_of_ge (compactDyadic_outer_mono (p := 428) (by decide) hw.2.1 hw.2.2 pos ord same))
        (not_lt_of_ge (exact_outer_mono pos ord same)))).elim
    · exact lt
  have endpoint : w.lam = 3/2^109 ∧ (changed w.u ∨ changed w.v) := by
    by_cases same : HRounded 428 Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.u
    · have ne : HRounded 428 Paper.localFlux w.lam w.v ≠ H Paper.localFlux w.lam w.v := by
        intro eq
        exact diff (by rw [eq, same])
      obtain ⟨step, small⟩ := threeLocEndpoint hw.1 hw.2.2 lo (guard_widen bv hi) five ne
      exact ⟨step, .inr ⟨ne, small⟩⟩
    · obtain ⟨step, small⟩ := threeLocEndpoint hw.1 hw.2.1 lo (guard_widen bu hi) five same
      exact ⟨step, .inl ⟨same, small⟩⟩
  refine ⟨endpoint.1, pos, bu, bv, ord, lt, endpoint.2, ?_⟩
  have half : c ≤ 1/2 := hi.trans (by decide +kernel)
  have eu := compactDyadic_penultimate_error hw.1 hw.2.1 lo (guard_widen bu half)
  have ev := compactDyadic_penultimate_error hw.1 hw.2.2 lo (guard_widen bv half)
  exact (threeLocGap eu ev diff).trans (by decide +kernel)

theorem compactDyadic_non_three_verdict {c : ℚ} (hi : c ≤ 21/50) {w : Witness}
    (hw : CompactDyadicWitness w) (other : w.lam ≠ 3/2^109) :
    checkRounded 428 ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w := by
  by_contra bad
  exact other (compactDyadic_three_localization hi hw bad).1

theorem compactDyadic_three_guard {c : ℚ} (_hi : c ≤ 21/50) {w : Witness}
    (hw : CompactDyadicWitness w)
    (bad : checkRounded 428 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    2/5 < c :=
  lt_of_not_ge fun low => bad (compactDyadic_penultimate_verdict le_rfl low hw)

end NumSpec.Edge
