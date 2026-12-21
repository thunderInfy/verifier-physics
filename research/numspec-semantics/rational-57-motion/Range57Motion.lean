namespace NumSpec.Edge

-- The bound applies to every subinterval of the chosen neighbor motion.
private def r57MotionBudget (C : ℚ) (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p q : ℚ, x ≤ p → q ≤ y →
    (if left then 2 * (eval q b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b q Paper.localFlux)) ≤ C

private theorem r57MotionSplit {a d A D b C r : ℚ} (pos : 0 < r) (oa : a ≤ A) (od : d ≤ D)
    (cost : 2 * (H Paper.localFlux r (A,b,D) -
      H Paper.localFlux r (a,b,d)) / r ≤ C) :
    r57MotionBudget C true b a A ∧ r57MotionBudget C false b d D := by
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

private theorem r57MotionInside {left : Bool} {b x y p q C : ℚ}
    (cost : r57MotionBudget C left b x y) (lo : x ≤ p) (hi : q ≤ y)
    (hp : |p| ≤ b) (hq : |q| ≤ b) :
    (q-p) * (b + if left then (p+q)/2 else -(p+q)/2) ≤ C := by
  have bound := cost p q lo hi
  have pos := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg pos, max_eq_left hp, max_eq_left hq,
      max_eq_right hp, max_eq_right hq, Bool.false_eq_true, ↓reduceIte] at bound ⊢ <;>
    linarith only [bound]

private theorem r57MotionLocal {left : Bool} {b x y p q C : ℚ}
    (cost : r57MotionBudget C left b x y) (big : 2 ≤ b)
    (lo : x ≤ p) (hi : q ≤ y) (ord : p ≤ q) (hp : |p| ≤ 2) (hq : |q| ≤ 2) :
    (q-p) * (b-2) ≤ C := by
  have bound := r57MotionInside cost lo hi (hp.trans big) (hq.trans big)
  refine le_trans (mul_le_mul_of_nonneg_left ?_ (sub_nonneg.mpr ord)) bound
  obtain ⟨pl, pu⟩ := abs_le.mp hp
  obtain ⟨ql, qu⟩ := abs_le.mp hq
  split <;> linarith only [pl, pu, ql, qu]

private theorem r57MotionSmall {left : Bool} {b x y C k : ℚ} (hk : 0 < k)
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (cost : r57MotionBudget C left b x y)
    (two : 2 ≤ b) (big : 319*2^106 < 100*k*(b-2)) (cheap : 2*C < b-2)
    (small : |x| < 5/4 ∨ |y| < 5/4) :
    ∃ X n : ℤ, 0 ≤ n ∧ (319:ℚ)*n ≤ 100*k*C ∧
      |(X : ℚ)/2^106| ≤ 2 ∧ |((X : ℚ)+n)/2^106| ≤ 2 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short : y-x < 1/2 := by
    by_contra! long
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      have trial := r57MotionLocal cost two (p := x) (q := x+1/2)
        le_rfl (by linarith only [long]) (by linarith) (h.le.trans (by norm_num))
        (abs_le.mpr ⟨by linarith only [l], by linarith only [u]⟩)
      linarith only [trial, cheap]
    · obtain ⟨l, u⟩ := abs_lt.mp h
      have trial := r57MotionLocal cost two (p := y-1/2) (q := y)
        (by linarith only [long]) le_rfl (by linarith)
        (abs_le.mpr ⟨by linarith only [l], by linarith only [u]⟩) (h.le.trans (by norm_num))
      linarith only [trial, cheap]
  have box : |x| ≤ 2 ∧ |y| ≤ 2 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  have total := r57MotionLocal cost two le_rfl le_rfl ord box.1 box.2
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
    have scaled := mul_le_mul_of_nonneg_left total (by positivity : 0 ≤ 100*k)
    linarith only [scaled, mul_le_mul_of_nonneg_left big.le (sub_nonneg.mpr ord)]
  · rw [← ex]
    exact box.1
  · rw [← ey]
    exact box.2

-- The first twelve million units stay inside the center speed interval.
private theorem r57MotionTrial {left : Bool} {b x y C : ℚ}
    (cost : r57MotionBudget C left b x y) (cap : C < 10^12)
    (lo : -b ≤ x) (hi : x+12000000 ≤ 0) : y < x+12000000 := by
  by_contra! long
  have bound := r57MotionInside cost (p := x) le_rfl long
    (abs_le.mpr ⟨lo, by linarith only [lo, hi]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, hi]⟩)
  split at bound <;> linarith only [lo, hi, bound, cap]

-- Crossing the negative speed tie from outside costs at least b.
private theorem r57MotionExterior {left : Bool} {b x y C : ℚ}
    (cost : r57MotionBudget C left b x y) (hb : 0 ≤ b) (cheap : C < b)
    (lo : x ≤ -b-1/2) (hi : -b ≤ y) : False := by
  have bound := cost _ _ lo hi
  have ha : |-b-1/2| = b+1/2 := by
    rw [abs_of_nonpos (by linarith only [hb])]
    ring
  have le : b ≤ b+1/2 := by linarith
  cases left <;>
    simp only [local_formula, speed, ha, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at bound <;>
    linarith only [bound, hb, cheap]

private theorem r57MotionGrid {x : ℚ} (hx : MarginState x) (big : 10^32/4 < |x|) :
    ∃ i : ℤ, 2*x = i := by
  have den : x.den < 4 := by
    by_contra! h
    have four : (4 : ℚ) ≤ x.den := by exact_mod_cast h
    have cap : |x| ≤ (10 : ℚ)^32 / 4 := by
      rw [abs_fraction]
      exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity) four
    exact (not_lt_of_ge cap) big
  simpa only [pow_one] using guardGrid_scaled (k := 1) hx.2.2 den

private theorem r57MotionUnit {i j : ℤ} (lt : (i : ℚ) < j) :
    (i : ℚ)+1 ≤ j := by
  exact_mod_cast Int.add_one_le_of_lt (Int.cast_lt.mp lt)

private theorem r57MotionFar {left : Bool} {b x y s T C : ℚ}
    (hx : MarginState x) (hy : MarginState y) (hs : MarginState s) (ord : x ≤ y)
    (cost : r57MotionBudget C left b x y) (sb : s ≤ b)
    (cap : C < 10^12) (cheap : 2*C < b-2)
    (large : 10^32/4 < T-20000000)
    (fixed : (-s ≤ x ∧ x < -T+8000000) ∨ (b = s ∧ -s ≤ y ∧ y < -T+8000000)) :
    -s ≤ x ∧ y < -T+20000000 ∧ (left = false → x = y) := by
  have size : 0 < T-20000000 := lt_trans (by decide +kernel : (0 : ℚ) < 10^32/4) large
  have top : y < -T+20000000 := by
    rcases fixed with ⟨lo, near⟩ | ⟨_, _, near⟩
    · have trial := r57MotionTrial cost cap ((neg_le_neg sb).trans lo)
        (by linarith only [near, size])
      linarith only [trial, near]
    · linarith only [near]
  have neg : y ≤ 0 := by linarith only [size, top]
  have far : 10^32/4 < -y := by linarith only [large, top]
  obtain ⟨i, ex⟩ := r57MotionGrid hx (by linarith only [far, ord, neg_le_abs x])
  have start : -s ≤ x := by
    rcases fixed with ⟨lo, _⟩ | ⟨eq, lo, _⟩
    · exact lo
    have big : 10^32/4 < s := by linarith only [far, lo]
    obtain ⟨j, es⟩ := r57MotionGrid hs (big.trans_le (le_abs_self s))
    by_contra! lt
    have unit := r57MotionUnit (i := i) (j := -j)
      (by rw [Int.cast_neg]; linarith only [lt, ex, es])
    rw [Int.cast_neg] at unit
    exact r57MotionExterior cost (by linarith only [eq, lo, neg])
      (by linarith only [cheap, eq, lo, neg]) (by linarith only [unit, eq, ex, es])
      (by linarith only [eq, lo])
  refine ⟨start, top, ?_⟩
  intro right
  subst left
  by_contra ne
  obtain ⟨j, ey⟩ := r57MotionGrid hy (far.trans_le (neg_le_abs y))
  have unit : x+1/2 ≤ y := by
    have lt := lt_of_le_of_ne ord ne
    have step := r57MotionUnit (i := i) (j := j) (by linarith only [ex, ey, lt])
    linarith only [ex, ey, step]
  have lo := (neg_le_neg sb).trans start
  have bound := r57MotionInside cost (p := x) (q := x+1/2) le_rfl unit
    (abs_le.mpr ⟨lo, by linarith only [lo, unit, neg]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, unit, neg]⟩)
  simp only [Bool.false_eq_true, ↓reduceIte] at bound
  linarith only [bound, cheap, unit, neg]

/-- Ordered neighbor motion under a scaled cost cap at the opposite center. -/
theorem compactDyadic_57_motion {a d A D s t k r R T C : ℚ}
    (step : k = 5 ∨ k = 7) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3081006/k)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (hs : MarginState s) (low : T-2000000 < s)
    (st : s < t) (oa : a ≤ A) (od : d ≤ D)
    (cap : C < 10^12) :
    let H₀ := H Paper.localFlux r
    let near := fun x y : ℚ => (|x| < 5/4 ∧ y < -T+8000000 ∧ |y| ≤ s) ∨
      (|y| < 5/4 ∧ x < -T+8000000 ∧ |x| ≤ s)
    ((near a d ∧ 2*(H₀ (A,t,D) - H₀ (a,t,d))/r ≤ C) ∨
     (near A D ∧ 2*(H₀ (A,s,D) - H₀ (a,s,d))/r ≤ C)) →
    ∃ X n : ℤ, 0 ≤ n ∧ (319:ℚ)*n ≤ 100*k*C ∧
      |(X : ℚ)/2^106| ≤ 2 ∧ |((X : ℚ)+n)/2^106| ≤ 2 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        -s ≤ d ∧ D < -T+20000000 ∧ d = D) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        -s ≤ a ∧ A < -T+20000000)) := by
  intro H₀ near hyp
  have hk : 0 < k := by rcases step with h | h <;> rw [h] <;> decide
  have pos : 0 < r := by rw [hr]; positivity
  let fixed := fun b x y : ℚ => (-s ≤ x ∧ x < -T+8000000) ∨ (b = s ∧ -s ≤ y ∧ y < -T+8000000)
  have choice : ∃ b : ℚ, s ≤ b ∧ r57MotionBudget C true b a A ∧
      r57MotionBudget C false b d D ∧
      (((|a| < 5/4 ∨ |A| < 5/4) ∧ fixed b d D) ∨
       ((|d| < 5/4 ∨ |D| < 5/4) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · obtain ⟨lc, rc⟩ := r57MotionSplit pos oa od cost
      refine ⟨t, st.le, lc, rc, ?_⟩
      rcases loc with ⟨sm, top, box⟩ | ⟨sm, top, box⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨(abs_le.mp box).1, top⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨(abs_le.mp box).1, top⟩⟩
    · obtain ⟨lc, rc⟩ := r57MotionSplit pos oa od cost
      refine ⟨s, le_rfl, lc, rc, ?_⟩
      rcases loc with ⟨sm, top, box⟩ | ⟨sm, top, box⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, (abs_le.mp box).1, top⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, (abs_le.mp box).1, top⟩⟩
  obtain ⟨b, sb, lc, rc, side⟩ := choice
  have large : (10:ℚ)^32/4 < T-20000000 := by
    rw [hT, hR]
    rcases step with h | h <;> rw [h] <;> decide +kernel
  have floor : 319*2^106 < 100*k*(T-2000000-2) := by
    rw [hT, hR]
    rcases step with h | h <;> rw [h] <;> decide +kernel
  have big := floor.trans_le (mul_le_mul_of_nonneg_left
    (sub_le_sub_right (low.le.trans sb) 2) (by positivity))
  have two : 2 ≤ b := by linarith only [large, low, sb]
  have cheap : 2*C < b-2 := by linarith only [cap, large, low, sb]
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨X, n, hn, price, p, q, ex, ey⟩ := r57MotionSmall hk ha hA oa lc two big cheap sm
    obtain ⟨lo, hi, same⟩ := r57MotionFar hd hD hs od rc sb cap cheap large far
    exact ⟨X, n, hn, price, p, q, Or.inl ⟨ex, ey, lo, hi, same rfl⟩⟩
  · obtain ⟨X, n, hn, price, p, q, ex, ey⟩ := r57MotionSmall hk hd hD od rc two big cheap sm
    obtain ⟨lo, hi, _⟩ := r57MotionFar ha hA hs oa lc sb cap cheap large far
    exact ⟨X, n, hn, price, p, q, Or.inr ⟨ex, ey, lo, hi⟩⟩

end NumSpec.Edge
