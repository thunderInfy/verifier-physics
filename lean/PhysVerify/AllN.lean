/-!
# The all-n layer: a one-step invariance iterates

A claim that a scheme keeps a property "for all n" is, for a step map `T` that is the same at every
step, the one-step claim plus induction on n. This file proves the induction once, for any step map and
any set (a predicate `S`), and the version for a functional inequality `V (T u) ≤ V u` (total variation),
which iterates by transitivity.

Lean's core library only (no Mathlib import, so it checks in seconds with the bare `lean` binary). Core has
no `Nat.iterate`; `iter` below is written with the same two equations as Mathlib's `Nat.iterate` (written
`T^[n]` there): `iter T 0 u = u` and `iter T (n + 1) u = iter T n (T u)`. That the two are the same
function is not checked here (it needs Mathlib).

The checker uses these through `physverify/all_n.py` (docs/ALL_N_LAYER.md): an all-n verdict cites the
one-step verdict and one of the two theorems below. Nothing here is about a particular scheme.
-/

namespace PhysVerify.AllN

/-- `iter T n u` is `T` applied `n` times to `u`. -/
def iter {α : Type _} (T : α → α) : Nat → α → α
  | 0, u => u
  | n + 1, u => iter T n (T u)

/-- If one step maps `S` into `S`, then `n` steps do, for every `n`. -/
theorem iterate_mem {α : Type _} (T : α → α) (S : α → Prop) (h : ∀ u, S u → S (T u)) :
    ∀ (n : Nat) (u : α), S u → S (iter T n u) := by
  intro n
  induction n with
  | zero => intro u hu; exact hu
  | succ n ih => intro u hu; exact ih (T u) (h u hu)

/-- If one step does not increase `V`, then `n` steps do not: `V (iter T n u) ≤ V u`. The order on the values
is any reflexive, transitive relation `≤`. Proved from `iterate_mem` with `S = {v | V v ≤ V u}`. -/
theorem iterate_le {α β : Type _} [LE β] (T : α → α) (V : α → β)
    (refl : ∀ a : β, a ≤ a) (trans : ∀ a b c : β, a ≤ b → b ≤ c → a ≤ c)
    (h : ∀ u, V (T u) ≤ V u) : ∀ (n : Nat) (u : α), V (iter T n u) ≤ V u := by
  intro n u
  exact iterate_mem T (fun v => V v ≤ V u) (fun v hv => trans _ _ _ (h v) hv) n u (refl (V u))

end PhysVerify.AllN
