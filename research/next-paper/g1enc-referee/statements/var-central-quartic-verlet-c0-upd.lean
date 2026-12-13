/-! # var-central-quartic-verlet-c0-upd

spec: specs/variational/central-quartic-verlet.json (byte-identical copy of benchmark/variational/central-quartic-verlet.json), claims[0], claim kind `update_conserves`
layer: explicit update map; the certificate file imports `PhysVerify.UpdateOrder`
accepted by Lean as theorem `cert_0` (status accepted; axioms Classical.choice, Quot.sound, propext)

Variable layout (Lean index ↦ spec symbol : dimension), as the statement writer assigns it.
Do not trust this table: check it against the spec and the layout the Lean definitions use.

    0 ↦ x : L
    1 ↦ y : L
    2 ↦ px : L T^-1
    3 ↦ py : L T^-1
    4 ↦ h : T
    5 ↦ k : L^-2 T^-2

This file is not compiled. Part 1 is, byte for byte, the statement Lean accepted. Parts 2 and 3
name its pieces and state the claim the meaning theorem draws from it. Part 4 is a decoding
of the `Expr` terms into infix by the staging script: an aid only, check it against part 1.
-/

import PhysVerify.UpdateOrder
open PhysVerify

-- 1. The accepted certificate statement (verbatim).
def var_central_quartic_verlet_c0_upd_certificate : Prop :=
  List.length ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))))), (.sub (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))))))] : List Expr) = 4 ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]] (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))).isSome = true ∧ UpdDims [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]] ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))))), (.sub (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))))))] : List Expr) 0 = true ∧ UpdateVerified ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))))), (.sub (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))))))] : List Expr) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4)) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))

-- 2. Its pieces (each occurs verbatim in part 1).
def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4))

def J : Expr :=
  (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]]

def n : ℕ :=
  4

def Phi : List Expr :=
  ([(.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))), (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))), (.sub (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))))), (.sub (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.add (.var 0) (.mul (.var 4) (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0))))) (2)) (.powi (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))) (2)))) (.add (.var 1) (.mul (.var 4) (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))))))] : List Expr)

-- 3. The claim, as the meaning theorem gives it: update_conserves_meaning (lean/PhysVerify/Update.lean).
--    From the certificate: hcert := the last conjunct (UpdateVerified ...).
def var_central_quartic_verlet_c0_upd_claim : Prop :=
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = updateStep Phi (z k)) →
    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0)

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦k⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
J =
  ⟦((x * py) - (y * px))⟧
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]]
n = 4
Phi =
  ([⟦(x + (h * (px - ((((h / 2) * k) * (x^2 + y^2)) * x))))⟧, ⟦(y + (h * (py - ((((h / 2) * k) * (x^2 + y^2)) * y))))⟧, ⟦((px - ((((h / 2) * k) * (x^2 + y^2)) * x)) - ((((h / 2) * k) * ((x + (h * (px - ((((h / 2) * k) * (x^2 + y^2)) * x))))^2 + (y + (h * (py - ((((h / 2) * k) * (x^2 + y^2)) * y))))^2)) * (x + (h * (px - ((((h / 2) * k) * (x^2 + y^2)) * x))))))⟧, ⟦((py - ((((h / 2) * k) * (x^2 + y^2)) * y)) - ((((h / 2) * k) * ((x + (h * (px - ((((h / 2) * k) * (x^2 + y^2)) * x))))^2 + (y + (h * (py - ((((h / 2) * k) * (x^2 + y^2)) * y))))^2)) * (y + (h * (py - ((((h / 2) * k) * (x^2 + y^2)) * y))))))⟧] : List Expr)
-/
