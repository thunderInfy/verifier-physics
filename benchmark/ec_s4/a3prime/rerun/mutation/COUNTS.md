# EC s4 A3' DRAFT: mutation rerun on the draft reader (raw counts)

Generator `benchmark/ec_s4/review_r2/` unchanged, round-2 seeds (GEN_SEED 20261211 for A and B, GEN_SEED_C 20261213 for C), no other option. Reader: the A3' draft, benchmark/ec_s4/a3prime/reader, files tree d78695f414de515bce4d9a677bf36bb7487f090e (NOT frozen). Reader only (no package tripwire), as in round 2 and the refreeze rerun.

    uv run python benchmark/ec_s4/a3prime/rerun_mutation.py run --batch A --out W/r2_A.jsonl   # B, C
    uv run python benchmark/ec_s4/a3prime/rerun_mutation.py counts --work W

| batch | run | cases | non-EC (not EC + error) | REFUTED / UNKNOWN on non-EC | EC | VERIFIED / UNKNOWN on EC | false V | false R | crash |
|---|---|---|---|---|---|---|---|---|---|
| A | round 2 | 3326 | 2733 | 1761 / 972 | 587 | 517 / 70 | 0 | 0 | 0 |
| A | refreeze (review_r3) | 3326 | 2733 | 1761 / 972 | 587 | 517 / 70 | 0 | 0 | 0 |
| A | A3' draft | 3326 | 2733 | 1761 / 972 | 587 | 517 / 70 | 0 | 0 | 0 |
| B | round 2 | 1975 | 1800 | 1393 / 407 | 175 | 171 / 4 | 0 | 0 | 0 |
| B | refreeze (review_r3) | 1975 | 1800 | 1183 / 617 | 175 | 162 / 13 | 0 | 0 | 0 |
| B | A3' draft | 1975 | 1800 | 1183 / 617 | 175 | 162 / 13 | 0 | 0 | 0 |
| C | round 2 | 1703 | 1386 | 1003 / 383 | 316 | 288 / 28 | 0 | 0 | 0 |
| C | refreeze (review_r3) | 1703 | 1386 | 952 / 434 | 316 | 284 / 32 | 0 | 0 | 0 |
| C | A3' draft | 1703 | 1386 | 952 / 434 | 316 | 284 / 32 | 0 | 0 | 0 |

## Batch A: per-case changes against the refreeze rerun (0 of 3326)

| truth | refreeze verdict | refreeze reason | A3' verdict | A3' reason | cases | example (id: old -> new reason) |
|---|---|---|---|---|---|---|

## Batch B: per-case changes against the refreeze rerun (0 of 1975)

| truth | refreeze verdict | refreeze reason | A3' verdict | A3' reason | cases | example (id: old -> new reason) |
|---|---|---|---|---|---|---|

## Batch C: per-case changes against the refreeze rerun (0 of 1703)

| truth | refreeze verdict | refreeze reason | A3' verdict | A3' reason | cases | example (id: old -> new reason) |
|---|---|---|---|---|---|---|

## Batch A (3326 cases)

- non-EC cases (not EC + error): 2733: REFUTED 1761, UNKNOWN 972, VERIFIED 0, crash 0
- EC cases: 587: VERIFIED 517, UNKNOWN 70, REFUTED 0, crash 0; UNKNOWN by reason: unparsed: 29, external call: 22, sqrt of non-monomial: 19
- 'error' rows (the text throws in Julia): 72: verdicts UNKNOWN 72; reasons unparsed: 72
- 0 false VERIFIED of 2733 non-EC cases: rule-of-three 95% upper bound on the false-VERIFIED rate about 3/2733 = 0.0011, for THIS mutant distribution only; it says nothing directly about real source keys.
- on the 'not EC' cases alone: 0 false VERIFIED of 2661, bound about 3/2661 = 0.0011 (same caveat).

## Batch B (1975 cases)

- non-EC cases (not EC + error): 1800: REFUTED 1183, UNKNOWN 617, VERIFIED 0, crash 0
- EC cases: 175: VERIFIED 162, UNKNOWN 13, REFUTED 0, crash 0; UNKNOWN by reason: type-specialised dispatch: 9, unparsed: 3, sqrt of non-monomial: 1
- 'error' rows (the text throws in Julia): 68: verdicts UNKNOWN 68; reasons external call: 68
- 0 false VERIFIED of 1800 non-EC cases: rule-of-three 95% upper bound on the false-VERIFIED rate about 3/1800 = 0.0017, for THIS mutant distribution only; it says nothing directly about real source keys.
- on the 'not EC' cases alone: 0 false VERIFIED of 1732, bound about 3/1732 = 0.0017 (same caveat).

## Batch C (1703 cases)

- non-EC cases (not EC + error): 1386: REFUTED 952, UNKNOWN 434, VERIFIED 0, crash 0
- EC cases: 316: VERIFIED 284, UNKNOWN 32, REFUTED 0, crash 0; UNKNOWN by reason: unparsed: 15, external call: 8, sqrt of non-monomial: 5, type-specialised dispatch: 4
- 'error' rows (the text throws in Julia): 57: verdicts UNKNOWN 57; reasons external call: 34, unparsed: 23
- 0 false VERIFIED of 1386 non-EC cases: rule-of-three 95% upper bound on the false-VERIFIED rate about 3/1386 = 0.0022, for THIS mutant distribution only; it says nothing directly about real source keys.
- on the 'not EC' cases alone: 0 false VERIFIED of 1329, bound about 3/1329 = 0.0023 (same caveat).
