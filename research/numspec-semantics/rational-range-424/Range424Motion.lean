namespace NumSpec.Edge

-- The bound applies to every subinterval of the chosen neighbor motion.
private def r424MotionBudget (C : ℚ) (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p q : ℚ, x ≤ p → q ≤ y →
    (if left then 2 * (eval q b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b q Paper.localFlux)) ≤ C

private theorem r424MotionSplit {a d A D b C r : ℚ} (pos : 0 < r) (oa : a ≤ A) (od : d ≤ D)
    (cost : 2 * (H Paper.localFlux r (A,b,D) -
      H Paper.localFlux r (a,b,d)) / r ≤ C) :
    r424MotionBudget C true b a A ∧ r424MotionBudget C false b d D := by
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

private theorem r424MotionInside {left : Bool} {b x y p q C : ℚ}
    (cost : r424MotionBudget C left b x y) (lo : x ≤ p) (hi : q ≤ y)
    (hp : |p| ≤ b) (hq : |q| ≤ b) :
    (q-p) * (b + if left then (p+q)/2 else -(p+q)/2) ≤ C := by
  have bound := cost p q lo hi
  have pos := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg pos, max_eq_left hp, max_eq_left hq,
      max_eq_right hp, max_eq_right hq, Bool.false_eq_true, ↓reduceIte] at bound ⊢ <;>
    linarith only [bound]

private theorem r424MotionLocal {left : Bool} {b x y p q C : ℚ}
    (cost : r424MotionBudget C left b x y) (big : 6 ≤ b)
    (lo : x ≤ p) (hi : q ≤ y) (ord : p ≤ q) (hp : |p| ≤ 6) (hq : |q| ≤ 6) :
    (q-p) * (b-6) ≤ C := by
  have bound := r424MotionInside cost lo hi (hp.trans big) (hq.trans big)
  refine le_trans (mul_le_mul_of_nonneg_left ?_ (sub_nonneg.mpr ord)) bound
  obtain ⟨pl, pu⟩ := abs_le.mp hp
  obtain ⟨ql, qu⟩ := abs_le.mp hq
  split <;> linarith only [pl, pu, ql, qu]

private theorem r424MotionSmall {left : Bool} {b x y C k : ℚ} (hk : 0 < k)
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (cost : r424MotionBudget C left b x y)
    (six : 6 ≤ b) (big : 319*2^106 < 100*k*(b-6)) (cheap : C < b-6)
    (small : |x| < 5 ∨ |y| < 5) :
    ∃ X n : ℤ, 0 ≤ n ∧ (319:ℚ)*n ≤ 100*k*C ∧
      |(X : ℚ)/2^106| ≤ 6 ∧ |((X : ℚ)+n)/2^106| ≤ 6 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short : y-x < 1 := by
    by_contra! long
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      have trial := r424MotionLocal cost six (p := x) (q := x+1)
        le_rfl (by linarith only [long]) (by linarith) (h.le.trans (by norm_num))
        (abs_le.mpr ⟨by linarith only [l], by linarith only [u]⟩)
      linarith only [trial, cheap]
    · obtain ⟨l, u⟩ := abs_lt.mp h
      have trial := r424MotionLocal cost six (p := y-1) (q := y)
        (by linarith only [long]) le_rfl (by linarith)
        (abs_le.mpr ⟨by linarith only [l], by linarith only [u]⟩) (h.le.trans (by norm_num))
      linarith only [trial, cheap]
  have box : |x| ≤ 6 ∧ |y| ≤ 6 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  have total := r424MotionLocal cost six le_rfl le_rfl ord box.1 box.2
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

-- The first ten million units stay inside the center speed interval.
private theorem r424MotionTrial {left : Bool} {b x y C : ℚ}
    (cost : r424MotionBudget C left b x y) (cap : C < 3*10^12)
    (lo : -b ≤ x) (hi : x+10000000 ≤ 0) : y < x+10000000 := by
  by_contra! long
  have bound := r424MotionInside cost (p := x) le_rfl long
    (abs_le.mpr ⟨lo, by linarith only [lo, hi]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, hi]⟩)
  split at bound <;> linarith only [lo, hi, bound, cap]

-- Crossing the negative speed tie from outside costs at least b/32.
private theorem r424MotionExterior {left : Bool} {b x y C : ℚ}
    (cost : r424MotionBudget C left b x y) (hb : 0 ≤ b) (cheap : C < b/32)
    (lo : x ≤ -b-1/32) (hi : -b ≤ y) : False := by
  have bound := cost _ _ lo hi
  have ha : |-b-1/32| = b+1/32 := by
    rw [abs_of_nonpos (by linarith only [hb])]
    ring
  have le : b ≤ b+1/32 := by linarith
  cases left <;>
    simp only [local_formula, speed, ha, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at bound <;>
    linarith only [bound, hb, cheap]

private theorem r424MotionGrid {x : ℚ} (hx : MarginState x) (big : 10^32/64 < |x|) :
    ∃ i : ℤ, 32*x = i := by
  have den : x.den < 64 := by
    by_contra! h
    have sixtyFour : (64 : ℚ) ≤ x.den := by exact_mod_cast h
    have cap : |x| ≤ (10 : ℚ)^32 / 64 := by
      rw [abs_fraction]
      exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity) sixtyFour
    exact (not_lt_of_ge cap) big
  have grid := guardGrid_scaled (k := 5) hx.2.2 den
  norm_num at grid
  exact grid

private theorem r424MotionUnit {i j : ℤ} (lt : (i : ℚ) < j) :
    (i : ℚ)+1 ≤ j := by
  exact_mod_cast Int.add_one_le_of_lt (Int.cast_lt.mp lt)

private theorem r424MotionFar {left : Bool} {b x y s T C : ℚ}
    (hx : MarginState x) (hy : MarginState y) (hs : MarginState s) (ord : x ≤ y)
    (cost : r424MotionBudget C left b x y) (sb : s ≤ b)
    (cap : C < 3*10^12) (cheap : C < b/32)
    (large : 10^32/64 < T-16000000)
    (fixed : (-s ≤ x ∧ x < -T+6000000) ∨ (b = s ∧ -s ≤ y ∧ y < -T+6000000)) :
    -s ≤ x ∧ y < -T+16000000 ∧ (left = false → x = y) := by
  have size : 0 < T-16000000 := lt_trans (by decide +kernel : (0 : ℚ) < 10^32/64) large
  have top : y < -T+16000000 := by
    rcases fixed with ⟨lo, near⟩ | ⟨_, _, near⟩
    · have trial := r424MotionTrial cost cap ((neg_le_neg sb).trans lo)
        (by linarith only [near, size])
      linarith only [trial, near]
    · linarith only [near]
  have neg : y ≤ 0 := by linarith only [size, top]
  have far : 10^32/64 < -y := by linarith only [large, top]
  obtain ⟨i, ex⟩ := r424MotionGrid hx (by linarith only [far, ord, neg_le_abs x])
  have start : -s ≤ x := by
    rcases fixed with ⟨lo, _⟩ | ⟨eq, lo, _⟩
    · exact lo
    have big : 10^32/64 < s := by linarith only [far, lo]
    obtain ⟨j, es⟩ := r424MotionGrid hs (big.trans_le (le_abs_self s))
    by_contra! lt
    have unit := r424MotionUnit (i := i) (j := -j)
      (by rw [Int.cast_neg]; linarith only [lt, ex, es])
    rw [Int.cast_neg] at unit
    exact r424MotionExterior cost (by linarith only [eq, lo, neg])
      cheap (by linarith only [unit, eq, ex, es])
      (by linarith only [eq, lo])
  refine ⟨start, top, ?_⟩
  intro right
  subst left
  by_contra ne
  obtain ⟨j, ey⟩ := r424MotionGrid hy (far.trans_le (neg_le_abs y))
  have unit : x+1/32 ≤ y := by
    have lt := lt_of_le_of_ne ord ne
    have step := r424MotionUnit (i := i) (j := j) (by linarith only [ex, ey, lt])
    linarith only [ex, ey, step]
  have lo := (neg_le_neg sb).trans start
  have bound := r424MotionInside cost (p := x) (q := x+1/32) le_rfl unit
    (abs_le.mpr ⟨lo, by linarith only [lo, unit, neg]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, unit, neg]⟩)
  simp only [Bool.false_eq_true, ↓reduceIte] at bound
  linarith only [bound, cheap, unit, neg]

/-- Ordered neighbor motion under a scaled cost cap at the opposite center. -/
theorem compactDyadic_424_motion {a d A D s t k r R T C : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+3081006/k)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (hs : MarginState s) (low : T-6000000 < s)
    (st : s < t) (oa : a ≤ A) (od : d ≤ D)
    (cap : C < 3*10^12) :
    let H₀ := H Paper.localFlux r
    let near := fun x y : ℚ => (|x| < 5 ∧ y < -T+6000000 ∧ |y| ≤ s) ∨
      (|y| < 5 ∧ x < -T+6000000 ∧ |x| ≤ s)
    ((near a d ∧ 2*(H₀ (A,t,D) - H₀ (a,t,d))/r ≤ C) ∨
     (near A D ∧ 2*(H₀ (A,s,D) - H₀ (a,s,d))/r ≤ C)) →
    ∃ X n : ℤ, 0 ≤ n ∧ (319:ℚ)*n ≤ 100*k*C ∧
      |(X : ℚ)/2^106| ≤ 6 ∧ |((X : ℚ)+n)/2^106| ≤ 6 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        -s ≤ d ∧ D < -T+16000000 ∧ d = D) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        -s ≤ a ∧ A < -T+16000000)) := by
  intro H₀ near hyp
  have hk : 0 < k := by linarith only [kl]
  have pos : 0 < r := by rw [hr]; positivity
  let fixed := fun b x y : ℚ => (-s ≤ x ∧ x < -T+6000000) ∨ (b = s ∧ -s ≤ y ∧ y < -T+6000000)
  have choice : ∃ b : ℚ, s ≤ b ∧ r424MotionBudget C true b a A ∧
      r424MotionBudget C false b d D ∧
      (((|a| < 5 ∨ |A| < 5) ∧ fixed b d D) ∨
       ((|d| < 5 ∨ |D| < 5) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · obtain ⟨lc, rc⟩ := r424MotionSplit pos oa od cost
      refine ⟨t, st.le, lc, rc, ?_⟩
      rcases loc with ⟨sm, top, box⟩ | ⟨sm, top, box⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨(abs_le.mp box).1, top⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨(abs_le.mp box).1, top⟩⟩
    · obtain ⟨lc, rc⟩ := r424MotionSplit pos oa od cost
      refine ⟨s, le_rfl, lc, rc, ?_⟩
      rcases loc with ⟨sm, top, box⟩ | ⟨sm, top, box⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, (abs_le.mp box).1, top⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, (abs_le.mp box).1, top⟩⟩
  obtain ⟨b, sb, lc, rc, side⟩ := choice
  -- Cancel k before estimating the loss from the localization width.
  have scale : 16*2^106/5 < k*T := by
    have base := (eq_div_iff (by positivity : 5*k ≠ 0)).mp hR
    have extra := (eq_div_iff hk.ne').mp (show T-R = 3081006/k by rw [hT]; ring)
    linarith only [base, extra]
  have large : (10:ℚ)^32/64 < T-16000000 := by
    have bound := mul_le_mul_of_nonneg_right ku
      (by positivity : (0:ℚ) ≤ 10^32/64 + 16000000)
    apply lt_sub_iff_add_lt.mpr
    apply lt_of_mul_lt_mul_left _ hk.le
    linarith only [bound, scale]
  have floor : 319*2^106/100 < k*(s-6) := by
    linarith only [scale, ku, mul_lt_mul_of_pos_left low hk]
  have big : 319*2^106 < 100*k*(b-6) := by
    linarith only [floor, mul_le_mul_of_nonneg_left sb hk.le]
  have size : (10:ℚ)^32/64 < s := by linarith only [large, low]
  have six : 6 ≤ b := by linarith only [size, sb]
  have cheap : C < b-6 := by linarith only [cap, size, sb]
  have meshCost : C < b/32 := by linarith only [cap, size, sb]
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨X, n, hn, price, p, q, ex, ey⟩ := r424MotionSmall hk ha hA oa lc six big cheap sm
    obtain ⟨lo, hi, same⟩ := r424MotionFar hd hD hs od rc sb cap meshCost large far
    exact ⟨X, n, hn, price, p, q, Or.inl ⟨ex, ey, lo, hi, same rfl⟩⟩
  · obtain ⟨X, n, hn, price, p, q, ex, ey⟩ := r424MotionSmall hk hd hD od rc six big cheap sm
    obtain ⟨lo, hi, _⟩ := r424MotionFar ha hA hs oa lc sb cap meshCost large far
    exact ⟨X, n, hn, price, p, q, Or.inr ⟨ex, ey, lo, hi⟩⟩

end NumSpec.Edge
