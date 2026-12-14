/-! # u24

spec: common/specs/u24.json, claim kind `positive_under_cfl`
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
def u24_statement : Prop :=
  ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => (((w 2) + (((w 2) - (((1 : ℝ) * lam) * ((w 2) - (w 1)))) - (((1 : ℝ) * lam) * (((w 2) - (((1 : ℝ) * lam) * ((w 2) - (w 1)))) - ((w 1) - (((1 : ℝ) * lam) * ((w 1) - (w 0)))))))) / (2 : ℝ)))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   hypothesis: (0 : ℝ) ≤ ((1 : ℝ) * lam)
--   hypothesis: ((1 : ℝ) * lam) ≤ (1 : ℝ)
--   conclusion: PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => (((w 2) + (((w 2) - (((1 : ℝ) * lam) * ((w 2) - (w 1)))) - (((1 : ℝ) * lam) * (((w 2) - (((1 : ℝ) * lam) * ((w 2) - (w 1)))) - ((w 1) - (((1 : ℝ) * lam) * ((w 1) - (w 0)))))))) / (2 : ℝ)))

-- 3. The library and the claim kind: the registry names `NonnegComb.step_nonneg` (Scheme.lean) as this kind's meaning theorem.

/-! 4. Decoded (aid only)

u24_statement =
  ∀ lam : ℝ, 0 < lam → 0 ≤ (1 * lam) → (1 * lam) ≤ 1 → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((u0 + ((u0 - ((1 * lam) * (u0 - um1))) - ((1 * lam) * ((u0 - ((1 * lam) * (u0 - um1))) - (um1 - ((1 * lam) * (um1 - um2))))))) / 2))

-/
