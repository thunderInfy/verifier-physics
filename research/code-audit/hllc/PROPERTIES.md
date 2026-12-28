# Code audit, second file: properties of an HLLC solver, fixed before it is opened

The target is an HLLC Riemann solver for the Euler equations in C. Nobody on the team has opened it. This list is public
first. A property added later is marked **added after opening**. A changed one goes in a dated section at the end.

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
