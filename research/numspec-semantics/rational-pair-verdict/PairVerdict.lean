namespace NumSpec.Edge

def pairOne : Witness :=
  ⟨3 / 2^109,
    (-72682791502051716876094171542330 / 2^106,
      86538281479608847961524266048705, -86538278959466910531444358821120),
    (-72682791502051716876093938113803 / 2^106,
      86538281479608847961524266048709, -86538278959466910531444358821120)⟩

def pairSeven : Witness :=
  ⟨3 / 2^109,
    (-39542116863345492090703192462087 / 2^106,
      86538284820610341584942247080908, -86538265595460936037772375912083),
    (-39542116863345492090703189211422 / 2^106,
      86538284820610341584942247080909, -86538265595460936037772375912083)⟩

def pairOneB : ℚ := 259614844438826543884572798146127 / 2^109
def pairSevenB : ℚ := 259614854461831024754826741242727 / 2^109

theorem compactDyadic_pair_guard_order :
    (2/5 : ℚ) < asymmetricGuard ∧ asymmetricGuard < pairOneB ∧ pairOneB < pairSevenB ∧
    pairSevenB < 2/5 + 1/50000000 ∧ (2/5 : ℚ) + 1/50000000 < macroMissOneB ∧
    pairOneB < 2/5 + 1/400000000 := by decide +kernel

theorem pairOne_compact : CompactDyadicWitness pairOne := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 105 ?_ ?_ ?_, macroMiss_states 106 ?_ ?_ ?_⟩
  all_goals decide +kernel

theorem pairSeven_compact : CompactDyadicWitness pairSeven := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 106 ?_ ?_ ?_, macroMiss_states 105 ?_ ?_ ?_⟩
  all_goals decide +kernel

theorem pairOne_exact :
    let w := pairOne
    w.lam * |w.v.2.1| = pairOneB ∧ inBox w.lam pairOneB w.u ∧ inBox w.lam pairOneB w.v ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 1 / 2^323 ∧
    check ⟨Paper.localFlux,pairOneB⟩ w = true := by decide +kernel

theorem pairSeven_exact :
    let w := pairSeven
    w.lam * |w.v.2.1| = pairSevenB ∧ inBox w.lam pairSevenB w.u ∧ inBox w.lam pairSevenB w.v ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 7 / 2^323 ∧
    check ⟨Paper.localFlux,pairSevenB⟩ w = true := by decide +kernel

theorem pairOne_gaps :
    let w := pairOne
    let gap := fun p => HRounded p Paper.localFlux w.lam w.u - HRounded p Paper.localFlux w.lam w.v
    gap 425 = 16 / 2^323 ∧ gap 426 = 8 / 2^323 ∧ gap 427 = 0 ∧ gap 428 = 0 ∧
    gap 429 = 1 / 2^323 := by decide +kernel

theorem pairSeven_gaps :
    let w := pairSeven
    let gap := fun p => HRounded p Paper.localFlux w.lam w.u - HRounded p Paper.localFlux w.lam w.v
    gap 425 = 0 ∧ gap 426 = 0 ∧ gap 427 = 8 / 2^323 ∧ gap 428 = 8 / 2^323 ∧
    gap 429 = 7 / 2^323 := by decide +kernel

/-- Use Seven at these precisions and One elsewhere in the finite interval. -/
def pairExceptions : List ℕ :=
  [323, 330, 331, 337, 341, 342, 357, 358, 366, 375, 378, 379, 389, 393, 397, 398,
   403, 407, 408, 419, 425, 426]

def pairSelect (p : ℕ) : Witness := if p ∈ pairExceptions then pairSeven else pairOne

set_option maxHeartbeats 4000000 in
theorem pair_selected {p : ℕ} (lo : 320 ≤ p) (hi : p ≤ 428) :
    let w := pairSelect p
    HRounded p Paper.localFlux w.lam w.u ≤ HRounded p Paper.localFlux w.lam w.v := by
  let miss := fun n =>
    let w := pairSelect n
    HRounded n Paper.localFlux w.lam w.u ≤ HRounded n Paper.localFlux w.lam w.v
  have block (n k : ℕ) (low : n ≤ p) (high : p < n+k)
      (cases : ∀ i : Fin k, miss (n+i.val)) : miss p := by
    simpa only [Nat.add_sub_of_le low] using cases ⟨p-n, by omega⟩
  rcases lt_or_ge p 336 with h | lo
  · exact block 320 16 lo h (by decide +kernel)
  rcases lt_or_ge p 352 with h | lo
  · exact block 336 16 lo h (by decide +kernel)
  rcases lt_or_ge p 368 with h | lo
  · exact block 352 16 lo h (by decide +kernel)
  rcases lt_or_ge p 384 with h | lo
  · exact block 368 16 lo h (by decide +kernel)
  rcases lt_or_ge p 400 with h | lo
  · exact block 384 16 lo h (by decide +kernel)
  rcases lt_or_ge p 416 with h | lo
  · exact block 400 16 lo h (by decide +kernel)
  exact block 416 13 lo (by omega) (by decide +kernel)

theorem pair_verdicts {w : Witness} {p : ℕ} {b c : ℚ}
    (hit : check ⟨Paper.localFlux,b⟩ w = true) (hc : b ≤ c)
    (miss : HRounded p Paper.localFlux w.lam w.u ≤ HRounded p Paper.localFlux w.lam w.v) :
    check ⟨Paper.localFlux,c⟩ w = true ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  rw [check, decide_eq_true_eq] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  rw [check, decide_eq_true_eq, checkRounded, decide_eq_false_iff_not]
  exact ⟨⟨pos, guard_widen bu hc, guard_widen bv hc, ord, drop⟩,
    fun h => (not_lt_of_ge miss) h.2.2.2.2⟩

theorem compactDyadic_pair_range {p : ℕ} (lo : 320 ≤ p) (hi : p ≤ 428) (c : ℚ) (hc : pairSevenB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  have miss := pair_selected lo hi
  by_cases h : p ∈ pairExceptions
  · rw [pairSelect, if_pos h] at miss
    exact ⟨pairSeven, pairSeven_compact, pair_verdicts pairSeven_exact.2.2.2.2 hc miss⟩
  rw [pairSelect, if_neg h] at miss
  exact ⟨pairOne, pairOne_compact, pair_verdicts pairOne_exact.2.2.2.2
    (compactDyadic_pair_guard_order.2.2.1.le.trans hc) miss⟩

theorem compactDyadic_pair_candidates {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : pairOneB ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    429 ≤ p ∨ p ∈ pairExceptions := by
  have lo := compactDyadic_asymmetric_lower hp (compactDyadic_pair_guard_order.2.1.le.trans hc) agree
  by_contra! low
  have miss := pair_selected lo (by omega)
  rw [pairSelect, if_neg low.2] at miss
  obtain ⟨hit, fail⟩ := pair_verdicts pairOne_exact.2.2.2.2 hc miss
  exact Bool.false_ne_true (fail.symm.trans ((agree _ pairOne_compact).trans hit))

theorem compactDyadic_pair_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : pairSevenB ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    429 ≤ p := by
  obtain ⟨_, ha, hb, _⟩ := compactDyadic_pair_guard_order
  have lo := compactDyadic_asymmetric_lower hp ((ha.trans hb).le.trans hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_pair_range lo (by omega) c hc
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_pair_iff {c : ℚ} (lo : pairSevenB ≤ c) (hi : c ≤ 1/2)
    {p : ℕ} (hp : 1 ≤ p) :
    (∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 429 ≤ p :=
  ⟨compactDyadic_pair_lower hp lo, fun h _ hw => compactDyadic_high_verdict h hi hw⟩

theorem compactDyadic_pair_least {c : ℚ} (lo : pairSevenB ≤ c) (hi : c ≤ 1/2) :
    IsLeast (compactDyadicPrecisions c) 429 :=
  ⟨compactDyadic_high_mem hi, fun _ h => compactDyadic_pair_lower h.1 lo h.2⟩

/-- The tie for One at 428 suffices for the cutoff at the smaller guard. -/
theorem compactDyadic_pair_cutoff_iff {c : ℚ} (lo : pairOneB ≤ c) (hi : c ≤ 1/2)
    {p₀ : ℕ} (_hp₀ : 1 ≤ p₀) :
    (∀ p : ℕ, p₀ ≤ p → ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 429 ≤ p₀ := by
  constructor
  · intro agree
    by_contra! low
    obtain ⟨hit, miss⟩ := pair_verdicts (p := 428) pairOne_exact.2.2.2.2 lo
      (sub_eq_zero.mp pairOne_gaps.2.2.2.1).le
    exact Bool.false_ne_true (miss.symm.trans ((agree 428 (by omega) _ pairOne_compact).trans hit))
  · exact fun h _ hp _ hw => compactDyadic_high_verdict (h.trans hp) hi hw

end NumSpec.Edge
