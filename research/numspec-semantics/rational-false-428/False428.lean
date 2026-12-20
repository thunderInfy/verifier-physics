namespace NumSpec.Edge

def false428 : Witness :=
  ⟨5 / 2^109,
    (-28243607351630552943213545352635 / 2^106,
      48272134856690975608994458060719, -40564819207303340847894502572053),
    (28243607351630552943213545352635 / 2^106,
      63281117963393211722715424012369, -79953732749909245494494235393403 / 2)⟩

def false428B : ℚ := 316405589816966058613577120061845 / 2^109

theorem false428_compact : CompactDyadicWitness false428 := by
  refine ⟨⟨by decide +kernel, by decide +kernel, 109, by decide +kernel⟩,
    ⟨by decide +kernel, ?_⟩, ⟨by decide +kernel, ?_⟩⟩
  · simp
    exact ⟨⟨106, by decide +kernel⟩, ⟨0, by decide +kernel⟩, ⟨0, by decide +kernel⟩⟩
  · simp
    exact ⟨⟨106, by decide +kernel⟩, ⟨0, by decide +kernel⟩, ⟨1, by decide +kernel⟩⟩

theorem false428B_eq : false428B = false428.lam * false428.v.2.1 := by decide +kernel

theorem false428B_bounds :
    21/50 < false428B ∧ false428B < 39/80 ∧ (39/80 : ℚ) < 1/2 := by decide +kernel

theorem false428_guard :
    let w := false428
    0 < w.lam ∧ inBox w.lam false428B w.u ∧ inBox w.lam false428B w.v ∧
    w.lam * |w.v.2.1| = false428B ∧
    w.u.1 < w.v.1 ∧ w.u.2.1 < w.v.2.1 ∧ w.u.2.2 < w.v.2.2 := by decide +kernel

theorem false428_tie :
    let w := false428
    H Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.v := by decide +kernel

theorem false428_gaps :
    let w := false428
    let gap := fun j => HRounded j Paper.localFlux w.lam w.u - HRounded j Paper.localFlux w.lam w.v
    gap 426 = -4 / 2^323 ∧ gap 427 = 0 ∧ gap 428 = 1 / 2^323 ∧ gap 429 = 0 ∧
    gap 430 = 0 := by decide +kernel

/-- At 428 bits the product before rounding is the exact signed correction on each side. -/
theorem false428_corrections :
    let w := false428
    let f := Paper.localFlux
    let B : ℚ := 2^106
    let C := fun z : Triple ℚ => z.2.1 - H f w.lam z
    let product := fun z : Triple ℚ =>
      w.lam * RN 428 (evalRounded 428 z.2.1 z.2.2 f - evalRounded 428 z.1 z.2.1 f)
    0 < C w.u ∧ C w.u < B/2 ∧ B/2 < C w.v ∧ C w.v < B ∧
    product w.u = C w.u ∧ product w.v = C w.v ∧
    RN 428 (C w.u) = C w.u ∧ RN 428 (C w.v) = C w.v + 1 / 2^323 := by decide +kernel

theorem false428_outputs :
    let w := false428
    let f := Paper.localFlux
    let h := H f w.lam w.u
    let run := HRounded 428 f w.lam
    run w.u = h ∧ run w.v = h - 1 / 2^323 ∧
    0 < run w.u ∧ run w.u < 2^106 / 2 ∧ 0 < run w.v ∧ run w.v < 2^106 / 2 := by
  decide +kernel

theorem false428_exact (c : ℚ) : check ⟨Paper.localFlux,c⟩ false428 = false := by
  rw [check, decide_eq_false_iff_not]
  exact fun hit => hit.2.2.2.2.ne false428_tie.symm

theorem false428_rounded_iff (c : ℚ) :
    checkRounded 428 ⟨Paper.localFlux,c⟩ false428 = true ↔ false428B ≤ c := by
  obtain ⟨pos, bu, bv, tight, ha, hb, hd⟩ := false428_guard
  rw [checkRounded, decide_eq_true_eq]
  constructor
  · exact fun hit => tight ▸ hit.2.2.1.2.1
  · intro hc
    refine ⟨pos, guard_widen bu hc, guard_widen bv hc, ⟨ha.le, hb.le, hd.le⟩, ?_⟩
    apply sub_pos.mp
    exact (show (0 : ℚ) < 1 / 2^323 by decide +kernel).trans_eq false428_gaps.2.2.1.symm

theorem compactDyadic_false428 (c : ℚ) (hc : false428B ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = false ∧
      checkRounded 428 ⟨Paper.localFlux,c⟩ w = true :=
  ⟨false428, false428_compact, false428_exact c, (false428_rounded_iff c).mpr hc⟩

end NumSpec.Edge
