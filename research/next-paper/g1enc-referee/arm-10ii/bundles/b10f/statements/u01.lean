/-! # u01

spec: common/specs/u01.json, claim kind `tvd_under_cfl`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  w 0 ↦ um2
  w 1 ↦ um1
  w 2 ↦ u0
  w 3 ↦ up1
  w 4 ↦ up2
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement (two theorems: the second says that every square-root argument in the first is >= 0 under the same hypotheses). Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def u01_statement : Prop :=
  ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((((1 : ℝ) * (w 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - (((1 : ℝ) * (w 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)))))))))

def u01_statement_2 : Prop :=
  ∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → ∀ w : Fin 5 → ℝ, 0 ≤ ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))

-- 2. Its pieces (each occurs verbatim in part 1).
--   of u01_statement:
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   hypothesis: (0 : ℝ) ≤ ((1 : ℝ) * lam)
--   hypothesis: ((1 : ℝ) * lam) ≤ (1 : ℝ)
--   conclusion: PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((((1 : ℝ) * (w 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - (((1 : ℝ) * (w 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * (((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)))))))))
--   of u01_statement_2:
--   binder: ∀ lam : ℝ,
--   hypothesis: 0 < lam
--   hypothesis: (0 : ℝ) ≤ ((1 : ℝ) * lam)
--   hypothesis: ((1 : ℝ) * lam) ≤ (1 : ℝ)
--   binder: ∀ w : Fin 5 → ℝ,
--   conclusion: 0 ≤ ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) - (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 3) - (w 2)) + ((w 2) - (w 1))) + (Real.sqrt ((((w 3) - (w 2)) - ((w 2) - (w 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) - (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((w 2) - (w 1)) + ((w 1) - (w 0))) + (Real.sqrt ((((w 2) - (w 1)) - ((w 1) - (w 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

u01_statement =
  ∀ lam : ℝ, 0 < lam → 0 ≤ (1 * lam) → (1 * lam) ≤ 1 → PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => (u0 - (lam * (((1 * u0) + (((1 / 2) * (1 - (1 * lam))) * ((((0 + ((((up1 - u0) + (u0 - um1)) - (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - ((((up1 - u0) + (u0 - um1)) - (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + ((((up1 - u0) + (u0 - um1)) + (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - ((((up1 - u0) + (u0 - um1)) + (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2)))) - ((1 * um1) + (((1 / 2) * (1 - (1 * lam))) * ((((0 + ((((u0 - um1) + (um1 - um2)) - (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - ((((u0 - um1) + (um1 - um2)) - (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + ((((u0 - um1) + (um1 - um2)) + (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - ((((u0 - um1) + (um1 - um2)) + (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2))))))))

u01_statement_2 =
  ∀ lam : ℝ, 0 < lam → 0 ≤ (1 * lam) → (1 * lam) ≤ 1 → ∀ w : Fin 5 → ℝ, 0 ≤ (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((up1 - u0) + (u0 - um1)) - (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((up1 - u0) + (u0 - um1)) + (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((u0 - um1) + (um1 - um2)) - (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((u0 - um1) + (um1 - um2)) + (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ))

-/
