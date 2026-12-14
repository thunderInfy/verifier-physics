-- lean/PhysVerify/Expr.lean with every proof replaced by `sorry` and every comment removed (see the brief).

import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt

namespace PhysVerify

abbrev Dim := Fin 7 → ℤ

inductive Fn | sin | cos | exp | log
  deriving DecidableEq, Repr

inductive Expr
  | var (i : ℕ)
  | lit (q : ℚ)
  | pi
  | neg (a : Expr)
  | add (a b : Expr)
  | sub (a b : Expr)
  | mul (a b : Expr)
  | div (a b : Expr)
  | powi (a : Expr) (n : ℤ)

  | sqrt (a : Expr)

  | rpow (a : Expr) (q : ℚ)

  | app (f : Fn) (a : Expr)
  deriving Repr

noncomputable def Fn.eval : Fn → ℝ → ℝ
  | .sin => Real.sin
  | .cos => Real.cos
  | .exp => Real.exp
  | .log => Real.log

noncomputable def Expr.eval (env : ℕ → ℝ) : Expr → ℝ
  | .var i => env i
  | .lit q => q
  | .pi => Real.pi
  | .neg a => -a.eval env
  | .add a b => a.eval env + b.eval env
  | .sub a b => a.eval env - b.eval env
  | .mul a b => a.eval env * b.eval env
  | .div a b => a.eval env / b.eval env
  | .powi a n => a.eval env ^ n
  | .sqrt a => Real.sqrt (a.eval env)
  | .rpow a q => a.eval env ^ (q : ℝ)
  | .app f a => f.eval (a.eval env)

def halfDim (d : Dim) : Option Dim :=
  if ∀ i, d i % 2 = 0 then some (fun i => d i / 2) else none

def Expr.dimOf (ctx : List Dim) : Expr → Option Dim
  | .var i => ctx[i]?
  | .lit _ => some 0
  | .pi => some 0
  | .neg a => a.dimOf ctx
  | .add a b | .sub a b =>
      match a.dimOf ctx, b.dimOf ctx with
      | some x, some y => if x = y then some x else none
      | _, _ => none
  | .mul a b =>
      match a.dimOf ctx, b.dimOf ctx with
      | some x, some y => some (x + y)
      | _, _ => none
  | .div a b =>
      match a.dimOf ctx, b.dimOf ctx with
      | some x, some y => some (x - y)
      | _, _ => none
  | .powi a n => (a.dimOf ctx).map (n • ·)
  | .sqrt a => (a.dimOf ctx).bind halfDim
  | .rpow a _ | .app _ a =>
      match a.dimOf ctx with
      | some x => if x = 0 then some 0 else none
      | none => none

noncomputable def scale (s : Fin 7 → ℝ) (d : Dim) : ℝ := ∏ i, s i ^ d i

noncomputable def rescale (s : Fin 7 → ℝ) (ctx : List Dim) (env : ℕ → ℝ) : ℕ → ℝ :=
  fun i => scale s (ctx.getD i 0) * env i

section scale
variable {s : Fin 7 → ℝ} (hs : ∀ i, 0 < s i)
include hs

omit hs in
@[simp] lemma scale_zero : scale s 0 = 1 := by sorry

lemma scale_pos (d : Dim) : 0 < scale s d := by sorry

lemma scale_add (x y : Dim) : scale s (x + y) = scale s x * scale s y := by sorry

lemma scale_sub (x y : Dim) : scale s (x - y) = scale s x / scale s y := by sorry

omit hs in
lemma scale_zsmul (n : ℤ) (x : Dim) : scale s (n • x) = scale s x ^ n := by sorry

end scale

lemma halfDim_spec {d h : Dim} (hd : halfDim d = some h) : d = h + h := by sorry

theorem Expr.eval_rescale {s : Fin 7 → ℝ} (hs : ∀ i, 0 < s i) (ctx : List Dim)
    (env : ℕ → ℝ) : ∀ (e : Expr) (d : Dim), e.dimOf ctx = some d →
      e.eval (rescale s ctx env) = scale s d * e.eval env := by sorry

structure Law where
  lhs : Expr
  rhs : Expr

def Law.Holds (l : Law) (env : ℕ → ℝ) : Prop := l.lhs.eval env = l.rhs.eval env

def Law.UnitCovariant (ctx : List Dim) (l : Law) : Prop :=
  ∀ (env : ℕ → ℝ) (s : Fin 7 → ℝ), (∀ i, 0 < s i) → l.Holds env → l.Holds (rescale s ctx env)

def Law.dimMismatch (ctx : List Dim) (l : Law) : Bool :=
  match l.lhs.dimOf ctx, l.rhs.dimOf ctx with
  | some x, some y => decide (x ≠ y)
  | _, _ => false

noncomputable def probe (k : Fin 7) : Fin 7 → ℝ := fun i => if i = k then 2 else 1

lemma probe_pos (k : Fin 7) : ∀ i, 0 < probe k i := by sorry

lemma scale_probe (k : Fin 7) (d : Dim) : scale (probe k) d = 2 ^ d k := by sorry

theorem Law.dimMismatch_degenerate {ctx : List Dim} {l : Law}
    (h : l.dimMismatch ctx = true) (hc : l.UnitCovariant ctx) (env : ℕ → ℝ)
    (hl : l.Holds env) : l.lhs.eval env = 0 := by sorry

theorem Law.dimMismatch_refutes {ctx : List Dim} {l : Law}
    (h : l.dimMismatch ctx = true) (env : ℕ → ℝ) (hl : l.Holds env)
    (hnz : l.lhs.eval env ≠ 0) : ¬ l.UnitCovariant ctx := by sorry

end PhysVerify
