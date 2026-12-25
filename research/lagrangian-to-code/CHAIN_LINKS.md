# Links 1 to 6 for n particles between walls

    uv run python -m physverify.pipeline_chain research/lagrangian-to-code/chain-sextic.json --out DIR

n particles of mass 1 between two walls, joined by n + 1 equal springs V(s) = a1 s^2 + a2 s^4 + a3 s^6:

    L = sum_i qi_dot^2/2 - sum_(b=0..n) V(s_b),    s_0 = q_1,  s_b = q_(b+1) - q_b,  s_n = -q_n

The input is a JSON file: n, V, the step h and the energy limit `H_max` ([chain-sextic.json](chain-sextic.json) has n = 3). Python
writes L in n coordinates, derives the equations of motion, the energy and the discrete Lagrangian, and Lean checks them and
joins them to the program `chainProg n D J` of [ChainProgram.lean](lean/ChainProgram.lean). `masses` and `springs` may be
written out in the file; they must say the same thing.

## What is proved

"Proved" means accepted by Lean with the axioms propext, Classical.choice and Quot.sound.

| link | statement | for |
|---|---|---|
| 1 | L gives the n equations qi_ddot = V'(s_i) - V'(s_(i-1)) | all a1, a2, a3; Lean is run for the n of the file |
| 2 | the energy is constant along the motion, and is sum v_i dL/dv_i - L | the same |
| 3 | L of the file is the chain above, and Ld(q0, q1) = h L((q0+q1)/2, (q1-q0)/h) | the same, every h |
| 4 | one step of `chainProg n D 37` in exact arithmetic solves the discrete equations of Ld, for each i, up to a stated defect_i and a rho_i with \|rho_i\| <= 2^-52 | the sextic below, H <= 1 + 2^-10 |
| 5 | exact arithmetic: \|H_k - H_0\| <= k 3 sqrt(n) 2^-52 | the sextic below, H_0 <= 1, k 3 sqrt(n) 2^-52 <= 2^-10 |
| 6 | every operation rounded to nearest binary64: no overflow, and \|H_k - H_0\| <= k e(n) | the sextic below, H_0 <= 1, k e(n) <= 2^-11 |

"The sextic below" is a1 = 1/2, a2 = 1/4, a3 = 1/8, h = 1/8, J = 37 rounds. e(n) = (65/32 + 1927/16 sqrt(n) + 219/8 sqrt(n (n+1))) 2^-53.

Links 4 to 6 are proved once for every 1 <= n <= 32 and once for every 1 <= n <= 1024 (`sexticLinks32`, `sexticLinks1024` in
[LinksChainS.lean](lean/LinksChainS.lean)). There is no statement for all n. H in links 4 to 6 is the energy of the
Lagrangian of link 1, and it equals the `S.H` of `chain_steps` (`hamiltonian_chain`, `energy_unique`).

| n | link 5, per step | link 6, per step | steps allowed by link 6 |
|---|---|---|---|
| 3 | 1.16e-15 | 3.40e-14 | 14,397,878,437 |
| 1024 | 2.14e-14 | 3.55e-12 | 1.3e8 |

The rho_i bound comes from the contraction: L^37 times h times the largest slope, about 0.95 2^-52. J = 36 is refused by the certificate check.

For other coefficients the general theorem is `links_of_check` in [LinksChainStep.lean](lean/LinksChainStep.lean): it needs a
certificate that the kernel accepts for them.

### Link 4 and link 6 in Lean

`q i`, `p i` are variables i and n + i of the program, h is variable 2n; `mom n env i = env (n + i)`.

```lean
def Link4 (n : ℕ) (P : Prog) (Ld J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (defect : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ) (h B r : ℝ) : Prop :=
  ∀ env : ℕ → ℝ, env (2 * n) = h → J env (mom n env) ≤ B → ExecOK P env ∧ ∀ i < n,
    DifferentiableAt ℝ (fun x => Ld (Function.update env i x) (exec P env)) (env i) ∧
    DifferentiableAt ℝ (fun x => Ld env (Function.update (exec P env) i x)) (exec P env i) ∧
    ∃ rho : ℝ,
      env (n + i) = -deriv (fun x => Ld (Function.update env i x) (exec P env)) (env i) + defect env (exec P env) i - rho ∧
      exec P env (n + i) = deriv (fun x => Ld env (Function.update (exec P env) i x)) (exec P env i)
        - defect env (exec P env) i + rho ∧
      |rho| ≤ r

def Link6 (n : ℕ) (P : Prog) (J : (ℕ → ℝ) → (ℕ → ℝ) → ℝ) (h E d : ℝ) (Mmax : ℕ) : Prop :=
  (∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (M : ℕ), M ≤ Mmax → z 0 (2 * n) = h → J (z 0) (mom n (z 0)) ≤ 2 * E →
    (∀ k < M, RExec P (z k) (z (k + 1)) (tr k)) →
    (∀ k ≤ M, |J (z k) (mom n (z k)) - J (z 0) (mom n (z 0))| ≤ k * d) ∧ ∀ k < M, ∀ c ∈ tr k, c.Ok) ∧
  ∀ env : ℕ → ℝ, ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ ∀ k, RExec P (z k) (z (k + 1)) (tr k)
```

The defect is part of the statement of link 4 and has to be read. With g the difference quotient of V over the step and V' its
derivative at the midpoint, defect_i = (h/2) ((g - V')(s_(i-1)) - (g - V')(s_i)), i from 1 as in L above (`defect` in `LinksChainStep.lean`,
which counts from 0). `link4_one_rho`: a program with the same positions and another momentum fails link 4 for every defect and every bound.

## What is tested

- The derivation in Python against sums written out by hand, at rational points, n = 1, 2, 3, 5, 8 (`tests/test_pipeline_chain.py`).
- The whole command was run for n = 1, 2, 3 and 5 on 2026-12-25: links 1 to 6 VERIFIED each time. Only n = 3 is in the record
  `lean/check_links_chain.json`. No other n was run through links 1 to 3.
- `lean/check_links_chain.py` also gives Lean four wrong Lagrangians for n = 3, with the program unchanged:
  a1 of one spring doubled, q2 + q1 in place of q2 - q1, a wall spring missing, and a spring between 1 and 3 added. Each time
  links 1 to 6 are all UNKNOWN, and Lean proves that the Lagrangian is not the chain. With a2 doubled in every spring, Lean proves
  that the check of the certificate for n <= 32 gives false.

Refused before Lean starts (exit 3), with the reason: a spring between second neighbours, a missing spring, two springs in one
place, unequal springs, unequal masses or masses other than 1, a negative coefficient, n > 1024, and coefficients, h or `H_max`
for which there is no certificate.

## What is not shown

- **Link 7.** The report says "not done for the chain yet". Nothing here is about C.
- Phase, position along the orbit, symplecticity. Links 5 and 6 bound the energy only, and link 5 is not exact conservation.
- That the midpoint rule follows from L. It is an input. The program solves its equations only up to the defect.
- Anything for n > 1024, H_0 > 1, another h, other coefficients, unequal springs or masses.

## Weaker than for one particle

- The one-particle command looks for a certificate for the numbers in the file. This one has two certificates, both for the same sextic
  and h, and refuses everything else.
- Energies up to 1 here, up to 2 for one particle: no certificate was found at H <= 2, not even for n = 1
  ([CHAIN_BOUND.md](lean/CHAIN_BOUND.md)).
- The bounds are larger: 37 rounds and \|rho_i\| <= 2.2e-16 against 18 rounds and 9.6e-19; per step 3.4e-14 (n = 3) against 8.5e-15 in link 6.
- A wrong chain gives UNKNOWN, never REFUTED: this command does not search for a counterexample.
- Links 1 to 3 are checked for one n at a time.
