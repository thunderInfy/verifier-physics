-- EXCERPT of lean/PhysVerify/Deriv.lean: lines 1-99 only (the rest is proofs and definitions these statements do not use). Not compilable alone.

-- ---- lean/PhysVerify/Deriv.lean:1-99
import PhysVerify.Expr
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# Symbolic differentiation of `Expr`, proven correct

`Expr.dir v e` differentiates `e` along a direction in which variable `j` moves with
velocity `v j` (itself an `Expr`). Two special cases are used by the verifier:

* `Expr.deriv i e = e.dir (basis i)`: the partial derivative `∂e/∂x_i`;
* `dt n e` (in `EulerLagrange.lean`): the total time derivative along a trajectory.

`Expr.diffOK env e` is the side condition under which the rules are valid: every
denominator, `log` argument and `sqrt` argument is non-zero, and every negative power
(`powi` with `n < 0`, `rpow` with `q < 1`) has a non-zero base. It is a `Prop` built
structurally from `e`, so it always appears as an explicit hypothesis.

`Expr.physOK env e` is the condition that `e` takes no junk value: denominators and bases
of negative powers are non-zero, and `sqrt` and `log` arguments, and bases of non-integer
powers, are positive. It is checked on the claimed equations as well as on `L`.

Main results:

* `Expr.hasDerivAt_dir` (chain rule): along any curve `γ` whose coordinates have the
  velocities `v`, `s ↦ e.eval (γ s)` has derivative `(e.dir v).eval (γ t)`.
* `Expr.hasDerivAt_deriv`: `x ↦ e.eval (update env i x)` has derivative
  `(e.deriv i).eval env` at `env i`.
* `Expr.continuousAt_eval` / `Expr.diffOK_eventually`: `diffOK` is an open condition along
  continuous curves.

The output is not simplified. Any simplification happens in untrusted proof search.
-/

namespace PhysVerify
namespace Expr

/-- The variables an expression mentions (with repetitions). -/
def vars : Expr → List ℕ
  | .var i => [i]
  | .lit _ | .pi => []
  | .neg a | .powi a _ | .sqrt a | .rpow a _ | .app _ a => a.vars
  | .add a b | .sub a b | .mul a b | .div a b => a.vars ++ b.vars

/-- Derivative along a direction in which variable `j` moves with velocity `v j`. -/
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

/-- Where the differentiation rules apply. -/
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

/-- No junk values: every denominator is non-zero; every `sqrt` and `log` argument is
positive, and so is the base of every power with a non-integer exponent; and every power
with a negative exponent has a non-zero base. Lean totalises these functions (`x / 0 = 0`,
`0 ^ n = 0` for `n < 0`, `Real.sqrt x = 0` and `Real.log x = Real.log |x|` for `x < 0`,
and `x ^ q` for `x < 0` is `|x| ^ q · cos (q π)`), so without this condition an identity
can hold in Lean only because of values that are not the real ones. Integer exponents are
`powi`, or `rpow` with `q.den = 1`, where `Real.rpow` agrees with `zpow` for every base. -/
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

/-- Unit velocity in coordinate `i`. -/
def basis (i : ℕ) : ℕ → Expr := fun j => if j = i then .lit 1 else .lit 0

/-- The partial derivative `∂e/∂x_i`. -/
def deriv (i : ℕ) (e : Expr) : Expr := e.dir (basis i)

