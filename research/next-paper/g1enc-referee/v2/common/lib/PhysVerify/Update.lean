-- lean/PhysVerify/Update.lean with every proof replaced by `sorry` and every comment removed (see the brief).

import PhysVerify.Deriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace PhysVerify
open Expr

noncomputable def updAux (env : ℕ → ℝ) : List Expr → ℕ → (ℕ → ℝ) → (ℕ → ℝ)
  | [], _, acc => acc
  | e :: es, k, acc => updAux env es (k + 1) (Function.update acc k (e.eval env))

noncomputable def updateStep (Phi : List Expr) (env : ℕ → ℝ) : ℕ → ℝ := updAux env Phi 0 env

lemma updAux_of_ge (env : ℕ → ℝ) :
    ∀ (es : List Expr) (k : ℕ) (acc : ℕ → ℝ) (j : ℕ), k + es.length ≤ j → updAux env es k acc j = acc j := by sorry

theorem updateStep_of_ge (Phi : List Expr) (env : ℕ → ℝ) (j : ℕ) (hj : Phi.length ≤ j) :
    updateStep Phi env j = env j := by sorry

def UpdDims (ctx : List Dim) : List Expr → ℕ → Bool
  | [], _ => true
  | e :: es, k => ((e.dimOf ctx).isSome && decide (e.dimOf ctx = (Expr.var k).dimOf ctx)) &&
      UpdDims ctx es (k + 1)

def UpdateOK (Phi : List Expr) (J : Expr) (env : ℕ → ℝ) : Prop :=
  (∀ e ∈ Phi, e.physOK env) ∧ J.physOK env ∧ J.physOK (updateStep Phi env)

def UpdateVerified (Phi : List Expr) (D : (ℕ → ℝ) → Prop) (J : Expr) : Prop :=
  (∃ env, D env) ∧
    ∀ env, D env → UpdateOK Phi J env ∧ J.eval (updateStep Phi env) = J.eval env

def UpdateRefuted (Phi : List Expr) (D : (ℕ → ℝ) → Prop) (J : Expr) : Prop :=
  ∃ env, D env ∧ UpdateOK Phi J env ∧ J.eval (updateStep Phi env) ≠ J.eval env

theorem update_conserves_meaning {Phi : List Expr} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hcert : UpdateVerified Phi D J) (z : ℕ → ℕ → ℝ) (hz : ∀ k, z (k + 1) = updateStep Phi (z k)) :
    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0) := by sorry

theorem update_verified_nonempty {Phi : List Expr} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hcert : UpdateVerified Phi D J) : ∃ env, D env ∧ UpdateOK Phi J env := by sorry

theorem update_refuted_meaning {Phi : List Expr} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hcert : UpdateRefuted Phi D J) :
    ∃ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = updateStep Phi (z k)) ∧ D (z 0) ∧ UpdateOK Phi J (z 0) ∧
      J.eval (z 1) ≠ J.eval (z 0) := by sorry

end PhysVerify
