# Code audit, second file: properties of an HLLC solver, fixed before it is opened

The target is an HLLC Riemann solver for the Euler equations in C. Nobody on the team has opened it. (True when
published; no longer: see "Changes of 28 December 2026" at the end.) This list is public first. A property added later
is marked **added after opening**. A changed one goes in a dated section at the end.

The target's name is fixed in a file we keep. SHA-256 of that file:
`b4c009f8ba92135dd397203fc0cba54c9ca03db42b03935a01b6767c671d8cd4`.
Version: the last one on its default branch dated before this list reached main. The file also names one second choice,
used only if the first does not fit our reader. We will say so if that happens.

Sources: no source code, book, paper or web page was opened for this list. The formulas are cited from memory, without
equation numbers, and re-derived here from the jump conditions. The method: Toro, Spruce and Speares (1994); Toro,
*Riemann Solvers and Numerical Methods for Fluid Dynamics*, ch. 10; Batten et al. (1997) on speeds and positivity;
Einfeldt et al. (1991).

## Equations

`W = (rho, u, v, p)`: density, normal and transverse velocity, pressure. `U = (rho, rho u, rho v, E)`,
`E = p/(g-1) + rho(u^2+v^2)/2`, `F = (rho u, rho u^2 + p, rho u v, u(E+p))`, `a^2 = g p/rho`, `H = (E+p)/rho`.
Three equations: set v = 0 and drop the third row. Five: a second transverse velocity w gets a row like v's.
**Admissible**: rho > 0, p > 0 on both sides, g > 1, all finite. States that form vacuum, `uR - uL >= 2(aL+aR)/(g-1)`,
are a separate region with its own verdicts. Inputs with p = 0 or vacuum (rho = 0) are not admissible; what the code does
there is reported as a FACT. Reconstruction of the left and right states is not covered.

SL and SR are given numbers, K is L or R, and `mK = rhoK (SK - uK)`. Ask for one speed S* and one pressure p* between the
outer waves, and `F*K - FK = SK (U*K - UK)`. Mass gives rho*K. Momentum gives `p* = pK + mK (S* - uK)`. Equal p* on both
sides gives S*. Energy gives E*K. Each step is linear with one solution:

- `S* = (pR - pL + mL uL - mR uR) / (mL - mR)`
- `rho*K = mK/(SK - S*)`, `v*K = vK`, `E*K = rho*K [EK/rhoK + (S* - uK)(S* + pK/mK)]`
- flux: FL if SL >= 0; FR if SR <= 0; otherwise F*L if S* >= 0, F*R if S* < 0.

p* is the pressure in the jump conditions. The gas law applied to U*K gives another pressure in general.

**Condition G**: `SL < uL`, `SR > uR`, `SL < S* < SR`. The four-region picture needs it. It holds for all admissible
states, vacuum included, if SL <= uL-aL, uR-aR and SR >= uL+aL, uR+aR (proved).
It can fail for SL = uL-aL, SR = uR+aR: g = 5/3, WL = (1,1,0,3/5), WR = (1,1,0,48/5) give SL = 0, S* = -4/5, SR = 5.

## Properties

**FAULT**: any code called HLLC must satisfy it. **FACT**: reported, not called a fault. "All states" means an identity
or inequality for the extracted formula of each path, under that path's condition. A failure needs a witness.
SL, SR and S* are the code's own unless stated. Outside G, a failure of H3, H5 or H7 is a FACT.

- **H1 Physical flux. FAULT.** The code's F(W) equals F above. All admissible W. Decided: all states. Prediction: holds.
- **H2 Equal states. FAULT.** Flux(W,W) = F(W) on each path. All W; on star paths SL < u < SR. Decided: all states.
  Prediction: holds.
- **H3 Right formula in each region. FAULT.** In G, the returned flux is the textbook flux of its region, S* included, for
  the code's SL and SR. At a tie either side is accepted. Decided: all states, per path. Prediction: holds.
- **H4 Jump conditions. FAULT.** `F*K - FK = SK(U*K - UK)` and `F*R - F*L = S*(U*R - U*L)`. Follows from H3, so it gets a
  separate verdict only if H3 fails or is UNKNOWN. The contact jump fails by exactly `p*R - p*L`. If the code estimates
  S* another way, H3 and H4 fail. We then call it a FACT, "other S*", only if a paper older than this list gives that
  estimate, the star formulas are right for the code's S*, and H2, H6 and H7 hold. Prediction: holds.
- **H5 No jump where paths meet. FAULT in G.** At SL = 0, S* = 0 and SR = 0 the two formulas agree. At S* = 0 both are
  (0, p*, 0, 0). Decided: all states on the tie. A failure is shown by the compiled C on both sides of the tie. Outside G
  the textbook flux itself jumps: in the example above it goes from FL to F*R. At SL = S* = 0 it has no limit. Jumps at
  other branch conditions, such as those in the speed estimates, are FACT. Prediction: holds in G.
- **H6 Isolated contact. FAULT.** pL = pR, uL = uR = u, any densities and transverse velocities, SL < u < SR: the flux is
  F(WL) if u >= 0, F(WR) if u <= 0. Decided: all states. Prediction: holds.
- **H7 Mirror. FAULT.** Exchange the sides, flip both u, and use speeds (-SR, -SL): mass, transverse momentum and energy
  flux change sign, normal momentum flux does not. In G. At S* = 0 the two calls may take different star paths; the
  values agree by H5. Same at SL = 0 and SR = 0. Whether the code's speed estimates mirror is a FACT. Decided: all
  states. Prediction: holds.
- **H8 Outer speeds. FAULT at equal states:** SL <= u-a and SR >= u+a. Otherwise a small sound wave leaves the fan, and
  H10 can fail. FACT for unequal states: (i) SL <= uL-aL and SR >= uR+aR; (ii) whether they bound the exact solution's
  speeds. (ii) fails even for min(uL-aL, uR-aR): g = 5/3, WL = (5/3,0,0,1), WR = (380/3,-9/8,0,19/4) has a left
  shock at -2, while SL = -11/8. Decided: all states or witness. Prediction: equal states hold, (i) holds, (ii) fails.
- **H9 Positive star states. FACT.** Star states only. Density: with SL < uL and SR > uR, the star density of the path in
  use is positive; both are positive in G. Internal energy, with d = S*-uK and w = SK-uK: `eK + d pK/(rhoK w) + d^2/2 > 0`.
  This holds for every S* exactly when `w^2 > (g-1) pK/(2 rhoK) = (g-1)/(2g) aK^2`, so |w| >= aK is enough. The pressure
  p* is different. With A = rhoL(uL-SL), B = rhoR(SR-uR): `p* > 0` exactly when `A B (uR-uL) < A pR + B pL`. It can fail
  without vacuum: g = 5/3, (1,-1,0,3/5), (1,1,0,3/5) give p* = -2/5 with internal energy 4/5. We report density, internal
  energy and p* apart. FACT, since the flux is still conservative. Prediction: the first two hold, p* > 0 fails.
- **H10 Small waves on a constant state. FAULT.** A_L, A_R are the derivatives of the flux in UL and UR at equal states.
  Differentiating H2 gives A_L + A_R = A. D = A_L - A_R has real eigenvalues >= 0 on each path. Derivatives of SL and SR
  drop out because U*K = UK there. Outer paths: D = A or -A, so H8 is enough. Path F*L, with SL = u-b, SR = u+c,
  t = (b-u)/b in (0,1], K = (bc+a^2)/(b+c): the eigenvalues are u (contact), u (transverse) and
  `u + tK +- sqrt(a^2(1-t)^2 + t^2 (b^2-a^2)(c^2-a^2)/(b+c)^2)`. F*R is the mirror image. If b, c >= a they are real
  and >= 0. If b = c = a they are |u-a| and |u+a|. If only one of b, c is below a they can be complex. At u = 0 both star
  paths give the same A_L and A_R, and the contact and transverse eigenvalues are 0: no damping there. D may lack a full
  set of eigenvectors (u = 0, b = a < c); that is not a failure. Decided: all states. Prediction: holds.
- **H11 Hyperbolic. FAULT.** The Jacobian of the code's flux has real eigenvalues and a full set of eigenvectors at every
  admissible state. Follows from H1. Proof for every state: the matrix of the eigenvectors of u-a, u, u, u+a has determinant
  +-2a^3/(g-1), never 0, so the double eigenvalue u needs no special case. Prediction: holds.
- **H12 Scaling. FACT.** (rho,p) -> k(rho,p) multiplies the flux by k. (u,v,p) -> (su, sv, s^2 p) multiplies the rows by
  s, s^2, s^2, s^3. All k, s > 0. This finds floors and hidden constants. Decided: all states or witness. Prediction:
  holds, unless there is a floor.
- **H13 No undefined operation. FAULT if reached on the path in use.** Denominators: rho, g-1, mL-mR, SK-S*, SK-uK in
  the energy formula, and SR-SL in case the code averages with it. Equal outer speeds, SL = SR, are included. If SL < uL
  and SR > uR none is 0 on the path in use, even outside G, because SL < 0 <= S* or S* < 0 < SR there, and SL < 0 < SR
  on both star paths. Roots: a, averaged sound speeds, pressure estimates. A division by zero whose result is not used
  (both star states computed first) is a FACT. On the C file each denominator needs a proof that it is not 0 on its
  path, or an exact witness. `h13` in `textbook.py` only samples states; passing samples is TESTED, never VERIFIED.
  Decided: all states or witness. Prediction: holds.
- **H14 Order of the waves. FACT (added to the first draft).** The code's speeds satisfy G for all admissible states. FACT
  because one-sided speeds are a known choice. It decides where H3, H5 and H7 apply. Prediction: unsure.
- **H15 Transverse shift. FAULT (added to the first draft).** v -> v+s on both sides changes the flux to
  (F1, F2, F3 + s F1, F4 + s F3 + s^2 F1/2). Follows from H3; useful when H3 is UNKNOWN. Prediction: holds.

## Decided in advance

- Verdicts: VERIFIED, TESTED, REFUTED, UNKNOWN, as in the first list. A function the reader refuses is "not audited",
  never a pass.
- REFUTED needs an exact admissible state that recomputes on the compiled C, and later a Lean proof. A violation below
  1e-6 relative is not a counterexample. Floating-point behaviour is outside: all statements are over the reals. The
  next section shows what that leaves out.
- A path is one choice at every branch, min, max and abs. Its condition is all those comparisons, in the code's own
  expressions. A path counts as unreachable only if its condition is shown empty; otherwise it is UNKNOWN.
- Conserved or other inputs: we compose with our own map from W and check the code's conversion as part of H1.
- g fixed in the code: every statement is for that g only. No transverse velocity: the three-equation form; H15 is dropped.
- Moving face with speed s: the reference is F - sU, and the region tests compare SL, S*, SR with s.
- States returned instead of fluxes: H3 compares states, and fluxes are formed with F*K = FK + SK(U*K - UK).
- Extra terms (entropy or shock fixes, other gas laws): audited where they are off. Elsewhere H3 is reported as a FACT.

## Floating point

A proof over the reals does not cover rounding. Example: g = 7/5, WL = (1, -1, 0, 5e-32/7), about 7.14e-33 for p, and
WR = (1, 1, 0, 5/7), with SL = min(uL-aL, uR-aR) and SR = max(uL+aL, uR+aR). Then aL = 1e-16, aR = 1, S* is about 2/7 and
the path is F*L. In doubles uL-aL rounds to uL, so mL = 0, rho*L = 0, p/mL is infinite and the energy flux is NaN. The
exact mL is -1e-16 and the exact energy flux is -1.746e-17. We ran this in Python (numpy doubles and exact fractions),
with the formulas above as written, not on any C code. Another way of writing E*K can behave differently.

One probe of the C file is fixed now. WL = (1, -1, 0, 10^(-2k)/g), WR = (1, 1, 0, 1/g), k = 2, 3, ..., 20, so a/|u| on
the left goes from 1e-2 down to 1e-20; g = 7/5, or the code's own g if it is fixed. We print the code's output beside
the exact value of its formulas at the same state, with its own speeds. If it takes conserved variables, rounding E
already loses p for the smallest a; we then say from which k. Label: TESTED. It is reported as a remark, never a FAULT.
The textbook in doubles (`float_probe` in `textbook.py`) gives, for the energy flux:

| a/abs(u) | doubles | exact |
|---|---|---|
| 1e-2 | -1.6717487e-3 | -1.6717487e-3 |
| 1e-8 | -1.7460317e-9 | -1.7460317e-9 |
| 1e-12 | -1.7463808e-13 | -1.7460317e-13 |
| 1e-15 | -1.6653345e-16 | -1.7460317e-16 |
| 1e-16 | NaN | -1.7460317e-17 |
| 1e-20 | NaN | -1.7460317e-21 |

It is NaN at every k from 16 to 20.

## Textbook check

`textbook.py` holds the equations; `test_textbook.py` the tests. **Symbolic**: the derivation; the identities in H2-H7,
H9-H12 and H15; the sufficient condition for G. Signs are then read off by hand from the printed right-hand sides, and
H13 is the short argument above. H1 is the definition. H8 depends on speeds the textbook leaves open. **Exact rational
states**: every property at 60 to 1800 states, no failures, with SL = min(uL-aL, uR-aR), SR = max(uL+aL, uR+aR) or wider.

## Planted mistakes

| Mistake | FAULT properties that fail | FACT properties that fail |
|---|---|---|
| S*: pressure difference has the wrong sign | H3, H4, H5, H10 | none |
| S*: plus for minus in the denominator | H2, H3, H4, H5, H6, H7, H10, H13, H15 | H9, H12 |
| S*: left and right density swapped | H3, H4, H5 | none |
| S*: pressure difference left out | H3, H4, H5, H10 | none |
| S*: 1e-12 added to the denominator | H2, H3, H4, H6, H10 | H12 |
| star energy: p term missing | H3, H4, H5 | none |
| star energy: p of the other side | H3, H4, H5 | H9 |
| star density: not changed by the wave | H3, H4, H5, H10 | none |
| star state: transverse momentum dropped | H2, H3, H4, H5, H6, H10, H15 | none |
| star state: transverse velocity of the other side | H3, H4, H5, H6, H15 | H9 |
| star flux: S* used for SK | H3, H4, H5, H10 | none |
| region: < for > in the S* test | H3, H5, H6, H10 | none |
| region: SR <= 0 test missing | H3, H7, H10 | none |
| region: S* > 0 for S* >= 0 | none | none |
| flux: p missing in the energy flux | H1, H2, H3, H4, H5, H6, H10 | none |
| energy: transverse kinetic energy missing | H1, H2, H3, H4, H6, H10, H11, H15 | H9 |
| energy: g fixed at 7/5 | H1, H2, H3, H4, H6, H10 | none |
| flux: density floor 1e-3 | H1, H2, H3, H4, H5, H6, H10 | H12 |
| sound speed: g missing | H8, H10 | none |
| speeds: max for min in SL | H13, H15 | H9, H12, H14 |
| speeds: SL from the left, SR from the right only | none | H14 |
| speeds: no sound speed, SL = min(uL, uR), SR = max(uL, uR) | H2, H8, H10, H13, H15 | H9, H12, H14 |
| S*: numerator and denominator both with flipped sign | none | none |

An undefined value counts as a failure of the property being tested. Nothing catches `S* > 0` for `S* >= 0`: by H5 it is
the same function. Nothing catches the two flipped signs in S* either: they cancel, so it is the same function too.
Speeds without a sound speed give mL = mR = 0 whenever uL <= uR, so S* divides by zero, also on star paths, where it is
used. H3 does not fail: it applies only in G, which excludes those states. H4, H5 and H7 are tested with speeds we
choose, so they do not see this mistake. One-sided speeds break only a FACT. The 1e-12 is caught in exact arithmetic; at
ordinary densities its effect is below our 1e-6 limit, so on real code it would be a remark there.

## Changes of 28 December 2026, before any formula was seen

**What we knew.** A worker has since opened the file, to list its C constructs and count its paths. The changes below
were made knowing that list and those counts, and no formula. They were written by someone who has not opened the file
or the list and worked from a short brief: single precision with some double intermediates; inputs (rho, two velocities,
p), a direction 0 or 1 and a sampling position x/t; g fixed at compile time; floors on density, velocity and pressure;
an adaptive speed estimate; a separate route for vacuum, tested first. Paths, counted by hand and not measured: 3653 =
224 x 16 (speed estimator x sampler) + 3 x 23 (vacuum test x vacuum solution). The factoring is ours.

The text above is unchanged, except for the pointer in its first paragraph. Where the two disagree, this section holds.
**(+)** marks a point we added because the rule was wrong or incomplete without it.

### Rules

**1. Build.** *New.* Verdicts are for the main build only: its own makefile and flags, g = 5/3, adaptive estimate on,
floors 1e-6.

**2. Pieces.** *Replaces "each path of the whole function" as the unit we read.* The reader handles 256 paths, so we
read four pieces: speed estimator, sampler, vacuum test, vacuum solution.

- **Sampler.** SL and SR are free symbols. S* is not: it is the code's own formula, with its SL and SR replaced by the
  same symbols. With S* free, the correct textbook fails H2, H3, H4, H5 at S* = 0, and H7, so also H6 and H10, which
  contain H2 **(+: H2, H3, H10)**. H7 fails only if the mirrored call gets an unrelated S*; H12 and H15 hold (PROVED
  with sympy, `free_sstar`).
- On every estimator path we check that nothing else of the estimator (pressure estimate, q factors) stays in S*. If
  something does, those properties need the full product of paths; otherwise they are UNKNOWN.
- VERIFIED with free speeds holds for the code only where the side conditions used (G, or SL < u < SR) are shown for the
  code's own speeds, and at the states the sampler receives, that is after any floor **(+)**. REFUTED with free speeds
  counts only if the witness, given as a pair of states W, fails when run through the code's entry function. Otherwise
  UNKNOWN.
- H2 needs SL < u < SR on star paths: from H8. H10 = sampler with free speeds + b, c of the estimator at equal states +
  continuity of SL and SR there (next part).
- H8 is read on the estimator alone. **(+)** H14 is not: it contains S*, so it needs the estimator with the S* formula.
  Only the sufficient condition under G can be read on the estimator alone. H13 is read on both: the sampler's
  denominators need SL < uL and SR > uR from the estimator.
- **(+)** H12 needs speeds that do not change with k and scale with s; H15 needs speeds that do not depend on v. Both
  are checked on the estimator. H7 with free speeds says nothing about whether the speeds mirror, as before.
- **Joining.** (i) The wrapper is read and each recorded argument is compared by name and position. (ii) The composed
  pieces must equal the compiled entry function bit for bit, with every path of every piece hit, except paths shown
  empty. (iii) We plant swaps: SL/SR, left/right, wrong direction, S* in place of SR, sampling position replaced. A plant
  missed by both (i) and (ii) blocks the audit. **(+)** The states of (ii) must have different normal and transverse
  velocities, both directions, and sampling positions other than 0; otherwise some of these swaps change nothing.

**3. Direction.** *New.* Read with 0 and with 1. If the second table is the first with the two velocities exchanged in
the inputs **and the two momentum rows exchanged in the output (+)**, we judge once; if not, twice. Both are compiled.
Other values: not audited.

**4. Sampling position.** *Replaces "Moving face with speed s" for this file.* It is x/t, not a moving face, so F - sU
does not apply. It is 0 for the properties and a symbol for the join check. Other values: not audited.

**5. Constants.** *Adds to "g fixed in the code".* g and everything computed from it, exponents included, are read as
exact rationals. The rounding of a stored constant is a remark. The bit-for-bit test uses a second reading, with
rounding. We keep both. **(+)** The second reading rounds after every operation, in the C type of that operation, not only
at stores: `float * double` is computed in double. It uses the same math library for powers and roots. A flag that lets
the compiler fuse or reorder operations is reported; the second reading must then do the same
operations as the compiled code, or the test does not pass.

**6. When a witness counts on float C.** *Replaces "A violation below 1e-6 relative is not a counterexample".* The inputs
are exact floats. Per output row:

- `D = |formula - textbook|`, exact
- `S = |FL| + |FR| + max(|SL|,|SR|) (|UL| + |UR|)` in that row
- `R = max(|C - formula|, 2^-24 S)`
- it counts if `D > 0` and `D >= 100 R`.

R has a floor because |C - formula| can be 0 by luck. D > 0 is asked because a row of zeros gives D = R = 0. If a row
counts, |C - textbook| >= 0.99 D: the compiled code shows the mistake. If none counts, the verdict for the C is UNKNOWN,
with the exact difference in the formula beside it. Never VERIFIED.

- **Vacuum route.** It has no SL, SR. We use the largest size among the exact wave speeds uL-aL, uL+2aL/(g-1),
  uR-2aR/(g-1), uR+aR. With one side vacuum, only the two speeds of the gas side, and U = F = 0 on the empty side. With
  both, the flux is exactly 0 and S = 0, so a nonzero formula counts when the C reproduces it to D/100. **(+)** If the code
  and the exact condition disagree about vacuum, we take the largest size over both sets of speeds.
- **Inequalities (H8, H9, H14).** The amount of the violation replaces D, and S is the sum of the sizes of the terms
  compared. **(+)** The C value of a quantity that is not an output comes from the second reading of rule 5, once that
  reading is bit for bit right. A strict inequality that fails only by equality has D = 0 and does not count.
- **H13.** An exact zero denominator in the formula, and the C gives inf or NaN or a value off by this rule; otherwise
  "formula only". **(+)** The formula has no value there, so here `D = |C - textbook|` and `R = 2^-24 S`.
  **Corrected 29 December 2026, still before any formula was seen:** this needs a textbook value, and outside G the
  textbook can divide by zero at the same state (mL = mR with SL < 0 < SR). If the textbook has no value there either,
  only inf or NaN from the C counts; a finite value is "formula only". **(+)** A power of a negative number counts as
  undefined if the exponent as stored is not whole. **Corrected 29 December 2026, still before any formula was seen:**
  2/(g-1) is 3 for g = 5/3 but may not be exactly 3 in float, depending on how it is computed. With g stored as float it
  is 3.0000002; computed in double and then stored as float it is exactly 3. `powf` of a negative number gives NaN when
  the stored exponent is not whole. inf or NaN where the exact formula has a value is rounding: a remark.
- **H5.** *Replaces the tie check up to 2^-29 away, which float cannot represent near 1.* Two neighbouring floats x0, x1
  on the two sides of the tie; formula A holds at x0 and B at x1. It counts if
  `|B(x1) - A(x0)| > 100 R + |A(x1) - A(x0)| + |B(x1) - B(x0)|`. **(+)** At each point the exact path and the path of the C
  must be the same. If they are not for neighbours, we take the closest pair for which they are.
- **(+)** Irrational values (a, powers) are enclosed between two fractions; D is then rounded down and R up.

`witness.py` has these rules, `test_witness.py` the tests. TESTED on the textbook in float32: no counted witness in 2000
star states and 1500 vacuum states. The largest |C - formula| there was 3.4 and 4.4 times 2^-24 S, so 100 R leaves room.
With g rounded to float the formula differs from the textbook, and that never counts. Every planted mistake that H3 sees
is counted, except the 1e-12 one.

**7. Floors.** *Adds to H12 and H1.* Floors keep the verdict the list gives. Where a floor is the only cause we give
both: REFUTED as listed, with the region it affects, and the verdict where no floor acts.

**8. Powers.** *New.* With g = 5/3 the exponents are rational, so powers are algebraic. A power may also be treated as a
free positive symbol: VERIFIED that way is a proof; a failure found that way is not a witness. A path that stays undecided
is UNKNOWN, never dropped.

**9. Rounding probe.** *Changes the probe above.* It runs in float with the makefile's flags. We expect trouble near
a/|u| = 1e-8 instead of 1e-16. In float uL-aL = -1-a rounds to -1 once a is at most 2^-24, about 6e-8, so k = 8
is the first; it comes later if the code keeps the speeds in double. The textbook in float32 gives NaN for k = 8, ...,
20. For k = 19, 20 the left pressure is subnormal in float: those rows are labelled. In the main build the pressure is
6e-5 at k = 2 and 6e-7 at k = 3, so the floor 1e-6 acts for every k >= 3 and the probe may show the floor and not
rounding. So we also run it in the build without floors, labelled as that build: TESTED, a remark only. The probe states
do not form vacuum: uR - uL = 2, and the limit is 3(1 + 10^-k).

**(+) 10. Which list applies.** The exact vacuum condition decides, not the route the code takes. A state that does not
form vacuum but is sent to the vacuum route is judged by H3 (and V5 shows it); one that forms vacuum but is sent to the
HLLC route is judged by V1.

### What H10 needs from the speeds

H10 says that derivatives of SL and SR drop out. This is the exact condition.

**Proposition (PROVED).** Let Phi(UL, UR, s) be the flux of one path, with s = (SL, SR) free, and let s0 be the speeds at
the equal state U, with SL < u < SR on a star path. If the code's speeds are **continuous** at (U, U), the flux with the
code's speeds is differentiable there, with derivatives A_L(s0), A_R(s0) taken at fixed speeds. No Lipschitz bound and
no derivative of the speeds is needed.

*Proof.* On a star path the denominators mL - mR = rho (SL - SR), SK - S* and SK - u are not 0 at (U, U, s0). So Phi is a
rational function without a pole near that point, and its second derivatives in the states are bounded for all s near s0.
For those s, Phi(U, U, s) = F(U) by H2. Hence `Phi(U+h, U+k, s) = F(U) + A_L(s) h + A_R(s) k + O(|h|^2 + |k|^2)`,
with one constant for all s near s0. Put in the code's speeds: they tend to s0, and A_L, A_R are continuous in s, so
replacing A_L(s) by A_L(s0) costs o(|h| + |k|). On outer paths the speeds do not enter.

**Weakest condition.** Since A_L + A_R = A for every s, the cost is exactly (A_L(s) - A_L(s0))(h - k). So for speeds that
stay near a compact part of SL < u < SR, the flux has the derivatives A_L(s0), A_R(s0) if and only if
`(A_L(s(h,k)) - A_L(s0))(h - k) = o(|h| + |k|)`. Continuity gives this. For the code we check continuity.

- **A branch in the estimator** whose two sides agree at the tie is continuous: nothing more to check, even if the
  one-sided derivatives differ or are infinite.
- **Speeds that jump** at equal states: the flux is still Lipschitz there, but in general has no derivative. Each limit pair
  (b, c) gives its own A_L, A_R, and we judge H10 for each pair. For waves with h = k nothing changes.
- **Ties of the sampler.** At u = 0 both star paths have the same derivatives. At SL = 0 or SR = 0 the star path and the
  outer path have the same derivatives (PROVED with sympy, `prove_h10_ties`). SL = S* = 0 together would need b = 0, which
  H8 excludes.
- **Floors** must not act near the state.

TESTED: with SL = -1-e, SR = 2+e for a wave of size e^2 (continuous, not Lipschitz) the error goes from 0.04 to 5e-5 on
F*L, and from 0.08 to 1e-4 on F*R, for e from 1e-1 to 1e-4. With SL jumping from -1 to -2 it stays near 0.3.

### Vacuum: the exact solution

From theory. The result is the known one (Toro, ch. 4, from memory); each step is derived here.

**No shock borders a vacuum.** Take gas (rho, u, p) on one side and nothing on the other. Mass: rho (u - S) = 0, so u = S.
Momentum: rho u (u - S) + p = 0, so p = 0. So the gas must thin out through a rarefaction.

**Left gas, vacuum on the right.** In a left fan p/rho^g, v and u + 2a/(g-1) are constant, and u - a = xi, where xi = x/t.
Two linear equations for u and a give

- `a = (2 aL + (g-1)(uL - xi))/(g+1)`, `u = xi + a`
- `rho = rhoL (a/aL)^(2/(g-1))`, `p = pL (a/aL)^(2g/(g-1))`, `v = vL`.

The fan starts at its head, xi = uL - aL, where a = aL, and ends where a = 0: at `xi = uL + 2aL/(g-1)`, the vacuum edge.
**Right gas, vacuum on the left**: the mirror image. `a = (2 aR - (g-1)(uR - xi))/(g+1)`, `u = xi - a`, v = vR, head
uR + aR, edge uR - 2aR/(g-1).

**Two gases.** Both fans fit with vacuum between them exactly when the left edge is not past the right edge:
`uL + 2aL/(g-1) <= uR - 2aR/(g-1)`, that is `uR - uL >= 2(aL+aR)/(g-1)`.

**Flux at x/t = 0.** Left head >= 0: FL. Otherwise left edge > 0: F of the left fan at xi = 0. Right head <= 0: FR.
Otherwise right edge < 0: F of the right fan at xi = 0. Otherwise, and for two empty sides: 0. An empty side has no waves.
In the left fan at xi = 0, u = a = (2 aL + (g-1) uL)/(g+1), and the transverse momentum flux is rho u vL.

For g = 5/3 the exponents are 3 and 5, for g = 7/5 they are 5 and 7. So the flux is an exact rational number if aL and aR
are. For other g the code keeps the powers and uses floating point; it refuses to do so silently in exact arithmetic.

PROVED with sympy for every g (`prove_vacuum`): inside both fans the self-similar Euler equations hold, and entropy and
the Riemann invariant are constant. TESTED at 60 or 150 exact states each, no failures: the same with exact derivatives; continuity at head and edge; mirror; and conservation over a box, `F(0) = FL + X UL - integral of U from
-X to 0`, where the integral is exact because U is a polynomial in xi. The box is also tested in doubles for g = 25/16, 1.1,
3.7. Not proved here: that this is the only weak solution.

### V1 to V5

All five: **added after the file was opened for its constructs, before any formula was seen.** *They replace "a separate
region with its own verdicts" by stated properties.*

- **V1 Vacuum flux.** The flux is the exact vacuum flux at x/t = 0. **FAULT** for vacuum that forms between two admissible
  states. If it fails, we may call it a FACT, "other vacuum treatment", only if a paper older than this list gives that
  treatment and V2 and V3 hold. **FACT** for inputs with rho = 0. Decided: all states, per path. Prediction: holds.
- **V2 Mirror. FAULT for admissible states.** H7 on the vacuum route. Decided: all states. Prediction: holds.
- **V3 No undefined operation on the path in use. FAULT for admissible states.** Denominators, roots, and powers of
  negative numbers (rule 6). Decided: all states or witness. Prediction: holds.
- **V4 Agreement with the star flux at the border. FACT.** At `uR - uL = 2(aL+aR)/(g-1)` the vacuum flux equals the HLLC
  flux. HLLC is not exact there, so this fails for the textbook too: g = 5/3, WL = (1,-3,0,3/5), WR = (1,3,0,3/5) give the
  exact flux (0,0,0,0) and the HLLC flux (0,-12/5,0,0). We report the size of the jump. Prediction: fails.
- **V5 Vacuum test. FACT.** The code's test equals the condition above. If not: the region where it differs and the flux
  returned there. A floor on the sound speed or density can cause this. Prediction: holds.

### Planted vacuum mistakes

The independent checks do not use the formula being tested: the Euler equations in the fan, the invariants, continuity, and
the box.

| Mistake | V properties that fail | independent checks that fail |
|---|---|---|
| fan: formula of the other side | V1, V1 at rho = 0 | equations, invariants, continuity, box |
| fan: wrong sign of a in the sound speed | V1, V1 at rho = 0 | invariants, continuity, box |
| fan: wrong sign of a in the velocity | V1, V1 at rho = 0 | equations, invariants, continuity, box |
| fan: wrong sign of a in the velocity, right side only | V1, V1 at rho = 0, V2 | equations, invariants, continuity, box |
| fan: g-1 for g+1 | V1, V1 at rho = 0 | equations, invariants, continuity, box |
| fan: transverse velocity of the other side | V1, V1 at rho = 0 | invariants, continuity, box |
| fan: exponent of rho used for p | V1, V1 at rho = 0 | equations, invariants, box |
| edge: factor 2 missing | V1, V1 at rho = 0 | equations, invariants, continuity, box |
| fan test missing: the gas up to the vacuum edge | V1, V1 at rho = 0 | equations, continuity, box |
| head test missing: the fan beyond its head | V1, V1 at rho = 0 | continuity, box |
| vacuum test: factor 2 missing | V5 | none |
| vacuum test: > for >= | V1, V5 | none |

A vacuum test without its factor 2 fires too early. V1 does not see it, because those states do not form vacuum: H3 judges
them. None of these mistakes breaks V3 in exact arithmetic. In float the wrong sign in the sound speed does: it takes a
power of a negative number.

### Running the tests

CI does not run these tests: it runs `tests/`, and nothing there reaches this directory. By hand, from the top of the
repository:

    uv run --with sympy==1.13.3 pytest -q research/code-audit/hllc
    uv run --with sympy==1.13.3 python research/code-audit/hllc/textbook.py
