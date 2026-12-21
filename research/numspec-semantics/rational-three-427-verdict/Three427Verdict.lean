namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
private theorem three427RedScalar {x y a b : ℚ}
    (ea : |a-x| ≤ 1/2^323) (eb : |b-y| ≤ 1/2^323)
    (ga : ∃ i : ℤ, a * 2^321 = (i : ℚ)) (gb : ∃ j : ℤ, b * 2^321 = (j : ℚ))
    (bad : ¬ (b < a ↔ y < x)) : (-2 : ℚ)/2^323 ≤ y-x ∧ y-x < 0 := by
  have close := (abs_le.mp (threeLocGap ea eb bad)).2
  refine ⟨?_, sub_neg.mpr ?_⟩
  · rw [← neg_sub, neg_div, neg_le_neg_iff]
    exact close.trans (by decide +kernel)
  by_contra rise
  have drop : b < a := by
    by_contra h
    exact bad (iff_of_false h rise)
  obtain ⟨i, hi⟩ := ga
  obtain ⟨j, hj⟩ := gb
  have pos : (0 : ℚ) < 2^321 := by decide +kernel
  have lt := mul_lt_mul_of_pos_right drop pos
  rw [hi, hj] at lt
  have step : 1/2^321 ≤ a-b := by
    rw [div_le_iff₀ pos, sub_mul, hi, hj]
    have ji : j < i := by exact_mod_cast lt
    exact_mod_cast (show (1 : ℤ) ≤ i-j by omega)
  have gap : (1 : ℚ)/2^323 + 1/2^323 < 1/2^321 := by decide +kernel
  exact gap.not_ge (step.trans (by
    linarith only [le_of_not_gt rise, (abs_le.mp ea).2, (abs_le.mp eb).1]))

private theorem three427RedField {u : Triple ℚ} (hu : CompactDyadicStates u)
    {x : ℚ} (mem : x ∈ [u.1,u.2.1,u.2.2])
    (bound : first428Step * |x| ≤ first428Step*((first428Lower : ℚ)+1027000)) :
    MarginState x ∧ |x| ≤ (first428Lower : ℚ)+1027000 :=
  ⟨⟨(hu.1 x mem).1, (hu.1 x mem).2, hu.2 x mem⟩,
    le_of_mul_le_mul_left bound (by decide +kernel : 0 < first428Step)⟩

-- The same bounds cover the frozen endpoint and both endpoints after motion.
private theorem three427RedEnd {a b d x y T K : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (hu : CompactDyadicStates (a,b,d))
    (bu : inBox first428Step (first428Step*T) (a,b,d))
    (low : (first428Lower : ℚ)-K < b) (small : |x| ≤ 3)
    (far : y < -T+11*K) (speed : |y| ≤ b)
    (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x)) :
    let h := H Paper.localFlux first428Step (a,b,d)
    let z := HRounded 427 Paper.localFlux first428Step (a,b,d)
    |z-h| ≤ 1/2^323 ∧ (∃ n : ℤ, z * 2^321 = (n : ℚ)) ∧ (z ≠ h → |x| < 5/4) := by
  subst T K
  let B : ℚ := 2^106
  have lo : 1066*B/1000 ≤ b :=
    le_trans (by decide +kernel) low.le
  have hi : b ≤ 1067*B/1000 := (le_abs_self b).trans
    ((three427RedField hu (x := b) (by simp) bu.2.1).2.trans (by decide +kernel))
  have fy : 1066*B/1000 ≤ -y :=
    le_trans (by decide +kernel) (neg_le_neg far.le)
  have big : 10^32/2 < 1066*B/1000 := by decide +kernel
  have my : MarginState y := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (three427RedField hu (by simp) bu.2.2).1
    · exact (three427RedField hu (by simp) bu.1).1
  have ib := three427Geom_int (three427RedField hu (x := b) (by simp) bu.2.1).1
    (big.trans_le (lo.trans (le_abs_self b)))
  have iy := three427Geom_int my (big.trans_le (fy.trans (neg_le_abs y)))
  refine compactDyadic_three427_endpoint (B := B) rfl hu ib iy ⟨lo, hi⟩
    ⟨fy, (neg_le_abs y).trans (speed.trans hi)⟩ small speed side ?_
  obtain ⟨right, left, diff⟩ := compactDyadic_three427_faces hu bu
  rw [right, left, diff]

private theorem three427RedMotion {a s d A t D T K C : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (hu : CompactDyadicStates (a,s,d)) (hv : CompactDyadicStates (A,t,D))
    (bu : inBox first428Step (first428Step*T) (a,s,d))
    (bv : inBox first428Step (first428Step*T) (A,t,D))
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t)
    (bad : ¬ (HRounded 427 Paper.localFlux first428Step (A,t,D) <
      HRounded 427 Paper.localFlux first428Step (a,s,d) ↔
      H Paper.localFlux first428Step (A,t,D) < H Paper.localFlux first428Step (a,s,d)))
    (low : (first428Lower : ℚ)-K < s) (cap : C < 3*K^2) :
    let h := H Paper.localFlux first428Step
    let near := fun x y : ℚ => (|x| < 5/4 ∧ y < -T+7*K ∧ |y| ≤ s) ∨
      (|y| < 5/4 ∧ x < -T+7*K ∧ |x| ≤ s)
    ((near a d ∧ 2*(h (A,t,D) - h (a,t,d))/first428Step ≤ C) ∨
     (near A D ∧ 2*(h (A,s,D) - h (a,s,d))/first428Step ≤ C)) →
    (-2 : ℚ)/2^323 ≤ h (A,t,D) - h (a,s,d) ∧ h (A,t,D) - h (a,s,d) < 0 ∧
      (|a| < 5/4 ∨ |d| < 5/4 ∨ |A| < 5/4 ∨ |D| < 5/4) := by
  intro h near hyp
  have small : |a| < 5/4 ∨ |d| < 5/4 ∨ |A| < 5/4 ∨ |D| < 5/4 := by
    rcases hyp with ⟨l | r, _⟩ | ⟨l | r, _⟩
    · exact .inl l.1
    · exact .inr (.inl r.1)
    · exact .inr (.inr (.inl l.1))
    · exact .inr (.inr (.inr r.1))
  have field {u : Triple ℚ} (hz : CompactDyadicStates u) (z : ℚ)
      (mem : z ∈ [u.1,u.2.1,u.2.2]) : MarginState z :=
    ⟨(hz.1 z mem).1, (hz.1 z mem).2, hz.2 z mem⟩
  obtain ⟨X, n, _, _, left, right, layout⟩ :=
    compactDyadic_three_range_motion hk htop
      (field hu a (by simp)) (field hu d (by simp)) (field hv A (by simp))
      (field hv D (by simp)) (field hu s (by simp)) low lt oa od cap hyp
  have bounds {y Y : ℚ} (le : y ≤ Y) (lo : -s ≤ y) (hi : Y < -T+11*K) :
      |y| ≤ s ∧ |Y| ≤ t := by
    have neg : -T+11*K < 0 := by rw [htop, hk]; decide +kernel
    have pos := lt_trans (by rw [hk]; decide +kernel : (0 : ℚ) < (first428Lower : ℚ)-K) low
    exact ⟨abs_le.mpr ⟨lo, le.trans (hi.trans (neg.trans pos)).le⟩,
      abs_le.mpr ⟨(neg_le_neg lt.le).trans (lo.trans le), (hi.trans (neg.trans (pos.trans lt))).le⟩⟩
  suffices drop : (-2 : ℚ)/2^323 ≤ h (A,t,D) - h (a,s,d) ∧ h (A,t,D) - h (a,s,d) < 0 from
    ⟨drop.1, drop.2, small⟩
  rcases layout with ⟨ha, hA, lo, hi, _⟩ | ⟨hd, hD, lo, hi⟩
  · rw [← ha] at left
    rw [← hA] at right
    obtain ⟨p, q⟩ := bounds od lo hi
    obtain ⟨eu, gu, _⟩ := three427RedEnd hk htop hu bu low left
      (od.trans_lt hi) p (.inl ⟨rfl, rfl⟩)
    obtain ⟨ev, gv, _⟩ := three427RedEnd hk htop hv bv (low.trans lt) right hi q (.inl ⟨rfl, rfl⟩)
    exact three427RedScalar eu ev gu gv bad
  · rw [← hd] at left
    rw [← hD] at right
    obtain ⟨p, q⟩ := bounds oa lo hi
    obtain ⟨eu, gu, _⟩ := three427RedEnd hk htop hu bu low left
      (oa.trans_lt hi) p (.inr ⟨rfl, rfl⟩)
    obtain ⟨ev, gv, _⟩ := three427RedEnd hk htop hv bv (low.trans lt) right hi q (.inr ⟨rfl, rfl⟩)
    exact three427RedScalar eu ev gu gv bad

-- Freeze both neighbors of one changed update. The other update pays the motion cost.
private theorem three427RedForward {a s d A t D : ℚ}
    (hu : CompactDyadicStates (a,s,d)) (hv : CompactDyadicStates (A,t,D))
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) (a,s,d))
    (bv : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) (A,t,D))
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t)
    (bad : ¬ (HRounded 427 Paper.localFlux first428Step (A,t,D) <
      HRounded 427 Paper.localFlux first428Step (a,s,d) ↔
      H Paper.localFlux first428Step (A,t,D) < H Paper.localFlux first428Step (a,s,d))) :
    let Δ := H Paper.localFlux first428Step (A,t,D) - H Paper.localFlux first428Step (a,s,d)
    t < 0 ∨ ((-2 : ℚ)/2^323 ≤ Δ ∧ Δ < 0 ∧
      (|a| < 5/4 ∨ |d| < 5/4 ∨ |A| < 5/4 ∨ |D| < 5/4)) := by
  let K : ℚ := 1027000
  let T := (first428Lower : ℚ)+K
  let h := H Paper.localFlux first428Step
  let z := HRounded 427 Paper.localFlux first428Step
  have hr : 0 < first428Step := by decide +kernel
  have gap : |h (A,t,D) - h (a,s,d)| ≤ 64/2^323 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_three427_arith hu bu).1
      (compactDyadic_three427_arith hv bv).1 bad).trans (by decide +kernel)
  have total := (abs_le.mp gap).2
  obtain ⟨x, b, y, side, ne⟩ :
      ∃ x b y : ℚ, ((x = a ∧ b = s ∧ y = d) ∨ (x = A ∧ b = t ∧ y = D)) ∧
        z (x,b,y) ≠ h (x,b,y) := by
    by_cases same : z (a,s,d) = h (a,s,d)
    · refine ⟨_, _, _, .inr ⟨rfl, rfl, rfl⟩, fun eq => bad ?_⟩
      change z (A,t,D) < z (a,s,d) ↔ h (A,t,D) < h (a,s,d)
      rw [same, eq]
    · exact ⟨_, _, _, .inl ⟨rfl, rfl, rfl⟩, same⟩
  obtain ⟨hz, bz, sb, bt, fixed⟩ :
      CompactDyadicStates (x,b,y) ∧ inBox first428Step (first428Step*T) (x,b,y) ∧
      s ≤ b ∧ (b = s ∨ b = t) ∧ h (x,t,y) - h (x,s,y) ≤ 64/2^323 := by
    rcases side with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
    · exact ⟨hu, bu, le_rfl, .inl rfl, (sub_le_sub (highGeom_outer hr oa od) le_rfl).trans total⟩
    · exact ⟨hv, bv, lt.le, .inr rfl, (sub_le_sub le_rfl (highGeom_outer hr oa od)).trans total⟩
  have small : |x| < 5/2 ∨ |s| < 5/2 ∨ |t| < 5/2 ∨ |y| < 5/2 := by
    rcases (compactDyadic_three427_arith hz bz).2 ne with l | c | r
    · exact .inl l
    · rcases bt with rfl | rfl
      · exact .inr (.inl c)
      · exact .inr (.inr (.inl c))
    · exact .inr (.inr (.inr r))
  have hx := three427RedField hz (x := x) (by simp) bz.1
  have hy := three427RedField hz (x := y) (by simp) bz.2.2
  have hs := three427RedField hu (x := s) (by simp) bu.2.1
  have ht := three427RedField hv (x := t) (by simp) bv.2.1
  rcases compactDyadic_three427_sign (K := K) (T := T) rfl rfl hs.1 ht.1
      hx.2 hy.2 hs.2 ht.2 lt small fixed with pos | neg
  · right
    obtain ⟨low, cap, near⟩ := compactDyadic_three427_centers (K := K) (T := T) rfl rfl
      hx.1 hy.1 hs.1 ht.1 hx.2 hy.2 hs.2 ht.2 lt small fixed pos
    have sharp : (|x| < 5/4 ∧ y < -T+7*K ∧ |y| ≤ s) ∨
        (|y| < 5/4 ∧ x < -T+7*K ∧ |x| ≤ s) := by
      have widen : -T+7*K < -T+11*K := by decide +kernel
      rcases near with ⟨l, far, speed⟩ | ⟨r, far, speed⟩
      · have endpt := three427RedEnd (K := K) (T := T) rfl rfl hz bz (low.trans_le sb)
          (l.le.trans (by decide +kernel)) (far.trans widen) (speed.trans sb) (.inl ⟨rfl, rfl⟩)
        exact .inl ⟨endpt.2.2 ne, far, speed⟩
      · have endpt := three427RedEnd (K := K) (T := T) rfl rfl hz bz (low.trans_le sb)
          (r.le.trans (by decide +kernel)) (far.trans widen) (speed.trans sb) (.inr ⟨rfl, rfl⟩)
        exact .inr ⟨endpt.2.2 ne, far, speed⟩
    apply three427RedMotion (K := K) (T := T) rfl rfl hu hv bu bv oa od lt bad low cap
    rcases side with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
    · refine .inl ⟨sharp, div_le_div_of_nonneg_right
        (mul_le_mul_of_nonneg_left ?_ (by decide : (0 : ℚ) ≤ 2)) hr.le⟩
      rw [← sub_le_iff_le_add', sub_sub_sub_cancel_right]
      exact total
    · refine .inr ⟨sharp, div_le_div_of_nonneg_right
        (mul_le_mul_of_nonneg_left ?_ (by decide : (0 : ℚ) ≤ 2)) hr.le⟩
      rw [← sub_le_iff_le_add', sub_sub_sub_cancel_left]
      exact total
  · exact .inl neg

theorem compactDyadic_three427_reduction {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u)
    (bv : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (bad : ¬ (HRounded 427 Paper.localFlux first428Step v < HRounded 427 Paper.localFlux first428Step u ↔
      H Paper.localFlux first428Step v < H Paper.localFlux first428Step u)) :
    let Δ := H Paper.localFlux first428Step v - H Paper.localFlux first428Step u
    (-2 : ℚ)/2^323 ≤ Δ ∧ Δ < 0 ∧
      (|u.1| < 5/4 ∨ |u.2.2| < 5/4 ∨ |v.1| < 5/4 ∨ |v.2.2| < 5/4) := by
  rcases three427RedForward hu hv bu bv ord.1 ord.2.2 lt bad with neg | done
  · have flip {z : Triple ℚ} (hz : CompactDyadicStates z)
        (bz : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) z) :
        CompactDyadicStates (-z.2.2,-z.2.1,-z.1) ∧
        inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) (-z.2.2,-z.2.1,-z.1) := by
      constructor
      · obtain ⟨hc, hd⟩ := hz
        simp [CompactDyadicStates, CompactStates, DyadicField] at hc hd ⊢
        exact ⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩
      · simp only [inBox, abs_neg]
        exact ⟨bz.2.2, bz.2.1, bz.1⟩
    obtain ⟨ru, ub⟩ := flip hu bu
    obtain ⟨rv, vb⟩ := flip hv bv
    have reflected := three427RedForward rv ru vb ub (neg_le_neg ord.2.2)
      (neg_le_neg ord.1) (neg_lt_neg lt) (by
        rw [compactDyadic_three427_reflect hu bu, compactDyadic_three427_reflect hv bv,
          highGeom_reflect, highGeom_reflect, neg_lt_neg_iff, neg_lt_neg_iff]
        exact bad)
    rcases reflected with impossible | drop
    · exact ((neg_pos.mpr (lt.trans neg)).not_gt impossible).elim
    rw [highGeom_reflect, highGeom_reflect, neg_sub_neg] at drop
    refine ⟨drop.1, drop.2.1, ?_⟩
    rcases drop.2.2 with h | h | h | h <;> rw [abs_neg] at h
    · exact .inr (.inr (.inr h))
    · exact .inr (.inr (.inl h))
    · exact .inr (.inl h)
    · exact .inl h
  · exact done

private theorem three427Box {c : ℚ} {z : Triple ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (hz : CompactDyadicStates z) (box : inBox first428Step c z) :
    inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) z := by
  have coord {x : ℚ} (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : first428Step*|x| ≤ c) :
      first428Step*|x| ≤ first428Step*((first428Lower : ℚ)+1027000) := by
    have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
    have hr : 0 < first428Step := by decide +kernel
    have fit := ext427_grid (q := 1) (n := first428Lower + 1027000)
      (S := (first428Lower : ℚ)+1027000) (h := 1) ⟨0, rfl⟩ hr
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (hi.trans_le (by decide +kernel)) field b
    exact mul_le_mul_of_nonneg_left fit.1 hr.le
  exact ⟨coord (by simp) box.1, coord (by simp) box.2.1, coord (by simp) box.2.2⟩

private theorem three427V {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u)
    (bv : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux first428Step v < HRounded 427 Paper.localFlux first428Step u ↔
    H Paper.localFlux first428Step v < H Paper.localFlux first428Step u := by
  by_contra bad
  obtain ⟨lo, neg, outer⟩ := compactDyadic_three427_reduction hu hv bu bv ord lt bad
  obtain ⟨x, y, side, small⟩ : ∃ x y : ℚ,
      ((x = u.1 ∧ y = u.2.2) ∨ (x = v.1 ∧ y = v.2.2)) ∧ (|x| < 5/4 ∨ |y| < 5/4) := by
    rw [← or_assoc] at outer
    rcases outer with left | right
    · exact ⟨_, _, .inl ⟨rfl, rfl⟩, left⟩
    · exact ⟨_, _, .inr ⟨rfl, rfl⟩, right⟩
  exact lo.not_gt (compactDyadic_three_range_signed
    (three427RedField hu (by simp) bu.1) (three427RedField hu (by simp) bu.2.2)
    (three427RedField hv (by simp) bv.1) (three427RedField hv (by simp) bv.2.2)
    (three427RedField hu (by simp) bu.2.1) (three427RedField hv (by simp) bv.2.1)
    ord.1 ord.2.2 lt side small (sub_neg.mp neg)).2.2

theorem compactDyadic_three427_verdict {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) {w : Witness}
    (hw : CompactDyadicWitness w) (step : w.lam = first428Step) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_428_through_range (Nat.succ_le_of_lt high) hi w hw
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  rw [step] at bu bv ⊢
  exact three427V hw.2.1 hw.2.2 (three427Box hi hw.2.1 bu) (three427Box hi hw.2.2 bv) ord lt

private theorem jointBox {r c : ℚ} {z : Triple ℚ}
    (step : r = 5/2^109 ∨ r = 7/2^109)
    (hi : c < first428E + 15/2^110) (hz : CompactDyadicStates z)
    (box : inBox r c z) : inBox r (first428E + 4/2^109) z := by
  obtain ⟨q, n, S, h, grid, hr, hq, mesh, top, large, last, next⟩ :
      ∃ (q n : ℕ) (S h : ℚ), (∃ j : ℕ, q = 2^j) ∧ 0 < r ∧ 0 < (q : ℚ) ∧
        h*q = 1 ∧ S*q = n ∧ 10^32/(2*q) < S-h ∧
        r*S ≤ first428E + 4/2^109 ∧ first428E + 15/2^110 ≤ r*(S+h) := by
    rcases step with rfl | rfl
    · exact ⟨1, 51922968585348276285304963292202, 51922968585348276285304963292202,
        1, ⟨0, rfl⟩, by decide +kernel⟩
    · exact ⟨2, 74175669407640394693292804703146, 74175669407640394693292804703146/2,
        1/2, ⟨1, rfl⟩, by decide +kernel⟩
  have coord {x : ℚ} (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : r*|x| ≤ c) :
      r*|x| ≤ first428E + 4/2^109 := by
    have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
    have fit := ext427_grid grid hr hq mesh top large (hi.trans_le next) field b
    exact (mul_le_mul_of_nonneg_left fit.1 hr.le).trans last
  exact ⟨coord (by simp) box.1, coord (by simp) box.2.1, coord (by simp) box.2.2⟩

private theorem jointWide {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (nine : r ≠ 9/2^109)
    (hi : c < first428E + 15/2^110) (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_contra bad
  have cap := hi.le.trans (by decide +kernel : first428E + 15/2^110 ≤ 13/32)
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
    have other : r = 5/2^109 ∨ r = 7/2^109 :=
      step.imp_right fun h => (h.resolve_left six).resolve_right (not_or.mpr ⟨nine, eleven⟩)
    exact bad (sevenNextWide hr hu hv (by decide +kernel :
      first428E + 4/2^109 < first428E + 6/2^109) lo
      (jointBox other hi hu bu) (jointBox other hi hv bv) ord lt)
  by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
  · exact loss hv right (fun eq => bad (by rw [same, eq])) (.inr rfl)
  · exact loss hu left same (.inl rfl)

theorem compactDyadic_427_through_joint {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428E + 15/2^110) : compactDyadicAgrees p c := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_428_through_range (Nat.succ_le_of_lt high) (hi.trans_le (by decide +kernel))
  intro w hw
  by_cases three : w.lam = first428Step
  · exact compactDyadic_three427_verdict le_rfl (hi.trans_le (by decide +kernel)) hw three
  by_cases nine : w.lam = 9/2^109
  · exact compactDyadic_next_nine_verdict (hi.le.trans (by decide +kernel)) hw nine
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
  exact jointWide hw.1 hw.2.1 hw.2.2 nine hi ((highArithStep hw.1 large).resolve_left three)
    bu bv ord lt

theorem compactDyadic_427_at_joint {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 6/2^109) :=
  compactDyadic_427_through_joint hp (by decide +kernel)

theorem compactDyadic_427_joint_cutoff {c : ℚ} (hi : c < first428E + 15/2^110) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_through_joint hp hi⟩

theorem compactDyadic_427_joint_mem {c : ℚ} (hi : c < first428E + 15/2^110) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_through_joint le_rfl hi⟩

theorem compactDyadic_427_joint_bracket {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428E + 15/2^110) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : first428E + 15/2^110 ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_joint_mem hi)⟩

theorem compactDyadic_427_joint_asym_bracket {c : ℚ} (lo : asymmetricGuard ≤ c)
    (hi : c < first428E + 15/2^110) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 427 := by
  have half : first428E + 15/2^110 ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_asymmetric_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_joint_mem hi)⟩

end NumSpec.Edge
