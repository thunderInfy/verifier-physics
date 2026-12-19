namespace NumSpec.Edge

open Paper

/-- Least reduced step denominator needed for a fixed list of 105 positions. -/
def outputDenominatorMinimum : ℕ := 3799999999999999999999999999999945

/-- A second hit at 106 forces a large denominator, regardless of the step numerator. -/
theorem heightProposal_two_hits_denominator {w : Witness} {p : ℕ}
    (hu : CompactStates w.u) (hv : CompactStates w.v) (hp : p < 106)
    (hitP : checkOutput p ⟨localFlux, heightProposal⟩ w = true)
    (hit106 : checkOutput 106 ⟨localFlux, heightProposal⟩ w = true) :
    outputDenominatorMinimum ≤ w.lam.den := by
  obtain ⟨x, hx, num, upper, hr, cap, box, gap, hits⟩ :=
    compact_heightProposal_reduction hu hv hp hitP hit106
  have bound := rigidSide_unit hr box upper
  rw [add_sub_cancel_right] at bound
  rcases bound.lt_or_eq with strict | eq
  · exact denominator_obstruction hp hr hx (quantized_step_integer hr cap hx num gap)
      strict box gap hits
  rw [show heightProposal = refutationLimit / (3 * (refutationLimit - 1)) by decide +kernel,
    le_div_iff₀ (by decide +kernel)] at box
  have top : x = refutationLimit - 1 := by
    have slack : 3*w.lam * (refutationLimit - (x+1)) ≤ 0 := by
      linarith only [box, congrArg (fun t => t * refutationLimit) eq]
    have h := le_of_mul_le_mul_left (slack.trans_eq (mul_zero (3*w.lam)).symm) (by positivity)
    linarith only [h, upper]
  have rate : w.lam = 1 / (3 * (refutationLimit - 1)) := by
    rw [eq_div_iff (by decide +kernel), ← top]
    linarith only [eq]
  rcases hits with ⟨_, h⟩ | ⟨_, h⟩ <;> rw [top, rate] at h
  · exact (h.ne quantized_step_106.1.symm).elim
  · exact (h.ne quantized_step_106.2.symm).elim

theorem compact_heightProposal_unique_below {D p q : ℕ} {w : Witness}
    (cap : D ≤ outputDenominatorMinimum) (hu : CompactStates w.u) (hv : CompactStates w.v)
    (den : w.lam.den < D) (hp : p ≤ 106) (hq : q ≤ 106)
    (hitP : checkOutput p ⟨localFlux, heightProposal⟩ w = true)
    (hitQ : checkOutput q ⟨localFlux, heightProposal⟩ w = true) : p = q := by
  have small := (den.trans_le cap).not_ge
  rcases hp.eq_or_lt with rfl | ltP <;> rcases hq.eq_or_lt with rfl | ltQ
  · rfl
  · exact (small (heightProposal_two_hits_denominator hu hv ltQ hitQ hitP)).elim
  · exact (small (heightProposal_two_hits_denominator hu hv ltP hitP hitQ)).elim
  · exact compact_heightProposal_unique hu hv (by omega) (by omega) hitP hitQ

/-- Distinct precisions need distinct list positions even for just the height proposal. -/
theorem OutputCoverBelow.le_length_106 {D N : ℕ} {ws : List Witness}
    (cover : OutputCoverBelow D N ws) (cap : D ≤ outputDenominatorMinimum) (hi : 106 ≤ N) :
    106 ≤ ws.length := by
  obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
  have position (p : Fin 106) : ∃ i : Fin ws.length,
      checkOutput (p.val + 1) ⟨localFlux, heightProposal⟩ (ws.get i) = true := by
    obtain ⟨w, mem, hit⟩ := (cover.2 (p.val + 1) (by omega) (by omega) _ _ decoded).mpr fail
    obtain ⟨i, rfl⟩ := List.mem_iff_get.mp mem
    exact ⟨i, hit⟩
  obtain ⟨f, hit⟩ := Classical.axiomOfChoice position
  have inj : Function.Injective f := by
    intro p q eq
    have hp := hit p
    rw [eq] at hp
    obtain ⟨hu, hv, _, den⟩ := cover.1 _ (ws.get_mem (f q))
    exact Fin.ext (Nat.succ.inj
      (compact_heightProposal_unique_below cap hu hv den p.isLt q.isLt hp (hit q)))
  simpa only [Fintype.card_fin] using Fintype.card_le_of_injective f inj

theorem denominatorWitness_cover {D : ℕ} (large : outputDenominatorMinimum < D) (N : ℕ) :
    OutputCoverBelow D N (outputWithTail denominatorWitness) := by
  have cap : 10^33 ≤ D := le_trans (by decide +kernel) large.le
  refine outputWithTail_cover cap ?_ denominatorWitness_checkOutput_iff N
  obtain ⟨hu, hv, num, den⟩ := denominatorWitness_fields
  exact ⟨hu, hv, by rw [num]; decide, by rw [den]; exact large⟩

/-- The bound is strict, so the first successful cap is the minimum denominator plus one. -/
theorem output_denominator_cutoff (D : ℕ) :
    (∃ ws : List Witness, ws.length ≤ 105 ∧ ∀ N, OutputCoverBelow D N ws) ↔
      outputDenominatorMinimum < D := by
  constructor
  · rintro ⟨ws, len, cover⟩
    by_contra! cap
    have := (cover 106).le_length_106 cap le_rfl
    omega
  · exact fun large => ⟨_, (outputWithTail_length _).le, denominatorWitness_cover large⟩

theorem output_denominator_minimum_all {D : ℕ} (cap : 10^33 ≤ D) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ ∀ N, OutputCoverBelow D N ws}
      (if outputDenominatorMinimum < D then 105 else 106) := by
  split
  next large =>
    refine ⟨⟨_, outputWithTail_length _, denominatorWitness_cover large⟩, ?_⟩
    rintro _ ⟨ws, rfl, cover⟩
    exact (cover 105).le_length le_rfl
  next small =>
    refine ⟨⟨_, outputList106_length, fun N =>
      ((outputCoverBelow_iff N _).mpr (outputList106_cover N)).mono cap⟩, ?_⟩
    rintro _ ⟨ws, rfl, cover⟩
    exact (cover 106).le_length_106 (le_of_not_gt small) le_rfl

theorem output_denominator_minimum {D N : ℕ} (cap : 10^33 ≤ D) (lo : 1 ≤ N) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ OutputCoverBelow D N ws}
      (min N (if outputDenominatorMinimum < D then 105 else 106)) := by
  rcases lt_or_ge N 106 with hi | hi
  · rw [min_eq_left (show N ≤ (if outputDenominatorMinimum < D then 105 else 106) by split <;> omega)]
    obtain ⟨ws, len, cover⟩ := (output_minimum lo (by omega)).1
    refine ⟨⟨ws, len, ((outputCoverBelow_iff N ws).mpr cover).mono cap⟩, ?_⟩
    rintro _ ⟨zs, rfl, fields, covers⟩
    obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
    apply compact_heightProposal_cover_length (by omega) zs
    · exact fun w mem => ⟨(fields w mem).1, (fields w mem).2.1⟩
    · exact fun p hp bound => (covers p hp bound _ _ decoded).mpr fail
  rw [min_eq_right (show (if outputDenominatorMinimum < D then 105 else 106) ≤ N by split <;> omega)]
  obtain ⟨ws, len, cover⟩ := (output_denominator_minimum_all cap).1
  refine ⟨⟨ws, len, cover N⟩, ?_⟩
  rintro _ ⟨zs, rfl, h⟩
  split
  · exact h.le_length (by omega)
  next small => exact h.le_length_106 (le_of_not_gt small) hi

end NumSpec.Edge
