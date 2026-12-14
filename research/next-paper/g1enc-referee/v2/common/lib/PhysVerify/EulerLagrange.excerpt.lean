-- EXCERPT of lean/PhysVerify/EulerLagrange.lean: lines 1-62, 144-177 only (the rest is definitions and proofs these statements do not use), with every proof replaced by `sorry` and every comment removed. Not compilable alone.

-- ---- lean/PhysVerify/EulerLagrange.lean:1-62

import PhysVerify.Deriv
import Mathlib.LinearAlgebra.Matrix.Nondegenerate

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace PhysVerify
open Expr Filter Topology

def timeDir (n : ℕ) : ℕ → Expr := fun j => if j < 2 * n then .var (j + n) else .lit 0

def dt (n : ℕ) (g : Expr) : Expr := g.dir (timeDir n)

def EL (n k : ℕ) (L : Expr) : Expr := .sub (dt n (L.deriv (n + k))) (L.deriv k)

def NoAccel (n : ℕ) (L : Expr) : Prop := ∀ j ∈ L.vars, j < 2 * n ∨ 3 * n ≤ j

-- ---- lean/PhysVerify/EulerLagrange.lean:144-177

def ELSystem (n : ℕ) (L : Expr) (env : ℕ → ℝ) : Prop := ∀ k < n, (EL n k L).eval env = 0

def Claims (cs : List Law) (env : ℕ → ℝ) : Prop := ∀ c ∈ cs, c.Holds env

def DomainOK (n : ℕ) (L : Expr) (env : ℕ → ℝ) : Prop :=
  L.diffOK env ∧ ∀ k < n, (L.deriv (n + k)).diffOK env

def Expr.isZero : Expr → Bool
  | .lit q => q == 0
  | _ => false

def Law.dimOK (ctx : List Dim) (c : Law) : Bool :=
  match c.lhs.dimOf ctx, c.rhs.dimOf ctx with
  | some x, some y => decide (x = y) || c.lhs.isZero || c.rhs.isZero
  | _, _ => false

def dimsOK (ctx : List Dim) (L : Expr) (cs : List Law) : Bool :=
  (L.dimOf ctx).isSome && cs.all (Law.dimOK ctx)

def PhysOK (L : Expr) (cs : List Law) (env : ℕ → ℝ) : Prop :=
  L.physOK env ∧ ∀ c ∈ cs, c.lhs.physOK env ∧ c.rhs.physOK env
