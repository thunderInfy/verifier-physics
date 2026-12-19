namespace NumSpec.Edge

theorem checkFirstRuns_levels_exact {s : Claim} {N : ℕ} {w : Witness}
    (ok : checkFirstPrefix s N w = true) :
    let d := (levels (N - 1)).toFinset.card
    (checkFirstRuns s N w).2 = 1 + 3 * d * (d - 1) := by
  obtain ⟨cost, miss⟩ := accepted_pred ok
  rw [cost, searchRuns_levels_miss s _ miss]

/-- Checker calls saved on one missed prefix of length B. -/
def prefixSaving (B : ℕ) : ℕ :=
  let d := (levels B).toFinset.card
  3 * (B - d) * (d - 1)

theorem searchRuns_levels_saving (s : Claim) (B : ℕ)
    (miss : searchQuadratic s (levels B) = none) :
    (searchRuns s (levels B)).2 + prefixSaving B = (searchCounted s (levels B)).2 := by
  have len : (levels B).length = B := by simp [levels]
  have le := (levels B).toFinset_card_le.trans_eq len
  rw [searchRuns_levels_miss s B miss, searchCounted_miss s _ miss, len]
  unfold prefixSaving
  rw [← Nat.add_mul, ← Nat.mul_add, Nat.add_sub_of_le le]

/-- Charge the saving for just one occurrence, even if the schedule repeats B. -/
theorem scheduleRuns_saving {s : Claim} {B : ℕ} {bs : List ℕ}
    (mem : B ∈ bs) (miss : searchQuadratic s (levels B) = none) :
    scheduleRuns s bs + prefixSaving B ≤ scheduleChecks s bs := by
  have perm := List.perm_cons_erase mem
  rw [scheduleRuns, scheduleChecks,
    (perm.map fun b => (searchRuns s (levels b)).2).sum_eq,
    (perm.map fun b => (searchCounted s (levels b)).2).sum_eq,
    List.map_cons, List.map_cons, List.sum_cons, List.sum_cons,
    Nat.add_right_comm, searchRuns_levels_saving s B miss]
  exact Nat.add_le_add_left (scheduleRuns_le s (bs.erase B)) _

theorem checkFirstRuns_saving {s : Claim} {N : ℕ} {w : Witness} {bs : List ℕ}
    (ok : checkFirstPrefix s N w = true) (hit : N ∈ bs) (prev : N - 1 ∈ bs) :
    let B := N - 1
    let d := (levels B).toFinset.card
    (checkFirstRuns s N w).2 = 1 + 3 * d * (d - 1) ∧
    (checkFirstRuns s N w).2 ≤ scheduleRuns s bs ∧
    scheduleRuns s bs + prefixSaving B ≤ scheduleChecks s bs ∧
    (5 ≤ N → scheduleRuns s bs < scheduleChecks s bs) := by
  have miss := (accepted_pred ok).2
  have bound := scheduleRuns_saving prev miss
  refine ⟨checkFirstRuns_levels_exact ok, checkFirstRuns_le ok hit prev, bound, ?_⟩
  intro hN
  have lt := searchRuns_levels_lt s (N - 1) (by omega) miss
  rw [← searchRuns_levels_saving s _ miss] at lt
  omega

end NumSpec.Edge
