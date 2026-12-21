namespace NumSpec.Edge

private theorem r405ReduceLocalize {p : ℕ} (hp : 405 ≤ p) {c : ℚ} (hi : c ≤ spurious406Guard)
    {k : ℤ} (kl : 3 ≤ k) {r : ℚ} (grid : r = (k : ℚ)/2^109) (hr : CompactDyadicStep r)
    {u : Triple ℚ} (hu : CompactDyadicStates u) (box : inBox r c u)
    (changed : HRounded p Paper.localFlux r u ≠ H Paper.localFlux r u) :
    k ≤ 53687091 ∧ (|u.1| < 6000 ∨ |u.2.1| < 6000 ∨ |u.2.2| < 6000) := by
  have two : (0 : ℚ) < 2^109 := by decide
  have lo : 2/2^109 < r := by
    rw [grid]
    exact div_lt_div_of_pos_right (by exact_mod_cast (show (2 : ℤ) < k by omega)) two
  obtain ⟨⟨i, _, top, eq⟩, field⟩ :=
    r405LocReduce (b := 82) (j := 93) (m := 6000) (n := 53687091) hp hr hu lo
      (lt_trans (by decide +kernel) lo) box (hi.trans (by decide +kernel)) changed
      (hi.trans_lt (by decide +kernel)) (by decide) hp (by omega) (by decide)
  have same : k = i := by
    exact_mod_cast (div_left_inj' two.ne').mp (grid.symm.trans eq)
  exact ⟨same.le.trans top, field⟩

private theorem r405ReduceGap {p : ℕ} (hp : 405 ≤ p) {c : ℚ} (hi : c ≤ spurious406Guard)
    {k : ℤ} (kl : 3 ≤ k) {z : Witness} (grid : z.lam = (k : ℚ)/2^109) (pos : 0 < z.lam)
    (bu : inBox z.lam c z.u) (bv : inBox z.lam c z.v)
    (diff : ¬ (HRounded p Paper.localFlux z.lam z.v < HRounded p Paper.localFlux z.lam z.u ↔
      H Paper.localFlux z.lam z.v < H Paper.localFlux z.lam z.u)) :
    let G := H Paper.localFlux z.lam z.v - H Paper.localFlux z.lam z.u
    |G| < 1/2^293 ∧ (k : ℚ)*|G| < 15000/2^306 := by
  intro G
  let M := spurious406Guard / z.lam
  have scale : z.lam * M = spurious406Guard := mul_div_cancel₀ _ pos.ne'
  have bound {x : ℚ} (h : z.lam * |x| ≤ c) : |x| ≤ M :=
    le_of_mul_le_mul_left ((h.trans hi).trans_eq scale.symm) pos
  have err {u : Triple ℚ} (box : inBox z.lam c u) :
      |HRounded p Paper.localFlux z.lam u - H Paper.localFlux z.lam u| ≤ 18 * (1/2^405) * M :=
    r424ErrorBound (by decide) hp (bound box.1) (bound box.2.1) (bound box.2.2)
      pos (scale.le.trans (by decide +kernel))
  have gap : |G| ≤ 18 * (1/2^405) * M + 18 * (1/2^405) * M := by
    unfold G
    rw [abs_sub_comm]
    exact threeLocGap (err bu) (err bv) diff
  have low : (3 : ℚ) ≤ k := by exact_mod_cast kl
  have mass : (k : ℚ) * M = spurious406Guard * 2^109 := by
    rw [← (eq_div_iff (by decide : (2 : ℚ)^109 ≠ 0)).mp grid, mul_right_comm, scale]
  have weighted : (k : ℚ)*|G| < 15000/2^306 := calc
    _ ≤ _ := mul_le_mul_of_nonneg_left gap (le_trans (by norm_num) low)
    _ = 36 * ((k : ℚ) * M) / 2^405 := by
      generalize (2 : ℚ)^405 = d
      ring
    _ < _ := by rw [mass]; decide +kernel
  refine ⟨?_, weighted⟩
  refine lt_of_mul_lt_mul_left ?_ (by norm_num : (0 : ℚ) ≤ 3)
  exact (mul_le_mul_of_nonneg_right low (abs_nonneg G)).trans_lt
    (weighted.trans_le (by decide +kernel))

/-- A verdict discrepancy persists at an odd step index or four.
Both gap estimates use the reduced states and the reduced step. -/
theorem compactDyadic_405_reduce {p : ℕ} (hp : 405 ≤ p) {c : ℚ} (hi : c ≤ spurious406Guard)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k : ℤ) (z : Witness),
      let G := H Paper.localFlux z.lam z.v - H Paper.localFlux z.lam z.u
      3 ≤ k ∧ k ≤ 53687091 ∧ (k % 2 = 1 ∨ k = 4) ∧ z.lam = (k : ℚ)/2^109 ∧
      CompactDyadicWitness z ∧ inBox z.lam c z.u ∧ inBox z.lam c z.v ∧
      ordered z.u z.v ∧ z.u.2.1 < z.v.2.1 ∧
      (|z.u.1| < 6000 ∨ |z.u.2.1| < 6000 ∨ |z.u.2.2| < 6000 ∨
       |z.v.1| < 6000 ∨ |z.v.2.1| < 6000 ∨ |z.v.2.2| < 6000) ∧
      |G| < 1/2^293 ∧ (k : ℚ)*|G| < 15000/2^306 ∧
      ¬ (H Paper.localFlux z.lam z.v < H Paper.localFlux z.lam z.u ↔
        HRounded p Paper.localFlux z.lam z.v < HRounded p Paper.localFlux z.lam z.u) := by
  rw [ne_eq, Bool.eq_iff_iff] at bad
  simp only [checkRounded, check, decide_eq_true_iff] at bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  have bits : 214 ≤ p := by omega
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro low
    have boxU := highVerdict_box hw.2.1 pos low
    have boxV := highVerdict_box hw.2.2 pos low
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (w := w) bits le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact diff (iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩))
  obtain ⟨i, hi'⟩ := (dyadic_step_bound hw.1).2
  have two : (0 : ℚ) < 2^109 := by decide
  rw [div_lt_iff₀ two, hi'] at lo
  have gt : (2 : ℤ) < i := by exact_mod_cast lo
  obtain ⟨k, z, t, kl, _, parity, _, grid, hz, zu, zv, oz, ex, rn⟩ :=
    compactDyadic_reduce_step p (hi.trans (by decide +kernel)) hw bu bv ord
      (k := i) (by omega) ((eq_div_iff two.ne').mpr hi')
  have drop {a b x y : ℚ} (e : a - b = 2^t * (x - y)) : a < b ↔ x < y := by
    rw [← sub_neg, e, mul_sub, sub_neg, mul_lt_mul_iff_right₀ (by positivity : (0 : ℚ) < 2^t)]
  have changed : ¬ (HRounded p Paper.localFlux z.lam z.v < HRounded p Paper.localFlux z.lam z.u ↔
      H Paper.localFlux z.lam z.v < H Paper.localFlux z.lam z.u) := by
    rw [drop rn, drop ex]
    exact diff
  have zp : 0 < z.lam := by
    rw [grid]
    exact div_pos (by exact_mod_cast (show (0 : ℤ) < k by omega)) two
  rcases oz.2.1.eq_or_lt with same | lt
  · exact (changed (iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono bits hz.2.1 hz.2.2 zp oz same))
      (not_lt_of_ge (exact_outer_mono zp oz same)))).elim
  obtain ⟨gap, weighted⟩ := r405ReduceGap hp hi kl grid zp zu zv changed
  obtain ⟨top, small⟩ : k ≤ 53687091 ∧
      (|z.u.1| < 6000 ∨ |z.u.2.1| < 6000 ∨ |z.u.2.2| < 6000 ∨
       |z.v.1| < 6000 ∨ |z.v.2.1| < 6000 ∨ |z.v.2.2| < 6000) := by
    by_cases eq : HRounded p Paper.localFlux z.lam z.u = H Paper.localFlux z.lam z.u
    · have ne : HRounded p Paper.localFlux z.lam z.v ≠ H Paper.localFlux z.lam z.v :=
        fun e => changed (by rw [eq, e])
      obtain ⟨top, field⟩ := r405ReduceLocalize hp hi kl grid hz.1 hz.2.2 zv ne
      exact ⟨top, .inr (.inr (.inr field))⟩
    · obtain ⟨top, field⟩ := r405ReduceLocalize hp hi kl grid hz.1 hz.2.1 zu eq
      exact ⟨top, field.imp_right (Or.imp_right Or.inl)⟩
  exact ⟨k, z, kl, top, parity, grid, hz, zu, zv, oz, lt, small, gap, weighted,
    fun e => changed e.symm⟩

end NumSpec.Edge
