# Pilot 2 (run s2), step C: the key

The first score of pilot 2, before any referee run (no `referees/` folder exists).

- Reads committed in ca49671f: `reads/reader-a.md` sha256 `c478337ec33f0ba8c623da32471a765fdb497b4e78572d1e5400e629035222c0`,
  `reads/reader-b.md` sha256 `1f8ad72645687d1a34205285acefc4de4bcb38b26d9e595a12545ef6471ae359`, `reads.json` sha256
  `aa4c7bece2eff5eba0cc8bcaa7f64c3404896be4467ec47710bf54b5b9e4bf49` (= `score.json` `inputs.reads`).
- Command: `uv run python research/next-paper/fresh-writer/harness/score.py --run research/next-paper/fresh-writer/runs/pilot2 --phase pilot`
  (score.py sha256 `5c674e2911e0b8c4e815db4fe248b12711ee3470fac0959289754e0443b3393f`). `pending_reads` and
  `reads_for_unknown_units` are empty.

## Labels (score.md)

| set | n | m | MATCH | BINDER-ORDER | OS-PROVED | LC-PROVED | MISMATCH | OS-FALSE | LC-FALSE | n_skip | MISMATCH by direction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| all | 9 | 9 | 5 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | - |
| positivity | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| conservation | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| consistency | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| tvd_harten | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| refutation | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| lmp_claim | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |

Label counts: LC-PROVED 4, MATCH 5, POLE-ONLY 1 (9 scored of 10 staged; s2/w09 POLE-ONLY, unscored).

## The two rates (section 13: LC share 4/9 > 1/3, so both are given side by side)

| primary (k = MISMATCH + OS-FALSE + LC-FALSE) | without the LC rows (sensitivity) |
|---|---|
| errors 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster | 0/5 = 0.0000 (exact 95% [0.0000, 0.5218], per unit); per cluster 0.0000 over m = 5 (95% [0.0000, 0.4507], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.4507 per unit (rule of three 0.6000), 0.4507 per cluster (4 LC unit(s) removed from n) |

LC share: LC-PROVED / scored = 4/9 = 0.4444; lc_share_over_third: **True**

## Section 12 stop rules (score.md)

- FIRED: pilot with 0 errors (MISMATCH + OS-FALSE + LC-FALSE) among its scored units: report the bounds and stop the arm ({'n': 9, 'k': 0, 'one_sided_unit': 0.2831288355631135, 'rule_of_three': 0.3333333333333333, 'm': 9, 'one_sided_cluster': 0.2831288355631135})
- not fired: more than half of the pilot's units get their label from (d) (incl. AMBIGUOUS): design failed (2 of 10 routed to or labelled by the reads)
- not fired: more than half of the pilot's units ELAB_FAIL or MISSING: redesign (0 of 10)
- not decided: pilot units count in the full run only if no text of PREREG-S changes after the pilot (not checked by this script)
- not fired: engine or model mismatch in a writer or referee manifest: that run FAILED ([])

Section 12's first rule fired. By the order at the end of section 12, the pilot-2 referee runs come before the
stop-rule check; the arm stops after them (go/no-go record, later).

The reads were written blind (each reader before seeing the other's file) and agree on both routed units (s2/w01
UNDECIDED, s2/w03 STRUCTURE_DIFFERS: MATCH).
