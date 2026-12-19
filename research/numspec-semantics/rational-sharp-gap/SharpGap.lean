namespace NumSpec.Edge

/-- The second hit replaces the first and both misses keep it cached. -/
private theorem bisectCached_four {α : Type*} (probe : ℕ → Option α) {a b : α}
    (eight : probe 8 = some a) (four : probe 4 = some b)
    (two : probe 2 = none) (three : probe 3 = none) :
    Halving.bisectCached probe 0 16 = (4, [8, 4, 2, 3], some b) := by
  simp [Halving.bisectCached, Halving.plan, Halving.runCached, eight, four, two, three]

theorem localDirectCenter_above_one {c : ℚ} (hc : 1 < c) :
    localDirectCenter c = some (4, [8, 4, 2, 3], ⟨c, (-1,-1,-1), (-1,0,-1)⟩) := by
  have lower : 1/3 < c := lt_trans (by norm_num) hc
  have zero : localBracketIndex c = 0 := by
    have cut := le_localBracketIndex_iff lower (n := 1) le_rfl
    norm_num at cut
    exact Nat.eq_zero_of_not_pos (mt cut.mp hc.not_ge)
  have result := bisectCached_four (fun B => (searchCenter c (levels B)).1)
    (congrArg Prod.fst (searchCenter_eight hc)) (congrArg Prod.fst (searchCenter_four hc))
    (congrArg Prod.fst (searchCenter_two c)) (congrArg Prod.fst (searchCenter_three c))
  rw [localDirectCenter, if_neg lower.not_ge, zero]
  dsimp only
  rw [show (2 * 0 : ℕ) ^ 2 = 0 by rfl, show (2 * 0 + 4 : ℕ) ^ 2 = 16 by rfl, result]
  rfl

theorem scheduleCenter_above_one {c : ℚ} (hc : 1 < c) :
    scheduleCenter c [8, 4, 2, 3] = 2 := by
  simp only [scheduleCenter, List.map_cons, List.map_nil, searchCenter_eight hc,
    searchCenter_four hc, searchCenter_two, searchCenter_three]
  rfl

variable {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}

theorem localDirectCenter_cost_above_one (out : localDirectCenter c = some (N, bs, w))
    (hc : 1 < c) :
    checkFirstCenter c N w = (true, 1) ∧ scheduleCenter c bs = 2 := by
  rw [localDirectCenter_above_one hc] at out
  cases out
  have replay := (localDirectCenter_cost (localDirectCenter_above_one hc)).1
  rw [show (levels (4 - 1)).toFinset.card = 1 by decide +kernel] at replay
  exact ⟨replay, scheduleCenter_above_one hc⟩

theorem localDirectCenter_depth_gap {k : ℕ} (out : localDirectCenter c = some (N, bs, w))
    (upper : c ≤ 1) (size : 2 ^ k ≤ localBracketIndex c + 1) :
    (checkFirstCenter c N w).2 + (k + 2) ≤ scheduleCenter c bs := by
  rw [localDirectCenter_eq] at out
  exact localDirect_depth_gap out upper size

/-- The depth bound at k = 1 applies to every successful return through c = 1. -/
theorem localDirectCenter_gap_three (out : localDirectCenter c = some (N, bs, w))
    (upper : c ≤ 1) :
    (checkFirstCenter c N w).2 + 3 ≤ scheduleCenter c bs := by
  rw [localDirectCenter_eq] at out
  exact localDirect_depth_gap_three out upper

theorem localDirectCenter_gap_one_iff (out : localDirectCenter c = some (N, bs, w)) :
    scheduleCenter c bs = (checkFirstCenter c N w).2 + 1 ↔ 1 < c := by
  constructor
  · intro gap
    by_contra! upper
    have := localDirectCenter_gap_three out upper
    omega
  · intro hc
    obtain ⟨replay, discovery⟩ := localDirectCenter_cost_above_one out hc
    rw [replay, discovery]

theorem localDirectCenter_gap_ne_two (out : localDirectCenter c = some (N, bs, w)) :
    scheduleCenter c bs ≠ (checkFirstCenter c N w).2 + 2 := by
  rcases le_or_gt c 1 with upper | hc
  · have := localDirectCenter_gap_three out upper
    omega
  · have := (localDirectCenter_gap_one_iff out).mpr hc
    omega

end NumSpec.Edge
