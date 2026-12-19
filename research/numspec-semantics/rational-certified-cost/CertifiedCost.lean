namespace NumSpec.Edge

/-- Replay the saved witness independently and compare with its discovery trace. -/
theorem localDirectCertificate_cost {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCertificate c = some (N, bs, w)) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    let B := N - 1
    let d := (levels B).toFinset.card
    checkFirstRuns s N w = (true, 1 + 3 * d * (d - 1)) ∧
    (checkFirstRuns s N w).2 ≤ scheduleRuns s bs ∧
    scheduleRuns s bs + prefixSaving B ≤ scheduleChecks s bs ∧
    (c ≤ 1 → scheduleRuns s bs < scheduleChecks s bs) := by
  intro s B d
  have least : localLeast c = some N := by
    rw [← localDirect_fst, ← localDirectCertificate_projection, out]
    rfl
  obtain ⟨bs', w', result, _, _, ok, hit, prev⟩ := localDirectCertificate_spec least
  have same := (Prod.mk.inj (Option.some.inj (result.symm.trans out))).2
  obtain ⟨rfl, rfl⟩ := Prod.mk.inj same
  obtain ⟨cost, replay, saving, strict⟩ := checkFirstRuns_saving ok hit prev
  refine ⟨Prod.ext ((checkFirstRuns_fst _ _ _).trans ok) cost, replay, saving, ?_⟩
  intro upper
  have lower : 1/3 < c := lt_of_not_ge fun h => by
    rw [(localLeast_none_iff c).mpr h] at least
    contradiction
  have index : 1 ≤ localBracketIndex c := by
    apply (le_localBracketIndex_iff lower (n := 1) le_rfl).mpr
    norm_num
    exact upper
  have four : 4 ≤ (2 * localBracketIndex c) ^ 2 :=
    Nat.pow_le_pow_left (Nat.mul_le_mul_left 2 index) 2
  have := four.trans_lt (localLeast_interior least).1
  exact strict (by omega)

end NumSpec.Edge
