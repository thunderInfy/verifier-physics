namespace NumSpec.Edge

-- Bound each face separately by the total normalized increase.
private def fiveNextMotionBudget (left : Bool) (b x y : ℚ) : Prop :=
  ∀ p z : ℚ, x ≤ p → z ≤ y →
    (if left then 2 * (eval z b Paper.localFlux - eval p b Paper.localFlux)
     else 2 * (eval b p Paper.localFlux - eval b z Paper.localFlux)) ≤ 7/2

private theorem fiveNextMotionSplit {r b a d A D : ℚ}
    (hr : 0 < r) (oa : a ≤ A) (od : d ≤ D)
    (cost : 2*(H Paper.localFlux r (A,b,D) - H Paper.localFlux r (a,b,d))/r ≤ 7/2) :
    fiveNextMotionBudget true b a A ∧ fiveNextMotionBudget false b d D := by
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

private theorem fiveNextMotionInside {left : Bool} {b x y p z : ℚ}
    (budget : fiveNextMotionBudget left b x y) (lo : x ≤ p) (hi : z ≤ y)
    (hp : |p| ≤ b) (hz : |z| ≤ b) :
    (z-p)*(b + if left then (p+z)/2 else -(p+z)/2) ≤ 7/2 := by
  have h := budget p z lo hi
  have hb := (abs_nonneg p).trans hp
  cases left <;>
    simp only [local_formula, speed, abs_of_nonneg hb, max_eq_left hp, max_eq_right hp,
      max_eq_left hz, max_eq_right hz, Bool.false_eq_true, ↓reduceIte] at h ⊢ <;>
    linarith only [h]

-- If six fine steps fit, take them from the known endpoint toward the other one.
private theorem fiveNextMotionShort {left : Bool} {b x y : ℚ}
    (budget : fiveNextMotionBudget left b x y) (big : 7/2 * 2^106 < 6*(b-2))
    (small : |x| < 5/4 ∨ |y| < 5/4) : y-x < 6/2^106 := by
  by_contra! long
  obtain ⟨p, z, lo, hi, gap, pl, zu⟩ :
      ∃ p z : ℚ, x ≤ p ∧ z ≤ y ∧ z-p = 6/2^106 ∧ -2 ≤ p ∧ z ≤ 2 := by
    rcases small with h | h
    · obtain ⟨l, u⟩ := abs_lt.mp h
      refine ⟨x, x+6/2^106, le_rfl, ?_, by ring, ?_, ?_⟩ <;> linarith only [long, l, u]
    · obtain ⟨l, u⟩ := abs_lt.mp h
      refine ⟨y-6/2^106, y, ?_, le_rfl, by ring, ?_, ?_⟩ <;> linarith only [long, l, u]
  have bound := fiveNextMotionInside budget lo hi
    (abs_le.mpr (by constructor <;> linarith only [pl, zu, gap, big]))
    (abs_le.mpr (by constructor <;> linarith only [pl, zu, gap, big]))
  rw [gap] at bound
  split at bound <;> linarith only [bound, big, pl, zu, gap]

private theorem fiveNextMotionSmall {left : Bool} {b x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) (ord : x ≤ y)
    (budget : fiveNextMotionBudget left b x y) (big : 7/2 * 2^106 < 6*(b-2))
    (small : |x| < 5/4 ∨ |y| < 5/4) :
    ∃ (n : ℕ) (X : ℤ), n ≤ 5 ∧ |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 := by
  have short := fiveNextMotionShort budget big small
  have bounds : |x| ≤ 4 ∧ |y| ≤ 4 := by
    rw [abs_le, abs_le]
    rcases small with h | h <;> obtain ⟨l, u⟩ := abs_lt.mp h <;>
      refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> linarith only [l, u, ord, short]
  obtain ⟨X, hX⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  obtain ⟨Y, hY⟩ := guardGrid_scaled (k := 106) hy.2.2 (hy.2.1.trans_le (by decide))
  have pos : (0 : ℚ) < 2^106 := by positivity
  have range : (0 : ℤ) ≤ Y-X ∧ Y-X < 6 := by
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

-- The reduced numerator would exceed its bound even with denominator two.
private theorem fiveNextMotionIndex {T x : ℚ} (grid : ∃ t : ℤ, T = t)
    (large : 10^32 < 2*(T-6)) (hx : MarginState x)
    (box : |x| ≤ T) (top : x ≤ 6-T) :
    ∃ k : ℕ, x = (k : ℚ)-T ∧ k ≤ 6 := by
  have den : x.den < 2 := by
    by_contra! h
    have two : (2 : ℚ) ≤ x.den := by exact_mod_cast h
    have cap : |x| ≤ (10 : ℚ)^32 / 2 := by
      rw [abs_fraction]
      exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity) two
    linarith only [cap, neg_le_abs x, top, large]
  obtain ⟨z, hz⟩ := guardGrid_scaled (k := 0) hx.2.2 den
  rw [pow_zero, one_mul] at hz
  obtain ⟨t, ht⟩ := grid
  have range : (0 : ℤ) ≤ z+t ∧ z+t ≤ 6 := by
    have h : (0 : ℚ) ≤ z+(t : ℚ) ∧ z+(t : ℚ) ≤ 6 := by
      constructor <;> linarith only [hz, ht, top, (abs_le.mp box).1]
    exact_mod_cast h
  have eq : ((z+t).toNat : ℚ) = z+(t : ℚ) := by
    exact_mod_cast Int.toNat_of_nonneg range.1
  exact ⟨(z+t).toNat, by linarith only [eq, hz, ht], by omega⟩

-- Below the speed tie the far field sets the speed on the final unit.
private theorem fiveNextMotionOutside {left : Bool} {b x y : ℚ}
    (budget : fiveNextMotionBudget left b x y) (big : 4 < b)
    (lo : x ≤ -b-1) (hi : -b ≤ y) : False := by
  have h := budget _ _ lo hi
  have hb : 0 ≤ b := by linarith only [big]
  have mag : |-b-1| = b+1 := by
    rw [abs_of_nonpos (by linarith only [big])]
    ring
  have le : b ≤ b+1 := by linarith
  cases left <;>
    simp only [local_formula, speed, mag, abs_neg, abs_of_nonneg hb, max_self,
      max_eq_left le, max_eq_right le, Bool.false_eq_true, ↓reduceIte] at h <;>
    linarith only [h, big]

private theorem fiveNextMotionFar {left : Bool} {b x y T : ℚ} {m j : ℕ}
    (grid : ∃ t : ℤ, T = t) (large : 10^32 < 2*(T-6))
    (hx : MarginState x) (hy : MarginState y) (bx : |x| ≤ T) (by' : |y| ≤ T)
    (ord : x ≤ y) (hm : m ≤ 2) (hj : m ≤ j ∧ j ≤ 4)
    (budget : fiveNextMotionBudget left b x y)
    (fixed : (b = T ∧ x = (j : ℚ)-T) ∨ (b = T-(m : ℚ) ∧ y = (j : ℚ)-T)) :
    ∃ k K : ℕ, m ≤ k ∧ k ≤ K ∧ K ≤ 6 ∧ x = (k : ℚ)-T ∧ y = (K : ℚ)-T ∧
      (left = false → K = k) := by
  have two : (m : ℚ) ≤ 2 := by exact_mod_cast hm
  have four : (j : ℚ) ≤ 4 := by exact_mod_cast hj.2
  have low : T-(m : ℚ) ≤ b := by
    rcases fixed with ⟨eq, _⟩ | ⟨eq, _⟩
    · linarith only [eq, Nat.cast_nonneg (α := ℚ) m]
    · exact eq.ge
  have big : 4 < b := by linarith only [low, two, large]
  have start : x ≤ 4-T := by
    rcases fixed with ⟨_, eq⟩ | ⟨_, eq⟩ <;> linarith only [eq, ord, four]
  have top : y ≤ 6-T := by
    by_contra! past
    have h := fiveNextMotionInside budget start past.le
      (abs_le.mpr (by constructor <;> linarith only [low, two, large]))
      (abs_le.mpr (by constructor <;> linarith only [low, two, large]))
    split at h <;> linarith only [h, low, two, large]
  obtain ⟨k, ex, _⟩ := fiveNextMotionIndex grid large hx bx (ord.trans top)
  obtain ⟨K, ey, cap⟩ := fiveNextMotionIndex grid large hy by' top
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
      exact fiveNextMotionOutside budget big (by linarith only [ex, unit, hb])
        (by linarith only [above, eq, hb])
  refine ⟨k, K, lower, order, cap, ex, ey, ?_⟩
  intro right
  subst left
  by_contra ne
  have unit : (k : ℚ)+1 ≤ K := by exact_mod_cast (show k+1 ≤ K by omega)
  have mk : (m : ℚ) ≤ k := by exact_mod_cast lower
  have h := fiveNextMotionInside budget (p := x) (z := x+1) le_rfl
    (by linarith only [ex, ey, unit])
    (abs_le.mpr (by constructor <;> linarith only [ex, mk, low, start, big, large]))
    (abs_le.mpr (by constructor <;> linarith only [ex, mk, low, start, big, large]))
  simp only [Bool.false_eq_true, ↓reduceIte] at h
  linarith only [h, big, start, large]

/-- The normalized motion budget allows at most five steps on the fine grid.
The opposite field is integral and must stay fixed when it is on the right. -/
theorem compactDyadic_fiveNext_motion {r T : ℚ} {a d A D : ℚ} {m j : ℕ}
    (step : r = 5/2^109 ∧ T = 51922968585348276285304963292202)
    (ha : MarginState a) (hd : MarginState d) (hA : MarginState A) (hD : MarginState D)
    (ba : |a| ≤ T) (bd : |d| ≤ T) (bA : |A| ≤ T) (bD : |D| ≤ T)
    (oa : a ≤ A) (od : d ≤ D)
    (hm : 1 ≤ m ∧ m ≤ 2) (hj : m ≤ j ∧ j ≤ 4) :
    let h := H Paper.localFlux r
    let u : Triple ℚ := (a,T-(m : ℚ),d)
    let v : Triple ℚ := (A,T,D)
    let near := fun x y : ℚ => (|x| < 5/4 ∧ y = (j : ℚ)-T) ∨ (|y| < 5/4 ∧ x = (j : ℚ)-T)
    ((near a d ∧ 2*(h v - h (a,T,d))/r ≤ 7/2) ∨
     (near A D ∧ 2*(h (A,T-(m : ℚ),D) - h u)/r ≤ 7/2)) →
    ∃ (k K n : ℕ) (X : ℤ), m ≤ k ∧ k ≤ K ∧ K ≤ 6 ∧ n ≤ 5 ∧
      |(X : ℚ)/2^106| ≤ 4 ∧ |((X : ℚ)+n)/2^106| ≤ 4 ∧
      ((a = (X : ℚ)/2^106 ∧ A = ((X : ℚ)+n)/2^106 ∧
        d = (k : ℚ)-T ∧ D = (K : ℚ)-T ∧ K = k) ∨
       (d = (X : ℚ)/2^106 ∧ D = ((X : ℚ)+n)/2^106 ∧
        a = (k : ℚ)-T ∧ A = (K : ℚ)-T)) := by
  intro h u v near hyp
  have grid : ∃ t : ℤ, T = t := ⟨51922968585348276285304963292202, by rw [step.2]; decide +kernel⟩
  obtain ⟨hr, large, size⟩ : 0 < r ∧ 10^32 < 2*(T-6) ∧ 7/2 * 2^106 < 6*(T-4) := by
    rw [step.1, step.2]
    decide +kernel
  let fixed := fun b x y : ℚ =>
    (b = T ∧ x = (j : ℚ)-T) ∨ (b = T-(m : ℚ) ∧ y = (j : ℚ)-T)
  have choice : ∃ b : ℚ, (fiveNextMotionBudget true b a A ∧ fiveNextMotionBudget false b d D) ∧
      7/2 * 2^106 < 6*(b-2) ∧
      (((|a| < 5/4 ∨ |A| < 5/4) ∧ fixed b d D) ∨
       ((|d| < 5/4 ∨ |D| < 5/4) ∧ fixed b a A)) := by
    rcases hyp with ⟨loc, cost⟩ | ⟨loc, cost⟩
    · refine ⟨T, fiveNextMotionSplit hr oa od cost, by linarith only [size], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inl sm, Or.inl ⟨rfl, eq⟩⟩
    · have two : (m : ℚ) ≤ 2 := by exact_mod_cast hm.2
      refine ⟨T-(m : ℚ), fiveNextMotionSplit hr oa od cost, by linarith only [size, two], ?_⟩
      rcases loc with ⟨sm, eq⟩ | ⟨sm, eq⟩
      · exact Or.inl ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
      · exact Or.inr ⟨Or.inr sm, Or.inr ⟨rfl, eq⟩⟩
  obtain ⟨b, ⟨lc, rc⟩, big, side⟩ := choice
  rcases side with ⟨sm, far⟩ | ⟨sm, far⟩
  · obtain ⟨n, X, hn, l, w, ex, ey⟩ := fiveNextMotionSmall ha hA oa lc big sm
    obtain ⟨k, K, lo, ord, top, ez, ew, same⟩ :=
      fiveNextMotionFar grid large hd hD bd bD od hm.2 hj rc far
    exact ⟨k, K, n, X, lo, ord, top, hn, l, w, Or.inl ⟨ex, ey, ez, ew, same rfl⟩⟩
  · obtain ⟨n, X, hn, l, w, ex, ey⟩ := fiveNextMotionSmall hd hD od rc big sm
    obtain ⟨k, K, lo, ord, top, ez, ew, _⟩ :=
      fiveNextMotionFar grid large ha hA ba bA oa hm.2 hj lc far
    exact ⟨k, K, n, X, lo, ord, top, hn, l, w, Or.inr ⟨ex, ey, ez, ew⟩⟩

-- Scale the center and far neighbor to the same mesh as the small field.
private def fiveNextCertUpdate (e : ℤ) (m k : ℕ) (X : ℤ) : ℤ :=
  let B : ℤ := 2^106
  let T : ℤ := 51922968585348276285304963292202
  let c := (T - m) * B
  let Y := (k - T) * B
  32 * B^2 * c - 5 * (e * (X^2 - Y^2) + 2*c*(2*c - X - Y))

private def fiveNextCertSlope (e : ℤ) (m n : ℕ) : ℤ :=
  10 * (m * (2 : ℤ)^106 - e*n)

private def fiveNextCertRow (e : ℤ) (m k K n : ℕ) : Bool :=
  let C := fiveNextCertUpdate e 0 K n - fiveNextCertUpdate e m k 0
  let L := fiveNextCertSlope e m n
  let d := C % L
  decide (2^24 < d ∧ 2^24 < L - d)

-- Fix K to k on the left branch and enumerate all K from k to six on the right.
private theorem fiveNextCertTable {m k K n : ℕ}
    (hm : 1 ≤ m ∧ m ≤ 2) (hk : m ≤ k) (hK : k ≤ K ∧ K ≤ 6) (hn : n ≤ 5) :
    fiveNextCertRow (-1) m k k n = true ∧ fiveNextCertRow 1 m k K n = true := by
  have rows : [1, 2].all (fun i =>
      (List.range' i (7-i)).all fun j =>
        (List.range 6).all fun a =>
          fiveNextCertRow (-1) i j j a &&
            (List.range' j (7-j)).all fun b => fiveNextCertRow 1 i j b a) = true := by
    decide +kernel
  have member : m ∈ [1, 2] := by
    simp only [List.mem_cons, List.not_mem_nil]
    omega
  have lower := List.all_eq_true.mp rows m member
  have far := List.all_eq_true.mp lower k (List.mem_range'_1.mpr ⟨hk, by omega⟩)
  obtain ⟨left, right⟩ := Bool.and_eq_true_iff.mp
    (List.all_eq_true.mp far n (List.mem_range.mpr (by omega)))
  exact ⟨left, List.all_eq_true.mp right K (List.mem_range'_1.mpr ⟨hK.1, by omega⟩)⟩

-- After division the remaining multiple of L is nonnegative or at most -L.
private theorem fiveNextCertDistance (C L X : ℤ)
    (bounds : 2^24 < C % L ∧ 2^24 < L - C % L) : 2^24 < |C + L*X| := by
  have pos : 0 < L := by
    have : (0 : ℤ) < 2^24 := by decide
    omega
  have shift : C + L*X = C % L + L*(C/L + X) := by
    rw [mul_add, ← add_assoc, Int.emod_add_mul_ediv]
  rw [shift]
  rcases le_or_gt 0 (C/L + X) with h | h
  · exact lt_of_lt_of_le (lt_add_of_lt_of_nonneg bounds.1 (mul_nonneg pos.le h)) (le_abs_self _)
  · have upper := mul_le_mul_of_nonneg_left (show C/L + X ≤ -1 by omega) pos.le
    rw [mul_neg_one] at upper
    refine lt_of_lt_of_le ?_ (neg_le_abs _)
    omega

set_option exponentiation.threshold 323 in
private theorem fiveNextCertGap {e X : ℤ} {m k K n : ℕ}
    (row : fiveNextCertRow e m k K n = true) :
    1/2^299 < |(fiveNextCertUpdate e 0 K (X+n) : ℚ)/2^323 -
      (fiveNextCertUpdate e m k X : ℚ)/2^323| := by
  let C := fiveNextCertUpdate e 0 K n - fiveNextCertUpdate e m k 0
  have affine : fiveNextCertUpdate e 0 K (X+n) - fiveNextCertUpdate e m k X =
      C + fiveNextCertSlope e m n * X := by
    unfold C fiveNextCertSlope fiveNextCertUpdate
    push_cast
    ring
  have sep := fiveNextCertDistance C (fiveNextCertSlope e m n) X (of_decide_eq_true row)
  rw [← affine] at sep
  have scale : (1 : ℚ)/2^299 = 2^24/2^323 := by decide +kernel
  have pos : (0 : ℚ) < 2^323 := by decide +kernel
  rw [scale, ← sub_div, abs_div, abs_of_pos pos, div_lt_div_iff_of_pos_right pos]
  exact_mod_cast sep

set_option exponentiation.threshold 323 in
-- Both fluxes use b as their maximum speed, including the tie at k = m.
private theorem fiveNextCertFaces {X : ℤ} {r T : ℚ} {m k : ℕ}
    (step : r = 5/2^109 ∧ T = 51922968585348276285304963292202)
    (hm : m ≤ 2) (hk : m ≤ k) (cap : k ≤ 6) (hx : |(X : ℚ)/2^106| ≤ 4) :
    let x := (X : ℚ)/2^106
    let b := T - (m : ℚ)
    let y := (k : ℚ) - T
    let h := H Paper.localFlux r
    h (x,b,y) = (fiveNextCertUpdate (-1) m k X : ℚ)/2^323 ∧
    h (y,b,x) = (fiveNextCertUpdate 1 m k X : ℚ)/2^323 := by
  have large : 10 ≤ T := by rw [step.2]; decide +kernel
  have h₁ : (m : ℚ) ≤ 2 := by exact_mod_cast hm
  have h₂ : (m : ℚ) ≤ k := by exact_mod_cast hk
  have h₃ : (k : ℚ) ≤ 6 := by exact_mod_cast cap
  have hb : 4 ≤ T - (m : ℚ) := by linarith
  have pos : 0 ≤ T - (m : ℚ) := by linarith
  have small := hx.trans hb
  have far : |(k : ℚ) - T| ≤ T - (m : ℚ) := by
    rw [abs_le]
    constructor <;> linarith
  simp only [H, local_eval, threeG, abs_of_nonneg pos, max_eq_left small, max_eq_right small,
    max_eq_left far, max_eq_right far, fiveNextCertUpdate]
  rw [step.1, step.2]
  push_cast
  constructor <;> ring

/-- The integer offsets separate the two exact updates by more than 2^(-299)
in either orientation, with a stationary far field on the right. -/
theorem compactDyadic_fiveNext_certificate {r T : ℚ} {m k K n : ℕ} {X : ℤ}
    (step : r = 5/2^109 ∧ T = 51922968585348276285304963292202)
    (hm : 1 ≤ m ∧ m ≤ 2) (hk : m ≤ k) (hK : k ≤ K ∧ K ≤ 6) (hn : n ≤ 5)
    (hx : |(X : ℚ)/2^106| ≤ 4) (hx' : |((X : ℚ)+n)/2^106| ≤ 4) :
    let x := (X : ℚ)/2^106
    let x' := ((X : ℚ)+n)/2^106
    let h := H Paper.localFlux r
    (K = k → 1/2^299 < |h (x',T,(K : ℚ)-T) - h (x,T-(m : ℚ),(k : ℚ)-T)|) ∧
    1/2^299 < |h ((K : ℚ)-T,T,x') - h ((k : ℚ)-T,T-(m : ℚ),x)| := by
  obtain ⟨left, right⟩ := fiveNextCertTable hm hk hK hn
  have lo := fiveNextCertFaces step hm.2 hk (hK.1.trans hK.2) hx
  have up := fiveNextCertFaces (X := X+n) step (by decide : 0 ≤ 2) (Nat.zero_le K) hK.2
    (by
      push_cast
      exact hx')
  simp only [Nat.cast_zero, sub_zero, Int.cast_add, Int.cast_natCast] at up
  dsimp only
  rw [lo.1, lo.2, up.1, up.2]
  exact ⟨fun eq => fiveNextCertGap (eq.symm ▸ left), fiveNextCertGap right⟩

end NumSpec.Edge
