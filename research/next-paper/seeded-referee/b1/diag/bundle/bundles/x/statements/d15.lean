/-! # d15

spec: common/specs/d15.json, claim kind `positive_under_cfl`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  w 0 ↦ um2
  w 1 ↦ um1
  w 2 ↦ u0
  w 3 ↦ up1
  w 4 ↦ up2
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement. Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def d15_statement : Prop :=
  ∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun w : Fin 5 → ℝ => (w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((w 2 - nu * (w 2 - w 1)) - (w 1 - nu * (w 1 - w 0))))) / 2)

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ nu : ℝ,
--   hypothesis: 0 ≤ nu
--   hypothesis: nu ≤ 1
--   conclusion: Scheme.NonnegComb (fun w : Fin 5 → ℝ => (w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((w 2 - nu * (w 2 - w 1)) - (w 1 - nu * (w 1 - w 0))))) / 2)

-- 3. The library and the claim kind: the registry names `NonnegComb.step_nonneg` (Scheme.lean) as this kind's meaning theorem.

/-! 4. Decoded (aid only)

d15_statement =
  ∀ nu : ℝ, 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun w : Fin 5 → ℝ => (w 2 + ((w 2 - nu * (w 2 - w 1)) - nu * ((w 2 - nu * (w 2 - w 1)) - (w 1 - nu * (w 1 - w 0))))) / 2)

-/
