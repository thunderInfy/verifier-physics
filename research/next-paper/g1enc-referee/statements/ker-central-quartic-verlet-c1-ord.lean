/-! # ker-central-quartic-verlet-c1-ord

spec: specs/kernels/central-quartic-verlet.json (byte-identical copy of benchmark/kernels/central-quartic-verlet.json), claims[1], claim kind `update_conserves_order_p`
layer: straight-line kernel; the certificate file imports `PhysVerify.UpdateOrder`
accepted by Lean as theorem `cert_1` (status accepted; axioms Classical.choice, Quot.sound, propext)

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
def ker_central_quartic_verlet_c1_ord_certificate : Prop :=
  (Expr.dimOf [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]] (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))).isSome = true ∧ ProgDims [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]] ([(2, (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0)))), (3, (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))), (0, (.add (.var 0) (.mul (.var 4) (.var 2)))), (1, (.add (.var 1) (.mul (.var 4) (.var 3)))), (2, (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0)))), (3, (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))] : Prog) = true ∧ Expr.isPoly (.lit (0 : ℚ)) = true ∧ KernelOrderVerified ([(2, (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0)))), (3, (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))), (0, (.add (.var 0) (.mul (.var 4) (.var 2)))), (1, (.add (.var 1) (.mul (.var 4) (.var 3)))), (2, (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0)))), (3, (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))] : Prog) (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4)) (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2))) (.lit (0 : ℚ)) 4 5

-- 2. Its pieces (each occurs verbatim in part 1).
def D : (ℕ → ℝ) → Prop :=
  (fun env : ℕ → ℝ => Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 5) ∧ Expr.eval env (.lit (0 : ℚ)) < Expr.eval env (.var 4))

def J : Expr :=
  (.sub (.mul (.var 0) (.var 3)) (.mul (.var 1) (.var 2)))

def ctx : List Dim :=
  [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]]

def n : ℕ :=
  4

def P : Prog :=
  ([(2, (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0)))), (3, (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1)))), (0, (.add (.var 0) (.mul (.var 4) (.var 2)))), (1, (.add (.var 1) (.mul (.var 4) (.var 3)))), (2, (.sub (.var 2) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 0)))), (3, (.sub (.var 3) (.mul (.mul (.mul (.div (.var 4) (.lit (2 : ℚ))) (.var 5)) (.add (.powi (.var 0) (2)) (.powi (.var 1) (2)))) (.var 1))))] : Prog)

def R : Expr :=
  (.lit (0 : ℚ))

def hi : ℕ :=
  4

def p : ℕ :=
  5

-- 3. The claim, as the meaning theorem gives it: kernel_order_meaning, and order_drift_compact (lean/PhysVerify/UpdateOrder.lean).
--    From the certificate: hcert := the last conjunct (KernelOrderVerified ...), hR := the `Expr.isPoly R = true` conjunct.
def ker_central_quartic_verlet_c1_ord_claim : Prop :=
  (∀ (S : Set (ℕ → ℝ)) (M : ℝ), (∀ env ∈ S, D env → |R.eval env| ≤ M) →
    ∀ env ∈ S, D env → |J.eval (exec P env) - J.eval env| ≤ M * |env hi| ^ (p + 1)) ∧
  (∀ K : Set (ℕ → ℝ), IsCompact K →
    ∃ M, ∀ env ∈ K, D env → |drift (exec P) J env| ≤ M * |env hi| ^ (p + 1))
  -- and, from the certificate itself: ∀ env, D env → drift (exec P) J env = env hi ^ (p + 1) * R.eval env

/-! 4. Decoded (aid only; ⟦...⟧ is an `Expr` literal printed infix with the spec's names; index names for the level-2 and other unused slots appear as listed above)

D =
  (fun env : ℕ → ℝ => Expr.eval env ⟦0⟧ < Expr.eval env ⟦k⟧ ∧ Expr.eval env ⟦0⟧ < Expr.eval env ⟦h⟧)
J =
  ⟦((x * py) - (y * px))⟧
ctx = [![1, 0, 0, 0, 0, 0, 0], ![1, 0, 0, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![1, 0, -1, 0, 0, 0, 0], ![0, 0, 1, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0]]
n = 4
P =
  ([(2, ⟦(px - ((((h / 2) * k) * (x^2 + y^2)) * x))⟧), (3, ⟦(py - ((((h / 2) * k) * (x^2 + y^2)) * y))⟧), (0, ⟦(x + (h * px))⟧), (1, ⟦(y + (h * py))⟧), (2, ⟦(px - ((((h / 2) * k) * (x^2 + y^2)) * x))⟧), (3, ⟦(py - ((((h / 2) * k) * (x^2 + y^2)) * y))⟧)] : Prog)
R =
  ⟦0⟧
hi = 4
p = 5
-/
