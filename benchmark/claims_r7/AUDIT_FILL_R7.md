# R7 audit: every order set from a method name, rounds 4 to 6

Status: read-only audit, 2026-12-08. Nothing was built, installed, probed or rerun, and no round 4, 5 or 6 file,
resolver, adapter, manifest or prereg was changed. The fill rule is unchanged; fixing it is a separate, later change.
Machine-readable rows: `AUDIT_FILL_R7.json` (same directory), with the sha256 of every input file.

Why: `DIAG_RESOLUTION_R7.md` section 4 (side findings 3 and 4) shows that the closed-list fill gave
mberto79/XCALibre.jl #5 order 4 because its scheme string is "RK4", while the docstring the writers saw says these
schemes "are not time accurate", and the update rule gives order at most 2. That claim was wrong, and we wrote it.
This audit lists every other order we set from a name, so that any harm to earlier rounds is on record.

## 1. Method: where a name can set a field

We read every place in the round 4 to 6 code that turns a method name into a value:

| path | code | what it does | rounds |
|---|---|---|---|
| R4-name | `benchmark/stepmap/report_r4.py`, `STANDARD_METHOD_NAMES`, `method_names`, `name_claim` (s14 R4-(i) DATA line) | a listed name on the code that runs is a stated order | 4 |
| R5-2 | `benchmark/claims_r5/resolve.py`, `fill`, lines 201-212 | order null and the scheme string holds exactly one listed name: order from the list, `order_source = "order via closed list"` | 5, and 6 (round 6 reuses the round 5 resolution: `benchmark/adapters_r6/queue_r6.py` 191-194, `benchmark/claims_r6/reach_baseline.py` 163-166) |
| Q11 | `benchmark/claims_r5/verdict_r5.py`, `compare_tableau`, lines 183-208 | a scheme naming exactly one listed name is compared with that name's defining tableau. This is an expectation derived from the name, not a field fill | 5 |

No other fill path exists. `claims_v0.py` only loads claims, and its R5-3 refuses a stated order without evidence.
`queue_r5.py`, `report_r5.py`, `domain.py` and the round 6 scripts carry `order_source` through and set nothing.
`report_r5.py` P4 and P3 count list-filled orders separately and set nothing. In `reading_schema.py` and `run_later.py`,
"closed list" means a vocabulary (reading tags, no-spec reasons), and they set no order. R5-1 (an unstated time
dependence read as non-autonomous, `verdict_r5.py` 168-169) is a default, not a name-based fill, so it is outside
this audit.

How the claims were identified, and how sure we are:
- **R5-2 (rounds 5 and 6): recomputation plus two records that agree.** We ran the committed resolver
  (`resolve.resolve_repo`) on the committed PRIMARY slots (`run_r5.load_repos`, which checks each slot's sha256),
  exactly as `report_r5` and `queue_r6` do. Of the 188 resolved claims, 4 have `order_source == "order via closed
  list"`. The committed `REPORT_R5_STAGE_B.json` gives `totals.all.via_list = 4` with the same per-repository split
  (anuga_core 1, pyGIMLi 1, moose 1, XCALibre.jl 1). `benchmark/adapters_r5/QUEUE.json` records
  `order_source: "order via closed list"` for the two of them that were queued (moose #2, XCALibre.jl #5). Round 6 has
  no claims of its own and ran no writer (`MANIFEST_R6_RUN.json`: "the 23 round 5 claims"), so it has no fill of its
  own. Confidence: high. The weak point is that the recomputation runs today's code. `resolve.py` has not changed
  since the commit whose subject starts "benchmark/claims_r5: null scheme per the s15 CLARIFICATION", which is before
  the round 5 report. The recomputed counts also equal the report's.
- **R4-name (round 4): recomputation against the committed table.** `report_r4.name_claim` on every entry of
  `NAME_SITES` reproduces `CLAIMS_R4` (3 stated orders, 4 no stated claim). We also scanned the text of every
  `StatedClaim` in `CLAIMS_R4` for listed names: 4 contain one. One of them,
  "ClimaTimeSteppers step_u! LSRKEulerMethod", states "order 1" in words, so its order does not rest on the name, and
  it is left out. That leaves 3. Confidence: high for "which"; the evidence column rests on the comment texts recorded
  in `report_r4.py` (the pinned pyGIMLi source was not re-read here). These are not fills of a null order: under
  the round 4 rule, a listed name was itself a stated order. We include them because the order came from the name.
- **Q11:** applied to reached claims only. One reached claim names exactly one listed name (ClimaTimeSteppers.jl #81,
  "RK4", whose order is docs-stated), so it is listed separately below.

The contradiction check: we read the docs or docstrings each claim cites, as committed under
`benchmark/claims_r5/docs/<repo>/`, plus the whole entry those lines sit in. "yes" means a line says something the
filled value cannot be. "no" means the evidence is consistent with the value or states it. "silent" means the
evidence states no order.

## 2. The table

Harm: **none** means accepted at the filled order, or no outcome rests on the value. **latent** means OUT OF DOMAIN
or NOT REACHED in every round, so no reported verdict rests on it, but it would matter if a later round reached it.
**REAL** means a reported rejection or CANDIDATE rests on the value.

| # | key | round(s) | path | field | filled value | name that matched (text) | evidence contradicts? | round 4 | round 5 | round 6 | harm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R4-1 | pyGIMLi RungeKutta.step order=1 | 4 | R4-name | order | 1 | "explicit Euler" (`# explicit Euler`, pygimli/solver/solver.py:2769) | no | ACCEPTED, claim MET: order exactly 1 (1 VERIFIED, 2 COMPUTED-OUTSIDE-BOUND); layer 2 measured 1 on 4 problems | - | - | none |
| R4-2 | pyGIMLi RungeKutta.step order=4 | 4 | R4-name | order | 4 | "rk4" (`# classical 4 step Runge-Kutta rk4`, solver.py:2786) | no | ACCEPTED, claim MET: 1..4 COMPUTED-WITHIN-BOUND (decided up to 4 only), non-autonomous exactly 4, layer 2 measured 4 on 4 problems | - | - | none |
| R4-3 | pyGIMLi RungeKutta.step order=5 | 4 | R4-name | order | 4 | "rk4" (`# low storage Version of rk4`, solver.py:2798) | no (the branch selector `order == 5` is not read as an order statement under s14; round 3 had read it as 5, and the measurements give 4) | ACCEPTED, claim MET: as R4-2 | - | - | none |
| R5-1 | GeoscienceAustralia/anuga_core#1 (`Kinematic_viscosity_operator`) | 5, 6 | R5-2 | order | 1 | "forward Euler" (scheme "forward Euler") | silent: `docs/source/reference/index.rst` 1151-1152 "advanced by forward Euler", with sub-steps; no order anywhere in the entry | - | OUT OF DOMAIN (method_class other) | not carried (out of domain at resolution) | latent (low risk) |
| R5-2 | gimli-org/pyGIMLi#0 (`solveFiniteElements`) | 5, 6 | R5-2 | order | 1 | "explicit Euler" (scheme "explicit Euler") | silent: `_docstrings/pygimli/solver/solver.py.md`:916 "θ = 0 means explicit Euler"; no order stated (the default θ = 1 is implicit Euler, which the claim does not name) | - | OUT OF DOMAIN (method_class other) | not carried (out of domain at resolution) | latent (low risk) |
| R5-3 | idaholab/moose#2 (`ActuallyExplicitEuler`) | 5, 6 | R5-2 | order | 1 | "explicit Euler" (scheme "forward/explicit Euler") | no, it supports the value: `framework/doc/content/source/timeintegrators/ExplicitEuler.md`:5 "The explicit Euler method is only first-order accurate in time." and :31 "The [ActuallyExplicitEuler.md] implements the same algorithm". Writer A stated 1; writer B gave null | - | IN DOMAIN at queue time, then OUT OF DOMAIN: compiled at adapter stage (`runs/stage_b_20261208/run.log` line 31) | OUT OF DOMAIN: removed by the compiled pre-check (`REPLAY_R5.json`) | latent (low risk) |
| R5-4 | mberto79/XCALibre.jl#5 (`RK4`) | 5, 6 | R5-2 | order | 4 | "rk4" (scheme "RK4") | **yes**: `benchmark/claims_r5/docs/mberto79__XCALibre.jl/_docstrings/src/Solvers/Solvers_4_Godunov.jl.md`:52 "Multistage Runge-Kutta schemes of Jameson (low storage, optimised for steady-state convergence):" and :55-56 "… are meant for steady problems together with `LocalTimeStepping`; they are not time accurate."; :89 "the steady multistage schemes `RK3()`, `RK4()`, `RK5()`". Writer A's own cited lines (52-54) open that paragraph. Order at most 2 (DIAG_RESOLUTION_R7.md section 4, finding 4) | - | IN DOMAIN, in the stage B population (labelled "1 order via closed list"), NOT REACHED (resolution) | NOT REACHED (resolution), carried by the replay; no adapter (`MANIFEST_R6_RUN.json`) | **latent (high risk)** |

Name-based tableau comparison (Q11), not a field fill:

| key | round | scheme | order source | outcome | harm |
|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#81 | 5 | RK4 | docs-stated ("4 stages and 4th order accuracy") | ACCEPTED (DEFAULT-CONFIG). Tableau line: "the table read differs from the defining tableau of 'rk4' but is not table-exact; not compared (no class)" | none |

Only one claim in this table is contradicted by its evidence: XCALibre.jl #5, the example that started the audit. If
it were reached, the probe would be expected to give order 2 against the claim's 4. That is an ORDER-BELOW CANDIDATE
which would be our own false claim, and Q11 would add a TABLEAU-MISMATCH against classical RK4 on a table-exact read.
The other three round 5 fills agree with what their evidence says, or the evidence states no order.

## 3. Totals

- Name-based orders found: 7 (R4-name 3, R5-2 4). Q11 comparisons: 1 (no class produced).
- By harm: **none 3, latent 4, REAL 0.** Of the 4 latent, 1 is contradicted by its evidence (high risk if reached)
  and 3 are not (low risk).
- Evidence contradicts the filled value: yes 1, no 4, silent 2.
- Effect on a reported count: the round 5 stage B population after resolution (18; XCALibre.jl 2,
  `REPORT_R5_STAGE_B.md` lines 11 and 369) includes XCALibre.jl #5. The report labels it "(1 order via closed list)".
  Without the false fill it would be 17 (XCALibre.jl 1). No rate in the round 5 or round 6 reports uses that count as
  its denominator; reach and coverage use IN DOMAIN (23), which does not depend on the order. No paper or doc outside
  `benchmark/` cites the count.

## 4. Conclusion

No reported verdict of rounds 4 to 6 rests on an order that came from a name and is wrong. The 3 round 4 name-based
orders were all measured and met. Of the 4 round 5 fills, the only one that contradicts its evidence (XCALibre.jl #5)
was never reached in round 5 or round 6, and the other three were out of domain. So harm to reported verdicts is zero,
but harm to the record is not. We wrote a false claim into the round 5 claim set, counted it once in the round 5 stage
B population (labelled as list-filled), and carried it into the round 6 manifest as an in-domain claim waiting to be
reached. It is a latent false CANDIDATE: the first round that reaches it would report a disagreement that is ours, not
the code's. The rule failed on its first name collision, and only luck (an unreachable stepper) kept it out of a
verdict. The fix (see `docs/FAULTS.md`, "Faults of our claims pipeline") must be in place before any round reaches
XCALibre.jl #5 or adds names to the list.
