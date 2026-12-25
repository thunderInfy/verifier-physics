/-
The energy drift of the quartic oscillator program in binary64.

`quarticProg 18` (QuarticStep.lean) runs with every operation rounded to a nearest binary64 number (`RExec`), and the
energy H = p^2/2 + w^2 q^2/2 + lam q^4/4 is evaluated exactly on the computed states.

How the proof goes. With u = 2^-53 and P = sqrt (2 H):
  one rounded iterate is g(m) + e with |e| <= 6.5 u P, and stays in the ball |m| <= 1.5 P       (`iter_step`)
  the residual after 18 of them is at most (8^-18 / 2 + 9/7 * 6.5 u) P, which moves H by 52 u H   (`iters`)
  the last roundings of q and p move H by at most 6.1 u H                                         (`energy_perturb`)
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

end PhysVerify.LagrangianToCode.QuarticRounding
