/-
The energy drift of the quartic oscillator program in binary64.

`quarticProg 18` (QuarticStep.lean) runs with every operation rounded to a nearest binary64 number (`RExec`), and the
energy H = p^2/2 + w^2 q^2/2 + lam q^4/4 is evaluated exactly on the computed states.

How the proof goes. With u = 2^-53 and P = sqrt (2 H):
  one rounded iterate is g(m) + e with |e| <= 6.5 u P, and stays in the ball |m| <= 1.5 P       (`iter_step`)
  the residual after 18 of them is at most (8^-18 / 2 + 9/7 * 6.5 u) P, which moves H by 52 u H   (`iters`)
  the last roundings of q and p move H by at most 6.2 u H                                         (`energy_perturb`)
so one step moves H by at most 60 u H (`step_energy`), and N steps by at most 64 N u H(z_0) = N 2^-47 H(z_0).
Subnormal results are covered by the additive 2^-1075 of `IsNearest.abs_sub_le`.

This file has no `import` lines: check_quartic.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.QuarticRounding

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding PhysVerify.LagrangianToCode.Quartic

/-! ### Rounding -/

/-- One rounding on top of an error `E * u`, for an exact value of size at most `M` (which may be 0). -/
lemma rd {x y x₀ E M : ℝ} (hn : IsNearest x y) (hx : |x - x₀| ≤ E * u) (hM : |x₀| ≤ M)
    (hF : M + E ≤ 10 ^ 8) :
    |y - x₀| ≤ (E + M + E / 10 ^ 15 + 1 / 10 ^ 12) * u ∧ NoOverflow x := by
  have hu := u_pos
  have hE : 0 ≤ E := nonneg_of_mul_nonneg_left ((abs_nonneg _).trans hx) hu
  have hEu : E * u ≤ E / 10 ^ 15 := by
    calc E * u ≤ E * (1 / 10 ^ 15) := mul_le_mul_of_nonneg_left u_le hE
      _ = _ := by ring
  have hxa : |x| ≤ M + E / 10 ^ 15 := by
    have := abs_add_le (x - x₀) x₀
    rw [sub_add_cancel] at this; linarith
  have h1 : |y - x| ≤ u * (|x| + 1 / 10 ^ 12) := by
    have h : |y - x| ≤ u * |x| + (2 : ℝ) ^ (-1075 : ℤ) := hn.abs_sub_le
    have h' := eta_le
    generalize (2 : ℝ) ^ (-1075 : ℤ) = η at h h'
    linarith
  have h2 : u * (|x| + 1 / 10 ^ 12) ≤ u * (M + E / 10 ^ 15 + 1 / 10 ^ 12) :=
    mul_le_mul_of_nonneg_left (by linarith) hu.le
  refine ⟨?_, noOverflow_of_le (by linarith)⟩
  have := abs_sub_le y x x₀
  calc |y - x₀| ≤ u * (M + E / 10 ^ 15 + 1 / 10 ^ 12) + E * u := by linarith
    _ = _ := by ring

/-- A rounded operation on exact operands. -/
lemma rd0 {x y M : ℝ} (hn : IsNearest x y) (hM : |x| ≤ M) (hF : M ≤ 10 ^ 8) :
    |y - x| ≤ (M + 1 / 10 ^ 12) * u ∧ NoOverflow x := by
  obtain ⟨h, o⟩ := rd (x₀ := x) (E := 0) hn (by simp) hM (by linarith)
  exact ⟨weaken h (by linarith), o⟩

lemma add_err {a a₀ b b₀ Ea Eb : ℝ} (ha : |a - a₀| ≤ Ea * u) (hb : |b - b₀| ≤ Eb * u) :
    |a + b - (a₀ + b₀)| ≤ (Ea + Eb) * u := by
  rw [show a + b - (a₀ + b₀) = (a - a₀) + (b - b₀) by ring]
  have := abs_add_le (a - a₀) (b - b₀)
  linarith

/-- Twice a number of the format is in the format. -/
lemma two_mul_mem_F64 {x : ℝ} (hx : x ∈ F64) : 2 * x ∈ F64 := by
  obtain ⟨m, e, hm, he, rfl⟩ := hx
  exact ⟨m, e + 1, hm, by omega, by rw [zpow_add₀ two_ne_zero, zpow_one]; ring⟩

lemma eval_half {env : ℕ → ℝ} {y : ℝ} {t : List Check} (h : REval env (.lit ((1 : ℚ) / 2)) y t) :
    y = 1 / 2 ∧ AllOk t := by
  obtain ⟨-, -, hn, rfl⟩ := h
  have e : ((((1 : ℚ) / 2).num : ℝ) / (((1 : ℚ) / 2).den : ℝ)) = 1 / 2 := by norm_num
  have d : ((((1 : ℚ) / 2).den : ℝ)) ≠ 0 := by norm_num
  rw [e] at hn ⊢
  exact ⟨hn.eq_of_mem ⟨1, -1, by norm_num, by norm_num, by norm_num [zpow_neg]⟩,
    allOk_div d (noOverflow_of_le (by norm_num))⟩

lemma eval_quarter {env : ℕ → ℝ} {y : ℝ} {t : List Check} (h : REval env (.lit ((1 : ℚ) / 4)) y t) :
    y = 1 / 4 ∧ AllOk t := by
  obtain ⟨-, -, hn, rfl⟩ := h
  have e : ((((1 : ℚ) / 4).num : ℝ) / (((1 : ℚ) / 4).den : ℝ)) = 1 / 4 := by norm_num
  have d : ((((1 : ℚ) / 4).den : ℝ)) ≠ 0 := by norm_num
  rw [e] at hn ⊢
  exact ⟨hn.eq_of_mem ⟨1, -2, by norm_num, by norm_num, by norm_num [zpow_neg]⟩,
    allOk_div d (noOverflow_of_le (by norm_num))⟩

lemma eval_two {env : ℕ → ℝ} {y : ℝ} {t : List Check} (h : REval env (.lit (2 : ℚ)) y t) :
    y = 2 ∧ AllOk t := by
  obtain ⟨-, -, hn, rfl⟩ := h
  have e : (((2 : ℚ).num : ℝ) / ((2 : ℚ).den : ℝ)) = 2 := by norm_num
  rw [e] at hn ⊢
  exact ⟨hn.eq_of_mem (by simpa using intCast_mem_F64 (m := 2) (by norm_num)),
    allOk_div (by norm_num) (noOverflow_of_le (by norm_num))⟩

/-- A run of `a ++ b` is a run of `a` followed by a run of `b`. -/
lemma rexec_append {a b : Prog} : ∀ {env env' : ℕ → ℝ} {t : List Check}, RExec (a ++ b) env env' t →
    ∃ mid ta tb, RExec a env mid ta ∧ RExec b mid env' tb ∧ t = ta ++ tb := by
  induction a with
  | nil => exact fun {env env' t} h => ⟨env, [], t, ⟨rfl, rfl⟩, h, rfl⟩
  | cons s a ih =>
    obtain ⟨x, e⟩ := s
    rintro env env' t ⟨y, t₁, t₂, h₁, h₂, rfl⟩
    obtain ⟨mid, ta, tb, ha, hb, rfl⟩ := ih h₂
    exact ⟨mid, t₁ ++ ta, tb, ⟨y, t₁, ta, h₁, ha, rfl⟩, hb, (List.append_assoc ..).symm⟩

/-! ### The force, operation by operation -/

/-- `c := 0.5*(w*w) + (0.25*lam)*(q*q + y*y)`, operation by operation, with `Q` and `Y` bounds of `|q|` and `|y|`. -/
lemma coef_err {lam w q y Q Y ww d k qq yy r e c : ℝ} (l0 : 0 ≤ lam) (l1 : lam ≤ 4) (w0 : 1 / 16 ≤ w ^ 2)
    (w1 : w ^ 2 ≤ 4) (hQ : Q ^ 2 ≤ 65) (hY : Y ^ 2 ≤ 73) (hY' : 1 / 10 ^ 5 ≤ Y ^ 2) (hqq : |q * q| ≤ Q ^ 2)
    (hyy : |y * y| ≤ Y ^ 2) (n₃ : IsNearest (w * w) ww) (n₄ : IsNearest (1 / 2 * ww) d)
    (n₅ : IsNearest (1 / 4 * lam) k) (n₆ : IsNearest (q * q) qq) (n₇ : IsNearest (y * y) yy)
    (n₈ : IsNearest (qq + yy) r) (n₉ : IsNearest (k * r) e) (n₁₀ : IsNearest (d + e) c) :
    |c - (w ^ 2 / 2 + 1 / 4 * lam * (q * q + y * y))|
        ≤ (3.002 * (w ^ 2 / 2) + 5.003 * (lam / 4 * (Q ^ 2 + Y ^ 2))) * u ∧
      |w ^ 2 / 2 + 1 / 4 * lam * (q * q + y * y)| ≤ w ^ 2 / 2 + lam / 4 * (Q ^ 2 + Y ^ 2) ∧
      NoOverflow (w * w) ∧ NoOverflow (1 / 2 * ww) ∧ NoOverflow (1 / 4 * lam) ∧ NoOverflow (q * q) ∧
      NoOverflow (y * y) ∧ NoOverflow (qq + yy) ∧ NoOverflow (k * r) ∧ NoOverflow (d + e) := by
  have hQ0 := sq_nonneg Q
  obtain ⟨e₆, o₆⟩ := rd0 n₆ hqq (by linarith)
  obtain ⟨e₇, o₇⟩ := rd0 n₇ hyy (by linarith)
  have hr : |q * q + y * y| ≤ Q ^ 2 + Y ^ 2 := (abs_add_le _ _).trans (by linarith)
  obtain ⟨e₈, o₈⟩ := rd n₈ (add_err e₆ e₇) hr (by linarith)
  replace e₈ := weaken (E' := 2.001 * (Q ^ 2 + Y ^ 2)) e₈ (by linarith)
  have hS0 : 1 / 10 ^ 5 ≤ Q ^ 2 + Y ^ 2 := by linarith
  have hS1 : Q ^ 2 + Y ^ 2 ≤ 138 := by linarith
  clear e₆ e₇ hqq hyy hQ hY hY' hQ0
  generalize Q ^ 2 + Y ^ 2 = S at *
  have hww : |w * w| ≤ w ^ 2 := by rw [← sq, abs_of_nonneg (sq_nonneg w)]
  obtain ⟨e₃, o₃⟩ := rd0 n₃ hww (by linarith)
  have e₃' : |1 / 2 * ww - w ^ 2 / 2| ≤ ((w ^ 2 + 1 / 10 ^ 12) / 2) * u := by
    rw [show 1 / 2 * ww - w ^ 2 / 2 = (ww - w * w) / 2 by ring, abs_div, abs_two]; linarith
  have hW : |w ^ 2 / 2| ≤ w ^ 2 / 2 := (abs_of_nonneg (by linarith)).le
  obtain ⟨e₄, o₄⟩ := rd n₄ e₃' hW (by linarith)
  replace e₄ := weaken (E' := 2.001 * (w ^ 2 / 2)) e₄ (by linarith)
  clear e₃ e₃' hww
  have hk : |1 / 4 * lam| ≤ lam / 4 := by rw [abs_of_nonneg (by linarith)]; linarith
  obtain ⟨e₅, o₅⟩ := rd0 n₅ hk (by linarith)
  have hB0 : 0 ≤ lam / 4 * S := mul_nonneg (by linarith) (by linarith)
  have hB1 : lam / 4 * S ≤ 1 * S := mul_le_mul_of_nonneg_right (by linarith) (by linarith)
  have hle : |1 / 4 * lam * (q * q + y * y)| ≤ lam / 4 * S := by
    rw [abs_mul]; exact mul_le_mul hk hr (abs_nonneg _) (by linarith)
  obtain ⟨e₉, o₉⟩ := rd (E := 3.002 * (lam / 4 * S) + 1 / 10 ^ 9) n₉
    (weaken (mul_err e₅ e₈ hk hr (by linarith) (by linarith)) (by linarith)) hle (by linarith)
  clear e₅ e₈ hk hr
  have hc := (abs_add_le (w ^ 2 / 2) (1 / 4 * lam * (q * q + y * y))).trans (add_le_add hW hle)
  obtain ⟨e₁₀, o₁₀⟩ := rd n₁₀ (add_err e₄ e₉) hc (by linarith)
  exact ⟨weaken e₁₀ (by linarith), hc, o₃, o₄, o₅, o₆, o₇, o₈, o₉, o₁₀⟩

/-- `f := (0.5*h)*((q + y)*c)`, where `c` is `C` with the error of `coef_err`. -/
lemma prod_err {h q y T W B C a s c b f : ℝ} (h0 : 0 ≤ h) (h1 : h ≤ 1 / 8) (hT0 : 0.19 / 32 ≤ T) (hT1 : T ≤ 17)
    (hW0 : 1 / 32 ≤ W) (hB0 : 0 ≤ B) (hTW : T * W ≤ 5) (hTB : T * B ≤ 11) (hs : |q + y| ≤ T) (hC : |C| ≤ W + B)
    (hc : |c - C| ≤ (3.002 * W + 5.003 * B) * u) (n₁ : IsNearest (1 / 2 * h) a) (n₂ : IsNearest (q + y) s)
    (n₁₁ : IsNearest (s * c) b) (n₁₂ : IsNearest (a * b) f) :
    |f - 1 / 2 * h * ((q + y) * C)| ≤ (1 / 16 * (7.006 * (T * W) + 9.007 * (T * B))) * u ∧
      |1 / 2 * h * ((q + y) * C)| ≤ 1 / 16 * (T * W + T * B) ∧
      NoOverflow (1 / 2 * h) ∧ NoOverflow (q + y) ∧ NoOverflow (s * c) ∧ NoOverflow (a * b) := by
  have hTW0 : T * (1 / 32) ≤ T * W := mul_le_mul_of_nonneg_left hW0 (by linarith)
  have hTB0 : 0 ≤ T * B := mul_nonneg (by linarith) hB0
  obtain ⟨e₂, o₂⟩ := rd0 n₂ hs (by linarith)
  replace e₂ := weaken (E' := 1.0001 * T) e₂ (by linarith)
  have hv : |(q + y) * C| ≤ T * W + T * B := by
    rw [abs_mul, ← mul_add]; exact mul_le_mul hs hC (abs_nonneg _) (by linarith)
  obtain ⟨e₁₁, o₁₁⟩ := rd (E := 4.003 * (T * W) + 6.004 * (T * B)) n₁₁
    (weaken (mul_err e₂ hc hs hC (by linarith) (by linarith)) (by linarith)) hv (by linarith)
  replace e₁₁ := weaken (E' := 5.004 * (T * W) + 7.005 * (T * B)) e₁₁ (by linarith)
  have hh : |1 / 2 * h| ≤ 1 / 16 := by rw [abs_of_nonneg (by linarith)]; linarith
  obtain ⟨e₁, o₁⟩ := rd0 n₁ hh (by norm_num)
  have hf : |1 / 2 * h * ((q + y) * C)| ≤ 1 / 16 * (T * W + T * B) := by
    rw [abs_mul]; exact mul_le_mul hh hv (abs_nonneg _) (by norm_num)
  obtain ⟨e₁₂, o₁₂⟩ := rd (E := 1 / 16 * (6.005 * (T * W) + 8.006 * (T * B))) n₁₂
    (weaken (mul_err e₁ e₁₁ hh hv (by norm_num) (by linarith)) (by linarith)) hf (by linarith)
  exact ⟨weaken e₁₂ (by linarith), hf, o₁, o₂, o₁₁, o₁₂⟩

/-! ### The range -/

/-- The parameters and the state of a step, with `P = sqrt (2 H)`. -/
structure Rng (h lam w q p P : ℝ) : Prop where
  h0 : 0 ≤ h
  h1 : h ≤ 1 / 8
  l0 : 0 ≤ lam
  l1 : lam ≤ 4
  w0 : 1 / 4 ≤ w
  w1 : w ≤ 2
  P0 : 1 / 32 ≤ P
  hP : P ^ 2 = 2 * quarticH lam w q p
  hH : quarticH lam w q p ≤ 2.02

/-- The variables hold these values. -/
structure Vals (env : ℕ → ℝ) (h lam w q p : ℝ) : Prop where
  e0 : env 0 = q
  e1 : env 1 = p
  e2 : env 2 = h
  e3 : env 3 = lam
  e4 : env 4 = w

namespace Rng
variable {h lam w q p P : ℝ} (R : Rng h lam w q p P)
include R

lemma Ppos : 0 ≤ P := by have := R.P0; linarith
lemma wpos : 0 ≤ w := by have := R.w0; linarith

lemma P2 : P ≤ 2.01 := by
  have := R.hP; have := R.hH
  exact le_of_sq_le_sq (by norm_num at *; linarith) (by norm_num)

lemma q4 : |q| ≤ 4 * P := by
  have h1 := (quartic_sizes R.l0 R.Ppos R.hP).2.1
  have := mul_le_mul_of_nonneg_right R.w0 (abs_nonneg q)
  linarith

/-- The two parts of the force, with `Q = |q|` and a bound `Y` on the new position: the sizes that the rounding errors
of the product are proportional to. -/
lemma parts : (|q| + (|q| + 0.19 * P)) * (w ^ 2 / 2) ≤ 2.38 * P ∧
    (|q| + (|q| + 0.19 * P)) * (lam / 4 * (|q| ^ 2 + (|q| + 0.19 * P) ^ 2)) ≤ 5.38 * P := by
  obtain ⟨-, hwq, hq4⟩ := quartic_sizes R.l0 R.Ppos R.hP
  have hw := R.wpos; have hw' := R.w1
  obtain ⟨t, s, ht, hs, rfl, rfl, hts, hs'⟩ :=
    quartic_roots R.l0 R.l1 R.Ppos (by have := R.hP; have := R.hH; linarith) hq4
  have hQ := abs_nonneg q
  generalize |q| = Q at *
  constructor
  · have h1 : w * (w * Q) ≤ 2 * s ^ 2 := by gcongr
    have h2 : 0.095 * (w * w) * s ^ 2 ≤ 0.095 * (2 * 2) * s ^ 2 := by gcongr
    linarith
  · have hY : t * (Q + 0.19 * s ^ 2) ≤ 1.5712 * s := by
      have : 0.19 * s * (t * s) ≤ 0.19 * s * 2.006 := by gcongr
      linarith
    have hY0 : 0 ≤ Q + 0.19 * s ^ 2 := by positivity
    generalize Q + 0.19 * s ^ 2 = Y at *
    have h1 : t * ((t * Q + t * Y) * (((t * Q) ^ 2 + (t * Y) ^ 2) / 4))
        ≤ t * ((1.19 * s + 1.5712 * s) * (((1.19 * s) ^ 2 + (1.5712 * s) ^ 2) / 4)) := by gcongr
    have h2 : 2.6818 * s ^ 2 * (t * s) ≤ 2.6818 * s ^ 2 * 2.006 := by gcongr
    have h3 : 0 ≤ s ^ 2 * (t * s) := by positivity
    have h4 : 0 ≤ s ^ 2 := by positivity
    calc (Q + Y) * (t ^ 4 / 4 * (Q ^ 2 + Y ^ 2))
        = t * ((t * Q + t * Y) * (((t * Q) ^ 2 + (t * Y) ^ 2) / 4)) := by ring
      _ ≤ _ := h1
      _ ≤ 5.38 * s ^ 2 := by linarith

/-- The effect of the rounding error of the new position on the force. -/
lemma slope : (|q| + 0.376 * P) * (w ^ 2 / 2 + lam / 4 * (|q| ^ 2 + 2 * (|q| * (|q| + 0.19 * P))
    + 3 * (|q| + 0.19 * P) ^ 2)) ≤ 14.05 * P := by
  obtain ⟨-, hwq, hq4⟩ := quartic_sizes R.l0 R.Ppos R.hP
  have hw := R.wpos; have hw' := R.w1
  obtain ⟨t, s, ht, hs, rfl, rfl, hts, hs'⟩ :=
    quartic_roots R.l0 R.l1 R.Ppos (by have := R.hP; have := R.hH; linarith) hq4
  have hQ := abs_nonneg q
  generalize |q| = Q at *
  have h1 : w * (w * Q) ≤ 2 * s ^ 2 := by gcongr
  have h2 : 0.188 * (w * w) * s ^ 2 ≤ 0.188 * (2 * 2) * s ^ 2 := by gcongr
  have hts2 : s * (t * s) ≤ s * 2.006 := by gcongr
  have hY : t * (Q + 0.19 * s ^ 2) ≤ 1.5712 * s := by linarith
  have hZ : t * (Q + 0.376 * s ^ 2) ≤ 1.9443 * s := by linarith
  have hY0 : 0 ≤ Q + 0.19 * s ^ 2 := by positivity
  have hZ0 : 0 ≤ Q + 0.376 * s ^ 2 := by positivity
  have h3 : (Q + 0.376 * s ^ 2) * (w ^ 2 / 2) ≤ 1.76 * s ^ 2 := by linarith [sq_nonneg s]
  generalize Q + 0.19 * s ^ 2 = Y at *
  generalize Q + 0.376 * s ^ 2 = Z at *
  have h4 : t * ((t * Z) * (((t * Q) ^ 2 + 2 * ((t * Q) * (t * Y)) + 3 * (t * Y) ^ 2) / 4))
      ≤ t * ((1.9443 * s) * (((1.19 * s) ^ 2 + 2 * ((1.19 * s) * (1.5712 * s))
        + 3 * (1.5712 * s) ^ 2) / 4)) := by gcongr
  have h5 : 6.1065 * s ^ 2 * (t * s) ≤ 6.1065 * s ^ 2 * 2.006 := by gcongr
  have h6 : 0 ≤ s ^ 2 * (t * s) := by positivity
  have h7 : 0 ≤ s ^ 2 := by positivity
  calc Z * (w ^ 2 / 2 + t ^ 4 / 4 * (Q ^ 2 + 2 * (Q * Y) + 3 * Y ^ 2))
      = Z * (w ^ 2 / 2)
        + t * ((t * Z) * (((t * Q) ^ 2 + 2 * ((t * Q) * (t * Y)) + 3 * (t * Y) ^ 2) / 4)) := by ring
    _ ≤ 14.05 * s ^ 2 := by linarith

/-! ### One rounded iterate -/

/-- `x := q + h*m`, for `|m| ≤ 1.5 P`. -/
lemma eval_pos {env : ℕ → ℝ} (V : Vals env h lam w q p) {m y : ℝ} {t : List Check} (h5 : env 5 = m)
    (hm : |m| ≤ 1.5 * P) (H : REval env (.add (.var 0) (.mul (.var 2) (.var 5))) y t) :
    |y - (q + h * m)| ≤ (|q + h * m| + 0.188 * P) * u ∧ AllOk t := by
  obtain ⟨_, _, a, _, ⟨rfl, rfl⟩, ⟨_, _, _, _, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, n₁, rfl⟩, n₂, rfl⟩ := H
  rw [V.e0, V.e2, h5] at *
  have hP := R.P0; have hP2 := R.P2; have hq := R.q4
  have hs : |h * m| ≤ 3 / 16 * P := by
    rw [abs_mul, abs_of_nonneg R.h0]
    have := mul_le_mul R.h1 hm (abs_nonneg _) (by norm_num)
    linarith
  have hy := quartic_position (q := q) R.h0 R.h1 hm
  obtain ⟨e₁, o₁⟩ := rd0 n₁ hs (by linarith)
  obtain ⟨e₂, o₂⟩ := rd (x₀ := q + h * m) n₂
    (by rw [show q + a - (q + h * m) = a - h * m by ring]; exact e₁) le_rfl (by linarith)
  refine ⟨weaken e₂ (by linarith), ?_⟩
  exact allOk_append (allOk_append allOk_nil (allOk_append (allOk_append allOk_nil allOk_nil)
    (allOk_fits o₁))) (allOk_fits o₂)

/-- `m := p - (0.5*h)*((q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y)))`, for a given `y`. -/
lemma eval_force {env : ℕ → ℝ} (V : Vals env h lam w q p) {y m' : ℝ} {t : List Check} (h6 : env 6 = y)
    (hy : |y| ≤ |q| + 0.19 * P)
    (H : REval env (.sub (.var 1) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var 2))
      (.mul (.add (.var 0) (.var 6))
        (.add (.mul (.lit ((1 : ℚ) / 2)) (.mul (.var 4) (.var 4)))
          (.mul (.mul (.lit ((1 : ℚ) / 4)) (.var 3))
            (.add (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6)))))))) m' t) :
    |m' - (p - h / 2 * quarticD lam w q y)| ≤ 5.61 * P * u ∧ AllOk t ∧ m' ∈ F64 := by
  obtain ⟨_, _, f, _, ⟨rfl, rfl⟩, ⟨a, _, b, _, ⟨_, _, _, _, L₁, ⟨rfl, rfl⟩, n₁, rfl⟩,
    ⟨s, _, c, _, ⟨_, _, _, _, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, n₂, rfl⟩,
      ⟨d, _, e, _, ⟨_, _, ww, _, L₂, ⟨_, _, _, _, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, n₃, rfl⟩, n₄, rfl⟩,
        ⟨k, _, r, _, ⟨_, _, _, _, L₃, ⟨rfl, rfl⟩, n₅, rfl⟩,
          ⟨qq, _, yy, _, ⟨_, _, _, _, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, n₆, rfl⟩,
            ⟨_, _, _, _, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, n₇, rfl⟩, n₈, rfl⟩, n₉, rfl⟩, n₁₀, rfl⟩,
      n₁₁, rfl⟩, n₁₂, rfl⟩, n₁₃, rfl⟩ := H
  obtain ⟨rfl, l₁⟩ := eval_half L₁
  obtain ⟨rfl, l₂⟩ := eval_half L₂
  obtain ⟨rfl, l₃⟩ := eval_quarter L₃
  rw [V.e0] at n₂ n₆
  rw [V.e1] at n₁₃
  rw [V.e2] at n₁
  rw [V.e3] at n₅
  rw [V.e4] at n₃
  rw [h6] at n₂ n₇
  have hP := R.P0; have hP2 := R.P2; have hq := R.q4; have h0 := R.h0; have h1 := R.h1
  have hl0 := R.l0; have hl1 := R.l1; have hw0 := R.w0; have hw1 := R.w1
  have hp := (quartic_sizes R.l0 R.Ppos R.hP).1
  obtain ⟨p1, p2⟩ := R.parts
  have hQ := abs_nonneg q
  have hqq : |q * q| = |q| ^ 2 := by rw [abs_mul]; ring
  have hyy : |y * y| ≤ (|q| + 0.19 * P) ^ 2 := by
    rw [abs_mul, ← sq]; exact pow_le_pow_left₀ (abs_nonneg _) hy 2
  have hsum : |q + y| ≤ |q| + (|q| + 0.19 * P) := (abs_add_le _ _).trans (by linarith)
  generalize |q| = Q at *
  obtain ⟨Y, hY⟩ : ∃ Y, Y = Q + 0.19 * P := ⟨_, rfl⟩
  rw [← hY] at p1 p2 hy hyy hsum
  have hYlo : 0.19 / 32 ≤ Y := by linarith
  have hYhi : Y ≤ 8.5 := by linarith
  have hw2 : w ^ 2 ≤ 2 ^ 2 := pow_le_pow_left₀ (by linarith) hw1 2
  have hw2' : (1 / 4) ^ 2 ≤ w ^ 2 := pow_le_pow_left₀ (by norm_num) hw0 2
  have hQ2 : Q ^ 2 ≤ 8.04 ^ 2 := pow_le_pow_left₀ hQ (by linarith) 2
  have hY2 : Y ^ 2 ≤ 8.5 ^ 2 := pow_le_pow_left₀ (by linarith) hYhi 2
  have hY2' : (0.19 / 32) ^ 2 ≤ Y ^ 2 := pow_le_pow_left₀ (by norm_num) hYlo 2
  obtain ⟨e₁₀, hc, o₃, o₄, o₅, o₆, o₇, o₈, o₉, o₁₀⟩ := coef_err hl0 hl1 (by linarith) (by linarith) (by linarith)
    (by linarith) (by linarith) hqq.le hyy n₃ n₄ n₅ n₆ n₇ n₈ n₉ n₁₀
  have hB0 : 0 ≤ lam / 4 * (Q ^ 2 + Y ^ 2) := by positivity
  have hD : p - h / 2 * quarticD lam w q y
      = p - 1 / 2 * h * ((q + y) * (w ^ 2 / 2 + 1 / 4 * lam * (q * q + y * y))) := by
    unfold quarticD; ring
  rw [hD]
  obtain ⟨e₁₂, hf, o₁, o₂, o₁₁, o₁₂⟩ := prod_err h0 h1 (by linarith) (by linarith) (by linarith) hB0
    (by linarith) (by linarith) hsum hc e₁₀ n₁ n₂ n₁₁ n₁₂
  obtain ⟨e₁₃, o₁₃⟩ := rd (M := 1.49 * P)
    (x₀ := p - 1 / 2 * h * ((q + y) * (w ^ 2 / 2 + 1 / 4 * lam * (q * q + y * y)))) n₁₃
    (by rw [sub_sub_sub_cancel_left, abs_sub_comm]; exact e₁₂)
    ((abs_sub _ _).trans (by linarith)) (by linarith)
  refine ⟨weaken e₁₃ (by linarith), ?_, n₁₃.1⟩
  simp only [V.e0, V.e1, V.e2, V.e3, V.e4, h6]
  repeat' apply allOk_append
  all_goals first
    | exact allOk_nil
    | assumption
    | exact allOk_fits (by assumption)

/-- **One rounded iterate** is `g(m) + e` with `|e| ≤ 6.5 u P`. It stays in the ball `|m| ≤ 1.5 P`, no operation
overflows, and the other variables are unchanged. -/
theorem iter_step {env env' : ℕ → ℝ} {t : List Check} (V : Vals env h lam w q p) (hm : |env 5| ≤ 1.5 * P)
    (H : RExec iterStep env env' t) :
    |env' 5 - quarticG h lam w q p (env 5)| ≤ 6.5 * P * u ∧ |env' 5| ≤ 1.5 * P ∧ env' 5 ∈ F64 ∧
      Vals env' h lam w q p ∧ AllOk t := by
  obtain ⟨y, t₁, _, H₁, ⟨m', t₂, _, H₂, ⟨rfl, rfl⟩, rfl⟩, rfl⟩ := H
  generalize hme : env 5 = m at *
  have hu := u_pos; have hP := R.P0; have hq := R.q4
  obtain ⟨e₁, o₁⟩ := R.eval_pos V hme hm H₁
  have hy := quartic_position (q := q) R.h0 R.h1 hm
  replace e₁ := weaken (E' := |q| + 0.376 * P) e₁ (by linarith)
  have hsm : (|q| + 0.376 * P) * u ≤ 1 / 1000 * P := by
    calc (|q| + 0.376 * P) * u ≤ (5 * P) * (1 / 10 ^ 15) :=
          mul_le_mul (by linarith) u_le hu.le (by linarith)
      _ ≤ _ := by linarith
  have hy₁ : |y| ≤ |q| + 0.19 * P := by
    have := abs_add_le (y - (q + h * m)) (q + h * m)
    rw [sub_add_cancel] at this; linarith
  have V₂ : Vals (Function.update env 6 y) h lam w q p :=
    ⟨by simpa using V.e0, by simpa using V.e1, by simpa using V.e2, by simpa using V.e3, by simpa using V.e4⟩
  obtain ⟨e₂, o₂, hF⟩ := R.eval_force V₂ (y := y) (by simp) hy₁ H₂
  -- the error of `y`
  have hy₀ : |q + h * m| ≤ |q| + 0.19 * P := by linarith
  have hd : |h / 2 * quarticD lam w q y - h / 2 * quarticD lam w q (q + h * m)| ≤ 0.88 * P * u := by
    generalize q + h * m = y₀ at *
    have e : h / 2 * quarticD lam w q y - h / 2 * quarticD lam w q y₀ = h / 2 * ((y - y₀) *
        (w ^ 2 / 2 + lam / 4 * (q ^ 2 + (q * y + q * y₀) + (y ^ 2 + y * y₀ + y₀ ^ 2)))) := by
      unfold quarticD; ring
    have hs := R.slope
    have hQ := abs_nonneg q
    have hl := R.l0
    have b : |w ^ 2 / 2 + lam / 4 * (q ^ 2 + (q * y + q * y₀) + (y ^ 2 + y * y₀ + y₀ ^ 2))| ≤
        w ^ 2 / 2 + lam / 4 * (|q| ^ 2 + 2 * (|q| * (|q| + 0.19 * P)) + 3 * (|q| + 0.19 * P) ^ 2) := by
      have i : |q ^ 2 + (q * y + q * y₀) + (y ^ 2 + y * y₀ + y₀ ^ 2)| ≤
          |q| ^ 2 + 2 * (|q| * (|q| + 0.19 * P)) + 3 * (|q| + 0.19 * P) ^ 2 := by
        have j₁ := abs_add_three (q ^ 2) (q * y + q * y₀) (y ^ 2 + y * y₀ + y₀ ^ 2)
        have j₂ := abs_add_le (q * y) (q * y₀)
        have j₃ := abs_add_three (y ^ 2) (y * y₀) (y₀ ^ 2)
        simp only [abs_mul, abs_pow] at j₁ j₂ j₃
        have k₁ : |q| * |y| ≤ |q| * (|q| + 0.19 * P) := by gcongr
        have k₂ : |q| * |y₀| ≤ |q| * (|q| + 0.19 * P) := by gcongr
        have k₃ : |y| ^ 2 ≤ (|q| + 0.19 * P) ^ 2 := by gcongr
        have k₄ : |y₀| ^ 2 ≤ (|q| + 0.19 * P) ^ 2 := by gcongr
        have k₅ : |y| * |y₀| ≤ (|q| + 0.19 * P) ^ 2 := by rw [sq]; gcongr
        linarith
      refine (abs_add_le _ _).trans (add_le_add (abs_of_nonneg (by positivity)).le ?_)
      rw [abs_mul, abs_of_nonneg (by positivity : 0 ≤ lam / 4)]
      gcongr
    rw [e, abs_mul, abs_mul, abs_of_nonneg (by have := R.h0; linarith : 0 ≤ h / 2)]
    have hB0 := (abs_nonneg _).trans b
    calc _ ≤ 0.0625 * (((|q| + 0.376 * P) * u) * (w ^ 2 / 2 + lam / 4 *
          (|q| ^ 2 + 2 * (|q| * (|q| + 0.19 * P)) + 3 * (|q| + 0.19 * P) ^ 2))) := by
          have := R.h1
          gcongr
          linarith
      _ = 1 / 16 * ((|q| + 0.376 * P) * (w ^ 2 / 2 + lam / 4 *
          (|q| ^ 2 + 2 * (|q| * (|q| + 0.19 * P)) + 3 * (|q| + 0.19 * P) ^ 2))) * u := by ring
      _ ≤ 1 / 16 * (14.05 * P) * u := by gcongr
      _ ≤ 0.88 * P * u := mul_le_mul_of_nonneg_right (by linarith) hu.le
  have hg : |m' - quarticG h lam w q p m| ≤ 6.5 * P * u := by
    have e : m' - quarticG h lam w q p m = (m' - (p - h / 2 * quarticD lam w q y)) -
        (h / 2 * quarticD lam w q y - h / 2 * quarticD lam w q (q + h * m)) := by unfold quarticG; ring
    rw [e]
    have := abs_sub (m' - (p - h / 2 * quarticD lam w q y))
      (h / 2 * quarticD lam w q y - h / 2 * quarticD lam w q (q + h * m))
    have : 0 ≤ P * u := by positivity
    linarith
  have hball : |m'| ≤ 1.5 * P := by
    have f := quartic_force_le R.h0 R.h1 R.l0 R.l1 R.wpos R.w1 R.Ppos R.hP R.hH hm
    have hp := (quartic_sizes R.l0 R.Ppos R.hP).1
    have a := abs_sub p (h / 2 * quarticD lam w q (q + h * m))
    have b := abs_add_le (m' - quarticG h lam w q p m) (quarticG h lam w q p m)
    rw [sub_add_cancel] at b
    have c : P * u ≤ P * (1 / 10 ^ 15) := mul_le_mul_of_nonneg_left u_le (by linarith)
    unfold quarticG at *
    linarith
  refine ⟨by simpa using hg, by simpa using hball, by simpa using hF, ?_,
    allOk_append o₁ (allOk_append o₂ allOk_nil)⟩
  exact ⟨by simpa using V.e0, by simpa using V.e1, by simpa using V.e2, by simpa using V.e3,
    by simpa using V.e4⟩

end Rng

/-! ### All iterates -/

/-- `J` rounded iterations: the residual falls by 8 each time, down to the level `9/7 * 6.5 u P` that rounding leaves. -/
lemma Rng.iters {h lam w q p P : ℝ} (R : Rng h lam w q p P) (J : ℕ) :
    ∀ {env env' : ℕ → ℝ} {t : List Check} {ρ : ℝ}, Vals env h lam w q p → |env 5| ≤ 1.5 * P →
      |quarticRho h lam w q p (env 5)| ≤ ρ → RExec (List.replicate J iterStep).flatten env env' t →
      |env' 5| ≤ 1.5 * P ∧
        |quarticRho h lam w q p (env' 5)| ≤ (1 / 8) ^ J * ρ + 9 / 7 * (1 - (1 / 8) ^ J) * (6.5 * P * u) ∧
        (env 5 ∈ F64 ∨ 0 < J → env' 5 ∈ F64) ∧ Vals env' h lam w q p ∧ AllOk t := by
  induction J with
  | zero =>
    rintro env env' t ρ V hm hr ⟨rfl, rfl⟩
    exact ⟨hm, by simpa using hr, fun h => h.resolve_right (lt_irrefl 0), V, allOk_nil⟩
  | succ J ih =>
    intro env env' t ρ V hm hr H
    rw [List.replicate_succ, List.flatten_cons] at H
    obtain ⟨mid, ta, tb, H₁, H₂, rfl⟩ := rexec_append H
    obtain ⟨e, b, f, V', o⟩ := R.iter_step V hm H₁
    have hl := quarticG_lipschitz R.h0 R.h1 R.l0 R.l1 R.wpos R.w1 R.Ppos R.hP R.hH b hm
    have hr' : |quarticRho h lam w q p (mid 5)| ≤ ρ / 8 + 9 / 8 * (6.5 * P * u) := by
      unfold quarticRho at hr ⊢
      have a₁ := abs_sub_le (mid 5) (quarticG h lam w q p (env 5)) (quarticG h lam w q p (mid 5))
      have a₂ := abs_sub_le (mid 5) (quarticG h lam w q p (env 5)) (env 5)
      rw [abs_sub_comm (quarticG h lam w q p (env 5)) (quarticG h lam w q p (mid 5))] at a₁
      rw [abs_sub_comm (quarticG h lam w q p (env 5)) (env 5)] at a₂
      linarith
    obtain ⟨c₁, c₂, c₃, c₄, c₅⟩ := ih V' b hr' H₂
    refine ⟨c₁, c₂.trans (le_of_eq ?_), fun _ => c₃ (Or.inl f), c₄, allOk_append o c₅⟩
    ring

/-! ### The last two roundings -/

/-- Moving `y` by `d` and `p` by `e`, both of the size of a rounding error, moves the energy by this much. -/
lemma energy_perturb {lam w y p P₁ d e A : ℝ} (l0 : 0 ≤ lam) (l1 : lam ≤ 4) (w0 : 1 / 4 ≤ w) (w1 : w ≤ 2)
    (hP₁ : 0 ≤ P₁) (hH : P₁ ^ 2 = 2 * quarticH lam w y p) (h2 : P₁ ^ 2 ≤ 2 * 2.02) (A0 : 0 ≤ A) (A1 : A ≤ 1)
    (hd : |d| ≤ (|y| + A) * u) (he : |e| ≤ (|p| + 1 / 10 ^ 12) * u) :
    |quarticH lam w (y + d) (p + e) - quarticH lam w y p| ≤ (2 * P₁ ^ 2 + 5.39 * (A * P₁) + 1 / 10 ^ 9) * u := by
  have hu := u_pos; have hu' := u_le
  obtain ⟨hp, hwy, hy4⟩ := quartic_sizes l0 hP₁ hH
  have hP2 : P₁ ≤ 2.01 := le_of_sq_le_sq (by norm_num at *; linarith) (by norm_num)
  have hy3 : lam * |y| ^ 3 ≤ 3.382 * P₁ := by
    obtain ⟨t, s, ht, hs, e₁, e₂, hts, hs'⟩ := quartic_roots l0 l1 hP₁ h2 hy4
    rw [e₁, e₂]
    calc t ^ 4 * |y| ^ 3 = t * (t * |y|) ^ 3 := by ring
      _ ≤ t * (1.19 * s) ^ 3 := by gcongr
      _ = 1.685159 * s ^ 2 * (t * s) := by ring
      _ ≤ 1.685159 * s ^ 2 * 2.006 := by gcongr
      _ ≤ 3.382 * s ^ 2 := by linarith [sq_nonneg s]
  have hy1 : w ^ 2 * |y| ≤ 2 * P₁ := by
    calc w ^ 2 * |y| = w * (w * |y|) := by ring
      _ ≤ 2 * P₁ := by gcongr
  have hy : |y| ≤ 8.1 := by
    have := mul_le_mul_of_nonneg_right w0 (abs_nonneg y); linarith
  have hsum : |p| ^ 2 + w ^ 2 * |y| ^ 2 + lam * |y| ^ 4 / 2 = P₁ ^ 2 := by
    rw [hH, sq_abs, sq_abs, show |y| ^ 4 = (|y| ^ 2) ^ 2 by ring, sq_abs]; unfold quarticH; ring
  have key : quarticH lam w (y + d) (p + e) - quarticH lam w y p = p * e + (w ^ 2 * y + lam * y ^ 3) * d
      + (e ^ 2 / 2 + (w ^ 2 / 2 + lam / 4 * (6 * y ^ 2 + 4 * (y * d) + d ^ 2)) * d ^ 2) := by
    unfold quarticH; ring
  have b₁ : |p * e| ≤ |p| * ((|p| + 1 / 10 ^ 12) * u) := by rw [abs_mul]; gcongr
  have b₂ : |(w ^ 2 * y + lam * y ^ 3) * d| ≤ (w ^ 2 * |y| + lam * |y| ^ 3) * ((|y| + A) * u) := by
    rw [abs_mul]
    have : |w ^ 2 * y + lam * y ^ 3| ≤ w ^ 2 * |y| + lam * |y| ^ 3 := by
      refine (abs_add_le _ _).trans (le_of_eq ?_)
      rw [abs_mul, abs_mul, abs_pow y, abs_of_nonneg l0, abs_of_nonneg (sq_nonneg w)]
    gcongr
  -- second order
  have hd' : |d| ≤ 10 * u := hd.trans (mul_le_mul_of_nonneg_right (by linarith) hu.le)
  have he' : |e| ≤ 3 * u := he.trans (mul_le_mul_of_nonneg_right (by linarith) hu.le)
  have hd1 : |d| ≤ 1 := by linarith
  have huu : u * u ≤ 1 / 10 ^ 15 * u := mul_le_mul_of_nonneg_right hu' hu.le
  have hd2 : d ^ 2 ≤ 100 / 10 ^ 15 * u := by
    have : |d| ^ 2 ≤ (10 * u) ^ 2 := by gcongr
    rw [sq_abs] at this; linarith
  have he2 : e ^ 2 ≤ 9 / 10 ^ 15 * u := by
    have : |e| ^ 2 ≤ (3 * u) ^ 2 := by gcongr
    rw [sq_abs] at this; linarith
  have hK : |w ^ 2 / 2 + lam / 4 * (6 * y ^ 2 + 4 * (y * d) + d ^ 2)| ≤ 500 := by
    have c₁ : |y| ^ 2 ≤ 8.1 ^ 2 := by gcongr
    have c₂ : |y * d| ≤ 8.1 * 1 := by rw [abs_mul]; gcongr
    have c₃ : |d| ^ 2 ≤ 1 ^ 2 := by gcongr
    rw [sq_abs] at c₁ c₃
    have c₄ : |6 * y ^ 2 + 4 * (y * d) + d ^ 2| ≤ 450 := by
      have := abs_le.mp c₂
      exact abs_le.mpr ⟨by linarith [sq_nonneg y, sq_nonneg d], by linarith⟩
    have c₅ : w ^ 2 ≤ 2 ^ 2 := by gcongr
    have c₆ : |lam / 4 * (6 * y ^ 2 + 4 * (y * d) + d ^ 2)| ≤ 1 * 450 := by
      rw [abs_mul, abs_of_nonneg (by linarith : 0 ≤ lam / 4)]
      exact mul_le_mul (by linarith) c₄ (abs_nonneg _) (by norm_num)
    have c₇ := abs_add_le (w ^ 2 / 2) (lam / 4 * (6 * y ^ 2 + 4 * (y * d) + d ^ 2))
    rw [abs_of_nonneg (by positivity : 0 ≤ w ^ 2 / 2)] at c₇
    linarith
  have b₃ : |e ^ 2 / 2 + (w ^ 2 / 2 + lam / 4 * (6 * y ^ 2 + 4 * (y * d) + d ^ 2)) * d ^ 2| ≤ 1 / 10 ^ 10 * u := by
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_nonneg (sq_nonneg d), abs_of_nonneg (by positivity : 0 ≤ e ^ 2 / 2)]
    have : |w ^ 2 / 2 + lam / 4 * (6 * y ^ 2 + 4 * (y * d) + d ^ 2)| * d ^ 2 ≤ 500 * (100 / 10 ^ 15 * u) :=
      mul_le_mul hK hd2 (sq_nonneg d) (by norm_num)
    linarith
  have c : A * (w ^ 2 * |y| + lam * |y| ^ 3) ≤ A * (5.382 * P₁) := mul_le_mul_of_nonneg_left (by linarith) A0
  have hAP : 0 ≤ A * P₁ := by positivity
  rw [key]
  calc _ ≤ |p| * ((|p| + 1 / 10 ^ 12) * u) + (w ^ 2 * |y| + lam * |y| ^ 3) * ((|y| + A) * u)
        + 1 / 10 ^ 10 * u := (abs_add_three _ _ _).trans (by linarith)
    _ = (|p| ^ 2 + w ^ 2 * |y| ^ 2 + lam * |y| ^ 4 + A * (w ^ 2 * |y| + lam * |y| ^ 3)
        + 1 / 10 ^ 12 * |p| + 1 / 10 ^ 10) * u := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_right (by linarith) hu.le

/-- `q := q + h*m ; p := 2*m - p`, rounded, against the same in real numbers. `2*m` is exact. -/
lemma Rng.final_step {h lam w q p P m : ℝ} (R : Rng h lam w q p P) {env env' : ℕ → ℝ} {t : List Check}
    (V : Vals env h lam w q p) (h5 : env 5 = m) (hm : |m| ≤ 1.5 * P) (hF : m ∈ F64)
    (H : RExec finalStep env env' t) :
    |env' 0 - (q + h * m)| ≤ (|q + h * m| + 0.188 * P) * u ∧
      |env' 1 - (2 * m - p)| ≤ (|2 * m - p| + 1 / 10 ^ 12) * u ∧ AllOk t := by
  obtain ⟨q', t₁, _, H₁, ⟨p', _, _, ⟨mm, _, _, _, ⟨_, _, _, _, L, ⟨rfl, rfl⟩, n₁, rfl⟩, ⟨rfl, rfl⟩, n₂, rfl⟩,
    ⟨rfl, rfl⟩, rfl⟩, rfl⟩ := H
  obtain ⟨e₁, o₁⟩ := R.eval_pos V h5 hm H₁
  obtain ⟨rfl, l⟩ := eval_two L
  have f₁ : Function.update env 0 q' 1 = p := by simpa using V.e1
  have f₅ : Function.update env 0 q' 5 = m := by simpa using h5
  have hP2 := R.P2
  have hp := (quartic_sizes R.l0 R.Ppos R.hP).1
  have h2m : |2 * m| ≤ 3 * P := by rw [abs_mul, abs_two]; linarith
  rw [f₅] at n₁
  obtain rfl := n₁.eq_of_mem (two_mul_mem_F64 hF)
  rw [f₁] at n₂
  obtain ⟨e₂, o₂⟩ := rd0 n₂ le_rfl ((abs_sub _ _).trans (by linarith))
  refine ⟨by simpa using e₁, by simpa using e₂, ?_⟩
  rw [f₁, f₅]
  have o₃ : NoOverflow (2 * m) := noOverflow_of_le (by linarith)
  exact allOk_append o₁ (allOk_append (allOk_append (allOk_append (allOk_append l allOk_nil)
    (allOk_fits o₃)) allOk_nil |> fun k => allOk_append k (allOk_fits o₂)) allOk_nil)

/-! ### One step -/

/-- The energy of a state of the program: `H = p^2/2 + w^2 q^2/2 + lam q^4/4`, in real numbers. -/
noncomputable def energy (z : ℕ → ℝ) : ℝ := quarticH (z 3) (z 4) (z 0) (z 1)

/-- **One rounded step** changes the exactly evaluated energy by at most `60 u H`, and no operation overflows. -/
theorem step_energy {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 ∈ Set.Icc (0 : ℝ) (1 / 8))
    (hlam : env 3 ∈ Set.Icc (0 : ℝ) 4) (hw : env 4 ∈ Set.Icc (1 / 4 : ℝ) 2)
    (hlo : (2 : ℝ) ^ (-11 : ℤ) ≤ energy env) (hhi : energy env ≤ 2.01)
    (H : RExec (quarticProg 18) env env' t) :
    |energy env' - energy env| ≤ 60 * u * energy env ∧ AllOk t ∧
      env' 2 = env 2 ∧ env' 3 = env 3 ∧ env' 4 = env 4 := by
  have k₂ := H.of_not_mem (j := 2) (by simp [quarticProg, initStep, iterStep, finalStep])
  have k₃ := H.of_not_mem (j := 3) (by simp [quarticProg, initStep, iterStep, finalStep])
  have k₄ := H.of_not_mem (j := 4) (by simp [quarticProg, initStep, iterStep, finalStep])
  suffices h : |energy env' - energy env| ≤ 60 * u * energy env ∧ AllOk t from ⟨h.1, h.2, k₂, k₃, k₄⟩
  unfold energy at *
  rw [k₃, k₄]
  obtain ⟨h, hhe⟩ : ∃ h, env 2 = h := ⟨_, rfl⟩
  obtain ⟨lam, hle⟩ : ∃ lam, env 3 = lam := ⟨_, rfl⟩
  obtain ⟨w, hwe⟩ : ∃ w, env 4 = w := ⟨_, rfl⟩
  obtain ⟨q, hqe⟩ : ∃ q, env 0 = q := ⟨_, rfl⟩
  obtain ⟨p, hpe⟩ : ∃ p, env 1 = p := ⟨_, rfl⟩
  rw [hhe] at hh; rw [hle] at hlam hlo hhi ⊢; rw [hwe] at hw hlo hhi ⊢; rw [hqe, hpe] at hlo hhi ⊢
  have hu := u_pos; have hu' := u_le
  have hlo' : 1 / 2048 ≤ quarticH lam w q p := le_trans (by norm_num [zpow_neg]) hlo
  obtain ⟨P, hPe⟩ : ∃ P, P = √(2 * quarticH lam w q p) := ⟨_, rfl⟩
  have hP : P ^ 2 = 2 * quarticH lam w q p := by rw [hPe]; exact Real.sq_sqrt (by linarith)
  have R : Rng h lam w q p P := ⟨hh.1, hh.2, hlam.1, hlam.2, hw.1, hw.2,
    by rw [hPe]; exact Real.le_sqrt_of_sq_le (by linarith), hP, by linarith⟩
  have hP0 := R.P0; have hP2 := R.P2
  unfold quarticProg at H
  obtain ⟨e₂, t₁₂, t₃, H₁₂, H₃, rfl⟩ := rexec_append H
  obtain ⟨e₁, t₁, t₂, ⟨_, _, _, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, rfl⟩, H₂, rfl⟩ := rexec_append H₁₂
  have V₁ : Vals (Function.update env 5 (env 1)) h lam w q p :=
    ⟨by simpa using hqe, by simpa using hpe, by simpa using hhe, by simpa using hle, by simpa using hwe⟩
  have h5 : Function.update env 5 (env 1) 5 = p := by simpa using hpe
  have hp := (quartic_sizes R.l0 R.Ppos R.hP).1
  have hp' : |p| ≤ 1.5 * P := by linarith
  have hr : |quarticRho h lam w q p p| ≤ P / 2 := by
    have := quartic_force_le R.h0 R.h1 R.l0 R.l1 R.wpos R.w1 R.Ppos R.hP R.hH hp'
    rw [show quarticRho h lam w q p p = h / 2 * quarticD lam w q (q + h * p) by
      unfold quarticRho quarticG; ring]
    linarith
  obtain ⟨hm, hρ, hF, V₂, o₂⟩ := R.iters 18 (ρ := P / 2) V₁ (by rw [h5]; exact hp') (by rw [h5]; exact hr) H₂
  replace hF := hF (Or.inr (by norm_num))
  obtain ⟨m, hme⟩ : ∃ m, e₂ 5 = m := ⟨_, rfl⟩
  rw [hme] at hm hρ hF
  obtain ⟨dq, dp, o₃⟩ := R.final_step V₂ hme hm hF H₃
  refine ⟨?_, allOk_append (allOk_append (allOk_append allOk_nil allOk_nil) o₂) o₃⟩
  -- the residual
  have hPu : 0 ≤ P * u := by positivity
  have hρ' : |quarticRho h lam w q p m| ≤ 8.61 * P * u := by
    have e18 : (1 / 8 : ℝ) ^ 18 = u / 2 := by norm_num [u, zpow_neg]
    rw [e18] at hρ
    have : 0 ≤ u * (P * u) := by positivity
    linarith
  have hid := quarticH_step h lam w q p m
  have s₁ : |quarticH lam w (q + h * m) (2 * m - p) - quarticH lam w q p| ≤ 25.83 * (P ^ 2 * u) := by
    rw [hid, abs_mul, abs_mul, abs_two]
    calc 2 * |m| * |quarticRho h lam w q p m| ≤ 2 * (1.5 * P) * (8.61 * P * u) := by gcongr
      _ = _ := by ring
  -- the last two roundings
  have hP2u : P ^ 2 * u ≤ P ^ 2 * (1 / 10 ^ 15) := mul_le_mul_of_nonneg_left hu' (sq_nonneg P)
  have hPP : 1 / 1024 ≤ P ^ 2 := by linarith
  have s₁' := abs_le.mp s₁
  generalize q + h * m = y₀ at *
  generalize 2 * m - p = p₀ at *
  obtain ⟨P₁, hPe₁⟩ : ∃ P₁, P₁ = √(2 * quarticH lam w y₀ p₀) := ⟨_, rfl⟩
  have hP₁ : P₁ ^ 2 = 2 * quarticH lam w y₀ p₀ := by rw [hPe₁]; exact Real.sq_sqrt (by linarith)
  have hP₁0 : 0 ≤ P₁ := by rw [hPe₁]; exact Real.sqrt_nonneg _
  have hP₁2 : P₁ ^ 2 ≤ 1.0001 * P ^ 2 := by linarith
  have hP₁1 : P₁ ≤ 1.0001 * P := le_of_sq_le_sq (by nlinarith) (by linarith)
  have s₂ := energy_perturb (d := env' 0 - y₀) (e := env' 1 - p₀) (A := 0.188 * P) R.l0 R.l1 R.w0 R.w1 hP₁0 hP₁
    (by linarith) (by linarith) (by linarith) dq dp
  rw [add_sub_cancel, add_sub_cancel] at s₂
  have s₃ : (2 * P₁ ^ 2 + 5.39 * (0.188 * P * P₁) + 1 / 10 ^ 9) * u ≤ 3.1 * (P ^ 2 * u) := by
    have : P * P₁ ≤ P * (1.0001 * P) := mul_le_mul_of_nonneg_left hP₁1 (by linarith)
    calc _ ≤ (3.1 * P ^ 2) * u := mul_le_mul_of_nonneg_right (by linarith) hu.le
      _ = _ := by ring
  have s₄ := abs_sub_le (quarticH lam w (env' 0) (env' 1)) (quarticH lam w y₀ p₀) (quarticH lam w q p)
  have s₅ : 0 ≤ P ^ 2 * u := by positivity
  calc _ ≤ 30 * (P ^ 2 * u) := by linarith
    _ = 60 * u * quarticH lam w q p := by rw [hP]; ring

/-! ### Any number of steps -/

/-- **Energy drift of the binary64 program.** Let `z 0, z 1, ...` be states of the program, each a rounded run from the
one before, with `h ∈ [0, 1/8]`, `lam ∈ [0, 4]`, `w ∈ [1/4, 2]` and `H(z 0) ∈ [2^-10, 2]`. Then for every `N ≤ 2^37`
the exactly evaluated energy has moved by at most `N * 2^-47 * H(z 0)`, and no operation of the `N` steps overflows. -/
theorem quartic_energy_drift (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hh : z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 8)) (hlam : z 0 3 ∈ Set.Icc (0 : ℝ) 4)
    (hw : z 0 4 ∈ Set.Icc (1 / 4 : ℝ) 2) (hH : energy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 2)
    (hrun : ∀ k < N, RExec (quarticProg 18) (z k) (z (k + 1)) (tr k)) (hN : N ≤ 2 ^ 37) :
    |energy (z N) - energy (z 0)| ≤ driftBound N * energy (z 0) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok := by
  suffices h : (z N 2 = z 0 2 ∧ z N 3 = z 0 3 ∧ z N 4 = z 0 4) ∧
      |energy (z N) - energy (z 0)| ≤ driftBound N * energy (z 0) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok from h.2
  obtain ⟨hHlo, hHhi⟩ := hH
  have hH0 : 0 < energy (z 0) := lt_of_lt_of_le (by positivity) hHlo
  induction N with
  | zero => simp [driftBound]
  | succ N ih =>
    obtain ⟨⟨k₂, k₃, k₄⟩, hd, hok⟩ := ih (fun k hk => hrun k (by omega)) (by omega)
    have hu := u_pos
    -- the drift so far is at most H₀/1000
    have hsmall : driftBound N ≤ 1 / 1000 := by
      have h' : (N : ℝ) ≤ 2 ^ 37 := by exact_mod_cast (by omega : N ≤ 2 ^ 37)
      calc driftBound N ≤ 2 ^ 37 * (2 : ℝ) ^ (-47 : ℤ) := by unfold driftBound; gcongr
        _ ≤ 1 / 1000 := by norm_num [zpow_neg]
    have hq : driftBound N * energy (z 0) ≤ 1 / 1000 * energy (z 0) := mul_le_mul_of_nonneg_right hsmall hH0.le
    obtain ⟨hl, hr⟩ := abs_le.mp (hd.trans hq)
    have hlo : (2 : ℝ) ^ (-11 : ℤ) ≤ energy (z N) := by
      have : (2 : ℝ) ^ (-10 : ℤ) = 2 * 2 ^ (-11 : ℤ) := by norm_num [zpow_neg]
      have : (0 : ℝ) < 2 ^ (-11 : ℤ) := by positivity
      linarith
    obtain ⟨hs, ho, j₂, j₃, j₄⟩ := step_energy (by rw [k₂]; exact hh) (by rw [k₃]; exact hlam)
      (by rw [k₄]; exact hw) hlo (by linarith) (hrun N (by omega))
    refine ⟨⟨j₂.trans k₂, j₃.trans k₃, j₄.trans k₄⟩, ?_, ?_⟩
    · have h1 : 60 * u * energy (z N) ≤ 64 * u * energy (z 0) := by
        have : 60 * u * energy (z N) ≤ 60 * u * (1.001 * energy (z 0)) :=
          mul_le_mul_of_nonneg_left (by linarith) (by positivity)
        have : 0 < u * energy (z 0) := by positivity
        linarith
      have h2 := abs_sub_le (energy (z (N + 1))) (energy (z N)) (energy (z 0))
      rw [driftBound_eq] at hd ⊢
      push_cast
      calc _ ≤ 64 * u * energy (z 0) + 64 * N * u * energy (z 0) := by linarith
        _ = _ := by ring
    · intro k hk
      rcases Nat.lt_succ_iff_lt_or_eq.mp hk with h | rfl
      · exact hok k h
      · exact ho

/-- **A million steps**: under the same hypotheses the energy stays within `1e-8 H(z 0)` of its initial value for every
`N ≤ 10^6`. -/
theorem quartic_energy_drift_million (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hh : z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 8)) (hlam : z 0 3 ∈ Set.Icc (0 : ℝ) 4)
    (hw : z 0 4 ∈ Set.Icc (1 / 4 : ℝ) 2) (hH : energy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 2)
    (hrun : ∀ k < N, RExec (quarticProg 18) (z k) (z (k + 1)) (tr k)) (hN : N ≤ 10 ^ 6) :
    |energy (z N) - energy (z 0)| ≤ 1 / 10 ^ 8 * energy (z 0) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok := by
  obtain ⟨h, hok⟩ := quartic_energy_drift z tr N hh hlam hw hH hrun (hN.trans (by norm_num))
  refine ⟨h.trans (mul_le_mul_of_nonneg_right ?_ (le_trans (by positivity) hH.1)), hok⟩
  refine le_trans ?_ driftBound_million
  unfold driftBound
  have : (N : ℝ) ≤ ((10 ^ 6 : ℕ) : ℝ) := by exact_mod_cast hN
  gcongr

/-- **Runs exist**: from every environment there is an endless rounded run of the program, so the theorems above are
about something. -/
theorem quartic_run_exists (env : ℕ → ℝ) :
    ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ k, RExec (quarticProg 18) (z k) (z (k + 1)) (tr k) := by
  have i₁ : (1 : ℝ) ∈ F64 := by simpa using intCast_mem_F64 (m := 1) (by norm_num)
  have i₂ : (2 : ℝ) ∈ F64 := by simpa using intCast_mem_F64 (m := 2) (by norm_num)
  have i₄ : (4 : ℝ) ∈ F64 := by simpa using intCast_mem_F64 (m := 4) (by norm_num)
  have l₂ : ((((1 : ℚ) / 2).num : ℝ) ∈ F64) ∧ ((((1 : ℚ) / 2).den : ℝ) ∈ F64) :=
    ⟨by norm_num; exact i₁, by norm_num; exact i₂⟩
  have l₄ : ((((1 : ℚ) / 4).num : ℝ) ∈ F64) ∧ ((((1 : ℚ) / 4).den : ℝ) ∈ F64) :=
    ⟨by norm_num; exact i₁, by norm_num; exact i₄⟩
  have l₁ : (((2 : ℚ).num : ℝ) ∈ F64) ∧ (((2 : ℚ).den : ℝ) ∈ F64) := ⟨by simpa using i₂, by simpa using i₁⟩
  refine RExec.exists_run (quarticProg 18) (fun s hs => ?_) env
  have hs' : s ∈ initStep ∨ s ∈ iterStep ∨ s ∈ finalStep := by
    simp only [quarticProg, List.mem_append, List.mem_flatten, List.mem_replicate] at hs
    rcases hs with (hs | ⟨l, ⟨-, rfl⟩, hs⟩) | hs
    · exact Or.inl hs
    · exact Or.inr (Or.inl hs)
    · exact Or.inr (Or.inr hs)
  simp only [initStep, iterStep, finalStep, List.mem_cons, List.not_mem_nil, or_false] at hs'
  rcases hs' with rfl | (rfl | rfl) | (rfl | rfl)
  · trivial
  · exact ⟨trivial, trivial, trivial⟩
  · exact ⟨trivial, ⟨l₂, trivial⟩, ⟨trivial, trivial⟩, ⟨l₂, trivial, trivial⟩, ⟨l₄, trivial⟩,
      ⟨trivial, trivial⟩, trivial, trivial⟩
  · exact ⟨trivial, trivial, trivial⟩
  · exact ⟨⟨l₁, trivial⟩, trivial⟩

end PhysVerify.LagrangianToCode.QuarticRounding
