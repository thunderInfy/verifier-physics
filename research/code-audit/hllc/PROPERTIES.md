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
Einfeldt et al. (1991). (Slides, a thesis and two web pages were opened on 29 December 2026 for "Accepted speeds", and only
for that.)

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
  (Added 29 December 2026, still before any formula was seen: a witness needs the speeds the compiled code computed, by
  point 5 of "Our reading at the witness" in rule 6.)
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
- **H13 No undefined operation. FAULT if reached on the path in use.** (States that form vacuum: V3.) Denominators: rho, g-1, mL-mR, SK-S*, SK-uK in
  the energy formula, and SR-SL in case the code averages with it. Equal outer speeds, SL = SR, are included. If SL < uL
  and SR > uR none is 0 on the path in use, even outside G, because SL < 0 <= S* or S* < 0 < SR there, and SL < 0 < SR
  on both star paths. Roots: a, averaged sound speeds, pressure estimates. A division by zero whose result is not used
  (both star states computed first) is a FACT. On the C file each denominator needs a proof that it is not 0 on its
  path, or an exact witness. `h13` in `textbook.py` only samples states; passing samples is TESTED, never VERIFIED.
  Decided: all states or witness. Prediction: holds.
  **Added 31 December 2026, before its code: a search for exact zeros.** Drawn states almost never make a divisor exactly 0.
  So for each divisor on the path in use we also solve "divisor = 0" with the code's own formulas:
  - The states are small families: rhoL = 1, rhoR = 1, 4 or 1/4 (so that averages weighted with sqrt(rho) stay rational),
    pR/pL = 1, 4 or 1/4, uL and uR = u0 -+ 1 or u0 +- 1 with u0 = 0 or 1/2, transverse velocities 0 or -1/4 and 3/4. The one
    unknown is pL. It runs over half powers of two; between two neighbours on the same path where a divisor changes its sign
    the zero is found by halving. A divisor may be any one that the path needs, in the estimator or after it. No estimate is
    named, and none is looked for.
  - The numerical zero is only a guess. It is read as a fraction with a small denominator, and rho and p of both sides are
    multiplied by the odd part of that denominator, and by its square (which keeps a rational sqrt(rho) rational), so that all
    inputs are floats without rounding. The state counts as a zero only if the exact view of the code's formula gives exactly 0
    there. A value near 0 does not count, however small.
  - "Exactly 0" is decided with sums c1 sqrt(d1) + c2 sqrt(d2) + ..., where the c are rational and the d different whole numbers
    without a square factor. Such a sum is 0 only if every c is 0, since these roots are independent over the rationals. So a
    file that squares its rounded-looking `a = sqrt(g p / rho)` again is read like one that uses a^2. Enclosures alone cannot
    do this: around an irrational root they never close on 0. The searches of rule 6 ask the same arithmetic at a state where
    their enclosures do not decide.
  - Then it goes the way of every other state: rule 6, with both builds and the exception flags, decides.
  - Finding none proves nothing. Not covered: a zero that the divisor touches without changing its sign, two zeros between
    neighbours, a zero at the border of a path, unequal states outside the families, and a zero whose pressure is not a
    fraction with a denominator up to 4096. If the formula takes the root of a sum that is itself irrational, or another power
    that is not rational, nothing is decided and the state is not counted either.
  - **A zero is not always a mistake in the code.** Some accepted estimates have such states themselves: with the Roe average,
    rhoL = rhoR and uR = -uL = c give SL = uL and SR = uR, and S* is 0/0. H13 says FAULT all the same, since the compiled function
    returns NaN for admissible inputs. The row then says what the textbook formula of the matched estimate gives at that state:
    no value either (the estimate has this gap, it is not a coding mistake), or a value, or that no accepted estimate matched.
    The textbook is computed to 60 digits, so "no value" there means mL - mR = 0 to 40 digits.
  - H12 and H15 compare two states, and an undefined value counts as a failure there (rule 6). So the states found are also
    given to these two searches. Such a witness says that the flux has no value, not that scaling or the shift changes it, and
    its row says so.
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

The text above is unchanged, except for the pointer in its first paragraph and the dated note in H8. Where the two disagree,
this section holds.
**(+)** marks a point we added because the rule was wrong or incomplete without it.

### Rules

**1. Build.** *New.* Verdicts are for the main build only: its own makefile and flags, g = 5/3, adaptive estimate on,
floors 1e-6. **Added 29 December 2026, still before any formula was seen.** The second build of rule 6 gets no verdict
of its own. It can only keep a witness from counting or block the audit. The copy in double (rules 5 and 6) gets none either.
It can do the same two things, and without it a verdict that needs it is UNKNOWN.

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
- **Joining.** **Corrected 29 December 2026, still before any formula was seen.** The rule said:

  > (i) The wrapper is read and each recorded argument is compared by name and position. (ii) The composed pieces must
  > equal the compiled entry function bit for bit, with every path of every piece hit, except paths shown empty. (iii) We
  > plant swaps: SL/SR, left/right, wrong direction, S* in place of SR, sampling position replaced. A plant missed by both
  > (i) and (ii) blocks the audit. **(+)** The states of (ii) must have different normal and transverse velocities, both
  > directions, and sampling positions other than 0; otherwise some of these swaps change nothing.

  Its (ii) cannot find a fault in the code: pieces read from a faulty file and joined as that file joins them agree with
  that file. And no part of it sees a swap inside a piece. The corrected rule is in "Joining the pieces" below.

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

**Added 29 December 2026, still before any formula was seen.** For the bit-for-bit test, here and in "Joining the pieces":

- The test is also run with the audited build's exact command, plus only what a shared library needs. It must pass there
  too. The compiler version is recorded.
- Inputs where our reading meets inf or NaN are skipped and counted, and the verdict prints the count. If our reading is
  finite and the compiled C gives inf or NaN, that is a mismatch, and the test does not pass. Either zero is accepted
  (+0 = -0). **Corrected 29 December 2026, still before any formula was seen:** the rule said "Inputs where either side
  meets inf or NaN are skipped", which would hide a wrong reading where only the C gives inf or NaN.
- A skipped input confirms nothing. It does not count as a hit of its path, and the second reading gives no C value there
  for rule 6. This is about our reading only. A witness is judged by rule 6 and is not an input of this test: under H13,
  inf or NaN from the C can still confirm it, as that rule says. **Added 29 December 2026, still before any
  formula was seen:** our reading is compared with the C at the witness too, inf and NaN included, by "Our reading at the
  witness" in rule 6.
- **The test is also run in double.** **Added 29 December 2026, still before any formula was seen.** The test is run a
  third time, on the copy of the source in double described in point 3 of "Our reading at the witness" (rule 6), with our
  second reading also carried out in double, on the same inputs. It must pass there too, with the same treatment of inf, NaN
  and zero. A mismatch blocks the audit until it is explained. Why: a term that float loses at ordinary inputs passes the
  float test everywhere. Then not only a FAULT but also a VERIFIED would be about the wrong formula. Example: a function
  computes SL = `(u - a) + 1e12f*((1.0f + 1e-12f*a) - 1.0f)` and returns `u*u` if SL > 0, and `u*u - SL` otherwise. We
  misread SL as `u - a`. The output of the function then has no mismatch in float on 20,000 inputs, and 12,846 in double
  (gcc 13.3, -O2). At the other inputs the output hides SL. (**Corrected 29 December 2026, still before any formula was
  seen:** the counts were given as if they were for SL itself.)
  - *Paths.* An input that hits an equality branch in float often misses it in double. So inputs are also drawn for the
    reading in double, besides the float inputs. A path hit in float but not in double does not block; the report prints "not
    checked in double" for it. Only a mismatch blocks. The demand that every path is hit stays for float only.
  - *Same reading.* The reading in double is the same second reading with its types changed: each operation in double, each
    constant from its exact decimal. The double source is not read again, because that would check another reading than the
    one the verdict uses.
  - *The conversion* of the source works on the tokens after preprocessing, so constants from headers and `-D` are covered. A
    float function with no known double version stops the conversion, and the report names it. Then what needed the check in
    double is UNKNOWN: every VERIFIED about the C, and every witness.
  - In "Joining the pieces" this third run belongs to (ii-a). The comparison of (ii-b) stays in float. A mismatch there is a
    fault in the code, and does not block the audit, only if (ii-a) passes at that same state, in float and in double.
    (**Corrected 29 December 2026, still before any formula was seen:** the condition was missing. See (ii-b).)

**6. When a witness counts on float C.** *Replaces "A violation below 1e-6 relative is not a counterexample".* The inputs
are exact floats. Per output row:

- `D = |formula - textbook|`, exact
- `S = |FL| + |FR| + max(|SL|,|SR|) (|UL| + |UR|)` in that row
- `R = max(|C - formula|, 2^-24 S)`
- it counts if `D > 0` and `D >= 100 R`.

R has a floor because |C - formula| can be 0 by luck. D > 0 is asked because a row of zeros gives D = R = 0. If a row
counts, |C - textbook| >= 0.99 D: the compiled code shows the mistake. If none counts, the verdict for the C is UNKNOWN,
with the exact difference in the formula beside it. Never VERIFIED.

**Our reading at the witness.** **Added 29 December 2026, still before any formula was seen.** The states of the bit-for-bit
test are not the states of the witnesses, so a wrong reading could be hidden there. Before a state is used as a witness, for
any property, our rounded reading (the second reading of rule 5) is compared with the compiled C at that state.

*The IEEE build* is the audited build plus `-fno-finite-math-only` and `-fsigned-zeros`, both after the audited flags,
because the last one wins. It is the audited build itself only if that build neither assumes finite math nor has
`-fno-signed-zeros`, alone or through a flag that implies it, such as `-ffast-math`. *The same output* means the same bits
(either zero is accepted), or inf or NaN in both.

*The flags of the two builds.* The audited build has the flags that the mapping gives under "build". Without them it has
`-O2 -ffp-contract=off -fno-builtin-pow -fno-builtin-powf -fno-strict-aliasing -w` and then the mapping's `cflags`. The IEEE
build has the same flags and then the two above. *Contraction* of a product and a sum into one operation (FMA) is off in both: of
the flags for it the mapping may only give `-ffp-contract=off`, and `-ffp-contract=fast`, `-Ofast`, `-ffast-math`, `-mfma` and
`-march=...` are refused. If "build" does not say `-ffp-contract=off`, gcc may allow contraction, but on x86-64 it has no
instruction for it without `-mfma` or `-march`, so none is made. This last step does not hold on machines where FMA is part of the
basic instructions, such as ARM64: there the mapping must say `-ffp-contract=off`.

1. *Our reading meets no inf or NaN at any step.* The audited build must give the same bits (either zero is accepted).
   Otherwise the audit is blocked until the difference is explained. If the IEEE build gives inf or NaN there, the witness
   does not count: UNKNOWN, both outputs reported.
2. *Our reading meets inf or NaN at some step.* It is carried on to the outputs by the IEEE rules.
   - If our tool cannot do that: UNKNOWN. The audit is not blocked.
   - `fminf` and `fmaxf` of +0 and -0 may return either zero. If our reading divides by such a zero and the outputs depend on
     which one it is: UNKNOWN. The audit is not blocked.
   - The IEEE build must give the same output as our reading. Otherwise the audit is blocked. We compare with this build
     because the audited flags let the compiler assume that inf and NaN never occur and ignore the sign of a zero, so
     there the audited build may differ without any misreading.
   - Then the audited build must give the same output as the IEEE build, also where both are finite. Otherwise the witness
     does not count: UNKNOWN, both outputs reported.
3. *The same check in double, for every witness.* Double is compared with double everywhere, never with float: in double the
   witness may take another path.
   - The copy: in the tokens of the source after preprocessing, `float` is replaced by `double`, the `f` is taken off
     constants, and each float math function is replaced by its double version. Nothing else is changed. It is compiled with
     the flags of the IEEE build. If a float function has no known double version, there is no copy: UNKNOWN, and the report
     names the function.
   - Our reading in double is the second reading of rule 5 with its types changed: each operation in double, each constant
     from its exact decimal. The copy is not read again.
   - At the same input floats the two must give the same output. For H8, H9 and H14, and any other case of point 5, the
     values that point 5 names must be the same too. Otherwise the witness does not count: UNKNOWN. The audit is not blocked.
   - If our reading in double meets inf or NaN, it is carried on as in point 2, and the first two cases there are UNKNOWN
     here too.
   - This finds a term that we overlooked and that float loses, by rounding, underflow or overflow, at run time or in the
     compiler. A term that double loses too is not found.
4. *A witness for "undefined" (H13, V3) also needs the IEEE exception flags*, whether the output is inf, NaN, or finite and
   off by the rule. A small C driver clears them just before the call and reads them just after (`feclearexcept`,
   `fetestexcept`); in Python, converting the arguments can raise flags. In both builds DIVBYZERO or INVALID must be raised,
   and neither OVERFLOW nor UNDERFLOW. Otherwise UNKNOWN. For finite inputs and without overflow or division by zero, the
   first inf or NaN can only come from an operation that is undefined at finite operands.
   - The flags are an extra condition, not a proof. They do not say which operation raised them, and INVALID also comes
     from a cast of a too large float to int. Our reading must still have the exact zero denominator, or the undefined root
     or power, on its path.
   - A constant that becomes 0 or inf when compiled leaves no flag. If one is on the path: UNKNOWN.
   - INEXACT is printed, not required. If it is absent, nothing was rounded at run time. That does not show that the zero is
     exact: the compiler rounds constants, and sums of constants, without a flag.
   - If the output is finite, that the C used the undefined operation rests on our reading. The report says so.
5. *Whatever a verdict is computed from is compared with the C.* Some values never reach the output: at equal states with
   u > a the flux is FL whatever SL is. We know three such cases, H8, H9 and H14; whoever writes the judge lists any others.
   There the speeds, or the star values, are taken as the compiled code computed them at the witness. They must be the same
   as in our second reading, with "the same" as defined above for outputs: the same bits (either zero is accepted), or inf
   or NaN in both. Otherwise the audit is blocked. (**Corrected 29 December 2026, still before any formula was seen:** the
   rule asked for the same bits, so two NaNs with different bits would have blocked the audit.)
   - They come from a direct call of the estimator, if it is a function of its own, or from a copy of the source that stores
     them, compiled with the audited command. If neither is possible: UNKNOWN.
   - The copy may only have added lines (checked by a diff). Its outputs must be the same, by the same definition, as those of
     the audited build at the witness and on the inputs of rule 5. Equal outputs cannot show that the stored value is the
     original one, exactly at the states where it is not used. That rests on the added lines and the same flags.
   - The values are compared in double too, because the outputs do not show SL at a supersonic equal state in double either.
     With the function of the example in rule 5 and the same misreading of SL, at u = 3, a = 1, the output `u*u` is 9 in
     both, but SL is 2 in our reading and 3.00009 in the double source. So for H8, H9 and H14 the values stored by the double
     copy of point 3, with the same added lines (or returned by its estimator, called directly), are compared with our reading
     in double. A difference there means UNKNOWN. The audit is not blocked.
   - `C_margin` of `inequality` is computed from the values of the audited build, never from those in double.
6. The remark "rounding" (inf or NaN from the C where the exact formula has a value) is made only after 1 and 2 have passed.

What stays open: a term that we overlooked and that double loses too. For REFUTED this is about the witness: with
`x/(d + (1.0f + 1e-20f))` read as `x/(d + 1)`, d = -1 passes every check. Every REFUTED says "an overlooked term lost to
rounding in double is not excluded". A VERIFIED is about our reading. The bit-for-bit test compares that reading with the C
only at the inputs tried, so a term that double loses at every one of them is not found. On a path "not checked in double",
a term that float loses at every input tried is not found either.

- **Vacuum route.** It has no SL, SR. We use the largest size among the exact wave speeds uL-aL, uL+2aL/(g-1),
  uR-2aR/(g-1), uR+aR. With one side vacuum, only the two speeds of the gas side, and U = F = 0 on the empty side. With
  both, the flux is exactly 0 and S = 0, so a nonzero formula counts when the C reproduces it to D/100. **(+)** If the code
  and the exact condition disagree about vacuum, we take the largest size over both sets of speeds.
- **Inequalities (H8, H9, H14).** The amount of the violation replaces D, and S is the sum of the sizes of the terms
  compared. **(+)** The C value of a quantity that is not an output is the one the compiled code computed, by point 5 of "Our
  reading at the witness". **Changed 29 December 2026, still before any formula was seen:** it was taken from the second
  reading of rule 5. A strict inequality that fails only by equality has D = 0 and does not count.
- **H13.** An exact zero denominator in the formula, and the C gives inf or NaN or a value off by this rule; otherwise
  "formula only". **(+)** The formula has no value there, so here `D = |C - textbook|` and `R = 2^-24 S`.
  **Corrected 29 December 2026, still before any formula was seen:** this needs a textbook value, and outside G the
  textbook can divide by zero at the same state (mL = mR with SL < 0 < SR). If the textbook has no value there either,
  only inf or NaN from the C counts; a finite value is "formula only". **(+)** A power of a negative number counts as
  undefined if the exponent as stored is not whole. **Corrected 29 December 2026, still before any formula was seen:**
  2/(g-1) is 3 for g = 5/3 but may not be exactly 3 in float, depending on how it is computed. With g stored as float it
  is 3.0000002; computed in double and then stored as float it is exactly 3. `powf` of a negative number gives NaN when
  the stored exponent is not whole. inf or NaN where the exact formula has a value is rounding: a remark, but only
  after "Our reading at the witness" above (added 29 December 2026).
  **Added 29 December 2026, still before any formula was seen.** `-ffinite-math-only` lets the compiler assume that inf and
  NaN never occur. If the audited build uses it, or a flag that implies it, such as `-ffast-math`:
  - inf or NaN from the C confirms an exact zero denominator, or an undefined power (V3), only by "Our reading at the
    witness" above: the audited build and the IEEE build give the same output, and the flags of point 4 are right.
  - If both values are finite and the same, the rule above applies, with the same flags. If they differ: UNKNOWN.
    **Changed 29 December 2026, still before any formula was seen:** this rule was written here for H13 and V3 only,
    with a second build that kept `-fno-signed-zeros`.

  In every build, no verdict rests on a test for inf or NaN inside the compiled C, or on the sign of a zero
  (`-fno-signed-zeros`).
- **H5.** *Replaces the tie check up to 2^-29 away, which float cannot represent near 1.* Two neighbouring floats x0, x1
  on the two sides of the tie; formula A holds at x0 and B at x1. It counts if
  `|B(x1) - A(x0)| > 100 R + |A(x1) - A(x0)| + |B(x1) - B(x0)|`. **(+)** At each point the exact path and the path of the C
  must be the same. If they are not for neighbours, we take the closest pair for which they are.
- **(+)** Irrational values (a, powers) are enclosed between two fractions; D is then rounded down and R up.

`witness.py` has these rules, `test_witness.py` the tests. (Added 29 December 2026: except the comparison of two builds
in rule 6. `undefined` judges one output of one build, so it is called once for each. "Our reading at the witness" is not
in `witness.py` either. Its callers check first: the bit-for-bit test of rule 5, the run in double included, before anything
else; points 1 to 3 before `row`, `rows`, `counts`, `undefined`, `inequality` and `jump`, for `jump` at both x0 and x1;
point 4 before `undefined`; point 5, in float and in double, before `inequality`.) TESTED on the textbook in float32:
no counted witness in 2000 star states and 1500 vacuum states. The largest |C - formula| there was 3.4 and 4.4 times
2^-24 S, so 100 R leaves room. With g rounded to float the formula differs from the textbook, and that never counts. Every
planted mistake that H3 sees is counted, except the 1e-12 one.

**7. Floors.** *Adds to H12 and H1.* Floors keep the verdict the list gives. Where a floor is the only cause we give
both: REFUTED as listed, with the region it affects, and the verdict where no floor acts.
*1 January 2027, after batch G was scored:* a threshold that calls a side empty when rho or p is small is not a floor. The code
compares and returns; it puts nothing in place of the small value. A threshold that calls thin gas empty is judged like any other wrong flux. If every
kept witness has a rho or p below the constant, the report names the constant and says so. That it is the cause is TESTED
only if the same states pass with the comparison set to 0. The kept witnesses are a sample, so the report infers no cause from
them, and the judge does not make the run with 0 itself.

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
**Added 29 December 2026, still before any formula was seen:** here too, inf or NaN from the C is called rounding only
after points 1 and 2 of "Our reading at the witness" in rule 6 have passed at that state, for the build that is run.

**(+) 10. Which list applies.** The exact vacuum condition decides, not the route the code takes. A state that does not
form vacuum but is sent to the vacuum route is judged by H3 (and V5 shows it); one that forms vacuum but is sent to the
HLLC route is judged by V1. (1 January 2027, after batch G was scored: "Which vacuum property judges which state", below the
vacuum properties, says this for V1, V2, V3, V5, H7 and H13.)

### Joining the pieces

**Corrected 29 December 2026, still before any formula was seen.** This replaces the bullet "Joining" of rule 2. We found
the mistake while building the reader on [our own example](../examples/join/), which is not gas dynamics. There a swap of
two outputs inside the estimator was caught only because we had a correct estimator to compare with. Here we have none:
every piece comes from the audited file.

**(i) Arguments.** As before: the wrapper is read, and each recorded argument is compared by name and position.

**(ii-a) Joined as the file joins them.** The pieces must equal the compiled entry function bit for bit, with every path
of every piece hit, except paths shown empty. This tests our reading. A mismatch blocks the audit. Agreement says nothing
about the code. (Added 29 December 2026: inf, NaN and the sign of a zero are treated as in rule 5, here and in (ii-b). A path
hit only by skipped inputs is not hit. (ii-a) is also run in double, by rule 5. There not every path has to be hit.)

**Added 30 December 2026, after the rehearsal files were seen, before the audited code was:** the scan for paths of the
estimator also starts at the constants of the code. A path may be open only to states whose pressure or density is at or
next to such a constant, for example a floor on a guessed pressure, and the scan drew none there.
*Which constants.* We read the conditions of all paths of the estimator, of the entry function and of its other pieces. A
constant is a side of a comparison that contains no variable, compared with a side that does, whether that is an input or a
computed number. Every positive one counts, rounded to the C type of the estimator's inputs. Names play no part, and no value is
given by us. 0 and negative constants do not count: nothing lies within a ratio of 0, and no density or pressure is negative.
1, 2, or the limit of a pressure ratio count like any other, because we cannot tell from the code that they are no pressure.
They cost time only.
*Which states.* A density, a pressure or both are put at the constant, at the numbers of the C type just below and above
it, and within a small ratio of it: in one cell with the other at an ordinary ratio, and in both cells. From there we scan
in uR - uL as before, and with both cells near the constant we also try velocity differences of the size of a rounding.
*Order and cost.* The old scan runs first, with the same states and draws. If a path is then still sought, the
constants are taken in turn, those of the estimator first, with a number of runs of their own ("Searches and the load of the
machine"). The first 8 different constants are used; more would leave each too few runs. The row names the constants
used, those left out, and those the runs did not reach.
*What it can show.* A hit counts as before: the state gets past the conditions of the entry function, reaches the estimator, and
goes through the same bit for bit comparison. A path whose states were all turned away by the entry function is still sought.
*What it cannot show.* A path that is not hit stays "not hit", however many states were tried; the scan never calls a path
empty. It misses constants that only appear inside a longer expression (`p0 < 0.01*pL`), those passed in as arguments, and
places where a computed number meets the constant only for inputs far from it.

**Added 1 January 2027, before its code: a third scan, for gases that collide.** The two scans above move one velocity from a fixed
one, near 0 or at a few shifts of it. Conditions on both speeds at once, such as SL > 0 and SR < 0, then need a shift that
fits the states, and we saw a path that is open to a wide set of states and was missed for that reason.
*Which states.* Densities and pressures are drawn as in the first scan, each pair also with the sides exchanged. Then
N = uL - uR > 0 runs over powers of two times aL + aR, from well below it to far above, and N is shared between the two sides:
uL = s N and uR = -(1 - s) N, for s = aL / (aL + aR), for s = 1/2 and for one random s. Between two neighbours that take
different paths we bisect. No formula, branch or constant of a file is used.
*Order and cost.* It runs last, only if a path is still sought, with its own seed and its own number of runs. So the states and the
hits of the first two scans do not change. A hit counts as before, and no hit proves nothing.

**Added 31 December 2026, after the rehearsal files were seen, before the audited code was:** a path of the estimator is
"shown empty" only by a proof that its conditions contradict each other. That no state was found is never a reason.

- *What is assumed.* rho > 0 and p > 0 in both cells, and the conditions under which the entry function calls the estimator,
  read from its own paths. If it returns early for p below a constant, the proof covers only states with p at or above it,
  and the verdict names these conditions. A floor that is only declared in the mapping is never assumed.
- *Constants.* If a condition compares with a positive constant, such as a floor on the guessed pressure p0, the lower
  pressure is taken above, at and below that constant, and each case needs its own proof. The constants come from the
  conditions; the prover has none of its own. Other splits and inequalities may be used if they hold for all positive
  numbers and their proof is written beside them.
- *What it can show.* Take p0 = max(f, P) with both pressures at least f. If P < f then P is below both pressures, and with
  a linearised P the gases must be moving apart. A path that needs P < f and colliding gases is then empty.
- *What it cannot show.* If a pressure is exactly f, the floor can act and p0 is not below that pressure: such paths can be
  reached, and they stay open until a state is run. All of this is about real numbers. Rounding may still lead a state to a
  path shown empty, for instance where two pressures are nearly equal, and so may underflow and overflow, which are something
  else than rounding (see below). The verdict names all three as not covered. It may say that they are covered only with a
  proof about the float operations of the C themselves. The proofs also speak
  only of states where every formula is defined. If a root has a negative base or a divisor is 0, the C gets NaN or inf, a
  comparison with NaN is false and the else branch is taken. That is not rounding and is not covered either, and the verdict
  says so. Rule 5 skips such inputs when hits are counted.
- *Constants stored in a float.* The proofs take a constant as the decimal number in the text. The C may store it as a
  float, which is another number: 1e-6 is one example. A path that needs a number to equal the decimal exactly stays open
  unless a state is run, and it blocks. A path that the C takes only for numbers between the decimal and its float value,
  the float value included, can be shown empty; that belongs to the rounding below, and is not covered.
- *What a TESTED row of (ii-a) rests on.* Two different things: paths that were run, and paths that were never run but are
  empty over the reals. The report gives both counts for each direction and piece, and calls the second "never run, empty over
  the reals". Paths that are empty for every float are in the second count too, since they are also empty over the reals; the text of
  the verdict lists them on their own.
- *What stays open, and why.* In the record of a run, "open paths" lists every open path of every piece, with its fixed
  arguments, its number and one of four causes: "time limit", "memory limit", "no proof found", or "error" for a proof that
  stopped with an exception, whose text is given. "scans" has an entry for each scan: what ended it, whether it stopped at its safety limit, whether the code
  has more constants than we start at, and what was left out. The causes are set where the proof or the scan stops. No
  verdict depends on them. A check (ii-a) that could not run has none of these fields, only its reason.
- *Conditions that contradict each other by order alone.* **Added 31 December 2026, before its code.** Before any other proof,
  all conditions of a path are compared with each other, also those on SL, S*, SR and the position, which the other proofs
  leave out when nothing is proved about the speeds. Each number that the C compares is a letter: only the same value has the
  same letter, so a variable assigned again, a second variable with the same text, and the float and the double of one
  expression are different letters. What a letter is worth is not used, and nothing is assumed about the order of the speeds
  or of two constants. The only facts are those of <, <= and == themselves: a comparison and its opposite, and chains such as
  a <= b, b <= c, c < a. For a piece, the conditions of the entry path up to the call may be added, with what the call passes
  put in for the inputs of the piece. There are two results, and the report keeps them apart.
  - *Empty for every float, NaN included.* Every link of the chain is a comparison that came out true (or a != that came out
    false), or the same two values are compared twice with outcomes that exclude each other also when one is NaN. This is
    about the comparisons as the C makes them, so rounding, infinities and undefined values are covered. It takes for granted
    that a value computed once, or twice by the same formula, is the same float each time, as our reading does everywhere.
  - *Empty when the compared values are numbers.* `x > s` and `x <= s` both came out false. No number does that, a NaN does.
    The path counts as empty in (ii-a), and the verdict names the values that must be numbers ("empty where S* is a number")
    and says that a NaN there takes the path. A state that makes the value NaN belongs to H13 (rule 6), not to (ii-a). The
    inputs of the entry function are numbers in every state we speak of, so they are not named.
  A path that the rule does not show empty goes to the other proofs as before.
- *Speeds that cannot cross, shown side by side.* **Added 31 December 2026, before its code.** A path of the entry function
  asks for SL > c and SR < c with the same c, for instance 0. So uL - uR is larger than the two distances uL - SL and SR - uR
  together. Where the speeds come from a guessed pressure p* that is a power of a quotient B of the velocities (as in the
  estimate with two rarefactions), this can be refuted exactly, as follows. Everything is read from the formulas of the code.
  - B becomes a letter Q > 0. B must be linear in D = uR - uL, so B = Q gives D by Q and the two sound speeds and pressures.
    Q > 0 is itself shown: B falls as D grows, and is not negative at the border of vacuum, D = 2 (aL + aR)/(g - 1).
  - With this D the sum of the two conditions reads aL FL + aR FR > 0. Each F must depend on one number only, qK = Q / pK^e for
    its side K; otherwise the rule says nothing. A condition of the path that depends on one qK only is a premise for it.
  - FL <= 0 and FR <= 0 are shown for all q > 0 that satisfy the premises: exactly, for the g of the file, by the real roots of
    polynomials in q (a root in F is squared away) and the sign at one rational point between two neighbours.
  For two rarefactions with g = 5/3: pK = yK^5, qK = (p*/pK)^(1/5), and the definition of p* gives
  uL - uR = 3 aL (qL - 1) + 3 aR (qR - 1). So F = 3 (q - 1) - w(q), with w = 1 for q <= 1, and w = sqrt(1/5 + 4/5 q^5) above.
  F < 0 is clear for q <= 1. For q = 1 + z, z > 0, it is
  1/5 + 4/5 (1 + z)^5 - 9 z^2 = 1 + 4 z - z^2 + 8 z^3 + 4 z^4 + 4/5 z^5 > 0, true as 4 z + 8 z^3 > z^2.
  The rule covers states without vacuum. For states with vacuum the path needs another proof, as before. The report says for
  which g the proof was made, since it is a proof for that g only. "Not shown" says nothing, as everywhere in (ii-a).
- *Speeds that cannot cross when p\* lies between the two pressures.* **Added 1 January 2027, before its code.** The estimator itself may
  ask for speeds that cross, for instance where it sets SL > 0 to 0 and SR < 0 to 0. The rule above needs a p* that is a
  power. This one is for a p* with a root of its own, such as the estimate with two shocks, and only for gases that collide
  (N = uL - uR > 0) with unequal pressures p < P. Everything is read from the conditions and formulas of the code.
  1. The conditions must put one number X of the estimator above one pressure and below the other, ends allowed. Then X = p + y and
     P = p + y + z with y, z > 0, or one of them is 0. Each of the three cases needs its proof. That X also has the value of
     its formula is a fact like the others.
  2. uL and N are eliminated from the facts. Both speeds on the wrong side of 0 give N >= A + a q, with A and a the sound speeds
     and q the widening on the side of p; the formula of X then no longer has N in it.
  3. q^2 = 1 + c y / p, with the number c > 0 read from the code. So y = p (q^2 - 1) / c, and q = 1 + x with x > 0. If there is no
     such root, or more than one, the rule says nothing.
  4. Each other root w has w^2 = E / D. From a fact T w >= M with T, M > 0 and D w^2 <= E follows T^2 E - M^2 D >= 0. A term with
     a minus sign that holds another root may be left out of a fact that says ">= 0": that only makes the left side larger.
  5. If all terms of T^2 E - M^2 D are negative, no state is left.

  The last step is a check of signs of exact coefficients, for the g of the file and no other. For the estimate with two shocks it
  succeeded in our trials for g = 5/3 and 7/5. For g near 1 a coefficient changes sign, and the rule says nothing.
  What it does not say: that speeds never cross. For p* above both pressures they do cross, for the linearised estimate and for
  the one with two shocks; example: rho = a = 1 on both sides, uL = 2, uR = -2. Such paths need a state. For the linearised p* between the
  pressures they cross as well if g is small enough (seen at g = 1.1). "Not shown" says nothing.
- *A path shown empty can still be taken by the compiled code, through rounding.* We saw it in four rehearsal files: 79
  paths, each in one direction, that the proofs alone call empty and a state hits. In direction 0 and direction 1 they are
  6 and 6 in a10, 4 and 4 in b01, 16 and 15 in c07, 15 and 13 in d04. The counts come from the control, which searches
  each direction afresh. All 79 are also hit in the run of the judge, none only in the control. Every state we compared is
  explained by rounding, the float value of 1e-6 included: evaluated in exact fractions, with roots to 60 digits, it does
  not take the path. The two sides of a turned condition differ by up to 4.525e-7 of the sum of their sizes. This supports
  the prover. It does not bound how many such paths were missed: a path called empty that no state hit could be one of
  them. For two more paths that the judge hits, one in c07 and one in d04, the control never asked the prover, so it says
  nothing about the prover on them. `empty_control_scan.py` makes the same comparison for every state that the scan keeps
  for a path that it alone hits (at most two from each part of the scan). One state that is not explained by rounding
  would mean that the prover is wrong.
- *The same through underflow or overflow.* (Added 31 December 2026, before the code for it.) The bullet above names
  rounding only. Underflow and overflow are another cause, and a worse one, because the error there is not small relative to
  the value: a product of positive numbers can come out as exactly 0, and one of finite numbers as inf. So a condition such
  as `product > 0` can fail far from any tie, for a whole range of states and not only next to an edge. An example is a
  density computed as rho*(w/a)^k inside a rarefaction, near its edge to the vacuum: w/a can be as small as the spacing of
  the numbers at the edge, its power is much smaller, and a small rho then gives 0. Our reading in floats follows the C in
  this, so such a state is compared bit for bit in both builds like any other.
  - *What counts.* A path that a state takes counts as run, also if it is empty over the reals. It is not in the row "never
    run, empty over the reals". If only the search below finds the state, the prover is asked about the path as well, and
    the report names the paths that are empty over the reals and that only the arithmetic of floats reaches.
  - *Skipped states.* If rule 5 skips every state that takes such a path, because a number there is inf or NaN, the path
    stays "empty over the reals", or open, and the report says that floats reach it. We know that a skipped state takes a
    path if all conditions up to and including those of the path had finite values. This is the path in our reading; the C
    was not compared there.
  - *Wording.* A verdict over all states is one over the reals. It does not cover such states, and (ii-a) says so where it
    names them.
  - *The search.* It runs after all others, for a path that no state hit and that needs a product, a quotient or a power to
    be 0 (`== 0`, `<= 0`, or `> 0` that fails), for any piece and for the entry function. Constant factors do not count, and
    what is left must have two factors, or one with a power. It takes ordinary states and makes the density, the pressure or
    both of one side or of both sides smaller by powers of two through the range of the C type. Then it moves the position
    x/t, or the velocity of both states if the function has no position, over a grid, and bisects between two neighbours
    that take different paths, down to neighbouring floats. It does not know what the formulas mean. It stops after a fixed
    number of runs and says so. It does not look for overflow. No hit proves nothing.
  - *The proof.* If a path needs a product P to be <= 0 or = 0, some factor of P is <= 0, because a product of positive
    numbers is positive. A factor of a denominator counts as a factor, a power f^r as f, and sqrt(f) as f. So if the prover
    shows for every factor f that no state satisfies the other conditions and f <= 0, then no state takes the path. This is
    only another way to ask the prover, which gives up on P itself if the powers are high.
- *How the proofs are tested.* `test_empty_floor.py` is a cut version: 16 of the 56 paths of its estimator with a floor, without
  the branch `ps <= high`. In four of its changed cases only the 8 paths with the changed condition are asked. `empty_control.py`
  asks the prover about paths that states do hit.
- *What this limits.* What we say about the compiled code. H1-H15 are statements over the reals about the formulas as we
  read them, so rounding, underflow and overflow do not change their verdicts, and their verdicts say nothing about states that
  floats take to a path that is empty over the reals. That the compiled code computes these formulas is tested only on
  the paths that were run; for a path only shown empty it is not tested. So the reason of every VERIFIED begins with "over the
  reals".
- *Limits of the rules added on 31 December 2026.*
  - The proof for two rarefactions, side by side, is for g = 5/3 only. For another g the code makes the proof for that g or gives none.
  - That a floor on p* only raises p*, and so only moves the speeds outward, is argued and not proved.
  - There is no search for overflow, only for underflow.
  - The split of a product into its factors is not used for the paths of the entry function.
  - "Floats reach it", for a path that only skipped states take, is said of our reading. It was not compared with the compiled C.
- *Limits of the rules added on 1 January 2027.*
  - The rule for p* between the pressures is a proof about real numbers, like the others, and covers colliding gases with unequal pressures.
    The other signs of uR - uL and pR - pL are left to the proofs that were there before.
  - It says nothing if the widening on the side of the lower pressure is another formula than a root of 1 + c (X - p) / p.
  - Where the g that we read in the file is another number than the g of the states, a proof may not be found. For a decimal this is so only if
    it is another machine number than g, such as `1.6666667f`, or `1.666666666667` without f, for 5/3. `1.666666666667f` is stored as 5/3 is, and
    is read as 5/3 ("Decimals that are gamma as a machine number").
  - A floor that lifts p* above its formula: no proof is found for the path where the floor acts, though we think by hand that no state
    reaches it. Such a path stays open. (Found with the code's tests, 1 January 2027.)
  - The third scan takes velocities that point towards each other. Two gases that collide while both move the same way are left to the first two.

**(ii-b) Joined as intended.** The same pieces, with SL to SL, left to left and so on, against the same compiled function. A
mismatch is a wiring fault in the code: FAULT, with the state. The states of (ii-a) and (ii-b) must have different normal
and transverse velocities, both directions, and sampling positions other than 0.
**Added 29 December 2026, still before any formula was seen:** a mismatch is a FAULT only if (ii-a) passes at that same
state, in float and in double. At a new state a misreading of ours could look like a wiring fault. If (ii-a) fails there, in
either, the audit is blocked, as (ii-a) says. If there is no copy in double: UNKNOWN. The comparison of (ii-b) itself stays
in float. (Added 29 December 2026, still before any formula was seen: where our reading meets inf or NaN in (ii-a) at that
state, in float or in double, the mismatch is UNKNOWN and does not block, and the other states still decide.)

**(ii-c) The estimator's own outputs.** On every path, with the three outputs taken by name and position, for all states
of the path. Sample states do not decide it.

1. *The S\* output is the textbook S\* of the SL and SR outputs*, as an identity.
   - Holds: VERIFIED.
   - Fails, and H3/H4 accept the code's S* as "other S*": that FACT. One such S* is the velocity of the linearised
     problem, `(uL+uR)/2 - (pR-pL)/(2 r c)` with `r`, `c` the means of rho and a (Toro et al. 1994, read in [K] (5.59),
     (5.61)). The sampler properties are then checked with that formula, as rule 2 says.
   - Fails only where a floor acts: both verdicts of rule 7.
   - **Added 29 December 2026, still before any formula was seen.** Fails only because the speeds are clipped at zero,
     SL = min(SL, 0) and SR = max(SR, 0), and S* is the textbook S* of the speeds before the clip: this counts as "holds".
     See "Speeds clipped at zero".
   - Fails otherwise: FAULT under H3 and H4, with a witness by rule 6. We say so if the output is SL or SR.
   - Not decided: UNKNOWN, and so are the sampler properties on that path.
2. *SL < uL and SR > uR.* The list already asks for this in three places: H8 at equal states (FAULT), H8 (i) at unequal
   states (FACT), and rule 2, where H13 needs it.
   - Holds: VERIFIED, and H13 may use it.
   - Fails at equal states: FAULT by H8.
   - Fails only at unequal states: a FACT under H8 (i). It is not a fault by itself, because the Roe average and
     Einfeldt's speeds fail it too (example below). H13 then has no proof from this side condition. It needs its own proof
     or an exact witness, and a division by zero on the path in use is a FAULT.
   - Not decided: UNKNOWN, and H13 with it.

Both are needed. If SL and SR are swapped before S* is computed from them, (1) holds and only (2) sees it. **(+)** H8 at
equal states is not enough for (2), because equal states reach only the paths without a shock. A swap of SL and SR on the
paths with a shock passes (1) and all of H1 to H15 at our states; (2) shows it only as a FACT, and (ii-d) as a fault.

**(ii-d) Speeds against a list written now.** Swaps that reach only the speeds pass (1), and most pass (2). So SL and SR of
the code are compared with "Accepted speeds" below.

- **(+) One accepted estimate for the whole function, its branch conditions included.** On each path, and for all states
  that take it, SL and SR must be the values of that same estimate. Comparing path by path, each with any formula of the
  list, is wrong. With uL and uR swapped in the pressure, the path with qL = qR = 1 has the one-sided speeds, which are on
  the list, at states where a shock factor is due. If the rarefaction and shock branches are exchanged, every path
  matches a formula of the list.
- Equal: VERIFIED, with the name. It verifies the match with the published formula and nothing more.
- Equal to an accepted one with one swap in it, and not itself on the list: FAULT, with a state where the flux changes. It
  must also fail through the compiled entry function, by rule 6. If it does not, UNKNOWN.
- Neither: FACT "other speeds". We print the term that differs, and the verdict says **speed swaps NOT covered** for that
  path.
- Not decided for all states of a path: UNKNOWN, and speed swaps are NOT covered there.

*One swap* is one of these: left and right exchanged in one quantity (rho, u, p, a, q or the whole state) at one place
(SL and SR, the test of q, q, the pressure); two outputs exchanged; two branches exchanged; the two bounds of a clip at
zero exchanged (max for SL, min for SR). It may be on some paths only.
Two swaps at once, or any other change, are "other speeds".

*One side only.* **Added 1 January 2027, after batch G was scored and a development file showed the gap** (the test of qR compared p* with pL; no
formula of the list had that, and the verdict was "other speeds"). Where a quantity stands at a place once for the left wave
and once for the right wave, one swap is either the exchange of the two, or one side using the other side's value. It is
named so: "pL in place of pR in the test of q" is a mistake in the right wave. "Both sides" stays ONE swap. In full: one swap is
one quantity exchanged at one place, on both sides or on one side only, on all paths or on some. An accepted formula that fits wins
over a swap. The places:

| estimate | place | both sides or one side | one side only |
|---|---|---|---|
| every one with a pressure | SL, SR | u, a, the whole state (q exchanged: "qL and qR") | q |
| | the test of q; the ratio in q | p | |
| linearised | the pressure | rho, p, a | whole state |
| two rarefactions | the pressure | p, a | whole state |
| | its numerator; its denominator | | a; a, whole state |
| two shocks | the pressure | rho, p, a | whole state |
| | the weights | rho, p | whole state |
| | the weighted sum; the sum of the weights | p; | weight; weight |
| | the linearised pressure in p0 | | rho, p, a, whole state |
| adaptive | both branches as above, each alone or both; the linearised pressure alone, or also as p0 | as above | as above |
| | the choice of the branch | | p |
| one-sided; one wave | the estimate | u, a | whole state |
| min/max | the estimate | u, a | |
| | SL; SR | u, a | the other wave's state as the own one |
| Roe average | the estimate; the mean velocity | u | ; weight |
| | the mean enthalpy | u | a |
| Einfeldt | the mean velocity; the mean of a^2 | u; | weight; a, weight |
| one-sided and Roe | the estimate; the one-sided terms | u, a; u, a, whole state | |
| | the mean velocity; the mean enthalpy | u; u | weight; a |

u both ways is in every pressure as before (uR - uL has its sign turned). The pressure is one quantity for both waves, so an
exchange there stays one swap as it was. One-sided ones are in the list too: each of these letters stands there once per side,
and a slip while the line for the right side is copied from the left one is the same slip as in q.

*Not a swap of one side*, so "other speeds" or an accepted estimate:

- A change that treats left and right alike, since it does not say which side is wrong: uL for uR in uR - uL gives 0 either way,
  and rhoL for rhoR in the Roe weights gives the plain mean either way.
- Speeds whose SL and SR are each that bound of an accepted estimate: min(uL - aL, uR - aR) with the left state used twice is
  uL - aL.
- More bounds: if at every state tried, on all paths, the code has the outer ones of the speeds without the swap and the speeds
  with it, its branch picks a minimum and a maximum, and nothing is exchanged. `if (uR - aR < SL) SL = uR - aR;` has the right
  state in SL on one path. This holds for exchanges on both sides of SL and SR too: `(uR < uL ? uR : uL) - aL` with
  `(uL > uR ? uL : uR) + aR` has uL and uR exchanged on one path, and was called a FAULT before. A swap on some paths only, say
  those with two shocks, stays a FAULT: on the other paths there are states where the swapped speeds lie farther out and the
  code does not take them, and if there are none among the states tried, we say "other speeds" and NOT covered.

*A longer list must not hit a correct file.* An accepted estimate that fits wins over every swap. A formula of the list that
equals an accepted one is HARMLESS. Those that are equal to each other are all named. A formula has to fit at every state
tried on its paths, the ones given to the judge included, not only at the samples. Then a FAULT still needs the witness in the
compiled flux, as above. The proof that the formula with the swap is the one in the code is tried on every path, and the reason
says on how many it was found. A FAULT does not wait for it. *1 January 2027, after batch G was scored:* this is no new rule, the judge did
so before the one-sided swaps were added. The witness shows a flux of the compiled C that differs from the flux with the accepted
speeds. It does not show that the speeds of the code ARE the formula with the swap: where that proof is open, it is only TESTED,
at the states tried.

*Outside the list*, so "other speeds" with swaps NOT covered:

- two different swaps at once, two different one-sided ones included (u and a of SL, without q);
- rho or p of the other side inside the formula of a sound speed;
- one occurrence of a letter that stands several times for one side at a place we do not split (rho a in the characteristic form);
- whole enthalpies or the weights exchanged in the mean enthalpy of the Roe average: that needs uL and uR across the face, and
  the list has their difference only;
- a swap on one side in an estimate made from the numbers of the code (another limit of the adaptive one, a floor of p0 or p*):
  as before, only exchanges of the outputs, of the states at the entry, and of one letter in the whole estimate are planted there;
- swaps in an estimate that is not on the list, and the changes named under "Not a swap of one side".

And no list can see the same state given to the estimator twice: every estimate then gives the one-sided speeds of that state.

*Variants.* If the only difference is a known symmetric mean in the linearised pressure, the verdict is FACT "variant",
named, and swaps are still looked for, in the formula with that mean.

*Clip at zero.* **Added 29 December 2026, still before any formula was seen.** SL = min(SL, 0),
SR = max(SR, 0) on top of an accepted estimate: FACT "variant: clipped at zero", with the name of the estimate. We compare the
speeds before the clip, and look for swaps there. See "Speeds clipped at zero".

*Floors.* A floor on rho, u or p acts before the estimator: we compare at the floored state. A floor on p* that is not
above either pressure changes no speed, since q = 1 on both sides there with or without it. So 0 and 1e-6 count as the same
once both pressures are at least 1e-6. Any other floor gets the two verdicts of rule 7.

**Added 29 December 2026, still before any formula was seen.** That is about p*. A floor f on p0 = max(f, P) is another
matter, because p0 sits in the weights of the two-shock pressure.

- *Plain two shocks*: it can change the speeds where P < f, also if f is below both pressures. Rule 7, both verdicts.
  TESTED: with f = 1e-6 the speeds and the flux change at 3 of 146 states, with f = 0.01 at 1 of 92 (states with both
  pressures at least f).
- *Adaptive*: it cannot act if f <= pmin. The two-shock branch is taken only if P >= pmin, so max(f, P) = P there. TESTED at
  the same states: no change. If f > pmin it can act: rule 7.
  **Corrected 31 December 2026: it cannot act if f < pmin.** "f <= pmin" is right only for code that chooses the branch by P
  itself and puts the floor in the weights, which is what was tested. Code may also choose by the floored value max(f, P).
  For f < pmin that is the same choice: P < pmin exactly if max(f, P) < pmin. At f = pmin it is not. If P < pmin, then
  max(f, P) = pmin, and the code takes the linearised branch with p* = pmin (pmax/pmin <= 2) or the two-shock branch with
  p0 = pmin, where P asks for two rarefactions. The *branch* changes at each such state. The *speeds* depend on p* only
  through max(p*, pL) and max(p*, pR), so they stay the same if both values of p* are at most pmin, and else they change
  unless the two values agree there. TESTED in doubles at 66013 random states with g = 5/3, f = pmin and P < f: the speeds
  are the same at all 53355 states where the two-rarefaction p* is at most pmin, and change at all 12658 others. With
  f = 0.999 pmin nothing changes at any of 189288 states. One that changes: (rho, u, p) = (0.25, -0.5, 0.25) and
  (0.125, 0.5, 0.625), f = 0.25: P = 0.2417, p* = 0.3051 by two rarefactions and 0.3136 by two shocks with p0 = f, SL = -1.9001
  and -1.9162. For f = pmin both verdicts of rule 7 are given, as for f > pmin. No code of the judge used "<=": the estimate
  "adaptive, p0 is at least f" puts the floor in the weights only, and `empties.py` splits at pmin = f.

*Constants.* Stored constants are read as exact rationals (rule 5). A limit Q other than 2 in the adaptive choice is FACT
"variant", with its value. A different exponent, or a different factor in q, is "other speeds".

**(iii) Plants.** Each swap below, and the wiring swaps (SL/SR, left/right, wrong direction, S* in place of SR, sampling
position replaced), is planted in the pieces we read. A plant that changes the flux and is missed by (i), (ii-b), (ii-c)
**and** (ii-d) blocks the audit. On a path with "other speeds" it does not; there the result states the gap. (ii-a) is not
in this list, because it cannot see a fault in the code.

| plant | expected to be caught by |
|---|---|
| wiring: any swap between the pieces, direction, sampling position | (i), (ii-b) |
| two outputs of the estimator | (ii-c) and (ii-d); before S* is computed: (2) and (ii-d) only |
| left and right state at the estimator's entry | (ii-c) (1), (ii-d) |
| one quantity inside the estimator, on both sides or on one side | (ii-d); some also (2), as a FACT |
| the two bounds of a clip at zero | (ii-d), H8, H10; often also (2), as a FACT |
| inside the sampler | H3, H5, H10 |
| inside the vacuum test or solution | V1, V2, V5; see "Planted vacuum mistakes" |

**Added 31 December 2026, after the rehearsal files were seen, before the audited code was:** a plant may move S* alone. If SL
and SR are symmetric in the two states, exchanging the states at the estimator's entry is one. Only (1) of (ii-c) can see
it, and (1) cannot tell the plant from the code if it fails without the plant already. So, if (1) is a FAULT and a plant in
the estimator changes the flux and is not seen:

- The code's S* is replaced by the textbook S* of the code's own SL and SR, and then the same plant is made again. With the
  states exchanged at the entry, the planted S* is the textbook formula of the exchanged states, with the planted SL and SR.
- The plant counts as seen only if, at one of the states, (1) holds before this second plant and fails after it. If it does
  not, the plant is missed and blocks, as above. The result names the plants that were seen only in this way.
- *What it shows:* (1) would see this mistake in an estimator with these SL and SR and the right S*.
- *What it does not show:* that (1) sees it in the code as it is. There (1) fails with and without it, so if the code had this
  mistake too, the FAULT of (1) would not say so. After S* is corrected the audit has to be run again.
- A plant that takes away a swap the code has itself is still judged on the code as it is.
- Whether a plant "changes the flux" is measured on the code as it is, not on the code with the textbook S* put in.

**Still not covered.**

- Speed swaps on paths with "other speeds" or UNKNOWN.
- Two swaps at once: they end as "other speeds". So does a swap in an estimate we did not list, and what (ii-d) lists under
  "Outside the list".
- A mistake that turns one accepted estimate into another one everywhere.
- Swaps inside the sampler are seen by H3, H5 and H10 (second table of "Planted swaps"). H3
  and H5 are faults only in G. Outside G a mismatch with the textbook formula is a FACT. The linearised pressure estimate
  does not always give G: at 10 of the 147 states without vacuum used below, S* is not between SL and SR (TESTED).
- (ii-d) says nothing about whether the accepted speeds are good ones.

### Accepted speeds

Written 29 December 2026 from slides, a thesis and memory, for (ii-d) only. The line "Sources" at the top of this file says
nothing was opened. That stays true for the list. For this section we opened:

- **[T]** E. F. Toro, *The HLLC Riemann Solver*, lecture slides, Prague 2012
  (`prague-sum.com/download/2012/Toro_2-HLLC-RiemannSolver.pdf`). Read.
- **[K]** C. Kong, *Comparison of Approximate Riemann Solvers*, thesis, University of Reading, section 5.2.2
  (`reading.ac.uk/maths-and-stats/-/media/project/uor-main/schools-departments/maths/documents/ckongriemann.pdf`). Read.
- L. Rezzolla, lecture notes on finite-volume methods, 2010: the one-sided speeds in a footnote, nothing more used. A second
  set of slides by Toro (Jetset school, 2007): searched, nothing used. The journal page of Batten et al. (1997): it showed
  no formula.

**Added 29 December 2026, still before any formula was seen.** A second review checked this section and opened two more
pages. Both are secondary: weaker than the slides and the thesis.

- **[W]** `szaghi.github.io/llm-wiki`, pages on HLL, HLLC, the exact solver and Toro's book (1997): summaries that give the
  book's equation numbers. By its name it was probably written with a language model.
- **[C]** `robertcaddy.com/posts/HLLC-Algorithm`: formulas only, no code. It credits its algorithm to Batten et al. (1997).

The slides and the thesis cite the original papers. We did not read those papers or Toro's book. No opened page showed
solver code. (The second review did not get the papers or the book either, and opened no solver code.) Search results showed,
unasked, a few lines of a pressure-estimate routine printed in Toro's book, and the
first lines of pages about other solvers. None of these was opened. This section was written without knowing the target's
name, so we cannot say whether one of them is about the target. The second reviewer too was shown, unasked, lines of the
pressure routine printed in Toro's book. They agree with the adaptive choice below.

Notation: `aK` sound speed, `du = uR - uL`, `z = (g-1)/(2g)`. Each estimate is one function with its branches.

| name | SL, SR | source |
|---|---|---|
| pressure based | `uL - aL qL`, `uR + aR qR`; `qK = 1` if `p* <= pK`, else `sqrt(1 + (g+1)/(2g) (p*/pK - 1))` | read, [T] (58), (59); [K] (5.58) |
| one-sided | `uL - aL`, `uR + aR` | read, [T] (47); [K] (5.47); Davis (1988) |
| min/max | `min(uL-aL, uR-aR)`, `max(uL+aL, uR+aR)` | read, [T] (48); Davis (1988). [K] (5.48) has a misprint |
| Roe average | `u~ - a~`, `u~ + a~`; `x~ = (sqrt(rhoL) xL + sqrt(rhoR) xR)/(sqrt(rhoL)+sqrt(rhoR))` for u, v and `H = (E+p)/rho`; `a~^2 = (g-1)(H~ - (u~^2+v~^2)/2)` | read, [T] (49)-(51), [K] (5.49)-(5.51); v~ is ours |
| Einfeldt | `u~ - d`, `u~ + d`; `d^2` = the same average of `a^2`, plus `sqrt(rhoL rhoR)/(2 (sqrt(rhoL)+sqrt(rhoR))^2) du^2` | read, [T] (52)-(54), [K] (5.55)-(5.57); Einfeldt (1988) |
| one-sided and Roe | `min(uL-aL, u~-a~)`, `max(uR+aR, u~+a~)` | [C], secondary; [W], secondary, from Xie et al. (2021), eq. 10. Batten et al. (1997) not read |
| one wave | `-S`, `S`; `S = max(abs(uL)+aL, abs(uR)+aR)` | read, [K] (5.53), (5.54): two forms, the same number |

The pressure `p*` of the first line is one of these:

| name | p* | source |
|---|---|---|
| linearised | `max(0, P)`, `P = (pL+pR)/2 - du/2 (rhoL+rhoR)/2 (aL+aR)/2` | read, [T] (60), (61); [K] (5.60) |
| two rarefactions | `((aL + aR - (g-1)/2 du) / (aL/pL^z + aR/pR^z))^(1/z)`; no vacuum, so the base is positive | read, [T] (62), (63) |
| two shocks | `(GL pL + GR pR - du)/(GL + GR)`, `GK = sqrt(AK/(p0+BK))`, `p0 = max(0, P)`; `AK = 2/((g+1) rhoK)`, `BK = (g-1)/(g+1) pK` | read, [T] (64), (65); AK, BK derived (below), also in [W], secondary; `p0 = max(0, P)`: [W], secondary, for the book's eq. 9.45 |
| adaptive | linearised if `pmax/pmin <= 2` and `pmin <= P <= pmax`; otherwise two rarefactions if `P < pmin`, else two shocks | linearised branch: [W], secondary, for the book's p. 285; the choice by `P < pmin`: memory, and the few lines the two searches showed; Toro, ch. 9, not read |

Two choices are ours. The two-shock value can be negative, and we take `max(0, .)`, which changes no speed. At a tie of
the adaptive conditions either branch is accepted.

*Names.* "one-sided and Roe" is also called Einfeldt's speeds, or HLLE. So a comment in the code that says "Einfeldt" may mean
that line or the line "Einfeldt". The formula decides; the name in a comment is not a mismatch.

*Derived* (PROVED with sympy, `prove_sources`). AK and BK: `(p+BK)/AK = (rhoK/2) ((g+1) p + (g-1) pK) = (rhoK aK qK)^2`, with
the qK of [T] (58). So AK and BK are the ones that make the mass flux through the shock, `sqrt((p+BK)/AK)`, equal to
`rhoK aK qK`.

*Two rarefactions through u\*.* A code may compute u* first and then p* as the mean of
`pL (1 + (g-1)/2 (uL-u*)/aL)^(1/z)` and `pR (1 + (g-1)/2 (u*-uR)/aR)^(1/z)`, with the u* that makes the two equal. This is the
same estimate: with this u* each of the two is the closed form in the table, so their mean is too (PROVED, `prove_sources`).

Known variants of `P` (FACT "variant"): the mean of the products, `(rhoL aL + rhoR aR)/2`, in place of the product of the
means (memory; no source found); and `P = (CR pL + CL pR - CL CR du)/(CL + CR)` with `CK = rhoK aK` (derived; no source
found). The second follows from `P - pL = -CL (u* - uL)` and `P - pR = CR (u* - uR)` by eliminating u* (PROVED,
`prove_sources`).

**Accepted speeds that break (2).** g = 5/3, WL = (1, -11/4, 0, 3/5), WR = (1, 11/4, 0, 3/5), so a = 1 and there is no
vacuum. The Roe average gives SL - uL = 0.874, Einfeldt's speeds 0.563; SR is the mirror image. At 147 random states (2)
fails at 35 and 34. For the other accepted speeds and the variants (2) and H8 (i) hold at every state, because qK >= 1 and
aK > 0.

### Speeds clipped at zero

**Added 29 December 2026, still before any formula was seen.** Some codes put `SL = min(SL, 0)`, `SR = max(SR, 0)` on top of
their estimate. [W] (secondary) reports it for HLL from Xie et al. (2021), eq. 12, and Simon and Mandal (2019), eq. 9. If S*
is computed before the clip, it is not the textbook S* of the SL and SR outputs, and (ii-c) (1) would call correct code a FAULT.

**Rule.** FACT "variant: clipped at zero", on top of any accepted estimate.

**Added 30 December 2026, after the rehearsal files were seen, before the audited code was:** the clip may sit in the estimator
or in the entry function, between the estimator and the sampler; the same rule applies to both. If S* is computed before the
clip and the estimator does the clipping, the proofs that need the textbook S* of its outputs are not available and those
properties stay UNKNOWN; with the clip in the entry function they are available.

**Note added 30 December 2026. It changes no rule and no verdict.** "Available" does not mean VERIFIED: with one-sided speeds
H14 is a FACT also with the clip in the entry function, because S* can lie outside SL and SR, and H9 density and H9 energy, which
rest on H14, stay UNKNOWN. In the judge's list of paths, "no admissible state reaches it" is about the flux at x/t = 0 and
about real numbers, not rounded ones. Where it adds "as SL < S* < SR", that order is proved for states without vacuum; for
states with vacuum it is assumed.

- (1) and (ii-d) use the speeds before the clip. If S* is computed after the clip, (1) uses the clipped speeds.
- (2), H8 and the sampler properties use the outputs, which are clipped.
- **(+)** H4 is read with the speeds that S* was computed from. With S* before the clip, the contact condition fails for the
  clipped speeds: in the first example below p*L = 71/5 and p*R = 12, while both are 12 with the speeds before the clip. It is
  not a fault, because the flux used there is FL.
- **(+)** If the sampler never tests SL and SR, it is right only for SL <= 0 <= SR. Then rule 2 (free SL and SR) needs this as a
  side condition, shown on the estimator. A failure with free speeds outside it is not a witness.

**What the clip does to the properties.** It moves SL down and SR up. So where (2), H8 or H8 (i) held they still hold (PROVED,
by that sentence). For the rest:

- *With the outer speeds tested first, no property starts to fail* at our states (TESTED: every accepted estimate and variant,
  S* before and after). The next two points come from chosen states and from another order of tests.
- **H14 (FACT) is affected.** S* before the clip: G stays true where it was true (PROVED: SL goes down, SR up, S* stays). S*
  after the clip: G can be lost. g = 5/3, WL = (1,4,0,27/5), WR = (2,0,0,24/5), one-sided speeds: (SL, S*, SR) = (1, 9/5, 2)
  before the clip and (0, 83/40, 2) after it, so S* > SR. The verdict is a FACT. At such a state a failure of H3, H5 or H7
  is a FACT too, which is a gap, but the flux at 0 is still right there (proved below).
- **H13 (FAULT) is affected if no outer speed is tested.** WL = (1,3/2,0,3/5), WR = (1,-3/2,0,3/5), g = 5/3, one-sided speeds:
  (1/2, 0, -1/2) becomes (0, 0, 0), and F*L divides 0 by 0. Such a code is right everywhere in G and fails here. Verdict: a
  FAULT, by the rule of H13, once the compiled code confirms it (rule 6). It cannot happen if G holds before the clip
  (PROVED).
- H13 needs SL < uL and SR > uR as before. The Roe average and Einfeldt's speeds can still break that.

**The flux at sampling position 0.** Three orders of tests: the outer speeds first (the textbook); the sign of S* first and then
one outer speed; the sign of S* only, no outer speed. Compared with the flux without the clip (for the last one: the textbook
flux of the speeds before the clip).

1. *SL = 0 gives F*L = FL*, for any S* other than 0: `F*L = FL + SL (U*L - UL)`. The same for SR = 0 (PROVED, `prove_clip`).
2. *Outer speeds first: unchanged at every state*, for any S*, also outside G (PROVED). SL >= 0 before the clip gives SL = 0
   after it: FL both times. Otherwise SR <= 0 gives FR both times. Otherwise nothing is clipped.
3. *S\* before the clip, sign of S\* first: unchanged at every state* (PROVED). S* is the same, so the side is the same. On
   that side the outer flux is taken after the clip exactly if it is taken before it. If it is not taken, the speed of that side
   is not clipped, and the star flux uses no other speed.
4. *G before the clip: unchanged in all three orders, S\* before or after* (PROVED). In G at most one speed is clipped. Take
   SL > 0. If S* comes before the clip, S* > SL > 0. If it comes after, let
   `phi = pL - pR + rhoL (SL-uL)^2 - rhoR (SR-uR)(SL-uR)`. S* - SL is phi over a positive number, so phi > 0 before the clip.
   Setting SL to 0 raises phi by `SL (rhoL uL + rhoL (uL-SL) + rhoR (SR-uR)) > 0`. So S* > 0 after the clip. Both times the
   left side is chosen, and step 1 gives FL. SR < 0 is the mirror image.
5. *Outside G, what is left*: S* after the clip with its sign tested first, and no test of the outer speeds. TESTED only,
   and the flux can change. The table counts states out of 1457 without vacuum (`clip_changes`). If it changes, a failure of
   H3 is a FACT there, as for any code outside G.

| estimate | clip acts | acts in G | G lost, S* after | sign first, S* after | no outer test, S* before | no outer test, S* after |
|---|---|---|---|---|---|---|
| pressure, linearised | 467 | 390 | 14 | 2 | 7 | 5 |
| pressure, two rarefactions | 411 | 411 | 0 | 0 | 0 | 0 |
| pressure, two shocks | 462 | 436 | 14 | 1 | 3 | 3 |
| pressure, adaptive | 462 | 436 | 14 | 1 | 3 | 3 |
| one-sided | 710 | 173 | 4 | 172 | 224 | 184 |
| min/max | 227 | 227 | 0 | 0 | 0 | 0 |
| Roe average | 650 | 421 | 0 | 22 | 19 | 22 |
| Einfeldt | 623 | 410 | 0 | 12 | 17 | 15 |
| one-sided and Roe | 447 | 447 | 0 | 0 | 0 | 0 |
| one wave | 0 | 0 | 0 | 0 | 0 | 0 |
| pressure, linearised, mean of rho a | 474 | 392 | 14 | 2 | 7 | 5 |
| pressure, linearised, characteristic form | 616 | 268 | 9 | 71 | 89 | 82 |

The last three columns count states where the flux at 0 changes.

**Other sampling positions.** The clip is made for position 0. At another position x the flux can differ from the one without
the clip: for 0 < x < SL the left state becomes the left star state, and a star state next to a clipped speed is another one. This
does not clash with (ii-a) and (ii-b): they compare the pieces with the compiled function, and both use the same clipped
speeds. The properties are judged at 0 only, so the difference elsewhere is a remark.

### Planted swaps

Each swap is planted in the linearised pressure estimate, or in the estimate it names. The numbers count states out of 147
without vacuum. (1), (2) and H8 (i): the check fails. "nearest": SL or SR differs from those of the accepted estimate or
variant that agrees most often. "flux": the flux changes. "H1 to H15": properties that fail at our states and hold without
the swap. In the row "aL and aR", H9 is a FACT. Sound speeds are rational; other roots carry 60 digits, so this table is
TESTED, not proved.

| swap | (1) | (2) | H8 (i) | H1 to H15 | nearest | flux |
|---|---|---|---|---|---|---|
| outputs: SL and SR, after S* is computed | 147 | 133 | 138 | H3, H8, H10 | 147 | 98 |
| outputs: SL and SR, before S* is computed | 0 | 133 | 138 | H8, H10 | 147 | 98 |
| outputs: S* and SR | 147 | 82 | 115 | H2, H8, H10 | 147 | 96 |
| outputs: S* and SL | 147 | 85 | 108 | H2, H3, H8, H10 | 147 | 97 |
| outputs: SL and SR, before S*, only on paths with a shock | 0 | 96 | 101 | none | 110 | 65 |
| inputs: left and right state | 147 | 40 | 73 | H3, H9, H13, H15 | 96 | 145 |
| speeds: qL and qR | 0 | 0 | 0 | none | 110 | 99 |
| speeds: uL and uR in the pressure | 0 | 0 | 0 | none | 90 | 105 |
| speeds: aL and aR in SL, SR | 0 | 0 | 100 | H9 | 131 | 101 |
| speeds: left and right state in SL, SR | 0 | 42 | 73 | H9, H13, H15 | 147 | 142 |
| speeds: uL and uR in SL, SR | 0 | 42 | 62 | H9, H12, H13, H15 | 147 | 137 |
| speeds: pL and pR in the test of q only | 0 | 0 | 53 | none | 53 | 43 |
| two rarefactions: uL and uR in the pressure | 0 | 0 | 0 | H14 | 109 | 110 |
| two rarefactions: pL and pR in the pressure | 0 | 0 | 0 | H14 | 112 | 77 |
| two shocks: rhoL and rhoR in the weights | 0 | 0 | 0 | none | 131 | 84 |
| two shocks: pL and pR in the weights | 0 | 0 | 0 | none | 141 | 91 |
| adaptive: rarefaction and shock branch | 0 | 0 | 0 | none | 16 | 82 |
| clip: bounds exchanged, S* before the clip | 0 | 103 | 134 | H8, H10 | 146 | 118 |
| clip: bounds exchanged, S* after the clip | 0 | 103 | 134 | H2, H3, H6, H8, H10, H12, H13 | 146 | 118 |

- The last two rows were added with "Speeds clipped at zero": max(SL, 0) and min(SR, 0) on the linearised estimate. There
  "nearest" also counts the correctly clipped estimates. H8 fails at equal states, so they are a FAULT even without (ii-d).
- No plant is missed by all checks. Seven of the eleven swaps in the speeds are seen by (ii-d) alone, or by (ii-d)
  and the FACT H14.
- H13 fails for three swaps (left and right state at the entry; the state or u in the speeds) because the sampler then
  divides by zero, at 2, 6 and 9 sample states. It also fails for the clip with exchanged bounds and S* after it: at equal
  states with abs(u) < a both speeds become 0, so mL = mR.
- At one state all roots are rational: g = 5/3, WL = (20/3, 4/5, 0, 4), WR = (380/123, -17/6, 0, 304/41), p* = 19, qL = 2,
  qR = 3/2. The first eleven swaps change the flux there, exactly. (2) holds for all eleven: strongly colliding gases hide
  even SL and SR exchanged. So (2) must be decided for all states of a path. The same goes for (ii-d): at this state left and
  right exchanged at the entry gives the min/max speeds, and uL and uR exchanged in the pressure gives the one-sided speeds.
  Neither has the pressure-based speeds, and at other states neither has those of min/max or one-sided.
- **Never a fault.** These change no speed at any state, because the formula is symmetric: aL and aR, rhoL and rhoR, or pL
  and pR in the linearised pressure; the whole left and right state in min/max, the Roe average, Einfeldt's speeds and one
  wave. Exchanging pL and pR everywhere in q is the same swap as qL and qR.

Swaps inside the sampler, with the min/max speeds, and the properties that see them:

| swap | H1 to H15 |
|---|---|
| sampler: SL and SR in the region tests | H3, H5, H6, H7, H10 |
| sampler: S* and SR in the region tests | H3, H5, H7, H10 |
| sampler: S* and SL in the region tests | H3, H5, H7, H10 |
| sampler: FL and FR | H3, H5, H6, H10 |
| sampler: F*L and F*R | H3, H5, H6, H10 |
| sampler: SL and SR in the star formulas | H3, H5, H10 |
| sampler: SL and SR in S* | H3, H4, H5, H10 |
| sampler: FL and FR in the star fluxes | H3, H4, H5, H6, H10 |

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
- **V2 Mirror. FAULT for admissible states.** H7 on the vacuum route, for states that form vacuum. Decided: all states. Prediction: holds.
- **V3 No undefined operation on the path in use. FAULT for admissible states that form vacuum** (the others: H13). Denominators, roots, and powers of
  negative numbers (rule 6). Decided: all states or witness. Prediction: holds. (Added 29 December 2026: a witness is
  first checked by "Our reading at the witness" in rule 6, the exception flags included.)
- **V4 Agreement with the star flux at the border. FACT.** At `uR - uL = 2(aL+aR)/(g-1)` the vacuum flux equals the HLLC
  flux. HLLC is not exact there, so this fails for the textbook too: g = 5/3, WL = (1,-3,0,3/5), WR = (1,3,0,3/5) give the
  exact flux (0,0,0,0) and the HLLC flux (0,-12/5,0,0). We report the size of the jump. Prediction: fails.
- **V5 Vacuum test. FACT.** The code's test equals the condition above. If not: the region where it differs and the flux
  returned there. A floor on the sound speed or density can cause this. Prediction: holds.

**Which vacuum property judges which state.** *1 January 2027, after batch G was scored.* The exact condition of rule 10,
`uR - uL >= 2(aL+aR)/(g-1)`, border included, sorts the states, whatever route the code takes.

- *V1 and V2 are about states that form vacuum.* A state without vacuum that reaches the vacuum route is judged by H3. H7 rests
  on H3 there: it is not searched on that route. V5 reports the state. G needs an SL and an SR, and the vacuum route has none, so G is
  taken with the speeds that the estimator gives at that state.
- *V3 is about states that form vacuum, H13 about every other admissible state on the vacuum route.* So every admissible state there
  falls under exactly one of the two. H13 on that route is a FAULT inside and outside G, powers of negative numbers included. This
  narrows the text of V3 to what the judge already did. It is not a looser rule: an undefined operation that V3 no longer names
  is a FAULT of H13.
- *Strong collisions.* With one-sided speeds a collision with uL - uR > aL + aR is always outside G (SR < SL). If the vacuum route
  returns a wrong flux there, V5 reports it with the flux and it is no FAULT, even where the router alone is to blame. This is a
  real mistake in the code. We report it, but we do not call it a FAULT, because outside G we promise nothing about the flux. A weaker
  collision that another routing mistake sends to the vacuum route can lie inside G, and then it is a FAULT of H3.

*Example, TESTED* (single precision, tolerance 1e-3, random states; not a proof). With g = 5/3 a file tests `jump^2 >= 9 sum^2` where
`jump >= 3 sum` is meant (jump = uR - uL, sum = aL + aR), so strong collisions take the vacuum route too. We compared it
with the same file with the test corrected, at 26,797 strong collisions, all outside G:

| speeds | states | the file | the corrected file |
|---|---|---|---|
| SL > 0 > SR | 20,202 | same flux as the corrected file; the mirror fails at every state | the mirror fails at every state |
| both negative | 3,275 | wrong flux at 2,235, the mirror fails at 2,235 | the mirror fails at 0 |
| both positive | 3,320 | the mirror fails at 2,276 | the mirror fails at 0 |

In the first row both files ask for the left side first, and that breaks the mirror, not the vacuum test.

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

## Limits of memory, and the record as it comes

Fixed on 31 December 2026, before the code. Time limits (`clock.py`): 60 CPU seconds for a path in a proof, 300 for a proof,
a safety limit for a search (next section), and ten times as many seconds of clock time behind each. A run could still end without any record, because the
memory ran out first, and because the record was written only at the end.

*What is measured.* The resident memory of the judge's process (`/proc/self/statm`), at every 0.1 s of its CPU time, by a timer
beside those of the time limits. It is the memory of the whole process, since the objects of one proof cannot be told from
those that others share. So neither limit below is a limit for one proof: what earlier steps left in memory counts too.

*Two limits.* Four judges must fit into 31 GB, with room for the system and the compilers. That gives 6 GB for each, in
all. This hard limit is set in the kernel, on the address space (`RLIMIT_AS`), which is never smaller than the resident
memory. The soft limit is two thirds of it, 4 GB, and the timer looks after it. A process that already has a smaller hard
limit keeps it, and gets two thirds of that one as its soft limit. The numbers come from the machine and not from any file
we judged. So the soft limit is two thirds of the smaller of 6 GB and an existing kernel limit: 4 GB in a full run, 2.67 GB in a
test run under a kernel limit of 4 GB. Verdicts from a run under such a smaller limit are never compared with scored ones.

*Known gap.* One long call into C that stays below 6 GB is stopped by neither the limit of memory nor the limits of time until it
ends.

*Why both.* A handler of a signal runs only between two steps of the interpreter. One long call into C, such as a power of an
integer, is not interrupted: it can grow past the soft limit until it ends or an allocation fails at the hard limit. Python
then raises `MemoryError`, which we treat like the soft limit, with the hard limit in the text. A C library that aborts when
it gets no memory would end the process, so none may be under the proofs: the polynomials and integers are Python's own. The
record written so far survives that too.

*What a stop does.* It ends the innermost step that has a limit: one path of a proof, one proof of a whole property, one search for
witnesses, one check of the joining, or one proof on one path of the estimator. Its text is "memory limit of 4 GB reached".
From there on it is treated as a stop by the time limit:
- A path or a property whose proof was stopped is UNKNOWN, never VERIFIED. A path whose proof of emptiness was stopped is open,
  with the cause "memory limit"; it is never "empty" and never left out.
- The search for witnesses still runs after a stopped proof. A search that is stopped keeps the witnesses it found, and its
  message is in the notes of the property.
- A check of the joining that is stopped is UNKNOWN, or BLOCKED if it had already met a state where our reading is not the C.
  Then (ii-a) is not TESTED and nothing is VERIFIED. A stop inside the test of a planted mistake leaves the plant missed,
  which blocks, or, if it ends the whole row of plants, makes that row UNKNOWN: the row then says that the plants were
  not tested.
- A stop outside every step ends the direction: all its properties are UNKNOWN.

*The next proof.* After a stop the memory must come down, or every later proof would start at the limit. The stack of the
stopped step is cleared and the caches are dropped, each one whole. A cache here only keeps results that would be
computed again: what is infeasible, how an integer splits, the states after a condition. An entry is put in when its result
is complete. Nothing that is data and only looks like a cache is dropped (`J["cache"]` in `wiring.py` holds the inputs that
the pieces got). If the memory is above half the soft limit when a step begins, and a quarter above what the
last drop left, the caches are dropped as well. So a stop
can cost a later proof time, but cannot make it show something false.

*The order of the proofs.* An UNKNOWN by the limit of memory may depend on what was proved before it: tables, readings and states
that are data stay, and Python does not give all freed memory back. A proof that ends just below the soft limit when it runs alone
may then be stopped after others. This can turn a verdict into UNKNOWN, or into BLOCKED if the test of a planted mistake is stopped,
but never into VERIFIED. The record gives the order of the proofs.
Measured on the proof of H3 of one real code with 141 paths, whose process has 84 MB at its peak, in a fresh process each time. With a
soft limit of 83 MB it proved 124 paths alone and 123 after the proofs of H1, H2, H6, V1 and V3, in two runs of two: one path more
was stopped by the limit. With 84 MB it proved 124 alone, and after the others 124 in one run and none in the other, where the whole
proof was stopped. With 85, 86 and 87 MB there was no difference. So the verdict of a path does depend on the order near the limit. The limit
of a full run is far above what this code needs, about 230 MB in the whole judge.

*The searches added on 31 December 2026* (order of the conditions, speeds side by side, small sizes, exact zeros of the speeds) are
steps with both limits like the others: 60 CPU seconds for the conditions of one path, the safety limit for a search. A stopped comparison of
the order leaves the path to the other proofs. A stopped search at small sizes keeps the states it had found, and they go through
the same comparison with the C as all others. A stopped search for exact zeros keeps its states too. They are judged with the
others, and all who use them (H12, H13 and H15 in both parts) take this list: the search is made once per direction and is not begun
again after a stop. The stop is written into the record with its cause.

*Why not a child process for each proof.* A child gives its memory back for certain. But the proofs share their caches, the
tables of nodes, the readings and the states of the searches, and a child's additions are lost or have to be sent back.
It would also make a new kind of failure (a child that dies
without a word) in every proof. We take the child's one advantage, a kernel limit, for the process as a whole.

*The record as it comes.* The output file is written when the mapping is read, after the joining, after each property and after each
direction: to a temporary file beside it, which then replaces it, so at each moment the file is whole. Until the end it has
`"complete": false`, the names that are "open", the finished directions under "finished directions", and the current one under
"in progress". There each verdict is called "provisional verdict", because a refused piece, a disagreement in the
roles or a block can still withdraw it. The key "directions" is missing until the last write, which has
`"complete": true`. `records.read` refuses a record that is not complete, and everything here that reads a record uses it.
Records without the key are older: they were written only at the end.

*In the record of a run*: the two limits in force and the standard ones (4 and 6 GB), whether they are the same, and for each property
the peak of the resident memory while it was proved and searched. One line for each goes to stderr when it is done. Also the order of
the proofs within the file, the number of judges that ran side by side (from the environment variable `JUDGE_JOBS`, "not told"
without it), the swap space (`/proc/swaps`), and sympy's version and its ground types. The judge refuses to start unless the ground
types are Python's own: with gmpy2 an allocation that fails aborts the process and no `MemoryError` is raised.
For each file the record also has how many paths were hit, shown empty, and neither, summed over directions and pieces.

*Rule for scored runs.*
- A file is *audited* if it has a complete record AND no direction is BLOCKED, whatever it is blocked by, AND none was refused or stopped as
  a whole (next point). One blocked direction is enough: the file is then not audited, and what each direction showed is listed apart.
- The same holds for a direction the judge refused to read, or stopped as a whole, at a limit or by an error while reading: all its verdicts
  are UNKNOWN, and its record has no list of what blocks it. One such direction is enough: the file is not audited. It is listed apart with
  the reason, next to what the other direction showed, if there is one. There is no rerun.
- A single proof or search stopped at its limit is another case: it can leave its own check UNKNOWN, and those that rest on it. The file can
  still be audited, unless the stop blocks the direction ("What a stop does").
- UNKNOWN by the limit of memory: no rerun.
- The whole judge was killed on a file: no complete record, so not audited, and there is no rerun. The one exception: the kernel log
  shows an out-of-memory kill of the judge AND gives the judge's own resident size as below 6 GB. Then there is one rerun, alone on
  the machine. If the size is not in the log, there is none.
- The result of the rerun stands, whatever it is. Both are kept.
- The judge ends by itself without a complete record: so the file is not audited, and there is no rerun.
- A file that is not audited, for whatever reason, stays in the denominator. It counts as not caught and is never left out of the rate.
- A file is cut off when the runner or the machine stops before the judge ends, and the kernel log shows no out-of-memory kill of the
  judge. Cut off once, it runs again from its beginning. Cut off a second time, for whatever reason, it has no complete record,
  so it is not audited, with no further attempt. The cuts are counted over all attempts of the file, the rerun alone included.
- The summary gives each cut with its times: when the attempt began, and when the next start of the runner found it cut off. The runner
  is never stopped by hand to get a new attempt.
- The partial record of every cut attempt is kept and published beside the full one. If it had decided a verdict that the full record
  gives otherwise, the summary names the direction, the property and both verdicts. A property that was still open there, or had UNKNOWN or
  BLOCKED, is no difference. The verdicts of a partial record are provisional, so a difference has to be explained, and the full record
  stands.
- Swap space that appears during a run, or can no longer be read: no new file is begun, and the running ones finish.
- The kernel log of every scored run is kept. If it cannot be read while judges run, they go on: the last saved log stays and the runner
  tries again. If it cannot be read for five minutes after a kill, the file has no complete record, so it is not audited,
  with this reason, and there is no rerun.

`scored_run.py` runs a list of files by these rules, and `test_scored_run.py` tests it with a small stand-in for the judge. Its
summary names the files without a complete record, and for each other file the directions that are BLOCKED and by what. It does not
decide which files are *audited*, and the denominator is not its work.

*Measured, after the code was written.* How far above the soft limit the process got before it was stopped, with soft limits of
0.5 and 1 GB: 34 MB while a polynomial grew, 40 to 55 MB while a list of lists grew, and 390 and 650 MB while one list was
doubled again and again, since one doubling is one call. Afterwards the process had at most 11 MB more than before. One power of an
integer went from 90 MB to a hard limit of 4 GB without a stop by the timer, in 70 s. The allocation then failed with a
`MemoryError`, the memory fell back to 84 MB and the judge went on. A long call that stays below the hard limit is stopped by
nothing before it ends, neither by this limit nor by those of time.

*What had grown.* Not a cache and not a polynomial, but one integer. A constant such as 1.6666666666666667 is read as that
decimal number, so (g-1)/(2g) is a fraction whose denominator has 17 digits, and a power with it is a root with an index k of 17
digits. The code that bounds roots (`textbook.iroot`) computed 2^(k-1) for its first step: an integer of about 10^16 bits. Now it
answers 1 at once when 1 <= n < 2^k, which is the whole part of the k-th root of n there, by its definition. The search for a
rational root (`reals.rational_root`) computed r^k for the guesses r near the root in floating point, to compare it with n.
For r >= 2, r^k = n needs k < bits(n), so that no other power is computed. Neither change makes a proof weaker: both
functions give the same values as before. Two codes on which the judge had been killed at 25 and at 32 GB now
need 191 and 175 MB, and no limit of memory is reached on them.

Tests: `test_memory.py`, `test_search_limits.py` (the searches of 31 December) and `test_runs.py` (what the record says of the run).

### Running the tests

CI does not run these tests: it runs `tests/`, and nothing there reaches this directory. By hand, from the top of the
repository:

    uv run --with sympy==1.13.3 pytest -q research/code-audit/hllc
    uv run --with sympy==1.13.3 python research/code-audit/hllc/textbook.py

One run of everything takes about five minutes. The eight groups below do not overlap and together are all 220 tests. Each
takes about a minute or less, longer if the machine is busy. Run them side by side, at most four at once:

| `-k` | tests |
|---|---|
| `"planted_swap and (outputs or inputs or speeds)"` | 12 |
| `"accepted or (planted_swap and not (outputs or inputs or speeds))"` | 20 |
| `"correct_clip and linearised"` | 3 |
| `"correct_clip and pressure and not linearised"` | 3 |
| `"correct_clip and not pressure"` | 6 |
| `"every_order"` | 12 |
| `"(test_vacuum or test_witness or test_identity) and not accepted"` | 97 |
| `"not (planted_swap or accepted or correct_clip or every_order or test_vacuum or test_witness or test_identity)"` | 67 |

### Exact zeros: the class and the order of a witness

Added 31 December 2026, before its code. It adds fields and an order to the witnesses of H12, H13 and H15. No verdict changes:
H13 and H15 still say FAULT, and H12 says FACT, never FAULT.

**Class.** A witness is *undefined* if the formula has no value at one of its states and the compiled code shows it there (rule 6).
Every undefined witness of H12, H13 and H15 has the field `class`, and the field `textbook` says the same in words. This holds for
the states found by solving and for those that the ordinary states meet by chance.

| `class` | when | what the row says |
|---|---|---|
| `textbook gap` | an accepted estimate matched, and its textbook formula has no value at this state either | the estimate itself has this gap, it is not a mistake in the coding |
| `ordinary` | the textbook formula has a value there, or no accepted estimate matched | the code does not follow the textbook there, or there is no textbook formula to compare with |
| `not compared` | an accepted estimate matched, but our textbook formula of it does not cover this state (it is written for equal transverse velocities) | "not compared with the textbook": an ordinary failure, but the row does not call it a mistake in the coding |

- `textbook gap` needs a textbook formula that is exactly without a value, at this state. A near zero is not enough.
- The class compares states, not divisors. A mistake that adds a zero of its own at a state where the textbook has none is
  `ordinary`. If it adds one only at states where the textbook has one too, the class does not show it.
- H12 and H15 have two states. The class is taken at the state without a value. If both count, the later one in the order
  below is not used: the witness has the class that comes first.
- A witness whose formula has a value at both states has no `class`. We call it *finite*.

**Known limits of the class.** Added 1 January 2027, after the rehearsal files were seen, before the audited code was. It changes no rule and
no verdict.

- The class asks whether the estimate, S* and the star formula of the side in use have a value, not whether the flux has one. If the whole
  fan lies on one side of the face, the textbook flux is FL or FR and has a value, also where S* has none. A code that returns no number
  there fails by its own coding, and the witness is still a `textbook gap`. One rehearsal file shows it, at 4 of its 40 witnesses.
- At SK = uK on the side in use, with S* defined, the listed energy formula divides by mK = 0, and the witness is a `textbook gap`. The gap
  belongs to this way of writing the formula: with rho*K = mK/(SK - S*) put in, the pressure term is (S* - uK) pK/(SK - S*), and the star
  flux has a value. One rehearsal file shows it, at 10 of its witnesses.

**Order.** Inside a path the witnesses are kept and shown in this order: finite, `ordinary`, `not compared`, `textbook gap`. Within one
of these the order found stays. The order is applied before the cut at 20, so a finite witness found late takes the place of an
undefined one, and "witnesses seen" still counts all. Between paths with the same verdict, a path is named by its first witness in
the same order. H13 has no finite witness; the order of the classes still applies. "H13 at the speeds" shows one state: those where
the class is `ordinary` are asked first, then `not compared`, then `textbook gap`.

**Zeros that floats miss.** Added 31 December 2026, before its code. At a state found by solving, the divisor is 0 over the reals. The
compiled code can still compute a tiny number that is not 0, because its own steps round, and then both builds give finite values.

- Such a state shows nothing, so H13 stays UNKNOWN if there are only such states. The row of "H13 at the speeds" then says what
  happened: at how many states the divisor is 0 over the reals but not in floats, and for one of them the divisor and the quotient by
  it (S*, if the divisor is mL - mR) of our rounded reading. These two numbers are called the numbers of the compiled code only if both
  builds give the outputs of that reading there. A small divisor is no witness, however large S* is.
- From each such state we look for a relative of it where the rounded divisor is 0 too. With whole numbers r and s, both sides are
  scaled: rho by r^2, p by r^2 s^2, all velocities by s. Every formula in the right units keeps its zero, since each divisor is only
  multiplied by powers of r and s. We do not rely on that: `exact` decides the zero again at the new state.
- r and s are odd: r = 1, 3, 5, 7 and s = 1, 3, ..., 15. A power of 2 in a velocity or a density only moves the exponents, so the
  steps round in the same way and the same number that is not 0 comes back. An odd factor changes the digits. r^2 and not r, so that a
  rational sqrt(rho) stays rational.
- That is 31 tries for a state besides itself, and the first hit ends them. The number is a choice, not a proof: if one try in ten
  hits, by chance and independently, 31 tries all miss for 4 states in 100. There are at most 72 states to start from, so at most
  2232 tries for a direction. The numbers are the same for every file.
- A hit is only a new state. It joins the states found by solving, with no other standing: rule 6 must show it on the compiled C,
  and it gets its class like the others. No hit proves nothing.
- A formula without an exact zero has no state to start from, so there is no try and no hit.

### What the second direction may take over

**Added 1 January 2027, after development files showed the mistake.** If the formulas of the estimator are the same in two
directions, a proof about them is made once and holds for both. Nothing measured is taken over: the sample states, the inputs
and the flux of every witness are made in the direction whose row shows them, with its own compiled entry function, by rule 6.
If this direction gives no witness of its own, its row is UNKNOWN, not FAULT, even where the direction judged first has a FAULT.
(This sentence reworded 1 January 2027, after batch G was scored.)

## Searches and the load of the machine

Fixed on 31 December 2026, before the code. No hit, witness or verdict may depend on how busy the machine is. CPU seconds are not
enough for that: the same work takes more of them when other jobs share the caches. The only exception is a proof: whether it
ends within its limit may depend on the load, and then the answer is UNKNOWN on one side and decided on the other, never two decided
answers that differ.

*The scan* (`scan.py`; it had 120 CPU seconds). `Scan.run` and `Scan.at_constants` each stop at a fixed number of runs, **400,000**,
the same for every file. A run is one state given to the estimator; the states taken over from the other direction count too. The other
ends stay: 15 rounds or turns without a new path, and every path hit. The number, the seeds (5 and 6) and the order of the states are
constants of the judge. The record gives the number asked for, the number done, and what ended the scan.
The reason for the number: the largest count that any recorded development run reached is 317,963, so no file is scanned less than
before. It is not chosen from the paths it hits. If a file is too slow with it, we report the time and do not lower the number.
(Added 1 January 2027, before its code: the third scan, `Scan.closing`, follows the same rules with the same number of runs and seed 7.)

*Safety stop.* 1,200 CPU seconds for each scan. When it is reached the result stands, and the record says so and that the list of hits
may not repeat.

*The other searches* are finite already and need no new number. They have a safety limit of their own, `clock.SEARCH`, apart from the
limits of the proofs and well above the slowest search with four judges side by side: 3,600 CPU seconds. These are the searches
for witnesses, the comparison of the joined reading with the compiled function, the search at small sizes (its count of 20,000 runs
stays), the search for exact zeros, and every other step that yields states, hits or witnesses. The record names the search when the limit is
reached. A limit of memory stops a search as before.

Measured after the code, on four development files with four judges side by side, part of the time with test jobs beside them: the slowest
search took 305 CPU seconds, the slowest scan 342 with all its 400,000 runs. No search and no scan met its limit. The number 3,600 was
chosen before this measurement and is kept.

*What a stopped search leaves.* All that it had found is kept and used. A confirmed witness is never thrown away. This holds for the
search for exact zeros too, whose states are judged like those of a finished search.

*What one search may take from another.* Nothing that depends on time.
- The scan of the second direction gets the states found in the first, which are the same in every run unless the first scan met its safety
  stop. In that case the entry of the second scan says so.
- It does not get the list of paths that the first direction showed empty. That list comes from proofs with a time limit, and the
  scan used to stop earlier when only such paths were left.
- The pool of random states is shared by all searches for witnesses. A state drawn when a search is stopped is drawn again by the next
  one, so the pool is the same wherever the stop fell.
- The search at small sizes leaves out the paths whose conditions contradict each other by order alone, a proof with a limit. Its
  states and their order do not depend on that list. If the proof is stopped, the search goes on longer for a path that is most likely
  empty, and what it finds for the others is the same.
- The class of a witness at an exact zero may rest on (ii-d), a proof. If that proof is stopped, the class, and with it the order in
  which witnesses are named, can differ. The list of witnesses and the verdict do not.

## Scratch arguments and further outputs

Fixed on 1 January 2027, before the code. Ordinary C hands a function memory that is neither an input nor one of the outputs of the table
of roles: work space of the caller, or a second result such as the conserved state beside the flux. Such a parameter, a struct, an array
or a pointer to one number, of the entry function or of a piece, has the role `scratch`.

**One role for both.** Work space and a further output make the same claim: the function writes there, and the value from before the
call is never used. Whether somebody uses what is left is not a claim of the mapping. Inside the files the judge sees the calls and
follows the value; outside them nobody can see it. Two roles would ask the writer of the mapping for something that changes nothing.

**The claim is checked, never assumed.**

*S1, the reading.* The function is read with the parameter unset, like a local variable without a value. Reading a number of it that this path has
not written yet is refused, on every path, also if the number would cancel (`0*w[0]`, `w[0] - w[0]`), is used in a condition only, or
is one of several. So no formula, condition, divisor or call of an accepted function contains a value from before the call: the function
is read on all its paths, or not at all. A call of a function that is read follows what that function does. If the call is cut (a piece called
by the entry function), the piece must not use a number that the calls and statements before it may have left unset. This is shown first
without looking at which paths go together, and if that fails by joining all paths; if that fails too, the file is refused.
(1 January 2027, after batch G was scored: a check that ignores which paths go together also counts pairs that never occur. So it can
refuse a right file, never accept a wrong one.)

*S2, the compiled function.* The entry function and each piece with a scratch parameter are compiled as audited and with IEEE
arithmetic, and called with the parameter filled with NaN and with two different finite patterns. The outputs must be the same bits, and each
number of the scratch must be the same bits or still the filling. The states come from both routes, where there are two. This check alone proves
nothing: it is a few states, and a compiler may remove a use. It is there against a mistake in the reader. A difference refuses the file.

**What is written there.** The value that the C writes is carried to where the caller uses it: in the formulas of the reading, and in
the joined reading of (ii-a) and (ii-b) as numbers. It is never a fresh input and never our textbook value. On a path that does not write a
number, the caller keeps its own old one, and if that was never set and is used, S1 refuses the file.
It follows that a mistake in it is found when it changes the flux. We have no formula of the textbook for it, so a mistake that the flux does
not show is **not judged**. The record names each scratch parameter and says so.

**The scratch of the entry function** is not an output. What is left in it is not judged, and the record names it. It is not counted as "more
written than the outputs" when the compiled function is called.

**Overlap.** Inside the files the calls are seen. One struct or array that goes to two parameters of a function, one of them written, is refused as
before, and for a scratch parameter there is no exception at all. For the entry function, and for a piece seen alone, we **assume** that the scratch
does not overlap an input or an output. For a piece the calls show it. For the entry function nothing does: the record lists it as an assumption.

**Refused, with a message of its own:** a scratch parameter that is const; that the function never writes; that is a number passed by value; one
member or one element as scratch where the rest has another role; the role on a vacuum test, which is never read on its own.

**Refused, and this is a limit of the judge, not a mistake in the file:**
- The entry function uses what the *estimator* leaves in a scratch parameter. The proofs and the searches know the estimator by its
  speeds only, the same limit as for a number that it returns. What the other pieces leave may be used.
- A function with a scratch parameter that cannot be compiled and called alone, because S2 is then not done.
- A pointer parameter of unknown length that is handed on to a cut call, always so for the *estimator*, when the callee does not show how many
  elements it reaches (next section). If the callee is another piece, it is then read as a part of the entry function, like a call
  that hands on one array twice, so nothing is lost but (i) for its arguments, which is UNKNOWN.

**Not settled:** the entry function passes what one piece left in its scratch parameter on to another piece, as an input with a role. (i) does not
know the value as one of the two states, so (i) and (ii-b) are UNKNOWN, right or wrong. (ii-a) and the properties follow the value as
everywhere, so a wrong one is found by the flux. The same holds for a state that goes to the flux function.

Also not settled, and named since 1 January 2027: a number made from the state that the vacuum solution wrote, such as `1.01*w[0]`, that goes to the
flux function in the place of a part of that state. Before, (i) left it out without a word, and only V1 showed it. A detour that changes nothing,
such as the maximum with 0, is named as well. A copy is the same number, so there nothing changes. The record then says UNKNOWN for (i) and
for what needs it, and a wrong one is still found by the flux.

**Not checked:** which of two results of a *piece* is its flux. If the mapping calls the flux of a piece `scratch` and the other result `flux`,
nothing is refused. The flux of the entry function is read from the code and not from these two roles, so its verdicts are the same.

## States on the wrong route

1 January 2027, added after batch G was scored.

**The gap.** By rule 10 a state without vacuum is judged by H3 also if the code sends it to its vacuum solution, and a state with vacuum is judged by V1
also if the code sends it to the ordinary solver. The states for both came from the small fixed pools. A vacuum test whose border is wrong by a
moderate amount sends only a small part of all states to the wrong route, and of those without vacuum few are in G. Such a file got UNKNOWN for H3.

**The search** (`misrouted.py`, used by H3 and V1 after their pools). For each direction of the face, and for each of the two questions:
- Up to **100,000** pairs of states are drawn with a fixed seed. Their sound speeds are rational. The ratio of the densities goes up to 2^12, that
  of the sound speeds up to 2^10. Without vacuum: uR - uL spread from 0 to the border, close to the border, and strong collisions. With vacuum: the
  border itself, close to it, and far beyond it.
- Double arithmetic selects. The code's own conditions before the call of the estimator, as read, say which route it takes. The exact condition
  `uR - uL >= 2(aL+aR)/(g-1)` says which one it should take. For H3 the state must also be in G, with the speeds that the estimator gives there.
- It ends after **200** selected states off the border (at most 40 more at the border, closer than 2^-20), or after the first **20,000** draws if none of
  them is on the wrong route. These are counts, not times, so the result does not depend on the load.
- The selected states go to the exact check that the states of the pools go to: exact route, exact values, tolerance, and the flux of the
  compiled C. Nothing found by the selection alone is a witness. The right flux on the wrong route is no FAULT.

A code without a vacuum route pays nothing. One whose vacuum test is right pays about one second for each question. A wrong test costs some seconds. The record
has the counts under `wrong_route`. Each V1 witness on the ordinary route says whether it is in G; V1 does not ask for it.

**Finding nothing proves nothing.** The verdicts stay UNKNOWN or TESTED as before, and VERIFIED comes only from a proof.

**At the border itself** the two fluxes differ by a jump (V4), so the side that the rounding takes matters. Two cases are no FAULT:
- *The arithmetic rounds the other way.* The route is taken from the exact conditions, and a witness needs the code's formula on that route to
  be wrong. So a right test that rounds the other way never gives a witness, in any form in which it is written.
- *A constant is rounded on its own*, such as `3.0000002f` for 2/(g-1). Read exactly, the code's border is then off by about 1e-7, and a state at the
  exact border is on the wrong side. Rule 5 calls the rounding of a stored constant a remark. So such a state is a remark, "rounded constant at the border", and
  no witness for H3 or V1, if it is at the border or within about 2^-20 of it, and the code would take the other route if sides of a condition
  not farther apart than **2^-20** of their largest term, *but not equal*, counted the other way. Exactly equal sides stay a witness: that is `>` for `>=`.
  *1 January 2027, after batch G was scored:* the scale for the state, exactly as in the code: with full = 2(aL+aR)/(g-1),
  |uR - uL - full| <= 4 * 2^-20 * (|uL| + |uR| + full). The remark prints the first such state with both fluxes, the one of the C and
  the expected one. V5 stays a FACT.

What this gives up: a wrong border that is off by less than about 2^-20 is not called a FAULT. If a constant is rounded on its own *and* `>` stands for `>=`,
the two cannot be told apart at the border, and it is a remark.

**Limits.** If the code calls its estimator before its vacuum test, the reading has no separate vacuum route, and the search is skipped. An early return for a
supersonic state before the estimator counts as the vacuum route here. In a right file their flux is right, but they use up part of the 200. Only sound speeds
that are rational can be judged exactly, so only those are drawn. V5 stays a FACT.

**The roles of the vacuum test.** No verdict uses them, so they are checked by calling the compiled test alone and comparing it with the route. States close to
the right border were left out, because rounding decides there. A wrong test has its border somewhere else, and one state exactly on it gave the message
that the roles are wrong, which turns every VERIFIED into UNKNOWN. Now a disagreement does not count if the compiled test gives the other answer once one of
its inputs is moved by at most 4 units in its last place. Roles that are exchanged disagree at many states away from any border, so they are still named.
Exchanging aL and aR in a test that is symmetric in them changes nothing, and is not named.

## How many elements a pointer parameter has at a cut call

1 January 2027, written before the code. Until now a parameter `float *work` of the entry function that went on to the estimator was refused,
because the pointer carries no length and the joined reading has to know which numbers a cut call may read and write.

**The rule.** If a length is declared on the way (an array of the function, a parameter `float f[4]`), nothing changes. If none is, the
callee decides. Its body is read alone, with the int arguments of this call, on all its paths, and the length is the smallest one that
holds every element that some path reads or writes through the parameter, itself or in a function that it passes the pointer on to. From
there everything is as if this length had been declared: all elements up to it are recorded before the call, and can be new after it. This
holds for a parameter that the callee only reads as well as for one that it writes.

**Corrected** on 1 January 2027, after the first code and a first run, and before the code was changed. The first version took only the elements that
are reached, which can leave gaps, where a declared length has none. One control of the joining step takes the estimator at the *other*
direction and puts it in the place of this one. With the components in the order density, velocity, velocity, pressure it then needs
the velocity that lies in the gap, which was not recorded, and the control stopped with an error. That step stayed UNKNOWN; no verdict was wrong.
What remained: if the other direction reaches *past* the smallest length for this one (density, pressure, velocity, velocity), the same
control still stopped and the step was UNKNOWN. A declared length does not have this limit.

**Both directions.** 2 January 2027, written before the code. The mapping gives the int values that each function has at either direction. If a
pointer parameter has no length, the callee is now read alone with the values of this call and with those of both directions, and the length is the
largest of the smallest lengths. So it is the same at both directions. Nothing else changes:
- A longer length does what the same length declared in the file would do: more elements are recorded before the call, and for a parameter that the
  callee may write, more can be new after it. The values, the conditions and what the callee itself computes stay the same. So a longer length
  can only add inputs and unknown numbers, and it can add a refusal: a scratch array that is read before all of it is set.
- The assumption on the caller's memory grows, for the reading of this direction, to what the other direction needs. The file is audited for
  both, and there the caller needs that memory anyway.
- If the callee cannot be read alone with the values of the other direction, those values count for nothing, and the length is the one of this call.
  The reading of the other direction then gives its own refusal. If it cannot be read with the values of this call, it is refused, as before.
- Without a mapping (the general audit) there is only this call, as before.

**Why this is enough.** An index is an int that is known while reading. It does not come from memory, so which elements a path reaches does
not depend on the values behind the pointers, nor on whether two of them overlap. All paths count, also those that no state takes, and so do
the elements in between. That can make the length too large, never too small.

**Refused as before,** with the same message, if the callee cannot be read alone: it has no body here; an index is negative, or not a known int;
an int parameter has no fixed value; there is a loop (the reader has none, not even with constant bounds); pointer arithmetic (`s + 1`, `*(s + k)`);
the pointer is cast, compared or stored where the reader does not follow it; recursion; an index outside a length that the callee
declares; a number of a scratch parameter is used before it is set. One refusal of a function read alone does not count here: that
some path leaves an output unset. It says nothing about which elements are reached.

**An element written on some paths only** is treated as with a known length. It is new after the call, because the callee may have
written it, and its value from before is recorded beside it. Where the cut is joined, a path that does not write it gives the value from before. If
that was never set and is used, the file is refused.

**What is claimed, and of whom.** The length is a fact about the callee. That the caller of the entry function provides so much memory is
an **assumption**, which no file of the audit can show. The reading lists it under "elements": for each array parameter, the
smallest length with which all that is reached lies inside. This is assumed for every array parameter, also a declared `float f[4]`, because in C the
4 promises nothing. The record of the judge says it in its notes for each pointer parameter of the entry function that declares no length:
its name, the number of elements, and that they are assumed of the caller. No verdict depends on that note.

**Overlap** needs nothing new. Two parameters are taken to be separate as a whole, whatever their length, and each pair where a write makes
this matter is listed. The same pointer given twice to a cut call that writes through it is refused.

## Decimals that are gamma as a machine number

1 January 2027, written before the code of this rule.

**The gap.** C files often write gamma as a decimal, such as `1.666666666667f`. We read it as that decimal. The mapping says 5/3. Over the reals
the code then has another gamma than the textbook, no identity holds, and a right file ends UNKNOWN on nearly everything. The compiled C
cannot tell the two numbers apart: both are stored as the same float.

**The rule.** Let c be the number that C stores for a literal: the nearest float with an f, the nearest double without. The list for the g of the
mapping is, in this order:

g, g-1, g+1, (g-1)/2, (g+1)/2, 1/g, 1/(g-1), 1/(g+1), 2/(g-1), 2/(g+1), (g-1)/(g+1), (g-1)/(2g), (g+1)/(2g), 2g/(g-1), 2g/(g+1), g/(g-1).

If a number e of the list is also stored as c, rounded to the type of the literal itself, the exact view reads the literal as e.

- *The literal is exact in its type* (`1.5f`, `0.25`): it stays what it is.
- *The decimal is a number of the list* (`1.4f` for g = 7/5): it stays what it is.
- *Several numbers of the list are stored as c:* the first one in the order above is taken, so g comes first. If they are different numbers, the
  record names the others. This needs a special g: for no g = p/q with 1 < g <= 3 and q < 120 does it happen, in float or in double.
- *The type is that of the literal*, not that of the operation it stands in. `GM - 1.0` with GM = `1.6666666666666667f` has the float for GM and is done
  in double; GM is compared as a float. `1.666666666667` without f is not the double nearest to 5/3, and stays a decimal, also if it is then
  stored in a float.
- *The list is closed.* Another expression needs a reason written here first. The literal alone is compared. A number computed from literals is not.

**Examples.** For g = 5/3: `1.66666666666666667f`, `1.6666666666666667f`, `1.666666666667f` and `1.6666666f` are 5/3, `0.66666667f` is g-1.
`1.6666667f`, `1.666667f`, `1.66667f`, `1.6667f`, `1.666f`, `1.67f` and `0.6667f` are other floats and stay decimals. So does the literal in
`static const float G = 1.666666666667;`: it is a double, and not the one nearest to 5/3, though G then holds the same float as 5/3. For g = 7/5: `1.40000001f` is the same float
as `1.4f`, so it is 7/5; `1.40000001` is another double and stays. A file that says 5/3 under a mapping with g = 7/5 gets nothing from this rule.

**Why it is sound.** The program contains only c. The decimal and e are two real numbers that stand for c, each at most half a unit in the last
place from it (at the ends of a binade, half the larger unit). So reading e is no worse than reading the decimal, which was our choice and not the program's.
What c itself does instead of e belongs to the rounding, which no verdict over the reals covers. A literal that is stored as e by accident and
does not mean gamma does no harm, for the same reason. This is an argument, not a formal proof.

**What keeps the constant of the C.**
- The second reading, with rounding, and so the bit-for-bit test: it uses c, as before. e is rounded to c, so nothing could change there.
- The copy in double. It turns `1.666666666667f` into the constant `1.666666666667`, which is not the double nearest to 5/3. Our reading in double
  takes the decimal of the text too, never e. Both sides are the same program, compared bit for bit, and agree. The copy is compared only with this
  reading, never with the exact view or the textbook, so its distance from 5/3 (about 3e-13) decides nothing and no tolerance is changed.
- What C does with a constant (0 or inf once compiled) is asked of the decimal and c.

**What changes in the rules above.** In "Constants stored in a float" and in rule 5, "the decimal number in the text" is e for a literal read this way. The
numbers that only rounding can reach are then those between e and c. In "States on the wrong route", a border constant that is stored as a number of the
list is no longer "rounded on its own": the border is exact, and `>` for `>=` can be seen there.

**What the record says.** Each direction lists under `constants` every literal read this way: its text, its type, the lines where it is used, e and its
name in the list. For a macro this is the line of the use. The reading of the direction is the one with the integers of the mapping, and the one of the
joining part with the integers that the calls really pass. A wrong call can pass others, and the callee then computes with other literals. What only
a control reads, such as a piece for the other direction, is not listed. Each verdict of such a direction that is not UNKNOWN has one note, for example
"1.666666666667f read as 5/3 (g), the same float". The note says what the reading of the direction contains. It does not say that this verdict needs it.

The list also has the decimals that look like a number of the list and are not stored as it: at least three significant digits, and less than one unit
of the last printed digit away, such as `1.6666667f` for 5/3. Their entry says that the constant of the file is not that number as a machine number. That
is a remark and the likely cause of an UNKNOWN. It is no FAULT by itself and changes no verdict.

**If the mapping gives g as a long decimal** (1.6666666666666667), g is that decimal, and the list is computed from it. A literal with the same text is g already, so
this rule gives it nothing. `0.6f` is then read as 1/g = 0.59999999999999998..., which is the number of the textbook. Write g as 5/3 in the
mapping when the file means 5/3.
