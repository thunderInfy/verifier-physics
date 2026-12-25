/-
The energy of the rounded chain, for every number of particles n up to the N of a certificate.

`chain_step`: one rounded step of `chainProg n D J` from a state with H <= 2 E (1 + 2^-10) changes H by at most c(n) u E,
u = 2^-53, and every check of the step holds. `chain_steps`: k steps from H <= 2 E change it by at most k c(n) u E, as long
as k c(n) u <= 2^-10. `chain_steps_exist`: there is a rounded run from every start, so the statement is not empty.

c(n) = A + B sqrt(n) + C sqrt(n) sqrt(n + 1). A, B and C are in the certificate and the checker compares them with its own
terms. The checker evaluates one bond and one particle; its work does not depend on n.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

lemma double_mem {x : ℝ} (hx : x ∈ F64) : 2 * x ∈ F64 := by
  obtain ⟨m, e, hm, he, rfl⟩ := hx
  exact ⟨m, e + 1, hm, by omega, by rw [zpow_add₀ two_ne_zero, zpow_one]; ring⟩

/-- `p' = 2 m - p` rounded: the product is exact, so there is one error. -/
lemma end_sound {p m y R : ℝ} {t : List Check} (hF : m ∈ F64) (hm : |m| ≤ R) (hp : |p| ≤ R) (hR : 3 * R ≤ 10 ^ 9)
    (r : REval (endEnv p m) endE y t) : |y - (2 * m - p)| ≤ 1 / 2 ^ 53 * |2 * m - p| + 1 / 2 ^ 200 ∧ AllOk t := by
  obtain ⟨x, s₁, z, s₂, hx, ⟨e₁, rfl⟩, hn, rfl⟩ := r
  obtain ⟨two, s₃, w, s₄, h2, ⟨e₂, rfl⟩, hn', rfl⟩ := hx
  obtain ⟨k2, o2⟩ := evalB_sound (B := fun _ => none) (env := endEnv p m) (by intro i b h; cases h) (.lit 2)
    (b := ⟨2 * 2 ^ 80, 2 * 2 ^ 80, 0⟩) (by rfl) h2
  have e2 : two = 2 := by
    have := k2.2.2
    simp only [val, Int.cast_zero, zero_div, Expr.eval] at this
    have := abs_nonpos_iff.mp this
    push_cast at this; linarith
  have e₁' : z = p := e₁
  have e₂' : w = m := e₂
  rw [e2, e₂'] at hn' ⊢
  have ex : x = 2 * m := hn'.eq_of_mem (double_mem hF)
  rw [ex, e₁'] at hn ⊢
  have b1 : |2 * m| ≤ 10 ^ 9 := by
    rw [abs_mul, abs_two]; linarith [abs_nonneg m]
  have b2 : |2 * m - p| ≤ 10 ^ 9 := by
    refine (abs_sub _ _).trans ?_
    rw [abs_mul, abs_two]; linarith
  exact ⟨nearest_err hn, allOk_op (allOk_op o2 allOk_nil (noOverflow_of_le b1)) allOk_nil (noOverflow_of_le b2)⟩

/-- What `check` has calculated when it returns `true`. -/
lemma check_unfold {S : Springs} {J : ℕ} {c : ChainNums ℚ} (hc : c.check S J = true) :
    ∃ d b, evalB c.bond S.D = some d ∧ evalB (c.particle d) midE = some b ∧
      c.real.Conds (S.a₁ : ℝ) S.a₂ S.a₃ J (val b.err) := by
  unfold ChainNums.check at hc
  split at hc
  · cases hc
  · rename_i d hd
    split at hc
    · cases hc
    · rename_i b hb
      have := ChainNums.conds_cast (of_decide_eq_true hc)
      rw [cast_valQ] at this
      exact ⟨d, b, hd, hb, this⟩

/-- The windows of the certificate hold at the start of the step. -/
lemma start_of_energy {S : Springs} {c : ChainNums ℚ} {em : ℝ} {J : ℕ} (hc : c.real.Conds S.a₁ S.a₂ S.a₃ J em) {n : ℕ}
    (hn : 1 ≤ n) (hN : n ≤ c.N) {h : ℝ} (hh : |h| ≤ c.h) {q p : ℕ → ℝ}
    (hH : chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (fun i => q i) (fun i => p i) ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    Start S c n √((n : ℝ) + 1) h q p := by
  obtain ⟨hs, hw, hS, hI, -⟩ := hc
  have W := @windows c.real S.a₁ S.a₂ S.a₃ hs hw n (fun i => q i) (fun i => p i)
  obtain ⟨⟨a1, a2, a3⟩, ⟨-, -, -, Pb0, rho0, N0⟩, ⟨ys0, -, -, -⟩, -, r00, r10⟩ := hs
  obtain ⟨w1, -, -, -, w5, -⟩ := hw
  obtain ⟨-, -, -, -, -, -, -, hmu⟩ := hI
  obtain ⟨k1, -⟩ := hS
  have mu0 : 0 ≤ c.real.mu := le_trans (by positivity) hmu
  have big : 0 ≤ (c.real.Pb + c.real.mu) * c.real.mu := by positivity
  have e : c.real.E = (c.E : ℝ) := rfl
  have hHb : chainH (S.a₁ : ℝ) S.a₂ S.a₃ (chainB n) (fun i => q i) (fun i => p i) ≤ c.Hb := by
    change _ ≤ c.real.Hb
    rw [← e] at hH; linarith
  obtain ⟨wp, wr, wb⟩ := W hHb
  have M0 : 0 ≤ √((n : ℝ) + 1) := Real.sqrt_nonneg _
  have M2 : √((n : ℝ) + 1) ^ 2 = n + 1 := Real.sq_sqrt (by positivity)
  have nN : (n : ℝ) + 1 ≤ c.real.rootN ^ 2 := by
    have a : (n : ℝ) ≤ c.N := by exact_mod_cast hN
    have b : (c.real.N : ℝ) = c.N := rfl
    rw [← b] at a; linarith
  refine ⟨hn, M0, Real.sqrt_le_iff.2 ⟨N0, nN⟩, hh, fun i hi => ?_,
    fun i hi => (abs_le_nn (fun i : Fin n => p i) ⟨i, hi⟩).trans wp, fun b hb => ?_, fun i hi => ?_⟩
  · have k := chainH_particle a1.le a2 a3 (fun i : Fin n => q i) (fun i : Fin n => p i) ⟨i, hi⟩
    rw [chainB_str, chainB_str] at k
    exact k.trans hHb
  · have := wb ⟨b, by omega⟩
    rwa [chainB_str] at this
  · have k := chainB_position q ⟨i, hi⟩
    rw [← nn_sq] at k
    have r2 : nn (chainB n *ᵥ fun i : Fin n => q i) ^ 2 ≤ c.real.rho ^ 2 := pow_le_pow_left₀ (nn_nonneg _) wr 2
    have k' : q i ^ 2 ≤ ((n : ℝ) + 1) / 2 * c.real.rho ^ 2 := k.trans (by gcongr)
    constructor
    · refine (abs_le_of_sq_le_sq' ?_ (mul_nonneg ys0 M0)).2
      have : ((n : ℝ) + 1) * (c.real.rho ^ 2 / 2 / 2 ^ 106) ≤ ((n : ℝ) + 1) * c.real.ys ^ 2 := by gcongr
      rw [mul_pow, mul_pow, sq_abs, M2]
      have two : ((1 : ℝ) / 2 ^ 53) ^ 2 = 1 / 2 ^ 106 := by norm_num
      rw [two]
      linarith
    · refine (abs_le_of_sq_le_sq' ?_ (mul_nonneg rho0 N0)).2
      have : ((n : ℝ) + 1) * c.real.rho ^ 2 ≤ c.real.rootN ^ 2 * c.real.rho ^ 2 := by gcongr
      have r0 : 0 ≤ ((n : ℝ) + 1) * c.real.rho ^ 2 := by positivity
      rw [sq_abs, mul_pow]
      linarith

/-- **One rounded step of the chain, for every n <= N.** -/
theorem chain_step (S : Springs) {J : ℕ} {c : ChainNums ℚ} (hc : c.check S J = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    {env env' : ℕ → ℝ} {t : List Check} (run : RExec (chainProg n S.D J) env env' t) (hh : |env (2 * n)| ≤ c.h)
    (hH : S.H n env ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    AllOk t ∧ |S.H n env' - S.H n env| ≤ c.cn n * u * c.E ∧ env' (2 * n) = env (2 * n) := by
  obtain ⟨d, b, hd, hb, C⟩ := check_unfold hc
  obtain ⟨r, m, v, tr, tq, tp, st, k, ok⟩ := chain_split hn S.reads run
  have s := start_of_energy C hn hN hh (q := fun i => env i) (p := fun i => env (n + i)) hH
  have C' := C
  obtain ⟨hs, ⟨-, -, -, -, -, hPR⟩, hS, hI, -⟩ := C'
  obtain ⟨i1, i2, i3⟩ := iterates_sound hd hb hs hS hPR hI s st.stretch st.start st.round
  have R3 : 3 * (c.R : ℝ) ≤ 10 ^ 9 := by
    obtain ⟨-, -, -, -, -, -, -, k⟩ := hS
    exact k
  have q1 := fun i hi => s.place hS hi (i1 i hi).1 (st.q' i hi)
  have p1 := fun i hi => end_sound (i1 i hi).2.1 (i1 i hi).1 ((s.p i hi).trans hPR) R3 (st.p' i hi)
  refine ⟨ok.2 ⟨i3, i2, fun i hi => (q1 i hi).2, fun i hi => (p1 i hi).2⟩, ?_, k⟩
  have uu : u = 1 / 2 ^ 53 := by unfold u; norm_num [zpow_neg]
  rw [uu]
  refine energy_sound C hN (h := env (2 * n)) (m := fun i : Fin n => m J i) hH (fun i => ?_) (fun i => ?_) fun i => ?_
  · rw [chainG_Gs S n (env (2 * n)) (fun i => env i) (fun i => env (n + i)) (m J) i]
    exact (i1 i i.2).2.2
  · exact (q1 i i.2).1
  · have := (p1 i i.2).1
    simpa only [Pi.sub_apply, Pi.smul_apply, nsmul_eq_mul, smul_eq_mul, Nat.cast_ofNat] using this

/-- **k steps.** From H <= 2 E, as long as k c(n) u <= 2^-10. -/
theorem chain_steps (S : Springs) {J : ℕ} {c : ChainNums ℚ} (hc : c.check S J = true) {n : ℕ} (hn : 1 ≤ n) (hN : n ≤ c.N)
    {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {k : ℕ} (hk : k * (c.cn n * u) ≤ 1 / 2 ^ 10)
    (run : ∀ j < k, RExec (chainProg n S.D J) (z j) (z (j + 1)) (tr j)) (hh : |z 0 (2 * n)| ≤ c.h)
    (hH : S.H n (z 0) ≤ 2 * c.E) :
    (∀ j ≤ k, |S.H n (z j) - S.H n (z 0)| ≤ j * (c.cn n * u * c.E)) ∧ ∀ j < k, AllOk (tr j) := by
  obtain ⟨d, b, hd, hb, C⟩ := check_unfold hc
  have hE : (0 : ℝ) ≤ c.E := by
    obtain ⟨⟨-, ⟨-, E0, -⟩, -⟩, -⟩ := C
    exact E0
  have key : ∀ j ≤ k, |S.H n (z j) - S.H n (z 0)| ≤ j * (c.cn n * u * c.E) ∧
      S.H n (z j) ≤ 2 * c.E * (1 + 1 / 2 ^ 10) ∧ z j (2 * n) = z 0 (2 * n) := by
    intro j
    induction j with
    | zero => exact fun _ => ⟨by simp, by linarith, rfl⟩
    | succ j ih =>
      intro hj
      obtain ⟨a, b, e⟩ := ih (by omega)
      obtain ⟨-, s, e'⟩ := chain_step S hc hn hN (run j (by omega)) (by rwa [e]) b
      have pos := (abs_nonneg _).trans s
      have a' : |S.H n (z (j + 1)) - S.H n (z 0)| ≤ (j + 1 : ℕ) * (c.cn n * u * c.E) := by
        refine (abs_sub_le _ (S.H n (z j)) _).trans ((add_le_add s a).trans (le_of_eq ?_))
        push_cast; ring
      have le1 : ((j + 1 : ℕ) : ℝ) * (c.cn n * u * c.E) ≤ k * (c.cn n * u * c.E) :=
        mul_le_mul_of_nonneg_right (by exact_mod_cast hj) pos
      have le2 := mul_le_mul_of_nonneg_right hk hE
      exact ⟨a', by linarith [(abs_le.mp a').2], e'.trans e⟩
  exact ⟨fun j hj => (key j hj).1, fun j hj =>
    (chain_step S hc hn hN (run j hj) (by rw [(key j hj.le).2.2]; exact hh) (key j hj.le).2.1).1⟩

/-- **The same for runs that exist**: from every start with H <= 2 E there is a rounded run that keeps the bound and
passes every check. That every such run does is `chain_steps`. -/
theorem chain_steps_exist (S : Springs) (hR : S.D.Roundable) {J : ℕ} {c : ChainNums ℚ} (hc : c.check S J = true) {n : ℕ}
    (hn : 1 ≤ n) (hN : n ≤ c.N) {k : ℕ} (hk : k * (c.cn n * u) ≤ 1 / 2 ^ 10) (env : ℕ → ℝ) (hh : |env (2 * n)| ≤ c.h)
    (hH : S.H n env ≤ 2 * c.E) :
    ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ (∀ j, RExec (chainProg n S.D J) (z j) (z (j + 1)) (tr j)) ∧
      (∀ j ≤ k, |S.H n (z j) - S.H n env| ≤ j * (c.cn n * u * c.E)) ∧ ∀ j < k, AllOk (tr j) := by
  obtain ⟨z, tr, rfl, run⟩ := chain_run_exists hR n J env
  exact ⟨z, tr, rfl, run, chain_steps S hc hn hN hk (fun j _ => run j) hh hH⟩

end PhysVerify.LagrangianToCode.StepBound
