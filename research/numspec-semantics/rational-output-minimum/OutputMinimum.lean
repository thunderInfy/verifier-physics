namespace NumSpec.Edge

/-- The same list is used for every precision and every decoded input. -/
def CompactOutputCover (N : ℕ) (ws : List Witness) : Prop :=
  (∀ w ∈ ws, CompactStates w.u ∧ CompactStates w.v ∧
    w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33) ∧
  ∀ p : ℕ, 1 ≤ p → p ≤ N → ∀ arg c, unpackProposal arg = some c →
    ((∃ w ∈ ws, checkOutput p ⟨Paper.localFlux, c⟩ w = true) ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)

/-- One compact pair of triples can hit the height proposal at most once through 105. -/
theorem compact_heightProposal_unique {w : Witness} {p q : ℕ}
    (hu : CompactStates w.u) (hv : CompactStates w.v) (hp : p ≤ 105) (hq : q ≤ 105)
    (hitP : checkOutput p ⟨Paper.localFlux, heightProposal⟩ w = true)
    (hitQ : checkOutput q ⟨Paper.localFlux, heightProposal⟩ w = true) : p = q := by
  refine checkOutput_unique (s := ⟨Paper.localFlux, heightProposal⟩) (w := w) ?_ hp hq hitP hitQ
  rw [show 105 + 2 = (107 : ℕ) by rfl]
  exact compact_heightProposal_drop hu hv (checkOutput_implies_check hitP)

/-- It suffices to cover one false claim. The step ratio has no field bound here. -/
theorem compact_heightProposal_cover_length {N : ℕ} (hi : N ≤ 105) (ws : List Witness)
    (states : ∀ w ∈ ws, CompactStates w.u ∧ CompactStates w.v)
    (cover : ∀ p : ℕ, 1 ≤ p → p ≤ N →
      ∃ w ∈ ws, checkOutput p ⟨Paper.localFlux, heightProposal⟩ w = true) :
    N ≤ ws.length := by
  refine checkOutput_cover_length ⟨Paper.localFlux, heightProposal⟩ ws N ?_ cover
  intro w mem hit
  obtain ⟨hu, hv⟩ := states w mem
  have gap := compact_heightProposal_drop hu hv hit
  rw [check, decide_eq_true_eq] at hit
  have pos := sub_pos.mpr hit.2.2.2.2
  have scale : (2 : ℚ)^(N+2) ≤ 2^107 :=
    pow_le_pow_right₀ (by decide) (show N + 2 ≤ 107 by omega)
  exact lt_of_le_of_lt (mul_le_mul_of_nonneg_right scale pos.le) gap

private theorem outputFamily_cover {N : ℕ} (cap : N ≤ 104) :
    CompactOutputCover N ((List.range' 1 N).map outputFamily) := by
  constructor
  · intro w mem
    obtain ⟨p, hp, rfl⟩ := List.mem_map.mp mem
    obtain ⟨lo, hi⟩ := List.mem_range'_1.mp hp
    exact outputFamily_fields lo (by omega)
  · intro p lo hi arg c decoded
    constructor
    · rintro ⟨_, _, hit⟩
      exact checkOutput_sound hit
    · intro fail
      exact ⟨outputFamily p, List.mem_map.mpr ⟨p, List.mem_range'_1.mpr ⟨lo, by omega⟩, rfl⟩,
        (outputFamily_checkOutput lo (hi.trans cap) decoded).1.mpr fail⟩

/-- The minimum counts list positions, allowing repetitions. -/
theorem output_minimum {N : ℕ} (_lo : 1 ≤ N) (hi : N ≤ 105) :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ CompactOutputCover N ws} N := by
  constructor
  · rcases hi.eq_or_lt with rfl | lt
    · exact ⟨outputList105, outputList105_length, fun _ mem => outputList105_fields mem,
        fun _ lo hi _ _ decoded => outputList105_iff lo hi decoded⟩
    · exact ⟨(List.range' 1 N).map outputFamily, by simp, outputFamily_cover (by omega)⟩
  · rintro _ ⟨ws, rfl, fields, covers⟩
    obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
    apply compact_heightProposal_cover_length hi ws
    · exact fun w mem => ⟨(fields w mem).1, (fields w mem).2.1⟩
    · exact fun p lo hp => (covers p lo hp _ _ decoded).mpr fail

theorem output_minimum_105 :
    IsLeast {n | ∃ ws : List Witness, ws.length = n ∧ CompactOutputCover 105 ws} 105 :=
  output_minimum (by decide) le_rfl

end NumSpec.Edge
