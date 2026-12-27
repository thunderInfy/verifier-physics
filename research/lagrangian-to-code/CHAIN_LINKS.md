# Links 1 to 7 for n particles between walls

    uv run python -m physverify.pipeline_chain research/lagrangian-to-code/chain-sextic.json --out DIR

n particles of mass 1 between two walls, joined by n + 1 equal springs V(s) = a1 s^2 + a2 s^4 + a3 s^6:

    L = sum_i qi_dot^2/2 - sum_(b=0..n) V(s_b),    s_0 = q_1,  s_b = q_(b+1) - q_b,  s_n = -q_n

The input is a JSON file: n, V, the step h and the energy limit `H_max`. Python writes L in n coordinates, derives the equations of
motion, the energy and the discrete Lagrangian, and looks for a certificate for these numbers. Lean checks all of it and joins it to
the program `chainProg n D J` of [ChainProgram.lean](lean/ChainProgram.lean), where D is the difference quotient of V with the
numbers of the file in it. The command also writes that program as C, `step.c`, and Lean reads those bytes back in the same file.
`masses` and `springs` may be written out in the file; they must say the same thing.

Examples, all with n = 3: [chain-sextic.json](chain-sextic.json), [chain-stiff.json](chain-stiff.json) (larger a2 and a3) and
[chain-harmonic.json](chain-harmonic.json) (V = s^2/2, h = 1/4).

## What is proved

"Proved" means accepted by Lean with the axioms propext, Classical.choice and Quot.sound.

| link | statement | for |
|---|---|---|
| 1 | L gives the n equations qi_ddot = V'(s_i) - V'(s_(i-1)) | all a1, a2, a3, the n of the file; it follows from a theorem for every n |
| 2 | the energy is constant along the motion, and is sum v_i dL/dv_i - L | the same |
| 3 | L of the file is the chain above, and Ld(q0, q1) = h L((q0+q1)/2, (q1-q0)/h) | the same, every h |
| 4 | one step of `chainProg n D J` in exact arithmetic solves the discrete equations of Ld, for each i, up to a stated defect_i and a rho_i with \|rho_i\| <= rho | the numbers of the file, H <= H_max (1 + 2^-10) |
| 5 | exact arithmetic: \|H_k - H_0\| <= k d(n) | the numbers of the file, H_0 <= H_max, k d(n) <= H_max 2^-10 |
| 6 | every operation rounded to nearest binary64: no overflow, and \|H_k - H_0\| <= k e(n) | the numbers of the file, H_0 <= H_max, k e(n) <= H_max 2^-11 |
| 7a | our reader `readLoops` reads the bytes of `step.c` as `chainProg n D J`; the statement of link 6 holds for every program it reads there; that program reads no variable before it has a value | the n and H_max of the file, given the reader |
| 7b | **tested, not proved**: the same bytes, compiled, give the same bits as `chainProg n D J` in Python doubles after every step | four starts |

In 7a the reader is trusted: [CLoopReader.lean](lean/CLoopReader.lean) is our definition of what this small part of C means
([C_LOOP_READER.md](C_LOOP_READER.md)). **That every index is inside its own array is checked by that reader and is not proved.**
7a is VERIFIED only if link 6 is, and only if `step.c` on the disk and `source` in `Chain.lean` are the same bytes.

### Links 1 to 3 for every n

[LinksChainGeneral.lean](lean/LinksChainGeneral.lean) defines, for every n, the expressions that Python prints for n particles:
`chainL n` (the Lagrangian), `chainH n` (the energy), `chainLd n` (the discrete Lagrangian) and `chainEqs n` (the n equations of
motion). They are lists of terms over the springs, added up with the nesting of the printed text. Links 1 to 3 are proved about them
once, for every n >= 1 and all a1, a2, a3, with lemmas on sums. n = 1, one particle between both walls, is included.

```lean
theorem link1_general {n : ℕ} (hn : 1 ≤ n) :
    dimsOK (units n) (chainL n) (chainEqs n) = true ∧ NoAccel n (chainL n) ∧
      DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) ∧ Verified n (chainL n) (fun _ : ℕ → ℝ => True) (chainEqs n)

theorem link2_general {n : ℕ} (hn : 1 ≤ n) :
    ((chainL n).dimOf (units n)).isSome = true ∧ ((chainH n).dimOf (units n)).isSome = true ∧
      NoAccel n (chainL n) ∧ NoAccel n (chainH n) ∧ DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) ∧
      ∃ lams : List Expr, lams.length = n ∧ (∀ l ∈ lams, NoAccel n l) ∧
        ConservedVerified n (chainL n) (fun _ : ℕ → ℝ => True) (chainH n) lams

theorem link3_general {n : ℕ} (hn : 1 ≤ n) :
    ((chainLd n).dimOf (unitsLd n)).isSome = true ∧
      ∀ (a : ℕ → ℝ) (h : ℝ), Link3 (fun q v => (chainL n).eval (lagAt n a q v)) (fun q0 q1 => (chainLd n).eval (stepAt n a h q0 q1)) h
```

`chainL_eval`, `chainH_eval` and `chainLd_eval` say that the values are `lag n`, `energy n` and `dlag n`, the sums of
[LinksChain.lean](lean/LinksChain.lean) and [LinksChainStep.lean](lean/LinksChainStep.lean).

**How a run uses them.** The statements in `Chain.lean` have the printed text of the file in them, as before. `same A B` compares two
expressions, and `eq_of_same` proves that they are equal if it gives true. The kernel evaluates `same <printed text> (chainL n)` for the
n of the file (`decide +kernel`), the same for the other texts and for the units, and `link1_of_same`, `link2_of_same`, `lag_of_same`,
`energy_of_same`, `dlag_of_same` and `units_of_same` then give the statements. If the printed text is not the chain, there is no proof.
So **the general theorems hold for every n; the command still checks one n at a time.**

## Which inputs are accepted

n from 1 to 128, a1 > 0, a2 >= 0, a3 >= 0, h > 0, `H_max` > 0, each a short dyadic number (m/2^k, k <= 20, m <= 10^6), if our search
([ChainBoundGen.py](lean/ChainBoundGen.py)) finds a certificate and Lean accepts it. The search is not trusted. Lean checks the
certificate with `decide +kernel` and takes links 4 to 6 from the general theorem `links_of_check`
([LinksChainStep.lean](lean/LinksChainStep.lean)). J, rho, d(n) and e(n) are numbers from the certificate, rounded up. They are in
the statements in `Chain.lean` and in the report.

**The rule for J.** Stopping the iteration after J rounds leaves an error of at most L^J h max|D|, where L < 1 is the contraction
factor. J is the smallest number, at least 18, for which this is at most 1/16 of the part of the residual that comes from rounding.
Above 96 the input is refused.

Accepted, checked by Lean at n = 3. The bounds here are rounded; the report has them rounded up.

| a1, a2, a3 | h | H_max | J | rho | link 5, per step | link 6, per step | steps allowed by link 6 |
|---|---|---|---|---|---|---|---|
| 1/2, 1/4, 1/8 | 1/8 | 1 | 20 | 4.7e-17 | 2.3e-16 | 1.4e-14 | 3.4e10 |
| 1/2, 1/4, 1/8 | 1/8 | 2 | 35 | 1.5e-16 | 1.1e-15 | 6.7e-14 | 1.4e10 |
| 1/2, 1/4, 1/8 | 1/16 | 2 | 18 | 1.4e-23 | 9.9e-23 | 2.2e-14 | 4.5e10 |
| 1/2, 0, 1/8 | 1/8 | 1 | 19 | 4.2e-17 | 2.1e-16 | 1.3e-14 | 3.9e10 |
| 1/2, 1, 1 | 1/8 | 1 | 60 | 5.6e-16 | 2.7e-15 | 7.5e-14 | 6.5e9 |
| 1/2, 7/8, 11/8 | 1/8 | 1 | 96 | 8.3e-16 | 4.1e-15 | 1.3e-13 | 3.6e9 |
| 1/2, 0, 0 | 1/4 | 2 | 18 | 1.3e-22 | 9.4e-22 | 1.0e-14 | 9.8e10 |
| 8, 0, 0 | 1/8 | 2 | 27 | 9.5e-17 | 6.6e-16 | 2.7e-14 | 3.6e10 |

The very small rho in three rows is for exact arithmetic: there L is small and J = 18 is more than needed. The rounding is in link 6.

Refused before Lean starts (exit 3):

| a1, a2, a3 | h | H_max | reason |
|---|---|---|---|
| 1/2, 1, 1 | 1/8 | 2 | no window: the search finds no bound of \|m\| that one more round keeps |
| 1/2, 1/4, 1/8 | 1/4 | 1 | no window |
| 2, 1, 1 | 1/8 | 2 | too many iterations: 291 needed |
| 1/2, 1, 11/8 | 1/8 | 1 | too many iterations: 98 needed |
| 0, 1/4, 1/8 | 1/8 | 1 | the bound needs a1 > 0 |
| 1/2, 1/4, 1/8 | 1/10 | 1 | 1/10 is not dyadic: the double in the C text would be another number |

"No window" and "too many iterations" mean that **our bound** does not close for these numbers. They do not say that the scheme
fails there; we do not know.

H in links 4 to 6 is the energy of the Lagrangian of link 1, and it equals the `S.H` of `chain_steps` (`hamiltonian_chain`,
`energy_unique`).

**For n up to 1024**, links 4 to 6 are proved for one potential only, a1 = 1/2, a2 = 1/4, a3 = 1/8 with h = 1/8, once for every
1 <= n <= 32 and once for every 1 <= n <= 1024 (`sexticLinks32`, `sexticLinks1024`, `sexticLinks32E1`, `sexticLinks1024E1` in
[LinksChainS.lean](lean/LinksChainS.lean)). The command does not use these. Links 4 to 6 have no statement for
all n.

| H_max | rounds J | rho | d(n) | e(n) |
|---|---|---|---|---|
| 1 | 20 | 2^-54 | 3 sqrt(n) 2^-54 | (65/32 + 745/16 sqrt(n) + 425/32 sqrt(n (n+1))) 2^-53 |
| 2 | 35 | 2^-52 | 5 sqrt(n) 2^-52 | (65/16 + 1841/8 sqrt(n) + 941/16 sqrt(n (n+1))) 2^-53 |

The same formulas hold in both ranges of n. At n = 1024, link 6 gives 1.68e-12 per step for H_max = 1 and 7.51e-12 for H_max = 2.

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
- 7b: four starts with H_0 inside the range of link 6, two of them near H_max, H_0 computed with fractions. The row says how many
  steps and doubles were compared.
- The command was run with real Lean on the ten inputs below (record: `lean/check_links_chain.json`). Links 1 to 6 and 7a were VERIFIED
  and 7b TESTED each time. **The largest n that was run is 128.**

  | n | a1, a2, a3 | h | H_max | J | wall time | peak memory | 7b: starts x steps x doubles |
  |---|---|---|---|---|---|---|---|
  | 3 | 1/2, 1/4, 1/8 | 1/8 | 1 | 20 | 72 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 1/2, 1/4, 1/8 | 1/8 | 2 | 35 | 74 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 1/2, 1, 1 | 1/8 | 1 | 60 | 22 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 1/2, 0, 0 | 1/4 | 2 | 18 | 20 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 1/2, 7/8, 11/8 | 1/8 | 1 | 96 | 18 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 1/2, 1/4, 1/8 | 1/16 | 2 | 18 | 16 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 1/2, 0, 1/8 | 1/8 | 1 | 19 | 15 s | 3.1 GB | 4 x 1000 x 6 |
  | 3 | 8, 0, 0 | 1/8 | 2 | 27 | 14 s | 3.1 GB | 4 x 1000 x 6 |
  | 32 | 1/2, 1, 1 | 1/8 | 1 | 60 | 32 s | 3.2 GB | 4 x 250 x 64 |
  | 128 | 1/2, 1, 1 | 1/8 | 1 | 60 | 187 s | 3.6 GB | 4 x 62 x 256 |

  The runs at n = 3 went two at a time, those at n = 32 and n = 128 one after the other. Other jobs can run on the machine, so the
  times are rough. They are with the imported Lean files already compiled; the first run compiles them, 3 to 6 minutes more. The first
  two runs of the table were the slowest at n = 3 in the record before this one too; we did not look into why. At n = 3
  the time does not grow visibly with J up to the cap of 96, so the cap stays there.
- `lean/check_links_chain.py` also gives Lean four wrong Lagrangians for n = 3, with the program unchanged, for chain-sextic.json and for
  chain-stiff.json: a1 of one spring doubled, q2 + q1 in place of q2 - q1, a wall spring missing, and a spring between 1 and 3 added.
  The first one is also given at n = 128. Each time links 1 to 6 and 7a are all UNKNOWN, and Lean proves that the Lagrangian is not
  the chain.
- It gives the right Lagrangian of chain-stiff.json with one error in what Python derives from it. With q2 + q1 for q2 - q1 in one term of
  the equation of particle 2, link 1 is UNKNOWN. With 2 a1 for a1 at one spring in the energy, link 2 is UNKNOWN. The other links keep
  their status, and the exit code is 1.
- The same script gives Lean eight wrong certificates for chain-stiff.json: the certificate of chain-sextic.json, its own with h = 1/4,
  with `H_max` = 2, with J = 20 for 60, for n = 4 (its N is 3), and with one number made smaller (K, then res0, then B). Each time links 1
  to 3 stay VERIFIED, links 4 to 7a are UNKNOWN, the exit code is 1, and Lean proves that the check of that certificate gives false.
- For the two windows of `LinksChainS.lean` Lean also proves that the certificate for n <= 32 fails with one round fewer (19, 34).
- The same script gives five wrong C texts for chain-sextic.json, each in `step.c` and in `Chain.lean`. Links 1 to 6 stay VERIFIED, 7a is
  UNKNOWN because `reads_back` fails, and the exit code is 1. Lean also proves what the reader did:

  | error in the C | the reader | 7b |
  |---|---|---|
  | one round fewer (19 for 20) | reads another program | TEST FAILED at step 7 |
  | + to - in `t_y` | reads another program | TEST FAILED at step 1 |
  | 1/9 for 1/8 in the slope | reads another program | TEST FAILED at step 1 |
  | `t_d[i + 2]`, outside the array | refuses the text | undefined behaviour in C: the result depends on the compiler |
  | J = 20 with `H_max` 2, which needs 35 | reads another program | TEST FAILED at step 10 |

- `step.c` changed after `Chain.lean` was written: 7a UNKNOWN and 7b NOT TESTED, "the text in Chain.lean is not the text of step.c".

Refused before Lean starts (exit 3), with the reason: a spring between second neighbours, a missing spring, two springs in one
place, unequal springs, unequal masses or masses other than 1, a negative coefficient, n > 128, and the inputs of the table of
refused inputs above.

**Why n stops at 128.** It is the largest n that we ran with every link in its status. No theorem stops there: links 1 to 3 are proved for
every n, and the certificates of links 4 to 6 go up to 1024. At 128 the time and memory are still small: the whole
command took 137 s and 3.3 GB at n = 64, and 187 s to 278 s (five runs, the recorded one 187 s) and at most 3.6 GB at n = 128. We have no
complete run at n = 256: we stopped one after 17 minutes, before Lean was done, while tests ran on the same machine. So whether n = 256
works, and what it costs, is not shown. What grows now is reading the printed
statements, not proving them: for link 1 alone at n = 64 (76 s, measured with the style checks still on), 33 s went to type classes
(mostly the unit vectors of the variables), 21 s to the style checks, 16 s to the rest of elaboration, and 3 s to the kernel.

**What links 1 to 3 cost before.** The proofs used to be written out for each n: the proof of link 1 had 0.29 million characters at n = 32,
and now it has about 100 at every n. We measured the old ones before we replaced them, for chain-stiff.json, one Lean file for each theorem,
with the definitions in every file and earlier theorems assumed:

| theorem, old proof | n = 8 | n = 16 | n = 32 |
|---|---|---|---|
| the definitions alone | 6 s, 2.9 GB | 16 s, 2.9 GB | 5 s, 2.9 GB |
| `link1` | 37 s, 3.1 GB | 142 s, 3.8 GB | not finished after 14 min of CPU time |
| `link2` | 30 s, 3.1 GB | 66 s, 3.6 GB | 872 s, 4.8 GB |
| `energy_of_lagrangian` | 9 s, 2.9 GB | 12 s, 3.0 GB | 102 s, 3.3 GB |
| `is_the_chain` | 7 s, 2.9 GB | 8 s, 3.0 GB | 23 s, 3.1 GB |
| `link3` | 6 s, 2.9 GB | 8 s, 2.9 GB | 18 s, 3.0 GB |
| links 4 to 7a | 13 s, 3.1 GB | 14 s, 3.1 GB | 25 s, 3.1 GB |

Other jobs ran at the same time, at n = 32 so many that the machine swapped, so the times at n = 32 are too long: the
record of the old proofs has 1013 s for the whole run at n = 32. The definitions at n = 16 were read from a cold disk cache.
The slow part was the search for the proofs of links 1 and 2, not the statements. With the proofs left out, links 1 and 2 took 8 s and 9 s at n = 16. Lean's profiler for link 1 at n = 16 (142 s): 52 s `simp`, 49 s other
tactics, 12 s the kernel, 6 s type classes, 0.5 s `ring`. For link 2 (66 s): 20 s `simp`, 16 s the kernel, 12 s other tactics, 4 s
type classes, 2 s `ring`. The Python part took 7 s at n = 8 and 16 and 3 s at n = 32.

The generated file turns Lean's style checks off and raises two limits on the search for a proof (`linter.all`, `maxRecDepth`,
`maxHeartbeats`). They do not change what the kernel accepts.

## What is not shown

- **The C compiler.** 7b tests it on four starts. Nothing is proved about the compiler or the machine code.
- **The indices.** The reader checks them. No theorem says that it does so correctly.
- Phase, position along the orbit, symplecticity. Links 5 and 6 bound the energy only, and link 5 is not exact conservation.
- That the midpoint rule follows from L. It is an input. The program solves its equations only up to the defect.
- Links 4 to 7 for n > 128, except links 4 to 6 for the one potential above, up to n = 1024. Links 1 to 3 are proved for every n
  about `chainL n`, `chainH n` and `chainLd n`; for n > 128 no printed text was compared with them.
- Anything for inputs without a certificate, for unequal springs or for unequal masses.

## Weaker than for one particle

- The bounds are larger. For 1/2, 1/4, 1/8, h = 1/8 and H <= 2: 35 rounds and \|rho_i\| <= 1.6e-16 against 18 rounds and 9.6e-19; per step
  6.8e-14 (n = 3) against 8.5e-15 in link 6. So some potentials are refused for the chain and not
  for one particle: 1/2, 1, 1 with h = 1/8 and H <= 2 is accepted there ([sextic-stiff.json](sextic-stiff.json)).
- A wrong chain gives UNKNOWN, never REFUTED: this command does not search for a counterexample.
- The command checks one n at a time. Only links 1 to 3 have a theorem for every n.
