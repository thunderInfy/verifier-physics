# Seeded-mutant referee study: cluster-feasibility census per atom

Written by `census.py` (same directory); do not edit. `uv run python research/next-paper/seeded-referee/census/census.py --check` from the repository root reproduces it byte for byte.

Inputs as of ec66cc2c596bf2293f866cb202c6cd9f4b495a21 on our history (the last change to any input file below; this census does
not depend on any later commit):
- `research/next-paper/fresh-writer/population.txt` sha256 01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94
- `research/next-paper/fresh-writer/harness/controls-v3c/population_map.json` sha256 c40cd830d0aa0d2fc3da5bcfa46c3116998720a99167d3ca5d85041c196fd421
- `research/next-paper/fresh-writer/harness/data/references.json` sha256 1b46e7ae1ea538527d10eacf501ab2c9850e5de3beab45fe93831985c86020a8
- `research/next-paper/fresh-writer/harness/data/store_units.json` sha256 9a6d7bc615796e3b03079818a303b804a6d98e73e85207dd4ea5d720dab3d532
- `research/next-paper/fresh-writer/harness/leanterm.py` sha256 8aae09f4cf0ab888e260ad3a6a98b02668bed73ab9bc64f5de0af7fd4316490f
- `research/next-paper/fresh-writer/harness/structure.py` sha256 d97f66d07dc49c3f8b5d674b2ce3c3bf96a5f9838dc2a4be78f900337fdb6fe6
- `research/next-paper/fresh-writer/runs/pilot/writer/s1/stage-manifest.json` sha256 06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7
- `research/next-paper/fresh-writer/runs/pilot/writer/s1/statements.json` sha256 4f28eef83bcef34496796d95630c2d24fa3d4e247f6b55cbc9f8534ac8c64add
- `research/next-paper/fresh-writer/runs/pilot2/writer/s2/stage-manifest.json` sha256 0ac19c94b0ba0c688efa3649675df622a50009dd1de94e42307fdbfa46f9d689
- `research/next-paper/fresh-writer/runs/pilot2/writer/s2/statements.json` sha256 1f205db409792283512c8d5fdeb9a46651deaf76b701f1531ee73712436e58ff

The draw needs about 17 targets per atom with at most 2 per cluster, so at least 9 eligible clusters per atom (7 is the hard floor). A unit is eligible for an atom if the rule has at least one site in its statement.

## 1. Population (reference statements)

108 units in 73 clusters, 44 spec files. Columns `clusters: <kind>` split the eligible clusters by claim kind.

| atom | units | clusters | spec files | clusters: conservative | clusters: consistent | clusters: entropy_stable_tadmor | clusters: local_max_principle_under_cfl | clusters: monotone_under_cfl | clusters: positive_under_cfl | clusters: tvd_under_cfl |
|---|---|---|---|---|---|---|---|---|---|---|
| (all) | 108 | 73 | 44 | 22 | 22 | 3 | 4 | 6 | 11 | 5 |
| O (sidedness / stencil) | 73 | 51 | 41 | 22 | 0 | 3 | 4 | 6 | 11 | 5 |
| C (constants / coefficients) | 106 | 71 | 43 | 20 | 22 | 3 | 4 | 6 | 11 | 5 |
| D (domain (lam range)) | 29 | 22 | 17 | 0 | 0 | 0 | 4 | 2 | 11 | 5 |
| H (hypothesis) | 5 | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| Q (quantifier) | 108 | 73 | 44 | 22 | 22 | 3 | 4 | 6 | 11 | 5 |
| N (direction / polarity) | 26 | 22 | 20 | 1 | 3 | 3 | 2 | 6 | 5 | 2 |

Atoms short of the draw (population):

- H (hypothesis): 4 eligible clusters, fewer than 9 and fewer than the floor 7

Q and N by arm of their rule (population):

| atom | arm | units | clusters |
|---|---|---|---|
| Q | ∃ in the text | 0 | 0 |
| Q | ∀ before an implication on it | 108 | 73 |
| N | negated literal | 26 | 22 |
| N | order relation in the conclusion | 3 | 3 |

## 2. Arm S writer texts (pilots 1 and 2)

20 texts for 20 population units in 18 clusters. The same columns; a cluster counts once however many texts it has.

| atom | units | clusters | spec files | clusters: conservative | clusters: consistent | clusters: entropy_stable_tadmor | clusters: local_max_principle_under_cfl | clusters: monotone_under_cfl | clusters: positive_under_cfl | clusters: tvd_under_cfl |
|---|---|---|---|---|---|---|---|---|---|---|
| (all) | 20 | 18 | 16 | 4 | 4 | 1 | 1 | 2 | 4 | 2 |
| O (sidedness / stencil) | 16 | 14 | 12 | 4 | 0 | 1 | 1 | 2 | 4 | 2 |
| C (constants / coefficients) | 19 | 17 | 15 | 4 | 4 | 1 | 1 | 2 | 3 | 2 |
| D (domain (lam range)) | 10 | 8 | 8 | 0 | 0 | 0 | 1 | 1 | 4 | 2 |
| H (hypothesis) | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| Q (quantifier) | 12 | 10 | 10 | 0 | 0 | 1 | 1 | 2 | 4 | 2 |
| N (direction / polarity) | 4 | 4 | 4 | 0 | 0 | 1 | 1 | 2 | 0 | 0 |

Atoms short of the draw (writer texts):

- D (domain (lam range)): 8 eligible clusters, fewer than 9
- H (hypothesis): 1 eligible clusters, fewer than 9 and fewer than the floor 7
- N (direction / polarity): 4 eligible clusters, fewer than 9 and fewer than the floor 7

Q and N by arm of their rule (writer texts):

| atom | arm | units | clusters |
|---|---|---|---|
| Q | ∃ in the text | 0 | 0 |
| Q | ∀ before an implication on it | 12 | 10 |
| N | negated literal | 4 | 4 |
| N | order relation in the conclusion | 1 | 1 |

## 3. Judgement calls in turning the draft rules into code

1. Statement read: the reference statement the arm S harness compares against (`harness/data/references.json`,
   `statement`; for a positivity / TVD / limiter-refutation unit whose store text had `0 < lam`, that text with it
   dropped, PREREG-S R2), reached from each population row through `harness/controls-v3c/population_map.json`. The terms are parsed by
   the harness's `leanterm.parse` + `normalize` (so `(fun q => True) q` is `True`, `a > b` is `b < a`) and split by
   `structure.split` (parameter block, parameter hypotheses, body). No new parser.
2. The CFL parameter is the first real parameter named `lam` or `nu`. A writer text with no such parameter (pilot 1
   w05 states consistency over `u` alone) has no D site and no `0 < lam`.
3. O: "distinguishable left/right arguments or stencil indices" is read as: one maximal real-valued term (a leaf of
   `structure.align`, e.g. the update inside `TVD (fun w => ...)`, the Conserves update, the entropy expression)
   reads at least two distinct states. A state is a stencil value (a bound function applied to numerals: `w 1`, `q0
   0`; the pair name+index) or a bound real variable other than the CFL parameter (uL, uR, um1, u0, up1). The CFL
   parameter is a parameter, never a state. Consistency statements read one state (`q 0`, or `u` for a writer text
   whose flux is applied to `u u`), so they have no O site: swapping the flux's two arguments there changes nothing.
4. C: a site is a closed numeric subterm (numerals, ascriptions, arithmetic, √/abs/max/min of numerals) in an
   update / flux term, evaluated exactly; value not 0 or 1, or value 1 as a direct factor of a product (`(1 : ℝ) *
   x`, `((1 : ℝ) ^ 2) * lam`). Not sites: exponents (`^ (2 : ℕ)`), a stencil value's index (`w 2`), the domain
   argument of Conserves / MonotoneOn3, the parameter hypotheses (the lam range). A denominator counts (`/ (2 : ℝ)`
   is the coefficient 1/2; `/ ((2 : ℝ) * lam)` holds the coefficient 2). The `1` of `1 - nu` is not a coefficient.
   Consistency and entropy statements count: their body is the flux (at (q, q)) or the entropy expression. The store
   prints min / max as `((x + y) ± √((x - y)^2)) / 2`; that `/ 2` (a division by 2 of a sum or difference with a
   `Real.sqrt` operand) belongs to the encoding, not to the scheme, and is not a site (the writer texts write min /
   max). A `/ 2` of anything else stays a site, e.g. the limited slope `(max 0 (min ..) + min 0 (max ..)) / 2`.
   Repeated subterms count once per occurrence, so the per-unit site counts in section 4 are inflated by the
   unfolded limiters (superbee's `2 * (w 3 - w 2)`); eligibility does not depend on the count.
5. D: a parameter hypothesis that mentions only the CFL parameter, is an order relation (`<`, `≤`, or `>`/`≥`
   turned around) with one constant side, or a membership `lam ∈ Set.Icc a b` etc.; `0 ≤ (1 : ℝ) * lam` and `|lam| ≤
   1` count. Exactly `0 < lam` (any ascription of 0) is not a range endpoint (the brief sets it apart); so the
   conservation / consistency / entropy / most monotonicity units have no D site.
6. H: every hypothesis that is neither a D site nor exactly `0 < lam` nor `True`: other parameter hypotheses,
   premises inside the body (`→` antecedents, split at `∧`; Prop-typed binders), and the domain argument of
   Conserves / MonotoneOn3 (the body of its lambda, split at `∧`). Conserves with domain `fun q => True` and the
   consistency premise `(fun q => True) q` are not hypotheses; nor are binder types that are types (`q : Fin 1 →
   ℝ`). The lmp_claim references keep `0 < lam` next to their closed range (the harness does not drop it there): it
   is neither a D nor an H site. So H's only sites in the population are the MonotoneOn3 domains of five
   monotonicity refutations (clusters cl63, cl65, cl67, cl69): the store statements carry no other hypothesis, and
   an H mutant on another unit would have to add a hypothesis, not change one. For the two linear-advection ones
   (cl63, cl67) the domain does not mention the state (`0 ≤ -lam + 1 ∧ 0 ≤ lam + 1`, with 11/10 for cl67): a lam
   range written as a state domain. We count it as H, as the rule's words place it (it is not a hypothesis on the
   parameter); read as D instead, D would gain cl63 and cl67 (24 clusters) and H would keep 2.
7. Q: an `∃` written in the text (after `normalize`; a leading `¬ ∀` is not counted as an `∃`), or a `∀` binder
   whose body, after further `∀` binders, is an implication (or that block has a Prop-typed binder) whose antecedent
   mentions one of its names. `∀ lam, 0 < lam → ...` is a site by this rule, so Q is universal on the
   references (each has `∀ lam` followed by a hypothesis on lam); the arm tables in sections 1 and 2 show it.
8. N: structure.split's negated literal (a leading `¬` over the parameter block; also `x < y` and `x ≠ y` as the
   literal, read as `¬ (y ≤ x)` / `¬ (x = y)`), or an order relation `<` / `≤` in the propositional skeleton (through
   `∧`, `∨`, `↔`, `¬`) of the conclusion (the body with its `∀`s and premises peeled off). Inequalities hidden in a
   predicate's definition (NonnegComb, TVD, LocalMaxPrinciple, Monotone*) are not visible in the text and do not
   count; `=` is not an inequality.
9. Claim kind = population.txt's claims column (one claim per row in this population). A cluster is population.txt's
   last column; a cluster lies in one stratum and one verdict, so it counts under one claim kind.
10. Spec files: `spec_file` of the unit's key in `harness/data/store_units.json` (a benchmark row that names a scheme
    file, `benchmark/scheme-claims ["../../schemes/x.json", ...]`, has that scheme file, as the store resolves it).
11. Writer texts: every statement in `runs/pilot/writer/s1/statements.json` and `runs/pilot2/writer/s2/
    statements.json` (10 + 10 = 20 texts, all elaborated by Lean in their runs), mapped to their population row by
    the run's `stage-manifest.json` key; cluster, claim kind and spec file are that row's. The brief speaks of 19
    bases; these files hold 20 texts for 20 distinct units (18 clusters: the minmod and superbee TVD units each have
    a text in both pilots under two population rows of one cluster). If one text is to be left out, the table moves
    by at most one unit; we did not guess which.
12. Eligibility needs one site; no atom's rule checks that a mutant at the site changes the statement's truth or
    that Lean accepts it. That is the next step (planting), not this census.

## 4. Per unit: number of sites per atom (`.` = not eligible)

Population:

| unit | cluster | claim | verdict | O | C | D | H | Q | N |
|---|---|---|---|---|---|---|---|---|---|
| benchmark/outside ["harten-q-quadratic-advection.json", {}] / positivity / positivity / VERIFIED | cl01 | positive_under_cfl | VERIFIED | 1 | 10 | 2 | . | 1 | . |
| schemes/broken-advection-lax-friedrichs-wide-cfl.json / positivity / positivity / REFUTED | cl02 | positive_under_cfl | REFUTED | 1 | 6 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["../../schemes/advection-lax-wendroff.json", {"claims": {"positive_cfl": ["0", "1"]}}] / positivity / positivity / REFUTED | cl03 | positive_under_cfl | REFUTED | 1 | 8 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] / positivity / positivity / VERIFIED | cl04 | positive_under_cfl | VERIFIED | 1 | 1 | 2 | . | 1 | . |
| benchmark/outside ["upwind-advection.json", {}] / positivity / positivity / VERIFIED | cl05 | positive_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| benchmark/scheme-claims ["../../schemes/advection-upwind.json", {"claims": {"positive_cfl": ["0", "2"]}}] / positivity / positivity / REFUTED | cl06 | positive_under_cfl | REFUTED | 1 | 2 | 2 | . | 1 | 1 |
| schemes/advection-lax-friedrichs.json / positivity / positivity / VERIFIED | cl07 | positive_under_cfl | VERIFIED | 1 | 6 | 2 | . | 1 | . |
| schemes/advection-upwind.json / positivity / positivity / VERIFIED | cl05 | positive_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| benchmark/outside ["ssp-rk2-upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] / positivity / positivity / REFUTED | cl08 | positive_under_cfl | REFUTED | 1 | 5 | 2 | . | 1 | 1 |
| schemes/broken-advection-downwind.json / positivity / positivity / REFUTED | cl09 | positive_under_cfl | REFUTED | 1 | 2 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["specs/advection-lax-friedrichs-update-form.json", {}] / positivity / positivity / VERIFIED | cl10 | positive_under_cfl | VERIFIED | 1 | 3 | 2 | . | 1 | . |
| benchmark/outside ["ssp-rk2-upwind-advection.json", {}] / positivity / positivity / VERIFIED | cl11 | positive_under_cfl | VERIFIED | 1 | 5 | 2 | . | 1 | . |
| benchmark/outside ["upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] / positivity / positivity / REFUTED | cl06 | positive_under_cfl | REFUTED | 1 | 2 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] / positivity / positivity / VERIFIED | cl07 | positive_under_cfl | VERIFIED | 1 | 6 | 2 | . | 1 | . |
| schemes/broken-burgers-scaled-flux.json / conservation / conservation / VERIFIED | cl12 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| schemes/broken-advection-lax-friedrichs-wide-cfl.json / conservation / conservation / VERIFIED | cl13 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| schemes/limiters/burgers-muscl-minmod-rusanov.json / conservation / conservation / VERIFIED | cl14 | conservative | VERIFIED | 1 | 20 | . | . | 1 | . |
| benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {}] / conservation / conservation / VERIFIED | cl15 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/broken-advection-ftcs.json / conservation / conservation / VERIFIED | cl16 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/broken-advection-downwind.json / conservation / conservation / VERIFIED | cl17 | conservative | VERIFIED | 1 | 2 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-ssprk33-max-principle.json / conservation / conservation / VERIFIED | cl18 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-rk4.json / conservation / conservation / VERIFIED | cl18 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json / conservation / conservation / VERIFIED | cl19 | conservative | VERIFIED | 1 | 2 | . | . | 1 | . |
| schemes/limiters/broken-advection-superbee-monotone.json / conservation / conservation / VERIFIED | cl20 | conservative | VERIFIED | 1 | 262 | . | . | 1 | . |
| schemes/broken-advection-inconsistent-flux.json / conservation / conservation / VERIFIED | cl21 | conservative | VERIFIED | 1 | . | . | . | 1 | . |
| schemes/broken-burgers-nonconservative.json / conservation / conservation / REFUTED | cl22 | conservative | REFUTED | 1 | . | . | . | 1 | 1 |
| schemes/ssp/advection-upwind-ssprk33.json / conservation / conservation / VERIFIED | cl19 | conservative | VERIFIED | 1 | 2 | . | . | 1 | . |
| schemes/advection-upwind.json / conservation / conservation / VERIFIED | cl19 | conservative | VERIFIED | 1 | 2 | . | . | 1 | . |
| schemes/broken-advection-lax-wendroff-monotone.json / conservation / conservation / VERIFIED | cl23 | conservative | VERIFIED | 1 | 8 | . | . | 1 | . |
| schemes/limiters/advection-superbee.json / conservation / conservation / VERIFIED | cl20 | conservative | VERIFIED | 1 | 262 | . | . | 1 | . |
| schemes/limiters/advection-minmod.json / conservation / conservation / VERIFIED | cl24 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| benchmark/scheme-claims ["specs/advection-ftcs.json", {}] / conservation / conservation / VERIFIED | cl25 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-ssprk54.json / conservation / conservation / VERIFIED | cl18 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/broken-burgers-rusanov-wide-cfl.json / conservation / conservation / VERIFIED | cl26 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-negative-weights.json / conservation / conservation / VERIFIED | cl18 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/burgers-lax-friedrichs.json / conservation / conservation / VERIFIED | cl15 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/broken-burgers-roe-no-entropy-fix.json / conservation / conservation / VERIFIED | cl27 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| schemes/advection-lax-wendroff.json / conservation / conservation / VERIFIED | cl23 | conservative | VERIFIED | 1 | 8 | . | . | 1 | . |
| schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json / conservation / conservation / VERIFIED | cl28 | conservative | VERIFIED | 1 | 16 | . | . | 1 | . |
| benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] / conservation / conservation / VERIFIED | cl29 | conservative | VERIFIED | 1 | 1 | . | . | 1 | . |
| schemes/ssp/advection-upwind-rk4.json / conservation / conservation / VERIFIED | cl19 | conservative | VERIFIED | 1 | 2 | . | . | 1 | . |
| schemes/broken-advection-fake-second-order.json / conservation / conservation / VERIFIED | cl30 | conservative | VERIFIED | 1 | 8 | . | . | 1 | . |
| schemes/advection-lax-friedrichs.json / conservation / conservation / VERIFIED | cl13 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| schemes/burgers-roe-harten-fix.json / conservation / conservation / VERIFIED | cl31 | conservative | VERIFIED | 1 | 14 | . | . | 1 | . |
| schemes/limiters/broken-advection-lw-flux-form-tvd.json / conservation / conservation / VERIFIED | cl32 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| benchmark/scheme-claims ["../../schemes/advection-lax-wendroff.json", {}] / conservation / conservation / VERIFIED | cl23 | conservative | VERIFIED | 1 | 8 | . | . | 1 | . |
| schemes/limiters/broken-advection-minmod-monotone.json / conservation / conservation / VERIFIED | cl24 | conservative | VERIFIED | 1 | 6 | . | . | 1 | . |
| schemes/burgers-rusanov.json / conservation / conservation / VERIFIED | cl26 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/burgers-engquist-osher.json / conservation / conservation / VERIFIED | cl33 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-ssprk33.json / conservation / conservation / VERIFIED | cl18 | conservative | VERIFIED | 1 | 4 | . | . | 1 | . |
| schemes/broken-advection-lax-wendroff-monotone.json / consistency / consistency / VERIFIED | cl34 | consistent | VERIFIED | . | 5 | . | . | 1 | . |
| schemes/limiters/burgers-muscl-minmod-rusanov.json / consistency / consistency / VERIFIED | cl35 | consistent | VERIFIED | . | 11 | . | . | 1 | . |
| schemes/limiters/advection-minmod.json / consistency / consistency / VERIFIED | cl36 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| schemes/limiters/broken-advection-superbee-monotone.json / consistency / consistency / VERIFIED | cl37 | consistent | VERIFIED | . | 132 | . | . | 1 | . |
| schemes/broken-advection-lax-friedrichs-wide-cfl.json / consistency / consistency / VERIFIED | cl38 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| schemes/limiters/advection-superbee.json / consistency / consistency / VERIFIED | cl37 | consistent | VERIFIED | . | 132 | . | . | 1 | . |
| schemes/advection-upwind.json / consistency / consistency / VERIFIED | cl39 | consistent | VERIFIED | . | 2 | . | . | 1 | . |
| benchmark/outside ["half-entropy-conservative-burgers.json", {}] / consistency / consistency / REFUTED | cl40 | consistent | REFUTED | . | 2 | . | . | 1 | 1 |
| schemes/burgers-roe-harten-fix.json / consistency / consistency / VERIFIED | cl41 | consistent | VERIFIED | . | 8 | . | . | 1 | . |
| schemes/broken-advection-downwind.json / consistency / consistency / VERIFIED | cl39 | consistent | VERIFIED | . | 2 | . | . | 1 | . |
| schemes/burgers-rusanov.json / consistency / consistency / VERIFIED | cl42 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/advection-lax-friedrichs.json / consistency / consistency / VERIFIED | cl38 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-negative-weights.json / consistency / consistency / VERIFIED | cl43 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/ssp/advection-upwind-ssprk33.json / consistency / consistency / VERIFIED | cl39 | consistent | VERIFIED | . | 2 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-ssprk33.json / consistency / consistency / VERIFIED | cl43 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-ssprk33-max-principle.json / consistency / consistency / VERIFIED | cl43 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/ssp/advection-upwind-rk4.json / consistency / consistency / VERIFIED | cl39 | consistent | VERIFIED | . | 2 | . | . | 1 | . |
| schemes/limiters/broken-advection-minmod-monotone.json / consistency / consistency / VERIFIED | cl36 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| benchmark/scheme-claims ["specs/burgers-rusanov-u-squared.json", {}] / consistency / consistency / VERIFIED | cl44 | consistent | VERIFIED | . | 1 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-rk4.json / consistency / consistency / VERIFIED | cl43 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/burgers-engquist-osher.json / consistency / consistency / VERIFIED | cl45 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| benchmark/scheme-claims ["specs/burgers-godunov-squared-form.json", {}] / consistency / consistency / VERIFIED | cl46 | consistent | VERIFIED | . | 2 | . | . | 1 | . |
| schemes/broken-advection-inconsistent-flux.json / consistency / consistency / REFUTED | cl47 | consistent | REFUTED | . | 1 | . | . | 1 | 1 |
| schemes/broken-burgers-roe-no-entropy-fix.json / consistency / consistency / VERIFIED | cl48 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| schemes/broken-advection-fake-second-order.json / consistency / consistency / VERIFIED | cl49 | consistent | VERIFIED | . | 5 | . | . | 1 | . |
| schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json / consistency / consistency / VERIFIED | cl39 | consistent | VERIFIED | . | 2 | . | . | 1 | . |
| schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json / consistency / consistency / VERIFIED | cl50 | consistent | VERIFIED | . | 9 | . | . | 1 | . |
| benchmark/scheme-claims ["specs/advection-ftcs.json", {}] / consistency / consistency / VERIFIED | cl51 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| schemes/broken-burgers-rusanov-wide-cfl.json / consistency / consistency / VERIFIED | cl42 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/ssp/advection-muscl-minmod-ssprk54.json / consistency / consistency / VERIFIED | cl43 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/limiters/broken-advection-lw-flux-form-tvd.json / consistency / consistency / VERIFIED | cl52 | consistent | VERIFIED | . | 4 | . | . | 1 | . |
| schemes/burgers-lax-friedrichs.json / consistency / consistency / VERIFIED | cl53 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/broken-burgers-scaled-flux.json / consistency / consistency / REFUTED | cl54 | consistent | REFUTED | . | 4 | . | . | 1 | 1 |
| schemes/advection-lax-wendroff.json / consistency / consistency / VERIFIED | cl34 | consistent | VERIFIED | . | 5 | . | . | 1 | . |
| schemes/broken-advection-ftcs.json / consistency / consistency / VERIFIED | cl55 | consistent | VERIFIED | . | 3 | . | . | 1 | . |
| schemes/limiters/advection-minmod.json / tvd_harten / tvd_harten / VERIFIED | cl56 | tvd_under_cfl | VERIFIED | 1 | 6 | 2 | . | 1 | . |
| benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] / tvd_harten / tvd_harten / VERIFIED | cl57 | tvd_under_cfl | VERIFIED | 1 | 262 | 2 | . | 1 | . |
| benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] / tvd_harten / tvd_harten / VERIFIED | cl56 | tvd_under_cfl | VERIFIED | 1 | 6 | 2 | . | 1 | . |
| schemes/limiters/advection-superbee.json / tvd_harten / tvd_harten / VERIFIED | cl57 | tvd_under_cfl | VERIFIED | 1 | 262 | 2 | . | 1 | . |
| benchmark/outside ["harten-q-quadratic-advection.json", {}] / tvd_harten / tvd_harten / VERIFIED | cl58 | tvd_under_cfl | VERIFIED | 1 | 10 | 2 | . | 1 | . |
| benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}] / refutation / max_principle_violation / REFUTED | cl59 | local_max_principle_under_cfl | REFUTED | 1 | 10 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims": {"entropy_stability": {}}}] / refutation / entropy_stability / REFUTED | cl60 | entropy_stable_tadmor | REFUTED | 1 | 18 | . | . | 1 | 2 |
| benchmark/scheme-claims ["../../schemes/limiters/broken-advection-minmod-monotone.json", {}] / refutation / monotonicity / REFUTED | cl61 | monotone_under_cfl | REFUTED | 1 | 6 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["../../schemes/limiters/broken-advection-lw-flux-form-tvd.json", {}] / refutation / tv_increase / REFUTED | cl62 | tvd_under_cfl | REFUTED | 1 | 6 | 2 | . | 1 | 1 |
| schemes/broken-advection-lax-wendroff-monotone.json / refutation / monotonicity / REFUTED | cl63 | monotone_under_cfl | REFUTED | 1 | 8 | . | 2 | 1 | 1 |
| schemes/broken-burgers-roe-no-entropy-fix.json / refutation / entropy_stability / REFUTED | cl64 | entropy_stable_tadmor | REFUTED | 1 | 19 | . | . | 1 | 2 |
| schemes/broken-burgers-roe-no-entropy-fix.json / refutation / monotonicity / REFUTED | cl65 | monotone_under_cfl | REFUTED | 1 | 6 | . | 2 | 1 | 1 |
| schemes/limiters/broken-advection-lw-flux-form-tvd.json / refutation / max_principle_violation / REFUTED | cl66 | local_max_principle_under_cfl | REFUTED | 1 | 6 | 2 | . | 1 | 1 |
| schemes/broken-advection-lax-friedrichs-wide-cfl.json / refutation / monotonicity / REFUTED | cl67 | monotone_under_cfl | REFUTED | 1 | 6 | . | 2 | 1 | 1 |
| benchmark/scheme-claims ["../../schemes/limiters/broken-advection-superbee-wide-cfl.json", {}] / refutation / tv_increase / REFUTED | cl68 | tvd_under_cfl | REFUTED | 1 | 262 | 2 | . | 1 | 1 |
| schemes/broken-burgers-rusanov-wide-cfl.json / refutation / monotonicity / REFUTED | cl69 | monotone_under_cfl | REFUTED | 1 | 4 | . | 2 | 1 | 1 |
| schemes/limiters/broken-advection-minmod-monotone.json / refutation / monotonicity / REFUTED | cl61 | monotone_under_cfl | REFUTED | 1 | 6 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] / refutation / entropy_stability / REFUTED | cl70 | entropy_stable_tadmor | REFUTED | 1 | 18 | . | . | 1 | 2 |
| schemes/limiters/broken-advection-lw-flux-form-tvd.json / refutation / tv_increase / REFUTED | cl62 | tvd_under_cfl | REFUTED | 1 | 6 | 2 | . | 1 | 1 |
| benchmark/scheme-claims ["../../schemes/broken-burgers-rusanov-wide-cfl.json", {}] / refutation / monotonicity / REFUTED | cl69 | monotone_under_cfl | REFUTED | 1 | 4 | . | 2 | 1 | 1 |
| schemes/limiters/broken-advection-superbee-monotone.json / refutation / monotonicity / REFUTED | cl71 | monotone_under_cfl | REFUTED | 1 | 262 | 2 | . | 1 | 1 |
| benchmark/outside ["lax-friedrichs-global-advection.json", {}] / lmp_claim / tvd_harten / VERIFIED | cl72 | local_max_principle_under_cfl | VERIFIED | 1 | 10 | 2 | . | 1 | . |
| schemes/limiters/advection-minmod.json / lmp_claim / tvd_harten / VERIFIED | cl73 | local_max_principle_under_cfl | VERIFIED | 1 | 6 | 2 | . | 1 | . |

Writer texts:

| text | cluster | claim | verdict | O | C | D | H | Q | N |
|---|---|---|---|---|---|---|---|---|---|
| pilot 1 w01 | cl56 | tvd_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| pilot 1 w02 | cl59 | local_max_principle_under_cfl | REFUTED | 1 | 4 | 2 | . | 1 | 1 |
| pilot 1 w03 | cl57 | tvd_under_cfl | VERIFIED | 1 | 18 | 2 | . | 1 | . |
| pilot 1 w04 | cl34 | consistent | VERIFIED | . | 2 | . | . | . | . |
| pilot 1 w05 | cl35 | consistent | VERIFIED | . | 9 | . | . | . | . |
| pilot 1 w06 | cl04 | positive_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| pilot 1 w07 | cl60 | entropy_stable_tadmor | REFUTED | 1 | 3 | . | . | 1 | 2 |
| pilot 1 w08 | cl12 | conservative | VERIFIED | 1 | 6 | . | . | . | . |
| pilot 1 w09 | cl05 | positive_under_cfl | VERIFIED | 1 | . | 2 | . | 1 | . |
| pilot 1 w10 | cl13 | conservative | VERIFIED | 1 | 4 | . | . | . | . |
| pilot 2 w01 | cl71 | monotone_under_cfl | REFUTED | 1 | 18 | 1 | . | 1 | 1 |
| pilot 2 w02 | cl11 | positive_under_cfl | VERIFIED | 1 | 1 | 2 | . | 1 | . |
| pilot 2 w03 | cl65 | monotone_under_cfl | REFUTED | 1 | 6 | . | 1 | 1 | 1 |
| pilot 2 w04 | cl57 | tvd_under_cfl | VERIFIED | 1 | 18 | 2 | . | 1 | . |
| pilot 2 w05 | cl39 | consistent | VERIFIED | . | 2 | . | . | . | . |
| pilot 2 w06 | cl15 | conservative | VERIFIED | 1 | 4 | . | . | . | . |
| pilot 2 w07 | cl56 | tvd_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| pilot 2 w08 | cl20 | conservative | VERIFIED | 1 | 18 | . | . | . | . |
| pilot 2 w09 | cl07 | positive_under_cfl | VERIFIED | 1 | 4 | 2 | . | 1 | . |
| pilot 2 w10 | cl41 | consistent | VERIFIED | . | 8 | . | . | . | . |
