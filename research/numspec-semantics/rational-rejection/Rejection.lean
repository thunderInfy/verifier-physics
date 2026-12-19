namespace NumSpec.Edge

/-- After the guard passes, rejection requires a predecessor hit and pays for it. -/
theorem checkFirstCenter_reject_of_valid {c : ℚ} {N calls : ℕ} {w : Witness}
    (reject : checkFirstCenter c N w = (false, calls))
    (valid : check ⟨Paper.localFlux, c⟩ w = true) (depth : witnessDepth w = N) :
    1 < calls ∧ ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels (N - 1)) := by
  have guard : (check ⟨Paper.localFlux, c⟩ w && decide (witnessDepth w = N)) = true := by
    simp [valid, depth]
  rw [checkFirstCenter, if_pos guard] at reject
  have hit : (searchCenter c (levels (N - 1))).1 ≠ none := by
    intro miss
    simp [miss] at reject
  have paid : 1 ≤ (searchCenter c (levels (N - 1))).2 := by
    unfold searchCenter at hit ⊢
    exact centerSteps_pos _ _ _ hit
  have count : 1 + (searchCenter c (levels (N - 1))).2 = calls := congrArg Prod.snd reject
  rw [searchCenter_fst, ne_eq, searchQuadratic_none_iff] at hit
  exact ⟨by omega, hit⟩

theorem checkFirstCenter_reject_one_iff {c : ℚ} {N calls : ℕ} {w : Witness}
    (reject : checkFirstCenter c N w = (false, calls)) :
    calls = 1 ↔ check ⟨Paper.localFlux, c⟩ w = false ∨ witnessDepth w ≠ N := by
  constructor
  · intro one
    by_cases valid : check ⟨Paper.localFlux, c⟩ w = true
    · exact Or.inr fun depth => (checkFirstCenter_reject_of_valid reject valid depth).1.ne one.symm
    · exact Or.inl (Bool.eq_false_iff.mpr valid)
  · intro bad
    have guard : (check ⟨Paper.localFlux, c⟩ w && decide (witnessDepth w = N)) ≠ true := by
      rw [ne_eq, Bool.and_eq_true, decide_eq_true_eq]
      rintro ⟨valid, depth⟩
      simp [valid, depth] at bad
    rw [checkFirstCenter, if_neg guard] at reject
    exact congrArg Prod.snd reject.symm

theorem checkFirstCenter_reject_many_iff {c : ℚ} {N calls : ℕ} {w : Witness}
    (reject : checkFirstCenter c N w = (false, calls)) :
    1 < calls ↔ check ⟨Paper.localFlux, c⟩ w = true ∧ witnessDepth w = N ∧
      ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels (N - 1)) := by
  constructor
  · intro many
    have good := mt (checkFirstCenter_reject_one_iff reject).mpr many.ne'
    simp only [not_or, Bool.not_eq_false, not_not] at good
    exact ⟨good.1, good.2, (checkFirstCenter_reject_of_valid reject good.1 good.2).2⟩
  · rintro ⟨valid, depth, _⟩
    exact (checkFirstCenter_reject_of_valid reject valid depth).1

/-- A rejected counterexample with extra calls has an earlier accepted export for the same input. -/
theorem replayPair_reject_many {arg file : List ℕ} {c : ℚ} {N calls : ℕ}
    (reject : replayPair arg file = some (c, N, false, calls)) (many : 1 < calls) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    (∃ w, file = certificateBytes N w ∧ check s w = true ∧ witnessDepth w = N) ∧
    ¬ s.holds ∧ ¬ HoldsOn s (levels (N - 1)) ∧
    ∃ M < N, ∃ k, replayPair arg (exportCodes c) = some (c, M, true, k) ∧
      IsLeast {B | ¬ HoldsOn s (levels B)} M := by
  obtain ⟨_, _, _, _, _, _, w, bytes, ⟨pos, cap, _⟩, result⟩ :=
    (replayPair_iff _ _ _ _ _ _).mp reject
  obtain ⟨valid, depth, fail⟩ := (checkFirstCenter_reject_many_iff result).mp many
  have hc : 8/23 < c := lt_of_not_ge fun le =>
    fail (refineBound_restrict (levels_subset ((Nat.sub_le N 1).trans cap)) ((local_cap_iff c).mpr le))
  have decoded := ((replayPair_eq_some _ _ _ _ _ _).mp reject).1
  obtain ⟨M, k, ok⟩ := (replayPair_exportCodes_iff arg c).mpr ⟨decoded, hc⟩
  obtain ⟨_, _, least⟩ := replayPair_sound ok
  have earlier : M ≤ N - 1 := least.2 fail
  exact ⟨⟨w, bytes, valid, depth⟩, sound _ w valid, fail, M, by omega, k, ok, least⟩

end NumSpec.Edge
