/-! # d25

spec: common/specs/d25.json, claim kind `consistent`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  q 0 ↦ the state: u, and each of uL, uR (and uLL, uRR) of a numerical flux, at a constant state
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement. Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def d25_statement : Prop :=
  ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → ((((1 : ℝ) * ((q 0) + (q 0))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((q 0) - (q 0))) / (2 : ℝ))) = ((1 : ℝ) * (q 0))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ (lam : ℝ),
--   hypothesis: 0 < lam
--   binder: ∀ q : Fin 1 → ℝ,
--   hypothesis: (fun q : Fin 1 → ℝ => True) q
--   conclusion: ((((1 : ℝ) * ((q 0) + (q 0))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((q 0) - (q 0))) / (2 : ℝ))) = ((1 : ℝ) * (q 0))

-- 3. The library and the claim kind: the conclusion is an identity between two real expressions; the registry names no meaning theorem.

/-! 4. Decoded (aid only)

d25_statement =
  ∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → (((1 * (u + u)) / 2) - ((((1 ^ (2 : ℕ)) * lam) * (u - u)) / 2)) = (1 * u)

-/
