/-!
# Links 3 to 6 of the chain from a Lagrangian to a program (one coordinate, one parameter)

This text is trusted for its definitions (`Link3`, `Link4`, `Link5`, `Link6`: what the statements say). Its theorems are
checked by Lean. `physverify/pipeline.py` puts it at the top of the Lean file it writes, below the imports.

Layouts: `L` reads `q` 0, `q_dot` 1, `q_ddot` 2, `w` 3. `Ld` reads `q0` 0, `q1` 1, `q2` 2, `h` 3, `w` 4.
A program reads `q` 0, `p` 1, `h` 2, `w` 3; its temporaries come after.
-/

namespace PhysVerify.LagrangianToCode


/-- The point `(q, v)` of the continuous Lagrangian, with parameter `w`. -/
def lagEnv (q v w : ℝ) : ℕ → ℝ := fun j => [q, v, 0, w].getD j 0

/-- The point `(q0, q1)` of the discrete Lagrangian, with step `h` and parameter `w`. -/
def ldEnv (q0 q1 h w : ℝ) : ℕ → ℝ := fun j => [q0, q1, 0, h, w].getD j 0

/-- Link 3: `Ld(q0, q1) = h L((q0 + q1)/2, (q1 - q0)/h)`. -/
def Link3 (L Ld : Expr) : Prop :=
  ∀ q0 q1 h w : ℝ, 0 < h →
    Ld.eval (ldEnv q0 q1 h w) = h * L.eval (lagEnv ((q0 + q1) / 2) ((q1 - q0) / h) w)

/-- Link 4: at every `h > 0`, `w > 0` and every start `(q, p)`, the program takes no junk value, `Ld` is
differentiable in each argument, and the program ends at `(q', p')` if and only if `p = -D1 Ld(q, q')` and
`p' = D2 Ld(q, q')`. `D1` and `D2` are Mathlib's `deriv`. -/
def Link4 (P : Prog) (Ld : Expr) : Prop :=
  ∀ env : ℕ → ℝ, 0 < env 2 → 0 < env 3 → ExecOK P env ∧ ∀ q' p' : ℝ,
    DifferentiableAt ℝ (fun x => Ld.eval (ldEnv x q' (env 2) (env 3))) (env 0) ∧
    DifferentiableAt ℝ (fun x => Ld.eval (ldEnv (env 0) x (env 2) (env 3))) q' ∧
    ((exec P env 0 = q' ∧ exec P env 1 = p') ↔
      (env 1 = -deriv (fun x => Ld.eval (ldEnv x q' (env 2) (env 3))) (env 0) ∧
       p' = deriv (fun x => Ld.eval (ldEnv (env 0) x (env 2) (env 3))) q'))

/-- Link 5: at `h > 0`, `w > 0` no step takes a junk value, and along every orbit of the program that starts there
`J` keeps its first value for every `N`. No hypothesis is made about the later points. -/
def Link5 (P : Prog) (J : Expr) : Prop :=
  (∀ env : ℕ → ℝ, 0 < env 2 → 0 < env 3 → KernelOK P J env) ∧
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = exec P (z k)) → 0 < z 0 2 → 0 < z 0 3 →
    ∀ N : ℕ, J.eval (z N) = J.eval (z 0)

/-- Link 6: `P` with every operation rounded to a nearest binary64 number (`RExec`). For `h` and `w` binary64
numbers in `[2^-10, 1]` and `[1/4, 4]`, `J` in `[2^-20, 2^20]` at the start and `N ≤ 2^45`, every rounded run of `N`
steps changes `J`, evaluated exactly, by at most `N 2^-47` times its first value, and every condition the run
lists holds (no overflow, no zero divisor: `Check.Ok`). And from every start there is a rounded run. -/
def Link6 (P : Prog) (J : Expr) : Prop :=
  (∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ), z 0 2 ∈ F64 → z 0 3 ∈ F64 →
    z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1 → z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4 →
    J.eval (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20) →
    (∀ k < N, RExec P (z k) (z (k + 1)) (tr k)) → N ≤ 2 ^ 45 →
    |J.eval (z N) - J.eval (z 0)| ≤ N * (2 : ℝ) ^ (-47 : ℤ) * J.eval (z 0) ∧ ∀ k < N, ∀ c ∈ tr k, c.Ok) ∧
  ∀ env : ℕ → ℝ, ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
    ∀ k, RExec P (z k) (z (k + 1)) (tr k)

/-- `H(q, v)` is the energy of `L`: `H = v dL/dv - L`, with Mathlib's `deriv`. -/
def IsEnergy (L H : Expr) : Prop :=
  ∀ q v w : ℝ, DifferentiableAt ℝ (fun x => L.eval (lagEnv q x w)) v ∧
    H.eval (lagEnv q v w) = v * deriv (fun x => L.eval (lagEnv q x w)) v - L.eval (lagEnv q v w)

/-- `J(q, p)`, read in a program's layout, is the energy of `L` at the momentum `p = dL/dv`. -/
def IsHamiltonian (L J : Expr) : Prop :=
  ∀ (env : ℕ → ℝ) (v : ℝ), DifferentiableAt ℝ (fun x => L.eval (lagEnv (env 0) x (env 3))) v ∧
    (env 1 = deriv (fun x => L.eval (lagEnv (env 0) x (env 3))) v →
      J.eval env = v * env 1 - L.eval (lagEnv (env 0) v (env 3)))

lemma lagEnv_update1 (q v w x : ℝ) : lagEnv q x w = Function.update (lagEnv q v w) 1 x := by
  funext j
  match j with
  | 0 => simp [lagEnv]
  | 1 => simp [lagEnv]
  | j + 2 => simp [lagEnv]

lemma hasDerivAt_v (L : Expr) (q v w : ℝ) (hok : L.diffOK (lagEnv q v w)) :
    HasDerivAt (fun x => L.eval (lagEnv q x w)) ((L.deriv 1).eval (lagEnv q v w)) v := by
  have H := Expr.hasDerivAt_deriv 1 L (lagEnv q v w) hok
  simp only [← lagEnv_update1] at H
  simpa [lagEnv] using H

theorem isEnergy_of_symbolic {L H : Expr} (hd : ∀ q v w : ℝ, L.diffOK (lagEnv q v w))
    (h : ∀ q v w : ℝ, H.eval (lagEnv q v w) = v * (L.deriv 1).eval (lagEnv q v w) - L.eval (lagEnv q v w)) :
    IsEnergy L H := by
  intro q v w
  have hv := hasDerivAt_v L q v w (hd q v w)
  exact ⟨hv.differentiableAt, by rw [hv.deriv]; exact h q v w⟩

theorem isHamiltonian_of_symbolic {L J : Expr} (hd : ∀ q v w : ℝ, L.diffOK (lagEnv q v w))
    (h : ∀ (env : ℕ → ℝ) (v : ℝ), env 1 = (L.deriv 1).eval (lagEnv (env 0) v (env 3)) →
      J.eval env = v * env 1 - L.eval (lagEnv (env 0) v (env 3))) : IsHamiltonian L J := by
  intro env v
  have hv := hasDerivAt_v L (env 0) v (env 3) (hd _ _ _)
  exact ⟨hv.differentiableAt, by rw [hv.deriv]; exact h env v⟩

lemma ldEnv_update0 (q0 q1 h w x : ℝ) : ldEnv x q1 h w = Function.update (ldEnv q0 q1 h w) 0 x := by
  funext j
  match j with
  | 0 => simp [ldEnv]
  | j + 1 => simp [ldEnv]

lemma ldEnv_update1 (q0 q1 h w x : ℝ) : ldEnv q0 x h w = Function.update (ldEnv q0 q1 h w) 1 x := by
  funext j
  match j with
  | 0 => simp [ldEnv]
  | 1 => simp [ldEnv]
  | j + 2 => simp [ldEnv]

lemma hasDerivAt_D1 (Ld : Expr) (q0 q1 h w : ℝ) (hok : Ld.diffOK (ldEnv q0 q1 h w)) :
    HasDerivAt (fun x => Ld.eval (ldEnv x q1 h w)) ((Ld.deriv 0).eval (ldEnv q0 q1 h w)) q0 := by
  have H := Expr.hasDerivAt_deriv 0 Ld (ldEnv q0 q1 h w) hok
  simp only [← ldEnv_update0] at H
  simpa [ldEnv] using H

lemma hasDerivAt_D2 (Ld : Expr) (q0 q1 h w : ℝ) (hok : Ld.diffOK (ldEnv q0 q1 h w)) :
    HasDerivAt (fun x => Ld.eval (ldEnv q0 x h w)) ((Ld.deriv 1).eval (ldEnv q0 q1 h w)) q1 := by
  have H := Expr.hasDerivAt_deriv 1 Ld (ldEnv q0 q1 h w) hok
  simp only [← ldEnv_update1] at H
  simpa [ldEnv] using H

/-- Link 4 from its algebraic form: the same equivalence with the symbolic derivatives. -/
theorem link4_of_symbolic {P : Prog} {Ld : Expr}
    (hd : ∀ q q' h w : ℝ, 0 < h → 0 < w → Ld.diffOK (ldEnv q q' h w))
    (halg : ∀ env : ℕ → ℝ, 0 < env 2 → 0 < env 3 → ExecOK P env ∧ ∀ q' p' : ℝ,
      ((exec P env 0 = q' ∧ exec P env 1 = p') ↔
        (env 1 = -(Ld.deriv 0).eval (ldEnv (env 0) q' (env 2) (env 3)) ∧
         p' = (Ld.deriv 1).eval (ldEnv (env 0) q' (env 2) (env 3))))) : Link4 P Ld := by
  intro env hh hw
  refine ⟨(halg env hh hw).1, fun q' p' => ?_⟩
  have h1 := hasDerivAt_D1 Ld _ _ _ _ (hd (env 0) q' _ _ hh hw)
  have h2 := hasDerivAt_D2 Ld _ _ _ _ (hd (env 0) q' _ _ hh hw)
  refine ⟨h1.differentiableAt, h2.differentiableAt, ?_⟩
  rw [h1.deriv, h2.deriv]
  exact (halg env hh hw).2 q' p'

/-- Link 4 fails as soon as one step of the program breaks one of the two equations. -/
theorem not_link4_of_step {P : Prog} {Ld : Expr} (env : ℕ → ℝ) (hh : 0 < env 2) (hw : 0 < env 3)
    (hd : Ld.diffOK (ldEnv (env 0) (exec P env 0) (env 2) (env 3)))
    (hne : ¬ (env 1 = -(Ld.deriv 0).eval (ldEnv (env 0) (exec P env 0) (env 2) (env 3)) ∧
      exec P env 1 = (Ld.deriv 1).eval (ldEnv (env 0) (exec P env 0) (env 2) (env 3)))) : ¬ Link4 P Ld := by
  intro H
  obtain ⟨_, _, hiff⟩ := (H env hh hw).2 (exec P env 0) (exec P env 1)
  rw [(hasDerivAt_D1 Ld _ _ _ _ hd).deriv, (hasDerivAt_D2 Ld _ _ _ _ hd).deriv] at hiff
  exact hne (hiff.1 ⟨rfl, rfl⟩)

/-- Link 5 from a `KernelVerified` certificate, when its domain is implied by `h > 0`, `w > 0` and the program
writes neither `h` nor `w`: every point of the orbit is then in the domain. -/
theorem link5_of_kernelVerified {P : Prog} {D : (ℕ → ℝ) → Prop} {J : Expr}
    (h2 : 2 ∉ P.map Prod.fst) (h3 : 3 ∉ P.map Prod.fst) (hD : ∀ env, 0 < env 2 → 0 < env 3 → D env)
    (hcert : KernelVerified P D J) : Link5 P J := by
  refine ⟨fun env hh hw => (hcert.2 env (hD env hh hw)).1, fun z hz hh hw N => ?_⟩
  have hpar : ∀ k, z k 2 = z 0 2 ∧ z k 3 = z 0 3 := by
    intro k
    induction k with
    | zero => exact ⟨rfl, rfl⟩
    | succ k ih => rw [hz k, exec_of_not_mem P _ 2 h2, exec_of_not_mem P _ 3 h3]; exact ih
  exact kernel_conserves_meaning hcert z hz N fun k _ =>
    hD _ (by rw [(hpar k).1]; exact hh) (by rw [(hpar k).2]; exact hw)

/-- Link 5 fails as soon as one step from a point with `h > 0`, `w > 0` changes `J`. -/
theorem not_link5_of_step {P : Prog} {J : Expr} (env : ℕ → ℝ) (hh : 0 < env 2) (hw : 0 < env 3)
    (hne : J.eval (exec P env) ≠ J.eval env) : ¬ Link5 P J := fun H =>
  hne (H.2 (fun k => (exec P)^[k] env) (fun k => Function.iterate_succ_apply' (exec P) k env) hh hw 1)

end PhysVerify.LagrangianToCode

open PhysVerify.LagrangianToCode
