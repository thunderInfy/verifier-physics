namespace NumSpec.Edge

/- Fixed neighbors and the center half grid -/

private theorem sevenNextLimits {r T : ℚ} (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573) :
    0 < r ∧ 31*10^30 < T ∧ 5*T - 2/r + 2*10^32/(r*2^299) < 9/2 ∧
      5*T - 2/r = 31/7 ∧ ∃ n : ℤ, T*2 = (n : ℚ) := by
  obtain ⟨rfl, rfl⟩ := step
  exact ⟨by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel,
    74175669407640394693292804703146, by decide +kernel⟩

-- The one-sided bound gives a strict lower bound on the sum of increments.
private theorem sevenNextLocalize {r T a d s t : ℚ} (hr : 0 < r)
    (large : 31*10^30 < T) (budget : 5*T - 2/r + 2*10^32/(r*2^299) < 9/2)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    (t-s)*(5*T-9/2) < (threeG t a - threeG s a) + (threeG t d - threeG s d) ∧
      (|a| < 5/4 ∨ |d| < 5/4) ∧ T-23/8 < min |s| |t| := by
  have h := sub_pos.mpr lt
  have err := mul_lt_mul_of_pos_right (margin_spacing hs ht lt).1
    (show 0 < 2*10^32/(r*2^299) by positivity)
  have bound := div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_left gap (show (0 : ℚ) ≤ 2 by norm_num)) hr.le
  rw [centers79_change hr] at bound
  have cancel : (1/10^32)*(2*10^32/(r*2^299)) = 2*(1/2^299)/r := by
    generalize (2 : ℚ)^299 = q
    ring
  rw [cancel] at err
  generalize (2 : ℚ)^299 = q at err bound budget
  have lower : (t-s)*(5*T-9/2) <
      (threeG t a - threeG s a) + (threeG t d - threeG s d) := by
    linarith only [bound, err, mul_lt_mul_of_pos_left budget h]
  have total : 5*T-9/2 < 2*T + 2*min |s| |t| + |a| + |d| := by
    apply lt_of_mul_lt_mul_left _ h.le
    linarith only [lower, sec427_neighbor lt bs bt ba, sec427_neighbor lt bs bt bd]
  have outer : |a| < 5/4 ∨ |d| < 5/4 := by
    rcases small with ha | hs' | ht' | hd
    · exact Or.inl ha
    · linarith only [total, ba, bd, (min_le_left |s| |t|).trans_lt hs', large]
    · linarith only [total, ba, bd, (min_le_right |s| |t|).trans_lt ht', large]
    · exact Or.inr hd
  refine ⟨lower, outer, ?_⟩
  rcases outer with ha | hd
  · linarith only [total, ha, bd]
  · linarith only [total, hd, ba]

/-- A fixed-neighbor gap this small excludes a center interval meeting zero. -/
private theorem sevenNextSign {r T a d s t : ℚ}
    (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573)
    (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299) :
    0 < s ∨ t < 0 := by
  obtain ⟨hr, large, budget, _⟩ := sevenNextLimits step
  obtain ⟨lower, _, near⟩ := sevenNextLocalize hr large budget hs ht ba bd bs bt lt small gap
  by_contra! cross
  have mid : |(s+t)/2| ≤ 3/2 := by
    rw [abs_of_nonpos cross.1, abs_of_nonneg cross.2, lt_min_iff] at near
    exact abs_le.mpr ⟨by linarith only [near.2, (abs_le.mp bs).1],
      by linarith only [near.1, (abs_le.mp bt).2]⟩
  have high : 5*T-9/2 < 2*(2*T + |(s+t)/2|) := by
    apply lt_of_mul_lt_mul_left _ (sub_nonneg.mpr lt.le)
    linarith only [lower, margin_neighbor lt bs bt ba, margin_neighbor lt bs bt bd]
  linarith only [high, mid, large]

-- Only five center pairs survive the integer deficit.
private theorem sevenNextRows {r T x y s t : ℚ}
    (cap : 5*T - 2/r = 31/7) (small : |x| < 5/4)
    (lt : s < t) (inside : -y ≤ s) (high : 5*T-9/2 < 2*(s+t)-x-y)
    {m u j : ℕ} (sm : s = T-(m : ℚ)/2) (tu : t = T-(u : ℚ)/2)
    (yj : y = (j : ℚ)/2-T) :
    -(75 : ℚ)/28 < (t-s)*(2/r - (2*(s+t)-x-y)) ∧
      u < m ∧ 3*m + 2*u ≤ 11 ∧ m ≤ j ∧ j ≤ 9 := by
  have lo := (abs_lt.mp small).1
  have um : u < m := by
    exact_mod_cast (show (u : ℚ) < m by linarith only [lt, sm, tu])
  have mj : m ≤ j := by
    exact_mod_cast (show (m : ℚ) ≤ j by linarith only [inside, sm, yj])
  have deficit : 2*(2*(m+u)+j) < 23 := by
    exact_mod_cast (show 2*(2*((m : ℚ)+u)+j) < 23 by linarith only [high, lo, sm, tu, yj])
  refine ⟨?_, um, by omega, mj, by omega⟩
  have low : (m : ℚ) ≤ j := by exact_mod_cast mj
  rw [sm, tu, yj]
  have pairs : (m = 1 ∧ u = 0) ∨ (m = 2 ∧ u = 0) ∨ (m = 2 ∧ u = 1) ∨
      (m = 3 ∧ u = 0) ∨ (m = 3 ∧ u = 1) := by omega
  rcases pairs with h | h | h | h | h <;> obtain ⟨rfl, rfl⟩ := h <;>
    norm_num only [Nat.cast_zero, Nat.cast_one, Nat.cast_ofNat] at low ⊢ <;>
    linarith only [low, cap, lo]

private theorem sevenNextPositive {r T x y s t : ℚ}
    (large : 31*10^30 < T) (cap : 5*T - 2/r = 31/7) (top : ∃ n : ℤ, T*2 = (n : ℚ))
    (hs : MarginState s) (ht : MarginState t) (hy : MarginState y)
    (bs : |s| ≤ T) (bt : |t| ≤ T) (by' : |y| ≤ T)
    (lt : s < t) (pos : 0 < s) (near : T-23/8 < min |s| |t|) (small : |x| < 5/4)
    (lower : (t-s)*(5*T-9/2) < (threeG t x - threeG s x) + (threeG t y - threeG s y)) :
    -(75 : ℚ)/28 < (t-s)*(2/r) - ((threeG t x - threeG s x) + (threeG t y - threeG s y)) ∧
    ∃ m u j : ℕ, u < m ∧ 3*m + 2*u ≤ 11 ∧ m ≤ j ∧ j ≤ 9 ∧
      s = T-(m : ℚ)/2 ∧ t = T-(u : ℚ)/2 ∧ y = (j : ℚ)/2-T := by
  have h := sub_pos.mpr lt
  have tm := (abs_le.mp bt).2
  have close := near.trans_le (min_le_left _ _)
  rw [abs_of_pos pos] at close
  have high : 99/100*T < s := by linarith only [large, close]
  have big : 10^32/4 < 99/100*T := by linarith only [large]
  have cost : 3*T*(t-s) - (threeG t y - threeG s y) ≤ 2*(3*(t-s)) := by
    have bx : |x| ≤ T := by linarith only [small, large]
    have upper : T + min |s| |t| + |x| ≤ 2*T+5/4 := by
      linarith only [small, (min_le_left |s| |t|).trans bs]
    linarith only [lower, h, (sec427_neighbor lt bs bt bx).trans
      (mul_le_mul_of_nonneg_left upper h.le)]
  have first : 3*(t-s) < T*(T/10^62) := by
    have sq := sq_nonneg (T-31*10^30)
    linarith only [sq, large, tm, close]
  have second : 3*(t-s) < T*((t-s)/10^29) := by
    linarith only [mul_lt_mul_of_pos_right large h, h]
  obtain ⟨low, inside⟩ := center214_neighbor hs hy lt (by linarith only [large]) high
    tm by' first second cost
  have neg : y < 0 := by linarith only [large, low]
  have ix : |x| ≤ s := by linarith only [small, big, high]
  rw [centers79_increment lt ix, centers79_increment lt inside, ← mul_add,
    show s+t-x+(s+t-y) = 2*(s+t)-x-y by ring] at lower ⊢
  rw [← mul_sub]
  rw [abs_of_neg neg] at inside
  obtain ⟨m, sm⟩ := centers79_grid top hs ((big.trans high).trans_le (le_abs_self s)) bs
  obtain ⟨u, tu⟩ := centers79_grid top ht (((big.trans high).trans lt).trans_le (le_abs_self t)) bt
  obtain ⟨j, yj⟩ := centers79_grid top hy
    (by rw [abs_of_neg neg]; linarith only [big, low]) by'
  rw [abs_of_pos pos] at sm
  rw [abs_of_pos (pos.trans lt)] at tu
  rw [abs_of_neg neg] at yj
  have eq : y = (j : ℚ)/2-T := by linarith only [yj]
  obtain ⟨bound, um, pairs, mj, nine⟩ := sevenNextRows cap small lt inside
    (lt_of_mul_lt_mul_left lower h.le) sm tu eq
  exact ⟨bound, m, u, j, um, pairs, mj, nine, sm, tu, eq⟩

private theorem sevenNextCenters {r T a d s t : ℚ}
    (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573)
    (ha : MarginState a) (hd : MarginState d) (hs : MarginState s) (ht : MarginState t)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bs : |s| ≤ T) (bt : |t| ≤ T)
    (lt : s < t) (small : |a| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |d| < 5/4)
    (gap : H Paper.localFlux r (a,t,d) - H Paper.localFlux r (a,s,d) ≤ 1/2^299)
    (pos : 0 < s) :
    let h := H Paper.localFlux r;
    -(75 : ℚ)/28 < 2*(h (a,t,d) - h (a,s,d))/r ∧
    ∃ m u j : ℕ, u < m ∧ 3*m + 2*u ≤ 11 ∧ m ≤ j ∧ j ≤ 9 ∧
      s = T-(m : ℚ)/2 ∧ t = T-(u : ℚ)/2 ∧
      ((|a| < 5/4 ∧ d = (j : ℚ)/2-T) ∨ (|d| < 5/4 ∧ a = (j : ℚ)/2-T)) := by
  obtain ⟨hr, large, budget, cap, top⟩ := sevenNextLimits step
  obtain ⟨lower, outer, near⟩ := sevenNextLocalize hr large budget hs ht ba bd bs bt lt small gap
  dsimp only
  rw [centers79_change hr]
  rcases outer with left | right
  · obtain ⟨bound, m, u, j, um, pairs, mj, nine, sm, tu, dj⟩ :=
      sevenNextPositive large cap top hs ht hd bs bt bd lt pos near left lower
    exact ⟨bound, m, u, j, um, pairs, mj, nine, sm, tu, Or.inl ⟨left, dj⟩⟩
  · rw [add_comm (threeG t a - threeG s a)] at lower ⊢
    obtain ⟨bound, m, u, j, um, pairs, mj, nine, sm, tu, aj⟩ :=
      sevenNextPositive large cap top hs ht ha bs bt ba lt pos near right lower
    exact ⟨bound, m, u, j, um, pairs, mj, nine, sm, tu, Or.inr ⟨right, aj⟩⟩

/- Motion at the opposite center -/

-- Hold the opposite neighbor fixed while measuring a subinterval.
private def sevenNextBudget (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p z : ℚ, x ≤ p → z ≤ y →
    (if left then 2 * (eval z b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b z Paper.localFlux)) ≤ 11/4

private theorem sevenNextSplit {r b a d A D : ℚ}
    (hr : 0 < r) (oa : a ≤ A) (od : d ≤ D)
    (cost : 2*(H Paper.localFlux r (A,b,D) - H Paper.localFlux r (a,b,d))/r ≤ 11/4) :
    sevenNextBudget true b a A ∧ sevenNextBudget false b d D := by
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

private theorem sevenNextInside {left : Bool} {b x y p z : ℚ}
    (budget : sevenNextBudget left b x y) (lo : x ≤ p) (hi : z ≤ y)
    (hp : |p| ≤ b) (hz : |z| ≤ b) :
    (z-p)*(b + if left then (p+z)/2 else -(p+z)/2) ≤ 11/4 := by
  have h := budget p z lo hi
  have hb := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg hb, max_eq_left hp, max_eq_right hp,
      max_eq_left hz, max_eq_right hz, Bool.false_eq_true, ↓reduceIte] at h ⊢ <;>
    linarith only [h]

-- Test seven mesh intervals adjacent to whichever endpoint is small.
private theorem sevenNextShort {left : Bool} {b x y : ℚ}
    (budget : sevenNextBudget left b x y) (big : 11/4*2^106 < 7*(b-2))
    (small : |x| < 5/4 ∨ |y| < 5/4) : y-x < 7/2^106 := by
  by_contra! long
  obtain ⟨p, z, lo, hi, gap, pl, zu⟩ :
      ∃ p z : ℚ, x ≤ p ∧ z ≤ y ∧ z-p = 7/2^106 ∧ -2 ≤ p ∧ z ≤ 2 := by
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      refine ⟨x, x+7/2^106, le_rfl, ?_, by ring, ?_, ?_⟩ <;> linarith only [long, l, u]
    · obtain ⟨l, u⟩ := abs_lt.mp h
      refine ⟨y-7/2^106, y, ?_, le_rfl, by ring, ?_, ?_⟩ <;> linarith only [long, l, u]
  have bound := sevenNextInside budget lo hi
    (abs_le.mpr (by constructor <;> linarith only [pl, zu, gap, big]))
    (abs_le.mpr (by constructor <;> linarith only [pl, zu, gap, big]))
  rw [gap] at bound
  split at bound <;> linarith only [bound, big, pl, zu, gap]

private theorem sevenNextSmall {left : Bool} {b x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (budget : sevenNextBudget left b x y) (big : 11/4*2^106 < 7*(b-2))
    (small : |x| < 5/4 ∨ |y| < 5/4) :
    ∃ (n : ℕ) (X : ℤ), n ≤ 6 ∧ |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short := sevenNextShort budget big small
  have bounds : |x| ≤ 4 ∧ |y| ≤ 4 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith only [l, u, ord, short]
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
  · rw [← ex]
    exact bounds.1
  · rw [← ey]
    exact bounds.2

-- At the far end the strict upper bound rules out index eleven.
private theorem sevenNextIndex {T x : ℚ} (grid : ∃ t : ℤ, T*2 = t)
    (large : 10^32 < 4*(T-10)) (hx : MarginState x)
    (box : |x| ≤ T) (top : x < 11/2-T) :
    ∃ k : ℕ, x = (k : ℚ)/2-T ∧ k ≤ 10 := by
  have neg : x < 0 := by linarith only [top, large]
  obtain ⟨k, eq⟩ := centers79_grid grid hx
    (by linarith only [top, large, neg_le_abs x]) box
  rw [abs_of_neg neg] at eq
  have bound : k < 11 := by
    exact_mod_cast (show (k : ℚ) < 11 by linarith only [eq, top])
  exact ⟨k, by linarith only [eq], by omega⟩

-- The last exterior half-step uses the neighbor's magnitude as speed.
private theorem sevenNextOutside {left : Bool} {b x y : ℚ}
    (budget : sevenNextBudget left b x y) (big : 20 < b)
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

private theorem sevenNextFar {left : Bool} {b x y T : ℚ} {m j : ℕ}
    (grid : ∃ t : ℤ, T*2 = t) (large : 10^32 < 4*(T-10))
    (hx : MarginState x) (hy : MarginState y) (bx : |x| ≤ T) (by' : |y| ≤ T)
    (ord : x ≤ y) (hm : m ≤ 3) (hj : m ≤ j ∧ j ≤ 9)
    (budget : sevenNextBudget left b x y)
    (fixed : (T-(m : ℚ)/2 ≤ b ∧ x = (j : ℚ)/2-T) ∨ (b = T-(m : ℚ)/2 ∧ y = (j : ℚ)/2-T)) :
    ∃ k K : ℕ, m ≤ k ∧ k ≤ K ∧ K ≤ 10 ∧ x = (k : ℚ)/2-T ∧ y = (K : ℚ)/2-T ∧
      (left = false → K = k) := by
  have three : (m : ℚ) ≤ 3 := by exact_mod_cast hm
  have nine : (j : ℚ) ≤ 9 := by exact_mod_cast hj.2
  have low : T-(m : ℚ)/2 ≤ b := by
    rcases fixed with ⟨eq, _⟩ | ⟨eq, _⟩
    · exact eq
    · exact eq.ge
  have big : 20 < b := by linarith only [low, three, large]
  have start : x ≤ 9/2-T := by
    rcases fixed with ⟨_, eq⟩ | ⟨_, eq⟩ <;> linarith only [eq, ord, nine]
  have top : y < 11/2-T := by
    by_contra! past
    have h := sevenNextInside budget start past
      (abs_le.mpr (by constructor <;> linarith only [low, three, large]))
      (abs_le.mpr (by constructor <;> linarith only [low, three, large]))
    split at h <;> linarith only [h, low, three, large]
  obtain ⟨k, ex, _⟩ := sevenNextIndex grid large hx bx (ord.trans_lt top)
  obtain ⟨K, ey, cap⟩ := sevenNextIndex grid large hy by' top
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
      exact sevenNextOutside budget big (by linarith only [ex, unit, hb])
        (by linarith only [above, eq, hb])
  refine ⟨k, K, lower, order, cap, ex, ey, ?_⟩
  intro right
  subst left
  by_contra ne
  have unit : (k : ℚ)+1 ≤ K := by exact_mod_cast (show k+1 ≤ K by omega)
  have mk : (m : ℚ) ≤ k := by exact_mod_cast lower
  have h := sevenNextInside budget (p := x) (z := x+1/2) le_rfl
    (by linarith only [ex, ey, unit])
    (abs_le.mpr (by constructor <;> linarith only [ex, mk, low, start, big, large]))
    (abs_le.mpr (by constructor <;> linarith only [ex, mk, low, start, big, large]))
  simp only [Bool.false_eq_true, ↓reduceIte] at h
  linarith only [h, big, start, large]

private theorem sevenNextMotion {r T : ℚ} {a d A D : ℚ} {m i j : ℕ}
    (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bA : |A| ≤ T) (bD : |D| ≤ T)
    (oa : a ≤ A) (od : d ≤ D)
    (hm : i < m ∧ m ≤ 3) (hj : m ≤ j ∧ j ≤ 9) :
    let h := H Paper.localFlux r
    let u : Triple ℚ := (a,T-(m : ℚ)/2,d)
    let v : Triple ℚ := (A,T-(i : ℚ)/2,D)
    let near := fun x y : ℚ => (|x| < 5/4 ∧ y = (j : ℚ)/2-T) ∨ (|y| < 5/4 ∧ x = (j : ℚ)/2-T)
    ((near a d ∧ 2*(h v - h (a,T-(i : ℚ)/2,d))/r ≤ 11/4) ∨
     (near A D ∧ 2*(h (A,T-(m : ℚ)/2,D) - h u)/r ≤ 11/4)) →
    ∃ (k K n : ℕ) (X : ℤ), m ≤ k ∧ k ≤ K ∧ K ≤ 10 ∧ n ≤ 6 ∧
      |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        d = (k : ℚ)/2-T ∧ D = (K : ℚ)/2-T ∧ K = k) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        a = (k : ℚ)/2-T ∧ A = (K : ℚ)/2-T)) := by
  intro h u v near hyp
  obtain ⟨hr, _, _, _, grid⟩ := sevenNextLimits step
  obtain ⟨large, size⟩ : 10^32 < 4*(T-10) ∧ 11/4*2^106 < 7*(T-4) := by
    rw [step.2]
    decide +kernel
  have three : (m : ℚ) ≤ 3 := by exact_mod_cast hm.2
  have im : (i : ℚ) ≤ m := by exact_mod_cast hm.1.le
  let fixed := fun b x y : ℚ =>
    (T-(m : ℚ)/2 ≤ b ∧ x = (j : ℚ)/2-T) ∨ (b = T-(m : ℚ)/2 ∧ y = (j : ℚ)/2-T)
  have choice : ∃ b : ℚ, (sevenNextBudget true b a A ∧ sevenNextBudget false b d D) ∧
      11/4*2^106 < 7*(b-2) ∧
      (((|a| < 5/4 ∨ |A| < 5/4) ∧ fixed b d D) ∨
       ((|d| < 5/4 ∨ |D| < 5/4) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · refine ⟨T-(i : ℚ)/2, sevenNextSplit hr oa od cost, by linarith only [size, three, im], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨by linarith only [im], eq⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨by linarith only [im], eq⟩⟩
    · refine ⟨T-(m : ℚ)/2, sevenNextSplit hr oa od cost, by linarith only [size, three], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
  obtain ⟨b, ⟨lc, rc⟩, big, side⟩ := choice
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨n, X, hn, l, w, ex, ey⟩ := sevenNextSmall ha hA oa lc big sm
    obtain ⟨k, K, lo, ord, top, ez, ew, same⟩ :=
      sevenNextFar grid large hd hD bd bD od hm.2 hj rc far
    exact ⟨k, K, n, X, lo, ord, top, hn, l, w, Or.inl ⟨ex, ey, ez, ew, same rfl⟩⟩
  · obtain ⟨n, X, hn, l, w, ex, ey⟩ := sevenNextSmall hd hD od rc big sm
    obtain ⟨k, K, lo, ord, top, ez, ew, _⟩ :=
      sevenNextFar grid large ha hA ba bA oa hm.2 hj lc far
    exact ⟨k, K, n, X, lo, ord, top, hn, l, w, Or.inr ⟨ex, ey, ez, ew⟩⟩

/- Integer certificate in units of 2^(-323) -/

private def sevenNextScaled : ℤ := 3008922619101633905654800790962084209648169948790905163242012672

private def sevenNextRow (A e : ℤ) (m u k K n : ℕ) : Bool :=
  let C := grid79CertUpdate 7 A e u K n - grid79CertUpdate 7 A e m k 0
  let L := grid79CertSlope 7 e (m-u) n
  let d := C % L
  decide (2^24 < d ∧ 2^24 < L - d)

-- For m = 1 only u = 0 occurs. Both other lower indices allow u = 0 or 1.
private theorem sevenNextTable {m u k K n : ℕ}
    (hu : u < m) (hm : 3*m + 2*u ≤ 11) (hk : m ≤ k) (hK : k ≤ K ∧ K ≤ 10) (hn : n ≤ 6) :
    sevenNextRow sevenNextScaled (-1) m u k k n = true ∧
    sevenNextRow sevenNextScaled 1 m u k K n = true := by
  have all : (List.range' 1 3).all (fun i =>
      (List.range (min i 2)).all fun j =>
        (List.range' i (11-i)).all fun a =>
          (List.range 7).all fun d =>
            sevenNextRow sevenNextScaled (-1) i j a a d &&
              (List.range' a (11-a)).all fun b =>
                sevenNextRow sevenNextScaled 1 i j a b d) = true := by
    decide +kernel
  have lower := List.all_eq_true.mp all m (List.mem_range'_1.mpr ⟨by omega, by omega⟩)
  have upper := List.all_eq_true.mp lower u (List.mem_range.mpr (by omega))
  have far := List.all_eq_true.mp upper k (List.mem_range'_1.mpr ⟨hk, by omega⟩)
  obtain ⟨left, right⟩ := Bool.and_eq_true_iff.mp
    (List.all_eq_true.mp far n (List.mem_range.mpr (by omega)))
  exact ⟨left, List.all_eq_true.mp right K (List.mem_range'_1.mpr ⟨hK.1, by omega⟩)⟩

set_option exponentiation.threshold 323 in
private theorem sevenNextGap {A e X : ℤ} {m u k K n : ℕ} (hu : u < m)
    (row : sevenNextRow A e m u k K n = true) :
    1/2^299 < |(grid79CertUpdate 7 A e u K (X+n) : ℚ)/2^323 -
      (grid79CertUpdate 7 A e m k X : ℚ)/2^323| := by
  let C := grid79CertUpdate 7 A e u K n - grid79CertUpdate 7 A e m k 0
  have affine : grid79CertUpdate 7 A e u K (X+n) - grid79CertUpdate 7 A e m k X =
      C + grid79CertSlope 7 e (m-u) n * X := by
    unfold C grid79CertSlope grid79CertUpdate
    push_cast [Nat.cast_sub hu.le]
    ring
  have sep := grid79CertDistance C (grid79CertSlope 7 e (m-u) n) X (of_decide_eq_true row)
  rw [← affine] at sep
  have scale : (1 : ℚ)/2^299 = 2^24/2^323 := by decide +kernel
  have pos : (0 : ℚ) < 2^323 := by decide +kernel
  rw [scale, ← sub_div, abs_div, abs_of_pos pos, div_lt_div_iff_of_pos_right pos]
  exact_mod_cast sep

set_option exponentiation.threshold 323 in
/-- Both interfaces can use the center speed even when the far field
has exactly the same magnitude as the center. -/
private theorem sevenNextFaces {ℓ A X : ℤ} {r T : ℚ} {m k : ℕ}
    (hr : r = (ℓ : ℚ)/2^109) (ht : T = (A : ℚ)/2^106) (large : 10 ≤ T)
    (hm : m ≤ 3) (hk : m ≤ k) (cap : k ≤ 10) (hx : |(X : ℚ)/2^106| ≤ 4) :
    let x := (X : ℚ)/2^106
    let b := T - (m : ℚ)/2
    let y := (k : ℚ)/2 - T
    let h := H Paper.localFlux r
    h (x,b,y) = (grid79CertUpdate ℓ A (-1) m k X : ℚ)/2^323 ∧
    h (y,b,x) = (grid79CertUpdate ℓ A 1 m k X : ℚ)/2^323 := by
  have h₁ : (m : ℚ) ≤ 3 := by exact_mod_cast hm
  have h₂ : (m : ℚ) ≤ k := by exact_mod_cast hk
  have h₃ : (k : ℚ) ≤ 10 := by exact_mod_cast cap
  have hb : 4 ≤ T - (m : ℚ)/2 := by linarith
  have pos : 0 ≤ T - (m : ℚ)/2 := by linarith
  have small := hx.trans hb
  have far : |(k : ℚ)/2 - T| ≤ T - (m : ℚ)/2 := by
    rw [abs_le]
    constructor <;> linarith
  simp only [H, local_eval, threeG, abs_of_nonneg pos, max_eq_left small, max_eq_right small,
    max_eq_left far, max_eq_right far, grid79CertUpdate]
  rw [hr, ht]
  push_cast
  constructor <;> ring

private theorem sevenNextCertificate {r T : ℚ} {m u k K n : ℕ} {X : ℤ}
    (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573)
    (hu : u < m) (hm : 3*m + 2*u ≤ 11) (hk : m ≤ k) (hK : k ≤ K ∧ K ≤ 10) (hn : n ≤ 6)
    (hx : |(X : ℚ)/2^106| ≤ 4) (hx' : |((X : ℚ)+n)/2^106| ≤ 4) :
    let x := (X : ℚ)/2^106
    let x' := ((X : ℚ)+n)/2^106
    let h := H Paper.localFlux r
    (K = k → 1/2^299 < |h (x',T-(u : ℚ)/2,(K : ℚ)/2-T) - h (x,T-(m : ℚ)/2,(k : ℚ)/2-T)|) ∧
    1/2^299 < |h ((K : ℚ)/2-T,T-(u : ℚ)/2,x') - h ((k : ℚ)/2-T,T-(m : ℚ)/2,x)| := by
  obtain ⟨hr, ht, large⟩ : r = ((7 : ℤ) : ℚ)/2^109 ∧
      T = (sevenNextScaled : ℚ)/2^106 ∧ 10 ≤ T := by
    rw [step.1, step.2]
    decide +kernel
  obtain ⟨left, right⟩ := sevenNextTable hu hm hk hK hn
  have lo := sevenNextFaces hr ht large (by omega : m ≤ 3) hk (hK.1.trans hK.2) hx
  have up := sevenNextFaces (X := X+n) hr ht large (by omega : u ≤ 3)
    (by omega : u ≤ K) hK.2 (by push_cast; exact hx')
  simp only [Int.cast_add, Int.cast_natCast] at up
  dsimp only
  rw [lo.1, lo.2, up.1, up.2]
  exact ⟨fun eq => sevenNextGap hu (eq.symm ▸ left), sevenNextGap hu right⟩

/- From exact separation to Boolean agreement -/

private theorem sevenNextCost {r x y : ℚ} (lo : 4/2^109 ≤ r)
    (total : x + y ≤ 1/2^299) (fixed : -75/28 < 2*x/r) : 2*y/r ≤ 11/4 := by
  have pos : 0 < r := lt_of_lt_of_le (by decide +kernel) lo
  have bound : 2*(x+y) < r/20 :=
    (mul_le_mul_of_nonneg_left total (by decide : (0 : ℚ) ≤ 2)).trans_lt
      (lt_of_lt_of_le (by decide +kernel) (div_le_div_of_nonneg_right lo (by decide)))
  rw [lt_div_iff₀ pos] at fixed
  rw [div_le_iff₀ pos]
  linarith only [fixed, bound, pos]

-- The fixed neighbors x,y come from the endpoint with a small field.
private theorem sevenNextExclude {r T a s d A t D x y : ℚ}
    (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573)
    (loStep : 4/2^109 ≤ r)
    (ha : MarginState a ∧ |a| ≤ T)
    (hd : MarginState d ∧ |d| ≤ T)
    (hA : MarginState A ∧ |A| ≤ T)
    (hD : MarginState D ∧ |D| ≤ T)
    (hs : MarginState s ∧ |s| ≤ T)
    (ht : MarginState t ∧ |t| ≤ T)
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t) (pos : 0 < s)
    (side : (x = a ∧ y = d) ∨ (x = A ∧ y = D))
    (small : |x| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |y| < 5/4)
    (hx : MarginState x ∧ |x| ≤ T)
    (hy : MarginState y ∧ |y| ≤ T)
    (fixed : H Paper.localFlux r (x,t,y) -
      H Paper.localFlux r (x,s,y) ≤ 1/2^299)
    (gap : |H Paper.localFlux r (A,t,D) -
      H Paper.localFlux r (a,s,d)| ≤ 1/2^299) : False := by
  have total := (abs_le.mp gap).2
  obtain ⟨floor, i, u, j, lo, hi, ij, cap, rfl, rfl, near⟩ :=
    sevenNextCenters step hx.1 hy.1 hs.1 ht.1 hx.2 hy.2 hs.2 ht.2
      lt small fixed pos
  have motion := sevenNextMotion step ha.1 hd.1 hA.1 hD.1 ha.2 hd.2 hA.2 hD.2 oa od
    ⟨lo, by omega⟩ ⟨ij, cap⟩
  obtain ⟨k, K, n, X, ik, kK, top, hn, hx, hx', layout⟩ := motion (by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inl ⟨near, sevenNextCost loStep (by rw [add_comm, sub_add_sub_cancel]; exact total) floor⟩
    · exact .inr ⟨near, sevenNextCost loStep (by rw [sub_add_sub_cancel]; exact total) floor⟩)
  have cert := sevenNextCertificate step lo hi ik ⟨kK, top⟩ hn hx hx'
  rcases layout with ⟨rfl, rfl, rfl, rfl, same⟩ | ⟨rfl, rfl, rfl, rfl⟩
  · exact gap.not_gt (cert.1 same)
  · exact gap.not_gt cert.2

-- Reflect only the exact problem, swapping endpoints to retain the signed gap.
private theorem sevenNextSigned {r T a s d A t D x y : ℚ}
    (step : r = 7/2^109 ∧ T = 37087834703820197346646402351573)
    (loStep : 4/2^109 ≤ r)
    (ha : MarginState a ∧ |a| ≤ T)
    (hd : MarginState d ∧ |d| ≤ T)
    (hA : MarginState A ∧ |A| ≤ T)
    (hD : MarginState D ∧ |D| ≤ T)
    (hs : MarginState s ∧ |s| ≤ T)
    (ht : MarginState t ∧ |t| ≤ T)
    (oa : a ≤ A) (od : d ≤ D) (lt : s < t)
    (side : (x = a ∧ y = d) ∨ (x = A ∧ y = D))
    (small : |x| < 5/4 ∨ |s| < 5/4 ∨ |t| < 5/4 ∨ |y| < 5/4)
    (gap : |H Paper.localFlux r (A,t,D) -
      H Paper.localFlux r (a,s,d)| ≤ 1/2^299) : False := by
  have hr : 0 < r := lt_of_lt_of_le (by decide +kernel) loStep
  have total := (abs_le.mp gap).2
  have fields : (MarginState x ∧ |x| ≤ T) ∧
      (MarginState y ∧ |y| ≤ T) := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨ha, hd⟩
    · exact ⟨hA, hD⟩
  have fixed : H Paper.localFlux r (x,t,y) -
      H Paper.localFlux r (x,s,y) ≤ 1/2^299 := by
    rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact (sub_le_sub (highGeom_outer hr oa od) le_rfl).trans total
    · exact (sub_le_sub le_rfl (highGeom_outer hr oa od)).trans total
  rcases sevenNextSign step hs.1 ht.1 fields.1.2 fields.2.2
      hs.2 ht.2 lt small fixed with pos | neg
  · exact sevenNextExclude step loStep ha hd hA hD hs ht oa od lt pos side small fields.1 fields.2 fixed gap
  have flip {z : ℚ} (hz : MarginState z ∧ |z| ≤ T) :
      MarginState (-z) ∧ |-z| ≤ T := by
    simpa [MarginState, DyadicField] using hz
  have reflect (l b z L B R : ℚ) :
      H Paper.localFlux r (-z,-b,-l) - H Paper.localFlux r (-R,-B,-L) =
      H Paper.localFlux r (L,B,R) - H Paper.localFlux r (l,b,z) := by
    rw [highGeom_reflect r (l,b,z), highGeom_reflect r (L,B,R), neg_sub_neg]
  refine sevenNextExclude step loStep (flip hD) (flip hA) (flip hd) (flip ha) (flip ht) (flip hs)
    (neg_le_neg od) (neg_le_neg oa) (neg_lt_neg lt) (neg_pos.mpr neg)
    ?_ ?_ (flip fields.2) (flip fields.1) ?_ ?_
  · rcases side with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact .inr ⟨rfl, rfl⟩
    · exact .inl ⟨rfl, rfl⟩
  · simp only [abs_neg]
    rcases small with h | h | h | h
    · exact .inr (.inr (.inr h))
    · exact .inr (.inr (.inl h))
    · exact .inr (.inl h)
    · exact .inl h
  · rw [reflect]
    exact fixed
  · rw [reflect]
    exact gap

private theorem sevenNextGrid {c : ℚ} {z : Triple ℚ} {x : ℚ}
    (hi : c < first428E + 6/2^109) (hz : CompactDyadicStates z)
    (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : 7/2^109*|x| ≤ c) :
    MarginState x ∧ |x| ≤ 37087834703820197346646402351573 := by
  have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
  exact ⟨field, (ext427_grid (q := 2) (n := 74175669407640394693292804703146)
    (S := 37087834703820197346646402351573) (h := 1/2) (r := 7/2^109)
    ⟨1, rfl⟩ (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (hi.trans_le (by decide +kernel)) field b).1⟩

-- Neither five nor nine admits a new magnitude before the strict endpoint.
private theorem sevenNextBox {r c : ℚ} {z : Triple ℚ}
    (step : r = 5/2^109 ∨ r = 9/2^109)
    (hi : c < first428E + 6/2^109) (hz : CompactDyadicStates z)
    (box : inBox r c z) : inBox r (first428E + 3/2^109) z := by
  obtain ⟨q, n, S, h, grid, hr, hq, mesh, top, large, last, next⟩ :
      ∃ (q n : ℕ) (S h : ℚ), (∃ j : ℕ, q = 2^j) ∧ 0 < r ∧ 0 < (q : ℚ) ∧
        h*q = 1 ∧ S*q = n ∧ 10^32/(2*q) < S-h ∧
        r*S ≤ first428E + 3/2^109 ∧ first428E + 6/2^109 ≤ r*(S+h) := by
    rcases step with rfl | rfl
    · exact ⟨1, 51922968585348276285304963292202, 51922968585348276285304963292202,
        1, ⟨0, rfl⟩, by decide +kernel⟩
    · exact ⟨2, 57692187317053640317005514769113, 57692187317053640317005514769113/2,
        1/2, ⟨1, rfl⟩, by decide +kernel⟩
  have coord {x : ℚ} (mem : x ∈ [z.1,z.2.1,z.2.2]) (b : r*|x| ≤ c) :
      r*|x| ≤ first428E + 3/2^109 := by
    have field : MarginState x := ⟨(hz.1 x mem).1, (hz.1 x mem).2, hz.2 x mem⟩
    have fit := ext427_grid grid hr hq mesh top large (hi.trans_le next) field b
    exact (mul_le_mul_of_nonneg_left fit.1 hr.le).trans last
  exact ⟨coord (by simp) box.1, coord (by simp) box.2.1, coord (by simp) box.2.2⟩

private theorem sevenNextWide {r c : ℚ} {u v : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (hi : c < first428E + 6/2^109) (lo : 4/2^109 ≤ r) (bu : inBox r c u) (bv : inBox r c v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1) :
    HRounded 427 Paper.localFlux r v < HRounded 427 Paper.localFlux r u ↔
    H Paper.localFlux r v < H Paper.localFlux r u := by
  by_contra bad
  have cap := hi.le.trans (by decide +kernel : first428E + 6/2^109 ≤ 13/32)
  have left := guard_widen bu cap
  have right := guard_widen bv cap
  have near : |H Paper.localFlux r v - H Paper.localFlux r u| ≤ 1/2^299 := by
    rw [abs_sub_comm]
    exact (threeLocGap (compactDyadic_427_wide_error hr hu lo left)
      (compactDyadic_427_wide_error hr hv lo right) bad).trans (by decide +kernel)
  have loss {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox r (13/32) z)
      (ne : HRounded 427 Paper.localFlux r z ≠ H Paper.localFlux r z)
      (endpoint : z = u ∨ z = v) : False := by
    obtain ⟨step, small⟩ := compactDyadic_427_wide_localize hr hz lo box ne
    by_cases six : r = 6/2^109
    · subst r
      exact ne (compactDyadic_427_six_exact hz box)
    by_cases eleven : r = 11/2^109
    · have high := compactDyadic_427_wide_eleven eleven hz box ne
      have gap := compactDyadic_427_eleven_gap eleven hu hv left right ord lt (by
        rcases endpoint with rfl | rfl
        · exact .inl ⟨small, high⟩
        · exact .inr ⟨small, high⟩)
      exact ((abs_le.mp near).2.trans_lt (by decide +kernel : (1/2^299 : ℚ) < 1/2^219)).not_ge gap
    by_cases seven : r = 7/2^109
    · subst r
      have signed := sevenNextSigned (T := 37087834703820197346646402351573)
        (x := z.1) (y := z.2.2) ⟨rfl, rfl⟩ lo
        (sevenNextGrid hi hu (by simp) bu.1) (sevenNextGrid hi hu (by simp) bu.2.2)
        (sevenNextGrid hi hv (by simp) bv.1) (sevenNextGrid hi hv (by simp) bv.2.2)
        (sevenNextGrid hi hu (by simp) bu.2.1) (sevenNextGrid hi hv (by simp) bv.2.1)
        ord.1 ord.2.2 lt
      rcases endpoint with rfl | rfl
      · exact signed (.inl ⟨rfl, rfl⟩) (small.imp_right (Or.imp_right Or.inr)) near
      · exact signed (.inr ⟨rfl, rfl⟩) (small.imp_right Or.inr) near
    have other : r = 5/2^109 ∨ r = 9/2^109 :=
      step.imp_right fun h => ((h.resolve_left six).resolve_left seven).resolve_right eleven
    exact bad (nextVerdictWide hr hu hv (by decide +kernel :
      first428E + 3/2^109 < first428E + 4/2^109) lo
      (sevenNextBox other hi hu bu) (sevenNextBox other hi hv bv) ord lt)
  by_cases same : HRounded 427 Paper.localFlux r u = H Paper.localFlux r u
  · exact loss hv right (fun eq => bad (by rw [same, eq])) (.inr rfl)
  · exact loss hu left same (.inl rfl)

theorem compactDyadic_427_through_seven_next {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428E + 6/2^109) : compactDyadicAgrees p c := by
  rcases hp.lt_or_eq with high | rfl
  · exact compactDyadic_428_through_next (Nat.succ_le_of_lt high) hi
  intro w hw
  by_cases three : w.lam = first428Step
  · exact compactDyadic_next_three_verdict le_rfl hi hw three
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun ord => ?_
  rcases le_or_gt w.lam (2/2^109) with small | large
  · have boxU := highVerdict_box hw.2.1 pos small
    have boxV := highVerdict_box hw.2.2 pos small
    obtain ⟨_, roundedFalse, exactFalse⟩ :=
      compactDyadic_true_verdict_214 (p := 427) (w := w) (by decide) le_rfl hw.2.1 hw.2.2
    rw [checkRounded, decide_eq_false_iff_not] at roundedFalse
    rw [check, decide_eq_false_iff_not] at exactFalse
    exact iff_of_false
      (fun drop => roundedFalse ⟨pos, boxU, boxV, ord, drop⟩)
      (fun drop => exactFalse ⟨pos, boxU, boxV, ord, drop⟩)
  rcases ord.2.1.eq_or_lt with same | lt
  · exact iff_of_false
      (not_lt_of_ge (compactDyadic_outer_mono (p := 427) (by decide) hw.2.1 hw.2.2 pos ord same))
      (not_lt_of_ge (exact_outer_mono pos ord same))
  exact sevenNextWide hw.1 hw.2.1 hw.2.2 hi ((highArithStep hw.1 large).resolve_left three)
    bu bv ord lt

theorem compactDyadic_427_at_seven_next {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 4/2^109) :=
  compactDyadic_427_through_seven_next hp (by decide +kernel)

theorem compactDyadic_427_cutoff_through_seven_next {c : ℚ} (hi : c < first428E + 6/2^109) :
    427 ∈ compactDyadicCutoffs c :=
  ⟨by decide, fun _ hp => compactDyadic_427_through_seven_next hp hi⟩

theorem compactDyadic_427_mem_through_seven_next {c : ℚ} (hi : c < first428E + 6/2^109) :
    427 ∈ compactDyadicPrecisions c :=
  ⟨by decide, compactDyadic_427_through_seven_next le_rfl hi⟩

theorem compactDyadic_427_bracket_through_seven_next {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428E + 6/2^109) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427 := by
  have half : first428E + 6/2^109 ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_high_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem_through_seven_next hi)⟩

theorem compactDyadic_427_seven_next_asymmetric_bracket {c : ℚ} (lo : asymmetricGuard ≤ c)
    (hi : c < first428E + 6/2^109) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 427 := by
  have half : first428E + 6/2^109 ≤ 1/2 := by decide +kernel
  obtain ⟨p, least, lower, _⟩ := compactDyadic_asymmetric_bracket lo (hi.le.trans half)
  exact ⟨p, least, lower, least.2 (compactDyadic_427_mem_through_seven_next hi)⟩

end NumSpec.Edge
