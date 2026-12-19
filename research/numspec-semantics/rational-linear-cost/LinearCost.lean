namespace NumSpec.Edge

/-- A long enough prefix contains the distinct rationals 0 through ⌊r/2⌋. -/
private theorem linear_levels_card {r B : ℕ} (large : 4 ≤ r) (room : 2 * r ^ 2 ≤ B) :
    r / 2 + 1 ≤ (levels B).toFinset.card := by
  have height : (2 * (r / 2) + 1) ^ 2 ≤ B := by
    have hr : 4 * r ≤ r ^ 2 := by
      rw [sq]
      exact Nat.mul_le_mul_right r large
    calc
      _ ≤ (r + 1) ^ 2 := Nat.pow_le_pow_left (by omega) 2
      _ = r ^ 2 + 2 * r + 1 := by ring
      _ ≤ B := by omega
  rw [← Finset.card_range (r / 2 + 1)]
  apply Finset.card_le_card_of_injOn (fun i : ℕ => (i : ℚ))
  · intro i hi
    have hi' := Finset.mem_range.mp hi
    apply List.mem_toFinset.mpr
    exact mem_levels_of_height ⟨i, 1, by omega, Nat.one_pos, by omega, by simp⟩ height
  · exact (Nat.cast_injective (R := ℚ)).injOn

/-- Candidate checks for a fresh search of one unsuccessful prefix. -/
theorem prefix_miss_checks {s : Claim} {r B : ℕ} (large : 4 ≤ r) (room : 2 * r ^ 2 ≤ B)
    (miss : searchQuadratic s (levels B) = none) :
    2 * r ^ 3 ≤ (searchCounted s (levels B)).2 := by
  have card := linear_levels_card large room
  rw [searchCounted_miss s _ miss, show (levels B).length = B by simp [levels]]
  calc
    2 * r ^ 3 = 2 * r ^ 2 * r := by ring
    _ ≤ B * (3 * ((levels B).toFinset.card - 1)) := Nat.mul_le_mul room (by omega)
    _ = 3 * B * ((levels B).toFinset.card - 1) := by ring

/-- Total candidate checks on the first N prefixes when all N searches miss. -/
theorem linear_miss_checks {s : Claim} {r N : ℕ} (large : 4 ≤ r) (room : 4 * r ^ 2 ≤ N)
    (miss : ∀ B, B < N → searchQuadratic s (levels B) = none) :
    4 * r ^ 5 ≤ scheduleChecks s (List.range N) := by
  have tail (n : ℕ) (hn : 2 * r ^ 2 + n ≤ N) :
      n * (2 * r ^ 3) ≤ scheduleChecks s (List.range (2 * r ^ 2 + n)) := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Nat.succ_mul, Nat.add_succ, List.range_succ]
      simp only [scheduleChecks, List.map_append, List.sum_append, List.map_singleton,
        List.sum_singleton]
      exact Nat.add_le_add (ih (by omega))
        (prefix_miss_checks large (Nat.le_add_right _ _) (miss _ hn))
  calc
    4 * r ^ 5 = 2 * r ^ 2 * (2 * r ^ 3) := by ring
    _ ≤ (N - 2 * r ^ 2) * (2 * r ^ 3) := Nat.mul_le_mul_right _ (by omega)
    _ ≤ scheduleChecks s (List.range (2 * r ^ 2 + (N - 2 * r ^ 2))) := tail _ (by omega)
    _ = scheduleChecks s (List.range N) :=
      congrArg (fun k => scheduleChecks s (List.range k)) (by omega)

end NumSpec.Edge
