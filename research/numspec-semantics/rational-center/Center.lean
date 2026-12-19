namespace NumSpec.Edge

private def centerBlock (s : Claim) (x y : ℚ) (zs : List ℚ) : List Witness :=
  (bestPairs (leftScore s x y) (rightScore s x y) zs).map
    (fun p => candidate s ((p.1, x, p.2), (p.1, y, p.2)))

private def centerSteps (s : Claim) (zs : List ℚ) : List (ℚ × ℚ) → Option Witness × ℕ
  | [] => (none, 0)
  | p :: ps =>
    if p.1 < p.2 then
      let here := countList s (centerBlock s p.1 p.2 zs)
      match here.1 with
      | some _ => here
      | none =>
        let rest := centerSteps s zs ps
        (rest.1, here.2 + rest.2)
    else centerSteps s zs ps

/-- Check only center placements for the local flux, in the original suffix order. -/
def searchCenter (c : ℚ) (xs : List ℚ) : Option Witness × ℕ :=
  let ys := xs.mergeSort
  let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
  centerSteps ⟨Paper.localFlux, c⟩ (collapseRuns zs) (ys.zip ys.tail)

private theorem count_outer (s : Claim) (zs : List ℚ) (f : ℚ → Witness)
    (reject : ∀ a, check s (f a) ≠ true) :
    countList s (zs.map f) = (none, zs.length) := by
  induction zs with
  | nil => rfl
  | cons a zs ih => simp [countList, reject, ih]

private theorem count_center_block (c : ℚ) (zs : List ℚ) {x y : ℚ} (h : x < y) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    let here := countList s (centerBlock s x y zs)
    countList s (shortlist s x y zs) =
      match here.1 with
      | none => (none, 3 * here.2)
      | some w => (some w, zs.length + here.2) := by
  intro s here
  have hl := count_outer s zs (fun a => candidate s ((x, a, a), (y, a, a)))
    (fun a ha => (local_mono a h.le).not_gt ((left_iff s a a h).mp ha).2)
  have hr := count_outer s zs (fun b => candidate s ((b, b, x), (b, b, y)))
    (fun b hb => (local_anti b h.le).not_gt ((right_iff s b b h).mp hb).2)
  rw [shortlist, List.append_assoc, countList_append, hl]
  change ((countList s (centerBlock s x y zs ++ _)).1,
    zs.length + (countList s (centerBlock s x y zs ++ _)).2) = _
  rw [countList_append, hr]
  have foldHere : countList s (centerBlock s x y zs) = here := rfl
  cases hm : here.1 with
  | none =>
    have len : here.2 = zs.length := by
      rw [miss_countList_length s _ hm, centerBlock, List.length_map, bestPairs_length]
    simp only [foldHere, len]
    congr 1
    omega
  | some w => simp only [foldHere, hm]

private theorem center_search (c : ℚ) (xs : List ℚ) :
    let a := searchCenter c xs
    let b := searchRuns ⟨Paper.localFlux, c⟩ xs
    a.1 = b.1 ∧ (a.1 = none → b.2 = 3 * a.2) ∧
      (a.1 ≠ none → a.2 + (collapseRuns (xs.mergeSort (fun a b => |b| ≤ |a|))).length ≤ b.2) := by
  simp only [searchCenter, searchRuns]
  generalize collapseRuns _ = zs
  generalize xs.mergeSort.zip xs.mergeSort.tail = ps
  induction ps with
  | nil => simp [centerSteps, countSteps]
  | cons p ps ih =>
    rw [centerSteps, countSteps]
    by_cases h : p.1 < p.2
    · rw [if_pos h, if_pos h, count_center_block c zs h]
      dsimp only
      generalize countList _ _ = here
      cases he : here.1 with
      | none =>
        refine ⟨ih.1, fun hm => ?_, fun hh => ?_⟩
        · have := ih.2.1 hm
          dsimp only
          omega
        · have := ih.2.2 hh
          dsimp only
          omega
      | some w => simp [he, Nat.add_comm]
    · rw [if_neg h, if_neg h]
      exact ih

theorem searchCenter_fst (c : ℚ) (xs : List ℚ) :
    (searchCenter c xs).1 = searchQuadratic ⟨Paper.localFlux, c⟩ xs :=
  (center_search c xs).1.trans (searchRuns_fst _ xs)

theorem searchCenter_le (c : ℚ) (xs : List ℚ) :
    (searchCenter c xs).2 ≤ (searchRuns ⟨Paper.localFlux, c⟩ xs).2 := by
  obtain ⟨_, miss, hit⟩ := center_search c xs
  by_cases h : (searchCenter c xs).1 = none
  · have := miss h
    omega
  · exact (Nat.le_add_right _ _).trans (hit h)

theorem searchCenter_hit (c : ℚ) (xs : List ℚ) {w : Witness}
    (hit : searchQuadratic ⟨Paper.localFlux, c⟩ xs = some w) :
    (searchCenter c xs).2 + (collapseRuns (xs.mergeSort (fun a b => |b| ≤ |a|))).length ≤
      (searchRuns ⟨Paper.localFlux, c⟩ xs).2 := by
  apply (center_search c xs).2.2
  rw [searchCenter_fst, hit]
  simp

theorem searchCenter_levels_miss (c : ℚ) (B : ℕ)
    (miss : searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = none) :
    (searchCenter c (levels B)).2 =
      (levels B).toFinset.card * ((levels B).toFinset.card - 1) := by
  have h := (center_search c (levels B)).2.1 ((searchCenter_fst c _).trans miss)
  rw [searchRuns_levels_miss _ B miss, Nat.mul_assoc] at h
  omega

end NumSpec.Edge
