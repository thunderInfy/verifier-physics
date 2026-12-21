namespace NumSpec.Edge

/-- The face grid is unchanged from 428 bits. The guard saves one magnitude bit. -/
private theorem pairedArithFace {x y : ℚ} (mx : MarginState x) (my : MarginState y)
    (hx : DyadicBound 106 107 x) (hy : DyadicBound 106 107 y)
    (sx : |x| ≤ (first428Lower : ℚ) + 305989458170013)
    (sy : |y| ≤ (first428Lower : ℚ) + 305989458170013) :
    evalRounded 427 x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound 214 213 (eval x y Paper.localFlux) := by
  have grid := (penultimateArithFlux le_rfl hx hy (margin_size mx).le (margin_size my).le).2
  have face : DyadicBound 214 213 (eval x y Paper.localFlux) :=
    ⟨(sharp_flux sx sy).trans_lt (by decide +kernel), grid.2⟩
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
  refine ⟨?_, face⟩
  change RN 427 (verdictFluxPre 427 x y) = _
  rw [center214_pre (by decide) mx my, ((hx.mul hx).add (hy.mul hy)).round fixed (by decide),
    ((hx.absolute.maximum hy.absolute).mul (hy.sub hx)).round fixed (by decide)]
  convert face.round fixed le_rfl using 2
  rw [local_formula, speed]
  ring

/-- Both faces and their difference round exactly throughout the moving guard. -/
theorem compactDyadic_paired_faces {u : Triple ℚ}
    (hu : CompactDyadicStates u)
    (box : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) u) :
    let f := Paper.localFlux
    let a := u.1
    let b := u.2.1
    let d := u.2.2
    evalRounded 427 b d f = eval b d f ∧ evalRounded 427 a b f = eval a b f ∧
    RN 427 (eval b d f - eval a b f) = eval b d f - eval a b f := by
  have state (x : ℚ) (hx : x ∈ [u.1, u.2.1, u.2.2]) : MarginState x :=
    ⟨(hu.1 x hx).1, (hu.1 x hx).2, hu.2 x hx⟩
  have pos : 0 < first428Step := by decide +kernel
  have ha := le_of_mul_le_mul_left box.1 pos
  have hb := le_of_mul_le_mul_left box.2.1 pos
  have hd := le_of_mul_le_mul_left box.2.2 pos
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  obtain ⟨right, fr⟩ := pairedArithFace (state _ (by simp)) (state _ (by simp)) b d hb hd
  obtain ⟨left, fl⟩ := pairedArithFace (state _ (by simp)) (state _ (by simp)) a b ha hb
  refine ⟨right, left, ?_⟩
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
  by_cases small : |u.1| < 2 ∨ |u.2.2| < 2
  · have bound := highArithSmall (by decide +kernel) ha hb hd small
    have diff : DyadicBound 214 213 _ := ⟨bound.trans_lt (by decide +kernel), (fr.sub fl).2⟩
    exact diff.round fixed le_rfl
  push Not at small
  have coarse := highArithCoarse
    (highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.1) b
    (highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.2)
  have diff : DyadicBound 213 214 _ :=
    ⟨(highArithDiff ha hb hd).trans_lt (by decide +kernel), coarse.2⟩
  exact diff.round fixed le_rfl

/-- Only the product and final subtraction can round. Both are exact for large fields. -/
theorem compactDyadic_paired_arith {u : Triple ℚ}
    (hu : CompactDyadicStates u)
    (box : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) u) :
    |HRounded 427 Paper.localFlux first428Step u - H Paper.localFlux first428Step u| ≤ 32/2^323 ∧
    (HRounded 427 Paper.localFlux first428Step u ≠ H Paper.localFlux first428Step u →
      |u.1| < 5/2 ∨ |u.2.1| < 5/2 ∨ |u.2.2| < 5/2) := by
  obtain ⟨right, left, diff⟩ := compactDyadic_paired_faces hu box
  obtain ⟨hc, hh⟩ := guard_sizes hu (by decide +kernel : 0 < first428Step)
    (guard_widen box (by decide +kernel))
  let x := first428Step * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  simp only [HRounded, right, left, diff]
  constructor
  · have rel := RN_relative 427 (by decide)
    have prod := (VerdictBound.input (k := 427) hc.le).round (by decide) le_rfl rel (by decide)
    have pre : VerdictBound 427 1 (2^107) (H Paper.localFlux first428Step u) (u.2.1 - RN 427 x) := by
      refine ⟨hh.le, ?_⟩
      unfold H
      rw [sub_sub_sub_cancel_left, abs_sub_comm]
      exact prod.2
    exact (pre.round (by decide) le_rfl rel (by decide)).2.trans (by decide +kernel)
  · intro ne
    by_contra! large
    have a := arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.1
    have b := arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.1
    have d := arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.2
    have size := penultimateArithSize (hu.1 u.2.1 (by simp)).1
    have fr := (penultimateArithFlux (by decide) b d size
      (penultimateArithSize (hu.1 _ (by simp)).1)).2
    have fl := (penultimateArithFlux (by decide) a b
      (penultimateArithSize (hu.1 _ (by simp)).1) size).2
    have grid : DyadicBound 109 0 first428Step := ⟨by decide +kernel, 3, by decide +kernel⟩
    have change : DyadicBound 319 107 x := ⟨hc, (grid.mul (fr.sub fl)).2⟩
    have result : DyadicBound 319 107 (H Paper.localFlux first428Step u) :=
      ⟨hh, ((b.widen (by decide : 104 ≤ 319) le_rfl).sub change).2⟩
    have fixed := RN_fixed_scaled_int (p := 427) (by decide)
    apply ne
    change RN 427 (u.2.1 - RN 427 x) = _
    rw [change.round fixed (by decide)]
    exact result.round fixed (by decide)

/-- Negating and reversing the fields negates the rounded update. -/
theorem compactDyadic_paired_reflect {u : Triple ℚ}
    (hu : CompactDyadicStates u)
    (box : inBox first428Step (first428Step*((first428Lower : ℚ)+305989458170013)) u) :
    HRounded 427 Paper.localFlux first428Step (-u.2.2,-u.2.1,-u.1) =
      -HRounded 427 Paper.localFlux first428Step u := by
  obtain ⟨right, left, diff⟩ := compactDyadic_paired_faces hu box
  change RN 427 (-u.2.1 - center214J 427 first428Step (-u.2.2) (-u.2.1) (-u.1)) =
    -HRounded 427 Paper.localFlux first428Step u
  rw [verdict214_reflect (by decide), neg_sub_neg, ← neg_sub u.2.1, (RN_roundLaw 427 (by decide)).1]
  simp only [center214J, center214D, HRounded, right, left, diff]

end NumSpec.Edge
