namespace NumSpec.Edge

-- The bound applies to every subinterval of the chosen neighbor motion.
private def nextThreeMotionBudget (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p q : ℚ, x ≤ p → q ≤ y →
    (if left then 2 * (eval q b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b q Paper.localFlux)) ≤ 21/2

private theorem nextThreeMotionSplit {a d A D b : ℚ} (oa : a ≤ A) (od : d ≤ D)
    (cost : 2 * (H Paper.localFlux first428Step (A,b,D) -
      H Paper.localFlux first428Step (a,b,d)) / first428Step ≤ 21/2) :
    nextThreeMotionBudget true b a A ∧ nextThreeMotionBudget false b d D := by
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

private theorem nextThreeMotionInside {left : Bool} {b x y p q : ℚ}
    (cost : nextThreeMotionBudget left b x y) (lo : x ≤ p) (hi : q ≤ y)
    (hp : |p| ≤ b) (hq : |q| ≤ b) :
    (q-p) * (b + if left then (p+q)/2 else -(p+q)/2) ≤ 21/2 := by
  have bound := cost p q lo hi
  have pos := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg pos, max_eq_left hp, max_eq_left hq,
      max_eq_right hp, max_eq_right hq, Bool.false_eq_true, ↓reduceIte] at bound ⊢ <;>
    linarith only [bound]

private theorem nextThreeMotionTrial {left : Bool} {b x y p q : ℚ}
    (cost : nextThreeMotionBudget left b x y) (big : 21*2^106/20 + 4 < b)
    (lo : x ≤ p) (hi : q ≤ y) (hp : |p| ≤ 4) (hq : |q| ≤ 4)
    (gap : q-p = 10/2^106) : False := by
  have four : 4 ≤ b := by linarith only [big]
  have bound := nextThreeMotionInside cost lo hi (hp.trans four) (hq.trans four)
  have slope : 21*2^106/20 < b + if left then (p+q)/2 else -(p+q)/2 := by
    obtain ⟨pl, pu⟩ := abs_le.mp hp
    obtain ⟨ql, qu⟩ := abs_le.mp hq
    split <;> linarith only [big, pl, pu, ql, qu]
  rw [gap] at bound
  linarith only [bound, slope]

private theorem nextThreeMotionSmall {left : Bool} {b x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (cost : nextThreeMotionBudget left b x y) (big : 21*2^106/20 + 4 < b)
    (small : |x| < 5/2 ∨ |y| < 5/2) :
    ∃ (n : ℕ) (X : ℤ), n ≤ 9 ∧ |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short : y-x < 10/2^106 := by
    by_contra! long
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      exact nextThreeMotionTrial cost big le_rfl (p := x) (q := x+10/2^106)
        (by linarith only [long]) (h.le.trans (by norm_num))
        (by rw [abs_le]; constructor <;> linarith only [l, u]) (by ring)
    · obtain ⟨l, u⟩ := abs_lt.mp h
      exact nextThreeMotionTrial cost big (p := y-10/2^106) (q := y) (by linarith only [long])
        le_rfl (by rw [abs_le]; constructor <;> linarith only [l, u])
        (h.le.trans (by norm_num)) (by ring)
  obtain ⟨X, hX⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  obtain ⟨Y, hY⟩ := guardGrid_scaled (k := 106) hy.2.2 (hy.2.1.trans_le (by decide))
  have pos : (0 : ℚ) < 2^106 := by positivity
  have range : (0 : ℤ) ≤ Y-X ∧ Y-X < 10 := by
    have low := mul_le_mul_of_nonneg_left ord pos.le
    have high := (lt_div_iff₀' pos).mp short
    rw [mul_sub, hX, hY] at high
    rw [hX, hY] at low
    exact_mod_cast And.intro (sub_nonneg.mpr low) high
  let n := (Y-X).toNat
  have eq : (X : ℚ) + n = Y := by
    exact_mod_cast (show X + (n : ℤ) = Y by unfold n; omega)
  have ex := (eq_div_iff pos.ne').mpr ((mul_comm _ _).trans hX)
  have ey := (eq_div_iff pos.ne').mpr ((mul_comm _ _).trans (hY.trans eq.symm))
  refine ⟨n, X, by unfold n; omega, ?_, ?_, ex, ey⟩
  · rw [← ex, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      constructor <;> linarith only [l, u, short, ord]
  · rw [← ey, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      constructor <;> linarith only [l, u, short, ord]

-- At the upper center even the cheaper side spends at least eighteen.
private theorem nextThreeMotionEleven {left : Bool} {T u x y : ℚ}
    (big : 100 < T) (hu : u ≤ 1)
    (cost : nextThreeMotionBudget left (T-u) x y) (low : x ≤ 9-T) : y < 11-T := by
  by_contra! high
  have bound := nextThreeMotionInside cost low high
    (abs_le.mpr ⟨by linarith, by linarith⟩) (abs_le.mpr ⟨by linarith, by linarith⟩)
  split at bound <;> linarith only [big, hu, bound]

private theorem nextThreeMotionDeficit {x : ℚ} (hx : MarginState x)
    (box : |x| ≤ (first428Lower : ℚ)+1) (near : x < 11-((first428Lower : ℚ)+1)) :
    ∃ k : ℕ, x = (k : ℚ)-((first428Lower : ℚ)+1) := by
  have large : refutationLimit / 2 < |x| := by
    have gap : refutationLimit / 2 < (first428Lower : ℚ)+1-11 := by decide +kernel
    linarith only [gap, near, neg_le_abs x]
  obtain ⟨z, hz⟩ := rigidSide_integer hx.1 large
  have low : (0 : ℤ) ≤ z + (first428Lower + 1 : ℤ) := by
    exact_mod_cast (show (0 : ℚ) ≤ z + ((first428Lower : ℚ)+1) by
      linarith only [hz, (abs_le.mp box).1])
  refine ⟨(z + (first428Lower + 1 : ℤ)).toNat, hz.trans ?_⟩
  rw [eq_sub_iff_add_eq]
  exact_mod_cast (Int.toNat_of_nonneg low).symm

-- One unit ending at the negative speed switch already exhausts the budget.
private theorem nextThreeMotionExterior {left : Bool} {b x y : ℚ}
    (cost : nextThreeMotionBudget left b x y) (big : 21/2 < b) (lo : x ≤ -b-1) (hi : -b ≤ y) :
    False := by
  have bound := cost _ _ lo hi
  have hb : 0 ≤ b := by linarith only [big]
  have ha : |-b-1| = b+1 := by rw [abs_of_nonpos (by linarith only [big])]; ring
  have le : b ≤ b+1 := by linarith
  cases left <;>
    simp only [local_formula, speed, ha, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at bound <;>
    linarith only [bound, big]

private theorem nextThreeMotionRight {b x y : ℚ} (cost : nextThreeMotionBudget false b x y)
    (big : 21/2 < b) (lo : -b ≤ x) (hi : y ≤ 0) (unit : x+1 ≤ y) : False := by
  have bound := nextThreeMotionInside cost (p := x) (q := y) le_rfl le_rfl
    (abs_le.mpr ⟨lo, by linarith only [unit, big, hi]⟩)
    (abs_le.mpr ⟨by linarith only [unit, lo], by linarith only [big, hi]⟩)
  simp only [Bool.false_eq_true, ↓reduceIte] at bound
  have slope : 21/2 < b + -(x+y)/2 := by linarith only [unit, big, hi]
  have dist : 1 ≤ y-x := by linarith only [unit]
  linarith only [bound, slope, mul_le_mul_of_nonneg_right dist
    (show 0 ≤ b + -(x+y)/2 by linarith only [slope])]

private theorem nextThreeMotionFar {left : Bool} {b x y : ℚ} {i u j : ℕ}
    (hx : MarginState x) (hy : MarginState y)
    (bx : |x| ≤ (first428Lower : ℚ)+1) (by' : |y| ≤ (first428Lower : ℚ)+1)
    (ord : x ≤ y) (hu : u < i) (hj : i ≤ j) (cap : 2*(i+u)+j ≤ 11)
    (cost : nextThreeMotionBudget left b x y) :
    let T := (first428Lower : ℚ)+1
    ((b = T-u ∧ x = (j : ℚ)-T) ∨ (b = T-i ∧ y = (j : ℚ)-T)) →
    ∃ k K : ℕ, i ≤ k ∧ k ≤ K ∧ x = (k : ℚ)-T ∧ y = (K : ℚ)-T ∧
      |y| ≤ T-i ∧ (left = false → K = k) := by
  intro T fixed
  have size : 100 < T := by unfold T; decide +kernel
  have one : (u : ℚ) ≤ 1 := by exact_mod_cast (show u ≤ 1 by omega)
  have three : (i : ℚ) ≤ 3 := by exact_mod_cast (show i ≤ 3 by omega)
  have nine : (j : ℚ) ≤ 9 := by exact_mod_cast (show j ≤ 9 by omega)
  have top : y < 11-T := by
    rcases fixed with ⟨rfl, eq⟩ | ⟨_, eq⟩
    · exact nextThreeMotionEleven size one cost (by linarith only [eq, nine])
    · linarith only [eq, nine]
  obtain ⟨k, ex⟩ := nextThreeMotionDeficit hx bx (ord.trans_lt top)
  obtain ⟨K, ey⟩ := nextThreeMotionDeficit hy by' top
  change x = (k : ℚ)-T at ex
  change y = (K : ℚ)-T at ey
  have order : k ≤ K := by
    exact_mod_cast (show (k : ℚ) ≤ K by linarith only [ex, ey, ord])
  have low : T-i ≤ b := by
    rcases fixed with ⟨eq, _⟩ | ⟨eq, _⟩
    · rw [eq]
      exact sub_le_sub_left (Nat.cast_le.mpr hu.le) T
    · exact eq.ge
  have big : 21/2 < b := by linarith only [size, low, three]
  have start : (i : ℚ) ≤ k := by
    have above : (i : ℚ) ≤ j := Nat.cast_le.mpr hj
    rcases fixed with ⟨_, eq⟩ | ⟨hb, eq⟩
    · linarith only [above, ex, eq]
    · by_contra! short
      have unit : (k : ℚ)+1 ≤ i := by
        exact_mod_cast Nat.succ_le_of_lt (Nat.cast_lt.mp short)
      exact nextThreeMotionExterior cost big (by linarith only [unit, ex, hb])
        (by linarith only [above, eq, hb])
  have neg : y ≤ 0 := by linarith only [size, top]
  refine ⟨k, K, Nat.cast_le.mp start, order, ex, ey,
    abs_le.mpr ⟨by linarith only [ex, ord, start], by linarith only [neg, size, three]⟩, ?_⟩
  intro right
  subst left
  by_contra ne
  have unit : (k : ℚ)+1 ≤ K := by exact_mod_cast (show k+1 ≤ K by omega)
  exact nextThreeMotionRight cost big (by linarith only [start, ex, low])
    neg (by linarith only [unit, ex, ey])

-- Freeze both upper neighbors. Their sum determines the signed center change.
private theorem nextThreeMotionCap {A D x : ℚ} {i u K : ℕ} (hu : u < i)
    (small : -(5/2) < x) :
    let T := (first428Lower : ℚ)+1
    let h := H Paper.localFlux first428Step
    |A| ≤ T-i → |D| ≤ T-i → A+D = x+K-T →
    h (A,T-u,D) - h (A,T-i,D) ≤ 64/2^323 → 2*(i+u)+K ≤ 11 := by
  intro T h ha hd sum gap
  have pos : 0 < first428Step := by decide +kernel
  have dist : (1 : ℚ) ≤ (i : ℚ)-u := by
    rw [le_sub_iff_add_le, add_comm]
    exact_mod_cast Nat.succ_le_of_lt hu
  have le : T-i ≤ T-u := sub_le_sub_left (Nat.cast_le.mpr hu.le) T
  have lo := (abs_nonneg A).trans ha
  have hi := lo.trans le
  have cal : 2 = first428Step * (5*T-26/3) := by unfold T; decide +kernel
  have change : 2*(h (A,T-u,D) - h (A,T-i,D))/first428Step =
      ((i : ℚ)-u)*(2*((i : ℚ)+u)+K+x-26/3) := by
    rw [div_eq_iff pos.ne']
    simp only [h, H, local_formula, speed, abs_of_nonneg lo, abs_of_nonneg hi,
      max_eq_right ha, max_eq_right (ha.trans le), max_eq_left hd, max_eq_left (hd.trans le)]
    linarith only [congrArg (fun z => z*((i : ℚ)-u)) cal,
      congrArg (fun z => z*((i : ℚ)-u)*first428Step) sum]
  have bound : 2*(h (A,T-u,D) - h (A,T-i,D))/first428Step < 1/6 := by
    rw [div_lt_iff₀ pos]
    exact (mul_le_mul_of_nonneg_left gap (by norm_num : (0 : ℚ) ≤ 2)).trans_lt
      (by decide +kernel)
  rw [change] at bound
  by_contra! over
  have many : (12 : ℚ) ≤ 2*((i : ℚ)+u)+K := by
    exact_mod_cast (show 12 ≤ 2*(i+u)+K by omega)
  have factor : 5/6 < 2*((i : ℚ)+u)+K+x-26/3 := by linarith only [many, small]
  linarith only [bound, mul_le_mul dist factor.le (by norm_num) (by linarith only [dist])]

/-- Ordered motion at the next step-three grid point, under the signed gap
and a localized bound on neighbor cost at one of the two centers. -/
theorem compactDyadic_next_three_motion {a d A D : ℚ} {i u j : ℕ}
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (ba : |a| ≤ (first428Lower : ℚ)+1) (bd : |d| ≤ (first428Lower : ℚ)+1)
    (bA : |A| ≤ (first428Lower : ℚ)+1) (bD : |D| ≤ (first428Lower : ℚ)+1)
    (oa : a ≤ A) (od : d ≤ D)
    (hu : u < i) (hj : i ≤ j) (cap : 2*(i+u)+j ≤ 11) :
    let T := (first428Lower : ℚ)+1
    let h := H Paper.localFlux first428Step
    let l : Triple ℚ := (a,T-i,d)
    let v : Triple ℚ := (A,T-u,D)
    let near := fun x y : ℚ => (|x| < 5/2 ∧ y = (j : ℚ)-T) ∨ (|y| < 5/2 ∧ x = (j : ℚ)-T)
    h v - h l ≤ 64/2^323 →
    ((near a d ∧ 2*(h v - h (a,T-u,d))/first428Step ≤ 21/2) ∨
     (near A D ∧ 2*(h (A,T-i,D) - h l)/first428Step ≤ 21/2)) →
    ∃ (k K n : ℕ) (X : ℤ), i ≤ k ∧ k ≤ K ∧ 2*(i+u)+K ≤ 11 ∧ n ≤ 9 ∧
      |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        d = (k : ℚ)-T ∧ D = (K : ℚ)-T ∧ K = k) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        a = (k : ℚ)-T ∧ A = (K : ℚ)-T)) := by
  intro T h l v near gap hyp
  let fixed := fun b x y : ℚ => (b = T-u ∧ x = (j : ℚ)-T) ∨ (b = T-i ∧ y = (j : ℚ)-T)
  have three : (i : ℚ) ≤ 3 := by exact_mod_cast (show i ≤ 3 by omega)
  have size : (21 : ℚ)*2^106/20 + 7 < T := by unfold T; decide +kernel
  have choice : ∃ b : ℚ, (nextThreeMotionBudget true b a A ∧ nextThreeMotionBudget false b d D) ∧
      21*2^106/20 + 4 < b ∧
      (((|a| < 5/2 ∨ |A| < 5/2) ∧ fixed b d D) ∨
       ((|d| < 5/2 ∨ |D| < 5/2) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · have lt : (u : ℚ) < i := Nat.cast_lt.mpr hu
      refine ⟨T-u, nextThreeMotionSplit oa od cost, by linarith only [size, three, lt], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
    · refine ⟨T-i, nextThreeMotionSplit oa od cost, by linarith only [size, three], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
  have frozen : h (A,T-u,D) - h (A,T-i,D) ≤ 64/2^323 := by
    have pos : 0 < first428Step := by decide +kernel
    exact (sub_le_sub_left (highGeom_outer (b := T-i) pos oa od) (h v)).trans gap
  have four : 4 ≤ T-i := by linarith only [size, three]
  have lower {x y : ℚ} (ord : x ≤ y) (sm : |x| < 5/2 ∨ |y| < 5/2) : -(5/2) < y := by
    rcases sm with hx | hy
    · exact (abs_lt.mp hx).1.trans_le ord
    · exact (abs_lt.mp hy).1
  obtain ⟨b, ⟨lc, rc⟩, big, side⟩ := choice
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨n, X, hn, p, q, ex, ey⟩ := nextThreeMotionSmall ha hA oa lc big sm
    obtain ⟨k, K, lo, ord, ez, ew, bound, same⟩ :=
      nextThreeMotionFar hd hD bd bD od hu hj cap rc far
    have inside : |A| ≤ T-i := by rw [ey]; exact q.trans four
    refine ⟨k, K, n, X, lo, ord, ?_, hn, p, q, Or.inl ⟨ex, ey, ez, ew, same rfl⟩⟩
    exact nextThreeMotionCap hu (lower oa sm) inside bound (by rw [ew]; ring) frozen
  · obtain ⟨n, X, hn, p, q, ex, ey⟩ := nextThreeMotionSmall hd hD od rc big sm
    obtain ⟨k, K, lo, ord, ez, ew, bound, _⟩ :=
      nextThreeMotionFar ha hA ba bA oa hu hj cap lc far
    have inside : |D| ≤ T-i := by rw [ey]; exact q.trans four
    refine ⟨k, K, n, X, lo, ord, ?_, hn, p, q, Or.inr ⟨ex, ey, ez, ew⟩⟩
    exact nextThreeMotionCap hu (lower od sm) bound inside (by rw [ew]; ring) frozen

end NumSpec.Edge
