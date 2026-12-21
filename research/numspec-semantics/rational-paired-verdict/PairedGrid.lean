namespace NumSpec.Edge

-- The wide estimates through eleven need only the common 13/32 box.
private theorem pairedGridWide {r : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (nine : r ≠ 9/2^109) (lo : 4/2^109 ≤ r)
    (left : inBox r (13/32) u) (right : inBox r (13/32) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (bad : ¬ (HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
      H Paper.localFlux r v < H Paper.localFlux r u)) :
    r = 5/2^109 ∨ r = 7/2^109 := by
  have near : |H Paper.localFlux r v - H Paper.localFlux r u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_427_wide_error hr hu lo left)
      (compactDyadic_427_wide_error hr hv lo right) bad).trans (by decide +kernel)
  have gap := (abs_le.mp near).2
  obtain ⟨z, hz, box, ne, endpoint⟩ :
      ∃ z : Triple ℚ, CompactDyadicStates z ∧ inBox r (13/32) z ∧
        HRounded 427 Paper.localFlux r z ≠ H Paper.localFlux r z ∧ (z = u ∨ z = v) := by
    by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
    · exact ⟨v, hv, right, fun eq => bad (by rw [same, eq]), .inr rfl⟩
    · exact ⟨u, hu, left, same, .inl rfl⟩
  obtain ⟨steps, field⟩ := compactDyadic_427_wide_localize hr hz lo box ne
  have six : r ≠ 6/2^109 := by
    intro eq
    subst r
    exact ne (compactDyadic_427_six_exact hz box)
  have eleven : r ≠ 11/2^109 := by
    intro eq
    have high := compactDyadic_427_wide_eleven eq hz box ne
    have large := compactDyadic_427_eleven_gap eq hu hv left right ord lt (by
      rcases endpoint with rfl | rfl
      · exact .inl ⟨field, high⟩
      · exact .inr ⟨field, high⟩)
    exact (gap.trans_lt (by decide +kernel : (1/2^299 : ℚ) < 1/2^219)).not_ge large
  exact steps.imp_right fun rest =>
    (rest.resolve_left six).resolve_right (not_or.mpr ⟨nine, eleven⟩)

theorem compactDyadic_427_steps {c : ℚ} (hi : c ≤ movingOneB)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded 427 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    (w.lam = first428Step ∨ w.lam = 5/2^109 ∨ w.lam = 7/2^109) ∧
      inBox w.lam c w.u ∧ inBox w.lam c w.v := by
  have nine : w.lam ≠ 9/2^109 := fun h =>
    bad (compactDyadic_next_nine_verdict (hi.trans (by decide +kernel)) hw h)
  rw [ne_eq, Bool.eq_iff_iff] at bad
  simp only [checkRounded, check, decide_eq_true_iff] at bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro small
    have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 427) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact diff (iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩))
  have lt : w.u.2.1 < w.v.2.1 := by
    rcases ord.2.1.eq_or_lt with same | lt
    · exact (diff (iff_of_false
        (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
        (not_lt_of_ge (exact_outer_mono pos ord same)))).elim
    · exact lt
  refine ⟨?_, bu, bv⟩
  have cap : c ≤ 13/32 := hi.trans (by decide +kernel)
  exact (highArithStep hw.1 lo).imp_right fun large =>
    pairedGridWide hw.1 hw.2.1 hw.2.2 nine large (guard_widen bu cap)
      (guard_widen bv cap) ord lt diff

private theorem pairedGridMove {c d : ℚ} {w : Witness}
    (bu : inBox w.lam c w.u) (bv : inBox w.lam c w.v)
    (du : inBox w.lam d w.u) (dv : inBox w.lam d w.v)
    (bad : checkRounded 427 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    checkRounded 427 ⟨Paper.localFlux,d⟩ w ≠ check ⟨Paper.localFlux,d⟩ w := by
  rw [ne_eq, Bool.eq_iff_iff] at bad ⊢
  simp only [checkRounded, check, decide_eq_true_iff] at bad ⊢
  rw [iff_of_true bu du, iff_of_true bv dv] at bad
  exact bad

-- In units of 1/2^k the coordinate is integral, or the numerator cap
-- puts it below every floor used here.
private theorem pairedGridCoord {x : ℚ} {k n : ℕ}
    (num : x.num.natAbs < 10^32) (dy : DyadicField x)
    (large : 10^32/2 ≤ (n : ℚ)) (below : 2^k * |x| < (n : ℚ) + 1) :
    2^k * |x| ≤ (n : ℚ) := by
  rcases lt_or_ge x.den (2^(k+1)) with small | big
  · obtain ⟨j, hj⟩ := guardGrid_scaled dy small
    have integral : 2^k * |x| = (j.natAbs : ℚ) := by
      rw [Nat.cast_natAbs, Int.cast_abs, ← hj, abs_mul, abs_of_pos (by positivity : (0:ℚ) < 2^k)]
    rw [integral] at below ⊢
    have lt : j.natAbs < n + 1 := by exact_mod_cast below
    exact_mod_cast Nat.le_of_lt_succ lt
  have den : (2 : ℚ)^k * 2 ≤ x.den := by
    rw [pow_succ] at big
    exact_mod_cast big
  apply le_trans _ large
  rw [abs_fraction, ← mul_div_assoc, div_le_iff₀ (by exact_mod_cast x.den_pos)]
  calc
    _ ≤ (2 : ℚ)^k * 10^32 := mul_le_mul_of_nonneg_left (by exact_mod_cast num.le) (by positivity)
    _ = 10^32/2 * (2^k * 2) := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left den (by positivity)

theorem compactDyadic_427_grid {c : ℚ} (hi : c ≤ movingOneB)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded 427 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ m : ℕ, (m : ℚ)/2^110 ≤ c ∧
      ((w.lam = first428Step ∧ 6 ∣ m) ∨
       (w.lam = 5/2^109 ∧ 10 ∣ m) ∨ (w.lam = 7/2^109 ∧ 7 ∣ m)) ∧
      ∀ d : ℚ, (m : ℚ)/2^110 ≤ d →
        checkRounded 427 ⟨Paper.localFlux,d⟩ w ≠ check ⟨Paper.localFlux,d⟩ w := by
  have low : 2/5 < c := lt_of_not_ge fun h => bad (compactDyadic_427_verdict le_rfl h w hw)
  obtain ⟨steps, bu, bv⟩ := compactDyadic_427_steps hi hw bad
  obtain ⟨t, k, scale, pos, room, grid⟩ :
      ∃ t k : ℕ, w.lam = (t : ℚ)/2^110 * 2^k ∧ 0 < (t : ℚ)/2^110 ∧
        (t : ℚ)/2^110 * (10^32/2 + 1) ≤ 2/5 ∧
        ((w.lam = first428Step ∧ t = 6) ∨
         (w.lam = 5/2^109 ∧ t = 10) ∨ (w.lam = 7/2^109 ∧ t = 7)) := by
    rcases steps with h | h | h
    · rw [h]
      exact ⟨6, 0, by decide +kernel⟩
    · rw [h]
      exact ⟨10, 0, by decide +kernel⟩
    · rw [h]
      exact ⟨7, 1, by decide +kernel⟩
  let unit := (t : ℚ)/2^110
  let n := ⌊c / unit⌋₊
  have next : c < unit * ((n : ℚ) + 1) := (div_lt_iff₀' pos).mp (Nat.lt_floor_add_one _)
  have large : 10^32/2 ≤ (n : ℚ) :=
    (lt_of_add_lt_add_right (lt_of_mul_lt_mul_left ((room.trans_lt low).trans next) pos.le)).le
  have shrink {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z) :
      inBox w.lam (unit * n) z := by
    have coord (x : ℚ) (mem : x ∈ [z.1, z.2.1, z.2.2]) (h : w.lam * |x| ≤ c) :
        w.lam * |x| ≤ unit * n := by
      rw [scale, mul_assoc] at h ⊢
      exact mul_le_mul_of_nonneg_left
        (pairedGridCoord (hz.1 x mem).1 (hz.2 x mem) large
          (lt_of_mul_lt_mul_left (h.trans_lt next) pos.le)) pos.le
    exact ⟨coord _ (by simp) box.1, coord _ (by simp) box.2.1, coord _ (by simp) box.2.2⟩
  have floorEq : ((t*n : ℕ) : ℚ)/2^110 = unit * n := by
    unfold unit
    rw [Nat.cast_mul, div_mul_eq_mul_div]
  refine ⟨t*n, ?_, ?_, ?_⟩
  · rw [floorEq]
    exact (le_div_iff₀' pos).mp (Nat.floor_le (div_nonneg (le_trans (by decide +kernel) low.le) pos.le))
  · rcases grid with ⟨h, rfl⟩ | ⟨h, rfl⟩ | ⟨h, rfl⟩
    · exact .inl ⟨h, dvd_mul_right _ _⟩
    · exact .inr (.inl ⟨h, dvd_mul_right _ _⟩)
    · exact .inr (.inr ⟨h, dvd_mul_right _ _⟩)
  · rw [floorEq]
    intro d hd
    exact pairedGridMove bu bv (guard_widen (shrink hw.2.1 bu) hd)
      (guard_widen (shrink hw.2.2 bv) hd) bad

end NumSpec.Edge
