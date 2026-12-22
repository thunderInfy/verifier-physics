namespace NumSpec.Edge

theorem compactDyadic_tail_precisions {c : ℚ} (lo : earlySpuriousGuard ≤ c)
    (hi : c < spurious406Guard + 1/2^133) {p : ℕ} :
    p ∈ compactDyadicPrecisions c ↔ 405 ≤ p ∧ (p = 406 → c < spurious406Guard) := by
  constructor
  · intro hp
    refine ⟨compactDyadic_spurious_lower (p := p) hp.1 lo hp.2, ?_⟩
    intro eq406
    subst p
    apply lt_of_not_ge
    intro high
    obtain ⟨miss, _, hit, _⟩ := spurious406_verdicts c
    have agree := hp.2 spurious406 spurious406_compact
    exact Bool.noConfusion ((hit.mpr high).symm.trans (agree.trans miss))
  · rintro ⟨pl, strict⟩
    have mem {d : ℚ} (hd : d ≤ spurious406Guard) (dc : d ≤ c) :
        p ∈ compactDyadicPrecisions d := by
      refine ⟨(by decide : 1 ≤ 405).trans pl, ?_⟩
      rcases le_or_gt p 421 with pu | large
      · exact compactDyadic_tail_agree pl pu hd (fun eq => lt_of_le_of_lt dc (strict eq))
      · exact compactDyadic_422_through_range (p := p) (by omega)
          (lt_of_le_of_lt hd spurious406_gaps.2.2.1)
    rcases le_total c spurious406Guard with below | above
    · exact mem below le_rfl
    · rw [(compactDyadic_406_guard_sets above hi).1]
      exact mem le_rfl above

theorem compactDyadic_tail_cutoffs {c : ℚ} (lo : earlySpuriousGuard ≤ c)
    (hi : c < spurious406Guard + 1/2^133) {p : ℕ} :
    p ∈ compactDyadicCutoffs c ↔ (if c < spurious406Guard then 405 else 407) ≤ p := by
  constructor
  · intro hp
    by_cases h : c < spurious406Guard
    · rw [if_pos h]
      exact compactDyadic_spurious_lower (p := p) hp.1 lo (hp.2 p le_rfl)
    · rw [if_neg h]
      exact compactDyadic_406_cutoff (le_of_not_gt h) hp
  · intro lower
    have pl : 405 ≤ p := by split at lower <;> omega
    refine ⟨(by decide : 1 ≤ 405).trans pl, ?_⟩
    intro q pq
    have strict : q = 406 → c < spurious406Guard := by
      intro eq406
      by_contra high
      rw [if_neg high] at lower
      omega
    exact ((compactDyadic_tail_precisions lo hi (p := q)).mpr ⟨pl.trans pq, strict⟩).2

theorem compactDyadic_tail_minima {c : ℚ} (lo : earlySpuriousGuard ≤ c)
    (hi : c < spurious406Guard + 1/2^133) :
    IsLeast (compactDyadicPrecisions c) 405 ∧
    IsLeast (compactDyadicCutoffs c) (if c < spurious406Guard then 405 else 407) := by
  constructor
  · refine ⟨(compactDyadic_tail_precisions lo hi (p := 405)).mpr ⟨le_rfl, ?_⟩,
      fun _ hp => ((compactDyadic_tail_precisions lo hi).mp hp).1⟩
    intro eq406
    omega
  · exact ⟨(compactDyadic_tail_cutoffs lo hi).mpr le_rfl,
      fun _ hp => (compactDyadic_tail_cutoffs lo hi).mp hp⟩

end NumSpec.Edge
