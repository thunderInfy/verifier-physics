/-! # d37

spec: common/specs/d37.json, claim kind `tvd_under_cfl`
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
def d37_statement : Prop :=
  ∀ nu : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * nu) → ((1 : ℝ) * nu) ≤ (1 : ℝ) → PhysVerify.Scheme.TVD (fun v : Fin 5 → ℝ => ((v 2) - (nu * ((((1 : ℝ) * (v 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * nu))) * (((((0 : ℝ) + (((((v 3) - (v 2)) + ((v 2) - (v 1))) - (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((v 3) - (v 2)) + ((v 2) - (v 1))) - (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((v 3) - (v 2)) + ((v 2) - (v 1))) + (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((v 3) - (v 2)) + ((v 2) - (v 1))) + (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - (((1 : ℝ) * (v 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * nu))) * (((((0 : ℝ) + (((((v 2) - (v 1)) + ((v 1) - (v 0))) - (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((v 2) - (v 1)) + ((v 1) - (v 0))) - (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((v 2) - (v 1)) + ((v 1) - (v 0))) + (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((v 2) - (v 1)) + ((v 1) - (v 0))) + (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)))))))))

-- 2. Its pieces (each occurs verbatim in part 1).
--   binder: ∀ nu : ℝ,
--   hypothesis: (0 : ℝ) ≤ ((1 : ℝ) * nu)
--   hypothesis: ((1 : ℝ) * nu) ≤ (1 : ℝ)
--   conclusion: PhysVerify.Scheme.TVD (fun v : Fin 5 → ℝ => ((v 2) - (nu * ((((1 : ℝ) * (v 2)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * nu))) * (((((0 : ℝ) + (((((v 3) - (v 2)) + ((v 2) - (v 1))) - (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((v 3) - (v 2)) + ((v 2) - (v 1))) - (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((v 3) - (v 2)) + ((v 2) - (v 1))) + (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((v 3) - (v 2)) + ((v 2) - (v 1))) + (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ))))) - (((1 : ℝ) * (v 1)) + ((((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * nu))) * (((((0 : ℝ) + (((((v 2) - (v 1)) + ((v 1) - (v 0))) - (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) + (Real.sqrt (((0 : ℝ) - (((((v 2) - (v 1)) + ((v 1) - (v 0))) - (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)) + ((((0 : ℝ) + (((((v 2) - (v 1)) + ((v 1) - (v 0))) + (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) - (Real.sqrt (((0 : ℝ) - (((((v 2) - (v 1)) + ((v 1) - (v 0))) + (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / (2 : ℝ))) ^ (2 : ℕ)))) / (2 : ℝ)))))))))

-- 3. The library and the claim kind: the registry names no meaning theorem for this kind: the conclusion's predicate is read by its definition in Scheme.lean.

/-! 4. Decoded (aid only)

d37_statement =
  ∀ nu : ℝ, 0 ≤ (1 * nu) → (1 * nu) ≤ 1 → PhysVerify.Scheme.TVD (fun v : Fin 5 → ℝ => ((v 2) - (nu * (((1 * (v 2)) + (((1 / 2) * (1 - (1 * nu))) * ((((0 + (((((v 3) - (v 2)) + ((v 2) - (v 1))) - (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - (((((v 3) - (v 2)) + ((v 2) - (v 1))) - (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + (((((v 3) - (v 2)) + ((v 2) - (v 1))) + (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - (((((v 3) - (v 2)) + ((v 2) - (v 1))) + (Real.sqrt ((((v 3) - (v 2)) - ((v 2) - (v 1))) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2)))) - ((1 * (v 1)) + (((1 / 2) * (1 - (1 * nu))) * ((((0 + (((((v 2) - (v 1)) + ((v 1) - (v 0))) - (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / 2)) + (Real.sqrt ((0 - (((((v 2) - (v 1)) + ((v 1) - (v 0))) - (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2) + (((0 + (((((v 2) - (v 1)) + ((v 1) - (v 0))) + (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / 2)) - (Real.sqrt ((0 - (((((v 2) - (v 1)) + ((v 1) - (v 0))) + (Real.sqrt ((((v 2) - (v 1)) - ((v 1) - (v 0))) ^ (2 : ℕ)))) / 2)) ^ (2 : ℕ)))) / 2))))))))

-/
