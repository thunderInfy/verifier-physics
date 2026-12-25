/-
Program S, V = q^2/2 + q^4/4 + q^6/8: the certificates, for two windows.
Written by StepBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

def potS : Pot where
  D := (.mul (.add (.var 0) (.var 6)) (.add (.lit ((1 : ℚ) / 2)) (.add (.mul (.lit ((1 : ℚ) / 4)) (.add (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6)))) (.mul (.lit ((1 : ℚ) / 8)) (.add (.add (.mul (.mul (.var 0) (.var 0)) (.mul (.var 0) (.var 0))) (.mul (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6)))) (.mul (.mul (.var 6) (.var 6)) (.mul (.var 6) (.var 6))))))))
  a₁ := (.lit ((1 : ℚ) / 2))
  a₂ := (.lit ((1 : ℚ) / 4))
  a₃ := (.lit ((1 : ℚ) / 8))
  hD := by intro env; simp only [Expr.eval, famD]; push_cast; ring

lemma potS_a₁ (env : ℕ → ℝ) : potS.a₁.eval env = 2⁻¹ := by simp [potS, Expr.eval]
lemma potS_a₂ (env : ℕ → ℝ) : potS.a₂.eval env = 4⁻¹ := by simp [potS, Expr.eval]
lemma potS_a₃ (env : ℕ → ℝ) : potS.a₃.eval env = 8⁻¹ := by simp [potS, Expr.eval]

/-- The energy of S. -/
noncomputable def sexticH (q p : ℝ) : ℝ := p ^ 2 / 2 + q ^ 2 / 2 + q ^ 4 / 4 + q ^ 6 / 8

lemma potS_H (env : ℕ → ℝ) : potS.H env = sexticH (env 0) (env 1) := by
  rw [Pot.H, potS_a₁, potS_a₂, potS_a₃]; unfold famH famV sexticH; ring

/-! #### s_E1 -/

def s_E1 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := none, w := none,
    E := 1, Hb := 1100585370625 / 2 ^ 39, Qb := 333853 / 2 ^ 18, Pb := 2049 / 1024,
    R := 21087 / 2 ^ 13, eta := 1241 / 2 ^ 60, L := 3371 / 2 ^ 15,
    S0 := 12205 / 2 ^ 63, rho := 6107 / 2 ^ 62, dq := 15705 / 2 ^ 66, dp := 8197 / 2 ^ 65,
    c := 1227 / 16, N := 229400959014 }

theorem s_E1_checkIter : s_E1.checkIter potS = true := by decide +kernel

theorem s_E1_checkStep : s_E1.checkStep potS 18 = true := by decide +kernel

lemma s_E1_box {env : ℕ → ℝ} (hh : env 2 = 1 / 8) : s_E1.InBox env := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [s_E1, val, hh]
  · intro r hr; simp [s_E1] at hr
  · intro r hr; simp [s_E1] at hr

/-- One rounded iterate: the ball is kept, and the error is at most 9.695 u. -/
theorem s_E1_iterate {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8)
    (h0 : |env 0| ≤ 333853 / 2 ^ 18) (h1 : |env 1| ≤ 2049 / 1024) (h5 : |env 5| ≤ 21087 / 2 ^ 13)
    (r : RExec (iter potS.D) env env' t) :
    |env' 5| ≤ 21087 / 2 ^ 13 ∧
      |env' 5 - famG 2⁻¹ 4⁻¹ 8⁻¹ (env 2) (env 0) (env 1) (env 5)| ≤ 1241 / 128 * u ∧ AllOk t := by
  have k := iterate_of_step s_E1_checkIter s_E1_checkStep (s_E1_box hh)
    (by rw [(show (s_E1.Qb : ℝ) = 333853 / 2 ^ 18 by norm_num [s_E1])]; exact h0) (by rw [(show (s_E1.Pb : ℝ) = 2049 / 1024 by norm_num [s_E1])]; exact h1)
    (by rw [(show (s_E1.R : ℝ) = 21087 / 2 ^ 13 by norm_num [s_E1])]; exact h5) r
  rw [(show (s_E1.R : ℝ) = 21087 / 2 ^ 13 by norm_num [s_E1]), show (s_E1.eta : ℝ) = 1241 / 128 * u by rw [u_eq]; norm_num [s_E1],
    potS_a₁, potS_a₂, potS_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most 1227 / 16 u E, E = 1, and every check holds. -/
theorem s_E1_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8)
    (hH : sexticH (env 0) (env 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10))
    (r : RExec (prog potS.D 18) env env' t) :
    |sexticH (env' 0) (env' 1) - sexticH (env 0) (env 1)|
      ≤ 1227 / 16 * u * (1) ∧ AllOk t := by
  have k := step_sound s_E1_checkIter s_E1_checkStep (s_E1_box hh)
    (by rw [potS_H, (show (s_E1.E : ℝ) = (1) by norm_num [s_E1])]; exact hH) r
  rw [potS_H, potS_H, k.2.2.2.1, k.2.2.2.2, (show (s_E1.E : ℝ) = (1) by norm_num [s_E1]),
    (show (s_E1.c : ℝ) = 1227 / 16 by norm_num [s_E1])] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin for 229400959014 steps. This is not a theorem about 229400959014 steps. -/
theorem s_E1_margin : (229400959014 : ℝ) * (1227 / 16 * u * (1)) ≤ 2 * (1) * (1 / 2 ^ 10) := by
  have k := steps_margin s_E1_checkStep
  rw [(show (s_E1.E : ℝ) = (1) by norm_num [s_E1]), (show (s_E1.c : ℝ) = 1227 / 16 by norm_num [s_E1]),
    show (s_E1.N : ℝ) = 229400959014 by norm_num [s_E1]] at k
  exact k

/-! #### s_E1024 -/

def s_E1024 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := none, w := none,
    E := 1 / 1024, Hb := 1100585370625 / 2 ^ 49, Qb := 2047 / 2 ^ 15, Pb := 2049 / 2 ^ 15,
    R := 547 / 2 ^ 13, eta := 11825 / 2 ^ 70, L := 2077 / 2 ^ 19,
    S0 := 745 / 2 ^ 66, rho := 11921 / 2 ^ 70, dq := 10377 / 2 ^ 70, dp := 8197 / 2 ^ 70,
    c := 345 / 16, N := 815869497712 }

theorem s_E1024_checkIter : s_E1024.checkIter potS = true := by decide +kernel

theorem s_E1024_checkStep : s_E1024.checkStep potS 18 = true := by decide +kernel

lemma s_E1024_box {env : ℕ → ℝ} (hh : env 2 = 1 / 8) : s_E1024.InBox env := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [s_E1024, val, hh]
  · intro r hr; simp [s_E1024] at hr
  · intro r hr; simp [s_E1024] at hr

/-- One rounded iterate: the ball is kept, and the error is at most 0.090 u. -/
theorem s_E1024_iterate {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8)
    (h0 : |env 0| ≤ 2047 / 2 ^ 15) (h1 : |env 1| ≤ 2049 / 2 ^ 15) (h5 : |env 5| ≤ 547 / 2 ^ 13)
    (r : RExec (iter potS.D) env env' t) :
    |env' 5| ≤ 547 / 2 ^ 13 ∧
      |env' 5 - famG 2⁻¹ 4⁻¹ 8⁻¹ (env 2) (env 0) (env 1) (env 5)| ≤ 11825 / 2 ^ 17 * u ∧ AllOk t := by
  have k := iterate_of_step s_E1024_checkIter s_E1024_checkStep (s_E1024_box hh)
    (by rw [(show (s_E1024.Qb : ℝ) = 2047 / 2 ^ 15 by norm_num [s_E1024])]; exact h0) (by rw [(show (s_E1024.Pb : ℝ) = 2049 / 2 ^ 15 by norm_num [s_E1024])]; exact h1)
    (by rw [(show (s_E1024.R : ℝ) = 547 / 2 ^ 13 by norm_num [s_E1024])]; exact h5) r
  rw [(show (s_E1024.R : ℝ) = 547 / 2 ^ 13 by norm_num [s_E1024]), show (s_E1024.eta : ℝ) = 11825 / 2 ^ 17 * u by rw [u_eq]; norm_num [s_E1024],
    potS_a₁, potS_a₂, potS_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most 345 / 16 u E, E = 1 / 1024, and every check holds. -/
theorem s_E1024_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8)
    (hH : sexticH (env 0) (env 1) ≤ 2 * (1 / 1024) * (1 + 1 / 2 ^ 10))
    (r : RExec (prog potS.D 18) env env' t) :
    |sexticH (env' 0) (env' 1) - sexticH (env 0) (env 1)|
      ≤ 345 / 16 * u * (1 / 1024) ∧ AllOk t := by
  have k := step_sound s_E1024_checkIter s_E1024_checkStep (s_E1024_box hh)
    (by rw [potS_H, (show (s_E1024.E : ℝ) = (1 / 1024) by norm_num [s_E1024])]; exact hH) r
  rw [potS_H, potS_H, k.2.2.2.1, k.2.2.2.2, (show (s_E1024.E : ℝ) = (1 / 1024) by norm_num [s_E1024]),
    (show (s_E1024.c : ℝ) = 345 / 16 by norm_num [s_E1024])] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin for 815869497712 steps. This is not a theorem about 815869497712 steps. -/
theorem s_E1024_margin : (815869497712 : ℝ) * (345 / 16 * u * (1 / 1024)) ≤ 2 * (1 / 1024) * (1 / 2 ^ 10) := by
  have k := steps_margin s_E1024_checkStep
  rw [(show (s_E1024.E : ℝ) = (1 / 1024) by norm_num [s_E1024]), (show (s_E1024.c : ℝ) = 345 / 16 by norm_num [s_E1024]),
    show (s_E1024.N : ℝ) = 815869497712 by norm_num [s_E1024]] at k
  exact k

end PhysVerify.LagrangianToCode.StepBound
