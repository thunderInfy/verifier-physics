sha256 of the lines below: `fe8910557a80bb4c4242976c03c5392830b4552d04d0204485ab17829535a107`
# Seeded-referee key: what each bundle holds

2026-12-17, written by `composition.py --write` from `key.json` alone (sha256 `8fefcd55b6935bf6a7055344ac1df0901661362c01e6a4ba12ada396e58c2dca`, equal to its line in `SHA256SUMS`); `--check` rebuilds this file and compares bytes. Generated after the key was committed; neither this file nor `composition.py` is listed in `SHA256SUMS`, and nothing in the key changed.

Columns: targets by stratum (S2, S3, anchor as key.json records them; pilot = the pilot run's targets, S2 plants taken by PREREG Amendment 3 and burned for the main run, so the pilot rows count them here and not under S2), targets by atom, faithful items as rewrites (R, families F1-F6) and unmutated texts (U), the drawn share and whether the clamp to the allowed range moved the count (KEY.md, Rule, "Share to count"), and the realised share, targets / units. Each run's total row is checked against key.json's `counts`, the numbers KEY.md's "Counts" table prints.

| # | id | run | units | targets | S2 | S3 | anchor | pilot | O | C | D | N | Q-a | Q-b | faithful | R | U | drawn share | clamped | realised share |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | r523051 | pilot | 10 | 5 | 0 | 0 | 0 | 5 | 1 | 2 | 2 | 0 | 0 | 0 | 5 | 4 | 1 | 0.384 | yes | 5/10 = 0.500 |
| 2 | r727260 | pilot | 10 | 7 | 0 | 0 | 0 | 7 | 4 | 3 | 0 | 0 | 0 | 0 | 3 | 2 | 1 | 0.351 | yes | 7/10 = 0.700 |
| 3 | r496990 | main | 25 | 12 | 10 | 2 | 0 | 0 | 3 | 5 | 2 | 2 | 0 | 0 | 13 | 9 | 4 | 0.480 | no | 12/25 = 0.480 |
| 4 | r681579 | main | 25 | 10 | 7 | 1 | 2 | 0 | 3 | 2 | 2 | 0 | 2 | 1 | 15 | 5 | 10 | 0.389 | no | 10/25 = 0.400 |
| 5 | r305801 | main | 25 | 13 | 10 | 2 | 1 | 0 | 7 | 3 | 0 | 2 | 1 | 0 | 12 | 9 | 3 | 0.506 | no | 13/25 = 0.520 |
| 6 | r602703 | main | 25 | 8 | 6 | 1 | 1 | 0 | 4 | 1 | 1 | 1 | 1 | 0 | 17 | 9 | 8 | 0.326 | no | 8/25 = 0.320 |
| 7 | r827362 | main | 25 | 15 | 12 | 2 | 1 | 0 | 1 | 8 | 3 | 2 | 1 | 0 | 10 | 2 | 8 | 0.587 | no | 15/25 = 0.600 |
| 8 | r326891 | main | 24 | 15 | 11 | 3 | 1 | 0 | 5 | 3 | 3 | 3 | 1 | 0 | 9 | 3 | 6 | 0.500 | yes | 15/24 = 0.625 |
| 9 | r337196 | main | 24 | 16 | 14 | 1 | 1 | 0 | 8 | 3 | 3 | 1 | 1 | 0 | 8 | 6 | 2 | 0.671 | no | 16/24 = 0.667 |
| 10 | r976563 | main | 24 | 16 | 12 | 3 | 1 | 0 | 7 | 4 | 1 | 3 | 1 | 0 | 8 | 4 | 4 | 0.316 | yes | 16/24 = 0.667 |
| 11 | r394155 | main | 24 | 16 | 11 | 3 | 2 | 0 | 3 | 5 | 3 | 1 | 2 | 2 | 8 | 3 | 5 | 0.302 | yes | 16/24 = 0.667 |
|  | **pilot total** | 2 bundles | 20 | 12 | 0 | 0 | 0 | 12 | 5 | 5 | 2 | 0 | 0 | 0 | 8 | 6 | 2 |  |  | 12/20 = 0.600 |
|  | **main total** | 9 bundles | 221 | 121 | 93 | 18 | 10 | 0 | 41 | 34 | 18 | 15 | 10 | 3 | 100 | 50 | 50 |  |  | 121/221 = 0.548 |

The 3 main bundles at the main run's highest realised share, 0.667 (r337196, r976563 and r394155; r976563 and r394155 clamped), hold 48 of the main run's 121 targets (0.397). They hold 7 of its 18 S3 targets (0.389) and 4 of its 10 anchors (0.400). By atom they hold O 18 of 41 (0.439), C 12 of 34 (0.353), D 7 of 18 (0.389), N 5 of 15 (0.333), Q-a 4 of 10 (0.400), Q-b 2 of 3 (0.667). S3, anchor and each atom with 10 or more main targets (O, C, D, N, Q-a) have shares from 0.333 to 0.439 in these bundles, against 0.397 for all targets; Q-b has 3 main targets in all. The most frequent atom in each of them is O with 8 of 16 (r337196), O with 7 of 16 (r976563), C with 5 of 16 (r394155); S3 plus anchor is 2, 4, 5 of 16 respectively. The faithful items of these bundles are 13 of the main run's 50 rewrites and 11 of its 50 unmutated texts. In the other 6 main bundles the most frequent atom's share of the bundle's targets runs from 0.300 (O 3 of 10, r681579) to 0.538 (O 7 of 13, r305801). The pilot's targets are all S2 plants (Amendment 3), so its bundles hold no S3 or anchor target: r523051 (5 of 10, clamped) holds O 1, C 2, D 2; r727260 (7 of 10, clamped) holds O 4, C 3, D 0.
