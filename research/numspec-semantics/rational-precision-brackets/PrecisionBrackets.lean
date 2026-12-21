namespace NumSpec.Edge

theorem compactDyadic_bracket_guard_order :
    compactMissB < middleSpuriousGuard ∧ middleSpuriousGuard < earlySpuriousGuard ∧
    earlySpuriousGuard < 2/5 ∧ (2/5 : ℚ) < first428E ∧ first428E < asymmetricGuard ∧
    asymmetricGuard < first428E + first428Step ∧
    first428E + first428Step < first428E + 2 * first428Step ∧
    first428E + 2 * first428Step < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) ∧
    first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ) < movingOneB ∧
    movingOneB < movingThreeB ∧ movingThreeB < pairOneB ∧ pairOneB < 1/2 := by decide +kernel

theorem compactDyadic_spurious_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : earlySpuriousGuard ≤ c)
    (agree : compactDyadicAgrees p c) : 405 ≤ p := by
  have lo := compactDyadic_middle_lower hp (compactDyadic_bracket_guard_order.2.1.le.trans hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_early_spurious lo (by omega) hc
  exact Bool.noConfusion (hit.symm.trans ((agree w hw).trans miss))

theorem compactDyadic_three_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : first428E + first428Step ≤ c)
    (agree : compactDyadicAgrees p c) : 423 ≤ p := by
  have guard : earlySpuriousGuard ≤ first428E + first428Step := by decide +kernel
  have lo := compactDyadic_spurious_lower hp (guard.trans hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_three_miss_range (p := p) (by omega) (by omega) c hc
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_three_two_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ}
    (hc : first428E + 2 * first428Step ≤ c) (agree : compactDyadicAgrees p c) : 424 ≤ p := by
  have guard : first428E + first428Step ≤ first428E + 2 * first428Step := by decide +kernel
  have lo := compactDyadic_three_lower hp (guard.trans hc) agree
  rcases lo.eq_or_lt with rfl | high
  · rw [show 2 * first428Step = 6/2^109 by decide +kernel] at hc
    obtain ⟨w, hw, hit, miss⟩ := compactDyadic_three_miss_423 c hc
    exact (Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))).elim
  exact Nat.succ_le_of_lt high

private theorem bracket_of_lower {c : ℚ} {k : ℕ} (lo : middleSpuriousGuard ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (lower : ∀ {p : ℕ}, 1 ≤ p → compactDyadicAgrees p c → k ≤ p) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ k ≤ p ∧ p ≤ 427 := by
  obtain ⟨p, least, _, top⟩ :=
    compactDyadic_427_range_bracket (compactDyadic_bracket_guard_order.1.le.trans lo) hi
  exact ⟨p, least, lower least.1.1 least.1.2, top⟩

theorem compactDyadic_middle_bracket {c : ℚ} (lo : middleSpuriousGuard ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 427 :=
  bracket_of_lower lo hi fun hp => compactDyadic_middle_lower hp lo

theorem compactDyadic_spurious_bracket {c : ℚ} (lo : earlySpuriousGuard ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 405 ≤ p ∧ p ≤ 427 :=
  bracket_of_lower (compactDyadic_bracket_guard_order.2.1.le.trans lo) hi fun hp =>
    compactDyadic_spurious_lower hp lo

theorem compactDyadic_three_bracket {c : ℚ} (lo : first428E + first428Step ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 423 ≤ p ∧ p ≤ 427 :=
  bracket_of_lower (le_trans (by decide +kernel) lo) hi fun hp => compactDyadic_three_lower hp lo

theorem compactDyadic_three_two_bracket {c : ℚ} (lo : first428E + 2 * first428Step ≤ c)
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 424 ≤ p ∧ p ≤ 427 :=
  bracket_of_lower (le_trans (by decide +kernel) lo) hi fun hp => compactDyadic_three_two_lower hp lo

theorem First428.moving_guard {n : ℕ} (h : First428 n) : first428Step * n ≤ movingOneB := by
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_moving_one_miss (p := 428)
    (Or.inr (Or.inr rfl)) movingOneB le_rfl
  exact (h.bad_iff movingOneB).mp
    ⟨w, hw, fun eq => Bool.false_ne_true (miss.symm.trans (eq.trans hit))⟩

theorem First428.moving_upper {n : ℕ} (h : First428 n) :
    n ≤ first428Lower + 305989458170013 := by
  have upper := h.moving_guard
  rw [show movingOneB = first428Step * (↑(first428Lower + 305989458170013 : ℕ) : ℚ)
    by decide +kernel] at upper
  exact Nat.cast_le.mp (le_of_mul_le_mul_left upper (by decide +kernel))

theorem First428.moving_bounds {n : ℕ} (h : First428 n) :
    first428Lower + 1027001 ≤ n ∧ n ≤ first428Lower + 305989458170013 :=
  ⟨h.range_lower, h.moving_upper⟩

/-- The miss at 428 excludes every smaller uniform cutoff, including 425 and 426. -/
theorem compactDyadic_moving_cutoff {c : ℚ} (lo : movingOneB ≤ c) (hi : c ≤ 1/2) :
    IsLeast (compactDyadicCutoffs c) 429 := by
  obtain ⟨_, h, _⟩ := compactDyadic_first428
  exact (h.cutoff_iff hi).mpr (h.moving_guard.trans lo)

theorem compactDyadic_moving_candidates {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : movingOneB ≤ c)
    (agree : compactDyadicAgrees p c) : p = 425 ∨ p = 426 ∨ 429 ≤ p := by
  have lo := compactDyadic_three_two_lower hp (le_trans (by decide +kernel) hc) agree
  by_contra! other
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_moving_one_miss (p := p) (by omega) c hc
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_moving_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : movingThreeB ≤ c)
    (agree : compactDyadicAgrees p c) : 429 ≤ p := by
  have lo := compactDyadic_three_two_lower hp (le_trans (by decide +kernel) hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_moving_tail lo (by omega) c hc
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_moving_iff {c : ℚ} (lo : movingThreeB ≤ c) (hi : c ≤ 1/2)
    {p : ℕ} (hp : 1 ≤ p) : compactDyadicAgrees p c ↔ 429 ≤ p :=
  ⟨compactDyadic_moving_lower hp lo, fun h _ hw => compactDyadic_high_verdict h hi hw⟩

theorem compactDyadic_moving_least {c : ℚ} (lo : movingThreeB ≤ c) (hi : c ≤ 1/2) :
    IsLeast (compactDyadicPrecisions c) 429 :=
  ⟨compactDyadic_high_mem hi, fun _ h => compactDyadic_moving_lower h.1 lo h.2⟩

end NumSpec.Edge
