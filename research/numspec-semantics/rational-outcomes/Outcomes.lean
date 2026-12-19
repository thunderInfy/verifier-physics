namespace NumSpec.Edge

/-- For one raw argument, all accepted files give the same proposal, depth and cost. -/
theorem replayPair_accept_unique {arg file file' : List ℕ} {c c' : ℚ} {N N' calls calls' : ℕ}
    (ok : replayPair arg file = some (c, N, true, calls))
    (ok' : replayPair arg file' = some (c', N', true, calls')) :
    c = c' ∧ N = N' ∧ calls = calls' := by
  have decoded := ((replayPair_eq_some _ _ _ _ _ _).mp ok).1
  have decoded' := ((replayPair_eq_some _ _ _ _ _ _).mp ok').1
  have hc := Option.some.inj (decoded.symm.trans decoded')
  subst c'
  have depth := (replayPair_sound ok).2.2.unique (replayPair_sound ok').2.2
  subst N'
  obtain ⟨_, _, _, _, _, _, cost⟩ := replayPair_bounds ok
  obtain ⟨_, _, _, _, _, _, cost'⟩ := replayPair_bounds ok'
  exact ⟨rfl, rfl, (cost rfl).trans (cost' rfl).symm⟩

theorem replayPair_exportCodes_exact_iff (arg : List ℕ) (c : ℚ) (N calls : ℕ) :
    (∃ file, replayPair arg file = some (c, N, true, calls)) ↔
      replayPair arg (exportCodes c) = some (c, N, true, calls) := by
  constructor
  · rintro ⟨file, ok⟩
    obtain ⟨M, k, exported⟩ := (replayPair_roundtrip_iff arg c).mp ⟨file, N, calls, ok⟩
    obtain ⟨_, rfl, rfl⟩ := replayPair_accept_unique ok exported
    exact exported
  · exact fun ok => ⟨exportCodes c, ok⟩

theorem replayPair_reject_many_unique {arg file : List ℕ} {c : ℚ} {N calls : ℕ}
    (reject : replayPair arg file = some (c, N, false, calls)) (many : 1 < calls) :
    ∃ M < N, ∃ k, replayPair arg (exportCodes c) = some (c, M, true, k) ∧
      ∀ (other : List ℕ) (c' : ℚ) (M' k' : ℕ),
        replayPair arg other = some (c', M', true, k') → c' = c ∧ M' = M ∧ k' = k := by
  obtain ⟨_, _, _, M, earlier, k, exported, _⟩ := replayPair_reject_many reject many
  exact ⟨M, earlier, k, exported, fun _ _ _ _ ok => replayPair_accept_unique ok exported⟩

theorem halfWitness_drop_at (r : ℚ) :
    H Paper.spec.flux r halfWitness.u - H Paper.spec.flux r halfWitness.v = (7*r - 6)/36 := by
  norm_num [H, Paper.spec, halfWitness, local_eval, threeG, max_def]
  ring

theorem halfWitness_check_iff (r : ℚ) :
    check Paper.spec { halfWitness with lam := r } = true ↔ 6/7 < r ∧ r ≤ 1 := by
  have strict : H Paper.spec.flux r halfWitness.v < H Paper.spec.flux r halfWitness.u ↔
      6/7 < r := by
    rw [← sub_pos, halfWitness_drop_at]
    constructor <;> intro h <;> linarith
  simp only [check, decide_eq_true_eq, strict]
  constructor
  · rintro ⟨_, ⟨_, box, _⟩, _, _, drop⟩
    norm_num [Paper.spec, halfWitness] at box
    exact ⟨drop, by linarith⟩
  · rintro ⟨lo, hi⟩
    have third : r * (1/3) ≤ 1/2 := by linarith
    refine ⟨by linarith, ?_, ?_, by decide +kernel, lo⟩ <;>
      norm_num [inBox, Paper.spec, halfWitness]
    · exact ⟨third, hi, third⟩
    · exact third

/-- Two canonical certificates for the same argument have distinct bytes and identical results. -/
theorem halfFile_distinct_acceptances :
    let bytes := certificateBytes 12 { halfWitness with lam := 9/10 }
    bytes ≠ halfFileBytes ∧
    replayPair [49, 47, 50] halfFileBytes = some (1/2, 12, true, 31) ∧
    replayPair [49, 47, 50] bytes = some (1/2, 12, true, 31) := by
  dsimp only
  refine ⟨by decide +kernel, halfFile_replayPair, ?_⟩
  let w := { halfWitness with lam := 9/10 }
  obtain ⟨hu, hv⟩ := (witnessDepth_le_iff halfWitness 12).mp (by decide +kernel)
  have ok : checkFirstPrefix Paper.spec 12 w = true :=
    (checkFirstPrefix_iff _ _ _).mpr
      ⟨(halfWitness_check_iff _).mpr (by norm_num), hu, hv, halfFile_pair_refutation.2⟩
  have six : (levels (12 - 1)).toFinset.card = 6 := by decide +kernel
  rw [replayPair_eq_some, replayCompact_iff]
  refine ⟨halfProposal_unpacked, ⟨by decide +kernel, w, rfl, by decide +kernel, ?_⟩⟩
  rw [(checkFirstCenter_exact (c := 1/2) ok).1, six]

end NumSpec.Edge
