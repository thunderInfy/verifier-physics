"""One registry of claim kinds, shared by every layer.

Usage: python -m physverify.claimkinds [--write]

Each claim name has ONE meaning here, whatever layer uses it: `consistent_order_p` means
"order at least p" for schemes and for variational integrators alike. Each layer keeps its own
relation table (which checks decide a claim, with which polarity); only the names and their
reading live here, and every layer checks its names against `KINDS` at import (`require`).

Fields of an entry:
  gloss       one plain-English line
  quantifier  the quantifier structure in one line
  layers      where the name is used: schemes, variational, conserved, derivation, theory, reconstruction,
              all_n (physverify/all_n.py: a claim for every time step n, from a one-step kind of the schemes
              layer by induction; not a name `named_claims` of a scheme spec accepts)
  meaning     the Lean theorem that gives the claim its proven semantics, or None (gloss only)
  params      {label: {layer: key}}: for each parameter of the claim, where each layer reads it.
              schemes: a dotted path from the spec root (`claims.consistent_order`), with a final `?`
                when the key is optional (the check then uses a default);
              all_n: the one-step kind's own key under `claims` of the scheme spec (the layer also needs
                `all_n.step: fixed`, which is no parameter: without it the answer is REFUSED);
              variational, reconstruction: `claims[].p`, a key of the claim's own entry in the spec's
                `claims` list (a final `?` again marks an optional key);
              theory: `args.law`, `args.evidence`, an argument of the obligation, which the planning
                tool fills from the theory file (a law's name) or an evidence file (its id), not a
                spec key.
              `tests/test_claimkinds.py` checks each key against the code and every spec using it.
  excludes    optional, one line: the part of the kind's class its statement does not cover (amendment (a) of
              2026-12-02 in benchmark/READING_POLICY_PREREG.md, section 11). Present only on a kind whose statement
              excludes members of its class; the audit of every kind is docs/kind-exclusions.md. A spec of such a
              kind must state the range: benchmark/run_later.py refuses an entry with `spec_cfl` `none` or cfl
              relation `same` for it (`exclusion_errors`).

`--write` rewrites the table in docs/claim-kinds.md between the two marker comments;
without it the table is printed. `tests/test_claimkinds.py` fails if that file drifts.
"""

from __future__ import annotations

import sys
from pathlib import Path

LAYERS = ("schemes", "variational", "conserved", "derivation", "theory", "reconstruction", "all_n")

KINDS: dict[str, dict] = {
    # discrete schemes (physverify/schemes/claims.py, CLAIMS)
    "consistent": {
        "gloss": "the numerical flux is consistent with the PDE flux",
        "quantifier": "for all states u: F(u, ..., u) = f(u), as an identity",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "conservative": {
        "gloss": "the update is in flux form, so the total of u (of each component) is conserved on periodic grids",
        "quantifier": "for every periodic grid of any size and every state in the domain: sum_i (u_i^{n+1} - u_i^n) = 0",
        "layers": ["schemes"], "meaning": "conserves_of_telescoping", "params": {}},
    "positive_under_cfl": {
        "gloss": "the linear update is a non-negative combination of its stencil values, so non-negative data stay "
                 "non-negative",
        "quantifier": "for all nu = a*dt/dx in the claimed range: every stencil weight is >= 0",
        "layers": ["schemes"], "meaning": "NonnegComb.step_nonneg",
        "params": {"nu_range": {"schemes": "claims.positive_cfl"}}},
    "entropy_stable_tadmor": {
        "gloss": "entropy stable in Tadmor's semi-discrete sense for the declared entropy pair (by default "
                 "u^2/2, u^3/3 when the flux is Burgers' u^2/2)",
        "quantifier": "for all states uL, uR: Q = -[v](F - F*) >= 0, with v = eta'(u)",
        "layers": ["schemes"], "meaning": None,
        "params": {"eta": {"schemes": "claims.entropy_stability.eta?"},
                   "q": {"schemes": "claims.entropy_stability.q?"}}},
    "selects_entropy_solution_semidiscrete": {
        "gloss": "the method-of-lines scheme's limit is the entropy solution",
        "quantifier": "for all admissible data: the dx -> 0 limit of the semi-discrete solution is the entropy "
                      "solution",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "monotone_under_cfl": {
        "gloss": "the update H is non-decreasing in each stencil value under the claimed CFL bound",
        "quantifier": "for all states with lam*|f'(u)| <= c: H is non-decreasing in each argument",
        "layers": ["schemes"], "meaning": None,
        "params": {"c": {"schemes": "claims.monotone_cfl"}}},
    "selects_entropy_solution": {
        "gloss": "the limit of the fully discrete scheme is the entropy solution, not another weak solution",
        "quantifier": "for all admissible data: the dx -> 0 limit at fixed dt/dx is the entropy solution",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "consistent_order_p": {
        "gloss": "the discrete equations are consistent with the continuous ones to order at least p in the step "
                 "(dx at fixed dt/dx for a linear scheme, h for a variational integrator)",
        "quantifier": "for all smooth solutions: truncation error = O(dx^p) (schemes), (1/h)·DEL + EL = O(h^p) "
                      "(variational); at least p, so a higher order also verifies",
        "layers": ["schemes", "variational"], "meaning": None,
        "params": {"p": {"schemes": "claims.consistent_order", "variational": "claims[].p"}}},
    "exact_order_p": {
        "gloss": "the DEL is consistent with the continuous EL equations to order exactly p",
        "quantifier": "exactly p: at least p and not p + 1 (the h^p coefficient of (1/h)·DEL + EL is not "
                      "identically 0)",
        "layers": ["variational"], "meaning": None,
        "params": {"p": {"variational": "claims[].p"}}},
    "von_neumann_stable_under_cfl": {
        "gloss": "von Neumann (l2) stable on the claimed CFL range (linear constant-coefficient schemes)",
        "quantifier": "for all nu = a*dt/dx in the claimed range and all theta: |g(theta)| <= 1",
        "layers": ["schemes"], "meaning": None,
        "params": {"nu_range": {"schemes": "claims.von_neumann_cfl"}}},
    "stable_for_small_cfl": {
        "gloss": "von Neumann stable for every small enough CFL number (linear constant-coefficient schemes)",
        "quantifier": "there is nu0 > 0 such that for all nu in (0, nu0] and all theta: |g(theta)| <= 1",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "converges_order_p": {
        "gloss": "the scheme converges to smooth solutions at order at least p, for each claimed refinement study "
                 "(claims.order maps a study to its p)",
        "quantifier": "for each claimed study (combined, space, time): global error = O(step^p) on smooth data; at "
                      "least p, but an empirical study above p + TOL is reported SUSPICIOUS, a gap, never a "
                      "refutation",
        "layers": ["schemes"], "meaning": None,
        "params": {"p": {"schemes": "claims.order"}}},
    "correct_shock_speed": {
        "gloss": "shocks move at the Rankine-Hugoniot speed in the limit dx -> 0 at fixed dt/dx",
        "quantifier": "for Riemann data whose entropy solution is a shock: the limit's shock moves at "
                      "(f(uL) - f(uR))/(uL - uR)",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "limit_is_weak_solution": {
        "gloss": "every bounded a.e. limit of the scheme as dx -> 0 at fixed dt/dx is a weak solution "
                 "(conditional on convergence)",
        "quantifier": "for all data and every limit u (bounded, a.e., in L1_loc): u is a weak solution",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "tvd_under_cfl": {
        "gloss": "one step never increases the total variation, on the claimed CFL range",
        "quantifier": "for every periodic state and every nu = a*dt/dx in the claimed range: TV(u^{n+1}) <= TV(u^n)",
        "layers": ["schemes"], "meaning": None,
        "params": {"nu_range": {"schemes": "claims.tvd_cfl"}}},
    "local_max_principle_under_cfl": {
        "gloss": "each new value lies between the smallest and largest values of its stencil, on the claimed CFL range",
        "quantifier": "for every state, every nu = a*dt/dx in the claimed range and every i: "
                      "min(stencil) <= u_i^{n+1} <= max(stencil)",
        "layers": ["schemes"], "meaning": None,
        "params": {"nu_range": {"schemes": "claims.tvd_cfl"}}},
    "truncation_order_smooth_data": {
        "gloss": "pointwise local truncation order at least p at every grid point of every smooth solution, "
                 "extrema included",
        "quantifier": "for all smooth u and every grid point: local truncation error = O(dx^p) at fixed dt/dx",
        "layers": ["schemes"], "meaning": None,
        "params": {"p": {"schemes": "claims.smooth_truncation"}}},
    "converges_order_p_l1": {
        "gloss": "the global error in the discrete L1 norm is O(dx^p) at fixed dt/dx, on the spec's smooth test problem",
        "quantifier": "on the spec's test problem: sum_i |u_i - u(x_i)| dx = O(dx^p) as dx -> 0; at least p, but an "
                      "empirical study above p + TOL is reported SUSPICIOUS, a gap, never a refutation",
        "layers": ["schemes"], "meaning": None,
        "params": {"p": {"schemes": "claims.order_l1.combined"}}},
    "converges_order_p_linf": {
        "gloss": "the global error in the max norm is O(dx^p) at fixed dt/dx, on the spec's smooth test problem",
        "quantifier": "on the spec's test problem: max_i |u_i - u(x_i)| = O(dx^p) as dx -> 0; at least p, but an "
                      "empirical study above p + TOL is reported SUSPICIOUS, a gap, never a refutation",
        "layers": ["schemes"], "meaning": None,
        "params": {"p": {"schemes": "claims.order_linf.combined"}}},
    "hyperbolic": {
        "gloss": "the system is strictly hyperbolic on the stated domain",
        "quantifier": "for all q in the domain: df/dq has real, distinct eigenvalues",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "positive_depth_under_cfl": {
        "gloss": "the water depth h stays positive under the claimed CFL number (shallow water)",
        "quantifier": "for all positive data and every step at which the CFL condition holds on every stencil: "
                      "h_i^{n+1} > 0",
        "layers": ["schemes"], "meaning": None,
        "params": {"c": {"schemes": "claims.riemann.cfl"}}},
    "positive_density_pressure_under_cfl": {
        "gloss": "one forward-Euler step keeps density and pressure positive under the claimed CFL number (1D Euler, ideal "
                 "gas)",
        "quantifier": "for every periodic grid, all data with rho > 0 and p > 0, and every lam = dt/dx > 0 with "
                      "lam*(|u_j| + sqrt(gamma*p_j/rho_j)) <= c in every cell: rho_i^{n+1} > 0 and p_i^{n+1} > 0 after one "
                      "forward-Euler step",
        "layers": ["schemes"], "meaning": None,
        "params": {"c": {"schemes": "claims.positivity.cfl"}}},
    "em_energy_nonincreasing_under_cfl": {
        "gloss": "one time step does not increase the discrete electromagnetic energy under the claimed CFL number (1D "
                 "vacuum Maxwell)",
        "quantifier": "for every periodic grid, all data and every lam = dt/dx > 0 with v*lam <= c (v the speed of light): "
                      "H^{n+1} <= H^n after one time step, with H = sum_i (E_i^2 + v^2*B_i^2)/2",
        "layers": ["schemes"], "meaning": None,
        "params": {"c": {"schemes": "claims.em_energy.cfl"}}},
    "converges_to_riemann_solution": {
        "gloss": "the scheme converges in L1 to the exact (entropy) Riemann solution",
        "quantifier": "on the spec's Riemann data: ||u_dx - u_exact||_L1 -> 0 as dx -> 0 at fixed dt/dx",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "stated_identity": {
        "gloss": "a formula the source prints (numerical entropy flux, entropy pair, viscosity coefficient Q, "
                 "amplification factor g) satisfies the identity that defines it (scalar 1D laws)",
        "quantifier": "for all states (and lam, nu, theta) in the stated domain with every denominator non-zero: "
                      "LHS - RHS = 0, as a rational function (Laurent polynomial in z = e^{i theta} for g)",
        "layers": ["schemes"], "meaning": None,
        "params": {"form": {"schemes": "claims.stated_identity.form"},
                   "eta": {"schemes": "claims.stated_identity.eta?"},
                   "q": {"schemes": "claims.stated_identity.q?"},
                   "entropy_flux": {"schemes": "claims.stated_identity.entropy_flux?"},
                   "dissipation": {"schemes": "claims.stated_identity.dissipation?"},
                   "Q": {"schemes": "claims.stated_identity.Q?"},
                   "g": {"schemes": "claims.stated_identity.g?"},
                   "let": {"schemes": "claims.stated_identity.let?"},
                   "domain": {"schemes": "claims.stated_identity.domain?"}}},
    "ssp_preserves": {
        "gloss": "an explicit Runge-Kutta method with SSP coefficient C keeps a convex property (positivity, TVD, the "
                 "global maximum principle) that the spec's forward-Euler step keeps up to CFL cfl/C",
        "quantifier": "for every state and every nu = a*dt/dx in [0, cfl]: the new step u^{n+1} of the Runge-Kutta "
                      "method has the property; intermediate stages may leave the set. Per check: ssp (the class "
                      "theorem, needs C > 0 and forward Euler having the property on [0, cfl/C]) shows more, every "
                      "stage and the new step; ssp_linear (linear schemes: the step is R(nu D) u, R the stability "
                      "polynomial) decides the new step only; ssp_violation searches the new step only. The Lean "
                      "theorem named here is the sufficient class theorem behind ssp, not the claim itself",
        "layers": ["schemes"], "meaning": "ssp_preserves_meaning",
        "params": {"method": {"schemes": "claims.ssp.method"}, "property": {"schemes": "claims.ssp.property"},
                   "cfl": {"schemes": "claims.ssp.cfl"}}},
    "ssp_class_preserves": {
        "gloss": "every explicit s-stage Runge-Kutta method in Shu-Osher form whose coefficients satisfy the stated "
                 "linear conditions keeps every convex property forward Euler keeps, under dt <= c dt_FE",
        "quantifier": "for every alpha, beta satisfying the conditions, every convex set S, every F with forward Euler "
                      "keeping S on [0, dt_FE], every u^n in S and every dt in [0, c dt_FE]: every stage is in S",
        "layers": ["schemes"], "meaning": "ssp_class_preserves_meaning",
        "params": {"stages": {"schemes": "claims.ssp_class.stages"}, "c": {"schemes": "claims.ssp_class.c"},
                   "conditions": {"schemes": "claims.ssp_class.conditions?"},
                   "families": {"schemes": "claims.ssp_class.families?"}}},
    "tvd_monotone_class": {
        "gloss": "every three-point conservative scheme whose flux F has difference quotients (dF/da, dF/db) in "
                 "[a_lo, a_hi] x [b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, "
                 "is TVD",
        "quantifier": "for every (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions, every F with those bounds and "
                      "every periodic state: TV(u^{n+1}) <= TV(u^n)",
        "layers": ["schemes"], "meaning": "tvd_monotone_class_meaning",
        "params": {"conditions": {"schemes": "claims.tvd_monotone_class.conditions"}}},
    "local_max_principle_monotone_class": {
        "gloss": "every three-point conservative scheme whose flux F has difference quotients (dF/da, dF/db) in "
                 "[a_lo, a_hi] x [b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, "
                 "keeps the local maximum principle",
        "quantifier": "for every (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions, every F with those bounds, "
                      "every periodic state and every i: min(u_i-1, u_i, u_i+1) <= u_i^{n+1} <= max(u_i-1, u_i, u_i+1)",
        "layers": ["schemes"], "meaning": "local_max_principle_monotone_class_meaning",
        "params": {"conditions": {"schemes": "claims.local_max_principle_monotone_class.conditions"}}},
    "tvd_limiter_class": {
        "gloss": "every flux-limited (Sweby) scheme for linear advection whose limiter phi(r) meets the stated "
                 "piecewise bounds is TVD for 0 <= nu <= nu_max",
        "quantifier": "for every phi with lo(r) <= phi(r) <= hi(r) on each stated piece (and phi = 0 on r <= 0 if "
                      "stated), every nu in [0, nu_max] and every periodic state: TV(u^{n+1}) <= TV(u^n)",
        "layers": ["schemes"], "meaning": "tvd_limiter_class_meaning",
        "params": {"pieces": {"schemes": "claims.tvd_limiter_class.pieces"},
                   "nu_max": {"schemes": "claims.tvd_limiter_class.nu_max"},
                   "zero_left": {"schemes":"claims.tvd_limiter_class.zero_for_nonpositive_r?"}}},
    # Harten's lemma and its maximum-principle companion, from the coefficients of the incremental form
    # (physverify/schemes/incremental_form.py)
    "tvd_incremental_form": {
        "gloss": "every scheme v_j = u_j + C_{j+1/2} (u_j+1 - u_j) - D_{j-1/2} (u_j - u_j-1) whose coefficients are the "
                 "stated polynomials C, D (or the viscosity form Q, nu: C = (Q - nu)/2, D = (Q + nu)/2) at quantities "
                 "meeting the stated conditions at each interface is TVD (Harten's lemma: C, D >= 0, C + D <= 1)",
        "quantifier": "for every choice, at each interface, of a point of the conditions (global names shared) and every "
                      "periodic state: TV(u^{n+1}) <= TV(u^n). Sufficient direction only: 'TVD only if' is not this kind",
        "layers": ["schemes"], "meaning": "tvd_incremental_form_meaning",
        "params": {"C": {"schemes": "claims.tvd_incremental_form.C?"}, "D": {"schemes": "claims.tvd_incremental_form.D?"},
                   "Q": {"schemes": "claims.tvd_incremental_form.Q?"}, "nu": {"schemes": "claims.tvd_incremental_form.nu?"},
                   "conditions": {"schemes": "claims.tvd_incremental_form.conditions?"},
                   "global": {"schemes": "claims.tvd_incremental_form.global?"}}},
    "max_principle_incremental_form": {
        "gloss": "every scheme v_j = u_j + C_{j+1/2} (u_j+1 - u_j) - D_{j-1/2} (u_j - u_j-1) whose coefficients are the "
                 "stated polynomials C, D (or the viscosity form Q, nu) at quantities meeting the stated conditions at "
                 "each interface keeps the local maximum principle (C, D >= 0, C_{j+1/2} + D_{j-1/2} <= 1)",
        "quantifier": "for every choice, at each interface, of a point of the conditions (global names shared), every "
                      "periodic state and every j: min(u_j-1, u_j, u_j+1) <= u_j^{n+1} <= max(u_j-1, u_j, u_j+1). "
                      "Sufficient direction only",
        "layers": ["schemes"], "meaning": "max_principle_incremental_form_meaning",
        "params": {"C": {"schemes": "claims.max_principle_incremental_form.C?"},
                   "D": {"schemes": "claims.max_principle_incremental_form.D?"},
                   "Q": {"schemes": "claims.max_principle_incremental_form.Q?"},
                   "nu": {"schemes": "claims.max_principle_incremental_form.nu?"},
                   "conditions": {"schemes": "claims.max_principle_incremental_form.conditions?"},
                   "global": {"schemes": "claims.max_principle_incremental_form.global?"}}},
    # the all-n layer (physverify/all_n.py, docs/ALL_N_LAYER.md): "P holds for every time step n" from a one-step kind
    # of the schemes layer and induction. The verdict is the one-step kind's, mapped: VERIFIED -> VERIFIED (citing the
    # Lean lemma below), REFUTED -> REFUTED (the one-step witness at n = 1), anything else passed through. REFUSED,
    # when the spec does not make the step map the same at every step, is no verdict and counts as not decided
    "positive_under_cfl_all_n": {
        "gloss": "with one nu = a*dt/dx from the claimed range used at every step, non-negative data stay non-negative "
                 "at every time step (positive_under_cfl, then induction)",
        "quantifier": "for every nu in the claimed range, fixed for all steps, and every u^0 >= 0: u^n >= 0 for every "
                      "n >= 0. REFUSED (not decided) unless the spec fixes the step (all_n.step: fixed) and the "
                      "step map. The Lean lemma is the induction only; the one step is positive_under_cfl's",
        "layers": ["all_n"], "meaning": "iterate_mem",
        "params": {"nu_range": {"all_n": "claims.positive_cfl"}}},
    "local_max_principle_under_cfl_all_n": {
        "gloss": "with one nu = a*dt/dx from the claimed range used at every step, every value stays between the "
                 "smallest and largest initial value at every time step (local_max_principle_under_cfl, then induction)",
        "quantifier": "for every nu in the claimed range, fixed for all steps, every u^0, every n >= 0 and every i: "
                      "min_j u^0_j <= u^n_i <= max_j u^0_j. REFUTED only by a one-step witness that leaves "
                      "[min u^0, max u^0]. REFUSED (not decided) unless the spec fixes the step (all_n.step: fixed) "
                      "and the step map. The Lean lemma is the induction only; the one step is "
                      "local_max_principle_under_cfl's",
        "layers": ["all_n"], "meaning": "iterate_mem",
        "params": {"nu_range": {"all_n": "claims.tvd_cfl"}}},
    "tvd_under_cfl_all_n": {
        "gloss": "with one nu = a*dt/dx from the claimed range used at every step, the total variation never exceeds "
                 "that of the initial data (tvd_under_cfl, then induction)",
        "quantifier": "for every nu in the claimed range, fixed for all steps, and every periodic u^0: TV(u^n) <= "
                      "TV(u^0) for every n >= 0. REFUSED (not decided) unless the spec fixes the step "
                      "(all_n.step: fixed) and the step map. The Lean lemma is the induction only; the one step is "
                      "tvd_under_cfl's",
        "layers": ["all_n"], "meaning": "iterate_le",
        "params": {"nu_range": {"all_n": "claims.tvd_cfl"}}},
    "ssp_preserves_all_n": {
        "gloss": "with one nu = a*dt/dx in [0, cfl] used at every step, the Runge-Kutta method keeps the claimed "
                 "property (positivity, TVD, the global maximum principle) at every time step (ssp_preserves, then "
                 "induction)",
        "quantifier": "for every nu in [0, cfl], fixed for all steps, and every u^0: u^n >= 0 (positivity), TV(u^n) "
                      "<= TV(u^0) (tvd) or min_j u^0_j <= u^n_i <= max_j u^0_j (max_principle) for every n >= 0. "
                      "REFUSED (not decided) unless the spec fixes the step (all_n.step: fixed) and the step map. "
                      "Lean: the induction is iterate_mem (positivity, max_principle) or iterate_le (tvd), by the "
                      "property, so no single theorem is named here; the one step is ssp_preserves's",
        "layers": ["all_n"], "meaning": None,
        "params": {"method": {"all_n": "claims.ssp.method"}, "property": {"all_n": "claims.ssp.property"},
                   "cfl": {"all_n": "claims.ssp.cfl"}}},
    # existential forms of the class kinds (physverify/schemes/class_exists.py). The positive form is "some member
    # of the class has the property". "Some member of the class fails the property" is NOT one of these kinds: it
    # is the universal class kind above, NEGATED.
    "tvd_monotone_class_exists": {
        "gloss": "some three-point conservative scheme whose flux has difference quotients in [a_lo, a_hi] x "
                 "[b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, is TVD",
        "quantifier": "there exist (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions and an F with those bounds "
                      "such that for every periodic state: TV(u^{n+1}) <= TV(u^n). VERIFIED by one member the "
                      "check finds, never refuted; 'some member is not TVD' is tvd_monotone_class negated",
        "layers": ["schemes"], "meaning": None,
        "params": {"conditions": {"schemes": "claims.tvd_monotone_class_exists.conditions"}}},
    "local_max_principle_monotone_class_exists": {
        "gloss": "some three-point conservative scheme whose flux has difference quotients in [a_lo, a_hi] x "
                 "[b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, keeps the local "
                 "maximum principle",
        "quantifier": "there exist (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions and an F with those bounds "
                      "such that for every periodic state and every i: min(u_i-1, u_i, u_i+1) <= u_i^{n+1} <= "
                      "max(u_i-1, u_i, u_i+1). VERIFIED by one member the check finds, never "
                      "refuted; 'some member breaks it' is local_max_principle_monotone_class negated",
        "layers": ["schemes"], "meaning": None,
        "params": {"conditions": {"schemes": "claims.local_max_principle_monotone_class_exists.conditions"}}},
    "tvd_limiter_class_exists": {
        "gloss": "some flux-limited (Sweby) scheme for linear advection whose limiter phi(r) meets the stated "
                 "piecewise bounds is TVD for 0 <= nu <= nu_max",
        "quantifier": "there exists phi with lo(r) <= phi(r) <= hi(r) on each stated piece (and phi = 0 on r <= 0 if "
                      "stated) such that for every nu in [0, nu_max] and every periodic state: TV(u^{n+1}) <= "
                      "TV(u^n). VERIFIED by one limiter the check finds, never refuted; 'some limiter "
                      "of the class is not TVD' is tvd_limiter_class negated",
        "layers": ["schemes"], "meaning": None,
        "params": {"pieces": {"schemes": "claims.tvd_limiter_class_exists.pieces"},
                   "nu_max": {"schemes": "claims.tvd_limiter_class_exists.nu_max"},
                   "zero_left": {"schemes": "claims.tvd_limiter_class_exists.zero_for_nonpositive_r?"}}},
    "ssp_class_preserves_exists": {
        "gloss": "some explicit s-stage Runge-Kutta method in Shu-Osher form whose coefficients satisfy the stated "
                 "linear conditions keeps every convex property forward Euler keeps, under dt <= c dt_FE",
        "quantifier": "there exist alpha, beta satisfying the conditions such that for every convex set S, every F with "
                      "forward Euler keeping S on [0, dt_FE], every u^n in S and every dt in [0, c dt_FE]: every stage "
                      "is in S. VERIFIED by one method the check finds, never refuted; 'some method "
                      "of the class does not keep it' is ssp_class_preserves negated",
        "layers": ["schemes"], "meaning": None,
        "params": {"stages": {"schemes": "claims.ssp_class_preserves_exists.stages"},
                   "c": {"schemes": "claims.ssp_class_preserves_exists.c"},
                   "conditions": {"schemes": "claims.ssp_class_preserves_exists.conditions?"},
                   "families": {"schemes": "claims.ssp_class_preserves_exists.families?"}}},
    # Godunov's order barrier (physverify/schemes/class_theorems.py). THE VERDICT DIRECTION: the positive form is
    # "at most first order". "Monotone linear schemes are (can be) second order" is this kind NEGATED, REFUTED with
    # the reason; it is not another kind.
    "godunov_order_barrier": {
        "gloss": "every linear scheme v_i = sum_j c_j u_{i+j} that is monotone (c_j >= 0) and consistent with "
                 "u_t + a u_x = 0 (sum_j c_j = 1, sum_j j c_j = -nu) is at most first order, for every nu that is not "
                 "an integer (at an integer nu the exact shift is a member: excluded)",
        "quantifier": "for every non-integer nu in the stated range (every nu if none) and all c_j on the stated "
                      "stencil (any finite stencil if none) with c_j >= 0, sum_j c_j = 1, sum_j j c_j = -nu: "
                      "sum_j j^2 c_j != nu^2. 'Such schemes are second order' is this kind negated",
        "layers": ["schemes"], "meaning": "godunov_order_barrier_meaning",
        "params": {"stencil": {"schemes": "claims.godunov_order_barrier.stencil?"},
                   "nu_range": {"schemes": "claims.godunov_order_barrier.nu_range?"}},
        "excludes": "every integer nu (the exact shift v_i = u_{i-nu} is a monotone consistent linear scheme there, "
                    "exact, so not at most first order)"},
    "conservation_class": {
        "gloss": "every scheme in conservation form v_i = u_i - lam (F_{i+1/2} - F_{i-1/2}), one flux value per "
                 "interface computed by any formula from the stated stencil, conserves sum_i u_i on periodic grids",
        "quantifier": "for every flux F_{i+1/2} = Phi(u_{i+jmin}, ..., u_{i+jmax}) on the stated stencil (any stencil "
                      "if none), every lam, every periodic grid and every state: sum_i u_i^{n+1} = sum_i u_i^n",
        "layers": ["schemes"], "meaning": "conservation_class_meaning",
        "params": {"stencil": {"schemes": "claims.conservation_class.stencil?"}}},
    "ssp_coefficient": {
        "gloss": "the SSP coefficient C of an explicit Runge-Kutta method (its radius of absolute monotonicity) "
                 "stands in the stated relation (=, <=, >=, <, >) to a value or to another method's C",
        "quantifier": "one statement about two numbers: C(method) R value, or C(method) R C(other)",
        "layers": ["schemes"], "meaning": None,
        "params": {"method": {"schemes": "claims.ssp_coefficient.method"},
                   "relation": {"schemes": "claims.ssp_coefficient.relation?"},
                   "value": {"schemes": "claims.ssp_coefficient.value?"},
                   "other": {"schemes": "claims.ssp_coefficient.other?"}}},
    # variational integrators and explicit update maps (physverify/variational.py)
    # TODO: `consistent_order_p`, `exact_order_p` and the scheme orders stay gloss only; a Lean
    # meaning needs Taylor expansion with remainder over smooth solutions.
    "del_equations": {
        "gloss": "the claimed update is the discrete Euler–Lagrange equations of L_d",
        "quantifier": "for every triple (q_k, q_k+1, q_k+2) in D: DEL(L_d) = 0 iff the claimed update holds",
        "layers": ["variational"], "meaning": "del_verified_meaning", "params": {}},
    "discrete_momentum_conserved": {
        "gloss": "J(q0, q1) is constant, exactly, along every solution of the DEL equations that stays in D "
                 "(a Noether momentum or any other such J)",
        "quantifier": "for every N and every discrete trajectory q_0..q_N+1 in D solving the DEL: "
                      "J(q_N, q_N+1) = J(q_0, q_1)",
        "layers": ["variational"], "meaning": "dmomentum_meaning", "params": {}},
    "update_conserves": {
        "gloss": "the explicit update map z' = Phi(z) conserves J exactly (for a straight-line kernel, Phi is "
                 "exec prog, run by Lean: kernel_conserves_meaning)",
        "quantifier": "for all z in D: J(Phi(z)) = J(z); so along every orbit in D, J(z_N) = J(z_0)",
        "layers": ["variational"], "meaning": "update_conserves_meaning", "params": {}},
    "update_conserves_order_p": {
        "gloss": "the explicit update map (or kernel) conserves J to order at least p, per step: the drift of one "
                 "step is O(h^{p+1}); nothing is claimed about orbits over a time T",
        "quantifier": "for all z in D: J(Phi(z)) - J(z) = h^{p+1} R(z, h) with R a polynomial, so |J(Phi(z)) - J(z)| "
                      "<= M h^{p+1} wherever |R| <= M (on every compact set some M works)",
        "layers": ["variational"], "meaning": "update_order_meaning",
        "params": {"p": {"variational": "claims[].p"}}},
    # reconstructions (physverify/reconstruction.py)
    "reconstruction_order_p": {
        "gloss": "a WENO-type reconstruction (or its conservative difference) is accurate to order at least p, in "
                 "the stated regime (f' != 0, or a critical point of order n_cp) and for the stated eps = c dx^m",
        "quantifier": "for every smooth f in the regime: reconstruction - exact value = O(dx^p) (form point), or the "
                      "difference of the errors at x_{i+1/2} and x_{i-1/2}, over dx, = O(dx^p) (form "
                      "flux_difference); at least p",
        "layers": ["reconstruction"], "meaning": None,
        "params": {"p": {"reconstruction": "claims[].p"}, "form": {"reconstruction": "claims[].form?"},
                   "regime": {"reconstruction": "claims[].regime"}, "n_cp": {"reconstruction": "claims[].n_cp?"},
                   "eps": {"reconstruction": "claims[].eps?"}}},
    "cell_average_max_principle": {
        "gloss": "one cell-average step fed by polynomials of degree <= k keeps the new average in [m, M] whenever the "
                 "stated point values (or other linear functionals) of the polynomials lie in [m, M]",
        "quantifier": "for every lam = dt/dx in the claimed range, all polynomials of degree <= k per cell and all "
                      "m <= M: every hypothesis in [m, M] => the updated average in [m, M]",
        "layers": ["reconstruction"], "meaning": "cell_average_max_principle_meaning",
        "params": {"lam": {"reconstruction": "claims[].lam"}}},
    "eno_sign_property": {
        "gloss": "the jump of an ENO interpolation of point values at x_{i+1/2} has the sign of w_{i+1} - w_i "
                 "(weak form: zero allowed, and zero where the difference is zero)",
        "quantifier": "for all real data w: (w^-_{i+1} - w^+_i)(w_{i+1} - w_i) >= 0, and w^-_{i+1} = w^+_i where "
                      "w_{i+1} = w_i",
        "layers": ["reconstruction"], "meaning": "eno_sign_meaning", "params": {}},
    "eno_jump_ratio_at_most": {
        "gloss": "the jump of an ENO interpolation of point values is at most c times the jump of the data",
        "quantifier": "for all real data w with w_{i+1} != w_i: (w^-_{i+1} - w^+_i) / (w_{i+1} - w_i) <= c",
        "layers": ["reconstruction"], "meaning": None,
        "params": {"c": {"reconstruction": "claims[].c"}}},
    "limiter_keeps_average": {
        "gloss": "the scaling limiter p~ = c + theta (p - c) keeps the cell average of a polynomial of degree <= k",
        "quantifier": "for all polynomials p of degree <= k on the cell and all m <= M (c in [m, M] if assumed): "
                      "avg(p~) = avg(p)",
        "layers": ["reconstruction"], "meaning": None,
        "params": {"average_in_bounds": {"reconstruction": "claims[].average_in_bounds?"}}},
    "limiter_bounds": {
        "gloss": "the scaling limiter puts p~ in [m, M] at the stated points (or on the whole cell)",
        "quantifier": "for all polynomials p of degree <= k and all m <= M (ubar in [m, M] if assumed): "
                      "m <= p~(y) <= M for every y in `on`",
        "layers": ["reconstruction"], "meaning": None,
        "params": {"on": {"reconstruction": "claims[].on"},
                   "average_in_bounds": {"reconstruction": "claims[].average_in_bounds?"}}},
    "limiter_accuracy": {
        "gloss": "the scaling limiter changes p by at most a constant times its overshoot of [m, M], so a (k+1)-th "
                 "order accurate p stays (k+1)-th order accurate",
        "quantifier": "there is C such that for all polynomials p of degree <= k and all m <= M (ubar in [m, M] if "
                      "assumed): max_cell |p~ - p| <= C max_cell dist(p(y), [m, M])",
        "layers": ["reconstruction"], "meaning": None,
        "params": {"average_in_bounds": {"reconstruction": "claims[].average_in_bounds?"}}},
    # continuous conserved quantities (physverify/conserved.py)
    "conserved": {
        "gloss": "Q is constant along every solution of the Euler–Lagrange equations of L that stays in D",
        "quantifier": "for every trajectory twice differentiable on an open interval, with jet in D and solving "
                      "the EL equations there: Q is constant on that interval",
        "layers": ["conserved"], "meaning": "conserved_meaning", "params": {}},
    # equations of motion (physverify/derivation.py)
    "el_equations": {
        "gloss": "the claimed equations of motion are the Euler–Lagrange equations of L on D",
        "quantifier": "for every trajectory twice differentiable at t with jet in D: the EL equations of L hold at t "
                      "iff the claimed equations hold at t",
        "layers": ["derivation"], "meaning": "verified_meaning_at", "params": {}},
    # theory refutation obligations (physverify/obligations.py); each one, if proven, refutes the theory
    "dim_mismatch": {
        "gloss": "a law of the theory is not dimensionally homogeneous",
        "quantifier": "the two sides of the law have different dimensions under the theory's symbol dimensions",
        "layers": ["theory"], "meaning": "Law.dimMismatch_refutes",
        "params": {"law": {"theory": "args.law"}}},
    "law_vs_evidence": {
        "gloss": "a law of the theory fails everywhere in the box of a piece of evidence",
        "quantifier": "for all values inside the evidence's hard bounds: the law does not hold",
        "layers": ["theory"], "meaning": None,
        "params": {"law": {"theory": "args.law"}, "evidence": {"theory": "args.evidence"}}},
    "orbit_excluded": {
        "gloss": "the central force law admits no orbit with a perihelion and an aphelion in the observed boxes",
        "quantifier": "for every angular momentum and every radial trajectory: no local min of r in the "
                      "perihelion box together with a local max in the aphelion box",
        "layers": ["theory"], "meaning": "OrbitExcluded.meaning",
        "params": {"evidence": {"theory": "args.evidence"}}},
    "trajectory_vs_evidence": {
        "gloss": "no trajectory of the theory's dynamics from the evidence's initial box is inside the observed box "
                 "at the observation time",
        "quantifier": "for all initial states and parameters in the evidence box: the state at t_obs is outside "
                      "the observed box (validated interval arithmetic, not Lean)",
        "layers": ["theory"], "meaning": None,
        "params": {"evidence": {"theory": "args.evidence"}}},
}


def require(layer: str, names) -> None:
    """Every layer calls this at import with the claim names it uses: each must be in `KINDS`
    and list `layer`, so a new name, or one used in a layer it was not written for, fails."""
    bad = [n for n in names if n not in KINDS or layer not in KINDS[n]["layers"]]
    if bad:
        raise ValueError(f"claim names {bad} of layer {layer!r} are not registered for it in physverify/claimkinds.py")


def excludes(name: str) -> str | None:
    """The kind's recorded exclusion (`excludes`), or None for a kind whose statement covers its whole class."""
    return KINDS[name].get("excludes")


BEGIN, END = "<!-- claim-kinds:begin -->", "<!-- claim-kinds:end -->"
DOCS = Path(__file__).resolve().parent.parent / "docs" / "claim-kinds.md"


def _cell(s: str) -> str:
    return s.replace("|", "\\|")


def table() -> str:
    """The block of docs/claim-kinds.md between the markers, markers excluded."""
    rows = ["Kinds with a Lean meaning theorem have a proven semantics; the rest have a gloss only: a sentence we "
            "wrote in the registry (by an automated session); nothing checks it against the code and no specialist "
            "reviewed it. The meaning theorem is proved once, for the kind: whether a given "
            "run replays its certificate in Lean is shown by the label of that run's verdict.", "",
            "Params gives where each layer reads a parameter (see `params` in the module docstring; `?` marks an "
            "optional key).", "",
            "| Name | Gloss | Quantifier | Layers | Params | Lean meaning |", "|---|---|---|---|---|---|"]
    for name, k in KINDS.items():
        params = "; ".join(f"{label}: " + ", ".join(f"`{key}`" + (f" ({layer})" if len(k["layers"]) > 1 else "")
                                                     for layer, key in keys.items())
                           for label, keys in k["params"].items())
        meaning = f"`{k['meaning']}`" if k["meaning"] else "gloss only"
        rows.append(f"| `{name}` | {_cell(k['gloss'])} | {_cell(k['quantifier'])} | "
                    f"{', '.join(k['layers'])} | {_cell(params) or 'none'} | {meaning} |")
    return "\n".join(rows)


def readme_block(text: str) -> str:
    """The current block between the markers in `text`."""
    return text.split(BEGIN, 1)[1].split(END, 1)[0].strip("\n")


def main(argv: list[str]) -> int:
    if "--write" in argv:
        text = DOCS.read_text()
        head, rest = text.split(BEGIN, 1)
        DOCS.write_text(f"{head}{BEGIN}\n{table()}\n{END}{rest.split(END, 1)[1]}")
        return 0
    print(table())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
