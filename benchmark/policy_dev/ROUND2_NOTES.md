# Reading policy, round 2: notes written AFTER the score was seen (post hoc)

**Who wrote this.** An automated language-model session that had seen the score. It ran the frozen scorer once,
committed the two files the scorer wrote, and then wrote this file. Nothing here is part of the preregistered
record. The record is `round2.json` and `round2_report.md`, as `score_round2.py` wrote them; they were not
edited. Where this file and the record differ, the record is right.

The readers are two automated language-model sessions of one model family (labels `b1` and `b2`).

## The run

| what | value |
|---|---|
| commit the scorer ran at (`git rev-parse HEAD` before the record was committed) | `556add17e456f26a709db20e05b49badbae58c28` |
| exit code | 0 |
| `python3 --version` | Python 3.12.3 |
| runs | one |

Command, from the repository root (prereg 9.8), with no `--demo-policy-hash` and no `--out`:

    python3 -I benchmark/policy_dev/score_round2.py benchmark/policy_dev/readings_b1.json benchmark/policy_dev/readings_b2.json benchmark/policy_dev/lengths_b1.json benchmark/policy_dev/lengths_b2.json

It printed four lines. The first three:

    RESULT (round 2): PASSED (bar subset: S minus the 18 and the 6 new example items, 208 items)
    field lengths, reader b1: 0 mismatch(es)
    field lengths, reader b2: 0 mismatch(es)

The fourth line names the two files it wrote, by their absolute path on our machine; it is left out here.

Before the run, the sha256 of the four scorer files and of the policy were compared with prereg 9.8 and section 8:
equal. They were equal again after it. The same five hashes are in the record (`scorer_sha256`, `policy_sha256`).

| file | sha256 |
|---|---|
| `round2.json` | `f5411d63f6ab1d3837dc64d0b776a9274f7b6068f64018c6a70421b552657ebf` |
| `round2_report.md` | `28dd29e8b52b6cb572ec5a53198932b21ca6afbf1a4be6f0fdce9bb095e7f684` |
| `readings_b1.json` (`readings[0].sha256`) | `d4dc9093f1b0e46269e1be9158e6eb207c0d7ad46dd17c53e1b15218701d43d6` |
| `readings_b2.json` (`readings[1].sha256`) | `49211ccb97f445f34c62c4e044c2cf30fc27bd3ea00d6bc543a32e2c8aed3923` |

`tests/test_policy_dev_round2_record.py` holds these hashes. It also runs the scorer again into a temporary
directory and compares the two files it writes with the committed ones, byte for byte. That is a check of the
record, not a second scoring. The record holds the two lengths paths as they were typed
(`field_lengths[].file`), so it is reproduced byte for byte only by the command above, run from the repository
root.

## 1. The decision (prereg 9.1, on the subset of 9.2)

`result`: `"passed"`. The bar subset is `subsets.bar` (208 items: S, 229 items by `n_S`, minus the 15 of the 18
listed items that are in S, minus the six new example items).

| condition | round 2 | key in `round2.json` | bar | met | round 1 (219 items) |
|---|---|---|---|---|---|
| full-form agreement | 167/208 (80.3%) | `subsets.bar.full.full_form` | at least 80% | yes | 133/219 (60.7%) |
| kappa on `property` | 0.950 | `subsets.bar.full.kappa.property.kappa` | at least 0.7 | yes | 0.914 |
| kappa on `class_family` | 0.945 | `subsets.bar.full.kappa.class_family.kappa` | at least 0.7 | yes | 0.847 |

Round 1 FAILED on full-form agreement; round 2 PASSED. The round-1 numbers are from `agreement_report.md`.

**The margin is one item.** 80% of 208 is 166.4, so 167 is the smallest number of agreeing items that passes.
With one agreement fewer the result would be 166/208 (79.8%) and FAILED. This is arithmetic on the record, not a
second score.

The variants of 9.2. Neither is the bar.

| subset | key | items | full form | closed part | kappa `property` | kappa `class_family` |
|---|---|---|---|---|---|---|
| the bar | `subsets.bar` | 208 | 167/208 (80.3%) | 168/208 (80.8%) | 0.950 | 0.945 |
| (a) S minus the original 18 only | `subsets.S_minus_18_only` | 214 | 172/214 (80.4%) | 173/214 (80.8%) | 0.951 | 0.946 |
| (b) the round-1 bar items that are in round 2's S | `subsets.round1_bar_in_S` | 212 | 172/212 (81.1%) | 173/212 (81.6%) | 0.960 | 0.955 |
| all items (reported only) | `all_items` | 271 | 227/271 (83.8%) | 228/271 (84.1%) | 0.957 | 0.953 |

Round 1 beside them: bar subset 133/219 (60.7%), closed part 135/219 (61.6%); all items 185/271 (68.3%).
Variant (b) is the nearest to a like-for-like set (212 of round 1's 219 items); it is still two different pairs
of readers under two different policies.

Form or reason code (`decision`): b1 gave 229 forms, 36 `not-checkable`, 6 `unresolved-reference`; b2 gave 228,
36 and 7. Same decision on 269/271 (99.3%), kappa 0.973. Round 1: 263/271 (97.0%), kappa 0.888.

Free text (`subsets.bar.free_text`): of the 168 items that agree on the closed part, 1 still differs in the full
form, in `hypotheses`.

## 2. The secondary endpoint (prereg 9.4; not part of pass or fail)

Share of scored claims that both readers send to the same layer-B entry, matched as multisets inside an item.
Keys: `subsets.<subset>.secondary` (`n_agree`, `n`, `agree_kind`, `agree_miss`, `disagree`).

| subset | claims | same entry | agree on a kind | agree on a miss | disagree |
|---|---|---|---|---|---|
| the bar (208 items) | 280 | 258 (92.1%) | 29 | 229 | 22 |
| (a) (214 items) | 290 | 268 (92.4%) | 31 | 237 | 22 |
| (b) (212 items) | 287 | 268 (93.4%) | 31 | 237 | 19 |
| round 1, its bar subset (219 items), post hoc, from `REVISION_NOTES.md` | 291 | 261 (89.7%) | 32 | 229 | 30 |

What it is made of: on the bar subset, 229 of the 258 agreements (88.8%) are two readers agreeing on a miss, that
is, agreeing that the table has no entry for the claim. 29 are agreements on a kind. The endpoint was chosen
after round 1 was seen (9.4) and cannot change the decision.

## 3. Field lengths (prereg 9.3)

`field_lengths`: reader b1, 271 items, 0 mismatches, no problem reported; reader b2, the same. Every length a
reader reported equals the length of the field in `stripped_all.jsonl`. As 9.3 says, this shows that the
reader's print script ran over every item, nothing more.

## 4. The delivery check (prereg 9.3)

The numbers of this section were computed outside the repository from the two readers' session records; not
reproducible from this repository. They were given to the writer of this file, who could not recompute them.

| reader | tool results | characters delivered | (item, field) pairs whole | sliced | partial |
|---|---|---|---|---|---|
| b1 | 49 | 310,434 | 1355 of 1355 | 0 | 0 |
| b2 | 72 | 335,569 | 1355 of 1355 | 0 | 0 |
| round 1, a1 | | | 829 of 1355 | | |
| round 1, a2 | | | 969 of 1355 | | |

Both print scripts were read by us: every field was printed complete with its length, with a character budget
per batch, and the sidecar was written from the printed lengths. This is delivery, not attention: a text that
reached the session whole may still not have been used.

**The sentence of 9.3 "The readers are not told of this check" was not kept** (prereg 9.9, written before the
scorer was run). The tool that starts a reader session showed it the subject lines of the five most recent
commits of its start commit; those lines say that a delivery check exists, that the secondary endpoint matches
claims as multisets, and that the scorer is frozen. Reader b2 reported this itself and names one item
(`guermond_popov_2016_invariant_domains:05`) where the knowledge crossed its mind; that b1 saw the same lines is
inferred from how the tool works and is not recorded. Nothing was re-run and no reader was replaced; the limit
is 9.6 (viii).

## 5. What the two readers say about their own procedure

From the readers' own reports as given to the writer of this file, and from `gaps_b1.md` and `gaps_b2.md`. The
counts marked "checked" were recounted from the committed files.

| | b1 | b2 |
|---|---|---|
| batches | 16, of 12 to 17 thousand characters | 15, each under 19,000 characters |
| mechanical fields | filled by a small helper of its own (unstated tags, CFL and data quantifiers, direction `none`) | also a helper for the mechanical fields |
| passes | one pass; a second look over its gap items from text already read | one pass, then a second look at every item it lists |
| readings changed in the second look | none | two: `zhang_shu_2010_maxprinciple:12`, `harten_1982_highres:11` |
| readings changed during the pass | one: `tadmor_2003_acta:21` | none reported |
| forms / reason codes | 229 / 42 (checked: `decision.counts[0]`) | 228 / 43 (checked: `decision.counts[1]`) |
| claims | 305 (counted from `readings_b1.json`) | 308 (its count; checked from `readings_b2.json`) |
| gaps, its own count | 84 | 73 |
| slips reported | none | the start-up commit subjects, two git commands after its readings were final (prereg 9.9) |

Both made their scratch directory by other means than `mktemp -d`, which the tool refused.

The two gap counts do not count the same thing. b1's 84 is the number of lines of its Gaps section; those lines
name 121 distinct items. b2's 73 is a number of items, one per line; it names 10 more as repeating an earlier
gap (83 items), and 2 more only in its list of rules in conflict (85).

**Items in both gaps files** (counted by a throwaway script that expands the ids in the two Gaps sections; the
script is not committed): 71 items are among b1's 121 and b2's 83; 72 when b2's list of rules in conflict is
included. Of those 72, 67 are in the bar subset, and the readers disagree on 24 of the 67.

Seen from the disagreements: of the 41 disagreeing items of the bar subset, 32 are named in b1's gaps file, 30 in
b2's, 24 in both, and 3 in neither (`tadmor_2003_acta:10`, `tadmor_2003_acta:13`,
`ketcheson_2019_relaxation_rk:03`). 122 of the 208 bar items are named in at least one gaps file; 84 of those
122 agree.

**Rule numbers both readers name** in their Gaps sections (numbers of the form N.M found in both files; 4.1 to
4.3 are the vocabulary sections of the policy): 1.1, 1.3, 1.7, 1.8, 1.9, 1.10, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11,
3.1, 3.4, 3.6, 4.1, 4.2, 4.3, 5.7, 7.2. That is 20 numbers; 13 of them are sub-rules added in the revision (1.7,
1.8, 1.9, 1.10, 2.7, 2.8, 2.9, 2.10, 2.11, 3.4, 3.6, 5.7, 7.2). This is an observation, not a proposal.

What differed between the readers, as far as the reports say: b2's second look changed two readings and b1's
changed none; b1 changed one reading during its pass so that two of its own items agree with each other
(`tadmor_2003_acta:21` and `chen_shu_2017_esdg:01`; the readers disagree on both). Prereg section 1 allows a
reader to change its file until the two files are compared.

Three facts about items a reader singles out, stated because the margin is one item. They are observations; no
reading was re-scored.

- `zhang_shu_2010_maxprinciple:12` is in the bar subset and the readers agree on it (one claim each). b2 says its
  first pass had two claims there and its second look dropped one.
- `guermond_popov_2016_invariant_domains:05`, the item of b2's reported slip, is in the bar subset and the
  readers agree on it: both wrote two claims with the same form. b1's gaps file describes the same choice; b1
  reports no exposure.
- `harten_1982_highres:11` is one of the six new example items, so it is outside the bar; the readers disagree
  on it.

## 6. The confound, and the other limits of prereg 9.6 that bear on the number

- **9.6 (vii), the confound.** Round 2 changed the policy AND the reading at once: the policy was revised, and
  every field was delivered whole (section 4 above), where in round 1 most items had a field that was not.
  Agreement on the bar went from 133/219 to 167/208. Whatever the difference, it is not attributed to the
  revised rules or to the complete reading. This design cannot separate them.
- **9.6 (i), in-sample.** The revision was written from the round-1 disagreements on these same 271 items. The
  pass says that the revised policy decides these items for two fresh readers, by one item. It does not say that
  it decides new sentences. v4 remains the only clean test.
- **9.6 (ii) and 6 (a), one model family.** Both readers, and the reviser, are sessions of one model family.
  Their agreement overstates the agreement of independent readers.
- **9.6 (iii), the six new example items.** The policy grew by twenty sub-rules and prints six more items as
  examples. Those six are outside the bar subset. With them left in (variant (a)) the count is 172/214.
- **9.6 (vi), the reviser read cut fields.** The rules that turn on `scheme` and `hypotheses` were written from
  partial views of those fields.
- **9.6 (viii), the readers' exposure** (section 4 above and prereg 9.9).
- Agreement is not correctness (section 6). The 167 agreed forms were not checked by anyone.

## 7. Disagreements by field (bar subset)

The first column is the prereg's count: 208 minus `n_agree` of `subsets.bar.full.fields.<field>` in
`round2.json`. An item with a different number of claims, or with one form against one reason code, counts in
every field; there are 7 such items. The second column counts only the 34 aligned items (both readers gave forms
with the same number of claims). It is POST HOC, from `posthoc_round2.py` in this directory, written after the
score: it reads the two readings files and `round2.json`, prints, writes nothing and scores nothing. It pairs
the claims by position in the round-2 order (`item_form`). Rerun it with

    python3 -I benchmark/policy_dev/posthoc_round2.py benchmark/policy_dev/readings_b1.json benchmark/policy_dev/readings_b2.json

| field | disagreeing items, prereg rule | of these, aligned items | round 1, prereg rule (of 219) |
|---|---|---|---|
| `hypotheses` | 25 | 18 | 40 |
| `quantifier` | 21 | 14 | 35 |
| `class_params` | 16 | 9 | 42 |
| `alternative` | 12 | 5 | 37 |
| `scope` | 11 | 4 | 17 |
| `class_family` | 11 | 4 | 32 |
| `instance_name` | 11 | 4 | 17 |
| `direction` | 11 | 4 | 19 |
| `property` | 10 | 3 | 18 |
| `property_params` | 10 | 3 | 21 |
| `polarity` | 7 | 0 | 17 |
| `sub_checks` | 7 | 0 | 17 |

An item can differ in several fields, so the columns do not add up to 41.

Kinds of disagreement (post hoc script):

| kind | bar subset (41) | all 271 items (44) |
|---|---|---|
| one reader gave a form, the other a reason code | 1 | 1 |
| both gave a reason code, not the same one | 0 | 1 |
| both gave forms, with a different number of claims | 6 | 6 |
| both gave forms with the same number of claims ("aligned") | 34 | 36 |

The three disagreeing items outside the bar subset: `harten_1982_highres:11` (a new example item),
`barsukow_uzh_notes:01` (one of the 18 listed items; the readers differ in `direction`, `quantifier.cfl` and a
`cfl_bound` tag) and `borges_costa_don_2006_wenoz:04` (two different reason codes; not in S).

Inside the aligned items of the bar subset, by key (post hoc): `quantifier.cfl` 5, `quantifier.scheme` 5,
`quantifier.data` 3, `quantifier.params` 2; `class_params.time` 4, `class_params.base` 2, `dimension`, `order`
and `problem` 1 each.

## 8. The most frequent patterns (observations only)

A pattern is (field, value of b1, value of b2) on one pair of claims of an aligned item, or the number of claims,
or the form / reason-code decision; for `hypotheses` and `alternative` it is one entry that only one reader has.
Each is counted once per item, and patterns overlap. There are 54 distinct patterns on the bar subset; none has
more than 4 items, and every pattern below the table has 2 or fewer. (Round 1: 60 patterns, the largest with 13
items.)

| items | field | reader b1 | reader b2 | one item |
|---|---|---|---|---|
| 4 | `scope` | `class` | `instance` | `zhang_shu_2010_maxprinciple:09` |
| 4 | `quantifier.scheme` | `universal` | `single` | the same four items |
| 4 | `direction` | `sufficient` | `none` | `zhang_shu_2010_maxprinciple:03` |
| 4 | `quantifier.cfl` | `not_applicable` | `unstated` | `mfa_oslo_notes:11` |
| 4 | number of claims | 1 | 2 | `gottlieb_shu_tadmor_2001_ssp:19` |
| 3 | `alternative` | no tie T3 | `{"tie": "T3"}` | `zhang_shu_2011_survey:14` |
| 3 | `hypotheses` | `data_condition` | not present | `guermond_popov_2016_invariant_domains:01` |
| 3 | `quantifier.data` | `restricted` | `universal` | the same three items |
| 3 | `hypotheses` | not present | `unstated:cfl` | `tadmor_2003_acta:10` |

What the items show:

- Class or instance (4 items: `zhang_shu_2010_maxprinciple:09`, `tadmor_2003_acta:13`, `:17`,
  `chen_shu_2017_esdg:08`): b1 reads a class with a universal quantifier, b2 one scheme. b1's gaps file names
  rule 2.7 at three of the four.
- A condition one reader records and the other does not (`hypotheses`, 18 aligned items in all). Among them: a
  `data_condition` with `quantifier.data` (3), a premise or a condition tag (`premise:entropy_stability`,
  `premise:ssp`, `premise:conservation`, `coefficient_condition` twice, `flux_condition` twice), an `other:` text
  (`tadmor_2003_acta:21`, `chen_shu_2017_esdg:01`, `ketcheson_2019_relaxation_rk:10`). `direction` follows in 4
  items: `sufficient` for the reader who recorded a condition, `none` for the other.
- `time` and the CFL quantifier together (`tadmor_2003_acta:10`, `:11`, `chandrashekar_2013_kep_es:06`,
  `mfa_oslo_notes:11`): where the readers differ on `class_params.time` or on the family, `quantifier.cfl` and
  the `unstated:cfl` tag differ with it.
- Number of claims (6 items): b2 has one claim more in 5 (a coefficient or order claim beside the main one, or
  one claim per time discretisation), b1 in 1 (an `other:` property kept).
- T3 recorded or not (3 items), T5 recorded or not (2 items, one in each direction).
- Family (4 items), each a different pair of families.

None of this says which reader followed the policy, and no rule is proposed.

## 9. The consequence (prereg 9.7)

Quoted:

> - PASSED: the policy is frozen. v3 is re-read under it, then v4 (section 5).

> Both rounds are reported whatever round 2 gives. There is no third round.

Both rounds, side by side: round 1 FAILED with 133/219 (60.7%); round 2 PASSED with 167/208 (80.3%), by one
item, under the limits of section 6 above.

Added 2026-11-29, after the merge; nothing above is changed. The commit named in the table as the one the scorer ran at, `556add1`, was rebased when this branch was merged: on main the same commit (same patch, author date and subject) is `693daff` (`git log --oneline -5 -- benchmark/READING_POLICY_PREREG.md`). Its author date precedes that of the score commit `369ed42`, of which it is the parent, and `tests/test_policy_dev_round2_record.py` shows that the record is reproduced from the committed files.
