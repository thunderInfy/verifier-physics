/-
Wrong certificates and programs. The checks return `false`, by `decide +kernel`.
Written by StepBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

theorem q_E1_N_large : ({ q_E1 with N := 426477237441 } : Cert).checkStep potQ 18 = false := by
  decide +kernel

theorem q_E1_R_small : ({ q_E1 with R := 19155 / 2 ^ 13 } : Cert).checkIter potQ = false := by
  decide +kernel

theorem q_E1_eta_small : ({ q_E1 with eta := 5865 / 2 ^ 63 } : Cert).checkIter potQ = false := by
  decide +kernel

theorem q_E1_L_small : ({ q_E1 with L := 2249 / 2 ^ 16 } : Cert).checkStep potQ 18 = false := by
  decide +kernel

theorem q_E1_c_small : ({ q_E1 with c := 659 / 16 } : Cert).checkStep potQ 18 = false := by
  decide +kernel

theorem q_E1024_N_large : ({ q_E1024 with N := 775413158983 } : Cert).checkStep potQ 18 = false := by
  decide +kernel

theorem qbox_E1_N_large : ({ qbox_E1 with N := 399822410101 } : Cert).checkStep potQ 18 = false := by
  decide +kernel

theorem qbox_E1024_N_large : ({ qbox_E1024 with N := 729209784225 } : Cert).checkStep potQ 18 = false := by
  decide +kernel

theorem s_E1_N_large : ({ s_E1 with N := 229400959015 } : Cert).checkStep potS 18 = false := by
  decide +kernel

theorem s_E1_R_small : ({ s_E1 with R := 42173 / 2 ^ 14 } : Cert).checkIter potS = false := by
  decide +kernel

theorem s_E1_eta_small : ({ s_E1 with eta := 9927 / 2 ^ 63 } : Cert).checkIter potS = false := by
  decide +kernel

theorem s_E1_L_small : ({ s_E1 with L := 1685 / 2 ^ 14 } : Cert).checkStep potS 18 = false := by
  decide +kernel

theorem s_E1_c_small : ({ s_E1 with c := 613 / 8 } : Cert).checkStep potS 18 = false := by
  decide +kernel

theorem s_E1024_N_large : ({ s_E1024 with N := 815869497713 } : Cert).checkStep potS 18 = false := by
  decide +kernel

/-! A start with H just above 2 E, p = 2 + 2^-51 in place of 2: the hypothesis of the N-step theorem is false. -/

theorem q_E1_start_limit : Quartic.quarticH (startAt 2 3) (startAt 2 4) (startAt 2 0) (startAt 2 1) = 2 * (1) := by
  norm_num [startAt, Quartic.quarticH]

theorem q_E1_start_high : ¬ Quartic.quarticH (startAt (2 + 1 / 2 ^ 51) 3) (startAt (2 + 1 / 2 ^ 51) 4)
    (startAt (2 + 1 / 2 ^ 51) 0) (startAt (2 + 1 / 2 ^ 51) 1) ≤ 2 * (1) := by
  norm_num [startAt, Quartic.quarticH]

theorem s_E1_start_limit : sexticH (startAt 2 0) (startAt 2 1) = 2 * (1) := by
  norm_num [startAt, sexticH]

theorem s_E1_start_high : ¬ sexticH (startAt (2 + 1 / 2 ^ 51) 0) (startAt (2 + 1 / 2 ^ 51) 1) ≤ 2 * (1) := by
  norm_num [startAt, sexticH]

/-- One iteration instead of 18, with the same final bound. -/
theorem q_E1_one : q_E1.checkStep potQ 1 = false := by decide +kernel

theorem s_E1_one : s_E1.checkStep potS 1 = false := by decide +kernel

/-! V = q^2/32 + q^6. There is a ball and L < 1, but 18 iterations do not reach rounding level. -/

def potStiff : Pot where
  D := (.mul (.add (.var 0) (.var 6)) (.add (.lit ((1 : ℚ) / 32)) (.add (.add (.mul (.mul (.var 0) (.var 0)) (.mul (.var 0) (.var 0))) (.mul (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6)))) (.mul (.mul (.var 6) (.var 6)) (.mul (.var 6) (.var 6))))))
  a₁ := (.lit ((1 : ℚ) / 32))
  a₂ := (.lit (0 : ℚ))
  a₃ := (.lit (1 : ℚ))
  hD := by intro env; simp only [Expr.eval, famD]; push_cast; ring

def stiff_E1 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := none, w := none,
    E := 1, Hb := 1100585370625 / 2 ^ 39, Qb := 293329 / 2 ^ 18, Pb := 2049 / 1024,
    R := 65957 / 2 ^ 14, eta := 2069 / 2 ^ 59, L := 2233 / 2 ^ 12,
    S0 := 7029 / 2 ^ 59, rho := 4917 / 2 ^ 27, dq := 4353 / 2 ^ 64, dp := 8197 / 2 ^ 65,
    c := 42508034900393 / 16, N := 6 }

theorem stiff_E1_step : stiff_E1.checkStep potStiff 18 = false := by decide +kernel

/-! The coefficient 1/6, for V = q^2/2 + q^4/4 + q^6/6: no certificate passes, and 1/6 is not a double. -/

def potSixth : Pot where
  D := (.mul (.add (.var 0) (.var 6)) (.add (.lit ((1 : ℚ) / 2)) (.add (.mul (.lit ((1 : ℚ) / 4)) (.add (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6)))) (.mul (.lit ((1 : ℚ) / 6)) (.add (.add (.mul (.mul (.var 0) (.var 0)) (.mul (.var 0) (.var 0))) (.mul (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6)))) (.mul (.mul (.var 6) (.var 6)) (.mul (.var 6) (.var 6))))))))
  a₁ := (.lit ((1 : ℚ) / 2))
  a₂ := (.lit ((1 : ℚ) / 4))
  a₃ := (.lit ((1 : ℚ) / 6))
  hD := by intro env; simp only [Expr.eval, famD]; push_cast; ring

theorem sixth_refused (c : Cert) (J : ℕ) : c.checkStep potSixth J = false := by
  unfold Cert.checkStep
  rw [show evalB c.box potSixth.a₃ = none from evalB_sixth _]
  split
  · next h _ => simp at h
  · rfl

theorem sixth_no_double : (1 / 6 : ℝ) ∉ F64 := sixth_not_mem_F64

/-! One sign of D changed, q*q - y*y instead of q*q + y*y: it is not the D of the potential of Q, so there is no `Pot`. -/

def flippedD : Expr := (.mul (.add (.var 0) (.var 6)) (.add (.mul (.lit ((1 : ℚ) / 2)) (.mul (.var 4) (.var 4))) (.mul (.mul (.lit ((1 : ℚ) / 4)) (.var 3)) (.sub (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6))))))

theorem flipped_no_pot :
    ¬ ∀ env : ℕ → ℝ, flippedD.eval env
      = famD (potQ.a₁.eval env) (potQ.a₂.eval env) (potQ.a₃.eval env) (env 0) (env 6) := by
  intro h
  have := h fun _ => 1
  rw [potQ_a₁, potQ_a₂, potQ_a₃] at this
  norm_num [flippedD, Expr.eval, famD] at this

end PhysVerify.LagrangianToCode.StepBound
