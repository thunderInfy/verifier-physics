namespace NumSpec.Edge

def rightMissWitness : Witness :=
  let T : ℚ := 2^106
  let e := 1/T
  ⟨e/2, (-3,T-1,0), (-3,T,e)⟩

theorem rightMiss_compact : CompactDyadicWitness rightMissWitness := by
  refine ⟨⟨by decide +kernel, by decide +kernel, 107, by decide +kernel⟩,
    ⟨by decide +kernel, ?_⟩, ⟨by decide +kernel, ?_⟩⟩
  · intro q h
    simp only [List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl | rfl <;> exact ⟨0, by decide +kernel⟩
  · intro q h
    simp only [List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl | rfl
    · exact ⟨0, by decide +kernel⟩
    · exact ⟨0, by decide +kernel⟩
    · exact ⟨106, by decide +kernel⟩

theorem rightMiss_gap :
    let w := rightMissWitness
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 1/2^321 := by
  decide +kernel

/-- Both fluxes on v are exact at 426 bits. Their rounded difference loses e²/4. -/
theorem rightMiss_residual :
    let (x,b,z) := rightMissWitness.v
    let f := Paper.localFlux
    let d := eval b z f - eval x b f
    evalRounded 426 b z f = eval b z f ∧ evalRounded 426 x b f = eval x b f ∧
    d - RN 426 d = z^2/4 ∧ RN 427 d = d := by
  decide +kernel

theorem rightMiss_equal :
    let w := rightMissWitness
    HRounded 426 Paper.localFlux w.lam w.u = HRounded 426 Paper.localFlux w.lam w.v := by
  decide +kernel

theorem rightMiss_recovered :
    let w := rightMissWitness
    let h := H Paper.localFlux w.lam
    let a := HRounded 427 Paper.localFlux w.lam
    a w.u = h w.u ∧ a w.v = h w.v := by
  decide +kernel

theorem rightMiss_exact {c : ℚ} (hc : 1/2 ≤ c) :
    check ⟨Paper.localFlux,c⟩ rightMissWitness = true := by
  have hit : check ⟨Paper.localFlux,1/2⟩ rightMissWitness = true := by decide +kernel
  rw [check, decide_eq_true_eq] at hit ⊢
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  exact ⟨pos, guard_widen bu hc, guard_widen bv hc, ord, drop⟩

theorem rightMiss_detected {c : ℚ} (hc : 1/2 ≤ c) :
    checkRounded 427 ⟨Paper.localFlux,c⟩ rightMissWitness = true := by
  have hit := rightMiss_exact hc
  rw [check, decide_eq_true_eq] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  rw [checkRounded, decide_eq_true_eq]
  exact ⟨pos, bu, bv, ord, rightMiss_recovered.2.trans_lt (drop.trans_eq rightMiss_recovered.1.symm)⟩

theorem compactDyadic_right_miss (c : ℚ) (hc : 1/2 ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded 426 ⟨Paper.localFlux,c⟩ w = false := by
  refine ⟨rightMissWitness, rightMiss_compact, rightMiss_exact hc, ?_⟩
  rw [checkRounded, decide_eq_false_iff_not]
  exact fun hit => hit.2.2.2.2.ne rightMiss_equal.symm

end NumSpec.Edge
