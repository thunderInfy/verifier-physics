# Reading policy: agreement of two readers

Written by `benchmark/policy_dev/compare.py` from the rules of `benchmark/READING_POLICY_PREREG.md`,
sections 2-4. Every number is also in `agreement.json`.

- policy sha256: `692210aeb938dded2d6995d317b917c14501da200b2469adf1df57dfeec9fe82`
- reader 1: `a1`, file sha256 `2f75a9673ef27d41e70bd600c35d9e91ba88b17e223477035a6a580d93370bdb`
- reader 2: `a2`, file sha256 `c70482fc23253b0e068b9d867c7fbae4bacf2c813432f3b0b7803f4501de6327`
- items: 271; S (at least one reader gave a form): 234; of the 18 listed items, 15 are in S; bar subset: 219

## The bar

RESULT: FAILED (bar subset: S minus the 18 listed items, 219 items)

| condition on the bar subset | value | threshold | met |
|---|---|---|---|
| full-form agreement | 133/219 (60.7%) | at least 80% | no |
| kappa on `property` | 0.914 | at least 0.7 | yes |
| kappa on `class_family` | 0.847 | at least 0.7 | yes |

A subset of fewer than 30 items is "not measurable", not "passed". A kappa that is not defined does not meet its condition.

Closed part alone on the bar subset (prereg section 4; this places the revision if the bar fails, it is not the bar): does not meet the three thresholds.

## Form or reason code, over all items

- reader 1: form 227, reason:not-checkable 38, reason:unresolved-reference 6
- reader 2: form 233, reason:not-checkable 32, reason:unresolved-reference 6
- same decision: 263/271 (97.0%); kappa 0.888

## S minus the 18 listed items (the bar subset): 219 items

| | full form (strict) | closed part | free text: agree, among items whose closed value agrees |
|---|---|---|---|
| **whole form** | 133/219 (60.7%) | 135/219 (61.6%) | 133/135 |
| `scope` | 202/219 (92.2%) | 202/219 (92.2%) | 202/202 |
| `class_family` | 187/219 (85.4%) | 187/219 (85.4%) | 187/187 |
| `instance_name` | 202/219 (92.2%) | 202/219 (92.2%) | 202/202 |
| `class_params` | 177/219 (80.8%) | 177/219 (80.8%) | 177/177 |
| `property` | 201/219 (91.8%) | 201/219 (91.8%) | 201/201 |
| `property_params` | 198/219 (90.4%) | 198/219 (90.4%) | 198/198 |
| `quantifier` | 184/219 (84.0%) | 184/219 (84.0%) | 184/184 |
| `polarity` | 202/219 (92.2%) | 202/219 (92.2%) | 202/202 |
| `direction` | 200/219 (91.3%) | 200/219 (91.3%) | 200/200 |
| `hypotheses` | 179/219 (81.7%) | 181/219 (82.6%) | 179/181 |
| `alternative` | 182/219 (83.1%) | 182/219 (83.1%) | 182/182 |
| `sub_checks` | 202/219 (92.2%) | 202/219 (92.2%) | 202/202 |
| kappa `property` | 0.914 | 0.914 | |
| kappa `class_family` | 0.847 | 0.847 | |

Free-text part: of the 135 items that agree on the closed part, 2 still differ in the full form. Fields in which they differ: `hypotheses` 2.

## S with the 18 items left in (reported, not the bar): 234 items

| | full form (strict) | closed part | free text: agree, among items whose closed value agrees |
|---|---|---|---|
| **whole form** | 148/234 (63.2%) | 150/234 (64.1%) | 148/150 |
| `scope` | 217/234 (92.7%) | 217/234 (92.7%) | 217/217 |
| `class_family` | 202/234 (86.3%) | 202/234 (86.3%) | 202/202 |
| `instance_name` | 217/234 (92.7%) | 217/234 (92.7%) | 217/217 |
| `class_params` | 192/234 (82.1%) | 192/234 (82.1%) | 192/192 |
| `property` | 216/234 (92.3%) | 216/234 (92.3%) | 216/216 |
| `property_params` | 213/234 (91.0%) | 213/234 (91.0%) | 213/213 |
| `quantifier` | 199/234 (85.0%) | 199/234 (85.0%) | 199/199 |
| `polarity` | 217/234 (92.7%) | 217/234 (92.7%) | 217/217 |
| `direction` | 215/234 (91.9%) | 215/234 (91.9%) | 215/215 |
| `hypotheses` | 194/234 (82.9%) | 196/234 (83.8%) | 194/196 |
| `alternative` | 197/234 (84.2%) | 197/234 (84.2%) | 197/197 |
| `sub_checks` | 217/234 (92.7%) | 217/234 (92.7%) | 217/217 |
| kappa `property` | 0.920 | 0.920 | |
| kappa `class_family` | 0.857 | 0.857 | |

Free-text part: of the 150 items that agree on the closed part, 2 still differ in the full form. Fields in which they differ: `hypotheses` 2.

## All items (reported, not the bar): 271 items

| | full form (strict) | closed part | free text: agree, among items whose closed value agrees |
|---|---|---|---|
| **whole form** | 185/271 (68.3%) | 187/271 (69.0%) | 185/187 |
| `scope` | 254/271 (93.7%) | 254/271 (93.7%) | 254/254 |
| `class_family` | 239/271 (88.2%) | 239/271 (88.2%) | 239/239 |
| `instance_name` | 254/271 (93.7%) | 254/271 (93.7%) | 254/254 |
| `class_params` | 229/271 (84.5%) | 229/271 (84.5%) | 229/229 |
| `property` | 253/271 (93.4%) | 253/271 (93.4%) | 253/253 |
| `property_params` | 250/271 (92.3%) | 250/271 (92.3%) | 250/250 |
| `quantifier` | 236/271 (87.1%) | 236/271 (87.1%) | 236/236 |
| `polarity` | 254/271 (93.7%) | 254/271 (93.7%) | 254/254 |
| `direction` | 252/271 (93.0%) | 252/271 (93.0%) | 252/252 |
| `hypotheses` | 231/271 (85.2%) | 233/271 (86.0%) | 231/233 |
| `alternative` | 234/271 (86.3%) | 234/271 (86.3%) | 234/234 |
| `sub_checks` | 254/271 (93.7%) | 254/271 (93.7%) | 254/254 |
| kappa `property` | 0.930 | 0.930 | |
| kappa `class_family` | 0.876 | 0.876 | |

Free-text part: of the 187 items that agree on the closed part, 2 still differ in the full form. Fields in which they differ: `hypotheses` 2.

## How to read this

- Full form: the compared forms (`item_form`) are equal as JSON. Any `other:` text, symbol string or
  `changes` object that is not string-identical is a disagreement.
- Closed part: the same after every `other:<text>` is replaced by `other:*`, every symbol string by `*`
  and every `changes` object by `*`.
- Per field: the list of the field's values over the item's claims in the canonical order. A different
  number of claims, or one reason code against one form, is a disagreement in every field.
- Kappa categories: that list for the field, or `reason:<code>`. Kappa is not defined when the expected
  agreement is 1.
- The choices made where the prereg is silent are listed in `benchmark/policy_dev/README.md`.
