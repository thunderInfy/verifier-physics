/-
Links 3 to 6 for the energy-keeping step of L = v^2/2 - a1 q^2 - a2 q^4 - a3 q^6, with a1, a2, a3 >= 0.

The Lagrangian, the discrete Lagrangian and the defect are symbolic in a1, a2, a3. The program has numbers in their
place. Links 4 to 6 are about one program, and a1, a2, a3, h, E are arguments of their statements: the statements read
the symbolic expressions at the same numbers. `program_link4`, `program_link5` and `program_link6` prove them for every
program of the family from the certificate of `StepBoundFamily.lean`. Nothing here is about one potential.

What a reader has to trust is in the section "Definitions".
-/

namespace PhysVerify.LagrangianToCode.Family

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding PhysVerify.LagrangianToCode.StepBound

/-! ### Definitions -/

/-- The variables of `L`: position 0 is q, 1 is v = dq/dt, 3, 4, 5 are a1, a2, a3. -/
def lagEnv (q v a1 a2 a3 : ℝ) : ℕ → ℝ := fun j => [q, v, 0, a1, a2, a3].getD j 0

/-- The variables of `Ld`: 0 is the old position q0, 1 the next position q1, 3, 4, 5 are a1, a2, a3, and 6 is h. -/
def ldEnv (q0 q1 h a1 a2 a3 : ℝ) : ℕ → ℝ := fun j => [q0, q1, 0, a1, a2, a3, h].getD j 0

/-- At the numbers a1, a2, a3 the Lagrangian is `v^2/2 - a1 q^2 - a2 q^4 - a3 q^6`. -/
def IsLagrangian (L : Expr) (a1 a2 a3 : ℝ) : Prop :=
  ∀ q v : ℝ, L.eval (lagEnv q v a1 a2 a3) = v ^ 2 / 2 - a1 * q ^ 2 - a2 * q ^ 4 - a3 * q ^ 6

/-- Link 3: `Ld(q0, q1) = h L((q0 + q1)/2, (q1 - q0)/h)`, for all values of the symbols. -/
def Link3 (L Ld : Expr) : Prop :=
  ∀ q0 q1 h a1 a2 a3 : ℝ, 0 < h →
    Ld.eval (ldEnv q0 q1 h a1 a2 a3) = h * L.eval (lagEnv ((q0 + q1) / 2) ((q1 - q0) / h) a1 a2 a3)

/-- Link 4: from every start with step size `h` and energy `J ≤ B` the program takes no junk value, and its result
`(q', p')` satisfies `p = -D1 Ld(q, q') + defect - rho` and `p' = D2 Ld(q, q') - defect + rho` with one number `rho`,
`|rho| ≤ r`. `D1` and `D2` are Mathlib's `deriv`, and `Ld` is differentiable there. The bound on `rho` rules out a program
that misses these equations with this defect. The defect is part of the statement and has to be read; a wrong D could
hide in it, and link 5 rules that out. -/
def Link4 (P : Prog) (Ld J defect : Expr) (h a1 a2 a3 B r : ℝ) : Prop :=
  ∀ env : ℕ → ℝ, env 2 = h → J.eval env ≤ B → ExecOK P env ∧ ∀ q' p' : ℝ,
    exec P env 0 = q' → exec P env 1 = p' →
    DifferentiableAt ℝ (fun x => Ld.eval (ldEnv x q' h a1 a2 a3)) (env 0) ∧
    DifferentiableAt ℝ (fun x => Ld.eval (ldEnv (env 0) x h a1 a2 a3)) q' ∧
    ∃ rho : ℝ,
      env 1 = -deriv (fun x => Ld.eval (ldEnv x q' h a1 a2 a3)) (env 0)
        + defect.eval (ldEnv (env 0) q' h a1 a2 a3) - rho ∧
      p' = deriv (fun x => Ld.eval (ldEnv (env 0) x h a1 a2 a3)) q'
        - defect.eval (ldEnv (env 0) q' h a1 a2 a3) + rho ∧
      |rho| ≤ r

/-- Link 5, in exact arithmetic: no step from an energy `J ≤ B` takes a junk value, and along every orbit of the program
that starts with step size `h` and `J ≤ 2 E`, `J` has changed after `n ≤ N` steps by at most `n d`. Nothing is assumed
about the later points. The bound `d` is what rules out a program that changes the energy, such as one with a wrong D.
It does not rule out a program that does nothing or only flips the sign of p, since these keep `J`; link 4, about the same
`P`, does. -/
def Link5 (P : Prog) (J : Expr) (h E B d : ℝ) (N : ℕ) : Prop :=
  (∀ env : ℕ → ℝ, env 2 = h → J.eval env ≤ B → KernelOK P J env) ∧
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = exec P (z k)) → z 0 2 = h → J.eval (z 0) ≤ 2 * E →
    ∀ n ≤ N, |J.eval (z n) - J.eval (z 0)| ≤ n * d

/-- Link 6: `P` with every operation rounded to a nearest binary64 number (`RExec`). For a start with step size `h` and
`J ≤ 2 E`, every rounded run of `N` steps, `N ≤ Nmax`, has changed `J` after `n ≤ N` steps by at most `n d`, `J` evaluated
exactly at the computed states, and every condition the run lists holds (no overflow, no zero divisor: `Check.Ok`). The
start may be any real numbers, so binary64 numbers are included. And from every start there is an endless rounded run, so
the first part is not empty. As in link 5, `d` rules out a program that changes the energy, and link 4 one that keeps it
but does not move as it should. This is about the energy only, not about the position along the orbit. -/
def Link6 (P : Prog) (J : Expr) (h E d : ℝ) (Nmax : ℕ) : Prop :=
  (∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ), N ≤ Nmax → z 0 2 = h → J.eval (z 0) ≤ 2 * E →
    (∀ k < N, RExec P (z k) (z (k + 1)) (tr k)) →
    (∀ n ≤ N, |J.eval (z n) - J.eval (z 0)| ≤ n * d) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok) ∧
  ∀ env : ℕ → ℝ, ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ ∀ k, RExec P (z k) (z (k + 1)) (tr k)

/-- `H(q, v)` is the energy of `L`: `H = v dL/dv - L`, with Mathlib's `deriv`, for all values of the symbols. -/
def IsEnergy (L H : Expr) : Prop :=
  ∀ q v a1 a2 a3 : ℝ, DifferentiableAt ℝ (fun x => L.eval (lagEnv q x a1 a2 a3)) v ∧
    H.eval (lagEnv q v a1 a2 a3)
      = v * deriv (fun x => L.eval (lagEnv q x a1 a2 a3)) v - L.eval (lagEnv q v a1 a2 a3)

/-- `J`, read in a program's layout (0 is q, 1 is p), is the energy of `L` at the numbers a1, a2, a3 and at the momentum
`p = dL/dv`. -/
def IsHamiltonian (L J : Expr) (a1 a2 a3 : ℝ) : Prop :=
  ∀ (env : ℕ → ℝ) (v : ℝ), DifferentiableAt ℝ (fun x => L.eval (lagEnv (env 0) x a1 a2 a3)) v ∧
    (env 1 = deriv (fun x => L.eval (lagEnv (env 0) x a1 a2 a3)) v →
      J.eval env = v * env 1 - L.eval (lagEnv (env 0) v a1 a2 a3))

/-! ### From symbolic derivatives to `deriv` -/

lemma lagEnv_update1 (q v a1 a2 a3 x : ℝ) :
    lagEnv q x a1 a2 a3 = Function.update (lagEnv q v a1 a2 a3) 1 x := by
  funext j
  match j with
  | 0 => simp [lagEnv]
  | 1 => simp [lagEnv]
  | j + 2 => simp [lagEnv]

lemma hasDerivAt_v (L : Expr) (q v a1 a2 a3 : ℝ) (hok : L.diffOK (lagEnv q v a1 a2 a3)) :
    HasDerivAt (fun x => L.eval (lagEnv q x a1 a2 a3)) ((L.deriv 1).eval (lagEnv q v a1 a2 a3)) v := by
  have H := Expr.hasDerivAt_deriv 1 L (lagEnv q v a1 a2 a3) hok
  simp only [← lagEnv_update1] at H
  simpa [lagEnv] using H

theorem isEnergy_of_symbolic {L H : Expr} (hd : ∀ q v a1 a2 a3 : ℝ, L.diffOK (lagEnv q v a1 a2 a3))
    (h : ∀ q v a1 a2 a3 : ℝ, H.eval (lagEnv q v a1 a2 a3)
      = v * (L.deriv 1).eval (lagEnv q v a1 a2 a3) - L.eval (lagEnv q v a1 a2 a3)) : IsEnergy L H := by
  intro q v a1 a2 a3
  have hv := hasDerivAt_v L q v a1 a2 a3 (hd _ _ _ _ _)
  exact ⟨hv.differentiableAt, by rw [hv.deriv]; exact h _ _ _ _ _⟩

theorem isHamiltonian_of_symbolic {L J : Expr} {a1 a2 a3 : ℝ}
    (hd : ∀ q v : ℝ, L.diffOK (lagEnv q v a1 a2 a3))
    (h : ∀ (env : ℕ → ℝ) (v : ℝ), env 1 = (L.deriv 1).eval (lagEnv (env 0) v a1 a2 a3) →
      J.eval env = v * env 1 - L.eval (lagEnv (env 0) v a1 a2 a3)) : IsHamiltonian L J a1 a2 a3 := by
  intro env v
  have hv := hasDerivAt_v L (env 0) v a1 a2 a3 (hd _ _)
  exact ⟨hv.differentiableAt, by rw [hv.deriv]; exact h env v⟩

lemma ldEnv_update0 (q0 q1 h a1 a2 a3 x : ℝ) :
    ldEnv x q1 h a1 a2 a3 = Function.update (ldEnv q0 q1 h a1 a2 a3) 0 x := by
  funext j
  match j with
  | 0 => simp [ldEnv]
  | j + 1 => simp [ldEnv]

lemma ldEnv_update1 (q0 q1 h a1 a2 a3 x : ℝ) :
    ldEnv q0 x h a1 a2 a3 = Function.update (ldEnv q0 q1 h a1 a2 a3) 1 x := by
  funext j
  match j with
  | 0 => simp [ldEnv]
  | 1 => simp [ldEnv]
  | j + 2 => simp [ldEnv]

lemma hasDerivAt_D1 (Ld : Expr) (q0 q1 h a1 a2 a3 : ℝ) (hok : Ld.diffOK (ldEnv q0 q1 h a1 a2 a3)) :
    HasDerivAt (fun x => Ld.eval (ldEnv x q1 h a1 a2 a3)) ((Ld.deriv 0).eval (ldEnv q0 q1 h a1 a2 a3)) q0 := by
  have H := Expr.hasDerivAt_deriv 0 Ld (ldEnv q0 q1 h a1 a2 a3) hok
  simp only [← ldEnv_update0] at H
  simpa [ldEnv] using H

lemma hasDerivAt_D2 (Ld : Expr) (q0 q1 h a1 a2 a3 : ℝ) (hok : Ld.diffOK (ldEnv q0 q1 h a1 a2 a3)) :
    HasDerivAt (fun x => Ld.eval (ldEnv q0 x h a1 a2 a3)) ((Ld.deriv 1).eval (ldEnv q0 q1 h a1 a2 a3)) q1 := by
  have H := Expr.hasDerivAt_deriv 1 Ld (ldEnv q0 q1 h a1 a2 a3) hok
  simp only [← ldEnv_update1] at H
  simpa [ldEnv] using H

/-! ### The program in exact arithmetic -/

/-- The coefficients of the program are the numbers a1, a2, a3. -/
def HasCoefs (P : Pot) (a1 a2 a3 : ℝ) : Prop :=
  ∀ env, P.a₁.eval env = a1 ∧ P.a₂.eval env = a2 ∧ P.a₃.eval env = a3

lemma exec_append (a b : Prog) (env : ℕ → ℝ) : exec (a ++ b) env = exec b (exec a env) := by
  induction a generalizing env with
  | nil => rfl
  | cons s a ih => obtain ⟨x, e⟩ := s; simp only [List.cons_append, exec_cons, ih]

lemma execOK_of_forall {P : Prog} (hP : ∀ s ∈ P, ∀ env, s.2.physOK env) (env : ℕ → ℝ) : ExecOK P env := by
  induction P generalizing env with
  | nil => trivial
  | cons s P ih => exact ⟨hP _ (List.mem_cons_self ..) env, ih (fun s hs => hP s (List.mem_cons_of_mem _ hs)) _⟩

lemma mem_prog {D : Expr} {J : ℕ} {s : ℕ × Expr} (hs : s ∈ prog D J) :
    s ∈ initStep ∨ s ∈ iter D ∨ s ∈ finalStep := by
  simp only [prog, List.mem_append, List.mem_flatten, List.mem_replicate] at hs
  rcases hs with (hs | ⟨l, ⟨-, rfl⟩, hs⟩) | hs
  exacts [Or.inl hs, Or.inr (Or.inl hs), Or.inr (Or.inr hs)]

/-- The program divides by nothing, so it takes no junk value if D takes none. -/
lemma execOK_prog {D : Expr} (hD : ∀ env, D.physOK env) (J : ℕ) (env : ℕ → ℝ) : ExecOK (prog D J) env := by
  refine execOK_of_forall (fun s hs e => ?_) env
  have hs' := mem_prog hs
  simp only [initStep, iter, finalStep, List.mem_cons, List.not_mem_nil, or_false] at hs'
  rcases hs' with rfl | (rfl | rfl) | (rfl | rfl) <;> simp [Expr.physOK, yE, mE, hD]

lemma exec_iter_coefs {P : Pot} {a1 a2 a3 : ℝ} (ha : HasCoefs P a1 a2 a3) (env : ℕ → ℝ) :
    exec (iter P.D) env 5 = famG a1 a2 a3 (env 2) (env 0) (env 1) (env 5) := by
  rw [exec_iter P env (fun y => by rw [(ha _).1, (ha _).1]) (fun y => by rw [(ha _).2.1, (ha _).2.1])
    (fun y => by rw [(ha _).2.2, (ha _).2.2]), (ha _).1, (ha _).2.1, (ha _).2.2]

/-- J iterations: variable 5 has the J-th iterate, and variables 0 to 4 are unchanged. -/
lemma exec_iters {P : Pot} {a1 a2 a3 : ℝ} (ha : HasCoefs P a1 a2 a3) (J : ℕ) (env : ℕ → ℝ) :
    exec (List.replicate J (iter P.D)).flatten env 5 = (famG a1 a2 a3 (env 2) (env 0) (env 1))^[J] (env 5) ∧
      ∀ i < 5, exec (List.replicate J (iter P.D)).flatten env i = env i := by
  induction J generalizing env with
  | zero => exact ⟨rfl, fun _ _ => rfl⟩
  | succ J ih =>
    have keep : ∀ i < 5, exec (iter P.D) env i = env i := fun i hi => by
      apply exec_of_not_mem
      simp only [iter, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]; omega
    rw [List.replicate_succ, List.flatten_cons, exec_append]
    obtain ⟨a, b⟩ := ih (exec (iter P.D) env)
    refine ⟨?_, fun i hi => (b i hi).trans (keep i hi)⟩
    rw [a, keep 0 (by omega), keep 1 (by omega), keep 2 (by omega), exec_iter_coefs ha, Function.iterate_succ_apply]

/-- The program computes q' = q + h m and p' = 2 m - p, where m is the J-th iterate from m = p. -/
theorem exec_prog {P : Pot} {a1 a2 a3 : ℝ} (ha : HasCoefs P a1 a2 a3) (J : ℕ) (env : ℕ → ℝ) :
    exec (prog P.D J) env 0 = env 0 + env 2 * (famG a1 a2 a3 (env 2) (env 0) (env 1))^[J] (env 1) ∧
    exec (prog P.D J) env 1 = 2 * (famG a1 a2 a3 (env 2) (env 0) (env 1))^[J] (env 1) - env 1 ∧
    exec (prog P.D J) env 2 = env 2 := by
  have s5 : exec initStep env 5 = env 1 := by simp [initStep, exec_cons, exec_nil, Expr.eval]
  have s : ∀ i < 5, exec initStep env i = env i := fun i hi => by
    apply exec_of_not_mem
    simp only [initStep, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil, or_false]; omega
  obtain ⟨a, b⟩ := exec_iters ha J (exec initStep env)
  rw [s5, s 0 (by omega), s 1 (by omega), s 2 (by omega)] at a
  have b0 := (b 0 (by omega)).trans (s 0 (by omega))
  have b1 := (b 1 (by omega)).trans (s 1 (by omega))
  have b2 := (b 2 (by omega)).trans (s 2 (by omega))
  rw [prog, exec_append, exec_append]
  generalize exec (List.replicate J (iter P.D)).flatten (exec initStep env) = e at a b0 b1 b2
  simp [finalStep, yE, exec_cons, exec_nil, Expr.eval, a, b0, b1, b2]

/-! ### The iteration in exact arithmetic -/

lemma iter_roundable {D : Expr} (hD : D.Roundable) : ∀ s ∈ iter D, s.2.Roundable := by
  simp only [iter, List.mem_cons, List.not_mem_nil, or_false]
  rintro s (rfl | rfl)
  · exact ⟨trivial, trivial, trivial⟩
  · exact ⟨trivial, ⟨roundable_lit (by decide +kernel), trivial⟩, hD⟩

/-- One exact iteration keeps the ball |m| <= R of the certificate. -/
lemma exact_ball {P : Pot} {c : Cert} {a1 a2 a3 : ℝ} (ha : HasCoefs P a1 a2 a3) (hD : P.D.Roundable)
    (hc : c.checkIter P = true) {env : ℕ → ℝ} (hbox : c.InBox env) (h0 : |env 0| ≤ c.Qb) (h1 : |env 1| ≤ c.Pb)
    {m : ℝ} (hm : |m| ≤ c.R) : |famG a1 a2 a3 (env 2) (env 0) (env 1) m| ≤ c.R := by
  set e := Function.update env 5 m with he
  have k0 : e 0 = env 0 := by simp [he]
  have k1 : e 1 = env 1 := by simp [he]
  have k2 : e 2 = env 2 := by simp [he]
  have k3 : e 3 = env 3 := by simp [he]
  have k4 : e 4 = env 4 := by simp [he]
  have k5 : e 5 = m := by simp [he]
  have hbox' : c.InBox e := by unfold Cert.InBox at hbox ⊢; rwa [k2, k3, k4]
  obtain ⟨e', t, r⟩ := RExec.exists (iter P.D) e (iter_roundable hD)
  unfold Cert.checkIter at hc
  split at hc
  next B hB =>
    split at hc
    next b hb =>
      obtain ⟨w, -⟩ := execB_sound _ (hbox'.ball (by rwa [k0]) (by rwa [k1]) (by rwa [k5])) hB r
      have k := w 5 b hb
      rw [exec_iter_coefs ha, k0, k1, k2, k5] at k
      have c₁ : val (b.size + b.err) ≤ c.R := by
        rw [← cast_valQ]; exact_mod_cast (of_decide_eq_true hc).1
      rw [val_add] at c₁
      linarith [Bd.abs_le k.1 k.2.1, (abs_nonneg _).trans k.2.2]
    next => simp at hc
  next => simp at hc

/-- The bound of the exact residual after J iterations: L^J times (h/2) D at the corner of the ball. -/
noncomputable def exactRho (c : Cert) (J : ℕ) (h a1 a2 a3 : ℝ) : ℝ :=
  c.L ^ J * (h / 2 * famD a1 a2 a3 c.Qb (c.Qb + h * c.R))

/-- **The residual in exact arithmetic.** From H <= 2 E (1 + 2^-10) the J-th iterate m stays in the ball, and
m - G(m) is at most L^J times the bound of the residual p - G(p) = (h/2) D(q, q + h p) of the start. -/
theorem exact_residual {P : Pot} {J : ℕ} {c : Cert} {a1 a2 a3 : ℝ} (ha : HasCoefs P a1 a2 a3) (hD : P.D.Roundable)
    (hi : c.checkIter P = true) (hs : c.checkStep P J = true) {env : ℕ → ℝ} (hbox : c.InBox env)
    (hH : famH a1 a2 a3 (env 0) (env 1) ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    |(famG a1 a2 a3 (env 2) (env 0) (env 1))^[J] (env 1)| ≤ c.R ∧
      |(famG a1 a2 a3 (env 2) (env 0) (env 1))^[J] (env 1) - famG a1 a2 a3 (env 2) (env 0) (env 1)
        ((famG a1 a2 a3 (env 2) (env 0) (env 1))^[J] (env 1))| ≤ exactRho c J (env 2) a1 a2 a3 := by
  unfold Cert.checkStep at hs
  split at hs
  swap
  · simp at hs
  next b₁ b₂ b₃ y e₁ e₂ e₃ ey =>
  obtain ⟨⟨-, hh0, l₁, l₂, l₃, hQ, hP, hPR, -⟩, ⟨hb, hV, hPb⟩, ⟨hL, -, hK, -, hS0, hrho⟩, -, -⟩ :=
    of_decide_eq_true hs
  have hh0 : 0 ≤ val c.h.1 := by rw [← cast_valQ]; exact_mod_cast hh0
  have l₁ : 0 ≤ val b₁.lo := by rw [← cast_valQ]; exact_mod_cast l₁
  have l₂ : 0 ≤ val b₂.lo := by rw [← cast_valQ]; exact_mod_cast l₂
  have l₃ : 0 ≤ val b₃.lo := by rw [← cast_valQ]; exact_mod_cast l₃
  have hQ : (0 : ℝ) ≤ c.Qb := by exact_mod_cast hQ
  have hP : (0 : ℝ) ≤ c.Pb := by exact_mod_cast hP
  have hPR : (c.Pb : ℝ) ≤ c.R := by exact_mod_cast hPR
  have hb := (Rat.cast_le (K := ℝ)).mpr hb
  have hV := (Rat.cast_lt (K := ℝ)).mpr hV
  have hPb : 2 * c.Hb ≤ (c.Pb * c.Pb : ℝ) := by exact_mod_cast hPb
  have hL : (0 : ℝ) ≤ c.L := by exact_mod_cast hL
  have hK := (Rat.cast_le (K := ℝ)).mpr hK
  have hS0 : (0 : ℝ) ≤ c.S0 := by exact_mod_cast hS0
  have hrho := (Rat.cast_le (K := ℝ)).mpr hrho
  rw [cast_famV, cast_valQ, cast_valQ, cast_valQ] at hV
  push_cast [cast_famK, cast_famD, cast_valQ] at hb hK hrho
  have R₁ := evalB_range (env := env) (fun i b h => ⟨(hbox.within i b h).1, (hbox.within i b h).2.1⟩) _ e₁
  have R₂ := evalB_range (env := env) (fun i b h => ⟨(hbox.within i b h).1, (hbox.within i b h).2.1⟩) _ e₂
  have R₃ := evalB_range (env := env) (fun i b h => ⟨(hbox.within i b h).1, (hbox.within i b h).2.1⟩) _ e₃
  rw [(ha env).1] at R₁
  rw [(ha env).2.1] at R₂
  rw [(ha env).2.2] at R₃
  have n₁ := l₁.trans R₁.1; have n₂ := l₂.trans R₂.1; have n₃ := l₃.trans R₃.1
  have hh : 0 ≤ env 2 := hh0.trans hbox.1.1
  have hhH : env 2 ≤ val c.h.2 := hbox.1.2
  have hR0 := hP.trans hPR
  have hrho0 : (0 : ℝ) ≤ c.rho := by
    refine le_trans ?_ hrho
    have := n₁.trans R₁.2; have := n₂.trans R₂.2; have := n₃.trans R₃.2; have := hh.trans hhH
    unfold famD; positivity
  have hRr : 0 ≤ 2 * (c.R : ℝ) * c.rho := by positivity
  obtain ⟨q0, p0⟩ := famH_sizes l₁ l₂ l₃ R₁.1 R₂.1 R₃.1 hQ hP hV hPb (hH.trans (by linarith))
  set g := famG a1 a2 a3 (env 2) (env 0) (env 1) with hg
  have ball : ∀ {m : ℝ}, |m| ≤ c.R → |g m| ≤ c.R := fun hm => exact_ball ha hD hi hbox q0 p0 hm
  have stay : ∀ k, |g^[k] (env 1)| ≤ c.R := fun k => by
    induction k with
    | zero => exact p0.trans hPR
    | succ k ih => rw [Function.iterate_succ_apply']; exact ball ih
  suffices main : ∀ k, |g^[k] (env 1) - g (g^[k] (env 1))| ≤ exactRho c k (env 2) a1 a2 a3 from ⟨stay J, main J⟩
  intro k
  unfold exactRho
  induction k with
  | zero =>
    rw [Function.iterate_zero_apply, pow_zero, one_mul, show env 1 - g (env 1)
      = env 2 / 2 * famD a1 a2 a3 (env 0) (env 0 + env 2 * env 1) by rw [hg]; unfold famG; ring]
    refine abs_mul_le (le_of_eq (abs_of_nonneg (by linarith))) (famD_le n₁ n₂ n₃ le_rfl le_rfl le_rfl q0 ?_)
    exact abs_add_le' q0 (abs_mul_le (le_of_eq (abs_of_nonneg hh)) (p0.trans hPR))
  | succ k ih =>
    rw [Function.iterate_succ_apply', pow_succ', mul_assoc]
    exact (famG_sub n₁ n₂ n₃ R₁.2 R₂.2 R₃.2 hh hhH q0 hK (stay k) (ball (stay k))).trans
      (mul_le_mul_of_nonneg_left ih hL)

/-! ### Links 4, 5 and 6 for every program of the family -/

/-- **Link 4** for every program of the family. `h1` and `h2` say what D1 Ld and D2 Ld are; they are proved for the
derived `Ld` and `defect` at the numbers of the program. -/
theorem program_link4 {P : Pot} {J : ℕ} {c : Cert} {Ld H defect : Expr} {h a1 a2 a3 B r : ℝ}
    (ha : HasCoefs P a1 a2 a3) (hD : P.D.Roundable) (hok : ∀ env, P.D.physOK env)
    (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    (hbox : ∀ env : ℕ → ℝ, env 2 = h → c.InBox env) (hh : 0 < h)
    (hB : B ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) (hr : exactRho c J h a1 a2 a3 ≤ r)
    (hJ : ∀ env, H.eval env = famH a1 a2 a3 (env 0) (env 1))
    (hd : ∀ q q' : ℝ, Ld.diffOK (ldEnv q q' h a1 a2 a3))
    (h1 : ∀ q q' : ℝ, (Ld.deriv 0).eval (ldEnv q q' h a1 a2 a3)
      = defect.eval (ldEnv q q' h a1 a2 a3) - (q' - q) / h - h / 2 * famD a1 a2 a3 q q')
    (h2 : ∀ q q' : ℝ, (Ld.deriv 1).eval (ldEnv q q' h a1 a2 a3)
      = defect.eval (ldEnv q q' h a1 a2 a3) + (q' - q) / h - h / 2 * famD a1 a2 a3 q q') :
    Link4 (prog P.D J) Ld H defect h a1 a2 a3 B r := by
  intro env he hE
  refine ⟨execOK_prog hok J env, fun q' p' hq hp => ?_⟩
  obtain ⟨eq, ep, -⟩ := exec_prog ha J env
  obtain ⟨-, res⟩ := exact_residual ha hD hi hs (hbox env he) (by rw [← hJ]; exact hE.trans hB)
  rw [eq] at hq
  rw [ep] at hp
  rw [he] at hq hp res
  set m := (famG a1 a2 a3 h (env 0) (env 1))^[J] (env 1)
  have hm : (q' - env 0) / h = m := by rw [← hq]; field_simp; ring
  have hg : m - famG a1 a2 a3 h (env 0) (env 1) m = m - env 1 + h / 2 * famD a1 a2 a3 (env 0) q' := by
    rw [← hq]; unfold famG; ring
  rw [hg] at res
  have d1 := hasDerivAt_D1 Ld _ _ _ _ _ _ (hd (env 0) q')
  have d2 := hasDerivAt_D2 Ld _ _ _ _ _ _ (hd (env 0) q')
  refine ⟨d1.differentiableAt, d2.differentiableAt, _, ?_, ?_, res.trans hr⟩
  · rw [d1.deriv, h1, hm]; ring
  · rw [d2.deriv, h2, hm, ← hp]; ring

/-- One exact step changes the energy by at most 2 R rho. -/
theorem exact_step {P : Pot} {J : ℕ} {c : Cert} {a1 a2 a3 : ℝ} (ha : HasCoefs P a1 a2 a3) (hD : P.D.Roundable)
    (hi : c.checkIter P = true) (hs : c.checkStep P J = true) {env : ℕ → ℝ} (hbox : c.InBox env)
    (hH : famH a1 a2 a3 (env 0) (env 1) ≤ 2 * c.E * (1 + 1 / 2 ^ 10)) :
    |famH a1 a2 a3 (exec (prog P.D J) env 0) (exec (prog P.D J) env 1) - famH a1 a2 a3 (env 0) (env 1)|
      ≤ 2 * c.R * exactRho c J (env 2) a1 a2 a3 := by
  obtain ⟨hm, res⟩ := exact_residual ha hD hi hs hbox hH
  obtain ⟨eq, ep, -⟩ := exec_prog ha J env
  rw [eq, ep, famH_step]
  exact abs_mul_le (abs_mul_le (le_of_eq abs_two) hm) res

/-- **Link 5** for every program of the family. The condition `hN` keeps the energy below 2 E (1 + 2^-10) for N steps. -/
theorem program_link5 {P : Pot} {J N : ℕ} {c : Cert} {H : Expr} {h a1 a2 a3 E B d : ℝ}
    (ha : HasCoefs P a1 a2 a3) (hD : P.D.Roundable) (hok : ∀ env, P.D.physOK env)
    (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    (hbox : ∀ env : ℕ → ℝ, env 2 = h → c.InBox env) (hE : (c.E : ℝ) = E)
    (hd : 2 * c.R * exactRho c J h a1 a2 a3 ≤ d) (hd0 : 0 ≤ d) (hN : N * d ≤ 2 * E * (1 / 2 ^ 10))
    (hJ : ∀ env, H.eval env = famH a1 a2 a3 (env 0) (env 1)) (hJok : ∀ env, H.physOK env) :
    Link5 (prog P.D J) H h E B d N := by
  refine ⟨fun env _ _ => ⟨execOK_prog hok J env, hJok _, hJok _⟩, fun z hz h0 hH => ?_⟩
  suffices key : ∀ n ≤ N, z n 2 = h ∧ |H.eval (z n) - H.eval (z 0)| ≤ n * d from fun n hn => (key n hn).2
  intro n
  induction n with
  | zero => exact fun _ => ⟨h0, by simp⟩
  | succ n ih =>
    intro hn
    obtain ⟨hz2, dn⟩ := ih (by omega)
    have hle : (n : ℝ) * d ≤ N * d := mul_le_mul_of_nonneg_right (by exact_mod_cast (by omega : n ≤ N)) hd0
    have hHn : famH a1 a2 a3 (z n 0) (z n 1) ≤ 2 * c.E * (1 + 1 / 2 ^ 10) := by
      rw [← hJ, hE]; linarith [(abs_le.mp dn).2]
    have s := exact_step ha hD hi hs (hbox _ hz2) hHn
    rw [← hz n, ← hJ, ← hJ, hz2] at s
    refine ⟨by rw [hz n, (exec_prog ha J (z n)).2.2, hz2], ?_⟩
    refine (abs_sub_le _ (H.eval (z n)) _).trans ((add_le_add (s.trans hd) dn).trans (le_of_eq ?_))
    push_cast; ring

/-- **Link 6** for every program of the family: `run_sound` and `run_exists`, with the energy written as `H`. -/
theorem program_link6 {P : Pot} {J : ℕ} {c : Cert} {H : Expr} {h a1 a2 a3 E d : ℝ}
    (ha : HasCoefs P a1 a2 a3) (hD : P.D.Roundable)
    (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    (hbox : ∀ env : ℕ → ℝ, env 2 = h → c.InBox env) (hE : (c.E : ℝ) = E) (hd : c.c * u * c.E = d)
    (hJ : ∀ env, H.eval env = famH a1 a2 a3 (env 0) (env 1)) : Link6 (prog P.D J) H h E d c.N := by
  have hP : ∀ env, P.H env = H.eval env := fun env => by
    rw [hJ, Pot.H, (ha env).1, (ha env).2.1, (ha env).2.2]
  refine ⟨fun z tr N hN h0 hH r => ?_, fun env => run_exists hD J env⟩
  obtain ⟨a, b⟩ := run_sound hi hs hN (hbox _ h0) (by rw [hP, hE]; exact hH) r
  refine ⟨fun n hn => ?_, b⟩
  have := (a n hn).1
  rwa [hP, hP, hd] at this

end PhysVerify.LagrangianToCode.Family
