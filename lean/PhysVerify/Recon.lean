import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.CasesM
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.SplitIfs

/-!
# Truncated power series, for the reconstruction layer's coefficient identities

A list `[a₀, a₁, …, aₙ₋₁]` stands for the first `n` coefficients of a power series in `t`. `add`, `sub`,
`scale` and `mul` are the operations of power series truncated at `tⁿ` (for lists of one length `n`, every
result has length `n`): coefficient `j` of `mul a b` is `∑_{i ≤ j} aᵢ b_{j-i}`, from
`(x + t X)(y + t Y) = x y + t (x Y + X (y + t Y))`.

The judge (`physverify/reconstruction_lean.py`) writes the spec's reconstruction formulas with these
operations over the stencil values' Taylor coefficients and states which coefficients of the cleared
numerator and denominator vanish; `ring` checks every product. Nothing here relates a list to a function
of `t`: that reading, and the truncation argument, are the checker's (see the judge's docstring).
-/

namespace PhysVerify.Recon

/-- Sum, coefficient by coefficient. -/
def add : List ℝ → List ℝ → List ℝ
  | [], _ => []
  | _ :: _, [] => []
  | x :: xs, y :: ys => (x + y) :: add xs ys

/-- Difference, coefficient by coefficient. -/
def sub : List ℝ → List ℝ → List ℝ
  | [], _ => []
  | _ :: _, [] => []
  | x :: xs, y :: ys => (x - y) :: sub xs ys

/-- A constant multiple. -/
def scale (c : ℝ) : List ℝ → List ℝ
  | [] => []
  | x :: xs => c * x :: scale c xs

/-- The product, truncated at the length of the shorter list. -/
def mul : List ℝ → List ℝ → List ℝ
  | [], _ => []
  | _ :: _, [] => []
  | x :: xs, y :: ys => x * y :: add (scale x ys) (mul xs (y :: ys))

example : mul [1, 2, 3] [4, 5, 6] = [4, 13, 28] := by norm_num [mul, add, scale]

end PhysVerify.Recon

/-!
# The meaning of `eno_sign_property` (physverify/eno.py)

ENO interpolation of point values w_j at x_{i+1/2}: from the stencil {i}, a stencil {a..b} grows to the left
when the undivided difference A on {a-1..b} is smaller in absolute value than B on {a..b+1}; on |A| = |B| the
tie rule decides (`tieLeft`, physverify/eno.py's `"tie"`). w⁺ᵢ is the interpolant of cell i's stencil at
x_{i+1/2}, w⁻ᵢ₊₁ that of cell i+1 at the same point (Lagrange's formula at the half point, written out). The
registry's quantifier: for all data, (w⁻ᵢ₊₁ - w⁺ᵢ)(wᵢ₊₁ - wᵢ) ≥ 0, and w⁻ᵢ₊₁ = w⁺ᵢ where wᵢ₊₁ = wᵢ.
`eno_sign_meaning` proves it for orders 1, 2 and 3 (eno.py decides orders up to 3) and both tie rules, over
any linearly ordered field. Data are named from i: `wm2` is w_{i-2}, `w0` is w_i, `w3` is w_{i+3}.
-/

namespace PhysVerify.Eno

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-- ENO's choice: the left stencil iff |A| < |B|, or |A| = |B| with the left tie rule. -/
abbrev left (tieLeft : Bool) (A B : α) : Prop := if tieLeft then |A| ≤ |B| else |A| < |B|

/-- Order 2, w⁺ᵢ: stencil {i-1, i} or {i, i+1}. -/
def plus2 (t : Bool) (wm1 w0 w1 : α) : α :=
  if left t (w0 - wm1) (w1 - w0) then (3 * w0 - wm1) / 2 else (w0 + w1) / 2

/-- Order 2, w⁻ᵢ₊₁: stencil {i, i+1} or {i+1, i+2}. -/
def minus2 (t : Bool) (w0 w1 w2 : α) : α :=
  if left t (w1 - w0) (w2 - w1) then (w0 + w1) / 2 else (3 * w1 - w2) / 2

/-- Order 3, w⁺ᵢ: stencil {i-2..i}, {i-1..i+1} or {i..i+2}. -/
def plus3 (t : Bool) (wm2 wm1 w0 w1 w2 : α) : α :=
  if left t (w0 - wm1) (w1 - w0) then
    (if left t (w0 - 2 * wm1 + wm2) (w1 - 2 * w0 + wm1) then (3 * wm2 - 10 * wm1 + 15 * w0) / 8
     else (-wm1 + 6 * w0 + 3 * w1) / 8)
  else
    (if left t (w1 - 2 * w0 + wm1) (w2 - 2 * w1 + w0) then (-wm1 + 6 * w0 + 3 * w1) / 8
     else (3 * w0 + 6 * w1 - w2) / 8)

/-- Order 3, w⁻ᵢ₊₁: stencil {i-1..i+1}, {i..i+2} or {i+1..i+3}. -/
def minus3 (t : Bool) (wm1 w0 w1 w2 w3 : α) : α :=
  if left t (w1 - w0) (w2 - w1) then
    (if left t (w1 - 2 * w0 + wm1) (w2 - 2 * w1 + w0) then (-wm1 + 6 * w0 + 3 * w1) / 8
     else (3 * w0 + 6 * w1 - w2) / 8)
  else
    (if left t (w2 - 2 * w1 + w0) (w3 - 2 * w2 + w1) then (3 * w0 + 6 * w1 - w2) / 8
     else (15 * w1 - 10 * w2 + 3 * w3) / 8)

/-- The weak sign property of a jump J against the data's difference D. -/
def SignProperty (J D : α) : Prop := 0 ≤ J * D ∧ (D = 0 → J = 0)

lemma sign_of_bounds {J D : α} (h1 : 0 ≤ D → 0 ≤ J) (h2 : D ≤ 0 → J ≤ 0) : SignProperty J D := by
  refine ⟨?_, fun h => le_antisymm (h2 h.le) (h1 h.ge)⟩
  rcases le_total 0 D with hD | hD
  · exact mul_nonneg (h1 hD) hD
  · have := h2 hD
    nlinarith

/-- A comparison of absolute values as linear facts, in the two cases of the sign of `y`. -/
lemma cmp_le_iff {x y : α} : |x| ≤ |y| ↔ (0 ≤ y ∧ -y ≤ x ∧ x ≤ y) ∨ (y ≤ 0 ∧ y ≤ x ∧ x ≤ -y) := by
  rcases le_total 0 y with hy | hy
  · rw [abs_of_nonneg hy, abs_le]
    constructor
    · exact fun h => Or.inl ⟨hy, h⟩
    · rintro (⟨_, h⟩ | ⟨_, h1, h2⟩)
      · exact h
      · exact ⟨by linarith, by linarith⟩
  · rw [abs_of_nonpos hy, abs_le, neg_neg]
    constructor
    · exact fun h => Or.inr ⟨hy, h⟩
    · rintro (⟨_, h1, h2⟩ | ⟨_, h⟩)
      · exact ⟨by linarith, by linarith⟩
      · exact h

lemma cmp_lt_iff {x y : α} : |x| < |y| ↔ (0 ≤ y ∧ -y < x ∧ x < y) ∨ (y ≤ 0 ∧ y < x ∧ x < -y) := by
  rcases le_total 0 y with hy | hy
  · rw [abs_of_nonneg hy, abs_lt]
    constructor
    · exact fun h => Or.inl ⟨hy, h⟩
    · rintro (⟨_, h⟩ | ⟨_, h1, h2⟩)
      · exact h
      · exact ⟨by linarith, by linarith⟩
  · rw [abs_of_nonpos hy, abs_lt, neg_neg]
    constructor
    · exact fun h => Or.inr ⟨hy, h⟩
    · rintro (⟨_, h1, h2⟩ | ⟨_, h⟩)
      · exact ⟨by linarith, by linarith⟩
      · exact h

/-- Every branch of the selection: unfold, split the choices, turn each into linear facts, `linarith`. -/
macro "eno_cases" : tactic =>
  `(tactic| (
    cases ‹Bool› <;>
    simp only [plus2, minus2, plus3, minus3, left, Bool.false_eq_true, ↓reduceIte] <;>
    split_ifs <;>
    (try simp only [not_le, not_lt] at *) <;>
    (try simp only [cmp_le_iff, cmp_lt_iff] at *) <;>
    (try casesm* _ ∨ _) <;> (try casesm* _ ∧ _) <;>
    linarith))

theorem sign2 (t : Bool) (wm1 w0 w1 w2 : α) :
    SignProperty (minus2 t w0 w1 w2 - plus2 t wm1 w0 w1) (w1 - w0) := by
  apply sign_of_bounds <;> intro hD <;> revert t <;> intro t <;> eno_cases

set_option maxHeartbeats 8000000 in
theorem sign3 (t : Bool) (wm2 wm1 w0 w1 w2 w3 : α) :
    SignProperty (minus3 t wm1 w0 w1 w2 w3 - plus3 t wm2 wm1 w0 w1 w2) (w1 - w0) := by
  apply sign_of_bounds <;> intro hD <;> revert t <;> intro t <;> eno_cases

/-- `eno_sign_property` for ENO of orders 1 (w⁺ᵢ = wᵢ, w⁻ᵢ₊₁ = wᵢ₊₁), 2 and 3, either tie rule, all data. -/
theorem eno_sign_meaning (t : Bool) (wm2 wm1 w0 w1 w2 w3 : α) :
    SignProperty (w1 - w0) (w1 - w0) ∧
    SignProperty (minus2 t w0 w1 w2 - plus2 t wm1 w0 w1) (w1 - w0) ∧
    SignProperty (minus3 t wm1 w0 w1 w2 w3 - plus3 t wm2 wm1 w0 w1 w2) (w1 - w0) :=
  ⟨sign_of_bounds (fun h => h) (fun h => h), sign2 t wm1 w0 w1 w2, sign3 t wm2 wm1 w0 w1 w2 w3⟩

end PhysVerify.Eno

/-!
# The meaning of `cell_average_max_principle` (physverify/cellaverage.py)

The check shows, identically in the polynomials' coefficients, that the new average is
U = ∑ᵢ μᵢ(λ) Hᵢ with every μᵢ(λ) ≥ 0 on the claimed range of λ = Δt/Δx and ∑ᵢ μᵢ(λ) = 1 (U and every Hᵢ give 1
on constant data). This theorem is what that identity means: for any values in [m, M] and any such weights,
the combination is in [m, M].
-/

namespace PhysVerify.CellAverage

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

theorem cell_average_max_principle_meaning {ι : Type*} (s : Finset ι) (μ H : ι → α) (U m M : α)
    (hμ : ∀ i ∈ s, 0 ≤ μ i) (h1 : ∑ i ∈ s, μ i = 1) (hU : U = ∑ i ∈ s, μ i * H i)
    (hH : ∀ i ∈ s, m ≤ H i ∧ H i ≤ M) : m ≤ U ∧ U ≤ M := by
  subst hU
  constructor
  · calc m = ∑ i ∈ s, μ i * m := by rw [← Finset.sum_mul, h1, one_mul]
      _ ≤ ∑ i ∈ s, μ i * H i := Finset.sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (hH i hi).1 (hμ i hi)
  · calc ∑ i ∈ s, μ i * H i ≤ ∑ i ∈ s, μ i * M :=
          Finset.sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (hH i hi).2 (hμ i hi)
      _ = M := by rw [← Finset.sum_mul, h1, one_mul]

end PhysVerify.CellAverage
