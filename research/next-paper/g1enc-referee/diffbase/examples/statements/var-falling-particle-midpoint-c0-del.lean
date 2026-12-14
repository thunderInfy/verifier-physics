/-! # var-falling-particle-midpoint-c0-del

spec: specs/variational/falling-particle-midpoint.json, claims[0], claim kind `del_equations`
layer: variational integrator; the statement is written against the Lean module `PhysVerify.Discrete`

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x_0 : L
    1 ↦ x_1 : L
    2 ↦ x_2 : L
    3 ↦ g : L T^-2
    4 ↦ h : T
    5 ↦ m : M

This file is not compiled. Part 1 is the certificate statement. Parts 2 and 3 name its pieces and
state the claim as the meaning theorem states it. Part 4 is a decoding of the `Expr` terms into infix
by a script: an aid only, check it against part 1.
-/

import PhysVerify.Discrete
open PhysVerify

-- 1. The certificate statement.
def var_falling_particle_midpoint_c0_del_certificate : Prop :=
  (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -2, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.mul (.var 4) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.mul (.var 5) (.var 3)) (.add (.var 0) (.var 1))) (.lit (2 : ℚ)))))).isSome = true ∧ NoAccel 1 (.mul (.var 4) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.mul (.var 5) (.var 3)) (.add (.var 0) (.var 1))) (.lit (2 : ℚ))))) ∧ DELVerified 1 (.mul (.var 4) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.mul (.var 5) (.var 3)) (.add (.var 0) (.var 1))) (.lit (2 : ℚ))))) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4)) [(⟨(.mul (.var 5) (.var 2)), (.sub (.sub (.mul (.mul (.lit (2 : ℚ)) (.var 5)) (.var 1)) (.mul (.var 5) (.var 0))) (.mul (.mul (.powi (.var 4) (2)) (.var 5)) (.var 3)))⟩ : Law)]

-- 2. Its pieces (each occurs verbatim in part 1).
def n : ℕ :=
  1

def Ld : Expr :=
  (.mul (.var 4) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.mul (.var 5) (.var 3)) (.add (.var 0) (.var 1))) (.lit (2 : ℚ)))))

def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -2, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]

def cs : List Law :=
  [(⟨(.mul (.var 5) (.var 2)), (.sub (.sub (.mul (.mul (.lit (2 : ℚ)) (.var 5)) (.var 1)) (.mul (.var 5) (.var 0))) (.mul (.mul (.powi (.var 4) (2)) (.var 5)) (.var 3)))⟩ : Law)]

-- 3. The claim, as the meaning theorem states it: del_verified_meaning (lean/PhysVerify/Discrete.lean).
--    From the certificate: hcert := conjunct 3 (DELVerified ...), hacc := conjunct 2 (NoAccel n Ld).
def var_falling_particle_midpoint_c0_del_claim : Prop :=
  ∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ), D (stepEnv n q p k) →
    ((∀ i < n, realDEL n i Ld q p k = 0) ↔ Claims cs (stepEnv n q p k))

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

n = 1
Ld =
  ⟦(h * (((m / 2) * ((x_1 - x_0) / h)^2) - (((m * g) * (x_0 + x_1)) / 2)))⟧
D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦m⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦g⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -2, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]
cs =
  [(⟨⟦(m * x_2)⟧, ⟦((((2 * m) * x_1) - (m * x_0)) - ((h^2 * m) * g))⟧⟩ : Law)]
-/
