import Mathlib.Data.Real.Basic
import Mathlib.Order.Interval.Set.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# MUSCL-Hancock with the Rusanov flux on Burgers: the step limit

The definitions copy section 1 of research/muscl-hancock/RUSANOV_LIMIT.md. `halfSlope`, `rightFace`, `leftFace`, `step` and
`StaysInRange` are the same text as in GodunovLimit.lean; only `flux` differs. They are over any ordered field, so the
same definition is run on rationals (against blind/scheme.py) and reasoned about on reals.

The safe direction follows `flux_A.proof` in research/muscl-hancock/blind/answer.json; "step n" below is its numbered
step n. The failing data are those of section 2 of RUSANOV_LIMIT.md, not of step 14.
Check it with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library,
so it does not move the Lean key. The output is in RusanovLimit.check.txt.
-/

namespace MusclHancockRusanov

section Scheme
variable {K : Type*} [Field K] [LinearOrder K]

/-- Half slope `h` of the cell with value `w`, left neighbour `v`, right neighbour `u`: zero unless the two differences
have the same strict sign; otherwise that sign times half the least of `theta |w - v|`, `theta |u - w|`, `|u - v| / 2`. -/
def halfSlope (theta v w u : K) : K :=
  if 0 < w - v ∧ 0 < u - w then
    min (min (theta * (w - v)) (theta * (u - w))) ((u - v) / 2) / 2
  else if w - v < 0 ∧ u - w < 0 then
    -(min (min (theta * (v - w)) (theta * (w - u))) ((v - u) / 2) / 2)
  else 0

/-- Value at the right face of the cell, after the half step. -/
def rightFace (theta lam v w u : K) : K := w + halfSlope theta v w u * (1 - lam * w)

/-- Value at the left face of the cell, after the half step. -/
def leftFace (theta lam v w u : K) : K := w - halfSlope theta v w u * (1 + lam * w)

/-- Rusanov (local Lax-Friedrichs) flux of `u_t + (u^2/2)_x = 0`; `a` is the value left of the face, `b` the value right
of it. The wave speed is the larger absolute value of these two face values, taken after the half step, not of the cell
values. -/
def flux (a b : K) : K := (a ^ 2 + b ^ 2) / 4 - max |a| |b| * (b - a) / 2

/-- New value of the middle cell `w` of the stencil `a, v, w, u, z`. -/
def step (theta lam a v w u z : K) : K :=
  w - lam * (flux (rightFace theta lam v w u) (leftFace theta lam w u z)
           - flux (rightFace theta lam a v w) (leftFace theta lam v w u))

end Scheme

/-- At this `theta` and `lam`, every stencil with values in `[-1, 1]` keeps the new value between its own least and
greatest value. -/
def StaysInRange (theta lam : ℝ) : Prop :=
  ∀ a v w u z : ℝ, |a| ≤ 1 → |v| ≤ 1 → |w| ≤ 1 → |u| ≤ 1 → |z| ≤ 1 →
    min a (min v (min w (min u z))) ≤ step theta lam a v w u z ∧
    step theta lam a v w u z ≤ max a (max v (max w (max u z)))

/-- The exact step limit. At `theta = 2` it says that no positive step keeps the range. -/
def ExactLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ 2 / theta - 1)

/-! ## Mirror and scaling (steps 2 and 3) -/

theorem halfSlope_mirror (theta v w u : ℝ) : halfSlope theta (-u) (-w) (-v) = halfSlope theta v w u := by
  have e1 : -w - -u = u - w := by ring
  have e2 : -v - -w = w - v := by ring
  have e3 : -v - -u = u - v := by ring
  have e4 : -u - -w = w - u := by ring
  have e5 : -w - -v = v - w := by ring
  have e6 : -u - -v = v - u := by ring
  simp only [halfSlope, e1, e2, e3, e4, e5, e6, and_comm (a := 0 < u - w), and_comm (a := u - w < 0),
    min_comm (theta * (u - w)), min_comm (theta * (w - u))]

theorem flux_mirror (a b : ℝ) : flux (-b) (-a) = flux a b := by
  rw [flux, flux, abs_neg, abs_neg, max_comm]; ring

theorem step_mirror (theta lam a v w u z : ℝ) :
    step theta lam (-z) (-u) (-w) (-v) (-a) = -step theta lam a v w u z := by
  have hr : ∀ p q r : ℝ, rightFace theta lam (-r) (-q) (-p) = -leftFace theta lam p q r := by
    intro p q r; rw [rightFace, leftFace, halfSlope_mirror]; ring
  have hl : ∀ p q r : ℝ, leftFace theta lam (-r) (-q) (-p) = -rightFace theta lam p q r := by
    intro p q r; rw [rightFace, leftFace, halfSlope_mirror]; ring
  rw [step, step, hr, hr, hl, hl, flux_mirror, flux_mirror]; ring

theorem halfSlope_scale {c : ℝ} (hc : 0 < c) (theta v w u : ℝ) :
    halfSlope theta (c * v) (c * w) (c * u) = c * halfSlope theta v w u := by
  have e : ∀ p q : ℝ, c * p - c * q = c * (p - q) := fun p q => by ring
  have e1 : ∀ p : ℝ, theta * (c * p) = c * (theta * p) := fun p => by ring
  have e2 : ∀ p : ℝ, c * p / 2 = c * (p / 2) := fun p => by ring
  have hpos : ∀ p : ℝ, 0 < c * p ↔ 0 < p := fun p => mul_pos_iff_of_pos_left hc
  have hneg : ∀ p : ℝ, c * p < 0 ↔ p < 0 := fun p => by
    rw [← not_le, ← not_le, mul_nonneg_iff_of_pos_left hc]
  simp only [halfSlope, e, e1, e2, hpos, hneg, ← mul_min_of_nonneg _ _ hc.le]
  split_ifs <;> ring

theorem flux_scale {c : ℝ} (hc : 0 < c) (a b : ℝ) : flux (c * a) (c * b) = c ^ 2 * flux a b := by
  rw [flux, flux, abs_mul, abs_mul, abs_of_pos hc, ← mul_max_of_nonneg _ _ hc.le]; ring

/-- Step 2: on the data times `lam` the scheme runs with the step ratio 1. -/
theorem step_scale {lam : ℝ} (hl : 0 < lam) (theta a v w u z : ℝ) :
    step theta 1 (lam * a) (lam * v) (lam * w) (lam * u) (lam * z) = lam * step theta lam a v w u z := by
  have hr : ∀ p q r : ℝ, rightFace theta 1 (lam * p) (lam * q) (lam * r) = lam * rightFace theta lam p q r := by
    intro p q r; rw [rightFace, rightFace, halfSlope_scale hl]; ring
  have hf : ∀ p q r : ℝ, leftFace theta 1 (lam * p) (lam * q) (lam * r) = lam * leftFace theta lam p q r := by
    intro p q r; rw [leftFace, leftFace, halfSlope_scale hl]; ring
  rw [step, step, hr, hr, hf, hf, flux_scale hl, flux_scale hl]; ring

end MusclHancockRusanov
