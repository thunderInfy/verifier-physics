# SPEC v1: from a Lagrangian to running code, harmonic oscillator

Goal: ONE command takes `L = v^2/2 - w^2 q^2/2` and produces the equations, a time-stepping program, C code, and one Lean
theorem that bounds the energy drift of the rounded program over N steps. Every link is either proved in Lean or listed as trusted.

## The chain
| # | Link | Status wanted |
|---|---|---|
| 1 | L -> equation of motion `qdd = -w^2 q` | derived by untrusted Python, proved with the existing `EulerLagrange.lean` (`verified_meaning_at`) |
| 2 | H = v^2/2 + w^2 q^2/2 is constant along real solutions | existing `Conserved.lean` (`conserved_meaning`) |
| 3 | L -> discrete Lagrangian `L_d(q0,q1) = h L((q0+q1)/2, (q1-q0)/h)` | built from L by a fixed rule (midpoint), not typed in by hand |
| 4 | program step (q,p) -> (q',p') holds IFF `p = -D1 L_d(q,q')` and `p' = D2 L_d(q,q')` (real derivatives) | Lean theorem; h > 0, w > 0 |
| 5 | exact arithmetic: H(z_N) = H(z_0) for every N, no "orbit stays in D" hypothesis left | from `kernel_conserves_meaning`; discharge the domain hypothesis (D mentions only h, w) |
| 6 | binary64 arithmetic: `|H(z_N) - H(z_0)| <= eps(N) * H(z_0)` | Lean theorem, the rounding half |
| 7 | C text from the same program | existing `kernel_c.emit`; printer, compiler and hardware TRUSTED, tested bit for bit |

Link 4 matters because energy conservation alone is weak: the program that does nothing conserves energy exactly.

## The pinned program (both halves use exactly this)
The program in `benchmark/kernels/oscillator-implicit-midpoint.json`, node for node as `physverify/kernel.py` parses it:
`qn := ((4 - h^2*w^2)*q + 4*h*p)/(4 + h^2*w^2)`; `p := ((4 - h^2*w^2)*p - 4*h*w^2*q)/(4 + h^2*w^2)`; `q := qn`.
The generator must output this program from L; if its natural form differs, normalise it. Do not change the pinned program without telling
the owner of the other half.

In Lean it is defined once, as `midpointProg` in `lean/PhysVerify/MidpointProgram.lean`, with a test against the serialised JSON. The
rounding half owns that file; the exact half imports or matches it, never a second copy.

## The rounding half (link 6)
- Values: the binary64 format WITHOUT an upper exponent limit, as a set of reals (a nearest FINITE number would saturate where IEEE gives
  infinity). Rounding: the result of each + - * / is SOME nearest number of that format to the exact result (any tie rule). Derive the relative error 2^-53 and the underflow term from that definition; do not assume them.
- Semantics: a relation "the rounded program can take state z to z'" over the same `Prog`/`Expr` as `exec`, with a rounding at each operation
  the C performs: `powi` is `kp_ipow`'s multiplication loop, and a literal n/d is the division n.0/d.0.
- H is evaluated exactly on the rounded states. The theorem says nothing about an energy printed by the program.
- Range: h, w binary64, h in [2^-10, 1], w in [1/4, 4], 2^-20 <= H(z_0) <= 2^20. Narrowing to one fixed (h, w) is an acceptable
  first landing if the statement says so.
- No overflow is a CONCLUSION: every exact intermediate is proved below the overflow threshold, by induction on the energy bound itself.
- Underflow can happen (q or p near 0). Its 2^-1075 terms are carried and absorbed using the lower bound on H(z_0).
- A rounded run EXISTS from every allowed start (proved), so the bound is not vacuous.
- Target: N = 10^6 steps, relative drift at most 1e-8, with an explicit eps(N). Hand count, maximised numerically: 25.6u per
  step, 2.84e-9 at 10^6 steps, worst at h w = 4 (a first-order hand count, not machine-checked).

## A step size for a tolerance (row 8, only with the key `accuracy`)
Input: the keys of `oscillator.json` and `accuracy`, with exactly `w`, `q0`, `p0`, `T`, `tol`, each a fraction or a decimal in
quotes. `w`, `q0`, `p0` become the nearest doubles, and the output names each one that was not a double. `T` and `tol` stay exact.
- Python picks the largest `h = m/2^k`, `1 <= m < 64`, with `1/1024 <= h <= 1`, `h <= T`, `N = floor(T/h) <= 2^45` and
  `N ((h w)^3/12 + 20/2^53) <= tol`. This search is not trusted.
- Row 8: for every rounded run of the pinned program from `(q0, p0)` with these `h` and `w`, every `n` with `n h <= T` and every true
  solution from the same start, the distance at the time `n h` is at most `tol ||(q0, p0)||`, `||(q, p)|| = sqrt((w q)^2 + p^2)`.
- VERIFIED needs all six theorems, and 7a: `choice_ok`, `h_is_double`, `w_is_double`, `accuracy`, `accuracy_not_empty`,
  `text_to_accuracy`. Otherwise UNKNOWN, and the command does not exit with 0.
- `run.c` runs `step.c` with these numbers. It is tested, not proved, and is part of 7b. So is one measured run: an error above the
  proved bound makes 7b TEST FAILED.
- An input outside the range of the theorem is refused with exit 3 and a reason. No value is changed to fit.
- Without the key `accuracy` nothing changes.

## Traps that must fail, each at the named link
sign-flipped potential in L with the old H (2); a wrong equation of motion (1); the do-nothing program (4); explicit Euler (4 and 5);
the two assignments swapped without the temporary (4).

## Quartic oscillator: the step equation has exactly one real solution, for every step size
`H = p^2/2 + w^2 q^2/2 + lam q^4/4`, `rho(m) = m - g(m)`. The program runs `J` iterations of `m = g(m)` from `m = p`
(`lean/QuarticStep.lean`), then `q' = q + h m`, `p' = 2 m - p`. Proved in `lean/QuarticUnique.lean`; 1 to 3 assume only `lam >= 0`:
1. `|m - m'| <= |rho(m) - rho(m')|` for all real `m, m'`;
2. exactly one real `m*` solves `m = g(m)`, and the step `q* = q + h m*`, `p* = 2 m* - p` has exactly the energy `H(q,p)`;
3. for every `J`, `|q' - q*| <= |h| |rho|` and `|p' - p*| <= 2 |rho|`, with `rho` taken after the `J` iterations;
4. for `J = 18`, `0 <= h <= 1/8`, `0 <= lam <= 4`, `0 <= w <= 2`, `H(q,p) <= 2.02`: 3 holds with `2^-55 sqrt(2 H)` for `|rho|`.

The 18 iterations are not claimed to converge outside the range of 4; there, only the equation has one solution.
This is about exact arithmetic. The step is not variational and not symplectic, and nothing is claimed about phase accuracy.
Check: `quartic_unique_check.py` (record beside it). Test on random draws: `tests/test_quartic_unique.py`. Not yet in the pipeline.

## Not claimed in v1
Closeness of q(t) to the true solution (except row 8, at the times `n h`, for one start, `h` and `T`); nonlinear systems (this method does not conserve a general nonlinear energy exactly); a proved C
printer or compiler; novelty. Prior work to cite after reading: Kellison and Appel, "Verified Numerical Methods for
Ordinary Differential Equations" (2022), and the VerifiedLeapfrog repository (Coq, C leapfrog for this same oscillator).

## Done
One Lean theorem whose hypotheses are only the ranges above and "z_k is a rounded run of the pinned program", concluding link 6, printed beside
links 1-5 by one command, with axioms at most propext, Classical.choice, Quot.sound, no sorry, no native_decide.

## Second system: the quartic oscillator
`L = q_dot^2/2 - w^2 q^2/2 - lam q^4/4` with the rule `energy-keeping`, by the same command on `quartic.json`. The step and its 18
iterations are our input, not derived from L. The step is not variational and not symplectic.

| # | Link | Status |
|---|---|---|
| 1, 2, 3 | as above, with `V = w^2 q^2/2 + lam q^4/4` | proved |
| 4 | the program solves the midpoint discrete equations up to a stated defect and a residual at most `2^-55 sqrt(2H)` | proved |
| 5 | exact arithmetic: the energy changes by at most `N 2^-52 H_0` (not zero: the solver stops after 18 iterations) | proved |
| 6 | every operation rounded to nearest: the energy changes by at most `N 2^-47 H_0`, and nothing overflows | proved |
| 7 | the C file does what the program does | tested bit for bit, not proved |

- Pinned program: `quartic-energy-step.json`, in Lean `quarticProg 18` (`lean/QuarticStep.lean`). For any other program link 6 is
  UNKNOWN and no proof is attempted. It also needs Lean to accept that the derived H is the energy of L and the one in the bound.
- Range where links 4 to 6 all hold: `0 < h <= 1/8`, `0 <= lam <= 4`, `1/4 <= w <= 2`, `2^-10 <= H_0 <= 2`, `N <= 2^37`. `h > 0` comes
  from link 4, the lower limits on `w` and `H_0` from link 6. Each row states its own range.
- H is evaluated in exact arithmetic on the computed states. A rounded run exists from every start (proved).
- Traps: the flip `(q,p) -> (q,-p)`, doing nothing, one iteration instead of 18, a wrong `lam` term in the energy, a bound of 0. None
  gets VERIFIED at link 6. The first two keep H, so that would not be false; link 4 is what stops them.
- Not claimed: anything about the phase or the distance to the true solution, or about other steps, systems or ranges.
