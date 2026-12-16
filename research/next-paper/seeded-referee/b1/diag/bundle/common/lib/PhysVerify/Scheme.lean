-- lean/PhysVerify/Scheme.lean with every proof replaced by `sorry` and every comment removed (see the brief).

import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Data.Real.Sqrt
import Mathlib.Data.ZMod.Defs

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum.RealSqrt
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import PhysVerify.Harten

namespace PhysVerify.Scheme

open Finset

def stepSum {α : Type*} (g : α → α → α → α → α → ℝ) (n : ℕ) (u : Fin (n + 1) → α) : ℝ :=
  ∑ i, g (u (i - 1 - 1)) (u (i - 1)) (u i) (u (i + 1)) (u (i + 1 + 1))

def Conserves {α : Type*} (D : α → Prop) (g : α → α → α → α → α → ℝ) : Prop :=
  ∀ (n : ℕ) (u : Fin (n + 1) → α), (∀ i, D (u i)) → stepSum g n u = 0

theorem sum_shift {β : Type*} [AddCommMonoid β] (n : ℕ) (f : Fin (n + 1) → β) (k : Fin (n + 1)) :
    ∑ i, f (i + k) = ∑ i, f i := by sorry

theorem conserves_of_telescoping {α : Type*} {D : α → Prop} {g : α → α → α → α → α → ℝ}
    (Φ : α → α → α → α → ℝ)
    (h : ∀ a b c d e, D a → D b → D c → D d → D e → g a b c d e = Φ b c d e - Φ a b c d) :
    Conserves D g := by sorry

def step (H : (Fin 5 → ℝ) → ℝ) {n : ℕ} [NeZero n] (u : Fin n → ℝ) : Fin n → ℝ :=
  fun i => H ![u (i - 1 - 1), u (i - 1), u i, u (i + 1), u (i + 1 + 1)]

def TV {n : ℕ} [NeZero n] (u : Fin n → ℝ) : ℝ := ∑ i, |u (i + 1) - u i|

def TVD (H : (Fin 5 → ℝ) → ℝ) : Prop := ∀ (n : ℕ) [NeZero n] (u : Fin n → ℝ), TV (step H u) ≤ TV u

def LocalMaxPrinciple (H : (Fin 5 → ℝ) → ℝ) : Prop :=
  ∀ (w : Fin 5 → ℝ) (m M : ℝ), (∀ k, m ≤ w k ∧ w k ≤ M) → m ≤ H w ∧ H w ≤ M

def MonotoneVec (H : (Fin 5 → ℝ) → ℝ) : Prop := ∀ w w' : Fin 5 → ℝ, (∀ k, w k ≤ w' k) → H w ≤ H w'

theorem sqrt_sq_cases {t s : ℝ} (e : Real.sqrt (t ^ 2) = s) : (s = t ∧ 0 ≤ t) ∨ (s = -t ∧ t < 0) := by sorry

theorem tvd_of_incremental (H : (Fin 5 → ℝ) → ℝ) (C D : ℝ → ℝ → ℝ → ℝ → ℝ → ℝ)
    (hform : ∀ w : Fin 5 → ℝ, H w = w 2 + C (w 0) (w 1) (w 2) (w 3) (w 4) * (w 3 - w 2)
      - D (w 0) (w 1) (w 2) (w 3) (w 4) * (w 2 - w 1))
    (hC : ∀ a b c d e, 0 ≤ C a b c d e) (hD : ∀ a b c d e, 0 ≤ D a b c d e)
    (hCD : ∀ a b c d e f, C a b c d e + D b c d e f ≤ 1) : TVD H := by sorry

def MonotoneOn3 (C : ℝ → Prop) (H : ℝ → ℝ → ℝ → ℝ) : Prop :=
  ∀ a b c a' b' c', C a → C b → C c → C a' → C b' → C c' → a ≤ a' → b ≤ b' → c ≤ c' →
    H a b c ≤ H a' b' c'

def NonnegComb (H : (Fin 5 → ℝ) → ℝ) : Prop :=
  ∃ c : Fin 5 → ℝ, (∀ k, 0 ≤ c k) ∧ ∀ w, H w = ∑ k, c k * w k

def unitVec (k : Fin 5) : Fin 5 → ℝ := fun j => if j = k then 1 else 0

theorem nonnegComb_of {H : (Fin 5 → ℝ) → ℝ} (c0 c1 c2 c3 c4 : ℝ) (h0 : 0 ≤ c0) (h1 : 0 ≤ c1)
    (h2 : 0 ≤ c2) (h3 : 0 ≤ c3) (h4 : 0 ≤ c4)
    (hH : ∀ w, H w = c0 * w 0 + c1 * w 1 + c2 * w 2 + c3 * w 3 + c4 * w 4) : NonnegComb H := by sorry

theorem NonnegComb.nonneg {H : (Fin 5 → ℝ) → ℝ} (hH : NonnegComb H) {w : Fin 5 → ℝ}
    (hw : ∀ k, 0 ≤ w k) : 0 ≤ H w := by sorry

theorem NonnegComb.step_nonneg {H : (Fin 5 → ℝ) → ℝ} (hH : NonnegComb H) (n : ℕ)
    (u : Fin (n + 1) → ℝ) (hu : ∀ i, 0 ≤ u i) (i : Fin (n + 1)) :
    0 ≤ H ![u (i - 1 - 1), u (i - 1), u i, u (i + 1), u (i + 1 + 1)] := by sorry

theorem NonnegComb.max_principle {H : (Fin 5 → ℝ) → ℝ} (hH : NonnegComb H) (h1 : H (fun _ => 1) = 1) :
    LocalMaxPrinciple H := by sorry

theorem not_nonnegComb {H : (Fin 5 → ℝ) → ℝ} (k : Fin 5) (hk : H (unitVec k) < 0) :
    ¬ NonnegComb H := by sorry

def bernsteinSum (lo hi x : ℝ) (b : List ℝ) : ℝ :=
  ∑ k : Fin b.length, b.get k * ((b.length - 1).choose k : ℝ) * (x - lo) ^ (k : ℕ) *
    (hi - x) ^ (b.length - 1 - k)

theorem bernsteinSum_nonneg {lo hi x : ℝ} {b : List ℝ} (hb : ∀ y ∈ b, 0 ≤ y) (h1 : lo ≤ x)
    (h2 : x ≤ hi) : 0 ≤ bernsteinSum lo hi x b := by sorry

theorem nonneg_of_bernstein {p lo hi x : ℝ} (b : List ℝ) (hlt : lo < hi) (hb : ∀ y ∈ b, 0 ≤ y)
    (h1 : lo ≤ x) (h2 : x ≤ hi) (hid : p * (hi - lo) ^ (b.length - 1) = bernsteinSum lo hi x b) :
    0 ≤ p := by sorry

theorem farkas {k : ℕ} {p : ℝ} (r : ℝ) (μ a : Fin k → ℝ) (hr : 0 ≤ r) (hμ : ∀ j, 0 ≤ μ j)
    (ha : ∀ j, 0 ≤ a j) (hid : p = r + ∑ j, μ j * a j) : 0 ≤ p := by sorry

end PhysVerify.Scheme
