# Reading policy, round 2: agreement of two readers

Written by `benchmark/policy_dev/score_round2.py` from `benchmark/READING_POLICY_PREREG.md`, sections 2-4
and 9. Every number is also in `round2.json`.

- policy sha256: `6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0`
- reader 1: `b1`, file sha256 `d4dc9093f1b0e46269e1be9158e6eb207c0d7ad46dd17c53e1b15218701d43d6`
- reader 2: `b2`, file sha256 `49211ccb97f445f34c62c4e044c2cf30fc27bd3ea00d6bc543a32e2c8aed3923`
- items: 271; S (at least one reader gave a form): 229
- scorer files: `benchmark/policy_dev/compare.py` `6821212eba9b254b6e681dbc6406fbb10d0fdc31958983a7251475a4187cbecd`; `benchmark/reading_schema.py` `6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5`; `benchmark/reading_layer_b.py` `40e820aacd3a2fa31a46fbd4a1f942ec6c8164b789ff4b8d6053aa90b1a24077`; `benchmark/policy_dev/score_round2.py` `38db7a716d0186b2ef2ef19178c3ca56d96f942ed13bedaa389215187c7804ef`

## The bar

RESULT (round 2): PASSED (bar subset: S minus the 18 and the 6 new example items, 208 items)

| condition on the bar subset | value | threshold | met |
|---|---|---|---|
| full-form agreement | 167/208 (80.3%) | at least 80% | yes |
| kappa on `property` | 0.950 | at least 0.7 | yes |
| kappa on `class_family` | 0.945 | at least 0.7 | yes |

New example items taken out of the bar subset: `fjordholm_mishra_tadmor_2012_tecno:09`, `gottlieb_shu_1998_tvdrk:04`, `harten_1982_highres:11`, `jiang_shu_1995_weno:03`, `mfa_oslo_notes:20`, `zhang_shu_2010_maxprinciple:13`.

## The three subsets

| subset | items | full form | closed part | kappa `property` | kappa `class_family` | meets the three thresholds |
|---|---|---|---|---|---|---|
| S minus the 18 items minus the six new example items (THE BAR of round 2) | 208 | 167/208 (80.3%) | 168/208 (80.8%) | 0.950 | 0.945 | yes |
| (a) S minus the original 18 items only (reported, not the bar) | 214 | 172/214 (80.4%) | 173/214 (80.8%) | 0.951 | 0.946 | yes |
| (b) the 219 round-1 bar items that are in round 2's S (reported, not the bar) | 212 | 172/212 (81.1%) | 173/212 (81.6%) | 0.960 | 0.955 | yes |

All 271 items (reported, not the bar): full form 227/271 (83.8%), closed part 228/271 (84.1%). Form or reason code: same decision on 269/271 (99.3%), kappa 0.973.

## Secondary endpoint (reported beside the bar, not part of pass or fail)

Share of scored claims that both readers send to the same layer-B entry: within an item, the `lookup` results of the two readers are matched as multisets, whatever the order of the claims.

- S minus the 18 items minus the six new example items (THE BAR of round 2): 258/280 (92.1%): agree on a kind 29, agree on a miss 229, disagree 22
- (a) S minus the original 18 items only (reported, not the bar): 268/290 (92.4%): agree on a kind 31, agree on a miss 237, disagree 22
- (b) the 219 round-1 bar items that are in round 2's S (reported, not the bar): 268/287 (93.4%): agree on a kind 31, agree on a miss 237, disagree 19

## Field lengths reported by the readers

- reader `b1`: 0 mismatch(es) in 0 of 271 items
- reader `b2`: 0 mismatch(es) in 0 of 271 items

## Per field, on the bar subset (208 items)

| field | full form (strict) | closed part |
|---|---|---|
| `scope` | 197/208 (94.7%) | 197/208 (94.7%) |
| `class_family` | 197/208 (94.7%) | 197/208 (94.7%) |
| `instance_name` | 197/208 (94.7%) | 197/208 (94.7%) |
| `class_params` | 192/208 (92.3%) | 192/208 (92.3%) |
| `property` | 198/208 (95.2%) | 198/208 (95.2%) |
| `property_params` | 198/208 (95.2%) | 198/208 (95.2%) |
| `quantifier` | 187/208 (89.9%) | 187/208 (89.9%) |
| `polarity` | 201/208 (96.6%) | 201/208 (96.6%) |
| `direction` | 197/208 (94.7%) | 197/208 (94.7%) |
| `hypotheses` | 183/208 (88.0%) | 184/208 (88.5%) |
| `alternative` | 196/208 (94.2%) | 196/208 (94.2%) |
| `sub_checks` | 201/208 (96.6%) | 201/208 (96.6%) |

Free-text part: of the 168 items that agree on the closed part, 1 still differ in the full form. Fields in which they differ: `hypotheses` 1.
