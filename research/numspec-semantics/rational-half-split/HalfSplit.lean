namespace NumSpec.Edge

private theorem halfSplitGridFixed {x : ℚ} (grid : ∃ n : ℤ, x * 2^322 = (n : ℚ)) :
    crossRoundGrid (1/2^322) x = x := by
  obtain ⟨n, hn⟩ := grid
  have eq : x / (1/2^322) = (n : ℚ) := by rw [one_div, div_inv_eq_mul, hn]
  rw [crossRoundGrid, eq, nearestEvenInt_eq _ n (.inl (by rw [sub_self, abs_zero]; decide +kernel))]
  exact ((div_eq_iff (by decide +kernel : (1 : ℚ)/2^322 ≠ 0)).mp eq).symm

/-- Strictly above the power of two, all three states have scale at most 105. -/
private theorem halfSplitOuter {r : ℚ} {u : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 5/2^109 ∨ r = 7/2^109)
    (sr : DyadicBound 109 0 r) (hu : CompactDyadicStates u) (box : inBox r (1/2) u) :
    let c := r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
    2^106 < |c| → RN 428 c = crossRoundGrid (1/2^322) c := by
  intro c big
  have eq : r = 3/2^109 := by
    refine step.resolve_right fun h => (not_lt_of_ge (highArithGuard ?_ box).1) big
    rcases h with h | h <;> rw [h] <;> decide +kernel
  have pos : 0 < r := by rw [eq]; decide +kernel
  have size (x : ℚ) (hx : x ∈ [u.1, u.2.1, u.2.2]) :=
    penultimateArithSize (hu.1 x hx).1
  have outer : ¬ (|u.1| < 2 ∨ |u.2.2| < 2) := by
    intro small
    have bound := highArithSmall (by decide +kernel) (size u.1 (by simp))
      (size u.2.1 (by simp)) (size u.2.2 (by simp)) small
    apply (not_lt_of_ge _ big)
    unfold c
    rw [abs_mul, abs_of_pos pos]
    exact (mul_le_mul_of_nonneg_left bound pos.le).trans (by rw [eq]; decide +kernel)
  have center : 2 < |u.2.1| := by
    apply lt_of_not_ge
    intro small
    unfold c at big
    rw [eq] at big
    exact (not_lt_of_ge (penultimateArithCenter hu small).1) big
  have a := highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1
    (le_of_not_gt (not_or.mp outer).1)
  have d := highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1
    (le_of_not_gt (not_or.mp outer).2)
  have b := highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 center.le
  have fr := (penultimateArithFlux (by decide) b d (size _ (by simp)) (size _ (by simp))).2
  have fl := (penultimateArithFlux (by decide) a b (size _ (by simp)) (size _ (by simp))).2
  have coarse : DyadicBound 321 215 c := sr.mul (fr.sub fl)
  rw [halfSplitGridFixed (coarse.widen (by decide : 321 ≤ 322) le_rfl).2]
  exact penultimateArithFixed (by decide) (by decide) (guard_sizes hu pos box).1.le coarse.2

private theorem halfSplitEndpoint {r : ℚ} {u : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 5/2^109 ∨ r = 7/2^109)
    (hu : CompactDyadicStates u) (box : inBox r (1/2) u) :
    let x := H Paper.localFlux r u
    (∃ n : ℤ, x * 2^323 = (n : ℚ)) ∧
    HRounded 428 Paper.localFlux r u =
      RN 428 (if |u.2.1 - x| ≤ 2^105 then x else crossRoundGrid (1/2^322) x) := by
  let c := r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  have sr : DyadicBound 109 0 r := by
    rcases step with h | h | h <;> rw [h]
    · exact ⟨by decide +kernel, 3, by decide +kernel⟩
    · exact ⟨by decide +kernel, 5, by decide +kernel⟩
    · exact ⟨by decide +kernel, 7, by decide +kernel⟩
  have grid : DyadicBound 323 214 c := sr.mul (penultimateArithDiff hu).2.2
  have center := (dyadic_state_bounds hu).2.1
  refine ⟨((center.widen (by decide : 106 ≤ 323) (by decide : 107 ≤ 214)).sub grid).2, ?_⟩
  obtain ⟨right, left, diff⟩ := compactDyadic_penultimate_faces hu
  simp only [HRounded, right, left, diff]
  change RN 428 (u.2.1 - RN 428 c) = RN 428
    (if |u.2.1 - (u.2.1 - c)| ≤ 2^105 then u.2.1 - c else crossRoundGrid _ (u.2.1 - c))
  rw [sub_sub_cancel]
  split
  · next small => rw [penultimateArithFixed (by decide) (by decide) small grid.2]
  · next large =>
    have even : ∃ n : ℤ, u.2.1 / (1/2^322) = 2 * (n : ℚ) := by
      obtain ⟨n, hn⟩ := (center.widen (by decide : 106 ≤ 321) le_rfl).2
      refine ⟨n, ?_⟩
      rw [one_div, div_inv_eq_mul, ← hn, mul_left_comm,
        show (2 : ℚ)*2^321 = 2^322 by decide +kernel]
    have change : RN 428 c = crossRoundGrid (1/2^322) c := by
      rcases lt_trichotomy |c| (2^106) with lo | eq | hi
      · exact crossRoundBinade (lt_of_not_ge large) lo
      · rcases (abs_eq (by decide +kernel : (0 : ℚ) ≤ 2^106)).mp eq with h | h <;>
          rw [h] <;> decide +kernel
      · exact halfSplitOuter step sr hu box hi
    rw [change, crossRoundShift (by decide +kernel) even]

/-- A downward move from a half-integral index lands on an even integer. -/
private theorem halfSplitIndex {t : ℚ} {m : ℤ} (ht : 2*t = (m : ℚ))
    (down : (nearestEvenInt t : ℚ) < t) : ∃ n : ℤ, (m : ℚ) = 4 * (n : ℚ) + 1 := by
  let j := nearestEvenInt t
  have lo : 2 * (j : ℚ) < m := by rw [← ht]; exact mul_lt_mul_of_pos_left down (by decide)
  have hi : (m : ℚ) ≤ 2 * (j : ℚ) + 1 := by
    rw [← ht]
    unfold j
    linarith only [(abs_le.mp (nearestEvenInt_error t)).2]
  have low : 2*j < m := by exact_mod_cast lo
  have high : m ≤ 2*j + 1 := by exact_mod_cast hi
  have mid : (m : ℚ) = 2 * (j : ℚ) + 1 := by
    exact_mod_cast (show m = 2*j + 1 by omega)
  have err : |t - nearestEvenInt t| = 1/2 := by
    rw [abs_of_pos (sub_pos.mpr down)]
    unfold j at mid
    linarith only [ht, mid]
  obtain ⟨n, hn⟩ := ((nearestEvenInt_spec t).resolve_left (not_lt_of_ge err.ge)).2
  refine ⟨n, ?_⟩
  rw [mid, show j = n + n from hn, Int.cast_add]
  ring

private theorem halfSplitResidue {x : ℚ} (grid : ∃ m : ℤ, x * 2^323 = (m : ℚ))
    (down : crossRoundGrid (1/2^322) x < x) :
    ∃ n : ℤ, x * 2^323 = 4 * (n : ℚ) + 1 := by
  obtain ⟨m, hm⟩ := grid
  rw [hm]
  apply halfSplitIndex (t := x / (1/2^322))
  · rw [one_div, div_inv_eq_mul, mul_left_comm,
      show (2 : ℚ)*2^322 = 2^323 by decide +kernel, hm]
  · exact (lt_div_iff₀ (by decide +kernel : (0 : ℚ) < 1/2^322)).mpr down

theorem compactDyadic_half_split {r : ℚ} {u v : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 5/2^109 ∨ r = 7/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (1/2) u) (bv : inBox r (1/2) v)
    (lt : u.2.1 < v.2.1)
    (ordH : H Paper.localFlux r u ≤ H Paper.localFlux r v)
    (drop : HRounded 428 Paper.localFlux r v < HRounded 428 Paper.localFlux r u) :
    let f := Paper.localFlux
    H f r u = H f r v ∧
    ¬ (2^105 < |H f r u| ∧ |H f r u| < 2^106) ∧
    ((|u.2.1 - H f r u| ≤ 2^105 ∧ 2^105 < v.2.1 - H f r v ∧
      ∃ n : ℤ, H f r v * 2^323 = 4 * (n : ℚ) + 1) ∨
     (|v.2.1 - H f r v| ≤ 2^105 ∧ u.2.1 - H f r u < -(2^105) ∧
      ∃ n : ℤ, -H f r u * 2^323 = 4 * (n : ℚ) + 1)) := by
  obtain ⟨gu, ru⟩ := halfSplitEndpoint step hu bu
  obtain ⟨gv, rv⟩ := halfSplitEndpoint step hv bv
  rw [ru, rv] at drop
  have pre := lt_of_not_ge fun h => (not_lt_of_ge (RN_monotone 428 (by decide) h)) drop
  have sep := crossRoundGap gu gv
  rw [show (1 : ℚ)/2^323 = (1/2^322)/2 by decide +kernel] at sep
  obtain ⟨tie, mixed⟩ := crossRoundSplit (by decide +kernel) ordH sep pre
  refine ⟨tie, ?_, ?_⟩
  · rintro ⟨lo, hi⟩
    rw [← tie] at drop
    split_ifs at drop <;>
      simp only [crossRoundBinade lo hi, crossRoundStable hi, lt_self_iff_false] at drop
  have inc : u.2.1 - H Paper.localFlux r u < v.2.1 - H Paper.localFlux r v := by
    rw [tie]
    exact sub_lt_sub_right lt _
  by_cases small : |u.2.1 - H Paper.localFlux r u| ≤ 2^105
  · have large := mixed.mp small
    rw [if_neg large, if_pos small, tie] at pre
    refine .inl ⟨small, ?_, halfSplitResidue gv pre⟩
    exact lt_of_not_ge fun h => large (abs_le.mpr ⟨(abs_le.mp small).1.trans inc.le, h⟩)
  · have other := not_not.mp (mt mixed.mpr small)
    rw [if_pos other, if_neg small, ← tie] at pre
    refine .inr ⟨other, ?_, halfSplitResidue ?_ ?_⟩
    · exact lt_of_not_ge fun h => small (abs_le.mpr ⟨h, inc.le.trans (abs_le.mp other).2⟩)
    · obtain ⟨m, hm⟩ := gu
      exact ⟨-m, by rw [neg_mul, hm, Int.cast_neg]⟩
    · rw [crossRoundGrid, neg_div, nearestEvenInt_neg, Int.cast_neg, neg_mul]
      exact neg_lt_neg pre

end NumSpec.Edge
