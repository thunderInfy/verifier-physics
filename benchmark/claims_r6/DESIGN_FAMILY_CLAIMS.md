# Design note: claims about a family of methods (round 6 input)

Status: design note for discussion. It is **not** a preregistration entry and pins nothing. Nothing was built or run
for it. Section 7 records the team's decisions of 2026-12-08; they are design choices, not results. Sources read: the round 5 stage B report (`benchmark/claims_r5/REPORT_R5_STAGE_B.{json,md}`), the run records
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
- **[conjecture]**: a statement we have not checked.

## Bottom line

- 6 of 9 claims are reach failures. Each fixes a single member (CTS #42/#43/#44 through their `scheme` field, moose
  #11/#12/#13 through their order), so each is a plain Claim(method(p0)) with p0 fixed by the claim's text. They went
  unreached because the round 5 queue keyed them on the bare function name. [record]
- 2 of 9 claims are PERK claims whose data are named in the bundled docs (PERK2, PERK3). They are handled as (a), one
  member each. [design]
- 1 of 9 claims is under-specified: PERK4 (section 4.3). No docs line and no claim text links to an `examples/` file.
  [record, upstream]
- The "for all" machinery (section 2) applies to 0 of 9 claims. We keep the rule, because real "for all" claims will
  come up. [design]
- The round 6 reach gain comes from keying the queue on (function, scheme) and from a compiled-language pre-check
  before queueing, not from the quantifier work (section 7). [design] The pre-check will likely move the 3 moose claims
  to OUT OF DOMAIN compiled rather than to a verdict (section 4.2).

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
the adapter could not turn into one tableau without choosing a member. For 6 of the 9 claims the claim itself had
already chosen the member; only the key had lost it (section 4). The XCALibre row (4 keys, 7 claims) is a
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
claim goes in the under-specified bucket (c). What counts as "an example" is decision 7(i).

### 2.3 Gaps in the rule that the 9 claims exposed (now decided, section 7)

- **Open integer ranges.** Two of the Trixi docs lines say "at least two stages" / "at least five stages": an integer
  range with no upper end, so (a) cannot enumerate it. Decided: (c), no cutoff (7(ii)).
- **Several parameters at once.** The PERK constructors take a stage count, data and continuous knobs (`bS`, `cS`,
  `cS2`, `cS3`). Decided: product domain, weakest-coordinate grade, and the exact grade survives (7(iii)); un-ranged
  knobs are checked at their defaults only, as (d) (7(iv)).
- **What counts as "an example".** Round 5's docs bundles leave out `examples/` (the bundle rule excludes test,
  example and benchmark paths [record: `benchmark/claims_r5/docs/trixi-framework__Trixi.jl/MANIFEST.json`, `rules`]).
  Decided: only a linked `examples/` file counts (7(i)).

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
- k parameters: see decision 7(iii), which states and proves the product-grid version (prod(D_i + 1) exact probes).
  [proved there; not needed by any of the 9 claims]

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

## 4. The 9 claims (filed by round 5 under family-like keys)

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

**Case: single member fixed by the claim (no quantifier); unreached because of keying.** Each claim is
Claim(ExplicitAlgorithm(p0) has order q) with p0 = SSP22Heuns (#42), SSP33ShuOsher (#43), RK4 (#44), fixed by the
claim's `scheme` field. There is no "for all" in any of them. The probe is `ExplicitAlgorithm(SSP22Heuns())` etc.
The claims were not reached because the round 5 queue keyed them by the function string `ExplicitAlgorithm` alone,
and the adapter session saw the string, not the claim's `scheme` [record: `QUEUE.json` key and the resolution quoted
above]. Keying on (function, scheme) fixes this (decision in section 7).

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

**Case: single member fixed by the claim (no quantifier); unreached because of keying.** Each claim is about one
order: #11 is Claim(ExplicitSSPRungeKutta(order = 1) has order 1), and likewise #12 and #13 for orders 2 and 3. Three
probes, one per claim, each with its own verdict. A docs-level family claim "for all orders in {1, 2, 3}" would be
(a), but none of the 9 claims is that. The claims went unreached because the queue keyed all three on
`ExplicitSSPRungeKutta` alone, so the adapter session met a required `order` with no value. The docs also print each
member's tableau (lines 40-60), so each member can additionally be checked against the printed table. There is no (d)
claim: `order` is required and has no default.

**Caveat, not a case question.** The resolution cites a `.C` file. Under the round 5 language rule (s15
CLARIFICATION, LANGUAGE) a claim whose resolution cites a compiled file is OUT OF DOMAIN 'compiled'; that rule did
not fire here only because the key's status was NOT REACHED, not `NO ADAPTER: compiled` [record:
`run_r5.adapter_compiled_keys`, which needs both]. Round 5 reclassified 6 other moose keys (7 claims) that way
[record: `run_r5.adapter_compiled_keys` on the committed manifest and resolutions, and `adapter_compiled_claims` on
`QUEUE.json`; this note's first version said "7 keys", which was wrong]. Once these 3 claims are reached, the likely
outcome is that they move to OUT OF DOMAIN compiled, not to a verdict. With the compiled-language pre-check (section
7) that would happen before queueing.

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
  The "at least two stages" part, over all S >= 2 and all data, is not discharged by this; it is an open range with
  no data, so on its own it is (c) (decision 7(ii)).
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

**trixi-framework/Trixi.jl#2 (PERK4, order 4).** **Under-specified (c): no link found (decision 7(i)).**
- Docs wording: line 220 "[`Trixi.PairedExplicitRK4`](@ref): Fourth-order PERK method with at least five stages."
- The record quotes nothing else that fixes a member: line 79 (the PERK class) and line 80 (the reference). The bundled
  docs page has no PERK4 example.
- The docstring names no data either: "optimized for a certain simulation setup (PDE, IC & BCs, Riemann Solver, DG
  Solver)" [upstream: `methods_PERK4.jl:110`]; it has `cS3`, "Default is `1.0`" (`:129-130`).
- The repository's `examples/` directory, which the round 5 bundle rule excludes, does name data [upstream]:
  `examples/tree_1d_dgsem/elixir_hypdiff_nonperiodic_perk4.jl:47` "ode_algorithm = Trixi.PairedExplicitRK4(11, tspan,
  semi)", and `examples/structured_2d_dgsem/elixir_euler_vortex_perk4.jl:105` (from a coefficient file).
- **Link-chain check under decision 7(i): no link found.** [record, upstream; checked 2026-12-08]
  - `docs/src/time_integration.md` (309 lines; the bundled copy in `benchmark/claims_r5/docs/trixi-framework__Trixi.jl/`
    is byte-identical to the clone at `bf8b8f7`): no line contains `examples/`, `elixir`, or a link into the
    repository tree. Its outbound links are to external docs, papers and packages, plus `@ref` links to docstrings.
    The PERK4 line, 220, links only to the `Trixi.PairedExplicitRK4` docstring.
  - That docstring and its file (`src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl`): no
    `examples/` or `elixir` reference. Its links are to the paper (`:115-116`), `StepsizeCallback` (`:124`) and
    Convex.jl/ECOS.jl (`:134-135`).
  - The claim's own text: none of the 4 Trixi claim files (`benchmark/claims_r5/out_void/trixi-framework__Trixi.jl/
    {w1,w2}-{orig,rerun}/claims.json`) contains `examples/` or `elixir`.
  - So no chain reaches `examples/tree_1d_dgsem/elixir_hypdiff_nonperiodic_perk4.jl` or
    `examples/structured_2d_dgsem/elixir_euler_vortex_perk4.jl`. Those files exist, but nothing in the docs or claim
    links to them. Under 7(i) they are code, not claims.
- **Case: (e) with no data named → under-specified (c).** The remaining "at least five stages" is an open range, also
  (c) under 7(ii).
- **Same check for PERK2 and PERK3.** The `examples/` files with PERK2 (`elixir_advection_perk2.jl:66`,
  `..._optimal_cfl.jl:63`, both S = 6) and PERK3 (`elixir_burgers_perk3.jl:53`, S = 8) [upstream] are linked from
  neither the docs page (lines 218-219 link only to the docstrings; the docstrings in `methods_PERK2.jl` and
  `methods_PERK3.jl` have no `examples/` or `elixir` reference) nor the claim files. So P for #0 and #1 does not grow:
  it stays the single docs-tutorial member each.

## 5. Summary table and tally

| claim | key (short) | case | P |
|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#42 | ExplicitAlgorithm | single member fixed by the claim (no quantifier); unreached because of keying | {SSP22Heuns} |
| CliMA/ClimaTimeSteppers.jl#43 | ExplicitAlgorithm | single member fixed by the claim (no quantifier); unreached because of keying | {SSP33ShuOsher} |
| CliMA/ClimaTimeSteppers.jl#44 | ExplicitAlgorithm | single member fixed by the claim (no quantifier); unreached because of keying | {RK4} |
| idaholab/moose#11 | ExplicitSSPRungeKutta | single member fixed by the claim (no quantifier); unreached because of keying | {order 1} |
| idaholab/moose#12 | ExplicitSSPRungeKutta | single member fixed by the claim (no quantifier); unreached because of keying | {order 2} |
| idaholab/moose#13 | ExplicitSSPRungeKutta | single member fixed by the claim (no quantifier); unreached because of keying | {order 3} |
| trixi-framework/Trixi.jl#0 | PairedExplicitRK2 | (e) data named → (a), one member | {(S = 6, docs tutorial semi, tspan (0, 1))} |
| trixi-framework/Trixi.jl#1 | PairedExplicitRK3 | (e) data named → (a), one member | {(S = 8, docs tutorial semi, tspan (0, 1))} |
| trixi-framework/Trixi.jl#2 | PairedExplicitRK4 | (e) no data → (c); no link to `examples/` found | none |

Tally (9 claims, 5 keys):
- Single member fixed by the claim (no quantifier), unreached because of keying on the bare function name: 6 of 9
  claims (2 keys: CTS `ExplicitAlgorithm`, moose `ExplicitSSPRungeKutta`).
- PERK claims with data named in the bundled docs, handled as (a) with one member each: 2 of 9 claims (2 keys).
- Under-specified (c): 1 of 9 claims (1 key, PERK4; no link found under 7(i)).
- Claims to which the "for all" machinery (more than one member, or a continuous range) applies: 0 of 9 claims.
- (b) continuous: 0 of 9 claims. The continuous knobs (Trixi `bS`, `cS`, `cS2`, `cS3`) are not the subject of any of
  the 9 claims.
- (d) default-member claims: 0 of 9 claims. New (d) candidates outside the 9: 1 key in CTS (the `constraint` default)
  and 3 keys in Trixi (the knob defaults, decision 7(iv)).

So 8 of 9 claims each name exactly one member, and 8 probes cover them. None of the 8 needs the quantifier rule: 6 of 9
claims need the queue to keep the member the claim already fixes, and 2 of 9 claims need the adapter to build the
method on the docs tutorial's data. For the 3 moose claims, reaching them probably leads to OUT OF DOMAIN compiled
rather than a verdict (section 4.2).

## 6. Where the records disagree with our prior guess

Our guess was: the 3 PERK claims are (e) with no data named; CTS ExplicitAlgorithm and moose SSP are (a). The records
win:
- **PERK2 and PERK3 (2 of 9 claims): wrong.** The bundled docs page names concrete data for both: the tutorial
  `semi`, with S = 6 and S = 8. Both claim records quote those lines (163/165 and 191/192). They are (e) with data
  named, handled as (a), one member each. Only PERK4 (1 of 9 claims) matches the guess; no docs line or claim text
  links to an `examples/` file for it (4.3).
- **CTS ExplicitAlgorithm (3 of 9 claims): wrong.** They are not family claims at all: each claim record fixes its
  member (`scheme` = SSP22Heuns / SSP33ShuOsher / RK4). The round 5 failure came from the queue grouping three
  single-member claims under one function string and giving the adapter only that string. The fix is to key on
  (function, scheme), not new quantifier logic.
- **moose (3 of 9 claims): wrong.** Each claim is about one order (1, 2 or 3). "Of orders 1, 2, and 3" in the docs
  would support a family claim over {1, 2, 3}, but the claims are not that one. Same keying failure as CTS. See also
  the compiled-language caveat in 4.2.

## 7. Decisions (team, 2026-12-08)

All of these are [design] unless marked otherwise.

**(i) What counts as "an example" under (e).** A repository `examples/` file counts only if the docs, or the claim's
own text, link to it. The claim record stores that link chain (docs page:line → docstring or page → example
file:line). A file nothing links to is code, not a claim.
*Rationale:* a claim is what the project tells its users. An example the docs point to is part of that; a file that
merely exists in the tree is not, and taking P from it would be us choosing the member.
*Applied:* PERK4: no link found, stays (c). PERK2, PERK3: no link found, P does not grow (4.3).

**(ii) Open ranges** ("at least S stages") are under-specified (c). We pick no cutoff.
*Rationale:* any cutoff, or any sample of stage counts, is a member chosen by us, which 2.1 forbids. A named member
inside the range (the tutorial's S = 6) is still checked, as its own claim.

**(iii) Several parameters.** The domain is the product of the parameter domains, P = P_1 x ... x P_k, and the grade
of the claim is that of its weakest coordinate (if one coordinate is sampled, the claim is "sampled"). The exact grade
(b)2 survives several parameters:

*Statement* [proved]. Let f(p_1, ..., p_k) be a polynomial of degree <= D_i in p_i for each i, and let S_i be a set of
D_i + 1 distinct points. If f vanishes on every point of S_1 x ... x S_k, then f is the zero polynomial.

*Proof*, by induction on k. k = 1 is the one-variable fact: a nonzero polynomial of degree <= D_1 has at most D_1
roots, and f has D_1 + 1. For k > 1, write f = sum_{j=0}^{D_k} g_j(p_1, ..., p_{k-1}) p_k^j, where each g_j has degree
<= D_i in p_i for i < k. Fix any point s in S_1 x ... x S_{k-1}. The one-variable polynomial
sum_j g_j(s) p_k^j has degree <= D_k and vanishes at the D_k + 1 points of S_k, so all its coefficients g_j(s) are 0.
So each g_j vanishes on all of S_1 x ... x S_{k-1}, and by the induction hypothesis each g_j is zero. Hence f is zero.
QED.

*Degree bound per variable.* D_i is computed the same way as the one-variable bound of section 3, with degrees taken
in p_i alone: take Q a common denominator (a polynomial in all k parameters), write each entry as N_k/Q, let
m_i = max(max_k deg_{p_i} N_k, deg_{p_i} Q), and D_i = q * m_i for "order >= q". The section 3 proof goes through
unchanged, since the degree in p_i of a product is at most the sum of the factors' degrees in p_i. So k parameters cost
prod(D_i + 1) exact probes, not a drop to "sampled". The statement is applied to R_t = Q^n * (residual), which is a
polynomial; every grid point must have Q != 0, because the probe builds the tableau there. When each P_i is infinite
such a grid exists: choose the coordinates one at a time, each time avoiding the finitely many values at which the
product of Q over the grid chosen so far becomes the zero polynomial in the remaining variables.

*Rationale:* the weakest coordinate is what the evidence supports; the proof shows that "exact" does not degrade just
because there are several parameters.

**(iv) Trixi continuous knobs.** `bS`, `cS`, `cS2`, `cS3` have no documented range, so only their defaults are checked,
as (d) claims: (bS, cS) = (1.0, 0.5) for PERK2, cS2 = 1.0 for PERK3, cS3 = 1.0 for PERK4 [upstream, 4.3].
*Rationale:* with no range, any interval would be ours (same reason as (ii)).
"PERK2 order does not depend on the data" stays labelled a **[conjecture]**: the order 2 conditions on b and c need
bS * cS = 1/2, which the defaults satisfy, but the non-autonomous row-sum condition involves the data-dependent
a-coefficients, and we have not checked it. Once reach works it is a cheap test (build PERK2 on two different `semi`
and check the order of both).

**(v) Keying on (function, scheme): yes.** The round 6 queue keys a claim on its function string together with the
member the claim fixes (`scheme`, or the order parameter for moose).
*Rationale:* 6 of 9 claims here went unreached only because the key dropped the member the claim had fixed (4.1, 4.2).

**(vi) Compiled-language pre-check before queueing: yes.** It belongs to reach, not to the quantifier rule: before a
key is queued, check whether its call path runs through compiled code, and classify its claims OUT OF DOMAIN compiled
then.
*Rationale:* it would have avoided the round 5 adapter-stage reclassifications: 10 keys (13 claims) were resolved to
compiled at adapter stage, 6 keys (7 claims) in idaholab/moose and 4 keys (6 claims) in GeoscienceAustralia/anuga_core
[record: `run_r5.adapter_compiled_keys(*run_r5.adapter_stage_records())` gives the 10 keys,
`run_r5.adapter_compiled_claims` on `QUEUE.json` gives the 13 claims; `REPORT_R5_STAGE_B.md` line 11: "IN DOMAIN at
queue time 36, after adapter-stage resolution 23 (13 resolved to compiled at adapter stage)"]. It would also catch the
3 moose claims of 4.2 before an adapter session is spent on them.
