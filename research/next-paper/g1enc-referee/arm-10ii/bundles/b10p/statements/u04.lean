/-! # u04

spec: common/specs/u04.json, claim kind `consistent`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  q 0 ↦ the state: u, and each of uL, uR (and uLL, uRR) of a numerical flux, at a constant state
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement (two theorems: the second says that every square-root argument in the first is >= 0 under the same hypotheses). Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def u04_statement : Prop :=
  ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((1 : ℝ) * (q 0)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) = ((1 : ℝ) * (q 0))

def u04_statement_2 : Prop :=
  ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))

-- 2. Its pieces (each occurs verbatim in part 1).
--   of u04_statement:
--   binder: ∀ (lam : ℝ),
--   hypothesis: 0 < lam
--   binder: ∀ q : Fin 1 → ℝ,
--   hypothesis: (fun q : Fin 1 → ℝ => True) q
--   conclusion: (((1 : ℝ) * (q 0)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) = ((1 : ℝ) * (q 0))
--   of u04_statement_2:
--   binder: ∀ (lam : ℝ),
--   hypothesis: 0 < lam
--   binder: ∀ q : Fin 1 → ℝ,
--   hypothesis: (fun q : Fin 1 → ℝ => True) q
--   conclusion: 0 ≤ ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) - (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q 0) - (q 0)) + ((q 0) - (q 0))) + (Real.sqrt ((((q 0) - (q 0)) - ((q 0) - (q 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))

-- 3. The library and the claim kind: the conclusion is an identity between two real expressions; the registry names no meaning theorem.

/-! 4. Decoded (aid only)

u04_statement =
  ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((1 * u) + (((1 / 2) * (1 - (1 * lam))) * ((((0 + ((((u - u) + (u - u)) - (Real.sqrt (((u - u) - (u - u)) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - ((((u - u) + (u - u)) - (Real.sqrt (((u - u) - (u - u)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + ((((u - u) + (u - u)) + (Real.sqrt (((u - u) - (u - u)) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - ((((u - u) + (u - u)) + (Real.sqrt (((u - u) - (u - u)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2)))) = (1 * u)

u04_statement_2 =
  ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → 0 ≤ (((u - u) - (u - u)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((u - u) + (u - u)) - (Real.sqrt (((u - u) - (u - u)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((u - u) + (u - u)) + (Real.sqrt (((u - u) - (u - u)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ))

-/
