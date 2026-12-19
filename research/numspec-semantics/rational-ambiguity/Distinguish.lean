namespace NumSpec.Edge

/-- Recover a diagnosis from the compact decision, call count and physical validity. -/
def diagnosisTag (ok : Bool) (calls : ℕ) (valid : Bool) : Diagnosis :=
  if ok then .accepted
  else if 1 < calls then .nonminimal
  else if valid then .wrongDepth
  else .invalidWitness

theorem diagnosePair_tag {arg file : List ℕ} {c : ℚ} {N calls : ℕ} {d : Diagnosis}
    (result : diagnosePair arg file = some (c, N, d, calls)) :
    replayPair arg file = some (c, N, d.toBool, calls) ∧
    ∃ w, file = certificateBytes N w ∧
      (check ⟨Paper.localFlux, c⟩ w = true ↔ d ≠ .invalidWitness) ∧
      d = diagnosisTag d.toBool calls (check ⟨Paper.localFlux, c⟩ w) := by
  have report : replayPair arg file = some (c, N, d.toBool, calls) := by
    rw [← diagnosePair_projection, result]
    rfl
  obtain ⟨_, _, w, bytes, _, run, invalid, wrong, earlier, _⟩ := diagnosePair_sound result
  refine ⟨report, w, bytes, ?_, ?_⟩
  · simpa only [Bool.not_eq_false] using invalid.not.symm
  unfold diagnosisTag
  split
  · rename_i ok
    cases d <;> first | rfl | contradiction
  · rename_i rejected
    have reject : checkFirstCenter c N w = (false, calls) := by
      rw [← diagnoseCenter_projection, run, Prod.map_apply, Bool.eq_false_iff.mpr rejected]
      rfl
    obtain ⟨pos, _, _, _, paid, _⟩ := replayPair_bounds report
    split
    · rename_i many
      obtain ⟨valid, depth, fail⟩ := (checkFirstCenter_reject_many_iff reject).mp many
      exact earlier.mpr ⟨valid, depth, N - 1, by omega, fail⟩
    · have bad := (checkFirstCenter_reject_one_iff reject).mp (by omega)
      split
      · rename_i valid
        exact wrong.mpr ⟨valid, bad.resolve_left (by simp [valid])⟩
      · exact invalid.mpr (Bool.eq_false_iff.mpr (by assumption))

/-- Lift a compact report on canonical bytes back to the exact diagnostic. -/
theorem diagnosePair_of_replayPair {arg : List ℕ} {c : ℚ} {N calls : ℕ} {ok : Bool} {w : Witness}
    (report : replayPair arg (certificateBytes N w) = some (c, N, ok, calls)) :
    diagnosePair arg (certificateBytes N w) =
      some (c, N, diagnosisTag ok calls (check ⟨Paper.localFlux, c⟩ w), calls) := by
  rw [← diagnosePair_projection, Option.map_eq_some_iff] at report
  obtain ⟨⟨c, N, d, calls⟩, result, eq⟩ := report
  simp only [Prod.mk.injEq] at eq
  obtain ⟨rfl, rfl, rfl, rfl⟩ := eq
  obtain ⟨_, v, bytes, _, tag⟩ := diagnosePair_tag result
  have same := (certificateBytes_injective bytes).2
  subst v
  rw [← tag]
  exact result

/-- Predicting every tag would also predict the missing validity bit. -/
theorem replayPair_cannot_predict_diagnosis
    (predict : List ℕ → ℕ → Option (ℚ × ℕ × Bool × ℕ) → Diagnosis) :
    let arg : List ℕ := [56, 47, 50, 51]
    ¬ ∀ file c N d calls, diagnosePair arg file = some (c, N, d, calls) →
      predict arg file.length (replayPair arg file) = d := by
  intro arg correct
  apply replayPair_cannot_predict_check fun a n r => decide (predict a n r ≠ .invalidWitness)
  intro N w file present
  change replayPair arg file ≠ none at present
  rw [← diagnosePair_projection, ne_eq, Option.map_eq_none_iff] at present
  obtain ⟨⟨c, M, d, calls⟩, result⟩ := Option.ne_none_iff_exists'.mp present
  obtain ⟨report, v, bytes, bit, _⟩ := diagnosePair_tag result
  have proposal := ((replayPair_eq_some _ _ _ _ _ _).mp report).1
  have bound : c = 8/23 := Option.some.inj (proposal.symm.trans ambiguity_proposal)
  have same : w = v := (certificateBytes_injective bytes).2
  subst c v
  rw [correct _ _ _ _ _ result]
  exact Bool.eq_iff_iff.mpr (decide_eq_true_iff.trans bit.symm)

theorem dropFile_bytes : dropFileBytes = certificateBytes 64 (ambiguityWitness (16/17)) := by
  decide +kernel

theorem tieFile_bytes : tieFileBytes = certificateBytes 64 (ambiguityWitness (15/16)) := by
  decide +kernel

theorem dropFile_diagnosis :
    diagnosePair [56, 47, 50, 51] dropFileBytes = some (8/23, 64, .wrongDepth, 1) := by
  rw [dropFile_bytes, diagnosePair_of_replayPair ambiguity_replays.1, ambiguity_checks.1]
  rfl

theorem tieFile_diagnosis :
    diagnosePair [56, 47, 50, 51] tieFileBytes = some (8/23, 64, .invalidWitness, 1) := by
  rw [tieFile_bytes, diagnosePair_of_replayPair ambiguity_replays.2, ambiguity_checks.2]
  rfl

theorem dropFile_refutation : ¬ (⟨Paper.localFlux, 8/23⟩ : Claim).holds :=
  diagnosePair_refutes dropFile_diagnosis (by decide)

end NumSpec.Edge
