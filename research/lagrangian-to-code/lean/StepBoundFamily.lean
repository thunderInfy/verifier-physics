/-
The residual after J rounded iterates, and the energy change of one rounded step, for the family of StepBoundIterate.lean.

`Cert.checkStep` is a calculation on the numbers of a certificate. `step_sound`: if it and `Cert.checkIter` return `true`,
then for EVERY state in the windows with H <= 2 E (1 + 2^-10) one rounded step changes H by at most c u E, u = 2^-53, and
every check of the step holds. `steps_margin`: N c u E <= 2 E 2^-10 for the N of the certificate.

This is a statement on one step. N steps are in StepBoundRun.lean.

This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

/-- `m := p` -/
def initStep : Prog := [(5, .var 1)]

/-- `q := q + h*m ;  p := 2*m - p` -/
def finalStep : Prog := [(0, yE), (1, .sub (.mul (.lit (2 : ℚ)) (.var 5)) (.var 1))]

/-- The program with `J` iterations. -/
def prog (D : Expr) (J : ℕ) : Prog := initStep ++ (List.replicate J (iter D)).flatten ++ finalStep

/-! ### Two lemmas that QuarticRounding.lean has too. We do not import that file. -/

lemma rexec_append {a b : Prog} : ∀ {env env' : ℕ → ℝ} {t : List Check}, RExec (a ++ b) env env' t →
    ∃ mid ta tb, RExec a env mid ta ∧ RExec b mid env' tb ∧ t = ta ++ tb := by
  induction a with
  | nil => exact fun {env env' t} h => ⟨env, [], t, ⟨rfl, rfl⟩, h, rfl⟩
  | cons s a ih =>
    obtain ⟨x, e⟩ := s
    rintro env env' t ⟨y, t₁, t₂, h₁, h₂, rfl⟩
    obtain ⟨mid, ta, tb, ha, hb, rfl⟩ := ih h₂
    exact ⟨mid, t₁ ++ ta, tb, ⟨y, t₁, ta, h₁, ha, rfl⟩, hb, (List.append_assoc ..).symm⟩

lemma two_mul_mem_F64 {x : ℝ} (hx : x ∈ F64) : 2 * x ∈ F64 := by
  obtain ⟨m, e, hm, he, rfl⟩ := hx
  exact ⟨m, e + 1, hm, by omega, by rw [zpow_add₀ two_ne_zero, zpow_one]; ring⟩

/-! ### The residual after `J` iterates -/

/-- `g` contracts on the ball. -/
theorem famG_sub {a₁ a₂ a₃ A₁ A₂ A₃ h H q p m m' Q R L : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃)
    (k₁ : a₁ ≤ A₁) (k₂ : a₂ ≤ A₂) (k₃ : a₃ ≤ A₃) (hh : 0 ≤ h) (hH : h ≤ H) (hq : |q| ≤ Q)
    (hL : H * H / 2 * famK A₁ A₂ A₃ Q (Q + H * R) (Q + H * R) ≤ L) (hm : |m| ≤ R) (hm' : |m'| ≤ R) :
    |famG a₁ a₂ a₃ h q p m - famG a₁ a₂ a₃ h q p m'| ≤ L * |m - m'| := by
  have hy : ∀ {x}, |x| ≤ R → |q + h * x| ≤ Q + H * R := fun hx =>
    abs_add_le' hq (abs_mul_le (by rwa [abs_of_nonneg hh]) hx)
  have hK := famK_le h₁ h₂ h₃ k₁ k₂ k₃ hq (hy hm) (hy hm')
  have hs := famD_sub a₁ a₂ a₃ q (q + h * m) (q + h * m')
  have e : famG a₁ a₂ a₃ h q p m - famG a₁ a₂ a₃ h q p m'
      = -(h * h / 2 * famK a₁ a₂ a₃ q (q + h * m) (q + h * m') * (m - m')) := by
    unfold famG; linear_combination (-(h / 2)) * hs
  rw [e, abs_neg, abs_mul, abs_mul, abs_of_nonneg (show 0 ≤ h * h / 2 by positivity)]
  have hH0 := hh.trans hH
  refine mul_le_mul_of_nonneg_right (le_trans ?_ hL) (abs_nonneg _)
  gcongr

lemma iter_kept {D : Expr} {env env' : ℕ → ℝ} {t : List Check} (r : RExec (iter D) env env' t) :
    env' 5 ∈ F64 ∧ ∀ i < 5, env' i = env i := by
  refine ⟨?_, fun i hi => r.of_not_mem (by
    simp only [iter, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]; omega)⟩
  obtain ⟨y, t₁, t₂, -, ⟨m, t₃, t₄, hm, ⟨rfl, -⟩, -⟩, -⟩ := r
  obtain ⟨x₁, s₁, x₂, s₂, -, -, hn, -⟩ := hm
  rw [Function.update_self]
  exact hn.1

/-- **`J` rounded iterates**: they stay in the ball, and the residual is at most L^J x + S0. -/
theorem iters_sound {P : Pot} {c : Cert} (hc : c.checkIter P = true) {b₁ b₂ b₃ : Bd}
    (h₁ : evalB c.box P.a₁ = some b₁) (h₂ : evalB c.box P.a₂ = some b₂) (h₃ : evalB c.box P.a₃ = some b₃)
    {env₀ : ℕ → ℝ} (hbox : c.InBox env₀) (h0 : |env₀ 0| ≤ c.Qb) (h1 : |env₀ 1| ≤ c.Pb) {g : ℝ → ℝ}
    (hg : g = famG (P.a₁.eval env₀) (P.a₂.eval env₀) (P.a₃.eval env₀) (env₀ 2) (env₀ 0) (env₀ 1))
    (hL : 0 ≤ (c.L : ℝ)) (hS : (1 + c.L) * c.eta ≤ (c.S0 * (1 - c.L) : ℝ))
    (hlip : ∀ m m' : ℝ, |m| ≤ c.R → |m'| ≤ c.R → |g m - g m'| ≤ c.L * |m - m'|) :
    ∀ (J : ℕ) {env env' : ℕ → ℝ} {t : List Check} {x : ℝ}, (∀ i < 5, env i = env₀ i) → |env 5| ≤ c.R →
      |env 5 - g (env 5)| ≤ x + c.S0 → RExec (List.replicate J (iter P.D)).flatten env env' t →
      |env' 5| ≤ c.R ∧ |env' 5 - g (env' 5)| ≤ c.L ^ J * x + c.S0 ∧ (1 ≤ J ∨ env 5 ∈ F64 → env' 5 ∈ F64) ∧
        (∀ i < 5, env' i = env₀ i) ∧ AllOk t := by
  intro J
  induction J with
  | zero =>
    rintro env env' t x same h5 hr ⟨rfl, rfl⟩
    exact ⟨h5, by simpa using hr, fun h => h.resolve_left (by omega), same, allOk_nil⟩
  | succ J ih =>
    intro env env' t x same h5 hr r
    rw [List.replicate_succ, List.flatten_cons] at r
    obtain ⟨mid, ta, tb, ra, rb, rfl⟩ := rexec_append r
    have s0 := same 0 (by omega); have s1 := same 1 (by omega); have s2 := same 2 (by omega)
    have s3 := same 3 (by omega); have s4 := same 4 (by omega)
    have par : ∀ i ∈ ({2, 3, 4} : Set ℕ), env i = env₀ i := by rintro i (rfl | rfl | rfl) <;> assumption
    obtain ⟨m5, me, oa⟩ := iterate_sound hc h₁ h₂ h₃ (env := env) (by unfold Cert.InBox; rwa [s2, s3, s4])
      (by rwa [s0]) (by rwa [s1]) h5 ra
    rw [coef_eq h₁ par, coef_eq h₂ par, coef_eq h₃ par, s0, s1, s2, ← hg] at me
    obtain ⟨mF, mk⟩ := iter_kept ra
    have hl := hlip (env 5) (mid 5) h5 m5
    have a₁ : |env 5 - mid 5| ≤ x + c.S0 + c.eta := by
      rw [show env 5 - mid 5 = (env 5 - g (env 5)) - (mid 5 - g (env 5)) by ring]
      exact (abs_sub _ _).trans (add_le_add hr me)
    have a₂ : |mid 5 - g (mid 5)| ≤ c.L * x + c.S0 := by
      rw [show mid 5 - g (mid 5) = (mid 5 - g (env 5)) + (g (env 5) - g (mid 5)) by ring]
      have := mul_le_mul_of_nonneg_left a₁ hL
      refine (abs_add_le _ _).trans ?_
      linarith
    obtain ⟨r₁, r₂, r₃, r₄, r₅⟩ := ih (fun i hi => (mk i hi).trans (same i hi)) m5 a₂ rb
    exact ⟨r₁, by rw [pow_succ, mul_assoc]; exact r₂, fun _ => r₃ (Or.inr mF), r₄, allOk_append oa r₅⟩

/-! ### The last two assignments -/

lemma final_sound {c : Cert} {mid env' : ℕ → ℝ} {t : List Check} {b : Bd} (hw : Within c.ball mid mid)
    (hb : evalB c.ball yE = some b) (hF : mid 5 ∈ F64) (h5 : |mid 5| ≤ 1000)
    (hp : |2 * mid 5 - mid 1| ≤ 1000) (r : RExec finalStep mid env' t) :
    |env' 0 - (mid 0 + mid 2 * mid 5)| ≤ val b.err ∧
      |env' 1 - (2 * mid 5 - mid 1)| ≤ (2 : ℝ) ^ (-53 : ℤ) * |2 * mid 5 - mid 1| + (2 : ℝ) ^ (-1075 : ℤ) ∧
      AllOk t ∧ env' 2 = mid 2 ∧ env' 3 = mid 3 ∧ env' 4 = mid 4 := by
  have kept : ∀ i, 1 < i → env' i = mid i := fun i hi => r.of_not_mem (by
    simp only [finalStep, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]; omega)
  obtain ⟨q', t₁, t₂, hq, ⟨p', t₃, t₄, hp', ⟨rfl, rfl⟩, rfl⟩, rfl⟩ := r
  obtain ⟨kq, oq⟩ := evalB_sound hw yE hb hq
  obtain ⟨x, s₁, z, s₂, hx, ⟨rfl, rfl⟩, hn, rfl⟩ := hp'
  obtain ⟨two, s₃, m, s₄, h2, ⟨rfl, rfl⟩, hn', rfl⟩ := hx
  obtain ⟨k2, o2⟩ := evalB_sound (B := fun _ => none) (env := mid) (by intro i b h; cases h) (.lit 2)
    (b := ⟨2 * 2 ^ 80, 2 * 2 ^ 80, 0⟩) (by rfl) h2
  have e2 : two = 2 := by
    have := k2.2.2
    simp only [val, Int.cast_zero, zero_div, Expr.eval] at this
    have := abs_nonpos_iff.mp this
    push_cast at this; linarith
  subst e2
  simp only [Function.update_of_ne (show (5 : ℕ) ≠ 0 by omega), Function.update_of_ne (show (1 : ℕ) ≠ 0 by omega)]
    at hn hn' ⊢
  have ex : x = 2 * mid 5 := hn'.eq_of_mem (two_mul_mem_F64 hF)
  subst ex
  have n1 : NoOverflow (2 * mid 5) := noOverflow_of_le (by rw [abs_mul, abs_two]; linarith)
  have n2 : NoOverflow (2 * mid 5 - mid 1) := noOverflow_of_le (hp.trans (by norm_num))
  refine ⟨?_, ?_, ?_, kept 2 (by omega), kept 3 (by omega), kept 4 (by omega)⟩
  · simpa [yE, Expr.eval] using kq.2.2
  · simpa using hn.abs_sub_le
  · exact allOk_append oq (allOk_append (allOk_op (allOk_op o2 allOk_nil n1) allOk_nil n2) allOk_nil)

/-- How `H` reacts to small changes `d` of `q` and `e` of `p`. -/
theorem famH_perturb {a₁ a₂ a₃ A₁ A₂ A₃ q p q' p' Q Pb dq dp : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃)
    (k₁ : a₁ ≤ A₁) (k₂ : a₂ ≤ A₂) (k₃ : a₃ ≤ A₃) (hq : |q| ≤ Q) (hp : |p| ≤ Pb) (eq : |q' - q| ≤ dq)
    (ep : |p' - p| ≤ dp) :
    |famH a₁ a₂ a₃ q' p' - famH a₁ a₂ a₃ q p| ≤ dq * famD A₁ A₂ A₃ Q (Q + dq) + dp * (Pb + dp / 2) := by
  have hq' : |q'| ≤ Q + dq := by
    have := abs_add_le' hq eq
    rwa [add_sub_cancel] at this
  have e : famH a₁ a₂ a₃ q' p' - famH a₁ a₂ a₃ q p
      = (q' - q) * famD a₁ a₂ a₃ q q' + (p' - p) * (p + (p' - p) / 2) := by
    unfold famH famD famV; ring
  rw [e]
  refine abs_add_le' (abs_mul_le eq (famD_le h₁ h₂ h₃ k₁ k₂ k₃ hq hq')) (abs_mul_le ep (abs_add_le' hp ?_))
  rw [abs_div, abs_two]; linarith

/-! ### The certificate of a step -/

/-- The inequalities of a certificate. `H` is the largest step size, `l` and `A` are bounds of the coefficients, `ey` is
the error of `q + h*m`. -/
abbrev Conds (J : ℕ) (c : Cert) (H l₁ l₂ l₃ A₁ A₂ A₃ ey : ℚ) : Prop :=
  (1 ≤ J ∧ 0 ≤ valQ c.h.1 ∧ 0 ≤ l₁ ∧ 0 ≤ l₂ ∧ 0 ≤ l₃ ∧ 0 ≤ c.Qb ∧ 0 ≤ c.Pb ∧ c.Pb ≤ c.R ∧ c.R ≤ 1000) ∧
  (2 * c.E * (1 + 1 / 1024) + 2 * c.R * c.rho ≤ c.Hb ∧ c.Hb < famV l₁ l₂ l₃ c.Qb ∧ 2 * c.Hb ≤ c.Pb * c.Pb) ∧
  (0 ≤ c.L ∧ c.L < 1 ∧ H * H / 2 * famK A₁ A₂ A₃ c.Qb (c.Qb + H * c.R) (c.Qb + H * c.R) ≤ c.L ∧
    (1 + c.L) * c.eta ≤ c.S0 * (1 - c.L) ∧ 0 ≤ c.S0 ∧
    c.L ^ J * (H / 2 * famD A₁ A₂ A₃ c.Qb (c.Qb + H * c.R)) + c.S0 ≤ c.rho) ∧
  (ey ≤ c.dq ∧ c.Pb / 2 ^ 53 + 1 / 2 ^ 80 ≤ c.dp ∧
    2 * c.R * c.rho + (c.dq * famD A₁ A₂ A₃ c.Qb (c.Qb + c.dq) + c.dp * (c.Pb + c.dp / 2))
      ≤ c.c * (1 / 2 ^ 53) * c.E) ∧
  c.N * (c.c * (1 / 2 ^ 53) * c.E) ≤ 2 * c.E * (1 / 2 ^ 10)

/-- **The calculation for a step** of `J` iterations. -/
def Cert.checkStep (P : Pot) (J : ℕ) (c : Cert) : Bool :=
  match evalB c.box P.a₁, evalB c.box P.a₂, evalB c.box P.a₃, evalB c.ball yE with
  | some b₁, some b₂, some b₃, some y =>
    decide (Conds J c (valQ c.h.2) (valQ b₁.lo) (valQ b₂.lo) (valQ b₃.lo) (valQ b₁.hi) (valQ b₂.hi) (valQ b₃.hi)
      (valQ y.err))
  | _, _, _, _ => false

lemma u_eq : u = 1 / 2 ^ 53 := by unfold u; norm_num [zpow_neg]

/-- The energy of a state, with the coefficients that the program uses. -/
noncomputable def Pot.H (P : Pot) (env : ℕ → ℝ) : ℝ :=
  famH (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 0) (env 1)

/-- **One rounded step.** For every state in the windows with H <= 2 E (1 + 2^-10), H changes by at most c u E and every
check holds. -/
theorem step_sound {P : Pot} {J : ℕ} {c : Cert} (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    {env env' : ℕ → ℝ} {t : List Check} (hbox : c.InBox env) (hH : P.H env ≤ 2 * c.E * (1 + 1 / 2 ^ 10))
    (r : RExec (prog P.D J) env env' t) :
    |P.H env' - P.H env| ≤ c.c * u * c.E ∧ AllOk t ∧ env' 2 = env 2 ∧ env' 3 = env 3 ∧ env' 4 = env 4 := by
  unfold Cert.checkStep at hs
  split at hs
  swap
  · simp at hs
  next b₁ b₂ b₃ y e₁ e₂ e₃ ey =>
  obtain ⟨⟨hJ, hh0, l₁, l₂, l₃, hQ, hP, hPR, hR⟩, ⟨hb, hV, hPb⟩, ⟨hL, hL1, hK, hS, hS0, hrho⟩, ⟨hdq, hdp, hc⟩, -⟩ :=
    of_decide_eq_true hs
  -- the same inequalities in real numbers
  have hh0 : 0 ≤ val c.h.1 := by rw [← cast_valQ]; exact_mod_cast hh0
  have l₁ : 0 ≤ val b₁.lo := by rw [← cast_valQ]; exact_mod_cast l₁
  have l₂ : 0 ≤ val b₂.lo := by rw [← cast_valQ]; exact_mod_cast l₂
  have l₃ : 0 ≤ val b₃.lo := by rw [← cast_valQ]; exact_mod_cast l₃
  have hQ : (0 : ℝ) ≤ c.Qb := by exact_mod_cast hQ
  have hP : (0 : ℝ) ≤ c.Pb := by exact_mod_cast hP
  have hPR : (c.Pb : ℝ) ≤ c.R := by exact_mod_cast hPR
  have hR : (c.R : ℝ) ≤ 1000 := by exact_mod_cast hR
  have hb := (Rat.cast_le (K := ℝ)).mpr hb
  have hV := (Rat.cast_lt (K := ℝ)).mpr hV
  have hPb : 2 * c.Hb ≤ (c.Pb * c.Pb : ℝ) := by exact_mod_cast hPb
  have hL : (0 : ℝ) ≤ c.L := by exact_mod_cast hL
  have hK := (Rat.cast_le (K := ℝ)).mpr hK
  have hS : (1 + c.L) * c.eta ≤ (c.S0 * (1 - c.L) : ℝ) := by exact_mod_cast hS
  have hS0 : (0 : ℝ) ≤ c.S0 := by exact_mod_cast hS0
  have hrho := (Rat.cast_le (K := ℝ)).mpr hrho
  have hdq : val y.err ≤ c.dq := by rw [← cast_valQ]; exact_mod_cast hdq
  have hdp := (Rat.cast_le (K := ℝ)).mpr hdp
  have hc := (Rat.cast_le (K := ℝ)).mpr hc
  rw [cast_famV, cast_valQ, cast_valQ, cast_valQ] at hV
  push_cast [cast_famK, cast_famD, cast_valQ] at hb hK hrho hdp hc
  -- sizes at the start
  have R₁ := evalB_range (env := env) (fun i b h => ⟨(hbox.within i b h).1, (hbox.within i b h).2.1⟩) _ e₁
  have R₂ := evalB_range (env := env) (fun i b h => ⟨(hbox.within i b h).1, (hbox.within i b h).2.1⟩) _ e₂
  have R₃ := evalB_range (env := env) (fun i b h => ⟨(hbox.within i b h).1, (hbox.within i b h).2.1⟩) _ e₃
  have n₁ := l₁.trans R₁.1; have n₂ := l₂.trans R₂.1; have n₃ := l₃.trans R₃.1
  have hh : 0 ≤ env 2 := hh0.trans hbox.1.1
  have hhH : env 2 ≤ val c.h.2 := hbox.1.2
  have hD0 : 0 ≤ val c.h.2 / 2 * famD (val b₁.hi) (val b₂.hi) (val b₃.hi) c.Qb (c.Qb + val c.h.2 * c.R) := by
    have := n₁.trans R₁.2; have := n₂.trans R₂.2; have := n₃.trans R₃.2
    have := hh.trans hhH; have := hP.trans hPR
    unfold famD; positivity
  have hrho0 : (0 : ℝ) ≤ c.rho := le_trans (by positivity) hrho
  have hR0 := hP.trans hPR
  have hRr : 0 ≤ 2 * (c.R : ℝ) * c.rho := by positivity
  unfold Pot.H at hH
  obtain ⟨q0, p0⟩ := famH_sizes l₁ l₂ l₃ R₁.1 R₂.1 R₃.1 hQ hP hV hPb (hH.trans (by linarith))
  -- the program
  unfold prog at r
  obtain ⟨e, tab, tc, rab, rc, rfl⟩ := rexec_append r
  obtain ⟨s, ta, tb, ra, rb, rfl⟩ := rexec_append rab
  have oa : AllOk ta := by
    obtain ⟨_, _, _, ⟨-, rfl⟩, ⟨-, rfl⟩, rfl⟩ := ra
    exact allOk_nil
  have s5 : s 5 = env 1 := by
    obtain ⟨_, _, _, ⟨rfl, -⟩, ⟨rfl, -⟩, -⟩ := ra
    simp
  have same : ∀ i < 5, s i = env i := fun i hi => ra.of_not_mem (by
    simp only [initStep, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]; omega)
  set g := famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) with hg
  have hstart : |s 5 - g (s 5)|
      ≤ val c.h.2 / 2 * famD (val b₁.hi) (val b₂.hi) (val b₃.hi) c.Qb (c.Qb + val c.h.2 * c.R) + c.S0 := by
    rw [s5, hg, show env 1 - famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (env 1)
      = env 2 / 2 * famD (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 0) (env 0 + env 2 * env 1) by
        unfold famG; ring]
    have a : |env 2| ≤ val c.h.2 := by rwa [abs_of_nonneg hh]
    have b : |env 2 / 2| ≤ val c.h.2 / 2 := by rw [abs_div, abs_two]; linarith
    exact (abs_mul_le b (famD_le n₁ n₂ n₃ R₁.2 R₂.2 R₃.2 q0 (abs_add_le' q0
      (abs_mul_le a (p0.trans hPR))))).trans (by linarith)
  obtain ⟨m5, mr, mF, mk, ob⟩ := iters_sound hi e₁ e₂ e₃ hbox q0 p0 hg hL hS
    (fun m m' hm hm' => famG_sub n₁ n₂ n₃ R₁.2 R₂.2 R₃.2 hh hhH q0 hK hm hm') J same
    (by rw [s5]; exact p0.trans hPR) hstart rb
  have mr := mr.trans hrho
  have k0 := mk 0 (by omega); have k1 := mk 1 (by omega); have k2 := mk 2 (by omega)
  have k3 := mk 3 (by omega); have k4 := mk 4 (by omega)
  -- the exact end of the step from the computed m
  have he := famH_step (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (e 5)
  have hm2 : |2 * e 5 * (e 5 - g (e 5))| ≤ 2 * c.R * c.rho :=
    abs_mul_le (abs_mul_le (le_of_eq abs_two) m5) mr
  rw [← hg] at he
  rw [← he] at hm2
  obtain ⟨q1, p1⟩ := famH_sizes l₁ l₂ l₃ R₁.1 R₂.1 R₃.1 hQ hP hV hPb
    (show famH _ _ _ (env 0 + env 2 * e 5) (2 * e 5 - env 1) ≤ c.Hb by linarith [(abs_le.mp hm2).2])
  -- the last two roundings
  obtain ⟨dq', dp', oc, j2, j3, j4⟩ := final_sound (c := c) (mid := e)
    (Cert.InBox.ball (by unfold Cert.InBox; rwa [k2, k3, k4]) (by rwa [k0]) (by rwa [k1]) m5) ey (mF (Or.inl hJ))
    (m5.trans hR) (by rw [k1]; linarith) rc
  rw [k0, k2] at dq'
  rw [k1] at dp'
  have small : (2 : ℝ) ^ (-1075 : ℤ) ≤ 1 / 2 ^ 80 := by
    calc (2 : ℝ) ^ (-1075 : ℤ) ≤ 2 ^ (-80 : ℤ) := zpow_le_zpow_right₀ (by norm_num) (by norm_num)
      _ = 1 / 2 ^ 80 := by norm_num [zpow_neg]
  have dp' : |env' 1 - (2 * e 5 - env 1)| ≤ c.dp := by
    have a : (2 : ℝ) ^ (-53 : ℤ) * |2 * e 5 - env 1| ≤ 2 ^ (-53 : ℤ) * c.Pb := by gcongr
    have b : (2 : ℝ) ^ (-53 : ℤ) * c.Pb = c.Pb / 2 ^ 53 := by rw [show (2 : ℝ) ^ (-53 : ℤ) = u from rfl, u_eq]; ring
    exact dp'.trans ((add_le_add (a.trans b.le) small).trans hdp)
  have hp := famH_perturb n₁ n₂ n₃ R₁.2 R₂.2 R₃.2 q1 p1 (dq'.trans hdq) dp'
  have par : ∀ i ∈ ({2, 3, 4} : Set ℕ), env' i = env i := by
    rintro i (rfl | rfl | rfl)
    exacts [j2.trans k2, j3.trans k3, j4.trans k4]
  refine ⟨?_, allOk_append (allOk_append oa ob) oc, par 2 (by simp), par 3 (by simp), par 4 (by simp)⟩
  unfold Pot.H
  rw [coef_eq e₁ par, coef_eq e₂ par, coef_eq e₃ par, u_eq]
  refine le_trans (le_trans (le_of_eq ?_) (abs_add_le' hp hm2)) (by linarith)
  congr 1; ring

/-- `iterate_sound` for a certificate that passes both calculations. -/
theorem iterate_of_step {P : Pot} {J : ℕ} {c : Cert} (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    {env env' : ℕ → ℝ} {t : List Check} (hbox : c.InBox env) (h0 : |env 0| ≤ c.Qb) (h1 : |env 1| ≤ c.Pb)
    (h5 : |env 5| ≤ c.R) (r : RExec (iter P.D) env env' t) :
    |env' 5| ≤ c.R ∧
      |env' 5 - famG (P.a₁.eval env) (P.a₂.eval env) (P.a₃.eval env) (env 2) (env 0) (env 1) (env 5)| ≤ c.eta ∧
      AllOk t := by
  unfold Cert.checkStep at hs
  split at hs
  · next e₁ e₂ e₃ _ => exact iterate_sound hi e₁ e₂ e₃ hbox h0 h1 h5 r
  · simp at hs

/-- **The margin.** `N` changes of `c u E` stay below the gap between 2 E and the limit 2 E (1 + 2^-10). -/
theorem steps_margin {P : Pot} {J : ℕ} {c : Cert} (hs : c.checkStep P J = true) :
    c.N * (c.c * u * c.E) ≤ (2 * c.E * (1 / 2 ^ 10) : ℝ) := by
  unfold Cert.checkStep at hs
  split at hs
  · have h := (Rat.cast_le (K := ℝ)).mpr (of_decide_eq_true hs).2.2.2.2
    rw [u_eq]
    push_cast at h
    exact h
  · simp at hs

end PhysVerify.LagrangianToCode.StepBound
