namespace NumSpec.Edge

private def stateMissS : ℚ := (10^32-1)/2
private def stateMissT : ℚ := 10^32/2
private def stateMissDs : ℚ := stateMissS * (stateMissS + stateMissS)
private def stateMissDt : ℚ := stateMissT * (stateMissT + stateMissS)
private def stateMissR : ℚ := 2/(3*10^32-2)

private theorem stateMissFields :
    MarginState (-stateMissS) ∧ MarginState stateMissS ∧ MarginState stateMissT := by
  exact ⟨⟨by decide +kernel, by decide +kernel, 1, by decide +kernel⟩,
    ⟨by decide +kernel, by decide +kernel, 1, by decide +kernel⟩,
    ⟨by decide +kernel, by decide +kernel, 0, by decide +kernel⟩⟩

-- In the first two cases it is the rounded difference that recovers the exact value.
private theorem stateMissDiff {p : ℕ} (hp : 214 ≤ p) :
    center214D p (-stateMissS) stateMissS (-stateMissS) = stateMissDs ∧
    center214D p (-stateMissS) stateMissT (-stateMissS) = stateMissDt := by
  rcases hp.eq_or_lt with rfl | hp
  · decide +kernel
  rcases (show 215 ≤ p by omega).eq_or_lt with rfl | hp
  · decide +kernel
  have fixed (z : ℚ) (n : ℤ) (k : ℕ) (eq : z = (n : ℚ)/2^k)
      (bits : n.natAbs < 2^216) : RN p z = z := by
    rw [eq]
    exact RN_fixed_scaled_int (by omega) n k
      (bits.trans_le (Nat.pow_le_pow_right (by decide) (by omega)))
  have face {x y : ℚ} (hx : MarginState x) (hy : MarginState y)
      (ux : |x| ≤ stateMissT) (uy : |y| ≤ stateMissT)
      (lx : 9*stateMissT/10 ≤ |x|) (ly : 9*stateMissT/10 ≤ |y|) :
      evalRounded p x y Paper.localFlux = RN p (eval x y Paper.localFlux) := by
    change RN p (verdictFluxPre p x y) = _
    rw [flux214_exact (by omega) hx hy ux uy lx ly]
  obtain ⟨ha, hs, ht⟩ := stateMissFields
  let N : ℤ := 10^32
  constructor
  · unfold center214D
    rw [face hs ha (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
      face ha hs (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
      fixed (eval stateMissS (-stateMissS) Paper.localFlux) (3*(N-1)^2) 3
        (by decide +kernel) (by decide +kernel),
      fixed (eval (-stateMissS) stateMissS Paper.localFlux) (-((N-1)^2)) 3
        (by decide +kernel) (by decide +kernel)]
    rw [show eval stateMissS (-stateMissS) Paper.localFlux -
        eval (-stateMissS) stateMissS Paper.localFlux = stateMissDs by decide +kernel]
    exact fixed _ ((N-1)^2) 1 (by decide +kernel) (by decide +kernel)
  · unfold center214D
    rw [face ht ha (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
      face ha ht (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
      fixed (eval stateMissT (-stateMissS) Paper.localFlux) (6*N^2-4*N+1) 4
        (by decide +kernel) (by decide +kernel),
      fixed (eval (-stateMissS) stateMissT Paper.localFlux) (1-2*N^2) 4
        (by decide +kernel) (by decide +kernel)]
    rw [show eval stateMissT (-stateMissS) Paper.localFlux -
        eval (-stateMissS) stateMissT Paper.localFlux = stateMissDt by decide +kernel]
    exact fixed _ (N*(2*N-1)) 2 (by decide +kernel) (by decide +kernel)

private theorem stateMissCell {p : ℕ} {q z : ℚ} (i : ℤ)
    (hq : q = 2^(105 - (p : ℤ))) (lo : 2^104 < z) (hi : z < 2^105)
    (left : (i : ℚ)*q - q/2 < z) (right : z < (i : ℚ)*q + q/2) :
    RN p z = (i : ℚ)*q := by
  have pos : 0 < z := lt_trans (by positivity) lo
  have step : 0 < q := hq.symm ▸ zpow_pos (by decide : (0 : ℚ) < 2) _
  have e := binaryExponent_eq z pos.ne' 104
    (by rw [abs_of_pos pos]; exact lo.le) (by rw [abs_of_pos pos]; exact hi)
  have index : nearestEvenInt (z / q) = i := by
    apply nearestEvenInt_eq
    left
    rw [abs_lt, lt_sub_iff_add_lt, sub_lt_iff_lt_add, lt_div_iff₀ step, div_lt_iff₀ step]
    constructor <;> linarith only [left, right]
  rw [RN, if_neg pos.ne', e]
  change (nearestEvenInt (z / 2^(105 - (p : ℤ))) : ℚ) * 2^(105 - (p : ℤ)) = _
  rw [← hq, index]

private theorem stateMissShift {p : ℕ} (hp : 214 ≤ p) :
    ∃ j : ℤ, (j : ℚ) * 2^(105 - (p : ℤ)) = 1/2 := by
  refine ⟨2^(p-106), ?_⟩
  rw [Int.cast_pow, Int.cast_ofNat, ← zpow_natCast, ← zpow_add₀ (by decide : (2 : ℚ) ≠ 0),
    show ((p-106 : ℕ) : ℤ) + (105 - (p : ℤ)) = -1 by omega]
  norm_num

-- Choose the cell immediately to the right when the switch lands on a midpoint.
private theorem stateMissStep {p : ℕ} (hp : 214 ≤ p) (c : ℚ)
    (hc : (10:ℚ)^32/(3*10^32-2) < c) :
    ∃ r : ℚ, stateMissR < r ∧ r * stateMissT < c ∧
      RN p (r * stateMissDt) = RN p (r * stateMissDs) + 1/2 := by
  let q : ℚ := 2^(105 - (p : ℤ))
  have pos : 0 < q := zpow_pos (by decide : (0 : ℚ) < 2) _
  have small : q ≤ 1 := zpow_le_one_of_nonpos₀ (by decide) (by omega)
  let x := stateMissR * stateMissDs
  let y := stateMissR * stateMissDt
  have gap : y = x + 1/2 := by decide +kernel
  have lo : (2 : ℚ)^104 < x := by decide +kernel
  have hi : y + 1 < (2 : ℚ)^105 := by decide +kernel
  let i : ℤ := ⌊x/q + 1/2⌋
  obtain ⟨j, hj⟩ := stateMissShift hp
  have shift : ((i+j : ℤ) : ℚ)*q = i*q + 1/2 := by
    rw [Int.cast_add, add_mul, show (j : ℚ)*q = 1/2 from hj]
  have left : (i : ℚ)*q - q/2 ≤ x := by
    have h : (i : ℚ) ≤ x/q + 1/2 := Int.floor_le _
    rw [← sub_le_iff_le_add, le_div_iff₀ pos] at h
    linarith only [h]
  let B := (i : ℚ)*q + q/2
  have right : x < B := by
    have h : x/q + 1/2 < (i : ℚ) + 1 := Int.lt_floor_add_one _
    rw [← lt_sub_iff_add_lt, div_lt_iff₀ pos] at h
    unfold B
    linarith only [h]
  have ds : 0 < stateMissDs := by decide +kernel
  have dt : 0 < stateMissDt := by decide +kernel
  have t : 0 < stateMissT := by decide +kernel
  have start : stateMissR < min (c/stateMissT) (min (B/stateMissDs) ((B+1/2)/stateMissDt)) := by
    rw [lt_min_iff, lt_min_iff, lt_div_iff₀ t, lt_div_iff₀ ds, lt_div_iff₀ dt]
    exact ⟨lt_of_eq_of_lt (by decide +kernel) hc, right,
      gap.trans_lt (add_lt_add_left right _)⟩
  obtain ⟨r, hr, finish⟩ := exists_between start
  rw [lt_min_iff, lt_min_iff, lt_div_iff₀ t, lt_div_iff₀ ds, lt_div_iff₀ dt] at finish
  obtain ⟨box, rs, rt⟩ := finish
  have xs : x < r * stateMissDs := mul_lt_mul_of_pos_right hr ds
  have yt : y < r * stateMissDt := mul_lt_mul_of_pos_right hr dt
  have top : B + 1/2 < (2 : ℚ)^105 := by
    unfold B
    linarith only [left, small, gap, hi]
  refine ⟨r, hr, box, ?_⟩
  have first := stateMissCell (p := p) (q := q) i rfl (lo.trans xs)
    (rs.trans (by linarith only [top])) (left.trans_lt xs) rs
  have second := stateMissCell (p := p) (q := q) (i+j) rfl
    (lt_trans (by linarith only [lo, gap]) yt) (rt.trans top)
    (by rw [shift]; linarith only [left, gap, yt]) (by rw [shift]; unfold B at rt; linarith only [rt])
  rw [first, second, shift]

/-- With unrestricted rational steps a strict reversal can round to equality. -/
theorem compactDyadic_missed_drop {p : ℕ} (hp : 214 ≤ p) (c : ℚ)
    (hc : (10:ℚ)^32/(3*10^32-2) < c) :
    ∃ w : Witness, CompactDyadicStates w.u ∧ CompactDyadicStates w.v ∧
      check ⟨Paper.localFlux,c⟩ w = true ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = false ∧
      HRounded p Paper.localFlux w.lam w.u = HRounded p Paper.localFlux w.lam w.v := by
  obtain ⟨r, hr, guard, products⟩ := stateMissStep hp c hc
  let u := (-stateMissS, stateMissS, -stateMissS)
  let v := (-stateMissS, stateMissT, -stateMissS)
  have pos : 0 < r := lt_trans (by decide +kernel) hr
  have gap : stateMissT - stateMissS = 1/2 := by decide +kernel
  have drop : H Paper.localFlux r v < H Paper.localFlux r u := by
    have inc := mul_lt_mul_of_pos_right hr (show 0 < stateMissDt - stateMissDs by decide +kernel)
    rw [show stateMissR * (stateMissDt - stateMissDs) = 1/2 by decide +kernel] at inc
    change stateMissT - r * (eval stateMissT (-stateMissS) Paper.localFlux -
      eval (-stateMissS) stateMissT Paper.localFlux) <
      stateMissS - r * (eval stateMissS (-stateMissS) Paper.localFlux -
      eval (-stateMissS) stateMissS Paper.localFlux)
    rw [show eval stateMissT (-stateMissS) Paper.localFlux -
        eval (-stateMissS) stateMissT Paper.localFlux = stateMissDt by decide +kernel,
      show eval stateMissS (-stateMissS) Paper.localFlux -
        eval (-stateMissS) stateMissS Paper.localFlux = stateMissDs by decide +kernel]
    linarith only [inc, gap]
  have tie : HRounded p Paper.localFlux r u = HRounded p Paper.localFlux r v := by
    change RN p (stateMissS - RN p (r * center214D p (-stateMissS) stateMissS (-stateMissS))) =
      RN p (stateMissT - RN p (r * center214D p (-stateMissS) stateMissT (-stateMissS)))
    rw [(stateMissDiff hp).1, (stateMissDiff hp).2, products]
    congr 1
    linarith only [gap]
  obtain ⟨ha, hs, ht⟩ := stateMissFields
  have compact {b : ℚ} (hb : MarginState b) :
      CompactDyadicStates (-stateMissS, b, -stateMissS) := by
    simp only [CompactDyadicStates, CompactStates, List.forall_mem_cons, List.not_mem_nil,
      false_implies, implies_true, and_true]
    exact ⟨⟨⟨ha.1, ha.2.1⟩, ⟨hb.1, hb.2.1⟩, ha.1, ha.2.1⟩, ha.2.2, hb.2.2, ha.2.2⟩
  refine ⟨⟨r, u, v⟩, compact hs, compact ht, ?_, ?_, tie⟩
  · have box {z : ℚ} (hz : |z| ≤ stateMissT) : r * |z| ≤ c :=
      (mul_le_mul_of_nonneg_left hz pos.le).trans guard.le
    have a := box (z := -stateMissS) (by decide +kernel)
    rw [check, decide_eq_true_eq]
    exact ⟨pos, ⟨a, box (z := stateMissS) (by decide +kernel), a⟩,
      ⟨a, box (z := stateMissT) (by decide +kernel), a⟩,
      show ordered u v by decide +kernel, drop⟩
  · rw [checkRounded, decide_eq_false_iff_not]
    exact fun hit => hit.2.2.2.2.ne tie.symm

/-- No single positive precision preserves every verdict above this bound. -/
theorem compactDyadic_states_disagree {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (hc : (10:ℚ)^32/(3*10^32-2) < c) :
    ∃ w : Witness, CompactDyadicStates w.u ∧ CompactDyadicStates w.v ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w := by
  by_cases high : 214 ≤ p
  · obtain ⟨w, hu, hv, hit, miss, _⟩ := compactDyadic_missed_drop high c hc
    exact ⟨w, hu, hv, by rw [hit, miss]; decide⟩
  have cap : p ≤ 213 := by omega
  have data := (outerPoint_data hp cap).1
  have lo : 1/4 ≤ c := le_trans (by decide +kernel) hc.le
  obtain ⟨miss, hit⟩ := outerPoint_verdict hp cap c lo
  exact ⟨outerPoint p, data.2.1, data.2.2, by rw [hit, miss]; decide⟩

end NumSpec.Edge
