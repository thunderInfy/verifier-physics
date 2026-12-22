import SpecReader
import Mathlib.Analysis.Calculus.IteratedDeriv.Defs

/-!
# Reading a single linear-advection spec, and what "consistent of order p" means for it

The module `SpecReader` is research/milestone-burgers/SpecReader.lean, byte for byte, behind one import line
(check.py builds it). JSON, the expression parser and the meaning of an expression come from there.

This file and `Expr.meaning` are what a person has to read to know what the theorems say. Nothing here is about a
particular scheme.
-/

namespace BytesToOrder
open BurgersGodunov.Spec

/-- What the reader takes from the bytes. In `pdeTree` place 0 is `u` and place 1 is `a`; in `fluxTree` places 0 to 3
are `uL`, `uR`, `a` and `lam`. -/
structure Spec where
  pdeTree : Expr
  fluxTree : Expr
  a : ℚ
  order : ℕ
  deriving DecidableEq

/-! ## The reader -/

/-- The object has exactly these keys, each once, in any order. -/
def hasKeys (keys : List String) : Json → Bool
  | .obj kvs => Nat.beq kvs.length keys.length && keys.all fun k => kvs.any fun kv => kv.1 == ascii k
  | _ => false

/-- The object has no key outside this list. -/
def keysWithin (keys : List String) : Json → Bool
  | .obj kvs => kvs.all fun kv => keys.any fun k => kv.1 == ascii k
  | _ => false

/-- One or more digits and nothing else, in base ten. -/
def natural (s : Bytes) : Option ℕ :=
  if !s.isEmpty && s.all isDigit then some (s.foldl (fun v d => 10 * v + (d - 48)) 0) else none

/-- `n` or `n/d` with an optional minus in front, `d` not 0, no spaces. -/
def rational (s : Bytes) : Option ℚ :=
  let (sign, s) : ℤ × Bytes := match s with
    | 45 :: t => (-1, t)
    | t => (1, t)
  match s.dropWhile isDigit with
  | [] => (natural s).map fun n => mkRat (sign * n) 1
  | 47 :: t => match natural (s.takeWhile isDigit), natural t with
    | some n, some (d + 1) => some (mkRat (sign * n) (d + 1))
    | _, _ => none
  | _ => none

/-- The spec in these bytes, or `none`. Refused: a key this function does not know at the top level or in `pde`; any
key beside `numerical_flux` in `scheme`; any parameter beside `a`; an unknown name in a formula; `consistent_order_p`
not in `named_claims`; no natural number at `claims.consistent_order`. Read past, without a check: `name`, `test`, the
other named claims and the other entries of `claims`. -/
def readSpec (bytes : Bytes) : Option Spec := do
  let spec ← readJson bytes
  guard (keysWithin ["name", "pde", "params", "scheme", "named_claims", "claims", "test"] spec)
  let pde ← spec.get "pde"
  guard (hasKeys ["flux"] pde)
  let params ← spec.get "params"
  guard (hasKeys ["a"] params)
  let scheme ← spec.get "scheme"
  guard (hasKeys ["numerical_flux"] scheme)
  let named ← match ← spec.get "named_claims" with
    | .arr xs => xs.mapM Json.string
    | _ => none
  guard (named.contains (ascii "consistent_order_p"))
  let order ← match ← (← spec.get "claims").get "consistent_order" with
    | .num s => natural s
    | _ => none
  let a ← rational (← (← params.get "a").string)
  let f ← parse ["u", "a"] (← (← pde.get "flux").string)
  let F ← parse ["uL", "uR", "a", "lam"] (← (← scheme.get "numerical_flux").string)
  some ⟨f, F, a, order⟩

/-! ## Controls: small specs with known answers -/

section Controls

private def file (more pde params scheme named order : List String) : Bytes :=
  (["{"] ++ more ++ ["\"pde\": {"] ++ pde ++ ["}, \"params\": {"] ++ params ++ ["}, \"scheme\": {"] ++ scheme ++
    ["}, \"named_claims\": ["] ++ named ++ ["], \"claims\": {"] ++ order ++ ["}}"]).flatMap ascii

private def f := ["\"flux\": \"a*u\""]
private def a := ["\"a\": \"-3/2\""]
private def F := ["\"numerical_flux\": \"a*uL\""]
private def c := ["\"consistent_order_p\""]
private def o := ["\"consistent_order\": 1"]

example : readSpec (file [] f a F c o) = some ⟨.mul (.var 1) (.var 0), .mul (.var 2) (.var 0), -3/2, 1⟩ := by
  decide +kernel
-- an unknown key at the top level, in `pde`, `params` and `scheme`; no parameter; the same key twice
example : readSpec (file ["\"source\": 1, "] f a F c o) = none := by decide +kernel
example : readSpec (file [] (f ++ [", \"source\": \"u\""]) a F c o) = none := by decide +kernel
example : readSpec (file [] f (a ++ [", \"b\": \"1\""]) F c o) = none := by decide +kernel
example : readSpec (file [] f a (F ++ [", \"update\": \"u0\""]) c o) = none := by decide +kernel
example : readSpec (file [] f [] F c o) = none := by decide +kernel
example : readSpec (file [] f (a ++ [", "] ++ a) F c o) = none := by decide +kernel
-- an unknown name in either formula
example : readSpec (file [] ["\"flux\": \"b*u\""] a F c o) = none := by decide +kernel
example : readSpec (file [] f a ["\"numerical_flux\": \"a*u\""] c o) = none := by decide +kernel
-- the claim not named; its order missing, not a natural number, or a string
example : readSpec (file [] f a F ["\"consistent\""] o) = none := by decide +kernel
example : ["", "\"consistent_order\": 1.5", "\"consistent_order\": -1", "\"consistent_order\": \"1\""].all
    (fun o => (readSpec (file [] f a F c [o])).isNone) = true := by decide +kernel
example : ["", "-", "1/0", "1/", "/2", "1.5", "1 ", "--1", "1/-2", "1/2/3", "x"].all
    (fun s => (rational (ascii s)).isNone) = true := by decide +kernel
example : rational (ascii "433/500") = some (433/500) ∧ rational (ascii "2/4") = some (1/2) := by decide +kernel

end Controls

/-! ## The statement -/

/-- The flux of the PDE `u_t + f(u)_x = 0`. -/
noncomputable def Spec.f (s : Spec) (u : ℝ) : ℝ :=
  s.pdeTree.meaning fun i => if i = 0 then u else s.a

/-- The numerical flux at the step ratio `lam = dt/dx`. -/
noncomputable def Spec.F (s : Spec) (lam uL uR : ℝ) : ℝ :=
  s.fluxTree.meaning fun i => if i = 0 then uL else if i = 1 then uR else if i = 2 then s.a else lam

/-- One step in one cell, from the values in the cell to the left, the cell, and the cell to the right. This is the
update that docs/spec-format.md gives to a declared flux. A definition, not a result. -/
noncomputable def Spec.step (s : Spec) (lam l u r : ℝ) : ℝ := u - lam * (s.F lam u r - s.F lam l u)

/-- **Consistent of order `p`** for `u_t + a u_x = 0`: one step from exact values of a smooth `v` misses the exact
solution `v (x - a lam h)` by at most `C h^(p+1)`, at every point `x` and every mesh width `h`, with a `C` that may
depend on `v`, on the bound of its derivative and on `lam`.

That the PDE of the spec is this one is not part of `Order`; it is the separate fact `∀ u, s.f u = s.a * u`.

`lam = 0` is left out: Lean's `x / 0` is `0`, so a flux that divides by `lam` (Lax-Friedrichs) would there get a step
that is not the limit of its steps. -/
def Order (s : Spec) (p : ℕ) : Prop :=
  ∀ (v : ℝ → ℝ) (M : ℝ), ContDiff ℝ (p+1) v → (∀ x, |iteratedDeriv (p+1) v x| ≤ M) → ∀ lam : ℝ, lam ≠ 0 →
    ∃ C, ∀ h x, 0 < h → |v (x - s.a*lam*h) - s.step lam (v (x-h)) (v x) (v (x+h))| ≤ C * h^(p+1)

end BytesToOrder
