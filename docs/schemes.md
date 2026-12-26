# Discrete schemes

`uv run python -m physverify.schemes <spec.json>... [--lean]` checks claims about a scheme for a 1D conservation
law u_t + f(u)_x = 0. A spec gives the PDE flux and a numerical flux F(uL, uR) or an update
u_i^{n+1} = H(u_{i-1}, u_i, u_{i+1}, dt/dx), and lists the named claims it makes. Examples: `schemes/` (broken
ones prefixed `broken-`). The output prints claim verdicts first, then the raw checks they rest on. Related:
[limiters.md](limiters.md), [systems.md](systems.md), [lean-certificates.md](lean-certificates.md).
The fields of a spec and the expression language: [spec-format.md](spec-format.md).

`uv run python -m physverify <spec.json>` prints the same report, and for Burgers' equation also who decided the sharp
monotone CFL bound (the largest one): a Lean program that reads the file itself and proves its answer, or exact Python,
which only gives an interval, or nobody. It says why. If the two contradict each other it stops with exit code 5. What
is proven, tested and not covered: [RESULTS.md](../research/next-paper/spec-to-bound/RESULTS.md).

## What the commands refuse

Both commands look at the form of the file once, before any check (`read_spec` in `physverify/schemes/__init__.py`). A
file they cannot take ends with one line and exit code 3, without a verdict:

- `MALFORMED: ...`: not JSON, not an object, no `pde`, `scheme` or `name`, a flux that is missing, empty or not a text, a
  text that is no formula, `unknown name alpha in scheme.numerical_flux`, `unknown function sign in ...`.
- `NOT CHECKED: ...`: the formula is past one of our size bounds (`physverify/limits.py`), which the reason names. A
  formula may have at most 64 brackets open at once (signs in a row count too), and its tree at most height 200.

(Without `name`, section 1 of spec-format.md still tells of an exception at the end: that was before 2026-12-23.)

With `--json` the same is an object: `{"file": ..., "refused": "MALFORMED" or "NOT CHECKED", "reason": ...}`.

A key under `pde` or `scheme` that no check reads is not refused, but it makes every named claim about the pde and the
scheme UNKNOWN, and the reason names the key (`physverify/schemes/step_keys.py`). With `pde.source` in the file the
problem has a source term and the step we checked has none, so neither a proof nor a counterexample for that step
answers the claim. The same holds for `scheme.update` beside a `numerical_flux`: two descriptions of the step, of which
we check one. The rows below the claims stay; they are about the step as read. A claim about a whole class reads neither
object and keeps its verdict, and MALFORMED stays MALFORMED. An unread key anywhere else gives a warning only.

The names of a scalar scheme are `u` in `pde.flux`; `uL`, `uR`, `lam` in `scheme.numerical_flux` (with a stencil: also the
others in `checks.FLUX_ARGS`); the cells `checks.STENCIL5` and `lam` in `scheme.update`; and in all three the names under
`params`. A name that is none of these is refused. We do not check names here in systems and in specs with claims about a
whole class only.

`max` and `min` take two or more arguments, from left to right: `max(a, b, c)` is `max(max(a, b), c)`, and counts as that
towards the bound on nesting. `**` is `^`.

## Checks and claims

A check is evidence about a claim. The trusted table in `physverify/schemes/claims.py` fixes, for each claim,
which checks bear on it, with which relation, and with which guarantee; a check never decides what its own
result means for a claim.

- A passing exact sufficient or equivalent check gives `VERIFIED`; a failing exact necessary or equivalent
  check gives `REFUTED`. A passing necessary check gives `NOT_REFUTED`; a failing sufficient check gives
  `UNKNOWN`.
- A float study never verifies, whatever its relation: it gives `NOT_REFUTED` or `REFUTED_EMPIRICALLY`.
- Any refutation refutes and any verification verifies. Both at once is `INCONSISTENT` (a checker, a spec or
  the table is wrong): the CLI marks it `!!!` and exits with code 3, and the tests fail on it.
- The verdict lists the premises of the relation it used as assumptions, and its label carries the caveats of
  every check it rests on.

"Exact" means exact rational (`Fraction`) arithmetic that never decides on a float. It does not mean checked
code: an `exact` verdict that Lean has not replayed rests on this Python.

| Claim | Check | Relation | Guarantee |
|---|---|---|---|
| `consistent` | consistency | equivalent | exact |
| `conservative` | conservation (telescoping) | equivalent | exact |
| `positive_under_cfl` | positivity | equivalent | exact |
| `entropy_stable_tadmor` | entropy_stability (Tadmor) | equivalent | exact (semi-discrete) |
| `selects_entropy_solution_semidiscrete` | entropy_stability (Tadmor) | sufficient | exact (semi-discrete) |
| | steady_nonentropy_step_semidiscrete | necessary | exact |
| `monotone_under_cfl` | monotonicity | equivalent | exact |
| `selects_entropy_solution` | entropy_rarefaction | necessary | empirical |
| | steady_nonentropy_step | necessary | exact |
| | monotonicity (Crandall-Majda), only if conservation, consistency and flux_lipschitz are VERIFIED | sufficient | exact |
| | stationary_rh_violation | necessary | exact |
| `consistent_order_p` | truncation_order | equivalent | exact |
| `von_neumann_stable_under_cfl` | von_neumann | equivalent | exact |
| `stable_for_small_cfl` | von_neumann_small_cfl | equivalent | exact |
| `converges_order_p` | order/combined, order/space, order/time | necessary | empirical |
| | truncation_order (Lax-Richtmyer), only if von_neumann and lax_richtmyer_scope are VERIFIED | sufficient | exact |
| `correct_shock_speed` | shock_speed | necessary | empirical |
| | monotonicity (Crandall-Majda), only if conservation, consistency, flux_lipschitz and shock_scope_monotone are VERIFIED | sufficient | exact |
| | tvd_harten (Helly + Lax-Wendroff, a subsequence), only if conservation, consistency, flux_lipschitz and shock_scope_tvd are VERIFIED | sufficient | exact |
| | stationary_shock_rh_violation | necessary | exact |
| `limit_is_weak_solution` | conservation (Lax-Wendroff theorem), only if consistency and flux_lipschitz are VERIFIED | sufficient | exact |
| | stationary_rh_violation | necessary | exact |
| `tvd_under_cfl` | tvd_harten | sufficient | exact |
| | tv_increase | necessary | exact |
| | tvd_linear (linear schemes; the refutation needs a periodic grid of N >= 2w cells, or the line) | equivalent | exact |
| `local_max_principle_under_cfl` | tvd_harten | sufficient | exact |
| | max_principle_violation | necessary | exact |
| | max_principle_linear (linear schemes) | equivalent | exact |
| `truncation_order_smooth_data` | truncation_branches | sufficient | exact |
| | truncation_smooth_data | necessary | exact |
| `converges_order_p_l1`, `converges_order_p_linf` | order_l1/combined, order_linf/combined | necessary | empirical |
| `hyperbolic` (systems) | hyperbolicity | equivalent | exact |
| `positive_depth_under_cfl` (systems) | depth_positivity (Riemann runs) | necessary | empirical |
| | depth_positivity_exact | equivalent | exact |
| `positive_density_pressure_under_cfl` (systems) | euler_positivity | equivalent | exact |
| `em_energy_nonincreasing_under_cfl` (systems) | maxwell_energy | equivalent | exact |
| `converges_to_riemann_solution` (systems; scalar Burgers) | riemann_l1 (scalar: `scalar_riemann.study`, exact cell averages of the entropy solution, boundary certificate before each run) | necessary | empirical |
| `stated_identity` | stated_identity | equivalent | exact Python (the `poly.py` normal form is trusted); no Lean meaning |

SSP and class claims: [class-theorems.md](class-theorems.md).

### An SSP claim about data in an interval

`claims.ssp` takes two more keys, both optional (`physverify/schemes/state_range.py`):

- `state_range: [lo, hi]`: the claim is about data with every value in [lo, hi], and says that the new values are in [lo, hi].
  It needs `"property": "max_principle"` and `pde.flux = u^2/2`. `cfl` bounds lam*M from above, with lam = dt/dx >= 0 fixed for
  the step and M = max(\|lo\|, \|hi\|). lo > hi is `MALFORMED`.
- `cells: N`: the periodic grid has N cells. Without it the claim is about every periodic grid.

The time stepper is forward Euler, SSP-RK2 or SSP-RK3 (Shu-Osher), recognised by its matrix; any other gets `UNKNOWN`. The rows:

| Row | Reading | VERIFIED when | REFUTED by |
|---|---|---|---|
| `ssp` | every stage and the new time level | the flux is, as a parsed expression, the Rusanov flux at half-minmod faces with the wave speed taken from the face values, lam*M <= 2/3, and the measured Lean store holds `euler_range`, `rk2_range_written` or `rk3_range_written` of `lean/PhysVerify/BurgersRange.lean`, with the theorem on the largest limit (`euler_range_iff`, `rk2_step_limit`, `rk3_step_limit`) | never |
| `ssp_violation` | the new time level | never | an exact replay of the whole step from data in [lo, hi] to a value outside it |
| `ssp_stage_violation` (SSP-RK2 and SSP-RK3; read by no named claim) | every stage | never | the same for the first stage, a forward Euler step |

For this scheme on Burgers, with nu = lam*max\|u\| of the initial data, 2/3 is the largest step limit that keeps the final value
in range for all data, for forward Euler and SSP-RK2 (5 or more cells) and SSP-RK3 (7 or more). So on those grids, with lo < hi,
every cfl above 2/3 is `REFUTED`, by data that are replayed; the theorem alone refutes nothing. With fewer cells stated, or more
than 1000 (not replayed), the row is `UNKNOWN`. RK2 fails at every nu in (2/3, 1). For RK3 that is a conjecture. Just above 2/3
the overshoot can be far below the rounding of double precision (about 1.5e-17 at nu = 2/3 + 1/15000 for RK3): near 2/3 a run in
doubles may not show it. The claim is about a limit on lam, not about one run or one initial state. The closest work we read is
Fekete, Ketcheson and Lóczi (2018), who give sharp step sizes of this kind for whole classes of limited upwind problems; what we
read, and how far, is in `research/burgers-muscl-range/RESULT.md`.
The all-n layer refuses a spec with `state_range`. Examples: `specs/burgers-range/`.

### Positive density and pressure for the 1D Euler equations

`positive_density_pressure_under_cfl` with the number C in `claims.positivity.cfl` (`physverify/schemes/euler_positivity.py`)
is a claim about ONE forward Euler step for the state [rho, m, E] of an ideal gas: on every periodic grid, for all data with
rho > 0 and p > 0 and every lam = dt/dx > 0 with lam*(\|u_j\| + sqrt(gamma p_j/rho_j)) <= C in every cell, the new rho and p
are positive. It is not a claim for all time: the condition has to hold again at each step. gamma is a number > 1 in `params`.

| Verdict of the row `euler_positivity` | When |
|---|---|
| VERIFIED | the flux and the numerical flux are, as parsed expressions, the Euler flux and the Rusanov flux with face speed max(\|uL\| + cL, \|uR\| + cR); C <= 1; and the measured Lean store holds `positive_iff_real` and `sufficient` of `lean/PhysVerify/EulerPositivity.lean` |
| REFUTED | an exact replay of the spec's own step, from gas at rest on two cells with equal sound speeds and densities 1 and e, gives rho <= 0 or p <= 0. For the scheme above it does for every C > 1; for another numerical flux it may or may not |
| MALFORMED | C <= 0: the sound speed is positive, so no state meets the condition |
| UNKNOWN | anything else: gamma missing, symbolic or <= 1; another flux or speed estimate that the replay does not break; a time stepper other than forward Euler; a key under `claims.positivity` other than `cfl` and `method` |

`claims.positivity.method` (or `claims.ssp.method`) states the time stepper; without it the step is forward Euler. A Runge-Kutta
method is `UNKNOWN`: the wave speeds change from stage to stage, so C <= 1 on the data does not give C <= 1 at the stages, and
we do not carry the claim over by convexity. That the condition is sufficient is classical for one global speed (Zhang and Shu
(2010), Remark 2.4; see also Perthame and Shu (1996)); we claim no new theorem. Examples: `specs/euler-positivity/`.

### The energy of the 1D Maxwell equations

`em_energy_nonincreasing_under_cfl` with the number C in `claims.em_energy.cfl` (`physverify/schemes/maxwell_energy.py`) is a claim
about one time step for the 1D vacuum Maxwell equations, with state [E, B] in this order and flux [c^2*B, E]: on every periodic
grid, for all data and every lam = dt/dx > 0 with c*lam <= C, the step does not increase H = sum_i (E_i^2 + c^2*B_i^2)/2. The
claim fixes H; a spec cannot state another energy. c is a number > 0 in `params`. The condition does not depend on the data, so
it holds at every later step with the same lam: as a consequence H never increases over any number of steps. The claim about the
Euler equations above has no such consequence.

| Verdict of the row `maxwell_energy` | When |
|---|---|
| VERIFIED | the numerical flux is, as parsed expressions, (F(L) + F(R))/2 - (c/2)*(R - L) in each component (the Rusanov flux, which is upwind here), nothing else is under `scheme`, c is the only parameter, C <= 1, and the measured Lean store holds the theorems of `lean/PhysVerify/MaxwellEnergy.lean` for the time stepper: `energy_iff` (N >= 2 cells) and `nonincreasing` (N >= 1) for forward Euler, `ssp_rk2` for SSP-RK2, `ssp_rk3` for SSP-RK3 |
| REFUTED | forward Euler only: an exact replay of the spec's own step at lam = C/c increases H, from E = 1 in one of two cells or from four cells with E + c*B = 2, 0, -2, 0 and E - c*B = 0. For the scheme above it does for every C > 1; for another numerical flux it may or may not |
| MALFORMED | C <= 0: c*lam is positive, so no dt/dx meets the condition |
| UNKNOWN | anything else: another state, order of the components or `pde.flux` (nothing is replayed then, since H would be summed over the wrong components); a `pde.domain`; c missing, symbolic or <= 0; a numerical flux that the replay does not break; SSP-RK2 or SSP-RK3 with C > 1; another time stepper; a key under `claims.em_energy` other than `cfl` and `method` |

The time stepper is stated in `claims.em_energy.method` or `claims.ssp.method` and is recognised by its Butcher matrix. Stated in
one place, it counts for the whole claim; two different ones give `UNKNOWN`; stated in neither, the step is forward Euler. For
forward Euler the bound C <= 1 is also necessary (`energy_iff`). For the two Runge-Kutta methods it is only sufficient. The result
is of textbook type (an upwind scheme for a linear system with constant coefficients); we did not check where it is written down.
The claim does not cover Yee or FDTD schemes, two space dimensions, materials or boundaries. Examples: `specs/maxwell-energy/`.

## The exact checks

| Check | VERIFIED when | REFUTED by |
|---|---|---|
| consistency | the normal form of F(u, u) - f(u) is 0 | an exact rational u where it is not |
| conservation, periodic grid | the update telescopes as -(dt/dx)(F_{i+1/2} - F_{i-1/2}); for three-point stencils the recovered flux is unique up to a constant | an exact periodic state whose total changes |
| positivity, linear schemes | every c_k(nu) has non-negative Bernstein coefficients on the claimed range, or passes an exact decision (`univariate.py`: square-free decomposition, Sturm count, a sample point), which covers interior double roots | an exact nu with some c_k < 0 |
| truncation order, linear schemes | the Taylor coefficients e_j(nu) of the local truncation error vanish identically for j <= p | an exact nu with some e_j != 0 |
| von Neumann, linear schemes | 1 - \|g\|^2 >= 0 on nu x cos(theta), by tensor Bernstein coefficients after stripping (1 - z), (1 + z) | an exact (nu, cos(theta)) with \|g\|^2 > 1 |
| entropy stability (Tadmor), semi-discrete | Q = -[v](F - F*) >= 0 on every sign cell | an exact (uL, uR) with Q < 0 |
| steady non-entropy step | never | a step that the update leaves fixed, as identities in lam; a failed search is `UNKNOWN` |
| monotonicity | every partial of H is >= 0 on every sign cell within lam*\|f'(u)\| <= c | two exact states, one argument raised, with H lower |

Square roots of squares (so |u|) and division by monomials such as dt/dx are supported. Anything else (sin,
division by a sum) gives `UNKNOWN`, and so does a non-zero normal form with no exact counterexample found.

### Denominators

- A spec that divides by something identically zero (`1/(uL - uL)`) is not judged: one `UNKNOWN` row, `defined`
  (`tests/test_division_by_zero.py`).
- A spec that divides by a state variable (`1/uR`, a factor `uL/uL`) gets `UNKNOWN` for every claim about all
  states, all data or every member of a class: a verdict does not shrink the claim's own quantifier. The row
  says `the spec divides by uR, a state variable the claim's data reach; the claim as stated is not decided`
  and then, as a finding, what holds on the states where the denominator is non-zero. The rule is per spec
  (rows that never read the denominator are `UNKNOWN` too), and a stated identity keeps `VERIFIED` with the
  line below, because that claim kind reads "where every denominator is non-zero".
- A denominator that is a monomial in dt/dx (`(uL - uR)/(2*lam)`), in a parameter the spec names or in a
  variable the stated domain declares positive (`m^2/h` for shallow water) is an assumption line: every exact
  `VERIFIED` or `REFUTED` row, and every named claim it decides, carries
  `assumes: every denominator the spec writes is non-zero: ...` with the denominators named. A sum of
  parameters is not known to be non-zero and counts as a state denominator. Tested, not proven
  (`tests/test_partial_domain.py`).
- A `REFUTED` row is kept only where the witness is known to lie where the spec is defined (consistency,
  stated identities; any check when the denominators are monomials in dt/dx and in variables the domain
  declares positive). Otherwise it is `UNKNOWN` and says what was found.
- A grid study stops at a state where a written denominator is 0 and answers `UNKNOWN`; no study verdict
  rests on a NaN or an infinity (`tests/test_partial_domain.py`).
- The line names the denominators of the whole spec. It does not see what is not written as a division
  (`log(u)` at `u <= 0`, a root of a negative number).

## Float studies

All are float64 runs on chosen data: evidence, not proof. The numbers are printed by
`uv run python -m physverify.schemes schemes/*burgers*.json`.

**Convergence order.** Refinement against exact solutions (an advected sine; Burgers before shock formation).
The study is *combined* (fixed dt/dx), *space* (method of lines with RK4 at small dt) or *time* (forward Euler
on a fixed grid against the same-grid RK4 solution); space and time are separated only when the update is
linear in dt/dx. `NOT_REFUTED` when the observed orders of the last two refinements are within 0.2 of p,
`REFUTED_EMPIRICALLY` when one is below, `SUSPICIOUS` when one is above. The study is blind to conservation
(`broken-burgers-nonconservative` converges at order 1 on smooth data), and a small consistency defect shows
only weakly (the 1.01-scaled flux still shows order about 0.8 at N = 400).

**Shock speed.** A Riemann problem on [0, 1], transmissive boundaries; the speed of the level crossing is
compared with the exact Rankine-Hugoniot speed s.

- The verdict uses the late-window speed: the least-squares slope of the crossing over [T/2, T] at levels
  0.2, 0.5 and 0.8. The [0, T] speed carries an O(dx) start-up offset and is printed, labelled. The slope is
  used because the endpoint difference wobbles with the profile's phase against the grid (up to 0.7 cells
  over the window for Lax-Friedrichs; the slope at most 0.33).
- `NOT_REFUTED`: within d ≈ dx/T (half a cell of displacement over the window) at all three levels on the
  last two grids, with the levels agreeing to within d. Within d but levels disagreeing: `UNKNOWN`.
  `REFUTED_EMPIRICALLY`: beyond d at every level on the last two grids, and changed by under 10% between them.
- A correct speed is a consequence of conservation, not independent evidence, and the test is necessary
  only. A non-conservative scheme can get one state pair right by accident, which is why each spec has
  several: `broken-burgers-nonconservative` measures the right speed 0 on (1, -1) and the wrong speed 0 on
  (1, -1/2), where s = 1/4. It is `REFUTED_EMPIRICALLY`; Lax-Friedrichs, Engquist-Osher and Rusanov are
  `NOT_REFUTED` on all four pairs.
- Where the conservative schemes' errors are not round-off they fall by about 4 per halving of dx; we read
  that as leftover wobble plus Lax-Friedrichs' slow settling and have not separated the two. The Burgers tests
  use data without sonic points, where Rusanov's L∞ order is still pre-asymptotic at these grid sizes.

**Rarefaction.** For uL < uR the L1 error against the exact Burgers fan at T = 1/4, at dt/dx = 2/5 and the
incommensurate 37/100. `NOT_REFUTED` at observed order >= 0.3 on the last two grids, `REFUTED_EMPIRICALLY` if
the error changed by under 10%, `UNKNOWN` otherwise. Two state pairs, (-1, 1) and (-1/2, 1). Roe without a
fix is `REFUTED_EMPIRICALLY` (its error on (-1, 1) is exactly T at both dt/dx and on every grid: the step is a
fixed point). Roe with Harten's fix, Engquist-Osher, Rusanov and Lax-Friedrichs are `NOT_REFUTED`, at observed
order about 0.8, still rising at N = 1600; we have not pinned down the asymptotic rate.

**Scalar Riemann L1 (`scalar_riemann.py`, row riemann_l1).** For Burgers and `claims.riemann` = {cfl, x0, lams,
cases: [{name, uL, uR, T}]}, the L1 error at T against the exact cell averages of the entropy solution (shock or
centred fan, integrated in closed form with Fractions; `burgers_riemann_averages` takes any cell edges, so it can
score any solver's cell averages). Each case at dt/dx 2/5 and 37/100, each checked exactly against
dt/dx·max|u0| <= cfl. Before each run an exact certificate: with steps = ceil(T·N/lam) and stencil radius r, at
least r·steps + 1 cells on each side of x0 hold the far-field value, so the run on [0, 1] equals the whole-line
run bit for bit; if it fails the row is `UNKNOWN` and nothing runs. After the run both boundary cells must hold uL
and uR exactly. Verdict as for the systems study (falling at order >= 0.3: `NOT_REFUTED`; settled within 10%:
`REFUTED_EMPIRICALLY`). The twin in `research/milestone/scalar-riemann-l1/specs/`: the Godunov flux is
`NOT_REFUTED`, the Roe flux without a fix on (-1, 2) `REFUTED_EMPIRICALLY` (a stationary expansion shock, L1 near
T). Preregistered order bands and the tables: `research/milestone/scalar-riemann-l1/`.

## Entropy

The benchmark is `broken-burgers-roe-no-entropy-fix`: consistent and conservative (both `VERIFIED`), its order
and shock-speed studies `NOT_REFUTED`, and on the data (-1, 1) a stationary expansion shock.

**Tadmor's semi-discrete inequality** (`entropy_stability`). With entropy pair (eta, q), v = eta'(u) and
entropy-conservative flux F*, the semi-discrete scheme is entropy stable iff Q = -[v](F - F*) >= 0 for all
states. F* is computed by exact polynomial division, which needs a quadratic entropy; anything else is
`UNKNOWN`. A declared pair is checked (q' = eta' f'). A failing cell starts a search of small rationals for
Q < 0; if none turns up the verdict is `UNKNOWN`. Two-point fluxes only.

- This certifies the semi-discrete inequality only. Forward Euler can produce entropy, so the fully discrete
  scheme is not certified, and the label says so.
- As a sufficient condition for `selects_entropy_solution_semidiscrete` it also assumes that the scheme
  converges and that one strictly convex entropy singles out the entropy solution of a convex scalar law.
- Entropy stability for eta = u^2/2 is sufficient, not necessary. Roe with Harten's fix (delta = 1/2) fails it
  at (-1, 1) (Q = -1/6), yet its rarefaction study is `NOT_REFUTED`; the spec does not claim Tadmor stability,
  and its semi-discrete entropy claim is `UNKNOWN`.
- Results: Engquist-Osher and Rusanov `VERIFIED`; Lax-Friedrichs `VERIFIED` under lam·|u| <= 1 and <= 3,
  `REFUTED` with <= 4 or no bound; Roe without a fix `REFUTED` at (-1, 1), Q = -2/3.

**Steady non-entropy step** (`steady_nonentropy_step`; exact refutation only). If the step uL | uR is fixed by
the update at all four stencils, as identities in lam, the discrete solutions converge to it for every dx; for
convex f with f'(uL) < f'(uR) the entropy solution is the fan, so the scheme does not select it. Candidates:
the spec's rarefaction cases, (-1, 1), (-1/2, 1), (0, 1), then a labelled search over small rationals.
Conservation is not required. Roe without a fix and Lax-Wendroff for Burgers have a steady step at (-1, 1):
`selects_entropy_solution` is `REFUTED` (exact). Engquist-Osher, Lax-Friedrichs and Rusanov have none in the
search; a failed search proves nothing, so the check is `UNKNOWN` there and never verifies. The semi-discrete
form asks for F(uL, uL) = F(uL, uR) = F(uR, uR) and does not need consistency. That a fixed step rules out
entropy selection is the argument in `checks.steady_nonentropy_step`, carried as the row's premise.

**Monotonicity** (`monotonicity`; exact, fully discrete). By Crandall and Majda (1980) a conservative,
consistent, monotone scheme with a Lipschitz numerical flux converges to the entropy solution (data in
L1 ∩ BV). The row counts only when conservation, consistency and `flux_lipschitz` are exactly `VERIFIED` on
the same spec; local Lipschitz is enough, since a monotone conservative scheme keeps every state in the hull of
the data. The step from cell facts to the claim (a
continuous piecewise-polynomial H with non-negative partials on closed covering cells is non-decreasing) is
trusted Python. The bounds in the specs are sharp:

| Scheme | Monotone for | Just above |
|---|---|---|
| Upwind, Lax-Friedrichs (advection) | dt/dx <= 1 | REFUTED at 11/10 |
| Lax-Friedrichs, Engquist-Osher (Burgers) | lam*\|u\| <= 1 | REFUTED at 101/100 |
| Rusanov (Burgers) | lam*\|u\| <= 1/3 | REFUTED at 334/1000 |
| Lax-Wendroff | never on (0, 1) | REFUTED |
| Roe, no fix | under no bound | REFUTED at 1 and at 1/10 |
| Roe + Harten fix (delta = 1/2) | not at any bound tried | REFUTED at 1, 1/2, 1/4, 1/10; UNKNOWN at 1/100 |
| Non-conservative upwind (Burgers) | lam*\|u\| <= 1/3 | REFUTED at 334/1000 |

- Harten's fix has cubic cells, so there is no Farkas certificate, and at 1/100 the search's dt/dx values keep
  the states below delta. We expect it is never monotone; the check has not shown this, and its entropy claim
  rests on the rarefaction study alone (`NOT_REFUTED`).
- By Godunov's theorem a monotone scheme is at most first order, so this route never verifies the entropy
  claim for a second-order scheme.
- `broken-burgers-nonconservative` is monotone for lam*|u| <= 1/3 (`VERIFIED`) yet moves shocks at the wrong
  speed: the Crandall–Majda row gives `UNKNOWN` ("requires conservation: REFUTED"), and its
  `selects_entropy_solution` is `REFUTED` by the frozen jump 1 | 0 (below).
- Engquist-Osher, Lax-Friedrichs (c = 1) and Rusanov (c = 1/3) are `VERIFIED` on all three entropy claims.

## Order and stability of linear schemes

For u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n the local truncation error at fixed dt/dx is
tau = sum_j e_j(nu) dx^(j-1) u^(j). `consistent_order_p` (order at least p) holds iff e_0..e_p vanish
identically; the first non-zero e_j is the leading term of the modified equation.

| Scheme (a = 1) | Order (exact) | Leading term | Von Neumann (exact) |
|---|---|---|---|
| Upwind | 1 | diffusive | VERIFIED on [0, 1] |
| Lax-Friedrichs | 1 | diffusive | VERIFIED on [-1, 1]; REFUTED on [0, 11/10] |
| Lax-Wendroff | 2 | dispersive | VERIFIED on [-1, 1] |
| Lax-Wendroff with the diffusion halved | 1; REFUTED as 2 | anti-diffusive | REFUTED for every nu != 0 |
| FTCS | 1 | anti-diffusive | REFUTED for every nu != 0 |

`stable_for_small_cfl` (some nu0 > 0 has |g| <= 1 for all theta and all nu in (0, nu0]) is decided on the lowest
term in nu of 1 - |g|^2: negative at a rational z0 gives `REFUTED` on an explicit interval (0, nu1]; otherwise
a Bernstein certificate is tried on [0, nu1] for nu1 = 1, 1/2, ..., 2^-10 (`UNKNOWN` if none works). A lowest
term that is >= 0 with zeros in z settles nothing. FTCS is `REFUTED`; upwind, Lax-Friedrichs and Lax-Wendroff
are `VERIFIED` with nu0 = 1. The refutation also holds in the max norm on a fine enough periodic grid.

**Lax-Richtmyer.** For a linear constant-coefficient scheme on a periodic grid, consistency of order p plus
stability gives convergence of order p for smooth data. This is a sufficient row for `converges_order_p` whose
preconditions must be exactly `VERIFIED`: `von_neumann`, and `lax_richtmyer_scope` (linear update with
coefficients depending on dt/dx only; the combined study at the claimed order, at a dt/dx inside the claimed
range; smooth data). Otherwise the scope check is `NOT_APPLICABLE` and the row cannot fire.
`converges_order_p` is `VERIFIED` for Lax-Friedrichs and Lax-Wendroff. Upwind's stays `NOT_REFUTED`: it also
claims space and time orders, which the theorem does not cover. For nonlinear schemes nothing here applies and
the float study is the only evidence of order.

FTCS: the row is silent (stability is `REFUTED`) and the study decides `converges_order_p`. At the spec's
dt/dx = 4/5, T = 1/2, round-off in the unstable modes grows to 1e11 by N = 400 and the study prints
`REFUTED_EMPIRICALLY`. At dt/dx = 1/2, T = 1/4 the same study prints order 1.00 and `NOT_REFUTED`; at those
parameters only the exact von Neumann checks (`REFUTED`) show the instability.

Lax-Richtmyer is asymptotic: nothing about the constant or where the asymptotic regime starts, and "order p"
means at least p. The truncation expansion assumes enough smooth derivatives; for data with a kink or a shock
the theorem says nothing.

## Shock speed and weak limits (`shockspeed.py`, `fixedjump.py`)

Three sufficient rows about the limit dx -> 0 at fixed dt/dx, scalar laws:

- `limit_is_weak_solution` from conservation (Lax–Wendroff 1960): for a conservative scheme with a consistent,
  locally Lipschitz flux, every bounded a.e. limit is a weak solution. Conditional: it does not say the scheme
  converges, and the limit may be a non-entropy weak solution.
- `correct_shock_speed` from monotonicity (Crandall–Majda). Also needs `shock_scope_monotone`: every
  (uL, uR, dt/dx) of the spec's shock study is inside the certified monotone bound. `VERIFIED` for
  Lax–Friedrichs and Engquist–Osher on Burgers; Rusanov is certified only up to 1/3 while its study runs at
  4/5, so it stays `NOT_REFUTED`.
- `correct_shock_speed` from exact TVD (Helly + Lax–Wendroff). A subsequence only; its limit may contain an
  entropy-violating discontinuity that still moves at the RH speed. TVD is exact only for linear advection,
  where the only discontinuities are contacts, so the row is correct but weak.

`flux_lipschitz` checks the flux by form: polynomials, |.| and factors in dt/dx are locally Lipschitz; a
square root of anything other than an even power, a division by the states, or sin, exp give `UNKNOWN`.

The exact necessary rows work on the update as written, so they cover non-conservative schemes. They look for
a jump uL | uR that the update returns unchanged at every stencil position, as an identity in dt/dx, with
f(uL) != f(uR): the limit is then a stationary jump that is not a weak solution (`stationary_rh_violation`).
For `correct_shock_speed` the jump must also be a Lax shock (`stationary_shock_rh_violation`), because a
frozen expansion shows a wrong limit, not a shock at a wrong speed. Candidates are the spec's shock-study pairs
and a small grid, each hit replayed in exact rationals; no pair found gives `NOT_APPLICABLE`, which decides
nothing. The quasilinear upwind scheme on Burgers freezes the Lax shock 1 | 0, so all three claims are
`REFUTED` exactly. A conservative consistent scheme is never refuted this way: Roe without a fix freezes
-1 | 1, a non-entropy weak solution, and only the steady-step check catches it.

## Stated identities (`identity.py`)

`stated_identity` checks a formula a paper prints, not a property of the scheme. `form` picks the identity:
`entropy_balance` (the semi-discrete entropy balance on the 3-point stencil), `entropy_pair`
(q' = eta' f'), `viscosity_form` (F = (f(uL) + f(uR))/2 - Q (uR - uL)/2), `amplification` (the stated g is
the symbol of a linear update) or `flux_equality` (a flux equals a formula or the Godunov flux on a region, by
branches; [below](#the-flux_equality-form-flux_equalitypy)).

LHS - RHS is brought to N/Dn over the normal form of `poly.py`. Division by a sum is allowed here, and the
identity then holds wherever every denominator is non-zero. `VERIFIED`: N normalises to 0. `REFUTED`: an exact
rational point in the domain where every written denominator is non-zero and N/Dn != 0. Everything else is
`UNKNOWN`: exp, log, non-integer powers, or a non-zero N with no witness. No verdict comes from float sampling.
A true entropy pair with a log or exp term therefore comes out `UNKNOWN`, never `REFUTED`.

Not covered: systems, fully discrete identities summed over the grid, stencils wider than three points for the
balance form, non-rational entropies. In `benchmark/outside`, identity (3.3) of
`fjordholm_mishra_tadmor_2012_tecno:04` as transcribed is `REFUTED` and is `VERIFIED` with the minus sign that
the paper's Lemma 3.2 uses.

### The flux_equality form (`flux_equality.py`)

Added 2026-12-16 for the Burgers milestone (`research/milestone-burgers/CLAIMS.md`): most of its printed claims say
that a numerical flux equals a formula, or the exact (Godunov) flux, on a region of states, split by sign branches.
The code is `physverify/schemes/flux_equality.py`; tests are `tests/test_flux_equality.py`, and the bench rows are in
`tests/test_stated_identity.py` (`FLUX_EQUALITY`).

This form is not yet in `docs/spec-format.md` or in the claim-kinds registry (`physverify/claimkinds.py`, rendered
in `docs/claim-kinds.md`). Both are files a spec writer is given. Their sha256 are recorded in the reading-policy
preregistration, and `tests/test_spec_format_doc.py` holds `docs/spec-format.md` true of the pinned checkers, which
do not read the keys below. Adding the form there needs a dated amendment first.

#### The block

```json
{"stated_identity": {"form": "flux_equality",
                     "lhs": "optional: an expression in uL, uR (lam, params, lets); default scheme.numerical_flux",
                     "target": "an expression, or \"godunov\"",
                     "branches": [{"when": ["p > q", "p >= q"], "target": "an expression"}],
                     "domain": ["p > q", "p >= q"],
                     "let": {"name": "expression"}}}
```

- Give exactly one of `target` and `branches`.
- `target: "godunov"` generates the exact Riemann flux of `pde.flux` as branches (`godunov_branches`). This is only
  done for a quadratic flux a*u^2 + b*u + c with rational a != 0. There the sonic point s = -b/(2a) is exact and
  f'' = 2a has a fixed sign. Any other flux is refused (UNKNOWN), and no sonic point is guessed. For Burgers, f = u^2/2:

  | when | target |
  |---|---|
  | uR >= uL, uL >= 0 | f(uL) |
  | uR >= uL, 0 >= uR | f(uR) |
  | 0 > uL, uR > 0 | f(0) = 0 |
  | uL > uR, uL + uR >= 0 | f(uL) |
  | uL > uR, 0 > uL + uR | f(uR) |

  A concave flux (a < 0) gets the mirror image: for uL <= uR, the lesser of f(uL) and f(uR); for uL > uR, the
  sonic value when uR < s < uL.
- `when` and `domain` conditions are "p > q" or "p >= q". They must be affine in the variables to be decided;
  otherwise the answer is UNKNOWN. A `when` must have a constant denominator. `let` names are put into `lhs`, the
  targets and the `when` conditions, in order. A let may not be named like a variable (u, uL, uR, lam, nu) or a
  param: it would rewrite the generated Godunov conditions but not their targets. In `specs/<system>.json` lets
  must be in sorted order, because the generated rows are written with sorted keys.
- "Every written denominator" means every denominator written by LHS, any target, the domain or a `when`
  condition, cancelled ones included (1/(1/uL)). The claim is about the states where all of them are non-zero: a
  witness gives each one a non-zero value (checked again by the replay), and so does the point of the domain that a
  VERIFIED rests on.

#### The decision (exact rationals only)

1. **Each branch, on the domain.** The conditions become a disjunction of conjunctions of affine inequalities.
   Every |x| = sqrt(x^(2k)) in LHS - target is split into the closed cells x >= 0 and x <= 0. An x that is not affine
   is split through affine factors found by exact division (for example |f(p) - f(q)| = |(p - q)(p + q)|/2). If no
   such factorisation is found, the answer is UNKNOWN. A cell with no point over Q is dropped (Fourier-Motzkin). So
   is a cell on which a written denominator normalises to 0: nothing has a value there. The cells kept cover the
   branch.

   On each kept piece, LHS - target = N/Dn. The piece's affine hull is computed exactly from its implicit
   equalities. If N vanishes on the hull, the identity holds there. If a written denominator vanishes on the whole
   hull, the piece has no state with a value. Otherwise a grid with deg + 1 values per free coordinate, inside the
   relative interior, holds a point where N, Dn and every written denominator are non-zero (the combinatorial
   Nullstellensatz). `replay.compare` then evaluates LHS and the target as written at that point, inside the domain
   and the branch, before REFUTED is answered.
2. **Cover.** A state of the domain that no branch covers, where LHS has a value, is a gap. It is decided the same
   way and replayed (the point is in the domain, LHS is defined there, and every branch fails one of its
   conditions). The answer is MALFORMED: the claim states no target at that point. A gap is never reported as
   REFUTED.
3. **VERIFIED** needs every non-empty branch to hold on every piece and no gap. It also goes through
   `identity._verified`, so the stated domain must have a point. A branch that meets the domain in no state is
   listed as empty, with its conflicting conditions.

The precedence is REFUTED, then a gap (MALFORMED), then UNKNOWN (something not decided), then VERIFIED. The
witness lists every branch with its result (`holds`, `refuted`, `empty: ...`, `undecided: ...`).

#### In the per-system spec

`specs/burgers.json` has `identities`, one stated-identity row each, generated into `specs/generated/burgers/`.
Each identity gives a `scheme`: either the slug of a scheme of the spec (whose block and params the row carries) or a
block of its own. A scheme may carry `licensed_by: {"identities": [...], "note": "..."}`: the identities that license
how its flux is written. The generator checks that each one is a flux_equality about that flux and is VERIFIED, and
`MANIFEST.json` records them.

## Scope

One space dimension. Scalar laws, except shallow water ([systems.md](systems.md)), one claim about the 1D Euler
equations ([above](#positive-density-and-pressure-for-the-1d-euler-equations)) and one about the 1D vacuum Maxwell
equations ([above](#the-energy-of-the-1d-maxwell-equations)). Three-point stencils for the Tadmor check,
five points for the rest. Limiter checks for linear advection only. Periodic grids (the shock-speed and
rarefaction studies use transmissive boundaries). Riemann data with a single shock or a single fan; the exact
fan is for Burgers only. Positivity of nonlinear schemes is out of scope, except the depth
of shallow water and that claim about the Euler equations; monotonicity is covered for fluxes
whose cells give affine partials in w = lam*u.
