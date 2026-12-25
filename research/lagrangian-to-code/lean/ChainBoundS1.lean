/-
The chain of ChainBoundS.lean at twice the energy, H <= 2 (E = 1): the certificates for N = 32 and N = 1024, the bounds that
follow, and certificates that the checker refuses.
Written by ChainBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

/-! #### At most 32 particles, J = 35 -/

def chainS32E1 : ChainNums ℚ :=
  { N := 32, cells := 64, h := 1 / 8, E := 1, Hb := 1074791425 / 2 ^ 29,
    Qb := 333853 / 2 ^ 18, Pb := 524545 / 2 ^ 18, rho := 524545 / 2 ^ 18, rootN := 94119 / 2 ^ 14,
    R := 2115 / 1024, Sb := 135241439485273282594879 / 2 ^ 76, lam := 31 / 16, W := 8251 / 2 ^ 18,
    slope := 33 / 4, W2 := 2977 / 1024, K := 5717 / 512, L := 2859 / 2 ^ 13,
    ys := 11591 / 2 ^ 66, yc := 8461 / 2 ^ 67, s0 := 5781 / 2 ^ 64, s1 := 1449 / 2 ^ 62,
    res0 := 7055 / 2 ^ 60, res1 := 4191 / 2 ^ 62, mu := 2347 / 2 ^ 55,
    dmax := 12713 / 2 ^ 60, kap := 9411 / 2 ^ 12, dp := 8197 / 2 ^ 65,
    A := 65 / 16, B := 1841 / 8, C := 941 / 16 }

theorem chainS32E1_check : chainS32E1.check springsS 35 = true := by decide +kernel

/-- One rounded step. -/
theorem chainS32E1_step {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 32) {env env' : ℕ → ℝ} {t : List Check}
    (run : RExec (chainProg n sexticD 35) env env' t) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 2 * (1 + 1 / 2 ^ 10)) :
    AllOk t ∧ |sexticChainH n env' - sexticChainH n env| ≤ (65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u := by
  have k := chain_step springsS chainS32E1_check hn hN run (by rw [hh]; norm_num [chainS32E1])
    (by rw [springsS_H]; norm_num [chainS32E1]; linarith)
  rw [springsS_H, springsS_H] at k
  exact ⟨k.1, k.2.1.trans (le_of_eq (by norm_num [ChainNums.cn, chainS32E1]))⟩

/-- k rounded steps: from every start with H <= 2 there is a run, and this holds for every run. -/
theorem chainS32E1_steps {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 32) {k : ℕ}
    (hk : k * ((65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u) ≤ 1 / 2 ^ 10) (env : ℕ → ℝ) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 2) :
    (∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ j, RExec (chainProg n sexticD 35) (z j) (z (j + 1)) (tr j)) ∧
    ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env →
      (∀ j < k, RExec (chainProg n sexticD 35) (z j) (z (j + 1)) (tr j)) →
      (∀ j ≤ k, |sexticChainH n (z j) - sexticChainH n env|
        ≤ j * ((65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u)) ∧ ∀ j < k, AllOk (tr j) := by
  refine ⟨chain_run_exists sexticD_roundable n 35 env, ?_⟩
  rintro z tr rfl run
  have e : chainS32E1.cn n * u * (chainS32E1.E : ℝ) = (65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u := by
    norm_num [ChainNums.cn, chainS32E1]
  have e2 : (chainS32E1.E : ℝ) = 1 := by norm_num [chainS32E1]
  have h := chain_steps springsS chainS32E1_check hn hN (z := z) (tr := tr) (k := k)
    (by rw [← e, e2] at hk; linarith) run (by rw [hh]; norm_num [chainS32E1]) (by rw [springsS_H, e2]; linarith)
  rw [e] at h
  exact ⟨fun j hj => by have := h.1 j hj; rwa [springsS_H, springsS_H] at this, h.2⟩

/-! #### At most 1024 particles, J = 35 -/

def chainS1024E1 : ChainNums ℚ :=
  { N := 1024, cells := 64, h := 1 / 8, E := 1, Hb := 1074791425 / 2 ^ 29,
    Qb := 333853 / 2 ^ 18, Pb := 524545 / 2 ^ 18, rho := 524545 / 2 ^ 18, rootN := 2049 / 64,
    R := 2115 / 1024, Sb := 528286872989351196409 / 2 ^ 68, lam := 31 / 16, W := 8251 / 2 ^ 18,
    slope := 33 / 4, W2 := 2977 / 1024, K := 5717 / 512, L := 2859 / 2 ^ 13,
    ys := 11591 / 2 ^ 66, yc := 8461 / 2 ^ 67, s0 := 5781 / 2 ^ 64, s1 := 1449 / 2 ^ 62,
    res0 := 7055 / 2 ^ 60, res1 := 4191 / 2 ^ 62, mu := 10155 / 2 ^ 53,
    dmax := 11735 / 2 ^ 55, kap := 9411 / 2 ^ 12, dp := 8197 / 2 ^ 65,
    A := 65 / 16, B := 1841 / 8, C := 941 / 16 }

theorem chainS1024E1_check : chainS1024E1.check springsS 35 = true := by decide +kernel

/-- One rounded step. -/
theorem chainS1024E1_step {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 1024) {env env' : ℕ → ℝ} {t : List Check}
    (run : RExec (chainProg n sexticD 35) env env' t) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 2 * (1 + 1 / 2 ^ 10)) :
    AllOk t ∧ |sexticChainH n env' - sexticChainH n env| ≤ (65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u := by
  have k := chain_step springsS chainS1024E1_check hn hN run (by rw [hh]; norm_num [chainS1024E1])
    (by rw [springsS_H]; norm_num [chainS1024E1]; linarith)
  rw [springsS_H, springsS_H] at k
  exact ⟨k.1, k.2.1.trans (le_of_eq (by norm_num [ChainNums.cn, chainS1024E1]))⟩

/-- k rounded steps: from every start with H <= 2 there is a run, and this holds for every run. -/
theorem chainS1024E1_steps {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 1024) {k : ℕ}
    (hk : k * ((65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u) ≤ 1 / 2 ^ 10) (env : ℕ → ℝ) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 2) :
    (∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ j, RExec (chainProg n sexticD 35) (z j) (z (j + 1)) (tr j)) ∧
    ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env →
      (∀ j < k, RExec (chainProg n sexticD 35) (z j) (z (j + 1)) (tr j)) →
      (∀ j ≤ k, |sexticChainH n (z j) - sexticChainH n env|
        ≤ j * ((65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u)) ∧ ∀ j < k, AllOk (tr j) := by
  refine ⟨chain_run_exists sexticD_roundable n 35 env, ?_⟩
  rintro z tr rfl run
  have e : chainS1024E1.cn n * u * (chainS1024E1.E : ℝ) = (65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u := by
    norm_num [ChainNums.cn, chainS1024E1]
  have e2 : (chainS1024E1.E : ℝ) = 1 := by norm_num [chainS1024E1]
  have h := chain_steps springsS chainS1024E1_check hn hN (z := z) (tr := tr) (k := k)
    (by rw [← e, e2] at hk; linarith) run (by rw [hh]; norm_num [chainS1024E1]) (by rw [springsS_H, e2]; linarith)
  rw [e] at h
  exact ⟨fun j hj => by have := h.1 j hj; rwa [springsS_H, springsS_H] at this, h.2⟩

/-! #### Refused -/

/-- The same numbers with a third of the iterations. -/
theorem chainS32E1_third : chainS32E1.check springsS 11 = false := by decide +kernel

/-- The same numbers with h = 1/2. -/
theorem chainS32E1_half : ({ chainS32E1 with h := 1 / 2 } : ChainNums ℚ).check springsS 35 = false := by decide +kernel

end PhysVerify.LagrangianToCode.StepBound
