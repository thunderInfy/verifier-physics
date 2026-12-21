namespace NumSpec.Edge

-- The bound applies to every subinterval of the chosen neighbor motion.
private def threeRangeMotionBudget (C : ℚ) (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p q : ℚ, x ≤ p → q ≤ y →
    (if left then 2 * (eval q b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b q Paper.localFlux)) ≤ C

private theorem threeRangeMotionSplit {a d A D b C : ℚ} (oa : a ≤ A) (od : d ≤ D)
    (cost : 2 * (H Paper.localFlux first428Step (A,b,D) -
      H Paper.localFlux first428Step (a,b,d)) / first428Step ≤ C) :
    threeRangeMotionBudget C true b a A ∧ threeRangeMotionBudget C false b d D := by
  have pos : 0 < first428Step := by decide +kernel
  rw [div_le_iff₀ pos] at cost
  constructor
  · intro p q hp hq
    have lo := highGeom_outer (b := b) pos hp (le_refl d)
    have hi := highGeom_outer (b := b) pos hq od
    apply le_of_mul_le_mul_left _ pos
    simp only [H, ↓reduceIte] at lo hi cost ⊢
    linarith only [lo, hi, cost]
  · intro p q hp hq
    have lo := highGeom_outer (b := b) pos (le_refl a) hp
    have hi := highGeom_outer (b := b) pos oa hq
    apply le_of_mul_le_mul_left _ pos
    simp only [H, Bool.false_eq_true, ↓reduceIte] at lo hi cost ⊢
    linarith only [lo, hi, cost]

private theorem threeRangeMotionInside {left : Bool} {b x y p q C : ℚ}
    (cost : threeRangeMotionBudget C left b x y) (lo : x ≤ p) (hi : q ≤ y)
    (hp : |p| ≤ b) (hq : |q| ≤ b) :
    (q-p) * (b + if left then (p+q)/2 else -(p+q)/2) ≤ C := by
  have bound := cost p q lo hi
  have pos := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg pos, max_eq_left hp, max_eq_left hq,
      max_eq_right hp, max_eq_right hq, Bool.false_eq_true, ↓reduceIte] at bound ⊢ <;>
    linarith only [bound]

private theorem threeRangeMotionLocal {left : Bool} {b x y p q C : ℚ}
    (cost : threeRangeMotionBudget C left b x y) (big : 3 ≤ b)
    (lo : x ≤ p) (hi : q ≤ y) (ord : p ≤ q) (hp : |p| ≤ 3) (hq : |q| ≤ 3) :
    (q-p) * (b-3) ≤ C := by
  have bound := threeRangeMotionInside cost lo hi (hp.trans big) (hq.trans big)
  refine le_trans (mul_le_mul_of_nonneg_left ?_ (sub_nonneg.mpr ord)) bound
  obtain ⟨pl, pu⟩ := abs_le.mp hp
  obtain ⟨ql, qu⟩ := abs_le.mp hq
  split <;> linarith only [pl, pu, ql, qu]

private theorem threeRangeMotionSmall {left : Bool} {b x y C : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (cost : threeRangeMotionBudget C left b x y)
    (big : 1066*2^106/1000 < b-3) (cheap : C < b-3)
    (small : |x| < 5/4 ∨ |y| < 5/4) :
    ∃ X n : ℤ, 0 ≤ n ∧ (1066:ℚ)*n ≤ 1000*C ∧
      |(X : ℚ)/2^106| ≤ 3 ∧ |((X : ℚ)+n)/2^106| ≤ 3 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have three : 3 ≤ b := by linarith only [big]
  have short : y-x < 1 := by
    by_contra! long
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      have trial := threeRangeMotionLocal cost three (p := x) (q := x+1)
        le_rfl (by linarith only [long]) (by linarith) (h.le.trans (by norm_num))
        (abs_le.mpr ⟨by linarith only [l], by linarith only [u]⟩)
      linarith only [trial, cheap]
    · obtain ⟨l, u⟩ := abs_lt.mp h
      have trial := threeRangeMotionLocal cost three (p := y-1) (q := y)
        (by linarith only [long]) le_rfl (by linarith)
        (abs_le.mpr ⟨by linarith only [l], by linarith only [u]⟩) (h.le.trans (by norm_num))
      linarith only [trial, cheap]
  have box : |x| ≤ 3 ∧ |y| ≤ 3 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  have total := threeRangeMotionLocal cost three le_rfl le_rfl ord box.1 box.2
  obtain ⟨X, hX⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  obtain ⟨Y, hY⟩ := guardGrid_scaled (k := 106) hy.2.2 (hy.2.1.trans_le (by decide))
  have pos : (0 : ℚ) < 2^106 := by positivity
  have low := mul_le_mul_of_nonneg_left ord pos.le
  rw [hX, hY] at low
  have ex := (eq_div_iff pos.ne').mpr ((mul_comm _ _).trans hX)
  have ey : y = ((X : ℚ) + (↑(Y-X) : ℚ))/2^106 := by
    rw [Int.cast_sub, eq_div_iff pos.ne', mul_comm, hY]
    ring
  refine ⟨X, Y-X, sub_nonneg.mpr (Int.cast_le.mp low), ?_, ?_, ?_, ex, ey⟩
  · rw [Int.cast_sub, ← hY, ← hX]
    linarith only [total, mul_le_mul_of_nonneg_left big.le (sub_nonneg.mpr ord)]
  · rw [← ex]
    exact box.1
  · rw [← ey]
    exact box.2

-- A trial starting at the lower far value stays on the negative side.
private theorem threeRangeMotionTrial {left : Bool} {b x y K C : ℚ}
    (cost : threeRangeMotionBudget C left b x y) (pos : 0 < K) (cap : C < 3*K^2)
    (lo : -b ≤ x) (hi : x+4*K ≤ 0) : y < x+4*K := by
  by_contra! long
  have bound := threeRangeMotionInside cost (p := x) le_rfl long
    (abs_le.mpr ⟨lo, by linarith only [pos, lo, hi]⟩)
    (abs_le.mpr ⟨by linarith only [pos, lo], by linarith only [pos, lo, hi]⟩)
  have slope : 2*K ≤ b + if left then (x+(x+4*K))/2 else -(x+(x+4*K))/2 := by
    split <;> linarith only [lo, hi, pos]
  linarith only [bound, cap, sq_nonneg K, mul_le_mul_of_nonneg_left slope pos.le]

-- An exterior unit ending at the speed tie costs more than the center.
private theorem threeRangeMotionExterior {left : Bool} {b x y C : ℚ}
    (cost : threeRangeMotionBudget C left b x y) (hb : 0 ≤ b) (cheap : C < b)
    (lo : x ≤ -b-1) (hi : -b ≤ y) : False := by
  have bound := cost _ _ lo hi
  have ha : |-b-1| = b+1 := by rw [abs_of_nonpos (by linarith only [hb])]; ring
  have le : b ≤ b+1 := by linarith
  cases left <;>
    simp only [local_formula, speed, ha, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at bound <;>
    linarith only [bound, hb, cheap]

private theorem threeRangeMotionUnit {i j : ℤ} (lt : (i : ℚ) < j) :
    (i : ℚ)+1 ≤ j := by
  exact_mod_cast Int.add_one_le_of_lt (Int.cast_lt.mp lt)

private theorem threeRangeMotionFar {left : Bool} {b x y s T K C : ℚ}
    (hx : MarginState x) (hy : MarginState y) (hs : MarginState s) (ord : x ≤ y)
    (cost : threeRangeMotionBudget C left b x y) (sb : s ≤ b)
    (pos : 0 < K) (cap : C < 3*K^2) (cheap : C < b-3)
    (large : refutationLimit/2 < T-11*K)
    (fixed : (-s ≤ x ∧ x < -T+7*K) ∨ (b = s ∧ -s ≤ y ∧ y < -T+7*K)) :
    -s ≤ x ∧ y < -T+11*K ∧ (left = false → x = y) := by
  have size : 0 < T-11*K := lt_trans (by decide +kernel : 0 < refutationLimit/2) large
  have top : y < -T+11*K := by
    rcases fixed with ⟨lo, near⟩ | ⟨_, _, near⟩
    · have trial := threeRangeMotionTrial cost pos cap ((neg_le_neg sb).trans lo)
        (by linarith only [near, size])
      linarith only [trial, near]
    · linarith only [near, pos]
  have neg : y ≤ 0 := by linarith only [size, top]
  have far : refutationLimit/2 < -y := by linarith only [large, top]
  obtain ⟨i, ex⟩ := rigidSide_integer hx.1 (by linarith only [far, ord, neg_le_abs x])
  have start : -s ≤ x := by
    rcases fixed with ⟨lo, _⟩ | ⟨eq, lo, _⟩
    · exact lo
    have big : refutationLimit/2 < s := by linarith only [far, lo]
    obtain ⟨j, es⟩ := rigidSide_integer hs.1 (big.trans_le (le_abs_self s))
    by_contra! lt
    have unit := threeRangeMotionUnit (i := i) (j := -j)
      (by rw [Int.cast_neg]; linarith only [lt, ex, es])
    rw [Int.cast_neg] at unit
    exact threeRangeMotionExterior cost (by linarith only [eq, lo, neg])
      (by linarith only [cheap]) (by linarith only [unit, eq, ex, es])
      (by linarith only [eq, lo])
  refine ⟨start, top, ?_⟩
  intro right
  subst left
  by_contra ne
  obtain ⟨j, ey⟩ := rigidSide_integer hy.1 (far.trans_le (neg_le_abs y))
  have unit : x+1 ≤ y := by
    rw [ex, ey]
    exact threeRangeMotionUnit (by rw [← ex, ← ey]; exact lt_of_le_of_ne ord ne)
  have lo := (neg_le_neg sb).trans start
  have bound := threeRangeMotionInside cost (p := x) (q := x+1) le_rfl unit
    (abs_le.mpr ⟨lo, by linarith only [lo, unit, neg]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, unit, neg]⟩)
  simp only [Bool.false_eq_true, ↓reduceIte] at bound
  linarith only [bound, cheap, unit, neg]

/-- Ordered neighbor motion under a scaled cost cap at the opposite center. -/
theorem compactDyadic_three_range_motion {a d A D s t T K C : ℚ}
    (hk : K = 1027000) (htop : T = (first428Lower : ℚ)+K)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (hs : MarginState s) (low : (first428Lower : ℚ)-K < s)
    (st : s < t) (oa : a ≤ A) (od : d ≤ D)
    (cap : C < 3*K^2) :
    let H₀ := H Paper.localFlux first428Step
    let near := fun x y : ℚ => (|x| < 5/4 ∧ y < -T+7*K ∧ |y| ≤ s) ∨
      (|y| < 5/4 ∧ x < -T+7*K ∧ |x| ≤ s)
    ((near a d ∧ 2*(H₀ (A,t,D) - H₀ (a,t,d))/first428Step ≤ C) ∨
     (near A D ∧ 2*(H₀ (A,s,D) - H₀ (a,s,d))/first428Step ≤ C)) →
    ∃ X n : ℤ, 0 ≤ n ∧ (1066:ℚ)*n ≤ 1000*C ∧
      |(X : ℚ)/2^106| ≤ 3 ∧ |((X : ℚ)+n)/2^106| ≤ 3 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        -s ≤ d ∧ D < -T+11*K ∧ d = D) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        -s ≤ a ∧ A < -T+11*K)) := by
  intro H₀ near hyp
  let fixed := fun b x y : ℚ => (-s ≤ x ∧ x < -T+7*K) ∨ (b = s ∧ -s ≤ y ∧ y < -T+7*K)
  have choice : ∃ b : ℚ, s ≤ b ∧ threeRangeMotionBudget C true b a A ∧
      threeRangeMotionBudget C false b d D ∧
      (((|a| < 5/4 ∨ |A| < 5/4) ∧ fixed b d D) ∨
       ((|d| < 5/4 ∨ |D| < 5/4) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · obtain ⟨lc, rc⟩ := threeRangeMotionSplit oa od cost
      refine ⟨t, st.le, lc, rc, ?_⟩
      rcases loc with ⟨sm, top, box⟩ | ⟨sm, top, box⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨(abs_le.mp box).1, top⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨(abs_le.mp box).1, top⟩⟩
    · obtain ⟨lc, rc⟩ := threeRangeMotionSplit oa od cost
      refine ⟨s, le_rfl, lc, rc, ?_⟩
      rcases loc with ⟨sm, top, box⟩ | ⟨sm, top, box⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, (abs_le.mp box).1, top⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, (abs_le.mp box).1, top⟩⟩
  obtain ⟨b, sb, lc, rc, side⟩ := choice
  have pos : 0 < K := by rw [hk]; decide
  have large : refutationLimit/2 < T-11*K := by rw [htop, hk]; decide +kernel
  have size : 1066*2^106/1000 + 3 < (first428Lower : ℚ)-K := by rw [hk]; decide +kernel
  have room : 3*K^2 + 3 < (first428Lower : ℚ)-K := by rw [hk]; decide +kernel
  have big : 1066*2^106/1000 < b-3 := by linarith only [size, low, sb]
  have cheap : C < b-3 := by linarith only [cap, room, low, sb]
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨X, n, hn, price, p, q, ex, ey⟩ := threeRangeMotionSmall ha hA oa lc big cheap sm
    obtain ⟨lo, hi, same⟩ := threeRangeMotionFar hd hD hs od rc sb pos cap cheap large far
    exact ⟨X, n, hn, price, p, q, Or.inl ⟨ex, ey, lo, hi, same rfl⟩⟩
  · obtain ⟨X, n, hn, price, p, q, ex, ey⟩ := threeRangeMotionSmall hd hD od rc big cheap sm
    obtain ⟨lo, hi, _⟩ := threeRangeMotionFar ha hA hs oa lc sb pos cap cheap large far
    exact ⟨X, n, hn, price, p, q, Or.inr ⟨ex, ey, lo, hi⟩⟩

end NumSpec.Edge
