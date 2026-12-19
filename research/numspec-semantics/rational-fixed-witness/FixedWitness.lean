namespace NumSpec.Edge

local notation "n₀" => (8164965809277261 : ℚ)
local notation "x₀" => ((n₀ - 1) / n₀)
local notation "y₀" => (n₀ / (n₀ + 1))

def fixedWitness : Witness :=
  ⟨33134227998383292813557318480717 / 99402683995149866266379212880292,
    (-x₀, x₀, -x₀), (-x₀, y₀, -x₀)⟩

theorem fixedWitness_levels :
    OnLevels minHeightLevels fixedWitness.u ∧ OnLevels minHeightLevels fixedWitness.v := by
  unfold OnLevels
  decide +kernel

theorem fixedWitness_ratio :
    1 / (y₀ + 2*x₀) < fixedWitness.lam ∧
    fixedWitness.lam < (1 + 1 / refutationLimit) / (3*y₀) := by
  decide +kernel

theorem fixedWitness_drop :
    let w := fixedWitness
    ordered w.u w.v ∧
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v =
      (y₀ - x₀) * (w.lam * (y₀ + 2*x₀) - 1) ∧
    H Paper.localFlux w.lam w.v < H Paper.localFlux w.lam w.u := by
  decide +kernel

theorem fixedWitness_check {c : ℚ} (den : c.den < 10^32) (hc : 1/3 < c) :
    check ⟨Paper.localFlux, c⟩ fixedWitness = true := by
  have pos : 0 < fixedWitness.lam := lt_trans (by decide +kernel) fixedWitness_ratio.1
  have upper := (lt_div_iff₀ (by decide +kernel : 0 < 3*y₀)).mp fixedWitness_ratio.2
  have boxY : fixedWitness.lam * y₀ ≤ c := by
    linarith only [upper, refutation_gap den hc]
  have boxX := (mul_le_mul_of_nonneg_left (by decide +kernel : x₀ ≤ y₀) pos.le).trans boxY
  have negX : fixedWitness.lam * |-x₀| ≤ c := by
    rw [abs_neg, abs_of_nonneg (by decide +kernel : 0 ≤ x₀)]
    exact boxX
  rw [check, decide_eq_true_eq]
  refine ⟨pos, ⟨negX, ?_, negX⟩, ⟨negX, ?_, negX⟩, fixedWitness_drop.1, fixedWitness_drop.2.2⟩
  · simpa only [abs_of_nonneg (by decide +kernel : 0 ≤ fixedWitness.u.2.1)] using boxX
  · simpa only [abs_of_nonneg (by decide +kernel : 0 ≤ fixedWitness.v.2.1)] using boxY

theorem fixedWitness_check_iff {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    check ⟨Paper.localFlux, c⟩ fixedWitness = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  refine ⟨sound _ _, fun fail => fixedWitness_check ((unpackProposal_iff _ _).mp decoded).2.2.1 ?_⟩
  exact lt_of_not_ge (mt (local_holds_iff c).mpr fail)

theorem fixedWitness_fields :
    CompactStates fixedWitness.u ∧ CompactStates fixedWitness.v ∧
    fixedWitness.lam.num.natAbs < 10^33 ∧ fixedWitness.lam.den < 10^33 ∧
    64 < witnessDepth fixedWitness := by
  decide +kernel

/-- The replay driver supplies the decimal list read from the file, including its LF. -/
theorem fixedFile_bytes : fixedFileBytes = certificateBytes 64 fixedWitness := by
  decide +kernel

theorem fixedFile_length : fixedFileBytes.length = 297 := by decide +kernel

theorem replayPair_fixedFile (arg : List ℕ) :
    replayPair arg fixedFileBytes = (unpackProposal arg).map fun c => (c, 64, false, 1) := by
  cases decoded : unpackProposal arg with
  | none => simp [replayPair, decoded]
  | some c =>
    obtain ⟨pos, num, den, spell⟩ := (unpackProposal_iff _ _).mp decoded
    obtain ⟨hu, hv, hn, hd, depth⟩ := fixedWitness_fields
    apply (replayPair_iff _ _ c 64 false 1).mpr
    refine ⟨spell, spell ▸ proposalBytes_length num den, pos, num, den,
      by rw [fixedFile_length]; decide, fixedWitness, fixedFile_bytes,
      ⟨by decide, le_rfl, hu, hv, hn, hd⟩, ?_⟩
    simp [checkFirstCenter, depth.ne']

theorem diagnosePair_fixedFile (arg : List ℕ) :
    diagnosePair arg fixedFileBytes = (probeProposal arg).map fun (c, refuted) =>
      (c, 64, if refuted then .wrongDepth else .invalidWitness, 1) := by
  unfold probeProposal
  cases decoded : unpackProposal arg with
  | none => simp [diagnosePair, decoded]
  | some c =>
    have report := replayPair_fixedFile arg
    rw [fixedFile_bytes, decoded, Option.map_some] at report
    have same : check ⟨Paper.localFlux, c⟩ fixedWitness =
        check ⟨Paper.localFlux, c⟩ (refutationWitness c) := by
      apply Bool.eq_iff_iff.mpr
      rw [fixedWitness_check_iff decoded,
        refutationWitness_check_iff ((unpackProposal_iff _ _).mp decoded).2.2.1]
    rw [fixedFile_bytes, diagnosePair_of_replayPair report, same]
    rfl

end NumSpec.Edge
