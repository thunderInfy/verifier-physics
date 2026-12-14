/-! # u18

spec: common/specs/u18.json, claim kind `tvd_under_cfl`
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
def u18_statement : Prop :=
  ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ ((433 : ℝ) / 500) → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => ((w 2) - (lam * (((((1 : ℝ) * ((w 2) + (w 3))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 3) - (w 2)))) - ((((1 : ℝ) * ((w 1) + (w 2))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 2) - (w 1))))))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   hypothesis: (0 : ℝ) ≤ ((1 : ℝ) * lam)
--   hypothesis: ((1 : ℝ) * lam) ≤ ((433 : ℝ) / 500)
--   conclusion: PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => ((w 2) - (lam * (((((1 : ℝ) * ((w 2) + (w 3))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 3) - (w 2)))) - ((((1 : ℝ) * ((w 1) + (w 2))) / (2 : ℝ)) - ((((((1 : ℝ) * lam) ^ (2 : ℕ)) + ((1 : ℝ) / (4 : ℝ))) / ((2 : ℝ) * lam)) * ((w 2) - (w 1))))))))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

u18_statement =
  ∀ lam : ℝ, 0 < lam → 0 ≤ (1 * lam) → (1 * lam) ≤ (433/500) → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => (u0 - (lam * ((((1 * (u0 + up1)) / 2) - (((((1 * lam) ^ (2 : ℕ)) + (1 / 4)) / (2 * lam)) * (up1 - u0))) - (((1 * (um1 + u0)) / 2) - (((((1 * lam) ^ (2 : ℕ)) + (1 / 4)) / (2 * lam)) * (u0 - um1)))))))

-/
