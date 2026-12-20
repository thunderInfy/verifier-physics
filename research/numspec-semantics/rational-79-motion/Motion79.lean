namespace NumSpec.Edge

-- Hold the opposite neighbor fixed while measuring a subinterval.
private def grid79MotionBudget (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p z : ℚ, x ≤ p → z ≤ y →
    (if left then 2 * (eval z b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b z Paper.localFlux)) ≤ 1

private theorem grid79MotionSplit {r b a d A D : ℚ}
    (hr : 0 < r) (oa : a ≤ A) (od : d ≤ D)
    (cost : 2*(H Paper.localFlux r (A,b,D) - H Paper.localFlux r (a,b,d))/r ≤ 1) :
    grid79MotionBudget true b a A ∧ grid79MotionBudget false b d D := by
  rw [div_le_iff₀ hr] at cost
  constructor
  · intro p z hp hz
    have low := highGeom_outer (b := b) hr hp (le_refl d)
    have high := highGeom_outer (b := b) hr hz od
    apply le_of_mul_le_mul_left _ hr
    simp only [H, ↓reduceIte] at low high cost ⊢
    linarith only [low, high, cost]
  · intro p z hp hz
    have low := highGeom_outer (b := b) hr (le_refl a) hp
    have high := highGeom_outer (b := b) hr oa hz
    apply le_of_mul_le_mul_left _ hr
    simp only [H, Bool.false_eq_true, ↓reduceIte] at low high cost ⊢
    linarith only [low, high, cost]

private theorem grid79MotionInside {left : Bool} {b x y p z : ℚ}
    (budget : grid79MotionBudget left b x y) (lo : x ≤ p) (hi : z ≤ y)
    (hp : |p| ≤ b) (hz : |z| ≤ b) :
    (z-p)*(b + if left then (p+z)/2 else -(p+z)/2) ≤ 1 := by
  have h := budget p z lo hi
  have hb := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg hb, max_eq_left hp, max_eq_right hp,
      max_eq_left hz, max_eq_right hz, Bool.false_eq_true, ↓reduceIte] at h ⊢ <;>
    linarith only [h]

-- Test three mesh intervals adjacent to whichever endpoint is small.
private theorem grid79MotionShort {left : Bool} {b x y : ℚ}
    (budget : grid79MotionBudget left b x y) (big : 2^106 < 3*(b-2))
    (small : |x| < 5/4 ∨ |y| < 5/4) : y-x < 3/2^106 := by
  by_contra! long
  obtain ⟨p, z, lo, hi, gap, pl, zu⟩ :
      ∃ p z : ℚ, x ≤ p ∧ z ≤ y ∧ z-p = 3/2^106 ∧ -2 ≤ p ∧ z ≤ 2 := by
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      refine ⟨x, x+3/2^106, le_rfl, ?_, by ring, ?_, ?_⟩ <;> linarith only [long, l, u]
    · obtain ⟨l, u⟩ := abs_lt.mp h
      refine ⟨y-3/2^106, y, ?_, le_rfl, by ring, ?_, ?_⟩ <;> linarith only [long, l, u]
  have bound := grid79MotionInside budget lo hi
    (abs_le.mpr (by constructor <;> linarith only [pl, zu, gap, big]))
    (abs_le.mpr (by constructor <;> linarith only [pl, zu, gap, big]))
  rw [gap] at bound
  split at bound <;> linarith only [bound, big, pl, zu, gap]

private theorem grid79MotionSmall {left : Bool} {b x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (budget : grid79MotionBudget left b x y) (big : 2^106 < 3*(b-2))
    (small : |x| < 5/4 ∨ |y| < 5/4) :
    ∃ (n : ℕ) (X : ℤ), n ≤ 2 ∧ |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short := grid79MotionShort budget big small
  have bounds : |x| ≤ 4 ∧ |y| ≤ 4 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith only [l, u, ord, short]
  obtain ⟨X, hX⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  obtain ⟨Y, hY⟩ := guardGrid_scaled (k := 106) hy.2.2 (hy.2.1.trans_le (by decide))
  have pos : (0 : ℚ) < 2^106 := by positivity
  have range : (0 : ℤ) ≤ Y-X ∧ Y-X < 3 := by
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
  · rw [← ex]
    exact bounds.1
  · rw [← ey]
    exact bounds.2

-- A compact field this close to -T cannot have denominator four or larger.
private theorem grid79MotionIndex {T x : ℚ} (grid : ∃ t : ℤ, 2*T = t)
    (large : 10^32 < 4*(T-10)) (hx : MarginState x)
    (box : |x| ≤ T) (top : x ≤ 4-T) :
    ∃ k : ℕ, x = (k : ℚ)/2-T ∧ k ≤ 8 := by
  have den : x.den < 4 := by
    by_contra! h
    have four : (4 : ℚ) ≤ x.den := by exact_mod_cast h
    have cap : |x| ≤ (10 : ℚ)^32 / 4 := by
      rw [abs_fraction]
      exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity) four
    linarith only [cap, neg_le_abs x, top, large]
  obtain ⟨z, hz⟩ := guardGrid_scaled (k := 1) hx.2.2 den
  rw [pow_one] at hz
  obtain ⟨t, ht⟩ := grid
  have range : (0 : ℤ) ≤ z+t ∧ z+t ≤ 8 := by
    have h : (0 : ℚ) ≤ z+(t : ℚ) ∧ z+(t : ℚ) ≤ 8 := by
      constructor <;> linarith only [hz, ht, top, (abs_le.mp box).1]
    exact_mod_cast h
  have eq : ((z+t).toNat : ℚ) = z+(t : ℚ) := by
    exact_mod_cast Int.toNat_of_nonneg range.1
  exact ⟨(z+t).toNat, by linarith only [eq, hz, ht], by omega⟩

-- The last exterior half-step uses the neighbor's magnitude as speed.
private theorem grid79MotionOutside {left : Bool} {b x y : ℚ}
    (budget : grid79MotionBudget left b x y) (big : 4 < b)
    (lo : x ≤ -b-1/2) (hi : -b ≤ y) : False := by
  have h := budget _ _ lo hi
  have hb : 0 ≤ b := by linarith only [big]
  have mag : |-b-1/2| = b+1/2 := by
    rw [abs_of_nonpos (by linarith only [big])]
    ring
  have le : b ≤ b+1/2 := by linarith
  cases left <;>
    simp only [local_formula, speed, mag, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at h <;>
    linarith only [h, big]

private theorem grid79MotionFar {left : Bool} {b x y T : ℚ} {m j : ℕ}
    (grid : ∃ t : ℤ, 2*T = t) (large : 10^32 < 4*(T-10))
    (hx : MarginState x) (hy : MarginState y) (bx : |x| ≤ T) (by' : |y| ≤ T)
    (ord : x ≤ y) (hm : m ≤ 2) (hj : m ≤ j ∧ j ≤ 4)
    (budget : grid79MotionBudget left b x y)
    (fixed : (b = T ∧ x = (j : ℚ)/2-T) ∨ (b = T-(m : ℚ)/2 ∧ y = (j : ℚ)/2-T)) :
    ∃ k K : ℕ, m ≤ k ∧ k ≤ K ∧ K ≤ 8 ∧ x = (k : ℚ)/2-T ∧ y = (K : ℚ)/2-T ∧
      (left = false → K = k) := by
  have two : (m : ℚ) ≤ 2 := by exact_mod_cast hm
  have four : (j : ℚ) ≤ 4 := by exact_mod_cast hj.2
  have low : T-(m : ℚ)/2 ≤ b := by
    rcases fixed with ⟨eq, _⟩ | ⟨eq, _⟩
    · linarith only [eq, Nat.cast_nonneg (α := ℚ) m]
    · exact eq.ge
  have big : 4 < b := by linarith only [low, two, large]
  have start : x ≤ 2-T := by
    rcases fixed with ⟨_, eq⟩ | ⟨_, eq⟩ <;> linarith only [eq, ord, four]
  have top : y ≤ 4-T := by
    by_contra! past
    have h := grid79MotionInside budget start past.le
      (abs_le.mpr (by constructor <;> linarith only [low, two, large]))
      (abs_le.mpr (by constructor <;> linarith only [low, two, large]))
    split at h <;> linarith only [h, low, two, large]
  obtain ⟨k, ex, _⟩ := grid79MotionIndex grid large hx bx (ord.trans top)
  obtain ⟨K, ey, cap⟩ := grid79MotionIndex grid large hy by' top
  have order : k ≤ K := by
    exact_mod_cast (show (k : ℚ) ≤ K by linarith only [ex, ey, ord])
  have lower : m ≤ k := by
    rcases fixed with ⟨_, eq⟩ | ⟨hb, eq⟩
    · have same : k = j := by
        exact_mod_cast (show (k : ℚ) = j by linarith only [ex, eq])
      exact same.symm ▸ hj.1
    · by_contra! lt
      have unit : (k : ℚ)+1 ≤ m := by exact_mod_cast Nat.succ_le_of_lt lt
      have above : (m : ℚ) ≤ j := by exact_mod_cast hj.1
      exact grid79MotionOutside budget big (by linarith only [ex, unit, hb])
        (by linarith only [above, eq, hb])
  refine ⟨k, K, lower, order, cap, ex, ey, ?_⟩
  intro right
  subst left
  by_contra ne
  have unit : (k : ℚ)+1 ≤ K := by exact_mod_cast (show k+1 ≤ K by omega)
  have mk : (m : ℚ) ≤ k := by exact_mod_cast lower
  have h := grid79MotionInside budget (p := x) (z := x+1/2) le_rfl
    (by linarith only [ex, ey, unit])
    (abs_le.mpr (by constructor <;> linarith only [ex, mk, low, start, big, large]))
    (abs_le.mpr (by constructor <;> linarith only [ex, mk, low, start, big, large]))
  simp only [Bool.false_eq_true, ↓reduceIte] at h
  linarith only [h, big, start, large]

/-- A unit budget at the opposite center permits at most two fine steps.
The far neighbor has a half-grid deficit and can move only on the left. -/
theorem compactDyadic_79_motion {r T : ℚ} {a d A D : ℚ} {m j : ℕ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bA : |A| ≤ T) (bD : |D| ≤ T)
    (oa : a ≤ A) (od : d ≤ D)
    (hm : 1 ≤ m ∧ m ≤ 2) (hj : m ≤ j ∧ j ≤ 4) :
    let h := H Paper.localFlux r
    let u : Triple ℚ := (a,T-(m : ℚ)/2,d)
    let v : Triple ℚ := (A,T,D)
    let near := fun x y : ℚ => (|x| < 5/4 ∧ y = (j : ℚ)/2-T) ∨ (|y| < 5/4 ∧ x = (j : ℚ)/2-T)
    ((near a d ∧ 2*(h v - h (a,T,d))/r ≤ 1) ∨
     (near A D ∧ 2*(h (A,T-(m : ℚ)/2,D) - h u)/r ≤ 1)) →
    ∃ (k K n : ℕ) (X : ℤ), m ≤ k ∧ k ≤ K ∧ K ≤ 8 ∧ n ≤ 2 ∧
      |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        d = (k : ℚ)/2-T ∧ D = (K : ℚ)/2-T ∧ K = k) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        a = (k : ℚ)/2-T ∧ A = (K : ℚ)/2-T)) := by
  intro h u v near hyp
  have grid : ∃ t : ℤ, 2*T = t := by
    rcases step with ⟨_, rfl⟩ | ⟨_, rfl⟩
    · exact ⟨74175669407640394693292804703145, by decide +kernel⟩
    · exact ⟨57692187317053640317005514769113, by decide +kernel⟩
  obtain ⟨hr, large, size⟩ : 0 < r ∧ 10^32 < 4*(T-10) ∧ 2^106 < 3*(T-3) := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> decide +kernel
  let fixed := fun b x y : ℚ =>
    (b = T ∧ x = (j : ℚ)/2-T) ∨ (b = T-(m : ℚ)/2 ∧ y = (j : ℚ)/2-T)
  have choice : ∃ b : ℚ, (grid79MotionBudget true b a A ∧ grid79MotionBudget false b d D) ∧
      2^106 < 3*(b-2) ∧
      (((|a| < 5/4 ∨ |A| < 5/4) ∧ fixed b d D) ∨
       ((|d| < 5/4 ∨ |D| < 5/4) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · refine ⟨T, grid79MotionSplit hr oa od cost, by linarith only [size], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
    · have two : (m : ℚ) ≤ 2 := by exact_mod_cast hm.2
      refine ⟨T-(m : ℚ)/2, grid79MotionSplit hr oa od cost, by linarith only [size, two], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
  obtain ⟨b, ⟨lc, rc⟩, big, side⟩ := choice
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨n, X, hn, l, w, ex, ey⟩ := grid79MotionSmall ha hA oa lc big sm
    obtain ⟨k, K, lo, ord, top, ez, ew, same⟩ :=
      grid79MotionFar grid large hd hD bd bD od hm.2 hj rc far
    exact ⟨k, K, n, X, lo, ord, top, hn, l, w, Or.inl ⟨ex, ey, ez, ew, same rfl⟩⟩
  · obtain ⟨n, X, hn, l, w, ex, ey⟩ := grid79MotionSmall hd hD od rc big sm
    obtain ⟨k, K, lo, ord, top, ez, ew, _⟩ :=
      grid79MotionFar grid large ha hA ba bA oa hm.2 hj lc far
    exact ⟨k, K, n, X, lo, ord, top, hn, l, w, Or.inr ⟨ex, ey, ez, ew⟩⟩

end NumSpec.Edge
