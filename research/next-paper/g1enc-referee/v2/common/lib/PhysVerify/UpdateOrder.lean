-- lean/PhysVerify/UpdateOrder.lean with every proof replaced by `sorry` and every comment removed (see the brief).

import PhysVerify.Kernel
import Mathlib.Analysis.Normed.Group.Bounded
import Mathlib.Topology.Order.LeftRightNhds

namespace PhysVerify
open Expr Filter Topology

def Expr.isPoly : Expr → Bool
  | .var _ | .lit _ => true
  | .neg a => a.isPoly
  | .add a b | .sub a b | .mul a b => a.isPoly && b.isPoly
  | .powi a n => a.isPoly && decide (0 ≤ n)
  | _ => false

theorem Expr.continuous_eval_of_isPoly :
    ∀ e : Expr, e.isPoly = true → Continuous fun env : ℕ → ℝ => e.eval env := by sorry

noncomputable def drift (F : (ℕ → ℝ) → (ℕ → ℝ)) (J : Expr) (env : ℕ → ℝ) : ℝ :=
  J.eval (F env) - J.eval env

def OrderVerified (F : (ℕ → ℝ) → (ℕ → ℝ)) (OK : (ℕ → ℝ) → Prop) (D : (ℕ → ℝ) → Prop)
    (J R : Expr) (hi p : ℕ) : Prop :=
  (∃ env, D env) ∧
    ∀ env, D env → OK env ∧ R.physOK env ∧ drift F J env = env hi ^ (p + 1) * R.eval env

def OrderRefuted (F : (ℕ → ℝ) → (ℕ → ℝ)) (OK : (ℕ → ℝ) → Prop) (D : (ℕ → ℝ) → Prop)
    (J : Expr) (hi p : ℕ) : Prop :=
  ∃ (env : ℕ → ℝ) (S : Expr) (k : ℕ) (δ : ℝ), k ≤ p ∧ S.isPoly = true ∧
    S.eval (Function.update env hi 0) ≠ 0 ∧ 0 < δ ∧
    ∀ t : ℝ, 0 < t → t < δ → D (Function.update env hi t) ∧ OK (Function.update env hi t) ∧
      drift F J (Function.update env hi t) = t ^ k * S.eval (Function.update env hi t)

section
variable {F : (ℕ → ℝ) → (ℕ → ℝ)} {OK : (ℕ → ℝ) → Prop} {D : (ℕ → ℝ) → Prop} {J R : Expr}
  {hi p : ℕ}

theorem order_drift_le (hcert : OrderVerified F OK D J R hi p) {S : Set (ℕ → ℝ)} {M : ℝ}
    (hM : ∀ env ∈ S, D env → |R.eval env| ≤ M) :
    ∀ env ∈ S, D env → |drift F J env| ≤ M * |env hi| ^ (p + 1) := by sorry

theorem order_drift_compact (hcert : OrderVerified F OK D J R hi p) (hR : R.isPoly = true)
    {K : Set (ℕ → ℝ)} (hK : IsCompact K) :
    ∃ M, ∀ env ∈ K, D env → |drift F J env| ≤ M * |env hi| ^ (p + 1) := by sorry

theorem order_verified_nonempty (hcert : OrderVerified F OK D J R hi p) :
    ∃ env, D env ∧ OK env := by sorry

theorem order_refuted_lower (hcert : OrderRefuted F OK D J hi p) :
    ∃ env : ℕ → ℝ, ∃ k ≤ p, ∃ c > 0, ∃ δ > 0, ∀ t : ℝ, 0 < t → t < δ →
      D (Function.update env hi t) ∧ OK (Function.update env hi t) ∧
        c * t ^ k ≤ |drift F J (Function.update env hi t)| := by sorry

theorem order_refuted_meaning (hcert : OrderRefuted F OK D J hi p) :
    ∃ env : ℕ → ℝ,
      (∀ᶠ t in 𝓝[>] (0 : ℝ), D (Function.update env hi t) ∧ OK (Function.update env hi t)) ∧
      ¬ ∃ C : ℝ, ∀ᶠ t in 𝓝[>] (0 : ℝ),
          |drift F J (Function.update env hi t)| ≤ C * t ^ (p + 1) := by sorry

end

def UpdateOrderVerified (Phi : List Expr) (D : (ℕ → ℝ) → Prop) (J R : Expr) (hi p : ℕ) : Prop :=
  OrderVerified (updateStep Phi) (UpdateOK Phi J) D J R hi p

def UpdateOrderRefuted (Phi : List Expr) (D : (ℕ → ℝ) → Prop) (J : Expr) (hi p : ℕ) : Prop :=
  OrderRefuted (updateStep Phi) (UpdateOK Phi J) D J hi p

def KernelOrderVerified (prog : Prog) (D : (ℕ → ℝ) → Prop) (J R : Expr) (hi p : ℕ) : Prop :=
  OrderVerified (exec prog) (KernelOK prog J) D J R hi p

def KernelOrderRefuted (prog : Prog) (D : (ℕ → ℝ) → Prop) (J : Expr) (hi p : ℕ) : Prop :=
  OrderRefuted (exec prog) (KernelOK prog J) D J hi p

theorem update_order_meaning {Phi : List Expr} {D : (ℕ → ℝ) → Prop} {J R : Expr} {hi p : ℕ}
    (hcert : UpdateOrderVerified Phi D J R hi p) {S : Set (ℕ → ℝ)} {M : ℝ}
    (hM : ∀ env ∈ S, D env → |R.eval env| ≤ M) :
    ∀ env ∈ S, D env → |J.eval (updateStep Phi env) - J.eval env| ≤ M * |env hi| ^ (p + 1) := by sorry

theorem update_order_refuted_meaning {Phi : List Expr} {D : (ℕ → ℝ) → Prop} {J : Expr}
    {hi p : ℕ} (hcert : UpdateOrderRefuted Phi D J hi p) :
    ∃ env : ℕ → ℝ,
      (∀ᶠ t in 𝓝[>] (0 : ℝ), D (Function.update env hi t) ∧
        UpdateOK Phi J (Function.update env hi t)) ∧
      ¬ ∃ C : ℝ, ∀ᶠ t in 𝓝[>] (0 : ℝ),
          |J.eval (updateStep Phi (Function.update env hi t)) - J.eval (Function.update env hi t)|
            ≤ C * t ^ (p + 1) := by sorry

theorem kernel_order_meaning {prog : Prog} {D : (ℕ → ℝ) → Prop} {J R : Expr} {hi p : ℕ}
    (hcert : KernelOrderVerified prog D J R hi p) {S : Set (ℕ → ℝ)} {M : ℝ}
    (hM : ∀ env ∈ S, D env → |R.eval env| ≤ M) :
    ∀ env ∈ S, D env → |J.eval (exec prog env) - J.eval env| ≤ M * |env hi| ^ (p + 1) := by sorry

theorem kernel_order_refuted_meaning {prog : Prog} {D : (ℕ → ℝ) → Prop} {J : Expr} {hi p : ℕ}
    (hcert : KernelOrderRefuted prog D J hi p) :
    ∃ env : ℕ → ℝ,
      (∀ᶠ t in 𝓝[>] (0 : ℝ), D (Function.update env hi t) ∧
        KernelOK prog J (Function.update env hi t)) ∧
      ¬ ∃ C : ℝ, ∀ᶠ t in 𝓝[>] (0 : ℝ),
          |J.eval (exec prog (Function.update env hi t)) - J.eval (Function.update env hi t)|
            ≤ C * t ^ (p + 1) := by sorry

end PhysVerify
