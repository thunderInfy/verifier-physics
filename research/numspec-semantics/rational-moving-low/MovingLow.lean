namespace NumSpec.Edge

def movingLow : Witness :=
  ⟨first428Step,
    (-86538280975580460468607468558802, 86538280975580460483199810821579,
      -70629869532533626804374231666304 / 2^106),
    (-86538280975580460445242344631128, 86538280975580460500595423007110,
      -70629869532523626804374231654401 / 2^106)⟩

def movingLowB : ℚ := 259614842926741381501786269021330 / 2^109

theorem movingLow_offset :
    movingLowB = first428E + 25087150853441 * first428Step := by decide +kernel

theorem compactDyadic_low_guard_order :
    first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) < movingLowB ∧
    movingLowB < movingOneB := by decide +kernel

theorem movingLow_strict :
    let w := movingLow
    w.u.1 < w.v.1 ∧ w.u.2.1 < w.v.2.1 ∧ w.u.2.2 < w.v.2.2 := by decide +kernel

theorem movingLow_compact : CompactDyadicWitness movingLow := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, moving_states 99 ?_ ?_ ?_, moving_states 106 ?_ ?_ ?_⟩
  all_goals decide +kernel

theorem movingLow_exact :
    let w := movingLow
    w.lam * |w.v.2.1| = movingLowB ∧ inBox w.lam movingLowB w.u ∧ inBox w.lam movingLowB w.v ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 3 / 2^323 ∧
    check ⟨Paper.localFlux,movingLowB⟩ w = true := by decide +kernel

theorem movingLow_admission (c : ℚ) :
    inBox movingLow.lam c movingLow.u ∧ inBox movingLow.lam c movingLow.v ↔ movingLowB ≤ c :=
  moving_admission (w := movingLow) c movingLow_exact.1 movingLow_exact.2.1 movingLow_exact.2.2.1

theorem movingLow_gaps :
    let w := movingLow
    let gap := fun p => HRounded p Paper.localFlux w.lam w.u - HRounded p Paper.localFlux w.lam w.v
    gap 424 = 0 ∧ gap 425 = 0 ∧ gap 426 = 0 ∧
    gap 427 = 4 / 2^323 ∧ gap 428 = 4 / 2^323 ∧ gap 429 = 3 / 2^323 := by decide +kernel

theorem compactDyadic_low_miss {p : ℕ} (lo : 424 ≤ p) (hi : p ≤ 426)
    (c : ℚ) (hc : movingLowB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  refine ⟨movingLow, movingLow_compact, pair_verdicts movingLow_exact.2.2.2.2 hc ?_⟩
  obtain ⟨a, b, d, _⟩ := movingLow_gaps
  have cases : p = 424 ∨ p = 425 ∨ p = 426 := by omega
  rcases cases with rfl | rfl | rfl
  · exact (sub_eq_zero.mp a).le
  · exact (sub_eq_zero.mp b).le
  · exact (sub_eq_zero.mp d).le

theorem compactDyadic_low_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : movingLowB ≤ c)
    (agree : compactDyadicAgrees p c) : 427 ≤ p := by
  have lo := compactDyadic_three_two_lower hp (le_trans (by decide +kernel) hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_low_miss lo (by omega) c hc
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_low_one_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : movingOneB ≤ c)
    (agree : compactDyadicAgrees p c) : 429 ≤ p := by
  have lo := compactDyadic_low_lower hp (compactDyadic_low_guard_order.2.le.trans hc) agree
  have candidates := compactDyadic_moving_candidates hp hc agree
  omega

theorem compactDyadic_low_iff {c : ℚ} (lo : movingOneB ≤ c) (hi : c ≤ 1/2)
    {p : ℕ} (hp : 1 ≤ p) : compactDyadicAgrees p c ↔ 429 ≤ p :=
  ⟨compactDyadic_low_one_lower hp lo, fun h _ hw => compactDyadic_high_verdict h hi hw⟩

theorem compactDyadic_low_least {c : ℚ} (lo : movingOneB ≤ c) (hi : c ≤ 1/2) :
    IsLeast (compactDyadicPrecisions c) 429 :=
  ⟨compactDyadic_high_mem hi, fun _ h => compactDyadic_low_one_lower h.1 lo h.2⟩

end NumSpec.Edge
