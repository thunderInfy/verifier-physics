# From a Lagrangian to a C program

One system, the harmonic oscillator, and one integration rule, the midpoint rule. You give the Lagrangian; the
command derives the equation of motion, the energy, the discrete Lagrangian and the program, and asks Lean whether
each step follows from the one before. The contract is [SPEC.md](SPEC.md).

    uv run python -m physverify.pipeline research/lagrangian-to-code/oscillator.json --out DIR

The input ([oscillator.json](oscillator.json)) holds the coordinate, the symbols with their dimensions,
`L = q_dot^2/2 - w^2*q^2/2`, the domain `w > 0` and the rule name `midpoint`. It has no equation, energy or program.
Any other Lagrangian, except this one with the potential's sign flipped, is refused.

## The chain

| link | claim | status |
|---|---|---|
| 1 | L gives `q_ddot = -w^2*q` | proved in Lean |
| 2 | `(q_dot^2 + w^2*q^2)/2` is constant along the motion, and it is `v dL/dv - L` | proved in Lean |
| 3 | `Ld(q0,q1) = h L((q0+q1)/2, (q1-q0)/h)` | proved in Lean |
| 4 | one program step `(q,p) -> (q',p')` holds if and only if `p = -D1 Ld(q,q')` and `p' = D2 Ld(q,q')` | proved in Lean, with Mathlib's `deriv`, for all `h > 0`, `w > 0` |
| 5 | in exact arithmetic `(p^2 + w^2*q^2)/2` is the same after N steps | proved in Lean, for every N, `h > 0`, `w > 0` |
| 6 | the same in doubles, up to `eps(N)` times the energy | **NOT PROVED YET** |
| 7 | the C file does what the program does | tested, not proved |

## Output

This is the output of the command above, run on 2026-12-25 with `--out /tmp/w2725/out1`. It exits with 1, because
link 6 is open.

```
harmonic oscillator: L = q_dot^2/2 - w^2*q^2/2, rule: midpoint
derived program: qn := ((4 - h^2*w^2)*q + 4*h*p)/(4 + h^2*w^2); p := ((4 - h^2*w^2)*p - 4*h*w^2*q)/(4 + h^2*w^2); q := qn
wrote 1-equation-of-motion.json, 2-energy.json, 3-discrete-lagrangian.json, 4-program.json, step.c, Chain.lean in /tmp/w2725/out1

[1] VERIFIED: L gives the equation of motion q_ddot = -w^2*q
      backed by: Lean theorem link1_verified_0
      trusted:   Lean and Mathlib; the reading of L; that the Lean statement says this
[2] VERIFIED: along the motion the energy (q_dot^2 + w^2*q^2)/2 never changes, and it is v dL/dv - L
      backed by: Lean theorems link2_verified_0, link2_energy
      trusted:   Lean and Mathlib; that the Lean statement says this
[3] VERIFIED: the discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h)
      backed by: Lean theorem link3
      trusted:   Lean and Mathlib; the definition Link3 in Links.lean
[4] VERIFIED: one program step holds iff p = -D1 Ld(q,q') and p' = D2 Ld(q,q'), for h > 0, w > 0
      backed by: Lean theorems generated_program_is_the_pinned_one, link4
      trusted:   Lean and Mathlib; the definition Link4 in Links.lean
[5] VERIFIED: exact arithmetic: (p^2 + w^2*q^2)/2 is the same after N program steps, every N, h > 0, w > 0
      backed by: Lean theorems link5_step, link5, link5_energy
      trusted:   Lean and Mathlib; the definition Link5 in Links.lean
[6] NOT PROVED YET: doubles: the energy error after N steps is at most eps(N) times the energy
      backed by: nothing
      trusted:   nothing is claimed
      note:      open slot for the rounding half
[7] TESTED: the C file does what the program does
      backed by: 4 starts x 1000 steps, every bit equal to the Python doubles
      trusted:   the C printer, the compiler and the hardware; a test is not a proof

The chain is NOT complete: link 6 is NOT PROVED YET.
```

Without Lean, links 1 to 5 are UNKNOWN. The command exits with 0 only when links 1 to 6 are VERIFIED and the C test
of link 7 passed.

## What is trusted

- Lean and Mathlib. The theorems use no axioms beyond `propext`, `Classical.choice` and `Quot.sound`.
- That the statements say what the rows say. The definitions to read are `Link3`, `Link4`, `Link5`, `IsEnergy` and
  `IsHamiltonian` in [lean/Links.lean](lean/Links.lean), and those of `lean/PhysVerify/`. The file `Chain.lean` that
  the command writes holds every statement and is what Lean ran.
- The small part of the Python that reads L, writes the statements and prints the rows. The derivation is not
  trusted: a wrong derived equation, energy or program makes Lean reject its link.
- For link 7, the C printer, the compiler and the hardware. The test compares the compiled C with the same operations
  on Python doubles, bit for bit, on 4 starts of 1000 steps, compiled with `-O2 -std=c99 -ffp-contract=off`.

The program the command derives must equal `midpointProg` in `lean/PhysVerify/MidpointProgram.lean`; Lean checks
this too. The rounding half is to be stated about the same definition.

## Five things that must fail

Each test in `tests/test_lean.py` breaks one derived object and checks the verdicts of all the links.

| broken on purpose | what Lean says |
|---|---|
| the potential's sign flipped in L, old energy kept | link 2 REFUTED |
| wrong equation of motion, `q_ddot = w^2*q` | link 1 REFUTED |
| a program that does nothing | link 4 REFUTED; link 5 holds, since doing nothing conserves the energy |
| explicit Euler | links 4 and 5 REFUTED |
| the two assignments swapped, without the temporary | links 4 and 5 REFUTED |

With the flipped sign, links 4 and 5 are not VERIFIED either: that program divides by `4 - h^2*w^2`, which is 0 at
`h*w = 2`.

## What is not claimed

- That the computed `q` is close to the true solution. Link 5 is about the energy only: the midpoint rule keeps the
  energy and still gets the phase wrong.
- Anything about doubles, until link 6 is proved.
- Any other system or rule. Nonlinear systems are refused.
- A proved C printer or compiler.
- That any of this is new.

## Related work

Kellison and Appel (2022) verify a C program for the same oscillator in Coq, with the leapfrog rule in single
precision ([VerifiedLeapfrog](https://github.com/VeriNum/VerifiedLeapfrog)). They start from the differential
equation and prove that the C program's result stays within a stated distance of the true solution, counting
both the rule's error and rounding, for one step size and 1000 steps. We prove neither of those things. We start from the
Lagrangian, and what we prove is exact-arithmetic energy conservation, for every step size and number of steps. We
read the start of the paper and the main files of the repository, not all of either.

- A. E. Kellison and A. W. Appel, "Verified Numerical Methods for Ordinary Differential Equations", 15th
  International Workshop on Numerical Software Verification (NSV 2022), LNCS 13466, pp. 147–163, 2022,
  doi:10.1007/978-3-031-21222-2_9.
