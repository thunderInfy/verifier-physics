/-!
# Links 3 to 6 for the quartic oscillator (one coordinate, the parameters `lam` and `w`)

This text is trusted for its definitions (`Link3`, `Link4`, `Link5`, `Link6`, `IsEnergy`, `IsHamiltonian`, `StepRange`:
what the statements say, together with `quarticD` of `QuarticStep.lean`). Its theorems are checked by Lean.
`physverify/pipeline_quartic.py` puts it below `QuarticStep.lean` and `QuarticRounding.lean` in the Lean file it writes.

Layouts: `L` reads `q` 0, `q_dot` 1, `q_ddot` 2, `lam` 3, `w` 4. `Ld` and the defect read `q0` 0, `q1` 1, `q2` 2, `h` 3,
`lam` 4, `w` 5. A program reads `q` 0, `p` 1, `h` 2, `lam` 3, `w` 4; its temporaries come after.
-/

namespace PhysVerify.LagrangianToCode.Quartic

open PhysVerify PhysVerify.Expr

/-- The point `(q, v)` of the continuous Lagrangian. -/
def lagEnv (q v lam w : ℝ) : ℕ → ℝ := fun j => [q, v, 0, lam, w].getD j 0

/-- The point `(q0, q1)` of the discrete Lagrangian, with step `h`. -/
def ldEnv (q0 q1 h lam w : ℝ) : ℕ → ℝ := fun j => [q0, q1, 0, h, lam, w].getD j 0

/-- Where links 4 and 5 hold: `0 < h ≤ 1/8`, `0 ≤ lam ≤ 4`, `0 ≤ w ≤ 2`. The bound on the energy is separate. -/
def StepRange (env : ℕ → ℝ) : Prop :=
  0 < env 2 ∧ env 2 ≤ 1 / 8 ∧ 0 ≤ env 3 ∧ env 3 ≤ 4 ∧ 0 ≤ env 4 ∧ env 4 ≤ 2

/-- Link 3: `Ld(q0, q1) = h L((q0 + q1)/2, (q1 - q0)/h)`. -/
def Link3 (L Ld : Expr) : Prop :=
  ∀ q0 q1 h lam w : ℝ, 0 < h →
    Ld.eval (ldEnv q0 q1 h lam w) = h * L.eval (lagEnv ((q0 + q1) / 2) ((q1 - q0) / h) lam w)

/-- Link 4: from every start in the range with energy `J ≤ 2.02` the program takes no junk value, and its result
`(q', p')` satisfies, with `m = (q' - q)/h`, `rho = m - p + (h/2) D(q, q')` and the given defect,
`p = -D1 Ld(q, q') + defect - rho`, `p' = D2 Ld(q, q') - defect + rho` and `|rho| ≤ 2^-55 sqrt(2 J)`.
`D1` and `D2` are Mathlib's `deriv`, and `Ld` is differentiable there. Without the last bound the two equations would
say almost nothing: the step `(q, p) -> (q, -p)` satisfies them with `rho = -p + (h/2) D(q, q)`. -/
def Link4 (P : Prog) (Ld J defect : Expr) : Prop :=
  ∀ env : ℕ → ℝ, StepRange env → J.eval env ≤ 2.02 → ExecOK P env ∧ ∀ q' p' rho : ℝ,
    exec P env 0 = q' → exec P env 1 = p' →
    rho = (q' - env 0) / env 2 - env 1 + env 2 / 2 * quarticD (env 3) (env 4) (env 0) q' →
    DifferentiableAt ℝ (fun x => Ld.eval (ldEnv x q' (env 2) (env 3) (env 4))) (env 0) ∧
    DifferentiableAt ℝ (fun x => Ld.eval (ldEnv (env 0) x (env 2) (env 3) (env 4))) q' ∧
    env 1 = -deriv (fun x => Ld.eval (ldEnv x q' (env 2) (env 3) (env 4))) (env 0)
      + defect.eval (ldEnv (env 0) q' (env 2) (env 3) (env 4)) - rho ∧
    p' = deriv (fun x => Ld.eval (ldEnv (env 0) x (env 2) (env 3) (env 4))) q'
      - defect.eval (ldEnv (env 0) q' (env 2) (env 3) (env 4)) + rho ∧
    |rho| ≤ (2 : ℝ) ^ (-55 : ℤ) * √(2 * J.eval env)

/-- `defect` is `h^3 lam s m^2/8` with `s = (q0 + q1)/2` and `m = (q1 - q0)/h`. -/
def IsDefect (defect : Expr) : Prop :=
  ∀ q0 q1 h lam w : ℝ, 0 < h →
    defect.eval (ldEnv q0 q1 h lam w) = h ^ 3 * lam * ((q0 + q1) / 2) * ((q1 - q0) / h) ^ 2 / 8

/-- Link 5, in exact arithmetic: in the range no step takes a junk value, and along every orbit of the program that
starts there with `J ≤ 2`, for `N ≤ 2^45`, `J` has changed by at most `N 2^-52` times its first value. No hypothesis is
made about the later points. -/
def Link5 (P : Prog) (J : Expr) : Prop :=
  (∀ env : ℕ → ℝ, StepRange env → J.eval env ≤ 2.02 → KernelOK P J env) ∧
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = exec P (z k)) → StepRange (z 0) → J.eval (z 0) ≤ 2 →
    ∀ N : ℕ, N ≤ 2 ^ 45 → |J.eval (z N) - J.eval (z 0)| ≤ N * (2 : ℝ) ^ (-52 : ℤ) * J.eval (z 0)

/-- Link 6: `P` with every operation rounded to a nearest binary64 number (`RExec`). For a start with `h` in `[0, 1/8]`,
`lam` in `[0, 4]`, `w` in `[1/4, 2]` and `J` in `[2^-10, 2]`, and `N ≤ 2^37`, every rounded run of `N` steps changes `J`,
evaluated exactly at the computed states, by at most `N 2^-47` times its first value, and every condition the run lists
holds (no overflow, no zero divisor: `Check.Ok`). The start may be any real numbers, so binary64 numbers are included. And
from every start there is an endless rounded run. This is about the energy only, not about the position along the orbit. -/
def Link6 (P : Prog) (J : Expr) : Prop :=
  (∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ),
    z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 8) → z 0 3 ∈ Set.Icc (0 : ℝ) 4 → z 0 4 ∈ Set.Icc (1 / 4 : ℝ) 2 →
    J.eval (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 2 →
    (∀ k < N, RExec P (z k) (z (k + 1)) (tr k)) → N ≤ 2 ^ 37 →
    |J.eval (z N) - J.eval (z 0)| ≤ N * (2 : ℝ) ^ (-47 : ℤ) * J.eval (z 0) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok) ∧
  ∀ env : ℕ → ℝ, ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
    ∀ k, RExec P (z k) (z (k + 1)) (tr k)

/-- `H(q, v)` is the energy of `L`: `H = v dL/dv - L`, with Mathlib's `deriv`. -/
def IsEnergy (L H : Expr) : Prop :=
  ∀ q v lam w : ℝ, DifferentiableAt ℝ (fun x => L.eval (lagEnv q x lam w)) v ∧
    H.eval (lagEnv q v lam w)
      = v * deriv (fun x => L.eval (lagEnv q x lam w)) v - L.eval (lagEnv q v lam w)

/-- `J(q, p)`, read in a program's layout, is the energy of `L` at the momentum `p = dL/dv`. -/
def IsHamiltonian (L J : Expr) : Prop :=
  ∀ (env : ℕ → ℝ) (v : ℝ), DifferentiableAt ℝ (fun x => L.eval (lagEnv (env 0) x (env 3) (env 4))) v ∧
    (env 1 = deriv (fun x => L.eval (lagEnv (env 0) x (env 3) (env 4))) v →
      J.eval env = v * env 1 - L.eval (lagEnv (env 0) v (env 3) (env 4)))

/-! ### From symbolic derivatives to `deriv` -/

lemma lagEnv_update1 (q v lam w x : ℝ) : lagEnv q x lam w = Function.update (lagEnv q v lam w) 1 x := by
  funext j
  match j with
  | 0 => simp [lagEnv]
  | 1 => simp [lagEnv]
  | j + 2 => simp [lagEnv]

lemma hasDerivAt_v (L : Expr) (q v lam w : ℝ) (hok : L.diffOK (lagEnv q v lam w)) :
    HasDerivAt (fun x => L.eval (lagEnv q x lam w)) ((L.deriv 1).eval (lagEnv q v lam w)) v := by
  have H := Expr.hasDerivAt_deriv 1 L (lagEnv q v lam w) hok
  simp only [← lagEnv_update1] at H
  simpa [lagEnv] using H

theorem isEnergy_of_symbolic {L H : Expr} (hd : ∀ q v lam w : ℝ, L.diffOK (lagEnv q v lam w))
    (h : ∀ q v lam w : ℝ, H.eval (lagEnv q v lam w)
      = v * (L.deriv 1).eval (lagEnv q v lam w) - L.eval (lagEnv q v lam w)) : IsEnergy L H := by
  intro q v lam w
  have hv := hasDerivAt_v L q v lam w (hd q v lam w)
  exact ⟨hv.differentiableAt, by rw [hv.deriv]; exact h q v lam w⟩

theorem isHamiltonian_of_symbolic {L J : Expr} (hd : ∀ q v lam w : ℝ, L.diffOK (lagEnv q v lam w))
    (h : ∀ (env : ℕ → ℝ) (v : ℝ), env 1 = (L.deriv 1).eval (lagEnv (env 0) v (env 3) (env 4)) →
      J.eval env = v * env 1 - L.eval (lagEnv (env 0) v (env 3) (env 4))) : IsHamiltonian L J := by
  intro env v
  have hv := hasDerivAt_v L (env 0) v (env 3) (env 4) (hd _ _ _ _)
  exact ⟨hv.differentiableAt, by rw [hv.deriv]; exact h env v⟩

lemma ldEnv_update0 (q0 q1 h lam w x : ℝ) :
    ldEnv x q1 h lam w = Function.update (ldEnv q0 q1 h lam w) 0 x := by
  funext j
  match j with
  | 0 => simp [ldEnv]
  | j + 1 => simp [ldEnv]

lemma ldEnv_update1 (q0 q1 h lam w x : ℝ) :
    ldEnv q0 x h lam w = Function.update (ldEnv q0 q1 h lam w) 1 x := by
  funext j
  match j with
  | 0 => simp [ldEnv]
  | 1 => simp [ldEnv]
  | j + 2 => simp [ldEnv]

lemma hasDerivAt_D1 (Ld : Expr) (q0 q1 h lam w : ℝ) (hok : Ld.diffOK (ldEnv q0 q1 h lam w)) :
    HasDerivAt (fun x => Ld.eval (ldEnv x q1 h lam w)) ((Ld.deriv 0).eval (ldEnv q0 q1 h lam w)) q0 := by
  have H := Expr.hasDerivAt_deriv 0 Ld (ldEnv q0 q1 h lam w) hok
  simp only [← ldEnv_update0] at H
  simpa [ldEnv] using H

lemma hasDerivAt_D2 (Ld : Expr) (q0 q1 h lam w : ℝ) (hok : Ld.diffOK (ldEnv q0 q1 h lam w)) :
    HasDerivAt (fun x => Ld.eval (ldEnv q0 x h lam w)) ((Ld.deriv 1).eval (ldEnv q0 q1 h lam w)) q1 := by
  have H := Expr.hasDerivAt_deriv 1 Ld (ldEnv q0 q1 h lam w) hok
  simp only [← ldEnv_update1] at H
  simpa [ldEnv] using H

/-! ### Link 4 -/

/-- Link 4 for the 18-step program, from what the derived `Ld`, `J` and defect say about each other. -/
theorem link4_quarticProg {Ld J defect : Expr}
    (hJ : ∀ env, J.eval env = quarticH (env 3) (env 4) (env 0) (env 1))
    (hd : ∀ q q' h lam w : ℝ, 0 < h → Ld.diffOK (ldEnv q q' h lam w))
    (h1 : ∀ q q' h lam w : ℝ, 0 < h → (Ld.deriv 0).eval (ldEnv q q' h lam w)
      = defect.eval (ldEnv q q' h lam w) - (q' - q) / h - h / 2 * quarticD lam w q q')
    (h2 : ∀ q q' h lam w : ℝ, 0 < h → (Ld.deriv 1).eval (ldEnv q q' h lam w)
      = defect.eval (ldEnv q q' h lam w) + (q' - q) / h - h / 2 * quarticD lam w q q') :
    Link4 (quarticProg 18) Ld J defect := by
  intro env hr hE
  obtain ⟨hh, hh', hl, hl', hw, hw'⟩ := hr
  refine ⟨execOK_quarticProg 18 env, fun q' p' rho hq hp hrho => ?_⟩
  obtain ⟨eq, ep, -, -, -⟩ := exec_quarticProg 18 env
  rw [eq] at hq
  rw [ep] at hp
  rw [hJ] at hE ⊢
  have hb := (quarticRho_18_le hh.le hh' hl hl' hw hw' hE).2
  set m := quarticM 18 (env 2) (env 3) (env 4) (env 0) (env 1)
  have hm : (q' - env 0) / env 2 = m := by rw [← hq]; field_simp; ring
  have hrho' : rho = quarticRho (env 2) (env 3) (env 4) (env 0) (env 1) m := by
    rw [hrho, hm, ← hq]; unfold quarticRho quarticG; ring
  have d1 := hasDerivAt_D1 Ld _ _ _ _ _ (hd (env 0) q' _ (env 3) (env 4) hh)
  have d2 := hasDerivAt_D2 Ld _ _ _ _ _ (hd (env 0) q' _ (env 3) (env 4) hh)
  refine ⟨d1.differentiableAt, d2.differentiableAt, ?_, ?_, ?_⟩
  · rw [d1.deriv, h1 _ _ _ _ _ hh, hrho]; ring
  · rw [d2.deriv, h2 _ _ _ _ _ hh, hrho, ← hp, hm]; ring
  · rw [hrho', show (2 : ℝ) ^ (-55 : ℤ) = (1 / 2) ^ 55 by norm_num]; exact hb

/-- Link 4 fails as soon as one step of the program, from a point of the range, leaves too large a residual. -/
theorem not_link4_of_residual {P : Prog} {Ld J defect : Expr} (env : ℕ → ℝ) (hr : StepRange env)
    (hE : J.eval env ≤ 2.02) (h0 : 0 ≤ J.eval env)
    (hne : (1 / 2) ^ 110 * (2 * J.eval env) < ((exec P env 0 - env 0) / env 2 - env 1
      + env 2 / 2 * quarticD (env 3) (env 4) (env 0) (exec P env 0)) ^ 2) : ¬ Link4 P Ld J defect := by
  intro H
  have hb := ((H env hr hE).2 _ _ _ rfl rfl rfl).2.2.2.2
  have h2 := pow_le_pow_left₀ (abs_nonneg _) hb 2
  rw [sq_abs, mul_pow, Real.sq_sqrt (by linarith),
    show ((2 : ℝ) ^ (-55 : ℤ)) ^ 2 = (1 / 2) ^ 110 by norm_num] at h2
  linarith

/-- The start `q = 0, p = 1` with `h = 1/8`, `lam = 1`, `w = 1`. -/
noncomputable def defectPoint : ℕ → ℝ := fun j => [0, 1, 1 / 8, 1, 1].getD j 0

/-- Two different defects cannot both be right for the 18-step program: link 4 with no defect term fails, because the
true defect is positive at `defectPoint`. -/
theorem not_link4_without_defect {Ld J defect : Expr} (hD : IsDefect defect)
    (hJ : ∀ env, J.eval env = quarticH (env 3) (env 4) (env 0) (env 1))
    (H : Link4 (quarticProg 18) Ld J defect) : ¬ Link4 (quarticProg 18) Ld J (.lit 0) := by
  intro H0
  have e0 : defectPoint 0 = 0 := rfl
  have e1 : defectPoint 1 = 1 := rfl
  have e2 : defectPoint 2 = 1 / 8 := rfl
  have e3 : defectPoint 3 = 1 := rfl
  have e4 : defectPoint 4 = 1 := rfl
  have hr : StepRange defectPoint := by
    unfold StepRange; rw [e2, e3, e4]; norm_num
  have hH : quarticH 1 1 0 1 = 1 / 2 := by norm_num [quarticH]
  have hE : J.eval defectPoint ≤ 2.02 := by rw [hJ, e0, e1, e3, e4, hH]; norm_num
  have a := ((H _ hr hE).2 _ _ _ rfl rfl rfl).2.2.1
  have b := ((H0 _ hr hE).2 _ _ _ rfl rfl rfl).2.2.1
  have hz : defect.eval (ldEnv (defectPoint 0) (exec (quarticProg 18) defectPoint 0) (defectPoint 2)
      (defectPoint 3) (defectPoint 4)) = 0 := by
    have l0 : ∀ e, (Expr.lit 0).eval e = 0 := fun e => by simp [Expr.eval]
    rw [l0] at b; linarith
  rw [hD _ _ _ _ _ (by rw [e2]; norm_num), (exec_quarticProg 18 _).1, e0, e1, e2, e3, e4] at hz
  obtain ⟨hb, hrho⟩ := quarticRho_18_le (h := 1 / 8) (lam := 1) (w := 1) (q := 0) (p := 1) (by norm_num)
    le_rfl (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by rw [hH]; norm_num)
  have hf := quartic_force_le (h := 1 / 8) (lam := 1) (w := 1) (q := 0) (p := 1) (by norm_num)
    le_rfl (by norm_num) (by norm_num) (by norm_num) (by norm_num) (Real.sqrt_nonneg _)
    (Real.sq_sqrt (by rw [hH]; norm_num)) (by rw [hH]; norm_num) hb
  have hs : √(2 * quarticH 1 1 0 1) = 1 := by rw [hH]; norm_num
  rw [hs] at hrho hf
  generalize quarticM 18 (1 / 8) 1 1 0 1 = m at hz hrho hf
  have hm : 0 < m := by
    have h3 := (abs_le.1 hrho).1
    have h4 := (abs_le.1 hf).2
    unfold quarticRho quarticG at h3
    norm_num at h3 h4
    linarith
  have : 0 < (1 / 8 : ℝ) ^ 3 * 1 * ((0 + (0 + 1 / 8 * m)) / 2) * ((0 + 1 / 8 * m - 0) / (1 / 8)) ^ 2 / 8 := by
    have h5 : (0 + 1 / 8 * m - 0) / (1 / 8) = m := by ring
    rw [h5]; positivity
  linarith

/-! ### Link 5 -/

/-- Link 5 for the 18-step program. One step moves the energy by at most `0.75 * 2^-52` of itself, and the induction
keeps it below 2.02. -/
theorem link5_quarticProg {J : Expr} (hok : ∀ env, J.physOK env)
    (hJ : ∀ env, J.eval env = quarticH (env 3) (env 4) (env 0) (env 1)) : Link5 (quarticProg 18) J := by
  refine ⟨fun env _ _ => ⟨execOK_quarticProg 18 env, hok _, hok _⟩, fun z hz hr h2 N hN => ?_⟩
  have hpar : ∀ k, z k 2 = z 0 2 ∧ z k 3 = z 0 3 ∧ z k 4 = z 0 4 := by
    intro k
    induction k with
    | zero => exact ⟨rfl, rfl, rfl⟩
    | succ k ih =>
      obtain ⟨-, -, a, b, c⟩ := exec_quarticProg 18 (z k)
      rw [hz k, a, b, c]; exact ih
  have h0 : 0 ≤ J.eval (z 0) := by
    obtain ⟨-, -, hl, -, -, -⟩ := hr
    rw [hJ]; unfold quarticH; positivity
  induction N with
  | zero => simp
  | succ N ih =>
    have ih := ih (by omega)
    have hN' : (N : ℝ) ≤ 2 ^ 45 := by exact_mod_cast (show N ≤ 2 ^ 45 by omega)
    have e52 : (2 : ℝ) ^ (-52 : ℤ) = (1 / 2) ^ 52 := by norm_num
    rw [e52] at ih ⊢
    have hs : (N : ℝ) * (1 / 2) ^ 52 ≤ 1 / 128 := by
      calc (N : ℝ) * (1 / 2) ^ 52 ≤ 2 ^ 45 * (1 / 2) ^ 52 := by gcongr
        _ = 1 / 128 := by norm_num
    have hup : J.eval (z N) ≤ (1 + 1 / 128) * J.eval (z 0) := by
      have := (abs_le.1 ih).2
      nlinarith [mul_le_mul_of_nonneg_right hs h0]
    have hE : J.eval (z N) ≤ 2.02 := by linarith
    obtain ⟨p2, p3, p4⟩ := hpar N
    obtain ⟨hh, hh', hl, hl', hw, hw'⟩ := hr
    rw [← p2] at hh hh'
    rw [← p3] at hl hl'
    rw [← p4] at hw hw'
    have hstep : |J.eval (z (N + 1)) - J.eval (z N)| ≤ 3 / 4 * (1 / 2) ^ 52 * J.eval (z N) := by
      obtain ⟨a0, a1, -, a3, a4⟩ := exec_quarticProg 18 (z N)
      rw [hJ, hJ, hz N, a0, a1, a3, a4]
      exact quarticH_18_drift hh.le hh' hl hl' hw hw' (by rw [← hJ]; exact hE)
    calc |J.eval (z (N + 1)) - J.eval (z 0)|
        ≤ |J.eval (z (N + 1)) - J.eval (z N)| + |J.eval (z N) - J.eval (z 0)| := abs_sub_le _ _ _
      _ ≤ 3 / 4 * (1 / 2) ^ 52 * ((1 + 1 / 128) * J.eval (z 0)) + N * (1 / 2) ^ 52 * J.eval (z 0) :=
          add_le_add (hstep.trans (by gcongr)) ih
      _ ≤ ((N + 1 : ℕ) : ℝ) * (1 / 2) ^ 52 * J.eval (z 0) := by push_cast; nlinarith

/-- Link 5 fails as soon as one step, from a point of the range, changes `J` by more than `2^-52` of itself. -/
theorem not_link5_of_step {P : Prog} {J : Expr} (env : ℕ → ℝ) (hr : StepRange env) (hE : J.eval env ≤ 2)
    (hne : (1 / 2) ^ 52 * J.eval env < |J.eval (exec P env) - J.eval env|) : ¬ Link5 P J := fun H => by
  have := H.2 (fun k => (exec P)^[k] env) (fun k => Function.iterate_succ_apply' (exec P) k env) hr hE 1
    (by norm_num)
  rw [show (2 : ℝ) ^ (-52 : ℤ) = (1 / 2) ^ 52 by norm_num] at this
  simp only [Nat.cast_one, one_mul] at this
  exact absurd hne (not_lt.2 this)

end PhysVerify.LagrangianToCode.Quartic

open PhysVerify.LagrangianToCode.Quartic
