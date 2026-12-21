namespace NumSpec.Edge

private def tExPair (x n h k : ℚ) : Witness :=
  let s : ℚ := first428Lower
  ⟨first428Step, (x / 2^106, s, k-s), ((x+n) / 2^106, s+h, k-s)⟩

private def tExA := tExPair (-(2 * 2^106 + 16) / 3) 5 1 1
private def tExB := tExPair ((2^106 - 31) / 3) 5 1 0
private def tExC := tExPair (-(5 * 2^106 + 16) / 3) 10 2 4

private def tExAt (w : Witness) (b gap : ℚ) : Prop :=
  CompactDyadicWitness w ∧ w.lam * |w.v.2.1| = b ∧
  H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u = gap / 2^323 ∧
  check ⟨Paper.localFlux,b⟩ w = true

private theorem tExAtA : tExAt tExA (first428E + 3/2^109) (-85) := by
  refine ⟨⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 102 ?_ ?_ ?_, macroMiss_states 106 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

private theorem tExAtB : tExAt tExB (first428E + 3/2^109) (-235) := by
  refine ⟨⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 106 ?_ ?_ ?_, macroMiss_states 102 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

private theorem tExAtC : tExAt tExC (first428E + 6/2^109) (-20) := by
  refine ⟨⟨⟨?_, ?_, 109, ?_⟩, macroMiss_states 102 ?_ ?_ ?_, macroMiss_states 105 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

private def tExPick (p : ℕ) : Witness :=
  if p % 6 = 5 ∨ p % 6 = 0 then tExB else tExA

-- A tie or a reversal suffices at each precision independently.
set_option maxHeartbeats 4000000 in
private theorem tExRange {p : ℕ} (lo : 320 ≤ p) (hi : p ≤ 422) :
    let w := tExPick p
    HRounded p Paper.localFlux w.lam w.u ≤ HRounded p Paper.localFlux w.lam w.v := by
  let miss := fun n =>
    let w := tExPick n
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
  exact block 416 7 lo (by omega) (by decide +kernel)

theorem compactDyadic_three_miss_range {p : ℕ} (lo : 320 ≤ p) (hi : p ≤ 422)
    (c : ℚ) (hc : first428E + 3/2^109 ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  have miss := tExRange lo hi
  by_cases h : p % 6 = 5 ∨ p % 6 = 0
  · rw [tExPick, if_pos h] at miss
    exact ⟨tExB, tExAtB.1, pair_verdicts tExAtB.2.2.2 hc miss⟩
  rw [tExPick, if_neg h] at miss
  exact ⟨tExA, tExAtA.1, pair_verdicts tExAtA.2.2.2 hc miss⟩

theorem compactDyadic_three_miss_423 (c : ℚ) (hc : first428E + 6/2^109 ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded 423 ⟨Paper.localFlux,c⟩ w = false := by
  have tie : HRounded 423 Paper.localFlux tExC.lam tExC.u =
      HRounded 423 Paper.localFlux tExC.lam tExC.v := by decide +kernel
  exact ⟨tExC, tExAtC.1, pair_verdicts tExAtC.2.2.2 hc tie.le⟩

end NumSpec.Edge
