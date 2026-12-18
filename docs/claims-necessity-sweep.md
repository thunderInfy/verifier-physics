# Claim-table sweep: does each check's outcome depend only on what its claim asserts?

The table is `CLAIMS` in `physverify/schemes/claims.py`. For every (claim, check, relation) row we asked: can the
check pass or fail because of a property the claim does not assert (consistency, convergence, conservation, a CFL
bound, an entropy condition)? If it can, a NECESSARY or EQUIVALENT row refutes a true claim, or a SUFFICIENT or
EQUIVALENT row verifies a false one, and a spec that is right gets `INCONSISTENT` or the wrong verdict.

Verdicts: **sound** (the outcome depends only on what the claim asserts, plus the premises the row's `requires`
list makes the judge check), **wrong** (it depends on something else), **unclear** (a gap we could not settle
inside this change; the row is left as it was, with the reason).

The sweep was done on 2026-12-17 against the table at that date: 56 rows before the change, 55 after.

## Result

| | rows |
|---|---|
| sound | 53 |
| wrong, removed | 1 (`conservative` / `shock_speed`) |
| wrong, fixed in `ssp.py` (the fix is in a checker, not the table) | 1 (`ssp_preserves` / `ssp_linear`) |
| unclear, then fixed (`flux_lipschitz` required, 2026-12-17) | 1 (`selects_entropy_solution` / `monotonicity`) |

Two sentences that named the wrong premise were reworded (text only, no verdict depends on them); they are
listed after the table.

## Every row

N = NECESSARY, S = SUFFICIENT, E = EQUIVALENT; "needs" = the row's `requires` list.

| # | Claim | Check | Rel. | Verdict | Reason |
|---|---|---|---|---|---|
| – | `conservative` | `shock_speed` | N | **wrong, removed** | The study's speed depends on consistency as well: a conservative but inconsistent flux (e.g. the physical part scaled by 101/100) moves the shock at the wrong speed, so the study refuted conservation for schemes the telescoping check proves conservative (9 pool mutants `INCONSISTENT`). Shock speed stays N for `correct_shock_speed`. |
| 1 | `consistent` | `consistency` | E | sound | F(u,u) = f(u) checked exactly, which is the claim. |
| 2 | `conservative` | `conservation` | E | sound | Telescoping of the update is the definition of flux form. |
| 3 | `positive_under_cfl` | `positivity` | E | sound | Non-negative coefficients of the linear update at the stated CFL are the claim; no constant-preservation premise is used. |
| 4 | `entropy_stable_tadmor` | `entropy_stability` | E | sound | Tadmor's comparison with the entropy-conservative flux is the definition. |
| 5 | `selects_entropy_solution_semidiscrete` | `entropy_stability` | S | sound | Q >= 0 near the diagonal forces F(u,u) = f(u), so consistency is implied; the convergence premise is listed as an assumption of the verdict. |
| 6 | `selects_entropy_solution_semidiscrete` | `steady_nonentropy_step_semidiscrete` | N | sound | A steady expansion shock of the semi-discrete scheme is a non-entropy limit whatever else holds. |
| 7 | `monotone_under_cfl` | `monotonicity` | E | sound | Exact monotonicity of H at the stated CFL is the claim. |
| 8 | `selects_entropy_solution` | `entropy_rarefaction` | N | sound | A wrong rarefaction limit is not the entropy solution, whether the cause is entropy, consistency or conservation. |
| 9 | `selects_entropy_solution` | `steady_nonentropy_step` | N | sound | A steady expansion shock is a non-entropy limit. |
| 10 | `selects_entropy_solution` | `monotonicity` | S | **unclear -> fixed: `flux_lipschitz` required** | Crandall–Majda assumes a Lipschitz numerical flux, so the row now needs `flux_lipschitz` next to conservation and consistency, as the same theorem's row under `correct_shock_speed` does. See below. |
| 11 | `selects_entropy_solution` | `stationary_rh_violation` | N | sound | A frozen jump with f(uL) != f(uR) is not a weak solution, so not the entropy solution. |
| 12 | `consistent_order_p` | `truncation_order` | E | sound | The exact truncation order is the claim. |
| 13 | `von_neumann_stable_under_cfl` | `von_neumann` | E | sound | The amplification-factor bound at the stated CFL is the claim. |
| 14 | `stable_for_small_cfl` | `von_neumann_small_cfl` | E | sound | Same bound for some CFL > 0. |
| 15 | `converges_order_p` | `order/combined` | N | sound | Convergence at order p implies the observed order on smooth data; a convergent scheme is consistent, so the study asks nothing extra. |
| 16 | `converges_order_p` | `order/space` | N | sound | As row 15. |
| 17 | `converges_order_p` | `order/time` | N | sound | As row 15. |
| 18 | `converges_order_p` | `truncation_order` | S | sound | Lax–Richtmyer; needs `von_neumann` and `lax_richtmyer_scope` (linear, combined refinement, smooth data). |
| 19 | `correct_shock_speed` | `shock_speed` | N | sound | The claim is the Rankine–Hugoniot speed in the limit; consistency and conservation are what the claim is about here, not extra premises. |
| 20 | `correct_shock_speed` | `monotonicity` | S | sound | Crandall–Majda + Lax–Wendroff; needs conservation, consistency, `flux_lipschitz`, `shock_scope_monotone`. |
| 21 | `correct_shock_speed` | `tvd_harten` | S | sound | Helly + Lax–Wendroff (a subsequence); needs conservation, consistency, `flux_lipschitz`, `shock_scope_tvd`. |
| 22 | `correct_shock_speed` | `stationary_shock_rh_violation` | N | sound | A frozen Lax shock with f(uL) != f(uR) moves at speed 0, not the RH speed. |
| 23 | `limit_is_weak_solution` | `conservation` | S | sound | Lax–Wendroff; needs consistency and `flux_lipschitz`; bounded a.e. convergence is the claim's own hypothesis. |
| 24 | `limit_is_weak_solution` | `stationary_rh_violation` | N | sound | A steady jump with f(uL) != f(uR) is a limit that is not a weak solution. |
| 25 | `tvd_under_cfl` | `tvd_harten` | S | sound | Harten's incremental-form lemma is a sufficient condition for TVD at the stated CFL. |
| 26 | `tvd_under_cfl` | `tv_increase` | N | sound | An explicit TV increase at a CFL in range refutes TVD. |
| 27 | `tvd_under_cfl` | `tvd_linear` | E | sound | For a linear update TVD iff non-negative coefficients summing to 1; `_tvd_setup` returns UNKNOWN when they do not sum to 1. |
| 28 | `local_max_principle_under_cfl` | `tvd_harten` | S | sound | The incremental-form identity forces H(c,c,c) = c, and C, D >= 0 with C + D <= 1 then gives the local bound. |
| 29 | `local_max_principle_under_cfl` | `max_principle_violation` | N | sound | An explicit value outside the local [min, max] refutes it. |
| 30 | `local_max_principle_under_cfl` | `max_principle_linear` | E | sound | As row 27, guarded by `_tvd_setup`. |
| 31 | `truncation_order_smooth_data` | `truncation_branches` | S | sound | Order p on every branch of the piecewise flux covers smooth data. |
| 32 | `truncation_order_smooth_data` | `truncation_smooth_data` | N | sound | A lower order on smooth data refutes it. |
| 33 | `converges_order_p_l1` | `order_l1/combined` | N | sound | As row 15, in L1. |
| 34 | `converges_order_p_linf` | `order_linf/combined` | N | sound | As row 15, in L-infinity. |
| 35 | `hyperbolic` | `hyperbolicity` | E | sound | Real eigenvalues of the flux Jacobian is the claim. |
| 36 | `positive_depth_under_cfl` | `depth_positivity` | N | sound | Only a finite h <= 0 at a CFL inside the claimed bound refutes. |
| 37 | `positive_depth_under_cfl` | `depth_positivity_exact` | E | sound | The exact depth bound at the stated CFL is the claim. |
| 38 | `converges_to_riemann_solution` | `riemann_l1` | N | sound | An L1 error that does not fall refutes convergence to the stated Riemann solution (systems and scalar cases alike). |
| 39 | `stated_identity` | `stated_identity` | E | sound | The identity is checked as written. |
| 40 | `ssp_preserves` | `ssp` | S | sound | Shu–Osher: the forward-Euler property at the stated CFL, scaled by the SSP coefficient. |
| 41 | `ssp_preserves` | `ssp_linear` | E | **wrong, fixed in `ssp.py`** | Before the guard, the check read the forward-Euler step's coefficients as a convex combination without checking that they sum to 1, which the claim does not assert. See below. |
| 42 | `ssp_preserves` | `ssp_violation` | N | sound | An explicit violation of the property after one RK step refutes it. |
| 43 | `ssp_class_preserves` | `ssp_class` | E | sound | Class theorem stated for the class the claim names. |
| 44 | `ssp_coefficient` | `ssp_coefficient` | E | sound | The coefficient is computed exactly from the Butcher/Shu–Osher form. |
| 45 | `tvd_monotone_class` | `monotone_class` | E | sound | Class theorem (monotone conservative consistent => TVD); the class names those premises. |
| 46 | `local_max_principle_monotone_class` | `max_principle_class` | E | sound | As row 45, for the maximum principle. |
| 47 | `tvd_limiter_class` | `limiter_class` | E | sound | Sweby's region, a property of the limiter class the claim names. |
| 48 | `tvd_incremental_form` | `incremental_form_tvd` | E | sound | Harten's lemma for the stated C, D. |
| 49 | `max_principle_incremental_form` | `incremental_form_max_principle` | E | sound | As row 48. |
| 50 | `tvd_monotone_class_exists` | `monotone_class_exists` | S | sound | One member of the class is enough for an existence claim. |
| 51 | `local_max_principle_monotone_class_exists` | `max_principle_class_exists` | S | sound | As row 50. |
| 52 | `tvd_limiter_class_exists` | `limiter_class_exists` | S | sound | As row 50. |
| 53 | `ssp_class_preserves_exists` | `ssp_class_exists` | S | sound | As row 50. |
| 54 | `godunov_order_barrier` | `godunov_barrier` | E | sound | The claim states consistency of the linear monotone schemes it ranges over. |
| 55 | `conservation_class` | `conservation_class` | E | sound | Telescoping over the class. |

## Row 41, `ssp_preserves` / `ssp_linear`: wrong, fixed in `ssp.py`

`ssp_linear` treats the forward-Euler step u_i - lam*(...) as a combination sum_k R_k u_{i+k} and reads non-negative
R_k as "the step keeps the property". That is true only if sum_k R_k = 1 (the step keeps constants), which
`ssp_preserves` does not assert and the check did not test before the guard, though its VERIFIED message said it
did. The sibling checks `tvd_linear` and `max_principle_linear` return UNKNOWN in that case (`_tvd_setup`). A probe
before the guard, SSPRK(3,3), cfl 1/2, linear advection a = 1:

| update | property | `ssp_linear` | `ssp_violation` | claim |
|---|---|---|---|---|
| u0 - lam*a*(u0 - um1) + lam*u0/10 | max_principle | VERIFIED | REFUTED | INCONSISTENT |
| u0 - lam*a*(u0 - um1) + lam*u0/10 | tvd | VERIFIED | REFUTED | INCONSISTENT |
| u0 - lam*a*(u0 - um1) - lam*u0/10 | max_principle | VERIFIED | REFUTED | INCONSISTENT |
| u0 - lam*a*(u0 - um1) - lam*u0/10 | tvd | VERIFIED | not refuted | VERIFIED (correct: a damped TVD step is TVD) |

Every repo spec with an `ssp` block is in flux form, where sum R_k = 1 holds, so no committed verdict is affected.
Removing the row would drop the only exact route for linear updates, so we left it. The guard is now in `ssp.py`:
`ssp_linear` needs S = sum_k R_k = 1 for max_principle and S <= 1 on [0, cfl] for tvd, and answers UNKNOWN
otherwise. Since 2026-12-18 a max_principle claim with cfl > 0 and S not identically 1 is REFUTED instead (see
Follow-ups): in the table above, the two max_principle rows are now REFUTED by both checks; the tvd row with the
growing update is UNKNOWN by `ssp_linear` and REFUTED by `ssp_violation`, as before.

## Row 10, `selects_entropy_solution` / `monotonicity`: unclear, then fixed

Crandall–Majda assumes a Lipschitz numerical flux, and the `correct_shock_speed` row that cites the same theorem
needed `flux_lipschitz` while this one did not. The sweep first left it: in the current fragment every H is locally
Lipschitz on the range the maximum principle confines it to. Since 2026-12-17 the row requires `flux_lipschitz` too.
`schemes._rows` runs that check whenever a named claim's row needs it, so a spec does not have to list it.
`flux_lipschitz` accepts polynomials, sums, products, non-negative integer powers, |.| written as sqrt(g^(2m)) and
state-free factors, and a division only by a state-free monomial; anything else is UNKNOWN. Local Lipschitz is
enough, since a monotone conservative scheme keeps every state in the hull of the data.

What moved (verdicts before and after over `schemes/**/*.json`, `specs/generated/**`, every row of
`specs/burgers.json` and both refuted pools):

- No verdict and no `decided_by` changed (43 scheme files, 38 generated specs, 38 rows of `specs/burgers.json`). The
  10 `selects_entropy_solution` verdicts VERIFIED by monotonicity already ran `flux_lipschitz` for
  `correct_shock_speed`, and it is VERIFIED on each.
- Both refuted pools re-score byte-identical (`--check`), so neither was regenerated.
- `schemes/limiters/burgers-muscl-minmod-rusanov.json` and `broken-burgers-muscl-minmod-roe-no-entropy-fix.json` now
  also run `flux_lipschitz` (VERIFIED by form); their `selects_entropy_solution` verdicts (UNKNOWN, REFUTED) are
  decided elsewhere and do not move.
- On the Lean store on main the four VERIFIED `selects_entropy_solution` verdicts that the monotonicity theorem proved
  per cell (Burgers Engquist–Osher, Lax–Friedrichs, Rusanov, under the store's names for the hand files the
  generated rows replaced, and the Engquist–Osher bench unit) now also rest on
  `flux_lipschitz`, an exact Python check, so their label goes from the Lean one to exact
  (`lean_measured_key_a416bf2fb703.json`; `benchmark/sign_cover/ASSURANCE.md`: whole domain 17 -> 13, its
  CONDITIONAL sub-row 4 -> 0). The pinned run the papers print is unchanged.

Findings (verdicts that went UNKNOWN): none.

## Sentences reworded (text only)

| Where | Before | After | Why |
|---|---|---|---|
| `physverify/schemes/claims.py`, `_CRANDALL_MAJDA` | "a monotone consistent scheme keeps them there by the maximum principle" | "a monotone conservative scheme keeps them there ..." | Monotone + conservative suffices: conservation form gives H(c,c,c) = c, which the maximum principle needs (Lean: `MaxPrincipleH6.iterate_mem_Icc`). Consistency is not the premise. |
| `physverify/schemes/shockspeed.py`, `shock_scope_monotone` docstring | "A monotone consistent scheme keeps its values in [min, max] of the data" | "A monotone conservative scheme keeps ..." | Same reason. |

## Follow-ups

- max_principle with S != 1 is REFUTED rather than UNKNOWN. Done 2026-12-18, in commit 22db8fd7 ("ssp_linear:
  max_principle with S = sum_k R_k(nu) not identically 1 is REFUTED by constant data (exact witness)"). A constant
  periodic state c goes to S(nu) c in one step. `ssp._off_one` picks nu = cfl when S(cfl) != 1, else the simplest
  rational of (0, cfl) with S(nu) != 1 (smallest denominator, then smallest numerator). `ssp._constant_refutation`
  takes c = 1 if S(nu) > 1 and c = -1 otherwise, on a periodic grid as wide as the stencil, replays the step with
  `schemes/replay.py:rk_step` from the update as written, and refutes only if the step equals S(nu) c in every cell
  and `_violates` says the maximum principle fails; everything is exact rationals. TVD with S above 1 stays UNKNOWN
  (constant data have TV 0). Boundary conditions: specs state none for claims (docs/spec-format.md: the grid of the
  linear checks is periodic and no boundary condition can be stated; `test.boundary` belongs to the order studies
  only), so every witness is periodic and the row says "periodic grid".

  What moved (verdicts before and after over `schemes/**/*.json` and `specs/generated/**`, and both refuted pools):
  no verdict, `decided_by` or check status changed (43 scheme files, 38 generated specs): no repo spec has a
  max_principle `ssp_linear` row with S != 1. The `assumptions` text of the three `ssp_linear` rows moved with the
  reworded `_LINEAR_EQ` (`schemes/ssp/advection-upwind-rk4.json` and `advection-upwind-ssprk33.json`, VERIFIED;
  `broken-advection-upwind-ssprk33-wide-cfl.json`, REFUTED). Both refuted pools re-score byte-identical (`--check`).
  The Lean store on main is carried to `lean_measured_key_ff04a7b022e9.json` (688 theorems, 0 re-run, no claim or
  check differs).
