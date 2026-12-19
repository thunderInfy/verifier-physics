namespace NumSpec.Edge

private theorem countList_bound (s : Claim) (ws : List Witness) :
    (countList s ws).2 ≤ ws.length := by
  induction ws with
  | nil => exact le_rfl
  | cons w ws ih =>
    cases h : check s w <;> simp [countList, h, ih]

private theorem centerSteps_bound (s : Claim) (zs : List ℚ) (ps : List (ℚ × ℚ)) :
    (centerSteps s zs ps).2 ≤ zs.length * (ps.filter fun p => p.1 < p.2).length := by
  induction ps with
  | nil => simp [centerSteps]
  | cons p ps ih =>
    by_cases h : p.1 < p.2
    · have block := countList_bound s (centerBlock s p.1 p.2 zs)
      rw [centerBlock, List.length_map, bestPairs_length] at block
      simp only [centerSteps, if_pos h, List.filter_cons, decide_eq_true h, ↓reduceIte,
        List.length_cons, Nat.mul_succ]
      rw [Nat.add_comm _ zs.length]
      split
      · exact block.trans (Nat.le_add_right _ _)
      · exact Nat.add_le_add block ih
    · simpa [centerSteps, h] using ih

theorem searchCenter_levels_bound (c : ℚ) (B : ℕ) :
    let d := (levels B).toFinset.card
    (searchCenter c (levels B)).2 ≤ d * (d - 1) := by
  unfold searchCenter
  dsimp only
  apply (centerSteps_bound _ _ _).trans
  rw [collapseRuns_levels_length, miss_strict_length]

theorem checkFirstCenter_bound (c : ℚ) (N : ℕ) (w : Witness) :
    let d := (levels (N - 1)).toFinset.card
    1 ≤ (checkFirstCenter c N w).2 ∧ (checkFirstCenter c N w).2 ≤ 1 + d * (d - 1) := by
  unfold checkFirstCenter
  split
  · exact ⟨Nat.le_add_right _ _, Nat.add_le_add_left (searchCenter_levels_bound c _) 1⟩
  · exact ⟨le_rfl, Nat.le_add_right _ _⟩

/-- The numerical guards for either verdict on a decoded pair of byte lists. -/
theorem replayPair_bounds {arg file : List ℕ} {c : ℚ} {N calls : ℕ} {ok : Bool}
    (out : replayPair arg file = some (c, N, ok, calls)) :
    let d := (levels (N - 1)).dedup.length
    1 ≤ N ∧ N ≤ 64 ∧ d < N ∧ (d = 0 ↔ N = 1) ∧
    1 ≤ calls ∧ calls ≤ 1 + d * (d - 1) ∧ (ok = true → calls = 1 + d * (d - 1)) := by
  obtain ⟨_, _, _, _, _, _, w, _, ⟨lo, hi, _⟩, checked⟩ :=
    (replayPair_iff _ _ _ _ _ _).mp out
  let xs := levels (N - 1)
  have card : xs.dedup.length = xs.toFinset.card := rfl
  have size : xs.toFinset.card ≤ N - 1 := by
    simpa [xs, levels] using xs.toFinset_card_le
  have cost := checkFirstCenter_bound c N w
  rw [checked] at cost
  dsimp only
  rw [card]
  refine ⟨lo, hi, by omega, ?_, cost.1, cost.2, ?_⟩
  · simp only [Finset.card_eq_zero, List.toFinset_eq_empty_iff, xs, levels,
      List.map_eq_nil_iff, List.range_eq_nil]
    omega
  · intro accepted
    have valid : checkFirstPrefix ⟨Paper.localFlux, c⟩ N w = true := by
      rw [← checkFirstCenter_fst, checked]
      exact accepted
    exact congrArg Prod.snd (checked.symm.trans (checkFirstCenter_exact valid).1)

theorem replayPair_calls_le {arg file : List ℕ} {c : ℚ} {N calls : ℕ} {ok : Bool}
    (out : replayPair arg file = some (c, N, ok, calls)) : calls ≤ 3907 := by
  obtain ⟨_, cap, lt, _, _, bound, _⟩ := replayPair_bounds out
  have h : (levels (N - 1)).dedup.length ≤ 63 := by omega
  exact bound.trans (Nat.add_le_add_left (Nat.mul_le_mul h (Nat.sub_le_sub_right h 1)) 1)

end NumSpec.Edge
