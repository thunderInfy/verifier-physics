namespace NumSpec.Edge

private theorem r405NormReflect {p : ℕ} (hp : 405 ≤ p) (r : ℚ) (u : Triple ℚ) :
    HRounded p Paper.localFlux r (-u.2.2,-u.2.1,-u.1) =
      -HRounded p Paper.localFlux r u := by
  change RN p (-u.2.1 - center214J p r (-u.2.2) (-u.2.1) (-u.1)) =
    -RN p (u.2.1 - center214J p r u.1 u.2.1 u.2.2)
  rw [verdict214_reflect (by omega), neg_sub_neg, ← neg_sub, (RN_roundLaw p (by omega)).1]

private theorem r405NormBridge {k r c R T : ℚ} {u v : Triple ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+89/(20*k))
    (hi : c ≤ spurious406Guard)
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox r c u) (bv : inBox r c v) (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (small : |u.1| < 6000 ∨ |u.2.1| < 6000 ∨ |u.2.2| < 6000 ∨
      |v.1| < 6000 ∨ |v.2.1| < 6000 ∨ |v.2.2| < 6000)
    (gap : H Paper.localFlux r v - H Paper.localFlux r u ≤ 1/2^293) :
    (0 < u.2.1 ∨ v.2.1 < 0) ∧
    (0 < u.2.1 →
      ∃ (y Y : ℚ) (X n e : ℤ), T-6010 < u.2.1 ∧
        (|u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) ∧
        (|v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) ∧
        -u.2.1 ≤ y ∧ y ≤ Y ∧ Y < -T+9010 ∧ (e = -1 → y = Y) ∧
        0 ≤ n ∧ |(X : ℚ)/2^106| ≤ 6001 ∧ |((X : ℚ)+n)/2^106| ≤ 6001 ∧
        ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
         (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106))) := by
  have big := (r405Geom_range kl ku hR hT).1
  have kp : 0 < k := by linarith only [kl]
  have rp : 0 < r := by rw [hr]; positivity
  have edge : r*T = spurious406Guard := by
    calc
      r*T = (64*2^106+89)/(20*2^109) := by rw [hr, hT, hR]; field_simp; ring
      _ = spurious406Guard := by decide +kernel
  have bound {z : ℚ} (b : r*|z| ≤ c) : |z| ≤ T :=
    le_of_mul_le_mul_left (b.trans (hi.trans_eq edge.symm)) rp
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
        (|x| < 6000 ∨ |s| < 6000 ∨ |t| < 6000 ∨ |y| < 6000) ∧
        ((x = a ∧ y = d) ∨ (x = A ∧ y = D)) := by
    rcases small with h | h | h | h | h | h
    · exact ⟨a, d, ha, hd, bound bu.1, bound bu.2.2, .inl h, .inl ⟨rfl, rfl⟩⟩
    · exact ⟨a, d, ha, hd, bound bu.1, bound bu.2.2, .inr (.inl h), .inl ⟨rfl, rfl⟩⟩
    · exact ⟨a, d, ha, hd, bound bu.1, bound bu.2.2, .inr (.inr (.inr h)), .inl ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bound bv.1, bound bv.2.2, .inl h, .inr ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bound bv.1, bound bv.2.2, .inr (.inr (.inl h)), .inr ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bound bv.1, bound bv.2.2, .inr (.inr (.inr h)), .inr ⟨rfl, rfl⟩⟩
  let h := H Paper.localFlux r
  have fixed : h (x,t,y) - h (x,s,y) ≤ 1/2^293 := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (sub_le_sub (highGeom_outer (b := t) rp oa od) le_rfl).trans gap
    · exact (sub_le_sub le_rfl (highGeom_outer (b := s) rp oa od)).trans gap
  obtain ⟨sign, positive⟩ := compactDyadic_405_geometry kl ku hr hR hT hx hy hs ht
    bx by' (bound bu.2.1) (bound bv.2.1) lt sm fixed
  refine ⟨sign, ?_⟩
  intro pos
  obtain ⟨low, _, cap, near⟩ := positive pos
  -- Motion at the opposite center uses the slack in the frozen gap.
  have pay {p q z : ℚ} (w : ℚ) (b : p-q ≤ z) :
      2*(p-w)/r ≤ 2*(q-w+z)/r ∧ 2*(w-q)/r ≤ 2*(w-p+z)/r := by
    constructor <;> apply div_le_div_of_nonneg_right _ rp.le <;> linarith only [b]
  have motion := compactDyadic_405_motion kl ku hr hR hT ha hd hA hD hs low lt oa od cap
  obtain ⟨X, n, nn, p, q, orient⟩ := motion (by
    rcases side with ⟨xa, yd⟩ | ⟨xA, yD⟩
    · subst x y
      exact .inl ⟨near, (pay (h (a,t,d)) gap).1⟩
    · subst x y
      exact .inr ⟨near, (pay (h (A,s,D)) gap).2⟩)
  have size : 6001 ≤ s := by linarith only [big, low]
  have far {z Z : ℚ} (le : z ≤ Z) (lo : -s ≤ z) (top : Z < -T+9010) :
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

/-- A disagreement through the closed guard requires an ordered pair near the positive edge. -/
theorem compactDyadic_405_normalize {p : ℕ} (hp : 405 ≤ p) {c : ℚ} (hi : c ≤ spurious406Guard)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    ∃ (k : ℤ) (u v : Triple ℚ) (y Y : ℚ) (X n e : ℤ),
      let r := (k : ℚ)/2^109
      let R := 16*2^106/(5*(k : ℚ))
      let T := R+89/(20*(k : ℚ))
      let G := H Paper.localFlux r v - H Paper.localFlux r u
      3 ≤ k ∧ k ≤ 53687091 ∧ (k % 2 = 1 ∨ k = 4) ∧
      CompactDyadicStates u ∧ CompactDyadicStates v ∧
      inBox r c u ∧ inBox r c v ∧ ordered u v ∧
      0 < u.2.1 ∧ T-6010 < u.2.1 ∧ u.2.1 < v.2.1 ∧
      (|u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) ∧
      (|v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) ∧
      -u.2.1 ≤ y ∧ y ≤ Y ∧ Y < -T+9010 ∧ (e = -1 → y = Y) ∧
      0 ≤ n ∧ |(X : ℚ)/2^106| ≤ 6001 ∧ |((X : ℚ)+n)/2^106| ≤ 6001 ∧
      ((e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106)) ∧
      |G| < 1/2^293 ∧ (k : ℚ)*|G| < 15000/2^306 ∧
      ¬ (H Paper.localFlux r v < H Paper.localFlux r u ↔
        HRounded p Paper.localFlux r v < HRounded p Paper.localFlux r u) := by
  obtain ⟨k, z, kl, ku, parity, scale, ⟨_, hu, hv⟩, bu, bv, ord, lt, small, gap, weighted, diff⟩ :=
    compactDyadic_405_reduce hp hi hw bad
  let r := (k : ℚ)/2^109
  let R := 16*2^106/(5*(k : ℚ))
  let T := R+89/(20*(k : ℚ))
  rw [scale] at bu bv gap weighted diff
  have bridge {u v : Triple ℚ} (h : CompactDyadicStates u) (g : CompactDyadicStates v) :=
    r405NormBridge (k := (k : ℚ)) (r := r) (R := R) (T := T)
      (by exact_mod_cast kl) (by exact_mod_cast ku) rfl rfl rfl hi h g
  have upper := (abs_le.mp gap.le).2
  obtain ⟨sign, positive⟩ := bridge hu hv bu bv ord lt small upper
  rcases sign with up | down
  · obtain ⟨y, Y, X, n, e, low, su, sv, lo, le, top, same, nn, a, b, side⟩ := positive up
    exact ⟨k, z.u, z.v, y, Y, X, n, e, kl, ku, parity, hu, hv, bu, bv, ord, up, low, lt,
      su, sv, lo, le, top, same, nn, a, b, side, gap, weighted, diff⟩
  -- Reflection reverses order. Swapping endpoints restores the signed gap.
  obtain ⟨hu', bu'⟩ := r424NormFlip hu bu
  obtain ⟨hv', bv'⟩ := r424NormFlip hv bv
  let u := (-z.v.2.2,-z.v.2.1,-z.v.1)
  let v := (-z.u.2.2,-z.u.2.1,-z.u.1)
  have ord' : ordered u v := ⟨neg_le_neg ord.2.2, neg_le_neg ord.2.1, neg_le_neg ord.1⟩
  have up : 0 < u.2.1 := neg_pos.mpr down
  have signed : H Paper.localFlux r v - H Paper.localFlux r u =
      H Paper.localFlux r z.v - H Paper.localFlux r z.u := by
    rw [highGeom_reflect r z.u, highGeom_reflect r z.v, neg_sub_neg]
  have flipped := bridge hv' hu' bv' bu' ord' (neg_lt_neg lt)
    (by simpa only [abs_neg, or_assoc, or_left_comm, or_comm] using small)
    (signed.trans_le upper)
  obtain ⟨y, Y, X, n, e, low, su, sv, lo, le, top, same, nn, a, b, side⟩ := flipped.2 up
  refine ⟨k, u, v, y, Y, X, n, e, kl, ku, parity, hv', hu', bv', bu', ord', up, low,
    neg_lt_neg lt, su, sv, lo, le, top, same, nn, a, b, side, ?_, ?_, ?_⟩
  · rw [signed]
    exact gap
  · rw [signed]
    exact weighted
  · rw [highGeom_reflect r z.u, highGeom_reflect r z.v,
      r405NormReflect hp r z.u, r405NormReflect hp r z.v, neg_lt_neg_iff, neg_lt_neg_iff]
    exact diff

end NumSpec.Edge
