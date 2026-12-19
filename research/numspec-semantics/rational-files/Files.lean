namespace NumSpec.Edge

/-- Physical validity forces a predecessor hit. The bound needs no exact search trace. -/
theorem lateFile_reject_bounds :
    ∃ calls, replayPair [49, 47, 50] lateFileBytes = some (1/2, 24, false, calls) ∧
      1 < calls ∧ calls ≤ 133 := by
  obtain ⟨calls, reject⟩ := lateFile_replayPair
  obtain ⟨_, _, _, _, _, _, w, bytes, _, result⟩ :=
    (replayPair_iff _ _ _ _ _ _).mp reject
  rw [(certificateBytes_injective (bytes.symm.trans lateFile_bytes)).2] at result
  have many := (checkFirstCenter_reject_of_valid result lateWitness_check lateWitness_depth).1
  obtain ⟨_, _, _, _, _, bound, _⟩ := replayPair_bounds reject
  have states : (levels (24 - 1)).dedup.length = 12 := by decide +kernel
  rw [states] at bound
  exact ⟨calls, reject, many, bound⟩

theorem halfFile_export_exact :
    replayPair [49, 47, 50] (exportCodes (1/2)) = some (1/2, 12, true, 31) :=
  (replayPair_exportCodes_exact_iff _ _ _ _).mp ⟨halfFileBytes, halfFile_replayPair⟩

/-- The earlier export fixes every accepted result for these argument bytes. -/
theorem lateFile_earlier_unique_export :
    replayPair [49, 47, 50] lateFileBytes = some (1/2, 24, false, 14) ∧
    12 < (24 : ℕ) ∧
    replayPair [49, 47, 50] (exportCodes (1/2)) = some (1/2, 12, true, 31) ∧
    ∀ (file : List ℕ) (c : ℚ) (N calls : ℕ),
      replayPair [49, 47, 50] file = some (c, N, true, calls) → c = 1/2 ∧ N = 12 ∧ calls = 31 := by
  obtain ⟨_, reject, many, _⟩ := lateFile_reject_bounds
  obtain ⟨M, earlier, k, exported, unique⟩ := replayPair_reject_many_unique reject many
  obtain ⟨_, rfl, rfl⟩ := replayPair_accept_unique exported halfFile_export_exact
  exact ⟨lateFile_replayPair_exact, earlier, exported, unique⟩

end NumSpec.Edge
