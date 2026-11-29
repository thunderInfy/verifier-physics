# Reading policy for sentences about numerical schemes

This is the rule a reader (a person or a model) follows to turn one printed sentence of a benchmark item into a
reading. It is a convention that we fix, not a theorem about what sentences mean. Where a rule is a judgement call,
section 7 says so and names the alternative we rejected.

A reading has two layers.

- **Layer A, the logical form.** Which schemes the sentence is about, which property it asserts, with which
  quantifiers, polarity, direction and hypotheses. It is written for every sentence that has determinate
  mathematical content, whether or not any checker can decide it. This document defines layer A.
- **Layer B, the lookup.** A script, `benchmark/reading_layer_b.py`, maps a layer-A claim to a claim kind of the
  checker, or to "no kind". It is a function, not a judgement, and is re-run when kinds are added.

**A layer-A reader must not open `benchmark/reading_layer_b.py`, `benchmark/READING_POLICY_EVIDENCE.md`,
`physverify/claimkinds.py`, the README's claim-kind table, or any earlier readings file, and must not ask which
kinds exist.** Whether a kind exists is layer B's business. It must not change a single field of layer A. A rule of
the form "read it as X because X can be checked" is the bias this policy removes.

## 1. Input and output

Input, per item: `id`, `sentence`, `scheme`, `hypotheses`, `location` (the stripped view; no expected values, no
justifications). The reader uses

- the `sentence`, which is what is read;
- the `scheme` field and the `hypotheses` field, only to resolve what the sentence refers to (step 2) and to fill
  `class_params` (rule 2.4). Conditions that appear only in the `hypotheses` field are not copied into the reading
  (rule 3.2).

Output: one readings file, checked by `python benchmark/reading_schema.py FILE --items STRIPPED.jsonl`.

```
{"policy_sha256": "<sha256 of this file>", "reader": "<label>", "items": [ITEM, ...]}
ITEM  = {"id": ..., "claims": [CLAIM, ...], "note": "..."}        a form: one or more claims
      | {"id": ..., "reason": "<code>", "note": "..."}             no form: one reason code of rule 7
```

Every item appears once, in the order of the input. A reading is never left out.

## 2. Procedure

Do the steps in order, for each item.

1. **Legibility.** If the sentence's subject or its predicate cannot be read (OCR damage in the sentence itself),
   stop with reason `illegible`. A damaged formula inside a condition does not stop the reading: the condition is
   still tagged (rule 3).
2. **References.** Replace every reference ("the scheme (4.14)", "this method", "the property of Section 2", "the
   result") by what the `scheme` or `hypotheses` field says it is. If the subject or the asserted property is given
   only by a reference that neither field resolves, stop with reason `unresolved-reference`.
3. **Strip attributions.** Delete "we prove that", "it is well known that", "it was shown by X that", "X is shown
   to", "a detailed analysis reveals that". What follows is read as asserted.
4. **Segment.** List the (subject, predicate) pairs the sentence asserts: one per conjoined predicate ("stable and
   second-order accurate" gives two), one per conjoined subject of a different family ("the Lax-Wendroff method
   and the Beam-Warming method" gives two), and one per restriction of the class ("if, and for three-point schemes
   only if" gives two). Then drop a pair if
   - N1: its predicate is evaluative or comparative with no stated measure (simple, efficient, robust, easy,
     useful, sharp, less dissipative, better resolution, improved, essentially the same, small cost);
   - N2: it reports the outcome of numerical experiments (observe, numerical examples or tests show / suggest /
     demonstrate / verify, "have been found", "in all these tests");
   - N3: it is hedged with no quantifier behind the hedge (may, seems, appears, "in practice");
   - N4: it describes how the scheme is built or what it is meant for, and predicates no property (is based on,
     uses, is designed for, we introduce);
   - N5: its only content is "high order" with no number, symbol or "arbitrary" (rule 5.2).
   If no pair is left, stop with reason `not-checkable`. The dropped pairs are named in the item's `note`.
5. **Subject** (rule 2): `scope`, `class_family`, `instance_name`, `class_params`.
6. **Property** (section 4.3, rule 5): `property`, `property_params`.
7. **Hypotheses** (rule 3): `hypotheses`.
8. **Quantifier and polarity** (rule 1): `quantifier`, `polarity`.
9. **Direction** (rule 4): `direction`.
10. **Ties** (rule 6): `alternative`.
11. **Sub-checks** (rule 2.6): `sub_checks`.
12. Write the claims in the order their predicates appear in the sentence and run the validator. The validator
    enforces the vocabularies and every "exactly when" in the rules below.

## 3. Fields of a claim

| field | value |
|---|---|
| `scope` | `class` or `instance` (rule 2.1) |
| `class_family` | a family tag of 4.1, or `other:<text>` |
| `instance_name` | `null` for scope `class`; for scope `instance` a name of 4.2, or `other:<name as printed>` |
| `class_params` | object; always `time`, `problem`, `dimension`; the other keys of 4.2 only when rule 2.4 says so |
| `property` | a property tag of 4.3, or `other:<text>` |
| `property_params` | object; exactly the keys 4.3 lists for the property (empty for most) |
| `quantifier` | object with `scheme`, `cfl`, `params`, `data` (rule 1) |
| `polarity` | `positive` or `negative` (rule 1.2) |
| `direction` | `sufficient`, `necessary`, `equivalent` or `none` (rule 4) |
| `hypotheses` | sorted list of tags of 4.4, each at most once |
| `alternative` | list of ties (rule 6), empty when none applies |
| `sub_checks` | list of `{"param", "bears"}` (rule 2.6), empty when the sentence names no member |
| `quote`, `note` | optional free text for the audit trail; never compared between readers |

`other:<text>`: the shortest phrase of the sentence that names the thing, words and symbols as printed. It is an
escape. Two readers who use it with different text disagree, by design.

Symbols (orders, numbers of stages): an integer when the sentence prints a number or a number word ("second",
"four-stage"), otherwise the expression as printed, in ASCII without spaces (`r+1`, `2r-1`, `k+1`, `m`).

## 4. Closed vocabularies

### 4.1 Class families

Families are **structural**: they say how the scheme is written, not how it behaves. A behavioural adjective
(monotone, TVD, SSP, entropy stable, consistent) is never a family; it is a premise (rule 3.1). The list is ordered
from specific to general, and rule 2.3 takes the first that fits.

| # | tag | definition |
|---|---|---|
| 1 | `relaxation_runge_kutta` | a Runge-Kutta method whose final update is scaled by a relaxation parameter |
| 2 | `runge_kutta` | a Runge-Kutta method for u' = L(u), in Butcher or Shu-Osher (convex combination) form |
| 3 | `linear_multistep` | a linear multistep method for u' = L(u) |
| 4 | `time_integrator` | a time discretization of u' = L(u) with neither of the two forms above stated |
| 5 | `polynomial_limiter` | a limiter acting on the polynomial (or nodal values) of one cell: scaling, bound-preserving, TVD/TVB limiters, taken by itself |
| 6 | `limiter_modified_scheme` | a base scheme of a stated class with a limiter added to its polynomials or fluxes to enforce bounds; `base` gives the base class |
| 7 | `numerical_flux` | a numerical flux function taken by itself (two-point flux, Riemann-solver flux, interface flux) |
| 8 | `eno` | an ENO reconstruction or interpolation, or a scheme defined by it |
| 9 | `weno` | a WENO reconstruction, or a scheme defined by it |
| 10 | `dg` | a discontinuous Galerkin scheme (nodal or modal, any time stepping) |
| 11 | `cell_average_scheme` | the update of cell averages fed by one polynomial per cell (high-order finite volume, or the cell-average equation of DG), with the polynomials left free |
| 12 | `continuous_finite_element` | a continuous finite-element scheme |
| 13 | `central_scheme` | a central (staggered or Riemann-solver-free) scheme of Lax-Friedrichs / Nessyahu-Tadmor type |
| 14 | `limited_scheme` | a scheme with a free slope or flux limiter function (MUSCL-type slope, flux-limiter form); `limiter` says which |
| 15 | `incremental_form_scheme` | a scheme written as u_j + C (u_{j+1} - u_j) - D (u_j - u_{j-1}) with data-dependent coefficients C, D |
| 16 | `viscosity_form_scheme` | a conservative scheme given through a numerical viscosity coefficient or function (Q, D, P) that is left free |
| 17 | `linear_scheme` | a constant-coefficient linear update u_i^{n+1} = sum_j a_j u_{i+j}^n, or any scheme for a linear constant-coefficient equation with fixed coefficients |
| 18 | `conservative_scheme` | a scheme in conservation (flux, finite-volume) form with a numerical flux of finitely many arguments |
| 19 | `general_scheme` | a scheme u^{n+1} = H(u^n) or u' = L(u) with no structure stated |

The `flux` value of `limited_scheme` does not occur in the development sentences; it is listed because it is the
textbook sibling of the slope form.

### 4.2 Instance names and class parameters

`instance_name` (scope `instance` only): `upwind`, `central_difference`, `lax_friedrichs`,
`modified_lax_friedrichs`, `lax_wendroff`, `beam_warming`, `godunov`, `roe`, `hll`, `forward_euler`,
`backward_euler`, `crank_nicolson`, `ssprk22`, `ssprk33`, `rk4`, `weno_js`, `weno_m`, `weno_z`,
`nessyahu_tadmor`, `kurganov_tadmor`, `tecno`, `unnamed` (a single scheme given by its formula or equation number,
with no name printed in the sentence or the `scheme` field), or `other:<name as printed>`.
`ssprk22` and `ssprk33` are the two- and three-stage Shu-Osher methods of order two and three; `weno_js`, `weno_m`
and `weno_z` are the WENO schemes with the Jiang-Shu, mapped and Z weights.
`tecno` is the entropy stable ENO scheme of that name (TeCNO); its family is `eno`. `lax_friedrichs`,
`modified_lax_friedrichs`, `nessyahu_tadmor` and `kurganov_tadmor` are of family `central_scheme` (rule 2.8).
The names `upwind`, `central_difference`, `lax_friedrichs`, `modified_lax_friedrichs`, `lax_wendroff`,
`beam_warming`, `godunov` and `nessyahu_tadmor` name fully discrete explicit schemes; the other names fix no
`time` (rule 2.10).

`class_params`, always present:

| key | values |
|---|---|
| `time` | `explicit`, `implicit` (a fully discrete update is printed or named), `semi_discrete` (a d/dt form or only a spatial operator is printed, or the sentence says semi-discrete), `unspecified`. For families 1-4: `explicit` or `implicit` if the sentence or the `scheme` field says so, else `unspecified` |
| `problem` | `linear_advection`, `scalar_conservation_law`, `linear_system`, `hyperbolic_system`, `euler`, `shallow_water`, `ode` (families 1-4 unless the sentence names a PDE), `convection_diffusion`, `unspecified`, `other:<text>` |
| `dimension` | `1`, `2`, `3` (integers), `"any"`, `"unspecified"`, `"not_applicable"` (problem `ode`) |

`class_params`, present only when the **sentence** prints them as an attribute of the subject: `points` (stencil
width: "three-point"), `order` ("fourth-order Runge-Kutta methods", "high-order schemes" gives `"high"`), `stages`,
`steps`, `degree` (polynomial degree). For `limited_scheme`, `limiter` (`slope` or `flux`) is required; for
`limiter_modified_scheme`, `base` (a family tag) is required.

### 4.3 Properties

Pick the tag by the wording of the predicate. If two rows fit, the earlier row wins.

| tag | definition | wording that selects it | `property_params` |
|---|---|---|---|
| `ssp` | a time integrator keeps every norm or convex-functional bound that forward Euler keeps | subject of family 1-4 and "TVD", "SSP", "strong stability preserving", "strongly stable", "preserves the stability of forward Euler" | |
| `ssp_coefficient` | a statement about the CFL (SSP) coefficient c of a time integrator | "CFL coefficient c = ...", "optimal ... method" | `claim`: `value` (c stands in a stated relation to a number), `optimal_in_class` ("optimal", "the best possible", "the maximum attainable") |
| `conservation` | the scheme conserves the total of u, or keeps the cell average | "conservative", "conserves", "in conservation form", "without changing the (cell) average" | |
| `conserves_functional` | a functional other than the total of u is kept exactly | "preserves kinetic energy", "energy conserving", "preserves linear first integrals" | |
| `entropy_conservation` | a discrete entropy equality holds | "entropy conservative", "entropy equality" | |
| `entropy_stability` | a discrete entropy inequality holds | "entropy stable", "(cell, discrete) entropy inequality", "entropy dissipation estimate", "does not increase entropy" | |
| `e_scheme` | the numerical flux is an E-flux | "E-scheme", "E-flux", "E-method" | |
| `limit_weak_solution` | a limit of the scheme, its convergence assumed, is a weak solution | "(the limit) is a weak solution" | |
| `limit_entropy_solution` | a limit of the scheme, its convergence assumed, is the entropy solution | "the limit is the entropy solution", "if it converges, converges to the entropy solution" | |
| `convergence_rate` | the global error decays at a stated rate | "converges at rate", "order of convergence", "convergence rate", "error is O(h^p)", "p-th order convergence" | `order`, `bound`, `in`, `norm`, `region` (rule 5) |
| `convergence` | the scheme converges, no rate stated | "converges", "is convergent" | `limit`: `entropy_solution`, `weak_solution`, `exact_solution`, `unspecified` |
| `order_of_accuracy` | the formal (truncation, local) order | "p-th order accurate", "order of accuracy", "truncation error", "accuracy", "p-th order scheme", "first-order discretization" | `order`, `bound`, `in`, `norm`, `region` (rule 5) |
| `consistency` | the scheme or its numerical flux is consistent with the equation | "consistent" | |
| `tvb` | the total variation stays bounded by its initial value plus a constant | "TVB", "total variation bounded", "TV <= TV + C" | |
| `tvd` | the total variation in space does not increase | "TVD", "TVNI", "TVDM", "total variation diminishing / non-increasing" (subject not of family 1-4) | |
| `monotonicity_preserving` | monotone data stay monotone, or no new extrema appear | "monotonicity preserving", "no new extrema" | |
| `monotone` | the update is non-decreasing in each argument | "monotone" (of a scheme or flux) | |
| `maximum_principle` | the new values stay in an interval given by the data | "maximum principle", "in [m, M]", "min ... <= u <= max ...", "L-infinity bound by the data" | `bounds`: `stencil` (min and max over neighbouring values), `global` (an interval [m, M] or the range of the initial data), `unspecified` |
| `positivity` | a named quantity stays positive or non-negative | "positivity", "positive density / pressure / depth", "non-negative" | |
| `invariant_domain` | a convex set of states is kept | "invariant domain", "invariant set", "in G" for a set symbol | |
| `stability` | a norm or energy of the solution does not grow, or a linear stability statement | "stable", "stability", "energy estimate", "norm non-increasing", "energy grows" (negative) | `sense`: `l2` ("von Neumann", "l2", "L2"), `l1`, `linf`, `energy`, `any_norm` ("in any norm", a generic norm symbol), `unspecified` (bare "stable") |
| `shock_speed` | shocks move at the correct speed | "correct shock speed", "wrong shock speed" (negative) | |
| `sign_property` | the jump of a reconstruction at an interface has the sign of the jump of the data | "sign property" | |
| `representable_as` | the scheme can be written in a stated form | "can be written in the form", "admits the form", "is an X-point scheme" | |
| `coefficient_condition` | the scheme's coefficients satisfy a stated sign condition or bound | "has a negative beta", "all alpha non-negative", "contains more viscosity than" | |
| `stated_formula` | a displayed equation, inequality or inclusion between printed expressions that no row above names | a display with no property word | `relation`: `equality`, `inequality`, `inclusion`, `asymptotic` (an O(...) size) |
| `other:<text>` | a mathematically defined predicate none of the rows covers | | |

### 4.4 Hypothesis tags

A tag records that a condition of that type is stated. It is recorded once however many such conditions there are.

| tag | the sentence states |
|---|---|
| `cfl_bound` | an explicit time-step restriction: a printed bound or a numbered CFL condition ("under the CFL condition (4.45)", "for dt <= dx/abs(c)") |
| `cfl_some` | that some restriction exists, without giving it ("under a suitable CFL condition", "for sufficiently small dt", "conditionally") |
| `coefficient_condition` | a condition on the scheme's own coefficients or free functions (signs, bounds, a limiter's clipping condition, a viscosity bound, a condition on Riemann-solver speeds) |
| `parameter_range` | a range or list for a scheme parameter ("1 <= theta <= 2", "for m >= 2", "at least for r = 2, 3") |
| `smooth_solution` | smoothness of the solution, the data or the flux ("for smooth solutions", "in smooth regions", "f sufficiently smooth") |
| `data_condition` | any other condition on the data or the current state ("if u^n_j in [m, M]", "for monotone data", "initial data of bounded variation") |
| `flux_condition` | a condition on the PDE flux ("convex", "Lipschitz continuous flux") |
| `mesh_condition` | a condition on the mesh ("uniform mesh", "dx sufficiently small", "fixed dt/dx") |
| `boundary_condition` | boundary conditions ("periodic or zero boundary conditions") |
| `convergence_assumed` | that the scheme converges, or that its solutions are bounded and converge ("if it converges") |
| `context_hypotheses` | nothing itself, but the sentence opens with a marker that imports conditions from outside it: "Then", "Consequently", "Hence", "In particular", "Moreover / Furthermore, we have", "The same ... holds" |
| `premise:<property tag>` | that the subject, or a named component of it, has a property of 4.3 ("a monotone scheme", "if forward Euler is strongly stable", "if the interface flux is entropy stable") |
| `unstated:cfl`, `unstated:smoothness`, `unstated:consistency`, `unstated:conservation_form` | never chosen by the reader; set by rule 3.3 |
| `other:<text>` | a condition none of the tags covers, as printed |

## 5. The seven rules

### Rule 1. Quantifier and polarity

1.1 `quantifier.scheme` records the quantifier over schemes.

- `single`: scope `instance`.
- `universal`: scope `class`, and the subject carries "every", "any", "all", "general", "arbitrary", or is a
  generic ("a monotone scheme is ...", "WENO schemes are ...", "the scheme (2.9)" with free coefficients).
- `existential`: scope `class`, and the sentence says that a scheme with the property exists or was found ("there
  is", "can be constructed / made / chosen", "many", "some", "is found"), or it is a construction sentence with no
  universal word ("we construct / design / propose / present / develop schemes that ..."; tie T5).

1.2 Negation is pushed inward. The quantifier fields never carry a negation; `polarity` says whether the property
holds (`positive`) or fails (`negative`).

- "No scheme in C has P", "there is no X with W", "X cannot be W", "X fails to W": `scheme: universal`,
  `polarity: negative`, and the property is the denied predicate W (the last with-phrase, of-phrase or relative
  clause).
- "Not every X is P", "X is not always P": `scheme: existential`, `polarity: negative`.
- "X must have W": `polarity: positive`, property W.
- Attributes placed before or directly after the subject noun ("m-step, m-th order SSP method") describe the class:
  structural ones go to `class_params`, behavioural ones to `premise:` tags. The property is what the sentence
  predicates of that class.
- "cannot be P without H", "P only if H", "P requires H": `polarity: positive`, `direction: necessary`
  (rule 4), not a negative claim.

1.3 `quantifier.cfl`, by the wording of the sentence, first match:

| wording | value | hypothesis tag |
|---|---|---|
| a printed bound or numbered CFL condition | `universal_range` (for every time step within the bound) | `cfl_bound` |
| "suitable", "a CFL condition", "sufficiently small time step", "conditionally" | `existential_bound` (there is a bound below which it holds) | `cfl_some` |
| "for some time step / CFL number" | `some_value` | |
| "unconditionally", "for any dt", "for any choice of dx, dt", "without restriction" | `unconditional` | |
| one numerical CFL number ("at CFL = 0.1") | `fixed` | |

1.4 If no row of 1.3 matches: `not_applicable` when `class_params.time` is `semi_discrete`, or the family is
`polynomial_limiter` or `numerical_flux`, or the property is one of `order_of_accuracy`, `convergence_rate`,
`consistency`, `conservation`, `conserves_functional`, `representable_as`, `coefficient_condition`,
`ssp_coefficient`, `sign_property`, `stated_formula`, `entropy_conservation`. Otherwise `unstated`. The reader does
not supply a CFL condition the sentence does not state (rule 3.3).

1.5 `quantifier.params` is about the free integer or real parameters of the class (order, degree, stages, a
limiter parameter): `universal` (a free symbol: "r-th order", "for every k", "arbitrarily high order"), `listed`
("for r = 2, 3", "second and third order"), `existential` ("for some p"), `none` (no such parameter in the claim).

1.6 `quantifier.data`: `specific` if the sentence names particular test problems; otherwise `restricted` exactly
when the hypotheses contain `smooth_solution` or `data_condition`; otherwise `not_applicable` when the property is
`coefficient_condition`, `ssp_coefficient` or `representable_as`; otherwise `universal`.

1.7 **Construction wording is a closed list.** The construction sentence of 1.1 is one whose verb, with the authors
or the paper as its subject or in the passive, is construct, design, propose, present or develop ("we construct",
"is proposed", "this paper presents a class of"). No other verb makes a construction sentence: "we use X, which
leads to P schemes" and "X gives / yields / results in P schemes" have a generic subject and are `universal`. In a
construction sentence `class_family` and `class_params` are filled from the sentence alone; the `scheme` field is
not used for them (as in `zhang_shu_2010_maxprinciple:01` below).

1.8 **`quantifier.params` is set once for each subject of a sentence.** It is `universal` when the sentence prints
a letter with no value for the order, the polynomial degree, the number of stages or steps, or a real parameter of
a limiter, a relaxation or a flux (r, k, m, θ, γ, ε), in the subject, in a condition or in a predicate. It is
`listed` when the sentence prints a list of values for such a parameter, and then the hypothesis tag
`parameter_range` is recorded. Every claim of the sentence with that subject gets the same value. These do not
count: a letter that only the `scheme` or `hypotheses` field prints; a letter that is only an index or a
summation bound in a displayed formula; a letter that belongs to a named member (rule 2.6); arrays of
coefficients (α_ik, β_i, C_j, D_j), which are not parameters. Example:
`fjordholm_mishra_tadmor_2012_tecno:09`, "Then the finite difference scheme with numerical flux (3.8) is (i)
(k − 1)th-order accurate for smooth solutions, (ii) entropy stable [...]": k is printed in predicate (i), so
`params` is `universal` on the order claim and on the entropy claim.

1.9 **Which predicate a condition belongs to.** A condition placed before the first predicate applies to every
predicate that follows it in the item ("If H, then P1 and P2"). A condition placed after the last of several
conjoined predicates applies to all of them (`barsukow_uzh_notes:13` below: "is stable and second-order accurate
[...] as long as"). A condition placed between two predicates applies only to the predicate before it: in "is
convergent under the restriction (4.13), and is second order accurate" the restriction is recorded on the
convergence claim alone, and in "(i) k-th order accurate for smooth solutions, (ii) entropy stable" the tag
`smooth_solution` is on claim (i) alone.

1.10 **An optimal method with its coefficient gives two claims.** A sentence that calls a method optimal (or the
best) and also prints the value of its CFL coefficient gives two `ssp_coefficient` claims with the same subject
and hypotheses: one with `claim: optimal_in_class`, one with `claim: value`. Example:
`gottlieb_shu_1998_tvdrk:04`, "[...] the optimal second order TVD Runge-Kutta method (1.8) is given by [...] with
a CFL coefficient c = 1 in (1.9)": two claims. A sentence that only gives the largest coefficient of a class and
calls no method optimal gives one claim, `optimal_in_class`.

Worked examples.

`gottlieb_shu_tadmor_2001_ssp:12`: "For m ≥ 2, there is no m-step, mth-order SSP method with all nonnegative β_i,
and there is no m-step SSP method of order (m + 1)." Two denied predicates, so two negative universal claims.

```json
{"id": "gottlieb_shu_tadmor_2001_ssp:12", "claims": [
 {"scope": "class", "class_family": "linear_multistep", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "ode", "dimension": "not_applicable", "steps": "m", "order": "m"},
  "property": "coefficient_condition", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "universal", "data": "not_applicable"},
  "polarity": "negative", "direction": "sufficient",
  "hypotheses": ["parameter_range", "premise:ssp"], "alternative": [], "sub_checks": []},
 {"scope": "class", "class_family": "linear_multistep", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "ode", "dimension": "not_applicable", "steps": "m"},
  "property": "order_of_accuracy",
  "property_params": {"order": "m+1", "bound": "at_least", "in": "unspecified", "norm": "unspecified", "region": "unspecified"},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "universal", "data": "universal"},
  "polarity": "negative", "direction": "sufficient",
  "hypotheses": ["parameter_range", "premise:ssp", "unstated:smoothness"],
  "alternative": [{"tie": "T1"}], "sub_checks": []}]}
```

`mfa_oslo_notes:02`: "Consequently, the energy grows at every time step for any choice of ∆x, ∆t." The `scheme`
field gives the central scheme for U_t + aU_x = 0. For every time step the property fails: `unconditional`,
`negative`.

```json
{"id": "mfa_oslo_notes:02", "claims": [
 {"scope": "instance", "class_family": "linear_scheme", "instance_name": "central_difference",
  "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1},
  "property": "stability", "property_params": {"sense": "energy"},
  "quantifier": {"scheme": "single", "cfl": "unconditional", "params": "none", "data": "universal"},
  "polarity": "negative", "direction": "sufficient",
  "hypotheses": ["context_hypotheses"], "alternative": [], "sub_checks": []}]}
```

`zhang_shu_2010_maxprinciple:01`: "We construct uniformly high order accurate schemes satisfying a strict maximum
principle for scalar conservation laws." A construction sentence with no universal word: existential, tie T5.
"Uniformly" gives `region: everywhere`. Both claims are about the same constructed schemes.

```json
{"id": "zhang_shu_2010_maxprinciple:01", "claims": [
 {"scope": "class", "class_family": "general_scheme", "instance_name": null,
  "class_params": {"time": "unspecified", "problem": "scalar_conservation_law", "dimension": "unspecified"},
  "property": "order_of_accuracy",
  "property_params": {"order": "high", "bound": "at_least", "in": "unspecified", "norm": "unspecified", "region": "everywhere"},
  "quantifier": {"scheme": "existential", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "none",
  "hypotheses": ["unstated:smoothness"], "alternative": [{"tie": "T5"}], "sub_checks": []},
 {"scope": "class", "class_family": "general_scheme", "instance_name": null,
  "class_params": {"time": "unspecified", "problem": "scalar_conservation_law", "dimension": "unspecified"},
  "property": "maximum_principle", "property_params": {"bounds": "unspecified"},
  "quantifier": {"scheme": "existential", "cfl": "unstated", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "none",
  "hypotheses": ["unstated:cfl"], "alternative": [{"tie": "T5"}], "sub_checks": []}]}
```

### Rule 2. Class or instance

2.1 `scope` is `instance` when the subject, as the sentence and the `scheme` field give it, is one scheme: nothing
in it is left free except the data of the problem (the flux f, the speed a, the system, the initial data) and the
mesh sizes (dx, dt, their ratio, the CFL number). It is `class` when anything else is free: a function (a numerical
flux, a limiter, a slope, a viscosity), a set of coefficients (alpha, beta, C, D, Riemann-solver speeds), or an
integer or real parameter of the scheme (order r, degree k, number of stages, theta, epsilon given as a symbol).
Quantification over the problem data is not a class; it is recorded in `class_params.problem`.

2.2 **A class sentence is read as a class.** Layer A records the family, its parameters and the property. An
instance of the class is never the reading of the sentence. The reader does not ask whether the class statement
can be checked.

2.3 `class_family` is the first family of 4.1 whose definition the subject satisfies, for a class and for an
instance alike. For an instance, `instance_name` adds which member it is.

2.4 `class_params`: fill `problem` and `dimension` from the sentence; if the sentence is silent, from words or a
printed PDE in the `scheme` field; else `unspecified`. Fill `time` by 4.2. The other keys come from the sentence
only. Conditions on parameters (theta in [1, 2]) are hypotheses, not `class_params`.

2.5 If the sentence and the `scheme` field leave open whether a symbol is free, read the subject as a class and
record tie T3 (the instance is the alternative).

2.6 `sub_checks`. If the sentence itself names a member of its class ("e.g.", "for example", "such as", "in
particular", "including", "at least for r = 2, 3"), record one entry per named parameter:
`{"param": <what is fixed>, "bears": ...}` with `param` one of `flux`, `speed`, `system`, `entropy`, `dimension`,
`mesh`, `cfl`, `order`, `degree`, `stages`, `coefficients`, `limiter`, `slope`, `other:<text>`, sorted by `param`.
`bears` is `necessary` for a `universal` sentence (the member can only refute it) and `sufficient` for an
`existential` one (the member can only verify it). Otherwise `sub_checks` is empty. Instances chosen later by a
spec writer are not part of layer A.

2.7 **When T3 is recorded.** Rule 2.5 applies exactly when the reader can quote neither a free element nor a
fixed scheme. Look in the sentence and the `scheme` field (not the `hypotheses` field) for a free element:

- (a) the subject of the sentence is plural, generic or quantified (the `universal` and `existential` wordings of
  1.1: "schemes", "a monotone scheme", "any", "every", "there is"; also a bare singular with no article), or the
  `scheme` field names the subject in the plural ("the X schemes", "the family of");
- (b) a letter with no value stands for the order, the degree, the number of stages, steps or points, or a real
  parameter of the scheme (r, k, m, s, θ, ε);
- (c) a function or a set of coefficients of the scheme (numerical flux, limiter, slope, viscosity, weights,
  reconstruction, time discretization) is mentioned with no formula, no equation number and no proper name, or
  with a condition in place of a formula ("a Lipschitz numerical flux F", "slopes satisfying (4.6)");
- (d) alternatives that are not named schemes of 4.2 are offered ("s = 2 or 3", "the TVD/TVB limiter", a table with
  several rows).

If one is found: scope `class`, no T3, and the item's `note` quotes it. If none is found and the subject has a
name of 4.2 other than `unnamed`, or the `scheme` field prints the formula of its update (or of the limiter, flux or reconstruction
that is the subject): scope `instance`. Otherwise (the scheme is given by equation numbers or by words only): scope
`class` with T3, on every claim of that subject. T3 is recorded in no other case. Example:
`harten_1982_highres:11`, "The scheme (4.8) in the constant coefficient case is convergent [...]", `scheme` field
"System scheme (4.8) with A(u) = A constant": no free element can be quoted and no update is printed, so both
claims are `class` with T3. In `mfa_oslo_notes:16` below the `scheme` field has "a differentiable (or Lipschitz)
numerical flux F", which is (c): `class`, no T3.

2.8 **Families by printed marks.** Rule 2.3 takes the first family that fits. A family fits when its mark is
printed in the sentence, the `scheme` field or the `hypotheses` field:

- `eno`, `weno`: the subject is called an ENO (WENO) scheme, reconstruction or interpolation, or a field says that
  a reconstruction inside the scheme is ENO (WENO). The name TeCNO is a mark of `eno`. A mention as an example
  ("finite volume schemes, e.g. WENO") is not a mark. In `fjordholm_mishra_tadmor_2012_tecno:09` (rule 1.8) the
  `scheme` field has "TeCNO scheme [...] the k-th order ENO reconstruction": family `eno`, not
  `conservative_scheme`.
- `limiter_modified_scheme`: the sentence or a field says that a limiter of family 5 is applied to a DG, finite
  volume or other base scheme ("with the limiter after every stage"), for whatever purpose. A slope or flux
  limiter that is part of the scheme's own reconstruction (minmod slopes in a central or MUSCL-type scheme) is
  not such a limiter.
- `central_scheme`: one of the names `lax_friedrichs`, `modified_lax_friedrichs`, `nessyahu_tadmor`,
  `kurganov_tadmor`, or the words "central scheme" for a scheme that is not the central difference scheme
  (`central_difference`, family `linear_scheme`). A scheme of another family that only uses the Lax-Friedrichs
  numerical flux keeps its family.
- `viscosity_form_scheme`: the scheme or its flux is printed with a viscosity or dissipation coefficient or
  matrix (Q, D, P; "numerical viscosity", "dissipation matrix").
- `conservative_scheme`: a printed difference of numerical fluxes, or the words "conservative", "conservation
  form", "finite volume", "numerical flux". An update u^{n+1} = H(...) with none of these is `general_scheme`.

The family is that of the noun the property is predicated of: in "these fluxes lead to second order accurate
schemes" the subject is the schemes, not the fluxes.

2.9 **Several subjects or several problems.** Step 4 gives one pair per conjoined subject of a different family.
In addition:

- (i) subjects joined by "and" or "or" that each have a name of 4.2 other than `unnamed` give one `instance` claim each, whatever
  their families ("if the flux is the Godunov flux or the HLL flux" gives two);
- (ii) "DG or finite volume schemes" gives two claims, family `dg` and family `cell_average_scheme`; with a
  limiter added (family `limiter_modified_scheme`), `base: dg` and `base: cell_average_scheme`. A member named
  after one of them ("the finite volume scheme (e.g. ENO and WENO)") is a sub-check of that claim only;
- (iii) problems joined by "and" or "or" that take different `problem` values give one claim per problem ("for
  scalar conservation laws and symmetric hyperbolic systems" gives two).

These multiply: two bases and two problems give four claims. Example: `zhang_shu_2010_maxprinciple:13`, "With the
addition of the limiter in this paper [...] to the DG scheme or the finite volume scheme (e.g. ENO and WENO), then
the numerical solutions will satisfy the maximum principle under suitable CFL condition": two claims, `base: dg`
with no sub-check and `base: cell_average_scheme` with the sub-check.

2.10 **`time`, by what is printed.** For families 5-19, look in the sentence, then in the `scheme` field (after
rule 7.2), and take the first of these that applies. The `hypotheses` field is not used.

1. The words "semi-discrete", "semidiscrete" or "method of lines"; or a printed time derivative of the discrete
   unknown (du_j/dt = ...); or a printed spatial operator alone, with no update (an approximation of the
   space-derivative term: a flux difference divided by Δx, L(u)): `semi_discrete`.
2. The word "implicit"; or a printed update whose right-hand side contains the new time level; or backward Euler
   or Crank-Nicolson named as the time stepping: `implicit`.
3. The word "explicit"; or a printed update of the new time level from old ones (u^{n+1} = ...,
   (u^{n+1} − u^n)/Δt + ... = 0); or forward Euler named as the time stepping; or the subject is a scheme (not a
   numerical flux taken by itself) with one of the names that 4.2 lists as fully discrete explicit: `explicit`.
4. Otherwise `unspecified`.

A reconstruction, an interpolation, a limiter or a numerical flux whose formula is printed with no time derivative
and no update is `unspecified`: it is not a spatial operator. A scheme known only by an equation number, or by a
name that 4.2 does not list as explicit, with no update printed, is `unspecified`. "Runge-Kutta", "SSP" or "fully
discrete" alone select nothing. One exception to the order: if a field prints both a semi-discrete form and an
update, the one the subject of the sentence refers to is taken; if the sentence does not say, the one printed
first. For families 1-4 the rule of 4.2 stands: only the
words "explicit" and "implicit" count, a printed formula does not.

2.11 **`problem` and `dimension`, by what is printed.** Rule 2.4 gives the order: the sentence, then the `scheme`
field (after rule 7.2). The `hypotheses` field is not used for them.

- `problem`: a named equation or system ("linear advection", "the Euler equations"), the word "scalar" or
  "system(s)", or a printed PDE (u_t + a u_x = 0 is `linear_advection`). An update formula in which f(u) appears
  is not a printed PDE.
- Bare "conservation law(s)" or "hyperbolic conservation laws", or a printed u_t + f(u)_x = 0, with neither
  "scalar" nor "system(s)" in the sentence or the `scheme` field: `scalar_conservation_law`, and the tie
  `{"tie": "unlisted", "changes": {"class_params.problem": "hyperbolic_system"}}` is recorded with exactly this
  `changes` object. If one of the two words is printed, its value is taken and no tie is recorded. If the field
  prints both (a scalar scheme and its extension to systems), the bare wording rule applies.
- `dimension`: a dimension word ("one-dimensional", "in 2D", "two space dimensions"; "multi-dimensional", "in
  any space dimension", "in R^d" give `"any"`), or the number of space derivatives in a printed PDE (a divergence,
  or a sum over an index with no stated range, gives `"any"`). Indices, flux differences and Δx, Δy in an update
  or in a spatial operator do not count. Otherwise `"unspecified"`.

Example: `jiang_shu_1995_weno:03`, "We also prove that, for conservation laws with smooth solutions, all WENO
schemes are convergent." Neither word is in the sentence or the `scheme` field: `problem` is
`scalar_conservation_law` with the tie above. (The printed example `kurganov_tadmor_2000_central:07` below has
`dimension: 1`, which this rule does not give: it was taken from the `hypotheses` field. That example is older
than this rule and is not a model for it.)

2.12 **What a resolved reference brings.** The text that step 2 puts in place of a reference ("the scheme", "such
methods") fixes `scope`, `class_family` and `instance_name`, and `time`, `problem` and `dimension` by rules 2.10
and 2.11. Attributes and conditions found only in that text are not copied: no `points`, `order`, `stages`,
`steps` or `degree`, no `premise:` tag and no hypothesis tag (rules 2.4 and 3.2). In `mfa_oslo_notes:19` below
"the scheme" is a consistent three-point scheme in the `scheme` field, and neither `points` nor
`premise:consistency` is recorded.

Worked examples.

`mfa_oslo_notes:14`: "Any consistent and conservative monotone three-point finite volume scheme (4.14) is TVD under
the CFL condition (4.45), i.e., it satisfies (4.58)." The numerical flux is free: a class. "Conservative" is in
the family; "consistent" and "monotone" are premises.

```json
{"id": "mfa_oslo_notes:14", "claims": [
 {"scope": "class", "class_family": "conservative_scheme", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "unspecified", "dimension": "unspecified", "points": 3},
  "property": "tvd", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "universal_range", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["cfl_bound", "premise:consistency", "premise:monotone"], "alternative": [], "sub_checks": []}]}
```

`kurganov_tadmor_2000_central:07`: "Consider the scalar semi-discrete central scheme (4.2), with intermediate values
u^±_{j±1/2} in (4.5) based on approximate derivatives (u_x)_j(t) satisfying (4.6), e.g., the family of minmod-like
limiters [...] 1 ≤ θ ≤ 2. Then the following TVD property holds: [...]" The slopes are free up to (4.6): a class.
The minmod family is a named member, so it is a sub-check and not the reading.

```json
{"id": "kurganov_tadmor_2000_central:07", "claims": [
 {"scope": "class", "class_family": "central_scheme", "instance_name": null,
  "class_params": {"time": "semi_discrete", "problem": "scalar_conservation_law", "dimension": 1},
  "property": "tvd", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["coefficient_condition"], "alternative": [],
  "sub_checks": [{"param": "limiter", "bears": "necessary", "quote": "e.g., the family of minmod-like limiters"}]}]}
```

`barsukow_uzh_notes:13`: "The following numerical method for linear advection ∂_t q + c∂_x q = 0 is stable and
second-order accurate: [...] as long as s_i = (∂_x q)(x_i) + O(Δx)." The slope s_i is free: a class, two claims.
One earlier reader narrowed this sentence to the central slope and another called it a class; under this policy it
is a class, and no sub-check is recorded because the sentence names no member.

```json
{"id": "barsukow_uzh_notes:13", "claims": [
 {"scope": "class", "class_family": "limited_scheme", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1, "limiter": "slope"},
  "property": "stability", "property_params": {"sense": "unspecified"},
  "quantifier": {"scheme": "universal", "cfl": "unstated", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["coefficient_condition", "unstated:cfl"], "alternative": [], "sub_checks": []},
 {"scope": "class", "class_family": "limited_scheme", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1, "limiter": "slope"},
  "property": "order_of_accuracy",
  "property_params": {"order": 2, "bound": "at_least", "in": "unspecified", "norm": "unspecified", "region": "unspecified"},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["coefficient_condition", "unstated:smoothness"],
  "alternative": [{"tie": "T1"}], "sub_checks": []}]}
```

### Rule 3. Hypotheses

3.1 Every condition the **sentence** states is recorded by its tag of 4.4: clauses with "if", "provided", "under",
"assume", "let", "suppose", "as long as", "for", "with", "when", and behavioural attributes of the subject
(`premise:<tag>`). An attribute that the family already expresses ("conservative" for `conservative_scheme`,
"three-point" as `points`) is not repeated as a tag.

3.2 Conditions that only the item's `hypotheses` field lists are not recorded. If the sentence opens with one of
the markers of `context_hypotheses`, that single tag records that its conditions are outside it.

3.3 Standard conditions the sentence does not state are not assumed and not invented. They are flagged, by this
fixed table and by nothing else. None is flagged when `context_hypotheses` is present.

| tag | set exactly when |
|---|---|
| `unstated:cfl` | `quantifier.cfl` is `unstated` (rule 1.4) |
| `unstated:smoothness` | the property is `order_of_accuracy` or `convergence_rate` and `smooth_solution` is not among the tags |
| `unstated:consistency` | the property is `convergence`, `limit_weak_solution` or `limit_entropy_solution` and `premise:consistency` is not among the tags |
| `unstated:conservation_form` | the same three properties, `premise:conservation` is not among the tags and the family is not `conservative_scheme`, `viscosity_form_scheme` or `numerical_flux` |

Whoever later fixes a truth value decides what a flagged condition does to it. Layer A only says that the sentence
is silent.

3.4 **A premise about forward Euler.** "If forward Euler (with L) is TVD / strongly stable / stable /
contractive", stated as a condition on a time integrator of families 1-4, is `premise:ssp`: forward Euler is
itself of family 4, and for that family these words select the row `ssp` of 4.3. It is not `premise:tvd` and not
`premise:stability`. A time-step restriction named inside the premise ("strongly stable under the CFL restriction
(2.4)") is part of the premise and gets no tag of its own. The predicate "preserves the (strong) stability of
forward Euler" is the property `ssp` itself and adds no premise. Example: `mfa_oslo_notes:20`, "If the discrete
differential operator L is such that the forward Euler method (5.44) is TVD, then the Runge–Kutta method (5.47) is
TVD": property `ssp`, hypotheses `["premise:ssp", "unstated:cfl"]`.

3.5 **Mesh words.** A mesh type that the sentence attaches to the subject or to the claim ("on a rectangle", "on rectangular
meshes", "on triangles", "on a uniform grid") is `mesh_condition`. A phrase that lifts a restriction ("for any
triangulation", "in any space dimension", "for any choice of Δx") is not a condition and gets no tag.

3.6 **A condition given only by an equation number** ("assume that (4.4) and (4.5) hold", "satisfying (3.2)") is
tagged by what the `scheme` or `hypotheses` field of the item says that numbered condition is (a time-step bound:
`cfl_bound`; a condition on coefficients: `coefficient_condition`; and so on). If neither field says, it is
`other:<the phrase as printed>`.

Worked examples. `mfa_oslo_notes:14` above records the three stated conditions. `barsukow_uzh_notes:13` above
states no time-step bound and no smoothness, so both flags are set; earlier readers silently supplied "for small
enough CFL numbers".

`mfa_oslo_notes:16`: "Then U is a weak solution of (4.1), with initial data U0." All its conditions are in the
theorem's preamble, outside the sentence: one tag, and no flags.

```json
{"id": "mfa_oslo_notes:16", "claims": [
 {"scope": "class", "class_family": "conservative_scheme", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "unspecified", "dimension": "unspecified"},
  "property": "limit_weak_solution", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "unstated", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["context_hypotheses"], "alternative": [], "sub_checks": []}]}
```

### Rule 4. Direction

`direction` relates the recorded hypotheses H to the property P.

| wording | value |
|---|---|
| "if H then P", "P provided / under / as long as / when H", "H implies P", "a sufficient condition for P is H", "X with H is P", a premise attribute, `context_hypotheses` | `sufficient` (H ⇒ P) |
| "P only if H", "P requires H", "H is necessary for P", "cannot be P without H" | `necessary` (P ⇒ H) |
| "if and only if", "iff", "is equivalent to", "is characterised by" | `equivalent` |
| no hypothesis recorded other than `unstated:*` | `none` |

4.1 A one-directional sentence is recorded one-directionally. "If" is never upgraded to "if and only if", even in
a sentence that reads like a definition.

4.2 In an equivalence between two behavioural predicates, the property is the one predicated of the grammatical
subject, and the other side is a `premise:` tag.

4.3 "P if, and for the subclass C' only if, H" gives two claims: the full class with `sufficient`, and the
subclass C' with `equivalent`.

Worked examples.

`barsukow_uzh_notes:14`: "A linear numerical method q^{n+1}_i = Σ_{j=−p}^{p} a_j q^n_{i+j} is monotonicity
preserving, iff a_j > 0 ∀ j = −p, ..., p."

```json
{"id": "barsukow_uzh_notes:14", "claims": [
 {"scope": "class", "class_family": "linear_scheme", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "unspecified", "dimension": "unspecified"},
  "property": "monotonicity_preserving", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "unstated", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "equivalent",
  "hypotheses": ["coefficient_condition", "unstated:cfl"], "alternative": [], "sub_checks": []}]}
```

`tadmor_1987_viscosity:02`: "We then show that conservative schemes are entropy stable, if and—for three-point
schemes—only if they contain more viscosity than that present in the above-mentioned entropy conservative ones."
Rule 4.3: two claims. The `scheme` field gives the viscosity form, written with d/dt.

```json
{"id": "tadmor_1987_viscosity:02", "claims": [
 {"scope": "class", "class_family": "viscosity_form_scheme", "instance_name": null,
  "class_params": {"time": "semi_discrete", "problem": "unspecified", "dimension": "unspecified"},
  "property": "entropy_stability", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["coefficient_condition"], "alternative": [], "sub_checks": []},
 {"scope": "class", "class_family": "viscosity_form_scheme", "instance_name": null,
  "class_params": {"time": "semi_discrete", "problem": "unspecified", "dimension": "unspecified", "points": 3},
  "property": "entropy_stability", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "equivalent",
  "hypotheses": ["coefficient_condition"], "alternative": [], "sub_checks": []}]}
```

`gottlieb_shu_1998_tvdrk:09`: "Finally, we prove that general four stage fourth order Runge-Kutta methods cannot be
TVD without introducing an adjoint operator L̃." "Cannot be P without H" is P ⇒ H: positive, `necessary`. The
condition has no tag, so it is `other:`.

```json
{"id": "gottlieb_shu_1998_tvdrk:09", "claims": [
 {"scope": "class", "class_family": "runge_kutta", "instance_name": null,
  "class_params": {"time": "unspecified", "problem": "ode", "dimension": "not_applicable", "stages": 4, "order": 4},
  "property": "ssp", "property_params": {},
  "quantifier": {"scheme": "universal", "cfl": "unstated", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "necessary",
  "hypotheses": ["other:introducing an adjoint operator L̃", "unstated:cfl"], "alternative": [], "sub_checks": []}]}
```

### Rule 5. Orders and rates

5.1 The tag is chosen by wording (4.3): "accurate", "accuracy", "truncation error", "p-th order scheme /
discretization" give `order_of_accuracy`; "convergence", "converges at rate", "error" give `convergence_rate`. The
reader does not ask which of the two the source's proof establishes.

5.2 `order` is what the sentence prints: an integer, a symbol expression (`r+1`), `"arbitrary"` ("arbitrarily high
order", "arbitrary order": for every order there is such a scheme), or `"high"` ("high order", "high resolution"
with nothing else). A claim whose only content is order `"high"` is dropped (step 4, N5); it is kept when the same
sentence yields another claim.

5.3 `bound`, by wording:

| wording | `bound` | tie |
|---|---|---|
| "p-th order", "order p", "O(h^p)", "rate p", "of order p" | `at_least` | T1 (the other reading is `exactly`) |
| "at least p-th order" | `at_least` | none |
| "exactly p", "p and no higher", "sharp" | `exactly` | none |
| "only p", "just p", "drops / degenerates / reduces to p" | `at_most` | T1b (the other reading is `exactly`) |
| "at most p", "no more than p" | `at_most` | none |
| "not p-th order", "fails to be p-th order", "loses p-th order" | `at_least`, with `polarity: negative` | none |

Orders `"high"` and `"arbitrary"` take `at_least` and no tie.

5.4 `in`, `norm` and `region` are recorded only from words of the sentence, else `unspecified`: `in` is `space`,
`time` or `combined` ("in space and time"); `norm` is `l1`, `l2`, `linf` or `pointwise`; `region` is `smooth` ("in
smooth regions", "away from extrema and discontinuities"), `critical_points` ("at critical points", "at extrema"),
`discontinuities` ("at / near discontinuities, shocks"), `everywhere` ("uniformly", "up to the shock", "including
extrema").

5.5 A rate or order counts as stated only if the sentence prints it. An order that only the `scheme` field or the
`hypotheses` field gives is not read into the sentence.

5.6 **An order word with no number is not an order.** "Optimal order", "formal order", "design order", "full
order", "expected order", or "the order of accuracy" with no number, no symbol and neither "high" nor "arbitrary"
printed for it in the sentence: the pair is dropped by N5 of step 4, also when the sentence yields another claim.
"High" and "arbitrary" keep rule 5.2.

5.7 **A property row is selected by printed words.** A row of 4.3 fits only when the sentence, or the text that
step 2 puts in place of a reference, prints one of its selecting words or an inflection of one. A symbol whose meaning only the `scheme` field gives selects no row: a
displayed relation between such symbols is `stated_formula`. For `maximum_principle`, `bounds` is `global` when
the printed bound is a fixed interval, or a minimum, maximum, supremum or L-infinity norm over all cells (of the
initial data or of the previous time level); `stencil` when it is over a printed set of neighbours; `unspecified`
when the sentence prints no bound and the equation it cites is not printed in the `scheme` field. For `in`: "in
space", "spatial(ly)", "in the spatial variables" give `space`; "in time", "temporal(ly)" give `time`.

Worked examples.

`mfa_oslo_notes:19`: "Then the scheme is at least first-order accurate." "At least" is printed: no tie.

```json
{"id": "mfa_oslo_notes:19", "claims": [
 {"scope": "class", "class_family": "conservative_scheme", "instance_name": null,
  "class_params": {"time": "explicit", "problem": "unspecified", "dimension": "unspecified"},
  "property": "order_of_accuracy",
  "property_params": {"order": 1, "bound": "at_least", "in": "unspecified", "norm": "unspecified", "region": "unspecified"},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["context_hypotheses"], "alternative": [], "sub_checks": []}]}
```

`henrick_aslam_powers_2005_mapped:03`: "A detailed analysis reveals that the version of this scheme implemented by
Jiang and Shu [...] is, in general, only third-order accurate at critical points." One scheme, named. "Only"
gives `at_most` with tie T1b. "In general" is not a quantifier of this policy and is ignored.

```json
{"id": "henrick_aslam_powers_2005_mapped:03", "claims": [
 {"scope": "instance", "class_family": "weno", "instance_name": "weno_js",
  "class_params": {"time": "semi_discrete", "problem": "unspecified", "dimension": "unspecified"},
  "property": "order_of_accuracy",
  "property_params": {"order": 3, "bound": "at_most", "in": "unspecified", "norm": "unspecified", "region": "critical_points"},
  "quantifier": {"scheme": "single", "cfl": "not_applicable", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "none",
  "hypotheses": ["unstated:smoothness"], "alternative": [{"tie": "T1b"}], "sub_checks": []}]}
```

`jiang_shu_1995_weno:01`: "It was shown by Liu et al. that WENO schemes constructed from the r th order (in L1
norm) ENO schemes are (r+1) th order accurate." The attribution is stripped. The order is a symbol and r is free.
"In L1 norm" belongs to the ENO schemes, not to the predicate, so `norm` stays `unspecified`.

```json
{"id": "jiang_shu_1995_weno:01", "claims": [
 {"scope": "class", "class_family": "weno", "instance_name": null,
  "class_params": {"time": "semi_discrete", "problem": "unspecified", "dimension": "unspecified"},
  "property": "order_of_accuracy",
  "property_params": {"order": "r+1", "bound": "at_least", "in": "unspecified", "norm": "unspecified", "region": "unspecified"},
  "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "universal", "data": "universal"},
  "polarity": "positive", "direction": "none",
  "hypotheses": ["unstated:smoothness"], "alternative": [{"tie": "T1"}], "sub_checks": []}]}
```

### Rule 6. Ties

Where two readings are plausible, the reader does not choose by taste. The primary reading is fixed by the table,
and the other reading is always recorded, as a tie in `alternative` (sorted by tie; several may apply).

| tie | wording | primary reading (the claim as written) | other reading (recorded by the tie) |
|---|---|---|---|
| T1 | "p-th order" with a number or symbol | `bound: at_least` | `bound: exactly` |
| T1b | "only / just p-th order", "drops to p" | `bound: at_most` | `bound: exactly` |
| T2 | "conditionally stable (TVD, ...)" | holds below some bound: `cfl: existential_bound` | that, and also a second claim: the property fails for some time step (`cfl: some_value`, `polarity: negative`) |
| T3 | free or fixed symbol not settled (rule 2.5) | scope `class` | scope `instance` |
| T5 | construction sentence with no universal word (rule 1.1) | `scheme: existential` over the family named in the sentence | `scheme: universal` over the schemes the `scheme` field defines |
| `unlisted` | any other pair of plausible readings | the weaker claim that the text certainly makes | `{"tie": "unlisted", "changes": {<field path>: <value>}}` |

**Bias, stated plainly.** In T1, T1b, T2, T5 and every `unlisted` tie the primary reading is the weaker claim that
the text certainly makes. A weaker claim is true more often, so these ties bias the readings toward TRUE. T3 goes
the other way: the class reading is the stronger one, so it biases toward FALSE; we chose it because rule 2.2
forbids reading a class sentence as an instance. The generic of rule 1.1 ("WENO schemes are ...") is read as
universal with no tie recorded, which is also the stronger reading. Any score computed from these readings should
be reported with the number of claims carrying each tie.

6.1 **Two ties are fixed by a test.** T3 is recorded exactly when rule 2.7 says so. The `unlisted` tie for bare
"conservation laws" is recorded exactly when rule 2.11 says so, with the `changes` object printed there.

Worked examples.

`mfa_oslo_notes:04`: "The upwind scheme is thus conditionally stable." Tie T2. Two earlier readers split on exactly
this wording in `barsukow_uzh_notes:01`: one read "stable under the bound", the other added "and not stable
without one".

```json
{"id": "mfa_oslo_notes:04", "claims": [
 {"scope": "instance", "class_family": "linear_scheme", "instance_name": "upwind",
  "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1},
  "property": "stability", "property_params": {"sense": "unspecified"},
  "quantifier": {"scheme": "single", "cfl": "existential_bound", "params": "none", "data": "universal"},
  "polarity": "positive", "direction": "sufficient",
  "hypotheses": ["cfl_some"], "alternative": [{"tie": "T2"}], "sub_checks": []}]}
```

`barsukow_uzh_notes:13` (rule 2) carries T1 on its order claim: "second-order accurate" is read as at least 2, and
exactly 2 is the recorded other reading. `zhang_shu_2010_maxprinciple:01` (rule 1) carries T5.

### Rule 7. Reason codes

One closed list. The first three are the only values of an item's `reason`; the reader uses the first that applies,
in this order, and writes in `note` what was unreadable, unresolved or vague. The last two are never written by a
reader: layer B assigns them to a claim.

| code | layer | definition | example |
|---|---|---|---|
| `illegible` | A | The subject or the predicate of the sentence itself cannot be read in the item. | "Moreover, the entropy aps in this case at a rate governed by the cell estimate (5.13a) ..." (a v1 skipped sentence: the verb is OCR damage) |
| `unresolved-reference` | A | The subject or the asserted property is given only by a reference that neither the `scheme` nor the `hypotheses` field resolves. | `zhang_shu_2010_maxprinciple:15`: "The result is also valid for any passive convection equation with divergence-free velocity coefficients." (the item does not say which result) |
| `not-checkable` | A | No (subject, predicate) pair survives step 4: the sentence has no determinate mathematical content (evaluative or comparative wording, a report of numerical experiments, a hedge, a description of the construction). | `borges_costa_don_2006_wenoz:03`: "A set of new smoothness indicators was devised, resulting in a less dissipative approximation near discontinuities."; `zhang_shu_2010_maxprinciple:16`: "We clearly observe strict maximum principle preserving in all these tests." |
| `class_kind_missing` | B | The claim has scope `class` and the lookup has no kind for its form. | a class claim with `direction: equivalent`, such as `barsukow_uzh_notes:14` above (the lookup accepts no equivalence) |
| `claim-kind-missing` | B | The claim has scope `instance` and the lookup has no kind for its form. | an instance claim with an `other:` property |

`illegible`, `not-checkable` and `claim-kind-missing` are the codes of the v1/v2 taxonomy
(`benchmark/outside/README.md`), with `illegible` and `not-checkable` narrowed: under the old taxonomy a sentence
with an illegible condition, or with an existential wording, got a reason code; here it gets a form.
`unresolved-reference` and `class_kind_missing` are new. The other old codes are not used by this policy:
`scheme-class` is now `scope: class`; `multi-d`, `system`, `time-stepping`, `reconstruction` and
`variable-coefficients` described what the checker could not hold and are now plain values of `class_family` and
`class_params`; `family_unspecified` and `not-expressible` belong to the later step that writes a spec and fixes a
truth value, which this policy does not cover.

7.1 **Part of the sentence unresolved.** Step 2 stops the reading with `unresolved-reference` only when every
(subject, predicate) pair of the sentence depends on an unresolved reference. If one pair is resolved, the pairs
whose predicate is an unresolved reference are dropped in step 4 like N1-N5 and named in the `note`.

7.2 **A field that points to another item.** "As item 01", "as in item 03", "(item 04)": the reader reads the
`scheme` field of that item as if it were printed here. The other item's sentence and its `hypotheses` field are
not used.

7.3 **What resolves a reference to a property.** "This property", "the result", "the stability properties", "the
above estimate" are resolved only if the `scheme` or `hypotheses` field of the item repeats that noun or its
equation number and says what it is ("TVD means (4.58): ...", "maximum principle (5.4): ..."). A field that
mentions properties while stating conditions does not resolve the reference.

7.4 **N1 and N4, sharpened.** A comparative is kept, with property `coefficient_condition`, when it compares a
named coefficient of the subject (weights, viscosity, a coefficient letter) with that of another scheme or with a
number ("contains more viscosity than", "assigns larger weights than"). A comparative of behaviour or quality
with no number is N1 ("less dissipative", "less restrictive", "better resolution"). A prescription ("should be of
the form", "should be chosen as") is N4.

## 6. Layer B

`benchmark/reading_layer_b.py` takes a layer-A claim and returns
`{"kind": <claim kind>, "negated": <bool>, "params": {...}, "claimkinds_sha256": <hash>, "rule": <row id>}` or
`{"kind": "class_kind_missing" | "claim-kind-missing", "why": ..., "claimkinds_sha256": <hash>}`. It reads only the
fields of the claim, through a fixed table of rows; the hash is that of `physverify/claimkinds.py` when the table
was last checked against it. It runs no checker. The table of (scope, family, property) triples without a kind,
the gap table, is computed from layer A by the same script. Layer B never edits layer A. A kind found by layer B
is a candidate, not a verdict: a spec still has to be written and checked.

## 7. Judgement calls, and what we rejected

1. **Families are structural; behaviour is a premise.** "SSP Runge-Kutta methods" is `runge_kutta` with
   `premise:ssp`, not a family of its own. Rejected: behavioural families (SSP Runge-Kutta, monotone schemes, TVD
   schemes), because then "a monotone scheme is TVD" has two equally good subjects.
2. **The sentence's own syntax decides which side is the property** (rules 1.2, 4.2). "There is no m-th order SSP method
   with non-negative β" denies the coefficient condition of SSP methods. Rejected: a logical normal form (always
   put the behavioural predicate in `property`, contrapose if needed), because readers would have to agree on the
   contrapositive.
3. **Wording decides between `order_of_accuracy` and `convergence_rate`** (rule 5.1). Rejected: what the source's
   analysis actually bounds, which the reader would have to judge. The cost: a source that writes "fifth-order
   convergence" for a truncation analysis is recorded as a rate.
4. **Bare "p-th order" is `at_least`** (T1). Rejected: `exactly`. This biases toward TRUE (rule 6).
5. **Bare "stable" with no time-step condition is `unstated`, flagged, not completed** (rules 1.4, 3.3). Rejected:
   the v2 convention (supply the standing CFL condition of the field) and the v1 convention (read it as "for every
   time step"). Layer A takes neither side.
6. **Conditions in the item's `hypotheses` field are not read into the sentence** (rule 3.2). Rejected: recording
   them, which would make the reading depend on how much the collector copied.
7. **Generic subjects are universal, with no tie** (rule 1.1). Rejected: recording an existential alternative for
   every bare plural. In abstracts this over-reads loose wording ("WENO schemes are fifth order"); the bias is
   toward FALSE.
8. **A construction sentence is existential** (T5). Rejected: universal over the schemes the paper defines, kept
   as the recorded alternative. Bias toward TRUE.
9. **A free scheme parameter makes a class; free problem data do not** (rule 2.1). Rejected: counting "for every
   flux f" as a class, which would leave almost no instances.
10. **One tag per hypothesis type, without its content** (4.4). Rejected: free-text hypotheses, which two readers
    never write identically. The cost: the form does not say which bound a `cfl_bound` is; the `quote` field may.
11. **`sub_checks` only when the sentence names a member** (rule 2.6). Rejected: letting the reader propose
    instances, which is a choice and not a reading.
12. **Tag vocabularies are drawn from the v1 and v2 sentences.** Sentences from other sub-fields will hit
    `other:` more often. That is a measured limit of the vocabulary, not a reading error.

Items 13 to 31 were added in the one revision that followed the first agreement measurement. Each is our choice.
None was chosen by which reading was more frequent, or by what a later step can use.

13. **Construction verbs are a closed list** (rule 1.7). Rejected: letting "leads to", "gives" or "yields" count
    as construction wording, because then the reader decides by feel whether a sentence announces a construction.
14. **A construction sentence takes its family and class parameters from the sentence alone** (rule 1.7), as the
    first version's printed example already did. Rejected: filling them from the `scheme` field, which describes
    the schemes the paper builds and not the family the sentence names.
15. **One `quantifier.params` per subject, from letters printed in the sentence** (rule 1.8). Rejected: one value
    per predicate, which gives two claims about one class two different quantifiers over that class.
16. **Where a condition stands decides which predicates it covers** (rule 1.9). Rejected: asking which predicates
    the condition is needed for, which is a judgement about the mathematics.
17. **"The optimal method, with coefficient c" is two claims** (rule 1.10). Rejected: one `optimal_in_class`
    claim, which drops a printed number.
18. **T3 only when neither a free element nor a fixed scheme can be quoted** (rule 2.7). This keeps the meaning of
    rule 2.5 and makes "leave open" a test of what is printed. Rejected: T3 on every class claim whose subject is
    a singular definite phrase, which contradicts two printed examples of the first version.
19. **A family fits by a printed mark, and a scheme built on an ENO reconstruction is `eno`** (rule 2.8), because
    rule 2.3 takes the first family that fits. Rejected: the family of the form the scheme is written in
    (`conservative_scheme`), which ignores the order of the list.
20. **Named schemes joined by "or" are read one by one; "DG or finite volume" is two claims** (rule 2.9), as
    step 4 already does for subjects of different families. Rejected: one class claim over the listed names, and
    one base for both, because each reads a class into the sentence that it does not print.
21. **Several problems give several claims** (rule 2.9). Rejected: keeping the first problem only.
22. **`time` is what is printed, or what a name of 4.2 fixes by definition, else `unspecified`** (rule 2.10).
    The names are there because a printed example of the first version reads "the upwind scheme" as explicit.
    Rejected: `explicit` for an unnamed "numerical method", and `semi_discrete` for a reconstruction or a flux,
    because both add what the item does not print.
23. **Bare "conservation laws" is read as scalar, with the system reading recorded as a tie** (rule 2.11). This
    is the principle of rule 6: the scalar claim is the weaker one the text certainly makes. Rejected: the system
    reading as primary. The bias is toward TRUE.
24. **`problem` and `dimension` come from the sentence and the `scheme` field only** (rule 2.11). Rejected: the
    `hypotheses` field as a source, which makes the reading depend on how much the collector copied (as item 6).
    One printed example of the first version does not follow this, and the rule says so.
25. **A resolved reference brings the scheme, not its attributes** (rule 2.12), as rules 2.4 and 3.2 already say.
    Rejected: copying the attributes of the referent, for the reason of item 6.
26. **"If forward Euler is TVD / strongly stable" is `premise:ssp`** (rule 3.4), because 4.3 selects a row by
    wording and family. Rejected: `premise:tvd` or `premise:stability`, which make the reader decide which
    stability the spatial operator has.
27. **An order word with no number is dropped** (rule 5.6), by rule 5.5 and N5. Rejected: a form with a made-up
    order word or an `other:` property, which two readers do not write alike.
28. **A row of 4.3 needs its word in the sentence** (rule 5.7). Rejected: choosing the row from what a symbol
    means in the `scheme` field.
29. **A partly unresolved sentence keeps its resolved claims** (rule 7.1). Rejected: a reason code for the whole
    item, which drops content the sentence states. **A property reference is resolved only by a field that names
    it** (rule 7.3). Rejected: resolving it from properties the fields mention in passing.
30. **A pointer to another item is followed to that item's `scheme` field and no further** (rule 7.2). Rejected:
    not following it (the scheme is then unknown), and following it to the other item's sentence (the reading of
    one item then depends on the reading of another).
31. **A comparative of a named coefficient is kept; a comparative of behaviour is dropped; a prescription is
    N4** (rule 7.4). The first follows the wording 4.3 already lists for `coefficient_condition`. Rejected:
    dropping every comparative that prints no number. Mesh words and numbered conditions (rules 3.5, 3.6) follow
    rule 3.1: what the sentence states is tagged. Rejected: leaving a mesh type untagged as part of the subject.

## Appendix

The evidence for these rules, a table of how the v1 and v2 readings handled each of the seven decisions and where
they disagreed with each other, is in `benchmark/READING_POLICY_EVIDENCE.md`, together with the layer-B table. It is
a separate file because it quotes earlier readings and names claim kinds, which a layer-A reader must not see.
