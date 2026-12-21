namespace NumSpec.Edge

-- A unit segment next to the frozen small field would exceed the budget.
private theorem r423MotionSmall {left : Bool} {b x y C : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (cost : r424MotionBudget C left b x y) (big : 11 ≤ b) (cheap : C < b-11)
    (small : |x| < 10 ∨ |y| < 10) :
    ∃ X n : ℤ, 0 ≤ n ∧
      |(X : ℚ)/2^106| ≤ 11 ∧ |((X : ℚ)+n)/2^106| ≤ 11 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short : y-x < 1 := by
    by_contra! long
    have trial (p q : ℚ) (lo : x ≤ p) (hi : q ≤ y) (step : q-p = 1)
        (pl : -11 ≤ p) (qu : q ≤ 11) : False := by
      have hp : |p| ≤ 11 := abs_le.mpr ⟨pl, by linarith only [step, qu]⟩
      have hq : |q| ≤ 11 := abs_le.mpr ⟨by linarith only [pl, step], qu⟩
      have bound := r424MotionInside cost lo hi (hp.trans big) (hq.trans big)
      rw [step, one_mul] at bound
      split at bound <;> linarith only [pl, qu, step, bound, cheap]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h
    · exact trial x (x+1) le_rfl (by linarith only [long]) (by ring)
        (by linarith only [l]) (by linarith only [u])
    · exact trial (y-1) y (by linarith only [long]) le_rfl (by ring)
        (by linarith only [l]) (by linarith only [u])
  have box : |x| ≤ 11 ∧ |y| ≤ 11 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  obtain ⟨X, hX⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  obtain ⟨Y, hY⟩ := guardGrid_scaled (k := 106) hy.2.2 (hy.2.1.trans_le (by decide))
  have pos : (0 : ℚ) < 2^106 := by positivity
  have low := mul_le_mul_of_nonneg_left ord pos.le
  rw [hX, hY] at low
  have ex := (eq_div_iff pos.ne').mpr ((mul_comm _ _).trans hX)
  have ey : y = ((X : ℚ) + (↑(Y-X) : ℚ))/2^106 := by
    rw [Int.cast_sub, eq_div_iff pos.ne', mul_comm, hY]
    ring
  refine ⟨X, Y-X, sub_nonneg.mpr (Int.cast_le.mp low), ?_, ?_, ex, ey⟩
  · rw [← ex]
    exact box.1
  · rw [← ey]
    exact box.2

-- The cheapest 25-unit advance starts at the negative speed tie on the left.
private theorem r423MotionTrial {left : Bool} {b x y C : ℚ}
    (cost : r424MotionBudget C left b x y) (cap : C < 60)
    (lo : -b ≤ x) (hi : x+25 ≤ 0) : y < x+25 := by
  by_contra! long
  have bound := r424MotionInside cost (p := x) le_rfl long
    (abs_le.mpr ⟨lo, by linarith only [lo, hi]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, hi]⟩)
  split at bound <;> linarith only [lo, hi, bound, cap]

-- Crossing the negative speed tie from outside costs at least b/64.
private theorem r423MotionExterior {left : Bool} {b x y C : ℚ}
    (cost : r424MotionBudget C left b x y) (hb : 0 ≤ b) (cheap : C < b/64)
    (lo : x ≤ -b-1/64) (hi : -b ≤ y) : False := by
  have bound := cost _ _ lo hi
  have ha : |-b-1/64| = b+1/64 := by
    rw [abs_of_nonpos (by linarith only [hb])]
    ring
  have le : b ≤ b+1/64 := by linarith
  cases left <;>
    simp only [local_formula, speed, ha, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at bound <;>
    linarith only [bound, hb, cheap]

private theorem r423MotionGrid {x : ℚ} (hx : MarginState x) (big : 10^32/128 < |x|) :
    ∃ i : ℤ, 64*x = i := by
  have den : x.den < 128 := by
    by_contra! h
    have lower : (128 : ℚ) ≤ x.den := by exact_mod_cast h
    have cap : |x| ≤ (10 : ℚ)^32 / 128 := by
      rw [abs_fraction]
      exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity) lower
    exact (not_lt_of_ge cap) big
  have grid := guardGrid_scaled (k := 6) hx.2.2 den
  norm_num at grid
  exact grid

private theorem r423MotionFar {left : Bool} {b x y s T C : ℚ}
    (hx : MarginState x) (hy : MarginState y) (hs : MarginState s) (ord : x ≤ y)
    (cost : r424MotionBudget C left b x y) (sb : s ≤ b)
    (cap : C < 60) (cheap : C < b/64)
    (large : 10^32/128 < T-50)
    (fixed : (-s ≤ x ∧ x < -T+25) ∨ (b = s ∧ -s ≤ y ∧ y < -T+25)) :
    -s ≤ x ∧ y < -T+50 ∧ (left = false → x = y) := by
  have size : 0 < T-50 := lt_trans (by decide +kernel : (0 : ℚ) < 10^32/128) large
  have top : y < -T+50 := by
    rcases fixed with ⟨lo, near⟩ | ⟨_, _, near⟩
    · have trial := r423MotionTrial cost cap ((neg_le_neg sb).trans lo)
        (by linarith only [near, size])
      linarith only [trial, near]
    · linarith only [near]
  have neg : y ≤ 0 := by linarith only [size, top]
  have far : 10^32/128 < -y := by linarith only [large, top]
  obtain ⟨i, ex⟩ := r423MotionGrid hx (by linarith only [far, ord, neg_le_abs x])
  have start : -s ≤ x := by
    rcases fixed with ⟨lo, _⟩ | ⟨eq, lo, _⟩
    · exact lo
    have big : 10^32/128 < s := by linarith only [far, lo]
    obtain ⟨j, es⟩ := r423MotionGrid hs (big.trans_le (le_abs_self s))
    by_contra! lt
    have unit := r424MotionUnit (i := i) (j := -j)
      (by rw [Int.cast_neg]; linarith only [lt, ex, es])
    rw [Int.cast_neg] at unit
    exact r423MotionExterior cost (by linarith only [eq, lo, neg])
      cheap (by linarith only [unit, eq, ex, es])
      (by linarith only [eq, lo])
  refine ⟨start, top, ?_⟩
  intro right
  subst left
  by_contra ne
  obtain ⟨j, ey⟩ := r423MotionGrid hy (far.trans_le (neg_le_abs y))
  have unit : x+1/64 ≤ y := by
    have lt := lt_of_le_of_ne ord ne
    have step := r424MotionUnit (i := i) (j := j) (by linarith only [ex, ey, lt])
    linarith only [ex, ey, step]
  have lo := (neg_le_neg sb).trans start
  have bound := r424MotionInside cost (p := x) (q := x+1/64) le_rfl unit
    (abs_le.mpr ⟨lo, by linarith only [lo, unit, neg]⟩)
    (abs_le.mpr ⟨by linarith only [lo], by linarith only [lo, unit, neg]⟩)
  simp only [Bool.false_eq_true, ↓reduceIte] at bound
  linarith only [bound, cheap, unit, neg]

/-- Ordered neighbor motion under a scaled cost cap at the opposite center. -/
theorem compactDyadic_423_motion {a d A D s t k r R T C : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (hr : r = k/2^109)
    (hR : R = 16*2^106/(5*k)) (hT : T = R+41/(5*k))
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (hs : MarginState s) (low : T-25 < s)
    (st : s < t) (oa : a ≤ A) (od : d ≤ D)
    (cap : C < 60) :
    let H₀ := H Paper.localFlux r
    let near := fun x y : ℚ => (|x| < 10 ∧ y < -T+25 ∧ |y| ≤ s) ∨
      (|y| < 10 ∧ x < -T+25 ∧ |x| ≤ s)
    ((near a d ∧ 2*(H₀ (A,t,D) - H₀ (a,t,d))/r ≤ C) ∨
     (near A D ∧ 2*(H₀ (A,s,D) - H₀ (a,s,d))/r ≤ C)) →
    ∃ X n : ℤ, 0 ≤ n ∧
      |(X : ℚ)/2^106| ≤ 11 ∧ |((X : ℚ)+n)/2^106| ≤ 11 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        -s ≤ d ∧ D < -T+50 ∧ d = D) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        -s ≤ a ∧ A < -T+50)) := by
  intro H₀ near hyp
  have hk : 0 < k := by linarith only [kl]
  have pos : 0 < r := by rw [hr]; positivity
  let fixed := fun b x y : ℚ => (-s ≤ x ∧ x < -T+25) ∨ (b = s ∧ -s ≤ y ∧ y < -T+25)
  have choice : ∃ b : ℚ, s ≤ b ∧ r424MotionBudget C true b a A ∧
      r424MotionBudget C false b d D ∧
      (((|a| < 10 ∨ |A| < 10) ∧ fixed b d D) ∨
       ((|d| < 10 ∨ |D| < 10) ∧ fixed b a A)) := by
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
  have large : (10:ℚ)^32/128 < T-50 := by
    have base := (eq_div_iff (by positivity : 5*k ≠ 0)).mp hR
    have extra : R < T := by rw [hT]; exact lt_add_of_pos_right _ (by positivity)
    have bound := mul_le_mul_of_nonneg_right ku
      (by positivity : (0:ℚ) ≤ 10^32/128 + 50)
    apply lt_sub_iff_add_lt.mpr
    apply lt_of_mul_lt_mul_left _ hk.le
    linarith only [bound, base, mul_lt_mul_of_pos_left extra hk]
  have size : (10:ℚ)^32/128 < b := by linarith only [large, low, sb]
  have big : 11 ≤ b := by linarith only [size]
  have cheap : C < b-11 := by linarith only [cap, size]
  have meshCost : C < b/64 := by linarith only [cap, size]
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨X, n, hn, p, q, ex, ey⟩ := r423MotionSmall ha hA oa lc big cheap sm
    obtain ⟨lo, hi, same⟩ := r423MotionFar hd hD hs od rc sb cap meshCost large far
    exact ⟨X, n, hn, p, q, Or.inl ⟨ex, ey, lo, hi, same rfl⟩⟩
  · obtain ⟨X, n, hn, p, q, ex, ey⟩ := r423MotionSmall hd hD od rc big cheap sm
    obtain ⟨lo, hi, _⟩ := r423MotionFar ha hA hs oa lc sb cap meshCost large far
    exact ⟨X, n, hn, p, q, Or.inr ⟨ex, ey, lo, hi⟩⟩

end NumSpec.Edge
