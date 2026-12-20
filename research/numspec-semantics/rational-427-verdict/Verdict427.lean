namespace NumSpec.Edge

/-- Through 21/50, a rounded refutation at 428 bits is an exact refutation. -/
theorem compactDyadic_428_sound {c : ℚ} (hi : c ≤ 21/50) {w : Witness}
    (hw : CompactDyadicWitness w) (hit : checkRounded 428 ⟨Paper.localFlux,c⟩ w = true) :
    check ⟨Paper.localFlux,c⟩ w = true := by
  by_contra reject
  obtain ⟨step, pos, bu, bv, ord, lt, changed, _⟩ :=
    compactDyadic_three_localization hi hw (fun eq => reject (eq.symm.trans hit))
  simp only [checkRounded, check, decide_eq_true_iff] at hit reject
  have rise : H Paper.localFlux w.lam w.u ≤ H Paper.localFlux w.lam w.v :=
    le_of_not_gt fun drop => reject ⟨pos, bu, bv, ord, drop⟩
  have left := guard_widen bu hi
  have right := guard_widen bv hi
  obtain ⟨tie, mixed, outside⟩ :=
    compactDyadic_cross_round step hw.2.1 hw.2.2 left right rise hit.2.2.2.2
  exact outside (compactDyadic_cross_geometry step left right ord lt
    (changed.imp (fun h => h.2) (fun h => h.2)) tie mixed)

theorem compactDyadic_428_disagreement {c : ℚ} (hi : c ≤ 21/50) {w : Witness}
    (hw : CompactDyadicWitness w)
    (bad : checkRounded 428 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    check ⟨Paper.localFlux,c⟩ w = true ∧ checkRounded 428 ⟨Paper.localFlux,c⟩ w = false := by
  have miss := Bool.eq_false_iff.mpr fun hit =>
    bad (hit.trans (compactDyadic_428_sound hi hw hit).symm)
  refine ⟨?_, miss⟩
  by_contra reject
  exact bad (miss.trans (Bool.eq_false_iff.mpr reject).symm)

/-- The same step-three witness misses an exact drop at every guard from the first failure. -/
theorem First428.missed {n : ℕ} (h : First428 n) :
    ∃ w : Witness, CompactDyadicWitness w ∧ w.lam = first428Step ∧
      ∀ c : ℚ, first428Step * n ≤ c →
        check ⟨Paper.localFlux,c⟩ w = true ∧ checkRounded 428 ⟨Paper.localFlux,c⟩ w = false := by
  obtain ⟨w, hw, step, bad⟩ := h.witness
  have hi := (first428_mono h.bounds.2).trans (by decide +kernel :
    first428Step * first428Upper ≤ 21/50)
  have hit := (compactDyadic_428_disagreement hi hw (bad _ le_rfl)).1
  simp only [check, decide_eq_true_iff] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  refine ⟨w, hw, step, ?_⟩
  intro c le
  have exactHit : check ⟨Paper.localFlux,c⟩ w = true := by
    rw [check, decide_eq_true_iff]
    exact ⟨pos, guard_widen bu le, guard_widen bv le, ord, drop⟩
  exact ⟨exactHit, Bool.eq_false_iff.mpr fun rounded => bad c le (rounded.trans exactHit.symm)⟩

theorem First428.missed_iff {n : ℕ} (h : First428 n) (c : ℚ) :
    (∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded 428 ⟨Paper.localFlux,c⟩ w = false) ↔ first428Step * n ≤ c := by
  constructor
  · rintro ⟨w, hw, hit, miss⟩
    exact (h.bad_iff c).mp ⟨w, hw, fun eq => Bool.false_ne_true (miss.symm.trans (eq.trans hit))⟩
  · obtain ⟨w, hw, _, all⟩ := h.missed
    exact fun le => ⟨w, hw, all c le⟩

/-- With increasing centers, a changed endpoint forces a gap larger than both errors. -/
private theorem verdict427_drop {r : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (lo : 2/2^109 < r) (bu : inBox r (2/5) u) (bv : inBox r (2/5) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_cases fixed : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u ∧
      HRounded 427 Paper.localFlux r v = H Paper.localFlux r v
  · rw [fixed.1, fixed.2]
  have gap : 1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
    by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
    · obtain ⟨_, step, small⟩ :=
        compactDyadic_427_localize hr hv lo bv (fun h => fixed ⟨same, h⟩)
      exact compactDyadic_427_gap step hu hv bu bv ord lt (.inr small)
    · obtain ⟨_, step, small⟩ := compactDyadic_427_localize hr hu lo bu same
      exact compactDyadic_427_gap step hu hv bu bv ord lt (.inl small)
  have eu := compactDyadic_427_error hr hu lo bu
  have ev := compactDyadic_427_error hr hv lo bv
  have margin : (1/2^300 : ℚ) + 1/2^300 < 1/2^219 := by decide +kernel
  have separate {x y a b e : ℚ} (rise : e + e < y - x)
      (left : |a - x| ≤ e) (right : |b - y| ≤ e) : a ≤ b := by
    linarith only [rise, (abs_le.mp left).2, (abs_le.mp right).1]
  exact iff_of_false (not_lt_of_ge (separate (margin.trans_le gap) eu ev))
    (not_lt_of_ge (sub_nonneg.mp (le_trans (by decide +kernel) gap)))

theorem compactDyadic_427_verdict {p : ℕ} (hp : 427 ≤ p) {c : ℚ} (hi : c ≤ 2/5) :
    compactDyadicAgrees p c := by
  intro w hw
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_penultimate_verdict (Nat.succ_le_of_lt high) hi hw
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases le_or_gt w.lam (2/2^109) with small | large
  · have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 427) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩)
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  exact verdict427_drop hw.1 hw.2.1 hw.2.2 large (guard_widen bu hi)
    (guard_widen bv hi) ord lt

-- Reuse the guard grid declarations verbatim in this separate replay branch.
/-- The first grid point strictly above a rational bound. -/
def compactGuardNext (c : ℚ) : ℚ := ((⌊2^215 * c⌋ : ℚ) + 1) / 2^215

private theorem guardGrid_scaled {x : ℚ} {k : ℕ} (dy : DyadicField x)
    (size : x.den < 2^(k+1)) : ∃ n : ℤ, (2:ℚ)^k * x = (n : ℚ) := by
  obtain ⟨j, hj⟩ := dy
  rw [hj] at size
  have le : j ≤ k := Nat.le_of_lt_succ ((pow_lt_pow_iff_right₀ (by decide : 1 < 2)).mp size)
  obtain ⟨n, hn⟩ := margin_grid (x := x) (d := 2^k) (by rw [hj]; exact pow_dvd_pow _ le)
  rw [Nat.cast_pow, Nat.cast_ofNat, mul_comm] at hn
  exact ⟨n, hn⟩

/-- Even for a signed step, each scaled box product is an integer. -/
theorem compactDyadic_guard_product {r x : ℚ} (hr : CompactDyadicStep r) (hx : MarginState x) :
    ∃ n : ℤ, 2^215 * (r * |x|) = (n : ℚ) := by
  obtain ⟨i, hi⟩ := guardGrid_scaled (k := 109) hr.2.2 (hr.2.1.trans_le (by decide))
  obtain ⟨j, hj⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  refine ⟨i * |j|, ?_⟩
  rw [show 215 = 109 + 106 by decide, pow_add, mul_mul_mul_comm, hi, Int.cast_mul,
    Int.cast_abs, ← hj, abs_mul, abs_of_pos (by positivity : (0:ℚ) < 2^106)]

/-- The floor determines every coordinate comparison, including at a grid point. -/
theorem compactDyadic_inBox_iff {r c d : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (same : ⌊2^215 * c⌋ = ⌊2^215 * d⌋) : inBox r c u ↔ inBox r d u := by
  have coord (x : ℚ) (mem : x ∈ [u.1, u.2.1, u.2.2]) : r * |x| ≤ c ↔ r * |x| ≤ d := by
    obtain ⟨n, hn⟩ := compactDyadic_guard_product hr
      (x := x) ⟨(hu.1 x mem).1, (hu.1 x mem).2, hu.2 x mem⟩
    have pos : (0:ℚ) < 2^215 := by positivity
    rw [← mul_le_mul_iff_right₀ pos, hn, ← Int.le_floor, same, Int.le_floor, ← hn,
      mul_le_mul_iff_right₀ pos]
  exact and_congr (coord _ (by simp)) (and_congr (coord _ (by simp)) (coord _ (by simp)))

/-- Only the two box guards read the bound in either check. -/
theorem compactDyadic_guard_verdicts (f : Flux) (p : ℕ) {w : Witness}
    (hw : CompactDyadicWitness w) {c d : ℚ} (same : ⌊2^215 * c⌋ = ⌊2^215 * d⌋) :
    check ⟨f,c⟩ w = check ⟨f,d⟩ w ∧
    checkRounded p ⟨f,c⟩ w = checkRounded p ⟨f,d⟩ w := by
  have left := compactDyadic_inBox_iff hw.1 hw.2.1 same
  have right := compactDyadic_inBox_iff hw.1 hw.2.2 same
  constructor <;> apply Bool.eq_iff_iff.mpr <;>
    simp only [check, checkRounded, decide_eq_true_eq, left, right]

private theorem guardGrid_floor {a c : ℚ} (lo : a ≤ c) (hi : c < compactGuardNext a) :
    ⌊2^215 * c⌋ = ⌊2^215 * a⌋ := by
  have pos : (0:ℚ) < 2^215 := by positivity
  exact Int.floor_eq_iff.mpr ⟨(Int.floor_le _).trans (mul_le_mul_of_nonneg_left lo pos.le),
    (lt_div_iff₀' pos).mp hi⟩

/-- The guard cell containing two fifths is open at its right endpoint. -/
theorem compactDyadic_427_below_next {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < compactGuardNext (2/5)) : compactDyadicAgrees p c := by
  rcases le_total c (2/5) with low | above
  · exact compactDyadic_427_verdict hp low
  intro w hw
  obtain ⟨exactEq, roundedEq⟩ :=
    compactDyadic_guard_verdicts Paper.localFlux p hw (guardGrid_floor above hi)
  exact roundedEq.trans ((compactDyadic_427_verdict hp le_rfl w hw).trans exactEq.symm)

theorem compactDyadic_427_cutoff {c : ℚ} (hi : c < compactGuardNext (2/5)) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_below_next hp hi⟩

theorem compactDyadic_427_mem {c : ℚ} (hi : c < compactGuardNext (2/5)) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_below_next le_rfl hi⟩

theorem compactDyadic_427_bracket {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < compactGuardNext (2/5)) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : compactGuardNext (2/5) ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem hi)⟩

end NumSpec.Edge
