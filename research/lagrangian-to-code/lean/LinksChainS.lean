/-
Links 3 to 6 for the chain with V = r^2/2 + r^4/4 + r^6/8, h = 1/8, from the certificates of ChainBoundS.lean
(H <= 1, 20 rounds) and ChainBoundS1.lean (H <= 2, 35 rounds): for 1 <= n <= 32 and for 1 <= n <= 1024.
This file has no `import` lines: check_links_chain.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound.Links

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

lemma sexticD_physOK (env : ℕ → ℝ) : sexticD.physOK env := by simp [sexticD, sqE, Expr.physOK]

/-- H <= 1: one statement for both certificates. -/
def SexticLinks (n : ℕ) : Prop := ∀ L Ld H : (ℕ → ℝ) → (ℕ → ℝ) → ℝ,
  IsLagrangian n L (1 / 2) (1 / 4) (1 / 8) → Link3 L Ld (1 / 8) → IsHamiltonian n L H →
  Link4 n (chainProg n sexticD 20) Ld H (defect n (1 / 2) (1 / 4) (1 / 8) (1 / 8)) (1 / 8) (1 + 1 / 2 ^ 10) (1 / 2 ^ 54) ∧
  (∀ M : ℕ, M * (3 / 2 ^ 54 * √n) ≤ 1 / 2 ^ 10 →
    Link5 n (chainProg n sexticD 20) H (1 / 8) (1 / 2) (1 + 1 / 2 ^ 10) (3 / 2 ^ 54 * √n) M) ∧
  ∀ M : ℕ, M * ((65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u) ≤ 1 / 2 ^ 11 →
    Link6 n (chainProg n sexticD 20) H (1 / 8) (1 / 2) ((65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u) M

lemma sexticLinks_of {c : ChainNums ℚ} (hc : c.check springsS 20 = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    (hN' : n ≤ 1024) (hh : c.h = 1 / 8) (hE : c.E = 1 / 2) (hPb : c.Pb ≤ 23 / 16) (hA : c.A = 65 / 16) (hB : c.B = 745 / 8)
    (hC : c.C = 425 / 16) (hr : resid springsS c 20 ≤ 1 / 2 ^ 54) : SexticLinks n := by
  intro L Ld H hL h3 hH
  have s1 : √(n : ℝ) ≤ 1024 := by
    refine (Real.sqrt_le_left (by norm_num)).mpr ?_
    have : (n : ℝ) ≤ 1024 := by exact_mod_cast hN'
    linarith
  have s0 := Real.sqrt_nonneg (n : ℝ)
  have r0 := (facts hc).r0
  have pb : (c.Pb : ℝ) ≤ 23 / 16 := by
    have k := (Rat.cast_le (K := ℝ)).mpr hPb
    push_cast at k; exact k
  have k := links_of_check (S := springsS) sexticD_physOK sexticD_roundable hc hn hN
    (a1 := 1 / 2) (a2 := 1 / 4) (a3 := 1 / 8) (h := 1 / 8) (E := 1 / 2) (r := 1 / 2 ^ 54) (d := 3 / 2 ^ 54 * √n)
    (e := (65 / 32 + 745 / 16 * √n + 425 / 32 * (√n * √(n + 1))) * u)
    (by norm_num [springsS]) (by norm_num [springsS]) (by norm_num [springsS]) (by norm_num) (by rw [hh]; norm_num)
    (by rw [hE]; norm_num) (by norm_num) hr ?_ (by simp only [ChainNums.cn, hA, hB, hC]; push_cast; ring) hL h3 hH
  · norm_num at k ⊢
    exact k
  · have t : √(n : ℝ) * resid springsS c 20 ≤ √n * (1 / 2 ^ 54) := mul_le_mul_of_nonneg_left hr s0
    have t0 := mul_nonneg s0 r0
    have a : (c.Pb : ℝ) + √n * resid springsS c 20 ≤ 3 / 2 := by linarith
    unfold drift
    calc _ ≤ 2 * (3 / 2 * (√(n : ℝ) * (1 / 2 ^ 54))) :=
        mul_le_mul_of_nonneg_left (mul_le_mul a t t0 (by norm_num)) (by norm_num)
      _ = _ := by ring

/-- **At most 32 particles, H <= 1.** -/
theorem sexticLinks32 {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 32) : SexticLinks n :=
  sexticLinks_of chainS32_check hn hN (by omega) rfl rfl (by norm_num [chainS32]) rfl rfl rfl
    (by norm_num [resid, famD, chainS32, springsS])

/-- **At most 1024 particles, H <= 1.** -/
theorem sexticLinks1024 {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 1024) : SexticLinks n :=
  sexticLinks_of chainS1024_check hn hN hN rfl rfl (by norm_num [chainS1024]) rfl rfl rfl
    (by norm_num [resid, famD, chainS1024, springsS])

/-- H <= 2: one statement for both certificates. -/
def SexticLinks2 (n : ℕ) : Prop := ∀ L Ld H : (ℕ → ℝ) → (ℕ → ℝ) → ℝ,
  IsLagrangian n L (1 / 2) (1 / 4) (1 / 8) → Link3 L Ld (1 / 8) → IsHamiltonian n L H →
  Link4 n (chainProg n sexticD 35) Ld H (defect n (1 / 2) (1 / 4) (1 / 8) (1 / 8)) (1 / 8) (2 * (1 + 1 / 2 ^ 10)) (1 / 2 ^ 52) ∧
  (∀ M : ℕ, M * (5 / 2 ^ 52 * √n) ≤ 1 / 2 ^ 9 →
    Link5 n (chainProg n sexticD 35) H (1 / 8) 1 (2 * (1 + 1 / 2 ^ 10)) (5 / 2 ^ 52 * √n) M) ∧
  ∀ M : ℕ, M * ((65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u) ≤ 1 / 2 ^ 10 →
    Link6 n (chainProg n sexticD 35) H (1 / 8) 1 ((65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u) M

lemma sexticLinks2_of {c : ChainNums ℚ} (hc : c.check springsS 35 = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    (hN' : n ≤ 1024) (hh : c.h = 1 / 8) (hE : c.E = 1) (hPb : c.Pb ≤ 33 / 16) (hA : c.A = 65 / 16) (hB : c.B = 1841 / 8)
    (hC : c.C = 941 / 16) (hr : resid springsS c 35 ≤ 1 / 2 ^ 52) : SexticLinks2 n := by
  intro L Ld H hL h3 hH
  have s1 : √(n : ℝ) ≤ 1024 := by
    refine (Real.sqrt_le_left (by norm_num)).mpr ?_
    have : (n : ℝ) ≤ 1024 := by exact_mod_cast hN'
    linarith
  have s0 := Real.sqrt_nonneg (n : ℝ)
  have r0 := (facts hc).r0
  have pb : (c.Pb : ℝ) ≤ 33 / 16 := by
    have k := (Rat.cast_le (K := ℝ)).mpr hPb
    push_cast at k; exact k
  have k := links_of_check (S := springsS) sexticD_physOK sexticD_roundable hc hn hN
    (a1 := 1 / 2) (a2 := 1 / 4) (a3 := 1 / 8) (h := 1 / 8) (E := 1) (r := 1 / 2 ^ 52) (d := 5 / 2 ^ 52 * √n)
    (e := (65 / 16 + 1841 / 8 * √n + 941 / 16 * (√n * √(n + 1))) * u)
    (by norm_num [springsS]) (by norm_num [springsS]) (by norm_num [springsS]) (by norm_num) (by rw [hh]; norm_num)
    (by rw [hE]; norm_num) (by norm_num) hr ?_ (by simp only [ChainNums.cn, hA, hB, hC]; push_cast; ring) hL h3 hH
  · norm_num at k ⊢
    exact k
  · have t : √(n : ℝ) * resid springsS c 35 ≤ √n * (1 / 2 ^ 52) := mul_le_mul_of_nonneg_left hr s0
    have t0 := mul_nonneg s0 r0
    have a : (c.Pb : ℝ) + √n * resid springsS c 35 ≤ 5 / 2 := by linarith
    unfold drift
    calc _ ≤ 2 * (5 / 2 * (√(n : ℝ) * (1 / 2 ^ 52))) :=
        mul_le_mul_of_nonneg_left (mul_le_mul a t t0 (by norm_num)) (by norm_num)
      _ = _ := by ring

/-- **At most 32 particles, H <= 2.** -/
theorem sexticLinks32E1 {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 32) : SexticLinks2 n :=
  sexticLinks2_of chainS32E1_check hn hN (by omega) rfl rfl (by norm_num [chainS32E1]) rfl rfl rfl
    (by norm_num [resid, famD, chainS32E1, springsS])

/-- **At most 1024 particles, H <= 2.** -/
theorem sexticLinks1024E1 {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ 1024) : SexticLinks2 n :=
  sexticLinks2_of chainS1024E1_check hn hN hN rfl rfl (by norm_num [chainS1024E1]) rfl rfl rfl
    (by norm_num [resid, famD, chainS1024E1, springsS])

/-- One round fewer is refused with the same numbers. -/
theorem chainS32_one_round_fewer : chainS32.check springsS 19 = false := by decide +kernel

theorem chainS32E1_one_round_fewer : chainS32E1.check springsS 34 = false := by decide +kernel

end PhysVerify.LagrangianToCode.StepBound.Links
