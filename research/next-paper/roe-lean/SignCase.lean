import RoeProblem
import Checker
import Mathlib.Topology.Order.LeftRightNhds
import Mathlib.Topology.Algebra.Order.LiminfLimsup

/-!
# One sign case of the lower bound: from the real flux to the polynomial

Section 5 of ROE_BOUND.md splits the bound into an inequality (R) for the right face and an inequality (L) for the left
face. This file is about (L) in normalised coordinates (middle depth 1, gravity 1), when the left cell moves to the left
or stands still and neither wave speed on the face is negative. `leftBound_of_check` says that a tree accepted by the
checker proves (L) for one cell of the certificate. RightCase.lean does the same for a case of (R). No tree is in this file.
-/

namespace OneStep
open Cone Cone.Poly Topology Filter

/-- One shared cell of the certificate: a triangle of values of (velocity `U` of the middle cell, speed bound `T`), given
by three generators `(z, u, T, φ)`. `z = 0` is a direction towards infinity. The last entry is `2^20` times the value
of the splitting function `φ` on the generator. -/
structure Cell where
  v1 : ℤ × ℤ × ℤ × ℤ
  v2 : ℤ × ℤ × ℤ × ℤ
  v3 : ℤ × ℤ × ℤ × ℤ

/-- `(U, T)` lies in the closed cell, and `φ` is the value there of the cell's splitting function. -/
def Cell.Holds (C : Cell) (U T φ : ℝ) : Prop :=
  ∃ l1 l2 l3 : ℝ, 0 ≤ l1 ∧ 0 ≤ l2 ∧ 0 ≤ l3 ∧
    1 = l1 * C.v1.1 + l2 * C.v2.1 + l3 * C.v3.1 ∧
    U = l1 * C.v1.2.1 + l2 * C.v2.2.1 + l3 * C.v3.2.1 ∧
    T = l1 * C.v1.2.2.1 + l2 * C.v2.2.2.1 + l3 * C.v3.2.2.1 ∧
    φ * 1048576 = l1 * C.v1.2.2.2 + l2 * C.v2.2.2.2 + l3 * C.v3.2.2.2

/-- **Inequality (L) in this sign case, for the cell `C`.** The middle cell has depth 1 and velocity `U`, gravity is 1, and
`T` is above the speeds of the middle cell and of the left cell `(h, m)`. The pair is admissible, the left cell does not
move to the right, and the smaller wave speed is not negative. Then `T/C1 - φ + F ≥ 0` with `C1 = 832563/1000000`, where `F` is
the depth flux read from the file. -/
def Cell.LeftBound (C : Cell) : Prop :=
  ∀ h m U T φ : ℝ, C.Holds U T φ → p.Positive 1 (h, m) → p.Pair 1 (h, m) (1, U) →
    p.speedAt 1 (h, m) < T → p.speedAt 1 (1, U) < T → m ≤ 0 → 0 ≤ uRoe h m 1 U - cRoe 1 h 1 →
    0 ≤ T / (832563 / 1000000) - φ + p.F 1 (h, m) (1, U)

/-! ## The polynomials

Coordinates: 0 is `z` (equal to 1), 1 is `U`, 2 is `T`, 3 is `2^20 φ`, 4 is `a = √h`, 5 is `y = -m/h`. The root is
`q = √(2z² + 2a²)`, twice the sound speed on the face. -/

/-- `T/C1 - φ - a² y`, times `832563 * 2^20`, made homogeneous with `z`; then the constraints in the order of the
certificate: `T - 1 - U`, `T - 1 + U`, `T - a + y`, `T - a - y`, the pair condition, and `b (ũ - c)`. -/
noncomputable def sys : System where
  dim := 6
  R f := add (smul 2 (mul (f 0) (f 0))) (smul 2 (mul (f 4) (f 4)))
  target f := (add (mul (add (smul 1048576000000 (f 2)) (smul (-832563) (f 3))) (mul (f 0) (f 0)))
    (smul (-873005580288) (mul (mul (f 4) (f 4)) (f 5))), c 0)
  cons f := [(add (f 2) (smul (-1) (add (f 0) (f 1))), c 0),
    (add (f 2) (add (smul (-1) (f 0)) (f 1)), c 0),
    (add (f 2) (add (smul (-1) (f 4)) (f 5)), c 0),
    (add (f 2) (smul (-1) (add (f 4) (f 5))), c 0),
    (add (smul 2 (add (f 0) (f 4))) (smul (-1) (add (f 1) (f 5))), c 0),
    (add (smul 2 (mul (f 0) (f 1))) (smul (-2) (mul (f 4) (f 5))), smul (-1) (add (f 0) (f 4)))]

def Cell.root (C : Cell) : Gens :=
  [[C.v1.1, C.v1.2.1, C.v1.2.2.1, C.v1.2.2.2, 0, 0], [C.v2.1, C.v2.2.1, C.v2.2.2.1, C.v2.2.2.2, 0, 0],
    [C.v3.1, C.v3.2.1, C.v3.2.2.1, C.v3.2.2.2, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1]]

/-- An accepted tree proves the inequality where all six constraints are strict. -/
theorem strict_of_check {C : Cell} (h : Passes sys C.root) {U T φ a y : ℝ}
    (hC : C.Holds U T φ) (ha : 0 ≤ a) (hy : 0 ≤ y) (c0 : 0 < T - 1 - U) (c1 : 0 < T - 1 + U) (c2 : 0 < T - a + y)
    (c3 : 0 < T - a - y) (c4 : 0 < 2 * (1 + a) - U - y) (c5 : 0 < 2 * U - 2 * a * y - (1 + a) * √(2 + 2 * a ^ 2)) :
    0 ≤ T / (832563 / 1000000) - φ - a ^ 2 * y := by
  obtain ⟨tree, h⟩ := h
  obtain ⟨l1, l2, l3, h1, h2, h3, e0, e1, e2, e3⟩ := hC
  let e : ℕ → ℝ := fun k => match k with
    | 0 => l1 | 1 => l2 | 2 => l3 | 3 => a | 4 => y | _ => 0
  have he : ∀ k, 0 ≤ e k := fun k => by
    rcases k with _ | _ | _ | _ | _ | k <;> simp [e, *]
  have p0 : point C.root e 0 = 1 := by
    rw [e0]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p1 : point C.root e 1 = U := by
    rw [e1]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p2 : point C.root e 2 = T := by
    rw [e2]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p3 : point C.root e 3 = φ * 1048576 := by
    rw [e3]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p4 : point C.root e 4 = a := by simp [point, form, Cell.root, lin, eval, e]
  have p5 : point C.root e 5 = y := by simp [point, form, Cell.root, lin, eval, e]
  have key := check_sound sys
    (Q := fun x => 2 * x 0 ^ 2 + 2 * x 4 ^ 2)
    (T := fun x _ => (1048576000000 * x 2 - 832563 * x 3) * x 0 ^ 2 - 873005580288 * (x 4 ^ 2 * x 5))
    (C := fun x q => 0 < x 2 - x 0 - x 1 ∧ 0 < x 2 - x 0 + x 1 ∧ 0 < x 2 - x 4 + x 5 ∧ 0 < x 2 - x 4 - x 5 ∧
      0 < 2 * (x 0 + x 4) - x 1 - x 5 ∧ 0 < 2 * (x 0 * x 1) - 2 * (x 4 * x 5) - (x 0 + x 4) * q)
    (fun f e => by simp only [sys, eval_add, eval_smul, eval_mul]; push_cast; ring)
    (fun f e q => by simp only [sys, Surd.eval, eval_add, eval_smul, eval_mul, eval_c]; push_cast; ring)
    (fun f e q hc s hs => by
      obtain ⟨d0, d1, d2, d3, d4, d5⟩ := hc
      simp only [sys, List.mem_cons, List.not_mem_nil, or_false] at hs
      rcases hs with rfl | rfl | rfl | rfl | rfl | rfl <;>
        simp only [Surd.eval, eval_add, eval_smul, eval_mul, eval_c] <;> push_cast <;> linarith)
    tree C.root h e he (√(2 + 2 * a ^ 2)) (Real.sqrt_nonneg _)
    (by simp only [p0, p4]; rw [Real.sq_sqrt (by positivity)]; ring)
    (by simp only [p0, p1, p2, p4, p5]; exact ⟨c0, c1, c2, c3, by linarith, by linarith⟩)
  simp only [p0, p2, p3, p4, p5] at key
  linarith

/-- The last constraint may be zero: the smaller wave speed is then zero. A slightly smaller left depth, with everything
else fixed, makes it positive and keeps the others, and the inequality passes to the limit. `U`, `T` and so `φ` do not move,
so nothing about the other face is needed. -/
theorem closed_of_check {C : Cell} (h : Passes sys C.root) {U T φ a y : ℝ}
    (hC : C.Holds U T φ) (ha : 0 < a) (hy : 0 ≤ y) (c0 : 0 < T - 1 - U) (c1 : 0 < T - 1 + U) (c2 : 0 < T - a + y)
    (c3 : 0 < T - a - y) (c4 : 0 < 2 * (1 + a) - U - y) (c5 : 0 ≤ 2 * U - 2 * a * y - (1 + a) * √(2 + 2 * a ^ 2)) :
    0 ≤ T / (832563 / 1000000) - φ - a ^ 2 * y := by
  have lim : Tendsto (fun b : ℝ => T / (832563 / 1000000) - φ - b ^ 2 * y) (𝓝[<] a)
      (𝓝 (T / (832563 / 1000000) - φ - a ^ 2 * y)) :=
    (Continuous.tendsto (by fun_prop) a).mono_left nhdsWithin_le_nhds
  refine ge_of_tendsto lim ?_
  have hlt : max 0 ((U + y - 2) / 2) < a := max_lt ha (by linarith)
  filter_upwards [Ioo_mem_nhdsLT hlt] with b hb
  obtain ⟨hb1, hba⟩ := hb
  have hb0 : 0 < b := lt_of_le_of_lt (le_max_left _ _) hb1
  have hb2 : (U + y - 2) / 2 < b := lt_of_le_of_lt (le_max_right _ _) hb1
  have root : √(2 + 2 * b ^ 2) ≤ √(2 + 2 * a ^ 2) := Real.sqrt_le_sqrt (by nlinarith)
  have pos : 0 < √(2 + 2 * a ^ 2) := by positivity
  have hprod : (1 + b) * √(2 + 2 * b ^ 2) < (1 + a) * √(2 + 2 * a ^ 2) :=
    mul_lt_mul (by linarith) root (by positivity) (by linarith)
  exact strict_of_check h hC hb0.le hy c0 c1 (by linarith) (by linarith) (by linarith)
    (by nlinarith [mul_le_mul_of_nonneg_right hba.le hy])

/-- **The link.** An accepted tree proves (L) for the flux in the file. -/
theorem leftBound_of_check {C : Cell} (h : Passes sys C.root) : C.LeftBound := by
  intro d m U T φ hC hpos hpair hs1 hs2 hm hw
  obtain ⟨hd, -⟩ := (positive_iff _ _ _).1 hpos
  rw [pair_iff] at hpair
  rw [speed_eq] at hs1 hs2
  simp only [one_mul, div_one, Real.sqrt_one] at hpair hs1 hs2
  have hc0 : 0 < cRoe 1 d 1 := Real.sqrt_pos.2 (by linarith)
  have hflux : p.F 1 (d, m) (1, U) = m := by
    rw [depth_flux, min_eq_right hw, min_eq_right (by linarith)]
    simp
  have hc2 : cRoe 1 d 1 ^ 2 = 1 * (d + 1) / 2 := Real.sq_sqrt (by linarith)
  have ha : 0 < √d := Real.sqrt_pos.2 hd
  have ha2 : √d ^ 2 = d := Real.sq_sqrt hd.le
  have hu : uRoe d m 1 U = (m / √d + U) / (√d + 1) := by rw [uRoe, Real.sqrt_one, div_one]
  have hv : m / √d = √d * (m / d) := by
    rw [div_eq_iff ha.ne']
    calc m = d * (m / d) := by field_simp
      _ = √d ^ 2 * (m / d) := by rw [ha2]
      _ = √d * (m / d) * √d := by ring
  have hmd : m = √d ^ 2 * (m / d) := by rw [ha2]; field_simp
  have hv0 : m / d ≤ 0 := div_nonpos_of_nonpos_of_nonneg hm hd.le
  rw [abs_of_nonpos hv0] at hs1
  have hq : √(2 + 2 * √d ^ 2) = 2 * cRoe 1 d 1 := by
    rw [show 2 + 2 * √d ^ 2 = (2 * cRoe 1 d 1) ^ 2 by rw [mul_pow, hc2, ha2]; ring, Real.sqrt_sq (by linarith)]
  have hw' : cRoe 1 d 1 * (√d + 1) ≤ m / √d + U := by
    rw [← le_div_iff₀ (by linarith), ← hu]
    linarith
  rw [hv] at hw'
  rw [hflux]
  have key := closed_of_check h hC ha (y := -(m / d)) (by linarith) (by linarith [le_abs_self U])
    (by linarith [neg_abs_le U]) (by linarith) (by linarith) (by linarith) (by rw [hq]; linarith)
  rw [hmd]
  linarith

end OneStep
