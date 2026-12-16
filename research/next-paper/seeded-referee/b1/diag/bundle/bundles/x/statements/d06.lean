/-! # d06

spec: common/specs/d06.json, claim kind `monotone_under_cfl`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  um1 ↦ um1
  u0 ↦ u0
  up1 ↦ up1
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement. Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def d06_statement : Prop :=
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((u0 + up1) / (2 : ℝ)) ^ (2 : ℕ))) * (up1 - u0)) / (2 : ℝ))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((um1 + u0) / (2 : ℝ)) ^ (2 : ℕ))) * (u0 - um1)) / (2 : ℝ))))))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   negation of: ¬ (...)
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   conclusion: PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (fun um1 u0 up1 : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((u0 + up1) / (2 : ℝ)) ^ (2 : ℕ))) * (up1 - u0)) / (2 : ℝ))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((um1 + u0) / (2 : ℝ)) ^ (2 : ℕ))) * (u0 - um1)) / (2 : ℝ)))))))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

d06_statement =
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1) * lam * x + 1) ∧ 0 ≤ (lam * x + 1)) (fun um1 u0 up1 : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / 4) - (((Real.sqrt (((u0 + up1) / 2) ^ (2 : ℕ))) * (up1 - u0)) / 2)) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / 4) - (((Real.sqrt (((um1 + u0) / 2) ^ (2 : ℕ))) * (u0 - um1)) / 2)))))))

-/
