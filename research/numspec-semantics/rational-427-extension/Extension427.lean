namespace NumSpec.Edge

-- Swapping the large and small neighbors cancels both speed terms.
private theorem ext427_swap (r S b L : ℚ) :
    H Paper.localFlux r (S,b,L) - H Paper.localFlux r (L,b,S) = r*(S^2-L^2)/2 := by
  simp only [H, local_formula, speed, max_comm |b| |L|, max_comm |b| |S|]
  ring

private theorem ext427_upper {a b d : ℚ}
    (ha : |a| ≤ 13*2^106/24) (hb : |b| ≤ 13*2^106/24) (hd : |d| ≤ 13*2^106/24)
    (small : |a| < 5/4 ∨ |b| < 5/4 ∨ |d| < 5/4) :
    H Paper.localFlux (6/2^109) (a,b,d) ≤ 2^105 := by
  let r : ℚ := 6/2^109
  let S : ℚ := 13*2^106/24
  let L : ℚ := 5/4
  have pos : 0 < r := by decide +kernel
  rcases le_or_gt b 2 with low | high
  · have bound := (abs_le.mp (highArithDiff ha hb hd)).1
    exact (sub_le_sub low (mul_le_mul_of_nonneg_left bound pos.le)).trans (by decide +kernel)
  have outer : H Paper.localFlux r (a,b,d) ≤ H Paper.localFlux r (S,b,L) := by
    rcases small with left | mid | right
    · apply (highGeom_outer pos (le_abs_self a |>.trans left.le) (abs_le.mp hd).2).trans
      apply sub_nonneg.mp
      rw [ext427_swap]
      decide +kernel
    · exact absurd high (not_lt_of_ge (((le_abs_self b).trans mid.le).trans (by decide +kernel)))
    · exact highGeom_outer pos (abs_le.mp ha).2 ((le_abs_self d).trans right.le)
  apply outer.trans
  apply (highGeom_center (N := S) pos (by decide +kernel)
    (le_trans (by decide) high.le) (abs_le.mp hb).2 le_rfl
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans
  decide +kernel

/-- A changed step-six update would have a small field, making both rounds exact. -/
theorem compactDyadic_427_six_exact {z : Triple ℚ} (hz : CompactDyadicStates z)
    (box : inBox (6/2^109) (13/32) z) :
    HRounded 427 Paper.localFlux (6/2^109) z = H Paper.localFlux (6/2^109) z := by
  by_contra ne
  have step : CompactDyadicStep (6/2^109) :=
    ⟨by decide +kernel, by decide +kernel, 108, by decide +kernel⟩
  have lo : (4/2^109 : ℚ) ≤ 6/2^109 := by decide +kernel
  have small := (compactDyadic_427_wide_localize step hz lo box ne).2
  have pos : (0 : ℚ) < 6/2^109 := by decide +kernel
  have limit : (13/32 : ℚ) ≤ 6/2^109 * (13*2^106/24) := by decide +kernel
  have ha := wideArith427Box pos box.1 limit
  have hb := wideArith427Box pos box.2.1 limit
  have hd := wideArith427Box pos box.2.2 limit
  have size : |H Paper.localFlux (6/2^109) z| ≤ 2^105 := by
    refine abs_le.mpr ⟨?_, ext427_upper ha hb hd small⟩
    rw [neg_le, ← highGeom_reflect]
    apply ext427_upper <;> simp only [abs_neg]
    · exact hd
    · exact hb
    · exact ha
    · exact or_assoc.mp (small.symm.imp_left Or.symm)
  obtain ⟨diff, update⟩ := wideArith427Update hz lo box
  have grid := (show DyadicBound 108 0 (6/2^109) from
    ⟨by decide +kernel, 3, by decide +kernel⟩).mul diff
  have correction : |6/2^109 *
      (eval z.2.1 z.2.2 Paper.localFlux - eval z.1 z.2.1 Paper.localFlux)| ≤ 2^105 := by
    rw [abs_mul, abs_of_pos pos]
    exact (mul_le_mul_of_nonneg_left (highArithDiff ha hb hd) pos.le).trans (by decide +kernel)
  have center := (dyadic_state_bounds hz).2.1
  have out := (center.widen (by decide : 106 ≤ 322) (by decide : 107 ≤ 213)).sub grid
  apply ne
  rw [update, arith427Fixed (k := 322) (b := 105) (by decide) (by decide) correction grid.2]
  exact arith427Fixed (k := 322) (b := 105) (by decide) (by decide) size out.2

private theorem ext427_limits {r : ℚ} (step : r = 5/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109) :
    ∃ (q n : ℕ) (S h : ℚ), (∃ j : ℕ, q = 2^j) ∧
      3/2^109 ≤ r ∧ 0 < (q : ℚ) ∧ h*q = 1 ∧ S*q = n ∧
      10^32/(2*q) < S-h ∧ first428E ≤ r*(S+h) ∧
      4*S + 2*(5/4) ≤ 2/r - 1/11 ∧ 2*S ≤ 2/r - 1/11 ∧
      5*S - 3*h + 5/4 ≤ 2/r - 1/11 := by
  rcases step with rfl | rfl | rfl
  · exact ⟨1, 51922968585348276285304963292201, 51922968585348276285304963292201,
      1, ⟨0, rfl⟩, by decide +kernel⟩
  · exact ⟨2, 74175669407640394693292804703144, 74175669407640394693292804703144/2,
      1/2, ⟨1, rfl⟩, by decide +kernel⟩
  · exact ⟨2, 57692187317053640317005514769112, 57692187317053640317005514769112/2,
      1/2, ⟨1, rfl⟩, by decide +kernel⟩

private theorem ext427_grid {c x r S h : ℚ} {q n : ℕ}
    (grid : ∃ j : ℕ, q = 2^j) (hr : 0 < r) (hq : 0 < (q : ℚ))
    (mesh : h*q = 1) (top : S*q = n) (large : 10^32/(2*q) < S-h)
    (next : c < r*(S+h)) (hx : MarginState x) (box : r*|x| ≤ c) :
    |x| ≤ S ∧ (|x| = S ∨ |x| ≤ S-h) := by
  have hp : 0 < h := pos_of_mul_pos_left (mesh.symm ▸ zero_lt_one : 0 < h*(q : ℚ)) hq.le
  suffices split : |x| = S ∨ |x| ≤ S-h from
    ⟨split.elim Eq.le (fun b => b.trans (sub_le_self _ hp.le)), split⟩
  obtain ⟨i, hi⟩ := hx.2.2
  obtain ⟨j, hj⟩ := grid
  rcases le_or_gt i j with le | gt
  · obtain ⟨z, hz⟩ := margin_grid (show x.den ∣ q by
      rw [hi, hj]
      exact pow_dvd_pow _ le)
    have scaled : |x| * q = (|z| : ℤ) := by
      rw [Int.cast_abs, ← hz, abs_mul, abs_of_pos hq]
    have below := lt_of_mul_lt_mul_left (box.trans_lt next) hr.le
    have upper := mul_lt_mul_of_pos_right below hq
    rw [scaled, add_mul, top, mesh] at upper
    have ints : |z| < (n : ℤ) + 1 := by exact_mod_cast upper
    rcases (show |z| ≤ (n : ℤ) by omega).eq_or_lt with eq | lt
    · left
      apply mul_right_cancel₀ hq.ne'
      rw [scaled, top, eq, Int.cast_natCast]
    · right
      apply le_of_mul_le_mul_right _ hq
      rw [scaled, sub_mul, top, mesh]
      exact_mod_cast (show |z| ≤ (n : ℤ) - 1 by omega)
  · right
    have den : 2*q ≤ x.den := by
      rw [hi, hj, mul_comm, ← pow_succ]
      exact Nat.pow_le_pow_right (by decide) gt
    rw [abs_fraction]
    exact (div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)).trans large.le

private theorem ext427_gap {r c : ℚ} {u v : Triple ℚ}
    (hi : c < first428E) (step : r = 5/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : (|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) ∨
             (|v.1| < 5/4 ∨ |v.2.1| < 5/4 ∨ |v.2.2| < 5/4)) :
    1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
  obtain ⟨q, n, S, h, grid, lower, hq, mesh, top, large, next, mid, edge, outer⟩ :=
    ext427_limits step
  have hr : 0 < r := lt_of_lt_of_le (by decide +kernel) lower
  let fits (x : ℚ) := |x| ≤ S ∧ (|x| = S ∨ |x| ≤ S-h)
  have bounds {w : Triple ℚ} (hw : CompactDyadicStates w) (box : inBox r c w) :
      MarginState w.2.1 ∧ fits w.1 ∧ fits w.2.1 ∧ fits w.2.2 := by
    have field (x : ℚ) (mem : x ∈ [w.1, w.2.1, w.2.2]) : MarginState x :=
      ⟨(hw.1 x mem).1, (hw.1 x mem).2, hw.2 x mem⟩
    have fit (x : ℚ) (mem : x ∈ [w.1, w.2.1, w.2.2]) (b : r*|x| ≤ c) : fits x :=
      ext427_grid grid hr hq mesh top large (hi.trans_le next) (field x mem) b
    exact ⟨field _ (by simp), fit _ (by simp) box.1, fit _ (by simp) box.2.1,
      fit _ (by simp) box.2.2⟩
  obtain ⟨su, au, cu, du⟩ := bounds hu bu
  obtain ⟨sv, av, cv, dv⟩ := bounds hv bv
  have gap := (margin_spacing su sv lt).1
  rcases small with low | low
  · apply (sec427_center hr lower lt gap (sec427_sum lt cu cv au du mid edge outer
      (low.imp_right (Or.imp_left (lt_of_le_of_lt (min_le_left _ _)))))).trans
    exact sub_le_sub (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl) le_rfl
  · apply (sec427_center hr lower lt gap (sec427_sum lt cu cv av dv mid edge outer
      (low.imp_right (Or.imp_left (lt_of_le_of_lt (min_le_right _ _)))))).trans
    exact sub_le_sub le_rfl (exact_outer_mono hr ⟨ord.1, le_rfl, ord.2.2⟩ rfl)

private theorem ext427_drop {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (hi : c < first428E) (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_cases fixed : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u ∧
      HRounded 427 Paper.localFlux r v = H Paper.localFlux r v
  · rw [fixed.1, fixed.2]
  have cap := hi.le.trans (by decide +kernel : first428E ≤ 13/32)
  have left := guard_widen bu cap
  have right := guard_widen bv cap
  have loss {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox r (13/32) z)
      (ne : HRounded 427 Paper.localFlux r z ≠ H Paper.localFlux r z)
      (endpoint : z = u ∨ z = v) :
      1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
    obtain ⟨step, small⟩ := compactDyadic_427_wide_localize hr hz lo box ne
    by_cases six : r = 6/2^109
    · subst r
      exact (ne (compactDyadic_427_six_exact hz box)).elim
    by_cases eleven : r = 11/2^109
    · have high := compactDyadic_427_wide_eleven eleven hz box ne
      apply compactDyadic_427_eleven_gap eleven hu hv left right ord lt
      rcases endpoint with rfl | rfl
      · exact .inl ⟨small, high⟩
      · exact .inr ⟨small, high⟩
    have rest : r = 5/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109 :=
      step.imp_right fun h => (h.resolve_left six).imp_right fun h' => h'.resolve_right eleven
    apply ext427_gap hi rest hu hv bu bv ord lt
    rcases endpoint with rfl | rfl
    · exact .inl small
    · exact .inr small
  have gap : 1/2^219 ≤ H Paper.localFlux r v - H Paper.localFlux r u := by
    by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
    · exact loss hv right (fun eq => fixed ⟨same, eq⟩) (.inr rfl)
    · exact loss hu left same (.inl rfl)
  have eu := compactDyadic_427_wide_error hr hu lo left
  have ev := compactDyadic_427_wide_error hr hv lo right
  have margin : (1/2^300 : ℚ) + 1/2^300 < 1/2^219 := by decide +kernel
  have separate {x y a b e : ℚ} (rise : e + e < y - x)
      (left : |a - x| ≤ e) (right : |b - y| ≤ e) : a ≤ b := by
    linarith only [rise, (abs_le.mp left).2, (abs_le.mp right).1]
  exact iff_of_false (not_lt_of_ge (separate (margin.trans_le gap) eu ev))
    (not_lt_of_ge (sub_nonneg.mp (le_trans (by decide +kernel) gap)))

theorem compactDyadic_427_below_first428E {p : ℕ} (hp : 427 ≤ p) {c : ℚ} (hi : c < first428E) :
    compactDyadicAgrees p c := by
  intro w hw
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_below_first428E hi (Nat.succ_le_of_lt high) w hw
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
  rcases highArithStep hw.1 large with three | wide
  · let m := first428Lower - 1
    have enough : 10^32 / 2 ≤ (m : ℚ) := by decide +kernel
    have next : c < w.lam * (m + 1) := by
      rw [three]
      exact hi.trans_le (by decide +kernel)
    have prev : w.lam * m ≤ 2/5 := by rw [three]; decide +kernel
    have shrink {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z) :
        inBox w.lam (2/5) z :=
      guard_widen (c := w.lam * m)
        ⟨first428_coord pos enough next (hz.1 _ (by simp)).1 box.1,
         first428_coord pos enough next (hz.1 _ (by simp)).1 box.2.1,
         first428_coord pos enough next (hz.1 _ (by simp)).1 box.2.2⟩ prev
    exact verdict427_drop hw.1 hw.2.1 hw.2.2 large (shrink hw.2.1 bu) (shrink hw.2.2 bv) ord lt
  exact ext427_drop hw.1 hw.2.1 hw.2.2 hi wide bu bv ord lt

theorem compactDyadic_427_at_next {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (compactGuardNext (2/5)) :=
  compactDyadic_427_below_first428E hp (by decide +kernel)

theorem compactDyadic_427_cutoff_below_first428E {c : ℚ} (hi : c < first428E) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_below_first428E hp hi⟩

theorem compactDyadic_427_mem_below_first428E {c : ℚ} (hi : c < first428E) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_below_first428E le_rfl hi⟩

theorem compactDyadic_427_bracket_below_first428E {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428E) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : first428E ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem_below_first428E hi)⟩

end NumSpec.Edge
