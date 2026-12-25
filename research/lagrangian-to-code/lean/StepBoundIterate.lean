/-
The family V = a1 q^2 + a2 q^4 + a3 q^6 with a1, a2, a3 >= 0, and one rounded iterate of the energy-keeping step.

  D(q,y) = (V(y) - V(q))/(y - q) = (q + y) (a1 + a2 (q^2 + y^2) + a3 (q^4 + q^2 y^2 + y^4))
  g(m)   = p - (h/2) D(q, q + h m)
  H(q,p) = p^2/2 + V(q)

A program gives four expressions (`Pot`): D and the three coefficients, and the proof that D evaluates to the formula above.
A certificate (`Cert`) is a list of numbers. `Cert.checkIter` runs the evaluator on them. `iterate_sound`: if it returns
`true`, one rounded iterate stays in the ball |m| <= R and is within eta of g(m), and every check of the iterate holds.

This file has no `import` lines: check_step_bound.py puts them in front of it.
Variables of the program: q 0, p 1, h 2, lam 3, w 4, m 5, y 6.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

/-! ### The family. The same formula in rational and in real numbers. -/

def famV {K : Type*} [Add K] [Mul K] (a₁ a₂ a₃ q : K) : K :=
  a₁ * (q * q) + a₂ * (q * q * (q * q)) + a₃ * (q * q * (q * q) * (q * q))

def famD {K : Type*} [Add K] [Mul K] (a₁ a₂ a₃ q y : K) : K :=
  (q + y) * (a₁ + a₂ * (q * q + y * y) + a₃ * (q * q * (q * q) + q * q * (y * y) + y * y * (y * y)))

/-- `(D(q,y) - D(q,z))/(y - z)`. -/
def famK {K : Type*} [Add K] [Mul K] (a₁ a₂ a₃ q y z : K) : K :=
  a₁ + a₂ * (q * q + q * (y + z) + (y * y + y * z + z * z))
    + a₃ * (q * q * (q * q) + q * q * (q * (y + z)) + q * q * (y * y + y * z + z * z)
      + q * (y * y * y + y * y * z + y * (z * z) + z * z * z)
      + (y * y * (y * y) + y * y * (y * z) + y * y * (z * z) + y * z * (z * z) + z * z * (z * z)))

noncomputable def famH (a₁ a₂ a₃ q p : ℝ) : ℝ := p ^ 2 / 2 + famV a₁ a₂ a₃ q

noncomputable def famG (a₁ a₂ a₃ h q p m : ℝ) : ℝ := p - h / 2 * famD a₁ a₂ a₃ q (q + h * m)

lemma cast_famV (a₁ a₂ a₃ q : ℚ) : ((famV a₁ a₂ a₃ q : ℚ) : ℝ) = famV (a₁ : ℝ) a₂ a₃ q := by
  unfold famV; push_cast; rfl

lemma cast_famD (a₁ a₂ a₃ q y : ℚ) : ((famD a₁ a₂ a₃ q y : ℚ) : ℝ) = famD (a₁ : ℝ) a₂ a₃ q y := by
  unfold famD; push_cast; rfl

lemma cast_famK (a₁ a₂ a₃ q y z : ℚ) : ((famK a₁ a₂ a₃ q y z : ℚ) : ℝ) = famK (a₁ : ℝ) a₂ a₃ q y z := by
  unfold famK; push_cast; rfl

/-- `D` is the exact difference quotient of `V`, also at `y = q`. -/
theorem famD_mul (a₁ a₂ a₃ q y : ℝ) : famD a₁ a₂ a₃ q y * (y - q) = famV a₁ a₂ a₃ y - famV a₁ a₂ a₃ q := by
  unfold famD famV; ring

/-- **The energy identity**, for any real `m`, solved or not. -/
theorem famH_step (a₁ a₂ a₃ h q p m : ℝ) :
    famH a₁ a₂ a₃ (q + h * m) (2 * m - p) - famH a₁ a₂ a₃ q p = 2 * m * (m - famG a₁ a₂ a₃ h q p m) := by
  unfold famH famG famV famD; ring

theorem famD_sub (a₁ a₂ a₃ q y z : ℝ) :
    famD a₁ a₂ a₃ q y - famD a₁ a₂ a₃ q z = famK a₁ a₂ a₃ q y z * (y - z) := by
  unfold famD famK; ring

/-! ### Sizes -/

section sizes

variable {a₁ a₂ a₃ l₁ l₂ l₃ A₁ A₂ A₃ q y z p Q Y Hb Pb : ℝ}

lemma famV_abs (a₁ a₂ a₃ q : ℝ) : famV a₁ a₂ a₃ |q| = famV a₁ a₂ a₃ q := by
  unfold famV; rw [abs_mul_abs_self]

lemma famV_mono (h₁ : 0 ≤ l₁) (h₂ : 0 ≤ l₂) (h₃ : 0 ≤ l₃) (k₁ : l₁ ≤ a₁) (k₂ : l₂ ≤ a₂) (k₃ : l₃ ≤ a₃)
    (hQ : 0 ≤ Q) (hq : Q ≤ q) : famV l₁ l₂ l₃ Q ≤ famV a₁ a₂ a₃ q := by
  have := h₁.trans k₁; have := h₂.trans k₂; have := h₃.trans k₃
  have hq0 := hQ.trans hq
  unfold famV; gcongr

lemma famV_nonneg (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (q : ℝ) : 0 ≤ famV a₁ a₂ a₃ q := by
  have := mul_self_nonneg q
  unfold famV; positivity

/-- What an energy of at most `Hb` says about `q` and `p`. -/
theorem famH_sizes (h₁ : 0 ≤ l₁) (h₂ : 0 ≤ l₂) (h₃ : 0 ≤ l₃) (k₁ : l₁ ≤ a₁) (k₂ : l₂ ≤ a₂) (k₃ : l₃ ≤ a₃)
    (hQ : 0 ≤ Q) (hP : 0 ≤ Pb) (hV : Hb < famV l₁ l₂ l₃ Q) (hb : 2 * Hb ≤ Pb * Pb)
    (hH : famH a₁ a₂ a₃ q p ≤ Hb) : |q| ≤ Q ∧ |p| ≤ Pb := by
  unfold famH at hH
  constructor
  · by_contra hq
    have := famV_mono h₁ h₂ h₃ k₁ k₂ k₃ hQ (not_le.mp hq).le
    rw [famV_abs] at this
    nlinarith [sq_nonneg p]
  · have := famV_nonneg (h₁.trans k₁) (h₂.trans k₂) (h₃.trans k₃) q
    exact abs_le_of_sq_le_sq (by nlinarith) hP

/-- `|D|` is at most `D` at the bounds. -/
theorem famD_le (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (k₁ : a₁ ≤ A₁) (k₂ : a₂ ≤ A₂) (k₃ : a₃ ≤ A₃)
    (hq : |q| ≤ Q) (hy : |y| ≤ Y) : |famD a₁ a₂ a₃ q y| ≤ famD A₁ A₂ A₃ Q Y := by
  have hQ := (abs_nonneg q).trans hq; have hY := (abs_nonneg y).trans hy
  have := h₁.trans k₁; have := h₂.trans k₂; have := h₃.trans k₃
  have hq2 : q * q ≤ Q * Q := by rw [← abs_mul_abs_self]; gcongr
  have hy2 : y * y ≤ Y * Y := by rw [← abs_mul_abs_self]; gcongr
  have q0 := mul_self_nonneg q; have y0 := mul_self_nonneg y
  have h : |q + y| ≤ Q + Y := (abs_add_le _ _).trans (add_le_add hq hy)
  unfold famD
  rw [abs_mul, abs_of_nonneg (show 0 ≤ a₁ + a₂ * (q * q + y * y)
    + a₃ * (q * q * (q * q) + q * q * (y * y) + y * y * (y * y)) by positivity)]
  gcongr

lemma abs_mul_le {x x' X X' : ℝ} (h : |x| ≤ X) (h' : |x'| ≤ X') : |x * x'| ≤ X * X' := by
  rw [abs_mul]; exact mul_le_mul h h' (abs_nonneg _) ((abs_nonneg _).trans h)

lemma abs_add_le' {x x' X X' : ℝ} (h : |x| ≤ X) (h' : |x'| ≤ X') : |x + x'| ≤ X + X' :=
  (abs_add_le _ _).trans (add_le_add h h')

theorem famK_le (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (k₁ : a₁ ≤ A₁) (k₂ : a₂ ≤ A₂) (k₃ : a₃ ≤ A₃)
    (hq : |q| ≤ Q) (hy : |y| ≤ Y) (hz : |z| ≤ Y) : |famK a₁ a₂ a₃ q y z| ≤ famK A₁ A₂ A₃ Q Y Y := by
  rw [← abs_of_nonneg h₁] at k₁; rw [← abs_of_nonneg h₂] at k₂; rw [← abs_of_nonneg h₃] at k₃
  unfold famK
  repeat' first | assumption | apply abs_add_le' | apply abs_mul_le

end sizes

/-! ### Programs -/

/-- `y := q + h*m` -/
def yE : Expr := .add (.var 0) (.mul (.var 2) (.var 5))

/-- `p - (0.5*h)*D` -/
def mE (D : Expr) : Expr := .sub (.var 1) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var 2)) D)

/-- One iteration, `y := q + h*m ;  m := p - (0.5*h)*D`. -/
def iter (D : Expr) : Prog := [(6, yE), (5, mE D)]

/-- What a program has to give: the text of its `D`, and coefficients that make this text the `D` of the family. -/
structure Pot where
  D : Expr
  a₁ : Expr
  a₂ : Expr
  a₃ : Expr
  hD : ∀ env, D.eval env = famD (a₁.eval env) (a₂.eval env) (a₃.eval env) (env 0) (env 6)

/-- The numbers of a certificate. The script StepBoundGen.py proposes them. -/
structure Cert where
  /-- Windows of `h`, `lam` and `w`, in units of 2^-80. A program that does not read `lam` or `w` has no window for it. -/
  h : ℤ × ℤ
  lam : Option (ℤ × ℤ)
  w : Option (ℤ × ℤ)
  /-- The energy window is [E, 2 E]. -/
  E : ℚ
  /-- A little more than Hmax = 2 E (1 + 2^-10). -/
  Hb : ℚ
  /-- Bounds of |q|, |p| and |m|. -/
  Qb : ℚ
  Pb : ℚ
  R : ℚ
  /-- Error of one iterate. -/
  eta : ℚ
  /-- Contraction, and the residual that is left after many iterations. -/
  L : ℚ
  S0 : ℚ
  /-- Residual after the last iteration. -/
  rho : ℚ
  /-- Errors of the last two assignments. -/
  dq : ℚ
  dp : ℚ
  /-- The energy changes by at most `c u E`. -/
  c : ℚ
  /-- The number of steps for which `N c u E` is below the margin. -/
  N : ℕ

/-- A rational, rounded up to units of 2^-80. -/
def up (q : ℚ) : ℤ := q.num * 2 ^ 80 / q.den + 1

lemma le_val_up (q : ℚ) : (q : ℝ) ≤ val (up q) := by
  have h := le_div_add_one (q.num * 2 ^ 80) (d := q.den) (by exact_mod_cast q.den_pos)
  unfold val up
  rw [le_div_iff₀ (by positivity), Rat.cast_def]
  refine le_trans (le_of_eq ?_) h
  push_cast; ring

/-- The number that an integer stands for, as a rational. -/
def valQ (n : ℤ) : ℚ := n / 2 ^ 80

lemma cast_valQ (n : ℤ) : ((valQ n : ℚ) : ℝ) = val n := by unfold valQ val; push_cast; rfl

/-- The interval [-q, q]. -/
def sym (q : ℚ) : Bd := ⟨-up q, up q, 0⟩

namespace Cert

/-- Bounds of the parameters. -/
def box (c : Cert) : ℕ → Option Bd
  | 2 => some ⟨c.h.1, c.h.2, 0⟩
  | 3 => c.lam.map fun r => ⟨r.1, r.2, 0⟩
  | 4 => c.w.map fun r => ⟨r.1, r.2, 0⟩
  | _ => none

/-- Bounds of all variables that an iterate reads. There is none for `y`: the iterate computes it first. -/
def ball (c : Cert) : ℕ → Option Bd
  | 0 => some (sym c.Qb)
  | 1 => some (sym c.Pb)
  | 5 => some (sym c.R)
  | i => c.box i

/-- The parameters of a state are in the windows. -/
def InBox (c : Cert) (env : ℕ → ℝ) : Prop :=
  (val c.h.1 ≤ env 2 ∧ env 2 ≤ val c.h.2) ∧ (∀ r ∈ c.lam, val r.1 ≤ env 3 ∧ env 3 ≤ val r.2) ∧
    (∀ r ∈ c.w, val r.1 ≤ env 4 ∧ env 4 ≤ val r.2)

/-- **The calculation for one iterate**: the evaluator gives a value of size at most R, with an error of at most eta. -/
def checkIter (P : Pot) (c : Cert) : Bool :=
  match execB (iter P.D) c.ball with
  | some B =>
    match B 5 with
    | some m => decide (valQ (m.size + m.err) ≤ c.R ∧ valQ m.err ≤ c.eta)
    | none => false
  | none => false

end Cert

lemma sym_holds {q : ℚ} {x : ℝ} (h : |x| ≤ q) : (sym q).Holds x x := by
  have := h.trans (le_val_up q)
  rw [abs_le] at this
  exact ⟨by simpa only [sym, val_neg] using this.1, this.2, by simp [sym, val]⟩

lemma point_holds {l r : ℤ} {x : ℝ} (h : val l ≤ x ∧ x ≤ val r) : (Bd.mk l r 0).Holds x x :=
  ⟨h.1, h.2, by simp [val]⟩

lemma Cert.InBox.within {c : Cert} {env : ℕ → ℝ} (h : c.InBox env) : Within c.box env env := by
  intro i b hb
  match i, hb with
  | 2, hb => cases Option.some.inj hb; exact point_holds h.1
  | 3, hb => obtain ⟨r, hr, rfl⟩ := Option.map_eq_some_iff.mp hb; exact point_holds (h.2.1 r hr)
  | 4, hb => obtain ⟨r, hr, rfl⟩ := Option.map_eq_some_iff.mp hb; exact point_holds (h.2.2 r hr)

lemma Cert.InBox.ball {c : Cert} {env : ℕ → ℝ} (h : c.InBox env) (h0 : |env 0| ≤ c.Qb) (h1 : |env 1| ≤ c.Pb)
    (h5 : |env 5| ≤ c.R) : Within c.ball env env := by
  intro i b hb
  match i, hb with
  | 0, hb => cases Option.some.inj hb; exact sym_holds h0
  | 1, hb => cases Option.some.inj hb; exact sym_holds h1
  | 5, hb => cases Option.some.inj hb; exact sym_holds h5
  | 2, hb => exact h.within 2 b hb
  | 3, hb => exact h.within 3 b hb
  | 4, hb => exact h.within 4 b hb

/-! ### One iterate -/

/-- The coefficients read only the parameters. -/
lemma coef_eq {c : Cert} {e : Expr} {b : Bd} (h : evalB c.box e = some b) {env env' : ℕ → ℝ}
    (hp : ∀ i ∈ ({2, 3, 4} : Set ℕ), env i = env' i) : e.eval env = e.eval env' :=
  evalB_congr (fun i hi => by
    match i, hi with
    | 2, _ => exact hp 2 (by simp)
    | 3, _ => exact hp 3 (by simp)
    | 4, _ => exact hp 4 (by simp)) e h

/-- The exact value of one iterate is `g(m)`. -/
lemma exec_iter (P : Pot) (env : ℕ → ℝ) (h₁ : ∀ y, P.a₁.eval (Function.update env 6 y) = P.a₁.eval env)
    (h₂ : ∀ y, P.a₂.eval (Function.update env 6 y) = P.a₂.eval env)
    (h₃ : ∀ y, P.a₃.eval (Function.update env 6 y) = P.a₃.eval env) :
    exec (iter P.D) env 5
      = famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (env 5) := by
  simp only [iter, exec_cons, exec_nil, Function.update_self, mE, yE, Expr.eval, P.hD, h₁, h₂, h₃, famG]
  simp
  exact Or.inl (by ring)

/-- **One rounded iterate**, for every state in the ball and in the windows. -/
theorem iterate_sound {P : Pot} {c : Cert} (hc : c.checkIter P = true) {b₁ b₂ b₃ : Bd}
    (h₁ : evalB c.box P.a₁ = some b₁) (h₂ : evalB c.box P.a₂ = some b₂) (h₃ : evalB c.box P.a₃ = some b₃)
    {env env' : ℕ → ℝ} {t : List Check} (hbox : c.InBox env) (h0 : |env 0| ≤ c.Qb) (h1 : |env 1| ≤ c.Pb)
    (h5 : |env 5| ≤ c.R) (r : RExec (iter P.D) env env' t) :
    |env' 5| ≤ c.R ∧
      |env' 5 - famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (env 5)| ≤ c.eta ∧
      AllOk t := by
  unfold Cert.checkIter at hc
  split at hc
  next B hB =>
    split at hc
    next m hm =>
      obtain ⟨w, o⟩ := execB_sound _ (hbox.ball h0 h1 h5) hB r
      have up6 : ∀ (y : ℝ) (i : ℕ), i ∈ ({2, 3, 4} : Set ℕ) → Function.update env 6 y i = env i := by
        rintro y i (rfl | rfl | rfl) <;> simp
      have k := w 5 m hm
      rw [exec_iter P env (fun y => coef_eq h₁ (up6 y)) (fun y => coef_eq h₂ (up6 y))
        (fun y => coef_eq h₃ (up6 y))] at k
      obtain ⟨c₁, c₂⟩ := of_decide_eq_true hc
      have c₁ : val (m.size + m.err) ≤ c.R := by rw [← cast_valQ]; exact_mod_cast c₁
      have c₂ : val m.err ≤ c.eta := by rw [← cast_valQ]; exact_mod_cast c₂
      rw [val_add] at c₁
      have := Bd.abs_le k.1 k.2.1
      have a := abs_add_le (env' 5 - famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (env 5))
        (famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (env 5))
      rw [sub_add_cancel] at a
      exact ⟨by linarith [k.2.2], k.2.2.trans c₂, o⟩
    next => simp at hc
  next => simp at hc

end PhysVerify.LagrangianToCode.StepBound
