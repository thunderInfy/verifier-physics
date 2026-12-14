-- EXCERPT of lean/PhysVerify/Deriv.lean: lines 1-99 only (the rest is definitions and proofs these statements do not use), with every proof replaced by `sorry` and every comment removed. Not compilable alone.

-- ---- lean/PhysVerify/Deriv.lean:1-99

import PhysVerify.Expr
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Sqrt

namespace PhysVerify
namespace Expr

def vars : Expr → List ℕ
  | .var i => [i]
  | .lit _ | .pi => []
  | .neg a | .powi a _ | .sqrt a | .rpow a _ | .app _ a => a.vars
  | .add a b | .sub a b | .mul a b | .div a b => a.vars ++ b.vars

def dir (v : ℕ → Expr) : Expr → Expr
  | .var j => v j
  | .lit _ | .pi => .lit 0
  | .neg a => .neg (a.dir v)
  | .add a b => .add (a.dir v) (b.dir v)
  | .sub a b => .sub (a.dir v) (b.dir v)
  | .mul a b => .add (.mul (a.dir v) b) (.mul a (b.dir v))
  | .div a b => .div (.sub (.mul (a.dir v) b) (.mul a (b.dir v))) (.powi b 2)
  | .powi a n => .mul (.mul (.lit n) (.powi a (n - 1))) (a.dir v)
  | .sqrt a => .div (a.dir v) (.mul (.lit 2) (.sqrt a))
  | .rpow a q => .mul (.mul (.lit q) (.rpow a (q - 1))) (a.dir v)
  | .app .sin a => .mul (.app .cos a) (a.dir v)
  | .app .cos a => .mul (.neg (.app .sin a)) (a.dir v)
  | .app .exp a => .mul (.app .exp a) (a.dir v)
  | .app .log a => .div (a.dir v) a

def diffOK (env : ℕ → ℝ) : Expr → Prop
  | .var _ | .lit _ | .pi => True
  | .neg a => a.diffOK env
  | .add a b | .sub a b | .mul a b => a.diffOK env ∧ b.diffOK env
  | .div a b => a.diffOK env ∧ b.diffOK env ∧ b.eval env ≠ 0
  | .powi a n => a.diffOK env ∧ (0 ≤ n ∨ a.eval env ≠ 0)
  | .sqrt a => a.diffOK env ∧ a.eval env ≠ 0
  | .rpow a q => a.diffOK env ∧ (1 ≤ q ∨ a.eval env ≠ 0)
  | .app .log a => a.diffOK env ∧ a.eval env ≠ 0
  | .app _ a => a.diffOK env

def physOK (env : ℕ → ℝ) : Expr → Prop
  | .var _ | .lit _ | .pi => True
  | .neg a => a.physOK env
  | .powi a n => a.physOK env ∧ (0 ≤ n ∨ a.eval env ≠ 0)
  | .add a b | .sub a b | .mul a b => a.physOK env ∧ b.physOK env
  | .div a b => a.physOK env ∧ b.physOK env ∧ b.eval env ≠ 0
  | .sqrt a => a.physOK env ∧ 0 < a.eval env
  | .rpow a q => a.physOK env ∧ (q.den = 1 ∨ 0 < a.eval env) ∧ (0 ≤ q ∨ a.eval env ≠ 0)
  | .app .log a => a.physOK env ∧ 0 < a.eval env
  | .app _ a => a.physOK env

def basis (i : ℕ) : ℕ → Expr := fun j => if j = i then .lit 1 else .lit 0

def deriv (i : ℕ) (e : Expr) : Expr := e.dir (basis i)
