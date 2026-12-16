/-! # d41

spec: common/specs/d41.json, claim kind `tvd_under_cfl`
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
def d41_statement : Prop :=
  ∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.TVD (fun (w : Fin 5 → ℝ) => w 2 - nu * ((w 2 + (1 / 2 : ℝ) * (1 - nu) * (max 0 (max (max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))) (max 0 (min (w 3 - w 2) (2 * (w 2 - w 1))) + min 0 (max (w 3 - w 2) (2 * (w 2 - w 1))))) + min 0 (min (max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))) (max 0 (min (w 3 - w 2) (2 * (w 2 - w 1))) + min 0 (max (w 3 - w 2) (2 * (w 2 - w 1))))))) - (w 1 + (1 / 2 : ℝ) * (1 - nu) * (max 0 (max (max 0 (min (2 * (w 2 - w 1)) (w 1 - w 0)) + min 0 (max (2 * (w 2 - w 1)) (w 1 - w 0))) (max 0 (min (w 2 - w 1) (2 * (w 1 - w 0))) + min 0 (max (w 2 - w 1) (2 * (w 1 - w 0))))) + min 0 (min (max 0 (min (2 * (w 2 - w 1)) (w 1 - w 0)) + min 0 (max (2 * (w 2 - w 1)) (w 1 - w 0))) (max 0 (min (w 2 - w 1) (2 * (w 1 - w 0))) + min 0 (max (w 2 - w 1) (2 * (w 1 - w 0)))))))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ (nu : ℝ),
--   hypothesis: 0 ≤ nu
--   hypothesis: nu ≤ 1
--   conclusion: Scheme.TVD (fun (w : Fin 5 → ℝ) => w 2 - nu * ((w 2 + (1 / 2 : ℝ) * (1 - nu) * (max 0 (max (max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))) (max 0 (min (w 3 - w 2) (2 * (w 2 - w 1))) + min 0 (max (w 3 - w 2) (2 * (w 2 - w 1))))) + min 0 (min (max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))) (max 0 (min (w 3 - w 2) (2 * (w 2 - w 1))) + min 0 (max (w 3 - w 2) (2 * (w 2 - w 1))))))) - (w 1 + (1 / 2 : ℝ) * (1 - nu) * (max 0 (max (max 0 (min (2 * (w 2 - w 1)) (w 1 - w 0)) + min 0 (max (2 * (w 2 - w 1)) (w 1 - w 0))) (max 0 (min (w 2 - w 1) (2 * (w 1 - w 0))) + min 0 (max (w 2 - w 1) (2 * (w 1 - w 0))))) + min 0 (min (max 0 (min (2 * (w 2 - w 1)) (w 1 - w 0)) + min 0 (max (2 * (w 2 - w 1)) (w 1 - w 0))) (max 0 (min (w 2 - w 1) (2 * (w 1 - w 0))) + min 0 (max (w 2 - w 1) (2 * (w 1 - w 0)))))))))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

d41_statement =
  ∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.TVD (fun (w : Fin 5 → ℝ) => w 2 - nu * ((w 2 + (1 / 2 : ℝ) * (1 - nu) * (max 0 (max (max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))) (max 0 (min (w 3 - w 2) (2 * (w 2 - w 1))) + min 0 (max (w 3 - w 2) (2 * (w 2 - w 1))))) + min 0 (min (max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))) (max 0 (min (w 3 - w 2) (2 * (w 2 - w 1))) + min 0 (max (w 3 - w 2) (2 * (w 2 - w 1))))))) - (w 1 + (1 / 2 : ℝ) * (1 - nu) * (max 0 (max (max 0 (min (2 * (w 2 - w 1)) (w 1 - w 0)) + min 0 (max (2 * (w 2 - w 1)) (w 1 - w 0))) (max 0 (min (w 2 - w 1) (2 * (w 1 - w 0))) + min 0 (max (w 2 - w 1) (2 * (w 1 - w 0))))) + min 0 (min (max 0 (min (2 * (w 2 - w 1)) (w 1 - w 0)) + min 0 (max (2 * (w 2 - w 1)) (w 1 - w 0))) (max 0 (min (w 2 - w 1) (2 * (w 1 - w 0))) + min 0 (max (w 2 - w 1) (2 * (w 1 - w 0)))))))))

-/
