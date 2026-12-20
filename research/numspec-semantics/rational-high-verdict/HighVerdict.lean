namespace NumSpec.Edge

private theorem highVerdict_box {r : ℚ} {u : Triple ℚ} (hu : CompactDyadicStates u)
    (pos : 0 < r) (small : r ≤ 2/2^109) : inBox r (1/3) u := by
  have bound (x : ℚ) (hx : x ∈ [u.1, u.2.1, u.2.2]) : r * |x| ≤ 1/3 := by
    have size : |x| ≤ 10^32 := (sharp_state (hu.1 x hx).1).trans (by decide +kernel)
    calc
      r * |x| ≤ r * 10^32 := mul_le_mul_of_nonneg_left size pos.le
      _ ≤ (2/2^109) * 10^32 := mul_le_mul_of_nonneg_right small (by decide +kernel)
      _ ≤ 1/3 := (show (2/2^109 : ℚ) * 10^32 < 1/3 by decide +kernel).le
  exact ⟨bound _ (by simp), bound _ (by simp), bound _ (by simp)⟩

/-- Above the small-step range, even a changed endpoint cannot hide a strict drop. -/
private theorem highVerdict_drop {r : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (lo : 2/2^109 < r) (bu : inBox r (1/2) u) (bv : inBox r (1/2) v) (ord : ordered u v) :
    HRounded 429 Paper.localFlux r v < HRounded 429 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  obtain ⟨ru, changedU⟩ := compactDyadic_high_arithmetic hr hu lo bu
  obtain ⟨rv, changedV⟩ := compactDyadic_high_arithmetic hr hv lo bv
  rw [ru, rv]
  have mono := RN_monotone 429 (by decide)
  constructor
  · exact fun drop => lt_of_not_ge fun h => drop.not_ge (mono h)
  intro drop
  apply lt_of_not_ge
  intro miss
  have tie := le_antisymm miss (mono drop.le)
  apply drop.not_ge
  by_cases fixed : RN 429 (H Paper.localFlux r u) = H Paper.localFlux r u
  · have changed : RN 429 (H Paper.localFlux r v) ≠ H Paper.localFlux r v :=
      fun same => drop.ne (same.symm.trans (tie.symm.trans fixed))
    obtain ⟨step, exceptional⟩ := changedV changed
    exact compactDyadic_high_order step hu hv ord tie (.inr exceptional)
  · obtain ⟨step, exceptional⟩ := changedU fixed
    exact compactDyadic_high_order step hu hv ord tie (.inl exceptional)

/-- Uniform local Rusanov verdict agreement on compact dyadic witnesses. -/
theorem compactDyadic_high_verdict {p : ℕ} (hp : 429 ≤ p) {c : ℚ} (hi : c ≤ 1/2)
    {w : Witness} (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_guarded_verdict (Nat.succ_le_of_lt high) hi hw
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases le_or_gt w.lam (2/2^109) with small | large
  · have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 429) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩)
  · exact highVerdict_drop hw.1 hw.2.1 hw.2.2 large (guard_widen bu hi) (guard_widen bv hi) ord

theorem compactDyadic_high_mem {c : ℚ} (hi : c ≤ 1/2) :
    429 ∈ compactDyadicPrecisions c :=
  ⟨by decide, fun _ hw => compactDyadic_high_verdict le_rfl hi hw⟩

theorem compactDyadic_high_bracket {c : ℚ} (lo : compactMissB ≤ c) (hi : c ≤ 1/2) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 429 := by
  obtain ⟨p, least, lower, _⟩ := compactDyadic_sample_bracket lo hi
  exact ⟨p, least, lower, least.2 (compactDyadic_high_mem hi)⟩

end NumSpec.Edge
