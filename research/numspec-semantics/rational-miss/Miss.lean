namespace NumSpec.Edge

private theorem miss_countList_length (s : Claim) (ws : List Witness)
    (miss : (countList s ws).1 = none) : (countList s ws).2 = ws.length := by
  induction ws with
  | nil => rfl
  | cons w ws ih =>
    cases h : check s w
    · simp [countList, h] at miss
      simp [countList, h, ih miss]
    · simp [countList, h] at miss

private theorem miss_strict_succ (a : ℚ) (ys : List ℚ) (hs : (a :: ys).Pairwise (· ≤ ·)) :
    (((a :: ys).zip ys).filter fun p => p.1 < p.2).length + 1 = (a :: ys).toFinset.card := by
  induction ys generalizing a with
  | nil => simp
  | cons b ys ih =>
    have ht := ih b hs.tail
    rcases (List.rel_of_pairwise_cons hs List.mem_cons_self).eq_or_lt with rfl | hab
    · simpa using ht
    · have ha : a ∉ (b :: ys).toFinset := by
        rw [List.mem_toFinset]
        exact fun h => hab.not_ge (hs.tail.rel_head h)
      rw [List.toFinset_cons, Finset.card_insert_of_notMem ha, ← ht]
      simp [hab]

private theorem miss_strict_length (xs : List ℚ) :
    ((xs.mergeSort.zip xs.mergeSort.tail).filter fun p => p.1 < p.2).length =
      xs.toFinset.card - 1 := by
  have hs := List.pairwise_mergeSort' (· ≤ ·) xs
  have he : xs.mergeSort.toFinset = xs.toFinset := by
    ext
    simp
  rw [← he]
  generalize xs.mergeSort = ys at hs ⊢
  cases ys with
  | nil => simp
  | cons a ys => rw [List.tail_cons, ← miss_strict_succ a ys hs, Nat.add_sub_cancel]

/-- A miss exhausts one full shortlist per strict transition between sorted levels. -/
theorem searchCounted_miss (s : Claim) (xs : List ℚ) (miss : searchQuadratic s xs = none) :
    (searchCounted s xs).2 = 3 * xs.length * (xs.toFinset.card - 1) := by
  have h := (searchCounted_fst s xs).trans miss
  simp only [searchCounted, countSteps_flat] at h ⊢
  rw [miss_countList_length s _ h, List.length_flatMap]
  simp only [shortlist_length, List.length_mergeSort, List.map_const', List.sum_replicate_nat]
  rw [Nat.mul_comm _ (3 * xs.length), miss_strict_length]

end NumSpec.Edge
