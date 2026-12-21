namespace NumSpec.Edge

/-- The common guard bounds each field for every integer step from three onward. -/
theorem compactDyadic_424_box {k : ℤ} {r c R T x : ℚ}
    (kl : 3 ≤ k) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+3081006/(k : ℚ))
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ))
    (box : r*|x| ≤ c) : |x| ≤ T := by
  have kp : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have rp : 0 < r := by rw [hr]; positivity
  have scale : r*T = (16*2^106/5 + 3081006)/2^109 := by
    rw [hr, hT, hR]
    field_simp
  apply le_of_mul_le_mul_left _ rp
  rw [scale]
  exact box.trans (hi.trans (by decide +kernel)).le

/-- A small signed gap localizes positive centers and bounds ordered neighbor motion. -/
theorem compactDyadic_424_bridge {a d A D s t k r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3081006/k)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bA : |A| ≤ T) (bD : |D| ≤ T)
    (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (oa : a ≤ A) (od : d ≤ D)
    (small : |a| < 5 ∨ |s| < 5 ∨ |d| < 5 ∨ |A| < 5 ∨ |t| < 5 ∨ |D| < 5)
    (gap : H Paper.localFlux r (A,t,D) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    (0 < s ∨ t < 0) ∧
    (0 < s →
      |k*(s-R)| ≤ 3090000 ∧ |k*(t-R)| ≤ 3090000 ∧
      (|a| ≤ s ∧ |d| ≤ s) ∧ (|A| ≤ t ∧ |D| ≤ t) ∧
      ∃ (C y Y : ℚ) (X n e : ℤ), 0 ≤ n ∧
        C ≤ (t-s)*(5*3090000/k-3*(t-s)) ∧ (319 : ℚ)*n ≤ 100*k*C ∧
        |(-y)-R| ≤ 20000000 ∧ |(-Y)-R| ≤ 20000000 ∧
        |(X : ℚ)/2^106| ≤ 6 ∧ |((X : ℚ)+n)/2^106| ≤ 6 ∧
        y ≤ Y ∧ (e = -1 → y = Y) ∧
        ((e = -1 ∧ a = (X : ℚ)/2^106 ∧ d = y ∧ A = ((X : ℚ)+n)/2^106 ∧ D = Y) ∨
         (e = 1 ∧ a = y ∧ d = (X : ℚ)/2^106 ∧ A = Y ∧ D = ((X : ℚ)+n)/2^106))) := by
  have kp : 0 < k := by linarith only [kl]
  have rp : 0 < r := by rw [hr]; positivity
  -- Freeze both neighbors at one endpoint that contains a small field.
  obtain ⟨x, y, hx, hy, bx, by', sm, side⟩ :
      ∃ x y : ℚ, MarginState x ∧ MarginState y ∧ |x| ≤ T ∧ |y| ≤ T ∧
        (|x| < 5 ∨ |s| < 5 ∨ |t| < 5 ∨ |y| < 5) ∧
        ((x = a ∧ y = d) ∨ (x = A ∧ y = D)) := by
    rcases small with h | h | h | h | h | h
    · exact ⟨a, d, ha, hd, ba, bd, .inl h, .inl ⟨rfl, rfl⟩⟩
    · exact ⟨a, d, ha, hd, ba, bd, .inr (.inl h), .inl ⟨rfl, rfl⟩⟩
    · exact ⟨a, d, ha, hd, ba, bd, .inr (.inr (.inr h)), .inl ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bA, bD, .inl h, .inr ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bA, bD, .inr (.inr (.inl h)), .inr ⟨rfl, rfl⟩⟩
    · exact ⟨A, D, hA, hD, bA, bD, .inr (.inr (.inr h)), .inr ⟨rfl, rfl⟩⟩
  let h := H Paper.localFlux r
  have fixed : h (x,t,y) - h (x,s,y) ≤ 1/2^299 := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (sub_le_sub (highGeom_outer (b := t) rp oa od) le_rfl).trans gap
    · exact (sub_le_sub le_rfl (highGeom_outer (b := s) rp oa od)).trans gap
  refine ⟨compactDyadic_424_sign kl ku hr hR hT hs ht bx by' bs bt lt sm fixed, ?_⟩
  intro pos
  let C := 2*(h (x,s,y) - h (x,t,y) + 1/2^299)/r
  obtain ⟨low, cs, ct, cap, quad, near⟩ :=
    compactDyadic_424_centers kl ku hr hR hT hx hy hs ht bx by' bs bt lt sm fixed pos
  -- The rest of the gap pays for motion at the opposite center.
  have pay {u v c : ℚ} (w : ℚ) (bound : u-v ≤ c) :
      2*(u-w)/r ≤ 2*(v-w+c)/r ∧ 2*(w-v)/r ≤ 2*(w-u+c)/r := by
    constructor <;> apply div_le_div_of_nonneg_right _ rp.le <;> linarith only [bound]
  have motion := compactDyadic_424_motion kl ku hr hR hT ha hd hA hD hs low lt oa od (C := C) cap
  obtain ⟨X, n, nn, price, p, q, orient⟩ := motion (by
    rcases side with ⟨xa, yd⟩ | ⟨xA, yD⟩
    · subst x y
      exact .inl ⟨near, (pay (h (a,t,d)) gap).1⟩
    · subst x y
      exact .inr ⟨near, (pay (h (A,s,D)) gap).2⟩)
  have width : R < T ∧ T < R+20000000 := by
    rw [hT, lt_add_iff_pos_right, add_lt_add_iff_left, div_lt_iff₀ kp]
    exact ⟨by positivity, by linarith only [kl]⟩
  have big : 20000000 ≤ T := by
    apply le_trans _ width.1.le
    rw [hR, le_div_iff₀ (by positivity)]
    linarith only [ku]
  have six : 6 ≤ s := by linarith only [big, low]
  have far {u v : ℚ} (ord : u ≤ v) (lo : -s ≤ u) (hi : v < -T+16000000) :=
    r57BridgeFar width big lt ((le_abs_self t).trans bt) ord lo (by linarith only [hi])
  refine ⟨cs, ct, ?_⟩
  rcases orient with ⟨ex, ez, lo, hi, same⟩ | ⟨ex, ez, lo, hi⟩
  · obtain ⟨l, u, ny, nY⟩ := far od lo hi
    exact ⟨⟨ex.symm ▸ p.trans six, l⟩, ⟨ez.symm ▸ q.trans (six.trans lt.le), u⟩,
      C, d, D, X, n, -1, nn, quad, price, ny, nY, p, q, od, fun _ => same,
      .inl ⟨rfl, ex, rfl, ez, rfl⟩⟩
  · obtain ⟨l, u, ny, nY⟩ := far oa lo hi
    exact ⟨⟨l, ex.symm ▸ p.trans six⟩, ⟨u, ez.symm ▸ q.trans (six.trans lt.le)⟩,
      C, a, A, X, n, 1, nn, quad, price, ny, nY, p, q, oa, by norm_num,
      .inr ⟨rfl, rfl, ex, rfl, ez⟩⟩

end NumSpec.Edge
