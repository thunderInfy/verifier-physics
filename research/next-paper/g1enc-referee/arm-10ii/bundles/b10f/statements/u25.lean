/-! # u25

spec: common/specs/u25.json, claim kind `positive_under_cfl`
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
def u25_statement : Prop :=
  ∀ lam : ℝ, 0 < lam → (-1 : ℝ) ≤ (((-1 : ℝ) / 2) * lam) → (((-1 : ℝ) / 2) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((((w 3) + (w 1)) / (2 : ℝ)) - (((((-1 : ℝ) / 2) * lam) * ((w 3) - (w 1))) / (2 : ℝ))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   hypothesis: (-1 : ℝ) ≤ (((-1 : ℝ) / 2) * lam)
--   hypothesis: (((-1 : ℝ) / 2) * lam) ≤ (1 : ℝ)
--   conclusion: PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((((w 3) + (w 1)) / (2 : ℝ)) - (((((-1 : ℝ) / 2) * lam) * ((w 3) - (w 1))) / (2 : ℝ))))

-- 3. The library and the claim kind: the registry names `NonnegComb.step_nonneg` (Scheme.lean) as this kind's meaning theorem.

/-! 4. Decoded (aid only)

u25_statement =
  ∀ lam : ℝ, 0 < lam → (-1) ≤ ((-1/2) * lam) → ((-1/2) * lam) ≤ 1 → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => (((up1 + um1) / 2) - ((((-1/2) * lam) * (up1 - um1)) / 2)))

-/
