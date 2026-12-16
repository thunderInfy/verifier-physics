/-! # d17

spec: common/specs/d17.json, claim kind `conservative`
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
def d17_statement : Prop :=
  ∀ lam > (0 : ℝ), Conserves (fun q : Fin 1 → ℝ => True) (fun a b c d e : Fin 1 → ℝ => -(lam * ((101 / 100 * (c 0 ^ 2 + d 0 ^ 2) / 4 - (d 0 - c 0) / (2 * lam)) - (101 / 100 * (b 0 ^ 2 + c 0 ^ 2) / 4 - (c 0 - b 0) / (2 * lam)))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ lam > (0 : ℝ),
--   conclusion: Conserves (fun q : Fin 1 → ℝ => True) (fun a b c d e : Fin 1 → ℝ => -(lam * ((101 / 100 * (c 0 ^ 2 + d 0 ^ 2) / 4 - (d 0 - c 0) / (2 * lam)) - (101 / 100 * (b 0 ^ 2 + c 0 ^ 2) / 4 - (c 0 - b 0) / (2 * lam)))))

-- 3. The library and the claim kind: the registry names `conserves_of_telescoping` (Scheme.lean) as this kind's meaning theorem.

/-! 4. Decoded (aid only)

d17_statement =
  ∀ lam > 0, Conserves (fun q : Fin 1 → ℝ => True) (fun a b c d e : Fin 1 → ℝ => -(lam * ((101 / 100 * (c 0 ^ 2 + d 0 ^ 2) / 4 - (d 0 - c 0) / (2 * lam)) - (101 / 100 * (b 0 ^ 2 + c 0 ^ 2) / 4 - (c 0 - b 0) / (2 * lam)))))

-/
