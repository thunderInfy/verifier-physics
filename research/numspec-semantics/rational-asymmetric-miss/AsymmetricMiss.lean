namespace NumSpec.Edge

def asymmetricCenter : ℕ := (2^108 - 1) / 5

def asymmetricGuard : ℚ := ((asymmetricCenter : ℚ) + 1) / 2^107

def asymmetricWitness : Witness :=
  let a : ℚ := asymmetricCenter
  let e : ℚ := 1 / 2^106
  let z := a - 1
  ⟨1 / 2^107, (-e,a,-z), (-e,a+1,-z)⟩

theorem asymmetric_cancellation : 5 * asymmetricCenter + 1 = 2^108 := by decide +kernel

theorem asymmetric_guard :
    asymmetricGuard = 2/5 + 4/(5*2^107) ∧ 2/5 < asymmetricGuard ∧ asymmetricGuard < 1/2 := by
  decide +kernel

private theorem asymmetric_triple {x y z : ℚ}
    (hx : MarginState x) (hy : MarginState y) (hz : MarginState z) :
    CompactDyadicStates (x,y,z) := by
  have fields : ∀ q ∈ [x,y,z], MarginState q := by
    simp
    exact ⟨hx, hy, hz⟩
  exact ⟨fun q h => ⟨(fields q h).1, (fields q h).2.1⟩, fun q h => (fields q h).2.2⟩

theorem asymmetric_compact : CompactDyadicWitness asymmetricWitness := by
  have left : MarginState asymmetricWitness.u.1 :=
    ⟨by decide +kernel, by decide +kernel, 106, by decide +kernel⟩
  have right : MarginState asymmetricWitness.u.2.2 :=
    ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩
  have lower : MarginState asymmetricWitness.u.2.1 :=
    ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩
  have upper : MarginState asymmetricWitness.v.2.1 :=
    ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩
  exact ⟨⟨by decide +kernel, by decide +kernel, 107, by decide +kernel⟩,
    asymmetric_triple left lower right, asymmetric_triple left upper right⟩

theorem asymmetric_gap :
    let w := asymmetricWitness
    H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = 1 / 2^214 := by
  decide +kernel

theorem asymmetric_exact {c : ℚ} (hc : asymmetricGuard ≤ c) :
    check ⟨Paper.localFlux,c⟩ asymmetricWitness = true := by
  have hit : check ⟨Paper.localFlux,asymmetricGuard⟩ asymmetricWitness = true := by
    decide +kernel
  rw [check, decide_eq_true_eq] at hit ⊢
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  exact ⟨pos, guard_widen bu hc, guard_widen bv hc, ord, drop⟩

set_option maxHeartbeats 800000 in
theorem asymmetric_equal {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 319) :
    let w := asymmetricWitness
    HRounded p Paper.localFlux w.lam w.u = HRounded p Paper.localFlux w.lam w.v := by
  let w := asymmetricWitness
  let tie := fun n => decide (HRounded n Paper.localFlux w.lam w.u =
    HRounded n Paper.localFlux w.lam w.v)
  have block (i : ℕ) (hi : i ≤ 3) :
      (List.range' (214+27*i) (min 27 (106-27*i))).all tie = true := by
    have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega
    rcases cases with rfl | rfl | rfl | rfl <;> decide +kernel
  apply of_decide_eq_true
  apply List.all_eq_true.mp (block ((p-214)/27) (by omega))
  exact List.mem_range'.mpr ⟨(p-214)%27, by omega, by omega⟩

theorem asymmetric_verdicts {p : ℕ} (lo : 214 ≤ p) (hi : p ≤ 319)
    {c : ℚ} (hc : asymmetricGuard ≤ c) :
    check ⟨Paper.localFlux,c⟩ asymmetricWitness = true ∧
    checkRounded p ⟨Paper.localFlux,c⟩ asymmetricWitness = false := by
  refine ⟨asymmetric_exact hc, ?_⟩
  rw [checkRounded, decide_eq_false_iff_not]
  exact fun hit => hit.2.2.2.2.ne (asymmetric_equal lo hi).symm

theorem asymmetric_strict :
    let w := asymmetricWitness
    HRounded 320 Paper.localFlux w.lam w.v < HRounded 320 Paper.localFlux w.lam w.u := by
  decide +kernel

theorem asymmetric_detected {c : ℚ} (hc : asymmetricGuard ≤ c) :
    checkRounded 320 ⟨Paper.localFlux,c⟩ asymmetricWitness = true := by
  have hit := asymmetric_exact hc
  rw [check, decide_eq_true_eq] at hit
  obtain ⟨pos, bu, bv, ord, _⟩ := hit
  rw [checkRounded, decide_eq_true_eq]
  exact ⟨pos, bu, bv, ord, asymmetric_strict⟩

theorem compactDyadic_asymmetric_lower {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hc : asymmetricGuard ≤ c)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) :
    320 ≤ p := by
  have quarter : (1 : ℚ)/4 ≤ 2/5 := by decide +kernel
  have lo := compactDyadic_quarter_lower hp c (quarter.trans (asymmetric_guard.2.1.le.trans hc)) agree
  by_contra! low
  obtain ⟨hit, miss⟩ := asymmetric_verdicts lo (by omega) hc
  exact Bool.false_ne_true (miss.symm.trans ((agree _ asymmetric_compact).trans hit))

theorem compactDyadic_asymmetric_bracket {c : ℚ} (lo : asymmetricGuard ≤ c) (hi : c ≤ 1/2) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 430 := by
  classical
  have top : 430 ∈ compactDyadicPrecisions c :=
    ⟨by decide, fun _ hw => compactDyadic_guarded_verdict le_rfl hi hw⟩
  have ex : ∃ p, p ∈ compactDyadicPrecisions c := ⟨430, top⟩
  have ok := Nat.find_spec ex
  exact ⟨Nat.find ex, ⟨ok, fun _ h => Nat.find_min' ex h⟩,
    compactDyadic_asymmetric_lower ok.1 lo ok.2, Nat.find_min' ex top⟩

theorem compactDyadic_asymmetric_half_bracket :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions (1/2)) p ∧ 320 ≤ p ∧ p ≤ 430 :=
  compactDyadic_asymmetric_bracket asymmetric_guard.2.2.le le_rfl

end NumSpec.Edge
