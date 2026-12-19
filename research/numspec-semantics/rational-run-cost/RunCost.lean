namespace NumSpec.Edge

private theorem runs_card (xs : List ℚ)
    (hs : xs.Pairwise (fun a b => |b| ≤ |a|))
    (hu : xs.Pairwise (fun a b => a = b → a = 0)) :
    (collapseRuns xs).length = xs.toFinset.card := by
  induction xs with
  | nil => simp [collapseRuns]
  | cons x xs ih =>
    cases xs with
    | nil => simp [collapseRuns]
    | cons y ys =>
      have ht := ih hs.tail hu.tail
      rw [collapseRuns]
      split
      · subst y
        simpa using ht
      · rename_i hxy
        have hx : x ∉ (y :: ys).toFinset := by
          rw [List.mem_toFinset]
          intro h
          have hz : x = 0 := List.rel_of_pairwise_cons hu h rfl
          have hy : |y| ≤ |x| := List.rel_of_pairwise_cons hs List.mem_cons_self
          rw [hz, abs_zero, abs_nonpos_iff] at hy
          exact hxy (hz.trans hy.symm)
        rw [List.length_cons, List.toFinset_cons, Finset.card_insert_of_notMem hx, ht]

/-- Only zero can repeat in a decoded prefix, and all zeros form one run if present. -/
theorem collapseRuns_levels_length (B : ℕ) :
    (collapseRuns ((levels B).mergeSort (fun a b => |b| ≤ |a|))).length =
      (levels B).toFinset.card := by
  have hu : (levels B).Pairwise (fun a b => a = b → a = 0) := by
    rw [levels, List.pairwise_map]
    refine List.Pairwise.imp ?_ List.nodup_range
    intro i j hne he
    cases hi : Encodable.decode (α := ℚ) i with
    | none => rfl
    | some a =>
      cases hj : Encodable.decode (α := ℚ) j with
      | none => simpa [hi, hj] using he
      | some b =>
        simp only [hi, hj, Option.getD_some] at he
        subst b
        exact (hne ((encode_of_decode hi).symm.trans (encode_of_decode hj))).elim
  letI : Std.Total (fun a b : ℚ => |b| ≤ |a|) := ⟨fun a b => le_total |b| |a|⟩
  letI : IsTrans ℚ (fun a b => |b| ≤ |a|) := ⟨fun _ _ _ h k => le_trans k h⟩
  have hs := List.pairwise_mergeSort' (fun a b : ℚ => |b| ≤ |a|) (levels B)
  rw [runs_card _ hs]
  · congr 1
    ext
    simp
  · refine ((List.mergeSort_perm _ _).pairwise_iff ?_).mpr hu
    exact fun h e => e.trans (h e.symm)

theorem searchRuns_levels_miss (s : Claim) (B : ℕ) (miss : searchQuadratic s (levels B) = none) :
    (searchRuns s (levels B)).2 =
      3 * (levels B).toFinset.card * ((levels B).toFinset.card - 1) := by
  rw [searchRuns_miss s _ miss, collapseRuns_levels_length]

theorem searchRuns_levels_lt (s : Claim) (B : ℕ) (hB : 4 ≤ B)
    (miss : searchQuadratic s (levels B) = none) :
    (searchRuns s (levels B)).2 < (searchCounted s (levels B)).2 := by
  obtain ⟨ys, hys⟩ : ∃ ys, levels B = levels 4 ++ ys := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hB
    rw [levels, List.range_add, List.map_append]
    exact ⟨_, rfl⟩
  have four : (levels 4).toFinset.card = 2 ∧ (levels 4).length = 4 := by decide +kernel
  rw [searchRuns_levels_miss s B miss, searchCounted_miss s _ miss, hys,
    List.toFinset_append, List.length_append]
  have lo := Finset.card_le_card (Finset.subset_union_left (s₁ := (levels 4).toFinset)
    (s₂ := ys.toFinset))
  have hi := Finset.card_union_le (levels 4).toFinset ys.toFinset
  have := ys.toFinset_card_le
  exact Nat.mul_lt_mul_of_pos_right (by omega) (by omega)

example :
    let xs : List ℚ := [1, -1, 1]
    (collapseRuns (xs.mergeSort (fun a b => |b| ≤ |a|))).length > xs.toFinset.card := by
  dsimp only
  rw [List.mergeSort_of_pairwise]
  · decide +kernel
  · simp

end NumSpec.Edge
