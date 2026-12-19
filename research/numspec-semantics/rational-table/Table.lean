namespace NumSpec.Edge

/-- First failing depth through 64 slots and checker calls on acceptance. -/
def localTable (c : ℚ) : Option (ℕ × ℕ) :=
  if 1 < c then some (4, 1)
  else if 2/3 < c then some (6, 3)
  else if 1/2 < c then some (9, 13)
  else if 3/7 < c then some (12, 31)
  else if 2/5 < c then some (16, 57)
  else if 5/13 < c then some (28, 183)
  else if 3/8 < c then some (29, 211)
  else if 9/25 < c then some (35, 343)
  else if 5/14 < c then some (48, 651)
  else if 15/43 < c then some (55, 931)
  else if 8/23 < c then some (62, 1191)
  else none

private theorem tableLeast {s : Claim} {N : ℕ}
    (prev : HoldsOn s (levels (N - 1))) (fail : ¬ HoldsOn s (levels N)) :
    IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  refine ⟨fail, ?_⟩
  intro B hB
  exact le_of_not_gt fun lt =>
    hB (refineBound_restrict (levels_subset (Nat.le_sub_one_of_lt lt)) prev)

theorem localTable_spec (c : ℚ) :
    match localTable c with
    | none => HoldsOn ⟨Paper.localFlux, c⟩ (levels 64)
    | some (N, k) =>
      N ≤ 64 ∧ IsLeast {B | ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels B)} N ∧
      (let d := (levels (N - 1)).dedup.length
       k = 1 + d * (d - 1)) ∧ k ≤ 1191 := by
  unfold localTable
  by_cases h4 : 1 < c
  · rw [if_pos h4]
    exact ⟨by decide +kernel, tableLeast (table_safe_3 c) (table_fail_4 h4),
      by decide +kernel⟩
  rw [if_neg h4]
  by_cases h6 : 2/3 < c
  · rw [if_pos h6]
    exact ⟨by decide +kernel, tableLeast (table_safe_5 (le_of_not_gt h4)) (table_fail_6 h6),
      by decide +kernel⟩
  rw [if_neg h6]
  by_cases h9 : 1/2 < c
  · rw [if_pos h9]
    exact ⟨by decide +kernel, tableLeast (table_safe_8 (le_of_not_gt h6)) (table_fail_9 h9),
      by decide +kernel⟩
  rw [if_neg h9]
  by_cases h12 : 3/7 < c
  · rw [if_pos h12]
    exact ⟨by decide +kernel, tableLeast (table_safe_11 (le_of_not_gt h9)) (table_fail_12 h12),
      by decide +kernel⟩
  rw [if_neg h12]
  by_cases h16 : 2/5 < c
  · rw [if_pos h16]
    exact ⟨by decide +kernel, tableLeast (table_safe_15 (le_of_not_gt h12)) (table_fail_16 h16),
      by decide +kernel⟩
  rw [if_neg h16]
  by_cases h28 : 5/13 < c
  · rw [if_pos h28]
    exact ⟨by decide +kernel, tableLeast (table_safe_27 (le_of_not_gt h16)) (table_fail_28 h28),
      by decide +kernel⟩
  rw [if_neg h28]
  by_cases h29 : 3/8 < c
  · rw [if_pos h29]
    exact ⟨by decide +kernel, tableLeast (table_safe_28 (le_of_not_gt h28)) (table_fail_29 h29),
      by decide +kernel⟩
  rw [if_neg h29]
  by_cases h35 : 9/25 < c
  · rw [if_pos h35]
    exact ⟨by decide +kernel, tableLeast (table_safe_34 (le_of_not_gt h29)) (table_fail_35 h35),
      by decide +kernel⟩
  rw [if_neg h35]
  by_cases h48 : 5/14 < c
  · rw [if_pos h48]
    exact ⟨by decide +kernel, tableLeast (table_safe_47 (le_of_not_gt h35)) (table_fail_48 h48),
      by decide +kernel⟩
  rw [if_neg h48]
  by_cases h55 : 15/43 < c
  · rw [if_pos h55]
    exact ⟨by decide +kernel, tableLeast (table_safe_54 (le_of_not_gt h48)) (table_fail_55 h55),
      by decide +kernel⟩
  rw [if_neg h55]
  by_cases h62 : 8/23 < c
  · rw [if_pos h62]
    exact ⟨by decide +kernel, tableLeast (table_safe_61 (le_of_not_gt h55)) (table_fail_62 h62),
      by decide +kernel⟩
  rw [if_neg h62]
  exact (local_cap_iff c).mpr (le_of_not_gt h62)

theorem localTable_none_iff (c : ℚ) : localTable c = none ↔ c ≤ 8/23 := by
  rw [← local_cap_iff]
  have spec := localTable_spec c
  cases h : localTable c with
  | none =>
    rw [h] at spec
    exact iff_of_true rfl spec
  | some row =>
    obtain ⟨N, k⟩ := row
    rw [h] at spec
    exact iff_of_false (Option.some_ne_none _) fun safe =>
      spec.2.1.1 (refineBound_restrict (levels_subset spec.1) safe)

theorem localTable_iff (c : ℚ) (N k : ℕ) :
    localTable c = some (N, k) ↔
      N ≤ 64 ∧ IsLeast {B | ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels B)} N ∧
      (let d := (levels (N - 1)).dedup.length
       k = 1 + d * (d - 1)) := by
  have spec := localTable_spec c
  constructor
  · intro h
    rw [h] at spec
    exact ⟨spec.1, spec.2.1, spec.2.2.1⟩
  · rintro ⟨bound, least, cost⟩
    cases h : localTable c with
    | none =>
      rw [h] at spec
      exact (least.1 (refineBound_restrict (levels_subset bound) spec)).elim
    | some row =>
      obtain ⟨M, j⟩ := row
      rw [h] at spec
      have depth : M = N := spec.2.1.unique least
      subst M
      rw [spec.2.2.1.trans cost.symm]

end NumSpec.Edge
