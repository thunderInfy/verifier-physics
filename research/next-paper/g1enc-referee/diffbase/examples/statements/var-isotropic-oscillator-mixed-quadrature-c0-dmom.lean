/-! # var-isotropic-oscillator-mixed-quadrature-c0-dmom

spec: specs/variational/isotropic-oscillator-mixed-quadrature.json, claims[0], claim kind `discrete_momentum_conserved`
layer: variational integrator; the statement is written against the Lean module `PhysVerify.Discrete`

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x_0 : L
    1 ↦ y_0 : L
    2 ↦ x_1 : L
    3 ↦ y_1 : L
    4 ↦ x_2 : L
    5 ↦ y_2 : L
    6 ↦ h : T
    7 ↦ k : M T^-2
    8 ↦ m : M

This file is not compiled. Part 1 is the certificate statement. Parts 2 and 3 name its pieces and
state the claim as the meaning theorem states it. Part 4 is a decoding of the `Expr` terms into infix
by a script: an aid only, check it against part 1.
-/

import PhysVerify.Discrete
open PhysVerify

-- 1. The certificate statement.
def var_isotropic_oscillator_mixed_quadrature_c0_dmom_certificate : Prop :=
  (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.mul (.var 6) (.sub (.mul (.div (.var 8) (.lit (2 : ℚ))) (.add (.powi (.div (.sub (.var 2) (.var 0)) (.var 6)) (2)) (.powi (.div (.sub (.var 3) (.var 1)) (.var 6)) (2)))) (.mul (.div (.var 7) (.lit (3 : ℚ))) (.add (.powi (.var 0) (2)) (.mul (.var 1) (.var 3))))))).isSome = true ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.div (.mul (.var 8) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 2) (.var 1)))) (.var 6))).isSome = true ∧ NoAccel 2 (.mul (.var 6) (.sub (.mul (.div (.var 8) (.lit (2 : ℚ))) (.add (.powi (.div (.sub (.var 2) (.var 0)) (.var 6)) (2)) (.powi (.div (.sub (.var 3) (.var 1)) (.var 6)) (2)))) (.mul (.div (.var 7) (.lit (3 : ℚ))) (.add (.powi (.var 0) (2)) (.mul (.var 1) (.var 3)))))) ∧ NoAccel 2 (.div (.mul (.var 8) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 2) (.var 1)))) (.var 6)) ∧ ∃ mus : List Expr, mus.length = 2 ∧ DMomentumVerified 2 (.mul (.var 6) (.sub (.mul (.div (.var 8) (.lit (2 : ℚ))) (.add (.powi (.div (.sub (.var 2) (.var 0)) (.var 6)) (2)) (.powi (.div (.sub (.var 3) (.var 1)) (.var 6)) (2)))) (.mul (.div (.var 7) (.lit (3 : ℚ))) (.add (.powi (.var 0) (2)) (.mul (.var 1) (.var 3)))))) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 8) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 7) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 6)) (.div (.mul (.var 8) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 2) (.var 1)))) (.var 6)) mus

-- 2. Its pieces (each occurs verbatim in part 1).
def n : ℕ :=
  2

def Ld : Expr :=
  (.mul (.var 6) (.sub (.mul (.div (.var 8) (.lit (2 : ℚ))) (.add (.powi (.div (.sub (.var 2) (.var 0)) (.var 6)) (2)) (.powi (.div (.sub (.var 3) (.var 1)) (.var 6)) (2)))) (.mul (.div (.var 7) (.lit (3 : ℚ))) (.add (.powi (.var 0) (2)) (.mul (.var 1) (.var 3))))))

def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 8) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 7) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 6))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]

def J : Expr :=
  (.div (.mul (.var 8) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 2) (.var 1)))) (.var 6))

-- 3. The claim, as the meaning theorem states it: dmomentum_meaning (lean/PhysVerify/Discrete.lean).
--    From the certificate: the ∃ mus of conjunct 5 gives hlen and hcert; hacc, hJ := conjuncts 3, 4.
def var_isotropic_oscillator_mixed_quadrature_c0_dmom_claim : Prop :=
  ∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (N : ℕ), (∀ k < N, D (stepEnv n q p k)) →
    (∀ k < N, ∀ i < n, realDEL n i Ld q p k = 0) →
    J.eval (stepEnv n q p N) = J.eval (stepEnv n q p 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

n = 2
Ld =
  ⟦(h * (((m / 2) * (((x_1 - x_0) / h)^2 + ((y_1 - y_0) / h)^2)) - ((k / 3) * (x_0^2 + (y_0 * y_1)))))⟧
D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦m⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦k⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]
J =
  ⟦((m * ((x_0 * y_1) - (x_1 * y_0))) / h)⟧
-/
