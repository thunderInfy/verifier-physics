# Limited schemes on five-point stencils

A spec may use `um2` and `up2`, and a numerical flux may take four arguments F(uLL, uL, uR, uRR). The
expression language has `abs`, `min`, `max` and `minmod`, all written through |x| = sqrt(x^2), so the AST and
its Lean mirror get no new node. Flux recovery (`telescoping_wide`), consistency, truncation, von Neumann and
positivity work on the wider stencil; monotonicity does for linear advection only; the steady-step checks do.
Examples: `schemes/limiters/`, in Sweby's flux-limiter form for u_t + u_x = 0,
u_i^{n+1} = u_i - nu (F_{i+1/2} - F_{i-1/2}), F_{i+1/2} = u_i + (1 - nu)/2 * L(Delta_{i+1/2}, Delta_{i-1/2}).
The slope L is a polynomial with min and max, so no ratio r appears.

All limiter checks (TVD, monotonicity, truncation) are for linear advection. Claim relations:
[schemes.md](schemes.md#checks-and-claims).

## Sign cells and their cover (`limiters.cells`)

Every |x| is split into the closed cells x >= 0 and x <= 0; on each cell the update is a polynomial. The split
is lazy, and atoms are scaled to a canonical form. A cell is dropped only with a certificate that it lies in a
hyperplane: an atom a with -a = sum_j mu_j a_j, mu_j >= 0, found by an exact phase-1 simplex in `Fraction`
arithmetic and replayed in the normal form. The retained cells still cover the state space: every split covers
its parent, and the complement of the retained closed cells is an open set inside finitely many hyperplanes,
so it is empty. Past `MAX_CELLS` (4000 explored cells) the checks give `UNKNOWN`.

Where two retained cells overlap their polynomials must agree; the code asserts it. A disagreement would be a bug in the split
and gives `UNKNOWN`. Minmod's update has 18 full-dimensional cells (8 dropped, all 153 pairs checked);
superbee's has 50 (36 dropped, 1225 pairs). The tests also sample random rational states and check that each
lies in a retained cell whose polynomial gives H's exact value. The cover argument is exact Python, not Lean.

## TVD (`tvd_under_cfl`) and the local maximum principle

**Sufficient, `tvd_harten`.** Harten's lemma: if u_i^{n+1} = u_i - C_{i-1/2} Delta_{i-1/2} + D_{i+1/2}
Delta_{i+1/2} with C, D >= 0 and C_{i+1/2} + D_{i+1/2} <= 1, the scheme is TVD. Two certificates; either
suffices.

- Upwind split on sign cells (a > 0, D = 0, C = -(H - u_i)/Delta_{i-1/2}). With N = H - u_i and each cell split
  by the sign s of Delta_{i-1/2}, the check certifies -s*N >= 0 and s*(N + Delta_{i-1/2}) >= 0 without dividing
  by Delta. Each is an identity p = sum_j mu_j(nu) a_j over the cell's atoms where every mu_j(nu) has
  non-negative Bernstein coefficients on a piece of the nu-range (`farkas_in_nu`). The same certificate gives
  `local_max_principle_under_cfl`, since u_i^{n+1} = (1 - C) u_i + C u_{i-1} with C in [0, 1].
- General C, D (`physverify/schemes/harten.py`): linear advection with a > 0 and a flux
  `F = a uL + alpha(lam) (uR - uL) + beta(lam) L(uLL, uL, uR)` with one lam-free slope L (the class is read off
  the flux's sign cells and checked exactly). The exact ranges of L/Delta come from the cells, and each
  condition is decided at the corners by the square-free/Sturm decision in nu. The flux split also certifies
  C_i + D_{i-1} <= 1, which the maximum-principle row needs.

Harten's form is not unique, so a failure is `UNKNOWN`, not a refutation.

**Necessary, `tv_increase` and `max_principle_violation`.** An explicit periodic rational state and a rational
nu in the claimed range whose total variation grows in one step (or whose new value leaves its stencil's
range), in `Fraction` arithmetic. A failed search prints the number of (state, nu) pairs tried and proves
nothing.

**Equivalent for linear schemes, `tvd_linear` and `max_principle_linear`** (`linear.py`). With
u_i^{n+1} = sum_k c_k(nu) u_{i+k} and sum_k c_k = 1, TVD for all data, and the local maximum principle, are
each equivalent to every c_k >= 0 on the claimed range (decided as for positivity, including the exact
square-free/Sturm step). The TVD refutation steps the box data u = 1 on w cells of a periodic grid of N = 2w
cells (w the stencil width) with the scheme's own update: TV goes from 2 to 2 sum_k |c_k(nu)|. The TVD
direction holds on every periodic grid and on the line; the refutation needs N >= 2w (or the line), which the
row states.

| Spec | consistent, conservative | `tvd_under_cfl` | Witness |
|---|---|---|---|
| `advection-minmod`, nu in [0, 1] | VERIFIED | VERIFIED (Harten) | 18 cells, 18 half-cells certified; also general C, D (upwind split); the local maximum principle is VERIFIED too |
| `advection-superbee`, nu in [0, 1] | VERIFIED | VERIFIED (Harten) | 50 cells, 50 half-cells certified; also general C, D |
| `broken-advection-lw-flux-form-tvd` (unlimited Lax-Wendroff), [0, 1] | VERIFIED | REFUTED | periodic u = (0, 0, 0, 0, 0, 1) at nu = 1/4: TV from 2 to 33/16. At nu = 1/2, u_4^{n+1} = -1/8 < 0 breaks the maximum principle |
| `broken-advection-superbee-wide-cfl`, [0, 3/2] | not claimed | REFUTED | the same state at nu = 3/2: TV from 2 to 4. Harten fails on 58 conditions, which alone would give only `UNKNOWN` |
| Lax-Wendroff, linear, [0, 1] | | REFUTED (`tvd_linear`) | c_1 = -3/32 at nu = 1/4; TV from 2 to 19/8 |
| Harten's Q(x) = x^2 + 1/4 scheme (`harten_1982_highres:05`), [0, 433/500] | | VERIFIED | c_{+1} = (nu - 1/2)^2/2 has a double root inside the range: Bernstein fails, the exact decision certifies it; general C, D with C = (Q - nu)/2, D = (Q + nu)/2 also certifies it, the upwind cell split does not |
| van Leer (Sweby form), [0, 1] | | general C, D certificate VERIFIED, in tests only (its update divides by \|Delta_-\| + \|Delta_+\|) | |
| minmod(q, 3p) | | not verified; not TVD | u = (6, 0, 0, 1, 6, 6) at nu = 9/10: TV 12, then 1207/100 |

The ranges agree with the literature (Sweby 1984; LeVeque 2002, ch. 6); no range is hard-coded.

### A state-dependent Courant number (`claims.courant_speed`, `courant.py`)

Without the key, `claims.tvd_cfl` bounds nu = a*lam, which needs a linear flux f = a*u; for any other flux the
rows above are UNKNOWN. A spec may add `claims.courant_speed`, an expression s(uL, uR) in uL and uR only (for
PyClaw's Burgers solver `"(uL + uR)/2"`, the Roe speed). Then `tvd_cfl = [lo, hi]` bounds the Courant number of
the step, nu = lam * max_j |s(u_j, u_{j+1})| over the periodic interfaces, and `tvd_under_cfl` claims TVD for
every periodic state u and every lam > 0 with nu in [lo, hi]. `limiters.tvd_harten` and `limiters.tv_increase`
hand such a spec to `physverify/schemes/courant.py`; a spec without the key never reaches it.

- `tv_increase` (necessary): lam = nu / max_j |s_j| for each tried state (states whose speeds all vanish are
  skipped). The frozen witnesses of research/milestone-order2 (SCOPE.md's TV table and derive.py) are tried
  first, labelled `supplied (SCOPE/derive.py)`, then the candidate states at eight nu in the range. REFUTED only
  after an exact replay that records u, nu, lam, the interface speeds, max |s_j|, u^{n+1} and both total
  variations.
- `tvd_harten` (sufficient): UNKNOWN, "awaits burgers_coeff_bounds (Lean)", unless a Lean theorem is cited. No
  sampled or searched check gives VERIFIED. The citation needs all of: the spec is one of the two pinned
  efix-off order-2 Burgers fluxes (`courant.PINNED`, compared as parsed expressions: Roe's flux plus the minmod
  or MC wave-propagation correction); the claimed range lies inside the theorem's, [0, 7/8] for
  `tvd_burgers_minmod` and [0, 3/4] for `tvd_burgers_mc`; and `lean/PhysVerify/BurgersOrder2.lean` declares
  that theorem and `burgersStep_form`, `burgers_coeff_bounds`, `tvd_burgers_limiter_meaning`, with no `sorry`,
  `admit` or `axiom` in the file; and the registry of the measured Lean store (`paper_numbers.MAIN_STORE`)
  holds each of those names accepted by the kernel on the standard axioms only, under the full name the file
  declares (`physverify/schemes/lean_cite.py`). The text check is a second guard and never gives VERIFIED on
  its own.

  The citation route needs the measured registry. A measured run writes it: `measure_lean.py registry` prints
  `#print axioms` for every cited name (each citing module's `CITED`) after the meaning theorems, and
  `ingest-registry` stores `registry.citations[name] = {theorem, axioms, status}`; `carry` refuses a store
  whose cited names differ, and the store's key covers `lean/`, so an edit there needs a new run before the
  gate passes. What this establishes is narrow: Lean built each theorem and it depends on no axiom beyond
  the standard three. It does not say the statement means the spec's claim; that the theorem's step is the
  checker's step cell for cell is `tests/test_burgers_o2_seam.py`, and the rest is trusted (docs/TRUST.md).
  The store on main has no citations yet, so both rows below read UNKNOWN until the next measured run.
- The non-empty-domain rule (`schemes.empty_domain`) reads such a range as a bound on nu, not on lam: every
  lam > 0 has states in it when hi >= 0, so a VERIFIED row stays VERIFIED; hi < lo is MALFORMED as before.

| Spec (`specs/wave-propagation/`) | consistent, conservative | `tvd_under_cfl` | Witness |
|---|---|---|---|
| `burgers-wave-propagation-minmod-roe`, nu in [0, 7/8] | VERIFIED | UNKNOWN (awaits the measured registry) | no rise among 587 (state, nu) pairs |
| `burgers-wave-propagation-mc-roe`, nu in [0, 3/4] | VERIFIED | UNKNOWN (awaits the measured registry) | no rise among 586 pairs |
| `broken-...-minmod-roe-cfl-1`, [0, 1] | VERIFIED | REFUTED | u = (0, 0, -1, -2), nu = 1, lam = 2/3: TV 4 -> 38/9 |
| `broken-...-minmod-roe-cfl-9-10`, [0, 9/10] | VERIFIED | REFUTED | u = (-1/2, -1/2, -3/2, -2), nu = 9/10, lam = 18/35: TV 3 -> 7411/2450 |
| `broken-...-mc-roe-cfl-1`, [0, 1] | VERIFIED | REFUTED | u = (0, 0, -1, -2), nu = 1, lam = 2/3: TV 4 -> 38/9 |
| `broken-...-mc-roe-cfl-4-5`, [0, 4/5] | VERIFIED | REFUTED | u = (0, 0, -3/2, -2), nu = 4/5, lam = 16/35: TV 4 -> 4931/1225 |
| `broken-...-unlimited-roe-tvd`, [0, 1] | VERIFIED | REFUTED | u = (2, 0, -2), nu = 1/2, lam = 1/2: TV 8 -> 9 |

The key is documented here, not in docs/spec-format.md: that file is hash-pinned (tests/test_dev_pin.py) and may
change only through a dated line in READING_POLICY_PREREG.md §11.

## Truncation order

On each cell the update is a linear scheme, so the exact expansion of `linear.py` applies per branch. Minmod
has nine distinct branches over its 18 cells: two of order 2 (Lax-Wendroff, Beam-Warming), three of order 1,
and four of order 0, where one slope is clipped and tau = ±(1 - nu)/2 · u_x + O(dx). Smooth data reach those
only next to an extremum.

`truncation_order_smooth_data` ("order p at every stencil of smooth data, extrema included") has a sufficient
row, "every branch has order >= p", which verifies only schemes whose every branch is order p and gives
`UNKNOWN` for minmod (7 of 9 branches are below 2). Its necessary row computes tau exactly at explicit data:
for U(x) = 1 - x^2/2 at x_i = 0 the stencil lies in one cell for every dx > 0 and tau(dx) = (1 - nu)/4 * dx
exactly, so order 2 is `REFUTED` for minmod. Superbee is exact at this order at x_i = 0 and is refuted at
x_i = dx/2. All of this is about the local truncation error only.

## Global order, with the norm named

A nonlinear scheme has no Lax-Richtmyer theorem, so the exact truncation order says nothing about the global
order. `converges_order_p_linf` and `converges_order_p_l1` are empirical; each reads its own column of the
combined refinement study. Minmod, a = 1 (printed by the spec runs in `schemes/limiters/`):

| Data (sine at three dt/dx, the step at two; one incommensurate each) | L1 order at N = 1600 | L∞ order at N = 1600 | Verdict |
|---|---|---|---|
| sine (periodic, with extrema) | 1.94 to 1.98 | 1.31 | L∞ order 2: REFUTED_EMPIRICALLY; L1 order 2: NOT_REFUTED |
| C-infinity monotone step (no extrema) | 2.00 | 2.00 | L1 order 2: NOT_REFUTED (the spec runs N = 50..800) |

With extrema the max-norm order is about 1.3; we have not derived the rate. The L1 order on sine data is about
1.9 and still rising at N = 1600; we do not know whether it tends to 2, and the benchmark records that reading
as unsettled. Without extrema the max norm is pre-asymptotic below N = 400.

## Monotonicity and the steady step on five points

`limiters.monotonicity_wide`: on each sign cell dH/du_k is a polynomial c_k(nu), certified >= 0 on [0, c] by
Bernstein coefficients. A refutation is two states u <= v, differing in one argument and both strictly inside
one full-dimensional cell, with H(u) > H(v) at a rational nu in the range, replayed on the scheme's own
expression; a negative derivative at a kink is not evidence. For Burgers the five-point check is `UNKNOWN`
(the sign cells are not linear). No `VERIFIED` cell of this check is replayed in Lean.

`monotone_under_cfl` with nu <= 1 is `REFUTED` for minmod, superbee and Lax-Wendroff in flux-limiter form, each by
an exact pair at nu = 1/2 (minmod: H(0, 4, 7, 8, 0) = 23/4 > H(0, 4, 7, 33/4, 0) = 183/32); upwind written with
five arguments is `VERIFIED`. Minmod and superbee are TVD on [0, 1] but not monotone, as Godunov's theorem
(Harten, Hyman and Lax for nonlinear schemes) says they cannot be.

Failing monotonicity decides nothing about `selects_entropy_solution` (the row is sufficient): for minmod that
claim stays `UNKNOWN`.

The steady non-entropy step works on all six windows of a five-point update across the jump and on the five
interface fluxes for the method of lines. Minmod slopes vanish next to a step, so a MUSCL scheme keeps the
steady steps of its two-point flux: with the Roe flux and no entropy fix
(`broken-burgers-muscl-minmod-roe-no-entropy-fix`) both entropy claims are `REFUTED`; with the Rusanov flux
(`burgers-muscl-minmod-rusanov`) no steady step is found and both stay `UNKNOWN`.

## Artifact doors: a limiter phi(r) or a stencil, read with box semantics

Two front doors take an object harvested from code plus one property and return `VERIFIED`, `REFUTED` or `UNKNOWN`
with a certificate, under the printed-decimal box semantics of the Runge-Kutta door (`physverify/rk_box.py`):
every decimal literal goes through `physverify/typed_entry.py` with S = 6, and the printed object has the property
iff some exact object in its box has it. `REFUTED` needs an interval enclosure over the whole box that violates the
property at one exact point; `VERIFIED` needs an exact witness (the simplest rationals of each box, at most
`rk_box.MAX_WITNESS_POINTS` points) and an exact proof for it. Every certificate is re-checked, before a verdict is
printed, by a separate module (`phi_box_recheck.py`, `stencil_box_recheck.py`) that shares no code with its door.
Until 2026-12-10 both re-checks used `schemes/univariate.py` (polynomial arithmetic, Sturm counts, `nonneg_on`), as
the doors do, so a fault there could pass its own verdict. They now use `recheck_algebra.py` (root counts by
Descartes' rule of signs with bisection, nonnegativity on [lo, hi] by a Moebius map onto [0, inf) and the odd part
of Yun's decomposition), and tests/test_recheck_imports.py checks, statically and at run time, that neither can
reach univariate, `schemes/checks.py` or its door. Planted faults in univariate (`sturm_sequence` or `roots_open`
blind to one factor, `nonneg_on` answering True) turn a correct `REFUTED` into a `VERIFIED` that the old re-checks
passed and the new ones reject; old and new agree on every stored certificate
(`benchmark/crosscheck_ls/ls_recheck_agreement.md`). A
box `VERIFIED` says "a limiter (stencil) in the box", never "the printed" one, and names its witness. Neither door
is wired into a claim kind yet (see the last paragraph).

**Limiters (`physverify/phi_box.py`).** Input `{"phi", "form": "phi" | "slope", "property": "L1".."L4"}`, phi
written with the expression language above (abs, min, max, minmod, + - * /, integer powers):

| property | statement (all real r) |
|---|---|
| L1 | phi(r) = 0 for r <= 0, and 0 <= phi(r) <= min(2r, 2) for r > 0 (Sweby's TVD region) |
| L2 | phi(1) = 1 |
| L3 | phi(1/r) = phi(r)/r for every r > 0 |
| L4 | phi = 0 for r <= 0; r <= phi(r) <= min(2r, 1) on (0, 1]; 1 <= phi(r) <= min(r, 2) on [1, inf) |

The exact decision splits the real line at the roots of every |x| argument, denominator and condition (to a
fixpoint), isolates them exactly (rational points, or Sturm intervals for irrational ones) and decides each piece
by the one sign a rational function without roots has there, unbounded pieces included; rational switch points
are evaluated exactly, irrational ones are covered by continuity (every denominator non-zero at the root).
Textbook results (tests/test_phi_box.py): minmod, superbee, MC, van Leer and the clipped van Albada satisfy all
four; van Albada as usually printed, (r^2 + r)/(r^2 + 1), fails L1 and L4 (it is 2/5 at r = -2; clipping with
max(0, .) outside does not help, since r^2 + r > 0 for r < -1); Koren's limiter fails L3 (at r = 1/3 the two sides
differ by 1/3).

*Slope limiters, a common-mode rule.* `"form": "slope"` gives L(a, b), a the numerator and b the denominator of
r = a/b. It is turned into phi(r) := L(r, 1) only when L is positively homogeneous of degree 1, decided from the
expression by degree propagation (a, b degree 1; constants 0; the literal 0 every degree; sums, min, max need
equal degrees; |x| keeps it; products add, quotients subtract); then L(a, b) = b phi(a/b) for b > 0. Otherwise the
verdict is `UNKNOWN('normalisation refused: ...')`; a normalised verdict carries `"normalised": true`. **This rule
is shared with the second method**, so an error in it would hit both checkers alike: agreement between the two
says nothing about it. tests/test_phi_normalise.py checks it on minmod, MC, superbee and van Leer against their
printed phi forms, at 75 rational points and symbolically per piece. Note the argument order: the slope form of
the specs above, L(Delta_{i+1/2}, Delta_{i-1/2}), has the denominator first; the door reads the numerator first.
For the symmetric textbook limiters this makes no difference.

**Stencils (`physverify/stencil_box.py`).** Input `{"weights": {k: [coefficients of nu^0, nu^1, ...]},
"nu_range": [lo, hi], "property": {"order": p} | "positive" | "von_neumann" | "tvd"}`, offsets k in -3..3 (any
other offset: `UNKNOWN`, KERNEL-REACH), the range exact. At an exact point a stencil with offsets in -2..2 becomes a
scheme spec (flux u, so nu = lam) and goes to the kernel checks `truncation_order`, `positivity` and `von_neumann`
of [schemes.md](schemes.md#order-and-stability-of-linear-schemes). A stencil with an offset at -3 or 3 cannot be
written in the kernel's five names (`STENCIL5`), so it goes to the same mathematics called on the coefficients:
the identities (-nu)^j = sum_k c_k(nu) k^j for j <= p, `univariate.nonneg_on` on each c_k, and `linear.py`'s own
amplification factor, factor stripping and Bernstein boxes. Box refutations are enclosures: an order-condition
coefficient excluding 0, a weight c_k(nu0) < 0, 1 - |g|^2 < 0 at (nu0, cos theta), or the total variation of the
bump state growing in one step. Upwind and Lax-Friedrichs are positive, stable and TVD on [0, 1]; Lax-Wendroff is
stable on [0, 1] but not on [0, 11/10], and neither positive nor TVD; FTCS is unstable; Beam-Warming is stable on
[0, 2] but not TVD.

*TVD for a linear stencil, exactly (2026-12-03).* For H u_i = sum_k c_k u_{i+k} on a periodic grid,
TV(Hu) <= (sum_k |c_k|) TV(u): with Du_i = u_{i+1} - u_i, D(Hu) = sum_k c_k S_k Du, and the triangle inequality.
The bound is attained: on N = 2W + 2 cells (W the stencil width) the bump u = 1 on cells 1..W+1, 0 elsewhere, has
Du = delta_0 - delta_{W+1}, the two shifted copies of c in D(Hu) do not overlap, and TV(Hu) = 2 sum_k |c_k| against
TV(u) = 2. So the stencil is TVD (on every grid of at least 2W + 2 cells) iff sum_k |c_k(nu)| <= 1, whether or not
its weights sum to 1; for sum_k c_k = 1 this is the familiar "every c_k >= 0". The door decides
sum_k |c_k(nu)| <= 1 on [lo, hi] exactly: it splits the range into rational pieces with at most one root of
prod_k c_k each (Sturm), records the signs each c_k can take on a piece, and checks 1 - sum_k s_k c_k >= 0 there
for every allowed sign pattern s (`univariate.nonneg_on`); since s . c <= sum |c_k| with equality at the true
signs, that is the criterion itself. `VERIFIED` carries the pieces; `REFUTED` an exact rational nu0 with
sum_k |c_k(nu0)| > 1 and the bump state stepped there (a strict excess holds on an open set, so a rational point
always exists; touching 1 is not a violation). Every TVD verdict carries `"consistent": true|false` (sum_k c_k = 1
identically in nu), and a `VERIFIED` on an inconsistent stencil reads "... is TVD (total variation does not
grow), but the scheme is not consistent (weights do not sum to 1) ...": a damped upwind scheme, 0.99 times upwind,
is TVD and of order 0. Before this date the door verified TVD only through the convex-combination direction (sum
c_k = 1 and every c_k >= 0) and accepted offsets -2..2. **We designed the change after seeing data:** the
development cross-check (`benchmark/crosscheck_ls/`) had 18 items that the second method decided and the door left
`UNKNOWN`, 12 with an offset at -3 and 6 TVD items whose weights do not sum to 1. Their ids are in
`benchmark/crosscheck_ls/designed_after.json`; they count as seen for round 2, not as evidence for the door.

*Kinds.* The names the team chose are `limiter_phi_one` (L2), `limiter_symmetric` (L3) and `limiter_sweby_region`
(L4), with `limiter_tvd_region` for L1 and the stencil properties the scheme kinds `consistent_order_p`,
`positive_under_cfl`, `von_neumann_stable_under_cfl` and `tvd_under_cfl` (`phi_box.KINDS`, `stencil_box.KINDS`).
They are not in `physverify/claimkinds.py` yet: that file and `docs/claim-kinds.md` are pinned by the reading-policy
preregistration (an edit needs a dated amendment there first, and moves the hash the pinned runs check), so the
registry entries wait for that step.
