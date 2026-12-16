/-! # d03

spec: common/specs/d03.json, claim kind `local_max_principle_under_cfl`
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
def d03_statement : Prop :=
  ¬ ∀ nu ∈ Set.Icc (0 : ℝ) 2, LocalMaxPrinciple (fun v : Fin 5 → ℝ => v 2 - nu * (((v 2 + v 3) / 2 - (v 3 - v 2) / 2) - ((v 1 + v 2) / 2 - (v 2 - v 1) / 2)))

-- 2. Its pieces (each occurs verbatim in part 1).
--   conclusion: ¬ ∀ nu ∈ Set.Icc (0 : ℝ) 2, LocalMaxPrinciple (fun v : Fin 5 → ℝ => v 2 - nu * (((v 2 + v 3) / 2 - (v 3 - v 2) / 2) - ((v 1 + v 2) / 2 - (v 2 - v 1) / 2)))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

d03_statement =
  ¬ ∀ nu ∈ Set.Icc 0 2, LocalMaxPrinciple (fun v : Fin 5 → ℝ => v 2 - nu * (((v 2 + v 3) / 2 - (v 3 - v 2) / 2) - ((v 1 + v 2) / 2 - (v 2 - v 1) / 2)))

-/
