/-
# Distance of the binary64 midpoint oscillator from the true solution

`midpointProg` is run with every operation rounded to a nearest binary64 number, from a start `z_0` with step `h` and
frequency `w`. `(x, v)` is a solution of `x' = v`, `v' = -w² x` from the same start. The distance after `N` steps, in the
norm `‖(a, b)‖ = √((w a)² + b²)`, is `2 |sin (N δ / 2)| ‖z_0‖` up to `20 N u ‖z_0‖`, with `u = 2^-53` and
`δ = h w - 2 arctan (h w / 2)`, the angle by which one exact midpoint step lags behind (`midpoint_trajectory_error`).

How the proof goes. A state `(a, b)` is read as the complex number `b + i w a`, whose absolute value is the norm above.
The true solution turns it by the angle `w t`. An exact midpoint step turns it by `2 arctan (h w / 2)`: this is the
Cayley transform, and textbook. One rounded step is within `17.01 u R` of the exact step, where `R` is the norm of the
state (`step_error`, from `Par.eval_q` and `Par.eval_p`). `midpoint_energy_drift` keeps `R` below `1.1181 ‖z_0‖`. A
rotation does not change distances, so the rounding errors of the steps add up (`run_error`).

This file has no `import` lines: check_midpoint_accuracy.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.MidpointAccuracy

open PhysVerify PhysVerify.MidpointRounding

/-- The energy norm of (a, b): `√((w a)² + b²)`. -/
noncomputable def oscNorm (w a b : ℝ) : ℝ := √((w * a) ^ 2 + b ^ 2)

/-- Phase lag of one exact midpoint step behind the true oscillator. -/
noncomputable def phaseLag (h w : ℝ) : ℝ := h * w - 2 * Real.arctan (h * w / 2)

/-- `(x, v)` solves `x' = v`, `v' = -w² x`. -/
def IsOscillation (w : ℝ) (x v : ℝ → ℝ) : Prop :=
  (∀ t, HasDerivAt x (v t) t) ∧ ∀ t, HasDerivAt v (-(w ^ 2 * x t)) t

/-! ### States as complex numbers -/

/-- `(a, b)` as the complex number `b + i w a`. -/
def toC (w a b : ℝ) : ℂ := ⟨b, w * a⟩

/-- The rotation by the angle `θ`. -/
noncomputable def rot (θ : ℝ) : ℂ := Complex.exp (θ * Complex.I)

lemma norm_toC (w a b : ℝ) : ‖toC w a b‖ = oscNorm w a b := by
  rw [Complex.norm_def, Complex.normSq_apply, oscNorm]
  congr 1
  simp only [toC]
  ring

lemma toC_sub (w a b a' b' : ℝ) : toC w (a - a') (b - b') = toC w a b - toC w a' b' := by
  apply Complex.ext
  · simp [toC]
  · simp [toC, mul_sub]

lemma oscNorm_nonneg (w a b : ℝ) : 0 ≤ oscNorm w a b := Real.sqrt_nonneg _

lemma oscNorm_sq (w a b : ℝ) : oscNorm w a b ^ 2 = (w * a) ^ 2 + b ^ 2 :=
  Real.sq_sqrt (by positivity)

lemma norm_rot (θ : ℝ) : ‖rot θ‖ = 1 := Complex.norm_exp_ofReal_mul_I θ

lemma rot_add (a b : ℝ) : rot (a + b) = rot a * rot b := by
  rw [rot, rot, rot, ← Complex.exp_add]
  congr 1
  push_cast
  ring

lemma rot_zero : rot 0 = 1 := by simp [rot]

/-- Two rotations by `a` and `b` differ by `2 |sin ((a - b) / 2)|`. -/
lemma norm_rot_sub (a b : ℝ) : ‖rot a - rot b‖ = 2 * |Real.sin ((a - b) / 2)| := by
  have e : rot a - rot b = rot b * (Complex.exp (Complex.I * ((a - b : ℝ) : ℂ)) - 1) := by
    rw [mul_sub, mul_one, mul_comm Complex.I, ← rot, ← rot_add]
    congr 2
    ring
  rw [e, norm_mul, norm_rot, one_mul, Complex.norm_exp_I_mul_ofReal_sub_one, Real.norm_eq_abs, abs_mul, abs_two]

lemma toC_eq_rot {w a b a' b' θ : ℝ} (h₁ : w * a' = w * a * Real.cos θ + b * Real.sin θ)
    (h₂ : b' = b * Real.cos θ - w * a * Real.sin θ) : toC w a' b' = rot θ * toC w a b := by
  apply Complex.ext
  · simp only [toC, rot, Complex.mul_re, Complex.exp_ofReal_mul_I_re, Complex.exp_ofReal_mul_I_im]
    rw [h₂]; ring
  · simp only [toC, rot, Complex.mul_im, Complex.exp_ofReal_mul_I_re, Complex.exp_ofReal_mul_I_im]
    rw [h₁]; ring

/-! ### The true oscillator -/

lemma hasDerivAt_cos_mul (w t : ℝ) : HasDerivAt (fun t => Real.cos (w * t)) (-Real.sin (w * t) * w) t := by
  simpa using ((hasDerivAt_id t).const_mul w).cos

lemma hasDerivAt_sin_mul (w t : ℝ) : HasDerivAt (fun t => Real.sin (w * t)) (Real.cos (w * t) * w) t := by
  simpa using ((hasDerivAt_id t).const_mul w).sin

/-- **There is only one solution**: any solution is the start, turned by the angle `w t`. -/
lemma IsOscillation.eq_rot {w : ℝ} {x v : ℝ → ℝ} (h : IsOscillation w x v) (t : ℝ) :
    toC w (x t) (v t) = rot (w * t) * toC w (x 0) (v 0) := by
  have hA : ∀ s, HasDerivAt (fun s => w * x s * Real.cos (w * s) - v s * Real.sin (w * s)) 0 s := fun s =>
    ((((h.1 s).const_mul w).mul (hasDerivAt_cos_mul w s)).sub
      ((h.2 s).mul (hasDerivAt_sin_mul w s))).congr_deriv (by ring)
  have hB : ∀ s, HasDerivAt (fun s => w * x s * Real.sin (w * s) + v s * Real.cos (w * s)) 0 s := fun s =>
    ((((h.1 s).const_mul w).mul (hasDerivAt_sin_mul w s)).add
      ((h.2 s).mul (hasDerivAt_cos_mul w s))).congr_deriv (by ring)
  have eA := is_const_of_deriv_eq_zero (fun s => (hA s).differentiableAt) (fun s => (hA s).deriv) t 0
  have eB := is_const_of_deriv_eq_zero (fun s => (hB s).differentiableAt) (fun s => (hB s).deriv) t 0
  simp only [mul_zero, Real.cos_zero, Real.sin_zero, mul_one, sub_zero, zero_add] at eA eB
  have hcs := Real.sin_sq_add_cos_sq (w * t)
  apply toC_eq_rot
  · linear_combination Real.cos (w * t) * eA + Real.sin (w * t) * eB - w * x t * hcs
  · linear_combination Real.cos (w * t) * eB - Real.sin (w * t) * eA - v t * hcs

/-- **A solution exists** from every start, so the theorems below are about something. -/
theorem oscillation_exists {w : ℝ} (hw : w ≠ 0) (x₀ v₀ : ℝ) :
    ∃ x v : ℝ → ℝ, IsOscillation w x v ∧ x 0 = x₀ ∧ v 0 = v₀ := by
  refine ⟨fun t => x₀ * Real.cos (w * t) + v₀ / w * Real.sin (w * t),
    fun t => v₀ * Real.cos (w * t) - w * x₀ * Real.sin (w * t), ⟨fun t => ?_, fun t => ?_⟩, by simp, by simp⟩
  · refine (((hasDerivAt_cos_mul w t).const_mul x₀).add
      ((hasDerivAt_sin_mul w t).const_mul (v₀ / w))).congr_deriv ?_
    field_simp
    ring
  · refine (((hasDerivAt_cos_mul w t).const_mul v₀).sub
      ((hasDerivAt_sin_mul w t).const_mul (w * x₀))).congr_deriv ?_
    field_simp
    ring

/-! ### One step -/

/-- The angle of an exact midpoint step (Cayley transform). -/
noncomputable def stepAngle (h w : ℝ) : ℝ := 2 * Real.arctan (h * w / 2)

lemma cos_stepAngle (h w : ℝ) : (4 + h ^ 2 * w ^ 2) * Real.cos (stepAngle h w) = 4 - h ^ 2 * w ^ 2 := by
  have h1 : 1 + (h * w / 2) ^ 2 ≠ 0 := by positivity
  rw [stepAngle, Real.cos_two_mul, Real.cos_sq_arctan]
  field_simp
  ring

lemma sin_stepAngle (h w : ℝ) : (4 + h ^ 2 * w ^ 2) * Real.sin (stepAngle h w) = 4 * h * w := by
  have h1 : 1 + (h * w / 2) ^ 2 ≠ 0 := by positivity
  have h2 : Real.sin (Real.arctan (h * w / 2)) = h * w / 2 * Real.cos (Real.arctan (h * w / 2)) := by
    rw [← Real.tan_mul_cos (Real.cos_arctan_pos _).ne', Real.tan_arctan]
  have h3 := Real.cos_sq_arctan (h * w / 2)
  rw [stepAngle, Real.sin_two_mul, h2,
    show ∀ c : ℝ, 2 * (h * w / 2 * c) * c = h * w * c ^ 2 from fun c => by ring, h3]
  field_simp
  ring

lemma oscNorm_sq_eq_energy (env : ℕ → ℝ) : oscNorm (env 3) (env 0) (env 1) ^ 2 = 2 * oscEnergy env := by
  rw [oscNorm_sq, oscEnergy]; ring

/-- **One rounded step** is within `17.01 u R` of the exact step, which is a rotation; `R` is the norm of the state. The
first half is the set-up of `MidpointRounding.step_energy`. -/
lemma step_error {env env' : ℕ → ℝ} {t : List Check} {h w : ℝ} (P : Par env h w)
    (hlo : (2 : ℝ) ^ (-21 : ℤ) ≤ oscEnergy env) (hhi : oscEnergy env ≤ 2 ^ (21 : ℕ))
    (hrun : RExec midpointProg env env' t) :
    ‖toC w (env' 0) (env' 1) - rot (stepAngle h w) * toC w (env 0) (env 1)‖ ≤
      1701 / 100 * u * ‖toC w (env 0) (env 1)‖ := by
  have h0 := P.h0; have w0 := P.w0; have w4 := P.w4
  have hwpos : 0 < w := by linarith
  have hu := u_pos
  -- the scales R = ‖z‖ and T = R/w
  obtain ⟨H, hH⟩ : ∃ H, H = oscEnergy env := ⟨_, rfl⟩
  rw [← hH] at hlo hhi
  have hHval : env 1 ^ 2 + w ^ 2 * env 0 ^ 2 = 2 * H := by rw [hH, oscEnergy, P.ew]; ring
  norm_num [zpow_neg] at hlo hhi
  obtain ⟨T, hTR⟩ : ∃ T : ℝ, w * T = oscNorm w (env 0) (env 1) := ⟨_, mul_div_cancel₀ _ hwpos.ne'⟩
  have hR0 : 0 ≤ w * T := hTR ▸ oscNorm_nonneg _ _ _
  have hT0 : 0 ≤ T := nonneg_of_mul_nonneg_right hR0 hwpos
  have hT2 : (w * T) ^ 2 = 2 * H := by rw [hTR, oscNorm_sq, ← hHval]; ring
  have hRlo : 9 / 10 ^ 4 ≤ w * T := by
    refine le_of_sq_le_sq ?_ hR0
    rw [hT2]; norm_num; linarith
  have hRhi : w * T ≤ 2100 := by
    refine le_of_sq_le_sq ?_ (by norm_num)
    rw [hT2]; norm_num; linarith
  have hTlo : 1 / 10 ^ 4 ≤ T := by nlinarith
  have hThi : T ≤ 10 ^ 4 := by nlinarith
  have hq : |env 0| ≤ T := by
    refine abs_le_of_sq_le_sq ?_ hT0
    have : w ^ 2 * env 0 ^ 2 ≤ w ^ 2 * T ^ 2 := by nlinarith [sq_nonneg (env 1)]
    exact le_of_mul_le_mul_left this (by positivity)
  have hp : |env 1| ≤ w * T := by
    refine abs_le_of_sq_le_sq ?_ hR0
    nlinarith [sq_nonneg (w * env 0)]
  -- the exact step
  have hD : 4 + h ^ 2 * w ^ 2 ≠ 0 := by positivity
  obtain ⟨q₁, hq₁⟩ : ∃ q₁, (4 - h ^ 2 * w ^ 2) * env 0 + 4 * h * env 1 =
      (4 + h ^ 2 * w ^ 2) * q₁ := ⟨_, (mul_div_cancel₀ _ hD).symm⟩
  obtain ⟨p₁, hp₁⟩ : ∃ p₁, (4 - h ^ 2 * w ^ 2) * env 1 - 4 * h * w ^ 2 * env 0 =
      (4 + h ^ 2 * w ^ 2) * p₁ := ⟨_, (mul_div_cancel₀ _ hD).symm⟩
  have hexact : toC w q₁ p₁ = rot (stepAngle h w) * toC w (env 0) (env 1) := by
    apply toC_eq_rot <;> refine mul_left_cancel₀ hD ?_
    · linear_combination (-w) * hq₁ - w * env 0 * cos_stepAngle h w - env 1 * sin_stepAngle h w
    · linear_combination (-1 : ℝ) * hp₁ - env 1 * cos_stepAngle h w + w * env 0 * sin_stepAngle h w
  have hrot : (w * q₁) ^ 2 + p₁ ^ 2 = (w * T) ^ 2 := by
    rw [← oscNorm_sq, hTR, ← norm_toC, hexact, norm_mul, norm_rot, one_mul, norm_toC]
  have hq₁T : |q₁| ≤ T := by
    refine abs_le_of_sq_le_sq ?_ hT0
    have : w ^ 2 * q₁ ^ 2 ≤ w ^ 2 * T ^ 2 := by nlinarith [sq_nonneg p₁]
    exact le_of_mul_le_mul_left this (by positivity)
  have hp₁T : |p₁| ≤ w * T := by
    refine abs_le_of_sq_le_sq ?_ hR0
    nlinarith [sq_nonneg (w * q₁)]
  -- the rounded step
  obtain ⟨y₁, t₁, _, H₁, ⟨y₂, t₂, _, H₂, ⟨y₃, t₃, _, ⟨hy₃, rfl⟩, ⟨rfl, rfl⟩, rfl⟩, rfl⟩, rfl⟩ := hrun
  have P₂ : Par (Function.update env 4 y₁) h w :=
    { P with eh := by simpa using P.eh, ew := by simpa using P.ew }
  obtain ⟨eq, -⟩ := P.eval_q hq hp hTlo hThi hq₁T hq₁ H₁
  obtain ⟨ep, -⟩ := P₂.eval_p (T := T) (p₁ := p₁) (by simpa using hq) (by simpa using hp)
    (by linarith) hThi hp₁T (by simpa using hp₁) H₂
  have hy₃' : y₃ = y₁ := by simpa using hy₃
  subst hy₃'
  have eq' : |w * (y₃ - q₁)| ≤ 45 / 4 * (w * T * u) := by
    rw [abs_mul, abs_of_pos hwpos]
    exact (mul_le_mul_of_nonneg_left eq hwpos.le).trans_eq (by ring)
  have ep' : |y₂ - p₁| ≤ 51 / 4 * (w * T * u) := ep.trans_eq (by ring)
  have b₁ := sq_le_sq' (abs_le.mp eq').1 (abs_le.mp eq').2
  have b₂ := sq_le_sq' (abs_le.mp ep').1 (abs_le.mp ep').2
  rw [← hexact, ← toC_sub, norm_toC, norm_toC, ← hTR]
  simp only [Function.update_self, ne_eq, one_ne_zero, not_false_eq_true, Function.update_of_ne]
  refine Real.sqrt_le_iff.mpr ⟨by positivity, ?_⟩
  have e : (1701 / 100 * u * (w * T)) ^ 2 = (1701 / 100) ^ 2 * (w * T * u) ^ 2 := by ring
  rw [e]
  rw [mul_pow] at b₁ b₂
  nlinarith [sq_nonneg (w * T * u)]

/-! ### Many steps -/

/-- **Rounding alone**: after `N` rounded steps the state is within `20 N u ‖z_0‖` of `N` exact midpoint steps. -/
lemma run_error (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hhF : z 0 2 ∈ F64) (hwF : z 0 3 ∈ F64)
    (hh : z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1) (hw : z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4)
    (hH : oscEnergy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20))
    (hrun : ∀ k < N, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hN : N ≤ 2 ^ 45) :
    ‖toC (z 0 3) (z N 0) (z N 1) - rot (N * stepAngle (z 0 2) (z 0 3)) * toC (z 0 3) (z 0 0) (z 0 1)‖ ≤
      20 * N * u * oscNorm (z 0 3) (z 0 0) (z 0 1) := by
  suffices h : (z N 2 = z 0 2 ∧ z N 3 = z 0 3) ∧
      ‖toC (z 0 3) (z N 0) (z N 1) - rot (N * stepAngle (z 0 2) (z 0 3)) * toC (z 0 3) (z 0 0) (z 0 1)‖ ≤
        20 * N * u * oscNorm (z 0 3) (z 0 0) (z 0 1) from h.2
  have hh0 : 0 < z 0 2 := lt_of_lt_of_le (by positivity) hh.1
  induction N with
  | zero => simp [rot_zero]
  | succ N ih =>
    obtain ⟨⟨e2, e3⟩, hd⟩ := ih (fun k hk => hrun k (by omega)) (by omega)
    have hstep := hrun N (by omega)
    have P : Par (z N) (z 0 2) (z 0 3) := ⟨e2, e3, hhF, hwF, hh0, hh.2, hw.1, hw.2⟩
    have hdrift := (midpoint_energy_drift z tr N hhF hwF hh hw hH (fun k hk => hrun k (by omega)) (by omega)).1
    have hu := u_pos
    obtain ⟨hHlo, hHhi⟩ := hH
    have hH0 : 0 < oscEnergy (z 0) := lt_of_lt_of_le (by positivity) hHlo
    -- the energy is still within a quarter of its first value
    have hquart : driftBound N ≤ 1 / 4 := by
      have h' : (N : ℝ) ≤ 2 ^ 45 := by exact_mod_cast (by omega : N ≤ 2 ^ 45)
      calc driftBound N ≤ 2 ^ 45 * (2 : ℝ) ^ (-47 : ℤ) := by unfold driftBound; gcongr
        _ = 1 / 4 := by norm_num [zpow_neg]
    obtain ⟨hl, hr⟩ := abs_le.mp (hdrift.trans (mul_le_mul_of_nonneg_right hquart hH0.le))
    have hlo : (2 : ℝ) ^ (-21 : ℤ) ≤ oscEnergy (z N) := by
      have : (2 : ℝ) ^ (-20 : ℤ) = 2 * 2 ^ (-21 : ℤ) := by norm_num [zpow_neg]
      have : (0 : ℝ) < 2 ^ (-21 : ℤ) := by positivity
      linarith
    have hhi : oscEnergy (z N) ≤ 2 ^ (21 : ℕ) := by
      have : (2 : ℝ) ^ 21 = 2 * 2 ^ 20 := by norm_num
      linarith
    have hs := step_error P hlo hhi hstep
    refine ⟨⟨?_, ?_⟩, ?_⟩
    · rw [hstep.of_not_mem (by simp [midpointProg]), e2]
    · rw [hstep.of_not_mem (by simp [midpointProg]), e3]
    · obtain ⟨R₀, hR₀⟩ : ∃ R₀, R₀ = oscNorm (z 0 3) (z 0 0) (z 0 1) := ⟨_, rfl⟩
      have hR₀0 : 0 ≤ R₀ := hR₀ ▸ oscNorm_nonneg _ _ _
      have hR : ‖toC (z 0 3) (z N 0) (z N 1)‖ ≤ 11181 / 10000 * R₀ := by
        rw [norm_toC]
        refine le_of_sq_le_sq ?_ (by positivity)
        have h1 := oscNorm_sq_eq_energy (z N)
        have h2 := oscNorm_sq_eq_energy (z 0)
        rw [e3] at h1
        rw [← hR₀] at h2
        rw [h1, mul_pow, h2]
        linarith
      rw [← hR₀] at hd ⊢
      have e : toC (z 0 3) (z (N + 1) 0) (z (N + 1) 1) -
            rot ((N + 1 : ℕ) * stepAngle (z 0 2) (z 0 3)) * toC (z 0 3) (z 0 0) (z 0 1) =
          (toC (z 0 3) (z (N + 1) 0) (z (N + 1) 1) -
            rot (stepAngle (z 0 2) (z 0 3)) * toC (z 0 3) (z N 0) (z N 1)) +
          rot (stepAngle (z 0 2) (z 0 3)) * (toC (z 0 3) (z N 0) (z N 1) -
            rot (N * stepAngle (z 0 2) (z 0 3)) * toC (z 0 3) (z 0 0) (z 0 1)) := by
        rw [show ((N + 1 : ℕ) : ℝ) * stepAngle (z 0 2) (z 0 3) =
          stepAngle (z 0 2) (z 0 3) + N * stepAngle (z 0 2) (z 0 3) by push_cast; ring, rot_add]
        ring
      rw [e]
      refine (norm_add_le _ _).trans ?_
      rw [norm_mul (rot _), norm_rot, one_mul]
      have h3 : 1701 / 100 * u * ‖toC (z 0 3) (z N 0) (z N 1)‖ ≤ 1701 / 100 * u * (11181 / 10000 * R₀) :=
        mul_le_mul_of_nonneg_left hR (by positivity)
      have h4 : 0 ≤ u * R₀ := by positivity
      push_cast
      linarith

/-- **Distance from the true solution.** Let `z 0, z 1, …` be states of `midpointProg` run with every operation rounded
to a nearest binary64 number, under the hypotheses of `midpoint_energy_drift`, and let `(x, v)` be any solution of
`x' = v`, `v' = -w² x` from the same start. After `N` steps, at the time `t_N = N h` with `h` the double itself, the
distance is `2 |sin (N δ / 2)| ‖z_0‖` up to `20 N u ‖z_0‖`. -/
theorem midpoint_trajectory_error (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hhF : z 0 2 ∈ F64) (hwF : z 0 3 ∈ F64)
    (hh : z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1) (hw : z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4)
    (hH : oscEnergy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20))
    (hrun : ∀ k < N, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hN : N ≤ 2 ^ 45)
    (x v : ℝ → ℝ) (hsol : IsOscillation (z 0 3) x v) (hx : x 0 = z 0 0) (hv : v 0 = z 0 1) :
    |oscNorm (z 0 3) (z N 0 - x (N * z 0 2)) (z N 1 - v (N * z 0 2))
        - 2 * |Real.sin (N * phaseLag (z 0 2) (z 0 3) / 2)| * oscNorm (z 0 3) (z 0 0) (z 0 1)|
      ≤ 20 * N * u * oscNorm (z 0 3) (z 0 0) (z 0 1) := by
  have hround := run_error z tr N hhF hwF hh hw hH hrun hN
  have htrue := hsol.eq_rot (N * z 0 2)
  rw [hx, hv] at htrue
  have hphase : ‖rot (N * stepAngle (z 0 2) (z 0 3)) * toC (z 0 3) (z 0 0) (z 0 1) -
        rot (z 0 3 * (N * z 0 2)) * toC (z 0 3) (z 0 0) (z 0 1)‖ =
      2 * |Real.sin (N * phaseLag (z 0 2) (z 0 3) / 2)| * oscNorm (z 0 3) (z 0 0) (z 0 1) := by
    rw [← sub_mul, norm_mul, norm_rot_sub, norm_toC, ← abs_neg (Real.sin _), ← Real.sin_neg]
    congr 4
    rw [phaseLag, stepAngle]
    ring
  rw [← norm_toC, toC_sub, htrue, ← hphase]
  refine (abs_norm_sub_norm_le _ _).trans ?_
  rwa [sub_sub_sub_cancel_right]

/-! ### The size of the phase lag -/

/-- A function that is `0` at `0` and has a derivative `≥ 0` on `x ≥ 0` is `≥ 0` there. -/
lemma nonneg_of_deriv {f f' : ℝ → ℝ} (h0 : f 0 = 0) (hd : ∀ x, HasDerivAt f (f' x) x)
    (hn : ∀ x, 0 ≤ x → 0 ≤ f' x) {x : ℝ} (hx : 0 ≤ x) : 0 ≤ f x := by
  have hm : MonotoneOn f (Set.Ici 0) := monotoneOn_of_deriv_nonneg (convex_Ici 0)
    (fun y _ => (hd y).continuousAt.continuousWithinAt) (fun y _ => (hd y).differentiableAt.differentiableWithinAt)
    (fun y hy => by
      rw [(hd y).deriv]
      exact hn y (interior_subset hy))
  exact h0 ▸ hm Set.self_mem_Ici hx hx

lemma hasDerivAt_lag (x : ℝ) :
    HasDerivAt (fun x => x - 2 * Real.arctan (x / 2)) (1 - 1 / (1 + x ^ 2 / 4)) x := by
  have h := (hasDerivAt_id x).sub (((hasDerivAt_id x).div_const 2).arctan.const_mul 2)
  refine h.congr_deriv ?_
  have h1 : 1 + x ^ 2 / 4 ≠ 0 := by positivity
  have h2 : 1 + (x / 2) ^ 2 ≠ 0 := by positivity
  simp only [id]
  field_simp
  ring

lemma hasDerivAt_pow_div (n : ℕ) (c x : ℝ) : HasDerivAt (fun x => x ^ n / c) (n * x ^ (n - 1) / c) x :=
  (hasDerivAt_pow n x).div_const c

/-- **Phase lag of one step**, with `x = h w`: `x³/12 - x⁵/80` from below; from above the same plus `x⁷/448`, and
`x³/12` alone. -/
theorem phaseLag_bounds {x : ℝ} (hx : 0 ≤ x) :
    x ^ 3 / 12 - x ^ 5 / 80 ≤ x - 2 * Real.arctan (x / 2) ∧
      x - 2 * Real.arctan (x / 2) ≤ x ^ 3 / 12 - x ^ 5 / 80 + x ^ 7 / 448 ∧
      x - 2 * Real.arctan (x / 2) ≤ x ^ 3 / 12 := by
  have key : ∀ y : ℝ, 1 + y ^ 2 / 4 ≠ 0 := fun y => by positivity
  refine ⟨?_, ?_, ?_⟩
  · have := nonneg_of_deriv (f := fun x => x - 2 * Real.arctan (x / 2) - (x ^ 3 / 12 - x ^ 5 / 80))
      (by simp) (fun x => (hasDerivAt_lag x).sub ((hasDerivAt_pow_div 3 12 x).sub (hasDerivAt_pow_div 5 80 x)))
      (fun y _ => by
        have e : 1 - 1 / (1 + y ^ 2 / 4) - ((3 : ℕ) * y ^ (3 - 1) / 12 - (5 : ℕ) * y ^ (5 - 1) / 80) =
            (y ^ 2 / 4) ^ 3 / (1 + y ^ 2 / 4) := by
          have := key y
          field_simp
          push_cast
          ring
        rw [e]; positivity) hx
    linarith
  · have := nonneg_of_deriv
      (f := fun x => x ^ 3 / 12 - x ^ 5 / 80 + x ^ 7 / 448 - (x - 2 * Real.arctan (x / 2)))
      (by simp) (fun x => (((hasDerivAt_pow_div 3 12 x).sub (hasDerivAt_pow_div 5 80 x)).add
        (hasDerivAt_pow_div 7 448 x)).sub (hasDerivAt_lag x))
      (fun y _ => by
        have e : (3 : ℕ) * y ^ (3 - 1) / 12 - (5 : ℕ) * y ^ (5 - 1) / 80 + (7 : ℕ) * y ^ (7 - 1) / 448 -
            (1 - 1 / (1 + y ^ 2 / 4)) = (y ^ 2 / 4) ^ 4 / (1 + y ^ 2 / 4) := by
          have := key y
          field_simp
          push_cast
          ring
        rw [e]; positivity) hx
    linarith
  · have := nonneg_of_deriv (f := fun x => x ^ 3 / 12 - (x - 2 * Real.arctan (x / 2)))
      (by simp) (fun x => (hasDerivAt_pow_div 3 12 x).sub (hasDerivAt_lag x))
      (fun y _ => by
        have e : (3 : ℕ) * y ^ (3 - 1) / 12 - (1 - 1 / (1 + y ^ 2 / 4)) =
            (y ^ 2 / 4) ^ 2 / (1 + y ^ 2 / 4) := by
          have := key y
          field_simp
          push_cast
          ring
        rw [e]; positivity) hx
    linarith

lemma phaseLag_nonneg {h w : ℝ} (h0 : 0 ≤ h * w) : 0 ≤ phaseLag h w := by
  have := nonneg_of_deriv (f := fun x => x - 2 * Real.arctan (x / 2)) (by simp) hasDerivAt_lag
    (fun y _ => by
      have h1 : 1 + y ^ 2 / 4 ≠ 0 := by positivity
      have e : 1 - 1 / (1 + y ^ 2 / 4) = y ^ 2 / 4 / (1 + y ^ 2 / 4) := by
        field_simp
        ring
      rw [e]; positivity) h0
  exact this

/-- **Upper bound**: the distance after `N` steps is at most `N ((h w)³/12 + 20 u) ‖z_0‖`. -/
theorem trajectory_error_le (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hhF : z 0 2 ∈ F64) (hwF : z 0 3 ∈ F64)
    (hh : z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1) (hw : z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4)
    (hH : oscEnergy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20))
    (hrun : ∀ k < N, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hN : N ≤ 2 ^ 45)
    (x v : ℝ → ℝ) (hsol : IsOscillation (z 0 3) x v) (hx : x 0 = z 0 0) (hv : v 0 = z 0 1) :
    oscNorm (z 0 3) (z N 0 - x (N * z 0 2)) (z N 1 - v (N * z 0 2))
      ≤ N * ((z 0 2 * z 0 3) ^ 3 / 12 + 20 * u) * oscNorm (z 0 3) (z 0 0) (z 0 1) := by
  have hmain := (abs_le.mp (midpoint_trajectory_error z tr N hhF hwF hh hw hH hrun hN x v hsol hx hv)).2
  have hh0 : 0 < z 0 2 := lt_of_lt_of_le (by positivity) hh.1
  have hw0 : 0 < z 0 3 := lt_of_lt_of_le (by norm_num) hw.1
  have hx0 : 0 ≤ z 0 2 * z 0 3 := by positivity
  have hlag : phaseLag (z 0 2) (z 0 3) ≤ (z 0 2 * z 0 3) ^ 3 / 12 := (phaseLag_bounds hx0).2.2
  have hlag0 := phaseLag_nonneg hx0
  have hsin : 2 * |Real.sin (N * phaseLag (z 0 2) (z 0 3) / 2)| ≤ N * ((z 0 2 * z 0 3) ^ 3 / 12) := by
    have h1 := Real.abs_sin_le_abs (x := N * phaseLag (z 0 2) (z 0 3) / 2)
    rw [abs_of_nonneg (a := N * phaseLag (z 0 2) (z 0 3) / 2) (by positivity)] at h1
    have h2 := mul_le_mul_of_nonneg_left hlag (Nat.cast_nonneg (α := ℝ) N)
    linarith
  have h3 := mul_le_mul_of_nonneg_right hsin (oscNorm_nonneg (z 0 3) (z 0 0) (z 0 1))
  linarith

/-! ### A demonstration: `h` = 0.1 as a double, `w = 1`, from `q = 1`, `p = 0` -/

/-- The double nearest to 0.1. -/
noncomputable def tenth : ℝ := 3602879701896397 / 36028797018963968

lemma tenth_mem : tenth ∈ F64 :=
  ⟨3602879701896397, -55, by norm_num, by norm_num, by rw [tenth]; norm_num [zpow_neg]⟩

/-- `tenth` is a nearest double to `1/10`. -/
theorem tenth_nearest : IsNearest (1 / 10) tenth := by
  refine ⟨tenth_mem, ?_⟩
  rintro y ⟨m, e, hm, -, rfl⟩
  have ht : |tenth - 1 / 10| = 4 / (10 * 2 ^ 56) := by
    rw [tenth, abs_of_nonneg (by norm_num)]; norm_num
  rw [ht]
  rcases le_or_gt (-56) e with he | he
  · -- a multiple of 2^-56
    obtain ⟨n, hn⟩ := Int.eq_ofNat_of_zero_le (by omega : 0 ≤ e + 56)
    obtain ⟨k, hk⟩ : ∃ k : ℤ, k = m * 2 ^ n := ⟨_, rfl⟩
    have hy : (m : ℝ) * 2 ^ e = k / 2 ^ 56 := by
      rw [hk, show e = (n : ℤ) + -56 by omega, zpow_add₀ two_ne_zero, zpow_natCast]
      push_cast
      norm_num [zpow_neg]
      ring
    have hd : (4 : ℤ) ≤ |10 * k - 2 ^ 56| := by
      rw [le_abs]; norm_num; omega
    have hd' : (4 : ℝ) ≤ |10 * (k : ℝ) - 2 ^ 56| := by exact_mod_cast hd
    rw [hy, show (k : ℝ) / 2 ^ 56 - 1 / 10 = (10 * k - 2 ^ 56) / (10 * 2 ^ 56) by ring, abs_div,
      abs_of_pos (by positivity : (0 : ℝ) < 10 * 2 ^ 56)]
    gcongr
  · -- below 1/16
    have h1 : |(m : ℝ)| ≤ 2 ^ 53 := by exact_mod_cast hm.le
    have h2 : (2 : ℝ) ^ e ≤ 2 ^ (-57 : ℤ) := zpow_le_zpow_right₀ one_le_two (by omega)
    have h3 : |(m : ℝ) * 2 ^ e| ≤ 1 / 16 := by
      rw [abs_mul, abs_of_pos (by positivity : (0 : ℝ) < 2 ^ e)]
      calc _ ≤ (2 : ℝ) ^ 53 * 2 ^ (-57 : ℤ) := mul_le_mul h1 h2 (by positivity) (by positivity)
        _ = 1 / 16 := by norm_num [zpow_neg]
    have h4 := (abs_le.mp h3).2
    rw [abs_sub_comm]
    refine le_trans ?_ (le_abs_self _)
    norm_num at h4 ⊢
    linarith

/-- The start of the demonstration: `q = 1`, `p = 0`, `h = tenth`, `w = 1`. -/
def DemoStart (env : ℕ → ℝ) : Prop := env 0 = 1 ∧ env 1 = 0 ∧ env 2 = tenth ∧ env 3 = 1

lemma demo_error {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {n : ℕ} (hz : DemoStart (z 0))
    (hrun : ∀ k < n, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hn : n ≤ 121)
    {x v : ℝ → ℝ} (hsol : IsOscillation 1 x v) (hx : x 0 = 1) (hv : v 0 = 0) :
    |oscNorm 1 (z n 0 - x (n * tenth)) (z n 1 - v (n * tenth)) - (2 * |Real.sin (n * phaseLag tenth 1 / 2)|)| ≤
      1 / 10 ^ 11 := by
  obtain ⟨h0, h1, h2, h3⟩ := hz
  have hE : oscEnergy (z 0) = 1 / 2 := by rw [oscEnergy, h0, h1, h3]; norm_num
  have hone : (1 : ℝ) ∈ F64 := by simpa using intCast_mem_F64 (m := 1) (by norm_num)
  have h := midpoint_trajectory_error z tr n (h2 ▸ tenth_mem) (h3 ▸ hone)
    (by rw [h2, tenth]; constructor <;> norm_num [zpow_neg]) (by rw [h3]; constructor <;> norm_num)
    (by rw [hE]; constructor <;> norm_num [zpow_neg]) hrun (hn.trans (by norm_num)) x v
    (h3 ▸ hsol) (by rw [hx, h0]) (by rw [hv, h1])
  rw [h0, h1, h2, h3, show oscNorm 1 1 0 = 1 by simp [oscNorm], mul_one, mul_one] at h
  refine h.trans ?_
  have hn' : (n : ℝ) ≤ 121 := by exact_mod_cast hn
  have : 20 * (n : ℝ) * u ≤ 20 * 121 * (1 / 10 ^ 15) := by
    have := u_le; have := u_pos
    gcongr
  refine this.trans (by norm_num)

lemma oscNorm_demo : oscNorm 1 1 0 = 1 := by simp [oscNorm]

/-- **Within 1 % for 120 steps**, for every rounded run from the start of the demonstration. -/
theorem demo_within (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (n : ℕ) (hz : DemoStart (z 0))
    (hrun : ∀ k < n, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hn : n ≤ 120)
    (x v : ℝ → ℝ) (hsol : IsOscillation 1 x v) (hx : x 0 = 1) (hv : v 0 = 0) :
    oscNorm 1 (z n 0 - x (n * tenth)) (z n 1 - v (n * tenth)) ≤ 1 / 100 * oscNorm 1 1 0 := by
  have h := (abs_le.mp (demo_error hz hrun (by omega) hsol hx hv)).2
  have ht : 0 ≤ tenth * 1 := by rw [tenth]; norm_num
  have hlag : phaseLag tenth 1 ≤ (tenth * 1) ^ 3 / 12 - (tenth * 1) ^ 5 / 80 + (tenth * 1) ^ 7 / 448 :=
    (phaseLag_bounds ht).2.1
  have hlag0 := phaseLag_nonneg ht
  have hn' : (n : ℝ) ≤ 120 := by exact_mod_cast hn
  have h1 := Real.abs_sin_le_abs (x := n * phaseLag tenth 1 / 2)
  rw [abs_of_nonneg (a := n * phaseLag tenth 1 / 2) (by positivity)] at h1
  have h2 := mul_le_mul_of_nonneg_right hn' hlag0
  have h3 : 120 * ((tenth * 1) ^ 3 / 12 - (tenth * 1) ^ 5 / 80 + (tenth * 1) ^ 7 / 448) ≤ 999 / 100000 := by
    rw [tenth]; norm_num
  rw [oscNorm_demo]
  linarith

/-- **More than 1 % at step 121**, for every rounded run from the start of the demonstration. -/
theorem demo_exceeds (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (hz : DemoStart (z 0))
    (hrun : ∀ k < 121, RExec midpointProg (z k) (z (k + 1)) (tr k))
    (x v : ℝ → ℝ) (hsol : IsOscillation 1 x v) (hx : x 0 = 1) (hv : v 0 = 0) :
    1 / 100 * oscNorm 1 1 0 < oscNorm 1 (z 121 0 - x (121 * tenth)) (z 121 1 - v (121 * tenth)) := by
  have h := (abs_le.mp (demo_error hz hrun le_rfl hsol hx hv)).1
  push_cast at h
  have ht : 0 ≤ tenth * 1 := by rw [tenth]; norm_num
  have hlo : (tenth * 1) ^ 3 / 12 - (tenth * 1) ^ 5 / 80 ≤ phaseLag tenth 1 := (phaseLag_bounds ht).1
  have hhi : phaseLag tenth 1 ≤ (tenth * 1) ^ 3 / 12 := (phaseLag_bounds ht).2.2
  have h1 : 8320 / 10 ^ 8 ≤ (tenth * 1) ^ 3 / 12 - (tenth * 1) ^ 5 / 80 := by rw [tenth]; norm_num
  have h2 : (tenth * 1) ^ 3 / 12 ≤ 8334 / 10 ^ 8 := by rw [tenth]; norm_num
  obtain ⟨y, hy⟩ : ∃ y, y = 121 * phaseLag tenth 1 / 2 := ⟨_, rfl⟩
  rw [← hy] at h
  have y1 : 503 / 10 ^ 5 ≤ y := by rw [hy]; linarith
  have y2 : y ≤ 505 / 10 ^ 5 := by rw [hy]; linarith
  have h3 := Real.sin_gt_sub_cube (x := y) (by linarith) (by linarith)
  have h4 : y ^ 3 ≤ (505 / 10 ^ 5) ^ 3 := by gcongr
  have h5 := le_abs_self (Real.sin y)
  rw [oscNorm_demo]
  linarith

/-! ### Two statements that are false -/

/-- The start of the demonstration as an environment. -/
noncomputable def demoEnv : ℕ → ℝ
  | 0 => 1
  | 1 => 0
  | 2 => tenth
  | 3 => 1
  | _ => 0

lemma demoStart_demoEnv : DemoStart demoEnv := ⟨rfl, rfl, rfl, rfl⟩

/-- The 1 % bound of `demo_within` is false at step 121. -/
theorem demo_within_121_false : ¬ ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), DemoStart (z 0) →
    (∀ k < 121, RExec midpointProg (z k) (z (k + 1)) (tr k)) →
    ∀ x v : ℝ → ℝ, IsOscillation 1 x v → x 0 = 1 → v 0 = 0 →
    oscNorm 1 (z 121 0 - x (121 * tenth)) (z 121 1 - v (121 * tenth)) ≤ 1 / 100 * oscNorm 1 1 0 := by
  intro H
  obtain ⟨z, tr, hz, hrun⟩ := midpoint_run_exists demoEnv
  obtain ⟨x, v, hsol, hx, hv⟩ := oscillation_exists one_ne_zero 1 0
  have hs : DemoStart (z 0) := hz ▸ demoStart_demoEnv
  exact absurd (H z tr hs (fun k _ => hrun k) x v hsol hx hv)
    (not_le.mpr (demo_exceeds z tr hs (fun k _ => hrun k) x v hsol hx hv))

/-- `midpoint_trajectory_error` without the phase term is false: rounding does not explain the distance. -/
theorem no_phase_term_false : ¬ ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ),
    z 0 2 ∈ F64 → z 0 3 ∈ F64 →
    z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1 → z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4 →
    oscEnergy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20) →
    (∀ k < N, RExec midpointProg (z k) (z (k + 1)) (tr k)) → N ≤ 2 ^ 45 →
    ∀ x v : ℝ → ℝ, IsOscillation (z 0 3) x v → x 0 = z 0 0 → v 0 = z 0 1 →
    oscNorm (z 0 3) (z N 0 - x (N * z 0 2)) (z N 1 - v (N * z 0 2)) ≤
      20 * N * u * oscNorm (z 0 3) (z 0 0) (z 0 1) := by
  intro H
  obtain ⟨z, tr, hz, hrun⟩ := midpoint_run_exists demoEnv
  obtain ⟨x, v, hsol, hx, hv⟩ := oscillation_exists one_ne_zero 1 0
  have hs : DemoStart (z 0) := hz ▸ demoStart_demoEnv
  have hbig := demo_exceeds z tr hs (fun k _ => hrun k) x v hsol hx hv
  obtain ⟨h0, h1, h2, h3⟩ := hs
  have hE : oscEnergy (z 0) = 1 / 2 := by rw [oscEnergy, h0, h1, h3]; norm_num
  have hone : (1 : ℝ) ∈ F64 := by simpa using intCast_mem_F64 (m := 1) (by norm_num)
  have h := H z tr 121 (h2 ▸ tenth_mem) (h3 ▸ hone)
    (by rw [h2, tenth]; constructor <;> norm_num [zpow_neg]) (by rw [h3]; constructor <;> norm_num)
    (by rw [hE]; constructor <;> norm_num [zpow_neg]) (fun k _ => hrun k) (by norm_num) x v
    (h3 ▸ hsol) (by rw [hx, h0]) (by rw [hv, h1])
  rw [h0, h1, h2, h3] at h
  push_cast at h
  rw [oscNorm_demo] at h hbig
  have := u_le
  norm_num at h hbig this
  linarith

end PhysVerify.LagrangianToCode.MidpointAccuracy
