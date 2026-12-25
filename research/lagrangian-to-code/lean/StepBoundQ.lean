/-
Program Q, V = w^2 q^2/2 + lam q^4/4: the certificates, for four windows.
Written by StepBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

def potQ : Pot where
  D := (.mul (.add (.var 0) (.var 6)) (.add (.mul (.lit ((1 : ℚ) / 2)) (.mul (.var 4) (.var 4))) (.mul (.mul (.lit ((1 : ℚ) / 4)) (.var 3)) (.add (.mul (.var 0) (.var 0)) (.mul (.var 6) (.var 6))))))
  a₁ := (.mul (.lit ((1 : ℚ) / 2)) (.mul (.var 4) (.var 4)))
  a₂ := (.mul (.lit ((1 : ℚ) / 4)) (.var 3))
  a₃ := (.lit (0 : ℚ))
  hD := by intro env; simp only [Expr.eval, famD]; push_cast; ring

lemma potQ_a₁ (env : ℕ → ℝ) : potQ.a₁.eval env = 2⁻¹ * (env 4 * env 4) := by simp [potQ, Expr.eval]
lemma potQ_a₂ (env : ℕ → ℝ) : potQ.a₂.eval env = 4⁻¹ * env 3 := by simp [potQ, Expr.eval]
lemma potQ_a₃ (env : ℕ → ℝ) : potQ.a₃.eval env = 0 := by simp [potQ, Expr.eval]

/-- This is the pinned program of QuarticStep.lean. -/
theorem progQ (J : ℕ) : prog potQ.D J = Quartic.quarticProg J := rfl

lemma potQ_H (env : ℕ → ℝ) : potQ.H env = Quartic.quarticH (env 3) (env 4) (env 0) (env 1) := by
  rw [Pot.H, potQ_a₁, potQ_a₂, potQ_a₃]; unfold famH famV Quartic.quarticH; ring

/-- Runs of the pinned program exist, from every start. -/
theorem potQ_run_exists (J : ℕ) (env : ℕ → ℝ) : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check),
    z 0 = env ∧ ∀ n, RExec (Quartic.quarticProg J) (z n) (z (n + 1)) (tr n) :=
  run_exists (D := potQ.D) (by
    repeat' first | exact trivial | exact roundable_lit (by decide +kernel) | refine ⟨?_, ?_⟩) J env

/-! #### q_E1 -/

def q_E1 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := some (2 ^ 80, 2 ^ 80), w := some (2 ^ 80, 2 ^ 80),
    E := 1, Hb := 1100585370625 / 2 ^ 39, Qb := 370849 / 2 ^ 18, Pb := 2049 / 1024,
    R := 38311 / 2 ^ 14, eta := 11731 / 2 ^ 64, L := 1125 / 2 ^ 15,
    S0 := 6283 / 2 ^ 63, rho := 12567 / 2 ^ 64, dq := 8189 / 2 ^ 65, dp := 8197 / 2 ^ 65,
    c := 165 / 4, N := 426477237440 }

theorem q_E1_checkIter : q_E1.checkIter potQ = true := by decide +kernel

theorem q_E1_checkStep : q_E1.checkStep potQ 18 = true := by decide +kernel

lemma q_E1_box {env : ℕ → ℝ} (hh : env 2 = 1 / 8) (hl : env 3 = 1) (hw : env 4 = 1) : q_E1.InBox env := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [q_E1, val, hh]
  · intro r hr; obtain rfl := Option.some.inj hr; norm_num [q_E1, val, hl]
  · intro r hr; obtain rfl := Option.some.inj hr; norm_num [q_E1, val, hw]

/-- One rounded iterate: the ball is kept, and the error is at most 5.728 u. -/
theorem q_E1_iterate {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : env 3 = 1) (hw : env 4 = 1)
    (h0 : |env 0| ≤ 370849 / 2 ^ 18) (h1 : |env 1| ≤ 2049 / 1024) (h5 : |env 5| ≤ 38311 / 2 ^ 14)
    (r : RExec (iter potQ.D) env env' t) :
    |env' 5| ≤ 38311 / 2 ^ 14 ∧
      |env' 5 - famG (2⁻¹ * (env 4 * env 4)) (4⁻¹ * env 3) 0 (env 2) (env 0) (env 1) (env 5)| ≤ 11731 / 2 ^ 11 * u ∧ AllOk t := by
  have k := iterate_of_step q_E1_checkIter q_E1_checkStep (q_E1_box hh hl hw)
    (by rw [(show (q_E1.Qb : ℝ) = 370849 / 2 ^ 18 by norm_num [q_E1])]; exact h0) (by rw [(show (q_E1.Pb : ℝ) = 2049 / 1024 by norm_num [q_E1])]; exact h1)
    (by rw [(show (q_E1.R : ℝ) = 38311 / 2 ^ 14 by norm_num [q_E1])]; exact h5) r
  rw [(show (q_E1.R : ℝ) = 38311 / 2 ^ 14 by norm_num [q_E1]), show (q_E1.eta : ℝ) = 11731 / 2 ^ 11 * u by rw [u_eq]; norm_num [q_E1],
    potQ_a₁, potQ_a₂, potQ_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most 165 / 4 u E, E = 1, and every check holds. -/
theorem q_E1_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : env 3 = 1) (hw : env 4 = 1)
    (hH : Quartic.quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10))
    (r : RExec (Quartic.quarticProg 18) env env' t) :
    |Quartic.quarticH (env 3) (env 4) (env' 0) (env' 1) - Quartic.quarticH (env 3) (env 4) (env 0) (env 1)|
      ≤ 165 / 4 * u * (1) ∧ AllOk t := by
  simp only [← progQ] at r
  have k := step_sound q_E1_checkIter q_E1_checkStep (q_E1_box hh hl hw)
    (by rw [potQ_H, (show (q_E1.E : ℝ) = (1) by norm_num [q_E1])]; exact hH) r
  rw [potQ_H, potQ_H, k.2.2.2.1, k.2.2.2.2, (show (q_E1.E : ℝ) = (1) by norm_num [q_E1]),
    (show (q_E1.c : ℝ) = 165 / 4 by norm_num [q_E1])] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin: 426477237440 changes of c u E stay below the gap between 2 E and 2 E (1 + 2^-10). -/
theorem q_E1_margin : (426477237440 : ℝ) * (165 / 4 * u * (1)) ≤ 2 * (1) * (1 / 2 ^ 10) := by
  have k := steps_margin q_E1_checkStep
  rw [(show (q_E1.E : ℝ) = (1) by norm_num [q_E1]), (show (q_E1.c : ℝ) = 165 / 4 by norm_num [q_E1]),
    show (q_E1.N : ℝ) = 426477237440 by norm_num [q_E1]] at k
  exact k

/-- **N rounded steps** from a start with H <= 2 E, E = 1, for N <= 426477237440 (more than 2^38): after n <= N steps
the energy has changed by at most n times 165 / 4 u E, and every check of the N steps holds. -/
theorem q_E1_run {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 426477237440)
    (hh : z 0 2 = 1 / 8) (hl : z 0 3 = 1) (hw : z 0 4 = 1) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    (∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)|
        ≤ n * (165 / 4 * u * (1)) ∧
      Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10) ∧
      z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n) := by
  simp only [← progQ] at r
  have k := run_sound q_E1_checkIter q_E1_checkStep hN (q_E1_box hh hl hw)
    (by rw [potQ_H, (show (q_E1.E : ℝ) = (1) by norm_num [q_E1])]; exact hH) r
  simp only [potQ_H, (show (q_E1.E : ℝ) = (1) by norm_num [q_E1]), (show (q_E1.c : ℝ) = 165 / 4 by norm_num [q_E1])] at k
  exact ⟨fun n hn => ⟨(k.1 n hn).1, (k.1 n hn).2.1, (k.1 n hn).2.2.2⟩, k.2⟩

/-- The same, relative to 2 E: the change after n <= N steps is at most 2^-10 of it. -/
theorem q_E1_relative {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 426477237440)
    (hh : z 0 2 = 1 / 8) (hl : z 0 3 = 1) (hw : z 0 4 = 1) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    ∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)| ≤ 1 / 2 ^ 10 * (2 * (1)) := by
  simp only [← progQ] at r
  have k := run_relative q_E1_checkIter q_E1_checkStep hN (q_E1_box hh hl hw)
    (by rw [potQ_H, (show (q_E1.E : ℝ) = (1) by norm_num [q_E1])]; exact hH) r
  simp only [potQ_H, (show (q_E1.E : ℝ) = (1) by norm_num [q_E1])] at k
  exact k

/-- **The hypotheses of `q_E1_run` can be met**, for any N: a run from q = 0, p = 3 / 2, h = 1/8. -/
theorem q_E1_exists : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = startAt (3 / 2) ∧
    (z 0 2 = 1 / 8) ∧ (z 0 3 = 1) ∧ (z 0 4 = 1) ∧
    0 < Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ∧ Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1) ∧
    ∀ n, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n) := by
  obtain ⟨z, tr, h, r⟩ := potQ_run_exists 18 (startAt (3 / 2))
  refine ⟨z, tr, h, ?_, ?_, ?_, ?_, ?_, r⟩ <;> rw [h] <;> norm_num [startAt, Quartic.quarticH]

/-! #### q_E1024 -/

def q_E1024 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := some (2 ^ 80, 2 ^ 80), w := some (2 ^ 80, 2 ^ 80),
    E := 1 / 1024, Hb := 1100585370625 / 2 ^ 49, Qb := 16377 / 2 ^ 18, Pb := 2049 / 2 ^ 15,
    R := 547 / 2 ^ 13, eta := 12917 / 2 ^ 70, L := 2077 / 2 ^ 19,
    S0 := 3255 / 2 ^ 68, rho := 13021 / 2 ^ 70, dq := 10377 / 2 ^ 70, dp := 8197 / 2 ^ 70,
    c := 363 / 16, N := 775413158982 }

theorem q_E1024_checkIter : q_E1024.checkIter potQ = true := by decide +kernel

theorem q_E1024_checkStep : q_E1024.checkStep potQ 18 = true := by decide +kernel

lemma q_E1024_box {env : ℕ → ℝ} (hh : env 2 = 1 / 8) (hl : env 3 = 1) (hw : env 4 = 1) : q_E1024.InBox env := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [q_E1024, val, hh]
  · intro r hr; obtain rfl := Option.some.inj hr; norm_num [q_E1024, val, hl]
  · intro r hr; obtain rfl := Option.some.inj hr; norm_num [q_E1024, val, hw]

/-- One rounded iterate: the ball is kept, and the error is at most 0.099 u. -/
theorem q_E1024_iterate {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : env 3 = 1) (hw : env 4 = 1)
    (h0 : |env 0| ≤ 16377 / 2 ^ 18) (h1 : |env 1| ≤ 2049 / 2 ^ 15) (h5 : |env 5| ≤ 547 / 2 ^ 13)
    (r : RExec (iter potQ.D) env env' t) :
    |env' 5| ≤ 547 / 2 ^ 13 ∧
      |env' 5 - famG (2⁻¹ * (env 4 * env 4)) (4⁻¹ * env 3) 0 (env 2) (env 0) (env 1) (env 5)| ≤ 12917 / 2 ^ 17 * u ∧ AllOk t := by
  have k := iterate_of_step q_E1024_checkIter q_E1024_checkStep (q_E1024_box hh hl hw)
    (by rw [(show (q_E1024.Qb : ℝ) = 16377 / 2 ^ 18 by norm_num [q_E1024])]; exact h0) (by rw [(show (q_E1024.Pb : ℝ) = 2049 / 2 ^ 15 by norm_num [q_E1024])]; exact h1)
    (by rw [(show (q_E1024.R : ℝ) = 547 / 2 ^ 13 by norm_num [q_E1024])]; exact h5) r
  rw [(show (q_E1024.R : ℝ) = 547 / 2 ^ 13 by norm_num [q_E1024]), show (q_E1024.eta : ℝ) = 12917 / 2 ^ 17 * u by rw [u_eq]; norm_num [q_E1024],
    potQ_a₁, potQ_a₂, potQ_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most 363 / 16 u E, E = 1 / 1024, and every check holds. -/
theorem q_E1024_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : env 3 = 1) (hw : env 4 = 1)
    (hH : Quartic.quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2 * (1 / 1024) * (1 + 1 / 2 ^ 10))
    (r : RExec (Quartic.quarticProg 18) env env' t) :
    |Quartic.quarticH (env 3) (env 4) (env' 0) (env' 1) - Quartic.quarticH (env 3) (env 4) (env 0) (env 1)|
      ≤ 363 / 16 * u * (1 / 1024) ∧ AllOk t := by
  simp only [← progQ] at r
  have k := step_sound q_E1024_checkIter q_E1024_checkStep (q_E1024_box hh hl hw)
    (by rw [potQ_H, (show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024])]; exact hH) r
  rw [potQ_H, potQ_H, k.2.2.2.1, k.2.2.2.2, (show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024]),
    (show (q_E1024.c : ℝ) = 363 / 16 by norm_num [q_E1024])] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin: 775413158982 changes of c u E stay below the gap between 2 E and 2 E (1 + 2^-10). -/
theorem q_E1024_margin : (775413158982 : ℝ) * (363 / 16 * u * (1 / 1024)) ≤ 2 * (1 / 1024) * (1 / 2 ^ 10) := by
  have k := steps_margin q_E1024_checkStep
  rw [(show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024]), (show (q_E1024.c : ℝ) = 363 / 16 by norm_num [q_E1024]),
    show (q_E1024.N : ℝ) = 775413158982 by norm_num [q_E1024]] at k
  exact k

/-- **N rounded steps** from a start with H <= 2 E, E = 1 / 1024, for N <= 775413158982 (more than 2^39): after n <= N steps
the energy has changed by at most n times 363 / 16 u E, and every check of the N steps holds. -/
theorem q_E1024_run {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 775413158982)
    (hh : z 0 2 = 1 / 8) (hl : z 0 3 = 1) (hw : z 0 4 = 1) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1 / 1024))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    (∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)|
        ≤ n * (363 / 16 * u * (1 / 1024)) ∧
      Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) ≤ 2 * (1 / 1024) * (1 + 1 / 2 ^ 10) ∧
      z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n) := by
  simp only [← progQ] at r
  have k := run_sound q_E1024_checkIter q_E1024_checkStep hN (q_E1024_box hh hl hw)
    (by rw [potQ_H, (show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024])]; exact hH) r
  simp only [potQ_H, (show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024]), (show (q_E1024.c : ℝ) = 363 / 16 by norm_num [q_E1024])] at k
  exact ⟨fun n hn => ⟨(k.1 n hn).1, (k.1 n hn).2.1, (k.1 n hn).2.2.2⟩, k.2⟩

/-- The same, relative to 2 E: the change after n <= N steps is at most 2^-10 of it. -/
theorem q_E1024_relative {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 775413158982)
    (hh : z 0 2 = 1 / 8) (hl : z 0 3 = 1) (hw : z 0 4 = 1) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1 / 1024))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    ∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)| ≤ 1 / 2 ^ 10 * (2 * (1 / 1024)) := by
  simp only [← progQ] at r
  have k := run_relative q_E1024_checkIter q_E1024_checkStep hN (q_E1024_box hh hl hw)
    (by rw [potQ_H, (show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024])]; exact hH) r
  simp only [potQ_H, (show (q_E1024.E : ℝ) = (1 / 1024) by norm_num [q_E1024])] at k
  exact k

/-- **The hypotheses of `q_E1024_run` can be met**, for any N: a run from q = 0, p = 3 / 64, h = 1/8. -/
theorem q_E1024_exists : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = startAt (3 / 64) ∧
    (z 0 2 = 1 / 8) ∧ (z 0 3 = 1) ∧ (z 0 4 = 1) ∧
    0 < Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ∧ Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1 / 1024) ∧
    ∀ n, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n) := by
  obtain ⟨z, tr, h, r⟩ := potQ_run_exists 18 (startAt (3 / 64))
  refine ⟨z, tr, h, ?_, ?_, ?_, ?_, ?_, r⟩ <;> rw [h] <;> norm_num [startAt, Quartic.quarticH]

/-! #### qbox_E1 -/

def qbox_E1 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := some (2 ^ 80, 17 * 2 ^ 76), w := some (2 ^ 80, 17 * 2 ^ 76),
    E := 1, Hb := 1100585370625 / 2 ^ 39, Qb := 370849 / 2 ^ 18, Pb := 2049 / 1024,
    R := 38779 / 2 ^ 14, eta := 12351 / 2 ^ 64, L := 1207 / 2 ^ 15,
    S0 := 831 / 2 ^ 60, rho := 13297 / 2 ^ 64, dq := 8219 / 2 ^ 65, dp := 8197 / 2 ^ 65,
    c := 44, N := 399822410100 }

theorem qbox_E1_checkIter : qbox_E1.checkIter potQ = true := by decide +kernel

theorem qbox_E1_checkStep : qbox_E1.checkStep potQ 18 = true := by decide +kernel

lemma qbox_E1_box {env : ℕ → ℝ} (hh : env 2 = 1 / 8) (hl : 1 ≤ env 3 ∧ env 3 ≤ 17 / 16) (hw : 1 ≤ env 4 ∧ env 4 ≤ 17 / 16) : qbox_E1.InBox env := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [qbox_E1, val, hh]
  · intro r hr; obtain rfl := Option.some.inj hr; constructor <;> norm_num [val] <;> linarith [hl.1, hl.2]
  · intro r hr; obtain rfl := Option.some.inj hr; constructor <;> norm_num [val] <;> linarith [hw.1, hw.2]

/-- One rounded iterate: the ball is kept, and the error is at most 6.031 u. -/
theorem qbox_E1_iterate {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : 1 ≤ env 3 ∧ env 3 ≤ 17 / 16) (hw : 1 ≤ env 4 ∧ env 4 ≤ 17 / 16)
    (h0 : |env 0| ≤ 370849 / 2 ^ 18) (h1 : |env 1| ≤ 2049 / 1024) (h5 : |env 5| ≤ 38779 / 2 ^ 14)
    (r : RExec (iter potQ.D) env env' t) :
    |env' 5| ≤ 38779 / 2 ^ 14 ∧
      |env' 5 - famG (2⁻¹ * (env 4 * env 4)) (4⁻¹ * env 3) 0 (env 2) (env 0) (env 1) (env 5)| ≤ 12351 / 2 ^ 11 * u ∧ AllOk t := by
  have k := iterate_of_step qbox_E1_checkIter qbox_E1_checkStep (qbox_E1_box hh hl hw)
    (by rw [(show (qbox_E1.Qb : ℝ) = 370849 / 2 ^ 18 by norm_num [qbox_E1])]; exact h0) (by rw [(show (qbox_E1.Pb : ℝ) = 2049 / 1024 by norm_num [qbox_E1])]; exact h1)
    (by rw [(show (qbox_E1.R : ℝ) = 38779 / 2 ^ 14 by norm_num [qbox_E1])]; exact h5) r
  rw [(show (qbox_E1.R : ℝ) = 38779 / 2 ^ 14 by norm_num [qbox_E1]), show (qbox_E1.eta : ℝ) = 12351 / 2 ^ 11 * u by rw [u_eq]; norm_num [qbox_E1],
    potQ_a₁, potQ_a₂, potQ_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most 44 u E, E = 1, and every check holds. -/
theorem qbox_E1_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : 1 ≤ env 3 ∧ env 3 ≤ 17 / 16) (hw : 1 ≤ env 4 ∧ env 4 ≤ 17 / 16)
    (hH : Quartic.quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10))
    (r : RExec (Quartic.quarticProg 18) env env' t) :
    |Quartic.quarticH (env 3) (env 4) (env' 0) (env' 1) - Quartic.quarticH (env 3) (env 4) (env 0) (env 1)|
      ≤ 44 * u * (1) ∧ AllOk t := by
  simp only [← progQ] at r
  have k := step_sound qbox_E1_checkIter qbox_E1_checkStep (qbox_E1_box hh hl hw)
    (by rw [potQ_H, (show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1])]; exact hH) r
  rw [potQ_H, potQ_H, k.2.2.2.1, k.2.2.2.2, (show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1]),
    (show (qbox_E1.c : ℝ) = 44 by norm_num [qbox_E1])] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin: 399822410100 changes of c u E stay below the gap between 2 E and 2 E (1 + 2^-10). -/
theorem qbox_E1_margin : (399822410100 : ℝ) * (44 * u * (1)) ≤ 2 * (1) * (1 / 2 ^ 10) := by
  have k := steps_margin qbox_E1_checkStep
  rw [(show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1]), (show (qbox_E1.c : ℝ) = 44 by norm_num [qbox_E1]),
    show (qbox_E1.N : ℝ) = 399822410100 by norm_num [qbox_E1]] at k
  exact k

/-- **N rounded steps** from a start with H <= 2 E, E = 1, for N <= 399822410100 (more than 2^38): after n <= N steps
the energy has changed by at most n times 44 u E, and every check of the N steps holds. -/
theorem qbox_E1_run {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 399822410100)
    (hh : z 0 2 = 1 / 8) (hl : 1 ≤ z 0 3 ∧ z 0 3 ≤ 17 / 16) (hw : 1 ≤ z 0 4 ∧ z 0 4 ≤ 17 / 16) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    (∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)|
        ≤ n * (44 * u * (1)) ∧
      Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10) ∧
      z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n) := by
  simp only [← progQ] at r
  have k := run_sound qbox_E1_checkIter qbox_E1_checkStep hN (qbox_E1_box hh hl hw)
    (by rw [potQ_H, (show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1])]; exact hH) r
  simp only [potQ_H, (show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1]), (show (qbox_E1.c : ℝ) = 44 by norm_num [qbox_E1])] at k
  exact ⟨fun n hn => ⟨(k.1 n hn).1, (k.1 n hn).2.1, (k.1 n hn).2.2.2⟩, k.2⟩

/-- The same, relative to 2 E: the change after n <= N steps is at most 2^-10 of it. -/
theorem qbox_E1_relative {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 399822410100)
    (hh : z 0 2 = 1 / 8) (hl : 1 ≤ z 0 3 ∧ z 0 3 ≤ 17 / 16) (hw : 1 ≤ z 0 4 ∧ z 0 4 ≤ 17 / 16) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    ∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)| ≤ 1 / 2 ^ 10 * (2 * (1)) := by
  simp only [← progQ] at r
  have k := run_relative qbox_E1_checkIter qbox_E1_checkStep hN (qbox_E1_box hh hl hw)
    (by rw [potQ_H, (show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1])]; exact hH) r
  simp only [potQ_H, (show (qbox_E1.E : ℝ) = (1) by norm_num [qbox_E1])] at k
  exact k

/-- **The hypotheses of `qbox_E1_run` can be met**, for any N: a run from q = 0, p = 3 / 2, h = 1/8. -/
theorem qbox_E1_exists : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = startAt (3 / 2) ∧
    (z 0 2 = 1 / 8) ∧ (1 ≤ z 0 3 ∧ z 0 3 ≤ 17 / 16) ∧ (1 ≤ z 0 4 ∧ z 0 4 ≤ 17 / 16) ∧
    0 < Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ∧ Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1) ∧
    ∀ n, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n) := by
  obtain ⟨z, tr, h, r⟩ := potQ_run_exists 18 (startAt (3 / 2))
  refine ⟨z, tr, h, ?_, ?_, ?_, ?_, ?_, r⟩ <;> rw [h] <;> norm_num [startAt, Quartic.quarticH]

/-! #### qbox_E1024 -/

def qbox_E1024 : Cert :=
  { h := (2 ^ 77, 2 ^ 77), lam := some (2 ^ 80, 17 * 2 ^ 76), w := some (2 ^ 80, 17 * 2 ^ 76),
    E := 1 / 1024, Hb := 1100585370625 / 2 ^ 49, Qb := 16377 / 2 ^ 18, Pb := 2049 / 2 ^ 15,
    R := 551 / 2 ^ 13, eta := 13527 / 2 ^ 70, L := 2343 / 2 ^ 19,
    S0 := 13649 / 2 ^ 70, rho := 6825 / 2 ^ 69, dq := 10393 / 2 ^ 70, dp := 8197 / 2 ^ 70,
    c := 193 / 8, N := 729209784224 }

theorem qbox_E1024_checkIter : qbox_E1024.checkIter potQ = true := by decide +kernel

theorem qbox_E1024_checkStep : qbox_E1024.checkStep potQ 18 = true := by decide +kernel

lemma qbox_E1024_box {env : ℕ → ℝ} (hh : env 2 = 1 / 8) (hl : 1 ≤ env 3 ∧ env 3 ≤ 17 / 16) (hw : 1 ≤ env 4 ∧ env 4 ≤ 17 / 16) : qbox_E1024.InBox env := by
  refine ⟨?_, ?_, ?_⟩
  · norm_num [qbox_E1024, val, hh]
  · intro r hr; obtain rfl := Option.some.inj hr; constructor <;> norm_num [val] <;> linarith [hl.1, hl.2]
  · intro r hr; obtain rfl := Option.some.inj hr; constructor <;> norm_num [val] <;> linarith [hw.1, hw.2]

/-- One rounded iterate: the ball is kept, and the error is at most 0.103 u. -/
theorem qbox_E1024_iterate {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : 1 ≤ env 3 ∧ env 3 ≤ 17 / 16) (hw : 1 ≤ env 4 ∧ env 4 ≤ 17 / 16)
    (h0 : |env 0| ≤ 16377 / 2 ^ 18) (h1 : |env 1| ≤ 2049 / 2 ^ 15) (h5 : |env 5| ≤ 551 / 2 ^ 13)
    (r : RExec (iter potQ.D) env env' t) :
    |env' 5| ≤ 551 / 2 ^ 13 ∧
      |env' 5 - famG (2⁻¹ * (env 4 * env 4)) (4⁻¹ * env 3) 0 (env 2) (env 0) (env 1) (env 5)| ≤ 13527 / 2 ^ 17 * u ∧ AllOk t := by
  have k := iterate_of_step qbox_E1024_checkIter qbox_E1024_checkStep (qbox_E1024_box hh hl hw)
    (by rw [(show (qbox_E1024.Qb : ℝ) = 16377 / 2 ^ 18 by norm_num [qbox_E1024])]; exact h0) (by rw [(show (qbox_E1024.Pb : ℝ) = 2049 / 2 ^ 15 by norm_num [qbox_E1024])]; exact h1)
    (by rw [(show (qbox_E1024.R : ℝ) = 551 / 2 ^ 13 by norm_num [qbox_E1024])]; exact h5) r
  rw [(show (qbox_E1024.R : ℝ) = 551 / 2 ^ 13 by norm_num [qbox_E1024]), show (qbox_E1024.eta : ℝ) = 13527 / 2 ^ 17 * u by rw [u_eq]; norm_num [qbox_E1024],
    potQ_a₁, potQ_a₂, potQ_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most 193 / 8 u E, E = 1 / 1024, and every check holds. -/
theorem qbox_E1024_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8) (hl : 1 ≤ env 3 ∧ env 3 ≤ 17 / 16) (hw : 1 ≤ env 4 ∧ env 4 ≤ 17 / 16)
    (hH : Quartic.quarticH (env 3) (env 4) (env 0) (env 1) ≤ 2 * (1 / 1024) * (1 + 1 / 2 ^ 10))
    (r : RExec (Quartic.quarticProg 18) env env' t) :
    |Quartic.quarticH (env 3) (env 4) (env' 0) (env' 1) - Quartic.quarticH (env 3) (env 4) (env 0) (env 1)|
      ≤ 193 / 8 * u * (1 / 1024) ∧ AllOk t := by
  simp only [← progQ] at r
  have k := step_sound qbox_E1024_checkIter qbox_E1024_checkStep (qbox_E1024_box hh hl hw)
    (by rw [potQ_H, (show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024])]; exact hH) r
  rw [potQ_H, potQ_H, k.2.2.2.1, k.2.2.2.2, (show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024]),
    (show (qbox_E1024.c : ℝ) = 193 / 8 by norm_num [qbox_E1024])] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin: 729209784224 changes of c u E stay below the gap between 2 E and 2 E (1 + 2^-10). -/
theorem qbox_E1024_margin : (729209784224 : ℝ) * (193 / 8 * u * (1 / 1024)) ≤ 2 * (1 / 1024) * (1 / 2 ^ 10) := by
  have k := steps_margin qbox_E1024_checkStep
  rw [(show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024]), (show (qbox_E1024.c : ℝ) = 193 / 8 by norm_num [qbox_E1024]),
    show (qbox_E1024.N : ℝ) = 729209784224 by norm_num [qbox_E1024]] at k
  exact k

/-- **N rounded steps** from a start with H <= 2 E, E = 1 / 1024, for N <= 729209784224 (more than 2^39): after n <= N steps
the energy has changed by at most n times 193 / 8 u E, and every check of the N steps holds. -/
theorem qbox_E1024_run {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 729209784224)
    (hh : z 0 2 = 1 / 8) (hl : 1 ≤ z 0 3 ∧ z 0 3 ≤ 17 / 16) (hw : 1 ≤ z 0 4 ∧ z 0 4 ≤ 17 / 16) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1 / 1024))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    (∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)|
        ≤ n * (193 / 8 * u * (1 / 1024)) ∧
      Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) ≤ 2 * (1 / 1024) * (1 + 1 / 2 ^ 10) ∧
      z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n) := by
  simp only [← progQ] at r
  have k := run_sound qbox_E1024_checkIter qbox_E1024_checkStep hN (qbox_E1024_box hh hl hw)
    (by rw [potQ_H, (show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024])]; exact hH) r
  simp only [potQ_H, (show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024]), (show (qbox_E1024.c : ℝ) = 193 / 8 by norm_num [qbox_E1024])] at k
  exact ⟨fun n hn => ⟨(k.1 n hn).1, (k.1 n hn).2.1, (k.1 n hn).2.2.2⟩, k.2⟩

/-- The same, relative to 2 E: the change after n <= N steps is at most 2^-10 of it. -/
theorem qbox_E1024_relative {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 729209784224)
    (hh : z 0 2 = 1 / 8) (hl : 1 ≤ z 0 3 ∧ z 0 3 ≤ 17 / 16) (hw : 1 ≤ z 0 4 ∧ z 0 4 ≤ 17 / 16) (hH : Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1 / 1024))
    (r : ∀ n < N, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n)) :
    ∀ n ≤ N, |Quartic.quarticH (z n 3) (z n 4) (z n 0) (z n 1) - Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1)| ≤ 1 / 2 ^ 10 * (2 * (1 / 1024)) := by
  simp only [← progQ] at r
  have k := run_relative qbox_E1024_checkIter qbox_E1024_checkStep hN (qbox_E1024_box hh hl hw)
    (by rw [potQ_H, (show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024])]; exact hH) r
  simp only [potQ_H, (show (qbox_E1024.E : ℝ) = (1 / 1024) by norm_num [qbox_E1024])] at k
  exact k

/-- **The hypotheses of `qbox_E1024_run` can be met**, for any N: a run from q = 0, p = 3 / 64, h = 1/8. -/
theorem qbox_E1024_exists : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = startAt (3 / 64) ∧
    (z 0 2 = 1 / 8) ∧ (1 ≤ z 0 3 ∧ z 0 3 ≤ 17 / 16) ∧ (1 ≤ z 0 4 ∧ z 0 4 ≤ 17 / 16) ∧
    0 < Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ∧ Quartic.quarticH (z 0 3) (z 0 4) (z 0 0) (z 0 1) ≤ 2 * (1 / 1024) ∧
    ∀ n, RExec (Quartic.quarticProg 18) (z n) (z (n + 1)) (tr n) := by
  obtain ⟨z, tr, h, r⟩ := potQ_run_exists 18 (startAt (3 / 64))
  refine ⟨z, tr, h, ?_, ?_, ?_, ?_, ?_, r⟩ <;> rw [h] <;> norm_num [startAt, Quartic.quarticH]

end PhysVerify.LagrangianToCode.StepBound
