namespace NumSpec.Edge

/-- Compare the rounded verdicts at the first 428-bit failure. Once the witness
is in the box, increasing the guard leaves both rounded drop tests unchanged. -/
theorem First428.paired_missed {n : ℕ} (h : First428 n) :
    ∃ w : Witness, CompactDyadicWitness w ∧ w.lam = first428Step ∧
      ∀ c : ℚ, first428Step * n ≤ c →
        check ⟨Paper.localFlux,c⟩ w = true ∧
        checkRounded 427 ⟨Paper.localFlux,c⟩ w = false ∧
        checkRounded 428 ⟨Paper.localFlux,c⟩ w = false := by
  obtain ⟨w, hw, step, missed⟩ := h.missed
  obtain ⟨hit, miss428⟩ := missed _ le_rfl
  have hi : first428Step * n ≤ first428Step * ((first428Lower : ℚ) + 305989458170013) :=
    h.moving_guard.trans (by decide +kernel)
  have miss427 := (compactDyadic_paired_check hi hw step).trans miss428
  rw [check, decide_eq_true_iff] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  refine ⟨w, hw, step, ?_⟩
  intro c le
  have widen {p : ℕ}
      (miss : checkRounded p ⟨Paper.localFlux,first428Step * n⟩ w = false) :
      checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
    rw [checkRounded, decide_eq_false_iff_not] at miss ⊢
    exact fun rounded => miss ⟨pos, bu, bv, ord, rounded.2.2.2.2⟩
  refine ⟨?_, widen miss427, widen miss428⟩
  rw [check, decide_eq_true_iff]
  exact ⟨pos, guard_widen bu le, guard_widen bv le, ord, drop⟩

theorem First428.paired_missed_iff {n : ℕ} (h : First428 n) (c : ℚ) :
    (∃ w : Witness, CompactDyadicWitness w ∧ w.lam = first428Step ∧
      check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded 427 ⟨Paper.localFlux,c⟩ w = false ∧
      checkRounded 428 ⟨Paper.localFlux,c⟩ w = false) ↔ first428Step * n ≤ c := by
  constructor
  · rintro ⟨w, hw, _, hit, _, miss⟩
    exact (h.missed_iff c).mp ⟨w, hw, hit, miss⟩
  · obtain ⟨w, hw, step, missed⟩ := h.paired_missed
    exact fun le => ⟨w, hw, step, missed c le⟩

theorem compactDyadic_427_implies_428 {c : ℚ} (agree : compactDyadicAgrees 427 c) :
    compactDyadicAgrees 428 c := by
  obtain ⟨n, h, _⟩ := compactDyadic_first428
  apply (h.agree_iff c).mpr
  by_contra! le
  obtain ⟨w, hw, _, hit, miss, _⟩ := (h.paired_missed_iff c).mpr le
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_paired_tail {c : ℚ} (agree : compactDyadicAgrees 427 c)
    {p : ℕ} (hp : 427 ≤ p) : compactDyadicAgrees p c := by
  rcases hp.eq_or_lt with rfl | high
  · exact agree
  obtain ⟨n, h, _⟩ := compactDyadic_first428
  exact h.below ((h.agree_iff c).mp (compactDyadic_427_implies_428 agree))
    (Nat.succ_le_of_lt high)

theorem compactDyadic_paired_cutoffs {c : ℚ} (hi : c ≤ 1/2) {p : ℕ} (hp : 427 ≤ p) :
    p ∈ compactDyadicPrecisions c ↔ p ∈ compactDyadicCutoffs c := by
  refine ⟨fun mem => ⟨mem.1, ?_⟩, fun cutoff => ⟨cutoff.1, cutoff.2 p le_rfl⟩⟩
  intro q hq
  rcases hp.eq_or_lt with rfl | high
  · exact compactDyadic_paired_tail mem.2 hq
  rcases hq.eq_or_lt with rfl | higher
  · exact mem.2
  exact fun _ hw => compactDyadic_high_verdict (by omega) hi hw

end NumSpec.Edge
