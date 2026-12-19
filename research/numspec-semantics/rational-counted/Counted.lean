namespace NumSpec.Edge

private def countList (s : Claim) : List Witness → Option Witness × ℕ
  | [] => (none, 0)
  | w :: ws =>
    if check s w then (some w, 1)
    else
      let rest := countList s ws
      (rest.1, rest.2 + 1)

private def countSteps (s : Claim) (zs : List ℚ) : List (ℚ × ℚ) → Option Witness × ℕ
  | [] => (none, 0)
  | p :: ps =>
    if p.1 < p.2 then
      let here := countList s (shortlist s p.1 p.2 zs)
      match here.1 with
      | some _ => here
      | none =>
        let rest := countSteps s zs ps
        (rest.1, here.2 + rest.2)
    else countSteps s zs ps

/-- Return the first quadratic witness and the number of checks through that hit. -/
def searchCounted (s : Claim) (xs : List ℚ) : Option Witness × ℕ :=
  let ys := xs.mergeSort
  let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
  countSteps s zs (ys.zip ys.tail)

def scheduleChecks (s : Claim) (bs : List ℕ) : ℕ :=
  (bs.map fun B => (searchCounted s (levels B)).2).sum

private theorem countList_fst (s : Claim) (ws : List Witness) :
    (countList s ws).1 = ws.findSome? (Option.guard (check s)) := by
  induction ws with
  | nil => rfl
  | cons w ws ih => cases h : check s w <;> simp [countList, Option.guard, h, ih]

theorem searchCounted_fst (s : Claim) (xs : List ℚ) :
    (searchCounted s xs).1 = searchQuadratic s xs := by
  unfold searchCounted searchQuadratic
  dsimp only
  generalize xs.mergeSort.zip xs.mergeSort.tail = ps
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    rw [countSteps, List.findSome?_cons]
    split
    · rw [← countList_fst]
      split <;> simp [*]
    · exact ih

private theorem countList_append (s : Claim) (ws vs : List Witness) :
    countList s (ws ++ vs) =
      match (countList s ws).1 with
      | some _ => countList s ws
      | none => ((countList s vs).1, (countList s ws).2 + (countList s vs).2) := by
  induction ws with
  | nil => simp [countList]
  | cons w ws ih =>
    cases h : check s w
    · simp only [List.cons_append, countList, h, Bool.false_eq_true, ↓reduceIte, ih]
      split <;> simp [Nat.add_right_comm]
    · simp [countList, h]

-- Flatten only for the specification of the visit order.
private theorem countSteps_flat (s : Claim) (zs : List ℚ) (ps : List (ℚ × ℚ)) :
    countSteps s zs ps = countList s
      ((ps.filter fun p => p.1 < p.2).flatMap fun p => shortlist s p.1 p.2 zs) := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    by_cases h : p.1 < p.2 <;> simp [countSteps, h, ih, countList_append]

/-- The first accepted index plus one, capped at the full length on a miss. -/
theorem searchCounted_exact (s : Claim) (xs : List ℚ) :
    let ys := xs.mergeSort
    let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
    let strict := (ys.zip ys.tail).filter (fun p => p.1 < p.2)
    let ws := strict.flatMap fun p => shortlist s p.1 p.2 zs
    (searchCounted s xs).2 = min (ws.findIdx (check s) + 1) ws.length := by
  simp only [searchCounted, countSteps_flat]
  generalize List.flatMap _ _ = ws
  induction ws with
  | nil => rfl
  | cons w ws ih =>
    cases h : check s w <;> simp [countList, List.findIdx_cons, h, ih, Nat.succ_min_succ]

theorem searchCounted_bound (s : Claim) (xs : List ℚ) :
    (searchCounted s xs).2 ≤ 3 * xs.length * (xs.length - 1) := by
  rw [searchCounted_exact]
  apply (min_le_right _ _).trans
  rw [List.length_flatMap]
  exact searchQuadratic_bound s xs

end NumSpec.Edge
