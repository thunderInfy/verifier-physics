import Hh1Problem
import LongStatement
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

/-!
# What the formulas of the file are

`hh1` is the problem read from the bytes. Its flux is written here once with readable names, and the later modules use
only these forms. `fixedSpeed` is the `q` of a wave; `fixedSpeed_eq` says that it is the `q` that Harten and Hyman
define with the gap `d`.
-/

namespace OneStep

/-- The velocity `m / h`. -/
noncomputable def vel (U : State) : ℝ := U.2 / U.1

/-- Roe's mean velocity. -/
noncomputable def uBar (U V : State) : ℝ := (U.2 / √U.1 + V.2 / √V.1) / (√U.1 + √V.1)

/-- Roe's mean wave speed. -/
noncomputable def cBar (g : ℝ) (U V : State) : ℝ := √(g * (U.1 + V.1) / 2)

/-- What replaces `|l|` for a wave of speed `l`, whose speed is `lL` in the left and `lR` in the right cell. -/
noncomputable def fixedSpeed (l lL lR : ℝ) : ℝ := max (max |l| (l - lL)) (lR - l)

/-- **The fix as it is defined**: with `d = max(0, l - lL, lR - l)`, it is `|l|` if `|l| >= d`, and `d` if not. -/
theorem fixedSpeed_eq (l lL lR : ℝ) : fixedSpeed l lL lR =
    if max (max 0 (l - lL)) (lR - l) ≤ |l| then |l| else max (max 0 (l - lL)) (lR - l) := by
  have e : fixedSpeed l lL lR = max |l| (max (max 0 (l - lL)) (lR - l)) := by
    rw [fixedSpeed, ← max_assoc, ← max_assoc, max_eq_left (abs_nonneg l)]
  rw [e]
  split_ifs with h
  · exact max_eq_left h
  · exact max_eq_right (not_le.1 h).le

/-- The `q` of the first wave. -/
noncomputable def q1 (g : ℝ) (U V : State) : ℝ :=
  fixedSpeed (uBar U V - cBar g U V) (vel U - √(g * U.1)) (vel V - √(g * V.1))

/-- The `q` of the second wave. -/
noncomputable def q2 (g : ℝ) (U V : State) : ℝ :=
  fixedSpeed (uBar U V + cBar g U V) (vel U + √(g * U.1)) (vel V + √(g * V.1))

/-- Roe's strength of the first wave. -/
noncomputable def strength1 (g : ℝ) (U V : State) : ℝ :=
  (-(V.2 - U.2) + (uBar U V + cBar g U V) * (V.1 - U.1)) / (2 * cBar g U V)

/-- Roe's strength of the second wave. -/
noncomputable def strength2 (g : ℝ) (U V : State) : ℝ :=
  (V.2 - U.2 - (uBar U V - cBar g U V) * (V.1 - U.1)) / (2 * cBar g U V)

theorem neg_min_min (a b c d e : ℝ) : -min (min (-a) (b - c)) (d - e) = max (max a (c - b)) (e - d) := by
  rw [← neg_sub c b, ← neg_sub e d, min_neg_neg, min_neg_neg, neg_neg]

/-- The first component of the numerical flux in the file. -/
theorem flux_fst (g : ℝ) (U V : State) : hh1.numericalFlux.1.value (pairEnv g U V) =
    (U.2 + V.2) / 2 - (q1 g U V * strength1 g U V + q2 g U V * strength2 g U V) / 2 := by
  simp only [hh1, Formula.value, pairEnv, Nat.cast_ofNat, neg_min_min]
  rfl

/-- The second component of the numerical flux in the file. -/
theorem flux_snd (g : ℝ) (U V : State) : hh1.numericalFlux.2.value (pairEnv g U V) =
    (U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2 + V.2 ^ 2 / V.1 + g * V.1 ^ 2 / 2) / 2 -
      (q1 g U V * strength1 g U V * (uBar U V - cBar g U V) +
        q2 g U V * strength2 g U V * (uBar U V + cBar g U V)) / 2 := by
  simp only [hh1, Formula.value, pairEnv, Nat.cast_ofNat, neg_min_min]
  rfl

/-- The speed in the file. -/
theorem speed_eq (g : ℝ) (U : State) : hh1.speedAt g U = |vel U| + √(g * U.1) := by
  simp [Problem.speedAt, hh1, Formula.value, cellEnv, vel]

/-- What the file declares positive: the depth and `g`. -/
theorem positive_iff (g : ℝ) (U : State) : hh1.Positive g U ↔ 0 < U.1 ∧ 0 < g := by
  simp [Problem.Positive, hh1, cellEnv]

theorem defined_cell {g : ℝ} {U : State} (hg : 0 < g) (h : 0 < U.1) : hh1.DefinedCell g U := by
  have e : 0 ≤ g * U.1 := by positivity
  simp [Problem.DefinedCell, hh1, Formula.Defined, Formula.value, cellEnv, h.ne', e]

/-- Both components of the flux are defined at a face between positive depths. -/
theorem defined_pair {g : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1) : hh1.DefinedPair g U V := by
  have e0 : 2 * √(g * (U.1 + V.1) / 2) ≠ 0 := by positivity
  have e1 : √U.1 ≠ 0 := by positivity
  have e2 : √V.1 ≠ 0 := by positivity
  have e3 : √U.1 + √V.1 ≠ 0 := by positivity
  have e4 : 0 ≤ g * (U.1 + V.1) / 2 := by positivity
  have e5 : 0 ≤ g * U.1 := by positivity
  have e6 : 0 ≤ g * V.1 := by positivity
  simp only [Problem.DefinedPair, hh1, Formula.Defined, Formula.value, pairEnv, Nat.cast_ofNat,
    List.not_mem_nil, false_implies, implies_true, true_and, and_true]
  simp only [e0, e1, e2, e3, e4, e5, e6, hU.le, hV.le, hU.ne', hV.ne', ne_eq, not_false_eq_true, OfNat.ofNat_ne_zero,
    and_self]

end OneStep
