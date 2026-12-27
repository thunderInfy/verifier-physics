# From a Lagrangian to a C program

Three systems, each with one integration rule: the harmonic oscillator with the midpoint rule, described first, a
[quartic oscillator](#second-system-the-quartic-oscillator) with an energy-keeping rule, and with the same rule
[V = a1 q^2 + a2 q^4 + a3 q^6](#third-system-even-polynomial-potentials) at given numbers. You give the Lagrangian; the
command derives the equation of motion, the energy, the discrete Lagrangian and the program, and asks Lean whether
each step follows from the one before. The rule is an input: we chose it, and nothing derives it from L.
The contract is [SPEC.md](SPEC.md).

    uv run python -m physverify.pipeline research/lagrangian-to-code/oscillator.json --out DIR

The input ([oscillator.json](oscillator.json)) holds the coordinate, the symbols with their dimensions,
`L = q_dot^2/2 - w^2*q^2/2`, the domain `w > 0` and the rule name `midpoint`. It has no equation, energy or program.
With this rule any other Lagrangian, except this one with the potential's sign flipped, is refused.

## The chain

| link | claim | status |
|---|---|---|
| 1 | L gives `q_ddot = -w^2*q` | proved in Lean |
| 2 | `(q_dot^2 + w^2*q^2)/2` is constant along the motion, and it is `v dL/dv - L` | proved in Lean |
| 3 | with the midpoint rule, which is chosen and not derived from L, `Ld(q0,q1) = h L((q0+q1)/2, (q1-q0)/h)` | proved in Lean |
| 4 | one program step `(q,p) -> (q',p')` holds if and only if `p = -D1 Ld(q,q')` and `p' = D2 Ld(q,q')` | proved in Lean, with Mathlib's `deriv`, for all `h > 0`, `w > 0` |
| 5 | in exact arithmetic `(p^2 + w^2*q^2)/2` is the same after N steps | proved in Lean, for every N, `h > 0`, `w > 0` |
| 6 | with every operation rounded to nearest, the energy after N steps differs from the starting energy `H0` by at most `eps(N) H0`, `eps(N) = N * 2^-47`, and no operation overflows or divides by 0 | proved in Lean, for `h` and `w` doubles, `h` in `[2^-10, 1]`, `w` in `[1/4, 4]`, `H0` in `[2^-20, 2^20]`, `N <= 2^45` |
| 7a | the text of the C file reads back as the program of link 6 | proved in Lean, given our reader of C |
| 7b | the compiler and the hardware do what the reader says | tested, not proved |

Links 4 and 5 hold for all `h > 0` and `w > 0`; link 6 only on its range. There `eps(10^6)` is 7.2e-9, rounded up.
The energy in link 6 is evaluated exactly on the computed `q` and `p`. How the bound is proved is in
[ROUNDING.md](ROUNDING.md). That note also bounds the distance of the computed state from the true solution, for this
oscillator. The command uses that bound only if you give a tolerance ([below](#a-step-size-for-a-tolerance)). The
note's second part proves the same kind of energy bound for a nonlinear oscillator.

## Output

This is the output of the command above, run on 2026-12-25 with `--out /tmp/w2743/oscillator`. It exits with 0.

```
harmonic oscillator: L = q_dot^2/2 - w^2*q^2/2
input: the rule "midpoint". It is chosen, not derived from L.
derived program: qn := ((4 - h^2*w^2)*q + 4*h*p)/(4 + h^2*w^2); p := ((4 - h^2*w^2)*p - 4*h*w^2*q)/(4 + h^2*w^2); q := qn
wrote 1-equation-of-motion.json, 2-energy.json, 3-discrete-lagrangian.json, 4-program.json, step.c, Chain.lean in /tmp/w2743/oscillator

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
[7a] VERIFIED: the text of step.c reads back as the program of link 6 (midpointProg): theorem reads_back.
      So our reader gives step.c a meaning, and link 6 holds for the program that it reads: theorem text_to_bound
      backed by: Lean theorems reads_back, text_to_bound
      trusted:   Lean and Mathlib; our reader, the definitions in CReader.lean (what this small part of C means); REval and
                 RExec (what a rounded run of a program is); the comparison of the bytes of step.c with the text in
                 Chain.lean, in Python
[7b] TESTED: the compiler and the hardware do what the reader says
      backed by: 4 starts x 1000 steps, every bit equal to the Python doubles; cc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0 -O2 -std=c99 -ffp-contract=off
      trusted:   the compiler with these flags (no fused or reordered operations); the hardware (rounds to nearest, keeps
                 subnormal numbers); <math.h>; the caller main.c; a test is not a proof
      note:      starts and the range of link 6: 1 inside, 2 inside, 3 outside, 4 outside

one run of the C program: h = 0.1, w = 1, q = 1, p = 0, 10^6 steps; largest |H - H0| / H0:
      measured (one run, sampled):     2.13e-10   (exact energy at every 5000th step and at the end)
      proved (every run in the range): 7.2e-9    (eps(10^6) = 10^6 * 2^-47, rounded up)

Links 1 to 6 are proved, link 6 on the range it states. Link 7a is proved, given our reader of C. Link 7b is tested, not proved.
Together (reads_back, text_to_bound): the bytes of step.c that the compiler got mean one program to our reader, and
the bound of link 6 holds for every rounded run of that program on the range of link 6. That the compiled code
runs that program is 7b.
```

The last block is one run, measured, beside the bound, which is proved for every run in the range. If a measured
drift were above the bound, link 7b would be TEST FAILED. Two of the four starts of link 7b are outside the range of
link 6 (one has `h = 5/3`, one `w = 1/7`). We keep them: they test the C file, not the bound.

Without Lean, links 1 to 6 and 7a are UNKNOWN. Without a C compiler, link 7b is NOT TESTED and the run NOT MEASURED.
If link 6 is not proved, 7a is UNKNOWN too. If one byte of `step.c` differs from the text in `Chain.lean`, there is no 7a and
no 7b. The command exits with 0 only when links 1 to 6 and 7a are VERIFIED and the C test of link 7b passed.

## What is trusted

- Lean and Mathlib. The theorems use no axioms beyond `propext`, `Classical.choice` and `Quot.sound`.
- That the statements say what the rows say. The definitions to read are `Link3`, `Link4`, `Link5`, `Link6`,
  `IsEnergy` and `IsHamiltonian` in [lean/Links.lean](lean/Links.lean), and those of `lean/PhysVerify/`; for link 6
  `RExec`, `IsNearest` and `Check` in `Rounded.lean`. The file `Chain.lean` that the command writes
  holds every statement and is what Lean ran.
- The small part of the Python that reads L, writes the statements and prints the rows. The derivation is not
  trusted: a wrong derived equation, energy or program makes Lean reject its link.
- For link 7a: our reader, [lean/CReader.lean](lean/CReader.lean), which says what this small part of C means, and the
  comparison of the bytes of `step.c` with the text in `Chain.lean`. The printer of the C file is not trusted. See
  [C_READER.md](C_READER.md).
- For link 7b: the compiler, that it neither fuses (no FMA), reorders nor widens operations; the hardware, that it rounds
  to nearest in binary64 and does not flush subnormal numbers to zero; `<math.h>`; and the caller `main.c`. The test
  compares the compiled C with the same operations on Python doubles, bit for bit, on 4 starts of 1000 steps, compiled with
  `-O2 -std=c99 -ffp-contract=off`.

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

## A step size for a tolerance

    uv run python -m physverify.pipeline research/lagrangian-to-code/oscillator-accuracy.json --out DIR

The input ([oscillator-accuracy.json](oscillator-accuracy.json)) is `oscillator.json` with one more key, `accuracy`: the
frequency `w`, the start `q0`, `p0`, a final time `T` and a relative tolerance `tol`. The command picks the step size `h`.
Lean checks the result: at every time `n h` up to `T`, every rounded run of the program from that start is at most
`tol ||(q0, p0)||` away from the true solution, with `||(q, p)|| = sqrt((w q)^2 + p^2)`.

The search for `h` is Python and is not trusted. Lean checks the numbers it returns, so a bad choice gives UNKNOWN in row 8.
The search tries every `h = m/2^k` with `m < 64` between 1/1024 and 1 and takes the largest with
`N ((h w)^3/12 + 20/2^53) <= tol`, where `N = floor(T/h)`. We do not claim that this `h` is optimal: the test is sufficient, not
necessary.

The output has the rows of the first command, then this (run on 2026-12-27; exit 0):

```
[8] VERIFIED: accuracy: from q = 1, p = 0, with w = 1, h = 51/512, in doubles:
      ||(q_n, p_n) - (q(n h), p(n h))|| <= tol ||(q_0, p_0)||, tol = 1/100, for every n with n h <= T = 12
      (n <= N = 120), every rounded run and every true solution q(t), p(t) from the same start;
      ||(q, p)|| = sqrt((w q)^2 + p^2). It speaks of the times n h only, not of the times between them.
      The same holds for whatever program our reader finds in step.c: theorem text_to_accuracy
      backed by: Lean theorems choice_ok, h_is_double, w_is_double, accuracy, accuracy_not_empty, text_to_accuracy
      trusted:   Lean and Mathlib; that the Lean statement says this; the definitions IsOscillation
                 and oscNorm in MidpointAccuracy.lean, RExec, IsNearest, Check; for step.c what row 7a trusts. The
                 search for h is not trusted

the choice: h = 51/512, N = 120 steps, N h = 765/64 <= T = 12
      the start, exactly: q = 1, p = 0, with w = 1
      h is the largest m/2^k with m < 64 that passes the test N ((h w)^3/12 + 20/2^53) <= tol. The test is
      sufficient, not necessary: a larger h may be good enough too.
relative distance from the true solution, in the norm sqrt((w q)^2 + p^2):
      tolerance:                         1 %
      proved bound, every run, n <= N:   0.98833 %   (N ((h w)^3/12 + 20/2^53), rounded up)
      measured, one run of the C file:   0.98685 %   (the largest over all steps)
      the cost of the simple bound:      the exact lag of the program without rounding, 2 |sin(N delta/2)|, is 0.98685 %
                                         (delta = h w - 2 arctan(h w/2), the lag per step)
```

| w | T | tol | h | N |
|---|---|---|---|---|
| 1 | 12 | 1/100 | 51/512 | 120 |
| 1 | 1000 | 1/100 | 11/1024 | 93090 |
| 1 | 1000 | 1/1000 | 7/2048 | 292571 |
| 4 | 100 | 1/100 | 35/8192 | 23405 |
| 1/4 | 10 | 1/2 | 1 | 10 |
| 1 | 1000 | 1/100000 | refused: `h = 1/1024` gives about 7.95e-5 | |

The choice costs little here: the simple bound is 0.98833 % and the exact lag is 0.98685 %. It costs more when `N d` is large,
with `d = h w - 2 arctan(h w/2)`: the lag `2 |sin(N d/2)|` never exceeds 2, and the simple bound grows with `N`.

`w`, `q0` and `p0` become the nearest doubles and the statement is about those; the output says which ones were not doubles. The
command refuses, with exit 3 and a reason, a tolerance outside `(0, 1)`, a `T` below 1/1024, a `w` or a starting energy outside
the range of link 6, more than `2^45` steps, and a tolerance that needs `h` below 1/1024. It also refuses a value that is not
a finite number, and a missing or an extra key.

The folder also gets `run.c`, a short caller of `step.c` with these numbers. The proof does not cover it. Its result has the
same bits as the Python run, and that test is part of link 7b.

[lean/check_step_choice.py](lean/check_step_choice.py) gives Lean wrong numbers: the next larger `h`, an `N` that is one too
small, an `h` just below 1/1024, `w = 5`, a condition without `(h w)^3/12`, and a changed byte in `step.c`. Lean rejects each. A
rejected proof does not show that a statement is false. One statement is proved false, in
[lean/StepChoice.lean](lean/StepChoice.lean): the tolerance 0.98 % with `h = 51/512` and `T = 12`.

## Second system: the quartic oscillator

    uv run python -m physverify.pipeline research/lagrangian-to-code/quartic.json --out DIR

The input ([quartic.json](quartic.json)) holds `L = q_dot^2/2 - w^2*q^2/2 - lam*q^4/4` and the rule name
`energy-keeping`. With `V = w^2 q^2/2 + lam q^4/4` and `D(q,y) = (V(y) - V(q))/(y - q)`, the rule solves
`m = p - (h/2) D(q, q + h m)` by 18 fixed iterations from `m = p`, then sets `q' = q + h m` and `p' = 2m - p`. We chose
the rule; the command derives D from L by exact polynomial division.

The step is not variational and not symplectic, and keeping H says nothing about phase accuracy.

This is the output, run on 2026-12-25. It exits with 0.

```
quartic oscillator: L = q_dot^2/2 - w^2*q^2/2 - lam*q^4/4
input: the rule "energy-keeping". It is chosen, not derived from L.
derived program: m := p; 18 times: (y := q + h*m; m := p - (0.5*h)*((q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y)))); q := q + h*m; p := 2*m - p
wrote 1-equation-of-motion.json, 2-energy.json, 3-discrete-lagrangian.json, 4-program.json, step.c, Chain.lean in /tmp/w2743/quartic

[1] VERIFIED: L gives the equation of motion q_ddot = -w^2*q - lam*q^3
      backed by: Lean theorem link1_verified_0
      trusted:   Lean and Mathlib; the reading of L; that the Lean statement says this
[2] VERIFIED: along the motion the energy (2*q_dot^2 + 2*w^2*q^2 + lam*q^4)/4 never changes, and it is v dL/dv - L
      backed by: Lean theorems link2_verified_0, link2_energy
      trusted:   Lean and Mathlib; that the Lean statement says this
[3] VERIFIED: the midpoint discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h). It is what link 4 compares the program with;
      the program does not come from it
      backed by: Lean theorem link3
      trusted:   Lean and Mathlib; the definition Link3 in LinksQuartic.lean
[4] VERIFIED: one program step (q,p) -> (q',p') in exact arithmetic, with m = (q'-q)/h, s = (q+q')/2 and
      rho = m - p + (h/2) D(q,q'), where D(q,y) = (V(y) - V(q))/(y - q) = (q+y)(w^2/2 + lam(q^2+y^2)/4):
        p  = -D1 Ld(q,q') + h^3 lam s m^2/8 - rho
        p' =  D2 Ld(q,q') - h^3 lam s m^2/8 + rho
        |rho| <= 2^-55 sqrt(2 H(q,p))
      The defect h^3 lam s m^2/8 is not zero in general: the program solves the midpoint discrete Euler-Lagrange
      equations only up to it (and rho). With lam = 0 it vanishes. Range: 0 < h <= 1/8, 0 <= lam <= 4, 0 <= w <= 2,
      H(q,p) <= 2.02
      backed by: Lean theorems generated_program_is_the_pinned_one, energy_is_quarticH, link4_defect, link4
      trusted:   Lean and Mathlib; the definitions Link4, StepRange, IsDefect in LinksQuartic.lean and quarticD in QuarticStep.lean
[5] VERIFIED: exact arithmetic: |H_N - H_0| <= N 2^-52 H_0 after N program steps, H = (2*p^2 + 2*w^2*q^2 + lam*q^4)/4.
      This is not exact conservation: the solver stops after 18 iterations. Range: 0 < h <= 1/8, 0 <= lam <= 4,
      0 <= w <= 2, H_0 <= 2, N <= 2^45
      backed by: Lean theorems generated_program_is_the_pinned_one, energy_is_quarticH, link5, link5_energy
      trusted:   Lean and Mathlib; the definitions Link5, StepRange, IsHamiltonian in LinksQuartic.lean
[6] VERIFIED: doubles: with every operation rounded to nearest, |H_N - H_0| <= eps(N) H_0 after N program steps, where
      H = (2*p^2 + 2*w^2*q^2 + lam*q^4)/4 is evaluated exactly on the computed states,
      eps(N) = N * 2^-47, eps(10^6) = 7.2e-9 (rounded up); no operation overflows or divides by 0. It bounds the
      energy only, not the phase. Range: 0 <= h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2, N <= 2^37
      backed by: Lean theorems generated_program_is_the_pinned_one, energy_is_quarticH, link5_energy, link6
      trusted:   Lean and Mathlib; the definitions Link6, RExec, IsNearest, Check. It says nothing about C: that is link 7
[7a] VERIFIED: the text of step.c reads back as the program of link 6 (quarticProg 18): theorem reads_back.
      So our reader gives step.c a meaning, and link 6 holds for the program that it reads: theorem text_to_bound
      backed by: Lean theorems reads_back, text_to_bound
      trusted:   Lean and Mathlib; our reader, the definitions in CReader.lean (what this small part of C means); REval and
                 RExec (what a rounded run of a program is); the comparison of the bytes of step.c with the text in
                 Chain.lean, in Python
[7b] TESTED: the compiler and the hardware do what the reader says
      backed by: 4 starts x 1000 steps, every bit equal to the Python doubles; cc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0 -O2 -std=c99 -ffp-contract=off
      trusted:   the compiler with these flags (no fused or reordered operations); the hardware (rounds to nearest, keeps
                 subnormal numbers); <math.h>; the caller main.c; a test is not a proof
      note:      all 4 starts are inside 0 < h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2

one run of the C program: h = 0.1, w = 1, lam = 1, q = 1, p = 0, 10^6 steps; largest |H - H0| / H0:
      measured (one run, sampled):     7.49e-13   (exact energy at every 5000th step and at the end)
      proved (every run in the range): 7.2e-9    (eps(10^6) = 10^6 * 2^-47, rounded up)

Links 1 to 6 are proved, link 6 on the range it states. Link 7a is proved, given our reader of C. Link 7b is tested, not proved.
Together (reads_back, text_to_bound): the bytes of step.c that the compiler got mean one program to our reader, and
the bound of link 6 holds for every rounded run of that program on the range of link 6. That the compiled code
runs that program is 7b.
Links 4 to 6 all hold for 0 < h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2, N <= 2^37.
Links 5 and 6 bound the energy only. The step is not variational and not symplectic, and nothing is claimed about the phase.
```

- Proved in Lean: links 1 to 5 in exact arithmetic and link 6 for the program with every operation rounded to nearest,
  each on the range in its row. Link 4 compares the program with the midpoint discrete Lagrangian, which the program does
  not come from: it solves those equations only up to the defect
  `h^3 lam s m^2/8` and the residual `rho`. The bound on `rho` carries the content. Without it the first two lines also
  hold for the step `(q,p) -> (q,-p)`, which keeps H exactly. Link 5 bounds the change of H; it does not say H is
  conserved, because the solver stops after 18 iterations.
- Proved, given our reader: link 7a, for this text of `step.c`.
- Tested: link 7b, on four starts near different corners of its range. The measured run is one run, not a bound.
- Link 6 bounds the energy only, with H evaluated in exact arithmetic on the computed states. Its proof is in
  [lean/QuarticRounding.lean](lean/QuarticRounding.lean) and is described in [ROUNDING.md](ROUNDING.md). That the compiled
  program rounds this way is link 7b, a test and not a proof.
- All of links 4 to 6 hold for `0 < h <= 1/8`, `0 <= lam <= 4`, `1/4 <= w <= 2`, `2^-10 <= H_0 <= 2` and `N <= 2^37`.
  `h > 0` comes from link 4, the lower limits on `w` and `H_0` from link 6.

The definitions to read are `Link3`, `Link4`, `Link5`, `Link6`, `StepRange`, `IsDefect`, `IsEnergy` and `IsHamiltonian` in
[lean/LinksQuartic.lean](lean/LinksQuartic.lean), `quarticProg` and `quarticD` in
[lean/QuarticStep.lean](lean/QuarticStep.lean), and for link 6 `RExec`, `IsNearest`, `F64` and `Check` in
[lean/PhysVerify/Rounded.lean](../../lean/PhysVerify/Rounded.lean). Lean checks that the derived program is
`quarticProg 18`. The constants 0.5 and 0.25 are the literals 1/2 and 1/4 in Lean and `(1.0 / 2.0)` and `(1.0 / 4.0)` in the C file, which are exactly
those doubles.

| broken on purpose | what Lean says |
|---|---|
| the step `(q,p) -> (q,-p)` | link 4 REFUTED, links 5 and 6 UNKNOWN |
| a program that does nothing | link 4 REFUTED, links 5 and 6 UNKNOWN |
| 1 iteration instead of 18 | links 4 and 5 REFUTED, link 6 UNKNOWN |
| doing nothing, passed off as the pinned program | links 4, 5 and 6 UNKNOWN: Lean rejects that they are equal |
| the defect term left out of link 4 | link 4 REFUTED; links 5 and 6 hold, they do not mention it |
| the sign of `lam` flipped in L, old energy kept | link 2 REFUTED; links 4, 5 and 6 not VERIFIED |
| `2*lam*q^4` instead of `lam*q^4` in the energy | Lean rejects the proof of link 6, whose bound is about the energy of L |
| the bound of link 6 replaced by 0 | Lean rejects the proof of link 6 |

The first two steps do keep H, so calling links 5 and 6 VERIFIED for them would not be false. What stops them is link 4.
Links 5 and 6 are UNKNOWN for them because their theorems are about our program and no other proof is tried. A rejected
proof, as in the last row, does not show that the statement is false.

For n particles joined by springs, links 1 to 7, for n up to 128 and the numbers of an input file: [CHAIN_LINKS.md](CHAIN_LINKS.md).

## Third system: even polynomial potentials

    uv run python -m physverify.pipeline research/lagrangian-to-code/sextic.json --out DIR

[sextic.json](sextic.json) holds `L = q_dot^2/2 - a1*q^2 - a2*q^4 - a3*q^6`, the rule `energy-keeping` and the key
`values`: a1 = 1/2, a2 = 1/4, a3 = 1/8, the step h = 1/8 and the energy scale E = 1. Other numbers need another file and no
Lean or Python; there are three more examples below. A term may be left out. Python looks for a
certificate for the program with these numbers in it, and Lean checks it. If there is none, the command refuses (exit 3).

The program solves the implicit step with a fixed number of iterations; no loop stops on a residual. Python proposes the
number, at least 18, with the other numbers of the certificate, and Lean checks the bound for the program with that number.
The stiffer the potential, the more iterations. Above 96, the largest number we measured, the command refuses and says so
([STEP_BOUND.md](STEP_BOUND.md#the-number-of-iterations)). More iterations solve the step equation more closely; they say
nothing about phase, position or symplecticity.

Shortened output for the sextic, run on 2026-12-25, exit 0, 52 s and 3.7 GB:

```
[1] VERIFIED: L gives the equation of motion q_ddot = -2*a1*q - 4*a2*q^3 - 6*a3*q^5
[2] VERIFIED: along the motion the energy (q_dot^2 + 2*a1*q^2 + 2*a2*q^4 + 2*a3*q^6)/2 never changes, and it is v dL/dv - L
[5] VERIFIED: exact arithmetic, at a1 = 1/2, a2 = 1/4, a3 = 1/8: |H_n - H_0| <= n * 4.92e-18
[6] VERIFIED: doubles, at a1 = 1/2, a2 = 1/4, a3 = 1/8: with every operation rounded to nearest, |H_n - H_0| <= n * 8.51e-15
[7a] VERIFIED: the text of step.c reads back as the program of link 6 (cProgram): theorem reads_back.
[7b] TESTED: the compiler and the hardware do what the reader says
TEST, one run of the C program: h = 0.125, q = 1.19395, p = 0, H_0 = 1.583, 1000000 steps; largest |H - H_0|:
      measured (one run, sampled):     6.64e-12
      proved (every run in the range): 8.51e-09
```

| link | what is shown | for | how |
|---|---|---|---|
| 1, 2 | L gives the equation; the energy is constant along it and is v dL/dv - L | all a1, a2, a3 | proved |
| 3 | the discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h) | all a1, a2, a3 | proved |
| 4 | a step solves its discrete equations up to a stated defect and a rest of at most 9.55e-19 | this program, H <= 1025/512 | proved |
| 5 | exact arithmetic: H changes by at most 4.92e-18 per step | this program, H_0 <= 2, n <= 229400959014 | proved |
| 6 | doubles: no overflow, and H changes by at most 1227/16 u E = 8.51e-15 per step | the same | proved |
| 7a | the text of the C file reads back as the program | this text | proved, given our reader |
| 7b | the compiled C agrees with the program bit for bit, and one long run stays below the bound | 4 starts, 1 run | tested |

The four files, all with h = 1/8, each run once with the command on 2026-12-25. In each run links 1 to 7a were VERIFIED and
7b TESTED. "Bound" and "measured" are for 1000000 steps, "measured" from one run of the C program (a test). The times are from a
machine shared with other jobs.

| file | V | E | iterations | c (u E per step) | N | bound | measured | time, memory |
|---|---|---|---|---|---|---|---|---|
| [sextic](sextic.json) | q^2/2 + q^4/4 + q^6/8 | 1 | 18 | 1227/16 | 229400959014 | 8.51e-09 | 6.64e-12 | 151 s, 3.5 GB |
| [sextic-other](sextic-other.json) | 3q^2/8 + 5q^4/32 + 3q^6/64 | 3/2 | 18 | 623/8 | 225902870554 | 1.30e-08 | 8.24e-12 | 137 s, 3.5 GB |
| [sextic-stiff](sextic-stiff.json) | q^2/2 + q^4 + q^6 | 1 | 35 | 5505/16 | 51130785960 | 3.82e-08 | 9.83e-12 | 117 s, 3.8 GB |
| [sextic-stiffer](sextic-stiffer.json) | q^2/32 + q^6 | 1 | 59 | 16127/16 | 17453647715 | 1.12e-07 | 1.65e-11 | 99 s, 4.1 GB |

The definitions are at the top of [LinksFamily.lean](lean/LinksFamily.lean). `lean/check_family.py` runs the four files, and
eleven changed chains that Lean must reject. For q^2/32 + q^6 it also has Lean prove that `checkStep` is `false` with one
iteration fewer, and with 18, for the certificate made for 59. Its record is `lean/check_family.json`.

Not claimed: phase or position accuracy; that the step is symplectic; energies above 2E, more than N steps, or another h or
other coefficients than those of the file; that the compiled code does what our reader says the C text means (only tested). The bound of link 6
is absolute, c u E per step, so for H far below E it is weak relative to H.

## What is not claimed

- That links 1 to 7 show the computed `q` to be close to the true solution. Links 5 and 6 are about the energy only: the
  midpoint rule keeps the energy and still gets the phase wrong. For the harmonic oscillator, on the range of link 6, a
  separate Lean theorem gives the distance: `2 |sin(N d/2)|` times the size of the start, with `d = h w - 2 arctan(h w/2)`,
  up to `20 N 2^-53` times that size for rounding ([ROUNDING.md](ROUNDING.md), "Distance from the true solution"). Row 8
  uses it, when you give a tolerance, for one start, one `h` and the times `n h` up to `T`. For the other systems we prove
  nothing of the kind.
- With a tolerance: anything about times between the steps, or that the chosen `h` is optimal.
- Anything about doubles outside the range of link 6, or about an energy the program itself would print.
- Any other system or rule. The Lagrangians of the three sections, each with its own rule, are the only ones handled; the
  quartic with `midpoint` is refused.
- A proved compiler, or a proof that our reader agrees with the C standard. The printer is not proved either: what is
  proved is about each text that it prints.
- Novelty.

## Related work

Kellison and Appel (2022) verify a C program for the same oscillator in Coq, with the leapfrog rule in single
precision ([VerifiedLeapfrog](https://github.com/VeriNum/VerifiedLeapfrog)). They start from the differential
equation and prove that the C program's result stays within a stated distance of the true solution, counting
both the rule's error and rounding, for one step size and 1000 steps. We start from the Lagrangian, and our chain is
about the energy: it is conserved in exact arithmetic, for every step size and number of steps, and in double precision
it drifts by at most `N * 2^-47` of its starting value, on the range above. For the midpoint rule on this oscillator we
also prove a distance from the true solution, rounding included, on the same range ([ROUNDING.md](ROUNDING.md)), and the
command can pick a step size for a given tolerance. That is about the rounded program and what our reader finds in
`step.c`, not about compiled C. We read the start of the paper and the main files of the repository, not all of either.

- A. E. Kellison and A. W. Appel, "Verified Numerical Methods for Ordinary Differential Equations", 15th
  International Workshop on Numerical Software Verification (NSV 2022), LNCS 13466, pp. 147–163, 2022,
  doi:10.1007/978-3-031-21222-2_9.
