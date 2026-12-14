/-! # var-central-quartic-symplectic-euler-c0-upd

spec: specs/variational/central-quartic-symplectic-euler.json, claims[0], claim kind `update_conserves`
layer: explicit update map; the statement is written against the Lean module `PhysVerify.Update`

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x : L
    1 ↦ y : L
    2 ↦ px : L T^-1
    3 ↦ py : L T^-1
    4 ↦ h : T
    5 ↦ k : L^-2 T^-2

This file is not compiled. Part 1 is the certificate statement. Parts 2 and 3 name its pieces and
state the claim as the meaning theorem states it. Part 4 is a decoding of the `Expr` terms into infix
by a script: an aid only, check it against part 1.
-/

import PhysVerify.Update
open PhysVerify

-- 1. The certificate statement.
def var_central_quartic_symplectic_euler_c0_upd_certificate : Prop :=
  List.length ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))), (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))] : List Expr) = 4 ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]] (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))).isSome = true ∧ UpdDims [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]] ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))), (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))] : List Expr) 0 = true ∧ UpdateVerified ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))), (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))] : List Expr) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.var 4) < Expr.eval env (.lit (0 : ℚ))) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))

-- 2. Its pieces (each occurs verbatim in part 1).
def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.var 4) < Expr.eval env (.lit (0 : ℚ)))

def J : Expr :=
  (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]]

def n : ℕ :=
  4

def Phi : List Expr :=
  ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.var 2) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))), (.sub (.var 3) (.mul (.mul (.mul (.var 4) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))] : List Expr)

-- 3. The claim, as the meaning theorem states it: update_conserves_meaning (lean/PhysVerify/Update.lean).
--    From the certificate: hcert := the last conjunct (UpdateVerified ...).
def var_central_quartic_symplectic_euler_c0_upd_claim : Prop :=
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = updateStep Phi (z k)) →
    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦k⟧ ∧ Expr.eval env ⟦h⟧ < Expr.eval env ⟦0⟧)
J =
  ⟦((x * py) - (y * px))⟧
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]]
n = 4
Phi =
  ([⟦(x + (h * (px - (((h * k) * (x^2 + y^2)) * x))))⟧, ⟦(y + (h * (py - (((h * k) * (x^2 + y^2)) * y))))⟧, ⟦(px - (((h * k) * (x^2 + y^2)) * x))⟧, ⟦(py - (((h * k) * (x^2 + y^2)) * y))⟧] : List Expr)
-/
