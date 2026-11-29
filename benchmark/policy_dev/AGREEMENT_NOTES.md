# Reading policy, round 1: the preregistered result, and post hoc notes

This file has two parts. Part 1 repeats the preregistered result, with the numbers exactly as
`benchmark/policy_dev/compare.py` wrote them into `agreement_report.md` and `agreement.json`. Part 2 is POST HOC:
it was written after the score was known, it is not part of the bar, and nothing in it changes the result.

## Inputs of the run

| what | sha256 |
|---|---|
| `benchmark/policy_dev/readings_a1.json` | `2f75a9673ef27d41e70bd600c35d9e91ba88b17e223477035a6a580d93370bdb` |
| `benchmark/policy_dev/readings_a2.json` | `c70482fc23253b0e068b9d867c7fbae4bacf2c813432f3b0b7803f4501de6327` |
| `benchmark/READING_POLICY.md` | `692210aeb938dded2d6995d317b917c14501da200b2469adf1df57dfeec9fe82` |
| `benchmark/policy_dev/compare.py` | `acceb9731e5dacbabb02129ec1df7545ea02a6f09c5b131f46414bf754a95460` |
| `benchmark/policy_dev/stripped_all.jsonl` | `d2769fd7dd204ddc55a99ae4df2abcb00483bedfcedd19bf0f241d6314c5c128` |
| `benchmark/reading_schema.py` | `264e38e67086d68287d48360c6c9ed2056fa6150219df8f2a1dcd51193f68d88` |
| `benchmark/READING_POLICY_PREREG.md` | `6c15c9250a7d4c703c4527d5a9c466aa3432ee717e3e49cf54be72a8cf7ec9a8` |

Run at commit `3ba48467bce1282d994c5a88fc44f95246c4b930`. Both readings files passed the validator with
`0 error(s)`. The scoring command of `README.md` was run once, with reader a1 as R1 and reader a2 as R2:

    python3 -I benchmark/policy_dev/compare.py benchmark/policy_dev/readings_a1.json benchmark/policy_dev/readings_a2.json

It did not crash and `compare.py` was not edited. The two output files are committed as the script wrote them.

## Part 1. The preregistered result

    RESULT: FAILED (bar subset: S minus the 18 listed items, 219 items)

Of the 271 items, 234 are in S (at least one reader gave a form). Of the 18 listed items 15 are in S, so the bar
subset has 219 items, which is more than the 30 needed for the result to be measurable.

The bar (full form, bar subset):

| condition | value | threshold | met |
|---|---|---|---|
| full-form agreement | 133/219 (60.7%) | at least 80% | no |
| kappa on `property` | 0.914 | at least 0.7 | yes |
| kappa on `class_family` | 0.847 | at least 0.7 | yes |

The policy fails on full-form agreement alone. Both kappas are above their threshold.

The same three numbers in the other ways the prereg asks for. None of these is the bar.

| set | part | full-form agreement | kappa `property` | kappa `class_family` |
|---|---|---|---|---|
| S minus the 18 (219 items) | full form (the bar) | 133/219 (60.7%) | 0.914 | 0.847 |
| S minus the 18 (219 items) | closed vocabulary | 135/219 (61.6%) | 0.914 | 0.847 |
| S with the 18 left in (234 items) | full form | 148/234 (63.2%) | 0.920 | 0.857 |
| S with the 18 left in (234 items) | closed vocabulary | 150/234 (64.1%) | 0.920 | 0.857 |
| all items (271) | full form | 185/271 (68.3%) | 0.930 | 0.876 |
| all items (271) | closed vocabulary | 187/271 (69.0%) | 0.930 | 0.876 |

Closed part alone on the bar subset: "does not meet the three thresholds" (135/219 is below 80%). By section 4 of
the prereg this places the single revision at a rule or a vocabulary, not at the `other:` and symbol conventions.

Free-text part, on every one of the three sets: of the items that agree on the closed part (135, 150, 187), 2
still differ in the full form, both in `hypotheses`. So free text accounts for 2 of the 86 disagreements.

Form or reason code, over all 271 items: reader a1 gave 227 forms, 38 `not-checkable`, 6 `unresolved-reference`;
reader a2 gave 233 forms, 32 `not-checkable`, 6 `unresolved-reference`. Same decision on 263/271 (97.0%), kappa
0.888.

Per-field agreement on the bar subset under the prereg's rule (an item with a different number of claims, or with
one form against one reason code, counts as a disagreement in every field):

| field | full form | closed part |
|---|---|---|
| `scope` | 202/219 (92.2%) | 202/219 (92.2%) |
| `class_family` | 187/219 (85.4%) | 187/219 (85.4%) |
| `instance_name` | 202/219 (92.2%) | 202/219 (92.2%) |
| `class_params` | 177/219 (80.8%) | 177/219 (80.8%) |
| `property` | 201/219 (91.8%) | 201/219 (91.8%) |
| `property_params` | 198/219 (90.4%) | 198/219 (90.4%) |
| `quantifier` | 184/219 (84.0%) | 184/219 (84.0%) |
| `polarity` | 202/219 (92.2%) | 202/219 (92.2%) |
| `direction` | 200/219 (91.3%) | 200/219 (91.3%) |
| `hypotheses` | 179/219 (81.7%) | 181/219 (82.6%) |
| `alternative` | 182/219 (83.1%) | 182/219 (83.1%) |
| `sub_checks` | 202/219 (92.2%) | 202/219 (92.2%) |

The tables for the other two sets are in `agreement_report.md`.

By the prereg (section 3) the policy is now revised once, from the two development sets only, and measured again
with two fresh readers. Both rounds are reported.

---

## Part 2. POST HOC (not part of the bar)

Everything below was computed after the result above was known, by `posthoc_disagreements.py` in this directory
(written after the score; it reads the two readings files and scores nothing). Rerun it with

    python3 -I benchmark/policy_dev/posthoc_disagreements.py benchmark/policy_dev/readings_a1.json benchmark/policy_dev/readings_a2.json

No reading was re-scored under any other rule, and no rule is proposed here.

### Where the 86 disagreements are

All 86 items on which the readers disagree are in the bar subset. The 15 listed items that are in S all agree, and
so do the 37 items where both readers gave a reason code (they gave the same code every time).

| kind of disagreement | items |
|---|---|
| one reader gave a form, the other a reason code | 8 |
| both gave forms, with a different number of claims | 9 |
| both gave forms with the same number of claims, and some field differs ("aligned") | 69 |
| total | 86 |

### Disagreements by field (counts only)

The first column is the prereg's count on the bar subset (219 minus the agreeing items). It includes the 17 items
of the first two kinds above in every field. The second column counts only the 69 aligned items, where a field can
be compared claim by claim; it is the first column minus 17. `compare.py` does not split `class_params`, so for
`problem`, `dimension` and `time` the first column is the aligned count plus 17.

| field | disagreeing items, prereg rule | of these, aligned items |
|---|---|---|
| form versus reason code | 8 | |
| number of claims | 9 | |
| `property` | 18 | 1 |
| `class_family` | 32 | 15 |
| `scope` | 17 | 0 |
| `class_params.problem` | 24 | 7 |
| `class_params.dimension` | 24 | 7 |
| `class_params.time` | 28 | 11 |
| `class_params`, any key | 42 | 25 |
| `quantifier`, any key | 35 | 18 |
| `quantifier.params` | 25 | 8 |
| `quantifier.data` | 23 | 6 |
| `quantifier.cfl` | 22 | 5 |
| `quantifier.scheme` | 19 | 2 |
| `hypotheses` | 40 | 23 |
| `alternative` | 37 | 20 |
| `property_params` | 21 | 4 |
| `direction` | 19 | 2 |
| `instance_name`, `polarity`, `sub_checks` | 17 each | 0 each |

An item can differ in several fields, so the columns do not add up to 86.

Form versus reason code, the 8 items: 6 are `not-checkable` for a1 and a form for a2; 1 is `unresolved-reference`
for a1 and a form for a2; 1 is a form for a1 and `unresolved-reference` for a2.

Number of claims, the 9 items: a1 gives one claim and a2 two in 7; a1 gives two and a2 one in 2.

### The ten most frequent patterns

A pattern is (field, value of a1, value of a2) on one pair of claims of an aligned item, or the number of claims,
or the form / reason-code decision. For `hypotheses` and `alternative` it is one entry that only one reader has.
Each pattern is counted once per item. Patterns overlap: one item often shows two or three of them. There are 60
distinct patterns in all; the two at rank 9 and 10 have 4 items each and every later one has 3 or fewer.

| # | items | field | reader a1 | reader a2 | one item |
|---|---|---|---|---|---|
| 1 | 13 | `alternative` | no tie T3 | `{"tie": "T3"}` | `zhang_shu_2010_maxprinciple:12` |
| 2 | 9 | `class_family` | `conservative_scheme` | `eno` | `fjordholm_mishra_tadmor_2012_tecno:09` |
| 3 | 8 | `quantifier.params` | `universal` | `none` | `fjordholm_mishra_tadmor_2012_tecno:09` |
| 4 | 7 | number of claims | 1 | 2 | `gottlieb_shu_1998_tvdrk:04` |
| 5 | 6 | `class_params.time` | `semi_discrete` | `unspecified` | `heoc_1986_eno3:02` |
| 6 | 6 | form or reason code | `not-checkable` | a form | `henrick_aslam_powers_2005_mapped:05` |
| 7 | 5 | `class_params.problem` | `scalar_conservation_law` | `hyperbolic_system` | `jiang_shu_1995_weno:03` |
| 8 | 5 | `class_params.time` | `explicit` | `unspecified` | `osher_tadmor_1985_convergence:02` |
| 9 | 4 | `alternative` | `{"tie": "unlisted", "changes": {"class_params.problem": "hyperbolic_system"}}` | no such tie | `jiang_shu_1995_weno:03` |
| 10 | 4 | `hypotheses` | `premise:ssp` | not present | `mfa_oslo_notes:20` |

What the example items show, field by field:

1. `zhang_shu_2010_maxprinciple:12`: both readers give the same two class claims; on the limiter claim a1's
   `alternative` is `[]` and a2's is `[{"tie": "T3"}]`. In all 13 items the scope is the same (`class`) for both
   readers; the difference is only whether the tie to the instance reading is recorded.
2. `fjordholm_mishra_tadmor_2012_tecno:09`: `class_family` is `conservative_scheme` for a1 and `eno` for a2. All 9
   items come from this one source.
3. Same item: on the `entropy_stability` claim, `quantifier.params` is `universal` for a1 and `none` for a2. On
   the `order_of_accuracy` claim both readers have `universal`.
4. `gottlieb_shu_1998_tvdrk:04`: a1 gives one `ssp_coefficient` claim (`claim: optimal_in_class`); a2 gives two
   (`optimal_in_class` and `value`). Five of the 7 items are sentences of this kind. The other two are
   `chen_shu_2017_esdg:14` (a1 one class claim over numerical fluxes, a2 one instance claim per named flux) and
   `henrick_aslam_powers_2005_mapped:08` (a2 adds a `coefficient_condition` claim for a clause a1 dropped).
5. `heoc_1986_eno3:02`: `class_params.time` is `semi_discrete` for a1 and `unspecified` for a2.
6. `henrick_aslam_powers_2005_mapped:05`: a1 gives `not-checkable`; a2 gives a `convergence_rate` form with
   `order: "optimal"`. Three of the 6 items are order words with no number (this one, and
   `hu_adams_shu_2013_pp_flux_limiter:03` and `:07`, where a2's property is
   `other:maintain the formal order of accuracy`). The other three are
   `henrick_aslam_powers_2005_mapped:06`, `borges_costa_don_2006_wenoz:02` and `chandrashekar_2013_kep_es:02`.
7. `jiang_shu_1995_weno:03` ("for conservation laws ..."): `class_params.problem` is `scalar_conservation_law`
   for a1 and `hyperbolic_system` for a2.
8. `osher_tadmor_1985_convergence:02`: `class_params.time` is `explicit` for a1 and `unspecified` for a2.
9. `jiang_shu_1995_weno:03`: a1 records the tie that goes with pattern 7; a2, having taken the system reading as
   primary, records none. Four of the five items of pattern 7 show it.
10. `mfa_oslo_notes:20` ("If ... the forward Euler method (5.44) is TVD, then ..."): `hypotheses` has
    `premise:ssp` for a1 and `premise:tvd` for a2. In the other three items a2 has `premise:stability`.

In patterns 5 and 8 together (11 items) it is always a2 who leaves `time` unspecified.

### Which patterns the readers predicted

Each reader handed in a list of places where it found the policy underdetermined. We have these lists only as our
own summary of the readers' words, not as files in the repository, so the matching below is ours.

| # | pattern | in a1's list | in a2's list |
|---|---|---|---|
| 1 | T3 recorded or not | in part: "class vs instance with a free degree" | in part: named schemes with a free order read as a class with T3 (covers the 4 items of that source, not the other 9) |
| 2 | `conservative_scheme` vs `eno` | in part: "family order" is listed, this pair is not | yes: named schemes with a free order go to family `eno` |
| 3 | `quantifier.params` universal vs none | no | yes: `none` when the symbol is not in the predicate |
| 4 | one claim vs two | yes for the 5 optimal-method items: one `optimal_in_class` claim, not also a value claim | yes for the same 5: two claims |
| 5, 8 | `time` given vs `unspecified` | no | in part: `unspecified` for construction sentences; several of the 11 items are not construction sentences |
| 6 | `not-checkable` vs a form | yes for 3 of 6: order words without a number give no form | yes for the same 3: order with no number written as "optimal" |
| 7, 9 | scalar vs system for bare "conservation laws" | yes: took scalar, with a tie | yes: took `hyperbolic_system` |
| 10 | premise on forward Euler | yes: `premise:ssp` | yes: `premise:tvd` / `premise:stability` |

Every one of the ten patterns is on at least one reader's list, in whole or in part. Patterns 4, 6, 7, 9 and 10
were named by both readers, each stating the opposite choice. Listed by a reader but not among the ten: several
problems in one sentence; conditions over conjoined predicates; "DG or finite volume" split or not (2 items of
"number of claims 2 against 1" and one `class_params.base` difference); Lax-Friedrichs as central or conservative
(no item in the top ten); `problem` and `dimension` left unspecified when no PDE is printed (`dimension` differs
in 7 aligned items, in both directions); two property rows fitting one sentence.

### Limitations

- Both readers are sessions of the same language model family. Their agreement overstates what two independent
  readers would reach (prereg section 6a). The result is a fail even so.
- Reader a1 reports that it read every sentence in full but only the first 260 to 330 characters of the scheme
  field and the first 50 to 70 of the hypotheses field, with a keyword scan of the rest. Some of the differences in
  `class_params` and `hypotheses` may come from that and not from the policy. We did not try to separate the two.
  [Corrected 2026-11-29: this bullet speaks only of a1, and that is wrong. Reader a2 also worked from cut fields
  and did not report it. In each of the two sessions 260 of the 271 items had at least one field that was not
  delivered whole. See the section added at the end of this file.]
- Reader a2 reports one pass with no second look. [Added 2026-11-29: the report does not mention that a2 worked
  from a file with the scheme text cut and without the hypotheses; see the end of this file.]
- The scratch files of both readers lay in a shared temporary directory. Each reader states that it opened nothing
  of the other's. We cannot check this from the repository.
- Two claims with the same `property`, `class_family` and `polarity` keep the order in which the reader wrote
  them (validator behaviour, noted in `README.md`). Two readers who write such claims in opposite order disagree on
  the item, and the claim-by-claim pairing of this part then compares the wrong claims. We did not count how many
  of the 69 aligned items this touches.
- The patterns pair claims by position and count each pattern once per item. They describe where the forms
  differ. They do not say which reader followed the policy.
- Agreement is not correctness (prereg section 6). The 133 agreed forms were not checked by anyone.
- The reader gap lists are quoted from our summary, as said above.

### Candidate policy rules, not applied

Topics where a rule or a vocabulary entry would have decided a top-ten pattern. None was applied, and nothing was
re-scored.

1. When tie T3 must be recorded on a class claim.
2. The family of a named scheme that is built on a reconstruction and has a free order.
3. `quantifier.params` when the symbol is in the scheme but not in the predicate.
4. "The optimal method is M, with coefficient c": one claim or two.
5. `class_params.time` when the sentence is about a reconstruction, a flux or a property implication.
6. Order words with no number ("optimal order", "formal order"): a form or `not-checkable`.
7. Bare "conservation laws": scalar or system, and which side carries the tie.
8. The premise tag for "if forward Euler is TVD / strongly stable".
9. "DG or finite volume schemes": one base or two claims.
10. `problem` and `dimension` when no PDE is printed in the item.

---

## Added 2026-11-29, after the notes above: what the two readers were shown

POST HOC, like Part 2, and written a day after it. It was done before any round-2 reader existed.

### The check

`benchmark/policy_dev/delivery_check.py` takes the items file and the record of one reader session (the stream of
what the session was shown, which we keep outside this repository). For every item and each of its five fields
(`id`, `sentence`, `scheme`, `hypotheses`, `location`) it asks whether the complete text of the field occurs in
the tool output that the top-level session was shown, after any truncation by the tool. A field is

- whole, when its text occurs there in one piece;
- sliced, when it is covered from start to end by pieces of 200 or more characters, each of which occurs there;
- partial, otherwise.

Whitespace is ignored. The text is searched as it stands, as a JSON string literal and as a Python repr. For a
field that is a list or an object, every string in it must pass. The script is tested on a synthetic record
(`tests/test_policy_dev_delivery.py`). No session record is in this repository.

### Round 1

The numbers of this section were computed outside the repository from the two readers' session records; not
reproducible from this repository. 271 items times 5 fields is 1355 (item, field) pairs per reader.

| reader | whole | sliced | partial | `scheme` not whole | `hypotheses` not whole | `location` not whole |
|---|---|---|---|---|---|---|
| a1 | 829 | 2 | 524 | 210 items | 242 items | 74 items |
| a2 | 969 | 1 | 385 | 125 items | 257 items | 4 items |

The last three columns count sliced and partial together, so they add up to the sum of the two columns before
them (526 for a1, 386 for a2). In each session, 260 of the 271 items had at least one field that was not
delivered whole. `sentence` was delivered whole for all 271 items in both sessions.

Read from the readers' own print commands in the records (also outside the repository):

- a1's display script cut the scheme text at 450 characters and later at 300, and each hypothesis at 90 and later
  at 60, and scanned the rest for keywords. a1 reported its truncation (the limitation bullet above gives the
  figures of its report).
- a2's first full print (about 41.5 KB) was shortened by the tool to a preview of about 2 KB. a2 then worked from
  a compact file with the scheme text cut at 280 characters and no hypotheses, and printed the full fields for 17
  chosen items only. a2's report ("one pass with no second look") did not mention this.

### What it means

Round 1 therefore measured two readers who mostly read the sentence, a truncated scheme and little of the
hypotheses.

This does NOT change round 1's FAILED, and it is NOT evidence that the policy would have passed if the fields had
been read. It is the measured reason for the reading requirements of section 9.3 of the prereg.

### Limits

- Delivery is not attention. A text that reached the session whole may still not have been used.
- Only strings are matched. A spelling of a field that the script does not foresee counts as not delivered. That
  is why the readers' print commands were read as well: the cuts above are in the commands themselves.
- The session records are not public. An outside party cannot repeat the count; it is our statement.
- We did not try to say which of the 86 disagreements come from the cut fields and which from the policy.
