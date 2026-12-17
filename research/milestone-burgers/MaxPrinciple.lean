import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Order.Interval.Set.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# The maximum principle behind H6, without consistency (H3)

research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row: the CFL condition at the data extends to every
step because a monotone scheme in conservation form keeps its values in [min u0, max u0]. This file states that
step with exactly the hypotheses the convergence report says it needs:

* H2, conservation form: `H a b c = b - lam * (F b c - F a b)` for one function `F` (any `F`; no consistency
  `F u u = f u`, no Lipschitz bound, no sign of `lam`);
* H5, monotone on the box `[m, M]^3` only (the checker certifies monotonicity on the states of its CFL range, not
  for all states).

The flat state is kept for any `F`: `H k k k = k - lam * (F k k - F k k) = k` (`flat`). Consistency is never used.
The grid is the whole line (`ℤ`), as in H11. Checked with `lake env lean` from lean/ (no lakefile entry; this file
is not part of the PhysVerify library, so it does not move the Lean key); the output is in MaxPrinciple.check.txt.
-/

namespace MaxPrincipleH6

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-- The three-point update in conservation form, for one numerical flux `F`. -/
def H (F : α → α → α) (lam a b c : α) : α := b - lam * (F b c - F a b)

/-- One step on the whole line. -/
def step (F : α → α → α) (lam : α) (u : ℤ → α) (i : ℤ) : α := H F lam (u (i - 1)) (u i) (u (i + 1))

/-- H5 restricted to a box: `H` is non-decreasing in each argument on `[m, M]^3`. -/
def MonotoneOn3 (F : α → α → α) (lam m M : α) : Prop :=
  ∀ a b c a' b' c', a ∈ Set.Icc m M → b ∈ Set.Icc m M → c ∈ Set.Icc m M →
    a' ∈ Set.Icc m M → b' ∈ Set.Icc m M → c' ∈ Set.Icc m M →
    a ≤ a' → b ≤ b' → c ≤ c' → H F lam a b c ≤ H F lam a' b' c'

omit [LinearOrder α] [IsStrictOrderedRing α] in
/-- Conservation form keeps a constant state, for every flux `F`: no consistency. -/
theorem flat (F : α → α → α) (lam k : α) : H F lam k k k = k := by
  simp only [H]; ring

omit [IsStrictOrderedRing α] in
/-- **One step keeps `[m, M]`.** Hypotheses: conservation form (the shape of `H`) and monotonicity on the box. -/
theorem H_mem_Icc (F : α → α → α) (lam m M : α) (hmono : MonotoneOn3 F lam m M) {a b c : α}
    (ha : a ∈ Set.Icc m M) (hb : b ∈ Set.Icc m M) (hc : c ∈ Set.Icc m M) :
    H F lam a b c ∈ Set.Icc m M := by
  have hmM : m ≤ M := le_trans ha.1 ha.2
  have hm : m ∈ Set.Icc m M := ⟨le_rfl, hmM⟩
  have hM : M ∈ Set.Icc m M := ⟨hmM, le_rfl⟩
  have lo := hmono m m m a b c hm hm hm ha hb hc ha.1 hb.1 hc.1
  have hi := hmono a b c M M M ha hb hc hM hM hM ha.2 hb.2 hc.2
  rw [flat] at lo hi
  exact ⟨lo, hi⟩

omit [IsStrictOrderedRing α] in
/-- **Every step keeps `[m, M]`** (the induction H6's extension uses): if every initial value lies in `[m, M]` and
the scheme is monotone on `[m, M]^3`, every value after `n` steps lies in `[m, M]`. -/
theorem iterate_mem_Icc (F : α → α → α) (lam m M : α) (hmono : MonotoneOn3 F lam m M) (u : ℤ → α)
    (hu : ∀ i, u i ∈ Set.Icc m M) (n : ℕ) (i : ℤ) : (step F lam)^[n] u i ∈ Set.Icc m M := by
  induction n generalizing u with
  | zero => exact hu i
  | succ n ih =>
    rw [Function.iterate_succ_apply]
    exact ih (step F lam u) (fun j => H_mem_Icc F lam m M hmono (hu (j - 1)) (hu j) (hu (j + 1)))

/-- The theorem applies to an inconsistent flux: with `F a b = 2 * a` (so `F u u = 2 u`, not `u^2/2`, and not `u`
for the advection flux either), `lam = 1/4` the update `b - (2b - 2a)/4` is monotone, and the maximum principle
holds. A sanity instance of the hypotheses, not a claim about any spec row. -/
example (m M : α) (u : ℤ → α) (hu : ∀ i, u i ∈ Set.Icc m M) (n : ℕ) (i : ℤ) :
    (step (fun a _ => 2 * a) (1 / 4 : α))^[n] u i ∈ Set.Icc m M := by
  refine iterate_mem_Icc _ _ m M ?_ u hu n i
  intro a b c a' b' c' _ _ _ _ _ _ h1 h2 _
  simp only [H]
  linarith

end MaxPrincipleH6

#print axioms MaxPrincipleH6.flat
#print axioms MaxPrincipleH6.H_mem_Icc
#print axioms MaxPrincipleH6.iterate_mem_Icc
