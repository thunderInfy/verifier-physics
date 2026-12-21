namespace NumSpec.Edge

private theorem r423NormBridge {k r c R T : ℚ} {u v : Triple ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : R < T ∧ T ≤ R+41/(5*k))
    (hi : c ≤ r*T)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r c u) (bv : inBox r c v) (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : |u.1| < 10 ∨ |u.2.1| < 10 ∨ |u.2.2| < 10 ∨
      |v.1| < 10 ∨ |v.2.1| < 10 ∨ |v.2.2| < 10)
    (gap : H Paper.localFlux r v - H Paper.localFlux r u ≤ 1/2^299) :
    (0 < u.2.1 ∨ v.2.1 < 0) ∧
    (0 < u.2.1 →
      ∃ (y Y : ℚ) (X n e : ℤ), T-25 < u.2.1 ∧
        (|u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) ∧
        (|v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) ∧
        -u.2.1 ≤ y ∧ y ≤ Y ∧ Y < -T+50 ∧ (e = -1 → y = Y) ∧
        0 ≤ n ∧ |(X : ℚ)/2^106| ≤ 11 ∧ |((X : ℚ)+n)/2^106| ≤ 11 ∧
        ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
         (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106))) := by
  have big := (r423Geom_range kl ku hR hT).1
  have kp : 0 < k := by linarith only [kl]
  have rp : 0 < r := by rw [hr]; positivity
  have bound {z : ℚ} (b : r*|z| ≤ c) : |z| ≤ T :=
    le_of_mul_le_mul_left (b.trans hi) rp
  rcases u with ⟨a,s,d⟩
  rcases v with ⟨A,t,D⟩
  obtain ⟨oa, _, od⟩ := ord
  change s < t at lt
  change a ≤ A at oa
  change d ≤ D at od
  have ha : MarginState a := r57A hu (by simp)
  have hd : MarginState d := r57A hu (by simp)
  have hA : MarginState A := r57A hv (by simp)
  have hD : MarginState D := r57A hv (by simp)
  have hs : MarginState s := r57A hu (by simp)
  have ht : MarginState t := r57A hv (by simp)
  -- Freeze the two neighbors of an endpoint containing a small field.
  obtain ⟨x, y, hx, hy, bx, by', sm, side⟩ :
      ∃ x y : ℚ, MarginState x ∧ MarginState y ∧ |x| ≤ T ∧ |y| ≤ T ∧
        (|x| < 10 ∨ |s| < 10 ∨ |t| < 10 ∨ |y| < 10) ∧
        ((x = a ∧ y = d) ∨ (x = A ∧ y = D)) := by
    rcases small with h | h | h | h | h | h
    · exact ⟨a, d, ha, hd, bound bu.1, bound bu.2.2, .inl h, .inl ⟨rfl, rfl⟩⟩
    · exact ⟨a, d, ha, hd, bound bu.1, bound bu.2.2, .inr (.inl h), .inl ⟨rfl, rfl⟩⟩
    · exact ⟨a, d, ha, hd, bound bu.1, bound bu.2.2, .inr (.inr (.inr h)), .inl ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bound bv.1, bound bv.2.2, .inl h, .inr ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bound bv.1, bound bv.2.2, .inr (.inr (.inl h)), .inr ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bound bv.1, bound bv.2.2, .inr (.inr (.inr h)), .inr ⟨rfl, rfl⟩⟩
  let h := H Paper.localFlux r
  have fixed : h (x,t,y) - h (x,s,y) ≤ 1/2^299 := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (sub_le_sub (highGeom_outer (b := t) rp oa od) le_rfl).trans gap
    · exact (sub_le_sub le_rfl (highGeom_outer (b := s) rp oa od)).trans gap
  obtain ⟨sign, positive⟩ := r423Geom_common kl ku hr hR hT hx hy hs ht
    bx by' (bound bu.2.1) (bound bv.2.1) lt sm fixed
  refine ⟨sign, ?_⟩
  intro pos
  obtain ⟨low, _, cap, near⟩ := positive pos
  -- Motion at the opposite center uses the slack in the frozen gap.
  have pay {p q z : ℚ} (w : ℚ) (b : p-q ≤ z) :
      2*(p-w)/r ≤ 2*(q-w+z)/r ∧ 2*(w-q)/r ≤ 2*(w-p+z)/r := by
    constructor <;> apply div_le_div_of_nonneg_right _ rp.le <;> linarith only [b]
  have motion := r423MotionCommon kl ku hr hR hT ha hd hA hD hs low lt oa od cap
  obtain ⟨X, n, nn, p, q, orient⟩ := motion (by
    rcases side with ⟨xa, yd⟩ | ⟨xA, yD⟩
    · subst x y
      exact .inl ⟨near, (pay (h (a,t,d)) gap).1⟩
    · subst x y
      exact .inr ⟨near, (pay (h (A,s,D)) gap).2⟩)
  have size : 11 ≤ s := by linarith only [big, low]
  have far {z Z : ℚ} (le : z ≤ Z) (lo : -s ≤ z) (top : Z < -T+50) :
      |z| ≤ s ∧ |Z| ≤ t := by
    rw [abs_le, abs_le]
    constructor <;> constructor <;> linarith only [le, lo, top, big, size, lt]
  rcases orient with ⟨ex, ez, lo, top, same⟩ | ⟨ex, ez, lo, top⟩
  · obtain ⟨l, u⟩ := far od lo top
    exact ⟨d, D, X, n, -1, low, ⟨ex.symm ▸ p.trans size, l⟩,
      ⟨ez.symm ▸ q.trans (size.trans lt.le), u⟩, lo, od, top, fun _ => same, nn, p, q,
      .inl ⟨rfl, ex, rfl, ez, rfl⟩⟩
  · obtain ⟨l, u⟩ := far oa lo top
    exact ⟨a, A, X, n, 1, low, ⟨l, ex.symm ▸ p.trans size⟩,
      ⟨u, ez.symm ▸ q.trans (size.trans lt.le)⟩, lo, oa, top, by norm_num, nn, p, q,
      .inr ⟨rfl, rfl, ex, rfl, ez⟩⟩

-- Only the step limit, box offset and localization of a changed endpoint depend on precision.
private theorem r423NormCommon {p : ℕ} {K : ℤ} (offset : ℚ)
    (hp : 422 ≤ p) (limit : K ≤ 409) (hoff : 0 < offset ∧ offset ≤ 41)
    {c : ℚ} (half : c ≤ 1/2) (hi : c ≤ ((16*2^106+offset)/5)/2^109)
    {w : Witness} (hw : CompactDyadicWitness w)
    (localize : ∀ {u : Triple ℚ}, CompactDyadicStep w.lam → CompactDyadicStates u →
      2/2^109 < w.lam → inBox w.lam c u →
      HRounded p Paper.localFlux w.lam u ≠ H Paper.localFlux w.lam u →
      (∃ k : ℤ, 3 ≤ k ∧ k ≤ K ∧ w.lam = (k : ℚ)/2^109) ∧
        (|u.1| < 10 ∨ |u.2.1| < 10 ∨ |u.2.2| < 10))
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k : ℤ) (u v : Triple ℚ) (y Y : ℚ) (X n e : ℤ),
      let R := 16*2^106/(5*(k : ℚ))
      let T := R+offset/(5*(k : ℚ))
      3 ≤ k ∧ k ≤ K ∧ w.lam = (k : ℚ)/2^109 ∧
      CompactDyadicStates u ∧ CompactDyadicStates v ∧
      inBox w.lam c u ∧ inBox w.lam c v ∧
      T-25 < u.2.1 ∧ u.2.1 < v.2.1 ∧
      (|u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) ∧
      (|v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) ∧
      -u.2.1 ≤ y ∧ y ≤ Y ∧ Y < -T+50 ∧ (e = -1 → y = Y) ∧
      0 ≤ n ∧ |(X : ℚ)/2^106| ≤ 11 ∧ |((X : ℚ)+n)/2^106| ≤ 11 ∧
      ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) ∧
      ¬ (H Paper.localFlux w.lam v < H Paper.localFlux w.lam u ↔
        HRounded p Paper.localFlux w.lam v < HRounded p Paper.localFlux w.lam u) := by
  rw [ne_eq, Bool.eq_iff_iff] at bad
  simp only [checkRounded, check, decide_eq_true_iff] at bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  obtain ⟨hr, hu, hv⟩ := hw
  have bits : 214 ≤ p := by omega
  have lo : 2/2^109 < w.lam := by
    apply lt_of_not_ge
    intro low
    have boxU := highVerdict_box hu pos low
    have boxV := highVerdict_box hv pos low
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (w := w) bits le_rfl hu hv
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact diff (iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩))
  rcases ord.2.1.eq_or_lt with same | lt
  · exact (diff (iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono bits hu hv pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same)))).elim
  have gap : |H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_422_error hp hu pos (guard_widen bu half))
      (compactDyadic_422_error hp hv pos (guard_widen bv half)) diff).trans (by decide +kernel)
  obtain ⟨⟨k, kl, ku, scale⟩, small⟩ :
      (∃ k : ℤ, 3 ≤ k ∧ k ≤ K ∧ w.lam = (k : ℚ)/2^109) ∧
      (|w.u.1| < 10 ∨ |w.u.2.1| < 10 ∨ |w.u.2.2| < 10 ∨
       |w.v.1| < 10 ∨ |w.v.2.1| < 10 ∨ |w.v.2.2| < 10) := by
    by_cases eq : HRounded p Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.u
    · have ne : HRounded p Paper.localFlux w.lam w.v ≠ H Paper.localFlux w.lam w.v :=
        fun e => diff (by rw [eq, e])
      obtain ⟨steps, field⟩ := localize hr hv lo bv ne
      exact ⟨steps, .inr (.inr (.inr field))⟩
    · obtain ⟨steps, field⟩ := localize hr hu lo bu eq
      exact ⟨steps, field.imp_right (Or.imp_right Or.inl)⟩
  let R := 16*2^106/(5*(k : ℚ))
  let T := R+offset/(5*(k : ℚ))
  have lower : 3 ≤ (k : ℚ) := by exact_mod_cast kl
  have upper : (k : ℚ) ≤ 409 := by exact_mod_cast ku.trans limit
  have rangeT : R < T ∧ T ≤ R+41/(5*(k : ℚ)) := r423Geom_guard lower rfl hoff
  have box : c ≤ w.lam*T := by
    have kp : 0 < (k : ℚ) := by linarith only [lower]
    apply hi.trans_eq
    rw [scale]
    unfold T R
    rw [← add_div]
    field_simp
  have bridge {u v : Triple ℚ} (h : CompactDyadicStates u) (g : CompactDyadicStates v) :=
    r423NormBridge (k := (k : ℚ)) (R := R) (T := T)
      lower upper scale rfl rangeT box h g
  obtain ⟨sign, positive⟩ := bridge hu hv bu bv ord lt small (abs_le.mp gap).2
  rcases sign with up | down
  · obtain ⟨y, Y, X, n, e, low, su, sv, lo, le, top, same, nn, p, q, side⟩ := positive up
    exact ⟨k, w.u, w.v, y, Y, X, n, e, kl, ku, scale, hu, hv, bu, bv, low, lt, su, sv,
      lo, le, top, same, nn, p, q, side, fun h => diff h.symm⟩
  -- Negate and reverse each triple, then swap endpoints to preserve the strict tests.
  obtain ⟨hu', bu'⟩ := r424NormFlip hu bu
  obtain ⟨hv', bv'⟩ := r424NormFlip hv bv
  have flipped := bridge hv' hu' bv' bu'
    ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩ (neg_lt_neg lt)
    (by simpa only [abs_neg, or_assoc, or_left_comm, or_comm] using small)
    (by rw [highGeom_reflect w.lam w.u, highGeom_reflect w.lam w.v, neg_sub_neg]
        exact (abs_le.mp gap).2)
  obtain ⟨y, Y, X, n, e, low, su, sv, lo, le, top, same, nn, p, q, side⟩ :=
    flipped.2 (neg_pos.mpr down)
  refine ⟨k, (-w.v.2.2,-w.v.2.1,-w.v.1), (-w.u.2.2,-w.u.2.1,-w.u.1), y, Y, X, n, e,
    kl, ku, scale, hv', hu', bv', bu', low, neg_lt_neg lt, su, sv, lo, le, top, same,
    nn, p, q, side, ?_⟩
  rw [highGeom_reflect w.lam w.u, highGeom_reflect w.lam w.v,
    compactDyadic_422_reflect hp w.lam w.u, compactDyadic_422_reflect hp w.lam w.v,
    neg_lt_neg_iff, neg_lt_neg_iff]
  exact fun h => diff h.symm

/-- A verdict disagreement at the closed guard gives an ordered pair near the positive edge. -/
theorem compactDyadic_423_normalize {c : ℚ} (hi : c ≤ first428E + 2*first428Step)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded 423 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k : ℤ) (u v : Triple ℚ) (y Y : ℚ) (X n e : ℤ),
      let R := 16*2^106/(5*(k : ℚ))
      let T := R+41/(5*(k : ℚ))
      3 ≤ k ∧ k ≤ 204 ∧ w.lam = (k : ℚ)/2^109 ∧
      CompactDyadicStates u ∧ CompactDyadicStates v ∧
      inBox w.lam c u ∧ inBox w.lam c v ∧
      T-25 < u.2.1 ∧ u.2.1 < v.2.1 ∧
      (|u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) ∧
      (|v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) ∧
      -u.2.1 ≤ y ∧ y ≤ Y ∧ Y < -T+50 ∧ (e = -1 → y = Y) ∧
      0 ≤ n ∧ |(X : ℚ)/2^106| ≤ 11 ∧ |((X : ℚ)+n)/2^106| ≤ 11 ∧
      ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) ∧
      ¬ (H Paper.localFlux w.lam v < H Paper.localFlux w.lam u ↔
        HRounded 423 Paper.localFlux w.lam v < HRounded 423 Paper.localFlux w.lam u) :=
  r423NormCommon (p := 423) (K := 204) 41 (by decide) (by decide) (by decide +kernel)
    (hi.trans (by decide +kernel)) (hi.trans_eq (by decide +kernel)) hw
    (fun hr hu lo => compactDyadic_423_localize le_rfl hr hu lo hi) bad

/-- A verdict disagreement at the closed guard gives an ordered pair near the positive edge. -/
theorem compactDyadic_422_normalize {c : ℚ} (hi : c ≤ first428E + first428Step)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded 422 ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k : ℤ) (u v : Triple ℚ) (y Y : ℚ) (X n e : ℤ),
      let R := 16*2^106/(5*(k : ℚ))
      let T := R+26/(5*(k : ℚ))
      3 ≤ k ∧ k ≤ 409 ∧ w.lam = (k : ℚ)/2^109 ∧
      CompactDyadicStates u ∧ CompactDyadicStates v ∧
      inBox w.lam c u ∧ inBox w.lam c v ∧
      T-25 < u.2.1 ∧ u.2.1 < v.2.1 ∧
      (|u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) ∧
      (|v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) ∧
      -u.2.1 ≤ y ∧ y ≤ Y ∧ Y < -T+50 ∧ (e = -1 → y = Y) ∧
      0 ≤ n ∧ |(X : ℚ)/2^106| ≤ 11 ∧ |((X : ℚ)+n)/2^106| ≤ 11 ∧
      ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) ∧
      ¬ (H Paper.localFlux w.lam v < H Paper.localFlux w.lam u ↔
        HRounded 422 Paper.localFlux w.lam v < HRounded 422 Paper.localFlux w.lam u) :=
  r423NormCommon (p := 422) (K := 409) 26 le_rfl (by decide) (by decide +kernel)
    (hi.trans (by decide +kernel)) (hi.trans_eq (by decide +kernel)) hw
    (fun hr hu lo => compactDyadic_422_localize le_rfl hr hu lo hi) bad

end NumSpec.Edge
