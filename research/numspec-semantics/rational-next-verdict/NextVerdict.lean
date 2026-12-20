namespace NumSpec.Edge

private theorem nextVerdictThreeBudget {x y : ℚ} (total : x + y ≤ 64/2^323)
    (fixed : -31/3 ≤ 2*x/first428Step) : 2*y/first428Step ≤ 21/2 := by
  have pos : 0 < first428Step := by decide +kernel
  rw [le_div_iff₀ pos] at fixed
  rw [div_le_iff₀ pos]
  have bound : 2*(x+y) < first428Step/6 :=
    (mul_le_mul_of_nonneg_left total (by decide : (0 : ℚ) ≤ 2)).trans_lt (by decide +kernel)
  linarith only [fixed, bound]

-- The fixed neighbors x,y come from the endpoint with a small field.
private theorem nextVerdictThreePositive {a s d A t D x y : ℚ}
    (ha : MarginState a ∧ |a| ≤ (first428Lower : ℚ)+1)
    (hd : MarginState d ∧ |d| ≤ (first428Lower : ℚ)+1)
    (hA : MarginState A ∧ |A| ≤ (first428Lower : ℚ)+1)
    (hD : MarginState D ∧ |D| ≤ (first428Lower : ℚ)+1)
    (hs : MarginState s ∧ |s| ≤ (first428Lower : ℚ)+1)
    (ht : MarginState t ∧ |t| ≤ (first428Lower : ℚ)+1)
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t) (pos : 0 < s)
    (side : (x = a ∧ y = d) ∨ (x = A ∧ y = D))
    (small : |x| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |y| < 5/2)
    (hx : MarginState x ∧ |x| ≤ (first428Lower : ℚ)+1)
    (hy : MarginState y ∧ |y| ≤ (first428Lower : ℚ)+1)
    (fixed : H Paper.localFlux first428Step (x,t,y) -
      H Paper.localFlux first428Step (x,s,y) ≤ 64/2^323)
    (gap : |H Paper.localFlux first428Step (A,t,D) -
      H Paper.localFlux first428Step (a,s,d)| ≤ 64/2^323) :
    (∃ n : ℤ, a * 2^104 = (n : ℚ)) ∧ (∃ n : ℤ, s * 2^104 = (n : ℚ)) ∧
    (∃ n : ℤ, d * 2^104 = (n : ℚ)) ∧ (∃ n : ℤ, A * 2^104 = (n : ℚ)) ∧
    (∃ n : ℤ, t * 2^104 = (n : ℚ)) ∧ (∃ n : ℤ, D * 2^104 = (n : ℚ)) := by
  have total := (abs_le.mp gap).2
  obtain ⟨floor, i, u, j, ui, ij, cap, rfl, rfl, near⟩ :=
    compactDyadic_next_three_centers hx.1 hy.1 hs.1 ht.1 hx.2 hy.2 hs.2 ht.2
      lt small fixed pos
  have motion := compactDyadic_next_three_motion ha.1 hd.1 hA.1 hD.1 ha.2 hd.2 hA.2 hD.2 oa od
    ui ij cap total
  obtain ⟨k, K, n, X, ik, kK, top, hn, hx, hx', layout⟩ := motion (by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inl ⟨near, nextVerdictThreeBudget (by rw [add_comm, sub_add_sub_cancel]; exact total) floor⟩
    · exact .inr ⟨near, nextVerdictThreeBudget (by rw [sub_add_sub_cancel]; exact total) floor⟩)
  have cert := compactDyadic_next_three_certificate ui ik ⟨kK, top⟩ hn hx hx'
  rcases layout with ⟨rfl, rfl, rfl, rfl, same⟩ | ⟨rfl, rfl, rfl, rfl⟩
  · exact (gap.not_gt (cert.1 same)).elim
  rcases cert.2 with far | ⟨_, rfl, rfl, rfl, rfl, tie⟩
  · exact (gap.not_gt far).elim
  -- In either tie the small field is unchanged. All six coordinates are half-integers.
  have grid (z : ℚ) (eq : z * 2^104 = ((z * 2^104).num : ℚ)) :
      ∃ n : ℤ, z * 2^104 = (n : ℚ) := ⟨_, eq⟩
  rcases tie with ⟨rfl, value⟩ | ⟨rfl, value⟩ <;>
    simp only [Nat.cast_zero, add_zero, value] <;>
    exact ⟨grid _ (by decide +kernel), grid _ (by decide +kernel), grid _ (by decide +kernel),
      grid _ (by decide +kernel), grid _ (by decide +kernel), grid _ (by decide +kernel)⟩

-- Reflect only the exact problem, swapping endpoints to retain the signed gap.
private theorem nextVerdictThreeSigned {a s d A t D x y : ℚ}
    (ha : MarginState a ∧ |a| ≤ (first428Lower : ℚ)+1)
    (hd : MarginState d ∧ |d| ≤ (first428Lower : ℚ)+1)
    (hA : MarginState A ∧ |A| ≤ (first428Lower : ℚ)+1)
    (hD : MarginState D ∧ |D| ≤ (first428Lower : ℚ)+1)
    (hs : MarginState s ∧ |s| ≤ (first428Lower : ℚ)+1)
    (ht : MarginState t ∧ |t| ≤ (first428Lower : ℚ)+1)
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t)
    (side : (x = a ∧ y = d) ∨ (x = A ∧ y = D))
    (small : |x| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |y| < 5/2)
    (gap : |H Paper.localFlux first428Step (A,t,D) -
      H Paper.localFlux first428Step (a,s,d)| ≤ 64/2^323) :
    (∃ n : ℤ, a * 2^104 = (n : ℚ)) ∧ (∃ n : ℤ, s * 2^104 = (n : ℚ)) ∧
    (∃ n : ℤ, d * 2^104 = (n : ℚ)) ∧ (∃ n : ℤ, A * 2^104 = (n : ℚ)) ∧
    (∃ n : ℤ, t * 2^104 = (n : ℚ)) ∧ (∃ n : ℤ, D * 2^104 = (n : ℚ)) := by
  have hr : 0 < first428Step := by decide +kernel
  have total := (abs_le.mp gap).2
  have fields : (MarginState x ∧ |x| ≤ (first428Lower : ℚ)+1) ∧
      (MarginState y ∧ |y| ≤ (first428Lower : ℚ)+1) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨ha, hd⟩
    · exact ⟨hA, hD⟩
  have fixed : H Paper.localFlux first428Step (x,t,y) -
      H Paper.localFlux first428Step (x,s,y) ≤ 64/2^323 := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (sub_le_sub (highGeom_outer hr oa od) le_rfl).trans total
    · exact (sub_le_sub le_rfl (highGeom_outer hr oa od)).trans total
  rcases compactDyadic_next_three_sign fields.1.1 fields.2.1 hs.1 ht.1 fields.1.2 fields.2.2
      hs.2 ht.2 lt small fixed with pos | neg
  · exact nextVerdictThreePositive ha hd hA hD hs ht oa od lt pos side small fields.1 fields.2 fixed gap
  have flip {z : ℚ} (hz : MarginState z ∧ |z| ≤ (first428Lower : ℚ)+1) :
      MarginState (-z) ∧ |-z| ≤ (first428Lower : ℚ)+1 := by
    simpa [MarginState, DyadicField] using hz
  have reflect (l b r L B R : ℚ) :
      H Paper.localFlux first428Step (-r,-b,-l) - H Paper.localFlux first428Step (-R,-B,-L) =
      H Paper.localFlux first428Step (L,B,R) - H Paper.localFlux first428Step (l,b,r) := by
    rw [highGeom_reflect first428Step (l,b,r), highGeom_reflect first428Step (L,B,R), neg_sub_neg]
  have undo {z : ℚ} (h : ∃ n : ℤ, -z * 2^104 = (n : ℚ)) :
      ∃ n : ℤ, z * 2^104 = (n : ℚ) := by
    obtain ⟨n, eq⟩ := h
    exact ⟨-n, by rw [Int.cast_neg, ← eq, neg_mul, neg_neg]⟩
  have reflected : (-y = -D ∧ -x = -A) ∨ (-y = -d ∧ -x = -a) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
    · exact .inl ⟨rfl, rfl⟩
  have small' : |-y| < 5/2 ∨ |-t| < 5/2 ∨ |-s| < 5/2 ∨ |-x| < 5/2 := by
    simp only [abs_neg]
    rcases small with h | h | h | h
    · exact .inr (.inr (.inr h))
    · exact .inr (.inr (.inl h))
    · exact .inr (.inl h)
    · exact .inl h
  obtain ⟨gD, gt, gA, gd, gs, ga⟩ :=
    nextVerdictThreePositive (flip hD) (flip hA) (flip hd) (flip ha) (flip ht) (flip hs)
      (neg_le_neg od) (neg_le_neg oa) (neg_lt_neg lt) (neg_pos.mpr neg)
      reflected small' (flip fields.2) (flip fields.1) (by rw [reflect]; exact fixed)
      (by rw [reflect]; exact gap)
  exact ⟨undo ga, undo gs, undo gd, undo gA, undo gt, undo gD⟩

private theorem nextVerdictThreeDrop {p : ℕ} (hp : 427 ≤ p) {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox first428Step (first428E + first428Step) u) (bv : inBox first428Step (first428E + first428Step) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded p Paper.localFlux first428Step v < HRounded p Paper.localFlux first428Step u ↔
    H Paper.localFlux first428Step v < H Paper.localFlux first428Step u := by
  by_contra bad
  obtain ⟨eu, lossU⟩ := compactDyadic_next_three_arithmetic (r := first428Step) hp rfl hu bu
  obtain ⟨ev, lossV⟩ := compactDyadic_next_three_arithmetic (r := first428Step) hp rfl hv bv
  have gap : |H Paper.localFlux first428Step v - H Paper.localFlux first428Step u| ≤
      64/2^323 := by
    rw [abs_sub_comm]
    exact (threeLocGap eu ev bad).trans (by decide +kernel)
  have field {z : Triple ℚ} (hz : CompactDyadicStates z) {x : ℚ}
      (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : first428Step * |x| ≤ first428E + first428Step) :
      MarginState x ∧ |x| ≤ (first428Lower : ℚ)+1 :=
    ⟨⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩,
     le_of_mul_le_mul_left (b.trans (by decide +kernel :
       first428E + first428Step ≤ first428Step * ((first428Lower : ℚ)+1)))
       (by decide +kernel : 0 < first428Step)⟩
  obtain ⟨x, y, side, small⟩ :
      ∃ x y : ℚ, ((x = u.1 ∧ y = u.2.2) ∨ (x = v.1 ∧ y = v.2.2)) ∧
        (|x| < 5/2 ∨ |u.2.1| < 5/2 ∨ |v.2.1| < 5/2 ∨ |y| < 5/2) := by
    by_cases same : HRounded p Paper.localFlux first428Step u = H Paper.localFlux first428Step u
    · have small := lossV (fun eq => bad (by rw [same, eq]))
      exact ⟨_, _, .inr ⟨rfl, rfl⟩, small.imp_right Or.inr⟩
    · exact ⟨_, _, .inl ⟨rfl, rfl⟩, (lossU same).imp_right (Or.imp_right Or.inr)⟩
  obtain ⟨ga, gs, gd, gA, gt, gD⟩ := nextVerdictThreeSigned
    (field hu (by simp) bu.1) (field hu (by simp) bu.2.2)
    (field hv (by simp) bv.1) (field hv (by simp) bv.2.2)
    (field hu (by simp) bu.2.1) (field hv (by simp) bv.2.1) ord.1 ord.2.2 lt side small gap
  have exactU := compactDyadic_next_three_coarse (r := first428Step) hp rfl hu bu ga gs gd
  have exactV := compactDyadic_next_three_coarse (r := first428Step) hp rfl hv bv gA gt gD
  exact bad (by rw [exactU, exactV])

/-- At step three the box at S + 1 suffices strictly below the product at S + 2. -/
theorem compactDyadic_next_three_verdict {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428E + 6/2^109) {w : Witness}
    (hw : CompactDyadicWitness w) (step : w.lam = first428Step) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w := by
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff, step]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := p) (by omega) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  have large : 10^32 / 2 ≤ (↑(first428Lower + 1 : ℕ) : ℚ) := by decide +kernel
  have next : c < first428Step * ((↑(first428Lower + 1 : ℕ) : ℚ) + 1) :=
    hi.trans_le (by decide +kernel)
  have shrink {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox first428Step c z) :
      inBox first428Step (first428E + first428Step) z := by
    rw [show first428E + first428Step = first428Step * (↑(first428Lower + 1 : ℕ) : ℚ)
      from by decide +kernel]
    exact ⟨first428_coord pos large next (hz.1 _ (by simp)).1 box.1,
     first428_coord pos large next (hz.1 _ (by simp)).1 box.2.1,
     first428_coord pos large next (hz.1 _ (by simp)).1 box.2.2⟩
  exact nextVerdictThreeDrop hp hw.2.1 hw.2.2 (shrink hw.2.1 bu) (shrink hw.2.2 bv) ord lt

theorem First428.next_two_lower {n : ℕ} (h : First428 n) : first428Lower + 2 ≤ n := by
  obtain ⟨w, hw, step, fail⟩ := h.witness
  by_contra! lt
  have hi : first428Step * n < first428E + 6/2^109 :=
    (first428_mono (Nat.le_of_lt_succ lt)).trans_lt (by decide +kernel)
  exact fail _ le_rfl (compactDyadic_next_three_verdict (by decide) hi hw step)

theorem compactDyadic_428_through_next {p : ℕ} (hp : 428 ≤ p) {c : ℚ}
    (hi : c < first428E + 6/2^109) : compactDyadicAgrees p c := by
  obtain ⟨n, h, _⟩ := compactDyadic_first428
  have next : first428E + 6/2^109 = first428Step * (↑(first428Lower + 2 : ℕ) : ℚ) :=
    by decide +kernel
  exact h.below (hi.trans_le (next.le.trans (first428_mono h.next_two_lower))) hp

private theorem nextVerdictFiveBudget {r x y : ℚ} (lo : 4/2^109 ≤ r)
    (total : x + y ≤ 1/2^299) (fixed : -69/20 ≤ 2*x/r) : 2*y/r ≤ 7/2 := by
  have pos : 0 < r := lt_of_lt_of_le (by decide +kernel) lo
  have bound : 2*(x+y) < r/20 :=
    (mul_le_mul_of_nonneg_left total (by decide : (0 : ℚ) ≤ 2)).trans_lt
      (lt_of_lt_of_le (by decide +kernel) (div_le_div_of_nonneg_right lo (by decide)))
  rw [le_div_iff₀ pos] at fixed
  rw [div_le_iff₀ pos]
  linarith only [fixed, bound]

-- The fixed neighbors x,y come from the endpoint with a small field.
private theorem nextVerdictFivePositive {r T a s d A t D x y : ℚ}
    (step : r = 5/2^109 ∧ T = 51922968585348276285304963292202)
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
    compactDyadic_fiveNext_centers step hx.1 hy.1 hs.1 ht.1 hx.2 hy.2 hs.2 ht.2
      lt small fixed pos
  have motion := compactDyadic_fiveNext_motion step ha.1 hd.1 hA.1 hD.1 ha.2 hd.2 hA.2 hD.2 oa od
    ⟨lo, hi⟩ ⟨ij, cap⟩
  obtain ⟨k, K, n, X, ik, kK, top, hn, hx, hx', layout⟩ := motion (by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inl ⟨near, nextVerdictFiveBudget loStep (by rw [add_comm, sub_add_sub_cancel]; exact total) floor⟩
    · exact .inr ⟨near, nextVerdictFiveBudget loStep (by rw [sub_add_sub_cancel]; exact total) floor⟩)
  have cert := compactDyadic_fiveNext_certificate step ⟨lo, hi⟩ ik ⟨kK, top⟩ hn hx hx'
  rcases layout with ⟨rfl, rfl, rfl, rfl, same⟩ | ⟨rfl, rfl, rfl, rfl⟩
  · exact gap.not_gt (cert.1 same)
  · exact gap.not_gt cert.2

-- Reflect only the exact problem, swapping endpoints to retain the signed gap.
private theorem nextVerdictFiveSigned {r T a s d A t D x y : ℚ}
    (step : r = 5/2^109 ∧ T = 51922968585348276285304963292202)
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
  rcases compactDyadic_fiveNext_sign step hs.1 ht.1 fields.1.2 fields.2.2
      hs.2 ht.2 lt small fixed with pos | neg
  · exact nextVerdictFivePositive step loStep ha hd hA hD hs ht oa od lt pos side small fields.1 fields.2 fixed gap
  have flip {z : ℚ} (hz : MarginState z ∧ |z| ≤ T) :
      MarginState (-z) ∧ |-z| ≤ T := by
    simpa [MarginState, DyadicField] using hz
  have reflect (l b z L B R : ℚ) :
      H Paper.localFlux r (-z,-b,-l) - H Paper.localFlux r (-R,-B,-L) =
      H Paper.localFlux r (L,B,R) - H Paper.localFlux r (l,b,z) := by
    rw [highGeom_reflect r (l,b,z), highGeom_reflect r (L,B,R), neg_sub_neg]
  refine nextVerdictFivePositive step loStep (flip hD) (flip hA) (flip hd) (flip ha) (flip ht) (flip hs)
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

private theorem nextVerdictFiveGrid {c : ℚ} {z : Triple ℚ} {x : ℚ}
    (hi : c < first428E + 4/2^109) (hz : CompactDyadicStates z)
    (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : 5/2^109*|x| ≤ c) :
    MarginState x ∧ |x| ≤ 51922968585348276285304963292202 := by
  have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
  exact ⟨field, (ext427_grid (q := 1) (n := 51922968585348276285304963292202)
    (S := 51922968585348276285304963292202) (h := 1) (r := 5/2^109)
    ⟨0, rfl⟩ (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (hi.trans_le (by decide +kernel)) field b).1⟩

private theorem nextVerdictHalf {r T c : ℚ} {z : Triple ℚ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (hi : c < first428E + 4/2^109) (hz : CompactDyadicStates z)
    (box : inBox r c z) : inBox r (first428E + 3/2^110) z := by
  obtain ⟨n, hr, top, large, last, next⟩ :
      ∃ n : ℕ, 0 < r ∧ T*2 = n ∧ 10^32/(2*2) < T-1/2 ∧
        r*T ≤ first428E + 3/2^110 ∧ first428E + 4/2^109 ≤ r*(T+1/2) := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨74175669407640394693292804703145, by decide +kernel⟩
    · exact ⟨57692187317053640317005514769113, by decide +kernel⟩
  have coord {x : ℚ} (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : r*|x| ≤ c) :
      r*|x| ≤ first428E + 3/2^110 := by
    have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
    have fit := ext427_grid (q := 2) (n := n) (S := T) (h := 1/2)
      ⟨1, rfl⟩ hr (by decide +kernel) (by decide +kernel) top large (hi.trans_le next) field b
    exact (mul_le_mul_of_nonneg_left fit.1 hr.le).trans last
  exact ⟨coord (by simp) box.1, coord (by simp) box.2.1, coord (by simp) box.2.2⟩

private theorem nextVerdictWide {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (hi : c < first428E + 4/2^109) (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_contra bad
  have cap := hi.le.trans (by decide +kernel : first428E + 4/2^109 ≤ 13/32)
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
      have signed := nextVerdictFiveSigned (T := 51922968585348276285304963292202)
        (x := z.1) (y := z.2.2) ⟨rfl, rfl⟩ lo
        (nextVerdictFiveGrid hi hu (by simp) bu.1) (nextVerdictFiveGrid hi hu (by simp) bu.2.2)
        (nextVerdictFiveGrid hi hv (by simp) bv.1) (nextVerdictFiveGrid hi hv (by simp) bv.2.2)
        (nextVerdictFiveGrid hi hu (by simp) bu.2.1) (nextVerdictFiveGrid hi hv (by simp) bv.2.1)
        ord.1 ord.2.2 lt
      rcases endpoint with rfl | rfl
      · exact signed (.inl ⟨rfl, rfl⟩) (small.imp_right (Or.imp_right Or.inr)) near
      · exact signed (.inr ⟨rfl, rfl⟩) (small.imp_right Or.inr) near
    obtain ⟨T, grid⟩ : ∃ T : ℚ,
        (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
        (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2) := by
      rcases rest.resolve_left six with seven | other
      · exact ⟨_, .inl ⟨seven, rfl⟩⟩
      · exact ⟨_, .inr ⟨other.resolve_right eleven, rfl⟩⟩
    exact bad (verdict79Wide hr hu hv (by decide +kernel :
      first428E + 3/2^110 < first428E + first428Step) lo
      (nextVerdictHalf grid hi hu bu) (nextVerdictHalf grid hi hv bv) ord lt)
  by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
  · exact loss hv right (fun eq => bad (by rw [same, eq])) (.inr rfl)
  · exact loss hu left same (.inl rfl)

theorem compactDyadic_427_through_next {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428E + 4/2^109) : compactDyadicAgrees p c := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_428_through_next (Nat.succ_le_of_lt high) (hi.trans_le (by decide +kernel))
  intro w hw
  by_cases three : w.lam = first428Step
  · exact compactDyadic_next_three_verdict le_rfl (hi.trans_le (by decide +kernel)) hw three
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
  exact nextVerdictWide hw.1 hw.2.1 hw.2.2 hi ((highArithStep hw.1 large).resolve_left three)
    bu bv ord lt

theorem compactDyadic_427_at_simultaneous {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 3/2^109) :=
  compactDyadic_427_through_next hp (by decide +kernel)

theorem compactDyadic_427_cutoff_through_next {c : ℚ} (hi : c < first428E + 4/2^109) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_through_next hp hi⟩

theorem compactDyadic_427_mem_through_next {c : ℚ} (hi : c < first428E + 4/2^109) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_through_next le_rfl hi⟩

theorem compactDyadic_427_bracket_through_next {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428E + 4/2^109) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : first428E + 4/2^109 ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem_through_next hi)⟩

theorem compactDyadic_427_asymmetric_bracket_through_next {c : ℚ} (lo : asymmetricGuard ≤ c)
    (hi : c < first428E + 4/2^109) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 427 := by
  have half : first428E + 4/2^109 ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_asymmetric_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem_through_next hi)⟩

end NumSpec.Edge
