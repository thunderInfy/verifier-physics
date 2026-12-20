namespace NumSpec.Edge

private theorem fiveVerdictBox {r S : ℚ} {u : Triple ℚ} (pos : 0 < r)
    (radius : S = (21/50)/r) (box : inBox r (21/50) u) :
    |u.1| ≤ S ∧ |u.2.1| ≤ S ∧ |u.2.2| ≤ S := by
  have bound {x : ℚ} (h : r*|x| ≤ 21/50) : |x| ≤ S := by
    rw [radius, le_div_iff₀ pos, mul_comm]
    exact h
  exact ⟨bound box.1, bound box.2.1, bound box.2.2⟩

private theorem fiveVerdictSmall {r : ℚ} {u : Triple ℚ} (step : r = 5/2^109)
    (box : inBox r (21/50) u) (tiny : |u.1| < 5/4 ∨ |u.2.2| < 5/4) :
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| < 2^105 := by
  subst r
  obtain ⟨ha, hb, hd⟩ := fiveVerdictBox (by decide +kernel) rfl box
  have bound := highArithSmall (by decide +kernel) ha hb hd
    (tiny.imp (fun h => h.trans (by decide +kernel)) (fun h => h.trans (by decide +kernel)))
  rw [abs_mul]
  exact (mul_le_mul_of_nonneg_left bound (abs_nonneg _)).trans_lt (by decide +kernel)

private theorem fiveVerdictStep {r : ℚ} (step : r = 5/2^109) : CompactDyadicStep r := by
  subst r
  exact ⟨by decide +kernel, by decide +kernel, 109, by decide +kernel⟩

theorem compactDyadic_five_arithmetic {r : ℚ} {u : Triple ℚ}
    (step : r = 5/2^109) (hu : CompactDyadicStates u) (box : inBox r (21/50) u) :
    HRounded 428 Paper.localFlux r u = RN 428 (H Paper.localFlux r u) := by
  let D := eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux
  have grid := dyadic_step_bound (fiveVerdictStep step)
  have prod : RN 428 (r*D) = r*D := by
    by_cases tiny : |u.1| < 5/4 ∨ |u.2.2| < 5/4
    · exact penultimateArithFixed (by decide) (by decide) (fiveVerdictSmall step box tiny).le
        (grid.mul (penultimateArithDiff hu).2.2).2
    push Not at tiny
    have a := penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 tiny.1
    have d := penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 tiny.2
    have coarse := grid.mul (highArithCoarse a (dyadic_state_bounds hu).2.1 d)
    have ge : 4/2^109 ≤ r := by rw [step]; decide +kernel
    have sizes := highArithGuard ge (guard_widen box (by decide +kernel))
    exact penultimateArithFixed (by decide) (by decide) sizes.1 coarse.2
  obtain ⟨right, left, diff⟩ := compactDyadic_penultimate_faces hu
  unfold D at prod
  simp only [HRounded, H, right, left, diff, prod]

private theorem fiveVerdictChanged {r : ℚ} {u : Triple ℚ} (step : r = 5/2^109)
    (hu : CompactDyadicStates u) (box : inBox r (21/50) u)
    (change : RN 428 (H Paper.localFlux r u) ≠ H Paper.localFlux r u) :
    2^105 < |H Paper.localFlux r u| ∧ (|u.1| < 5/4 ∨ |u.2.2| < 5/4) := by
  rw [← compactDyadic_five_arithmetic step hu box] at change
  have lo : 2/2^109 < r := by rw [step]; decide +kernel
  obtain ⟨_, small, big⟩ := compactDyadic_penultimate_arithmetic (fiveVerdictStep step) hu lo
    (guard_widen box (by decide +kernel)) change
  exact ⟨big.resolve_left (fiveVerdictSmall step box small).not_gt, small⟩

private theorem fiveVerdictThreshold {x y : ℚ} (large : 2^105 < x)
    (tie : RN 428 x = RN 428 y) : 49*2^106/100 < y := by
  have mono := RN_monotone 428 (by decide)
  by_contra! low
  have h := (mono large.le).trans (tie.le.trans (mono low))
  exact (by decide +kernel : RN 428 (49*2^106/100) < RN 428 (2^105)).not_ge h

private theorem fiveVerdictLower {r S a b d T : ℚ} (pos : 0 < r) (small : r*S ≤ 1/2)
    (corner : 2 + r*S^2 < T) (ha : |a| ≤ S) (hb : |b| ≤ S) (hd : |d| ≤ S)
    (high : T < H Paper.localFlux r (a,b,d)) : 2 < b := by
  have top := high.trans_le (highGeom_outer pos (abs_le.mp ha).2 (abs_le.mp hd).2)
  have nonneg := (abs_nonneg b).trans hb
  simp only [H, local_formula, speed, abs_of_nonneg nonneg, max_eq_left hb,
    max_eq_right hb] at top
  by_contra! low
  have slope : 0 ≤ 1-r*S := by linarith only [small]
  linarith only [top, corner, mul_le_mul_of_nonneg_right low slope, mul_nonneg pos.le nonneg]

-- If both neighbors were at most two, the upper corner would fall below the threshold.
private theorem fiveVerdictNeighbors {r S a b d T : ℚ} (pos : 0 < r) (small : r*S ≤ 1/2)
    (corner : S*(1-r*S)+2*r*S < T) (hb : b ≤ S) (center : 2 < b)
    (large : T < H Paper.localFlux r (a,b,d)) (tiny : |a| < 5/4 ∨ |d| < 5/4) :
    -2 ≤ a ∧ -2 ≤ d := by
  have far : 2 < a ∨ 2 < d := by
    by_contra! low
    have top := large.trans_le (highGeom_outer pos low.1 low.2)
    have nonneg : 0 ≤ b := le_trans (by decide) center.le
    simp only [H, local_formula, speed, abs_of_nonneg nonneg,
      abs_of_pos (by decide : (0 : ℚ) < 2), max_eq_left center.le, max_eq_right center.le] at top
    have slope : 0 ≤ 1-r*(S+b)+2*r := by
      linarith only [small, mul_le_mul_of_nonneg_left hb pos.le, pos]
    linarith only [top, corner, mul_nonneg slope (sub_nonneg.mpr hb)]
  rcases tiny with h | h
  · rcases abs_lt.mp h with ⟨lo, hi⟩
    rcases far with big | big <;> constructor <;> linarith only [lo, hi, big]
  · rcases abs_lt.mp h with ⟨lo, hi⟩
    rcases far with big | big <;> constructor <;> linarith only [lo, hi, big]

private theorem fiveVerdictCenter {r S a d s t : ℚ} (pos : 0 < r) (slope : r*(4*S+4) ≤ 2)
    (hs : 0 ≤ s) (st : s ≤ t) (ht : t ≤ S) (ha : |a| ≤ S) (hd : |d| ≤ S)
    (lower : -2 ≤ a ∧ -2 ≤ d) :
    H Paper.localFlux r (a,s,d) ≤ H Paper.localFlux r (a,t,d) := by
  have first := highGeom_secant hs st ht ha lower.1 (by decide)
  have last := highGeom_secant hs st ht hd lower.2 (by decide)
  have diff : 2 * (imbalance Paper.localFlux (a,t,d) - imbalance Paper.localFlux (a,s,d))
      ≤ (4*S+4)*(t-s) := by
    rw [center_increment]
    linarith only [first, last]
  unfold imbalance at diff
  simp only [H]
  linarith only [mul_le_mul_of_nonneg_left diff pos.le,
    mul_le_mul_of_nonneg_right slope (sub_nonneg.mpr st)]

private theorem fiveVerdictPositive {r S : ℚ} {u v : Triple ℚ}
    (step : r = 5/2^109) (radius : S = (21/50)/r)
    (hu : |u.1| ≤ S ∧ |u.2.1| ≤ S ∧ |u.2.2| ≤ S)
    (hv : |v.1| ≤ S ∧ |v.2.1| ≤ S ∧ |v.2.2| ≤ S)
    (ord : ordered u v)
    (tie : RN 428 (H Paper.localFlux r u) = RN 428 (H Paper.localFlux r v))
    (exceptional : (2^105 < H Paper.localFlux r u ∧ (|u.1| < 5/4 ∨ |u.2.2| < 5/4)) ∨
                   (2^105 < H Paper.localFlux r v ∧ (|v.1| < 5/4 ∨ |v.2.2| < 5/4))) :
    H Paper.localFlux r u ≤ H Paper.localFlux r v := by
  have pos : 0 < r := by rw [step]; decide +kernel
  have small : r*S ≤ 1/2 := by rw [radius, step]; decide +kernel
  have top : 2 + r*S^2 < 49*2^106/100 := by rw [radius, step]; decide +kernel
  have corner : S*(1-r*S)+2*r*S < 2^105 := by rw [radius, step]; decide +kernel
  have slope : r*(4*S+4) ≤ 2 := by rw [radius, step]; decide +kernel
  have high : 49*2^106/100 < H Paper.localFlux r u := by
    rcases exceptional with h | h
    · exact (by decide +kernel : (49 : ℚ)*2^106/100 < 2^105).trans h.1
    · exact fiveVerdictThreshold h.1 tie.symm
  have lower := fiveVerdictLower pos small top hu.1 hu.2.1 hu.2.2 high
  have move {a d : ℚ} := fiveVerdictCenter (a := a) (d := d) pos slope
    (le_trans (by decide : (0 : ℚ) ≤ 2) lower.le) ord.2.1 (abs_le.mp hv.2.1).2
  -- Keep the exceptional neighbors fixed during the center comparison.
  rcases exceptional with ⟨large, tiny⟩ | ⟨large, tiny⟩
  · have sides := fiveVerdictNeighbors pos small corner (abs_le.mp hu.2.1).2 lower large tiny
    exact (move hu.1 hu.2.2 sides).trans (highGeom_outer pos ord.1 ord.2.2)
  · have sides := fiveVerdictNeighbors pos small corner (abs_le.mp hv.2.1).2
      (lower.trans_le ord.2.1) large tiny
    exact (highGeom_outer pos ord.1 ord.2.2).trans (move hv.1 hv.2.2 sides)

private theorem fiveVerdictOrder {r : ℚ} {u v : Triple ℚ} (step : r = 5/2^109)
    (bu : inBox r (21/50) u) (bv : inBox r (21/50) v) (ord : ordered u v)
    (tie : RN 428 (H Paper.localFlux r u) = RN 428 (H Paper.localFlux r v))
    (exceptional : (2^105 < |H Paper.localFlux r u| ∧ (|u.1| < 5/4 ∨ |u.2.2| < 5/4)) ∨
                   (2^105 < |H Paper.localFlux r v| ∧ (|v.1| < 5/4 ∨ |v.2.2| < 5/4))) :
    H Paper.localFlux r u ≤ H Paper.localFlux r v := by
  have pos : 0 < r := by rw [step]; decide +kernel
  have hu := fiveVerdictBox pos rfl bu
  have hv := fiveVerdictBox pos rfl bv
  have positive := fiveVerdictPositive step rfl hu hv ord tie
  have negative (h : (2^105 < -H Paper.localFlux r v ∧ (|v.1| < 5/4 ∨ |v.2.2| < 5/4)) ∨
                     (2^105 < -H Paper.localFlux r u ∧ (|u.1| < 5/4 ∨ |u.2.2| < 5/4))) :
      H Paper.localFlux r u ≤ H Paper.localFlux r v := by
    rw [← neg_le_neg_iff, ← highGeom_reflect, ← highGeom_reflect]
    apply fiveVerdictPositive step rfl
    · simp only [abs_neg]
      exact ⟨hv.2.2, hv.2.1, hv.1⟩
    · simp only [abs_neg]
      exact ⟨hu.2.2, hu.2.1, hu.1⟩
    · exact ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩
    · simp only [highGeom_reflect, (RN_roundLaw 428 (by decide)).1, tie]
    · simp only [highGeom_reflect, abs_neg]
      exact h.imp (fun p => ⟨p.1, p.2.symm⟩) (fun p => ⟨p.1, p.2.symm⟩)
  rcases exceptional with ⟨large, tiny⟩ | ⟨large, tiny⟩
  · rcases lt_abs.mp large with h | h
    · exact positive (.inl ⟨h, tiny⟩)
    · exact negative (.inr ⟨h, tiny⟩)
  · rcases lt_abs.mp large with h | h
    · exact positive (.inr ⟨h, tiny⟩)
    · exact negative (.inl ⟨h, tiny⟩)

private theorem fiveVerdictDrop {r : ℚ} {u v : Triple ℚ} (step : r = 5/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (21/50) u) (bv : inBox r (21/50) v) (ord : ordered u v) :
    HRounded 428 Paper.localFlux r v < HRounded 428 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  rw [compactDyadic_five_arithmetic step hu bu, compactDyadic_five_arithmetic step hv bv]
  have mono := RN_monotone 428 (by decide)
  constructor
  · exact fun drop => lt_of_not_ge fun h => drop.not_ge (mono h)
  intro drop
  apply lt_of_not_ge
  intro miss
  have tie := le_antisymm miss (mono drop.le)
  apply drop.not_ge
  apply fiveVerdictOrder step bu bv ord tie
  by_cases fixed : RN 428 (H Paper.localFlux r u) = H Paper.localFlux r u
  · exact .inr (fiveVerdictChanged step hv bv fun same =>
      drop.ne (same.symm.trans (tie.symm.trans fixed)))
  · exact .inl (fiveVerdictChanged step hu bu fixed)

theorem compactDyadic_five_verdict {c : ℚ} (hi : c ≤ 21/50)
    {w : Witness} (hw : CompactDyadicWitness w) (step : w.lam = 5/2^109) :
    checkRounded 428 ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w := by
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun _ => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  exact fiveVerdictDrop step hw.2.1 hw.2.2 (guard_widen bu hi) (guard_widen bv hi) ord

end NumSpec.Edge
