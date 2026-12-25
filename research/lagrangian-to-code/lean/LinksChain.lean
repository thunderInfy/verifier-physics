/-
What links 1 to 6 say for n coupled particles between two fixed walls. Definitions only: nothing is proved here.
LinksChainStep.lean proves them for `chainProg n D J`, for all 1 <= n <= N, where N is the number in the certificate.

The state of a program is `env : ℕ → ℝ`: position i is variable i, momentum i is variable n + i, the step size is variable
2 n, as in ChainProgram.lean. A vector is a function `ℕ → ℝ`, of which only the entries below n are read. The Lagrangian,
the discrete Lagrangian, the energy and the defect are functions of such vectors, so that expressions printed for one n
can be put in their place.

This file has no `import` lines: check_links_chain.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound.Links

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Finset

/-- The momenta of a state. -/
def mom (n : ℕ) (env : ℕ → ℝ) : ℕ → ℝ := fun i => env (n + i)

/-- `L(q, v) = sum_{i<n} v_i^2/2 - sum_{b<=n} (a1 s_b^2 + a2 s_b^4 + a3 s_b^6)` with s_b = `str n q b`: s_0 = q_0,
s_b = q_b - q_(b-1), s_n = -q_(n-1). Unit masses, and the same three coefficients for each of the n + 1 springs, the two at
the walls included. It says nothing about any other system. -/
def IsLagrangian (n : ℕ) (L : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (a1 a2 a3 : ℝ) : Prop :=
  ∀ q v : ℕ → ℝ, L q v = ∑ i ∈ range n, v i ^ 2 / 2
    - ∑ b ∈ range (n + 1), (a1 * str n q b ^ 2 + a2 * str n q b ^ 4 + a3 * str n q b ^ 6)

/-- Link 3: `Ld(q0, q1) = h L((q0 + q1)/2, (q1 - q0)/h)`, for all vectors, at the one step size `h`. Read it together with
`h ≠ 0`: for h = 0 the quotient is Lean's 0. -/
def Link3 (L Ld : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (h : ℝ) : Prop :=
  ∀ q0 q1 : ℕ → ℝ, Ld q0 q1 = h * L (fun i => (q0 i + q1 i) / 2) (fun i => (q1 i - q0 i) / h)

/-- Link 4: from every state with step size `h` and energy `J ≤ B` the program `P`, in exact arithmetic, takes no junk
value, and with q' the positions it returns, for every particle i:
`p_i = -D1_i Ld(q, q') + defect_i - rho_i` and `p'_i = D2_i Ld(q, q') - defect_i + rho_i`,
one number `rho_i` in both, `|rho_i| ≤ r`. `D1_i` and `D2_i` are Mathlib's `deriv` in coordinate i of the first and of the
second vector, and Ld is differentiable there, so they are not 0 by convention. It does not say that the defect is small
or zero: the defect is part of the statement and has to be read. It says nothing about rounding. -/
def Link4 (n : ℕ) (P : Prog) (Ld J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (defect : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ) (h B r : ℝ) : Prop :=
  ∀ env : ℕ → ℝ, env (2 * n) = h → J env (mom n env) ≤ B → ExecOK P env ∧ ∀ i < n,
    DifferentiableAt ℝ (fun x => Ld (Function.update env i x) (exec P env)) (env i) ∧
    DifferentiableAt ℝ (fun x => Ld env (Function.update (exec P env) i x)) (exec P env i) ∧
    ∃ rho : ℝ,
      env (n + i) = -deriv (fun x => Ld (Function.update env i x) (exec P env)) (env i) + defect env (exec P env) i - rho ∧
      exec P env (n + i) = deriv (fun x => Ld env (Function.update (exec P env) i x)) (exec P env i)
        - defect env (exec P env) i + rho ∧
      |rho| ≤ r

/-- Link 5: `P` in exact arithmetic. From every state with step size `h` and energy `J ≤ B` it takes no junk value (no zero
divisor). Along every orbit that starts with J ≤ 2 E, after k ≤ M steps the energy has changed by at most k d. The energy
only: nothing about the position along the orbit, and nothing after M steps. `J` is meant to be a polynomial, which has no
junk values; `IsHamiltonian` says which one. -/
def Link5 (n : ℕ) (P : Prog) (J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (h E B d : ℝ) (M : ℕ) : Prop :=
  (∀ env : ℕ → ℝ, env (2 * n) = h → J env (mom n env) ≤ B → ExecOK P env) ∧
  ∀ z : ℕ → ℕ → ℝ, (∀ k, z (k + 1) = exec P (z k)) → z 0 (2 * n) = h → J (z 0) (mom n (z 0)) ≤ 2 * E →
    ∀ k ≤ M, |J (z k) (mom n (z k)) - J (z 0) (mom n (z 0))| ≤ k * d

/-- Link 6: `P` with every operation rounded to a nearest binary64 number (`RExec`). For a start with step size `h` and
J ≤ 2 E, in every rounded run of M ≤ Mmax steps the energy, evaluated exactly at the computed states, has changed after
k ≤ M steps by at most k d, and every condition the run lists holds (`Check.Ok`: no overflow, no zero divisor). And from
every state there is an endless rounded run, so the first part is not empty. The energy only, not the position along the
orbit. This is a statement about the Lean program, not about C text. -/
def Link6 (n : ℕ) (P : Prog) (J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (h E d : ℝ) (Mmax : ℕ) : Prop :=
  (∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (M : ℕ), M ≤ Mmax → z 0 (2 * n) = h → J (z 0) (mom n (z 0)) ≤ 2 * E →
    (∀ k < M, RExec P (z k) (z (k + 1)) (tr k)) →
    (∀ k ≤ M, |J (z k) (mom n (z k)) - J (z 0) (mom n (z 0))| ≤ k * d) ∧ ∀ k < M, ∀ c ∈ tr k, c.Ok) ∧
  ∀ env : ℕ → ℝ, ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ ∀ k, RExec P (z k) (z (k + 1)) (tr k)

/-- `J(q, p)` is the energy of `L` at the momenta `p_i = dL/dv_i`: `J = sum v_i p_i - L(q, v)`, with Mathlib's `deriv` and
L differentiable in each v_i. -/
def IsHamiltonian (n : ℕ) (L J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) : Prop :=
  ∀ q v p : ℕ → ℝ, (∀ i < n, DifferentiableAt ℝ (fun x => L q (Function.update v i x)) (v i)) ∧
    ((∀ i < n, p i = deriv (fun x => L q (Function.update v i x)) (v i)) → J q p = ∑ i ∈ range n, v i * p i - L q v)

end PhysVerify.LagrangianToCode.StepBound.Links
