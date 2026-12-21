namespace NumSpec.Edge

def spurious406Guard : ℚ := first428E + 9/2^111

def spurious406 : Witness :=
  let D : ℚ := 33498689409902113732454815027223
  ⟨31/2^109, (-D/4, D/4, -11020381831016381409785855285449/2^101),
    (-D/4, (D+4)/4, -88163054648131051278286842283587/2^104)⟩

theorem spurious406_compact : CompactDyadicWitness spurious406 := by
  have states (t : Triple ℚ) (hc : CompactStates t)
      (hd : ∀ q ∈ [t.1, t.2.1, t.2.2], q.den = 2^q.den.log2) : CompactDyadicStates t :=
    ⟨hc, fun q h => ⟨q.den.log2, hd q h⟩⟩
  refine ⟨⟨?_, ?_, 109, ?_⟩, states _ ?_ ?_, states _ ?_ ?_⟩
  all_goals decide +kernel

/-- Gaps are upper minus lower. Only the 406-bit gap is negative among these four. -/
theorem spurious406_gaps :
    let w := spurious406
    let gap := fun p => HRounded p Paper.localFlux w.lam w.v - HRounded p Paper.localFlux w.lam w.u
    w.lam * |w.v.2.1| = spurious406Guard ∧
    first428E < spurious406Guard ∧ spurious406Guard < first428E + first428Step ∧
    H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u = 98960/2^323 ∧
    gap 405 = 0 ∧ gap 406 = -524288/2^323 ∧ gap 407 = 0 := by decide +kernel

theorem spurious406_verdicts (c : ℚ) :
    let s : Claim := ⟨Paper.localFlux,c⟩
    check s spurious406 = false ∧ checkRounded 405 s spurious406 = false ∧
    (checkRounded 406 s spurious406 = true ↔ spurious406Guard ≤ c) ∧
    checkRounded 407 s spurious406 = false := by
  have admissible :
      0 < spurious406.lam ∧ ordered spurious406.u spurious406.v ∧
      inBox spurious406.lam spurious406Guard spurious406.u ∧
      inBox spurious406.lam spurious406Guard spurious406.v := by decide +kernel
  obtain ⟨pos, ord, bu, bv⟩ := admissible
  obtain ⟨center, _, _, rise, tie405, drop, tie407⟩ := spurious406_gaps
  simp only [check, checkRounded, decide_eq_false_iff_not, decide_eq_true_eq]
  refine ⟨fun h => ?_, fun h => ?_, ⟨fun h => ?_, fun hc => ?_⟩, fun h => ?_⟩
  · have neg := sub_neg.mpr h.2.2.2.2
    rw [rise] at neg
    exact (by decide +kernel : ¬ (98960/2^323 : ℚ) < 0) neg
  · exact (sub_neg.mpr h.2.2.2.2).ne tie405
  · exact center ▸ h.2.2.1.2.1
  · exact ⟨pos, guard_widen bu hc, guard_widen bv hc, ord,
      sub_neg.mp (lt_of_eq_of_lt drop (by decide +kernel : (-524288/2^323 : ℚ) < 0))⟩
  · exact (sub_neg.mpr h.2.2.2.2).ne tie407

/-- Every cutoff must exclude the disagreement at 406 bits. -/
theorem compactDyadic_406_cutoff {c : ℚ} (hc : spurious406Guard ≤ c)
    {p : ℕ} (hp : p ∈ compactDyadicCutoffs c) : 407 ≤ p := by
  by_contra! low
  have agree := hp.2 406 (Nat.le_of_lt_succ low) spurious406 spurious406_compact
  obtain ⟨miss, _, hit, _⟩ := spurious406_verdicts c
  exact Bool.noConfusion ((hit.mpr hc).symm.trans (agree.trans miss))

end NumSpec.Edge
