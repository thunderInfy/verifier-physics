namespace NumSpec.Edge

/-- Check any supplied witness once. Only the predecessor probe uses center placements. -/
def checkFirstCenter (c : ℚ) (N : ℕ) (w : Witness) : Bool × ℕ :=
  if check ⟨Paper.localFlux, c⟩ w && decide (witnessDepth w = N) then
    let pred := searchCenter c (levels (N - 1))
    (pred.1.isNone, 1 + pred.2)
  else (false, 1)

theorem checkFirstCenter_fst (c : ℚ) (N : ℕ) (w : Witness) :
    (checkFirstCenter c N w).1 = checkFirstPrefix ⟨Paper.localFlux, c⟩ N w := by
  simp only [checkFirstCenter, checkFirstPrefix, ← Bool.and_assoc]
  split <;> simp [*, searchCenter_fst]

theorem checkFirstCenter_le (c : ℚ) (N : ℕ) (w : Witness) :
    (checkFirstCenter c N w).2 ≤ (checkFirstRuns ⟨Paper.localFlux, c⟩ N w).2 := by
  unfold checkFirstCenter checkFirstRuns
  split
  · exact Nat.add_le_add_left (searchCenter_le c _) 1
  · exact le_rfl

theorem checkFirstCenter_exact {c : ℚ} {N : ℕ} {w : Witness}
    (ok : checkFirstPrefix ⟨Paper.localFlux, c⟩ N w = true) :
    let d := (levels (N - 1)).toFinset.card
    checkFirstCenter c N w = (true, 1 + d * (d - 1)) ∧
    3 * (checkFirstCenter c N w).2 = (checkFirstRuns ⟨Paper.localFlux, c⟩ N w).2 + 2 := by
  have runs := checkFirstRuns_levels_exact ok
  rw [checkFirstPrefix, ← Bool.and_assoc, Bool.and_eq_true, Option.isNone_iff_eq_none] at ok
  dsimp only at runs ⊢
  rw [checkFirstCenter, if_pos ok.1]
  dsimp only
  rw [searchCenter_fst, ok.2,
    searchCenter_levels_miss c _ ok.2, runs, Nat.mul_assoc]
  exact ⟨rfl, by omega⟩

def scheduleCenter (c : ℚ) (bs : List ℕ) : ℕ :=
  (bs.map fun B => (searchCenter c (levels B)).2).sum

private theorem scheduleCenter_le (c : ℚ) (bs : List ℕ) :
    scheduleCenter c bs ≤ scheduleRuns ⟨Paper.localFlux, c⟩ bs := by
  induction bs with
  | nil => exact le_rfl
  | cons b bs ih => exact Nat.add_le_add (searchCenter_le c (levels b)) ih

private theorem centerSteps_pos (s : Claim) (zs : List ℚ) (ps : List (ℚ × ℚ))
    (hit : (centerSteps s zs ps).1 ≠ none) : 1 ≤ (centerSteps s zs ps).2 := by
  induction ps with
  | nil => exact (hit rfl).elim
  | cons p ps ih =>
    rw [centerSteps] at hit ⊢
    by_cases h : p.1 < p.2
    · rw [if_pos h] at hit ⊢
      cases he : (countList s (centerBlock s p.1 p.2 zs)).1 with
      | none =>
        simp only [he] at hit ⊢
        exact (ih hit).trans (Nat.le_add_left _ _)
      | some w =>
        simp only [he]
        generalize centerBlock _ _ _ _ = ws at he ⊢
        cases ws with
        | nil => cases he
        | cons v vs => cases hc : check s v <;> simp [countList, hc]
    · rw [if_neg h] at hit ⊢
      exact ih hit

/-- Account for one hit and one predecessor miss, in any order and with repeats allowed. -/
theorem checkFirstCenter_schedule {c : ℚ} {N : ℕ} {w : Witness} {bs : List ℕ}
    (ok : checkFirstPrefix ⟨Paper.localFlux, c⟩ N w = true) (hit : N ∈ bs) (prev : N - 1 ∈ bs) :
    let d := (levels (N - 1)).toFinset.card
    (checkFirstCenter c N w).2 ≤ scheduleCenter c bs ∧
    scheduleCenter c bs + (levels N).toFinset.card + 2 * d * (d - 1) ≤
      scheduleRuns ⟨Paper.localFlux, c⟩ bs ∧
    scheduleCenter c bs < scheduleRuns ⟨Paper.localFlux, c⟩ bs := by
  let s : Claim := ⟨Paper.localFlux, c⟩
  obtain ⟨_, hu, hv, least⟩ := (checkFirstPrefix_iff s N w).mp ok
  have pos : 0 < N := lt_of_lt_of_le (Nat.succ_pos _) ((witnessDepth_le_iff w N).mpr ⟨hu, hv⟩)
  have card : 0 < (levels N).toFinset.card := Finset.card_pos.mpr ⟨_, List.mem_toFinset.mpr hu.1⟩
  have found : searchQuadratic s (levels N) ≠ none := mt (searchQuadratic_none_iff _ _).mp least.1
  have paid : 1 ≤ (searchCenter c (levels N)).2 := by
    have hitCenter : (searchCenter c (levels N)).1 ≠ none := by
      rw [searchCenter_fst]
      exact found
    unfold searchCenter at hitCenter ⊢
    exact centerSteps_pos _ _ _ hitCenter
  obtain ⟨v, hv'⟩ := Option.ne_none_iff_exists'.mp found
  have saving := searchCenter_hit c _ hv'
  rw [collapseRuns_levels_length] at saving
  have miss := (accepted_pred ok).2
  have remain : N - 1 ∈ bs.erase N := (List.mem_erase_of_ne (by omega)).mpr prev
  have perm := (List.perm_cons_erase hit).trans ((List.perm_cons_erase remain).cons N)
  have rest := scheduleCenter_le c ((bs.erase N).erase (N - 1))
  dsimp only
  rw [(checkFirstCenter_exact ok).1, scheduleCenter, scheduleRuns,
    (perm.map fun b => (searchCenter c (levels b)).2).sum_eq,
    (perm.map fun b => (searchRuns s (levels b)).2).sum_eq]
  simp only [List.map_cons, List.sum_cons, searchCenter_levels_miss c _ miss,
    searchRuns_levels_miss s _ miss, Nat.mul_assoc]
  unfold scheduleCenter scheduleRuns at rest
  unfold s
  omega

end NumSpec.Edge
