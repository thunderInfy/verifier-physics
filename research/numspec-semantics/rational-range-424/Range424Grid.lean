namespace NumSpec.Edge

private theorem r424GridStep {p : ℕ} (hp : 424 ≤ p) {c : ℚ} (hi : c ≤ movingLowB)
    {w : Witness} (hw : CompactDyadicWitness w) (pos : 0 < w.lam)
    (bu : inBox w.lam c w.u) (bv : inBox w.lam c w.v) (ord : ordered w.u w.v)
    (diff : ¬ (HRounded p Paper.localFlux w.lam w.v < HRounded p Paper.localFlux w.lam w.u ↔
      H Paper.localFlux w.lam w.v < H Paper.localFlux w.lam w.u)) :
    ∃ k : ℕ, 3 ≤ k ∧ k ≤ 102 ∧ w.lam = (k : ℚ)/2^109 := by
  obtain ⟨hr, hu, hv⟩ := hw
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro small
    have boxU := highVerdict_box hu pos small
    have boxV := highVerdict_box hv pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := p) (w := w) (by omega) le_rfl hu hv
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact diff (iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩))
  obtain ⟨k, hk⟩ := (dyadic_step_bound hr).2
  have two : (0 : ℚ) < 2^109 := by decide
  rw [div_lt_iff₀ two, hk] at lo
  have gt : (2 : ℤ) < k := by exact_mod_cast lo
  refine ⟨k.toNat, by omega, ?_, (eq_div_iff two.ne').mpr ?_⟩
  · by_contra! big
    have ge : 103/2^109 ≤ w.lam := by
      rw [div_le_iff₀ two, hk]
      exact_mod_cast (show 103 ≤ k by omega)
    have cap : c < 103/256 := hi.trans_lt (by decide +kernel)
    have bound {x : ℚ} (grid : DyadicBound 106 107 x) (h : w.lam * |x| ≤ c) :
        DyadicBound 106 101 x := by
      refine ⟨?_, grid.2⟩
      linarith only [(mul_le_mul_of_nonneg_right ge (abs_nonneg x)).trans h, cap]
    have fixed {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z) :
        HRounded p Paper.localFlux w.lam z = H Paper.localFlux w.lam z := by
      obtain ⟨a, b, d⟩ := dyadic_state_bounds hz
      exact r424LocExact (by omega) (by decide) (by omega) hr pos box (cap.le.trans (by decide +kernel))
        (bound a box.1) (bound b box.2.1) (bound d box.2.2)
    exact diff (by rw [fixed hu bu, fixed hv bv])
  · rw [hk, ← Int.cast_natCast, Int.toNat_of_nonneg (by omega : 0 ≤ k)]

/-- A disagreement through movingLowB persists from a grid point at or below the guard. -/
theorem compactDyadic_424_grid {p : ℕ} (hp : 424 ≤ p) {c : ℚ}
    (lo : 2/5 ≤ c) (hi : c ≤ movingLowB)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ k m : ℕ, 3 ≤ k ∧ k ≤ 102 ∧ w.lam = (k : ℚ)/2^109 ∧ k ∣ m ∧
      (m : ℚ)/2^114 ≤ c ∧
      ∀ d : ℚ, (m : ℚ)/2^114 ≤ d →
        checkRounded p ⟨Paper.localFlux,d⟩ w ≠ check ⟨Paper.localFlux,d⟩ w := by
  rw [ne_eq, Bool.eq_iff_iff] at bad
  simp only [checkRounded, check, decide_eq_true_iff] at bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  obtain ⟨k, kl, ku, step⟩ := r424GridStep hp hi hw pos bu bv ord diff
  let unit := (k : ℚ)/2^114
  let n := ⌊c / unit⌋₊
  have positive : 0 < unit := by
    have : 0 < k := by omega
    unfold unit
    positivity
  have scale : w.lam = unit * 2^5 := by
    rw [step]
    unfold unit
    ring
  -- For denominators above 32 the numerator cap puts 32 * |x| below the floor.
  have room : unit * (10^32/2 + 1) ≤ 2/5 := by
    have limit : unit ≤ 102/2^114 :=
      div_le_div_of_nonneg_right (by exact_mod_cast ku) (by positivity)
    exact (mul_le_mul_of_nonneg_right limit (by positivity : (0 : ℚ) ≤ 10^32/2 + 1)).trans
      (by decide +kernel)
  have next : c < unit * ((n : ℚ) + 1) := (div_lt_iff₀' positive).mp (Nat.lt_floor_add_one _)
  have large : 10^32/2 ≤ (n : ℚ) :=
    (lt_of_add_lt_add_right (lt_of_mul_lt_mul_left ((room.trans lo).trans_lt next) positive.le)).le
  have shrink {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z) :
      inBox w.lam (unit * n) z := by
    have coord (x : ℚ) (mem : x ∈ [z.1, z.2.1, z.2.2]) (h : w.lam * |x| ≤ c) :
        w.lam * |x| ≤ unit * n := by
      rw [scale, mul_assoc] at h ⊢
      exact mul_le_mul_of_nonneg_left
        (pairedGridCoord (hz.1 x mem).1 (hz.2 x mem) large
          (lt_of_mul_lt_mul_left (h.trans_lt next) positive.le)) positive.le
    exact ⟨coord _ (by simp) box.1, coord _ (by simp) box.2.1, coord _ (by simp) box.2.2⟩
  refine ⟨k, k*n, kl, ku, step, dvd_mul_right _ _, ?_⟩
  rw [Nat.cast_mul, ← div_mul_eq_mul_div]
  have nonneg : 0 ≤ c := le_trans (by decide +kernel) lo
  refine ⟨(le_div_iff₀' positive).mp (Nat.floor_le (div_nonneg nonneg positive.le)), ?_⟩
  intro d hd
  have du := guard_widen (shrink hw.2.1 bu) hd
  have dv := guard_widen (shrink hw.2.2 bv) hd
  rw [ne_eq, Bool.eq_iff_iff]
  simp only [checkRounded, check, decide_eq_true_iff]
  rw [iff_of_true bu du, iff_of_true bv dv] at bad
  exact bad

end NumSpec.Edge
