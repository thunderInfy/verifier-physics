namespace NumSpec.Edge

/-- Sort once for consecutive endpoints and once for the shared suffix scans. -/
def searchQuadratic (s : Claim) (xs : List ℚ) : Option Witness :=
  let ys := xs.mergeSort
  let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
  (ys.zip ys.tail).findSome? fun p =>
    if p.1 < p.2 then
      (shortlist s p.1 p.2 zs).findSome? (Option.guard (check s))
    else none

theorem searchQuadratic_sound {s : Claim} {xs : List ℚ} {w : Witness}
    (h : searchQuadratic s xs = some w) : check s w = true := by
  unfold searchQuadratic at h
  obtain ⟨p, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨_, h⟩ := Option.ite_none_right_eq_some.mp h
  obtain ⟨v, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨rfl, accepted⟩ := Option.guard_eq_some_iff.mp h
  exact accepted

theorem searchQuadratic_iff (s : Claim) (xs : List ℚ) :
    (∃ w, searchQuadratic s xs = some w) ↔ ∃ w, searchList s xs = some w := by
  have step (p : Prop) [Decidable p] (r : Option Witness) :
      (if p then r else none).isSome ↔ p ∧ r.isSome := by
    split <;> simp [*]
  have hs : (xs.mergeSort (fun a b => |b| ≤ |a|)).Pairwise (fun a b => |b| ≤ |a|) := by
    letI : Std.Total (fun a b : ℚ => |b| ≤ |a|) := ⟨fun a b => le_total |b| |a|⟩
    letI : IsTrans ℚ (fun a b => |b| ≤ |a|) := ⟨fun _ _ _ h k => le_trans k h⟩
    exact List.pairwise_mergeSort' (fun a b => |b| ≤ |a|) xs
  rw [← searchAdjacent_iff, ← Option.isSome_iff_exists, ← Option.isSome_iff_exists]
  simp only [searchQuadratic, searchAdjacent, List.findSome?_isSome_iff, step, Option.isSome_guard]
  refine exists_congr fun p => and_congr_right fun _ => and_congr_right fun hxy => ?_
  simpa only [List.mem_mergeSort] using shortlist_iff s hxy hs

theorem searchQuadratic_eventually (s : Claim) (hs : ¬ s.holds) :
    ∃ N, ∀ B ≥ N, ∃ w, searchQuadratic s (levels B) = some w := by
  obtain ⟨N, hN⟩ := search_eventually s hs
  exact ⟨N, fun B hB => (searchQuadratic_iff s _).mpr (hN B hB)⟩

/-- Count every shortlist entry on strict steps, even those skipped after a hit. -/
theorem searchQuadratic_bound (s : Claim) (xs : List ℚ) :
    let ys := xs.mergeSort
    let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
    let strict := (ys.zip ys.tail).filter (fun p => p.1 < p.2)
    (strict.map (fun p => (shortlist s p.1 p.2 zs).length)).sum ≤
      3 * xs.length * (xs.length - 1) := by
  simp only [shortlist_length, List.length_mergeSort, List.map_const', List.sum_replicate_nat]
  rw [Nat.mul_comm _ (3 * xs.length)]
  apply Nat.mul_le_mul_left
  apply (List.length_filter_le _ _).trans
  rw [List.length_zip, List.length_tail, List.length_mergeSort]
  exact min_le_right _ _

-- Follow Adjacent.lean for numeric order. Opposite signs can tie in magnitude,
-- so certify the existing magnitude order directly in these kernel examples.
example : (searchQuadratic Paper.spec [1/2, 2/5, -2/5, 2/5]).any (check Paper.spec) = true := by
  simp only [searchQuadratic, List.mergeSort_eq_insertionSort (· ≤ ·)]
  rw [List.mergeSort_of_pairwise] <;> decide +kernel

example : (searchQuadratic Paper.spec [-2/5, 2/5]).isNone = true := by
  simp only [searchQuadratic, List.mergeSort_eq_insertionSort (· ≤ ·)]
  rw [List.mergeSort_of_pairwise] <;> decide +kernel

example : (searchQuadratic ⟨.scale (-1) .L, 0⟩ [1, 0]).isNone = true := by
  simp only [searchQuadratic, List.mergeSort_eq_insertionSort (· ≤ ·)]
  rw [List.mergeSort_of_pairwise] <;> decide +kernel

example (s : Claim) : searchQuadratic s [] = none := by
  simp [searchQuadratic]

end NumSpec.Edge
