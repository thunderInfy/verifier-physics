/-! # ker-isotropic-oscillator-verlet-c0-upd

spec: specs/kernels/isotropic-oscillator-verlet.json, claims[0], claim kind `update_conserves`
layer: straight-line kernel; the statement is written against the Lean module `PhysVerify.Kernel`

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x : L
    1 ↦ y : L
    2 ↦ px : L T^-1
    3 ↦ py : L T^-1
    4 ↦ h : T
    5 ↦ w : T^-1
    6 ↦ c : T^-1

This file is not compiled. Part 1 is the certificate statement. Parts 2 and 3 name its pieces and
state the claim as the meaning theorem states it. Part 4 is a decoding of the `Expr` terms into infix
by a script: an aid only, check it against part 1.
-/

import PhysVerify.Kernel
open PhysVerify

-- 1. The certificate statement.
def ker_isotropic_oscillator_verlet_c0_upd_certificate : Prop :=
  (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]] (.add (.powi (.var 2) (2)) (.mul (.mul (.powi (.var 5) (2)) (.sub (.lit (1 : ℚ)) (.div (.mul (.powi (.var 4) (2)) (.powi (.var 5) (2))) (.lit (4 : ℚ))))) (.powi (.var 0) (2))))).isSome = true ∧ ProgDims [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]] ([(6, (.div (.mul (.var 4) (.powi (.var 5) (2))) (.lit (2 : ℚ)))), (2, (.sub (.var 2) (.mul (.var 6) (.var 0)))), (3, (.sub (.var 3) (.mul (.var 6) (.var 1)))), (0, (.add (.var 0) (.mul (.var 4) (.var 2)))), (1, (.add (.var 1) (.mul (.var 4) (.var 3)))), (2, (.sub (.var 2) (.mul (.var 6) (.var 0)))), (3, (.sub (.var 3) (.mul (.var 6) (.var 1))))] : Prog) = true ∧ KernelVerified ([(6, (.div (.mul (.var 4) (.powi (.var 5) (2))) (.lit (2 : ℚ)))), (2, (.sub (.var 2) (.mul (.var 6) (.var 0)))), (3, (.sub (.var 3) (.mul (.var 6) (.var 1)))), (0, (.add (.var 0) (.mul (.var 4) (.var 2)))), (1, (.add (.var 1) (.mul (.var 4) (.var 3)))), (2, (.sub (.var 2) (.mul (.var 6) (.var 0)))), (3, (.sub (.var 3) (.mul (.var 6) (.var 1))))] : Prog) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4)) (.add (.powi (.var 2) (2)) (.mul (.mul (.powi (.var 5) (2)) (.sub (.lit (1 : ℚ)) (.div (.mul (.powi (.var 4) (2)) (.powi (.var 5) (2))) (.lit (4 : ℚ))))) (.powi (.var 0) (2))))

-- 2. Its pieces (each occurs verbatim in part 1).
def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4))

def J : Expr :=
  (.add (.powi (.var 2) (2)) (.mul (.mul (.powi (.var 5) (2)) (.sub (.lit (1 : ℚ)) (.div (.mul (.powi (.var 4) (2)) (.powi (.var 5) (2))) (.lit (4 : ℚ))))) (.powi (.var 0) (2))))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]]

def n : ℕ :=
  4

def P : Prog :=
  ([(6, (.div (.mul (.var 4) (.powi (.var 5) (2))) (.lit (2 : ℚ)))), (2, (.sub (.var 2) (.mul (.var 6) (.var 0)))), (3, (.sub (.var 3) (.mul (.var 6) (.var 1)))), (0, (.add (.var 0) (.mul (.var 4) (.var 2)))), (1, (.add (.var 1) (.mul (.var 4) (.var 3)))), (2, (.sub (.var 2) (.mul (.var 6) (.var 0)))), (3, (.sub (.var 3) (.mul (.var 6) (.var 1))))] : Prog)

-- 3. The claim, as the meaning theorem states it: kernel_conserves_meaning (lean/PhysVerify/Kernel.lean).
--    From the certificate: hcert := the last conjunct (KernelVerified ...).
def ker_isotropic_oscillator_verlet_c0_upd_claim : Prop :=
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = exec P (z k)) →
    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦w⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
J =
  ⟦(px^2 + ((w^2 * (1 - ((h^2 * w^2) / 4))) * x^2))⟧
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]]
n = 4
P =
  ([(6, ⟦((h * w^2) / 2)⟧), (2, ⟦(px - (c * x))⟧), (3, ⟦(py - (c * y))⟧), (0, ⟦(x + (h * px))⟧), (1, ⟦(y + (h * py))⟧), (2, ⟦(px - (c * x))⟧), (3, ⟦(py - (c * y))⟧)] : Prog)
-/
