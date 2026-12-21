namespace NumSpec.Edge

def movingOne : Witness :=
  ⟨first428Step,
    (-86538280975580460512767117458156, 86538280975580460672395784503787,
      -80530723506228779023188906519077 / 2^106),
    (-86538280975580460233952866437412, 86538280975580460781497730323682,
      -80530723406228779023188906363646 / 2^106)⟩

def movingThree : Witness :=
  ⟨first428Step,
    (-86538280975580460546253128768675, 86538280975580462498964080854524,
      -49538102733819547732451957352220 / 2^106),
    (-86538280975580459897487497572203, 86538280975580462686194860278545,
      -49538102633819547732451957329815 / 2^106)⟩

def movingOneB : ℚ := 259614842926741382344493190971046 / 2^109
def movingThreeB : ℚ := 259614842926741388058584580835635 / 2^109

theorem movingOne_offset :
    movingOneB = first428E + 305989458170013 * first428Step := by decide +kernel

theorem movingThree_offset :
    movingThreeB = first428E + 2210686588124876 * first428Step := by decide +kernel

theorem compactDyadic_moving_guard_order :
    first428E + 1027001 * first428Step < movingOneB ∧
    movingOneB < movingThreeB ∧ movingThreeB < pairOneB := by decide +kernel

theorem moving_strict :
    let moves := fun w : Witness =>
      w.u.1 < w.v.1 ∧ w.u.2.1 < w.v.2.1 ∧ w.u.2.2 < w.v.2.2
    moves movingOne ∧ moves movingThree := by decide +kernel

private theorem moving_states {z : Triple ℚ} (k : ℕ)
    (ha : z.1.num.natAbs < 10^32 ∧ z.1.den = 1)
    (hb : z.2.1.num.natAbs < 10^32 ∧ z.2.1.den = 1)
    (hd : z.2.2.num.natAbs < 10^32 ∧ z.2.2.den < 10^32 ∧ z.2.2.den = 2^k) :
    CompactDyadicStates z := by
  have fields : ∀ q ∈ [z.1, z.2.1, z.2.2], MarginState q := by
    simp
    exact ⟨⟨ha.1, by rw [ha.2]; decide, 0, ha.2⟩,
      ⟨hb.1, by rw [hb.2]; decide, 0, hb.2⟩, ⟨hd.1, hd.2.1, k, hd.2.2⟩⟩
  exact ⟨fun q h => ⟨(fields q h).1, (fields q h).2.1⟩, fun q h => (fields q h).2.2⟩

theorem movingOne_compact : CompactDyadicWitness movingOne := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, moving_states 106 ?_ ?_ ?_, moving_states 105 ?_ ?_ ?_⟩
  all_goals decide +kernel

theorem movingThree_compact : CompactDyadicWitness movingThree := by
  refine ⟨⟨?_, ?_, 109, ?_⟩, moving_states 104 ?_ ?_ ?_, moving_states 106 ?_ ?_ ?_⟩
  all_goals decide +kernel

theorem movingOne_exact :
    let w := movingOne
    w.lam * |w.v.2.1| = movingOneB ∧ inBox w.lam movingOneB w.u ∧ inBox w.lam movingOneB w.v ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 1 / 2^323 ∧
    check ⟨Paper.localFlux,movingOneB⟩ w = true := by decide +kernel

theorem movingThree_exact :
    let w := movingThree
    w.lam * |w.v.2.1| = movingThreeB ∧ inBox w.lam movingThreeB w.u ∧ inBox w.lam movingThreeB w.v ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 3 / 2^323 ∧
    check ⟨Paper.localFlux,movingThreeB⟩ w = true := by decide +kernel

private theorem moving_admission {w : Witness} {b : ℚ} (c : ℚ)
    (attained : w.lam * |w.v.2.1| = b) (bu : inBox w.lam b w.u) (bv : inBox w.lam b w.v) :
    inBox w.lam c w.u ∧ inBox w.lam c w.v ↔ b ≤ c :=
  ⟨fun h => attained ▸ h.2.2.1, fun h => ⟨guard_widen bu h, guard_widen bv h⟩⟩

theorem movingOne_admission (c : ℚ) :
    inBox movingOne.lam c movingOne.u ∧ inBox movingOne.lam c movingOne.v ↔ movingOneB ≤ c :=
  moving_admission (w := movingOne) c movingOne_exact.1 movingOne_exact.2.1 movingOne_exact.2.2.1

theorem movingThree_admission (c : ℚ) :
    inBox movingThree.lam c movingThree.u ∧ inBox movingThree.lam c movingThree.v ↔ movingThreeB ≤ c :=
  moving_admission (w := movingThree) c movingThree_exact.1 movingThree_exact.2.1 movingThree_exact.2.2.1

theorem movingOne_gaps :
    let w := movingOne
    let gap := fun p => HRounded p Paper.localFlux w.lam w.u - HRounded p Paper.localFlux w.lam w.v
    gap 424 = 0 ∧ gap 425 = 16 / 2^323 ∧ gap 426 = 8 / 2^323 ∧
    gap 427 = 0 ∧ gap 428 = 0 ∧ gap 429 = 1 / 2^323 := by decide +kernel

theorem movingThree_gaps :
    let w := movingThree
    let gap := fun p => HRounded p Paper.localFlux w.lam w.u - HRounded p Paper.localFlux w.lam w.v
    gap 424 = 0 ∧ gap 425 = 0 ∧ gap 426 = 0 ∧
    gap 427 = 4 / 2^323 ∧ gap 428 = 4 / 2^323 ∧ gap 429 = 3 / 2^323 := by decide +kernel

theorem compactDyadic_moving_one_miss {p : ℕ} (hp : p = 424 ∨ p = 427 ∨ p = 428)
    (c : ℚ) (hc : movingOneB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  refine ⟨movingOne, movingOne_compact, pair_verdicts movingOne_exact.2.2.2.2 hc ?_⟩
  obtain ⟨a, _, _, b, d, _⟩ := movingOne_gaps
  rcases hp with rfl | rfl | rfl
  · exact (sub_eq_zero.mp a).le
  · exact (sub_eq_zero.mp b).le
  · exact (sub_eq_zero.mp d).le

theorem compactDyadic_moving_tail {p : ℕ} (lo : 424 ≤ p) (hi : p ≤ 428)
    (c : ℚ) (hc : movingThreeB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  by_cases hp : p = 425 ∨ p = 426
  · refine ⟨movingThree, movingThree_compact, pair_verdicts movingThree_exact.2.2.2.2 hc ?_⟩
    rcases hp with rfl | rfl
    · exact (sub_eq_zero.mp movingThree_gaps.2.1).le
    · exact (sub_eq_zero.mp movingThree_gaps.2.2.1).le
  exact compactDyadic_moving_one_miss (by omega) c (compactDyadic_moving_guard_order.2.1.le.trans hc)

end NumSpec.Edge
