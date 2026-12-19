namespace NumSpec.Edge

/-- Keep one copy per consecutive run, comparing signed values. -/
def collapseRuns (xs : List ℚ) : List ℚ :=
  match xs with
  | [] => []
  | [x] => [x]
  | x :: y :: ys =>
    if x = y then collapseRuns (y :: ys) else x :: collapseRuns (y :: ys)

/-- Share the collapsed magnitude list across all original adjacent steps. -/
def searchRuns (s : Claim) (xs : List ℚ) : Option Witness × ℕ :=
  let ys := xs.mergeSort
  let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
  countSteps s (collapseRuns zs) (ys.zip ys.tail)

-- The longer list may repeat any head, without changing the order of runs.
private inductive RunsWithin {α : Type} : List α → List α → Prop
  | nil : RunsWithin [] []
  | cons (x : α) {xs ys} : RunsWithin xs ys → RunsWithin (x :: xs) (x :: ys)
  | dup (x : α) {xs ys} : RunsWithin xs (x :: ys) → RunsWithin xs (x :: x :: ys)

private theorem runs_collapse (xs : List ℚ) : RunsWithin (collapseRuns xs) xs := by
  induction xs with
  | nil => exact .nil
  | cons x xs ih =>
    cases xs with
    | nil => exact .cons x .nil
    | cons y ys =>
      rw [collapseRuns]
      split
      · subst y
        exact .dup x ih
      · exact .cons x ih

private theorem runs_map {α β : Type} (f : α → β) {xs ys : List α} (h : RunsWithin xs ys) :
    RunsWithin (xs.map f) (ys.map f) := by
  induction h with
  | nil => exact .nil
  | cons x _ ih => exact .cons (f x) ih
  | dup x _ ih => exact .dup (f x) ih

private theorem runs_append {α : Type} {xs ys us vs : List α}
    (h : RunsWithin xs ys) (k : RunsWithin us vs) : RunsWithin (xs ++ us) (ys ++ vs) := by
  induction h with
  | nil => exact k
  | cons x _ ih => exact .cons x ih
  | dup x _ ih => exact .dup x ih

private theorem runs_head {α : Type} {xs ys : List α} (h : RunsWithin xs ys) :
    xs.head? = ys.head? := by
  induction h with
  | nil => rfl
  | cons => rfl
  | dup _ _ ih => exact ih

private theorem runs_pairs (L R : ℚ → ℚ) {xs ys : List ℚ} (h : RunsWithin xs ys) :
    RunsWithin (bestPairs L R xs) (bestPairs L R ys) := by
  let next (x : ℚ) (p : Option (ℚ × ℚ)) := match p with
    | none => (x, x)
    | some q => (pick L x q.1, pick R x q.2)
  have step (x : ℚ) (zs : List ℚ) :
      bestPairs L R (x :: zs) = next x (bestPairs L R zs).head? :: bestPairs L R zs := by
    rw [bestPairs]
    cases bestPairs L R zs <;> rfl
  have twice (f : ℚ → ℚ) (x y : ℚ) : pick f x (pick f x y) = pick f x y := by
    by_cases hxy : f y ≤ f x <;> simp [pick, hxy]
  have repeatHead (x : ℚ) (p : Option (ℚ × ℚ)) : next x (some (next x p)) = next x p := by
    cases p with
    | none => simp [next, pick]
    | some q => simp [next, twice]
  induction h with
  | nil => exact .nil
  | @cons x xs ys _ ih =>
    rw [step x xs, step x ys, runs_head ih]
    exact .cons _ ih
  | @dup x xs ys _ ih =>
    rw [step x (x :: ys), step x ys, List.head?_cons, repeatHead]
    rw [step] at ih
    exact .dup _ ih

private theorem runs_shortlist (s : Claim) (x y : ℚ) {xs ys : List ℚ} (h : RunsWithin xs ys) :
    RunsWithin (shortlist s x y xs) (shortlist s x y ys) := by
  unfold shortlist
  exact runs_append (runs_append (runs_map _ h) (runs_map _ (runs_pairs _ _ h))) (runs_map _ h)

private theorem runs_count (s : Claim) {xs ys : List Witness} (h : RunsWithin xs ys) :
    (countList s xs).1 = (countList s ys).1 ∧ (countList s xs).2 ≤ (countList s ys).2 := by
  induction h with
  | nil => exact ⟨rfl, le_rfl⟩
  | cons w _ ih =>
    cases hw : check s w <;> simp [countList, hw, ih.1, ih.2]
  | dup w _ ih =>
    refine ⟨ih.1.trans ?_, ih.2.trans ?_⟩ <;> cases hw : check s w <;> simp [countList, hw]

private theorem runs_search (s : Claim) (xs : List ℚ) :
    (searchRuns s xs).1 = (searchCounted s xs).1 ∧ (searchRuns s xs).2 ≤ (searchCounted s xs).2 := by
  simp only [searchRuns, searchCounted, countSteps_flat]
  apply runs_count
  generalize List.filter _ _ = ps
  induction ps with
  | nil => exact .nil
  | cons p ps ih =>
    rw [List.flatMap_cons, List.flatMap_cons]
    exact runs_append (runs_shortlist _ _ _ (runs_collapse _)) ih

theorem searchRuns_fst (s : Claim) (xs : List ℚ) :
    (searchRuns s xs).1 = searchQuadratic s xs :=
  (runs_search s xs).1.trans (searchCounted_fst s xs)

theorem searchRuns_le (s : Claim) (xs : List ℚ) :
    (searchRuns s xs).2 ≤ (searchCounted s xs).2 :=
  (runs_search s xs).2

theorem searchRuns_miss (s : Claim) (xs : List ℚ) (miss : searchQuadratic s xs = none) :
    let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
    (searchRuns s xs).2 = 3 * (collapseRuns zs).length * (xs.toFinset.card - 1) := by
  have h := (searchRuns_fst s xs).trans miss
  simp only [searchRuns, countSteps_flat] at h ⊢
  rw [miss_countList_length s _ h, List.length_flatMap]
  simp only [shortlist_length, List.map_const', List.sum_replicate_nat]
  rw [Nat.mul_comm _ (3 * _), miss_strict_length]

end NumSpec.Edge
