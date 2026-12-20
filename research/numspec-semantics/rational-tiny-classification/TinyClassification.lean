namespace NumSpec.Edge

/-- At tiny positive CFL bounds, 107 bits are necessary and sufficient for verdict agreement. -/
theorem compactDyadic_tiny_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (lo : 0 < c) (hi : c ≤ (1:ℚ)/2^450) :
    (∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 107 ≤ p := by
  refine ⟨compactDyadic_tiny_lower hp c lo, ?_⟩
  intro bits w hu hv
  have safe := (compactDyadic_exact_safe_iff c).mpr (hi.trans (by decide +kernel))
  exact (compactDyadic_tiny_upper bits hi hu hv).trans (safe w hu hv).symm

/-- Compact dyadic steps give agreement at every positive precision. Below 107 bits,
arbitrarily small rational steps can produce spurious drops on compact dyadic states. -/
theorem compactDyadic_tiny_step_domains (c : ℚ) (lo : 0 < c) (hi : c ≤ (1:ℚ)/2^450) :
    (∀ p : ℕ, 1 ≤ p → ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ∧
    (∀ p : ℕ, 1 ≤ p → p ≤ 106 → ∀ ε : ℚ, 0 < ε →
      ∃ w : Witness, 0 < w.lam ∧ w.lam < ε ∧ ¬ CompactDyadicStep w.lam ∧
        CompactDyadicStates w.u ∧ CompactDyadicStates w.v ∧
        H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
        check ⟨Paper.localFlux,c⟩ w = false ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = true) := by
  have small : c < 1/2^215 := hi.trans_lt (by decide +kernel)
  constructor
  · intro p _ w hw
    obtain ⟨exactFalse, roundedFalse⟩ := compactDyadic_below_grid_false Paper.localFlux p hw small
    exact roundedFalse.trans exactFalse.symm
  · intro p hp cap ε pos
    obtain ⟨w, step, tiny, hu, hv, up, miss, hit⟩ := compactDyadic_tiny_spurious hp cap c lo ε pos
    refine ⟨w, step, tiny, ?_, hu, hv, up, miss, hit⟩
    intro compact
    have hw : CompactDyadicWitness w := ⟨compact, hu, hv⟩
    exact Bool.noConfusion (hit.symm.trans (compactDyadic_below_grid_false Paper.localFlux p hw small).2)

end NumSpec.Edge
