namespace NumSpec.Edge

/-- Tighten the final subtraction to 213 magnitude bits using the box. -/
private theorem three427ArithFlux {k : ℕ} (hk : k ≤ 106) {x y : ℚ}
    (hx : DyadicBound k 107 x) (hy : DyadicBound k 107 y)
    (sx : |x| ≤ (first428Lower : ℚ) + 1027000) (sy : |y| ≤ (first428Lower : ℚ) + 1027000) :
    evalRounded 427 x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound (k+k+2) 213 (eval x y Paper.localFlux) := by
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
  have unit (j : ℕ) : RN 427 (1 / 2^j) = 1 / 2^j := by
    have small : (1 : ℤ).natAbs < 2^427 := by decide +kernel
    simpa only [Int.cast_one] using fixed 1 j small
  have xx := hx.mul hx
  have yy := hy.mul hy
  have sum := xx.add yy
  have avg : DyadicBound (k+k+2) 213 (1/4 * (x*x + y*y)) := by
    rw [show (4 : ℚ) = 2^2 by norm_num]
    exact DyadicBound.shift (b := 213) (d := 2) sum
  have jump := hy.sub hx
  have prod := (hx.absolute.maximum hy.absolute).mul jump
  have loss : DyadicBound (k+k+1) 214 (1/2 * (max |x| |y| * (y-x))) := by
    simpa only [pow_one] using DyadicBound.shift (b := 214) (d := 1) prod
  have flux : DyadicBound (k+k+2) 213 (eval x y Paper.localFlux) := by
    refine ⟨(sharp_flux sx sy).trans_lt (by decide +kernel), ?_⟩
    simp only [Paper.localFlux, Paper.rusanov, eval, Rat.cast_id, pow_two]
    exact ((avg.widen le_rfl (by decide : 213 ≤ 214)).sub
      (loss.widen (by omega : k+k+1 ≤ k+k+2) le_rfl)).2
  refine ⟨?_, flux⟩
  have quarter := unit 2
  have half := unit 1
  norm_num at quarter half
  have last := flux.round fixed (by omega)
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two] at last ⊢
  rw [quarter, half,
    xx.round fixed (by omega), yy.round fixed (by omega), sum.round fixed (by omega),
    avg.round fixed (by omega), jump.round fixed (by omega), prod.round fixed (by omega),
    loss.round fixed (by omega), last]

private theorem three427ArithRadius {x : ℚ}
    (hx : first428Step * |x| ≤ first428Step*((first428Lower : ℚ)+1027000)) :
    |x| ≤ (first428Lower : ℚ) + 1027000 :=
  le_of_mul_le_mul_left hx (by decide +kernel)

/-- Each face and the subtraction of the two faces are exact. -/
theorem compactDyadic_three427_faces {u : Triple ℚ}
    (hu : CompactDyadicStates u)
    (box : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u) :
    let f := Paper.localFlux
    let a := u.1
    let b := u.2.1
    let d := u.2.2
    evalRounded 427 b d f = eval b d f ∧ evalRounded 427 a b f = eval a b f ∧
    RN 427 (eval b d f - eval a b f) = eval b d f - eval a b f := by
  have ha := three427ArithRadius box.1
  have hb := three427ArithRadius box.2.1
  have hd := three427ArithRadius box.2.2
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  obtain ⟨right, fr⟩ := three427ArithFlux le_rfl b d hb hd
  obtain ⟨left, fl⟩ := three427ArithFlux le_rfl a b ha hb
  refine ⟨right, left, ?_⟩
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
  by_cases small : |u.1| < 5/4 ∨ |u.2.2| < 5/4
  · have near : |u.1| < 2 ∨ |u.2.2| < 2 :=
      small.imp (fun h => h.trans (by decide +kernel)) (fun h => h.trans (by decide +kernel))
    have bound := highArithSmall (by decide +kernel) ha hb hd near
    have diff : DyadicBound 214 213 _ := ⟨bound.trans_lt (by decide +kernel), (fr.sub fl).2⟩
    exact diff.round fixed le_rfl
  push Not at small
  have coarse := highArithCoarse
    (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.1) b
    (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.2)
  have diff : DyadicBound 213 214 _ :=
    ⟨(highArithDiff ha hb hd).trans_lt (by decide +kernel), coarse.2⟩
  exact diff.round fixed le_rfl

/-- A changed update has a small field, and the total error is at most 32 grid units. -/
theorem compactDyadic_three427_arith {u : Triple ℚ}
    (hu : CompactDyadicStates u)
    (box : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u) :
    |HRounded 427 Paper.localFlux first428Step u - H Paper.localFlux first428Step u| ≤ 32/2^323 ∧
    (HRounded 427 Paper.localFlux first428Step u ≠ H Paper.localFlux first428Step u →
      |u.1| < 5/2 ∨ |u.2.1| < 5/2 ∨ |u.2.2| < 5/2) := by
  obtain ⟨right, left, diff⟩ := compactDyadic_three427_faces hu box
  obtain ⟨hc, hh⟩ := guard_sizes hu (by decide +kernel : 0 < first428Step) (guard_widen box (by decide +kernel))
  let x := first428Step * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  constructor
  · simp only [HRounded, right, left, diff]
    let y := u.2.1 - RN 427 x
    have relative := RN_relative 427 (by decide)
    have first : |y - H Paper.localFlux first428Step u| ≤ 8/2^323 := by
      change |u.2.1 - RN 427 x - (u.2.1 - x)| ≤ _
      rw [sub_sub_sub_cancel_left, abs_sub_comm]
      exact (relative x).trans ((mul_le_mul_of_nonneg_left hc.le (by decide +kernel)).trans
        (by decide +kernel))
    have pre : |y| ≤ 2^108 := by
      rw [← sub_add_cancel y (H Paper.localFlux first428Step u)]
      exact (abs_add_le _ _).trans ((add_le_add first hh.le).trans (by decide +kernel))
    have last : |RN 427 y - y| ≤ 16/2^323 :=
      (relative y).trans ((mul_le_mul_of_nonneg_left pre (by decide +kernel)).trans
        (by decide +kernel))
    exact (abs_sub_le (RN 427 y) y _).trans ((add_le_add last first).trans (by decide +kernel))
  · intro ne
    by_contra! large
    have a := arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.1
    have b := arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.1
    have d := arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.2
    have hb := three427ArithRadius box.2.1
    have fr := (three427ArithFlux (by decide) b d hb (three427ArithRadius box.2.2)).2
    have fl := (three427ArithFlux (by decide) a b (three427ArithRadius box.1) hb).2
    have grid : DyadicBound 109 0 first428Step := ⟨by decide +kernel, 3, by decide +kernel⟩
    have change : DyadicBound 319 107 x := ⟨hc, (grid.mul (fr.sub fl)).2⟩
    have result : DyadicBound 319 107 (H Paper.localFlux first428Step u) :=
      ⟨hh, ((b.widen (by decide : 104 ≤ 319) le_rfl).sub change).2⟩
    have fixed := RN_fixed_scaled_int (p := 427) (by decide)
    apply ne
    simp only [HRounded, right, left, diff]
    change RN 427 (u.2.1 - RN 427 x) = _
    rw [change.round fixed (by decide)]
    exact result.round fixed (by decide)

/-- Negating and reversing the fields negates the rounded update. -/
theorem compactDyadic_three427_reflect {u : Triple ℚ}
    (hu : CompactDyadicStates u)
    (box : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u) :
    HRounded 427 Paper.localFlux first428Step (-u.2.2,-u.2.1,-u.1) =
      -HRounded 427 Paper.localFlux first428Step u := by
  have form {z : Triple ℚ} (hz : CompactDyadicStates z)
      (bz : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) z) :
      HRounded 427 Paper.localFlux first428Step z =
        RN 427 (z.2.1 - RN 427 (z.2.1 - H Paper.localFlux first428Step z)) := by
    obtain ⟨right, left, diff⟩ := compactDyadic_three427_faces hz bz
    simp only [HRounded, right, left, diff, H, sub_sub_cancel]
  have hv : CompactDyadicStates (-u.2.2,-u.2.1,-u.1) := by
    obtain ⟨hc, hd⟩ := hu
    simp [CompactDyadicStates, CompactStates, DyadicField] at hc hd ⊢
    exact ⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩
  have bv : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000))
      (-u.2.2,-u.2.1,-u.1) := by
    simp only [inBox, abs_neg]
    exact ⟨box.2.2, box.2.1, box.1⟩
  have neg (x y : ℚ) : -x - -y = -(x-y) := by ring
  rw [form hv bv, form hu box, highGeom_reflect]
  simp only [neg, (RN_roundLaw 427 (by decide)).1]

end NumSpec.Edge
