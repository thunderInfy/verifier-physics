namespace NumSpec.Edge

private theorem firstCompact_neg (p : ℕ) (z : ℚ) : RN p (-z) = -RN p z := by
  by_cases hz : z = 0
  · simp [hz, RN]
  obtain ⟨lo, hi⟩ := binaryExponent_bounds z hz
  have he := binaryExponent_eq (-z) (neg_ne_zero.mpr hz) (binaryExponent z)
    (by rwa [abs_neg]) (by rwa [abs_neg])
  simp only [RN, if_neg hz, if_neg (neg_ne_zero.mpr hz), he, neg_div, nearestEvenInt_neg,
    Int.cast_neg, neg_mul]

-- The lower binade endpoint has integer index even at one and two bits.
private theorem firstCompact_binade (p : ℕ) (hp : 1 ≤ p) {x : ℚ} (hx : 0 < x) :
    (2 : ℚ) ^ binaryExponent x ≤ RN p x ∧ RN p x ≤ 2 ^ (binaryExponent x + 1) := by
  let e := binaryExponent x
  let h := (2 : ℚ) ^ (e + 1 - (p : ℤ))
  have two : (0 : ℚ) < 2 := by norm_num
  have hh : 0 < h := zpow_pos two _
  let grid := fun t : ℚ => (nearestEvenInt (t / h) : ℚ) * h
  have fixed (n : ℕ) : grid (n * h) = n * h := by
    have hn : nearestEvenInt (n : ℚ) = (n : ℤ) := by
      apply nearestEvenInt_eq
      left
      norm_num
    unfold grid
    rw [mul_div_cancel_right₀ _ hh.ne', hn, Int.cast_natCast]
  have lo : grid (2 ^ e) = 2 ^ e := by
    have eq : ((2^(p - 1) : ℕ) : ℚ) * h = 2 ^ e := by
      unfold h
      rw [Nat.cast_pow, Nat.cast_ofNat, ← zpow_natCast, ← zpow_add₀ two.ne']
      congr 1
      omega
    rw [← eq, fixed]
  have hi : grid (2 ^ (e + 1)) = 2 ^ (e + 1) := by
    have eq : ((2^p : ℕ) : ℚ) * h = 2 ^ (e + 1) := by
      unfold h
      rw [Nat.cast_pow, Nat.cast_ofNat, ← zpow_natCast, ← zpow_add₀ two.ne', add_sub_cancel]
    rw [← eq, fixed]
  have bounds := binaryExponent_bounds x hx.ne'
  rw [abs_of_pos hx] at bounds
  have rounded : RN p x = grid x := by rw [RN, if_neg hx.ne']
  rw [rounded]
  exact ⟨lo.ge.trans (roundGrid_mono hh bounds.1), (roundGrid_mono hh bounds.2.le).trans hi.le⟩

private theorem firstCompact_nonneg (p : ℕ) (hp : 1 ≤ p) {x y : ℚ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    RN p x ≤ RN p y := by
  rcases hxy.eq_or_lt with rfl | hlt
  · exact le_rfl
  have hy := hx.trans_lt hlt
  have lower := (firstCompact_binade p hp hy).1
  rcases hx.eq_or_lt with rfl | hx
  · rw [show RN p 0 = 0 by simp [RN]]
    exact (zpow_pos (by norm_num : (0 : ℚ) < 2) _).le.trans lower
  have ex := binaryExponent_bounds x hx.ne'
  have ey := binaryExponent_bounds y hy.ne'
  rw [abs_of_pos hx] at ex
  rw [abs_of_pos hy] at ey
  have two : (1 : ℚ) < 2 := by norm_num
  have he := (zpow_lt_zpow_iff_right₀ two).mp ((ex.1.trans_lt hlt).trans ey.2)
  by_cases same : binaryExponent x = binaryExponent y
  · rw [RN, if_neg hx.ne', RN, if_neg hy.ne', same]
    exact roundGrid_mono (zpow_pos (by norm_num : (0 : ℚ) < 2) _) hlt.le
  · have step : binaryExponent x + 1 ≤ binaryExponent y := by omega
    exact (firstCompact_binade p hp hx).2.trans ((zpow_le_zpow_right₀ two.le step).trans lower)

/-- Binary nearest-even rounding preserves weak order on the rationals. -/
private theorem firstCompact_mono (p : ℕ) (hp : 1 ≤ p) : Monotone (RN p) := by
  intro x y hxy
  have odd := firstCompact_neg p
  rcases le_total 0 x with hx | hx
  · exact firstCompact_nonneg p hp hx hxy
  rcases le_total y 0 with hy | hy
  · have h := firstCompact_nonneg p hp (neg_nonneg.mpr hy) (neg_le_neg hxy)
    rwa [odd, odd, neg_le_neg_iff] at h
  · have h := firstCompact_nonneg p hp (le_refl 0) (neg_nonneg.mpr hx)
    have zero : RN p 0 = 0 := by simp [RN]
    rw [odd, zero, le_neg] at h
    exact h.trans (zero.ge.trans (firstCompact_nonneg p hp (le_refl 0) hy))

private theorem firstCompact_bound {p : ℕ} (hp : 1 ≤ p) {x b : ℚ} (h : |x| ≤ b) :
    |RN p x| ≤ 2*b := by
  have pos {y : ℚ} (hy : 0 < y) : |RN p y| ≤ 2*|y| := by
    obtain ⟨lo, hi⟩ := firstCompact_binade p hp hy
    rw [abs_of_nonneg ((zpow_pos (by decide : (0:ℚ) < 2) _).le.trans lo)]
    rw [zpow_add_one₀ (by decide : (2:ℚ) ≠ 0), mul_comm] at hi
    exact hi.trans (mul_le_mul_of_nonneg_left (binaryExponent_bounds y hy.ne').1 (by decide))
  refine le_trans ?_ (mul_le_mul_of_nonneg_left h (by decide))
  rcases lt_trichotomy x 0 with hx | rfl | hx
  · simpa only [firstCompact_neg, abs_neg] using pos (neg_pos.mpr hx)
  · simp [RN]
  · exact pos hx

private def firstCompactX (a : ℤ) : ℚ := a / 2^106

private theorem firstCompact_le {a b : ℤ} : firstCompactX a ≤ firstCompactX b ↔ a ≤ b := by
  rw [firstCompactX, firstCompactX, div_le_div_iff_of_pos_right (by positivity), Int.cast_le]

private def firstCompactF (p : ℕ) (a b : ℤ) : ℚ :=
  evalRounded p (firstCompactX a) (firstCompactX b) Paper.localFlux

private theorem firstCompact_reflect (p : ℕ) (a b : ℤ) :
    firstCompactF p a b = firstCompactF p (-b) (-a) := by
  change RN p (verdictFluxPre p (firstCompactX a) (firstCompactX b)) =
    RN p (verdictFluxPre p (firstCompactX (-b)) (firstCompactX (-a)))
  simp only [verdictFluxPre, firstCompactX, Int.cast_neg, neg_div, neg_mul_neg,
    abs_neg, neg_sub_neg]
  rw [max_comm, add_comm]

-- The five inner integer numerators all fit at five bits.
private theorem firstCompact_exact {p : ℕ} (hp : 5 ≤ p) {a b : ℤ}
    (ha : |a| ≤ 3) (hb : |b| ≤ 3) :
    firstCompactF p a b = RN p (eval (firstCompactX a) (firstCompactX b) Paper.localFlux) := by
  have h : 3 ≤ p := by omega
  have fixed (n : ℤ) (j : ℕ) (hn : |n| ≤ 18) :=
    RN_fixed_scaled_int h n j (lt_of_lt_of_le (show n.natAbs < 2^5 by have := abs_le.mp hn; omega)
      (Nat.pow_le_pow_right (by decide) hp))
  have square (i : ℤ) (hi : |i| ≤ 3) : |i*i| ≤ 9 := by
    rw [abs_mul]
    exact mul_le_mul hi hi (abs_nonneg _) (by decide)
  have prod (i j : ℤ) :
      firstCompactX i * firstCompactX j = ((i*j : ℤ) : ℚ) / 2^212 := by
    rw [firstCompactX, firstCompactX, div_mul_div_comm, ← pow_add, Int.cast_mul]
  have sqr (i : ℤ) (hi : |i| ≤ 3) :
      RN p (firstCompactX i * firstCompactX i) = firstCompactX i * firstCompactX i := by
    rw [prod, fixed _ _ ((square i hi).trans (by decide))]
  have sum : RN p (firstCompactX a * firstCompactX a + firstCompactX b * firstCompactX b) =
      firstCompactX a * firstCompactX a + firstCompactX b * firstCompactX b := by
    rw [prod, prod, ← add_div, ← Int.cast_add,
      fixed _ _ ((abs_add_le _ _).trans (add_le_add (square a ha) (square b hb)))]
  have jump : firstCompactX b - firstCompactX a = firstCompactX (b-a) := by
    rw [firstCompactX, firstCompactX, firstCompactX, Int.cast_sub, sub_div]
  have diff : |b-a| ≤ 6 := (abs_sub _ _).trans (add_le_add hb ha)
  have vel : max |firstCompactX a| |firstCompactX b| = firstCompactX (max |a| |b|) := by
    simp only [firstCompactX, abs_div, abs_of_pos (by positivity : (0:ℚ) < 2^106),
      Int.cast_max, Int.cast_abs, max_div_div_right (by positivity : (0:ℚ) ≤ 2^106)]
  have small : |max |a| |b| * (b-a)| ≤ 18 := by
    rw [abs_mul, abs_of_nonneg (le_max_of_le_left (abs_nonneg a))]
    exact mul_le_mul (max_le ha hb) diff (abs_nonneg _) (by decide)
  have unit (j : ℕ) : RN p (1/2^j) = 1/2^j := by
    simpa only [Int.cast_one] using fixed 1 j (by decide)
  change RN p (verdictFluxPre p (firstCompactX a) (firstCompactX b)) = _
  rw [verdictFluxPre, sqr a ha, sqr b hb, jump, show RN p (firstCompactX (b-a)) =
      firstCompactX (b-a) from fixed _ _ (diff.trans (by decide)), vel, prod _ (b-a),
    show (4:ℚ) = 2^2 by norm_num, unit,
    RN_fixed_shift p h, show (1:ℚ)/2 = 1/2^1 by norm_num, unit, RN_fixed_shift p h,
    sum, fixed _ _ small, ← prod, ← vel, ← jump, local_formula, speed]
  congr 1
  ring

private theorem firstCompact_cases {i : ℤ} (hi : |i| ≤ 3) :
    i = -3 ∨ i = -2 ∨ i = -1 ∨ i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by
  obtain ⟨lo, top⟩ := abs_le.mp hi
  apply Classical.byContradiction
  intro missing
  omega

private theorem firstCompact_row (f : ℤ → ℚ) (row :
    f (-3) ≤ f (-2) ∧ f (-2) ≤ f (-1) ∧ f (-1) ≤ f 0 ∧
    f 0 ≤ f 1 ∧ f 1 ≤ f 2 ∧ f 2 ≤ f 3)
    {a d : ℤ} (ha : |a| ≤ 3) (hd : |d| ≤ 3) (ad : a ≤ d) : f a ≤ f d := by
  rw [abs_le] at ha hd
  induction d, ad using Int.le_induction with
  | base => exact le_rfl
  | succ i hi ih =>
    refine (ih (by constructor <;> omega)).trans ?_
    rcases firstCompact_cases (i := i) (abs_le.mpr (by constructor <;> omega)) with
      rfl | rfl | rfl | rfl | rfl | rfl | rfl
    · exact row.1
    · exact row.2.1
    · exact row.2.2.1
    · exact row.2.2.2.1
    · exact row.2.2.2.2.1
    · exact row.2.2.2.2.2
    · omega

private theorem firstCompact_order {p : ℕ} (hp : 1 ≤ p) {a b d : ℤ}
    (ha : |a| ≤ 3) (hb : |b| ≤ 3) (hd : |d| ≤ 3) (ad : a ≤ d)
    (mode : 4 ≤ p ∨ b = 0) : firstCompactF p a b ≤ firstCompactF p d b := by
  by_cases high : 5 ≤ p
  · rw [firstCompact_exact high ha hb, firstCompact_exact high hd hb]
    exact firstCompact_mono p hp (local_mono _ (firstCompact_le.mpr ad))
  apply firstCompact_row (fun i => firstCompactF p i b) _ ha hd ad
  rcases mode with h | rfl
  · have : p = 4 := by omega
    subst p
    rcases firstCompact_cases hb with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  · have : p = 1 ∨ p = 2 ∨ p = 3 ∨ p = 4 := by omega
    rcases this with rfl | rfl | rfl | rfl <;> decide +kernel

private theorem firstCompact_mul {p : ℕ} (hp : 1 ≤ p) {x y u v : ℚ}
    (hx : |x| ≤ u) (hy : |y| ≤ v) : |RN p (x*y)| ≤ 2*(u*v) := by
  apply firstCompact_bound hp
  rw [abs_mul]
  exact mul_le_mul hx hy (abs_nonneg _) ((abs_nonneg _).trans hx)

private theorem firstCompact_fluxBound {p : ℕ} (hp : 1 ≤ p) {a b : ℤ}
    (ha : |a| ≤ 3) (hb : |b| ≤ 3) : |firstCompactF p a b| ≤ 1/2^200 := by
  have state {i : ℤ} (hi : |i| ≤ 3) : |firstCompactX i| ≤ 3/2^106 := by
    rw [firstCompactX, abs_div, abs_of_pos (by positivity : (0:ℚ) < 2^106)]
    exact div_le_div_of_nonneg_right (by exact_mod_cast hi) (by positivity)
  have x := state ha
  have y := state hb
  have sqs := firstCompact_bound hp ((abs_add_le _ _).trans
    (add_le_add (firstCompact_mul hp x x) (firstCompact_mul hp y y)))
  have jump := firstCompact_bound hp ((abs_sub _ _).trans (add_le_add y x))
  have vel := max_le x y
  have diff := firstCompact_mul hp ((abs_of_nonneg
    (le_max_of_le_left (abs_nonneg _))).le.trans vel) jump
  have quarter := firstCompact_bound hp (by decide +kernel : |(1:ℚ)/4| ≤ 1/4)
  have half := firstCompact_bound hp (by decide +kernel : |(1:ℚ)/2| ≤ 1/2)
  exact (firstCompact_bound hp ((abs_sub _ _).trans (add_le_add
    (firstCompact_mul hp quarter sqs) (firstCompact_mul hp half diff)))).trans (by decide +kernel)

private def firstCompactChange (p : ℕ) (r : ℚ) (a b d : ℤ) : ℚ :=
  RN p (r * RN p (firstCompactF p b d - firstCompactF p a b))

private def firstCompactU (p : ℕ) (r : ℚ) (a b d : ℤ) : ℚ :=
  RN p (firstCompactX b - firstCompactChange p r a b d)

private theorem firstCompact_small {p : ℕ} (hp : 1 ≤ p) {r : ℚ} (hr : 0 < r)
    (cap : r ≤ 3/2^109) {a b d : ℤ} (ha : |a| ≤ 3) (hb : |b| ≤ 3) (hd : |d| ≤ 3) :
    |firstCompactChange p r a b d| ≤ 1/2^111 := by
  have gap := firstCompact_bound hp ((abs_sub _ _).trans
    (add_le_add (firstCompact_fluxBound hp hb hd) (firstCompact_fluxBound hp ha hb)))
  exact (firstCompact_mul hp ((abs_of_pos hr).le.trans cap) gap).trans (by decide +kernel)

-- At the one-bit tie, every off-corner flux difference is at least one grid unit.
private theorem firstCompact_corner {r : ℚ} (lo : 1/2^109 ≤ r) {a d : ℤ}
    (ha : |a| ≤ 3) (hd : |d| ≤ 3) (off : a ≠ 3 ∨ d ≠ 3) :
    firstCompactU 1 r a 3 d ≤ firstCompactX 2 := by
  have left : firstCompactF 1 a 3 ≤ firstCompactF 1 3 3 ∧
      (a ≠ 3 → firstCompactF 1 a 3 + 1/2^214 ≤ firstCompactF 1 3 3) := by
    rcases firstCompact_cases ha with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  have right : firstCompactF 1 3 3 ≤ firstCompactF 1 3 d ∧
      (d ≠ 3 → firstCompactF 1 3 3 + 1/2^214 ≤ firstCompactF 1 3 d) := by
    rcases firstCompact_cases hd with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  have gap : 1/2^214 ≤ firstCompactF 1 3 d - firstCompactF 1 a 3 := by
    rw [le_sub_iff_add_le']
    rcases off with h | h
    · exact (left.2 h).trans right.1
    · exact (add_le_add left.1 le_rfl).trans (right.2 h)
  have mono := firstCompact_mono 1 le_rfl
  have lower := mono (mul_le_mul lo (mono gap) (by decide +kernel) (by positivity))
  exact (mono (sub_le_sub_left lower (firstCompactX 3))).trans (by decide +kernel)

private theorem firstCompact_positive {p : ℕ} (hp : 1 ≤ p) (low : p ≤ 3)
    {r : ℚ} (lo : 1/2^109 ≤ r) (cap : r ≤ 3/2^109) {a b d s t : ℤ}
    (ha : |a| ≤ 3) (hb : |b| ≤ 3) (hd : |d| ≤ 3) (hs : |s| ≤ 3) (ht : |t| ≤ 3)
    (as' : a ≤ s) (dt : d ≤ t) (pos : 0 < b) :
    firstCompactU p r a b d ≤ firstCompactU p r s b t := by
  have hr : 0 < r := lt_of_lt_of_le (by positivity) lo
  have mono := firstCompact_mono p hp
  have u := abs_le.mp (firstCompact_small hp hr cap ha hb hd)
  have v := abs_le.mp (firstCompact_small hp hr cap hs hb ht)
  have lower := mono (sub_le_sub_left v.2 (firstCompactX b))
  by_cases tie : p = 1 ∧ b = 3
  · obtain ⟨rfl, rfl⟩ := tie
    by_cases corner : a = 3 ∧ d = 3
    · have es : s = a := by have := abs_le.mp hs; omega
      have et : t = d := by have := abs_le.mp ht; omega
      rw [es, et]
    exact (firstCompact_corner lo ha hd (not_and_or.mp corner)).trans
      (le_trans (by decide +kernel) lower)
  have same : RN p (firstCompactX b - -(1/2^111)) ≤ RN p (firstCompactX b - 1/2^111) := by
    have bits : p = 1 ∨ p = 2 ∨ p = 3 := by omega
    have center : b = 1 ∨ b = 2 ∨ b = 3 := by have := abs_le.mp hb; omega
    rcases bits with rfl | rfl | rfl <;> rcases center with rfl | rfl | rfl <;>
      first | exact (tie ⟨rfl, rfl⟩).elim | decide +kernel
  exact (mono (sub_le_sub_left u.1 (firstCompactX b))).trans (same.trans lower)

private theorem firstCompact_reverse (p : ℕ) (r : ℚ) (a b d : ℤ) :
    firstCompactU p r (-d) (-b) (-a) = -firstCompactU p r a b d := by
  rw [firstCompactU, firstCompactChange, ← firstCompact_reflect p a b,
    ← firstCompact_reflect p b d, ← neg_sub (firstCompactF p b d),
    firstCompact_neg, mul_neg, firstCompact_neg,
    show firstCompactX (-b) = -firstCompactX b by rw [firstCompactX, Int.cast_neg, neg_div]; rfl,
    neg_sub_neg, ← neg_sub (firstCompactX b), firstCompact_neg]
  rfl

private theorem firstCompact_update {p : ℕ} (hp : 1 ≤ p) {r : ℚ}
    (lo : 1/2^109 ≤ r) (cap : r ≤ 3/2^109) {a b d s z t : ℤ}
    (ha : |a| ≤ 3) (hb : |b| ≤ 3) (hd : |d| ≤ 3)
    (hs : |s| ≤ 3) (hz : |z| ≤ 3) (ht : |t| ≤ 3)
    (as' : a ≤ s) (bz : b ≤ z) (dt : d ≤ t) :
    firstCompactU p r a b d ≤ firstCompactU p r s z t := by
  have hr : 0 < r := lt_of_lt_of_le (by positivity) lo
  have mono := firstCompact_mono p hp
  rcases bz.eq_or_lt with rfl | lt
  · by_cases mode : 4 ≤ p ∨ b = 0
    · have left := firstCompact_order hp ha hb hs as' mode
      have right : firstCompactF p b t ≤ firstCompactF p b d := by
        rw [firstCompact_reflect p b t, firstCompact_reflect p b d]
        exact firstCompact_order hp (by rwa [abs_neg]) (by rwa [abs_neg]) (by rwa [abs_neg])
          (neg_le_neg dt) (by omega)
      exact mono (sub_le_sub le_rfl (mono (mul_le_mul_of_nonneg_left
        (mono (sub_le_sub right left)) hr.le)))
    rcases lt_or_ge 0 b with pos | neg
    · exact firstCompact_positive hp (by omega) lo cap ha hb hd hs ht as' dt pos
    have rev := firstCompact_positive hp (by omega) lo cap
      (show |-t| ≤ 3 by rwa [abs_neg]) (show |-b| ≤ 3 by rwa [abs_neg])
      (show |-s| ≤ 3 by rwa [abs_neg]) (show |-d| ≤ 3 by rwa [abs_neg])
      (show |-a| ≤ 3 by rwa [abs_neg]) (neg_le_neg dt) (neg_le_neg as') (by omega)
    rwa [firstCompact_reverse, firstCompact_reverse, neg_le_neg_iff] at rev
  have gap : firstCompactX b + 1/2^106 ≤ firstCompactX z := by
    rw [firstCompactX, firstCompactX, ← add_div, div_le_div_iff_of_pos_right (by positivity)]
    exact_mod_cast Int.add_one_le_of_lt lt
  have u := abs_le.mp (firstCompact_small hp hr cap ha hb hd)
  have v := abs_le.mp (firstCompact_small hp hr cap hs hz ht)
  apply mono
  linarith only [u.1, v.2, gap]

private theorem firstCompact_grid {r c : ℚ} {k : ℤ} (hk : 1 ≤ k)
    (step : 2^109 * r = (k : ℚ)) (hi : c < 4/2^215) {u : Triple ℚ}
    (hu : CompactDyadicStates u) (box : inBox r c u) :
    ∃ a b d : ℤ, u = (firstCompactX a, firstCompactX b, firstCompactX d) ∧
      |a| ≤ 3 ∧ |b| ≤ 3 ∧ |d| ≤ 3 ∧ (3 < k → a = 0 ∧ b = 0 ∧ d = 0) := by
  have coord (x : ℚ) (mem : x ∈ [u.1, u.2.1, u.2.2]) (pass : r * |x| ≤ c) :
      ∃ i : ℤ, x = firstCompactX i ∧ |i| ≤ 3 ∧ (3 < k → i = 0) := by
    obtain ⟨i, eq⟩ := guardGrid_scaled (k := 106) (hu.2 x mem)
      ((hu.1 x mem).2.trans_le (by decide))
    have prod : k * |i| < 4 := by
      have h := (lt_div_iff₀' (by positivity : (0:ℚ) < 2^215)).mp (pass.trans_lt hi)
      rw [show 215 = 109 + 106 by decide, pow_add, mul_mul_mul_comm, step,
        ← abs_of_pos (by positivity : (0:ℚ) < 2^106), ← abs_mul, eq] at h
      exact_mod_cast h
    have bound := mul_le_mul_of_nonneg_right hk (abs_nonneg i)
    rw [one_mul] at bound
    refine ⟨i, (eq_div_iff (by positivity : (2:ℚ)^106 ≠ 0)).mpr (by rwa [mul_comm]),
      by omega, ?_⟩
    intro large
    by_contra ne
    have one : 1 ≤ |i| := Int.add_one_le_of_lt (abs_pos.mpr ne)
    have h := mul_le_mul_of_nonneg_left one (show 0 ≤ k by omega)
    rw [mul_one] at h
    omega
  obtain ⟨a, ea, ha, za⟩ := coord _ (by simp) box.1
  obtain ⟨b, eb, hb, zb⟩ := coord _ (by simp) box.2.1
  obtain ⟨d, ed, hd, zd⟩ := coord _ (by simp) box.2.2
  exact ⟨a, b, d, Prod.ext ea (Prod.ext eb ed), ha, hb, hd, fun h => ⟨za h, zb h, zd h⟩⟩

private theorem firstCompact_safe {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hi : c < 4/2^215)
    {w : Witness} (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = false := by
  simp only [checkRounded, decide_eq_false_iff_not]
  rintro ⟨pos, bu, bv, ord, drop⟩
  obtain ⟨k, step⟩ := guardGrid_scaled (k := 109) hw.1.2.2 (hw.1.2.1.trans_le (by decide))
  have hk : 1 ≤ k := Int.add_one_le_of_lt (Int.cast_pos (R := ℚ) |>.mp
    (step ▸ mul_pos (by positivity : (0:ℚ) < 2^109) pos))
  obtain ⟨a,b,d,eu,ha,hb,hd,zu⟩ := firstCompact_grid hk step hi hw.2.1 bu
  obtain ⟨s,z,t,ev,hs,hz,ht,zv⟩ := firstCompact_grid hk step hi hw.2.2 bv
  rw [eu, ev] at ord drop
  refine not_lt_of_ge ?_ drop
  rcases le_or_gt k 3 with cap | large
  · have lo : 1/2^109 ≤ w.lam := by
      rw [div_le_iff₀' (by positivity), step]
      exact_mod_cast hk
    have top : w.lam ≤ 3/2^109 := by
      rw [le_div_iff₀' (by positivity), step]
      exact_mod_cast cap
    exact firstCompact_update hp lo top ha hb hd hs hz ht
      (firstCompact_le.mp ord.1) (firstCompact_le.mp ord.2.1) (firstCompact_le.mp ord.2.2)
  obtain ⟨rfl,rfl,rfl⟩ := zu large
  obtain ⟨rfl,rfl,rfl⟩ := zv large
  exact le_rfl

private def firstCompactWitness : Witness :=
  ⟨1/2^109, (firstCompactX (-4), firstCompactX (-3), firstCompactX (-3)),
    (firstCompactX (-3), firstCompactX (-3), firstCompactX (-3))⟩

/-- One compact witness separates the verdicts at and above the endpoint. -/
theorem compactDyadic_first_hit :
    ∃ w : Witness, CompactDyadicWitness w ∧ ∀ c : ℚ, 4/2^215 ≤ c →
      checkRounded 1 ⟨Paper.localFlux,c⟩ w = true ∧ check ⟨Paper.localFlux,c⟩ w = false := by
  refine ⟨firstCompactWitness, ?_, ?_⟩
  · have three : DyadicField (firstCompactX (-3)) := ⟨106, by decide +kernel⟩
    have four : DyadicField (firstCompactX (-4)) := ⟨104, by decide +kernel⟩
    refine ⟨⟨by decide +kernel, by decide +kernel, 109, by decide +kernel⟩,
      ⟨by decide +kernel, ?_⟩, ⟨by decide +kernel, ?_⟩⟩
    · intro x hx
      simp only [firstCompactWitness, List.mem_cons, List.not_mem_nil, or_false, or_self] at hx
      rcases hx with rfl | rfl
      · exact four
      · exact three
    · intro x hx
      simp only [firstCompactWitness, List.mem_cons, List.not_mem_nil, or_false, or_self] at hx
      exact hx.symm ▸ three
  intro c hc
  have box {u : Triple ℚ} (h : inBox firstCompactWitness.lam (4/2^215) u) :
      inBox firstCompactWitness.lam c u :=
    ⟨h.1.trans hc, h.2.1.trans hc, h.2.2.trans hc⟩
  simp only [checkRounded, check, decide_eq_true_eq, decide_eq_false_iff_not]
  refine ⟨⟨by decide +kernel, box (by decide +kernel), box (by decide +kernel),
    by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro ⟨_, _, _, _, drop⟩
  exact not_lt_of_ge (by decide +kernel) drop

/-- Below the first disagreement neither check can report a strict drop. -/
theorem compactDyadic_before_first_false {p : ℕ} (hp : 1 ≤ p) {c : ℚ} (hi : c < 4/2^215)
    {w : Witness} (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = false ∧ check ⟨Paper.localFlux,c⟩ w = false := by
  have limit : c ≤ (10:ℚ)^32/(3*10^32-2) := hi.le.trans (by decide +kernel)
  by_cases high : 214 ≤ p
  · exact (compactDyadic_states_verdict_214 high limit hw.2.1 hw.2.2).2
  exact ⟨firstCompact_safe hp hi hw, (compactDyadic_exact_safe_iff c).mpr limit w hw.2.1 hw.2.2⟩

/-- The threshold concerns simultaneous agreement over all positive precisions. -/
theorem compactDyadic_first_disagreement_iff (c : ℚ) :
    (∀ p : ℕ, 1 ≤ p → ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔
    c < (4:ℚ)/2^215 := by
  constructor
  · intro agree
    apply lt_of_not_ge
    intro hc
    obtain ⟨w, hw, hit⟩ := compactDyadic_first_hit
    obtain ⟨yes, no⟩ := hit c hc
    rw [agree 1 le_rfl w hw, no] at yes
    contradiction
  · intro hi p hp w hw
    obtain ⟨rounded, exactFalse⟩ := compactDyadic_before_first_false hp hi hw
    exact rounded.trans exactFalse.symm

end NumSpec.Edge
