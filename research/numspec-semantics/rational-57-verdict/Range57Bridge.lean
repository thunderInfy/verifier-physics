namespace NumSpec.Edge

private theorem r57BridgeFar {s t y Y R T : ℚ}
    (width : R < T ∧ T < R+20000000) (big : 20000000 ≤ T)
    (lt : s < t) (top : t ≤ T) (ord : y ≤ Y) (lo : -s ≤ y) (hi : Y < -T+20000000) :
    |y| ≤ s ∧ |Y| ≤ t ∧ |(-y)-R| ≤ 20000000 ∧ |(-Y)-R| ≤ 20000000 := by
  have neg : Y ≤ 0 := by linarith only [hi, big]
  rw [abs_of_nonpos (ord.trans neg), abs_of_nonpos neg, abs_le, abs_le]
  exact ⟨neg_le.mp lo, by linarith only [lo, ord, lt],
    ⟨by linarith only [ord, hi, width.1], by linarith only [lo, lt, top, width.2]⟩,
    ⟨by linarith only [hi, width.1], by linarith only [lo, ord, lt, top, width.2]⟩⟩

/-- A signed gap bounds the centers and the ordered motion of both neighbors. -/
theorem compactDyadic_57_bridge {a d A D s t k r R T : ℚ}
    (step : k = 5 ∨ k = 7) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3081006/k)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bA : |A| ≤ T) (bD : |D| ≤ T)
    (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (oa : a ≤ A) (od : d ≤ D)
    (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |d| < 5/4 ∨ |A| < 5/4 ∨ |t| < 5/4 ∨ |D| < 5/4)
    (gap : H Paper.localFlux r (A,t,D) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    (0 < s ∨ t < 0) ∧
    (0 < s →
      |k*(s-R)| ≤ 3090000 ∧ |k*(t-R)| ≤ 3090000 ∧
      (|a| ≤ s ∧ |d| ≤ s) ∧ (|A| ≤ t ∧ |D| ≤ t) ∧
      ∃ (C y Y : ℚ) (X n e : ℤ), 0 ≤ n ∧
        C ≤ (t-s)*(5*3090000/k-3*(t-s)) ∧ (319 : ℚ)*n ≤ 100*k*C ∧
        |(-y)-R| ≤ 20000000 ∧ |(-Y)-R| ≤ 20000000 ∧
        |(X : ℚ)/2^106| ≤ 2 ∧ |((X : ℚ)+n)/2^106| ≤ 2 ∧
        (e = -1 → y = Y) ∧
        ((e = -1 ∧ a = (X : ℚ)/2^106 ∧ d = y ∧ A = ((X : ℚ)+n)/2^106 ∧ D = Y) ∨
         (e = 1 ∧ a = y ∧ d = (X : ℚ)/2^106 ∧ A = Y ∧ D = ((X : ℚ)+n)/2^106))) := by
  have rp : 0 < r := by
    rw [hr]
    rcases step with rfl | rfl <;> norm_num
  -- Freeze both neighbors at one endpoint that contains a small field.
  obtain ⟨x, y, hx, hy, bx, by', sm, side⟩ :
      ∃ x y : ℚ, MarginState x ∧ MarginState y ∧ |x| ≤ T ∧ |y| ≤ T ∧
        (|x| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |y| < 5/4) ∧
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
  refine ⟨compactDyadic_57_sign step hr hR hT hs ht bx by' bs bt lt sm fixed, ?_⟩
  intro pos
  let C := 2*(h (x,s,y) - h (x,t,y) + 1/2^299)/r
  obtain ⟨low, cs, ct, cap, quad, near⟩ :=
    compactDyadic_57_centers step hr hR hT hx hy hs ht bx by' bs bt lt sm fixed pos
  -- The rest of the gap pays for motion at the opposite center.
  have pay {u v c : ℚ} (w : ℚ) (bound : u-v ≤ c) :
      2*(u-w)/r ≤ 2*(v-w+c)/r ∧ 2*(w-v)/r ≤ 2*(w-u+c)/r := by
    constructor <;> apply div_le_div_of_nonneg_right _ rp.le <;> linarith only [bound]
  have motion := compactDyadic_57_motion step hr hR hT ha hd hA hD hs low lt oa od (C := C) cap
  obtain ⟨X, n, nn, price, p, q, orient⟩ := motion (by
    rcases side with ⟨xa, yd⟩ | ⟨xA, yD⟩
    · subst x y
      exact .inl ⟨near, (pay (h (a,t,d)) gap).1⟩
    · subst x y
      exact .inr ⟨near, (pay (h (A,s,D)) gap).2⟩)
  have constants : (R < T ∧ T < R+20000000) ∧ 20000000 ≤ T := by
    rw [hT, hR]
    rcases step with rfl | rfl <;> decide +kernel
  have two : 2 ≤ s := by linarith only [constants.2, low]
  have far := fun {u v : ℚ} => r57BridgeFar (y := u) (Y := v) constants.1 constants.2 lt
    ((le_abs_self t).trans bt)
  refine ⟨cs, ct, ?_⟩
  rcases orient with ⟨ex, ez, lo, hi, same⟩ | ⟨ex, ez, lo, hi⟩
  · obtain ⟨l, u, ny, nY⟩ := far od lo hi
    exact ⟨⟨ex.symm ▸ p.trans two, l⟩, ⟨ez.symm ▸ q.trans (two.trans lt.le), u⟩,
      C, d, D, X, n, -1, nn, quad, price, ny, nY, p, q, fun _ => same,
      .inl ⟨rfl, ex, rfl, ez, rfl⟩⟩
  · obtain ⟨l, u, ny, nY⟩ := far oa lo hi
    exact ⟨⟨l, ex.symm ▸ p.trans two⟩, ⟨u, ez.symm ▸ q.trans (two.trans lt.le)⟩,
      C, a, A, X, n, 1, nn, quad, price, ny, nY, p, q, by norm_num,
      .inr ⟨rfl, rfl, ex, rfl, ez⟩⟩

end NumSpec.Edge
