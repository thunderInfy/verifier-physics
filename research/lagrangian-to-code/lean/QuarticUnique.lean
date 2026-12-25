/-
The equation `m = g(m)` of the energy-keeping step for the quartic oscillator has exactly one real solution, for every
step size.

`rho(m) = m - g(m)` is the residual of `QuarticStep.lean`. The only hypothesis of 1 to 3 is `0 <= lam`; `h, w, q, p` are
any real numbers, `h < 0` included.
  1. `|m - m'| <= |rho(m) - rho(m')|` for all real `m, m'`;
  2. exactly one real `m*` solves `m = g(m)`, and the step `q* = q + h m*`, `p* = 2 m* - p` keeps `H` exactly;
  3. for every number `J` of iterations, the exact-arithmetic result of the program is within `|h| |rho|` in `q` and
     `2 |rho|` in `p` of that step, where `rho` is the residual the `J` iterations leave;
  4. for `J = 18` and `0 <= h <= 1/8`, `0 <= lam <= 4`, `0 <= w <= 2`, `H(q,p) <= 2.02`: `|rho| <= 2^-55 sqrt (2 H)`
     put into 3. Only this one needs a range.
Nothing here says that the iterations converge outside the range of 4.
This is about exact arithmetic. The step is not variational and not symplectic, and nothing is claimed about phase
accuracy.

This file has no `import` lines: `quartic_unique_check.py` puts it below the text of `QuarticStep.lean`.
-/
namespace PhysVerify.LagrangianToCode.Quartic

open PhysVerify PhysVerify.Expr

/-- A solution has residual zero. -/
theorem quarticRho_eq_zero {h lam w q p m : ℝ} (hm : m = quarticG h lam w q p m) :
    quarticRho h lam w q p m = 0 := sub_eq_zero.2 hm

/-- **The step of a solution keeps the energy exactly.** -/
theorem quarticH_solution {h lam w q p m : ℝ} (hm : m = quarticG h lam w q p m) :
    quarticH lam w (q + h * m) (2 * m - p) = quarticH lam w q p := by
  have e := quarticH_step h lam w q p m
  rw [quarticRho_eq_zero hm, mul_zero] at e
  exact sub_eq_zero.1 e

/-- Between any two points the residual has slope `1 + c` with `c >= 0`. Here `c = h^2 K / 2`, and `K >= 0` because
`q^2 + q (y + y') + y^2 + y y' + y'^2` is a sum of squares. -/
theorem quarticRho_slope {h lam w q p : ℝ} (hlam : 0 ≤ lam) (m m' : ℝ) :
    ∃ c : ℝ, 0 ≤ c ∧
      quarticRho h lam w q p m - quarticRho h lam w q p m' = (m - m') * (1 + c) := by
  have hS : ∀ y y' : ℝ, 0 ≤ q ^ 2 + q * (y + y') + y ^ 2 + y * y' + y' ^ 2 := fun y y' => by
    nlinarith [sq_nonneg (q + (y + y') / 2), sq_nonneg (y + y'), sq_nonneg y, sq_nonneg y']
  refine ⟨h ^ 2 / 2 * (w ^ 2 / 2 + lam / 4 * (q ^ 2 + q * ((q + h * m) + (q + h * m'))
    + (q + h * m) ^ 2 + (q + h * m) * (q + h * m') + (q + h * m') ^ 2)), ?_, ?_⟩
  · have := hS (q + h * m) (q + h * m')
    positivity
  · unfold quarticRho quarticG quarticD; ring

/-- **Statement 1.** The residual moves at least as far as `m` does. -/
theorem quarticRho_expands {h lam w q p : ℝ} (hlam : 0 ≤ lam) (m m' : ℝ) :
    |m - m'| ≤ |quarticRho h lam w q p m - quarticRho h lam w q p m'| := by
  obtain ⟨c, hc, e⟩ := quarticRho_slope (h := h) (w := w) (q := q) (p := p) hlam m m'
  rw [e, abs_mul, abs_of_nonneg (show 0 ≤ 1 + c by linarith)]
  exact le_mul_of_one_le_right (abs_nonneg _) (by linarith)

/-- **Statement 2.** Exactly one real `m` solves `m = g(m)`. -/
theorem quartic_existsUnique {h lam w q p : ℝ} (hlam : 0 ≤ lam) :
    ∃! m : ℝ, m = quarticG h lam w q p m := by
  have hc : Continuous (quarticRho h lam w q p) := by
    unfold quarticRho quarticG quarticD; fun_prop
  have hR := abs_nonneg (quarticRho h lam w q p 0)
  obtain ⟨m, -, hm⟩ : (0 : ℝ) ∈ quarticRho h lam w q p ''
      Set.Icc (-|quarticRho h lam w q p 0|) |quarticRho h lam w q p 0| := by
    refine intermediate_value_Icc (by linarith) hc.continuousOn ⟨?_, ?_⟩
    · obtain ⟨c, h0, e⟩ := quarticRho_slope (h := h) (w := w) (q := q) (p := p) hlam (-|quarticRho h lam w q p 0|) 0
      nlinarith [le_abs_self (quarticRho h lam w q p 0), mul_nonneg hR h0]
    · obtain ⟨c, h0, e⟩ := quarticRho_slope (h := h) (w := w) (q := q) (p := p) hlam |quarticRho h lam w q p 0| 0
      nlinarith [neg_abs_le (quarticRho h lam w q p 0), mul_nonneg hR h0]
  refine ⟨m, sub_eq_zero.1 hm, fun m' (hm' : m' = quarticG h lam w q p m') => ?_⟩
  have hl := quarticRho_expands (h := h) (w := w) (q := q) (p := p) hlam m' m
  rw [quarticRho_eq_zero hm', hm, sub_zero, abs_zero] at hl
  exact sub_eq_zero.1 (abs_nonpos_iff.1 hl)

/-- **Statement 3.** The program's exact result after `J` iterations against the step of the solution `m`, one bound for
`q` and one for `p`. Variables: q 0, p 1, h 2, lam 3, w 4. -/
theorem quarticProg_near (J : ℕ) (env : ℕ → ℝ) {m : ℝ} (hlam : 0 ≤ env 3)
    (hm : m = quarticG (env 2) (env 3) (env 4) (env 0) (env 1) m) :
    |exec (quarticProg J) env 0 - (env 0 + env 2 * m)|
        ≤ |env 2| * |quarticRho (env 2) (env 3) (env 4) (env 0) (env 1)
            (quarticM J (env 2) (env 3) (env 4) (env 0) (env 1))|
      ∧ |exec (quarticProg J) env 1 - (2 * m - env 1)|
        ≤ 2 * |quarticRho (env 2) (env 3) (env 4) (env 0) (env 1)
            (quarticM J (env 2) (env 3) (env 4) (env 0) (env 1))| := by
  obtain ⟨e0, e1, -, -, -⟩ := exec_quarticProg J env
  rw [e0, e1]
  generalize quarticM J (env 2) (env 3) (env 4) (env 0) (env 1) = x
  have hd := quarticRho_expands (h := env 2) (w := env 4) (q := env 0) (p := env 1) hlam x m
  rw [quarticRho_eq_zero hm, sub_zero] at hd
  constructor
  · rw [show env 0 + env 2 * x - (env 0 + env 2 * m) = env 2 * (x - m) by ring, abs_mul]
    linarith [mul_le_mul_of_nonneg_left hd (abs_nonneg (env 2))]
  · rw [show 2 * x - env 1 - (2 * m - env 1) = 2 * (x - m) by ring, abs_mul, abs_two]
    linarith

/-- **Statement 4.** 18 iterations on the range, with the bound on the residual put in. -/
theorem quarticProg_18_near_sqrt (env : ℕ → ℝ) {m : ℝ} (hh : 0 ≤ env 2) (hh' : env 2 ≤ 1 / 8)
    (hlam : 0 ≤ env 3) (hlam' : env 3 ≤ 4) (hw : 0 ≤ env 4) (hw' : env 4 ≤ 2)
    (hH' : quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2.02)
    (hm : m = quarticG (env 2) (env 3) (env 4) (env 0) (env 1) m) :
    |exec (quarticProg 18) env 0 - (env 0 + env 2 * m)|
        ≤ env 2 * ((1 / 2) ^ 55 * √(2 * quarticH (env 3) (env 4) (env 0) (env 1)))
      ∧ |exec (quarticProg 18) env 1 - (2 * m - env 1)|
        ≤ 2 * ((1 / 2) ^ 55 * √(2 * quarticH (env 3) (env 4) (env 0) (env 1))) := by
  obtain ⟨h0, h1⟩ := quarticProg_near 18 env hlam hm
  have hr := (quarticRho_18_le hh hh' hlam hlam' hw hw' hH').2
  rw [abs_of_nonneg hh] at h0
  have hq := mul_le_mul_of_nonneg_left hr hh
  have hq0 := mul_nonneg hh ((abs_nonneg _).trans hr)
  exact ⟨by linarith, by linarith⟩

end PhysVerify.LagrangianToCode.Quartic
