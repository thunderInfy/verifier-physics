/-
The certificate for the energy bound of the chain, and its checker. ChainBoundSound.lean uses it for one rounded round.

A certificate is a list of rational numbers, `ChainNums ℚ`, for a bound N of the number of particles. `check` runs the
evaluator of StepBoundEval.lean ONCE for a bond and ONCE for a particle, whatever N is, and compares numbers. The
conditions are written for any field, so the proofs use them with real numbers (`conds_cast`).

What grows with n is an INPUT of these two evaluations: the bond length after the step, s, has the error
`s0 + s1 sqrt(n+1)`, from the size of the positions. It goes through the slope K of the bond term.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

/-- The springs of a chain: the text of the bond term D, and the coefficients that make this text the D of the family. -/
structure Springs where
  D : Expr
  a₁ : ℚ
  a₂ : ℚ
  a₃ : ℚ
  reads : ReadsSpring D
  hD : ∀ r s : ℝ, D.eval (springEnv r s) = famD (a₁ : ℝ) a₂ a₃ r s

/-- The numbers of a certificate. For all n <= N, with M = sqrt(n+1), and in the 2-norm where it says so:
`h` bounds |h|. `E`: the energy is at most 2 E (1 + 2^-10) before the step, and `Hb` before the last rounding.
`Qb`, `Pb`, `R` bound one bond length, one momentum (also their 2-norm), one iterate. `rho`: the 2-norm of the bond
lengths. `yc + ys M`: error of a position. `s0 + s1 M`: error of a bond length s, and `Sb` bounds |s|. `K`: slope of D in
s, the mean of the two bonds of a particle. `L`: contraction. `lam`, `W`, `cells`: the window of an iterate, see `Shared`.
`slope`, `W2`: the proof of K, see `Slopes`. `res0 + res1 M`: residual of the last
iterate, and `mu` bounds its 2-norm. `dmax`: 2-norm of the error of the bond lengths after the step. `kap` bounds
V'(x)/x, up to a factor 2. `dp`: 2-norm of the error of p'.
The bound of one step is u E (A + B sqrt(n) + C sqrt(n) M). -/
structure ChainNums (F : Type*) where
  (N cells : ℕ) (h E Hb Qb Pb rho rootN R ys yc s0 s1 Sb lam W slope W2 K L res0 res1 mu dmax kap dp A B C : F)

/-- (V(y) - V(x))/(y^2 - x^2). -/
def famC {F : Type*} [Add F] [Mul F] (a₁ a₂ a₃ x y : F) : F :=
  a₁ + a₂ * (x * x + y * y) + a₃ * (x * x * (x * x) + x * x * (y * y) + y * y * (y * y))

lemma cast_famC (a₁ a₂ a₃ q y : ℚ) : ((famC a₁ a₂ a₃ q y : ℚ) : ℝ) = famC (a₁ : ℝ) a₂ a₃ q y := by
  unfold famC; push_cast; rfl

lemma cast_node (Q t : ℚ) (cells : ℕ) : ((node Q cells t : ℚ) : ℝ) = node (Q : ℝ) cells t := by
  unfold node; push_cast; rfl

namespace ChainNums

section conditions

variable {F : Type*} [Field F] [LinearOrder F]

def Signs (c : ChainNums F) (a₁ a₂ a₃ : F) : Prop :=
  (0 < a₁ ∧ 0 ≤ a₂ ∧ 0 ≤ a₃) ∧ (0 ≤ c.h ∧ 0 ≤ c.E ∧ 0 ≤ c.Qb ∧ 0 ≤ c.Pb ∧ 0 ≤ c.rho ∧ 0 ≤ c.rootN) ∧
    (0 ≤ c.ys ∧ 0 ≤ c.yc ∧ 0 ≤ c.s0 ∧ 0 ≤ c.s1) ∧ (0 ≤ c.K ∧ 0 ≤ c.L ∧ c.L < 1) ∧
    0 ≤ c.res0 ∧ 0 ≤ c.res1

/-- The windows from the energy. -/
def Window (c : ChainNums F) (a₁ a₂ a₃ : F) : Prop :=
  2 * c.E * (1 + 1 / 2 ^ 10) + 2 * ((c.Pb + c.mu) * c.mu) ≤ c.Hb ∧ c.Hb < famV a₁ a₂ a₃ c.Qb ∧ 2 * c.Hb ≤ c.Pb ^ 2 ∧
    c.Hb ≤ a₁ * c.rho ^ 2 ∧ (c.N : F) + 1 ≤ c.rootN ^ 2 ∧ c.Pb ≤ c.R

/-- The errors of y and s, and no overflow. 2^-200 stands for the error of a rounded value near zero. -/
def Stretches (c : ChainNums F) : Prop :=
  c.rho ^ 2 / 2 / 2 ^ 106 ≤ c.ys ^ 2 ∧
    1 / 2 ^ 53 * (2 * (c.h * c.R) + 1 / 2 ^ 53 * (c.h * c.R)) + 3 * (1 / 2 ^ 200) ≤ c.yc ∧
    2 * (1 + 1 / 2 ^ 53) * c.yc + 1 / 2 ^ 53 * (c.Qb + 2 * (c.h * c.R)) + 1 / 2 ^ 200 ≤ c.s0 ∧
    2 * (1 + 1 / 2 ^ 53) * c.ys ≤ c.s1 ∧ c.Qb + 2 * (c.h * c.R) + (c.s0 + c.s1 * c.rootN) ≤ c.Sb ∧
    c.rho * c.rootN + c.h * c.R + 1 ≤ 10 ^ 9 ∧ c.Sb ≤ 10 ^ 9 ∧ 3 * c.R ≤ 10 ^ 9

/-- An iterate stays at most `R`: a particle and its two bonds SHARE the energy `Hb` (`particle_shared`). One inequality in one
variable, for the length r of a bond, on `cells` cells of [0, Qb]. A computed s has |s| <= |r| + (Sb - Qb). -/
def Shared (c : ChainNums F) (a₁ a₂ a₃ em : F) : Prop :=
  0 < c.lam ∧ 1 ≤ c.cells ∧
    (∀ k < c.cells, c.h / 2 * famD a₁ a₂ a₃ (node c.Qb c.cells ((k : F) + 1)) (node c.Qb c.cells ((k : F) + 1) + (c.Sb - c.Qb))
      ≤ famV a₁ a₂ a₃ (node c.Qb c.cells (k : F)) / c.lam + c.W) ∧
    c.lam / 2 + c.Hb / c.lam + 2 * c.W + em ≤ c.R

/-- The slopes of D(r, .) at the two bonds of a particle have the sum 2 K at most: the bonds SHARE the energy `Hb`. Again one
inequality in one variable, on the same cells. -/
def Slopes (c : ChainNums F) (a₁ a₂ a₃ : F) : Prop :=
  0 ≤ c.slope ∧ 1 ≤ c.cells ∧
    (∀ k < c.cells, famK a₁ a₂ a₃ (node c.Qb c.cells ((k : F) + 1)) (node c.Qb c.cells ((k : F) + 1) + (c.Sb - c.Qb))
      (node c.Qb c.cells ((k : F) + 1) + (c.Sb - c.Qb)) ≤ c.slope * famV a₁ a₂ a₃ (node c.Qb c.cells (k : F)) + c.W2) ∧
    c.slope * c.Hb + 2 * c.W2 ≤ 2 * c.K

/-- The iteration: `em` is the error of one iterate without the error of s. -/
def Iteration (c : ChainNums F) (a₁ a₂ a₃ : F) (J : ℕ) (em : F) : Prop :=
  1 ≤ J ∧ 0 ≤ em ∧ c.Shared a₁ a₂ a₃ em ∧ c.Slopes a₁ a₂ a₃ ∧ 2 * c.h ^ 2 * c.K ≤ c.L ∧
    (1 - c.L) * (c.L ^ J * (c.h * famD a₁ a₂ a₃ c.Qb c.Sb)) + (1 + c.L) * (em + c.h * c.K * c.s0) ≤ c.res0 * (1 - c.L) ∧
    (1 + c.L) * (c.h * c.K * c.s1) ≤ c.res1 * (1 - c.L) ∧ c.rootN * (c.res0 + c.res1 * c.rootN) ≤ c.mu

/-- The energy: the rounding of p' and of q', and the three terms of the bound. -/
def Energy (c : ChainNums F) (a₁ a₂ a₃ : F) : Prop :=
  2 * (c.rootN * (c.yc + c.ys * c.rootN)) ≤ c.dmax ∧
    famC a₁ a₂ a₃ c.Qb (c.Qb + 2 * (c.yc + c.ys * c.rootN)) ≤ c.kap ∧
    1 / 2 ^ 53 * c.Pb + c.rootN * (1 / 2 ^ 200) ≤ c.dp ∧
    c.Pb * c.dp + c.dp ^ 2 / 2 ≤ c.A * (1 / 2 ^ 53) * c.E ∧
    2 * (c.Pb + c.mu) * c.res0 + c.kap * (2 * c.rho + c.dmax) * (2 * c.yc) ≤ c.B * (1 / 2 ^ 53) * c.E ∧
    2 * (c.Pb + c.mu) * c.res1 + c.kap * (2 * c.rho + c.dmax) * (2 * c.ys) ≤ c.C * (1 / 2 ^ 53) * c.E

def Conds (c : ChainNums F) (a₁ a₂ a₃ : F) (J : ℕ) (em : F) : Prop :=
  c.Signs a₁ a₂ a₃ ∧ c.Window a₁ a₂ a₃ ∧ c.Stretches ∧ c.Iteration a₁ a₂ a₃ J em ∧ c.Energy a₁ a₂ a₃

instance (c : ChainNums F) (a₁ a₂ a₃ : F) (J : ℕ) (em : F) : Decidable (c.Conds a₁ a₂ a₃ J em) := by
  unfold Conds Signs Window Stretches Iteration Shared Slopes Energy; infer_instance

end conditions

/-- The same numbers as real numbers. -/
def real (c : ChainNums ℚ) : ChainNums ℝ :=
  { N := c.N, cells := c.cells, h := c.h, E := c.E, Hb := c.Hb, Qb := c.Qb, Pb := c.Pb, rho := c.rho, rootN := c.rootN, R := c.R
    ys := c.ys, yc := c.yc, s0 := c.s0, s1 := c.s1, Sb := c.Sb, lam := c.lam, W := c.W
    slope := c.slope, W2 := c.W2, K := c.K, L := c.L, res0 := c.res0, res1 := c.res1, mu := c.mu
    dmax := c.dmax, kap := c.kap, dp := c.dp, A := c.A, B := c.B, C := c.C }

lemma conds_cast {c : ChainNums ℚ} {a₁ a₂ a₃ em : ℚ} {J : ℕ} (h : c.Conds a₁ a₂ a₃ J em) :
    c.real.Conds (a₁ : ℝ) a₂ a₃ J em := by
  unfold Conds Signs Window Stretches Iteration Shared Slopes Energy at *
  simp only [← Rat.cast_le (K := ℝ), ← Rat.cast_lt (K := ℝ)] at h
  push_cast [cast_famV, cast_famD, cast_famK, cast_famC, cast_node] at h
  exact h

/-- What the evaluator is told about a bond: r with its error, and s as it was computed. -/
def bond (c : ChainNums ℚ) : ℕ → Option Bd
  | 0 => some ⟨-up c.Qb, up c.Qb, up (1 / 2 ^ 53 * c.Qb + 1 / 2 ^ 200)⟩
  | 6 => some (sym c.Sb)
  | _ => none

/-- What the evaluator is told about a particle: p, h, and the two bond terms, both with the interval `d`. -/
def particle (c : ChainNums ℚ) (d : Bd) : ℕ → Option Bd
  | 1 => some (sym c.Pb)
  | 2 => some (sym c.h)
  | 7 => some d
  | 8 => some d
  | _ => none

/-- **The checker.** Two evaluations and a list of comparisons, for all n <= N at once. -/
def check (S : Springs) (J : ℕ) (c : ChainNums ℚ) : Bool :=
  match evalB c.bond S.D with
  | none => false
  | some d =>
    match evalB (c.particle d) midE with
    | none => false
    | some m => decide (c.Conds S.a₁ S.a₂ S.a₃ J (valQ m.err))

/-- The bound of one step, in units of u E. -/
noncomputable def cn (c : ChainNums ℚ) (n : ℕ) : ℝ := c.A + c.B * √n + c.C * (√n * √(n + 1))

end ChainNums

/-- The energy of a state of the chain program: q_i is variable i, p_i is variable n + i. -/
noncomputable def Springs.H (S : Springs) (n : ℕ) (env : ℕ → ℝ) : ℝ :=
  chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (fun i => env i) (fun i => env (n + i))

end PhysVerify.LagrangianToCode.StepBound
