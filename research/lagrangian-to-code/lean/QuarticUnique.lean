/-
The equation `m = g(m)` of the energy-keeping step for the quartic oscillator has exactly one real solution.

`QuarticStep.lean` runs 18 iterations of `g` from `m = p`. Here, on the same range (`0 <= h <= 1/8`, `0 <= lam <= 4`,
`0 <= w <= 2`, `H(q,p) <= 2.02`):
  1. exactly one real `m*` solves `m = g(m)`; nothing is assumed about where it lies;
  2. the step `q* = q + h m*`, `p* = 2 m* - p` keeps `H` exactly;
  3. the exact-arithmetic result of the program is within `(8/7) h |rho|` in `q` and `(16/7) |rho|` in `p` of that step,
     where `rho` is the residual the 18 iterations leave, at most `2^-55 sqrt (2 H)`.
This is about exact arithmetic. The step is not variational and not symplectic, and nothing is claimed about phase
accuracy.

This file has no `import` lines: `quartic_unique_check.py` puts it below the text of `QuarticStep.lean`.
-/
namespace PhysVerify.LagrangianToCode.Quartic

open PhysVerify PhysVerify.Expr

/-- A solution has residual zero. -/
theorem quarticRho_eq_zero {h lam w q p m : ℝ} (hm : m = quarticG h lam w q p m) :
    quarticRho h lam w q p m = 0 := sub_eq_zero.2 hm

/-- **The step of a solution keeps the energy exactly.** This needs no range. -/
theorem quarticH_solution {h lam w q p m : ℝ} (hm : m = quarticG h lam w q p m) :
    quarticH lam w (q + h * m) (2 * m - p) = quarticH lam w q p := by
  have e := quarticH_step h lam w q p m
  rw [quarticRho_eq_zero hm, mul_zero] at e
  exact sub_eq_zero.1 e

/-- Every solution has `|m| <= P = sqrt (2 H)`: it is the mean of `p` and `2 m - p`, and both are at most `P`. -/
theorem quartic_solution_abs_le {h lam w q p P m : ℝ} (hlam : 0 ≤ lam) (hP : 0 ≤ P)
    (hH : P ^ 2 = 2 * quarticH lam w q p) (hm : m = quarticG h lam w q p m) : |m| ≤ P := by
  have h1 := abs_le.1 (quartic_sizes hlam hP hH).1
  have h2 := abs_le.1 (quartic_sizes hlam hP (hH.trans (by rw [quarticH_solution hm]))).1
  exact abs_le.2 ⟨by linarith [h1.1, h2.1], by linarith [h1.2, h2.2]⟩

/-- `H` is not negative when `lam` is not. -/
theorem quarticH_nonneg {lam w q p : ℝ} (hlam : 0 ≤ lam) : 0 ≤ quarticH lam w q p := by
  unfold quarticH; positivity

/-- **Statement 1.** On the range, exactly one real `m` solves `m = g(m)`. -/
theorem quartic_existsUnique {h lam w q p : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2)
    (hH' : quarticH lam w q p ≤ 2.02) :
    ∃! m : ℝ, m = quarticG h lam w q p m := by
  have hP := Real.sqrt_nonneg (2 * quarticH lam w q p)
  have hH := Real.sq_sqrt (mul_nonneg zero_le_two (quarticH_nonneg (w := w) (q := q) (p := p) hlam))
  generalize √(2 * quarticH lam w q p) = P at hP hH
  have hball := fun (m : ℝ) (hm : |m| ≤ 1.5 * P) =>
    abs_le.1 (quarticG_ball hh hh' hlam hlam' hw hw' hP hH hH' hm)
  have hc : Continuous fun m => m - quarticG h lam w q p m := by
    unfold quarticG quarticD; fun_prop
  have hR : (0 : ℝ) ≤ 1.5 * P := by positivity
  obtain ⟨m, -, hm⟩ : (0 : ℝ) ∈ (fun m => m - quarticG h lam w q p m) '' Set.Icc (-(1.5 * P)) (1.5 * P) := by
    refine intermediate_value_Icc (by linarith) hc.continuousOn ⟨?_, ?_⟩
    · have := (hball (-(1.5 * P)) (by rw [abs_neg, abs_of_nonneg hR])).1
      linarith
    · have := (hball (1.5 * P) (by rw [abs_of_nonneg hR])).2
      linarith
  have hm : m = quarticG h lam w q p m := sub_eq_zero.1 hm
  refine ⟨m, hm, fun m' (hm' : m' = quarticG h lam w q p m') => ?_⟩
  have b := quartic_solution_abs_le hlam hP hH hm
  have b' := quartic_solution_abs_le hlam hP hH hm'
  have hl := quarticG_lipschitz hh hh' hlam hlam' hw hw' hP hH hH' (m := m') (m' := m) (by linarith) (by linarith)
  rw [← hm, ← hm'] at hl
  have h0 := abs_nonneg (m' - m)
  exact sub_eq_zero.1 (abs_eq_zero.1 (by linarith))

/-- The value after 18 iterations is within `(8/7) |rho|` of any solution. -/
theorem quarticM_18_dist {h lam w q p m : ℝ} (hh : 0 ≤ h) (hh' : h ≤ 1 / 8)
    (hlam : 0 ≤ lam) (hlam' : lam ≤ 4) (hw : 0 ≤ w) (hw' : w ≤ 2)
    (hH' : quarticH lam w q p ≤ 2.02) (hm : m = quarticG h lam w q p m) :
    |quarticM 18 h lam w q p - m| ≤ 8 / 7 * |quarticRho h lam w q p (quarticM 18 h lam w q p)| := by
  have hP := Real.sqrt_nonneg (2 * quarticH lam w q p)
  have hH := Real.sq_sqrt (mul_nonneg zero_le_two (quarticH_nonneg (w := w) (q := q) (p := p) hlam))
  have hb := (quarticRho_18_le hh hh' hlam hlam' hw hw' hH').1
  generalize √(2 * quarticH lam w q p) = P at hP hH hb
  have b := quartic_solution_abs_le hlam hP hH hm
  generalize quarticM 18 h lam w q p = x at hb
  have hl := quarticG_lipschitz hh hh' hlam hlam' hw hw' hP hH hH' hb (show |m| ≤ 1.5 * P by linarith)
  have e : x - m = quarticRho h lam w q p x + (quarticG h lam w q p x - quarticG h lam w q p m) := by
    rw [← hm]; unfold quarticRho; ring
  have ht := abs_add_le (quarticRho h lam w q p x) (quarticG h lam w q p x - quarticG h lam w q p m)
  rw [← e] at ht
  linarith

/-- **Statement 3, with the residual.** The program's exact result against the step of a solution `m`, one bound for
`q` and one for `p`. Variables: q 0, p 1, h 2, lam 3, w 4. -/
theorem quarticProg_18_near (env : ℕ → ℝ) {m : ℝ} (hh : 0 ≤ env 2) (hh' : env 2 ≤ 1 / 8)
    (hlam : 0 ≤ env 3) (hlam' : env 3 ≤ 4) (hw : 0 ≤ env 4) (hw' : env 4 ≤ 2)
    (hH' : quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2.02)
    (hm : m = quarticG (env 2) (env 3) (env 4) (env 0) (env 1) m) :
    |exec (quarticProg 18) env 0 - (env 0 + env 2 * m)|
        ≤ 8 / 7 * env 2 * |quarticRho (env 2) (env 3) (env 4) (env 0) (env 1)
            (quarticM 18 (env 2) (env 3) (env 4) (env 0) (env 1))|
      ∧ |exec (quarticProg 18) env 1 - (2 * m - env 1)|
        ≤ 16 / 7 * |quarticRho (env 2) (env 3) (env 4) (env 0) (env 1)
            (quarticM 18 (env 2) (env 3) (env 4) (env 0) (env 1))| := by
  obtain ⟨e0, e1, -, -, -⟩ := exec_quarticProg 18 env
  have hd := quarticM_18_dist hh hh' hlam hlam' hw hw' hH' hm
  rw [e0, e1]
  generalize quarticM 18 (env 2) (env 3) (env 4) (env 0) (env 1) = x at hd
  constructor
  · rw [show env 0 + env 2 * x - (env 0 + env 2 * m) = env 2 * (x - m) by ring, abs_mul, abs_of_nonneg hh]
    linarith [mul_le_mul_of_nonneg_left hd hh]
  · rw [show 2 * x - env 1 - (2 * m - env 1) = 2 * (x - m) by ring, abs_mul, abs_two]
    linarith

/-- **Statement 3, with the bound on the residual put in**: `(8/7) h 2^-55 P` in `q` and `(16/7) 2^-55 P` in `p`,
`P = sqrt (2 H)`. -/
theorem quarticProg_18_near_sqrt (env : ℕ → ℝ) {m : ℝ} (hh : 0 ≤ env 2) (hh' : env 2 ≤ 1 / 8)
    (hlam : 0 ≤ env 3) (hlam' : env 3 ≤ 4) (hw : 0 ≤ env 4) (hw' : env 4 ≤ 2)
    (hH' : quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2.02)
    (hm : m = quarticG (env 2) (env 3) (env 4) (env 0) (env 1) m) :
    |exec (quarticProg 18) env 0 - (env 0 + env 2 * m)|
        ≤ 8 / 7 * env 2 * ((1 / 2) ^ 55 * √(2 * quarticH (env 3) (env 4) (env 0) (env 1)))
      ∧ |exec (quarticProg 18) env 1 - (2 * m - env 1)|
        ≤ 16 / 7 * ((1 / 2) ^ 55 * √(2 * quarticH (env 3) (env 4) (env 0) (env 1))) := by
  obtain ⟨h0, h1⟩ := quarticProg_18_near env hh hh' hlam hlam' hw hw' hH' hm
  have hr := (quarticRho_18_le hh hh' hlam hlam' hw hw' hH').2
  exact ⟨h0.trans (by gcongr), h1.trans (by gcongr)⟩

end PhysVerify.LagrangianToCode.Quartic
