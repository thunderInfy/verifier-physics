namespace NumSpec.Edge

def ambiguityWitness (z : ℚ) : Witness :=
  ⟨8/23, (z, -1, z), (z, -z, z)⟩

theorem ambiguity_admissible :
    ∀ z ∈ [(16/17 : ℚ), 15/16],
      let w := ambiguityWitness z
      0 < w.lam ∧ inBox w.lam (8/23) w.u ∧ inBox w.lam (8/23) w.v ∧ ordered w.u w.v := by
  decide +kernel

theorem ambiguity_drops :
    let drop := fun w : Witness => H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v
    drop (ambiguityWitness (16/17)) = 1/6647 ∧ drop (ambiguityWitness (15/16)) = 0 := by
  decide +kernel

theorem ambiguity_checks :
    check ⟨Paper.localFlux, 8/23⟩ (ambiguityWitness (16/17)) = true ∧
    check ⟨Paper.localFlux, 8/23⟩ (ambiguityWitness (15/16)) = false := by
  decide +kernel

theorem ambiguity_refutation : ¬ (⟨Paper.localFlux, 8/23⟩ : Claim).holds :=
  sound _ _ ambiguity_checks.1

/-- The valid witness cannot fit in the declared prefix. -/
theorem ambiguity_depth : 64 < witnessDepth (ambiguityWitness (16/17)) := by
  apply lt_of_not_ge
  intro fits
  obtain ⟨hu, hv⟩ := (witnessDepth_le_iff _ _).mp fits
  exact (not_holdsOn_iff _ _).mpr ⟨ambiguityWitness (16/17), hu, hv, ambiguity_checks.1⟩
    ((local_cap_iff (8/23)).mpr le_rfl)

theorem ambiguity_proposal : unpackProposal [56, 47, 50, 51] = some (8/23) := by
  decide +kernel

theorem ambiguity_no_acceptance :
    ¬ ∃ c file N calls, replayPair [56, 47, 50, 51] file = some (c, N, true, calls) := by
  rintro ⟨c, file, N, calls, accepted⟩
  obtain ⟨decoded, gt⟩ := (replayPair_exists_iff _ c).mp ⟨file, N, calls, accepted⟩
  rw [ambiguity_proposal, Option.some.injEq] at decoded
  exact gt.ne decoded

theorem ambiguity_files :
    certificateBytes 64 (ambiguityWitness (16/17)) ≠ certificateBytes 64 (ambiguityWitness (15/16)) ∧
    (certificateBytes 64 (ambiguityWitness (16/17))).length = 64 ∧
    (certificateBytes 64 (ambiguityWitness (15/16))).length = 64 := by
  decide +kernel

theorem ambiguity_replays :
    replayPair [56, 47, 50, 51] (certificateBytes 64 (ambiguityWitness (16/17))) =
      some (8/23, 64, false, 1) ∧
    replayPair [56, 47, 50, 51] (certificateBytes 64 (ambiguityWitness (15/16))) =
      some (8/23, 64, false, 1) := by
  constructor
  · rw [replayPair_eq_some, replayCompact_iff]
    refine ⟨ambiguity_proposal, ⟨by decide +kernel, ambiguityWitness (16/17), rfl,
      by decide +kernel, ?_⟩⟩
    simp [checkFirstCenter, ambiguity_depth.ne']
  · rw [replayPair_eq_some, replayCompact_iff]
    refine ⟨ambiguity_proposal, ⟨by decide +kernel, ambiguityWitness (15/16), rfl,
      by decide +kernel, ?_⟩⟩
    simp [checkFirstCenter, ambiguity_checks.2]

/-- Even with the argument and byte count, the full report loses the physical check. -/
theorem replayPair_cannot_predict_check
    (predict : List ℕ → ℕ → Option (ℚ × ℕ × Bool × ℕ) → Bool) :
    let arg : List ℕ := [56, 47, 50, 51]
    ¬ ∀ (N : ℕ) (w : Witness),
      let file := certificateBytes N w
      replayPair arg file ≠ none →
        predict arg file.length (replayPair arg file) = check ⟨Paper.localFlux, 8/23⟩ w := by
  dsimp only
  intro correct
  have yes := correct 64 (ambiguityWitness (16/17)) (by simp [ambiguity_replays.1])
  have no := correct 64 (ambiguityWitness (15/16)) (by simp [ambiguity_replays.2])
  rw [ambiguity_files.2.1, ambiguity_replays.1, ambiguity_checks.1] at yes
  rw [ambiguity_files.2.2, ambiguity_replays.2, ambiguity_checks.2] at no
  exact (by decide : true ≠ false) (yes.symm.trans no)

end NumSpec.Edge
