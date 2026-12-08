# Design note: claims about a family of methods (round 6 input)

Status: design note for discussion. It is **not** a preregistration entry and pins nothing. Nothing was built or run
for it. Sources read: the round 5 stage B report (`benchmark/claims_r5/REPORT_R5_STAGE_B.{json,md}`), the run records
(`benchmark/claims_r5/runs/stage_b_20261208/state.json`, `run.log`), the adapter queue and manifest
(`benchmark/adapters_r5/QUEUE.json`, `manifest_r5.json`), the adapter resolutions
(`benchmark/adapters_r5/adapters/<key>/attempt1/resolution.json`), the resolved claim records (loaded with
`run_r5.load_repos` + `resolve.resolve_repo`, the same way the report loads them), the round 5 docs bundles
(`benchmark/claims_r5/docs/`), and the upstream clones already cached by round 5 (`/tmp/harvest/clones/`, each at
the commit the manifest records: Trixi.jl `bf8b8f7`, ClimaTimeSteppers.jl `70702b2`, moose `3ecc5d2`).

Labels used below:
- **[proved]**: a mathematical statement with its proof given or cited here.
- **[design]**: a choice the team made. It can be changed; it is not a fact.
- **[record]**: read from a committed round 5 record (path given).
- **[upstream]**: read from an upstream file at the recorded commit (path:line given). The round 5 claim writers did
  not necessarily see it.

## 1. Where this comes from

Round 5 stage B left 16 of 23 in-domain claims NOT REACHED, all with cause `NOT REACHED (resolution)` [record:
`REPORT_R5_STAGE_B.json`, per-repository `not_reached_causes`]. They sit on 9 keys:

| repository | keys | claims | adapter's reason, short form |
|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 1 (`ExplicitAlgorithm`) | 3 | the function string names no tableau |
| idaholab/moose | 1 (`ExplicitSSPRungeKutta`) | 3 | `order` is a required parameter with no default |
| trixi-framework/Trixi.jl | 3 (`PairedExplicitRK2/3/4`) | 3 | stage count and coefficients (or a spectrum) are required |
| mberto79/XCALibre.jl | 4 (`RK2..RK5`) | 7 | the step has no injectable right-hand side |

The first three rows (5 keys, 9 claims) are the subject of this note: in each, the function string names something
the adapter could not turn into one tableau without choosing a member. The XCALibre row (4 keys, 7 claims) is a
different problem. Each of its resolutions says the step is wired to the compressible finite-volume residual
(`compute_residuals!`, `Solvers_4_Godunov.jl:1338`) and has no right-hand-side argument to inject a test ODE into
[record: `benchmark/adapters_r5/adapters/mberto79__XCALibre.jl__RK*/attempt1/resolution.json`]. Choosing a member does
not help there, so it is out of scope here.

## 2. The rule

### 2.1 What a family claim is [design]

A family claim is

    Claim( for all p in P :  method(p) has property )

where `method(p)` is the method the code builds for parameter value p and `property` is the documented property (here
always "has order q"). **P is read from the docs text and is never chosen by us.** The grade of the final verdict says
how the quantifier was discharged: a claim checked on 3 of 3 listed members and a claim checked on 3 sampled values
of a continuous parameter can both come out ACCEPTED, but they do not carry the same grade.

### 2.2 Cases

**(a) P is a finite list or integer range in the docs** ("orders 1, 2, and 3", "stages 2..5"). [design] Enumerate P;
run one probe per member; the family claim holds iff every member passes. Each member's probe is a separate claim
record with its own verdict, so a failing member is reported by name.
*Evidence standard:* exactly the per-member standard we already use (certified order on the probed tableau). For the
family the result is "k of n members pass", and only "n of n" counts as the claim holding.

**(b) P is a continuous parameter** (theta in [0, 1] and the like). Three grades, strongest first:

1. **Symbolic** [design, method; the logic is standard]. The tableau is built symbolically in p and the order
   conditions are checked symbolically (each residual simplifies to the zero rational function on P minus its
   poles). *Evidence standard:* a proof, given the tableau we read is the one the code runs.
2. **Exact probes with a cited degree bound** [the bound is proved in section 3; using it is a design choice].
   Every tableau entry is written over a common denominator Q(p) as N_k(p)/Q(p); the degrees deg N_k and deg Q are
   read from the source and cited file:line. Then D = n * max(deg N_k, deg Q) bounds the degree of
   Q(p)^n * (residual) for each rooted tree with n nodes, and D+1 distinct exact (rational) probe points decide
   "the residual vanishes for every p" on P. Roots of Q are taken out of P explicitly, and probe points are chosen
   away from them. *Evidence standard:* a proof **conditional on the degree reading**; the report says so in those
   words and gives the file:line the degrees came from. If the degree reading is wrong, the result is void, not
   weakened.
3. **Sampled** [design]. A preregistered grid (both endpoints plus interior points), in float or exact arithmetic.
   *Evidence standard:* "tested on k of m values". It never says "holds for all p", whatever k is.

**(c) The docs name the family but give no values.** [design] Under-specified: its own bucket, counted separately from
NOT REACHED and from every verdict. We do not invent P, and we do not fall back to the code's default (that is (d)).

**(d) The default member.** [design] The member the code builds when the user sets nothing is a separate claim
Claim(method(p_default) has property), handled as the existing DEFAULT-CONFIG claims are. It does not discharge the
family claim, and the family claim does not discharge it.

**(e) The member depends on user data as well as on p** (for example coefficients optimised against a spectrum the
user supplies). [design] If the docs or an example name concrete data (a test case, a mesh, a spectrum), the claim is
taken to be about that data, and it is handled as (a) with the named (p, data) pairs as P. If no data are named, the
claim goes in the under-specified bucket (c).

### 2.3 Gaps in the rule that the 9 claims expose [design, open]

- **Open integer ranges.** Two of the Trixi docs lines say "at least two stages" / "at least five stages". That is an
  integer range with no upper end, so (a) cannot enumerate it. Nothing in 2.2 covers it. Options: treat it as (c);
  or sample it as in (b)3 ("tested on k of m stage counts"); or take the upper end from the code if the code has one.
  We have not decided.
- **Several parameters at once.** The PERK constructors take a stage count, data and continuous knobs (`bS`, `cS`,
  `cS2`, `cS3`). The rule treats each quantifier the same way, but we have not said how the grades combine when one
  dimension is (a) and another is (c). Our working reading: the claim's grade is the weakest grade among its
  dimensions, and an un-ranged continuous knob with a default is handled by (d) for its default value only.
- **What counts as "an example".** Round 5's docs bundles leave out `examples/` (the bundle rule excludes test,
  example and benchmark paths [record: `benchmark/claims_r5/docs/trixi-framework__Trixi.jl/MANIFEST.json`, `rules`]).
  Case (e) says "the docs or an example". For PERK4 this decides the case (section 4.3).

## 3. The degree bound [proved]

**Setting.** An explicit s-stage Runge-Kutta tableau (A, b, c) whose entries are rational functions of one parameter
p. Let Q(p) be a common denominator (the lcm of the entries' denominators), and write every entry as
e_k(p) = N_k(p)/Q(p) with N_k a polynomial. Let m = max(max_k deg N_k, deg Q).

**Claim.** For a rooted tree t with n nodes, with elementary weight Phi(t) and density gamma(t), the polynomial
R_t(p) := Q(p)^n * (Phi(t)(p) - 1/gamma(t)) has degree at most n*m.

**Proof.** Phi(t) = sum over labellings of b_i times one a_jk per edge. A tree with n nodes has n-1 edges, so every term
is a product of exactly n entries (one b, n-1 a's) [the standard elementary-weight formula, e.g. Hairer, Norsett and Wanner, *Solving ODEs I*, ch. II].
Each term is (product of n numerators)/Q^n, so Q^n * Phi(t) is a sum of products of n polynomials of degree <= m,
of degree <= n*m. Q^n/gamma(t) has degree n*deg Q <= n*m. Their difference has degree <= n*m. QED.

**Corollary.** Let P be an interval (or any infinite set), with the roots of Q removed. If R_t vanishes at D+1 distinct
points of P, with D = n*m, then R_t is the zero polynomial (a nonzero polynomial of degree <= D has at most D roots),
so Phi(t)(p) = 1/gamma(t) for every p in P where Q(p) != 0. Checking every tree with n <= q this way decides
"order >= q for every p in P" with D = q*m and q*m + 1 points (the largest tree sets the count; the same points serve
for all smaller trees). If some R_t is not identically zero, it has at most D roots, so the order condition fails for
all but finitely many p in P, and "for all p in P" is false.

**Remarks.**
- Using the abscissae c in the order conditions (instead of row sums of A) needs the extra condition
  c_i = sum_j a_ij for the non-autonomous check. Its residual times Q is a polynomial of degree <= m, so the bound
  above covers it.
- The probes must be exact: the tableau has to be built with rational p (or recovered from the step exactly). If the
  code only builds it in floating point, the result is grade (b)3 at best. [design]
- k parameters: a polynomial of degree <= D in each variable that vanishes on a product grid S_1 x ... x S_k with
  |S_i| = D+1 is zero (induction on k, using the one-variable fact for each coefficient). So (D+1)^k exact probes.
  [proved; not needed by any of the 9 claims]

**Worked example.** The one-parameter 2-stage explicit RK2 family, theta != 0:

    c = (0, theta),   a21 = theta,   b = (1 - 1/(2 theta), 1/(2 theta)).

Denominators: 1 (for a21, c2) and 2*theta (for b1, b2). Q(theta) = 2*theta, deg Q = 1. Numerators over Q:

| entry | value | N_k over Q = 2 theta | deg N_k |
|---|---|---|---|
| a21 | theta | 2 theta^2 | 2 |
| b1 | 1 - 1/(2 theta) | 2 theta - 1 | 1 |
| b2 | 1/(2 theta) | 1 | 0 |
| c2 | theta | 2 theta^2 | 2 |

So m = max(2, 1) = 2. The claim "order 2 for every theta != 0" needs the trees with n <= 2: D = 2*2 = 4, so 5 exact
probe points, none of them at theta = 0 (the pole).

By hand, to show the polynomials really vanish identically:
- n = 1, Phi = b1 + b2, gamma = 1: Q * (b1 + b2 - 1) = (2 theta - 1) + 1 - 2 theta = 0.
- n = 2, Phi = sum b_i a_ij = b2 a21, gamma = 2: Q^2 * (b2 a21 - 1/2) = 1 * 2 theta^2 - (2 theta)^2 / 2 = 0.
- Non-autonomous row-sum condition: c2 - a21 = 0 identically.

Both residual polynomials are identically zero, so 5 points would find zero at every point, and the conclusion
"order >= 2 for all theta != 0" holds, conditional only on having read the four entries correctly. For contrast, the
n = 3 tree [[tau]] (chain) has Phi = sum b_i a_ij a_jk = 0 (a 2-stage explicit method has no path of length 2),
so Q^3 * (0 - 1/6) = -(8/6) theta^3: not identically zero, nonzero at every probe point with theta != 0, and order 3
fails for every theta. The bound for n = 3 is D = 6, so 7 points would have been used.

## 4. The 9 family claims

Claim ids are the report's `<repo>#<index>` keys; the key-to-claims map is `benchmark/adapters_r5/QUEUE.json`. Quotes
are copied from the claim records' `evidence` fields unless marked [upstream].

### 4.1 ClimaTimeSteppers.jl, key `CliMA__ClimaTimeSteppers.jl__ExplicitAlgorithm__ae2c32e955` (3 claims)

Resolution [record]: "step needs a method/order the function string does not name: ExplicitAlgorithm has only the
constructors ExplicitAlgorithm(tableau::ExplicitTableau, constraint) and ExplicitAlgorithm(name::ERKAlgorithmName,
constraint) (src/solvers/explicit_tableaus.jl:58, :66); the tableau/name argument is required and has no default
[...] Choosing e.g. RK4(), SSP22Heuns() or SSP33ShuOsher() would be choosing a method the string does not name."

Common evidence for all three (writer A only, single-writer claims): `docs/src/api/ode_solvers.md` 835-838 "An
explicit Runge-Kutta algorithm. Shorthand for an [`IMEXAlgorithm`](@ref)" and 810-812 "Explicit Runge-Kutta methods
for non-stiff problems."

| claim | `scheme` field | order | member quote (`ode_solvers.md`) |
|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#42 | SSP22Heuns | 2 | 852-855: "An SSPRK algorithm from [SO1988](@cite), with 2 stages and 2nd order accuracy." |
| CliMA/ClimaTimeSteppers.jl#43 | SSP33ShuOsher | 3 | 860-863: "An SSPRK algorithm from [SO1988](@cite), with 3 stages and 3rd order accuracy." |
| CliMA/ClimaTimeSteppers.jl#44 | RK4 | 4 | 868-871: "The RK4 algorithm from [SM2003](@cite), a Runge-Kutta method with 4 stages and 4th order accuracy." |

**What P the docs give.** Each claim record already names its member in its `scheme` field, with a docs quote for it.
The bundled docs section "Explicit Algorithms" lists exactly these three names (`ode_solvers.md` 810-871), though the
`ExplicitAlgorithm` docstring itself says only "`name`: an algorithm name such as `SSP33ShuOsher()` or `RK4()`"
(line 842), which is an illustration, not a closed list.

**Case: (a), with one member per claim.** P for #42 is {SSP22Heuns}, for #43 {SSP33ShuOsher}, for #44 {RK4}; together
they are the three-member list of the "Explicit Algorithms" section. The probe is `ExplicitAlgorithm(SSP22Heuns())`
etc. These are not open families in the records: the member is fixed by each claim. The claims were not reached
because the round 5 queue keyed them by the function string `ExplicitAlgorithm` alone, and the adapter session saw
the string, not the claim's `scheme`.

Also relevant:
- (d): `ExplicitAlgorithm(name, constraint = default_constraint(name))` [upstream:
  `src/solvers/explicit_tableaus.jl:66`], with `default_constraint(::SSPRKAlgorithmName) = SSP()` (`:82`). The
  constraint is a second argument with a default; its default member is a DEFAULT-CONFIG claim, not this one.
- The same three names are claims #79, #80, #81 on their own keys (`SSP22Heuns`, `SSP33ShuOsher`, `RK4`), all
  ACCEPTED in round 5 [record: report rows]. #42-#44 differ in the call path (through `ExplicitAlgorithm`), so they
  are not redundant, but we expect the same tableaux.

### 4.2 moose, key `idaholab__moose__ExplicitSSPRungeKutta__d106ffcff3` (3 claims)

Resolution call path [record]: `framework/src/timeintegrators/ExplicitSSPRungeKutta.C:26`
"params.addRequiredParam<MooseEnum>("order", ...): required, no default"; `:40` "constructor: _n_stages = _order;
tableau chosen by order at lines 42-61".

All three claims are both-writer claims with the same evidence: `framework/doc/content/source/timeintegrators/
ExplicitSSPRungeKutta.md` lines 5-7: "This time integrator includes explicit Strong Stability Preserving (SSP)
Runge-Kutta time integration methods, of orders 1, 2, and 3", and line 39: "Respectively, the tables for the methods
of orders 1, 2, and 3 are as follows:".

| claim | order field | member |
|---|---|---|
| idaholab/moose#11 | 1 | order = 1 |
| idaholab/moose#12 | 2 | order = 2 |
| idaholab/moose#13 | 3 | order = 3 |

**What P the docs give:** "of orders 1, 2, and 3", an explicit list. The code's enum agrees [upstream:
`ExplicitSSPRungeKutta.C:25`, `MooseEnum orders("1=1 2 3");`].

**Case: (a).** P = {1, 2, 3}; the writers already split the family claim into one claim per member, so the three
claims are exactly the enumeration. Three probes, `order = 1`, `2`, `3`; the family holds iff all three pass. The docs
also print each member's tableau (lines 40-60), so each member can additionally be checked against the printed table.
There is no (d) claim: `order` is required and has no default.

**Caveat, not a case question.** The resolution cites a `.C` file. Under the round 5 language rule (s15
CLARIFICATION, LANGUAGE) a claim whose resolution cites a compiled file is OUT OF DOMAIN 'compiled'; that rule did
not fire here only because the key's status was NOT REACHED, not `NO ADAPTER: compiled` [record:
`run_r5.adapter_compiled_keys`, which needs both]. The other 7 moose keys were reclassified that way. If round 6
enumerates P for this key, the likely outcome is that these 3 claims move to OUT OF DOMAIN compiled, not to a verdict.
Resolving the quantifier does not by itself get them a probe.

### 4.3 Trixi.jl, keys `Trixi-PairedExplicitRK2/3/4` (1 claim each)

Resolutions [record]: for each, the constructors require `num_stages` and either a coefficient file or
`(tspan, semi)` / `(tspan, eig_vals)`; e.g. PERK2: "constructor PairedExplicitRK2(num_stages, tspan, eig_vals; ...) -
num_stages and eigenvalues have no default; coefficients from stability-polynomial optimization"
(`methods_PERK2.jl:177`).

All three are both-writer claims. The bundled docs page is `docs/src/time_integration.md`.

**trixi-framework/Trixi.jl#0 (PERK2, order 2).**
- Docs wording: line 218 "[`Trixi.PairedExplicitRK2`](@ref): Second-order PERK method with at least two stages."
- Also in the record (writer A, B): line 163 "# Construct second order-explicit Runge-Kutta method with 6 stages for
  given simulation setup (`semi`)"; line 165 "ode_algorithm = Trixi.PairedExplicitRK2(6, tspan, semi)".
- P from the docs: stage count "at least two stages" (open range), plus the data `semi` the coefficients are optimised
  against. The tutorial on the same page names that data concretely (lines 98-118 and 144): `StructuredMesh` with
  100 cells on [0, 1], periodic; `LinearScalarAdvectionEquation1D(1.0)`; `initial_condition_convergence_test`;
  `DGSEM(polydeg = 3, surface_flux = flux_lax_friedrichs)`; `tspan = (0.0, 1.0)`.
- **Case: (e) with data named, handled as (a).** P = {(S = 6, the tutorial `semi`, tspan = (0.0, 1.0))}: one member.
  The "at least two stages" part, over all S >= 2 and all data, is not discharged by this; it is an open range
  (section 2.3) and has no data, so on its own it would be (c).
- Also: `bS` and `cS` are continuous keyword arguments, "Default is `1.0`" and "Default is `0.5`" [upstream:
  `methods_PERK2.jl:128-131`; the PERK docstrings were in the bundle manifest's `dropped_for_cap` list, so the writers
  did not see them]. The docs give no range for them, so the default (bS, cS) = (1.0, 0.5) is a (d) claim and the
  continuous family over them is (c).

**trixi-framework/Trixi.jl#1 (PERK3, order 3).**
- Docs wording: line 219 "[`Trixi.PairedExplicitRK3`](@ref): Third-order PERK method with at least three stages."
- Also in the record: line 191 "# Construct third-order paired-explicit Runge-Kutta method with 8 stages for given
  simulation setup."; line 192 "ode_algorithm = Trixi.PairedExplicitRK3(8, tspan, semi)". Line 191 is in the same
  `@example PERK-example-1` block as the PERK2 tutorial, so `semi` and `tspan` are the tutorial's.
- **Case: (e) with data named, handled as (a).** P = {(S = 8, the tutorial `semi`, tspan = (0.0, 1.0))}: one member.
  The open "at least three stages" remainder is as for PERK2.
- Also: `cS2 = 1.0` appears in the bundled docs (lines 209-210, the coefficient-file constructor signature) and in the
  docstring ("Default is `1.0`", [upstream] `methods_PERK3.jl:132-133`). No range is given: (d) for cS2 = 1.0.

**trixi-framework/Trixi.jl#2 (PERK4, order 4).** **Needs docs read (scope decision).**
- Docs wording: line 220 "[`Trixi.PairedExplicitRK4`](@ref): Fourth-order PERK method with at least five stages."
- The record quotes nothing else that fixes a member: line 79 (the PERK class) and line 80 (the reference). The bundled
  docs page has no PERK4 example.
- The docstring names no data either: "optimized for a certain simulation setup (PDE, IC & BCs, Riemann Solver, DG
  Solver)" [upstream: `methods_PERK4.jl:110`]; it has `cS3`, "Default is `1.0`" (`:129-130`).
- The repository's `examples/` directory, which the round 5 bundle rule excludes, does name data [upstream]:
  `examples/tree_1d_dgsem/elixir_hypdiff_nonperiodic_perk4.jl:47` "ode_algorithm = Trixi.PairedExplicitRK4(11, tspan,
  semi)", and `examples/structured_2d_dgsem/elixir_euler_vortex_perk4.jl:105` (from a coefficient file).
- **Case: depends on an open question.** If "docs" means the round 5 bundle, the case is (e) with no data named,
  so it goes in the under-specified bucket (c). If repository examples count as "an example" in rule (e), it is
  (e)→(a) with P = {(S = 11, that elixir's `semi` and `tspan`)} (and possibly the coefficient-file example). We count
  it as (c) below, because that is what the records support, and mark it **needs docs read**.
- For consistency: `examples/` also has PERK2 (`elixir_advection_perk2.jl:66`, `..._optimal_cfl.jl:63`, both S = 6)
  and PERK3 (`elixir_burgers_perk3.jl:53`, S = 8). If examples count, P for #0 and #1 grows by those members.

## 5. Summary table and tally

| claim | key (short) | case | P |
|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#42 | ExplicitAlgorithm | (a), one member | {SSP22Heuns} |
| CliMA/ClimaTimeSteppers.jl#43 | ExplicitAlgorithm | (a), one member | {SSP33ShuOsher} |
| CliMA/ClimaTimeSteppers.jl#44 | ExplicitAlgorithm | (a), one member | {RK4} |
| idaholab/moose#11 | ExplicitSSPRungeKutta | (a) | {order 1} of {1, 2, 3} |
| idaholab/moose#12 | ExplicitSSPRungeKutta | (a) | {order 2} of {1, 2, 3} |
| idaholab/moose#13 | ExplicitSSPRungeKutta | (a) | {order 3} of {1, 2, 3} |
| trixi-framework/Trixi.jl#0 | PairedExplicitRK2 | (e) data named → (a) | {(S = 6, docs tutorial semi, tspan (0, 1))} |
| trixi-framework/Trixi.jl#1 | PairedExplicitRK3 | (e) data named → (a) | {(S = 8, docs tutorial semi, tspan (0, 1))} |
| trixi-framework/Trixi.jl#2 | PairedExplicitRK4 | (e) no data → (c); needs docs read | none in the bundled docs |

Tally (9 claims, 5 keys):
- (a), P listed in the docs or fixed by the claim: 6 of 9 claims (2 keys).
- (e) with data named, handled as (a): 2 of 9 claims (2 keys).
- (e) with no data named, in the under-specified bucket (c): 1 of 9 claims (1 key), marked needs docs read.
- (b) continuous: 0 of 9 claims as written. The continuous knobs (Trixi `bS`, `cS`, `cS2`, `cS3`) are not the
  subject of any of the 9 claims; their defaults give (d) claims that round 5 did not have.
- (c) as written (family named, no values at all): 0 of 9 claims beyond the PERK4 claim above.
- (d): no claim among the 9 is a default-member claim. New (d) candidates: 1 key in CTS (the `constraint` default)
  and 3 keys in Trixi (the knob defaults).

In total 8 of 9 claims would have a finite P we can enumerate, with 1 member per claim, 8 probes in total. For the
3 moose claims, enumerating probably leads to OUT OF DOMAIN compiled rather than a verdict (section 4.2).

## 6. Where the records disagree with our prior guess

Our guess was: the 3 PERK claims are (e) with no data named; CTS ExplicitAlgorithm and moose SSP are (a). The records
win:
- **PERK2 and PERK3 (2 claims): wrong.** The bundled docs page names concrete data for both: the tutorial
  `semi`, with S = 6 and S = 8. Both claim records quote those lines (163/165 and 191/192). They are (e) with data
  named, handled as (a). Only PERK4 (1 claim) matches the guess, and even that depends on whether `examples/` counts.
- **CTS ExplicitAlgorithm (3 claims): right case, wrong picture.** They are (a), but they are not family claims
  in any real sense: each claim record already fixes its member (`scheme` = SSP22Heuns / SSP33ShuOsher / RK4). The
  round 5 failure came from the queue grouping three member claims under one function string and giving the adapter
  only that string. The fix is to pass the claim's `scheme` to the adapter session, not new quantifier logic.
- **moose (3 claims): right**, P = {1, 2, 3} from "of orders 1, 2, and 3". But see the compiled-language caveat in
  4.2: these claims are probably out of domain once reached.

## 7. Open questions for the team

1. Does "an example" in rule (e) include the repository's `examples/` directory, which the round 5 bundles
   exclude? This decides PERK4 (1 claim) and the size of P for PERK2 and PERK3.
2. Open integer ranges ("at least five stages"): (c), sampled with a "tested on k of m" label, or bounded from code?
3. Grade of a claim with several quantified dimensions: is the weakest-dimension reading (2.3) what we want?
4. For CTS, should the round 6 queue key on (function, scheme) so that member claims never reach an adapter as a
   bare family string?
5. For the PERK methods the data-dependent part is the optimised a-coefficients. It may be that the order conditions
   up to the claimed order involve only entries the code fixes independently of the data (for PERK2 the order 2
   conditions on b and c need bS * cS = 1/2, which the defaults satisfy). If so, a symbolic check over all data
   would be possible. **We have not checked this.** It is a conjecture, and it would need the non-autonomous
   row-sum condition, which does depend on the a-coefficients.
