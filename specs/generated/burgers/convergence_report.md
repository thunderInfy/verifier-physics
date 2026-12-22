<!-- generated, untrusted: written by physverify.spec from the spec with sha256 4461ad50b0c3806be8a9df6f546beddda2791a5747a019d0143c1d95fe00d868; do not edit -->

# Convergence report: burgers

Generated from the spec, untrusted: evidence that points at checks; the hypotheses and their wording are those of research/milestone-burgers/CONVERGENCE_SCOPE.md (section 3). Statuses: CERTIFIED (by the check named), REFUTED (the check named refuted the hypothesis), NOT CERTIFIED (no support either way, with the reason), ARGUED (the step is an argument, in the file named), INPUT, decided per run. Assurance: a Lean theorem (named only when the kernel accepted a theorem of exactly that property, or of its negation, which the row then says, for an equal row), an exact check, argued, input, or not certified.

## Theorem: CITED

- [S] F. Şabac, SIAM J. Numer. Anal. 34 (1997), 2306-2318, Theorem 2.1 (attributed there to Kuznetsov, 1976; [K] is USSR Comput. Math. Math. Phys. 16 (1976), no. 6, 105-119): a monotone, conservative and consistent scheme with a Lipschitz continuous numerical flux converges in L∞([0,T], L1(R)) to the entropy solution for any u0 in L1 ∩ L∞(R); if u0 also has bounded variation, the L1 error is at most C_T·√Δx for 0 ≤ t ≤ T.
- [CM] M. G. Crandall and A. Majda, Math. Comp. 34 (1980), no. 149, 1-21, Theorem 1: consistent conservation-form schemes, monotone on [a, b], Lipschitz numerical fluxes, u0 in L1 ∩ L∞ in [a, b], fixed λ: L1 convergence, no rate.

- Provenance: [CM]: the full text was read in OCR only, not on page images. Theorem 1 is printed for two space dimensions; the 1D form is our reading.
- Provenance: [K]: read on page images; its Theorem 4 has the rate for the Lax scheme only, so the rate here rests on [S].
- Provenance: C_T: what it depends on (TV(u0), T, the flux's Lipschitz constant): no source we read says so for a merely Lipschitz flux.
- Provenance: The √Δx rate is an upper bound for all BV data ([S] shows it attained for some data), not a prediction of any observed rate.
- Source: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 2.

## Flux-level verdicts

| scheme | verdict |
|---|---|
| engquist-osher | flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run) |
| lax-friedrichs | flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run) |
| roe-harten-fix | theorem not shown to apply: H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 not certified: no CFL bound claimed (claims.monotone_cfl). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme. |
| rusanov | flux-level hypotheses H2-H5 hold under CFL c = 1/3, H4 through an argued step (the run-level hypotheses are decided per run) |
| godunov | flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run) |
| godunov-max-form | flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run) |
| broken-nonconservative | theorem not shown to apply: H2 fails: the update is not in flux form (checks.conservation REFUTED); H3 not certified: the update has no numerical flux; H4 not certified (no numerical flux). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme. |
| broken-roe-no-entropy-fix | theorem not shown to apply: H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 fails under the claimed CFL c = 1 (checks.monotonicity REFUTED; counterexample in the H5 row). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme. |
| broken-rusanov-wide-cfl | theorem not shown to apply: H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 fails under the claimed CFL c = 1 (checks.monotonicity REFUTED; counterexample in the H5 row). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme. |
| broken-scaled-flux | theorem not shown to apply: H3 fails: F(u, u) differs from f(u) (checks.consistency REFUTED); H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 not certified: no CFL bound claimed (claims.monotone_cfl). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme. |

## engquist-osher

Engquist-Osher, Burgers

**Verdict:** flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run)

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). Note: Lean theorem s0_conservation_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-engquist-osher.json (that file's bytes are now specs/generated/burgers/engquist-osher.json) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | Lean theorem s0_consistency_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-engquist-osher.json (that file's bytes are now specs/generated/burgers/engquist-osher.json) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | ARGUED | argued | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); with H5 and H6 the values stay in [min u0, max u0], where local means Lipschitz: that step is argued, not checked. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.monotonicity: monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with lam*\|f'(u)\| <= 1 (c = claims.monotone_cfl = 1); every partial of H is >= 0 on each of 8 closed sign cells within the CFL region (certificates below); H is continuous, so it is non-decreasing. Note: the measured Lean run has kernel-accepted theorems for each cell, but the cover of the CFL region by the cells is exact Python, so no single Lean theorem states H5. |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it (the solver link's cfl_bound line, for a fixed step); the extension to every step is argued for lam > 0 and states with lam*\|f'(u)\| <= 1 (the H5 row's range), through the maximum principle, which needs H2 and H5, not H3. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row; research/milestone-burgers/MaxPrinciple.lean, MaxPrincipleH6.iterate_mem_Icc (lake env lean, unmeasured). Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): VERIFIED: every shock-study case is inside the monotone range (structural, exact). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: the step from locally Lipschitz (the exact check, by form) to Lipschitz on [min u0, max u0] is argued, through H5 and H6 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step is argued for lam > 0 and states with lam*|f'(u)| <= 1 (the H5 row's range), through the maximum principle of a monotone scheme in conservation form, which needs H2 and H5, not H3 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row).
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## lax-friedrichs

Lax-Friedrichs, Burgers

**Verdict:** flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run)

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0; every denominator the spec writes is non-zero: 2 * lam). Note: Lean theorem s1_conservation_0 of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-lax-friedrichs.json (that file's bytes are now specs/generated/burgers/lax-friedrichs.json) (the same statement is named s0_conservation_0 in that run's per-scheme file) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | Lean theorem s1_consistency_0 of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-lax-friedrichs.json (that file's bytes are now specs/generated/burgers/lax-friedrichs.json) (the same statement is named s0_consistency_0 in that run's per-scheme file) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | ARGUED | argued | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); with H5 and H6 the values stay in [min u0, max u0], where local means Lipschitz: that step is argued, not checked. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.monotonicity: monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with lam*\|f'(u)\| <= 1 (c = claims.monotone_cfl = 1); every partial of H is >= 0 on each of 1 closed sign cells within the CFL region (certificates below); H is continuous, so it is non-decreasing. Note: the measured Lean run has kernel-accepted theorems for each cell, but the cover of the CFL region by the cells is exact Python, so no single Lean theorem states H5. |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it (the solver link's cfl_bound line, for a fixed step); the extension to every step is argued for lam > 0 and states with lam*\|f'(u)\| <= 1 (the H5 row's range), through the maximum principle, which needs H2 and H5, not H3. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row; research/milestone-burgers/MaxPrinciple.lean, MaxPrincipleH6.iterate_mem_Icc (lake env lean, unmeasured). Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): VERIFIED: every shock-study case is inside the monotone range (structural, exact). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: the step from locally Lipschitz (the exact check, by form) to Lipschitz on [min u0, max u0] is argued, through H5 and H6 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step is argued for lam > 0 and states with lam*|f'(u)| <= 1 (the H5 row's range), through the maximum principle of a monotone scheme in conservation form, which needs H2 and H5, not H3 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row).
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## roe-harten-fix

Roe flux for Burgers with Harten's entropy fix, delta = 1/2

**Verdict:** theorem not shown to apply: H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 not certified: no CFL bound claimed (claims.monotone_cfl). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme.

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). Note: Lean theorem s2_conservation_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-roe-harten-fix.json (that file's bytes are now specs/generated/burgers/roe-harten-fix.json) (the same statement is named s0_conservation_0 in that run's per-scheme file) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | Lean theorem s2_consistency_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-roe-harten-fix.json (that file's bytes are now specs/generated/burgers/roe-harten-fix.json) (the same statement is named s0_consistency_0 in that run's per-scheme file) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | NOT CERTIFIED | not certified | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); the step to Lipschitz on [min u0, max u0] goes through H5, which is not certified here (no CFL bound claimed), so it has no support. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | NOT CERTIFIED | not certified | checks.monotonicity NOT_APPLICABLE: no CFL bound claimed (claims.monotone_cfl). |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed step); the extension to every step goes through H5's maximum principle, and H5 is not certified, so it has no support for this scheme. Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): NOT_APPLICABLE: no monotone CFL bound is claimed (claims.monotone_cfl). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: the argued step to Lipschitz on [min u0, max u0] (from locally Lipschitz, the H4 row's check) goes through H5, which is not certified here (no CFL bound claimed), so that step has no support (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step would go through H5's maximum principle (the range a monotone conservative scheme keeps), and H5 is not certified, so the extension has no support; a run's cfl_bound line covers the run's data only.
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## rusanov

Rusanov (local Lax-Friedrichs), Burgers

**Verdict:** flux-level hypotheses H2-H5 hold under CFL c = 1/3, H4 through an argued step (the run-level hypotheses are decided per run)

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). Note: Lean theorem s3_conservation_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-rusanov.json (that file's bytes are now specs/generated/burgers/rusanov.json) (the same statement is named s0_conservation_0 in that run's per-scheme file) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | Lean theorem s3_consistency_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/burgers-rusanov.json (that file's bytes are now specs/generated/burgers/rusanov.json) (the same statement is named s0_consistency_0 in that run's per-scheme file) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | ARGUED | argued | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); with H5 and H6 the values stay in [min u0, max u0], where local means Lipschitz: that step is argued, not checked. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.monotonicity: monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with lam*\|f'(u)\| <= 1/3 (c = claims.monotone_cfl = 1/3); every partial of H is >= 0 on each of 32 closed sign cells within the CFL region (certificates below); H is continuous, so it is non-decreasing. Note: the measured Lean run has kernel-accepted theorems for each cell, but the cover of the CFL region by the cells is exact Python, so no single Lean theorem states H5. |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it (the solver link's cfl_bound line, for a fixed step); the extension to every step is argued for lam > 0 and states with lam*\|f'(u)\| <= 1/3 (the H5 row's range), through the maximum principle, which needs H2 and H5, not H3. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row; research/milestone-burgers/MaxPrinciple.lean, MaxPrincipleH6.iterate_mem_Icc (lake env lean, unmeasured). Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): NOT_APPLICABLE: outside the certified monotone range: (uL, uR) = (1, 0), dt/dx = 4/5: dt/dx * max\|f'\| = 4/5 (bound 1/3); (uL, uR) = (2, 1/2), dt/dx = 2/5: dt/dx * max\|f'\| = 4/5 (bound 1/3); (uL, uR) = (1, -1), dt/dx = 4/5: dt/dx * max\|f'\| = 4/5 (bound 1/3); (uL, uR) = (1, -1/2), dt/dx = 4/5: dt/dx * max\|f'\| = 4/5 (bound 1/3). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: the step from locally Lipschitz (the exact check, by form) to Lipschitz on [min u0, max u0] is argued, through H5 and H6 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step is argued for lam > 0 and states with lam*|f'(u)| <= 1/3 (the H5 row's range), through the maximum principle of a monotone scheme in conservation form, which needs H2 and H5, not H3 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row).
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## godunov

Godunov (exact Riemann solver), Burgers: F = ((p - q + |p + q|)/2)^2/2 with p = max(uL, 0), q = min(uR, 0), the square of max(|p|, |q|) halved; written so on the identities flux-equality-godunov-square-form and flux-equality-godunov-max-form-square-form

**Verdict:** flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run)

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | ARGUED | argued | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); with H5 and H6 the values stay in [min u0, max u0], where local means Lipschitz: that step is argued, not checked. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.monotonicity: monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with lam*\|f'(u)\| <= 1 (c = claims.monotone_cfl = 1); every partial of H is >= 0 on each of 12 closed sign cells within the CFL region (certificates below); H is continuous, so it is non-decreasing. |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it (the solver link's cfl_bound line, for a fixed step); the extension to every step is argued for lam > 0 and states with lam*\|f'(u)\| <= 1 (the H5 row's range), through the maximum principle, which needs H2 and H5, not H3. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row; research/milestone-burgers/MaxPrinciple.lean, MaxPrincipleH6.iterate_mem_Icc (lake env lean, unmeasured). Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): VERIFIED: every shock-study case is inside the monotone range (structural, exact). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** research/milestone/scalar-riemann-l1/RESULTS.md (specs in research/milestone/scalar-riemann-l1/specs/): riemann_l1 NOT_REFUTED on the preregistered Riemann cases (shock, one-sided and transonic rarefaction), so converges_to_riemann_solution is NOT_REFUTED (empirical, never VERIFIED). The observed orders in that file are TESTED on those data and grids; none of them is the cited theorem. The study ran this flux in its max form (the row godunov-max-form), equal to this one by the identity flux-equality-godunov-max-form-square-form (VERIFIED, the row's licence). Also TESTED (float, on those data and grids): research/milestone/pyclaw-step/README.md, section 2, ran PyClaw's classic order-1 solver (Python kernel, efix on), whose step equals the godunov row's update cell for cell on that file's 8 exact cases (section 1: TESTED, not a proof), in float64 on its four Riemann problems to T = 1/4 at dt/dx = 2/5, N = 80 to 5120, with a boundary certificate on every row. Its observed L1 errors hold for those data and grids only; none of them is the cited theorem. That run's flux is this row's.

**Gaps:**

- H4: the step from locally Lipschitz (the exact check, by form) to Lipschitz on [min u0, max u0] is argued, through H5 and H6 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step is argued for lam > 0 and states with lam*|f'(u)| <= 1 (the H5 row's range), through the maximum principle of a monotone scheme in conservation form, which needs H2 and H5, not H3 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row).
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## godunov-max-form

Godunov, Burgers, in its max form F = max(f(max(uL, 0)), f(min(uR, 0))) with max(a, b) = (a + b + |a - b|)/2: the same flux as the godunov row (flux-equality-godunov-max-form-square-form), kept because its verdicts differ: how the flux is written moves them

**Verdict:** flux-level hypotheses H2-H5 hold under CFL c = 1, H4 through an argued step (the run-level hypotheses are decided per run)

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | ARGUED | argued | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); with H5 and H6 the values stay in [min u0, max u0], where local means Lipschitz: that step is argued, not checked. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.monotonicity: monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with lam*\|f'(u)\| <= 1 (c = claims.monotone_cfl = 1); every partial of H is >= 0 on each of 24 closed sign cells within the CFL region (certificates below); H is continuous, so it is non-decreasing. |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it (the solver link's cfl_bound line, for a fixed step); the extension to every step is argued for lam > 0 and states with lam*\|f'(u)\| <= 1 (the H5 row's range), through the maximum principle, which needs H2 and H5, not H3. Argued in: research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row; research/milestone-burgers/MaxPrinciple.lean, MaxPrincipleH6.iterate_mem_Icc (lake env lean, unmeasured). Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): VERIFIED: every shock-study case is inside the monotone range (structural, exact). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** research/milestone/scalar-riemann-l1/RESULTS.md (specs in research/milestone/scalar-riemann-l1/specs/): riemann_l1 NOT_REFUTED on the preregistered Riemann cases (shock, one-sided and transonic rarefaction), so converges_to_riemann_solution is NOT_REFUTED (empirical, never VERIFIED). The observed orders in that file are TESTED on those data and grids; none of them is the cited theorem. The study's flux is this row's. Also TESTED (float, on those data and grids): research/milestone/pyclaw-step/README.md, section 2, ran PyClaw's classic order-1 solver (Python kernel, efix on), whose step equals the godunov row's update cell for cell on that file's 8 exact cases (section 1: TESTED, not a proof), in float64 on its four Riemann problems to T = 1/4 at dt/dx = 2/5, N = 80 to 5120, with a boundary certificate on every row. Its observed L1 errors hold for those data and grids only; none of them is the cited theorem. That run's flux is the godunov row's, equal to this one by the identity flux-equality-godunov-max-form-square-form (VERIFIED, the godunov row's licence).

**Gaps:**

- H4: the step from locally Lipschitz (the exact check, by form) to Lipschitz on [min u0, max u0] is argued, through H5 and H6 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step is argued for lam > 0 and states with lam*|f'(u)| <= 1 (the H5 row's range), through the maximum principle of a monotone scheme in conservation form, which needs H2 and H5, not H3 (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H6 row).
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## broken-nonconservative

BROKEN: non-conservative upwind for Burgers, u_t + u u_x = 0 discretized directly

**Verdict:** theorem not shown to apply: H2 fails: the update is not in flux form (checks.conservation REFUTED); H3 not certified: the update has no numerical flux; H4 not certified (no numerical flux). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme.

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | REFUTED | exact check (exact arithmetic in Python, not Lean) | checks.conservation REFUTED: update is not in flux form (telescoping residual 1/2*sqrt(u0^2)*lam*um1 + 1/2*sqrt(um1^2)*lam*u0 - sqrt(um1^2)*lam*um1); total changes by 1249/36 on the periodic state below. Note: Lean theorem s6_conservation_0 (states the negation of Conserves: the update does not keep the periodic sum) (with 1 companion theorem, not a negation) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-nonconservative.json (that file's bytes are now specs/generated/burgers/broken-nonconservative.json) (the same statement is named s0_conservation_0 in that run's per-scheme file); flux form implies Conserves (conserves_of_telescoping, lean/PhysVerify/Scheme.lean), so flux form fails too, but no single Lean theorem states the failure of H2, so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | NOT CERTIFIED | not certified | checks.consistency NOT_APPLICABLE: update is not in flux form, so it has no numerical flux. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | NOT CERTIFIED | not certified | no numerical flux: H2 is not certified, and shockspeed.flux_lipschitz reads the flux the update would have if it were conservative. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.monotonicity: monotone: H(um1, u0, up1) is non-decreasing in each argument for lam > 0 and states with lam*\|f'(u)\| <= 1/3 (c = claims.monotone_cfl = 1/3); every partial of H is >= 0 on each of 2 closed sign cells within the CFL region (certificates below); H is continuous, so it is non-decreasing. Note: the measured Lean run has kernel-accepted theorems for each cell, but the cover of the CFL region by the cells is exact Python, so no single Lean theorem states H5. |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed step); the extension to every step goes through H5's maximum principle, and H2 fails (REFUTED), so it has no support for this scheme. Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): NOT_APPLICABLE: outside the certified monotone range: (uL, uR) = (1, 0), dt/dx = 4/5: dt/dx * max\|f'\| = 4/5 (bound 1/3); (uL, uR) = (2, 1/2), dt/dx = 2/5: dt/dx * max\|f'\| = 4/5 (bound 1/3); (uL, uR) = (1, -1), dt/dx = 4/5: dt/dx * max\|f'\| = 4/5 (bound 1/3); (uL, uR) = (1, -1/2), dt/dx = 4/5: dt/dx * max\|f'\| = 4/5 (bound 1/3). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: H2 fails, so no numerical flux is established, the Lipschitz check does not apply and the argued step to Lipschitz on [min u0, max u0] has no support.
- H6: the extension of the CFL condition from the data to every step would go through H5's maximum principle (the range a monotone conservative scheme keeps), and H2 fails (REFUTED), so the extension has no support; a run's cfl_bound line covers the run's data only.
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## broken-roe-no-entropy-fix

BROKEN: Roe (Murman) flux for Burgers without an entropy fix

**Verdict:** theorem not shown to apply: H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 fails under the claimed CFL c = 1 (checks.monotonicity REFUTED; counterexample in the H5 row). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme.

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). Note: Lean theorem s7_conservation_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-roe-no-entropy-fix.json (that file's bytes are now specs/generated/burgers/broken-roe-no-entropy-fix.json) (the same statement is named s0_conservation_0 in that run's per-scheme file) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | Lean theorem s7_consistency_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-roe-no-entropy-fix.json (that file's bytes are now specs/generated/burgers/broken-roe-no-entropy-fix.json) (the same statement is named s0_consistency_0 in that run's per-scheme file) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | NOT CERTIFIED | not certified | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); the step to Lipschitz on [min u0, max u0] goes through H5, which fails here (checks.monotonicity REFUTED under the claimed c = 1), so it has no support. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | REFUTED | Lean theorem s7_monotonicity_ref (states the negation of H5 under the claimed CFL c = 1) (with 1 companion theorem, not a negation) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-roe-no-entropy-fix.json (that file's bytes are now specs/generated/burgers/broken-roe-no-entropy-fix.json) (the same statement is named s0_monotonicity_ref in that run's per-scheme file) | checks.monotonicity REFUTED under the claimed c = 1: H decreases from 554/625 to 17553/20000 when um1 increases by 1/100 at lam = 1, state ['-22/25', '24/25', '-22/25'] (a smaller c is not decided by this row). |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed step); the extension to every step goes through H5's maximum principle, and H5 fails (REFUTED), so it has no support for this scheme. Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): VERIFIED: every shock-study case is inside the monotone range (structural, exact); the claimed bound is c = 1, which the H5 row refutes, so no monotone range is certified. A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** research/milestone/scalar-riemann-l1/RESULTS.md: on the transonic rarefaction (uL, uR) = (-1, 2) the study is REFUTED_EMPIRICALLY, as preregistered: the L1 error against the entropy solution stays above the preregistered floor and changes by less than the 10% threshold from N = 400 to N = 800. An empirical refutation, separate from the hypotheses.

**Gaps:**

- H4: the argued step to Lipschitz on [min u0, max u0] (from locally Lipschitz, the H4 row's check) goes through H5, which fails here (REFUTED under the claimed CFL c = 1), so that step has no support (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step would go through H5's maximum principle (the range a monotone conservative scheme keeps), and H5 fails (REFUTED), so the extension has no support; a run's cfl_bound line covers the run's data only.
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## broken-rusanov-wide-cfl

BROKEN: Rusanov for Burgers claimed monotone for dt/dx*max|u| <= 1 (the sharp bound is 1/3)

**Verdict:** theorem not shown to apply: H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 fails under the claimed CFL c = 1 (checks.monotonicity REFUTED; counterexample in the H5 row). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme.

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0). Note: Lean theorem s8_conservation_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-rusanov-wide-cfl.json (that file's bytes are now specs/generated/burgers/broken-rusanov-wide-cfl.json) (the same statement is named s0_conservation_0 in that run's per-scheme file) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | CERTIFIED | Lean theorem s8_consistency_0 (with 1 companion theorem) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-rusanov-wide-cfl.json (that file's bytes are now specs/generated/burgers/broken-rusanov-wide-cfl.json) (the same statement is named s0_consistency_0 in that run's per-scheme file) | checks.consistency VERIFIED: F(u,u) - f(u) normalizes to 0. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | NOT CERTIFIED | not certified | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); the step to Lipschitz on [min u0, max u0] goes through H5, which fails here (checks.monotonicity REFUTED under the claimed c = 1), so it has no support. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | REFUTED | Lean theorem s8_monotonicity_ref (states the negation of H5 under the claimed CFL c = 1) (with 1 companion theorem, not a negation) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-rusanov-wide-cfl.json (that file's bytes are now specs/generated/burgers/broken-rusanov-wide-cfl.json) (the same statement is named s0_monotonicity_ref in that run's per-scheme file) | checks.monotonicity REFUTED under the claimed c = 1: H decreases from 2433/3200 to 60481/80000 when u0 increases by 1/100 at lam = 1, state ['39/40', '19/20', '1/40'] (a smaller c is not decided by this row). |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed step); the extension to every step goes through H5's maximum principle, and H5 fails (REFUTED), so it has no support for this scheme. Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): NOT_APPLICABLE: the scheme lists no shock-study cases (claims.shock_speed.cases); the claimed bound is c = 1, which the H5 row refutes, so no monotone range is certified. A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: the argued step to Lipschitz on [min u0, max u0] (from locally Lipschitz, the H4 row's check) goes through H5, which fails here (REFUTED under the claimed CFL c = 1), so that step has no support (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step would go through H5's maximum principle (the range a monotone conservative scheme keeps), and H5 fails (REFUTED), so the extension has no support; a run's cfl_bound line covers the run's data only.
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).

## broken-scaled-flux

BROKEN: Lax-Friedrichs for Burgers with the physical flux scaled by 1.01

**Verdict:** theorem not shown to apply: H3 fails: F(u, u) differs from f(u) (checks.consistency REFUTED); H4 not certified (locally Lipschitz by form only; the argued step needs H5); H5 not certified: no CFL bound claimed (claims.monotone_cfl). A failed hypothesis does not by itself imply non-convergence: it means only that the cited theorem is not shown to cover this scheme.

| # | level | hypothesis | status | assurance | reason |
|---|---|---|---|---|---|
| H1 | spec | Scalar law u_t + f(u)_x = 0 with f = u^2/2 (smooth; also convex, which [CM] Theorem 1 does not ask). | INPUT | input | the spec's pde.flux = u^2/2: an input, not a check (C^1 and convexity are not checked). That the solver's Riemann solver uses this f is H9, decided per run. |
| H2 | spec | Conservation form: the update is u_j - λ(F(u_j, u_{j+1}) - F(u_{j-1}, u_j)) for one numerical flux F. | CERTIFIED | exact check (exact arithmetic in Python, not Lean) | checks.conservation: update telescopes: u_i^{n+1} - u_i^n = -lam*(F(u_i, u_{i+1}) - F(u_{i-1}, u_i)) (assumed: lam = dt/dx != 0; every denominator the spec writes is non-zero: 2 * lam). Note: Lean theorem s9_conservation_0 of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-scaled-flux.json (that file's bytes are now specs/generated/burgers/broken-scaled-flux.json) (the same statement is named s0_conservation_0 in that run's per-scheme file) states Conserves (the periodic sum is kept), a consequence of flux form, not flux form itself; so H2's assurance stays the exact check. |
| H3 | spec | Consistency: F(u, u) = f(u) for all u. | REFUTED | Lean theorem s9_consistency_0 (states the negation of H3) of lean_statements.md, kernel-accepted in the measured Lean run of schemes/broken-burgers-scaled-flux.json (that file's bytes are now specs/generated/burgers/broken-scaled-flux.json) (the same statement is named s0_consistency_0 in that run's per-scheme file) | checks.consistency REFUTED: F(u,u) - f(u) = 1/200 at {'u': '1'}. |
| H4 | spec | F Lipschitz ([S]: "Lipschitz continuous"; [CM] Theorem 1: the same, no interval named). | NOT CERTIFIED | not certified | shockspeed.flux_lipschitz VERIFIED: F is locally Lipschitz by form (exact check); the step to Lipschitz on [min u0, max u0] goes through H5, which is not certified here (no CFL bound claimed), so it has no support. |
| H5 | spec | Monotone: H non-decreasing in each argument on the states the run reaches. | NOT CERTIFIED | not certified | checks.monotonicity NOT_APPLICABLE: no CFL bound claimed (claims.monotone_cfl). |
| H6 | run | CFL: λ·max\|f'(u)\| ≤ c over [min u0, max u0], the range a monotone conservative scheme keeps. | decided per run | not certified | a run's data and λ decide it at the data (the solver link's cfl_bound line, for a fixed step); the extension to every step goes through H5's maximum principle, and H5 is not certified, so it has no support for this scheme. Note: the spec's own shock-study cases (shockspeed.shock_scope_monotone): NOT_APPLICABLE: no monotone CFL bound is claimed (claims.monotone_cfl) and the scheme lists no shock-study cases (claims.shock_speed.cases). A note on the spec's study, not a hypothesis of a run. |
| H7 | run | Explicit one-step (forward Euler) update with λ = Δt/Δx fixed, uniform grid, refinement Δx → 0 at fixed λ. | decided per run | not certified | checks.update builds this update from the spec by construction (not a check); for a run, the link's dt_variable and time_integrator lines. One run is one Δx: no run decides the refinement itself. |
| H8 | run | The run is that first-order update: order 1, no limiter, no second-order correction. | decided per run | not certified | the link's order, limiters and kernel_language lines. |
| H9 | run | The run computes the update the spec writes (the solver's fluctuations equal the flux differences of the spec's F). | decided per run | not certified | the link's implied flux, riemann_solver and efix lines (the vendored Riemann solver's fluctuations against the spec's flux). |
| H10 | run | Data: u0 in L1 ∩ L∞ for convergence, also in BV for the rate ([S]); initial values as cell averages. | decided per run | not certified | the link's data_class line; its reductions are argued. Argued in: research/milestone-burgers/H10_REDUCTION.md. |
| H11 | run | Whole line, no boundaries. | decided per run | not certified | the link's bc and bc_certificate lines. |

**TESTED:** none: the study in research/milestone/scalar-riemann-l1/RESULTS.md ran Godunov and Roe without an entropy fix only, and research/milestone/pyclaw-step/README.md ran PyClaw's Godunov step only.

**Gaps:**

- H4: the argued step to Lipschitz on [min u0, max u0] (from locally Lipschitz, the H4 row's check) goes through H5, which is not certified here (no CFL bound claimed), so that step has no support (research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3, H4 row).
- H6: the extension of the CFL condition from the data to every step would go through H5's maximum principle (the range a monotone conservative scheme keeps), and H5 is not certified, so the extension has no support; a run's cfl_bound line covers the run's data only.
- H10: the reductions (u0 not in L1(R); x0 inside a cell or at its centre) are argued in research/milestone-burgers/H10_REDUCTION.md.
- H1 as the solver uses it and H6-H11 are about a run: no spec decides them (run mode: the solver link).
