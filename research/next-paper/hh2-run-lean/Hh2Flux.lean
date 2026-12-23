import Flux
import Hh2Problem

/-!
# The flux of the scheme, by cases, and the formulas of the file

`fix2` is the `q` of Harten and Hyman's second fix, defined by cases as they define it. `schemeFlux` is Roe's flux with
this `q`. The language of the problem file has no `if`; the file writes `q` as `(l^2/D + D)/2` with
`D = max |l| d` (`fixedSpeed` of ../hh1-run-lean, the `q` of the first fix). Three facts are kept apart:

* `bytes_eq_scheme`: where `D` is not 0 for both waves, the formulas are defined and give `schemeFlux`;
* `bytes_eq_scheme_zero_div_zero`: they also agree where `D = 0`, but only because Lean sets `0/0 = 0`;
* `defined_pair_iff`: the formulas are undefined exactly where a wave has `l = 0` and `d = 0`.
-/

namespace OneStep

/-- Harten and Hyman's gap `d = max(0, l - lL, lR - l)`. -/
noncomputable def gap (l lL lR : ℝ) : ℝ := max (max 0 (l - lL)) (lR - l)

/-- **The second fix**, by cases: `|l|` if `|l| >= d`, and `(l^2/d + d)/2` if `|l| < d`. Then `d > 0`, so nothing is
divided by 0. For `l = d = 0` the first case gives 0. -/
noncomputable def fix2 (l lL lR : ℝ) : ℝ :=
  if gap l lL lR ≤ |l| then |l| else (l ^ 2 / gap l lL lR + gap l lL lR) / 2

/-- The `q` of the first wave in the scheme. -/
noncomputable def schemeQ1 (g : ℝ) (U V : State) : ℝ :=
  fix2 (uBar U V - cBar g U V) (vel U - √(g * U.1)) (vel V - √(g * V.1))

/-- The `q` of the second wave in the scheme. -/
noncomputable def schemeQ2 (g : ℝ) (U V : State) : ℝ :=
  fix2 (uBar U V + cBar g U V) (vel U + √(g * U.1)) (vel V + √(g * V.1))

/-- **The flux of the scheme**: Roe's flux with the second fix of Harten and Hyman, both components. -/
noncomputable def schemeFlux (g : ℝ) (U V : State) : State :=
  ((U.2 + V.2) / 2 - (schemeQ1 g U V * strength1 g U V + schemeQ2 g U V * strength2 g U V) / 2,
   (U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2 + V.2 ^ 2 / V.1 + g * V.1 ^ 2 / 2) / 2 -
      (schemeQ1 g U V * strength1 g U V * (uBar U V - cBar g U V) +
        schemeQ2 g U V * strength2 g U V * (uBar U V + cBar g U V)) / 2)

theorem gap_nonneg (l lL lR : ℝ) : 0 ≤ gap l lL lR := (le_max_left _ _).trans (le_max_left _ _)

theorem fixedSpeed_gap (l lL lR : ℝ) : fixedSpeed l lL lR = max |l| (gap l lL lR) := by
  rw [fixedSpeed, gap, ← max_assoc, ← max_assoc, max_eq_left (abs_nonneg l)]

theorem fixedSpeed_eq_zero (l lL lR : ℝ) : fixedSpeed l lL lR = 0 ↔ l = 0 ∧ gap l lL lR = 0 := by
  rw [fixedSpeed_gap]
  constructor
  · intro h
    exact ⟨abs_nonpos_iff.1 (h ▸ le_max_left _ _), le_antisymm (h ▸ le_max_right _ _) (gap_nonneg _ _ _)⟩
  · rintro ⟨h, h'⟩
    rw [h', h, abs_zero, max_self]

/-- **The one-line form of the second fix** is the second fix, where its divisor `D` is not 0. -/
theorem fix2_eq {l lL lR : ℝ} (h : fixedSpeed l lL lR ≠ 0) :
    (l ^ 2 / fixedSpeed l lL lR + fixedSpeed l lL lR) / 2 = fix2 l lL lR := by
  rw [fixedSpeed_gap] at *
  unfold fix2
  split_ifs with k
  · rw [max_eq_left k] at *
    rw [← sq_abs l]
    field_simp
    ring
  · rw [max_eq_right (not_le.1 k).le]

/-- The one-line form where its divisor `D` is 0. **This uses Lean's convention `0/0 = 0`** and nothing else does. -/
theorem fix2_eq_zero_div_zero {l lL lR : ℝ} (h : fixedSpeed l lL lR = 0) :
    (l ^ 2 / fixedSpeed l lL lR + fixedSpeed l lL lR) / 2 = fix2 l lL lR := by
  obtain ⟨h1, h2⟩ := (fixedSpeed_eq_zero _ _ _).1 h
  rw [h, div_zero, fix2, if_pos (by rw [h2]; exact abs_nonneg l), h1, abs_zero]
  norm_num

/-- The first component of the numerical flux in the file, as written. -/
theorem bytes_fst (g : ℝ) (U V : State) : hh2.numericalFlux.1.value (pairEnv g U V) =
    (U.2 + V.2) / 2 - (((uBar U V - cBar g U V) ^ 2 / q1 g U V + q1 g U V) / 2 * strength1 g U V +
      ((uBar U V + cBar g U V) ^ 2 / q2 g U V + q2 g U V) / 2 * strength2 g U V) / 2 := by
  simp only [hh2, Formula.value, pairEnv, Nat.cast_ofNat, neg_min_min]
  rfl

/-- The second component of the numerical flux in the file, as written. -/
theorem bytes_snd (g : ℝ) (U V : State) : hh2.numericalFlux.2.value (pairEnv g U V) =
    (U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2 + V.2 ^ 2 / V.1 + g * V.1 ^ 2 / 2) / 2 -
      (((uBar U V - cBar g U V) ^ 2 / q1 g U V + q1 g U V) / 2 * strength1 g U V * (uBar U V - cBar g U V) +
        ((uBar U V + cBar g U V) ^ 2 / q2 g U V + q2 g U V) / 2 * strength2 g U V * (uBar U V + cBar g U V)) / 2 := by
  simp only [hh2, Formula.value, pairEnv, Nat.cast_ofNat, neg_min_min]
  rfl

/-- The speed in the file. -/
theorem hh2_speed_eq (g : ℝ) (U : State) : hh2.speedAt g U = |vel U| + √(g * U.1) := by
  simp [Problem.speedAt, hh2, Formula.value, cellEnv, vel]

/-- What the file declares positive: the depth and `g`. -/
theorem hh2_positive_iff (g : ℝ) (U : State) : hh2.Positive g U ↔ 0 < U.1 ∧ 0 < g := by
  simp [Problem.Positive, hh2, cellEnv]

theorem hh2_defined_cell {g : ℝ} {U : State} (hg : 0 < g) (h : 0 < U.1) : hh2.DefinedCell g U := by
  have e : 0 ≤ g * U.1 := by positivity
  simp [Problem.DefinedCell, hh2, Formula.Defined, Formula.value, cellEnv, h.ne', e]

/-- Both components are defined where the two divisors `D` are not 0, and only there. -/
theorem defined_pair_divisors {g : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1) :
    hh2.DefinedPair g U V ↔ q1 g U V ≠ 0 ∧ q2 g U V ≠ 0 := by
  have e0 : 2 * √(g * (U.1 + V.1) / 2) ≠ 0 := by positivity
  have e1 : √U.1 ≠ 0 := by positivity
  have e2 : √V.1 ≠ 0 := by positivity
  have e3 : √U.1 + √V.1 ≠ 0 := by positivity
  have e4 : 0 ≤ g * (U.1 + V.1) / 2 := by positivity
  have e5 : 0 ≤ g * U.1 := by positivity
  have e6 : 0 ≤ g * V.1 := by positivity
  simp only [Problem.DefinedPair, hh2, Formula.Defined, Formula.value, pairEnv, Nat.cast_ofNat, neg_min_min,
    List.not_mem_nil, false_implies, implies_true, true_and, and_true]
  simp only [e0, e1, e2, e3, e4, e5, e6, hU.le, hV.le, hU.ne', hV.ne', ne_eq, not_false_eq_true, OfNat.ofNat_ne_zero,
    and_self, true_and, and_true]
  rfl

/-- **Where the formulas of the file are undefined** (C): at a face with positive depths they are defined if and only if
no wave there has both `l = 0` and `d = 0`. At such a face the formula as written divides 0 by 0. -/
theorem defined_pair_iff {g : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1) :
    hh2.DefinedPair g U V ↔
      ¬(uBar U V - cBar g U V = 0 ∧
        gap (uBar U V - cBar g U V) (vel U - √(g * U.1)) (vel V - √(g * V.1)) = 0) ∧
      ¬(uBar U V + cBar g U V = 0 ∧
        gap (uBar U V + cBar g U V) (vel U + √(g * U.1)) (vel V + √(g * V.1)) = 0) := by
  rw [defined_pair_divisors hg hU hV, q1, q2, Ne, Ne, fixedSpeed_eq_zero, fixedSpeed_eq_zero]

/-- The exception of `defined_pair_iff` occurs: two equal cells with `g = h = u = 1`. -/
theorem undefined_face : ¬hh2.DefinedPair 1 (1, 1) (1, 1) := by
  rw [defined_pair_iff one_pos one_pos one_pos]
  norm_num [uBar, cBar, vel, gap]

/-- **The formulas of the file are the scheme** (B1) at a face with positive depths where `D` is not 0 for both waves:
they are defined there and give the flux of the scheme. No convention about division by 0 is used. -/
theorem bytes_eq_scheme {g : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (h1 : q1 g U V ≠ 0) (h2 : q2 g U V ≠ 0) : hh2.DefinedPair g U V ∧
      (hh2.numericalFlux.1.value (pairEnv g U V), hh2.numericalFlux.2.value (pairEnv g U V)) = schemeFlux g U V := by
  refine ⟨(defined_pair_divisors hg hU hV).2 ⟨h1, h2⟩, ?_⟩
  rw [bytes_fst, bytes_snd, q1, q2, fix2_eq h1, fix2_eq h2]
  rfl

/-- **The values also agree where `D = 0`** (B2). There the formula of the file divides 0 by 0 and is not defined; its
value in Lean is a number **only because Lean sets `0/0 = 0`**, and with that convention it is the flux of the scheme. -/
theorem bytes_eq_scheme_zero_div_zero {g : ℝ} {U V : State} (h : q1 g U V = 0 ∨ q2 g U V = 0) :
    (hh2.numericalFlux.1.value (pairEnv g U V), hh2.numericalFlux.2.value (pairEnv g U V)) = schemeFlux g U V := by
  have e : ∀ l lL lR : ℝ, (l ^ 2 / fixedSpeed l lL lR + fixedSpeed l lL lR) / 2 = fix2 l lL lR := fun l lL lR => by
    by_cases k : fixedSpeed l lL lR = 0
    · exact fix2_eq_zero_div_zero k
    · exact fix2_eq k
  have e12 : ((uBar U V - cBar g U V) ^ 2 / q1 g U V + q1 g U V) / 2 = schemeQ1 g U V ∧
      ((uBar U V + cBar g U V) ^ 2 / q2 g U V + q2 g U V) / 2 = schemeQ2 g U V := by
    rcases h with h | h
    · exact ⟨fix2_eq_zero_div_zero h, e _ _ _⟩
    · exact ⟨e _ _ _, fix2_eq_zero_div_zero h⟩
  rw [bytes_fst, bytes_snd, e12.1, e12.2]
  rfl

end OneStep
