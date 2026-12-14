-- lean/PhysVerify/Discrete.lean with every proof replaced by `sorry` and every comment removed (see the brief).

import PhysVerify.EulerLagrange

namespace PhysVerify
open Expr

namespace Expr

def ren (f : ℕ → ℕ) : Expr → Expr
  | .var i => .var (f i)
  | .lit q => .lit q
  | .pi => .pi
  | .neg a => .neg (a.ren f)
  | .add a b => .add (a.ren f) (b.ren f)
  | .sub a b => .sub (a.ren f) (b.ren f)
  | .mul a b => .mul (a.ren f) (b.ren f)
  | .div a b => .div (a.ren f) (b.ren f)
  | .powi a n => .powi (a.ren f) n
  | .sqrt a => .sqrt (a.ren f)
  | .rpow a q => .rpow (a.ren f) q
  | .app g a => .app g (a.ren f)

theorem eval_ren (f : ℕ → ℕ) (env : ℕ → ℝ) (e : Expr) :
    (e.ren f).eval env = e.eval (fun i => env (f i)) := by sorry

theorem diffOK_ren (f : ℕ → ℕ) (env : ℕ → ℝ) (e : Expr) :
    (e.ren f).diffOK env ↔ e.diffOK (fun i => env (f i)) := by sorry

theorem physOK_ren (f : ℕ → ℕ) (env : ℕ → ℝ) (e : Expr) :
    (e.ren f).physOK env ↔ e.physOK (fun i => env (f i)) := by sorry

theorem eval_congr {env env' : ℕ → ℝ} :
    ∀ e : Expr, (∀ j ∈ e.vars, env j = env' j) → e.eval env = e.eval env' := by sorry

end Expr

def shift (n j : ℕ) : ℕ := if j < 2 * n then j + n else j

def DEL (n k : ℕ) (Ld : Expr) : Expr := .add (Ld.deriv (n + k)) ((Ld.deriv k).ren (shift n))

def DELSystem (n : ℕ) (Ld : Expr) (env : ℕ → ℝ) : Prop := ∀ k < n, (DEL n k Ld).eval env = 0

def StepOK (n : ℕ) (Ld : Expr) (env : ℕ → ℝ) : Prop :=
  Ld.diffOK env ∧ (Ld.ren (shift n)).diffOK env

def stepEnv (n : ℕ) (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ) : ℕ → ℝ := fun j =>
  if j < n then q k j
  else if j < 2 * n then q (k + 1) (j - n)
  else if j < 3 * n then q (k + 2) (j - 2 * n)
  else p j

noncomputable def realDEL (n i : ℕ) (Ld : Expr) (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ) : ℝ :=
  _root_.deriv (fun x => Ld.eval (Function.update (stepEnv n q p k) (n + i) x)) (q (k + 1) i) +
    _root_.deriv (fun x => Ld.eval (Function.update (stepEnv n q p (k + 1)) i x)) (q (k + 1) i)

lemma stepEnv_shift (n : ℕ) (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k j : ℕ) (hj : j < 2 * n ∨ 3 * n ≤ j) :
    stepEnv n q p k (shift n j) = stepEnv n q p (k + 1) j := by sorry

theorem eval_ren_shift {n : ℕ} {e : Expr} (he : NoAccel n e) (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ)
    (k : ℕ) : (e.ren (shift n)).eval (stepEnv n q p k) = e.eval (stepEnv n q p (k + 1)) := by sorry

theorem DEL_bridge {n i : ℕ} (hi : i < n) {Ld : Expr} (hacc : NoAccel n Ld)
    (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ) (hok : StepOK n Ld (stepEnv n q p k)) :
    realDEL n i Ld q p k = (DEL n i Ld).eval (stepEnv n q p k) := by sorry

def DELVerified (n : ℕ) (Ld : Expr) (D : (ℕ → ℝ) → Prop) (cs : List Law) : Prop :=
  (∃ env, D env) ∧
    ∀ env, D env → StepOK n Ld env ∧ PhysOK Ld cs env ∧ (Ld.ren (shift n)).physOK env ∧
      (DELSystem n Ld env ↔ Claims cs env)

def DELRefuted (n : ℕ) (Ld : Expr) (D : (ℕ → ℝ) → Prop) (cs : List Law) : Prop :=
  ∃ env, D env ∧ StepOK n Ld env ∧ PhysOK Ld cs env ∧ (Ld.ren (shift n)).physOK env ∧
    ¬(DELSystem n Ld env ↔ Claims cs env)

theorem system_iff_of_cert {n : ℕ} {cs : List Law} {env : ℕ → ℝ} (F : ℕ → ℝ)
    (hlen : cs.length = n) (C : Matrix (Fin n) (Fin n) ℝ) (hC : C.det ≠ 0)
    (h : ∀ k : Fin n, F k =
      ∑ j : Fin n, C k j * ((cs.get (j.cast hlen.symm)).lhs.eval env -
        (cs.get (j.cast hlen.symm)).rhs.eval env)) :
    (∀ k < n, F k = 0) ↔ Claims cs env := by sorry

theorem DELSystem_iff_of_cert {n : ℕ} {Ld : Expr} {cs : List Law} {env : ℕ → ℝ}
    (hlen : cs.length = n) (C : Matrix (Fin n) (Fin n) ℝ) (hC : C.det ≠ 0)
    (h : ∀ k : Fin n, (DEL n k Ld).eval env =
      ∑ j : Fin n, C k j * ((cs.get (j.cast hlen.symm)).lhs.eval env -
        (cs.get (j.cast hlen.symm)).rhs.eval env)) :
    DELSystem n Ld env ↔ Claims cs env := by sorry

theorem del_verified_meaning {n : ℕ} {Ld : Expr} {D : (ℕ → ℝ) → Prop} {cs : List Law}
    (hcert : DELVerified n Ld D cs) (hacc : NoAccel n Ld) (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) (k : ℕ)
    (hD : D (stepEnv n q p k)) :
    (∀ i < n, realDEL n i Ld q p k = 0) ↔ Claims cs (stepEnv n q p k) := by sorry

theorem del_verified_nonempty {n : ℕ} {Ld : Expr} {D : (ℕ → ℝ) → Prop} {cs : List Law}
    (hcert : DELVerified n Ld D cs) : ∃ env, D env ∧ PhysOK Ld cs env := by sorry

def envTraj (n : ℕ) (env : ℕ → ℝ) : ℕ → ℕ → ℝ := fun k j => env (k * n + j)

lemma stepEnv_envTraj (n : ℕ) (env : ℕ → ℝ) : stepEnv n (envTraj n env) env 0 = env := by sorry

theorem del_refuted_meaning {n : ℕ} {Ld : Expr} {D : (ℕ → ℝ) → Prop} {cs : List Law}
    (hcert : DELRefuted n Ld D cs) (hacc : NoAccel n Ld) :
    ∃ env, D env ∧ stepEnv n (envTraj n env) env 0 = env ∧
      ¬((∀ i < n, realDEL n i Ld (envTraj n env) env 0 = 0) ↔ Claims cs env) := by sorry

noncomputable def delSum (n : ℕ) (Ld : Expr) (env : ℕ → ℝ) : ℕ → List Expr → ℝ
  | _, [] => 0
  | k, m :: ms => m.eval env * (DEL n k Ld).eval env + delSum n Ld env (k + 1) ms

lemma delSum_eq_zero (n : ℕ) (Ld : Expr) (env : ℕ → ℝ) :
    ∀ (ms : List Expr) (k : ℕ), (∀ i < ms.length, (DEL n (k + i) Ld).eval env = 0) →
      delSum n Ld env k ms = 0 := by sorry

def DMomentumVerified (n : ℕ) (Ld : Expr) (D : (ℕ → ℝ) → Prop) (J : Expr) (mus : List Expr) :
    Prop :=
  (∃ env, D env) ∧
    ∀ env, D env → StepOK n Ld env ∧ Ld.physOK env ∧ (Ld.ren (shift n)).physOK env ∧
      J.physOK env ∧ (J.ren (shift n)).physOK env ∧ (∀ m ∈ mus, m.physOK env) ∧
      (J.ren (shift n)).eval env - J.eval env = delSum n Ld env 0 mus

def RegularStep (n : ℕ) (Ld : Expr) (env : ℕ → ℝ) : Prop :=
  (∀ i < n, (DEL n i Ld).diffOK env) ∧
    (Matrix.of fun i j : Fin n => ((DEL n i Ld).deriv (2 * n + j)).eval env).det ≠ 0

def DMomentumRefuted (n : ℕ) (Ld : Expr) (D : (ℕ → ℝ) → Prop) (J : Expr) : Prop :=
  ∃ env, D env ∧ StepOK n Ld env ∧ Ld.physOK env ∧ (Ld.ren (shift n)).physOK env ∧
    J.physOK env ∧ (J.ren (shift n)).physOK env ∧ DELSystem n Ld env ∧ RegularStep n Ld env ∧
    (J.ren (shift n)).eval env ≠ J.eval env

theorem dmomentum_meaning {n : ℕ} {Ld J : Expr} {D : (ℕ → ℝ) → Prop} {mus : List Expr}
    (hcert : DMomentumVerified n Ld D J mus) (hlen : mus.length = n)
    (hacc : NoAccel n Ld) (hJ : NoAccel n J) (q : ℕ → ℕ → ℝ) (p : ℕ → ℝ) :
    ∀ N : ℕ, (∀ k < N, D (stepEnv n q p k)) → (∀ k < N, ∀ i < n, realDEL n i Ld q p k = 0) →
      J.eval (stepEnv n q p N) = J.eval (stepEnv n q p 0) := by sorry

theorem dmomentum_refuted_meaning {n : ℕ} {Ld J : Expr} {D : (ℕ → ℝ) → Prop}
    (hcert : DMomentumRefuted n Ld D J) (hacc : NoAccel n Ld) (hJ : NoAccel n J) :
    ∃ env, D env ∧ RegularStep n Ld env ∧ stepEnv n (envTraj n env) env 0 = env ∧
      (∀ i < n, realDEL n i Ld (envTraj n env) env 0 = 0) ∧
      J.eval (stepEnv n (envTraj n env) env 1) ≠ J.eval (stepEnv n (envTraj n env) env 0) := by sorry

end PhysVerify
