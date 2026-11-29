# Reading policy: the one revision after round 1

Round 1 failed (133/219, 60.7%; `agreement_report.md`). The preregistration allows one revision, from the two
development sets only, and a second measurement with two fresh readers. This file records the revision. It was
written on 2026-11-29, before any round-2 reader existed.

**Nothing in this file predicts the result of round 2.** The "hand replay" columns below say what each new rule
gives on round-1 items when the rule's author applies it by hand. That is not a blind reading. We give no estimate
of what agreement "would have been", and none can be derived from these tables.

Each statement below is labelled: **measured** (a script counted it), **by hand** (the reviser read the item and
applied the rule), or **our choice**.

- Revised policy: `benchmark/READING_POLICY.md`, sha256
  `6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0`, committed by itself, first.
- Rules for round 2: `benchmark/READING_POLICY_PREREG.md`, section 9.
- Neither readings file was edited. Round 1 was not re-scored. `agreement.json` and `agreement_report.md` are
  byte-identical to the round-1 commit (a test holds their sha256).

## 1. How a direction was chosen (our choice)

Three tests, in this order.

1. Where the principle of rule 6 applies (the weaker claim the text certainly makes is primary, the other reading
   is recorded as a tie), follow it. This decided one topic: bare "conservation laws".
2. Where an existing rule or a printed example of the first version already decides the case, follow it. This
   decided: the family of a scheme built on an ENO reconstruction (rule 2.3, first family that fits); the premise
   on forward Euler (4.3 selects a row by wording and family); order words with no number (rule 5.5 and N5); what
   a resolved reference brings (rules 2.4 and 3.2); "DG or finite volume" (step 4 splits conjoined subjects of
   different families); `explicit` for a scheme named "upwind" (a printed example).
3. Otherwise, record what is printed and infer nothing (`unspecified` when no time discretisation is printed).

No direction was chosen because one reader took it more often, and none by what the layer-B lookup can read.
`benchmark/reading_layer_b.py` was opened only after the policy was committed. The audit of section 4 was
computed after the policy was committed, and no rule was changed after it.

## 2. The rules added

"Decides" lists round-1 items of the pattern and what the rule gives, **by hand**. "a1" or "a2" after an item
means that the rule's outcome on the field of the pattern is the one that reader wrote; "neither" means it is a
third outcome. The item counts of the patterns are **measured** (`AGREEMENT_NOTES.md`).

### The ten candidate topics of `AGREEMENT_NOTES.md`

| # | topic | rule | direction | reason (one sentence) | decides, by hand | leaves open |
|---|---|---|---|---|---|---|
| 1 | when T3 is recorded | 2.7 (and 6.1) | T3 exactly when neither a free element nor a fixed scheme can be quoted from the sentence and the `scheme` field | this keeps rule 2.5 and turns "leave open" into a test of what is printed | 15 items. T3: `zhang_shu_2010_maxprinciple:12` (limiter claim), `harten_1982_highres:11` (a2). No T3: `osher_tadmor_1985_convergence:05`, `fjordholm_mishra_tadmor_2012_tecno:10`, `:14`, `:15`, `zhang_shu_2010_euler_positivity:05`, `:08`, `kurganov_tadmor_2000_central:09`, `:10`, `chen_shu_2017_esdg:11`, `:12` (a1); `kurganov_tadmor_2000_central:06` (a2). Neither: `fjordholm_mishra_tadmor_2012_tecno:11` (no free element is printed and the scheme has a name of 4.2, so the rule gives scope `instance`, which neither reader wrote); `guermond_popov_2016_invariant_domains:04` (no T3 on either claim; each reader had it on at least one) | whether a symbol in a `scheme` field counts as "a function mentioned with no formula" is still a reading: `osher_tadmor_1985_convergence:05` (Q(f)) and `zhang_shu_2010_euler_positivity:05` (ε) rest on that |
| 2 | family of a named scheme built on a reconstruction | 2.8, and a sentence in 4.2 | `eno` | rule 2.3 takes the first family that fits, and `eno` is before `conservative_scheme` | the 9 items `fjordholm_mishra_tadmor_2012_tecno:09` to `:17`: `eno` (a2) | none |
| 3 | `quantifier.params` when the symbol is not in the predicate | 1.8 | one value per subject of the sentence, from letters printed in the sentence | two claims about one class should not carry two quantifiers over that class | 8 items. `universal`: `fjordholm_mishra_tadmor_2012_tecno:09`, `:12`, `ketcheson_2019_relaxation_rk:09`, `:11`, `kurganov_tadmor_2000_central:08`, `chen_shu_2017_esdg:13`, `:15` (a1). `none`: `gottlieb_shu_tadmor_2001_ssp:05` (a2; the letter m is only in the `scheme` field) | which letters are "parameters of the scheme" is a short list in the rule; a letter outside the list is undecided |
| 4 | "the optimal method is M, with coefficient c" | 1.10 | two claims | both "optimal" and the number are printed; one claim drops one of them | 5 items: `gottlieb_shu_1998_tvdrk:04`, `:05`, `:07`, `gottlieb_shu_tadmor_2001_ssp:08`, `:09`: two claims (a2) | none |
| 5 | `class_params.time` | 2.10, and a sentence in 4.2 | what is printed, or what a name of 4.2 fixes; else `unspecified` | a reconstruction or a flux formula prints no time discretisation | 11 items. `unspecified`: `heoc_1986_eno3:02`, `fjordholm_mishra_tadmor_2012_tecno:06`, `:07`, `:08`, `chandrashekar_2013_kep_es:07`, `:08`, `:14`, `osher_tadmor_1985_convergence:02`, `barsukow_uzh_notes:15` (a2). `explicit`: `gottlieb_shu_tadmor_2001_ssp:01` (the `scheme` field says "explicit"), `barsukow_uzh_notes:10` (the name `godunov`) (a1) | none of the 11 |
| 6 | order words with no number | 5.6 | the pair is dropped (N5) | rule 5.5: an order counts only if the sentence prints it | 3 items: `henrick_aslam_powers_2005_mapped:05`, `hu_adams_shu_2013_pp_flux_limiter:03`, `:07`: `not-checkable` (a1) | the other 3 items of pattern 6 are other wordings, see the next table |
| 7 | bare "conservation laws" | 2.11 (and 6.1) | `scalar_conservation_law`, with the system reading as an `unlisted` tie whose `changes` object is fixed | rule 6: the scalar claim is the weaker one the text certainly makes | 5 items: `jiang_shu_1995_weno:03`, `harten_1982_highres:01`, `barsukow_uzh_notes:05`, `:08` (a1, value and tie); `osher_tadmor_1985_convergence:02` (a1 for the value; a1 wrote no tie, the rule records one) | none |
| 8 | premise on forward Euler | 3.4 | `premise:ssp` | 4.3 selects the row by wording and family, and forward Euler is of family 4 | 4 items: `mfa_oslo_notes:20`, `gottlieb_shu_tadmor_2001_ssp:02`, `:03`, `:04` (a1). Also `gottlieb_shu_tadmor_2001_ssp:01`: no premise (a1) | none |
| 9 | "DG or finite volume schemes" | 2.9 (ii) | two claims, `dg` and `cell_average_scheme` (as family or as `base`) | step 4 already splits conjoined subjects of different families | `zhang_shu_2010_maxprinciple:13`, `zhang_shu_2010_euler_positivity:09`: two claims (a1). `zhang_shu_2010_maxprinciple:03`: four claims with 2.9 (iii) (neither) | the `other:` text of the two problems of `zhang_shu_2010_maxprinciple:03` |
| 10 | `problem` and `dimension` when no PDE is printed | 2.11 (and 7.2) | from the sentence, then the `scheme` field; not from the `hypotheses` field; else `unspecified` | the reading should not depend on how much the collector copied | 7 items. `zhang_shu_2010_maxprinciple:09` (1), `:10` (`unspecified`), `kurganov_tadmor_2000_central:09`, `:10` (`unspecified`), `chen_shu_2017_esdg:04` (1, through the pointer to item 03) (a1); `chen_shu_2017_esdg:05` (`unspecified`), `:15` (`"any"`) (a2) | none of the 7 |

### Gaps the readers named outside the top ten, and other rules

| gap or pattern | rule | direction | reason | decides, by hand | leaves open |
|---|---|---|---|---|---|
| several problems in one sentence | 2.9 (iii) | one claim per problem value | each problem is printed | `zhang_shu_2010_maxprinciple:03` (four claims with 2.9 (ii); neither) | |
| conditions over conjoined predicates | 1.9 | by position: before all, after the last, or between | asking which predicate needs the condition is a judgement about the mathematics | `osher_tadmor_1985_convergence:01` (the data condition on the first claim only), `gottlieb_shu_tadmor_2001_ssp:07` (the CFL bound on the first claim only) (a2) | |
| Lax-Friedrichs as central or conservative | 2.8, 4.2 | `central_scheme` | first family that fits | no round-1 disagreement (both readers wrote `central_scheme` on the four instances) | |
| two property rows fitting one sentence | 5.7 | a row needs its word in the sentence | the `scheme` field should not choose the property | `ketcheson_2019_relaxation_rk:11`: `stated_formula` (a1) | |
| named schemes joined by "or" | 2.9 (i) | one `instance` claim each | step 4's own example splits two named schemes | `chen_shu_2017_esdg:14`: two claims (a2) | |
| construction wording | 1.7 | closed list of five verbs; the class comes from the sentence alone | the first version's printed example already reads it so | `chandrashekar_2013_kep_es:07`: `universal`, no T5 (a1) | `chandrashekar_2013_kep_es:14` ("if the eigenvalues are chosen appropriately": universal or existential) is not decided |
| other family marks | 2.8 | by printed mark | first family that fits | `osher_tadmor_1985_convergence:02`, `:05`, `chandrashekar_2013_kep_es:07`: `viscosity_form_scheme` (a1); `mfa_oslo_notes:09`: `general_scheme`, `cockburn_shu_2001_rkdg_review:06`: `limiter_modified_scheme`, `chandrashekar_2013_kep_es:11`: `conservative_scheme` (a2) | |
| what a resolved reference brings | 2.12 | the scheme, not its attributes | rules 2.4 and 3.2 | `gottlieb_shu_tadmor_2001_ssp:05`: no `stages`, no `order` (a2); it also removes the two hypothesis tags that BOTH readers wrote | |
| mesh words | 3.5 | `mesh_condition` | rule 3.1 | `zhang_shu_2011_survey:10`, `:11`, `:12` (a1) | |
| conditions given by number | 3.6 | by what a field says, else `other:` | rule 3.1 | `guermond_popov_2016_invariant_domains:06`: `other:` (a2) | the `other:` text itself |
| `bounds`, `in` | 5.7 | by printed words | rule 5.4 | `mfa_oslo_notes:05`, `:13`: `global` (a1); `jiang_shu_1995_weno:05`: `space` (a2) | |
| part of a sentence unresolved | 7.1 | keep the resolved claims | a reason code would drop stated content | `henrick_aslam_powers_2005_mapped:08`: one claim (a1) | |
| pointer fields, property references | 7.2, 7.3 | follow to the other item's `scheme` field only; a property is resolved only by a field that names it | the reading of one item should not depend on the reading of another | `chen_shu_2017_esdg:02`: `unresolved-reference` (a1); `chandrashekar_2013_kep_es:13`: `unresolved-reference` (a2) | |
| comparatives, prescriptions | 7.4 | a compared coefficient is kept; behaviour is N1; "should be" is N4 | 4.3 already lists "contains more viscosity than" | `borges_costa_don_2006_wenoz:02`: a form (a2); `chandrashekar_2013_kep_es:02`: `not-checkable` (a1) | |

Round-1 disagreements that no new rule addresses (**by hand**): `henrick_aslam_powers_2005_mapped:06`
("constraints ... are incomplete"); `chandrashekar_2013_kep_es:14` (see above); a condition that one reader left
out although rule 3.1 already asks for it (`cockburn_shu_2001_rkdg_review:04`, `:05`, `barsukow_uzh_notes:04`);
`barsukow_uzh_notes:03`; `tadmor_2003_acta:21`; the wording of `other:` texts (`chen_shu_2017_esdg:01`,
`ketcheson_2019_relaxation_rk:10`); the `coefficient_condition` tag of `kurganov_tadmor_2000_central:08`. The
prereg (section 4) places the revision at the rules and the vocabulary, so the `other:` conventions were not
touched.

A replay decides a field of an item. It does not make the item agree: most disagreeing items differ in two or
three fields, and several rules (1.8, 2.10, 2.11, 2.12) also change fields on which the two round-1 readers agreed
with each other.

## 3. Vocabulary

No tag was added to any closed vocabulary, and no tag changed its meaning. Three sentences were added to 4.2
(**our choice**): `tecno` is of family `eno`; the four Lax-Friedrichs / Nessyahu-Tadmor type names are of family
`central_scheme`; eight names (`upwind`, `central_difference`, `lax_friedrichs`, `modified_lax_friedrichs`,
`lax_wendroff`, `beam_warming`, `godunov`, `nessyahu_tadmor`) name fully discrete explicit schemes. The one new
`unlisted` tie has a fixed `changes` object (rule 2.11). The validator's vocabularies are unchanged.

New items printed as examples (they leave the round-2 bar subset): `fjordholm_mishra_tadmor_2012_tecno:09`,
`gottlieb_shu_1998_tvdrk:04`, `harten_1982_highres:11`, `jiang_shu_1995_weno:03`, `mfa_oslo_notes:20`,
`zhang_shu_2010_maxprinciple:13`. Six, all short (a quotation and the fields the rule decides), none as a full
JSON form. The other new rules cite items that were already among the 18.

## 4. Audit: did the rules follow the more frequent reading?

Computed after the policy was committed. No rule was changed afterwards.

For each rule with a round-1 pattern: the number of items of the pattern on which the rule's outcome, **by
hand**, is what a1 wrote, what a2 wrote, or neither. "Readings in the pattern" counts the two readers' values of
the field over the pattern's items (two readings per item, **measured**). Because a pattern is a set of items on
which the readers differ, most patterns have as many readings one way as the other, and then there is no more
frequent reading.

| rule | pattern | items | rule = a1 | rule = a2 | neither | readings in the pattern | more frequent reading | rule goes with it |
|---|---|---|---|---|---|---|---|---|
| 2.7 | T3 recorded or not | 15 | 10 | 3 | 2 | no T3 15, T3 15 | none (tie) | n/a |
| 2.8 | `conservative_scheme` or `eno` | 9 | 0 | 9 | 0 | 9 and 9 | none (tie) | n/a |
| 1.8 | `quantifier.params` | 8 | 7 | 1 | 0 | `universal` 8, `none` 8 | none (tie) | n/a |
| 1.10 | optimal method, one claim or two | 5 | 0 | 5 | 0 | 5 and 5 | none (tie) | n/a |
| 2.10 | `time` | 11 | 2 | 9 | 0 | `unspecified` 11, `semi_discrete` 6, `explicit` 5 | `unspecified` | yes (9 of 11 items) |
| 5.6 | order word with no number | 3 | 3 | 0 | 0 | 3 and 3 | none (tie) | n/a |
| 2.11 | bare "conservation laws" | 5 | 5 | 0 | 0 | 5 and 5 | none (tie) | n/a |
| 3.4 | premise on forward Euler | 4 | 4 | 0 | 0 | `premise:ssp` 4, `premise:stability` 3, `premise:tvd` 1 | `premise:ssp` | yes |
| 2.9 (ii) | "DG or finite volume" | 3 | 2 | 0 | 1 | two claims 3, one claim 3 | none (tie) | n/a |
| 2.11 | `dimension` | 7 | 5 | 2 | 0 | `unspecified` 6, 2 4, 1 3, `"any"` 1 | `unspecified` | in 4 of 7 items |

One line, as asked: of these ten rules, three have a more frequent reading in their pattern; the rule goes with
it in two (2.10, 3.4) and partly in the third (2.11 on `dimension`); the other seven patterns are ties. Counted
the other way: the rule's outcome is a1's reading on most items in seven rows (2.7, 1.8, 5.6, 2.11 twice, 3.4, 2.9)
and a2's on most items in three (2.8, 1.10, 2.10). Over the ten rows, the rule gives a1's reading on 38 item
fields, a2's on 29 and neither on 3.

What this shows and does not show. The directions are not all one reader's. But the reviser saw both readings of
every item before writing any rule, so the table cannot show that the frequencies had no influence.

## 5. Size of the policy (measured)

| | before (`692210ae…`) | after (`6af94bdf…`) |
|---|---|---|
| numbered rules | 7 | 7 |
| numbered sub-rules (1.1, 1.2, ...) | 23 | 43 |
| vocabulary: families / property rows / hypothesis-tag rows / instance names | 19 / 27 / 14 / 22 | 19 / 27 / 14 / 22 |
| worked examples as full JSON forms | 14 | 14 |
| items printed as examples or reason-code examples | 18 | 24 |
| judgement calls (section 7 of the policy) | 12 | 31 |
| words | 7217 | 10780 |

The policy grew by 20 sub-rules and by about half its length, after one failed round, from the disagreements on
the same 271 items. A policy that grows this way moves toward a lookup table of the development set. Several
sub-rules rest on one or two items (1.7, 2.12, 3.5, 3.6, 7.1, 7.3, 7.4). Round 2 cannot tell a policy that
decides sentences in general from one that decides these sentences. Only v4 can.

## 6. The canonical order (measured, post hoc)

`python3 -I benchmark/policy_dev/posthoc_sort_ties.py benchmark/policy_dev/readings_a1.json benchmark/policy_dev/readings_a2.json`

- Items with two claims of equal sort key (`property`, `class_family`, `polarity`): 15 for a1, 19 for a2, 21 in
  either.
- Of the 86 round-1 disagreements, 0 become agreements under a total order. No agreement becomes a disagreement.
- Round 1 under the total order, on the round-1 bar subset (post hoc; this does NOT replace 60.7%): full form
  133/219 (60.7%), closed part 135/219, kappa 0.914 and 0.847, all unchanged. Four per-field counts are one lower
  than in the record, because one aligned item pairs its claims differently: `property_params` 197 (record 198),
  `quantifier` 183 (184), `direction` 199 (200), `hypotheses` 178 (179).

The number of affected items is not zero, so round 2 uses the total order (prereg 9.5). `item_form` of
`benchmark/reading_schema.py` now breaks ties by the canonical JSON of the claim's form; `item_form_v1` is the
round-1 order, and `posthoc_disagreements.py` uses it so that `AGREEMENT_NOTES.md` still describes round 1 as it
was scored.

## 7. The secondary endpoint on round 1 (measured, post hoc)

Defined in prereg 9.4 and computed by `secondary` of `score_round2.py`: the share of scored claims that both
readers send to the same layer-B entry. Inside an item the entries of the two readers are matched as multisets,
whatever the order of the claims. On the round-1 readings:

| subset | claims | same entry | agree on a kind | agree on a miss | disagree |
|---|---|---|---|---|---|
| round-1 bar subset (219 items) | 291 | 261 (89.7%) | 32 | 229 | 30 |
| the same minus the six new example items (213 items) | 281 | 255 (90.7%) | 31 | 224 | 26 |

The same two rows as the first draft of the endpoint counted them (position-paired, first draft: the claims of an
item were compared pairwise in the sorted order):

| subset | claims | same entry | agree on a kind | agree on a miss | disagree |
|---|---|---|---|---|---|
| round-1 bar subset (219 items), position-paired, first draft | 291 | 259 (89.0%) | 32 | 227 | 32 |
| minus the six new example items (213 items), position-paired, first draft | 281 | 253 (90.0%) | 31 | 222 | 28 |

The whole difference is one item, `guermond_popov_2016_invariant_domains:04`. Both readers give two claims with the same
`property`, `class_family` and `polarity`, and both readers send one to the miss `no_row` and the other to the
miss `existential_scheme`. The total order breaks that tie by the canonical JSON of the whole form, which holds
fields the lookup never reads; the readers differ in such a field, so the two claims come out in the opposite
order, and pairing by position counted 0 agreements of 2. That was an artefact of the pairing, not a disagreement between the
readers. The definition was corrected on 2026-11-29, before the scorer was merged and before any round-2 reader
existed (prereg 9.4). The correction was made after this round-1 value was seen, and it raises it by two claims.

This is POST HOC: the endpoint was defined after round 1 was scored. It is not a result of the preregistration
and it does not soften the failed bar. Note what it is made of: 229 of the 261 agreements are two readers
agreeing that the table has no row. The lookup never reads `hypotheses`, `alternative`, `quantifier.params`,
`quantifier.data`, `sub_checks` or four of the `class_params` keys, which is where a large part of the round-1
disagreement is.

## 8. The scorer, frozen (prereg 9.8)

    python3 -I benchmark/policy_dev/score_round2.py R1.json R2.json LENGTHS1.json LENGTHS2.json

It was run once on the round-1 files as a demonstration, with `--demo-policy-hash` (the round-1 policy hash),
synthetic length sidecars (one with a deliberate wrong number) and `--out /tmp/...`. It printed
`DEMONSTRATION, NOT A RESULT: FAILED`, the three subsets (213, 219 and 219 items), the secondary endpoint as the
first draft counted it (253/281 and 259/291) and the one length mismatch. After the correction of section 7 it
was run once more the same way, with no length sidecars (each reader is then reported with all 271 items as
mismatches). It printed the same line and 255/281 and 261/291. Nothing from either run is committed as a result.

## 9. Known faults of the revised policy, not fixed (one revision means one)

The preregistration allows one revision. The policy is not edited between its commit and the scoring of round 2,
so what follows is reported and left as it is.

### 9.1 Found in the new rules after the policy was committed

- Rule 2.9 (ii) says that "DG or finite volume schemes" gives two claims. Three items say "a finite volume scheme
  or the scheme satisfied by the cell averages of a DG method" (`zhang_shu_2011_survey:10` to `:12`), which is the
  definition of the single family `cell_average_scheme`, and both round-1 readers wrote one claim. The rule does
  not say which wording wins. A reader may split these three.
- Rule 2.7 gives scope `instance` for `fjordholm_mishra_tadmor_2012_tecno:11`, where both round-1 readers wrote
  `class`. The rule is applied as written, but a reader who knows that the scheme has a free order may not follow
  it.
- Rules 2.10, 2.11 and 2.12 change fields on which the two round-1 readers agreed with each other: 2.10 and 2.11
  change `time`, `problem` or `dimension` (for example `jiang_shu_1995_weno:03`, `time`), and 2.12 removes from
  `gottlieb_shu_tadmor_2001_ssp:05` two hypothesis tags that both readers wrote. A new rule can lower agreement
  where there was some.
- Rule 2.11 says that one printed example of the first version (`kurganov_tadmor_2000_central:07`,
  `dimension: 1`) does not follow it. A reader may copy the example and not the rule.
- The T3 test of rule 2.7 still turns on a judgement. Its case (c) is a function or a set of coefficients of the
  scheme that is "mentioned with no formula, no equation number and no proper name". Two readers can disagree on
  whether a symbol in the `scheme` field is a formula or a mention, and the rule gives no test for that.
- Several rules rest on one or two items (1.7, 2.12, 3.5, 3.6, 7.1, 7.3, 7.4; section 5). They may decide those
  items and nothing else.
- Rule 1.8 lists which letters are parameters. The list is short and from these items.

### 9.2 From the first version, left alone

- The `unlisted` tie ("any other pair of plausible readings") asks the reader to judge what is plausible. It has
  no test. We did not restrict it, because that would change the meaning of an existing tag.
- Section 1 of the policy says the `hypotheses` field is used to fill `class_params`, rule 2.4 says the `scheme`
  field, and the printed examples do both (`kurganov_tadmor_2000_central:07` takes the dimension from it,
  `tadmor_1987_viscosity:02` does not take the problem from it). Rule 2.11 now takes one side; section 1 still
  says the other.
- Rule 1.4 makes `quantifier.cfl` `unstated` (and flags `unstated:cfl`) for a reconstruction or an interpolation
  whose `time` is `unspecified` and whose property is not on its list. A time-step condition has no meaning
  there. The validator enforces the list, so we left it.
- Step 12 of the procedure asks for the claims in the order of the sentence, while the compared form sorts them.
  That is harmless under the total order.
