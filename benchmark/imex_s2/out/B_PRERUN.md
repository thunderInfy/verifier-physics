# Reading (b) pre-run checks (addendum (b) item (7))

Entry: `benchmark/prereg/20261209T160644Z-imex-s2-addendum-b.md`. Script: `benchmark/imex_s2/b_prerun.py`. Seed 20261209 (fixed before the first run). Wall time 710.0 s on the 2-CPU VM.

## Known answers (stage 1 g3, the root of 6x^3 - 18x^2 + 9x - 1 in [43/100, 11/25])

- 16 digits `0.4358665215084590`: identified as 6x^3 - 18x^2 + 9x - 1, root index 2 of 3 real roots, D = 16, H_max = {'1': 100, '2': 100, '3': 100, '4': 100}
- 10 digits `0.4358665215`: UNKNOWN (no admissible candidate, count 0), D = 10, H_max = {'1': 100, '2': 49, '3': 15, '4': 7}
- known answers PASS

## Chance-match control

| significant digits | literals | identified | heuristic | UNKNOWN with candidates | seconds per literal (mean / max) |
|---|---|---|---|---|---|
| 16 | 1000 | 0 | heuristic, predicts about 0.1 | 0 | 0.69 / 2.2902 |
| 12 | 1000 | 0 | heuristic, predicts about 0.1 | 0 | 0.019 / 0.0251 |


Stop rule: more than 5 identifications at either length. Not triggered.

Overall: PASS.
