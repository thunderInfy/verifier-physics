namespace NumSpec.Edge

private theorem three427EndFaces {a b d x y B : ℚ} (hB : B = 2^106)
    (small : |x| ≤ b) (speed : |y| ≤ b)
    (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x)) :
    ∃ e : ℤ, (e = -1 ∨ e = 1) ∧
      first428Step * (eval b d Paper.localFlux - eval a b Paper.localFlux) * (32*B) =
        3*((e : ℚ)*(x^2-y^2) + 2*b*(2*b-x-y)) := by
  have hb := (abs_nonneg x).trans small
  rw [local_eval, local_eval, g_flip a]
  rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · refine ⟨-1, Or.inl rfl, ?_⟩
    rw [threeG, threeG, abs_of_nonneg hb, max_eq_left small, max_eq_left speed, hB,
      first428Step, Int.cast_neg, Int.cast_one]
    ring
  · refine ⟨1, Or.inr rfl, ?_⟩
    rw [threeG, threeG, abs_of_nonneg hb, max_eq_left small, max_eq_left speed, hB,
      first428Step, Int.cast_one]
    ring

private theorem three427EndBounds {b x y B C : ℚ} {e : ℤ} (pos : 0 < B)
    (center : 1066*B/1000 ≤ b ∧ b ≤ 1067*B/1000)
    (far : 1066*B/1000 ≤ -y ∧ -y ≤ 1067*B/1000)
    (small : |x| ≤ B/1024) (he : e = -1 ∨ e = 1)
    (form : C * (32*B) = 3*((e : ℚ)*(x^2-y^2) + 2*b*(2*b-x-y))) :
    B/2 < C ∧ C < 4*B/5 := by
  let L := 1066*B/1000
  let U := 1067*B/1000
  let t := B/1024
  have lx : |x| ≤ U := small.trans (by unfold U; linarith)
  have ly : |y| ≤ U := abs_le.mpr ⟨by unfold U; linarith, by unfold U; linarith⟩
  have sq (v : ℚ) (h : |v| ≤ U) : v^2 ≤ U^2 := by
    simpa only [sq_abs] using pow_le_pow_left₀ (abs_nonneg v) h 2
  have delta : |(e : ℚ)*(x^2-y^2)| ≤ U^2 := by
    have unit : |(e : ℚ)| = 1 := by
      rcases he with rfl | rfl <;> norm_num
    rw [abs_mul, unit, one_mul, abs_le]
    constructor <;> linarith only [sq x lx, sq y ly, sq_nonneg x, sq_nonneg y]
  have lo : 3*L-t ≤ 2*b-x-y := by
    unfold L t
    linarith only [center.1, far.1, (abs_le.mp small).2]
  have hi : 2*b-x-y ≤ 3*U+t := by
    unfold U t
    linarith only [center.2, far.2, (abs_le.mp small).1]
  have lp : 0 ≤ 3*L-t := by unfold L t; linarith
  have bp : 0 ≤ b := le_trans (by positivity) center.1
  have lower := mul_le_mul center.1 lo lp bp
  have upper := mul_le_mul center.2 hi (lp.trans lo) (by positivity)
  obtain ⟨dl, du⟩ := abs_le.mp delta
  unfold L t at lower
  unfold U t at upper
  unfold U at dl du
  have factor : 0 < 32*B := by positivity
  constructor
  · apply lt_of_mul_lt_mul_right _ factor.le
    linarith only [form, dl, lower, sq_pos_of_pos pos]
  · apply lt_of_mul_lt_mul_right _ factor.le
    linarith only [form, du, upper, sq_pos_of_pos pos]

private theorem three427EndField {a b d x y B : ℚ} (hB : B = 2^106)
    (hu : CompactDyadicStates (a,b,d)) (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x)) :
    ∃ Z : ℤ, x*B = (Z : ℚ) ∧ (5/4 ≤ |x| → Z % 2 = 0) := by
  obtain ⟨ha, _, hd⟩ := dyadic_state_bounds hu
  have hx : DyadicBound 106 107 x ∧ x ∈ [a,b,d] := by
    rcases side with ⟨rfl, _⟩ | ⟨_, rfl⟩
    · exact ⟨ha, by simp⟩
    · exact ⟨hd, by simp⟩
  obtain ⟨Z, hz⟩ := hx.1.2
  refine ⟨Z, hB.symm ▸ hz, ?_⟩
  intro large
  obtain ⟨k, hk⟩ := (penultimateArithOuter (hu.2 x hx.2) (hu.1 x hx.2).1 large).2
  have eq : Z = k*2 := by
    apply Int.cast_injective (α := ℚ)
    rw [Int.cast_mul, Int.cast_ofNat, ← hk, ← hz, mul_assoc, ← pow_succ]
  omega

-- The two integral fields supply factors of four. Only the small square remains.
private theorem three427EndMod {P Z z Y e : ℤ}
    (he : e = -1 ∨ e = 1)
    (form : P = 3*(e*(Z^2-(4*Y)^2) + 2*(4*z)*(2*(4*z)-Z-4*Y))) :
    P % 4 ≠ 2 ∧ (Z % 2 = 0 → P % 4 = 0) := by
  have rem : P = 3*e*Z^2 + 4*(6*z*(8*z-Z-4*Y)-12*e*Y^2) := by
    rw [form]
    ring
  let k := Z / 2
  by_cases even : Z % 2 = 0
  · have sq : Z^2 = 4*k^2 := by
      rw [show Z = 2*k by omega]
      ring
    rw [sq, show 3*e*(4*k^2) = 4*(3*e*k^2) by ring] at rem
    omega
  · have sq : Z^2 = 4*(k^2+k)+1 := by
      rw [show Z = 2*k+1 by omega]
      ring
    rw [sq, show 3*e*(4*(k^2+k)+1) = 4*(3*e*(k^2+k))+3*e by ring] at rem
    omega

private theorem three427EndUnits {b x y B C : ℚ} {e Z : ℤ}
    (hB : B = 2^106) (ib : ∃ i : ℤ, b = (i : ℚ)) (iy : ∃ j : ℤ, y = (j : ℚ))
    (hz : x*B = (Z : ℚ)) (he : e = -1 ∨ e = 1)
    (form : C * (32*B) = 3*((e : ℚ)*(x^2-y^2) + 2*b*(2*b-x-y))) :
    ∃ P : ℤ, C*2^323 = (P : ℚ) ∧ P % 4 ≠ 2 ∧ (Z % 2 = 0 → P % 4 = 0) := by
  have scale (w : ℚ) (hw : ∃ i : ℤ, w = (i : ℚ)) :
      ∃ j : ℤ, w*B = ↑(4*j : ℤ) := by
    obtain ⟨i, rfl⟩ := hw
    refine ⟨i*2^104, ?_⟩
    push_cast
    rw [hB]
    ring
  obtain ⟨z, hb⟩ := scale b ib
  obtain ⟨Y, hy⟩ := scale y iy
  refine ⟨_, ?_, three427EndMod (Z := Z) (z := z) (Y := Y) he rfl⟩
  have bits : (2 : ℚ)^323 = 32*B*B^2 := by
    rw [hB]
    decide +kernel
  rw [bits, ← mul_assoc, form]
  push_cast at hb hy ⊢
  rw [← hb, ← hy, ← hz]
  ring

private theorem three427EndBinade {C B : ℚ} (hB : B = 2^106)
    (bounds : B/2 < C ∧ C < 4*B/5) :
    RN 427 C = crossRoundGrid (1/2^321) C := by
  rw [hB] at bounds
  have lo : 2^105 < C := lt_of_le_of_lt (by decide +kernel) bounds.1
  have hi : C < 2^106 := bounds.2.trans (by decide +kernel)
  have pos := lt_trans (by decide +kernel : (0 : ℚ) < 2^105) lo
  have e := binaryExponent_eq C pos.ne' 105
    (by rw [abs_of_pos pos]; exact_mod_cast lo.le)
    (by rw [abs_of_pos pos]; norm_cast)
  have w : (2 : ℚ)^((105 : ℤ) + 1 - (427 : ℕ)) = 1/2^321 := by decide +kernel
  simp only [RN, if_neg pos.ne', e, w, crossRoundGrid]

-- In units of 2^(-323) the half-spacing bound is two. The residue rules out equality.
private theorem three427EndRound {C B : ℚ} {P : ℤ} (hB : B = 2^106)
    (bounds : B/2 < C ∧ C < 4*B/5) (units : C*2^323 = (P : ℚ)) (rem : P % 4 ≠ 2) :
    (∃ N : ℤ, RN 427 C * 2^321 = (N : ℚ)) ∧
    |C - RN 427 C| ≤ 1/2^323 ∧ (P % 4 = 0 → C = RN 427 C) := by
  have grid := three427EndBinade hB bounds
  let N := nearestEvenInt (C / (1/2^321))
  have n : RN 427 C * 2^321 = (N : ℚ) := by
    rw [grid, crossRoundGrid, mul_assoc, show (1 : ℚ)/2^321 * 2^321 = 1 by decide +kernel,
      mul_one]
  have scale : (C - RN 427 C)*2^323 = ↑(P - 4*N : ℤ) := by
    rw [sub_mul, units, Int.cast_sub, Int.cast_mul, Int.cast_ofNat, ← n,
      show (2 : ℚ)^323 = 2^321 * 4 by decide +kernel, ← mul_assoc, mul_comm _ (4 : ℚ)]
  have pos : (0 : ℚ) < 2^323 := by decide +kernel
  have dist : |C - RN 427 C| * 2^323 = ↑|P - 4*N| := by
    rw [Int.cast_abs, ← scale, abs_mul, abs_of_pos pos]
  have half : |C - RN 427 C| ≤ (1/2^321)/2 := by
    rw [grid]
    exact crossRoundError (by decide +kernel) _
  have close : |P - 4*N| ≤ 2 := by
    have h := mul_le_mul_of_nonneg_right half pos.le
    rw [dist, show (1 : ℚ)/2^321/2 * 2^323 = 2 by decide +kernel] at h
    exact_mod_cast h
  obtain ⟨low, high⟩ := abs_le.mp close
  refine ⟨⟨N, n⟩, ?_, ?_⟩
  · rw [le_div_iff₀ pos, dist]
    exact_mod_cast (show |P - 4*N| ≤ 1 from abs_le.mpr (by omega))
  · intro four
    apply mul_right_cancel₀ pos.ne'
    rw [units, show (2 : ℚ)^323 = 2^321 * 4 by decide +kernel, ← mul_assoc, n]
    exact_mod_cast (show P = N*4 by omega)

private theorem three427EndLast {b B C : ℚ} (hB : B = 2^106)
    (ib : ∃ i : ℤ, b = (i : ℚ))
    (center : 1066*B/1000 ≤ b ∧ b ≤ 1067*B/1000)
    (bounds : B/2 < C ∧ C < 4*B/5) (grid : ∃ N : ℤ, RN 427 C * 2^321 = (N : ℚ))
    (err : |C - RN 427 C| ≤ 1/2^323) :
    RN 427 (b - RN 427 C) = b - RN 427 C ∧
      ∃ n : ℤ, (b - RN 427 C) * 2^321 = (n : ℚ) := by
  have slack : (1 : ℚ)/2^323 ≤ B/10 := by
    rw [hB]
    decide +kernel
  obtain ⟨lo, hi⟩ := abs_le.mp (err.trans slack)
  have pos : 0 < b - RN 427 C := by linarith
  have result : DyadicBound 321 106 (b - RN 427 C) := by
    constructor
    · rw [abs_of_pos pos, ← hB]
      linarith
    · obtain ⟨i, eq⟩ := ib
      obtain ⟨N, hn⟩ := grid
      refine ⟨i*2^321-N, ?_⟩
      rw [sub_mul, hn, eq, Int.cast_sub, Int.cast_mul, Int.cast_pow, Int.cast_ofNat]
  exact ⟨result.round (RN_fixed_scaled_int (by decide)) (by decide), result.2⟩

theorem compactDyadic_three427_endpoint {a b d x y B : ℚ}
    (hB : B = 2^106) (hu : CompactDyadicStates (a,b,d))
    (ib : ∃ i : ℤ, b = (i : ℚ)) (iy : ∃ j : ℤ, y = (j : ℚ))
    (center : 1066*B/1000 ≤ b ∧ b ≤ 1067*B/1000)
    (far : 1066*B/1000 ≤ -y ∧ -y ≤ 1067*B/1000)
    (small : |x| ≤ 3) (speed : |y| ≤ b)
    (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x))
    (diff : RN 427 (evalRounded 427 b d Paper.localFlux - evalRounded 427 a b Paper.localFlux) =
      eval b d Paper.localFlux - eval a b Paper.localFlux) :
    let h := H Paper.localFlux first428Step (a,b,d)
    let z := HRounded 427 Paper.localFlux first428Step (a,b,d)
    |z-h| ≤ 1/2^323 ∧ (∃ n : ℤ, z * 2^321 = (n : ℚ)) ∧ (z ≠ h → |x| < 5/4) := by
  have big : 3 ≤ B/1024 := by
    rw [hB]
    decide +kernel
  obtain ⟨e, he, form⟩ := three427EndFaces hB (small.trans (by linarith)) speed side
  have bounds := three427EndBounds (by linarith : 0 < B) center far (small.trans big) he form
  obtain ⟨Z, hx, even⟩ := three427EndField hB hu side
  obtain ⟨P, units, rem, four⟩ := three427EndUnits hB ib iy hx he form
  obtain ⟨grid, err, fixed⟩ := three427EndRound hB bounds units rem
  obtain ⟨last, output⟩ := three427EndLast hB ib center bounds grid err
  simp only [HRounded, H, diff, last, sub_sub_sub_cancel_left]
  refine ⟨err, output, ?_⟩
  intro ne
  by_contra! large
  exact ne (congrArg (b - ·) (fixed (four (even large))).symm)

end NumSpec.Edge
