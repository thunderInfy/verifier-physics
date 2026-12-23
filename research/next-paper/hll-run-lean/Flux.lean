import HllProblem
import LongStatement
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

/-!
# What the formulas of the file are

`hll` is the problem read from the bytes. Its flux is written here once with readable names, and the later modules use
only these forms. With Einfeldt's speeds `s1`, `s2`, `toRight` is `p = max(s2, 0)` and `toLeft` is `q = -min(s1, 0)`.
-/

namespace OneStep

/-- The velocity `m / h`. -/
noncomputable def vel (U : State) : ℝ := U.2 / U.1

/-- Roe's mean velocity. -/
noncomputable def uBar (U V : State) : ℝ := (U.2 / √U.1 + V.2 / √V.1) / (√U.1 + √V.1)

/-- Roe's mean wave speed. -/
noncomputable def cBar (g : ℝ) (U V : State) : ℝ := √(g * (U.1 + V.1) / 2)

/-- `p = max(s2, 0)` with `s2 = max(ubar + cbar, uR + cR)`. -/
noncomputable def toRight (g : ℝ) (U V : State) : ℝ := max (max (uBar U V + cBar g U V) (vel V + √(g * V.1))) 0

/-- `q = -min(s1, 0)` with `s1 = min(ubar - cbar, uL - cL)`. -/
noncomputable def toLeft (g : ℝ) (U V : State) : ℝ := max (max (cBar g U V - uBar U V) (√(g * U.1) - vel U)) 0

theorem neg_min_neg (a b : ℝ) : -min (min (-a) (-b)) 0 = max (max a b) 0 := by
  rw [min_neg_neg, ← neg_zero, min_neg_neg, neg_neg, neg_zero]

theorem neg_min_sub (a b c d : ℝ) : -min (min (a - b) (c - d)) 0 = max (max (b - a) (d - c)) 0 := by
  rw [← neg_min_neg, neg_sub, neg_sub]

/-- The first component of the numerical flux in the file. -/
theorem flux_fst (g : ℝ) (U V : State) : hll.numericalFlux.1.value (pairEnv g U V) =
    (toRight g U V * U.2 + toLeft g U V * V.2 - toRight g U V * toLeft g U V * (V.1 - U.1)) /
      (toRight g U V + toLeft g U V) := by
  simp only [hll, Formula.value, pairEnv, Nat.cast_ofNat, Nat.cast_zero, neg_min_neg, neg_min_sub]
  rfl

/-- The second component of the numerical flux in the file. -/
theorem flux_snd (g : ℝ) (U V : State) : hll.numericalFlux.2.value (pairEnv g U V) =
    (toRight g U V * (U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2) + toLeft g U V * (V.2 ^ 2 / V.1 + g * V.1 ^ 2 / 2) -
      toRight g U V * toLeft g U V * (V.2 - U.2)) / (toRight g U V + toLeft g U V) := by
  simp only [hll, Formula.value, pairEnv, Nat.cast_ofNat, Nat.cast_zero, neg_min_neg, neg_min_sub]
  rfl

/-- The speed in the file. -/
theorem speed_eq (g : ℝ) (U : State) : hll.speedAt g U = |vel U| + √(g * U.1) := by
  simp [Problem.speedAt, hll, Formula.value, cellEnv, vel]

/-- What the file declares positive: the depth and `g`. -/
theorem positive_iff (g : ℝ) (U : State) : hll.Positive g U ↔ 0 < U.1 ∧ 0 < g := by
  simp [Problem.Positive, hll, cellEnv]

theorem toRight_nonneg (g : ℝ) (U V : State) : 0 ≤ toRight g U V := le_max_right _ _

theorem toLeft_nonneg (g : ℝ) (U V : State) : 0 ≤ toLeft g U V := le_max_right _ _

/-- The divisor of the flux is positive: `p + q >= (ubar + cbar) + (cbar - ubar)`. -/
theorem divisor_pos {g : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1) :
    0 < toRight g U V + toLeft g U V := by
  have hc : 0 < cBar g U V := by unfold cBar; positivity
  have h1 : uBar U V + cBar g U V ≤ toRight g U V := (le_max_left _ _).trans (le_max_left _ _)
  have h2 : cBar g U V - uBar U V ≤ toLeft g U V := (le_max_left _ _).trans (le_max_left _ _)
  linarith

theorem defined_cell {g : ℝ} {U : State} (hg : 0 < g) (h : 0 < U.1) : hll.DefinedCell g U := by
  have e : 0 ≤ g * U.1 := by positivity
  simp [Problem.DefinedCell, hll, Formula.Defined, Formula.value, cellEnv, h.ne', e]

/-- Both components of the flux are defined at a face between positive depths. -/
theorem defined_pair {g : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1) : hll.DefinedPair g U V := by
  have e0 := (divisor_pos hg hU hV).ne'
  have e1 : √U.1 ≠ 0 := by positivity
  have e2 : √V.1 ≠ 0 := by positivity
  have e3 : √U.1 + √V.1 ≠ 0 := by positivity
  have e4 : 0 ≤ g * (U.1 + V.1) / 2 := by positivity
  have e5 : 0 ≤ g * U.1 := by positivity
  have e6 : 0 ≤ g * V.1 := by positivity
  simp only [toRight, toLeft, uBar, cBar, vel] at e0
  simp only [Problem.DefinedPair, hll, Formula.Defined, Formula.value, pairEnv, Nat.cast_ofNat, Nat.cast_zero,
    neg_min_neg, neg_min_sub, List.not_mem_nil, false_implies, implies_true, true_and, and_true]
  simp only [e0, e1, e2, e3, e4, e5, e6, hU.le, hV.le, hU.ne', hV.ne', ne_eq, not_false_eq_true, OfNat.ofNat_ne_zero,
    and_self]

end OneStep
