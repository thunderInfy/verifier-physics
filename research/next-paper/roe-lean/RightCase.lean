import SignCase
import Mathlib.Tactic.LinearCombination

/-!
# A second sign case: the right face, with one wave speed of each sign

This file is about inequality (R) of ROE_BOUND.md, section 5, in normalised coordinates (middle depth 1, gravity 1), when
the right cell does not move to the right, the smaller wave speed on the face is negative and the larger one positive.
One `min` in the flux is then not zero, and the root stays in the polynomial. `rightBound_of_check` says that a tree
accepted by the checker proves (R) for one cell of the certificate. No tree is in this file.
-/

namespace OneStep
open Cone Cone.Poly

/-- **Inequality (R) in this sign case, for the cell `C`.** The middle cell has depth 1 and velocity `U`, gravity is 1, and
`T` is above the speeds of the middle cell and of the right cell `(h, m)`. The pair is admissible, the right cell does not
move to the right, and the wave speeds have strict signs. Then `φ - F ≥ 0`, where `F` is the depth flux read from the file.
`right_face` in Face.lean removes the word "strict". -/
def Cell.RightBound (C : Cell) : Prop :=
  ∀ h m U T φ : ℝ, C.Holds U T φ → p.Positive 1 (h, m) → p.Pair 1 (1, U) (h, m) →
    p.speedAt 1 (h, m) < T → p.speedAt 1 (1, U) < T → m ≤ 0 →
    uRoe 1 U h m - cRoe 1 1 h < 0 → 0 < uRoe 1 U h m + cRoe 1 1 h →
    0 ≤ φ - p.F 1 (1, U) (h, m)

/-- Coordinates and root as in `sys`. The target is `2^21 (1 + a) q (φ - F)`, made homogeneous with `z`. The
constraints in the order of the certificate: `T - 1 - U`, `T - 1 + U`, `T - a + y`, `T - a - y`, the pair condition,
`-b (ũ - c)` and `b (ũ + c)`. -/
noncomputable def sysR : System where
  dim := 6
  R f := add (smul 2 (mul (f 0) (f 0))) (smul 2 (mul (f 4) (f 4)))
  target f := (smul 1048576 (add
      (mul (add (f 0) (f 4)) (add (mul (mul (f 4) (f 4)) (mul (f 4) (f 4)))
        (smul (-1) (mul (mul (f 0) (f 0)) (mul (f 0) (f 0))))))
      (smul 2 (mul (mul (mul (f 0) (f 4)) (add (f 1) (f 5))) (add (mul (f 4) (f 5)) (smul (-1) (mul (f 0) (f 1))))))),
    mul (add (f 0) (f 4)) (add (mul (mul (f 0) (f 0)) (add (smul 2 (f 3)) (smul (-1048576) (f 1))))
      (smul 1048576 (mul (mul (f 4) (f 4)) (f 5)))))
  cons f := [(add (f 2) (smul (-1) (add (f 0) (f 1))), c 0),
    (add (f 2) (add (smul (-1) (f 0)) (f 1)), c 0),
    (add (f 2) (add (smul (-1) (f 4)) (f 5)), c 0),
    (add (f 2) (smul (-1) (add (f 4) (f 5))), c 0),
    (add (smul 2 (add (f 0) (f 4))) (add (f 1) (f 5)), c 0),
    (add (smul (-2) (mul (f 0) (f 1))) (smul 2 (mul (f 4) (f 5))), add (f 0) (f 4)),
    (add (smul 2 (mul (f 0) (f 1))) (smul (-2) (mul (f 4) (f 5))), add (f 0) (f 4))]

/-- An accepted tree proves the polynomial inequality where all seven constraints are strict. -/
theorem strictR_of_check {C : Cell} (h : Passes sysR C.root) {U T φ a y q : ℝ} (hC : C.Holds U T φ) (ha : 0 ≤ a)
    (hy : 0 ≤ y) (hq : 0 ≤ q) (hq2 : q ^ 2 = 2 + 2 * a ^ 2) (c0 : 0 < T - 1 - U) (c1 : 0 < T - 1 + U)
    (c2 : 0 < T - a + y) (c3 : 0 < T - a - y) (c4 : 0 < 2 * (1 + a) + U + y)
    (c5 : 0 < -(2 * U) + 2 * a * y + (1 + a) * q) (c6 : 0 < 2 * U - 2 * a * y + (1 + a) * q) :
    0 ≤ (1 + a) * (a ^ 4 - 1) + 2 * a * (U + y) * (a * y - U) + (1 + a) * (2 * φ - U + a ^ 2 * y) * q := by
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
  have key := check_sound sysR
    (Q := fun x => 2 * x 0 ^ 2 + 2 * x 4 ^ 2)
    (T := fun x q => 1048576 * ((x 0 + x 4) * (x 4 ^ 4 - x 0 ^ 4) +
        2 * x 0 * x 4 * (x 1 + x 5) * (x 4 * x 5 - x 0 * x 1)) +
      q * ((x 0 + x 4) * (x 0 ^ 2 * (2 * x 3 - 1048576 * x 1) + 1048576 * (x 4 ^ 2 * x 5))))
    (C := fun x q => 0 < x 2 - x 0 - x 1 ∧ 0 < x 2 - x 0 + x 1 ∧ 0 < x 2 - x 4 + x 5 ∧ 0 < x 2 - x 4 - x 5 ∧
      0 < 2 * (x 0 + x 4) + x 1 + x 5 ∧ 0 < -(2 * (x 0 * x 1)) + 2 * (x 4 * x 5) + (x 0 + x 4) * q ∧
      0 < 2 * (x 0 * x 1) - 2 * (x 4 * x 5) + (x 0 + x 4) * q)
    (fun f e => by simp only [sysR, eval_add, eval_smul, eval_mul]; push_cast; ring)
    (fun f e q => by simp only [sysR, Surd.eval, eval_add, eval_smul, eval_mul]; push_cast; ring)
    (fun f e q hc s hs => by
      obtain ⟨d0, d1, d2, d3, d4, d5, d6⟩ := hc
      simp only [sysR, List.mem_cons, List.not_mem_nil, or_false] at hs
      rcases hs with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
        simp only [Surd.eval, eval_add, eval_smul, eval_mul, eval_c] <;> push_cast <;> linarith)
    tree C.root h e he q hq
    (by simp only [p0, p4]; rw [hq2]; ring)
    (by simp only [p0, p1, p2, p4, p5]; exact ⟨c0, c1, c2, c3, by linarith, by linarith, by linarith⟩)
  simp only [p0, p1, p3, p4, p5] at key
  linarith

/-- **The link.** An accepted tree proves (R) for the flux in the file. -/
theorem rightBound_of_check {C : Cell} (h : Passes sysR C.root) : C.RightBound := by
  intro d m U T φ hC hpos hpair hs1 hs2 hm hw hw'
  obtain ⟨hd, -⟩ := (positive_iff _ _ _).1 hpos
  rw [pair_iff] at hpair
  rw [speed_eq] at hs1 hs2
  simp only [one_mul, div_one, Real.sqrt_one] at hpair hs1 hs2
  have hc0 : 0 < cRoe 1 1 d := Real.sqrt_pos.2 (by linarith)
  have hc2 : cRoe 1 1 d ^ 2 = 1 * (1 + d) / 2 := Real.sq_sqrt (by linarith)
  rw [depth_flux, min_eq_left hw.le, min_eq_right hw'.le]
  have ha : 0 < √d := Real.sqrt_pos.2 hd
  have ha2 : √d ^ 2 = d := Real.sq_sqrt hd.le
  have hv0 : m / d ≤ 0 := div_nonpos_of_nonpos_of_nonneg hm hd.le
  rw [abs_of_nonpos hv0] at hs1
  have hmd : m = √d ^ 2 * (m / d) := by rw [ha2]; field_simp
  have hv : m / √d = √d * (m / d) := by
    rw [div_eq_iff ha.ne']
    linarith
  have hu : uRoe 1 U d m * (1 + √d) = U + √d * (m / d) := by
    rw [uRoe, Real.sqrt_one, div_one, hv, div_mul_cancel₀ _ (by linarith)]
  generalize uRoe 1 U d m = s at *
  generalize cRoe 1 1 d = k at *
  generalize m / d = v at *
  generalize √d = a at *
  subst ha2 hmd
  have w1 : 0 < (k - s) * (1 + a) := mul_pos (by linarith) (by linarith)
  have w2 : 0 < (s + k) * (1 + a) := mul_pos hw' (by linarith)
  have key := strictR_of_check h hC ha.le (y := -v) (q := 2 * k) (by linarith) (by linarith)
    (by rw [mul_pow, hc2]; ring) (by linarith [le_abs_self U]) (by linarith [neg_abs_le U]) (by linarith) (by linarith)
    (by linarith) (by linarith) (by linarith)
  have hU : U = s * (1 + a) - a * v := by linarith
  subst hU
  have : 0 ≤ (φ - (s * (1 + a) - a * v)) * (2 * k) -
      (s - k) * (-(a ^ 2 * v - (s * (1 + a) - a * v)) + (s + k) * (a ^ 2 - 1)) := by
    refine nonneg_of_mul_nonneg_right (a := 2 * (1 + a)) ?_ (by linarith)
    refine key.trans_eq ?_
    linear_combination (-2 * (1 + a) * (a ^ 2 - 1)) * hc2
  rw [zero_mul, zero_div, add_zero]
  have e : φ - (s * (1 + a) - a * v + (s - k) *
      (-(a ^ 2 * v - (s * (1 + a) - a * v)) + (s + k) * (a ^ 2 - 1)) / (2 * k)) =
      ((φ - (s * (1 + a) - a * v)) * (2 * k) -
        (s - k) * (-(a ^ 2 * v - (s * (1 + a) - a * v)) + (s + k) * (a ^ 2 - 1))) / (2 * k) := by
    field_simp
    ring
  rw [e]
  positivity

end OneStep
