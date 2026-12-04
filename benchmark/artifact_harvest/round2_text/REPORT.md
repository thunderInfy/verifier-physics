# Round 2, route (a) text: results

One run of the pinned runner on 2026-12-04, from the repository root:

    uv run python benchmark/artifact_harvest/run_round2_text.py --rules both \
        --out benchmark/artifact_harvest/round2_text --pq-seed '20261204:pq2:{chunk}'

Pinned files (ARTIFACT_PREREG.md s12, 2026-12-04 PIN round-2 loaders), sha256 checked on the run tree:
loader_v2.py 5d37e637...2fe7, loader_v2_r56.py 60fbfe83...485e, run_round2_text.py b4a02337...3ab5 (all equal).
Inputs: benchmark/artifact_harvest/extracted_v2/ (13 chunks); clones under /tmp/harvest/clones were read at the
pinned commits with `git show`. Exit 0. Console line: "PRIMARY (loader_v2 blind): 12 of 74; SECONDARY
(loader_v2_r56): 12 of 74 (threshold not evaluated here)".

Outputs: `report.md`, `summary.json`, `loader_v2.jsonl`, `verdicts.jsonl`, `matching.json`, `agree_input/` (blind,
PRIMARY); `r56/` (the same files under r56, SECONDARY); `rules_compare.md` / `rules_compare.json`.

## 1. PRIMARY: loader_v2 blind (rules R1-R4, pinned)

Typed out of the 74 round-1 type-T artifacts:

| repository | round-1 type-T | typed round 1 | typed route (a), blind |
|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 3 | 0 | 3 |
| GeoscienceAustralia/anuga_core | 11 | 0 | 0 |
| SciML/RootedTrees.jl | 11 | 3 | 6 |
| code-saturne/code_saturne | 4 | 0 | 0 |
| conservation-laws/ryujin | 12 | 0 | 0 |
| gimli-org/pyGIMLi | 3 | 0 | 0 |
| idaholab/moose | 12 | 0 | 3 |
| jacobwilliams/Fortran-Astrodynamics-Toolkit | 8 | 0 | 0 |
| mberto79/XCALibre.jl | 9 | 0 | 0 |
| trixi-framework/Trixi.jl | 1 | 0 | 0 |
| total | 74 | 3 | 12 |

PRIMARY count: 12 of 74 (round 1: 3 of 74).

The pre-stated threshold (20 of 74) applies to routes (a) and (b) together. Route (b) has not been run. 12 is the
route (a)-only count, and we draw no round-3 conclusion from it.

## 2. SECONDARY: loader_v2_r56 (R1-R4 + R5/R6)

Rules R5/R6 were designed after seeing round-2 e1/e2/adjudicated outputs (FAT rk4, pyGIMLi). This count is
post-hoc and does not replace the PRIMARY one.

SECONDARY count: 12 of 74. Per repository it is the same as the blind table (r56/summary.json `typed_by_repository`:
CliMA/ClimaTimeSteppers.jl 3, SciML/RootedTrees.jl 6, idaholab/moose 3).

Per-artifact delta (rules_compare.json `delta`): empty. Both rule sets type the same 12 artifacts. R5 applied to
1 artifact, but that artifact was not typed: r56/report.md has "absent_zero positions in typed items (R5): 0;
positions summed (R6): 0". The only row changes between the two runs are refusal causes for four
Fortran-Astrodynamics-Toolkit artifacts (T0008.1, T0010.1, T0011.1, T0012.1): `G8 incomplete` under blind becomes
`step_coverage_unparsed` under r56. All four are refused under both rule sets.

## 3. Known blind-loader defect (two implicit_unit alphas at one position)

No artifact is typed blind-only, so no artifact is affected by this defect in this run.

## 4. Refusal causes

Cause counts over the 74 (from report.md; one row per artifact):

| cause | round 1 | v2 (blind) | v2 (r56) |
|---|---|---|---|
| typed | 3 | 12 | 12 |
| G10 other | 11 | 14 | 14 |
| G11 other | 16 | 10 | 10 |
| implicit_unit_refused | 0 | 9 | 9 |
| G1 schema other | 11 | 7 | 7 |
| not_type_T | 0 | 7 | 7 |
| G3 bare unit | 0 | 5 | 5 |
| divisor_refused | 0 | 5 | 5 |
| G8 incomplete | 5 | 4 | 0 |
| step_coverage_unparsed | 0 | 0 | 4 |
| G1 invented off-schema field | 24 | 0 | 0 |
| arithmetic or other form | 3 | 0 | 0 |
| G11 RHS subscript | 1 | 0 | 0 |
| (no v2 artifact) | 0 | 1 | 1 |

The schema-v2 change removed all 24 of round 1's "G1 invented off-schema field" refusals. Those artifacts now fail
on the v2 field guards (implicit_unit_refused, divisor_refused) and on the round-1 guards that remain (G10, G11, G3).

typed_entry_v2 refusals by Refused.reason: none in either run (`typing_refusal_reasons: {}`). No artifact that
reached typed_entry_v2 was refused there. Every refusal happened in the loader before that point.

The single v2 type-T artifact without a round-1 partner (GeoscienceAustralia__anuga_core__c1of2:T0038.1) is refused
(divisor_refused) and is not counted in the 74.

## 5. Verdicts

Autonomous (A, b), items per p, table_kind and label (same in both runs):

| p | table_kind | label | items |
|---|---|---|---|
| 1 | INTENDED | VERIFIED | 8 |
| 1 | WRITTEN-DECIMAL | VERIFIED | 4 |
| 2 | INTENDED | REFUTED | 1 |
| 2 | INTENDED | VERIFIED | 7 |
| 2 | WRITTEN-DECIMAL | VERIFIED | 4 |
| 3 | INTENDED | REFUTED | 2 |
| 3 | INTENDED | VERIFIED | 6 |
| 3 | WRITTEN-DECIMAL | NOT-WITHIN-WRITTEN-PRECISION | 1 |
| 3 | WRITTEN-DECIMAL | UNSUPPORTED | 3 |
| 4 | INTENDED | REFUTED | 4 |
| 4 | INTENDED | VERIFIED | 4 |
| 4 | WRITTEN-DECIMAL | NOT-WITHIN-WRITTEN-PRECISION | 1 |
| 4 | WRITTEN-DECIMAL | UNSUPPORTED | 3 |
| 5 | INTENDED | REFUTED | 8 |
| 5 | WRITTEN-DECIMAL | NOT-WITHIN-WRITTEN-PRECISION | 1 |
| 5 | WRITTEN-DECIMAL | UNSUPPORTED | 3 |

Non-autonomous: no typed item has observed stage times (c status "not observed", cause c_not_given, 12 items). Under
non-autonomous conditions the runner reports "c not observed" for 12 items at p = 1, 2 and 9 items at p = 3, 4, 5;
it reports UNSUPPORTED for 3 items at p = 3, 4, 5.

Order profile (highest p certified at every p' <= p, autonomous): ClimaTimeSteppers T0007.1/.2/.3 = 2/3/4;
RootedTrees T0001.1 = 4, T0009.1 = 1, T0013.1 = 4, T0013.2 = 4, T0015.1 = 2 (WRITTEN-DECIMAL), T0019.1 = 3;
moose T0003.1, T0007.1, T0014.1 = 2 (WRITTEN-DECIMAL). Every typed item has non-autonomous order 0, since c is not
observed.

CANDIDATES: none in either run (`candidates: 0`). All negative verdicts lie above the item's certified order and no
claimed order was supplied. The runner counts these separately and does not treat them as candidates: REFUTED
1/2/4/8 at p = 2/3/4/5, and NOT-WITHIN-WRITTEN-PRECISION 1 each at p = 3/4/5.

pyGIMLi T0002.2 (pygimli/solver/solver.py 2774-2783): not typed under either rule set. Its row is verbatim_refusal,
G3 bare unit, in both runs, as expected (freeze line: KNOWN REACH LIMIT). The text route therefore does not reach the
pyGIMLi stage-time finding (findings/pygimli_rk3_stage_time.md); that remains route (b)'s job.

## 6. Extraction agreement

Not computed. The runner staged the agreement input and then called the pinned extraction_agreement.py, which
refused with: "adjudicated: artifact 'T0002.1' has two entries at 'beta[4][1]'". The record is
jacobwilliams__Fortran-Astrodynamics-Toolkit__c1of1 (adjudicated T0002.1, src/rk_module.f90 338-348). It has two
entries at each of beta[4][1] and beta[4][2]. This is the repeated step-code term case that R6 targets. Because the
script runs in strict mode it stops on that record, so this run produced no e1/e2 or readj figure for any chunk.
Round 1's readj figure was 0.297 missing on 64 entries; round 2 has no figure to put beside it. Following the brief,
we did not re-run with other flags and did not edit the script.

Label and hash check of the staged input (agree_input/ against extracted_v2/staging_v2.json): for every one of the
13 chunks, the runner's e1 label (random.Random("20261204:pq2:<chunk>").choice(["P","Q"])) equals
`chunks.<c>.labels.e1`, and the sha256 of the staged record_P.json, record_Q.json and record_L.json equals
`staged_sha256`. Result: 13 of 13 pass. The check matters for any later agreement run on this staged input, though
this run produced no agreement figure.

| chunk | e1 label | labels | sha256 P/Q/L |
|---|---|---|---|
| CliMA__ClimaTimeSteppers.jl__c1of1 | Q | pass | pass |
| GeoscienceAustralia__anuga_core__c1of2 | P | pass | pass |
| GeoscienceAustralia__anuga_core__c2of2 | Q | pass | pass |
| SciML__RootedTrees.jl__c1of1 | Q | pass | pass |
| code-saturne__code_saturne__c3of3 | P | pass | pass |
| conservation-laws__ryujin__c1of1 | P | pass | pass |
| flexi-framework__flexi__c1of1 | Q | pass | pass |
| gimli-org__pyGIMLi__c1of1 | P | pass | pass |
| idaholab__moose__c1of1 | P | pass | pass |
| jacobwilliams__Fortran-Astrodynamics-Toolkit__c1of1 | P | pass | pass |
| mberto79__XCALibre.jl__c1of1 | P | pass | pass |
| mdolab__adflow__c1of1 | P | pass | pass |
| trixi-framework__Trixi.jl__c14of14 | Q | pass | pass |

## 7. Scope and limitations

- Text route (a) only. Route (b) (execution) has not run, so the 20-of-74 interpretation is not evaluated.
- within_bound_order uses rk_box search enclosures. These give a necessary condition only and were not checked
  again here.
- The clones were read at the pinned commits only. Nothing was fetched or modified.
- No claimed orders were pinned (no `--claims`), so a candidate can only arise at p = 1 or from inconsistent observed
  c. There were none.
- 40 passover_notes items in the adjudicated records were counted and not typed.
- Extraction agreement is missing for the reason given in section 6.

## Agreement (deviation 2026-12-04)

Rule: ARTIFACT_PREREG.md s12, "2026-12-04 DEVIATION round-2 agreement", committed before any round-2 agreement
number was computed. One run of `uv run python benchmark/artifact_harvest/agreement_round2_excl.py`, exit 0. The
pinned extraction_agreement.py (sha256 db416946...0e90, checked) ran unchanged through its own entry point on
`agree_excl/` and did not refuse. Outputs: `agreement_excl.md` / `.json` (both figures, per chunk),
`agreement_excl_pinned.md` / `.json` (the pinned script's own output for figure (i)), `agree_excl/` (the copy).

EXCLUDED, N = 1 (found by counting positions over all 13 adjudicated records): Fortran-Astrodynamics-Toolkit
c1of1 T0002.1, src/rk_module.f90:338-348, beta[4][1] and beta[4][2] twice each, 13 entries at 11 distinct
positions. Removed with it: P, Q, L and readj T0002.1 (mechanical_matching, equal to the adjudicator's matching row).

| figure | entry positions | P vs Q raw agreement | P error (missing/mismatch) | Q error (missing/mismatch) | readj error (missing/mismatch), readj chunks |
|---|---|---|---|---|---|
| (i) UPPER | 1974 | 1872/1974 = 0.948 | 3/1974 = 0.002 (0/3) | 99/1974 = 0.050 (99/0) | 108/1657 = 0.065 (107/1) |
| (ii) CONSERVATIVE | 1985 | 1872/1985 = 0.943 | 14/1985 = 0.007 (11/3) | 110/1985 = 0.055 (110/0) | 119/1668 = 0.071 (118/1) |
| round 1 | 1984 | 0.944 | 0.038 | 0.028 | 19/64 = 0.297 (19/0) |

Extra entries (not in the rates): 0 for P, Q and readj in both figures. Artifact level, type T: P vs Q 64/66 =
0.970 (i), 64/67 = 0.955 (ii); readj wrong 3/30 = 0.100 (i), 4/31 = 0.129 (ii). Region figures are those of (i)
(479 regions, P vs Q kappa 0.911).

Bias: figure (i) is biased upward, because the excluded artifact is the hard case (a repeated step-code term).
Figure (ii) counts its 11 positions as missing for P, Q and readj and the artifact as wrong. Round 1 had no repeated
positions, so its readj 0.297 compares only with figure (i)'s population definition. Two further differences limit
that comparison: the readj chunks differ (round 1: ClimaTimeSteppers, code_saturne, Trixi.jl c12, fipy, 64 entries;
round 2: anuga c2, ryujin, pyGIMLi, Fortran-Astrodynamics-Toolkit, 1657 entries in (i)), and 1468 of round 2's 1974
entry positions in (i) come from the one Fortran-Astrodynamics-Toolkit chunk (1369 of 1468 P vs Q agreeing there; all
99 Q missing and 99 of the 107 readj missing are there).

## Agreement per chunk (exploratory)

round2_text/agreement_perchunk.md/.json (agreement_perchunk.py, EXPLORATORY): readj and P vs Q per chunk, (i) and (ii); without the Fortran-Astrodynamics-Toolkit chunk readj 8/189 = 0.042 and P vs Q 503/506 = 0.994 (both figures); round 1 readj per chunk (different draw) 19/38 ClimaTimeSteppers, 0/26 code_saturne, 0/0 in the other two.
round2_text/invented_field_transitions.md/.json: the 24 round-1 G1 invented off-schema field rows under the v2 loader: typed 6 (ClimaTimeSteppers 3, moose 3), G1 schema other 7, divisor_refused 4, implicit_unit_refused 4, G10 other 3.
