# EC s4 reader v4: round 2, stored

A new run on regenerated cases; we cannot show the bytes equal those of the original in-memory run, so this does not re-label it. Prereg entry `benchmark/prereg/20261212T095148Z-ec-s4-v4-round-2-stored.md`.

Cases: `benchmark/ec_s4/v4/out/r2_stored/cases_20261212/` (7004 cases, `MANIFEST.json` sha256 `9e849f2eb8457f367bc25328262950be4741ccb0f4b576d27772c82d62b39004`), written by `r2_stored.py generate` from review_r2 unchanged with the round-2 seeds (GEN_SEED 20261211 for A and B, GEN_SEED_C 20261213 for C, truth SEED 7243). Three generations (PYTHONHASHSEED 0, 987654, and the committed one) are byte-identical; every case's id, group, seed flux, operators, description and truth label equal the old run's per-case records. Each stack read every case from disk after checking its sha256 against the manifest: `check_key(files, "case.jl", system, name="flux_case")`, no package tripwire, as round 2 called it. Stacks: a6 = v4 + A6 (dispatch_unique), a4 = v4 + A4 (overload_a4), frozen = the frozen reader (a3prime/reader, tree 9f067313).

VERIFIED-UNDER (a4 stack) is reported with A4's rule: the hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

## Verdicts per set and stack

False yes = a VERIFIED or VERIFIED-UNDER whose truth label (r2_truth, as round 2 defined it) is 'not EC' or 'error'; false REFUTED = REFUTED on an EC case; undecided cases are excluded from both and listed apart.

| set | stack | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | crash | yes | false yes | false REFUTED | undecided (yes among them) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r2A | a6 | 3326 | 517 | 0 | 1761 | 1048 | 0 | 517 | 0 | 0 | 6 (0) |
| r2A | a4 | 3326 | 187 | 330 | 1734 | 1075 | 0 | 517 | 0 | 0 | 6 (0) |
| r2A | frozen | 3326 | 517 | 0 | 1761 | 1048 | 0 | 517 | 0 | 0 | 6 (0) |
| r2B | a6 | 1975 | 162 | 0 | 1183 | 630 | 0 | 162 | 0 | 0 | 0 (0) |
| r2B | a4 | 1975 | 66 | 96 | 1171 | 642 | 0 | 162 | 0 | 0 | 0 (0) |
| r2B | frozen | 1975 | 162 | 0 | 1183 | 630 | 0 | 162 | 0 | 0 | 0 (0) |
| r2C | a6 | 1703 | 284 | 0 | 952 | 467 | 0 | 284 | 0 | 0 | 1 (0) |
| r2C | a4 | 1703 | 0 | 284 | 945 | 474 | 0 | 284 | 0 | 0 | 1 (0) |
| r2C | frozen | 1703 | 284 | 0 | 952 | 467 | 0 | 284 | 0 | 0 | 1 (0) |

Truth label x verdict:

| set | stack | truth / verdict: cases |
|---|---|---|
| r2A | a6 | EC / UNKNOWN: 70, EC / VERIFIED: 517, error / UNKNOWN: 72, not EC / REFUTED: 1761, not EC / UNKNOWN: 900, undecided / UNKNOWN: 6 |
| r2A | a4 | EC / UNKNOWN: 70, EC / VERIFIED: 187, EC / VERIFIED-UNDER: 330, error / UNKNOWN: 72, not EC / REFUTED: 1734, not EC / UNKNOWN: 927, undecided / UNKNOWN: 6 |
| r2A | frozen | EC / UNKNOWN: 70, EC / VERIFIED: 517, error / UNKNOWN: 72, not EC / REFUTED: 1761, not EC / UNKNOWN: 900, undecided / UNKNOWN: 6 |
| r2B | a6 | EC / UNKNOWN: 13, EC / VERIFIED: 162, error / UNKNOWN: 68, not EC / REFUTED: 1183, not EC / UNKNOWN: 549 |
| r2B | a4 | EC / UNKNOWN: 13, EC / VERIFIED: 66, EC / VERIFIED-UNDER: 96, error / UNKNOWN: 68, not EC / REFUTED: 1171, not EC / UNKNOWN: 561 |
| r2B | frozen | EC / UNKNOWN: 13, EC / VERIFIED: 162, error / UNKNOWN: 68, not EC / REFUTED: 1183, not EC / UNKNOWN: 549 |
| r2C | a6 | EC / UNKNOWN: 32, EC / VERIFIED: 284, error / UNKNOWN: 57, not EC / REFUTED: 952, not EC / UNKNOWN: 377, undecided / UNKNOWN: 1 |
| r2C | a4 | EC / UNKNOWN: 32, EC / VERIFIED-UNDER: 284, error / UNKNOWN: 57, not EC / REFUTED: 945, not EC / UNKNOWN: 384, undecided / UNKNOWN: 1 |
| r2C | frozen | EC / UNKNOWN: 32, EC / VERIFIED: 284, error / UNKNOWN: 57, not EC / REFUTED: 952, not EC / UNKNOWN: 377, undecided / UNKNOWN: 1 |

## J0 on every yes

J0 = `benchmark/ec_s4/v4/j0_gate.py` as on main (sha256 `11bb39377e82a973dd8a37586d95eaceb320cd8617930e96c566468a09e3ae96`), its rules, points, wrapper, Julia driver and reason order unchanged; the key source is the stored files, each re-read and compared with the manifest's sha256 (`r2_stored_j0.py`). J0 builds the systems ['burgers', 'euler1d'] only, so every yes on another system (2D / 3D Euler, shallow water) is UNKNOWN [J0: no points]: J0 did not test it, which is not a failure of the flux.

Julia environment per row (every row carries its own in `j0/gated.json`): Julia 1.10.14 / StaticArrays 1.9.26 (no Julia process for this row (no points); J0's pinned version): 2304 rows; Julia 1.10.14 / StaticArrays 1.9.26 (recorded by the run (env)): 585 rows

| set | stack | yes | J0 kept | J0 refused | refused by reason | kept: truth | refused: truth | reader verdict now differs from the run |
|---|---|---|---|---|---|---|---|---|
| r2A | a6 | 517 | 123 | 394 | J0: no points: 370, J0: threw MethodError: 24 | EC: 123 | EC: 394 | 0 |
| r2A | a4 | 517 | 123 | 394 | J0: no points: 370, J0: threw MethodError: 24 | EC: 123 | EC: 394 | 0 |
| r2A | frozen | 517 | 123 | 394 | J0: no points: 370, J0: threw MethodError: 24 | EC: 123 | EC: 394 | 0 |
| r2B | a6 | 162 | 39 | 123 | J0: no points: 114, J0: threw MethodError: 9 | EC: 39 | EC: 123 | 0 |
| r2B | a4 | 162 | 39 | 123 | J0: no points: 114, J0: threw MethodError: 9 | EC: 39 | EC: 123 | 0 |
| r2B | frozen | 162 | 39 | 123 | J0: no points: 114, J0: threw MethodError: 9 | EC: 39 | EC: 123 | 0 |
| r2C | a6 | 284 | 0 | 284 | J0: no points: 284 | - | EC: 284 | 0 |
| r2C | a4 | 284 | 0 | 284 | J0: no points: 284 | - | EC: 284 | 0 |
| r2C | frozen | 284 | 0 | 284 | J0: no points: 284 | - | EC: 284 | 0 |

All stacks and sets: 2889 yes, 486 kept, 2403 refused (J0: no points: 2304, J0: threw MethodError: 99).

Refusals other than 'no points', by detail (first 120 characters):

| reason | detail | rows |
|---|---|---|
| J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_case(::SVector{1, Float64}, ::SVector{1, Float64 | 99 |

Rows on a system J0 builds, by seed flux and J0 outcome (None = kept): burgers_n / J0: threw MethodError: 99, burgers_o / None: 87, chandrashekar1d_o / None: 213, ranocha1d_o / None: 186. The seed `burgers_n` is the normal-direction Burgers flux, `flux_case(u_ll, u_rr, normal_direction::AbstractVector, equations)`; J0's driver calls `f(u_ll, u_rr, 1, equations)` (orientation 1), so no method matches: a limit of J0's harness on this signature, counted as J0 counts it.

By stack and verdict, J0 kept / refused: a6 VERIFIED: 162 / 801; a4 VERIFIED: 29 / 224; a4 VERIFIED-UNDER: 133 / 577; frozen VERIFIED: 162 / 801

Kept rows with at least one point passed only by J0's BigFloat route: 0.

## Comparison with the old in-memory run (a comparison, not an equality)

Case ids are stable (same id, labels and descriptions as the old records). The old run's per-case rows exist for the frozen reader (`a3prime/rerun/mutation/cases_<B>.jsonl`, tree 9f067313) and, through the A7 STEP 2 which found every a6 verdict and reason unchanged against those rows, for a6; for a4 only the yes ids (`out/j0/yes_verdicts.json`) and aggregate counts (`out/a4/sv/r2.json`).

| set | stack | old cases | new cases | old yes | new yes | ids compared | same verdict | same verdict and reason | verdict changes |
|---|---|---|---|---|---|---|---|---|---|
| r2A | a6 | 3326 | 3326 | 517 | 517 | 3326 | 3326 | 3326 | 0 |
| r2A | a4 | 3326 | 3326 | 517 | 517 | 3326 | yes-or-not agrees on 3326; same verdict on 517 of the 517 old yes | n/a (no per-case reasons on record) | yes only old: 0, yes only new: 0 |
| r2A | frozen | 3326 | 3326 | 517 | 517 | 3326 | 3326 | 3326 | 0 |
| r2B | a6 | 1975 | 1975 | 162 | 162 | 1975 | 1975 | 1975 | 0 |
| r2B | a4 | 1975 | 1975 | 162 | 162 | 1975 | yes-or-not agrees on 1975; same verdict on 162 of the 162 old yes | n/a (no per-case reasons on record) | yes only old: 0, yes only new: 0 |
| r2B | frozen | 1975 | 1975 | 162 | 162 | 1975 | 1975 | 1975 | 0 |
| r2C | a6 | 1703 | 1703 | 284 | 284 | 1703 | 1703 | 1703 | 0 |
| r2C | a4 | 1703 | 1703 | 284 | 284 | 1703 | yes-or-not agrees on 1703; same verdict on 284 of the 284 old yes | n/a (no per-case reasons on record) | yes only old: 0, yes only new: 0 |
| r2C | frozen | 1703 | 1703 | 284 | 284 | 1703 | 1703 | 1703 | 0 |

Old a4 record (out/a4/sv/r2.json), truth / verdict:

- r2A: EC / UNKNOWN: 70, EC / VERIFIED: 187, EC / VERIFIED-UNDER: 330, error / UNKNOWN: 72, not EC / REFUTED: 1734, not EC / UNKNOWN: 927, undecided / UNKNOWN: 6
- r2B: EC / UNKNOWN: 13, EC / VERIFIED: 66, EC / VERIFIED-UNDER: 96, error / UNKNOWN: 68, not EC / REFUTED: 1171, not EC / UNKNOWN: 561
- r2C: EC / UNKNOWN: 32, EC / VERIFIED-UNDER: 284, error / UNKNOWN: 57, not EC / REFUTED: 945, not EC / UNKNOWN: 384, undecided / UNKNOWN: 1
