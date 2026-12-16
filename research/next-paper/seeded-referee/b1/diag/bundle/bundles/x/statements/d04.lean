/-! # d04

spec: common/specs/d04.json, claim kind `entropy_stable_tadmor`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement. Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def d04_statement : Prop :=
  ¬ (∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ ((((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uR ^ (2 : ℕ)) / (2 : ℝ))) - ((uR ^ (3 : ℕ)) / (3 : ℝ))) - ((((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uL ^ (2 : ℕ)) / (2 : ℝ))) - ((uL ^ (3 : ℕ)) / (3 : ℝ)))) - ((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) - ((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ)))) * ((((uL ^ (2 : ℕ)) + (uR ^ (2 : ℕ))) / (4 : ℝ)) - ((uR - uL) / ((2 : ℝ) * lam))))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   negation of: ¬ (...)
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   binder: ∀ uL uR : ℝ,
--   conclusion: 0 ≤ ((((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uR ^ (2 : ℕ)) / (2 : ℝ))) - ((uR ^ (3 : ℕ)) / (3 : ℝ))) - ((((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) * ((uL ^ (2 : ℕ)) / (2 : ℝ))) - ((uL ^ (3 : ℕ)) / (3 : ℝ)))) - ((((((2 : ℝ) * uR) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ))) - ((((2 : ℝ) * uL) * (2 : ℝ)) / ((2 : ℝ) ^ (2 : ℕ)))) * ((((uL ^ (2 : ℕ)) + (uR ^ (2 : ℕ))) / (4 : ℝ)) - ((uR - uL) / ((2 : ℝ) * lam)))))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

d04_statement =
  ¬ (∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, 0 ≤ (((((((2 * uR) * 2) / (2 ^ (2 : ℕ))) * ((uR ^ (2 : ℕ)) / 2)) - ((uR ^ (3 : ℕ)) / 3)) - (((((2 * uL) * 2) / (2 ^ (2 : ℕ))) * ((uL ^ (2 : ℕ)) / 2)) - ((uL ^ (3 : ℕ)) / 3))) - (((((2 * uR) * 2) / (2 ^ (2 : ℕ))) - (((2 * uL) * 2) / (2 ^ (2 : ℕ)))) * ((((uL ^ (2 : ℕ)) + (uR ^ (2 : ℕ))) / 4) - ((uR - uL) / (2 * lam))))))

-/
