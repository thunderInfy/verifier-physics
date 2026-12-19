namespace NumSpec.Edge

/-- Count the supplied witness once and search only after both guards pass. -/
def checkFirstRuns (s : Claim) (N : ℕ) (w : Witness) : Bool × ℕ :=
  if check s w && decide (witnessDepth w = N) then
    let pred := searchRuns s (levels (N - 1))
    (pred.1.isNone, 1 + pred.2)
  else (false, 1)

theorem checkFirstRuns_fst (s : Claim) (N : ℕ) (w : Witness) :
    (checkFirstRuns s N w).1 = checkFirstPrefix s N w := by
  simp only [checkFirstRuns, checkFirstPrefix, ← Bool.and_assoc]
  split <;> simp [*, searchRuns_fst]

private theorem accepted_pred {s : Claim} {N : ℕ} {w : Witness}
    (ok : checkFirstPrefix s N w = true) :
    (checkFirstRuns s N w).2 = 1 + (searchRuns s (levels (N - 1))).2 ∧
    searchQuadratic s (levels (N - 1)) = none := by
  rw [checkFirstPrefix, ← Bool.and_assoc, Bool.and_eq_true, Option.isNone_iff_eq_none] at ok
  rw [checkFirstRuns, if_pos ok.1]
  exact ⟨rfl, ok.2⟩

theorem checkFirstRuns_exact {s : Claim} {N : ℕ} {w : Witness}
    (ok : checkFirstPrefix s N w = true) :
    let xs := levels (N - 1)
    let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
    (checkFirstRuns s N w).2 = 1 + 3 * (collapseRuns zs).length * (xs.toFinset.card - 1) := by
  obtain ⟨cost, miss⟩ := accepted_pred ok
  exact cost.trans (congrArg (1 + ·) (searchRuns_miss _ _ miss))

def scheduleRuns (s : Claim) (bs : List ℕ) : ℕ :=
  (bs.map fun B => (searchRuns s (levels B)).2).sum

theorem scheduleRuns_le (s : Claim) (bs : List ℕ) :
    scheduleRuns s bs ≤ scheduleChecks s bs := by
  induction bs with
  | nil => exact le_rfl
  | cons b bs ih =>
    simp only [scheduleRuns, scheduleChecks, List.map_cons, List.sum_cons]
    exact Nat.add_le_add (searchRuns_le s (levels b)) ih

private theorem searchRuns_pos {s : Claim} {xs : List ℚ} (fail : ¬ HoldsOn s xs) :
    1 ≤ (searchRuns s xs).2 := by
  have hit : (searchRuns s xs).1 ≠ none := by
    rw [searchRuns_fst, ne_eq, searchQuadratic_none_iff]
    exact fail
  simp only [searchRuns, countSteps_flat] at hit ⊢
  generalize List.flatMap _ _ = ws at hit ⊢
  cases ws with
  | nil => exact (hit rfl).elim
  | cons w ws => cases h : check s w <;> simp [countList, h]

/-- Any probe order suffices, including schedules with repeated lengths. -/
theorem checkFirstRuns_le {s : Claim} {N : ℕ} {w : Witness} {bs : List ℕ}
    (ok : checkFirstPrefix s N w = true) (hit : N ∈ bs) (prev : N - 1 ∈ bs) :
    (checkFirstRuns s N w).2 ≤ scheduleRuns s bs := by
  obtain ⟨_, hu, hv, least⟩ := (checkFirstPrefix_iff s N w).mp ok
  have pos : 0 < N := lt_of_lt_of_le (Nat.succ_pos _) ((witnessDepth_le_iff w N).mpr ⟨hu, hv⟩)
  have remain : N - 1 ∈ bs.erase N := (List.mem_erase_of_ne (by omega)).mpr prev
  let calls := fun B => (searchRuns s (levels B)).2
  rw [(accepted_pred ok).1, scheduleRuns, ((List.perm_cons_erase hit).map calls).sum_eq,
    List.map_cons, List.sum_cons]
  exact Nat.add_le_add (searchRuns_pos least.1) (List.le_sum_of_mem (List.mem_map_of_mem remain))

end NumSpec.Edge
