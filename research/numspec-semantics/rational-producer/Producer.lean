namespace NumSpec.Edge

/-- Return the first failing prefix, the probes in order and the saved witness. -/
def localDirectCertificate (c : ℚ) : Option (ℕ × List ℕ × Witness) :=
  if c ≤ 1/3 then none
  else
    let r := localBracketIndex c
    let probe := fun B => (searchRuns ⟨Paper.localFlux, c⟩ (levels B)).1
    let result := Halving.bisectCached probe ((2 * r) ^ 2) ((2 * r + 4) ^ 2)
    result.2.2.map fun w => (result.1, result.2.1, w)

theorem localDirectCertificate_spec {c : ℚ} {N : ℕ} (least : localLeast c = some N) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    ∃ bs w, localDirectCertificate c = some (N, bs, w) ∧ localDirect c = some (N, bs) ∧
      searchQuadratic s (levels N) = some w ∧ checkFirstPrefix s N w = true ∧
      N ∈ bs ∧ N - 1 ∈ bs := by
  intro s
  have hc : 1/3 < c := lt_of_not_ge fun h => by
    rw [(localLeast_none_iff c).mpr h] at least
    contradiction
  obtain ⟨n, hn, _, spec⟩ := localLeast_spec hc
  rw [least, Option.some.injEq] at hn
  subst n
  have threshold (B : ℕ) : (searchQuadratic s (levels B)).isSome = true ↔ N ≤ B := by
    rw [Option.isSome_iff_exists, ← spec B]
    exact exists_congr fun w => ⟨fun h => ⟨h, searchQuadratic_sound h⟩, And.left⟩
  have failure (B : ℕ) : ¬ HoldsOn s (levels B) ↔ N ≤ B := by
    rw [← searchQuadratic_none_iff, ← ne_eq, ← Option.isSome_iff_ne_none, threshold]
  have first : IsLeast {B | ¬ HoldsOn s (levels B)} N :=
    ⟨(failure N).mpr le_rfl, fun B => (failure B).mp⟩
  obtain ⟨w, hit, _⟩ := (spec N).mpr le_rfl
  obtain ⟨lower, upper⟩ := localLeast_interior least
  obtain ⟨bs, cached, direct, mem, prev⟩ := Halving.bisectCached_spec
    (probe := fun B => searchQuadratic s (levels B))
    (lower.trans_le (Nat.sub_le N 1)) upper.le threshold
  rw [if_neg upper.ne, hit] at cached
  refine ⟨bs, w, ?_, ?_, hit, searchQuadratic_checkFirstPrefix first hit,
    mem.mpr upper, prev.mpr lower⟩
  · unfold s at cached
    rw [localDirectCertificate, if_neg hc.not_ge]
    simp [searchRuns_fst, cached]
  · rw [localDirect, if_neg hc.not_ge]
    exact congrArg some direct

theorem localDirectCertificate_projection (c : ℚ) :
    (localDirectCertificate c).map (fun t => (t.1, t.2.1)) = localDirect c := by
  rcases le_or_gt c (1/3) with hc | hc
  · rw [localDirectCertificate, if_pos hc, localDirect, if_pos hc]
    rfl
  obtain ⟨_, least, _⟩ := localLeast_spec hc
  obtain ⟨bs, w, result, direct, _⟩ := localDirectCertificate_spec least
  rw [result, direct]
  rfl

end NumSpec.Edge
