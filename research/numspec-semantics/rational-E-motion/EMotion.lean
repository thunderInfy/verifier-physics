namespace NumSpec.Edge

-- The bound applies to every subinterval of the chosen neighbor motion.
private def eMotionBudget (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p q : ℚ, x ≤ p → q ≤ y →
    (if left then 2 * (eval q b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b q Paper.localFlux)) ≤ 7

private theorem eMotionSplit {a d A D b : ℚ} (oa : a ≤ A) (od : d ≤ D)
    (cost : 2 * (H Paper.localFlux first428Step (A,b,D) -
      H Paper.localFlux first428Step (a,b,d)) / first428Step ≤ 7) :
    eMotionBudget true b a A ∧ eMotionBudget false b d D := by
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

private theorem eMotionInside {left : Bool} {b x y p q : ℚ}
    (cost : eMotionBudget left b x y) (lo : x ≤ p) (hi : q ≤ y)
    (hp : |p| ≤ b) (hq : |q| ≤ b) :
    (q-p) * (b + if left then (p+q)/2 else -(p+q)/2) ≤ 7 := by
  have bound := cost p q lo hi
  have pos := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg pos, max_eq_left hp, max_eq_left hq,
      max_eq_right hp, max_eq_right hq, Bool.false_eq_true, ↓reduceIte] at bound ⊢ <;>
    linarith only [bound]

private theorem eMotionTrial {left : Bool} {b x y p q : ℚ}
    (cost : eMotionBudget left b x y) (big : 2^106 + 4 < b)
    (lo : x ≤ p) (hi : q ≤ y) (hp : |p| ≤ 4) (hq : |q| ≤ 4)
    (gap : q-p = 7/2^106) : False := by
  have four : 4 ≤ b := by linarith only [big]
  have bound := eMotionInside cost lo hi (hp.trans four) (hq.trans four)
  have slope : 2^106 < b + if left then (p+q)/2 else -(p+q)/2 := by
    obtain ⟨pl, pu⟩ := abs_le.mp hp
    obtain ⟨ql, qu⟩ := abs_le.mp hq
    split <;> linarith only [big, pl, pu, ql, qu]
  rw [gap] at bound
  linarith only [bound, slope]

private theorem eMotionSmall {left : Bool} {b x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (cost : eMotionBudget left b x y) (big : 2^106 + 4 < b)
    (small : |x| < 5/2 ∨ |y| < 5/2) :
    ∃ (n : ℕ) (X : ℤ), n ≤ 6 ∧ |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short : y-x < 7/2^106 := by
    by_contra! long
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      exact eMotionTrial cost big le_rfl (p := x) (q := x+7/2^106)
        (by linarith only [long]) (h.le.trans (by norm_num))
        (by rw [abs_le]; constructor <;> linarith only [l, u]) (by ring)
    · obtain ⟨l, u⟩ := abs_lt.mp h
      exact eMotionTrial cost big (p := y-7/2^106) (q := y) (by linarith only [long])
        le_rfl (by rw [abs_le]; constructor <;> linarith only [l, u])
        (h.le.trans (by norm_num)) (by ring)
  obtain ⟨X, hX⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  obtain ⟨Y, hY⟩ := guardGrid_scaled (k := 106) hy.2.2 (hy.2.1.trans_le (by decide))
  have pos : (0 : ℚ) < 2^106 := by positivity
  have range : (0 : ℤ) ≤ Y-X ∧ Y-X < 7 := by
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

-- Any initial deficit at most four must stop before nine.
private theorem eMotionNine {left : Bool} {x y : ℚ}
    (cost : eMotionBudget left first428Lower x y) (low : x ≤ 4-(first428Lower : ℚ)) :
    y < 9-(first428Lower : ℚ) := by
  by_contra! high
  have bound := eMotionInside cost low high (by decide +kernel) (by decide +kernel)
  cases left <;> revert bound <;> decide +kernel

private theorem eMotionDeficit {x : ℚ} (hx : MarginState x)
    (box : |x| ≤ (first428Lower : ℚ)) (near : x < 9-(first428Lower : ℚ)) :
    ∃ k : ℕ, x = (k : ℚ)-first428Lower ∧ k ≤ 8 := by
  have large : refutationLimit / 2 < |x| := by
    have gap : refutationLimit / 2 < (first428Lower : ℚ) - 9 := by decide +kernel
    linarith only [gap, near, neg_le_abs x]
  obtain ⟨z, hz⟩ := rigidSide_integer hx.1 large
  have range : (0 : ℤ) ≤ z + first428Lower ∧ z + first428Lower < 9 := by
    have h : (0 : ℚ) ≤ z + (first428Lower : ℚ) ∧ z + (first428Lower : ℚ) < 9 := by
      constructor <;> linarith only [hz, (abs_le.mp box).1, near]
    exact_mod_cast h
  refine ⟨(z + first428Lower).toNat, hz.trans ?_, by omega⟩
  rw [eq_sub_iff_add_eq]
  exact_mod_cast (Int.toNat_of_nonneg range.1).symm

-- One unit ending at the negative speed switch already exhausts the budget.
private theorem eMotionExterior {left : Bool} {b x y : ℚ}
    (cost : eMotionBudget left b x y) (big : 7 < b) (lo : x ≤ -b-1) (hi : -b ≤ y) :
    False := by
  have bound := cost _ _ lo hi
  have hb : 0 ≤ b := by linarith only [big]
  have ha : |-b-1| = b+1 := by rw [abs_of_nonpos (by linarith only [big])]; ring
  have le : b ≤ b+1 := by linarith
  cases left <;>
    simp only [local_formula, speed, ha, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at bound <;>
    linarith only [bound, big]

private theorem eMotionRight {b x y : ℚ} (cost : eMotionBudget false b x y)
    (big : 7 < b) (lo : -b ≤ x) (hi : y ≤ 0) (unit : x+1 ≤ y) : False := by
  have bound := eMotionInside cost (p := x) (q := y) le_rfl le_rfl
    (abs_le.mpr ⟨lo, by linarith only [unit, big, hi]⟩)
    (abs_le.mpr ⟨by linarith only [unit, lo], by linarith only [big, hi]⟩)
  simp only [Bool.false_eq_true, ↓reduceIte] at bound
  have slope : 7 < b + -(x+y)/2 := by linarith only [unit, big, hi]
  have dist : 1 ≤ y-x := by linarith only [unit]
  linarith only [bound, slope, mul_le_mul_of_nonneg_right dist
    (show 0 ≤ b + -(x+y)/2 by linarith only [slope])]

private theorem eMotionFar {left : Bool} {b x y : ℚ} {i j : ℕ}
    (hx : MarginState x) (hy : MarginState y)
    (bx : |x| ≤ (first428Lower : ℚ)) (by' : |y| ≤ (first428Lower : ℚ))
    (ord : x ≤ y) (hi : 1 ≤ i ∧ i ≤ 2) (hj : i ≤ j ∧ 2*i+j ≤ 6)
    (cost : eMotionBudget left b x y)
    (fixed : (b = first428Lower ∧ x = (j : ℚ)-first428Lower) ∨
      (b = (first428Lower : ℚ)-i ∧ y = (j : ℚ)-first428Lower)) :
    ∃ k K : ℕ, i ≤ k ∧ 2*i+k ≤ 6 ∧ k ≤ K ∧ K ≤ 8 ∧
      x = (k : ℚ)-first428Lower ∧ y = (K : ℚ)-first428Lower ∧ (left = false → K = k) := by
  have small : (j : ℚ) ≤ 4 := by exact_mod_cast (show j ≤ 4 by omega)
  have top : y < 9-(first428Lower : ℚ) := by
    rcases fixed with ⟨rfl, eq⟩ | ⟨_, eq⟩
    · exact eMotionNine cost (by linarith only [eq, small])
    · linarith only [eq, small]
  obtain ⟨k, ex, _⟩ := eMotionDeficit hx bx (ord.trans_lt top)
  obtain ⟨K, ey, cap⟩ := eMotionDeficit hy by' top
  have order : k ≤ K := by
    exact_mod_cast (show (k : ℚ) ≤ K by linarith only [ex, ey, ord])
  have size : (100 : ℚ) < first428Lower := by decide +kernel
  have two : (i : ℚ) ≤ 2 := by exact_mod_cast hi.2
  have low : (first428Lower : ℚ)-i ≤ b := by
    rcases fixed with ⟨eq, _⟩ | ⟨eq, _⟩
    · linarith only [eq, Nat.cast_nonneg (α := ℚ) i]
    · exact eq.ge
  have big : 7 < b := by linarith only [size, low, two]
  have range : i ≤ k ∧ 2*i+k ≤ 6 := by
    rcases fixed with ⟨_, eq⟩ | ⟨hb, eq⟩
    · have same : k = j := by
        exact_mod_cast (show (k : ℚ) = j by linarith only [ex, eq])
      rwa [same]
    · have same : K = j := by
        exact_mod_cast (show (K : ℚ) = j by linarith only [ey, eq])
      refine ⟨?_, by omega⟩
      by_contra! short
      have unit : (k : ℚ)+1 ≤ i := by exact_mod_cast Nat.succ_le_of_lt short
      have above : (i : ℚ) ≤ j := by exact_mod_cast hj.1
      exact eMotionExterior cost big (by linarith only [unit, ex, hb])
        (by linarith only [above, eq, hb])
  refine ⟨k, K, range.1, range.2, order, cap, ex, ey, ?_⟩
  intro right
  subst left
  by_contra ne
  have unit : (k : ℚ)+1 ≤ K := by exact_mod_cast (show k+1 ≤ K by omega)
  have start : (i : ℚ) ≤ k := by exact_mod_cast range.1
  exact eMotionRight cost big (by linarith only [start, ex, low])
    (by linarith only [size, top]) (by linarith only [unit, ex, ey])

/-- A localized pair with scaled neighbor cost at most seven lies in the finite
deficit and displacement ranges. Only a far neighbor on the left can move. -/
theorem compactDyadic_E_motion {a d A D : ℚ} {i j : ℕ}
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (ba : |a| ≤ (first428Lower : ℚ)) (bd : |d| ≤ (first428Lower : ℚ))
    (bA : |A| ≤ (first428Lower : ℚ)) (bD : |D| ≤ (first428Lower : ℚ))
    (oa : a ≤ A) (od : d ≤ D)
    (hi : 1 ≤ i ∧ i ≤ 2) (hj : i ≤ j ∧ 2*i+j ≤ 6) :
    let S : ℚ := first428Lower
    let h := H Paper.localFlux first428Step
    let u : Triple ℚ := (a,S-i,d)
    let v : Triple ℚ := (A,S,D)
    let near := fun x y : ℚ => (|x| < 5/2 ∧ y = (j : ℚ)-S) ∨ (|y| < 5/2 ∧ x = (j : ℚ)-S)
    ((near a d ∧ 2*(h v - h (a,S,d))/first428Step ≤ 7) ∨
     (near A D ∧ 2*(h (A,S-i,D) - h u)/first428Step ≤ 7)) →
    ∃ (k K n : ℕ) (X : ℤ), i ≤ k ∧ 2*i+k ≤ 6 ∧ k ≤ K ∧ K ≤ 8 ∧ n ≤ 6 ∧
      |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        d = (k : ℚ)-S ∧ D = (K : ℚ)-S ∧ K = k) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        a = (k : ℚ)-S ∧ A = (K : ℚ)-S)) := by
  intro S h u v near hyp
  let fixed := fun b x y : ℚ => (b = S ∧ x = (j : ℚ)-S) ∨ (b = S-i ∧ y = (j : ℚ)-S)
  have choice : ∃ b : ℚ, (eMotionBudget true b a A ∧ eMotionBudget false b d D) ∧
      2^106 + 4 < b ∧
      (((|a| < 5/2 ∨ |A| < 5/2) ∧ fixed b d D) ∨
       ((|d| < 5/2 ∨ |D| < 5/2) ∧ fixed b a A)) := by
    have size : (2 : ℚ)^106 + 6 < S := by unfold S; decide +kernel
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · refine ⟨S, eMotionSplit oa od cost, by linarith only [size], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
    · have two : (i : ℚ) ≤ 2 := by exact_mod_cast hi.2
      refine ⟨S-i, eMotionSplit oa od cost, by linarith only [size, two], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
  obtain ⟨b, ⟨lc, rc⟩, big, side⟩ := choice
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨n, X, hn, l, r, ex, ey⟩ := eMotionSmall ha hA oa lc big sm
    obtain ⟨k, K, lo, cap, ord, top, ez, ew, same⟩ := eMotionFar hd hD bd bD od hi hj rc far
    exact ⟨k, K, n, X, lo, cap, ord, top, hn, l, r, Or.inl ⟨ex, ey, ez, ew, same rfl⟩⟩
  · obtain ⟨n, X, hn, l, r, ex, ey⟩ := eMotionSmall hd hD od rc big sm
    obtain ⟨k, K, lo, cap, ord, top, ez, ew, _⟩ := eMotionFar ha hA ba bA oa hi hj lc far
    exact ⟨k, K, n, X, lo, cap, ord, top, hn, l, r, Or.inr ⟨ex, ey, ez, ew⟩⟩

end NumSpec.Edge
