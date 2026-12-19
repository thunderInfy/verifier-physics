namespace NumSpec.Edge

/-- Cache the latest center witness while bisecting the direct square bracket. -/
def localDirectCenter (c : ℚ) : Option (ℕ × List ℕ × Witness) :=
  if c ≤ 1/3 then none
  else
    let r := localBracketIndex c
    let probe := fun B => (searchCenter c (levels B)).1
    let result := Halving.bisectCached probe ((2 * r) ^ 2) ((2 * r + 4) ^ 2)
    result.2.2.map fun w => (result.1, result.2.1, w)

theorem localDirectCenter_eq (c : ℚ) : localDirectCenter c = localDirectCertificate c := by
  have probes : (fun B => (searchCenter c (levels B)).1) =
      (fun B => (searchRuns ⟨Paper.localFlux, c⟩ (levels B)).1) := by
    funext B
    exact (searchCenter_fst c _).trans (searchRuns_fst _ _).symm
  rw [localDirectCenter, localDirectCertificate, probes]

/-- The first two probes are too far apart to both belong to the decisive pair. -/
private theorem square_extra_probe (hit : ℕ → Bool) (r N : ℕ) :
    ∃ K ∈ (Halving.bisect hit ((2 * r) ^ 2) ((2 * r + 4) ^ 2)).2,
      4 ≤ K ∧ K ≠ N ∧ K ≠ N - 1 := by
  have choose (a b : ℕ) (rest : List ℕ) (ha : 4 ≤ a) (hb : 4 ≤ b)
      (gap : a + 4 ≤ b ∨ b + 4 ≤ a) :
      ∃ K ∈ a :: b :: rest, 4 ≤ K ∧ K ≠ N ∧ K ≠ N - 1 := by
    by_cases h : a = N ∨ a = N - 1
    · exact ⟨b, by simp, hb, by omega, by omega⟩
    · exact ⟨a, by simp, ha, by omega, by omega⟩
  rw [Halving.bisect, localBracket_width, Nat.add_sub_cancel_left]
  generalize (2 * r) ^ 2 = lo
  rw [show 16 * (r + 1) = 16 * r + 14 + 1 + 1 by omega,
    Halving.plan, if_neg (by omega), Halving.run]
  dsimp only
  split <;> rw [Halving.plan, if_neg (by omega), Halving.run] <;> apply choose <;> omega

private theorem center_probe_pos (c : ℚ) {K : ℕ} (large : 4 ≤ K) :
    1 ≤ (searchCenter c (levels K)).2 := by
  by_cases miss : searchQuadratic ⟨Paper.localFlux, c⟩ (levels K) = none
  · have two : (levels 4).toFinset.card = 2 := by decide +kernel
    have card : 2 ≤ (levels K).toFinset.card := by
      rw [← two]
      exact Finset.card_le_card (fun _ h => List.mem_toFinset.mpr
        (levels_subset large (List.mem_toFinset.mp h)))
    rw [searchCenter_levels_miss c K miss]
    exact Nat.mul_pos (by omega) (by omega)
  · have hit : (searchCenter c (levels K)).1 ≠ none := by
      rw [searchCenter_fst]
      exact miss
    exact centerSteps_pos _ _ _ hit

/-- Independent replay costs strictly fewer checker calls on every returned trace. -/
theorem localDirectCenter_cost {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    let d := (levels (N - 1)).toFinset.card
    checkFirstCenter c N w = (true, 1 + d * (d - 1)) ∧
    (checkFirstCenter c N w).2 < scheduleCenter c bs ∧
    scheduleCenter c bs + (levels N).toFinset.card + 2 * d * (d - 1) ≤ scheduleRuns s bs ∧
    scheduleCenter c bs < scheduleRuns s bs ∧
    scheduleRuns s bs ≤ scheduleChecks s bs ∧
    scheduleCenter c bs < scheduleChecks s bs := by
  intro s d
  rw [localDirectCenter_eq] at out
  have ok : checkFirstPrefix s N w = true := by
    rw [← checkFirstRuns_fst, (localDirectCertificate_cost out).1]
  have least : localLeast c = some N := by
    rw [← localDirect_fst, ← localDirectCertificate_projection, out]
    rfl
  obtain ⟨bs', w', result, direct, _, _, hit, prev⟩ := localDirectCertificate_spec least
  have same := (Prod.mk.inj (Option.some.inj (result.symm.trans out))).2
  obtain ⟨bs_eq, w_eq⟩ := Prod.mk.inj same
  subst bs' w'
  obtain ⟨_, saving, strict⟩ := checkFirstCenter_schedule ok hit prev
  have runs := scheduleRuns_le s bs
  refine ⟨(checkFirstCenter_exact ok).1, ?_, saving, strict, runs, strict.trans_le runs⟩
  rw [localDirect] at direct
  split at direct
  · contradiction
  have trace := congrArg Prod.snd (Option.some.inj direct)
  have extra := square_extra_probe
    (fun B => (searchQuadratic s (levels B)).isSome) (localBracketIndex c) N
  rw [trace] at extra
  obtain ⟨K, mem, large, ne, nePrev⟩ := extra
  have replay := (checkFirstCenter_schedule ok
    ((List.mem_erase_of_ne ne.symm).mpr hit) ((List.mem_erase_of_ne nePrev.symm).mpr prev)).1
  rw [scheduleCenter, ((List.perm_cons_erase mem).map
    (fun B => (searchCenter c (levels B)).2)).sum_eq, List.map_cons, List.sum_cons]
  exact lt_of_le_of_lt replay (Nat.lt_add_of_pos_left (center_probe_pos c large))

end NumSpec.Edge
