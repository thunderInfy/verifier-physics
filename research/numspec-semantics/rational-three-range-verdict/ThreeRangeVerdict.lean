namespace NumSpec.Edge

-- Both layouts give the same obstruction once the fields are on their integer grids.
private theorem threeRVUnit {u v : Triple ℚ} {a b c d n X e : ℤ}
    (low : -1027000 < a) (lt : a < b) (top : b ≤ 1027000)
    (np : 0 ≤ n) (nt : n < 3*1027000^2)
    (cost : 1066*n ≤ 1000*(b-a)*(5*1027000+5-3*(b-a)))
    (small : |X| ≤ 3*2^106)
    (hu : u.2.1 = (first428Lower : ℚ)+a) (hv : v.2.1 = (first428Lower : ℚ)+b)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (fixed : e = -1 → d = c)
    (side :
      let x := (X : ℚ)/2^106
      let x' := ((X : ℚ)+n)/2^106
      let y := (c : ℚ) - first428Lower
      let y' := (d : ℚ) - first428Lower
      (e = -1 ∧ u.1 = x ∧ u.2.2 = y ∧ v.1 = x' ∧ v.2.2 = y') ∨
      (e = 1 ∧ u.1 = y ∧ u.2.2 = x ∧ v.1 = y' ∧ v.2.2 = x'))
    (drop : H Paper.localFlux first428Step v < H Paper.localFlux first428Step u) :
    H Paper.localFlux first428Step v - H Paper.localFlux first428Step u < -2/2^323 := by
  by_contra! close
  let B : ℤ := 2^106
  let h := b-a
  let m := d-c
  let Q := h*B-e*n
  let A := 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n
  let R := 5*h^2+n^2*(A+e*h*(22+15*(a+b)))
  have hp : 0 < h := sub_pos.mpr lt
  have zero : e = -1 → m = 0 := fun he => sub_eq_zero.mpr (fixed he)
  dsimp only at side
  have sign := side.imp And.left And.left
  obtain ⟨gap, pos⟩ := compactDyadic_three_range_unit (B := B) (h := h) (m := m)
    (Q := Q) (A := A) (X := X) (c := c) rfl rfl rfl np zero rfl rfl hu hv su sv
    (by simpa only [B, Int.cast_pow, Int.cast_ofNat] using side) ⟨close, sub_neg.mpr drop⟩
  have bound := compactDyadic_three_range_size (K := 1027000) (B := B) (R := R)
    (Q := Q) (A := A) (a := a) (b := b) rfl rfl hp (by unfold h; omega) np nt cost
    sign (abs_le.mpr (by omega)) (abs_le.mpr (by unfold h; omega)) small rfl rfl (by rw [gap]; decide)
  exact compactDyadic_three_range_obstruction (X := X) (c := c) (a := a) (b := b)
    (A := A) rfl rfl rfl hp pos sign zero rfl rfl rfl bound gap

private theorem threeRVGap {u v : Triple ℚ} {f g W : ℚ} {n X e : ℤ}
    (low : (first428Lower : ℚ)-1027000 < u.2.1)
    (lt : u.2.1 < v.2.1) (top : v.2.1 ≤ (first428Lower : ℚ)+1027000)
    (hs : MarginState u.2.1) (ht : MarginState v.2.1)
    (hf : MarginState f) (hg : MarginState g)
    (lf : 2^106 ≤ -f) (lg : 2^106 ≤ -g)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (np : 0 ≤ n) (cost : (1066 : ℚ)*n ≤ 1000*W) (cap : W < 3*1027000^2)
    (quad : W < (v.2.1-u.2.1)*(5*1027000+5-3*(v.2.1-u.2.1)))
    (small : |(X : ℚ)/2^106| ≤ 3)
    (fixed : e = -1 → g = f)
    (side :
      let x := (X : ℚ)/2^106
      let x' := ((X : ℚ)+n)/2^106
      (e = -1 ∧ u.1 = x ∧ u.2.2 = f ∧ v.1 = x' ∧ v.2.2 = g) ∨
      (e = 1 ∧ u.1 = f ∧ u.2.2 = x ∧ v.1 = g ∧ v.2.2 = x'))
    (drop : H Paper.localFlux first428Step v < H Paper.localFlux first428Step u) :
    H Paper.localFlux first428Step v - H Paper.localFlux first428Step u < -2/2^323 := by
  have offset {z : ℚ} (hz : MarginState z) (big : (first428Lower : ℚ)-1027000 < z) :
      ∃ i : ℤ, z = (first428Lower : ℚ)+i := by
    obtain ⟨j, eq⟩ := compactDyadic_three_range_int hz
      ((lt_of_le_of_lt (by decide +kernel) big).trans_le (le_abs_self _))
    exact ⟨j-first428Lower, by rw [eq, Int.cast_sub, Int.cast_natCast]; ring⟩
  have far {z : ℚ} (hz : MarginState z) (big : 2^106 ≤ -z) :
      ∃ i : ℤ, z = (i : ℚ)-first428Lower := by
    obtain ⟨j, eq⟩ := compactDyadic_three_range_int hz
      (lt_of_lt_of_le (by decide +kernel) (big.trans (neg_le_abs _)))
    exact ⟨j+first428Lower, by rw [eq, Int.cast_add, Int.cast_natCast]; ring⟩
  obtain ⟨a, ha⟩ := offset hs low
  obtain ⟨b, hb⟩ := offset ht (low.trans lt)
  obtain ⟨c, hc⟩ := far hf lf
  obtain ⟨d, hd⟩ := far hg lg
  have ab : a < b := by exact_mod_cast (show (a : ℚ) < b by linarith only [ha, hb, lt])
  have na : -1027000 < a := by exact_mod_cast (show (-1027000 : ℚ) < a by linarith only [low, ha])
  have nb : b ≤ 1027000 := by exact_mod_cast (show (b : ℚ) ≤ 1027000 by linarith only [top, hb])
  have nt : (n : ℚ) < 3*1027000^2 := by linarith only [cost, cap]
  have eq : v.2.1-u.2.1 = (b : ℚ)-a := by rw [ha, hb, add_sub_add_left_eq_sub]
  rw [eq] at quad
  have bound : (1066 : ℚ)*n ≤ 1000*(b-a : ℚ)*(5*1027000+5-3*(b-a : ℚ)) := by
    linarith only [cost, quad]
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106), div_le_iff₀ (by positivity)] at small
  refine threeRVUnit (e := e) (c := c) (d := d) (X := X) na ab nb np
    (by exact_mod_cast nt) (by exact_mod_cast bound) (by exact_mod_cast small) ha hb su sv ?_ ?_ drop
  · intro he
    exact_mod_cast (show (d : ℚ) = c by linarith only [fixed he, hc, hd])
  · rw [hc, hd] at side
    exact side

private theorem threeRVPos {l s d L t D x y : ℚ}
    (hl : MarginState l ∧ |l| ≤ (first428Lower : ℚ)+1027000)
    (hd : MarginState d ∧ |d| ≤ (first428Lower : ℚ)+1027000)
    (hL : MarginState L ∧ |L| ≤ (first428Lower : ℚ)+1027000)
    (hD : MarginState D ∧ |D| ≤ (first428Lower : ℚ)+1027000)
    (hs : MarginState s ∧ |s| ≤ (first428Lower : ℚ)+1027000)
    (ht : MarginState t ∧ |t| ≤ (first428Lower : ℚ)+1027000)
    (ol : l ≤ L) (od : d ≤ D) (lt : s < t)
    (side : (x = l ∧ y = d) ∨ (x = L ∧ y = D))
    (small : |x| < 5/4 ∨ |y| < 5/4)
    (drop : H Paper.localFlux first428Step (L,t,D) < H Paper.localFlux first428Step (l,s,d))
    (pos : 0 < s)
    (hx : MarginState x ∧ |x| ≤ (first428Lower : ℚ)+1027000)
    (hy : MarginState y ∧ |y| ≤ (first428Lower : ℚ)+1027000)
    (frozen : H Paper.localFlux first428Step (x,t,y) < H Paper.localFlux first428Step (x,s,y)) :
    |H Paper.localFlux first428Step (l,s,d)| < 2^106 ∧
    |H Paper.localFlux first428Step (L,t,D)| < 2^106 ∧
    H Paper.localFlux first428Step (L,t,D) - H Paper.localFlux first428Step (l,s,d) <
      -2/2^323 := by
  let T := (first428Lower : ℚ)+1027000
  let F := H Paper.localFlux first428Step
  let W := 2*(F (x,s,y)-F (x,t,y))/first428Step
  obtain ⟨low, _, quad, cap, near⟩ := compactDyadic_three_range_centers (K := 1027000)
    rfl rfl hx.1 hy.1 hs.1 hx.2 hy.2 hs.2 ht.2 lt small frozen pos
  have motion := compactDyadic_three_range_motion (T := T) rfl rfl
    hl.1 hd.1 hL.1 hD.1 hs.1 low lt ol od cap
  have rate : 0 < first428Step := by decide +kernel
  obtain ⟨X, n, np, cost, sm, sm', layout⟩ := motion (by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inl ⟨near, div_le_div_of_nonneg_right
        (mul_le_mul_of_nonneg_left (sub_le_sub drop.le le_rfl) (by decide)) rate.le⟩
    · exact .inr ⟨near, div_le_div_of_nonneg_right
        (mul_le_mul_of_nonneg_left (sub_le_sub_left drop.le _) (by decide)) rate.le⟩)
  have top := (le_abs_self t).trans ht.2
  have base : (2 : ℚ)^106 < s := lt_trans (by decide +kernel) low
  have ceiling : T ≤ 11*2^106/10 := by decide +kernel
  have outer : (2 : ℚ)^106 < T-11*1027000 := by decide +kernel
  have tiny : (3 : ℚ) ≤ 2^106/10 := by decide +kernel
  have speed : (3 : ℚ) ≤ s := le_trans (by decide +kernel) base.le
  have far {z : ℚ} (lo : -s ≤ z) (hi : z < -T+11*1027000) :
      |z| ≤ s ∧ 2^106 ≤ -z ∧ -z ≤ 11*2^106/10 := by
    have big : 2^106 ≤ -z := by linarith only [hi, outer]
    rw [abs_of_neg (by linarith only [big] : z < 0)]
    exact ⟨neg_le.mp lo, big, (neg_le.mp lo).trans (lt.le.trans (top.trans ceiling))⟩
  have sizeS : 2^106 ≤ s ∧ s ≤ 11*2^106/10 := ⟨base.le, lt.le.trans (top.trans ceiling)⟩
  have sizeT : 2^106 ≤ t ∧ t ≤ 11*2^106/10 := ⟨base.le.trans lt.le, top.trans ceiling⟩
  have gap {f g : ℚ} {e : ℤ} := threeRVGap (f := f) (g := g) (e := e) (u := (l,s,d)) (v := (L,t,D)) (W := W)
    (X := X) (n := n) low lt top hs.1 ht.1
  rcases layout with ⟨left, left', lo, hi, same⟩ | ⟨right, right', lo, hi⟩
  · have fd := far lo (od.trans_lt hi)
    have fD := far (lo.trans od) hi
    rw [← left] at sm
    rw [← left'] at sm'
    refine ⟨(compactDyadic_three_range_endpoint rfl sizeS (.inl ⟨sm.trans tiny, fd.2⟩)).1,
      (compactDyadic_three_range_endpoint rfl sizeT (.inl ⟨sm'.trans tiny, fD.2⟩)).1, ?_⟩
    exact gap (e := -1) hd.1 hD.1 fd.2.1 fD.2.1 ⟨sm.trans speed, fd.1⟩
      ⟨sm'.trans (speed.trans lt.le), fD.1.trans lt.le⟩ np cost cap quad (left ▸ sm)
      (fun _ => same.symm) (.inl ⟨rfl, left, rfl, left', rfl⟩) drop
  · have fl := far lo (ol.trans_lt hi)
    have fL := far (lo.trans ol) hi
    rw [← right] at sm
    rw [← right'] at sm'
    refine ⟨(compactDyadic_three_range_endpoint rfl sizeS (.inr ⟨sm.trans tiny, fl.2⟩)).1,
      (compactDyadic_three_range_endpoint rfl sizeT (.inr ⟨sm'.trans tiny, fL.2⟩)).1, ?_⟩
    exact gap (e := 1) hl.1 hL.1 fl.2.1 fL.2.1 ⟨fl.1, sm.trans speed⟩
      ⟨fL.1.trans lt.le, sm'.trans (speed.trans lt.le)⟩ np cost cap quad (right ▸ sm)
      (fun h => by contradiction) (.inr ⟨rfl, rfl, right, rfl, right'⟩) drop

/-- Signed exact drop for a small neighbor at either endpoint. -/
theorem compactDyadic_three_range_signed {l s d L t D x y : ℚ}
    (hl : MarginState l ∧ |l| ≤ (first428Lower : ℚ)+1027000)
    (hd : MarginState d ∧ |d| ≤ (first428Lower : ℚ)+1027000)
    (hL : MarginState L ∧ |L| ≤ (first428Lower : ℚ)+1027000)
    (hD : MarginState D ∧ |D| ≤ (first428Lower : ℚ)+1027000)
    (hs : MarginState s ∧ |s| ≤ (first428Lower : ℚ)+1027000)
    (ht : MarginState t ∧ |t| ≤ (first428Lower : ℚ)+1027000)
    (ol : l ≤ L) (od : d ≤ D) (lt : s < t)
    (side : (x = l ∧ y = d) ∨ (x = L ∧ y = D))
    (small : |x| < 5/4 ∨ |y| < 5/4)
    (drop : H Paper.localFlux first428Step (L,t,D) < H Paper.localFlux first428Step (l,s,d)) :
    |H Paper.localFlux first428Step (l,s,d)| < 2^106 ∧
    |H Paper.localFlux first428Step (L,t,D)| < 2^106 ∧
    H Paper.localFlux first428Step (L,t,D) - H Paper.localFlux first428Step (l,s,d) <
      -2/2^323 := by
  have rate : 0 < first428Step := by decide +kernel
  have fields : (MarginState x ∧ |x| ≤ (first428Lower : ℚ)+1027000) ∧
      (MarginState y ∧ |y| ≤ (first428Lower : ℚ)+1027000) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨hl, hd⟩
    · exact ⟨hL, hD⟩
  have frozen : H Paper.localFlux first428Step (x,t,y) < H Paper.localFlux first428Step (x,s,y) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (highGeom_outer rate ol od).trans_lt drop
    · exact drop.trans_le (highGeom_outer rate ol od)
  rcases compactDyadic_three_range_sign (K := 1027000) rfl rfl fields.1.2 fields.2.2
      hs.2 ht.2 lt small frozen with pos | neg
  · exact threeRVPos hl hd hL hD hs ht ol od lt side small drop pos fields.1 fields.2 frozen
  have flip {z : ℚ} (hz : MarginState z ∧ |z| ≤ (first428Lower : ℚ)+1027000) :
      MarginState (-z) ∧ |-z| ≤ (first428Lower : ℚ)+1027000 := by
    simpa [MarginState, DyadicField] using hz
  have reflected : (-y = -D ∧ -x = -L) ∨ (-y = -d ∧ -x = -l) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
    · exact .inl ⟨rfl, rfl⟩
  have reflect (a b c : ℚ) : H Paper.localFlux first428Step (-c,-b,-a) =
      -H Paper.localFlux first428Step (a,b,c) := highGeom_reflect _ (a,b,c)
  obtain ⟨upper, lower, gap⟩ := threeRVPos
    (flip hD) (flip hL) (flip hd) (flip hl) (flip ht) (flip hs)
    (neg_le_neg od) (neg_le_neg ol) (neg_lt_neg lt) reflected
    (by simpa only [abs_neg] using small.symm)
    (by rw [reflect, reflect]; exact neg_lt_neg drop) (neg_pos.mpr neg)
    (flip fields.2) (flip fields.1) (by rw [reflect, reflect]; exact neg_lt_neg frozen)
  rw [reflect, abs_neg] at upper lower
  rw [reflect, reflect, neg_sub_neg] at gap
  exact ⟨lower, upper, gap⟩

-- Apply the error bound to the original states, including when both centers are negative.
private theorem threeRVDrop {u v : Triple ℚ} (hr : CompactDyadicStep first428Step)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u)
    (bv : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) v)
    (ord : ordered u v) (drop : H Paper.localFlux first428Step v < H Paper.localFlux first428Step u) :
    HRounded 428 Paper.localFlux first428Step v < HRounded 428 Paper.localFlux first428Step u := by
  have pos : 0 < first428Step := by decide +kernel
  rcases ord.2.1.eq_or_lt with same | lt
  · exact (drop.not_ge (exact_outer_mono pos ord same)).elim
  have half : first428Step*((first428Lower : ℚ)+1027000) ≤ 1/2 := by decide +kernel
  have boxU := guard_widen bu half
  have boxV := guard_widen bv half
  by_cases both : HRounded 428 Paper.localFlux first428Step u = H Paper.localFlux first428Step u ∧
      HRounded 428 Paper.localFlux first428Step v = H Paper.localFlux first428Step v
  · rw [both.1, both.2]
    exact drop
  have lo : 2/2^109 < first428Step := by decide +kernel
  obtain ⟨x, y, side, small⟩ :
      ∃ x y : ℚ, ((x = u.1 ∧ y = u.2.2) ∨ (x = v.1 ∧ y = v.2.2)) ∧
        (|x| < 5/4 ∨ |y| < 5/4) := by
    by_cases same : HRounded 428 Paper.localFlux first428Step u = H Paper.localFlux first428Step u
    · exact ⟨_, _, .inr ⟨rfl, rfl⟩,
        (compactDyadic_penultimate_arithmetic hr hv lo boxV (fun h => both ⟨same,h⟩)).2.1⟩
    · exact ⟨_, _, .inl ⟨rfl, rfl⟩, (compactDyadic_penultimate_arithmetic hr hu lo boxU same).2.1⟩
  have field {z : Triple ℚ} (hz : CompactDyadicStates z) {w : ℚ}
      (mem : w ∈ [z.1,z.2.1,z.2.2])
      (b : first428Step * |w| ≤ first428Step*((first428Lower : ℚ)+1027000)) :
      MarginState w ∧ |w| ≤ (first428Lower : ℚ)+1027000 :=
    ⟨⟨(hz.1 w mem).1, (hz.1 w mem).2, hz.2 w mem⟩, le_of_mul_le_mul_left b pos⟩
  obtain ⟨su, sv, gap⟩ := compactDyadic_three_range_signed
    (field hu (by simp) bu.1) (field hu (by simp) bu.2.2)
    (field hv (by simp) bv.1) (field hv (by simp) bv.2.2)
    (field hu (by simp) bu.2.1) (field hv (by simp) bv.2.1) ord.1 ord.2.2 lt side small drop
  have eu := (abs_le.mp (compactDyadic_three_range_error hu boxU su)).1
  have ev := (abs_le.mp (compactDyadic_three_range_error hv boxV sv)).2
  change H Paper.localFlux first428Step v - H Paper.localFlux first428Step u < -2/2^323 at gap
  rw [show (-2 : ℚ)/2^323 = -(1/2^323) - 1/2^323 by decide +kernel] at gap
  generalize (1 : ℚ)/2^323 = q at eu ev gap
  linarith only [eu, ev, gap]

theorem First428.range_lower {n : ℕ} (h : First428 n) : first428Lower + 1027001 ≤ n := by
  by_contra! lt
  obtain ⟨w, hw, step, all⟩ := h.missed
  have le : n ≤ first428Lower + 1027000 := Nat.le_of_lt_succ lt
  obtain ⟨hit, miss⟩ := all _ (first428_mono le)
  have hr : CompactDyadicStep first428Step := step ▸ hw.1
  simp only [check, decide_eq_true_iff, step, Nat.cast_add, Nat.cast_ofNat] at hit
  obtain ⟨pos, bu, bv, ord, drop⟩ := hit
  apply Bool.false_ne_true
  rw [← miss]
  simp only [checkRounded, decide_eq_true_iff, step, Nat.cast_add, Nat.cast_ofNat]
  exact ⟨pos, bu, bv, ord, threeRVDrop hr hw.2.1 hw.2.2 bu bv ord drop⟩

theorem compactDyadic_428_through_range {p : ℕ} (hp : 428 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) : compactDyadicAgrees p c := by
  obtain ⟨n, h, _⟩ := compactDyadic_first428
  exact h.below (hi.trans_le (first428_mono h.range_lower)) hp

end NumSpec.Edge
