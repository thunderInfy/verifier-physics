/-! # var-oscillator-symplectic-euler-map-c2-ord

spec: specs/variational/oscillator-symplectic-euler-map.json (byte-identical copy of benchmark/variational/oscillator-symplectic-euler-map.json), claims[2], claim kind `update_conserves_order_p`
layer: explicit update map; the certificate file imports `PhysVerify.UpdateOrder`
accepted by Lean as theorem `cert_2` (status accepted; axioms Classical.choice, Quot.sound, propext)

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
def var_oscillator_symplectic_euler_map_c2_ord_certificate : Prop :=
  List.length ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr) = 2 ∧ (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]] (.div (.add (.powi (.var 1) (2)) (.mul (.powi (.var 3) (2)) (.powi (.var 0) (2)))) (.lit (2 : ℚ)))).isSome = true ∧ UpdDims [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]] ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr) 0 = true ∧ Expr.isPoly (.add (.add (.add (.mul (.mul (.mul (.mul (.lit (-1 : ℚ)) (.var 2)) (.var 1)) (.var 0)) (.powi (.var 3) (4))) (.mul (.mul (.mul (.lit ((1 : ℚ) / 2)) (.powi (.var 2) (2))) (.powi (.var 0) (2))) (.powi (.var 3) (6)))) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.powi (.var 1) (2))) (.powi (.var 3) (2)))) (.mul (.mul (.lit ((-1 : ℚ) / 2)) (.powi (.var 0) (2))) (.powi (.var 3) (4)))) = true ∧ UpdateOrderVerified ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 2)) (.div (.add (.powi (.var 1) (2)) (.mul (.powi (.var 3) (2)) (.powi (.var 0) (2)))) (.lit (2 : ℚ))) (.add (.add (.add (.mul (.mul (.mul (.mul (.lit (-1 : ℚ)) (.var 2)) (.var 1)) (.var 0)) (.powi (.var 3) (4))) (.mul (.mul (.mul (.lit ((1 : ℚ) / 2)) (.powi (.var 2) (2))) (.powi (.var 0) (2))) (.powi (.var 3) (6)))) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.powi (.var 1) (2))) (.powi (.var 3) (2)))) (.mul (.mul (.lit ((-1 : ℚ) / 2)) (.powi (.var 0) (2))) (.powi (.var 3) (4)))) 2 1

-- 2. Its pieces (each occurs verbatim in part 1).
def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 3) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 2))

def J : Expr :=
  (.div (.add (.powi (.var 1) (2)) (.mul (.powi (.var 3) (2)) (.powi (.var 0) (2)))) (.lit (2 : ℚ)))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]]

def n : ℕ :=
  2

def Phi : List Expr :=
  ([(.add (.var 0) (.mul (.var 2) (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0))))), (.sub (.var 1) (.mul (.mul (.var 2) (.powi (.var 3) (2))) (.var 0)))] : List Expr)

def R : Expr :=
  (.add (.add (.add (.mul (.mul (.mul (.mul (.lit (-1 : ℚ)) (.var 2)) (.var 1)) (.var 0)) (.powi (.var 3) (4))) (.mul (.mul (.mul (.lit ((1 : ℚ) / 2)) (.powi (.var 2) (2))) (.powi (.var 0) (2))) (.powi (.var 3) (6)))) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.powi (.var 1) (2))) (.powi (.var 3) (2)))) (.mul (.mul (.lit ((-1 : ℚ) / 2)) (.powi (.var 0) (2))) (.powi (.var 3) (4))))

def hi : ℕ :=
  2

def p : ℕ :=
  1

-- 3. The claim, as the meaning theorem gives it: update_order_meaning, and order_drift_compact (lean/PhysVerify/UpdateOrder.lean).
--    From the certificate: hcert := the last conjunct (UpdateOrderVerified ...), hR := the `Expr.isPoly R = true` conjunct.
def var_oscillator_symplectic_euler_map_c2_ord_claim : Prop :=
  (∀ (S : Set (ℕ → ℝ)) (M : ℝ), (∀ env ∈ S, D env → |R.eval env| ≤ M) →
    ∀ env ∈ S, D env → |J.eval (updateStep Phi env) - J.eval env| ≤ M * |env hi| ^ (p + 1)) ∧
  (∀ K : Set (ℕ → ℝ), IsCompact K →
    ∃ M, ∀ env ∈ K, D env → |drift (updateStep Phi) J env| ≤ M * |env hi| ^ (p + 1))
  -- and, from the certificate itself: ∀ env, D env → drift (updateStep Phi) J env = env hi ^ (p + 1) * R.eval env

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦w⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
J =
  ⟦((p^2 + (w^2 * q^2)) / 2)⟧
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![0, 0, -1, 0, 0, 0, 0]]
n = 2
Phi =
  ([⟦(q + (h * (p - ((h * w^2) * q))))⟧, ⟦(p - ((h * w^2) * q))⟧] : List Expr)
R =
  ⟦((((((((-1) * h) * p) * q) * w^4) + ((((1/2) * h^2) * q^2) * w^6)) + (((1/2) * p^2) * w^2)) + (((-1/2) * q^2) * w^4))⟧
hi = 2
p = 1
-/
