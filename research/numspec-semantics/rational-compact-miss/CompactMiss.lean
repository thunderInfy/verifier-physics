namespace NumSpec.Edge

def compactMissM : ℕ := 10^32 - 613518

def compactMissB : ℚ := compactExactB compactMissM

def compactMissWitness : Witness :=
  let s := ((compactMissM : ℚ) - 1) / 2^106
  let t := (compactMissM : ℚ) / 2^106
  let r := (compactExactK compactMissM : ℚ) / 2^109
  ⟨r, (-s,s,-s), (-s,t,-s)⟩

theorem compactMiss_compact : CompactDyadicWitness compactMissWitness := by
  have hs : MarginState compactMissWitness.u.2.1 :=
    ⟨by decide +kernel, by decide +kernel, 106, by decide +kernel⟩
  have ht : MarginState compactMissWitness.v.2.1 :=
    ⟨by decide +kernel, by decide +kernel, 105, by decide +kernel⟩
  exact ⟨⟨by decide +kernel, by decide +kernel, 109, by decide +kernel⟩,
    compactExact_triple hs hs, compactExact_triple hs ht⟩

theorem compactMiss_exact {c : ℚ} (hc : compactMissB ≤ c) :
    check ⟨Paper.localFlux,c⟩ compactMissWitness = true := by
  have hit : check ⟨Paper.localFlux,compactMissB⟩ compactMissWitness = true := by
    decide +kernel
  rw [check, decide_eq_true_eq] at hit ⊢
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  exact ⟨pos, guard_widen bu hc, guard_widen bv hc, ord, drop⟩

/-- Both complete operation traces give the same final value. -/
theorem compactMiss_equal {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 234) :
    let w := compactMissWitness
    HRounded p Paper.localFlux w.lam w.u = HRounded p Paper.localFlux w.lam w.v := by
  let w := compactMissWitness
  have ties : ∀ i : Fin 21,
      HRounded (214+i.val) Paper.localFlux w.lam w.u =
      HRounded (214+i.val) Paper.localFlux w.lam w.v := by decide +kernel
  have eq := ties ⟨p-214, by omega⟩
  simpa only [Nat.add_sub_of_le lo] using eq

theorem compactMiss_verdicts {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 234)
    {c : ℚ} (hc : compactMissB ≤ c) :
    check ⟨Paper.localFlux,c⟩ compactMissWitness = true ∧
    checkRounded p ⟨Paper.localFlux,c⟩ compactMissWitness = false := by
  refine ⟨compactMiss_exact hc, ?_⟩
  rw [checkRounded, decide_eq_false_iff_not]
  exact fun hit => hit.2.2.2.2.ne (compactMiss_equal lo hi).symm

theorem compactMiss_detected {c : ℚ} (hc : compactMissB ≤ c) :
    checkRounded 235 ⟨Paper.localFlux,c⟩ compactMissWitness = true := by
  have hit := compactMiss_exact hc
  rw [check, decide_eq_true_eq] at hit
  obtain ⟨pos, bu, bv, ord, _⟩ := hit
  rw [checkRounded, decide_eq_true_eq]
  refine ⟨pos, bu, bv, ord, ?_⟩
  change HRounded 235 Paper.localFlux _ _ < HRounded 235 Paper.localFlux _ _
  decide +kernel

theorem compactDyadic_sample_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : compactMissB ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    235 ≤ p := by
  have quarter : 1/4 ≤ compactMissB := by decide +kernel
  have lo := compactDyadic_quarter_lower hp c (quarter.trans hc) agree
  by_contra! low
  obtain ⟨hit, miss⟩ := compactMiss_verdicts lo (by omega) hc
  exact Bool.false_ne_true (miss.symm.trans ((agree _ compactMiss_compact).trans hit))

def compactDyadicPrecisions (c : ℚ) : Set ℕ :=
  {p | 1 ≤ p ∧ ∀ w : Witness, CompactDyadicWitness w →
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w}

theorem compactDyadic_sample_bracket {c : ℚ} (lo : compactMissB ≤ c) (hi : c ≤ 1/2) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 430 := by
  classical
  have top : 430 ∈ compactDyadicPrecisions c :=
    ⟨by decide, fun _ hw => compactDyadic_guarded_verdict le_rfl hi hw⟩
  have ex : ∃ p, p ∈ compactDyadicPrecisions c := ⟨430, top⟩
  have ok := Nat.find_spec ex
  exact ⟨Nat.find ex, ⟨ok, fun _ h => Nat.find_min' ex h⟩,
    compactDyadic_sample_lower ok.1 lo ok.2, Nat.find_min' ex top⟩

theorem compactDyadic_half_bracket :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions (1/2)) p ∧ 235 ≤ p ∧ p ≤ 430 :=
  compactDyadic_sample_bracket (by decide +kernel) le_rfl

end NumSpec.Edge
