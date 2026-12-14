/-! # var-anharmonic-trapezoid-c0-dmom

spec: specs/variational/anharmonic-trapezoid.json, claims[0], claim kind `discrete_momentum_conserved`
layer: variational integrator; the statement is written against the Lean module `PhysVerify.Discrete`

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x_0 : L
    1 ↦ x_1 : L
    2 ↦ x_2 : L
    3 ↦ a : L
    4 ↦ h : T
    5 ↦ k : M T^-2
    6 ↦ m : M

This file is not compiled. Part 1 is the certificate statement. Parts 2 and 3 name its pieces and
state the claim as the meaning theorem states it. Part 4 is a decoding of the `Expr` terms into infix
by a script: an aid only, check it against part 1.
-/

import PhysVerify.Discrete
open PhysVerify

-- 1. The certificate statement.
def var_anharmonic_trapezoid_c0_dmom_certificate : Prop :=
  (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.mul (.var 4) (.sub (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2)))))).isSome = true ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.add (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2))))).isSome = true ∧ NoAccel 1 (.mul (.var 4) (.sub (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2))))) ∧ NoAccel 1 (.add (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2)))) ∧ ∃ mus : List Expr, mus.length = 1 ∧ DMomentumVerified 1 (.mul (.var 4) (.sub (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2))))) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 6) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4)) (.add (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2)))) mus

-- 2. Its pieces (each occurs verbatim in part 1).
def n : ℕ :=
  1

def Ld : Expr :=
  (.mul (.var 4) (.sub (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2)))))

def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 6) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]

def J : Expr :=
  (.add (.mul (.div (.var 6) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 4)) (2))) (.div (.mul (.div (.var 5) (.lit (8 : ℚ))) (.add (.powi (.var 0) (4)) (.powi (.var 1) (4)))) (.powi (.var 3) (2))))

-- 3. The claim, as the meaning theorem states it: dmomentum_meaning (lean/PhysVerify/Discrete.lean).
--    From the certificate: the ∃ mus of conjunct 5 gives hlen and hcert; hacc, hJ := conjuncts 3, 4.
def var_anharmonic_trapezoid_c0_dmom_claim : Prop :=
  ∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (N : ℕ), (∀ k < N, D (stepEnv n q p k)) →
    (∀ k < N, ∀ i < n, realDEL n i Ld q p k = 0) →
    J.eval (stepEnv n q p N) = J.eval (stepEnv n q p 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

n = 1
Ld =
  ⟦(h * (((m / 2) * ((x_1 - x_0) / h)^2) - (((k / 8) * (x_0^4 + x_1^4)) / a^2)))⟧
D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦m⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦k⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦a⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]
J =
  ⟦(((m / 2) * ((x_1 - x_0) / h)^2) + (((k / 8) * (x_0^4 + x_1^4)) / a^2))⟧
-/
