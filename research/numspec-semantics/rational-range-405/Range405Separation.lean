namespace NumSpec.Edge

private theorem r405Sep_floor {c : ℚ} (lo : spurious406Guard ≤ c)
    (hi : c < spurious406Guard + 1/2^215) :
    ⌊2^215 * c⌋ = ⌊2^215 * spurious406Guard⌋ := by
  have grid : (⌊2^215 * spurious406Guard⌋ : ℚ) = 2^215 * spurious406Guard := by
    decide +kernel
  have pos : (0:ℚ) < 2^215 := by positivity
  rw [Int.floor_eq_iff, grid]
  refine ⟨mul_le_mul_of_nonneg_left lo pos.le, ?_⟩
  have upper := mul_lt_mul_of_pos_left hi pos
  rwa [mul_add, mul_div_cancel₀ _ pos.ne'] at upper

/-- Agreement at 405 and a cutoff at 422 at the left endpoint separate the two
minima throughout the half-open guard cell. -/
theorem compactDyadic_405_separation
    (agree : compactDyadicAgrees 405 spurious406Guard)
    (tail : 422 ∈ compactDyadicCutoffs spurious406Guard)
    {c : ℚ} (lo : spurious406Guard ≤ c) (hi : c < spurious406Guard + 1/2^215) :
    compactDyadicAgrees 405 c ∧ ¬ compactDyadicAgrees 406 c ∧
      ∃ a b : ℕ, IsLeast (compactDyadicPrecisions c) a ∧
        IsLeast (compactDyadicCutoffs c) b ∧ a ≤ 405 ∧ 407 ≤ b ∧ b ≤ 422 := by
  have transfer (p : ℕ) (hp : compactDyadicAgrees p spurious406Guard) :
      compactDyadicAgrees p c := by
    intro w hw
    obtain ⟨exactEq, roundedEq⟩ := compactDyadic_guard_verdicts Paper.localFlux p hw (r405Sep_floor lo hi)
    exact roundedEq.trans ((hp w hw).trans exactEq.symm)
  have good := transfer 405 agree
  have precision : 405 ∈ compactDyadicPrecisions c := ⟨by decide, good⟩
  have cutoff : 422 ∈ compactDyadicCutoffs c :=
    ⟨tail.1, fun p hp => transfer p (tail.2 p hp)⟩
  refine ⟨good, ?_, ?_⟩
  · intro h
    obtain ⟨miss, _, hit, _⟩ := spurious406_verdicts c
    have eq := h spurious406 spurious406_compact
    exact Bool.noConfusion ((hit.mpr lo).symm.trans (eq.trans miss))
  · have least {s : Set ℕ} {n : ℕ} (hn : n ∈ s) : ∃ m, IsLeast s m := by
      classical
      have ex : ∃ m, m ∈ s := ⟨n, hn⟩
      exact ⟨Nat.find ex, Nat.find_spec ex, fun _ hm => Nat.find_min' ex hm⟩
    obtain ⟨a, ha⟩ := least precision
    obtain ⟨b, hb⟩ := least cutoff
    exact ⟨a, b, ha, hb, ha.2 precision, compactDyadic_406_cutoff lo hb.1, hb.2 cutoff⟩

end NumSpec.Edge
