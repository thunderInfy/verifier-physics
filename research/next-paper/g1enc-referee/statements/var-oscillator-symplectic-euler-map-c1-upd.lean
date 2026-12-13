/-! # var-oscillator-symplectic-euler-map-c1-upd

spec: specs/variational/oscillator-symplectic-euler-map.json (byte-identical copy of benchmark/variational/oscillator-symplectic-euler-map.json), claims[1], claim kind `update_conserves`
layer: explicit update map; the certificate file imports `PhysVerify.UpdateOrder`
accepted by Lean as theorem `cert_1` (status accepted; axioms Classical.choice, Quot.sound, propext)

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ q : L
    1 ↦ p : L T^-1
    2 ↦ h : T
    3 ↦ w : T^-1

This file is not compiled. Part 1 is, byte for byte, the statement Lean accepted. Parts 2 and 3
name its pieces and state the claim the meaning theorem draws from it. Part 4 is a decoding
of the `Expr` terms into infix by the staging script: an aid only, check it against part 1.
-/

import PhysVerify.UpdateOrder
open PhysVerify

-- 1. The accepted certificate statement (verbatim).
def var_oscillator_symplectic_euler_map_c1_upd_certificate : Prop :=
  List.length ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr) = 2 ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]] (.div (.sub (.add (.powi (.var 1) (2)) (.mul (.powi (.var 3) (2)) (.powi (.var 0) (2)))) (.mul (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 1)) (.var 0))) (.lit (2 : ℚ)))).isSome = true ∧ UpdDims [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]] ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr) 0 = true ∧ UpdateVerified ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 2)) (.div (.sub (.add (.powi (.var 1) (2)) (.mul (.powi (.var 3) (2)) (.powi (.var 0) (2)))) (.mul (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 1)) (.var 0))) (.lit (2 : ℚ)))

-- 2. Its pieces (each occurs verbatim in part 1).
def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 2))

def J : Expr :=
  (.div (.sub (.add (.powi (.var 1) (2)) (.mul (.powi (.var 3) (2)) (.powi (.var 0) (2)))) (.mul (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 1)) (.var 0))) (.lit (2 : ℚ)))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]]

def n : ℕ :=
  2

def Phi : List Expr :=
  ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr)

-- 3. The claim, as the meaning theorem gives it: update_conserves_meaning (lean/PhysVerify/Update.lean).
--    From the certificate: hcert := the last conjunct (UpdateVerified ...).
def var_oscillator_symplectic_euler_map_c1_upd_claim : Prop :=
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = updateStep Phi (z k)) →
    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦w⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
J =
  ⟦(((p^2 + (w^2 * q^2)) - (((h * w^2) * p) * q)) / 2)⟧
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]]
n = 2
Phi =
  ([⟦(q + (h * (p - ((h * w^2) * q))))⟧, ⟦(p - ((h * w^2) * q))⟧] : List Expr)
-/
