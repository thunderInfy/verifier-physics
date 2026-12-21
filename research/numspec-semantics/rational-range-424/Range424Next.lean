namespace NumSpec.Edge

theorem compactDyadic_424_through_next {p : ℕ} (hp : 424 ≤ p) {c : ℚ}
    (hi : c < range424Next) : compactDyadicAgrees p c :=
  compactDyadic_424_contact hp (fun _ h => compactDyadic_424_guard hp h) hi

theorem compactDyadic_424_next_iff {c : ℚ}
    (lo : first428E + 2 * first428Step ≤ c) (hi : c < range424Next)
    {p : ℕ} (hp : 1 ≤ p) : compactDyadicAgrees p c ↔ 424 ≤ p :=
  ⟨compactDyadic_three_two_lower hp lo, fun h => compactDyadic_424_through_next h hi⟩

theorem compactDyadic_424_next_least {c : ℚ}
    (lo : first428E + 2 * first428Step ≤ c) (hi : c < range424Next) :
    IsLeast (compactDyadicPrecisions c) 424 ∧ IsLeast (compactDyadicCutoffs c) 424 := by
  have least : IsLeast (compactDyadicPrecisions c) 424 :=
    ⟨⟨by decide, compactDyadic_424_through_next le_rfl hi⟩,
      fun _ mem => (compactDyadic_424_next_iff lo hi mem.1).mp mem.2⟩
  exact ⟨least, ⟨by decide, fun _ hp => compactDyadic_424_through_next hp hi⟩,
    fun p mem => least.2 ⟨mem.1, mem.2 p le_rfl⟩⟩

-- On each grid, agreement at the last point strictly below the boundary
-- puts the first failure at least one grid step further on.
theorem FirstRange424.next_lower {p m : ℕ} (h : FirstRange424 p m) (hp : 424 ≤ p) :
    96*(first428Lower+1027001)+8070558 ≤ m := by
  have lt := (h.agree_iff ((↑(96*(first428Lower+1027001)+8070557 : ℕ) : ℚ)/2^114)).mp
    (compactDyadic_424_through_next hp (by decide +kernel))
  rw [div_lt_div_iff_of_pos_right (by positivity), Nat.cast_lt] at lt
  exact Nat.succ_le_of_lt lt

theorem First427.next_lower {m : ℕ} (h : First427 m) :
    6*(first428Lower+1027001)+504410 ≤ m := by
  have lt := (h.agree_iff ((↑(6*(first428Lower+1027001)+504409 : ℕ) : ℚ)/2^110)).mp
    (compactDyadic_424_through_next (by decide) (by decide +kernel))
  rw [div_lt_div_iff_of_pos_right (by positivity), Nat.cast_lt] at lt
  exact Nat.succ_le_of_lt lt

theorem First428.range424_next_lower {n : ℕ} (h : First428 n) :
    first428Lower+1027001+84069 ≤ n := by
  have lt := (h.agree_iff (first428Step * ↑(first428Lower+1027001+84068 : ℕ))).mp
    (compactDyadic_424_through_next (by decide) (by decide +kernel))
  rw [mul_lt_mul_iff_right₀ (show 0 < first428Step by decide +kernel), Nat.cast_lt] at lt
  exact Nat.succ_le_of_lt lt

end NumSpec.Edge
