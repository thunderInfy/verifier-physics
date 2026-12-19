namespace NumSpec.Edge

/-- Local nearest-even rule in positive binary binades, extended by odd symmetry. -/
def OperationRoundLaw (p : ℕ) (R : ℚ → ℚ) : Prop :=
  (∀ z, R (-z) = -R z) ∧
  ∀ (e : ℤ) (z : ℚ) (n : ℕ),
    let L := (2 : ℚ)^e
    let h := 2 * (1 / (2 : ℚ)^p) * L
    L ≤ z → z < 2*L →
    (|z - n*h| < h/2 ∨ (|z - n*h| = h/2 ∧ Even n)) →
    R z = n*h

/-- Round each arithmetic node and each scalar of the local flux. -/
def operationFlux (R : ℚ → ℚ) (a b : ℚ) : ℚ :=
  R (R (R (1/4) * R (R (a*a) + R (b*b))) - R (R (1/2) * R (max |a| |b| * R (b-a))))

def operationUpdate (R : ℚ → ℚ) (r : ℚ) (u : Triple ℚ) : ℚ :=
  let (a, b, c) := u
  R (b - R (r * R (operationFlux R b c - operationFlux R a b)))

def operationPair (p : ℕ) : Witness :=
  let t := 1 / (2 : ℚ)^p
  ⟨2*t, (1, -t - 2*t^2, 1), (1, -t, 1)⟩

private theorem operation_size {p : ℕ} (hp : 3 ≤ p) :
    let t := 1 / (2 : ℚ)^p
    0 < t ∧ t ≤ 1/8 := by
  refine ⟨by positivity, one_div_le_one_div_of_le (by norm_num) ?_⟩
  exact (show (8 : ℚ) = 2^3 by norm_num).le.trans (pow_le_pow_right₀ (by norm_num) hp)

/-- Test the rounding cell in units of the lower binade endpoint. -/
private theorem operation_cell {p : ℕ} {R : ℚ → ℚ} (law : OperationRoundLaw p R)
    {t L : ℚ} (ht : t = 1 / (2 : ℚ)^p) (hL : ∃ e : ℤ, L = (2 : ℚ)^e)
    (n : ℕ) (m q : ℚ) (grid : q = n * (2*t)) (lo : 1 ≤ m) (hi : m < 2)
    (near : |m - q| < t ∨ (|m - q| = t ∧ Even n)) :
    R (m * L) = q * L := by
  obtain ⟨e, he⟩ := hL
  have pos : 0 < L := by rw [he]; exact zpow_pos (by norm_num) _
  have step : (n : ℚ) * (2*t*L) = q*L := by rw [grid, ← mul_assoc]
  have h := law.2 e (m*L) n
  dsimp only at h
  rw [← he, ← ht, step, ← sub_mul, abs_mul, abs_of_pos pos,
    show 2*t*L/2 = t*L by ring] at h
  apply h (le_mul_of_one_le_left pos.le lo) (mul_lt_mul_of_pos_right hi pos)
  exact near.imp (fun d => mul_lt_mul_of_pos_right d pos)
    (fun d => ⟨congrArg (· * L) d.1, d.2⟩)

/-- Exact significands needed for the two fluxes and the final step. -/
private theorem operation_grid {p : ℕ} {R : ℚ → ℚ} (law : OperationRoundLaw p R)
    {t : ℚ} (ht : t = 1 / (2 : ℚ)^p) (pos : 0 < t) (small : t ≤ 1/8)
    (k : ℕ) (hk : (k : ℚ) * (2*t) = 1/2)
    (L : ℚ) (hL : ∃ e : ℤ, L = (2 : ℚ)^e) :
    R L = L ∧
    R ((1+2*t)*L) = (1+2*t)*L ∧
    R ((1+4*t)*L) = (1+4*t)*L ∧
    R (3/2*L) = 3/2*L ∧
    R ((3/2+2*t)*L) = (3/2+2*t)*L := by
  have fix (n : ℕ) (m : ℚ) (grid : m = n * (2*t)) (lo : 1 ≤ m) (hi : m < 2) :=
    operation_cell law ht hL n m m grid lo hi (Or.inl (by simpa using pos))
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · simpa only [one_mul] using fix (2*k) 1 (by push_cast; linarith) le_rfl (by norm_num)
  · apply fix (2*k+1) <;> push_cast <;> linarith
  · apply fix (2*k+2) <;> push_cast <;> linarith
  · apply fix (3*k) <;> push_cast <;> linarith
  · apply fix (3*k+1) <;> push_cast <;> linarith

/-- The discarded square term, the two small increments and the two jumps. -/
private theorem operation_cells {p : ℕ} {R : ℚ → ℚ} (law : OperationRoundLaw p R)
    {t : ℚ} (ht : t = 1 / (2 : ℚ)^p) (pos : 0 < t) (small : t ≤ 1/8)
    (k : ℕ) (hk : (k : ℚ) * (2*t) = 1/2) (hsq : ∃ e : ℤ, t^2 = (2 : ℚ)^e) :
    R ((t+2*t^2)*(t+2*t^2)) = (1+4*t)*t^2 ∧
    R (1+(1+4*t)*t^2) = 1 ∧ R (1+t^2) = 1 ∧
    R (1+(t+2*t^2)) = 1+2*t ∧ R (1+t) = 1 := by
  have sq : 0 < t^2 := by positivity
  have err : 4*t^2 < t := by nlinarith only [pos, mul_le_mul_of_nonneg_left small pos.le]
  have unit (n : ℕ) (m q : ℚ) (grid : q = n * (2*t)) (lo : 1 ≤ m) (hi : m < 2)
      (near : |m - q| < t ∨ (|m - q| = t ∧ Even n)) : R m = q := by
    simpa only [mul_one] using
      operation_cell law ht (L := 1) ⟨0, by norm_num⟩ n m q grid lo hi near
  have base : (1 : ℚ) = ↑(2*k) * (2*t) := by push_cast; linarith only [hk]
  have add (s : ℚ) (hs : 0 ≤ s) (hs' : s < t) : R (1+s) = 1 := by
    apply unit (2*k) _ _ base (by linarith only [hs]) (by linarith only [hs', small])
    exact Or.inl (by rwa [add_sub_cancel_left, abs_of_nonneg hs])
  refine ⟨?_, add _ (by positivity) ?_, add _ sq.le (by linarith only [err, sq]), ?_, ?_⟩
  · rw [show (t+2*t^2)*(t+2*t^2) = (1+4*t+4*t^2)*t^2 by ring]
    apply operation_cell law ht hsq (2*k+2)
    · push_cast
      linarith only [hk]
    · linarith only [pos, sq]
    · linarith only [err, small]
    · exact Or.inl (by rw [add_sub_cancel_left, abs_of_pos (by positivity)]; exact err)
  · nlinarith only [err, sq, mul_le_mul_of_nonneg_right small sq.le]
  · apply unit (2*k+1)
    · push_cast
      linarith only [hk]
    · linarith only [pos, sq]
    · linarith only [err, small]
    · exact Or.inl (abs_lt.mpr ⟨by linarith only [sq], by linarith only [err, pos]⟩)
  · apply unit (2*k) _ _ base (by linarith only [pos]) (by linarith only [small])
    exact Or.inr ⟨by rw [add_sub_cancel_left, abs_of_pos pos], ⟨k, two_mul k⟩⟩

/-- With center -m and rounded jump 1+2s the two interfaces share one square sum. -/
private theorem operation_trace {p : ℕ} {R : ℚ → ℚ} (law : OperationRoundLaw p R)
    (r m s : ℚ) (hm : 0 < m) (bound : m ≤ 1)
    (one : R 1 = 1) (half : R (1/2) = 1/2) (quarter : R (1/4) = 1/4)
    (center : R m = m) (twice : R (2*m) = 2*m)
    (sum : R (1+R (m*m)) = 1) (jump : R (1+m) = 1+2*s)
    (diff : R (1+2*s) = 1+2*s) (scaled : R (1/2+s) = 1/2+s)
    (right : R (1/4+s) = 1/4+s) (left : R (3/4+s) = 3/4+s)
    (step : r*(1+2*s) = 2*m) :
    operationUpdate R r (1, -m, 1) = m := by
  have fr : operationFlux R (-m) 1 = -(1/4+s) := by
    rw [operationFlux, abs_neg, abs_of_pos hm, abs_one, max_eq_right bound,
      neg_mul_neg, one_mul, one, add_comm (R (m*m)), sum, quarter, mul_one, quarter,
      sub_neg_eq_add, jump, one_mul, diff, half, show 1/2*(1+2*s) = 1/2+s by ring,
      scaled, show 1/4-(1/2+s) = -(1/4+s) by ring, law.1, right]
  have fl : operationFlux R 1 (-m) = 3/4+s := by
    rw [operationFlux, abs_neg, abs_of_pos hm, abs_one, max_eq_left bound,
      neg_mul_neg, one_mul, one, sum, quarter, mul_one, quarter,
      show -m-1 = -(1+m) by ring, law.1, jump, one_mul, law.1, diff, half,
      show 1/2 * -(1+2*s) = -(1/2+s) by ring, law.1, scaled,
      show 1/4 - -(1/2+s) = 3/4+s by ring, left]
  show R (-m - R (r * R (operationFlux R (-m) 1 - operationFlux R 1 (-m)))) = m
  rw [fr, fl, show -(1/4+s)-(3/4+s) = -(1+2*s) by ring, law.1, diff, mul_neg,
    step, law.1, twice, show -m - -(2*m) = m by ring, center]

/-- The exact update is strictly increasing on this pair at box bound equal to the step. -/
theorem operationPair_exact {p : ℕ} (hp : 3 ≤ p) :
    let t := 1 / (2 : ℚ)^p
    let w := operationPair p
    0 < w.lam ∧ w.lam ≤ 1/4 ∧ inBox w.lam w.lam w.u ∧ inBox w.lam w.lam w.v ∧
    ordered w.u w.v ∧
    H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u = (1-w.lam)*2*t^2 ∧
    0 < (1-w.lam)*2*t^2 := by
  dsimp only [operationPair]
  let t := 1 / (2 : ℚ)^p
  rw [← show t = 1 / (2 : ℚ)^p from rfl]
  obtain ⟨pos, small⟩ : 0 < t ∧ t ≤ 1/8 := operation_size hp
  have sq : 0 < t^2 := by positivity
  have big : t+2*t^2 ≤ 1 := by nlinarith [mul_le_mul_of_nonneg_left small pos.le]
  have box (m : ℚ) (hm : 0 < m) (le : m ≤ 1) : inBox (2*t) (2*t) (1, -m, 1) := by
    simp only [inBox, abs_one, abs_neg, abs_of_pos hm, mul_one]
    exact ⟨le_rfl, mul_le_of_le_one_right (by positivity) le, le_rfl⟩
  have exactH (m : ℚ) (hm : 0 < m) (le : m ≤ 1) :
      H Paper.localFlux (2*t) (1, -m, 1) = -m + 2*t*(1+m) := by
    norm_num [H, Paper.localFlux, Paper.rusanov, eval, abs_of_pos hm,
      max_eq_left le, max_eq_right le]
    ring
  rw [show -t-2*t^2 = -(t+2*t^2) by ring]
  have lt : t ≤ 1 := by linarith
  refine ⟨by positivity, by linarith, box _ (by positivity) big, box t pos lt,
    ⟨le_rfl, ?_, le_rfl⟩, ?_, ?_⟩
  · exact neg_le_neg (le_add_of_nonneg_right (by positivity))
  · rw [exactH t pos lt, exactH _ (by positivity) big]
    ring
  · exact mul_pos (by linarith) sq

/-- All inputs are fixed, and each rounded output is the negation of its center. -/
theorem operationPair_rounded {p : ℕ} (hp : 3 ≤ p) {R : ℚ → ℚ} (law : OperationRoundLaw p R) :
    let w := operationPair p
    R 1 = 1 ∧ R w.u.2.1 = w.u.2.1 ∧ R w.v.2.1 = w.v.2.1 ∧ R w.lam = w.lam ∧
    operationUpdate R w.lam w.u = -w.u.2.1 ∧ operationUpdate R w.lam w.v = -w.v.2.1 := by
  dsimp only [operationPair]
  let t := 1 / (2 : ℚ)^p
  rw [← show t = 1 / (2 : ℚ)^p from rfl]
  obtain ⟨pos, small⟩ : 0 < t ∧ t ≤ 1/8 := operation_size hp
  let k := 2^(p-2)
  have hk : (k : ℚ) * (2*t) = 1/2 := by
    have power : (2 : ℚ)^p = 2^(p-2)*2^2 := by rw [← pow_add, Nat.sub_add_cancel (by omega)]
    dsimp [k, t]
    push_cast
    rw [power]
    field_simp
  have ht : (2 : ℚ)^(-(p : ℤ)) = t := by rw [zpow_neg, zpow_natCast, ← one_div]
  have hsq : ∃ e : ℤ, t^2 = (2 : ℚ)^e :=
    ⟨-↑p + -↑p, by rw [zpow_add₀ (by norm_num), ht, sq]⟩
  have grid := operation_grid law (t := t) rfl pos small k hk
  obtain ⟨one, jumpX, _, _, _⟩ := grid 1 ⟨0, by norm_num⟩
  obtain ⟨half, scaledX, _, leftY, leftX⟩ := grid (1/2) ⟨-1, by norm_num⟩
  obtain ⟨quarter, _, rightX, _, _⟩ := grid (1/4) ⟨-2, by norm_num⟩
  obtain ⟨tiny, m, _, _, _⟩ := grid t ⟨-↑p, ht.symm⟩
  obtain ⟨step, twice, _, _, _⟩ := grid (2*t)
    ⟨1 + -↑p, by rw [zpow_add₀ (by norm_num), zpow_one, ht]⟩
  obtain ⟨square, sum, sum', up, tie⟩ := operation_cells law (t := t) rfl pos small k hk hsq
  rw [mul_one] at jumpX
  rw [show (1+2*t)*(1/2) = 1/2+t by ring] at scaledX
  rw [show 3/2*(1/2 : ℚ) = 3/4 by norm_num] at leftY
  rw [show (3/2+2*t)*(1/2) = 3/4+t by ring] at leftX
  rw [show (1+4*t)*(1/4) = 1/4+t by ring] at rightX
  rw [show (1+2*t)*t = t+2*t^2 by ring] at m
  rw [show (1+2*t)*(2*t) = 2*(t+2*t^2) by ring] at twice
  have big : t+2*t^2 ≤ 1 := by nlinarith [mul_le_mul_of_nonneg_left small pos.le]
  have trace := operation_trace law (2*t)
  have u := trace (t+2*t^2) t (by positivity) big one half quarter m twice
    (by rw [square, sum]) up jumpX scaledX rightX leftX (by ring)
  have v := trace t 0 pos (by linarith) one half quarter tiny step
    (by rw [← sq, (grid _ hsq).1, sum']) (by simpa using tie) (by simpa using one)
    (by simpa using half) (by simpa using quarter) (by simpa using leftY) (by ring)
  rw [show -t-2*t^2 = -(t+2*t^2) by ring, law.1, law.1 t, neg_neg, neg_neg]
  exact ⟨one, congrArg Neg.neg m, congrArg Neg.neg tiny, step, u, v⟩

/-- An ordered pair with an exact increase and a strict operation-rounded decrease. -/
theorem operationPair_reversal {p : ℕ} (hp : 3 ≤ p) {R : ℚ → ℚ} (law : OperationRoundLaw p R) :
    let w := operationPair p
    0 < w.lam ∧ w.lam ≤ 1/4 ∧ inBox w.lam w.lam w.u ∧ inBox w.lam w.lam w.v ∧
    ordered w.u w.v ∧ H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
    operationUpdate R w.lam w.v < operationUpdate R w.lam w.u := by
  obtain ⟨pos, cap, hu, hv, order, gap, strict⟩ := operationPair_exact hp
  obtain ⟨_, _, _, _, ru, rv⟩ := operationPair_rounded hp law
  refine ⟨pos, cap, hu, hv, order, sub_pos.mp (gap.symm ▸ strict), ?_⟩
  rw [rv, ru, neg_lt_neg_iff]
  exact sub_lt_self _ (by positivity)

end NumSpec.Edge
