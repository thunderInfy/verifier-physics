import RoeProblem
import Loss

/-!
# One step in units of the middle cell

`RoeProblem.lean` (in ../roe-lean) gives the depth flux of the problem file as a formula. Here the step is rewritten
with the two losses of `Loss.lean`, for the middle cell scaled to depth 1 and `g = 1`. The result is `middle_cell`.
-/

namespace OneStep

/-! ## Scaling

Copied from `scaling` in ../roe-lean/LowerBound.lean, which cannot be imported without the cell checker. -/

section scaling
variable {g h c : ℝ}

theorem uRoe_scale (hh : 0 < h) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (m n : ℝ) :
    uRoe (h * a) (h * c * m) (h * b) (h * c * n) = c * uRoe a m b n := by
  have h0 := Real.sqrt_pos.2 hh
  have ha' := Real.sqrt_pos.2 ha
  have hb' := Real.sqrt_pos.2 hb
  have e := Real.sq_sqrt hh.le
  rw [uRoe, uRoe, Real.sqrt_mul hh.le, Real.sqrt_mul hh.le]
  generalize √h = x at *
  subst e
  field_simp

theorem sqrt_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) (a : ℝ) : √(g * (h * a)) = c * √a := by
  rw [← mul_assoc, Real.sqrt_mul (mul_pos hg hh).le, hc]

theorem cRoe_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) (a b : ℝ) :
    cRoe g (h * a) (h * b) = c * cRoe 1 a b := by
  rw [cRoe, cRoe, ← sqrt_scale hh hg hc]
  congr 1
  ring

theorem min_scale (hc : 0 < c) (x : ℝ) : min (c * x) 0 = c * min x 0 := by
  rw [mul_min_of_nonneg _ _ hc.le, mul_zero]

theorem flux_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (m n : ℝ) :
    p.F g (h * a, h * c * m) (h * b, h * c * n) = h * c * p.F 1 (a, m) (b, n) := by
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  have hk : 0 < cRoe 1 a b := Real.sqrt_pos.2 (by linarith)
  rw [depth_flux, depth_flux, uRoe_scale hh ha hb, cRoe_scale hh hg hc, ← mul_sub, ← mul_add, min_scale hc0,
    min_scale hc0]
  field_simp

theorem speed_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) (a m : ℝ) :
    p.speedAt g (h * a, h * c * m) = c * p.speedAt 1 (a, m) := by
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  rw [speed_eq, speed_eq, sqrt_scale hh hg hc, one_mul, mul_assoc, mul_div_mul_left _ _ hh.ne', mul_div_assoc, abs_mul,
    abs_of_pos hc0]
  ring

theorem pair_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) {a m b n : ℝ} :
    p.Pair g (h * a, h * c * m) (h * b, h * c * n) ↔ p.Pair 1 (a, m) (b, n) := by
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  rw [pair_iff, pair_iff, sqrt_scale hh hg hc, sqrt_scale hh hg hc, one_mul, one_mul, mul_assoc h c n, mul_assoc h c m,
    mul_div_mul_left _ _ hh.ne', mul_div_mul_left _ _ hh.ne', mul_div_assoc, mul_div_assoc, ← mul_sub, ← mul_add,
    mul_left_comm 2 c, mul_lt_mul_iff_right₀ hc0]

end scaling

/-! ## The two faces of a middle cell with depth 1 -/

theorem cRoe_one (r : ℝ) : cRoe 1 1 (r ^ 2) = bRoe r := by rw [cRoe, bRoe, one_mul]

theorem uRoe_one {r : ℝ} (hr : 0 < r) (y d : ℝ) : uRoe 1 y (r ^ 2) (r ^ 2 * (y + d)) = y + r * d / (1 + r) := by
  rw [uRoe, Real.sqrt_one, Real.sqrt_sq hr.le]
  field_simp
  ring

theorem min_neg_zero (z : ℝ) : min (-z) 0 = min z 0 - z := by
  rcases le_total z 0 with h | h
  · rw [min_eq_left h, min_eq_right (by linarith)]
    ring
  · rw [min_eq_right h, min_eq_left (by linarith)]
    ring

/-- The face to the right: the neighbour has depth `r ^ 2` and velocity `y + d`. -/
theorem flux_right {r : ℝ} (hr : 0 < r) (y d : ℝ) :
    p.F 1 (1, y) (r ^ 2, r ^ 2 * (y + d)) = y + loss r (bRoe r) y (r * d / (1 + r)) := by
  have hb := bRoe_pos r
  rw [depth_flux, uRoe_one hr, cRoe_one, loss]
  generalize min (y + r * d / (1 + r) - bRoe r) 0 = A
  generalize min (y + r * d / (1 + r) + bRoe r) 0 = B
  field_simp
  ring

/-- The face to the left: the neighbour has depth `r ^ 2` and velocity `y - d`. -/
theorem flux_left {r : ℝ} (hr : 0 < r) (y d : ℝ) :
    p.F 1 (r ^ 2, r ^ 2 * (y - d)) (1, y) = y - loss r (bRoe r) (-y) (r * d / (1 + r)) := by
  have hb := bRoe_pos r
  have eu : uRoe (r ^ 2) (r ^ 2 * (y - d)) 1 y = -(-y + r * d / (1 + r)) := by
    rw [uRoe, Real.sqrt_one, Real.sqrt_sq hr.le]
    field_simp
    ring
  have ec : cRoe 1 (r ^ 2) 1 = bRoe r := by rw [← cRoe_one, cRoe, cRoe, add_comm (r ^ 2)]
  rw [depth_flux, eu, ec, loss, show -(-y + r * d / (1 + r)) - bRoe r = -(-y + r * d / (1 + r) + bRoe r) by ring,
    show -(-y + r * d / (1 + r)) + bRoe r = -(-y + r * d / (1 + r) - bRoe r) by ring, min_neg_zero, min_neg_zero]
  generalize min (-y + r * d / (1 + r) - bRoe r) 0 = A
  generalize min (-y + r * d / (1 + r) + bRoe r) 0 = B
  field_simp
  ring

/-! ## Any admissible data, scaled -/

theorem scaled_state {h c a : ℝ} (m : ℝ) (hh : 0 < h) (hc : 0 < c) (ha : 0 < a) :
    ∃ r v, 0 < r ∧ a = h * r ^ 2 ∧ m = h * c * (r ^ 2 * v) := by
  have hr : 0 < √(a / h) := Real.sqrt_pos.2 (div_pos ha hh)
  refine ⟨√(a / h), m / (h * c * √(a / h) ^ 2), hr, ?_, ?_⟩
  · rw [Real.sq_sqrt (div_pos ha hh).le]
    field_simp
  · field_simp

/-- The step on admissible data is `h * (1 - lam * c * (loss on the left + loss on the right))`. -/
theorem step_eq_losses {g : ℝ} {U1 U2 U3 : State} (adm : p.Admissible g U1 U2 U3) :
    ∃ h c y r1 x1 r2 x2 : ℝ, 0 < h ∧ 0 < c ∧ 0 < r1 ∧ 0 < r2 ∧ x1 < 2 * r1 ∧ x2 < 2 * r2 ∧
      p.speedAt g U2 = c * (1 + |y|) ∧
      ∀ lam, p.step g lam U1 U2 U3 =
        h * (1 - lam * c * (loss r1 (bRoe r1) (-y) x1 + loss r2 (bRoe r2) y x2)) := by
  obtain ⟨a, m⟩ := U1
  obtain ⟨h, n⟩ := U2
  obtain ⟨b, l⟩ := U3
  obtain ⟨p1, p2, p3, q1, q2⟩ := adm
  obtain ⟨ha, hg⟩ := (positive_iff _ _ _).1 p1
  have hh := ((positive_iff _ _ _).1 p2).1
  have hb := ((positive_iff _ _ _).1 p3).1
  obtain ⟨c, hc⟩ : ∃ c, c = √(g * h) := ⟨_, rfl⟩
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  obtain ⟨r1, v1, h1, rfl, rfl⟩ := scaled_state m hh hc0 ha
  obtain ⟨r2, v2, h2, rfl, rfl⟩ := scaled_state l hh hc0 hb
  obtain ⟨y, rfl⟩ : ∃ y, n = h * c * y := ⟨n / (h * c), by field_simp⟩
  obtain ⟨d1, rfl⟩ : ∃ d, v1 = y - d := ⟨y - v1, by ring⟩
  obtain ⟨d2, rfl⟩ : ∃ d, v2 = y + d := ⟨v2 - y, by ring⟩
  have key : ∀ x, (h, x) = ((h * 1, x) : State) := fun x => by rw [mul_one]
  have r1p : 0 < r1 ^ 2 := by positivity
  have r2p : 0 < r2 ^ 2 := by positivity
  have wet : ∀ {r d : ℝ}, 0 < r → d < 2 * (1 + r) → r * d / (1 + r) < 2 * r := by
    intro r d hr hd
    rw [div_lt_iff₀ (by linarith)]
    linarith [mul_lt_mul_of_pos_left hd hr]
  rw [key, pair_scale hh hg hc, pair_iff, one_mul, one_mul, Real.sqrt_one, Real.sqrt_sq h1.le,
    mul_div_cancel_left₀ _ r1p.ne', div_one] at q1
  rw [key, pair_scale hh hg hc, pair_iff, one_mul, one_mul, Real.sqrt_one, Real.sqrt_sq h2.le,
    mul_div_cancel_left₀ _ r2p.ne', div_one] at q2
  refine ⟨h, c, y, r1, _, r2, _, hh, hc0, h1, h2, wet (d := d1) h1 (by linarith), wet (d := d2) h2 (by linarith),
    ?_, fun lam => ?_⟩
  · rw [key, speed_scale hh hg hc, speed_eq, div_one, one_mul, Real.sqrt_one, add_comm |y|]
  · rw [step_eq, key, flux_scale hh hg hc one_pos r2p, flux_scale hh hg hc r1p one_pos, flux_right h2, flux_left h1]
    ring

/-- **The middle cell.** Up to `1 / sup T` the depth stays positive, and only the speed of the middle cell counts. -/
theorem middle_cell {c : ℝ} (hc0 : 0 < c) (hc : ∀ r, 0 < r → c * T r ≤ 1) {g lam : ℝ} {U1 U2 U3 : State}
    (adm : p.Admissible g U1 U2 U3) (hlam : 0 < lam) (hcfl : lam * p.speedAt g U2 ≤ c) :
    0 < p.step g lam U1 U2 U3 := by
  obtain ⟨h, k, y, r1, x1, r2, x2, hh, hk, h1, h2, hx1, hx2, es, e⟩ := step_eq_losses adm
  rw [e]
  rw [es] at hcfl
  refine mul_pos hh ?_
  have hD : c * (loss r1 (bRoe r1) (-y) x1 + loss r2 (bRoe r2) y x2) < 1 + |y| := by
    rcases le_total 0 y with hy | hy
    · rw [abs_of_nonneg hy]
      exact two_faces hc0 hc hy h1 h2 hx1
    · have := two_faces (x2 := x1) hc0 hc (neg_nonneg.2 hy) h2 h1 hx2
      rw [neg_neg, add_comm (loss r2 _ _ _)] at this
      rwa [abs_of_nonpos hy]
  generalize loss r1 (bRoe r1) (-y) x1 + loss r2 (bRoe r2) y x2 = D at hD ⊢
  have hy1 : 0 < 1 + |y| := by positivity
  have hlk := mul_pos hlam hk
  rcases le_or_gt D 0 with h0 | h0
  · linarith [mul_nonpos_of_nonneg_of_nonpos hlk.le h0]
  · have a1 : lam * k * D * (1 + |y|) ≤ c * D := by
      have := mul_le_mul_of_nonneg_right hcfl h0.le
      linarith
    have : lam * k * D * (1 + |y|) < 1 * (1 + |y|) := by linarith
    linarith [lt_of_mul_lt_mul_right this hy1.le]

#print axioms middle_cell
end OneStep
