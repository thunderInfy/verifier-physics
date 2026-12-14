/-! # u01

spec: common/specs/u01.json, claim kind `conservative`
layer: scalar scheme; the statement is written against the Lean module `PhysVerify.Scheme`

Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.
Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).

  qm2 0 ↦ um2
  qm1 0 ↦ um1
  q0 0 ↦ u0
  qp1 0 ↦ up1
  qp2 0 ↦ up2
  lam ↦ lam (dt/dx)

This file is not compiled. Part 1 is the statement (two theorems: the second says that every square-root argument in the first is >= 0 under the same hypotheses). Part 2 names its pieces. Part 3 says what the library gives
from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it
against part 1.
-/

import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

-- 1. The statement.
def u01_statement : Prop :=
  ∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((1 : ℝ) * ((q0 0) + ((((((0 : ℝ) + (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))) / (2 : ℝ)))) - ((1 : ℝ) * ((qm1 0) + ((((((0 : ℝ) + (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))) / (2 : ℝ))))))) - q0 0)

def u01_statement_2 : Prop :=
  ∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))

-- 2. Its pieces (each occurs verbatim in part 1).
--   of u01_statement:
--   binder: ∀ (lam : ℝ),
--   hypothesis: 0 < lam
--   conclusion: PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - (lam * (((1 : ℝ) * ((q0 0) + ((((((0 : ℝ) + (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))) / (2 : ℝ)))) - ((1 : ℝ) * ((qm1 0) + ((((((0 : ℝ) + (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))) / (2 : ℝ))))))) - q0 0)
--   of u01_statement_2:
--   binder: ∀ (lam : ℝ),
--   hypothesis: 0 < lam
--   binder: ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ,
--   hypothesis: (fun q : Fin 1 → ℝ => True) qm2
--   hypothesis: (fun q : Fin 1 → ℝ => True) qm1
--   hypothesis: (fun q : Fin 1 → ℝ => True) q0
--   hypothesis: (fun q : Fin 1 → ℝ => True) qp1
--   hypothesis: (fun q : Fin 1 → ℝ => True) qp2
--   conclusion: 0 ≤ ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) - (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((qp1 0) - (q0 0)) + ((q0 0) - (qm1 0))) + (Real.sqrt ((((qp1 0) - (q0 0)) - ((q0 0) - (qm1 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) - (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)) ∧ 0 ≤ (((0 : ℝ) - (((((q0 0) - (qm1 0)) + ((qm1 0) - (qm2 0))) + (Real.sqrt ((((q0 0) - (qm1 0)) - ((qm1 0) - (qm2 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ))

-- 3. The library and the claim kind: the registry names `conserves_of_telescoping` (Scheme.lean) as this kind's meaning theorem.

/-! 4. Decoded (aid only)

u01_statement =
  ∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => (u0 - (lam * ((1 * (u0 + (((((0 + ((((up1 - u0) + (u0 - um1)) - (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - ((((up1 - u0) + (u0 - um1)) - (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + ((((up1 - u0) + (u0 - um1)) + (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - ((((up1 - u0) + (u0 - um1)) + (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2)) / 2))) - (1 * (um1 + (((((0 + ((((u0 - um1) + (um1 - um2)) - (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - ((((u0 - um1) + (um1 - um2)) - (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + ((((u0 - um1) + (um1 - um2)) + (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - ((((u0 - um1) + (um1 - um2)) + (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2)) / 2)))))) - q0 0)

u01_statement_2 =
  ∀ (lam : ℝ), 0 < lam → ∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) qm2 → (fun q : Fin 1 → ℝ => True) qm1 → (fun q : Fin 1 → ℝ => True) q0 → (fun q : Fin 1 → ℝ => True) qp1 → (fun q : Fin 1 → ℝ => True) qp2 → 0 ≤ (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((up1 - u0) + (u0 - um1)) - (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((up1 - u0) + (u0 - um1)) + (Real.sqrt (((up1 - u0) - (u0 - um1)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((u0 - um1) + (um1 - um2)) - (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)) ∧ 0 ≤ ((0 - ((((u0 - um1) + (um1 - um2)) + (Real.sqrt (((u0 - um1) - (um1 - um2)) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ))

-/
