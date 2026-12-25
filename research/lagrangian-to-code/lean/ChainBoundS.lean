/-
The chain with V = r^2/2 + r^4/4 + r^6/8, h = 1/8, H <= 1 (E = 1/2): the certificates for N = 32 and N = 1024, the bounds
that follow, and certificates that the checker refuses.
Written by ChainBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

def springsS : Springs where
  D := sexticD
  a₁ := 1 / 2
  a₂ := 1 / 4
  a₃ := 1 / 8
  reads := sexticD_reads
  hD := by intro r s; simp only [sexticD, sqE, Expr.eval, famD, springEnv]; push_cast; ring

/-- The length of bond b of n particles between two walls: q_b - q_(b-1), where the walls are at 0. -/
noncomputable def bondLength (n : ℕ) (q : ℕ → ℝ) (b : ℕ) : ℝ :=
  (if b < n then q b else 0) - (if 0 < b then q (b - 1) else 0)

/-- The energy, written out: q_i is variable i, p_i is variable n + i. -/
noncomputable def sexticChainH (n : ℕ) (env : ℕ → ℝ) : ℝ :=
  ∑ i ∈ Finset.range n, env (n + i) ^ 2 / 2 + ∑ b ∈ Finset.range (n + 1),
    (bondLength n env b ^ 2 / 2 + bondLength n env b ^ 4 / 4 + bondLength n env b ^ 6 / 8)

theorem springsS_H (n : ℕ) (env : ℕ → ℝ) : springsS.H n env = sexticChainH n env := by
  unfold Springs.H chainH sexticChainH
  rw [← Fin.sum_univ_eq_sum_range (fun i => env (n + i) ^ 2 / 2), ← Fin.sum_univ_eq_sum_range
    (fun b => bondLength n env b ^ 2 / 2 + bondLength n env b ^ 4 / 4 + bondLength n env b ^ 6 / 8)]
  refine congrArg₂ _ rfl (Finset.sum_congr rfl fun b _ => ?_)
  rw [chainB_mulVec]
  change famV _ _ _ (bondLength n env b) = _
  simp only [famV, springsS]; push_cast; ring

/-! #### At most 32 particles, J = 20 -/

def chainS32 : ChainNums ℚ :=
  { N := 32, cells := 64, h := 1 / 8, E := 1 / 2, Hb := 1074791425 / 2 ^ 30,
    Qb := 8545 / 2 ^ 13, Pb := 370909 / 2 ^ 18, rho := 370909 / 2 ^ 18, rootN := 94119 / 2 ^ 14,
    R := 743 / 512, Sb := 424902302993826269241077 / 2 ^ 78, lam := 11 / 8, W := 9211 / 2 ^ 19,
    slope := 31 / 4, W2 := 2263 / 2 ^ 11, K := 10207 / 2 ^ 11, L := 319 / 2 ^ 11,
    ys := 8197 / 2 ^ 66, yc := 11889 / 2 ^ 68, s0 := 8731 / 2 ^ 65, s1 := 4099 / 2 ^ 64,
    res0 := 15741 / 2 ^ 63, res1 := 437 / 2 ^ 61, mu := 9257 / 2 ^ 59,
    dmax := 8987 / 2 ^ 60, kap := 6095 / 2 ^ 12, dp := 11591 / 2 ^ 66,
    A := 65 / 16, B := 745 / 8, C := 425 / 16 }

theorem chainS32_check : chainS32.check springsS 20 = true := by decide +kernel

/-- One rounded step. -/
theorem chainS32_step {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 32) {env env' : ℕ → ℝ} {t : List Check}
    (run : RExec (chainProg n sexticD 20) env env' t) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 1 + 1 / 2 ^ 10) :
    AllOk t ∧ |sexticChainH n env' - sexticChainH n env| ≤ (65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u := by
  have k := chain_step springsS chainS32_check hn hN run (by rw [hh]; norm_num [chainS32])
    (by rw [springsS_H]; norm_num [chainS32]; linarith)
  rw [springsS_H, springsS_H] at k
  exact ⟨k.1, k.2.1.trans (le_of_eq (by norm_num [ChainNums.cn, chainS32]; ring))⟩

/-- k rounded steps: from every start with H <= 1 there is a run, and this holds for every run. -/
theorem chainS32_steps {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 32) {k : ℕ}
    (hk : k * ((65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u) ≤ 1 / 2 ^ 11) (env : ℕ → ℝ) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 1) :
    (∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ j, RExec (chainProg n sexticD 20) (z j) (z (j + 1)) (tr j)) ∧
    ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env →
      (∀ j < k, RExec (chainProg n sexticD 20) (z j) (z (j + 1)) (tr j)) →
      (∀ j ≤ k, |sexticChainH n (z j) - sexticChainH n env|
        ≤ j * ((65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u)) ∧ ∀ j < k, AllOk (tr j) := by
  refine ⟨chain_run_exists sexticD_roundable n 20 env, ?_⟩
  rintro z tr rfl run
  have e : chainS32.cn n * u * (chainS32.E : ℝ) = (65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u := by
    norm_num [ChainNums.cn, chainS32]; ring
  have e2 : (chainS32.E : ℝ) = 1 / 2 := by norm_num [chainS32]
  have h := chain_steps springsS chainS32_check hn hN (z := z) (tr := tr) (k := k)
    (by rw [← e, e2] at hk; linarith) run (by rw [hh]; norm_num [chainS32]) (by rw [springsS_H, e2]; linarith)
  rw [e] at h
  exact ⟨fun j hj => by have := h.1 j hj; rwa [springsS_H, springsS_H] at this, h.2⟩

/-! #### At most 1024 particles, J = 20 -/

def chainS1024 : ChainNums ℚ :=
  { N := 1024, cells := 64, h := 1 / 8, E := 1 / 2, Hb := 1074791425 / 2 ^ 30,
    Qb := 8545 / 2 ^ 13, Pb := 370909 / 2 ^ 18, rho := 370909 / 2 ^ 18, rootN := 2049 / 64,
    R := 743 / 512, Sb := 1659774621069640756067 / 2 ^ 70, lam := 11 / 8, W := 9211 / 2 ^ 19,
    slope := 31 / 4, W2 := 2263 / 2 ^ 11, K := 10207 / 2 ^ 11, L := 319 / 2 ^ 11,
    ys := 8197 / 2 ^ 66, yc := 11889 / 2 ^ 68, s0 := 8731 / 2 ^ 65, s1 := 4099 / 2 ^ 64,
    res0 := 15741 / 2 ^ 63, res1 := 437 / 2 ^ 61, mu := 1121 / 2 ^ 52,
    dmax := 4149 / 2 ^ 54, kap := 6095 / 2 ^ 12, dp := 11591 / 2 ^ 66,
    A := 65 / 16, B := 745 / 8, C := 425 / 16 }

theorem chainS1024_check : chainS1024.check springsS 20 = true := by decide +kernel

/-- One rounded step. -/
theorem chainS1024_step {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 1024) {env env' : ℕ → ℝ} {t : List Check}
    (run : RExec (chainProg n sexticD 20) env env' t) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 1 + 1 / 2 ^ 10) :
    AllOk t ∧ |sexticChainH n env' - sexticChainH n env| ≤ (65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u := by
  have k := chain_step springsS chainS1024_check hn hN run (by rw [hh]; norm_num [chainS1024])
    (by rw [springsS_H]; norm_num [chainS1024]; linarith)
  rw [springsS_H, springsS_H] at k
  exact ⟨k.1, k.2.1.trans (le_of_eq (by norm_num [ChainNums.cn, chainS1024]; ring))⟩

/-- k rounded steps: from every start with H <= 1 there is a run, and this holds for every run. -/
theorem chainS1024_steps {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 1024) {k : ℕ}
    (hk : k * ((65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u) ≤ 1 / 2 ^ 11) (env : ℕ → ℝ) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ 1) :
    (∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ j, RExec (chainProg n sexticD 20) (z j) (z (j + 1)) (tr j)) ∧
    ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env →
      (∀ j < k, RExec (chainProg n sexticD 20) (z j) (z (j + 1)) (tr j)) →
      (∀ j ≤ k, |sexticChainH n (z j) - sexticChainH n env|
        ≤ j * ((65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u)) ∧ ∀ j < k, AllOk (tr j) := by
  refine ⟨chain_run_exists sexticD_roundable n 20 env, ?_⟩
  rintro z tr rfl run
  have e : chainS1024.cn n * u * (chainS1024.E : ℝ) = (65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u := by
    norm_num [ChainNums.cn, chainS1024]; ring
  have e2 : (chainS1024.E : ℝ) = 1 / 2 := by norm_num [chainS1024]
  have h := chain_steps springsS chainS1024_check hn hN (z := z) (tr := tr) (k := k)
    (by rw [← e, e2] at hk; linarith) run (by rw [hh]; norm_num [chainS1024]) (by rw [springsS_H, e2]; linarith)
  rw [e] at h
  exact ⟨fun j hj => by have := h.1 j hj; rwa [springsS_H, springsS_H] at this, h.2⟩

/-! #### Refused -/

/-- The same numbers with a third of the iterations. -/
theorem chainS32_third : chainS32.check springsS 6 = false := by decide +kernel

/-- The same numbers with h = 1/2. -/
theorem chainS32_half : ({ chainS32 with h := 1 / 2 } : ChainNums ℚ).check springsS 20 = false := by decide +kernel

/-- The arithmetic of `half_refused`: with h = 1/2 and H >= 1 in the windows, 2 h^2 K < 1 is impossible. -/
lemma half_window {Q P R S K L W e nu Z : ℝ} {cells : ℕ} (Q0 : 0 ≤ Q) (P0 : 0 ≤ P) (e0 : 0 ≤ e) (w1 : 1 ≤ W)
    (w2 : W < famV (1 / 2) (1 / 4) (1 / 8) Q) (w3 : 2 * W ≤ P ^ 2) (w4 : P ≤ R) (s : Q + 2 * (1 / 2 * R) + e ≤ S)
    (n0 : 0 ≤ nu) (hc : 1 ≤ cells)
    (cell : ∀ k < cells, famK (1 / 2) (1 / 4) (1 / 8) (node Q cells ((k : ℝ) + 1)) (node Q cells ((k : ℝ) + 1) + (S - Q))
      (node Q cells ((k : ℝ) + 1) + (S - Q)) ≤ nu * famV (1 / 2) (1 / 4) (1 / 8) (node Q cells (k : ℝ)) + Z)
    (fit : nu * W + 2 * Z ≤ 2 * K) (l : 2 * (1 / 2) ^ 2 * K ≤ L) : 1 ≤ L := by
  unfold famV at w2
  have P1 : 1 ≤ P := by nlinarith
  have Q1 : 1 ≤ Q := by
    by_contra q
    have q1 : Q * Q ≤ 1 := by nlinarith
    have q0 : 0 ≤ Q * Q := by positivity
    have q2 : Q * Q * (Q * Q) ≤ 1 := by nlinarith
    have q3 : Q * Q * (Q * Q) * (Q * Q) ≤ 1 := by nlinarith [mul_nonneg q0 q0]
    linarith
  have T1 : 1 ≤ S - Q := by linarith
  have at0 := slope_shared (r := 0) (s := 0) (s' := 0) (by norm_num) (by norm_num) (by norm_num) n0 hc cell
    (by simpa using Q0) (by simp; linarith) (by simp; linarith)
  have at1 := slope_shared (r := 1) (s := 2) (s' := 2) (by norm_num) (by norm_num) (by norm_num) n0 hc cell
    (by simpa using Q1) (by norm_num; linarith) (by norm_num; linarith)
  have Z0 : 0 ≤ Z := by
    refine (abs_nonneg _).trans (at0.trans (le_of_eq ?_))
    norm_num [famV]
  have big : 4 ≤ |famK (1 / 2 : ℝ) (1 / 4) (1 / 8) 1 2 2| := by norm_num [famK, abs_of_nonneg]
  have v1 : famV (1 / 2 : ℝ) (1 / 4) (1 / 8) 1 ≤ W := by norm_num [famV]; linarith
  have := mul_le_mul_of_nonneg_left v1 n0
  linarith

/-- With h = 1/2 and E at least 1/2 no numbers and no J help: the windows make 2 h^2 K at least 1. -/
theorem half_refused (c : ChainNums ℚ) (J : ℕ) (hh : c.h = 1 / 2) (hE : 1 / 2 ≤ c.E) : c.check springsS J = false := by
  by_contra hc
  obtain ⟨d, b, -, -, C⟩ := check_unfold (Bool.eq_true_of_not_eq_false hc)
  obtain ⟨⟨-, ⟨-, -, Q0, P0, -, N0⟩, ⟨-, -, s0, s1⟩, ⟨-, -, L1⟩, r0, r1⟩, ⟨w1, w2, w3, -, -, w4⟩, ⟨-, -, -, -, sb, -⟩,
    ⟨-, -, -, ⟨n0, hc1, cell, fit⟩, l, -, -, mu⟩, -⟩ := C
  have h2 : c.real.h = 1 / 2 := by change (c.h : ℝ) = _; rw [hh]; norm_num
  have E2 : 1 / 2 ≤ c.real.E := by
    have : ((1 / 2 : ℚ) : ℝ) ≤ c.E := by exact_mod_cast hE
    change _ ≤ (c.E : ℝ); norm_num at this ⊢; exact this
  have e1 : (springsS.a₁ : ℝ) = 1 / 2 := by norm_num [springsS]
  have e2 : (springsS.a₂ : ℝ) = 1 / 4 := by norm_num [springsS]
  have e3 : (springsS.a₃ : ℝ) = 1 / 8 := by norm_num [springsS]
  rw [e1, e2, e3] at w2 cell
  rw [h2] at sb l
  have m0 := (mul_nonneg N0 (add_nonneg r0 (mul_nonneg r1 N0))).trans mu
  have m1 := mul_nonneg (add_nonneg P0 m0) m0
  exact absurd (half_window Q0 P0 (add_nonneg s0 (mul_nonneg s1 N0)) (by linarith) w2 w3 w4 sb n0 hc1 cell fit l) (not_le.2 L1)

end PhysVerify.LagrangianToCode.StepBound
