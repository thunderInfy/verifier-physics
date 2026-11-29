# Gaps and slips, reader b1 (round 2)

One line per item where the policy did not decide the case, or where two rules pulled apart. In each case the reading
in `readings_b1.json` is the one named first; the alternative is what I did not write. Every item below got a second
look after the single pass (from the item text already read, without printing the items again); no reading was
changed in the second look. One reading was changed during the pass itself: `tadmor_2003_acta:21` (noted there).

## Gaps

### Construction wording (rules 1.1, 1.7, T5)
- `jiang_shu_1995_weno:02`: "We propose a new way of measuring the smoothness ..., which results in a 5th order WENO
  scheme". The verb of 1.7 is there, but what is proposed is a measurement and the scheme comes with "results in"
  (which 1.7 calls generic). Read as a construction sentence (existential, T5); 1.7's two halves conflict. The second
  pair ("instead of the 4th order with the original smoothness measurement") is not covered by step 4 (same family,
  not conjoined): written as a second claim, class with T3.
- `jiang_shu_1995_weno:02`: "for the case r = 3" is one value, not a list or a range. Read as `params: listed` with
  `parameter_range` (1.8 speaks of "a list of values").
- `zhang_shu_2010_maxprinciple:11`, `zhang_shu_2010_euler_positivity:07`: "we have established / improved a general
  framework to construct ...". The finite verb is not in the closed list of 1.7, "construct" is an infinitive. Read as
  construction sentences (existential, T5).
- `zhang_shu_2011_survey:03`: "The same idea can be used to construct high order schemes": existential by "can be
  constructed" of 1.1, no T5 (the subject is "the same idea", not the authors). 1.1 and 1.7 do not say whether "can
  be constructed" is also a construction sentence.
- `chandrashekar_2013_kep_es:01`: "Centered numerical fluxes can be constructed": here the passive of "construct"
  is literal, so T5 and class_params from the sentence alone. Same doubt as the previous line, decided the other way
  because the wording differs.
- `hu_adams_shu_2013_pp_flux_limiter:01`, `:05`: "a simple method to enforce the positivity-preserving property for
  general high-order conservative schemes is proposed": construction verb, but the universal word "general" is on
  the schemes. Read as universal over `conservative_scheme` (order "high"), no T5. The limiter is not named in the
  sentence, so the family is not `limiter_modified_scheme`.
- `heoc_1986_eno3:01`: "uniformly high order accurate" and "to arbitrary order of accuracy" in one construction
  sentence: one order claim (`arbitrary`, region `everywhere`) rather than two.
- `chen_shu_2017_esdg:03`: "we develop a unified framework for designing high order DG methods which will satisfy
  entropy inequalities": read as a construction sentence.
- `chandrashekar_2013_kep_es:04` against `:10`: "entropy conservative flux that also preserves kinetic energy". In
  `:04` (construction, "has been proposed") both are claims, as in the printed example
  `zhang_shu_2010_maxprinciple:01`; in `:10` ("We have derived", not a verb of 1.7) the attribute before the noun is
  a premise by 1.2 and there is one claim. The two rules give different forms for near-identical sentences.

### Scope (rules 2.1, 2.5, 2.7)
- `chen_shu_2017_esdg:08`, `:11`: "Godunov flux is ...", "Bound-preserving limiter does not ...": 2.7 (a) makes a
  bare singular with no article a free element, so `class`; the same paragraph would give `instance` for a subject
  with a name of 4.2 (`godunov`). 2.7 (a) was applied because it is tested first.
- `zhang_shu_2010_maxprinciple:09`: the scheme field names "Formal one dimensional schemes" H^x and H^y (two fixed
  formulas, one printed). Plural in the scheme field: `class` by 2.7 (a). Also whether "H = ω̄ − ...[h − h]" is an
  update of 2.10: read as not (`time: unspecified`).
- `fjordholm_mishra_tadmor_2012_tecno:08`, `tadmor_2003_acta:15`, `zhang_shu_2010_euler_positivity:08`,
  `jiang_shu_1995_weno:02` (second claim): partly printed formulas or equation numbers only; T3 recorded. It is not
  clear how much of a formula counts as "prints the formula".
- `fjordholm_mishra_tadmor_2012_tecno:10` against `:11`: both are "the TeCNO scheme"; `:10` is `class` because its
  scheme field prints the letters p, k, `:11` is `instance tecno` because its scheme field prints none.
- `tadmor_2003_acta:17`: a printed formula with path vectors r^j, ℓ^j that have no formula: `class` by 2.7 (c);
  alternative `instance other:Lax–Wendroff-type`.
- `tadmor_2003_acta:24`: `instance unnamed` (flux and viscosity matrix printed, nothing free).
- `chandrashekar_2013_kep_es:10`: the formulas are reached through two pointers (item 04, which says "see item
  03"). 7.2 does not say whether a pointer inside a pointed-to field is followed. Followed; `instance unnamed`.
- `gottlieb_shu_tadmor_2001_ssp:14`, `:15`: "the optimal three-step, second-order method": `class` (the scheme field
  gives a family with free β_i and names the optimum); alternative `instance other:`.

### Family (rules 2.3, 2.8, 2.9)
- `zhang_shu_2011_survey:09`-`:12`, `zhang_shu_2010_euler_positivity:04`: "a finite volume scheme or the scheme
  satisfied by the cell averages of a DG method". 2.9 (ii) gives `dg` + `cell_average_scheme` for "DG or finite
  volume schemes"; the definition of family 11 names "the cell-average equation of DG". One claim,
  `cell_average_scheme`. Rules 2.9 (ii) and 4.1 (family 11) conflict.
- `zhang_shu_2010_maxprinciple:05`, `zhang_shu_2011_survey:04`, `:13`-`:15`: "Finite volume or DG cell-average
  scheme" in the scheme field only: `cell_average_scheme`, one claim.
- `zhang_shu_2011_survey:01`, `zhang_shu_2010_euler_positivity:07`: "finite volume and discontinuous Galerkin
  schemes" in a construction sentence: 2.9 (ii) families (`cell_average_scheme`, `dg`), although 2.8 would give
  `conservative_scheme` for the words "finite volume".
- `osher_tadmor_1985_convergence:01`: the scheme has both a conservation form and an incremental form; the first
  family in the list that fits is `incremental_form_scheme`.
- `harten_1982_highres:08`, `:10` against `:11`: the same scheme (4.8)/(3.8) is `viscosity_form_scheme` where the
  sentence prints Q and `general_scheme` where the item prints no mark at all.
- `harten_1982_highres:12`: upstream scheme printed in incremental form with Q(x) = |x|: `incremental_form_scheme`,
  `instance upwind`.
- `mfa_oslo_notes:09`: `general_scheme` (no mark of `conservative_scheme` printed in this item) while the
  neighbouring items about the same scheme are `conservative_scheme`.
- `chen_shu_2017_esdg:05`: "the scheme (3.21)" with no mark of DG and no formula in this item:
  `conservative_scheme` by the words "numerical flux"; the neighbouring items are `dg`.
- `gottlieb_shu_tadmor_2001_ssp:16`: "implicit backward Euler method" printed in incremental form with free C, D:
  `incremental_form_scheme` (families 4 and 15 both fit; 4 is earlier in the list, but the subject is a full scheme).
- `gottlieb_shu_tadmor_2001_ssp:01`, `:19`: the scheme field lists Runge–Kutta and multistep forms; the sentence
  says "time discretization methods": one claim, `time_integrator`. `:19` names explicit and implicit methods:
  `time` left `unspecified`, one claim.
- `chandrashekar_2013_kep_es:06`: "scalar artificial dissipation terms": no family for a dissipation term;
  `numerical_flux`.
- `chandrashekar_2013_kep_es:08`: family of "These schemes" (the scheme field names fluxes): `conservative_scheme`.
- `cockburn_shu_2001_rkdg_review:03`: `cell_average_scheme` (the incremental form is a premise of the sentence).
- `cockburn_shu_2001_rkdg_review:04`, `:05`: base of the limited scheme: `cell_average_scheme` (no DG mark in
  these items); `time: unspecified` because "Euler step" is not literally "forward Euler".

### Problem, dimension, time (rules 2.10, 2.11)
- `kurganov_tadmor_2000_central:07`: the printed example in the policy has `dimension: 1`; rule 2.11 says that value
  came from the hypotheses field and is not a model. Written `"unspecified"` by the rule. Example and rule conflict.
- `zhang_shu_2010_maxprinciple:03`: "two-dimensional incompressible Euler equations in the vorticity stream-function
  formulation": `other:incompressible Euler equations`, not `euler`; "any passive convection equation with an
  incompressible velocity field": `other:passive convection equation` plus `flux_condition`.
- `zhang_shu_2010_maxprinciple:10`: `other:vorticity equation` (named in the scheme field, no PDE printed).
- `zhang_shu_2011_survey:12`: "(4.1)" resolved by the printed PDE: `other:ω_t + (uω)_x + (vω)_y = 0`.
- `harten_1982_highres:10`: "A(u) = A = constant" recorded as `problem: linear_system`, no hypothesis tag (3.1
  would also allow `flux_condition`).
- `fjordholm_mishra_tadmor_2012_tecno:16`, `chen_shu_2017_esdg:01`: "symmetrizable" / "symmetric" systems:
  `flux_condition` in addition to the `problem` value.
- Several items of one source get different `time` values only because their scheme fields print different amounts
  (`tadmor_1987_viscosity:04`-`:06`, `fjordholm_mishra_tadmor_2012_tecno:09`, `mfa_oslo_notes:17`, `:18`,
  `barsukow_uzh_notes:04`, `:05`): `unspecified` where no update and no d/dt is printed in the item.

### Property (4.3, rules 5.6, 5.7)
- `jiang_shu_1995_weno:04`: "u = v + O(Δx^r)" with no word of the rate row: `stated_formula` / `asymptotic`.
- `harten_1982_highres:06`: "(3.6)" resolved as "Second-order condition (3.6): ... = O(Δ^2)": `stated_formula`.
- `mfa_oslo_notes:05`, `:13`: an L-infinity norm inequality: `maximum_principle` / `global` (5.7), although the
  sentence of `:05` says "stability estimates" (two rows fit, the earlier wins).
- `mfa_oslo_notes:11`: an L1 bound with no property word: `stated_formula`.
- `mfa_oslo_notes:18`, `fjordholm_mishra_tadmor_2012_tecno:10`: "U^{∆x} → U", "uΔx ⇀ u": an arrow, no word
  "converges"; read as `convergence` (5.7 would also allow `stated_formula`).
- `cockburn_shu_2001_rkdg_review:04`: "|w̄_h|_TV ≤ |ū_h|_TV" with no word: `tvd`, by analogy with the wording
  "TV <= TV + C" that 4.3 lists for `tvb`.
- `guermond_popov_2016_invariant_domains:06`: displayed entropy inequality with no selecting word:
  `stated_formula`.
- `shu1997_icase_notes:02`-`:05`, `gottlieb_shu_1998_tvdrk:02`, `:03`, `gottlieb_shu_tadmor_2001_ssp:02`-`:04`,
  `:06`: "is TVD / SSP under the CFL coefficient c = ...": one `ssp` claim with `cfl_bound` (earlier row); no
  separate `ssp_coefficient` claim. 4.3 and 1.10 do not say whether the printed c is a second claim.
- `ketcheson_2019_relaxation_rk:14`: "retain the same SSP coefficient": `ssp_coefficient` / `value`, although no
  number is printed.
- `ketcheson_2019_relaxation_rk:01`, `:04`: "conservation" / "conservative" for a norm, not the total of u: row
  `conservation` by wording (`conserves_functional` by meaning).
- `ketcheson_2019_relaxation_rk:04`: "monotonicity preserving" in the ODE sense: row `monotonicity_preserving` by
  wording.
- `ketcheson_2019_relaxation_rk:10`: `other:absolutely monotonic`; the premise on the base method has no
  `premise:` tag available, written as `other:absolutely monotonic at z = −r`.
- `fjordholm_mishra_tadmor_2012_tecno:14`: "bounded in Lp for some p": `other:bounded in Lp` (no selecting word of
  `stability` is predicated), with `params: existential` from the wording "for some p" of 1.5 although p is a norm
  exponent.
- `heoc_1986_eno3:02`, `fjordholm_mishra_tadmor_2012_tecno:13`, `chandrashekar_2013_kep_es:08`: predicates kept as
  `other:` ("avoids a Gibbs phenomenon", "essentially nonoscillatory", "free of entropy violating solutions")
  rather than dropped by N1.
- `chandrashekar_2013_kep_es:06`, `:07`, `:14`: "kinetic energy stable" / "dissipation of kinetic energy":
  `stability` / `energy`; "satisfy approximate/exact entropy condition": `entropy_stability`.
- `tadmor_1987_viscosity:01`, `kurganov_tadmor_2000_central:05`: "can be interpreted as piecewise linear finite
  element methods", "admit a particularly simple semi-discrete formulation": `representable_as`.
- `tadmor_2003_acta:01`: "their numerical fluxes admit an explicit, closed-form expression": dropped (no form is
  stated), so the item is `not-checkable`; alternative `representable_as`.
- `kurganov_tadmor_2000_central:01`, `:04`: size of the numerical viscosity "of order O(...)": `stated_formula` /
  `asymptotic`; in `:04` "much smaller" names no second scheme and is not kept as `coefficient_condition` (7.4).
- `henrick_aslam_powers_2005_mapped:02`: "Necessary and sufficient conditions on the weights for fifth-order
  convergence are derived": written as an equivalence with `coefficient_condition`; alternative `not-checkable`.
- `henrick_aslam_powers_2005_mapped:06`: "the previously published constraints ... are incomplete": `not-checkable`;
  alternative a negative order claim.
- `henrick_aslam_powers_2005_mapped:11`: not said to be a numerical observation in the sentence, so not N2; two
  instance claims from "in both cases".

### Hypotheses and quantifiers (rules 1.5, 1.8, 1.9, 3)
- `zhang_shu_2010_maxprinciple:07`: "If (2.1) is (k + 1)-th order accurate for smooth solutions": the smoothness is
  inside the premise, so no `smooth_solution` tag and `unstated:smoothness` is flagged on the order claim (by analogy
  with 3.4; 3.1 would tag it).
- `jiang_shu_1995_weno:04`, `:05`: "using a smooth flux splitting", "With the new smooth measurement":
  `coefficient_condition` (could be read as part of the subject).
- `osher_tadmor_1985_convergence:02`: "by enforcing a single discrete entropy inequality":
  `premise:entropy_stability`; "TVD-SOR": `premise:tvd`.
- `osher_tadmor_1985_convergence:09`: "in any separating interval": `data_condition` (3.5 says "any" phrases lift a
  restriction; here the interval is itself a restriction).
- `harten_1982_highres:11`: "the restriction (4.13)": neither field of the item says what (4.13) is, so
  `other:the restriction (4.13)` by 3.6 and `cfl: unstated`; rule 1.9 quotes this sentence without a tag.
- `guermond_popov_2016_invariant_domains:06`: "(4.4) and (4.5) hold": `other:` by 3.6, same reason.
- `barsukow_uzh_notes:05`: "Assume the conditions of the Lax-Wendroff theorem 8.4": `other:`; it imports conditions
  like `context_hypotheses` but is not one of its markers.
- `shu1997_icase_notes:03`, `:05`, `gottlieb_shu_1998_tvdrk:03`, `gottlieb_shu_tadmor_2001_ssp:03`, `:04`:
  "L is replaced by L̃ for negative β": `other:<as printed>`; the exact string is my choice of where the phrase
  starts.
- `ketcheson_2019_relaxation_rk:05`, `:07`: the two claims differ only by "interpreted as an approximation to ...":
  `other:<as printed>`.
- `tadmor_2003_acta:21`, `chen_shu_2017_esdg:01`: "for the quadratic entropy pair", "for the square entropy":
  `other:<as printed>`. (`tadmor_2003_acta:21` was first written with no tag; the tag was added
  during the pass, when `chen_shu_2017_esdg:01` was read, so that the two agree.)
- `gottlieb_shu_1998_tvdrk:06`, `gottlieb_shu_tadmor_2001_ssp:10`: "with a nonzero CFL coefficient c":
  `premise:ssp_coefficient`.
- `ketcheson_2019_relaxation_rk:04`: "as long as ∆t is chosen so that γ_n ≥ 0": `cfl_bound` (a printed condition on
  the step, not a bound on ∆t itself).
- `tadmor_2003_acta:22`: "provided Q**(v, v, v) = B(v)" stands after the last predicate: on both claims by 1.9,
  although the source attaches it to the order.
- `barsukow_uzh_notes:01`: "with the stability condition Δt ≤ Δx/|c|" after both attributes: `cfl_bound` on both
  claims by 1.9; "conditionally" with a printed bound takes the first row of 1.3, so no T2.
- `tadmor_2003_acta:11`, `cockburn_shu_2001_rkdg_review:05`, `:06`, `fjordholm_mishra_tadmor_2012_tecno:07`:
  letters ε_k, M, k printed in the sentence: `params: universal` (1.8), although the sentence does not itself say
  they are scheme parameters. `fjordholm_mishra_tadmor_2012_tecno:05`: k, p only as superscripts: `none`.
- `guermond_popov_2016_invariant_domains:05`: parts (i) and (ii) have the same form; written as two identical
  claims. "λ_max(A) < ∞": `flux_condition`.
- `guermond_popov_2016_invariant_domains:01`: "containing the initial data": `data_condition`.

### Sub-checks and segmentation (rules 2.6, 2.9, step 4)
- `zhang_shu_2010_maxprinciple:13`, `zhang_shu_2010_euler_positivity:09`: "(e.g. ENO and WENO)": no `param` value
  fits a reconstruction; `other:reconstruction`.
- `zhang_shu_2011_survey:03`: "such as density and pressure for compressible Euler equations, water height for
  shallow water equations, ...": one claim with a `system` sub-check (2.6) rather than three claims by 2.9 (iii).
- `jiang_shu_1995_weno:05`: "at least for r = 2, 3": sub-check `order` (r is the order of the base ENO scheme).
- `ketcheson_2019_relaxation_rk:13`: "Like Runge–Kutta methods, relaxation Runge–Kutta methods ...": two claims.
- `chen_shu_2017_esdg:12`: "the TVD/TVB limiter": one class claim (2.7 d), not two.

### Reason codes (rule 7)
- `borges_costa_don_2006_wenoz:04`, `ketcheson_2019_relaxation_rk:02`: one pair is an unresolved reference, the
  other is dropped by N2/N3/N5; by 7.1 the item is not `unresolved-reference`, and with no pair left it is
  `not-checkable`.
- `henrick_aslam_powers_2005_mapped:07`: "similarly afflicted": `unresolved-reference` (alternative `not-checkable`).
- `tadmor_2003_acta:02`: `not-checkable` (alternative: `entropy_stability` under `cfl_some`).

## Slips

None. No forbidden file was opened or listed.
