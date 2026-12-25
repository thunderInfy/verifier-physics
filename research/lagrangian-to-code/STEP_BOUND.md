# A calculated rounding bound for one step, and for N steps, of the energy-keeping method

The bound for the quartic oscillator in ROUNDING.md is a hand proof. Here the same kind of bound comes from a calculation
that Lean checks: for one step, and from it for N steps by induction. A second potential then needs generated data and no
further hand proof. The pipeline uses these theorems for an input file with `values`
([README.md](README.md#third-system-even-polynomial-potentials)); its quartic oscillator still uses the hand proof.

## What is proved

**One step** (`step_sound`), for V = a1 q^2 + a2 q^4 + a3 q^6 with a_i >= 0. If two calculations on a certificate return
`true`, then for every state with H <= 2E(1 + 2^-10) one binary64 step changes the exact energy H by at most c u E
(u = 2^-53), and no operation overflows. The absence of overflow is a conclusion. Underflow is included (2^-1075 per
operation). For the second potential, at E = 1:

```lean
theorem s_E1_step {env env' : ℕ → ℝ} {t : List Check} (hh : env 2 = 1 / 8)
    (hH : sexticH (env 0) (env 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10))
    (r : RExec (prog potS.D 18) env env' t) :
    |sexticH (env' 0) (env' 1) - sexticH (env 0) (env 1)|
      ≤ 1227 / 16 * u * (1) ∧ AllOk t
```

**N steps** (`run_sound`), by induction, once for the family. If the start has H <= 2E and N is at most the N of the
certificate, then after n <= N steps H has changed by at most n c u E, every state has H <= 2E(1 + 2^-10), and none of
the N steps overflows. The start needs H <= 2E; the gap to 2E(1 + 2^-10) is what the N steps may use. At E = 1:

```lean
theorem s_E1_run {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ 229400959014)
    (hh : z 0 2 = 1 / 8) (hH : sexticH (z 0 0) (z 0 1) ≤ 2 * (1))
    (r : ∀ n < N, RExec (prog potS.D 18) (z n) (z (n + 1)) (tr n)) :
    (∀ n ≤ N, |sexticH (z n 0) (z n 1) - sexticH (z 0 0) (z 0 1)|
        ≤ n * (1227 / 16 * u * (1)) ∧
      sexticH (z n 0) (z n 1) ≤ 2 * (1) * (1 + 1 / 2 ^ 10) ∧
      z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n)
```

Relative to 2E, the change after N steps is at most 2^-10 (`s_E1_relative`). The theorem speaks of runs that exist: from
every start there is one, of any length (`run_exists`), and `s_E1_exists` gives one from q = 0, p = 3/2, where
0 < H <= 2E. All six cases below have these three theorems.

Programs, both with h = 1/8 and 18 iterations of the midpoint momentum:

- **Q**: V = w^2 q^2/2 + lam q^4/4. This is the program `quarticProg 18` of QuarticStep.lean.
- **S**: V = q^2/2 + q^4/4 + q^6/8. We wrote it for this test; it has no pinned kernel.

H has the coefficients that the program really uses. A coefficient must be a double that its literal gives exactly. Others
(1/6, 1/10) are refused, not rounded.

## Numbers

Targets are first-order estimates, fixed before the work. "Iterate" is the error of one rounded iterate in u sqrt(2E); "c"
is the change of H in one step in u E; N is the largest number of steps with N c u E <= 2E 2^-10. Each pair is target,
proved. The last column is a TEST, not a proof: the largest |change of H| / (u E), computed in exact fractions, over
10,000 random starts with H <= 2E(1 + 2^-10).

| case | window | L | | R/sqrt(2 Hmax) | | iterate | | c | | log2 N | | measured |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `q_E1` | w = lam = 1, E = 1 | 0.034 | 0.034 | 1.170 | 1.169 | 4.05 | 4.05 | 55.5 | 41.3 | 38.2 | 38.6 | 5.7 |
| `q_E1024` | w = lam = 1, E = 2^-10 | 0.004 | 0.004 | 1.068 | 1.068 | 2.23 | 2.23 | 31.9 | 22.7 | 39.0 | 39.5 | 4.4 |
| `qbox_E1` | w, lam in [1, 17/16], E = 1 | 0.037 | 0.037 | 1.184 | 1.183 | 4.26 | 4.26 | 58.8 | 44.0 | 38.1 | 38.5 | 5.7 |
| `qbox_E1024` | w, lam in [1, 17/16], E = 2^-10 | 0.004 | 0.004 | 1.077 | 1.076 | 2.34 | 2.34 | 33.5 | 24.1 | 38.9 | 39.4 | 4.3 |
| `s_E1` | E = 1 | 0.103 | 0.103 | 1.288 | 1.286 | 6.86 | 6.86 | 101.5 | 76.7 | 37.3 | 37.7 | 7.9 |
| `s_E1024` | E = 2^-10 | 0.004 | 0.004 | 1.068 | 1.068 | 2.04 | 2.04 | 30.8 | 21.6 | 39.1 | 39.6 | 4.1 |

N as a power of two, rounded down: 2^38 steps for `q_E1`, `qbox_E1`, 2^39 for `q_E1024`, `qbox_E1024` and `s_E1024`, 2^37
for `s_E1`.

A TEST of the N-step theorem, not a proof: 3000 steps from q = 0, p = 3/2 sqrt(E), w = lam = 1, with H in exact fractions.
The largest |H_n - H_0| / (u E) was 68 for `q_E1`, 71 for `q_E1024`, 138 for `s_E1` and 46 for `s_E1024`. The bounds
3000 c are 123750, 68063, 230063 and 64688.

Lean time in the recorded run, on a machine shared with other jobs: 422 s in all, at most 3.7 GB. That is 49 s for Q (four
windows), 14 s for S (two), 11 s for the wrong certificates, 88 s for the four general files, 252 s for QuarticStep.lean
(slowed by reading Mathlib from a busy disk; 56 s in an earlier run) and 8 s to print the statements. The limits for Q and
for S were 5 minutes and 6 GB.

## The number of iterations

The theorems hold for any fixed number J of iterations, and J is one of the numbers that the script proposes. It is part of
the program: there is no test of a residual in the loop. The rule: the smallest J >= 18 for which the residual that J
iterations can leave, L^J (h/2) D, is at most 1/16 of the rounding part S0 of the error of the solve. More iterations
then gain little: for q^2/32 + q^6, c is 1007.9 at 59 and 966.1 at 72 and at 96. If J would be above 96,
the script refuses and says L, the J needed and the cap. Lean does not check the rule, only the bound that comes out: a bad J gives a worse c or no certificate.

With h = 1/8 and E = 1:

| V | L | J | c | log2 N |
|---|---|---|---|---|
| S, q^2/2 + q^4/4 + q^6/8 | 0.103 | 18 | 76.7 | 37.7 |
| q^2/2 + q^4 + q^6 | 0.353 | 35 | 344.1 | 35.6 |
| q^2/32 + q^6 | 0.545 | 59 | 1007.9 | 34.0 |
| q^2/2 + 2 q^4 + 2 q^6 | 0.627 | 76 | 1425.4 | 33.5 |
| q^2/2 + (9/4) (q^4 + q^6) | 0.732 | 112 | refused | |

The cap is the largest J that we measured, not a limit of the method. The limits for the whole Lean check were 5 minutes
and 6 GB. Below, "whole" is the Lean file that the pipeline writes, links 1 to 7a. Each other column is one Lean file with
that item alone, on compiled general files. Its time is the time above that of the same file with no theorem (3.6 to 6 s; a
difference below 0 is written 0.0); its memory includes the 2.8 GB of the imports. One run each, on a virtual machine with
4 processors and 15 GB, shared with other jobs, so differences of a second mean nothing.

| V | J | c | whole | `check_step` | link 4 | link 5 | link 6 | 7a |
|---|---|---|---|---|---|---|---|---|
| S | 18 | 77 | 76 s, 3.6 GB | 0.2 s, 2.9 GB | 3.3 s, 2.9 GB | 0.8 s, 2.9 GB | 0.3 s, 2.9 GB | 4.8 s, 3.2 GB |
| S | 36 | 77 | 157 s, 3.8 GB | 0.1 s, 2.9 GB | 3.6 s, 2.9 GB | 0.8 s, 2.9 GB | 0.5 s, 2.9 GB | 15.4 s, 3.6 GB |
| S | 72 | 77 | 85 s, 4.7 GB | 0.2 s, 2.9 GB | 3.3 s, 2.9 GB | 0.8 s, 2.9 GB | 0.3 s, 2.9 GB | 26.7 s, 4.3 GB |
| S | 96 | 77 | 96 s, 5.2 GB | 0.0 s, 2.8 GB | 2.7 s, 2.9 GB | 0.0 s, 2.9 GB | 0.0 s, 2.9 GB | 36.0 s, 4.8 GB |
| q^2/32 + q^6 | 72 | 966 | 115 s, 4.4 GB | 0.0 s, 2.9 GB | 2.7 s, 2.9 GB | 0.0 s, 2.9 GB | 0.0 s, 2.9 GB | 34.4 s, 4.1 GB |
| q^2/32 + q^6 | 96 | 966 | 146 s, 4.8 GB | 0.2 s, 2.9 GB | 3.3 s, 2.9 GB | 0.0 s, 2.9 GB | 0.0 s, 2.9 GB | 38.5 s, 4.5 GB |

Only 7a, the reader of the C text, grows with J. `check_step` and links 4 to 6 do not: the certificate has L rounded to a
short dyadic number, and one power of it is cheap. "Whole" also contains the general files; alone they took 81 s.
The 157 s at J = 36 are not an effect of J: J = 72 and 96 took less. For q^2/32 + q^6 the script's numbers at J = 18 and
36 are not a certificate: Lean rejects `check_step`.

More iterations solve the step equation more closely. They say nothing about phase, position or symplecticity.

## What Lean checks, and what the script proposes

- `StepBoundEval.lean`: the evaluator. It walks an expression with an interval and an error for each variable, on integers
  in units of 2^-80, rounded outward. One common power of two avoids the gcds of `Rat` in the kernel. Its soundness is
  proved against `REval` and `RExec`.
- `StepBoundIterate.lean`, `StepBoundFamily.lean`: the ball, the contraction, the residual, and the energy identity, once
  for the family.
- `StepBoundRun.lean`: the induction and the existence of runs, once for the family. Besides `step_sound` and
  `steps_margin` it needs H >= 0 in the window (`energy_nonneg`), which the same check gives.
- `StepBoundQ.lean`, `StepBoundS.lean`: generated. Per program they hold the syntax tree of D with its value (`ring`), the
  values of the coefficients and of H, the certificates, and the calculations (`decide +kernel`).
- `StepBoundWrong.lean`: generated. Lean refuses a ball, an error, a contraction factor, a c and an N that are wrong by
  one unit of their last place, one iteration instead of 18, the coefficient 1/6, and a D with one wrong sign.
  A start with p = 2 has H = 2E at E = 1; with p = 2 + 2^-51 it does not satisfy the hypothesis on the start.
- `StepBoundGen.py` proposes all numbers, J included, and is not trusted. `StepBoundWrong.lean` also has q^2/32 + q^6 with
  18 iterations, which do not reach rounding level: Lean refuses it. With 59 there is a certificate.

Axioms: at most propext, Classical.choice, Quot.sound. Run again:
`uv run python research/lagrangian-to-code/lean/check_step_bound.py` (record: check_step_bound.json).

## Prior work

- Mehta, Gode and Hsu [1] give a program logic for proving that an integrator is symplectic. Its programs are smooth maps
  on real spaces. Its extension SymplErr bounds how far a program drifts from preserving a differential form when an
  implicit solver is only approximate. We bound the change of the energy under rounding, and prove nothing about
  symplecticity. (We read the opening pages of [1], not all 55.)
- Tools that calculate rounding bounds with a machine-checked proof exist: VCFloat2 [2] in Coq, PRECiSA [3] with PVS
  certificates. What we do differently is only this: the energy is the loop invariant, so one certified step on an energy
  window gives N steps without N evaluations.
- Kellison and Appel [4] prove that their C program refines its model; ours is only tested. They verify leapfrog for the
  harmonic oscillator and bound the error of the state. We bound the energy. The two numbers measure different things.

[1] V. Mehta, I. Gode, J. Hsu. A SymPL Program Logic for Geometric Numerical Integrators. Proc. ACM Program. Lang. 11
(POPL), Article 5, 2027. doi 10.1145/3871707, arXiv:2612.02781.
[2] A. W. Appel, A. E. Kellison. VCFloat2: Floating-Point Error Analysis in Coq. CPP 2024. doi 10.1145/3636501.3636953.
[3] M. Moscato, L. Titolo, A. Dutle, C. A. Muñoz. Automatic Estimation of Verified Floating-Point Round-Off Errors via
Static Analysis. SAFECOMP 2017. doi 10.1007/978-3-319-66266-4_14.
[4] A. E. Kellison, A. W. Appel. Verified Numerical Methods for Ordinary Differential Equations. NSV 2022. doi
10.1007/978-3-031-21222-2_9.

## What is not claimed

- Nothing beyond the N of a certificate, and nothing for a state outside its window.
- No proof that the C or the Python that runs refines the Lean program. That is tested only.
- Nothing about symplecticity.
- No statement on the phase, on the distance from the exact solution, or on the time to reach a state.
- No other potential, window, step size or number of iterations than those of a certificate. The family theorem covers degree 6 and a_i >= 0, but each
  case needs its own certificate, and one may not exist.
- The program is the Lean text under round-to-nearest binary64. A compiler that fuses or reorders operations is outside it.
