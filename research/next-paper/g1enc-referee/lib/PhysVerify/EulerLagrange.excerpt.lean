-- EXCERPT of lean/PhysVerify/EulerLagrange.lean: lines 1-62, 144-177 only (the rest is proofs and definitions these statements do not use). Not compilable alone.

-- ---- lean/PhysVerify/EulerLagrange.lean:1-62
import PhysVerify.Deriv
import Mathlib.LinearAlgebra.Matrix.Nondegenerate
-- tactics the certificate proofs use
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Euler–Lagrange equations as statements about `Expr`

**Index layout** for `n` degrees of freedom (k < n):

| variable | index    |
|----------|----------|
| `q_k`     | `k`      |
| `qdot_k`  | `n + k`  |
| `qddot_k` | `2n + k` |
| parameters | `3n, 3n+1, …` |

A Lagrangian is an `Expr` in the `q`, `qdot` and parameter variables (`NoAccel`).

* `dt n g` is the total time derivative along a trajectory, by the chain rule:
  every `q_k` moves with velocity `qdot_k` and every `qdot_k` with velocity `qddot_k`
  (`Expr.dir (timeDir n)`, i.e. `Σ_k ∂g/∂q_k · qdot_k + ∂g/∂qdot_k · qddot_k`).
* `EL n k L := dt n (∂L/∂qdot_k) − ∂L/∂q_k`.

Main results:

* `EL_bridge`: along any trajectory `q` that is twice differentiable at `t`, `EL n k L`
  evaluated on the jet `(q(t), q'(t), q''(t))` equals the real Euler–Lagrange expression
  `d/dt (∂L/∂q̇_k) − ∂L/∂q_k` (Mathlib `deriv`s of the actual function `L`), provided
  `L.diffOK` holds near `t` and `(∂L/∂qdot_k).diffOK` holds at `t`.
* `verified_meaning`: a `VERIFIED` certificate (pointwise equivalence of the EL system and
  the claimed equations on a domain `D`) implies that every such trajectory staying in `D`
  satisfies the real EL equations at `t` iff it satisfies the claimed equations at `t`.
* `verified_nonempty`: the certificate also proves that `D` has a point, and that on `D`
  no division, negative power, `sqrt`, `log` or non-integer power takes a junk value
  (`PhysOK`), in `L` or in the claimed equations.
* `refuted_meaning`: a `REFUTED` certificate (a domain point where the two disagree) yields
  an explicit smooth (quadratic) trajectory on which, at `t = 0`, the real EL equations and
  the claimed equations disagree.
* `ELSystem_iff_of_cert`: the certificate form `EL = C · (lhs − rhs)` with `det C ≠ 0`.
-/

namespace PhysVerify
open Expr Filter Topology

/-- Velocities along a trajectory: `q_k ↦ qdot_k`, `qdot_k ↦ qddot_k`, everything else 0. -/
def timeDir (n : ℕ) : ℕ → Expr := fun j => if j < 2 * n then .var (j + n) else .lit 0

/-- Total time derivative along a trajectory. -/
def dt (n : ℕ) (g : Expr) : Expr := g.dir (timeDir n)

/-- The `k`-th Euler–Lagrange expression `d/dt (∂L/∂qdot_k) − ∂L/∂q_k`. -/
def EL (n k : ℕ) (L : Expr) : Expr := .sub (dt n (L.deriv (n + k))) (L.deriv k)

/-- The Lagrangian does not mention accelerations. -/
def NoAccel (n : ℕ) (L : Expr) : Prop := ∀ j ∈ L.vars, j < 2 * n ∨ 3 * n ≤ j


-- ---- lean/PhysVerify/EulerLagrange.lean:144-177
/-! ### Certificates -/

/-- The Euler–Lagrange system holds at a jet. -/
def ELSystem (n : ℕ) (L : Expr) (env : ℕ → ℝ) : Prop := ∀ k < n, (EL n k L).eval env = 0

/-- The claimed equations hold at a jet. -/
def Claims (cs : List Law) (env : ℕ → ℝ) : Prop := ∀ c ∈ cs, c.Holds env

/-- Where the bridge lemma applies. -/
def DomainOK (n : ℕ) (L : Expr) (env : ℕ → ℝ) : Prop :=
  L.diffOK env ∧ ∀ k < n, (L.deriv (n + k)).diffOK env

/-- The literal `0`. -/
def Expr.isZero : Expr → Bool
  | .lit q => q == 0
  | _ => false

/-- Both sides of an equation have the same dimension; a literal `0` on either side has
every dimension. -/
def Law.dimOK (ctx : List Dim) (c : Law) : Bool :=
  match c.lhs.dimOf ctx, c.rhs.dimOf ctx with
  | some x, some y => decide (x = y) || c.lhs.isZero || c.rhs.isZero
  | _, _ => false

/-- The Lagrangian is well-dimensioned and every claimed equation is dimensionally
consistent (checked by `decide` in every `VERIFIED` certificate). -/
def dimsOK (ctx : List Dim) (L : Expr) (cs : List Law) : Bool :=
  (L.dimOf ctx).isSome && cs.all (Law.dimOK ctx)

/-- No junk values (`Expr.physOK`) in the Lagrangian or in either side of a claimed
equation. -/
def PhysOK (L : Expr) (cs : List Law) (env : ℕ → ℝ) : Prop :=
  L.physOK env ∧ ∀ c ∈ cs, c.lhs.physOK env ∧ c.rhs.physOK env

