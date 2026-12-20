namespace NumSpec.Edge

-- The small field saves almost one full box radius across the two jumps.
private theorem nineNextDiff {a b d M h : ℚ} (ha : |a| ≤ M) (hb : |b| ≤ M) (hd : |d| ≤ M)
    (tiny : h ≤ M/1000) (small : |a| < h ∨ |b| < h ∨ |d| < h) :
    |center214Delta a b d| ≤ 1751/1000 * M^2 := by
  have pos := (abs_nonneg b).trans hb
  have jumps : |b-a| + |b-d| ≤ 3001/1000 * M := by
    have left := abs_sub b a
    have right := abs_sub b d
    rcases small with s | s | s
    · linarith only [left, right, s, tiny, hb, hd]
    · linarith only [left, right, s, tiny, ha, hd, pos]
    · linarith only [left, right, s, tiny, ha, hb]
  have term {y : ℚ} (hy : |y| ≤ M) : |threeG b y| ≤ M * |b-y| := by
    rw [threeG, abs_mul, abs_of_nonneg ((abs_nonneg b).trans (le_max_left _ _))]
    exact mul_le_mul_of_nonneg_right (max_le hb hy) (abs_nonneg _)
  have total : |threeG b a + threeG b d| ≤ M * (3001/1000 * M) := by
    apply (abs_add_le _ _).trans
    apply (add_le_add (term ha) (term hd)).trans
    rw [← mul_add]
    exact mul_le_mul_of_nonneg_left jumps pos
  have square {y : ℚ} (hy : |y| ≤ M) : y^2 ≤ M^2 := by
    simpa only [sq_abs] using pow_le_pow_left₀ (abs_nonneg y) hy 2
  rw [center214Delta, local_eval, local_eval, g_flip a]
  obtain ⟨lower, upper⟩ := abs_le.mp total
  apply abs_le.mpr
  constructor
  · linarith only [lower, square ha, sq_nonneg d, sq_nonneg M]
  · linarith only [upper, square hd, sq_nonneg a, sq_nonneg M]

-- The correction fits the 323-bit grid. Only a large final subtraction can change.
private theorem nineNextHigh {r : ℚ} {u : Triple ℚ}
    (step : r = 9/2^109) (hu : CompactDyadicStates u) (box : inBox r (801/2000) u)
    (small : |u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4)
    (ne : HRounded 427 Paper.localFlux r u ≠ H Paper.localFlux r u) :
    2^104 < |H Paper.localFlux r u| := by
  obtain ⟨M, pos, scale, tiny, cap⟩ :
      ∃ M : ℚ, 0 < r ∧ r*M = 801/2000 ∧ 5/4 ≤ M/1000 ∧
        r * (1751/1000 * M^2) < 2^104 := by
    rw [step]
    exact ⟨(801/2000)/(9/2^109), by decide +kernel⟩
  have fit {x : ℚ} (hx : r*|x| ≤ 801/2000) : |x| ≤ M :=
    le_of_mul_le_mul_left (hx.trans_eq scale.symm) pos
  have bound := nineNextDiff (fit box.1) (fit box.2.1) (fit box.2.2) tiny small
  have size : |r * center214Delta u.1 u.2.1 u.2.2| < 2^104 := by
    rw [abs_mul, abs_of_pos pos]
    exact (mul_le_mul_of_nonneg_left bound pos.le).trans_lt cap
  have lo : 4/2^109 ≤ r := by
    rw [step]
    decide +kernel
  obtain ⟨diff, update⟩ := wideArith427Update hu lo (guard_widen box (by decide +kernel))
  have rate : DyadicBound 109 0 r := by
    rw [step]
    exact ⟨by decide +kernel, 9, by decide +kernel⟩
  have grid := rate.mul diff
  have correction := arith427Fixed (k := 323) (b := 104) (by decide) (by decide) size.le grid.2
  by_contra! short
  apply ne
  unfold center214Delta at correction
  rw [update, correction]
  have center := (dyadic_state_bounds hu).2.1
  have out := (center.widen (by decide : 106 ≤ 323) (by decide : 107 ≤ 213)).sub grid
  exact arith427Fixed (k := 323) (b := 104) (by decide) (by decide) short out.2

-- The secant estimate uses the larger radius at 13/32.
private theorem nineNextGap {r : ℚ} {u v : Triple ℚ}
    (step : r = 9/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r (13/32) u) (bv : inBox r (13/32) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (changed : ((|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) ∧
       2^104 < |H Paper.localFlux r u|) ∨
      ((|v.1| < 5/4 ∨ |v.2.1| < 5/4 ∨ |v.2.2| < 5/4) ∧
       2^104 < |H Paper.localFlux r v|)) :
    1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
  obtain ⟨S, hr, lower, scale, tiny, low, cap⟩ :
      ∃ S : ℚ, 0 < r ∧ 3/2^109 ≤ r ∧ r*S = 13/32 ∧ 5/4 ≤ S/100 ∧
        19/32*S < 2^104 ∧ 49/10*S < 2/r - 1/11 := by
    rw [step]
    exact ⟨13*2^106/36, by decide +kernel⟩
  have bounds {w : Triple ℚ} (hw : CompactDyadicStates w) (box : inBox r (13/32) w) :
      MarginState w.2.1 ∧ |w.1| ≤ S ∧ |w.2.1| ≤ S ∧ |w.2.2| ≤ S := by
    have fit {x : ℚ} (h : r*|x| ≤ 13/32) : |x| ≤ S :=
      le_of_mul_le_mul_left (h.trans_eq scale.symm) hr
    have mem : w.2.1 ∈ [w.1, w.2.1, w.2.2] := by simp
    exact ⟨⟨(hw.1 _ mem).1, (hw.1 _ mem).2, hw.2 _ mem⟩,
      fit box.1, fit box.2.1, fit box.2.2⟩
  obtain ⟨su, au, cu, du⟩ := bounds hu bu
  obtain ⟨sv, av, cv, dv⟩ := bounds hv bv
  have gap := (margin_spacing su sv lt).1
  have bound {a e d : ℚ} := eleven427_sum (a := a) (e := e) (d := d) hr scale tiny low cap lt cu cv
  rcases changed with h | h
  · apply (sec427_center hr lower lt gap (bound (.inl rfl) au cu du h)).trans
    exact sub_le_sub (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl) le_rfl
  · apply (sec427_center hr lower lt gap (bound (.inr rfl) av cv dv h)).trans
    exact sub_le_sub le_rfl (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl)

private theorem nineNextDrop {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (hi : c ≤ 801/2000) (step : r = 9/2^109) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_contra bad
  have lo : 4/2^109 ≤ r := by
    rw [step]
    decide +kernel
  have wide := hi.trans (by decide +kernel : (801/2000 : ℚ) ≤ 13/32)
  have left := guard_widen bu wide
  have right := guard_widen bv wide
  have near : |H Paper.localFlux r v - H Paper.localFlux r u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_427_wide_error hr hu lo left)
      (compactDyadic_427_wide_error hr hv lo right) bad).trans (by decide +kernel)
  have changed {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox r c z)
      (ne : HRounded 427 Paper.localFlux r z ≠ H Paper.localFlux r z) :
      (|z.1| < 5/4 ∨ |z.2.1| < 5/4 ∨ |z.2.2| < 5/4) ∧ 2^104 < |H Paper.localFlux r z| := by
    have small := (compactDyadic_427_wide_localize hr hz lo (guard_widen box wide) ne).2
    exact ⟨small, nineNextHigh step hz (guard_widen box hi) small ne⟩
  apply ((abs_le.mp near).2.trans_lt (by decide +kernel : (1/2^299 : ℚ) < 1/2^219)).not_ge
  apply nineNextGap step hu hv left right ord lt
  by_cases eu : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
  · by_cases ev : HRounded 427 Paper.localFlux r v = H Paper.localFlux r v
    · exact (bad (by rw [eu, ev])).elim
    · exact .inr (changed hv bv ev)
  · exact .inl (changed hu bu eu)

/-- At step nine the rounded verdict agrees through the closed guard. -/
theorem compactDyadic_next_nine_verdict {c : ℚ} (hi : c ≤ 801/2000) {w : Witness}
    (hw : CompactDyadicWitness w) (step : w.lam = 9/2^109) :
    checkRounded 427 ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w := by
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  exact nineNextDrop hw.1 hw.2.1 hw.2.2 hi step bu bv ord lt

end NumSpec.Edge
