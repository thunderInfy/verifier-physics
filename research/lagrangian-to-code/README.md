# From a Lagrangian to a C program

One system, the harmonic oscillator, and one integration rule, the midpoint rule. You give the Lagrangian; the
command derives the equation of motion, the energy, the discrete Lagrangian and the program, and asks Lean whether
each step follows from the one before. The midpoint rule is an input: we chose it, and nothing derives it from L.
The contract is [SPEC.md](SPEC.md).

    uv run python -m physverify.pipeline research/lagrangian-to-code/oscillator.json --out DIR

The input ([oscillator.json](oscillator.json)) holds the coordinate, the symbols with their dimensions,
`L = q_dot^2/2 - w^2*q^2/2`, the domain `w > 0` and the rule name `midpoint`. It has no equation, energy or program.
Any other Lagrangian, except this one with the potential's sign flipped, is refused.

## The chain

| link | claim | status |
|---|---|---|
| 1 | L gives `q_ddot = -w^2*q` | proved in Lean |
| 2 | `(q_dot^2 + w^2*q^2)/2` is constant along the motion, and it is `v dL/dv - L` | proved in Lean |
| 3 | with the midpoint rule, which is chosen and not derived from L, `Ld(q0,q1) = h L((q0+q1)/2, (q1-q0)/h)` | proved in Lean |
| 4 | one program step `(q,p) -> (q',p')` holds if and only if `p = -D1 Ld(q,q')` and `p' = D2 Ld(q,q')` | proved in Lean, with Mathlib's `deriv`, for all `h > 0`, `w > 0` |
| 5 | in exact arithmetic `(p^2 + w^2*q^2)/2` is the same after N steps | proved in Lean, for every N, `h > 0`, `w > 0` |
| 6 | with every operation rounded to nearest, the energy after N steps differs from the starting energy `H0` by at most `eps(N) H0`, `eps(N) = N * 2^-47`, and no operation overflows or divides by 0 | proved in Lean, for `h` and `w` doubles, `h` in `[2^-10, 1]`, `w` in `[1/4, 4]`, `H0` in `[2^-20, 2^20]`, `N <= 2^45` |
| 7 | the C file does what the program does | tested, not proved |

Links 4 and 5 hold for all `h > 0` and `w > 0`; link 6 only on its range. There `eps(10^6)` is 7.2e-9, rounded up.
The energy in link 6 is evaluated exactly on the computed `q` and `p`. How the bound is proved is in
[ROUNDING.md](ROUNDING.md).

## Output

This is the output of the command above, run on 2026-12-25 with `--out /tmp/w2730/out1`. It exits with 0.

```
harmonic oscillator: L = q_dot^2/2 - w^2*q^2/2
input: the rule "midpoint". It is chosen, not derived from L.
derived program: qn := ((4 - h^2*w^2)*q + 4*h*p)/(4 + h^2*w^2); p := ((4 - h^2*w^2)*p - 4*h*w^2*q)/(4 + h^2*w^2); q := qn
wrote 1-equation-of-motion.json, 2-energy.json, 3-discrete-lagrangian.json, 4-program.json, step.c, Chain.lean in /tmp/w2730/out1

[1] VERIFIED: L gives the equation of motion q_ddot = -w^2*q
      backed by: Lean theorem link1_verified_0
      trusted:   Lean and Mathlib; the reading of L; that the Lean statement says this
[2] VERIFIED: along the motion the energy (q_dot^2 + w^2*q^2)/2 never changes, and it is v dL/dv - L
      backed by: Lean theorems link2_verified_0, link2_energy
      trusted:   Lean and Mathlib; that the Lean statement says this
[3] VERIFIED: with the midpoint rule, an input and not derived from L, the discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h)
      backed by: Lean theorem link3
      trusted:   Lean and Mathlib; the definition Link3 in Links.lean
[4] VERIFIED: one program step holds iff p = -D1 Ld(q,q') and p' = D2 Ld(q,q'), for h > 0, w > 0
      backed by: Lean theorems generated_program_is_the_pinned_one, link4
      trusted:   Lean and Mathlib; the definition Link4 in Links.lean
[5] VERIFIED: exact arithmetic: (p^2 + w^2*q^2)/2 is the same after N program steps, every N, h > 0, w > 0
      backed by: Lean theorems link5_step, link5, link5_energy
      trusted:   Lean and Mathlib; the definition Link5 in Links.lean
[6] VERIFIED: doubles: with every operation rounded to nearest, |H_N - H_0| <= eps(N) H_0 after N program steps, where
      H = (p^2 + w^2*q^2)/2 is evaluated exactly, eps(N) = N * 2^-47, eps(10^6) = 7.2e-9 (rounded up);
      no operation overflows or divides by 0. Range: h and w doubles, h in [2^-10, 1], w in [1/4, 4],
      H_0 in [2^-20, 2^20], N <= 2^45
      backed by: Lean theorems generated_program_is_the_pinned_one, link6_energy, link6
      trusted:   Lean and Mathlib; the definitions Link6, RExec, IsNearest, Check. It says nothing about C: that is link 7
[7] TESTED: the C file does what the program does
      backed by: 4 starts x 1000 steps, every bit equal to the Python doubles
      trusted:   the C printer, the compiler (no fused or reordered operations), the hardware (rounds to nearest, keeps
                 subnormal numbers); a test is not a proof
      note:      starts and the range of link 6: 1 inside, 2 inside, 3 outside, 4 outside

one run of the C program: h = 0.1, w = 1, q = 1, p = 0, 10^6 steps; largest |H - H0| / H0:
      measured (one run, sampled):     2.13e-10   (exact energy at every 5000th step and at the end)
      proved (every run in the range): 7.2e-9    (eps(10^6) = 10^6 * 2^-47, rounded up)

Links 1 to 6 are proved, link 6 on the range it states. Link 7 is tested, not proved.
```

The last block is one run, measured, beside the bound, which is proved for every run in the range. If a measured
drift were above the bound, link 7 would be TEST FAILED. Two of the four starts of link 7 are outside the range of
link 6 (one has `h = 5/3`, one `w = 1/7`). We keep them: they test the C file, not the bound.

Without Lean, links 1 to 6 are UNKNOWN. Without a C compiler, link 7 is NOT TESTED and the run NOT MEASURED.
The command exits with 0 only when links 1 to 6 are VERIFIED and the C test of link 7 passed.

## What is trusted

- Lean and Mathlib. The theorems use no axioms beyond `propext`, `Classical.choice` and `Quot.sound`.
- That the statements say what the rows say. The definitions to read are `Link3`, `Link4`, `Link5`, `Link6`,
  `IsEnergy` and `IsHamiltonian` in [lean/Links.lean](lean/Links.lean), and those of `lean/PhysVerify/`; for link 6
  `RExec`, `IsNearest` and `Check` in `Rounded.lean`. The file `Chain.lean` that the command writes
  holds every statement and is what Lean ran.
- The small part of the Python that reads L, writes the statements and prints the rows. The derivation is not
  trusted: a wrong derived equation, energy or program makes Lean reject its link.
- For link 7, and so for carrying link 6 over to the C program: the C printer; the compiler, that it neither fuses
  (no FMA), reorders nor widens operations; the hardware, that it rounds to nearest in binary64 and does not flush
  subnormal numbers to zero. The test compares the compiled C with the same operations
  on Python doubles, bit for bit, on 4 starts of 1000 steps, compiled with `-O2 -std=c99 -ffp-contract=off`.

The program the command derives must equal `midpointProg` in `lean/PhysVerify/MidpointProgram.lean`; Lean checks
this too. The rounding theorem is about the same definition, and Lean checks that its energy is the derived one. For
any other program link 6 is UNKNOWN: no proof is attempted.

## Things that must fail

Each test in `tests/test_lean.py` breaks one thing and checks what Lean says.

| broken on purpose | what Lean says |
|---|---|
| the potential's sign flipped in L, old energy kept | link 2 REFUTED |
| wrong equation of motion, `q_ddot = w^2*q` | link 1 REFUTED |
| a program that does nothing | link 4 REFUTED; link 5 holds, since doing nothing conserves the energy; link 6 UNKNOWN |
| explicit Euler | links 4 and 5 REFUTED, link 6 UNKNOWN |
| the two assignments swapped, without the temporary | links 4 and 5 REFUTED, link 6 UNKNOWN |
| doing nothing or explicit Euler, passed off as the pinned program | link 6 UNKNOWN: Lean rejects that they are equal |
| the energy without its factor 1/2 | links 5 and 6 UNKNOWN: it is not the energy of L, nor the one the bound is about |
| the bound of link 6 replaced by 0 | Lean rejects the proof of link 6 |

With the flipped sign, links 4, 5 and 6 are not VERIFIED either: that program divides by `4 - h^2*w^2`, which is 0 at
`h*w = 2`.

## What is not claimed

- That the computed `q` is close to the true solution. Link 5 is about the energy only: the midpoint rule keeps the
  energy and still gets the phase wrong.
- Anything about doubles outside the range of link 6, or about an energy the program itself would print.
- Any other system or rule. Nonlinear systems are refused.
- A proved C printer or compiler.
- Novelty.

## Related work

Kellison and Appel (2022) verify a C program for the same oscillator in Coq, with the leapfrog rule in single
precision ([VerifiedLeapfrog](https://github.com/VeriNum/VerifiedLeapfrog)). They start from the differential
equation and prove that the C program's result stays within a stated distance of the true solution, counting
both the rule's error and rounding, for one step size and 1000 steps. We prove neither of those things. We start from the
Lagrangian, and what we prove is about the energy only: it is conserved in exact arithmetic, for every step size and
number of steps, and in double precision it drifts by at most `N * 2^-47` of its starting value, on the range above. We
read the start of the paper and the main files of the repository, not all of either.

- A. E. Kellison and A. W. Appel, "Verified Numerical Methods for Ordinary Differential Equations", 15th
  International Workshop on Numerical Software Verification (NSV 2022), LNCS 13466, pp. 147–163, 2022,
  doi:10.1007/978-3-031-21222-2_9.
