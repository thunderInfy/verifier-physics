/-! # u22

spec: common/specs/u22.json, claim kind `conservative`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  qm2 0 ↦ um2
  qm1 0 ↦ um1
  q0 0 ↦ u0
  qp1 0 ↦ up1
  qp2 0 ↦ up2
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement. Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def u22_statement : Prop :=
  ∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((((1 : ℝ) * ((q0 0) + (qp1 0))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((qp1 0) - (q0 0))) / (4 : ℝ))) - ((((1 : ℝ) * ((qm1 0) + (q0 0))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((q0 0) - (qm1 0))) / (4 : ℝ)))))) - q0 0)

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ (lam : ℝ),
--   hypothesis: 0 < lam
--   conclusion: PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((((1 : ℝ) * ((q0 0) + (qp1 0))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((qp1 0) - (q0 0))) / (4 : ℝ))) - ((((1 : ℝ) * ((qm1 0) + (q0 0))) / (2 : ℝ)) - (((((1 : ℝ) ^ (2 : ℕ)) * lam) * ((q0 0) - (qm1 0))) / (4 : ℝ)))))) - q0 0)

-- 3. The library and the claim kind: the registry names `conserves_of_telescoping` (Scheme.lean) as this kind's meaning theorem.

/-! 4. Decoded (aid only)

u22_statement =
  ∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => (u0 - (lam * ((((1 * (u0 + up1)) / 2) - ((((1 ^ (2 : ℕ)) * lam) * (up1 - u0)) / 4)) - (((1 * (um1 + u0)) / 2) - ((((1 ^ (2 : ℕ)) * lam) * (u0 - um1)) / 4))))) - q0 0)

-/
