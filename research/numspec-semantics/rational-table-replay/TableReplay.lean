namespace NumSpec.Edge

/-- The argument and table determine exactly which accepted result is attainable. -/
theorem replayPair_table_iff (arg : List ℕ) (c : ℚ) (N k : ℕ) :
    (∃ file, replayPair arg file = some (c, N, true, k)) ↔
      unpackProposal arg = some c ∧ localTable c = some (N, k) := by
  have lookup {file : List ℕ} {M j : ℕ}
      (ok : replayPair arg file = some (c, M, true, j)) : localTable c = some (M, j) := by
    obtain ⟨_, cap, _, _, _, _, cost⟩ := replayPair_bounds ok
    exact (localTable_iff c M j).mpr ⟨cap, (replayPair_sound ok).2.2, cost rfl⟩
  constructor
  · rintro ⟨file, ok⟩
    exact ⟨((replayPair_eq_some _ _ _ _ _ _).mp ok).1, lookup ok⟩
  · rintro ⟨decoded, row⟩
    have above : 8/23 < c := lt_of_not_ge fun le =>
      Option.some_ne_none _ (row.symm.trans ((localTable_none_iff c).mpr le))
    obtain ⟨file, M, j, ok⟩ := (replayPair_exists_iff arg c).mpr ⟨decoded, above⟩
    obtain ⟨rfl, rfl⟩ := Prod.mk.inj (Option.some.inj ((lookup ok).symm.trans row))
    exact ⟨file, ok⟩

theorem replayPair_export_table_iff (arg : List ℕ) (c : ℚ) (N k : ℕ) :
    replayPair arg (exportCodes c) = some (c, N, true, k) ↔
      unpackProposal arg = some c ∧ localTable c = some (N, k) :=
  (replayPair_exportCodes_exact_iff arg c N k).symm.trans (replayPair_table_iff arg c N k)

/-- A supplied file must itself decode and pass the witness check at the table depth. -/
theorem replayPair_file_table_iff (arg file : List ℕ) (c : ℚ) (N k : ℕ) :
    replayPair arg file = some (c, N, true, k) ↔
      unpackProposal arg = some c ∧ localTable c = some (N, k) ∧ file.length ≤ 4096 ∧
      ∃ w, unpackCertificate file = some (N, w) ∧
        (1 ≤ N ∧ N ≤ 64 ∧ CompactStates w.u ∧ CompactStates w.v ∧
          w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33) ∧
        check ⟨Paper.localFlux, c⟩ w = true ∧ witnessDepth w = N := by
  constructor
  · intro ok
    obtain ⟨decoded, row⟩ := (replayPair_table_iff arg c N k).mp ⟨file, ok⟩
    obtain ⟨_, compact⟩ := (replayPair_eq_some _ _ _ _ _ _).mp ok
    obtain ⟨input, w, bytes, limits, result⟩ := (replayCompact_iff _ _ _ _ _).mp compact
    have valid : checkFirstPrefix ⟨Paper.localFlux, c⟩ N w = true := by
      rw [← checkFirstCenter_fst, result]
    simp only [checkFirstPrefix, Bool.and_eq_true, decide_eq_true_eq] at valid
    exact ⟨decoded, row, input.1, w, (unpackCertificate_iff _ _ _).mpr bytes, limits,
      valid.1, valid.2.1⟩
  · rintro ⟨decoded, row, size, w, cert, limits, checked, depth⟩
    obtain ⟨pos, num, den, _⟩ := (unpackProposal_iff _ _).mp decoded
    obtain ⟨_, least, cost⟩ := (localTable_iff c N k).mp row
    obtain ⟨hu, hv⟩ := (witnessDepth_le_iff w N).mp depth.le
    have valid : checkFirstPrefix ⟨Paper.localFlux, c⟩ N w = true :=
      (checkFirstPrefix_iff _ _ _).mpr ⟨checked, hu, hv, least⟩
    rw [replayPair_eq_some, replayCompact_iff, cost]
    exact ⟨decoded, ⟨size, pos, num, den⟩, w, (unpackCertificate_iff _ _ _).mp cert,
      limits, (checkFirstCenter_exact valid).1⟩

theorem replayPair_accept_le {arg file : List ℕ} {c : ℚ} {N k : ℕ}
    (ok : replayPair arg file = some (c, N, true, k)) : k ≤ 1191 := by
  have row := ((replayPair_table_iff arg c N k).mp ⟨file, ok⟩).2
  have spec := localTable_spec c
  rw [row] at spec
  exact spec.2.2.2

theorem replayPair_export_15_43 :
    replayPair [49, 53, 47, 52, 51] (exportCodes (15/43)) = some (15/43, 62, true, 1191) := by
  rw [replayPair_export_table_iff, unpackProposal_iff]
  decide +kernel

theorem replayPair_accept_isGreatest :
    IsGreatest {k : ℕ | ∃ arg file c N, replayPair arg file = some (c, N, true, k)} 1191 := by
  refine ⟨⟨_, _, _, _, replayPair_export_15_43⟩, ?_⟩
  rintro k ⟨arg, file, c, N, ok⟩
  exact replayPair_accept_le ok

end NumSpec.Edge
