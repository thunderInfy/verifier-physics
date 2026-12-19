namespace NumSpec.Edge

/-- With center one the update is 1 − 2r, so the step ratio sets the midpoint. -/
def output105 : Witness :=
  let M : ℚ := 10^32 - 1
  let y := M / (M - 1)
  let A : ℚ := (2^107 + 1) / (3 * 2^107)
  ⟨(1 - A) / 2, (-1, 1, -1), (-1, y, -1)⟩

theorem output105_fields :
    let w := output105
    CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 := by
  decide +kernel

theorem output105_den : output105.lam.den = 2^108 := by
  decide +kernel

theorem output105_guards :
    let w := output105
    0 < w.lam ∧ inBox w.lam ((1 + 1 / refutationLimit) / 3) w.u ∧
      inBox w.lam ((1 + 1 / refutationLimit) / 3) w.v ∧ ordered w.u w.v := by
  decide +kernel

theorem output105_values :
    let w := output105
    let A := H Paper.localFlux w.lam w.u
    A = (2^107 + 1) / (3 * 2^107) ∧ A ≠ 1/3 ∧ A ≠ w.u.2.1 / 3 := by
  decide +kernel

theorem output105_midpoint :
    2^107 * H Paper.localFlux output105.lam output105.u =
      54086425609737787797192670096043 := by
  decide +kernel

theorem output105_tie : ProposalTie 105 (H Paper.localFlux output105.lam output105.u) := by
  refine ⟨27043212804868893898596335048021, ?_⟩
  rw [show 105 + 2 = (107 : ℕ) by rfl, output105_midpoint]
  decide +kernel

theorem output105_reversal :
    let w := output105
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    1/4 < B ∧ B < A ∧ A < 1/2 ∧
    proposalIndex 105 B < proposalIndex 105 A ∧ proposalIndex 106 B = proposalIndex 106 A := by
  decide +kernel

theorem output105_even_reversal :
    let w := output105
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    evenProposalIndex 105 B < evenProposalIndex 105 A ∧
    evenProposalIndex 106 B = evenProposalIndex 106 A := by
  decide +kernel

theorem output105_checkOutput {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    (checkOutput 105 ⟨Paper.localFlux, c⟩ output105 = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds) ∧
    checkOutput 106 ⟨Paper.localFlux, c⟩ output105 = false := by
  obtain ⟨_, _, _, drop, same⟩ := output105_reversal
  constructor
  · refine ⟨checkOutput_sound, fun fail => ?_⟩
    have hc := lt_of_not_ge (mt (local_holds_iff c).mpr fail)
    have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
      rw [div_le_iff₀ (by norm_num), mul_comm]
      exact refutation_gap ((unpackProposal_iff _ _).mp decoded).2.2.1 hc
    have widen {r : ℚ} {t : Triple ℚ} (h : inBox r ((1 + 1 / refutationLimit) / 3) t) :
        inBox r c t := ⟨h.1.trans gap, h.2.1.trans gap, h.2.2.trans gap⟩
    obtain ⟨pos, hu, hv, ord⟩ := output105_guards
    rw [checkOutput, decide_eq_true_eq]
    exact ⟨pos, widen hu, widen hv, ord, drop⟩
  · rw [Bool.eq_false_iff, Ne, checkOutput_iff_boundary, ← proposalIndex_lt_iff_boundary]
    exact fun hit => (ne_of_lt hit.2) same

def outputList105 : List Witness :=
  (List.range' 1 104).map outputFamily ++ [output105]

theorem outputList105_length : outputList105.length = 105 := by
  simp [outputList105]

theorem mem_outputList105 {w : Witness} :
    w ∈ outputList105 ↔ (∃ p, 1 ≤ p ∧ p ≤ 104 ∧ w = outputFamily p) ∨ w = output105 := by
  rw [outputList105, List.mem_append, List.mem_map, List.mem_singleton]
  refine or_congr ?_ Iff.rfl
  constructor
  · rintro ⟨p, hp, rfl⟩
    obtain ⟨lo, hi⟩ := List.mem_range'_1.mp hp
    exact ⟨p, lo, by omega, rfl⟩
  · rintro ⟨p, lo, hi, rfl⟩
    exact ⟨p, List.mem_range'_1.mpr ⟨lo, by omega⟩, rfl⟩

theorem outputList105_fields {w : Witness} (hw : w ∈ outputList105) :
    CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 := by
  rcases mem_outputList105.mp hw with ⟨p, lo, hi, rfl⟩ | rfl
  · exact outputFamily_fields lo hi
  · exact output105_fields

theorem outputList105_binade {w : Witness} (hw : w ∈ outputList105) :
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    (1/4 ≤ A ∧ A < 1/2) ∧ (1/4 ≤ B ∧ B < 1/2) := by
  have bounds : 1/4 < H Paper.localFlux w.lam w.v ∧
      H Paper.localFlux w.lam w.v < H Paper.localFlux w.lam w.u ∧
      H Paper.localFlux w.lam w.u < 1/2 := by
    rcases mem_outputList105.mp hw with ⟨p, lo, hi, rfl⟩ | rfl
    · obtain ⟨lower, drop, upper, _⟩ := outputFamily_reversal lo hi
      exact ⟨lower, drop, upper⟩
    · obtain ⟨lower, drop, upper, _⟩ := output105_reversal
      exact ⟨lower, drop, upper⟩
  obtain ⟨lower, drop, upper⟩ := bounds
  exact ⟨⟨(lower.trans drop).le, upper⟩, lower.le, drop.trans upper⟩

theorem outputList105_iff {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 105)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    (∃ w ∈ outputList105, checkOutput p ⟨Paper.localFlux, c⟩ w = true) ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  constructor
  · rintro ⟨_, _, hit⟩
    exact checkOutput_sound hit
  · intro fail
    rcases hi.eq_or_lt with rfl | lt
    · exact ⟨output105, mem_outputList105.mpr (.inr rfl), (output105_checkOutput decoded).1.mpr fail⟩
    · have cap : p ≤ 104 := by omega
      exact ⟨outputFamily p, mem_outputList105.mpr (.inl ⟨p, lo, cap, rfl⟩),
        (outputFamily_checkOutput lo cap decoded).1.mpr fail⟩

end NumSpec.Edge
