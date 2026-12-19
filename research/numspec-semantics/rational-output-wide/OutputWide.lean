namespace NumSpec.Edge

/-- Only the strict bound on the reduced step denominator varies. -/
def OutputCoverBelow (D N : ℕ) (ws : List Witness) : Prop :=
  (∀ w ∈ ws, CompactStates w.u ∧ CompactStates w.v ∧
    w.lam.num.natAbs < 10^33 ∧ w.lam.den < D) ∧
  ∀ p : ℕ, 1 ≤ p → p ≤ N → ∀ arg c, unpackProposal arg = some c →
    ((∃ w ∈ ws, checkOutput p ⟨Paper.localFlux, c⟩ w = true) ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)

theorem OutputCoverBelow.mono {D E N : ℕ} {ws : List Witness}
    (h : OutputCoverBelow D N ws) (le : D ≤ E) : OutputCoverBelow E N ws := by
  refine ⟨?_, h.2⟩
  intro w mem
  obtain ⟨hu, hv, num, den⟩ := h.1 w mem
  exact ⟨hu, hv, num, den.trans_le le⟩

theorem outputCoverBelow_iff (N : ℕ) (ws : List Witness) :
    OutputCoverBelow (10^33) N ws ↔ CompactOutputCover N ws := Iff.rfl

/-- Transport the existing minima at the original denominator limit. -/
theorem output_minimum_below_33 {N : ℕ} (lo : 1 ≤ N) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ OutputCoverBelow (10^33) N ws}
      (min N 106) := by
  simp only [outputCoverBelow_iff]
  exact output_minimum_saturation lo

theorem output_minimum_below_33_all :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ ∀ N, OutputCoverBelow (10^33) N ws}
      106 := by
  simp only [outputCoverBelow_iff]
  exact output_minimum_all

/-- The lower bound uses the two compact triples alone. -/
theorem OutputCoverBelow.le_length {D N : ℕ} {ws : List Witness}
    (h : OutputCoverBelow D N ws) (hi : 105 ≤ N) : 105 ≤ ws.length := by
  obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
  apply compact_heightProposal_cover_length le_rfl ws
  · exact fun w mem => ⟨(h.1 w mem).1, (h.1 w mem).2.1⟩
  · exact fun p lo hp => (h.2 p lo (hp.trans hi) _ _ decoded).mpr fail

def outputWithTail (w : Witness) : List Witness :=
  (List.range' 1 104).map outputFamily ++ [w]

theorem outputWithTail_length (w : Witness) : (outputWithTail w).length = 105 := by
  simp [outputWithTail]

theorem outputWithTail_cover {D : ℕ} {w : Witness} (cap : 10^33 ≤ D)
    (fields : CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < D)
    (tail : ∀ {p : ℕ}, 105 ≤ p → ∀ {arg : List ℕ} {c : ℚ}, unpackProposal arg = some c →
      (checkOutput p ⟨Paper.localFlux, c⟩ w = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds))
    (N : ℕ) : OutputCoverBelow D N (outputWithTail w) := by
  constructor
  · intro z mem
    rw [outputWithTail, List.mem_append, List.mem_map, List.mem_singleton] at mem
    rcases mem with ⟨p, hp, rfl⟩ | rfl
    · obtain ⟨lo, hi⟩ := List.mem_range'_1.mp hp
      obtain ⟨hu, hv, num, den⟩ := outputFamily_fields lo (by omega)
      exact ⟨hu, hv, num, den.trans_le cap⟩
    · exact fields
  · intro p lo _ arg c decoded
    constructor
    · rintro ⟨_, _, hit⟩
      exact checkOutput_sound hit
    · intro fail
      rcases le_or_gt p 104 with hi | hi
      · refine ⟨outputFamily p, List.mem_append.mpr (.inl ?_),
          (outputFamily_checkOutput lo hi decoded).1.mpr fail⟩
        exact List.mem_map.mpr ⟨p, List.mem_range'_1.mpr ⟨lo, by omega⟩, rfl⟩
      · exact ⟨w, List.mem_append.mpr (.inr (List.mem_singleton.mpr rfl)),
          (tail hi decoded).mpr fail⟩

def outputWide : Witness :=
  let x := refutationLimit - 3
  let y := x + 1
  ⟨18 / (54*x + 1), (-x, x, -x), (-x, y, -x)⟩

theorem outputWide_fields :
    CompactStates outputWide.u ∧ CompactStates outputWide.v ∧
      outputWide.lam.num = 18 ∧ 10^33 ≤ outputWide.lam.den ∧ outputWide.lam.den < 10^34 := by
  decide +kernel

theorem outputWide_guards :
    let w := outputWide
    0 < w.lam ∧ inBox w.lam ((1 + 1 / refutationLimit) / 3) w.u ∧
      inBox w.lam ((1 + 1 / refutationLimit) / 3) w.v ∧ ordered w.u w.v := by
  decide +kernel

theorem outputWide_drop :
    let w := outputWide
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    A - B = 17 / (54 * (refutationLimit - 3) + 1) ∧ 1 / 2^108 < A - B := by
  decide +kernel

private theorem outputWide_gap {a b : ℚ} (drop : 1 / 2^108 < a - b)
    {p : ℕ} (large : 107 ≤ p) : proposalIndex p b < proposalIndex p a := by
  have scale : (2 : ℚ)^108 ≤ 2^(p+1) := pow_le_pow_right₀ (by decide) (by omega)
  have gap := (one_div_le_one_div_of_le (by positivity) scale).trans_lt drop
  rw [div_lt_iff₀ (by positivity), mul_comm, mul_sub] at gap
  unfold proposalIndex
  rw [← Int.add_one_le_iff, ← Int.floor_add_one]
  apply Int.floor_mono
  linarith only [gap]

/-- The first two precisions need their actual indices. From 107 the gap suffices. -/
theorem outputWide_index {p : ℕ} (hp : 105 ≤ p) :
    let w := outputWide
    proposalIndex p (H Paper.localFlux w.lam w.v) < proposalIndex p (H Paper.localFlux w.lam w.u) := by
  rcases lt_or_ge p 107 with small | large
  · have near : p = 105 ∨ p = 106 := by omega
    rcases near with rfl | rfl <;> decide +kernel
  exact outputWide_gap outputWide_drop.2 large

theorem outputWide_checkOutput_iff {p : ℕ} (hp : 105 ≤ p)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    checkOutput p ⟨Paper.localFlux, c⟩ outputWide = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  refine ⟨fun hit => checkOutput_sound hit, ?_⟩
  intro fail
  have hc := lt_of_not_ge (mt (local_holds_iff c).mpr fail)
  have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
    rw [div_le_iff₀ (by norm_num), mul_comm]
    exact refutation_gap ((unpackProposal_iff _ _).mp decoded).2.2.1 hc
  have widen {r : ℚ} {s : Triple ℚ} (h : inBox r ((1 + 1 / refutationLimit) / 3) s) :
      inBox r c s := ⟨h.1.trans gap, h.2.1.trans gap, h.2.2.trans gap⟩
  obtain ⟨pos, hu, hv, ord⟩ := outputWide_guards
  rw [checkOutput, decide_eq_true_eq]
  exact ⟨pos, widen hu, widen hv, ord, outputWide_index hp⟩

/-- The list is independent of both the denominator budget and the precision ceiling. -/
theorem outputWide_cover {d : ℕ} (hd : 34 ≤ d) (N : ℕ) :
    OutputCoverBelow (10^d) N (outputWithTail outputWide) := by
  have cap : (10 : ℕ)^34 ≤ 10^d := Nat.pow_le_pow_right (by decide) hd
  refine OutputCoverBelow.mono ?_ cap
  refine outputWithTail_cover (by decide) ?_ outputWide_checkOutput_iff N
  obtain ⟨hu, hv, num, _, den⟩ := outputWide_fields
  exact ⟨hu, hv, by rw [num]; decide, den⟩

theorem outputWide_iff {p : ℕ} (lo : 1 ≤ p)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    (∃ w ∈ outputWithTail outputWide, checkOutput p ⟨Paper.localFlux, c⟩ w = true) ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds :=
  (outputWide_cover (d := 34) le_rfl p).2 p lo le_rfl arg c decoded

theorem output_minimum_wide {d N : ℕ} (hd : 34 ≤ d) (hi : 105 ≤ N) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ OutputCoverBelow (10^d) N ws} 105 := by
  refine ⟨⟨outputWithTail outputWide, outputWithTail_length _, outputWide_cover hd N⟩, ?_⟩
  rintro _ ⟨ws, rfl, h⟩
  exact h.le_length hi

theorem output_minimum_wide_all {d : ℕ} (hd : 34 ≤ d) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ ∀ N, OutputCoverBelow (10^d) N ws} 105 := by
  refine ⟨⟨outputWithTail outputWide, outputWithTail_length _, outputWide_cover hd⟩, ?_⟩
  rintro _ ⟨ws, rfl, h⟩
  exact (h 105).le_length le_rfl

end NumSpec.Edge
