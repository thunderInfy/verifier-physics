namespace NumSpec.Edge

/-- The left magnitudes times their respective centers coincide. -/
def quadraticMissWitness : Witness :=
  let L : ℚ := 2^104
  let e : ℚ := 1/2^106
  ⟨1/2^107, (-4*e,3*L,-2*L), (-3*e,4*L,-2*L)⟩

theorem quadraticMiss_compact : CompactDyadicWitness quadraticMissWitness := by
  have triple {a b d : ℚ} (ha : MarginState a) (hb : MarginState b) (hd : MarginState d) :
      CompactDyadicStates (a,b,d) := by
    have fields : ∀ q ∈ [a,b,d], MarginState q := by
      simp
      exact ⟨ha, hb, hd⟩
    exact ⟨fun q h => ⟨(fields q h).1, (fields q h).2.1⟩, fun q h => (fields q h).2.2⟩
  have right : MarginState quadraticMissWitness.u.2.2 :=
    ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩
  exact ⟨⟨by decide +kernel, by decide +kernel, 107, by decide +kernel⟩,
    triple ⟨by decide +kernel, by decide +kernel, 104, by decide +kernel⟩
      ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩ right,
    triple ⟨by decide +kernel, by decide +kernel, 106, by decide +kernel⟩
      ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩ right⟩

theorem quadraticMiss_gap :
    let w := quadraticMissWitness
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 7 / 2^321 := by
  decide +kernel

theorem quadraticMiss_exact {c : ℚ} (hc : 1/2 ≤ c) :
    check ⟨Paper.localFlux,c⟩ quadraticMissWitness = true := by
  rw [check, decide_eq_true_eq]
  refine ⟨by decide +kernel, guard_widen (by decide +kernel) hc,
    guard_widen (by decide +kernel) hc, by decide +kernel, sub_pos.mp ?_⟩
  rw [quadraticMiss_gap]
  decide +kernel

set_option maxHeartbeats 1000000 in
/-- The full operation-rounded updates tie at all 208 intervening precisions. -/
theorem quadraticMiss_equal {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 421) :
    let w := quadraticMissWitness
    HRounded p Paper.localFlux w.lam w.u = HRounded p Paper.localFlux w.lam w.v := by
  let w := quadraticMissWitness
  have block (i : ℕ) (cap : i ≤ 7) : ∀ j : Fin 26,
      HRounded (214+26*i+j.val) Paper.localFlux w.lam w.u =
      HRounded (214+26*i+j.val) Paper.localFlux w.lam w.v := by
    have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 := by omega
    rcases cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  have eq := block ((p-214)/26) (by omega) ⟨(p-214)%26, by omega⟩
  have index : 214 + 26*((p-214)/26) + (p-214)%26 = p := by omega
  rw [← index]
  exact eq

theorem quadraticMiss_verdicts {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 421)
    {c : ℚ} (hc : 1/2 ≤ c) :
    check ⟨Paper.localFlux,c⟩ quadraticMissWitness = true ∧
    checkRounded p ⟨Paper.localFlux,c⟩ quadraticMissWitness = false := by
  refine ⟨quadraticMiss_exact hc, ?_⟩
  rw [checkRounded, decide_eq_false_iff_not]
  exact fun hit => hit.2.2.2.2.ne (quadraticMiss_equal lo hi).symm

theorem quadraticMiss_rounded_gap :
    let w := quadraticMissWitness
    HRounded 422 Paper.localFlux w.lam w.u - HRounded 422 Paper.localFlux w.lam w.v =
      16 / 2^321 := by
  decide +kernel

theorem quadraticMiss_detected {c : ℚ} (hc : 1/2 ≤ c) :
    checkRounded 422 ⟨Paper.localFlux,c⟩ quadraticMissWitness = true := by
  have hit := quadraticMiss_exact hc
  rw [check, decide_eq_true_eq] at hit
  obtain ⟨pos, bu, bv, ord, _⟩ := hit
  rw [checkRounded, decide_eq_true_eq]
  refine ⟨pos, bu, bv, ord, sub_pos.mp ?_⟩
  rw [quadraticMiss_rounded_gap]
  decide +kernel

theorem compactDyadic_quadratic_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : 1/2 ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    422 ≤ p := by
  have lo := compactDyadic_quarter_lower hp c (le_trans (by decide +kernel) hc) agree
  by_contra! low
  obtain ⟨hit, miss⟩ := quadraticMiss_verdicts lo (by omega) hc
  exact Bool.false_ne_true (miss.symm.trans ((agree _ quadraticMiss_compact).trans hit))

theorem compactDyadic_quadratic_bracket :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions (1/2)) p ∧ 422 ≤ p ∧ p ≤ 430 := by
  obtain ⟨p, least, _, hi⟩ := compactDyadic_half_bracket
  exact ⟨p, least, compactDyadic_quadratic_lower least.1.1 le_rfl least.1.2, hi⟩

end NumSpec.Edge
