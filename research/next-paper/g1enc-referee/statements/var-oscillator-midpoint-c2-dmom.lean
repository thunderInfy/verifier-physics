/-! # var-oscillator-midpoint-c2-dmom

spec: specs/variational/oscillator-midpoint.json (byte-identical copy of benchmark/variational/oscillator-midpoint.json), claims[2], claim kind `discrete_momentum_conserved`
layer: variational integrator; the certificate file imports `PhysVerify.Discrete`
accepted by Lean as theorem `cert_2` (status accepted; axioms Classical.choice, Quot.sound, propext)

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x_0 : L
    1 ↦ x_1 : L
    2 ↦ x_2 : L
    3 ↦ h : T
    4 ↦ k : M T^-2
    5 ↦ m : M

This file is not compiled. Part 1 is, byte for byte, the statement Lean accepted. Parts 2 and 3
name its pieces and state the claim the meaning theorem draws from it. Part 4 is a decoding
of the `Expr` terms into infix by the staging script: an aid only, check it against part 1.
-/

import PhysVerify.Discrete
open PhysVerify

-- 1. The accepted certificate statement (verbatim).
def var_oscillator_midpoint_c2_dmom_certificate : Prop :=
  (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.mul (.var 3) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2)))))).isSome = true ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]] (.add (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2))))).isSome = true ∧ NoAccel 1 (.mul (.var 3) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2))))) ∧ NoAccel 1 (.add (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2)))) ∧ ∃ mus : List Expr, mus.length = 1 ∧ DMomentumVerified 1 (.mul (.var 3) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2))))) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3)) (.add (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2)))) mus

-- 2. Its pieces (each occurs verbatim in part 1).
def n : ℕ :=
  1

def Ld : Expr :=
  (.mul (.var 3) (.sub (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2)))))

def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]

def J : Expr :=
  (.add (.mul (.div (.var 5) (.lit (2 : ℚ))) (.powi (.div (.sub (.var 1) (.var 0)) (.var 3)) (2))) (.mul (.div (.var 4) (.lit (2 : ℚ))) (.powi (.div (.add (.var 0) (.var 1)) (.lit (2 : ℚ))) (2))))

-- 3. The claim, as the meaning theorem gives it: dmomentum_meaning (lean/PhysVerify/Discrete.lean).
--    From the certificate: the ∃ mus of conjunct 5 gives hlen and hcert; hacc, hJ := conjuncts 3, 4.
def var_oscillator_midpoint_c2_dmom_claim : Prop :=
  ∀ (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (N : ℕ), (∀ k < N, D (stepEnv n q p k)) →
    (∀ k < N, ∀ i < n, realDEL n i Ld q p k = 0) →
    J.eval (stepEnv n q p N) = J.eval (stepEnv n q p 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

n = 1
Ld =
  ⟦(h * (((m / 2) * ((x_1 - x_0) / h)^2) - ((k / 2) * ((x_0 + x_1) / 2)^2)))⟧
D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦m⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦k⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 1, -2, 0, 0, 0, 0], ![0, 1, 0, 0, 0, 0, 0]]
J =
  ⟦(((m / 2) * ((x_1 - x_0) / h)^2) + ((k / 2) * ((x_0 + x_1) / 2)^2))⟧
-/
