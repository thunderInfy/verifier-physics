namespace NumSpec.Edge

theorem compactDyadic_guard_order :
    compactMissB < asymmetricGuard ∧ asymmetricGuard < macroMissB ∧ macroMissB < 1/2 :=
  ⟨by decide +kernel, by decide +kernel, macroMissB_lt_half⟩

/-- Necessity continues beyond the half guard. -/
theorem compactDyadic_macro_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : macroMissB ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    429 ≤ p := by
  have quarter : 1/4 ≤ macroMissB := by decide +kernel
  have lo := compactDyadic_quarter_lower hp c (quarter.trans hc) agree
  by_contra! low
  obtain ⟨w, hw, hit, miss⟩ := compactDyadic_macro_range lo (by omega) c hc
  exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))

theorem compactDyadic_macro_iff {c : ℚ} (lo : macroMissB ≤ c) (hi : c ≤ 1/2)
    {p : ℕ} (hp : 1 ≤ p) :
    (∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 429 ≤ p :=
  ⟨compactDyadic_macro_lower hp lo, fun h _ hw => compactDyadic_high_verdict h hi hw⟩

theorem compactDyadic_macro_least {c : ℚ} (lo : macroMissB ≤ c) (hi : c ≤ 1/2) :
    IsLeast (compactDyadicPrecisions c) 429 :=
  ⟨compactDyadic_high_mem hi, fun _ h => compactDyadic_macro_lower h.1 lo h.2⟩

theorem compactDyadic_half_least : IsLeast (compactDyadicPrecisions (1/2)) 429 :=
  compactDyadic_macro_least macroMissB_lt_half.le le_rfl

end NumSpec.Edge
