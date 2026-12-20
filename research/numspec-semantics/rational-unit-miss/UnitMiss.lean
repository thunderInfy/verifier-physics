namespace NumSpec.Edge

def unitMissWitness : Witness :=
  let T : ℚ := 2^106
  let e := 1/T
  ⟨e/2, (-1-e, T-1, -2+2*e), (-1, T, -2+2*e)⟩

theorem unitMiss_compact : CompactDyadicWitness unitMissWitness := by
  have states (t : Triple ℚ) (i j k : ℕ)
      (h : CompactStates t ∧ t.1.den = 2^i ∧ t.2.1.den = 2^j ∧ t.2.2.den = 2^k) :
      CompactDyadicStates t := by
    refine ⟨h.1, ?_⟩
    intro q hq
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hq
    rcases hq with rfl | rfl | rfl
    · exact ⟨i, h.2.1⟩
    · exact ⟨j, h.2.2.1⟩
    · exact ⟨k, h.2.2.2⟩
  refine ⟨⟨?_, ?_, 107, ?_⟩, states _ 106 0 105 ?_, states _ 0 0 105 ?_⟩ <;>
    decide +kernel

theorem unitMiss_guard :
    let w := unitMissWitness
    0 < w.lam ∧ inBox w.lam (1/2) w.u ∧ inBox w.lam (1/2) w.v ∧
      ordered w.u w.v ∧ w.lam * |w.v.2.1| = 1/2 := by
  decide +kernel

theorem unitMiss_gap :
    let w := unitMissWitness
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 1/2^321 := by
  decide +kernel

theorem unitMiss_exact {c : ℚ} (hc : 1/2 ≤ c) :
    check ⟨Paper.localFlux,c⟩ unitMissWitness = true := by
  obtain ⟨pos, bu, bv, ord, _⟩ := unitMiss_guard
  rw [check, decide_eq_true_eq]
  refine ⟨pos, guard_widen bu hc, guard_widen bv hc, ord, sub_pos.mp ?_⟩
  rw [unitMiss_gap]
  decide +kernel

def unitMissRoundedGap (p : ℕ) : ℚ :=
  let w := unitMissWitness
  HRounded p Paper.localFlux w.lam w.u - HRounded p Paper.localFlux w.lam w.v

theorem unitMiss_422 : unitMissRoundedGap 422 = 0 := by decide +kernel

theorem unitMiss_423 : unitMissRoundedGap 423 = 0 := by decide +kernel

theorem unitMiss_424 : unitMissRoundedGap 424 = -4/2^321 := by decide +kernel

theorem unitMiss_425 : unitMissRoundedGap 425 = 0 := by decide +kernel

theorem unitMiss_426 : unitMissRoundedGap 426 = 1/2^321 := by decide +kernel

theorem unitMiss_detected {c : ℚ} (hc : 1/2 ≤ c) :
    checkRounded 426 ⟨Paper.localFlux,c⟩ unitMissWitness = true := by
  obtain ⟨pos, bu, bv, ord, _⟩ := unitMiss_guard
  rw [checkRounded, decide_eq_true_eq]
  refine ⟨pos, guard_widen bu hc, guard_widen bv hc, ord, sub_pos.mp ?_⟩
  change 0 < unitMissRoundedGap 426
  rw [unitMiss_426]
  decide +kernel

theorem compactDyadic_unit_miss {p : ℕ} (lo : 422 ≤ p) (hi : p ≤ 425) (c : ℚ) (hc : 1/2 ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  have gap : unitMissRoundedGap p ≤ 0 := by
    have cases : p = 422 ∨ p = 423 ∨ p = 424 ∨ p = 425 := by omega
    rcases cases with rfl | rfl | rfl | rfl
    · exact unitMiss_422.le
    · exact unitMiss_423.le
    · rw [unitMiss_424]
      decide +kernel
    · exact unitMiss_425.le
  refine ⟨unitMissWitness, unitMiss_compact, unitMiss_exact hc, ?_⟩
  rw [checkRounded, decide_eq_false_iff_not]
  exact fun hit => gap.not_gt (sub_pos.mpr hit.2.2.2.2)

end NumSpec.Edge
