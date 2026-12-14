-- lean/PhysVerify/Kernel.lean with every proof replaced by `sorry` and every comment removed (see the brief).

import PhysVerify.Update

namespace PhysVerify
open Expr

abbrev Prog := List (ℕ × Expr)

noncomputable def exec : Prog → (ℕ → ℝ) → (ℕ → ℝ)
  | [], env => env
  | (x, e) :: ps, env => exec ps (Function.update env x (e.eval env))

@[simp] lemma exec_nil (env : ℕ → ℝ) : exec [] env = env := by sorry

lemma exec_cons (x : ℕ) (e : Expr) (ps : Prog) (env : ℕ → ℝ) :
    exec ((x, e) :: ps) env = exec ps (Function.update env x (e.eval env)) := by sorry

theorem exec_of_not_mem : ∀ (prog : Prog) (env : ℕ → ℝ) (j : ℕ),
    j ∉ prog.map Prod.fst → exec prog env j = env j := by sorry

def ExecOK : Prog → (ℕ → ℝ) → Prop
  | [], _ => True
  | (x, e) :: ps, env => e.physOK env ∧ ExecOK ps (Function.update env x (e.eval env))

def ProgDims (ctx : List Dim) : Prog → Bool
  | [] => true
  | (x, e) :: ps => ((e.dimOf ctx).isSome && decide (e.dimOf ctx = (Expr.var x).dimOf ctx)) &&
      ProgDims ctx ps

def KernelOK (prog : Prog) (J : Expr) (env : ℕ → ℝ) : Prop :=
  ExecOK prog env ∧ J.physOK env ∧ J.physOK (exec prog env)

def KernelVerified (prog : Prog) (D : (ℕ → ℝ) → Prop) (J : Expr) : Prop :=
  (∃ env, D env) ∧ ∀ env, D env → KernelOK prog J env ∧ J.eval (exec prog env) = J.eval env

def KernelRefuted (prog : Prog) (D : (ℕ → ℝ) → Prop) (J : Expr) : Prop :=
  ∃ env, D env ∧ KernelOK prog J env ∧ J.eval (exec prog env) ≠ J.eval env

theorem orbit_conserves {F : (ℕ → ℝ) → (ℕ → ℝ)} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hF : ∀ env, D env → J.eval (F env) = J.eval env) (z : ℕ → ℕ → ℝ)
    (hz : ∀ k, z (k + 1) = F (z k)) : ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0) := by sorry

theorem kernel_conserves_meaning {prog : Prog} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hcert : KernelVerified prog D J) (z : ℕ → ℕ → ℝ) (hz : ∀ k, z (k + 1) = exec prog (z k)) :
    ∀ N : ℕ, (∀ k < N, D (z k)) → J.eval (z N) = J.eval (z 0) := by sorry

theorem kernel_verified_nonempty {prog : Prog} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hcert : KernelVerified prog D J) : ∃ env, D env ∧ KernelOK prog J env := by sorry

theorem kernel_refuted_meaning {prog : Prog} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (hcert : KernelRefuted prog D J) :
    ∃ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = exec prog (z k)) ∧ D (z 0) ∧ KernelOK prog J (z 0) ∧
      J.eval (z 1) ≠ J.eval (z 0) := by sorry

end PhysVerify
