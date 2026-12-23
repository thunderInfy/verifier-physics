import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity

/-!
# What the two faces take from the middle cell

Real numbers only: no problem file and no scheme here. This is the state half of "Sharp limits" in
research/milestone-sw/ROE_WET.md. The middle cell has depth 1 and sound speed 1. A face is seen from the middle cell:
`u` is the outward velocity of the middle cell, `r ^ 2` the depth of the neighbour, `w = u + x` the outward Roe
velocity and `b` the Roe sound speed. `MiddleCell.lean` shows that `loss` is what the numerical flux of the file gives.
-/

namespace OneStep

/-- `b(r)`: the Roe sound speed between the depths `1` and `r ^ 2`, for `g = 1`. -/
noncomputable def bRoe (r : ℝ) : ℝ := √((1 + r ^ 2) / 2)

/-- `T(r)`: the loss at one face per unit of the speed of the middle cell, at the end of the worst family of data. -/
noncomputable def T (r : ℝ) : ℝ := (bRoe r * (1 - r ^ 2) + 2 * r * (1 + r)) / (1 + bRoe r + 2 * r)

theorem bRoe_pos (r : ℝ) : 0 < bRoe r := Real.sqrt_pos.2 (by positivity)

theorem bRoe_sq (r : ℝ) : 2 * bRoe r ^ 2 = 1 + r ^ 2 := by
  rw [bRoe, Real.sq_sqrt (by positivity)]
  ring

theorem T_den_pos {r : ℝ} (hr : 0 < r) : 0 < 1 + bRoe r + 2 * r := by linarith [bRoe_pos r]

/-- `c * T(r) ≤ 1` without the division. -/
theorem mul_T_le {c r : ℝ} (hr : 0 < r) :
    c * T r ≤ 1 ↔ c * (bRoe r * (1 - r ^ 2) + 2 * r * (1 + r)) ≤ 1 + bRoe r + 2 * r := by
  rw [T, ← mul_div_assoc, div_le_one (T_den_pos hr)]

theorem bRoe_79_47 : bRoe (79 / 47) = 65 / 47 := by
  rw [bRoe, Real.sqrt_eq_iff_mul_self_eq (by norm_num) (by norm_num)]
  norm_num

/-- One value of `T` above 1. It is all that is needed about the size of `T`. -/
theorem T_79_47 : T (79 / 47) = 12474 / 11045 := by
  rw [T, bRoe_79_47]
  norm_num

theorem lt_one_of_mul_T {c : ℝ} (hc : ∀ r, 0 < r → c * T r ≤ 1) : c < 1 := by
  have := hc (79 / 47) (by norm_num)
  rw [T_79_47] at this
  linarith

/-- The depth that leaves the middle cell through one face, per unit of `lam`. -/
noncomputable def loss (r b u x : ℝ) : ℝ :=
  (1 + r) * (min (u + x - b) 0 * (b * (r - 1) - x) + min (u + x + b) 0 * (x + b * (r - 1))) / (2 * b)

section face
variable {r b u x : ℝ}

/-! ## The three pieces -/

theorem loss_right (hb : 0 < b) (h : b ≤ u + x) : loss r b u x = 0 := by
  rw [loss, min_eq_right (by linarith), min_eq_right (by linarith)]
  simp

theorem loss_mid (h1 : -b ≤ u + x) (h2 : u + x ≤ b) :
    loss r b u x = (1 + r) * ((b - (u + x)) * (x + b * (1 - r))) / (2 * b) := by
  rw [loss, min_eq_left (by linarith), min_eq_right (by linarith)]
  ring

theorem loss_left (hb : 0 < b) (h : u + x ≤ -b) : loss r b u x = (1 + r) * (r * (u + x) - u) := by
  rw [loss, min_eq_left (by linarith), min_eq_left (by linarith)]
  field_simp
  ring

/-! ## Facts about `b` -/

theorem one_add_le (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) : 1 + r ≤ 2 * b := by
  nlinarith [sq_nonneg (r - 1)]

/-- `F(r) = b (2 - r)` is at most `√2`. -/
theorem F_le (hr : 0 < r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) {s : ℝ} (hs : 0 < s) (hs2 : s ^ 2 = 2) :
    b * (2 - r) ≤ s := by
  rcases le_total 2 r with h | h
  · nlinarith
  · refine le_of_sq_le_sq ?_ hs.le
    have e : (b * (2 - r)) ^ 2 = 2 - r * (4 - 5 * r + r ^ 2 * (4 - r)) / 2 := by
      linear_combination ((2 - r) ^ 2 / 2) * hb2
    have h1 : 0 ≤ 4 - 5 * r + r ^ 2 * (4 - r) := by
      nlinarith [sq_nonneg (4 * r - 5), mul_nonneg (sq_nonneg r) (sub_nonneg.2 h)]
    rw [e, hs2]
    linarith [mul_nonneg hr.le h1]

/-- `F(r) ≤ F(1) = 1` for `r ≥ 1`. -/
theorem F_le_one (h1 : 1 ≤ r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) : b * (2 - r) ≤ 1 := by
  rcases le_total 2 r with h | h
  · nlinarith
  · refine le_of_sq_le_sq ?_ one_pos.le
    have e : (b * (2 - r)) ^ 2 = 1 - (r - 1) * (2 + r * (r - 1) * (2 - r)) / 2 := by
      linear_combination ((2 - r) ^ 2 / 2) * hb2
    have h2 : 0 ≤ r * (r - 1) * (2 - r) :=
      mul_nonneg (mul_nonneg (by linarith) (by linarith)) (by linarith)
    rw [e]
    linarith [mul_nonneg (sub_nonneg.2 h1) (by linarith : 0 ≤ 2 + r * (r - 1) * (2 - r))]

/-! ## The quadratic estimate, for both faces -/

/-- The loss is at most a product of two numbers with sum `F - u`, the first of them nonnegative. -/
theorem loss_le_mul (hr : 0 < r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) :
    ∃ v q, 0 ≤ v ∧ v + q = b * (2 - r) - u ∧ (0 < loss r b u x → loss r b u x ≤ v * q) := by
  have hk := one_add_le hb hb2
  have drop : ∀ {A : ℝ}, 0 < (1 + r) * A / (2 * b) → (1 + r) * A / (2 * b) ≤ A := by
    intro A h
    have h' : 0 < A := by
      by_contra hA
      have : (1 + r) * A ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by linarith) (not_lt.1 hA)
      exact absurd h (not_lt.2 (div_nonpos_of_nonpos_of_nonneg this (by linarith)))
    rw [div_le_iff₀ (by linarith)]
    nlinarith
  rcases le_total b (u + x) with h | h
  · refine ⟨0, b * (2 - r) - u, le_rfl, by ring, fun h0 => ?_⟩
    rw [loss_right hb h] at h0
    exact absurd h0 (lt_irrefl _)
  rcases le_total (-b) (u + x) with h' | h'
  · refine ⟨b - (u + x), x + b * (1 - r), by linarith, by ring, fun h0 => ?_⟩
    rw [loss_mid h' h] at h0 ⊢
    exact drop h0
  · refine ⟨2 * b, -b - u + b * (1 - r), by linarith, by ring, fun h0 => ?_⟩
    have e : loss r b u x ≤ (1 + r) * (2 * b * (-b - u + b * (1 - r))) / (2 * b) := by
      rw [loss_left hb h', le_div_iff₀ (by linarith)]
      nlinarith [mul_nonneg (mul_nonneg (mul_nonneg hr.le (by linarith : 0 ≤ 1 + r)) hb.le) (sub_nonneg.2 h')]
    exact e.trans (drop (h0.trans_le e))

theorem loss_le_sq (hr : 0 < r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) {s : ℝ} (hs : 0 < s) (hs2 : s ^ 2 = 2) :
    loss r b u x ≤ (s - u) ^ 2 / 4 := by
  obtain ⟨v, q, hv, hvq, h⟩ := loss_le_mul (u := u) (x := x) hr hb hb2
  rcases le_or_gt (loss r b u x) 0 with h0 | h0
  · linarith [sq_nonneg (s - u)]
  · have h1 := h h0
    have hq : 0 < q := by
      by_contra hq
      linarith [mul_nonpos_of_nonneg_of_nonpos hv (not_lt.1 hq)]
    have h2 : (v + q) ^ 2 ≤ (s - u) ^ 2 :=
      pow_le_pow_left₀ (by linarith) (by linarith [F_le hr hb hb2 hs hs2]) 2
    linarith [sq_nonneg (v - q), (by ring : (v + q) ^ 2 = (v - q) ^ 2 + 4 * (v * q))]

theorem loss_nonpos (hr : 0 < r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) {s : ℝ} (hs : 0 < s) (hs2 : s ^ 2 = 2)
    (hu : s ≤ u) : loss r b u x ≤ 0 := by
  obtain ⟨v, q, hv, hvq, h⟩ := loss_le_mul (u := u) (x := x) hr hb hb2
  by_contra h0
  have h1 := h (not_le.1 h0)
  have hq : q ≤ 0 := by linarith [F_le hr hb hb2 hs hs2]
  linarith [mul_nonpos_of_nonneg_of_nonpos hv hq]

/-! ## The face against the velocity, for a fast middle cell -/

/-- The neighbour is not faster away from the middle cell: no condition on `r` is needed. -/
theorem loss_le_of_nonpos (hr : 0 < r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) {y : ℝ} (hy : 0 ≤ y) (hx : x ≤ 0) :
    loss r b (-y) x ≤ 1 + y := by
  rcases le_total b (-y + x) with h | h
  · rw [loss_right hb h]
    linarith
  rcases le_total (-b) (-y + x) with h' | h'
  · rw [loss_mid h' h, div_le_iff₀ (by linarith)]
    have hv : 0 ≤ b - (-y + x) := by linarith
    have hv' : b - (-y + x) ≤ 2 * b := by linarith
    rcases le_total 1 r with h1 | h1
    · have hq : x + b * (1 - r) ≤ 0 := by linarith [mul_nonneg hb.le (sub_nonneg.2 h1)]
      have := mul_nonpos_of_nonneg_of_nonpos (by linarith : 0 ≤ 1 + r) (mul_nonpos_of_nonneg_of_nonpos hv hq)
      linarith [mul_nonneg (by linarith : 0 ≤ 1 + y) hb.le]
    · have hb1 : b ≤ 1 := by nlinarith
      have hq : 0 ≤ 1 - r := by linarith
      have a1 : (b - (-y + x)) * (x + b * (1 - r)) ≤ 2 * b * (1 * (1 - r)) :=
        (mul_le_mul_of_nonneg_left (by linarith [mul_le_mul_of_nonneg_right hb1 hq]) hv).trans
          (mul_le_mul_of_nonneg_right hv' (by linarith))
      have a2 := mul_le_mul_of_nonneg_left a1 (by linarith : 0 ≤ 1 + r)
      have a3 : (1 + r) * (2 * b * (1 * (1 - r))) = 2 * b - 2 * b * r ^ 2 := by ring
      linarith [mul_nonneg hb.le (sq_nonneg r), mul_nonneg hy hb.le]
  · rw [loss_left hb h']
    have e : (1 + r) * (r * (-y + x) - -y) = y - y * r ^ 2 + (1 + r) * r * x := by ring
    rw [e]
    linarith [mul_nonneg hy (sq_nonneg r), mul_nonpos_of_nonneg_of_nonpos (by positivity : 0 ≤ (1 + r) * r) hx]

/-- The neighbour is faster, by less than the wet limit `x < 2 r`. This is the only place where `c * T(r) ≤ 1` is used
at the given `r`. -/
theorem loss_lt_of_pos {c y : ℝ} (hr : 0 < r) (hb : 0 < b) (hb2 : 2 * b ^ 2 = 1 + r ^ 2) (hc : 0 < c) (hc1 : c < 1)
    (hT : c * (b * (1 - r ^ 2) + 2 * r * (1 + r)) ≤ 1 + b + 2 * r) (hy : 0 ≤ y) (hx : 0 < x) (hx2 : x < 2 * r) :
    c * loss r b (-y) x < 1 + y := by
  -- slope of the outer piece
  have slope : c * (1 - r ^ 2) < 1 := by nlinarith [mul_nonneg hc.le (sq_nonneg r)]
  -- the bound at `w = -b`: linear in `x`, strict at `x = 0`, true at `x = 2 r`
  have key : c * ((1 + r) * (x + b * (1 - r))) < 1 + x + b := by
    have h0 : 0 < 1 + b - c * (b * (1 - r ^ 2)) := by nlinarith
    have h1 : 0 < (2 * r - x) * (1 + b - c * (b * (1 - r ^ 2))) := mul_pos (by linarith) h0
    have h2 := mul_nonneg hx.le (sub_nonneg.2 hT)
    have h3 : 0 < 2 * r * (1 + x + b - c * ((1 + r) * (x + b * (1 - r)))) := by nlinarith
    linarith [pos_of_mul_pos_right h3 (by linarith : 0 ≤ 2 * r)]
  rcases le_total b (-y + x) with h | h
  · rw [loss_right hb h]
    linarith
  rcases le_total (-b) (-y + x) with h' | h'
  · rw [loss_mid h' h]
    rcases le_or_gt (x + b * (1 - r)) 0 with hq | hq
    · have := mul_nonpos_of_nonneg_of_nonpos (by linarith : 0 ≤ 1 + r)
        (mul_nonpos_of_nonneg_of_nonpos (by linarith : 0 ≤ b - (-y + x)) hq)
      have := mul_nonpos_of_nonneg_of_nonpos hc.le (div_nonpos_of_nonpos_of_nonneg this (by linarith : 0 ≤ 2 * b))
      linarith
    · have hxb : 0 ≤ 1 + x - b := by
        rcases le_total 1 r with h1 | h1
        · linarith [F_le_one h1 hb hb2]
        · have : b ≤ 1 := by nlinarith
          linarith
      -- `(b - w) (1 + x + b) ≤ 2 b (1 + x - w)`, and `1 + x - w = 1 + y`
      have cross : (b - (-y + x)) * (1 + x + b) ≤ 2 * b * (1 + y) := by
        linarith [mul_nonneg (by linarith : 0 ≤ b + (-y + x)) hxb]
      have hy1 : 0 < 1 + y := by linarith
      have hd : 0 < 1 + x + b := by linarith
      rw [← mul_div_assoc, div_lt_iff₀ (by linarith)]
      refine lt_of_mul_lt_mul_right ?_ hd.le
      calc c * ((1 + r) * ((b - (-y + x)) * (x + b * (1 - r)))) * (1 + x + b)
          = c * ((1 + r) * (x + b * (1 - r))) * ((b - (-y + x)) * (1 + x + b)) := by ring
        _ ≤ c * ((1 + r) * (x + b * (1 - r))) * (2 * b * (1 + y)) :=
            mul_le_mul_of_nonneg_left cross (by positivity)
        _ < (1 + x + b) * (2 * b * (1 + y)) := mul_lt_mul_of_pos_right key (by positivity)
        _ = (1 + y) * (2 * b) * (1 + x + b) := by ring
  · rw [loss_left hb h']
    have := mul_nonneg (by linarith : 0 ≤ y - x - b) (sub_nonneg.2 slope.le)
    have e : c * ((1 + r) * (r * (-y + x) - -y)) =
        c * ((1 + r) * (x + b * (1 - r))) + (y - x - b) * (c * (1 - r ^ 2)) := by ring
    linarith

end face

/-- **Both faces.** `y` is the speed of the middle cell. The neighbour behind has `r1`, `x1`, the one ahead
`r2`, `x2`. -/
theorem two_faces {c : ℝ} (hc0 : 0 < c) (hc : ∀ r, 0 < r → c * T r ≤ 1) {y r1 x1 r2 x2 : ℝ} (hy : 0 ≤ y)
    (h1 : 0 < r1) (h2 : 0 < r2) (hx1 : x1 < 2 * r1) :
    c * (loss r1 (bRoe r1) (-y) x1 + loss r2 (bRoe r2) y x2) < 1 + y := by
  have hc1 := lt_one_of_mul_T hc
  have hs : 0 < √(2 : ℝ) := Real.sqrt_pos.2 two_pos
  have hs2 : √(2 : ℝ) ^ 2 = 2 := Real.sq_sqrt two_pos.le
  have b1 := bRoe_pos r1
  have b2 := bRoe_pos r2
  have e1 := bRoe_sq r1
  have e2 := bRoe_sq r2
  have down : ∀ {D : ℝ}, D ≤ 1 + y → c * D < 1 + y := fun {D} h =>
    (mul_le_mul_of_nonneg_left h hc0.le).trans_lt (by nlinarith)
  rcases le_total y (√2) with h | h
  · have a1 := loss_le_sq (u := -y) (x := x1) h1 b1 e1 hs hs2
    have a2 := loss_le_sq (u := y) (x := x2) h2 b2 e2 hs hs2
    have hs3 : √(2 : ℝ) ≤ 2 := by nlinarith
    exact down (by nlinarith)
  · have a2 := loss_nonpos (x := x2) h2 b2 e2 hs hs2 h
    rcases le_or_gt x1 0 with hx | hx
    · exact down (by linarith [loss_le_of_nonpos h1 b1 e1 hy hx])
    · have := loss_lt_of_pos h1 b1 e1 hc0 hc1 ((mul_T_le h1).1 (hc r1 h1)) hy hx hx1
      linarith [mul_nonpos_of_nonneg_of_nonpos hc0.le a2]

#print axioms two_faces
end OneStep
