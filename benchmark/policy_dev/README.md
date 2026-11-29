# Reading-policy measurement: inputs and scoring

`benchmark/READING_POLICY_PREREG.md` preregisters a measurement: two independent readers apply layer A of
`benchmark/READING_POLICY.md` to the 271 items of the two development sets, and their agreement is scored by fixed
rules. This directory holds the readers' input and the scoring script. Both were written and committed before any
reading under the policy existed, and the tests of the script use synthetic readings only.

| file | what it is |
|---|---|
| `strip_all.py` | writes the two `.jsonl` files below from the item files |
| `v1_dev_stripped.jsonl` | the dev half of v1 (99 items), five fields per item |
| `stripped_all.jsonl` | the readers' input: all 271 items, five fields per item |
| `compare.py` | scores two readings files (prereg sections 2-4) |

## The input

`stripped_all.jsonl` has one item per line with exactly the fields `id`, `sentence`, `scheme`, `hypotheses`,
`location`, in this fixed order:

1. v1 dev half, 99 items, in the order of `benchmark/outside/items.jsonl` (dev = `sha256(source_id) % 2 == 0`);
2. v1 held-out half, 77 items, copied from `benchmark/outside/heldout_stripped.jsonl` (its `item_id` is renamed
   `id`);
3. v2, 95 items, copied from `benchmark/outside_v2/stripped.jsonl`.

The 4 known-false entries of v1 are not in it. To rebuild (prints only counts):

    python3 -I benchmark/policy_dev/strip_all.py

`tests/test_policy_dev_stripped.py` checks the ids, the order, the five fields, that the files are what the script
writes, and that no dropped field name or justification text is in the bytes.

## For a reader

A reader sees the policy, `stripped_all.jsonl` and the validator, and nothing else (prereg section 1). A reader
should not be shown this README, `compare.py` or its tests: they restate the comparison rules of the prereg, which
the reader does not see. The reader's brief needs only this command.

The readings file has one entry per line of `stripped_all.jsonl`, in the same order, and names the policy hash it
was read under (`policy_sha256`, the sha256 of `benchmark/READING_POLICY.md`). Check it with

    python3 -I benchmark/reading_schema.py READINGS.json --items benchmark/policy_dev/stripped_all.jsonl

It must print `0 error(s)`. A reader may fix what the validator rejects.

## Scoring

    python3 -I benchmark/policy_dev/compare.py R1.json R2.json

This writes `agreement_report.md` and `agreement.json` in this directory (`--out DIR` for another place) and prints
the result line: `RESULT: PASSED`, `RESULT: FAILED` or `RESULT: not measurable`. The JSON has every number of the
report, the exact fractions behind each kappa, the sha256 of both readings files, and one row per item saying in
which fields the readers differ.

The script refuses to run (exit code 2, nothing written) when either file fails the validator against the ids of
`stripped_all.jsonl`, when either file names a `policy_sha256` other than the last entry of the prereg's hash
list, or when `benchmark/READING_POLICY.md` no longer has that hash. There is no option to change the item list,
the 18 excluded items or a threshold. Nobody edits a reading after the two files are compared.

Tests: `uv run pytest -q tests/test_policy_dev_compare.py tests/test_policy_dev_stripped.py`.

## What the script computes

- **Compared form**: `item_form` of `benchmark/reading_schema.py`, for the full form; the same with free text
  masked, for the closed part.
- **Sets**: all 271 items; S = the items where at least one reader gave a form; S minus the 18 items the prereg
  lists (the bar subset).
- **For each set**, for the full form and for the closed part: whole-form agreement and per-field agreement
  (`n_agree / n`), and Cohen's kappa for `property` and `class_family`. For all items, also the kappa of the
  form / reason-code decision.
- **Free-text part**, for each set: of the items that agree on the closed part, how many still differ in the full
  form and in which field; and per field, of the items whose closed value agrees, how many agree on the full value.
- **The bar**, on the bar subset and the full form: at least 80% whole-form agreement, kappa at least 0.7 on
  `property` and on `class_family`. Fewer than 30 items in the subset: "not measurable".

Cohen's kappa is `(p_o - p_e) / (1 - p_e)`, with `p_o` the share of items on which the two categories are equal
and `p_e` the sum over categories of (share of reader 1 in it) x (share of reader 2 in it). It is computed in exact
fractions and is "not defined" when `p_e = 1`.

## Choices made before any reading existed

The prereg does not settle the points below. In each we took the stricter reading (the one that cannot raise an
agreement number or turn a fail into a pass), implemented it, and did not edit the prereg or the policy.

1. **Both readers give a reason code.** The prereg defines a field's value only for forms. We take the value of
   every field of such an item to be the reason code, as the prereg does for the kappa category: the readers agree
   on the field when the codes are equal. So per-field agreement and kappa are over the same items, and `p_o` of a
   kappa equals the field's `n_agree / n`. This affects the all-items numbers only. S and the bar subset contain
   no item with two reason codes, so the stricter number (without those items) is the one reported on S.
2. **Kappa category.** "The item's list of values, joined": we use the JSON text of the list, so two different
   lists can never fall into one category (a joined string could, if an `other:` text contained the separator).
3. **A kappa that is not defined does not meet "at least 0.7".** If the bar subset has 30 or more items and a
   kappa is not defined there, the result is FAILED. Kappa is also "not defined" on an empty set.
4. **What a symbol string is** (closed part). A string value in a slot the policy defines as "an integer or a
   symbol": `class_params.points`, `.order`, `.stages`, `.steps`, `.degree`, and `property_params.order`. Integers
   are closed values and are not masked, so `3` against `r` is a disagreement in the closed part too. The two
   words `"high"` and `"arbitrary"` of `property_params.order` are closed values and are not masked.
5. **No re-sorting after masking.** The claims of an item stay in the canonical order `item_form` gave them from
   the unmasked values, and so do `hypotheses` and `sub_checks`. Two readers whose `other:` texts sort differently
   can therefore still disagree in the closed part.
6. **Which `other:` values are masked.** Every string value of the form that starts with `other:`, wherever it is
   (`class_family`, `instance_name`, `property`, `class_params.problem`, `hypotheses`, `sub_checks[].param`).
   `premise:<property tag>` is a closed value. Of an `unlisted` tie only the `changes` object is masked; a reader
   who records the tie against one who does not is a disagreement in both parts.
7. **"Produced a full layer-A form"** means the item has `claims` in a file that passes the validator. There is no
   partial form.
8. **Thresholds are compared exactly**, in fractions, with no rounding: 32 of 40 passes the 80% condition, 31 of
   40 does not; a kappa of 0.6999 does not pass.
9. **"Not measurable" comes first.** With fewer than 30 items in the bar subset the result is "not measurable"
   whatever the three numbers are, and the report prints neither "passed" nor "failed". The numbers on S with the
   18 items left in are reported without a pass/fail line.
10. **"The closed part fails"** (prereg section 4, where the single revision goes). The script reports whether the
    closed part alone meets the same three thresholds on the bar subset. This is printed next to the bar, labelled
    as not the bar.
11. **The free-text part is reported two ways** (see above), since "how many still differ, and in which field" and
    "per-field agreement for both" can each be read either way.
12. **The pinned hash** is the last entry of the hash list in the prereg, read at run time. The script also
    refuses when the policy file on disk does not have that hash.

One property of `item_form` that the script inherits unchanged: claims with the same `property`, `class_family`
and `polarity` keep the order in which the reader wrote them, so two readers who write two such claims in opposite
order disagree on the item.
