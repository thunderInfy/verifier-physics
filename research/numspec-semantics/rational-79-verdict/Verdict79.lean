namespace NumSpec.Edge

private theorem verdict79Budget {r x y : ℚ} (lo : 4/2^109 ≤ r)
    (total : x + y ≤ 1/2^299) (fixed : -19/20 ≤ 2*x/r) : 2*y/r ≤ 1 := by
  have pos : 0 < r := lt_of_lt_of_le (by decide +kernel) lo
  have bound : 2*(x+y) < r/20 :=
    (mul_le_mul_of_nonneg_left total (by decide : (0 : ℚ) ≤ 2)).trans_lt
      (lt_of_lt_of_le (by decide +kernel) (div_le_div_of_nonneg_right lo (by decide)))
  rw [le_div_iff₀ pos] at fixed
  rw [div_le_iff₀ pos]
  linarith only [fixed, bound]

-- The fixed neighbors x,y come from the endpoint with a small field.
private theorem verdict79Positive {r T a s d A t D x y : ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (loStep : 4/2^109 ≤ r)
    (ha : MarginState a ∧ |a| ≤ T)
    (hd : MarginState d ∧ |d| ≤ T)
    (hA : MarginState A ∧ |A| ≤ T)
    (hD : MarginState D ∧ |D| ≤ T)
    (hs : MarginState s ∧ |s| ≤ T)
    (ht : MarginState t ∧ |t| ≤ T)
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t) (pos : 0 < s)
    (side : (x = a ∧ y = d) ∨ (x = A ∧ y = D))
    (small : |x| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |y| < 5/4)
    (hx : MarginState x ∧ |x| ≤ T)
    (hy : MarginState y ∧ |y| ≤ T)
    (fixed : H Paper.localFlux r (x,t,y) -
      H Paper.localFlux r (x,s,y) ≤ 1/2^299)
    (gap : |H Paper.localFlux r (A,t,D) -
      H Paper.localFlux r (a,s,d)| ≤ 1/2^299) : False := by
  have total := (abs_le.mp gap).2
  obtain ⟨floor, i, j, lo, hi, ij, cap, rfl, rfl, near⟩ :=
    compactDyadic_79_centers step hx.1 hy.1 hs.1 ht.1 hx.2 hy.2 hs.2 ht.2
      lt small fixed pos
  have motion := compactDyadic_79_motion step ha.1 hd.1 hA.1 hD.1 ha.2 hd.2 hA.2 hD.2 oa od
    ⟨lo, hi⟩ ⟨ij, cap⟩
  obtain ⟨k, K, n, X, ik, kK, top, hn, hx, hx', layout⟩ := motion (by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inl ⟨near, verdict79Budget loStep (by rw [add_comm, sub_add_sub_cancel]; exact total) floor⟩
    · exact .inr ⟨near, verdict79Budget loStep (by rw [sub_add_sub_cancel]; exact total) floor⟩)
  have cert := compactDyadic_79_certificate step ⟨lo, hi⟩ ik ⟨kK, top⟩ hn hx hx'
  rcases layout with ⟨rfl, rfl, rfl, rfl, same⟩ | ⟨rfl, rfl, rfl, rfl⟩
  · exact gap.not_gt (cert.1 same)
  · exact gap.not_gt cert.2

-- Reflect only the exact problem, swapping endpoints to retain the signed gap.
private theorem verdict79Signed {r T a s d A t D x y : ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (loStep : 4/2^109 ≤ r)
    (ha : MarginState a ∧ |a| ≤ T)
    (hd : MarginState d ∧ |d| ≤ T)
    (hA : MarginState A ∧ |A| ≤ T)
    (hD : MarginState D ∧ |D| ≤ T)
    (hs : MarginState s ∧ |s| ≤ T)
    (ht : MarginState t ∧ |t| ≤ T)
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t)
    (side : (x = a ∧ y = d) ∨ (x = A ∧ y = D))
    (small : |x| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |y| < 5/4)
    (gap : |H Paper.localFlux r (A,t,D) -
      H Paper.localFlux r (a,s,d)| ≤ 1/2^299) : False := by
  have hr : 0 < r := lt_of_lt_of_le (by decide +kernel) loStep
  have total := (abs_le.mp gap).2
  have fields : (MarginState x ∧ |x| ≤ T) ∧
      (MarginState y ∧ |y| ≤ T) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨ha, hd⟩
    · exact ⟨hA, hD⟩
  have fixed : H Paper.localFlux r (x,t,y) -
      H Paper.localFlux r (x,s,y) ≤ 1/2^299 := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (sub_le_sub (highGeom_outer hr oa od) le_rfl).trans total
    · exact (sub_le_sub le_rfl (highGeom_outer hr oa od)).trans total
  rcases compactDyadic_79_sign step hs.1 ht.1 fields.1.2 fields.2.2
      hs.2 ht.2 lt small fixed with pos | neg
  · exact verdict79Positive step loStep ha hd hA hD hs ht oa od lt pos side small fields.1 fields.2 fixed gap
  have flip {z : ℚ} (hz : MarginState z ∧ |z| ≤ T) :
      MarginState (-z) ∧ |-z| ≤ T := by
    simpa [MarginState, DyadicField] using hz
  have reflect (l b z L B R : ℚ) :
      H Paper.localFlux r (-z,-b,-l) - H Paper.localFlux r (-R,-B,-L) =
      H Paper.localFlux r (L,B,R) - H Paper.localFlux r (l,b,z) := by
    rw [highGeom_reflect r (l,b,z), highGeom_reflect r (L,B,R), neg_sub_neg]
  refine verdict79Positive step loStep (flip hD) (flip hA) (flip hd) (flip ha) (flip ht) (flip hs)
    (neg_le_neg od) (neg_le_neg oa) (neg_lt_neg lt) (neg_pos.mpr neg)
    ?_ ?_ (flip fields.2) (flip fields.1) ?_ ?_
  · rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
    · exact .inl ⟨rfl, rfl⟩
  · simp only [abs_neg]
    rcases small with h | h | h | h
    · exact .inr (.inr (.inr h))
    · exact .inr (.inr (.inl h))
    · exact .inr (.inl h)
    · exact .inl h
  · rw [reflect]
    exact fixed
  · rw [reflect]
    exact gap

private theorem verdict79Five {c : ℚ} {z : Triple ℚ}
    (hi : c < first428E + first428Step) (hz : CompactDyadicStates z)
    (box : inBox (5/2^109) c z) : inBox (5/2^109) (first428E - 2/2^109) z := by
  have coord {x : ℚ} (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : 5/2^109*|x| ≤ c) :
      5/2^109*|x| ≤ first428E - 2/2^109 := by
    have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
    have fit := ext427_grid (q := 1) (n := 51922968585348276285304963292201)
      (S := 51922968585348276285304963292201) (h := 1) (r := 5/2^109)
      ⟨0, rfl⟩ (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (hi.trans_le (by decide +kernel)) field b
    exact (mul_le_mul_of_nonneg_left fit.1 (by decide +kernel : (0 : ℚ) ≤ 5/2^109)).trans
      (by decide +kernel)
  exact ⟨coord (by simp) box.1, coord (by simp) box.2.1, coord (by simp) box.2.2⟩

private theorem verdict79Grid {r T c : ℚ} {z : Triple ℚ} {x : ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (hi : c < first428E + first428Step) (hz : CompactDyadicStates z)
    (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : r*|x| ≤ c) : MarginState x ∧ |x| ≤ T := by
  obtain ⟨n, hr, top, large, next⟩ :
      ∃ n : ℕ, 0 < r ∧ T*2 = n ∧ 10^32/(2*2) < T-1/2 ∧
        first428E + first428Step ≤ r*(T+1/2) := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨74175669407640394693292804703145, by decide +kernel⟩
    · exact ⟨57692187317053640317005514769113, by decide +kernel⟩
  have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
  exact ⟨field, (ext427_grid (q := 2) (n := n) (S := T) (h := 1/2)
    ⟨1, rfl⟩ hr (by decide +kernel) (by decide +kernel) top large (hi.trans_le next) field b).1⟩

private theorem verdict79Wide {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (hi : c < first428E + first428Step) (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_contra bad
  have cap := hi.le.trans (by decide +kernel : first428E + first428Step ≤ 13/32)
  have left := guard_widen bu cap
  have right := guard_widen bv cap
  have near : |H Paper.localFlux r v - H Paper.localFlux r u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_427_wide_error hr hu lo left)
      (compactDyadic_427_wide_error hr hv lo right) bad).trans (by decide +kernel)
  have loss {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox r (13/32) z)
      (ne : HRounded 427 Paper.localFlux r z ≠ H Paper.localFlux r z)
      (endpoint : z = u ∨ z = v) : False := by
    obtain ⟨step, small⟩ := compactDyadic_427_wide_localize hr hz lo box ne
    by_cases six : r = 6/2^109
    · subst r
      exact ne (compactDyadic_427_six_exact hz box)
    by_cases eleven : r = 11/2^109
    · have high := compactDyadic_427_wide_eleven eleven hz box ne
      have gap := compactDyadic_427_eleven_gap eleven hu hv left right ord lt (by
        rcases endpoint with rfl | rfl
        · exact .inl ⟨small, high⟩
        · exact .inr ⟨small, high⟩)
      exact ((abs_le.mp near).2.trans_lt (by decide +kernel : (1/2^299 : ℚ) < 1/2^219)).not_ge gap
    rcases step with five | rest
    · subst r
      exact bad (ext427_drop hr hu hv (by decide +kernel : first428E - 2/2^109 < first428E)
        lo (verdict79Five hi hu bu) (verdict79Five hi hv bv) ord lt)
    obtain ⟨T, grid⟩ : ∃ T : ℚ,
        (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
        (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2) := by
      rcases rest.resolve_left six with seven | other
      · exact ⟨_, .inl ⟨seven, rfl⟩⟩
      · exact ⟨_, .inr ⟨other.resolve_right eleven, rfl⟩⟩
    have signed := verdict79Signed (x := z.1) (y := z.2.2) grid lo
      (verdict79Grid grid hi hu (by simp) bu.1) (verdict79Grid grid hi hu (by simp) bu.2.2)
      (verdict79Grid grid hi hv (by simp) bv.1) (verdict79Grid grid hi hv (by simp) bv.2.2)
      (verdict79Grid grid hi hu (by simp) bu.2.1) (verdict79Grid grid hi hv (by simp) bv.2.1)
      ord.1 ord.2.2 lt
    rcases endpoint with rfl | rfl
    · exact signed (.inl ⟨rfl, rfl⟩) (small.imp_right (Or.imp_right Or.inr)) near
    · exact signed (.inr ⟨rfl, rfl⟩) (small.imp_right Or.inr) near
  by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
  · exact loss hv right (fun eq => bad (by rw [same, eq])) (.inr rfl)
  · exact loss hu left same (.inl rfl)

theorem compactDyadic_427_through_79 {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428E + first428Step) : compactDyadicAgrees p c := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_428_beyond_E (Nat.succ_le_of_lt high) hi
  intro w hw
  by_cases three : w.lam = first428Step
  · exact compactDyadic_E_verdict le_rfl hi hw three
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
  exact verdict79Wide hw.1 hw.2.1 hw.2.2 hi ((highArithStep hw.1 large).resolve_left three)
    bu bv ord lt

theorem compactDyadic_427_at_seven {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 1/2^110) :=
  compactDyadic_427_through_79 hp (by decide +kernel)

theorem compactDyadic_427_at_nine {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 3/2^110) :=
  compactDyadic_427_through_79 hp (by decide +kernel)

theorem compactDyadic_427_cutoff_through_79 {c : ℚ} (hi : c < first428E + first428Step) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_through_79 hp hi⟩

theorem compactDyadic_427_mem_through_79 {c : ℚ} (hi : c < first428E + first428Step) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_through_79 le_rfl hi⟩

theorem compactDyadic_427_bracket_through_79 {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428E + first428Step) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : first428E + first428Step ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem_through_79 hi)⟩

end NumSpec.Edge
