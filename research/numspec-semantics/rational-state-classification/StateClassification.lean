namespace NumSpec.Edge

/-- Both refutation checks return false through the state limit, for any rational step. -/
theorem compactDyadic_states_verdict_214 {p : ℕ} (hp : 214 ≤ p) {c : ℚ}
    (hi : c ≤ (10:ℚ)^32/(3*10^32-2)) {w : Witness}
    (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w ∧
    checkRounded p ⟨Paper.localFlux,c⟩ w = false ∧ check ⟨Paper.localFlux,c⟩ w = false := by
  have roundedFalse := compactDyadic_strip_rounded_false hp hi hu hv
  have exactFalse := (compactDyadic_exact_safe_iff c).mpr hi w hu hv
  exact ⟨roundedFalse.trans exactFalse.symm, roundedFalse, exactFalse⟩

/-- A single positive precision must work for every pair of states and every step. -/
theorem compactDyadic_states_exists_precision_iff (c : ℚ) :
    (∃ p : ℕ, 1 ≤ p ∧ ∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔
      c ≤ (10:ℚ)^32/(3*10^32-2) := by
  constructor
  · rintro ⟨p, hp, agree⟩
    apply le_of_not_gt
    intro above
    obtain ⟨w, hu, hv, disagree⟩ := compactDyadic_states_disagree hp c above
    exact disagree (agree w hu hv)
  · intro hi
    exact ⟨214, by decide, fun _ hu hv => (compactDyadic_states_verdict_214 le_rfl hi hu hv).1⟩

/-- At and above one quarter both the bound and the precision are necessary. -/
theorem compactDyadic_states_classification {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (lo : 1/4 ≤ c) :
    (∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔
      c ≤ (10:ℚ)^32/(3*10^32-2) ∧ 214 ≤ p := by
  constructor
  · intro agree
    exact ⟨(compactDyadic_states_exists_precision_iff c).mp ⟨p, hp, agree⟩,
      compactDyadic_quarter_lower hp c lo fun w hw => agree w hw.2.1 hw.2.2⟩
  · rintro ⟨hi, high⟩ w hu hv
    exact (compactDyadic_states_verdict_214 high hi hu hv).1

/-- Restricting the step to a compact dyadic retains the threshold on this interval. -/
theorem compactDyadic_verdict_to_limit_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (lo : 1/4 ≤ c) (hi : c ≤ (10:ℚ)^32/(3*10^32-2)) :
    (∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ p :=
  ⟨compactDyadic_quarter_lower hp c lo,
    fun high _ hw => (compactDyadic_states_verdict_214 high hi hw.2.1 hw.2.2).1⟩

end NumSpec.Edge
