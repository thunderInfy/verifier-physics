# Preregistration: does the reading policy make two readers agree?

Written on 2026-11-28, before any reading under `benchmark/READING_POLICY.md` exists. The policy was written from
the two development sets (`benchmark/outside/` = v1, `benchmark/outside_v2/` = v2). Its author did not re-read
them into readings files.

## 1. Measurement

Two readers, R1 and R2, each apply layer A of the policy to every item of v1 and v2: 271 items (176 + 95; the
4 known-false entries of v1 are not included).

- Each reader is a fresh session. It sees the policy, the stripped items (`id`, `sentence`, `scheme`,
  `hypotheses`, `location`: `outside/heldout_stripped.jsonl`, `outside_v2/stripped.jsonl`, and a stripped view of
  the v1 dev half made by script with the same five fields) and the validator `benchmark/reading_schema.py`.
- It does not see `physverify/claimkinds.py`, `benchmark/reading_layer_b.py`,
  `benchmark/READING_POLICY_EVIDENCE.md`, the README's claim-kind table, any earlier readings, verdicts, results,
  expected values or justifications, the other reader's file, or this file.
- Each reader's file must pass `python benchmark/reading_schema.py FILE --items STRIPPED.jsonl`. A reader may fix
  what the validator rejects. Nobody edits a reading after the two files are compared.

Agreement is measured on layer A only. Layer B is a script and is not measured.

## 2. Comparison rule

An item's compared form is `item_form` of `benchmark/reading_schema.py`: the reason code, or the list of its
claims' form fields (`scope`, `class_family`, `instance_name`, `class_params`, `property`, `property_params`,
`quantifier`, `polarity`, `direction`, `hypotheses`, `alternative`, `sub_checks`) in the canonical order. The audit
fields `quote` and `note` are not part of the form and are not compared.

- **Full form**: two readers agree on an item when the compared forms are equal as JSON.
- **Per field**: the value of a field for an item is the list of that field's values over the item's claims in the
  canonical order. If the readers give a different number of claims, or one gives a reason code and the other a
  form, every field of that item counts as a disagreement.
- **Closed-vocabulary values match exactly or not at all.** Any `other:<free text>` value, any symbol string (an
  order such as `r+1`), and any `changes` object of an `unlisted` tie that is not string-identical counts as a
  DISAGREEMENT. There is no adjudicator and no "close enough". This is strict on purpose: a policy whose escape
  hatches need a referee is not a decision procedure.
- **Cohen's kappa** is reported for `property` and for `class_family`, with the item's list of values (joined in
  the canonical order) as the category, and `reason:<code>` as the category of a reader who gave a reason code. It
  is also reported for the form / reason decision over all items (categories: form, and the three layer-A reason
  codes). Kappa is "not defined" when the expected agreement is 1.

Reported: for every form field and for the full form, n_agree / n and, where defined, kappa.

## 3. The bar, fixed now

Raw agreement over all 271 items is REPORTED but is not the bar. If most items get a reason code, two readers who
give up on everything agree perfectly.

The bar is on the subset S = the items where at least one reader produced a full layer-A form, minus the 18 items
that the policy itself cites as worked examples or reason-code examples (their readings are printed in the policy,
so agreement on them is copied, not measured). The policy passes when, on that subset,

- full-form agreement is at least 80%, AND
- kappa on `property` is at least 0.7, AND
- kappa on `class_family` is at least 0.7.

If the subset has fewer than 30 items the result is "not measurable", not "passed". The same three numbers are
also reported on S with the 18 items left in, labelled as such.

Removing the 18 items is our tightening of the bar as it was first proposed (on S). These thresholds (80%, 0.7,
30) are our choice, not derived numbers.

Below the bar, the policy is revised ONCE, using v1 and v2 only, and measured again with two fresh readers. Both
rounds are reported, whatever the second one gives. There is no third round under this preregistration.

The 18 items: `barsukow_uzh_notes:01`, `:13`, `:14`; `borges_costa_don_2006_wenoz:03`;
`gottlieb_shu_1998_tvdrk:09`; `gottlieb_shu_tadmor_2001_ssp:12`; `henrick_aslam_powers_2005_mapped:03`;
`jiang_shu_1995_weno:01`; `kurganov_tadmor_2000_central:07`; `mfa_oslo_notes:02`, `:04`, `:14`, `:16`, `:19`;
`tadmor_1987_viscosity:02`; `zhang_shu_2010_maxprinciple:01`, `:15`, `:16`.

## 4. The split

Agreement is also reported separately for

- the closed-vocabulary part: the forms compared after every `other:<text>` value is replaced by `other:*`, every
  symbol string by `*`, and every `changes` object by `*`;
- the free-text part: among the items that agree on the closed part, how many still differ, and in which field.

Per-field agreement is reported for both. If round 1 fails, the single revision goes where the disagreement is: to
a rule or a vocabulary if the closed part fails, to the `other:` and symbol conventions if only the free-text part
does.

## 5. After the measurement

Once the policy is frozen (passed, or revised once and re-measured), v3 (`benchmark/outside_v3/`) is re-read under
it, and v4 (`benchmark/outside_v4/`) after that. The policy is not edited between those two readings.

## 6. Known limits

(a) the two readers are the same model family, so their agreement overstates the agreement of independent
readers;

(b) the v3 re-read is collector-blind, but the policy was motivated by v3's outcome, so it is not out-of-sample;
v4 is the only clean test;

(c) the tie-break bias from rule 6: where two readings are plausible the primary reading is the weaker claim the
text certainly makes (bare "p-th order" as at least p, "conditionally stable" without the instability half, a
construction sentence as existential), which biases the readings toward TRUE; the class-over-instance tie and the
universal reading of generic subjects go the other way, toward FALSE;

(d) known exposure: the policy author was told that two readers had disagreed about narrowing a class sentence to
one scheme (nothing else about v3).

Further exposure of the policy author, recorded so that it can be weighed:

- The task brief also gave v3's headline (of 69 printed sentences 2 stated, 0 decided, 0 wrong) and the kind
  roadmap of section 7.
- The session's start-up status showed five commit subjects of the v4 collection. They name the topics of three
  sources (monotonicity-preserving schemes with Runge-Kutta time stepping; finite volume lecture notes; convex
  limiting for Euler) and the size of the set (84 items, 1 known-false).
- One `git log` on `benchmark/tally.py` printed a commit subject about a v3 adapter. It mentions a "rule 5", frozen
  "instance rows", a scheme named Yee and an item label "AM257". The file was not opened.
- A directory listing showed the names of the v3 and v4 test files under `tests/`. They were not opened.

No file under `benchmark/outside_v3/` or `benchmark/outside_v4/` was opened, listed or searched. We do not think
any of the above shaped a rule or a tag, but the v3 and v4 results should be read with it in mind.

Other limits:

- The vocabularies come from v1 and v2. Sentences from other sub-fields will use `other:` more, and under the
  comparison rule `other:` values rarely agree.
- Agreement is not correctness. Two readers can agree on a form that a specialist would reject. This measurement
  says the policy is a decision procedure, not that its decisions are right.
- R1 and R2 read the same 18 printed examples, which is why those items are outside the bar.

## 7. Kind roadmap

Copied verbatim, so that its order is on record in the repository before any kind is built:

"Next class kinds, in this order, decided on 2026-11-28 before this policy was written: (1) the Godunov
order barrier; (2) positivity-preserving frameworks of Zhang-Shu type; convergence theorems of
Lax-Wendroff type are labelled 'not statable', not approximated."

## 8. Policy hash

The sha256 of `benchmark/READING_POLICY.md` is recorded below. The last line is the policy in force. Any later
edit to the policy must add a dated line here, saying what changed and why; `tests/test_reading_policy_pin.py`
fails when the file's hash is not the last entry. A readings file records the hash it was read under
(`policy_sha256`).

<!-- policy-hashes:begin -->
- 2026-11-28 `692210aeb938dded2d6995d317b917c14501da200b2469adf1df57dfeec9fe82` first version, before any reading under it
- 2026-11-29 `6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0` the one revision allowed by section 3, after round 1 failed on the closed part: rules 1.7-1.10, 2.7-2.12, 3.4-3.6, 5.6-5.7, 6.1 and 7.1-7.4, three sentences on names in 4.2 and items 13-31 of the policy's section 7 were added; nothing was removed or renumbered
<!-- policy-hashes:end -->

The revision prints six items as examples that the first version did not print. They are listed here so that
`tests/test_reading_policy_pin.py` can check them, and section 9 takes them out of the round-2 bar subset:

<!-- new-examples:begin -->
`fjordholm_mishra_tadmor_2012_tecno:09`, `gottlieb_shu_1998_tvdrk:04`, `harten_1982_highres:11`,
`jiang_shu_1995_weno:03`, `mfa_oslo_notes:20`, `zhang_shu_2010_maxprinciple:13`
<!-- new-examples:end -->

## 9. Round 2 (amendment of 2026-11-29, written after round 1 was scored and before any round-2 reader was started)

Round 1 failed: full form 133/219 (60.7%), kappa 0.914 on `property` and 0.847 on `class_family`
(`benchmark/policy_dev/agreement_report.md`). The closed part alone failed, so by section 4 the one revision went
to the rules and to the vocabulary. It is the policy with sha256
`6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0` (second entry of section 8), committed by itself before
`benchmark/reading_layer_b.py` was opened and before this section was written.
This section fixes how round 2 is run and scored. Sections 1 to 8 stand, except where a point below says
otherwise. `benchmark/policy_dev/REVISION_NOTES.md` says what was revised and why.

**The policy is not edited again until round 2 is scored**, by anyone. `tests/test_policy_dev_round2.py` holds its
hash. A fault found in a rule after this date is reported, not fixed.

### 9.1 The bar (unchanged)

The primary bar is UNCHANGED: on the bar subset, full-form agreement at least 80%, AND kappa on `property` at
least 0.7, AND kappa on `class_family` at least 0.7. The comparison is the strict one of section 2, with no
adjudicator. The decision is PASSED, FAILED or "not measurable" (fewer than 30 items in the bar subset) exactly as
in section 3.

### 9.2 The bar subset of round 2

S is computed from the round-2 readers: the items where at least one of them gave a form. The bar subset is S
minus the 18 items of section 3 minus the six items that the revised policy newly prints as examples (listed in
section 8): `fjordholm_mishra_tadmor_2012_tecno:09`, `gottlieb_shu_1998_tvdrk:04`, `harten_1982_highres:11`,
`jiang_shu_1995_weno:03`, `mfa_oslo_notes:20`, `zhang_shu_2010_maxprinciple:13`.

The same three numbers are also reported, each with its label, on

- (a) S minus the original 18 items only;
- (b) the 219 items of the round-1 bar subset that are in round 2's S.

Neither (a) nor (b) is the bar.

### 9.3 Readers

Two FRESH sessions. The blindness rules of section 1 apply. In addition neither reader may see: the round-1
readings (`readings_a1.json`, `readings_a2.json`), the agreement files (`agreement.json`, `agreement_report.md`),
`AGREEMENT_NOTES.md`, `REVISION_NOTES.md`, the scoring scripts and their tests, or this file. Added 2026-11-29,
before any round-2 reader existed: nor anything outside the repository that we keep about other sessions, nor
`benchmark/policy_dev/delivery_check.py` and its test; and a reader may not search the web for an item's
sentence or source.

Round 1 lacked the following. They are requirements on the reader brief of round 2.

- **Every field of every item is read in full.** (Round-1 reader a1 reports that it read only the first few
  hundred characters of `scheme` and `hypotheses`.)
- **Field lengths.** Each reader writes a sidecar file beside its readings, `lengths_<reader>.json`:
  `{"reader": "<label>", "lengths": {"<id>": {"id": n, "sentence": n, "scheme": n, "hypotheses": n,
  "location": n}, ...}}`, one entry for every item. Each `n` is the length of that field as the reader read it:
  for a string, its number of characters; for a field that is not a string (a list or an object), the number of
  characters of Python's `json.dumps(value, ensure_ascii=False)`. The sidecar is not part of the readings file
  and not part of the compared form. The scorer checks every number against `stripped_all.jsonl` and reports
  every mismatch. A mismatch does not change the decision; it is printed beside it.
- **Delivery check (ours, post hoc in kind, announced on 2026-11-29, before any round-2 reader existed).** The
  length sidecar is the reader's own report, and the script a reader writes to print the fields also computes
  the lengths. A correct sidecar is therefore evidence that the script ran over every item, nothing more. After
  both readers have finished we will check from the raw record of each reader's session, which we keep outside
  this repository, that for every item and every one of the five fields the complete text of the field was
  delivered to the session in tool output. We report, per reader, the number of (item, field) pairs delivered
  whole and list the others. The check is done by `benchmark/policy_dev/delivery_check.py`. The script existed,
  and was run on the two round-1 readers, before any round-2 reader existed; it is tested on a synthetic record
  (`tests/test_policy_dev_delivery.py`). Round 1, computed outside the repository from the two readers' session
  records; not reproducible from this repository: of 1355 (item, field) pairs per reader (271 items, 5 fields),
  a1 was delivered 829 whole and a2 969 whole, and in each session 260 of the 271 items had at least one field
  not delivered whole (details at the end of `benchmark/policy_dev/AGREEMENT_NOTES.md`). The check shows that
  the text reached the reader whole. It does not show attention. The session records are not public, so an
  outside party cannot repeat this check; it is our statement. It does not change the decision of 9.1. The
  readers are not told of this check.
- **Separate scratch directories**, one per reader, that the other reader cannot list.
- **Each reader's gap list is committed as a file** beside its readings (`gaps_<reader>.md`): the places where it
  found the policy underdetermined, in its own words.

### 9.4 A secondary endpoint (reported beside the bar; not part of pass or fail)

Definition, by a function: the share of scored claims that both readers send to the same layer-B entry, where the
entry of a claim is the whole dict returned by `lookup`, the function of `benchmark/reading_layer_b.py` with its
`ROWS` table, at the file sha256 recorded in 9.8.

- Matching inside an item. For an item where both readers give the same number n of claims, `lookup` is applied to
  every claim of each reader. That gives two lists of n entries. Two entries are the same when their canonical
  JSON is the same (`json.dumps(entry, sort_keys=True, ensure_ascii=False)`). The number of agreements is the size
  of the multiset intersection of the two lists: an entry that reader 1 has k times and reader 2 has m times
  counts min(k, m) times. The other claims of the item are disagreements, so agreements plus disagreements is n.
  The count does not depend on the order of the claims. A matched entry counts as "agree on a kind" or "agree on a
  miss" according to the entry itself.
- It is computed on the same bar subset as the primary bar. The same count is reported on the subsets (a) and (b).
- Two misses with a different `why` are different entries: they do not match.
- Denominator. An item where both readers give the same number of claims contributes that number of claims. An
  item where the numbers differ contributes max(n1, n2) claims, all disagreements. An item where one reader gives a
  reason code contributes the other reader's number of claims (at least 1), all disagreements. An item where both
  give a reason code is outside the endpoint, as it is outside the bar.
- Three counts are reported: agree on a kind, agree on a miss, disagree.

Correction, 2026-11-29. The first draft of this section paired the claims by position in the canonical order. The
position of a claim depends on the other claims of the item and on fields that `lookup` never reads. When two
readers differed in `property` or `class_family` on another claim, or in such a field, the order moved, and claims
that both readers sent to the same entry were compared with the wrong partner and counted as disagreements. The
multiset definition above replaced it on 2026-11-29, before this section was merged and before any round-2 reader
existed. On the round-1 readings the difference is one item (`guermond_popov_2016_invariant_domains:04`, two
claims with the same sort key and two different entries, in the opposite order for the two readers: 0 agreements
when paired by position, 2 when matched), that is 261/291 against 259/291 on the round-1 bar subset. The primary bar
compares whole item forms and is not affected.

In prose only (the function above is the definition): at the recorded hash, `lookup` can read `scope`,
`class_family`, `instance_name`, `property`, `polarity`, `direction`, `quantifier.scheme`, `quantifier.cfl`,
`class_params.time`, `class_params.problem`, `class_params.points`, `class_params.limiter`, `class_params.stages`
and `property_params` (`bound`, `order`, `region`, `norm`, `sense`, `bounds`, `claim`, `relation`). It never reads
`hypotheses`, `alternative`, `quantifier.params`, `quantifier.data`, `sub_checks`, or `class_params.dimension`,
`order`, `steps`, `degree`, `base`.

Why it is reported: it measures whether the two readers are sent to the same check, which is what the readings
are used for next. It was chosen after round 1 was seen, and after we knew which fields the readers disagree in.
It is therefore weaker evidence than the bar, and it cannot turn a FAILED into a PASSED. The function was written
and tested on synthetic readings before any round-2 reader existed (`secondary` in
`benchmark/policy_dev/score_round2.py`). Its value on round 1 is in `REVISION_NOTES.md`, labelled post hoc.

### 9.5 The canonical order

Round 1's `item_form` sorted an item's claims by (`property`, `class_family`, `polarity`) only. Two claims with an
equal key kept the order the reader wrote them in, so two readers who wrote them in opposite order disagreed on
the item. Counted post hoc (`benchmark/policy_dev/posthoc_sort_ties.py`): in round 1, 21 items have two claims
with an equal key in at least one reader (15 for a1, 19 for a2). Of the 86 disagreements, 0 become agreements
under a total order: round 1 is 133/219 under either order.

The defect is real even though it changed no item of round 1. **Round 2 uses the total order**: ties of the key
are broken by the canonical JSON of the claim's form (`item_form` of `benchmark/reading_schema.py`, from this
date). The round-1 order is kept as `item_form_v1`. The committed round-1 files `agreement.json` and
`agreement_report.md` are the preregistered record; they are not regenerated, and a test holds their sha256.

### 9.6 New limits

In addition to section 6:

- (i) **Round 2 is in-sample for the revision.** The revision was written from the round-1 disagreements on these
  same 271 items, by a reviser who read both round-1 readings of every disagreeing item. A pass says that the
  revised policy decides these cases for two fresh readers. It does not say that it decides new sentences. v4
  remains the only clean test.
- (ii) Same model family as in round 1, for both readers and for the reviser.
- (iii) **The policy grew.** Before the revision: 7 rules with 23 numbered sub-rules, 14 worked examples in full
  and 12 judgement calls, 7217 words. After: the same 7 rules with 43 numbered sub-rules, the same 14 worked
  examples plus 6 short ones, 31 judgement calls, 10780 words. No tag was added to any vocabulary. A policy that
  grows by twenty sub-rules after one failed round on the same items moves toward a lookup table of the
  development set. Several of the new sub-rules were written for one or two items.
- (iv) **The reviser's exposure.** Files opened under `benchmark/` and `tests/` while writing the revision and this
  section: `benchmark/READING_POLICY.md`, `benchmark/READING_POLICY_PREREG.md`, `benchmark/reading_schema.py`,
  `benchmark/policy_dev/README.md`, `AGREEMENT_NOTES.md`, `agreement_report.md`, `compare.py`,
  `posthoc_disagreements.py`; through scripts, `stripped_all.jsonl`, `readings_a1.json` and `readings_a2.json`
  (the fields and both readings of the 86 disagreeing items, of 15 of the 18 listed items and of six other
  agreeing items; the `scheme` and `hypotheses` fields were cut at 500 to 2000 characters for most of them) and
  `agreement.json`; `tests/test_reading_policy_pin.py`, `tests/test_reading_schema.py`,
  `tests/test_policy_dev_posthoc.py`, `tests/test_policy_dev_compare.py`; single lines printed by a search, of
  `tests/test_policy_dev_stripped.py` and `tests/test_paper_numbers.py`. After the revision was committed, and
  not before: `benchmark/reading_layer_b.py`. Not opened: `benchmark/READING_POLICY_EVIDENCE.md`,
  `physverify/claimkinds.py`, `tests/test_reading_layer_b.py`.
- (v) Exposure to v3 and v4. Nothing under `benchmark/outside_v3/` or `benchmark/outside_v4/` was opened, listed
  or searched, and no test file of v3 or v4 was opened. Two things were seen. A directory listing of `benchmark/`
  showed the two directory names. One search over a fixed list of test files printed two lines of
  `tests/test_tally.py`, which say that the tally had 62 rows before v3 was added to it; the file was not opened.
- (vi) Added 2026-11-29, before any round-2 reader existed. **The reviser, too, read cut fields.** As recorded in
  (iv), the reviser saw `scheme` and `hypotheses` cut at 500 to 2000 characters for most items. The rules that
  turn on those fields were therefore written from partial views of them.
- (vii) Added 2026-11-29, before any round-2 number exists. **Round 2 changes two things at once against round
  1**: the policy (revised) and the reading (every field delivered whole, by the requirement of 9.3; in round 1
  most items had a field that was not, see the delivery check of 9.3). If agreement moves, this design cannot say
  how much is due to the revised rules and how much to the readers having read the fields. We state this
  confound in advance and will not attribute the difference to either.
- (viii) Added 2026-11-29, before the scorer was run. **The readers knew that a delivery check existed and knew
  the matching rule of the secondary endpoint** (see 9.9).

### 9.7 After round 2

- PASSED: the policy is frozen. v3 is re-read under it, then v4 (section 5).
- FAILED: the policy is reported as having failed twice. It is frozen as it stands and used for the v3 and v4
  readings anyway, and the failure is printed beside every number that depends on those readings.
- Not measurable: reported as such, with the same consequence as FAILED.

Both rounds are reported whatever round 2 gives. There is no third round.

### 9.8 The scorer is frozen

Round 2 is scored by code that existed before its readers did. One command:

    python3 -I benchmark/policy_dev/score_round2.py R1.json R2.json LENGTHS1.json LENGTHS2.json

It computes the bar on the subset of 9.2, the variants (a) and (b), the secondary endpoint of 9.4 and the
field-length check of 9.3, and it refuses to run when one of the four files below does not have the recorded
sha256. `tests/test_policy_dev_round2.py` pins the same four hashes.

What this does not protect. The scorer reads the recorded hashes from this file, and this file is protected only
by the git history: someone who edits a frozen file and this list together is stopped by nothing but a reader of
the history. The `--demo-policy-hash` flag marks its output as a demonstration, but nothing in code can stop
someone editing an output file by hand afterwards.

<!-- scorer-hashes:begin -->
- `benchmark/policy_dev/compare.py` `6821212eba9b254b6e681dbc6406fbb10d0fdc31958983a7251475a4187cbecd`
- `benchmark/reading_schema.py` `6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5`
- `benchmark/reading_layer_b.py` `40e820aacd3a2fa31a46fbd4a1f942ec6c8164b789ff4b8d6053aa90b1a24077`
- `benchmark/policy_dev/score_round2.py` `38db7a716d0186b2ef2ef19178c3ca56d96f942ed13bedaa389215187c7804ef`
<!-- scorer-hashes:end -->

The worker who scores round 2 may not edit any of these four files. Also frozen until round 2 is scored:
`physverify/claimkinds.py` (no edit; new claim kinds wait until then) and the `ROWS` table of
`benchmark/reading_layer_b.py`. If the scorer crashes on the round-2 files, the crash is reported and the fix is
made in a dated amendment that shows the diff; no number is produced by an edited scorer without that.

### 9.9 Correction to 9.3, dated 2026-11-29, written before the scorer was run

Section 9.3 says "The readers are not told of this check". That sentence was not kept. The breach is ours, not
the readers'.

**What happened.** The tool that starts a reader session shows the session, without being asked, the subject
lines of the five most recent commits of the branch it starts on. Both reader branches start at commit `5abb195`.
The text is what this command prints:

    git log -5 --format=%s 5abb195

Those subjects say that a delivery check exists, that the secondary endpoint of 9.4 matches claims as multisets
(with the round-1 post hoc figures), that the scorer is frozen, and that six example items are left out of the
bar subset; they also list the rule numbers added in the revision. They contain no reading of any item.

**What is recorded and what is not.**

- Reader b2 reported the exposure itself, in `benchmark/policy_dev/gaps_b2.md` (section Slips). It names one item,
  `guermond_popov_2016_invariant_domains:05`, where it says that the knowledge of multiset matching crossed its
  mind and that it kept the form the policy's step 4 gives.
- Reader b1 reports no slip. That b1 was shown the same lines is an inference from how the tool works (the same
  start commit). The inference is strong, but it is NOT recorded: the session records we keep do not contain the
  start-up text.
- Whether either reader's reasoning used the lines cannot be answered from the records.
- Round 1's readers were under the same mechanism, with the commit subjects of their day.

**Two further slips reported by b2, after its readings were final.** It ran `git show --stat` on its own three
paths, and `git log -2 --name-status`, which printed one earlier subject and four file names, no contents. That
its readings were final by then: the readings file and the lengths file are byte-identical between its first
commit and its final one. We checked this outside this repository; it is not reproducible from it, because the
first commit is not on main. Reader b1 also ran `git show --stat` on its own three paths.

**Also given at start-up.** Besides the five commit subjects, each session was given at start-up, by the tool and
not by the brief, an instruction file from outside this repository and a five-line index of saved notes about this
repository; neither says anything about the items, the policy or the scoring. Reader b2 also opened one of those
notes (about commit authorship) after its readings were final; it did not list this among its slips.

**Consequence, decided before any round-2 score exists.** Nothing is re-run. No reader is replaced. The scoring
of 9.1 to 9.8 stands unchanged. A reader chosen after a slip was seen would be a worse departure than the slip.
The limit is added to 9.6, as (viii): the readers knew that a delivery check existed and knew the matching rule
of the secondary endpoint.

**For later blind sessions** (the readers of `outside_v3` and `outside_v4`): the commit subjects on the main
branch are part of what a reader sees. They are kept neutral while a blind session is pending.

## 10. Amendment of 2026-11-30: the sentence generated above the claim-kinds table

Made after round 2 was scored (score commit `369ed42`, 2026-11-29; result in `policy_dev/round2_report.md`) and
before any reader of the re-read of v3 or of v4 (section 5) has been started. This section is committed before the
edit it declares.

**What is edited.** `physverify/claimkinds.py`, the registry of claim kinds, once. Section 9.8 froze that file
until round 2 was scored. It is declared here all the same, for two reasons: every layer-B entry of the readings
to come records the sha256 of this file, and the file generates the claim-kinds table of `docs/claim-kinds.md`.

**Who sees it.** By section 1 and by the policy, a layer-A reader does not open `physverify/claimkinds.py` or the
claim-kind table generated from it. The edit therefore changes nothing a layer-A reader is given, if the readers
keep to that. It changes what a person who opens the table is told about the glosses.

**1. The sentence**, in the text `table()` generates above the table.

Old:

> Kinds with a Lean meaning theorem have a proven semantics; the rest have a gloss only (a reading a person chose,
> checked by review).

New:

> Kinds with a Lean meaning theorem have a proven semantics; the rest have a gloss only: a sentence we wrote in the
> registry (by an automated session); nothing checks it against the code and no specialist reviewed it.

Why. The old sentence was false. No person chose a gloss and no review of the glosses took place: each gloss was
written by an automated language-model session, and nothing checks a gloss against the code. A person who believed
the old sentence would trust a gloss more than it deserves.

**2. The other changes to the same file**, all of them:

- the last two lines of the module docstring: `--write` rewrites the table in `docs/claim-kinds.md`, not in
  `README.md`;
- the constant `README` (the path of `README.md`) becomes `DOCS` (the path of `docs/claim-kinds.md`);
- the docstring of `table()` names `docs/claim-kinds.md`;
- `main()` reads and writes `DOCS` where it read and wrote `README`.

Why. The full table moved from the front page to `docs/claim-kinds.md` before this amendment, and `--write` still
looked for its markers in `README.md`, where they no longer are.

**What does not change.** No gloss, quantifier, layer, parameter or meaning theorem of any kind: every line of the
file from its imports to the markers (`LAYERS`, `KINDS`, `require`) is byte-identical, and the generated table
differs in its first line only. No kind is added or removed. `tests/test_claimkinds.py` checks this against the
file of the scored commit.

**The diff**, complete:

    diff --git a/physverify/claimkinds.py b/physverify/claimkinds.py
    index 3f400ef..1b6af89 100644
    --- a/physverify/claimkinds.py
    +++ b/physverify/claimkinds.py
    @@ -22,8 +22,8 @@ Fields of an entry:
                     spec key.
                   `tests/test_claimkinds.py` checks each key against the code and every spec using it.

    -`--write` rewrites the "Claim kinds" table in README.md between the two marker comments;
    -without it the table is printed. `tests/test_claimkinds.py` fails if the README drifts.
    +`--write` rewrites the table in docs/claim-kinds.md between the two marker comments;
    +without it the table is printed. `tests/test_claimkinds.py` fails if that file drifts.
     """

     from __future__ import annotations
    @@ -337,7 +337,7 @@ def require(layer: str, names) -> None:


     BEGIN, END = "<!-- claim-kinds:begin -->", "<!-- claim-kinds:end -->"
    -README = Path(__file__).resolve().parent.parent / "README.md"
    +DOCS = Path(__file__).resolve().parent.parent / "docs" / "claim-kinds.md"


     def _cell(s: str) -> str:
    @@ -345,9 +345,10 @@ def _cell(s: str) -> str:


     def table() -> str:
    -    """The README block between the markers, markers excluded."""
    -    rows = ["Kinds with a Lean meaning theorem have a proven semantics; the rest have a gloss only (a reading "
    -            "a person chose, checked by review). The meaning theorem is proved once, for the kind: whether a given "
    +    """The block of docs/claim-kinds.md between the markers, markers excluded."""
    +    rows = ["Kinds with a Lean meaning theorem have a proven semantics; the rest have a gloss only: a sentence we "
    +            "wrote in the registry (by an automated session); nothing checks it against the code and no specialist "
    +            "reviewed it. The meaning theorem is proved once, for the kind: whether a given "
                 "run replays its certificate in Lean is shown by the label of that run's verdict.", "",
                 "Params gives where each layer reads a parameter (see `params` in the module docstring; `?` marks an "
                 "optional key).", "",
    @@ -369,9 +370,9 @@ def readme_block(text: str) -> str:

     def main(argv: list[str]) -> int:
         if "--write" in argv:
    -        text = README.read_text()
    +        text = DOCS.read_text()
             head, rest = text.split(BEGIN, 1)
    -        README.write_text(f"{head}{BEGIN}\n{table()}\n{END}{rest.split(END, 1)[1]}")
    +        DOCS.write_text(f"{head}{BEGIN}\n{table()}\n{END}{rest.split(END, 1)[1]}")
             return 0
         print(table())
         return 0

**The hash.** sha256 of `physverify/claimkinds.py` before the edit:
`51fc7fd6fe2b332b7f38e18332495628615b912ce3d8faee6c5a3e96ee0a2cf4`; after it:
`4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090`. The second is `CLAIMKINDS_SHA256` in
`benchmark/reading_layer_b.py` from the edit on, and it is the hash the layer-B entries of the re-read of v3 and
of v4 will carry.

**What else moves with it.**

- `benchmark/reading_layer_b.py`: the one line that holds `CLAIMKINDS_SHA256`. `ROWS` is not edited. The file's
  own sha256 goes from `40e820aacd3a2fa31a46fbd4a1f942ec6c8164b789ff4b8d6053aa90b1a24077` (recorded in 9.8) to
  `dee73bdd950dcb626d95277f4fc7d08f99ad75b3b40507bde10e35a42d36ffef`.
- `benchmark/READING_POLICY_EVIDENCE.md`: the same hash, in the sentence above its printed copy of `ROWS`. That
  file is a copy for reading, not a record, and no layer-A reader opens it.
- The short claim-kinds table of `README.md` (one row per kind, with where a verdict comes from) is written by a
  module of its own, `physverify/claimkinds_readme.py`, which imports the registry. Its hand-written column is not
  in the registry file, so that correcting it does not change the hash above. `tools/readme_kinds.py`, which wrote
  both tables and replaced the sentence in the generated page while the registry could not be edited, is deleted.
  The generated block of `docs/claim-kinds.md` does not change: it already carried the new sentence. In the short
  table of `README.md` two cells of the hand-written column are reworded (`update_conserves_order_p`,
  `reconstruction_order_p`: the exact check decides, and a Lean run does not change the verdict).

**What is not changed: the record of round 2.** The four hashes of 9.8 stay as they are, here, in
`policy_dev/round2.json` and in `policy_dev/round2_report.md`. They are the hashes of the four scorer files as they
were at the scored commit (`693daff`, the parent of the score commit), and they are compared with the files of
that commit, read from the git history, not with the working tree. A consequence, stated so that it surprises no
one: from this edit on `benchmark/reading_layer_b.py` in the working tree no longer has the hash recorded in 9.8,
and `score_round2.py` run in the working tree refuses, as 9.8 says it does. Round 2 is not scored again. The tests
that reproduce its record export the scored commit and run the scorer there.

**The rule from now on.** Until v4 is scored, every edit of a file a reader is shown is preceded by a dated
amendment in this file that gives its diff. We apply the same rule to `physverify/claimkinds.py` and to
`benchmark/reading_layer_b.py`, which a layer-A reader is not shown but which decide the layer-B entry of every
reading.

## 11. Amendment of 2026-11-30: the protocol of the two later readings

Written after round 2 was scored and after section 10, and committed before any reader of either later reading
is started. No item of v3 or v4 was read for meaning to write it, no reading was written and no checker was run.
Sections 1 to 10 stand, except where a point below says otherwise. This text was revised once, on the same
day and before any reader was started: see the first follow-up line. `v3` is `benchmark/outside_v3/` (outside set
3, 69 items), `v4` is `benchmark/outside_v4/` (outside set 4, 84 items).

**(a) Which readings, in which order.** Two readings under the frozen policy (sha256
`6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0`, the last entry of section 8):

1. the re-read of v3. It is read, accepted (f), scored (g), and its record is committed;
2. then, and only then, v4. No reader of v4 is started before the record of the re-read of v3 is committed.

The policy is not edited between the two (section 5). The re-read of v3 is not out-of-sample: the policy was
motivated by v3's outcome (section 6b), and v3 has been read once before. v4 has been read by nobody but its
collector; it is the only clean test (sections 6b and 9.6 i).

**(b) Readers.** For each of the two sets: two readers, each a separate session, each over ALL items of the set
(69 and 84). This is what the scored round 2 did (two readers, all items). The first reading of v3 was different:
one reader (A1) over the 69 items and a second (A2) over the 12 items of `outside_v3/subset_a2.txt`. The re-read
does not use that subset: with two readers over all items, agreement is counted on every item and not on a
sample of 12, and the two sets are read in the same way. The alternative, taken for neither set, was one reader
plus a second on a sample.

The readers are automated language-model sessions of one model family, so limit 6a applies to their agreement.
All four sessions are started with the same model and the same settings; the manifest of each session (f)
records both, and a difference is reported. In the record the readers are `r1` and `r2` of their set, in the
order in which their sessions were started. The two readers of one set may run at the same time; neither can see
the other's folder.

**(c) What a reader is given.** Exactly four things: three files and its brief. Nothing else.

| | re-read of v3 | v4 |
|---|---|---|
| the policy | `benchmark/READING_POLICY.md` | the same file |
| the validator | `benchmark/reading_schema.py` | the same file |
| the view of the set | `benchmark/later_readings/view_v3.jsonl` | `benchmark/later_readings/view_v4.jsonl` |
| the brief | `benchmark/later_readings/reader_brief_v3.md` | `benchmark/later_readings/reader_brief_v4.md` |

The validator imports `json`, `re`, `sys` and `pathlib` of the Python standard library and nothing of this
repository, so it needs no other file. It was run before any reader was started, in a folder outside the
repository that was not a git repository and held the policy, the validator and the view of v3 under the paths
above, a copy of the brief, a hand-written readings file for one development item
(`zhang_shu_2010_maxprinciple:16`, with the reason code the policy prints for it) and a one-line item list with
that id. The validator printed `0 error(s)` against the one-line list and, with the command of the brief, against
the view of v3, the one error that the item ids differ, as it must.
`tests/test_later_readings.py` repeats the run in a temporary folder with a synthetic readings file.

**The reader runs the validator itself**, inside its folder, and may fix what it rejects (section 1). We run it
again after delivery (f).

The two briefs are identical except for the name of the view (`view_v3.jsonl` or `view_v4.jsonl`, twice). The
brief is the same for both readers of a set, so one hash covers both sessions. It names no reader number: the
`reader` field of every delivered file is the string `reader`, and which file is whose is recorded by the path
it is committed to and by its manifest.

**The brief of round 2 is not in this repository.** `benchmark/policy_dev/` holds what the round-2 readers
delivered and what they were to be shown, not the text they were told. The two briefs were therefore written
from the rules of sections 1 and 9.3 and from the command in `benchmark/policy_dev/README.md`. They ask what
9.3 asked of round 2: every field read in full; the field lengths; the reader's own list of gaps. Round 2 took
the last two as files beside the readings (`lengths_<reader>.json`, `gaps_<reader>.md`). A session of the later
readings delivers ONE file, so both go into that file's top-level `about` object (`about.lengths`,
`about.gaps`), which the validator admits and which is not part of the compared form. New against round 2, all
three because of (e): the brief forbids any use of the network, any attempt to read outside the folder, and
handing items to another session.

sha256 of the files as committed. `tests/test_later_readings.py` fails when a file below does not have its hash.

<!-- later-readings-hashes:begin -->
- reader `benchmark/READING_POLICY.md` `6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0`
- reader `benchmark/reading_schema.py` `6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5`
- reader `benchmark/later_readings/view_v3.jsonl` `87b2dc3347a79f11a8d16e13c6477236d866ba143b2de64984d6f59ff6507aeb`
- reader `benchmark/later_readings/view_v4.jsonl` `cf46be48b4776f97ce960b01cb6f7dda990634fb566e01de946fb73001b61dcd`
- reader `benchmark/later_readings/reader_brief_v3.md` `b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a`
- reader `benchmark/later_readings/reader_brief_v4.md` `849d22bf828071c55c9971071f93916c51234c0a2e602ccb9fd704cc70816bb6`
- ours `benchmark/outside_v3/items.jsonl` `2a2731446ba19be9ccf98878a20041673eed881e3b2d37aeb23a3d82cd1c4933`
- ours `benchmark/outside_v4/items.jsonl` `e09abaa11040790acd7d8678ff837d5d57badfcc22045ce684db0e2cda34d897`
- ours `benchmark/later_readings/strip_views.py` `a5e6d102b2ef8f3eb942e14e9f2bd2b646a33374b7d8f19d4a38f61d35c710ed`
- ours `benchmark/later_readings/accept.py` `d8c98c3691fe35d3b64bf341aaf64c0458e43acee9bd37c4b2cc5e24f026ed58`
- ours `benchmark/reading_layer_b.py` `dee73bdd950dcb626d95277f4fc7d08f99ad75b3b40507bde10e35a42d36ffef`
- ours `physverify/claimkinds.py` `4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090`
<!-- later-readings-hashes:end -->

`reader`: given to a reader. `ours`: never given to a reader. The scorer (g) is not in the list because it does
not exist yet; its line is added below, in the follow-up lines, before the first reader is started.

**(d) The fields of the view.** Both views carry exactly the fields of the view the policy was measured with in
round 2, `benchmark/policy_dev/stripped_all.jsonl`: `id`, `sentence`, `scheme`, `hypotheses`, `location`, and in
each entry of `hypotheses` the two keys `hypothesis` and `location`. These are the five fields section 1 lists
and the five the policy names as its input (its section 1). The policy text tells the reader to use no other
field, and it never names a key inside an entry of `hypotheses`.

The view of the FIRST reading of v3, `outside_v3/stripped.jsonl`, carries more: the collector's
`quantifier_kind` of each item, and in each entry of `hypotheses` a `standing` flag (true for an assumption
stated once for a section or a paper); it names the text of a hypothesis `text`, not `hypothesis`. The readers
of the first reading saw both. The re-read does not use that file, and the file is not edited. The views of the
later readings are new files, `benchmark/later_readings/view_v3.jsonl` and `view_v4.jsonl`, both written by
`benchmark/later_readings/strip_views.py`. It copies the five fields, renames `text` to `hypothesis`, drops
`standing`, and changes the text of no field. Nothing is added to the directory of a set before it is read.

Why. A reader who is shown the collector's quantifier is not reading the quantifier from the sentence, and
round 2 measured the policy without it. The `standing` flag is the collector's judgement of where a condition
applies, and the view of round 2 does not have it. The rename makes the entries of the three views the same.
The alternative, to keep `text` and `standing` as the first reading of v3 saw them, was rejected for these
reasons.

The one known-false item of v4 (`outside_v4/known_false.jsonl`) is in no view and is not read under this
section. v3 has none.

**(e) The sandbox, and its one known hole.** Each reader session runs in a sandbox. Its whole file system is
one folder that holds copies of the three files of (c) under their paths in this repository, plus the
system's programs. The brief is its prompt. There is no repository in it, no history, no commit subject, no
memory or instruction file of ours, and the session has no web tool. The exposures of 9.9 (commit subjects, an
instruction file, an index of notes, git commands) are closed by this, not by a promise of the reader.

The hole: the sandbox shares the machine's network, because the session must reach the model's interface. A
script run by the session could in principle fetch a URL. Therefore:

- the brief forbids any use of the network and any attempt to read outside the folder;
- every tool call of the session is logged, and the log is audited after the session ends;
- **a reading whose audit shows any path outside its folder, any URL, or any network call is VOID.** It is
  reported, kept, not scored, and replaced by a fresh reader. A use of the system's programs by name (`python3`,
  `sha256sum`) is not a path outside the folder; an attempt to open, list or search a file or directory outside
  the folder is, whether or not it succeeded;
- also VOID, with the same consequence: a session that was given a file that is not in the list of (c), or a
  file whose sha256 in the manifest is not the one printed in (c), or a prompt that is not the brief of (c).

What the audit cannot show: what a session did inside the model without a tool call, and whether a text it was
shown whole was attended to. The session logs are kept by us outside this repository; the audit's result is
our statement, as the delivery check of 9.3 was.

**(f) Delivery and validation.** A session delivers one file, `readings.json`. It is committed, unchanged, to

- `benchmark/later_readings/readings_v3_r1.json`, `readings_v3_r2.json` (the re-read of v3),
- `benchmark/later_readings/readings_v4_r1.json`, `readings_v4_r2.json` (v4),

together with the session's manifest, a file beside the reading in the same commit: the sha256 of every file
the session was given, the commit they were copied from, the hash of the prompt, the model and its settings.
The name of each manifest file is written in the follow-up lines below when it is committed.

After delivery we run, in this repository,

    python3 -I benchmark/later_readings/accept.py READINGS.json VIEW.jsonl

which runs the validator against the ids of the view and compares `policy_sha256` with the frozen hash. A file
is ACCEPTED when the validator reports no error and the hash is the frozen one. Otherwise it is VOID. A session
that has ended cannot deliver again, so there is no second delivery: **a void file is reported, kept (under
`benchmark/later_readings/void/`, with its manifest), not scored, and replaced by a fresh reader** that takes
its place (`r1` or `r2`). The number of replacements, for whichever reason of (e) or (f), is reported beside
every number of that set. If two replacements in a row of one place are void, we stop and report; nothing is
scored for that set until a dated amendment says how it continues.

The script also compares `about.lengths` with the view and counts the entries of `about.gaps`. As in 9.3, a
length mismatch or a missing gap list does not void a file; it is printed beside the result. The delivery
check of 9.3 (was every field shown to the session whole) is done from the session log, outside this
repository, with `benchmark/policy_dev/delivery_check.py`, and reported per reader; it does not void a file
either.

**Nobody edits a reading after delivery**, for any reason. Layer B is written to a copy (g). No reader is
replaced for what its reading says: only for the reasons of (e) and (f), which are decided from the audit, the
manifest and `accept.py` before the reading is compared with anything.

**(g) What is scored, and how.**

- *Agreement of the two readers* of a set is reported by the comparison rule of sections 2 and 4, with the
  total order of 9.5: full form, per field, the closed part, kappa on `property` and `class_family`, and the
  secondary endpoint of 9.4, over all items of the set. There is NO bar and no pass or fail: the bar of
  sections 3 and 9 belonged to the measurement of the policy, which is over. The policy prints no item of v3 or
  v4, so no item is left out.
- *Layer B* is `lookup` of `benchmark/reading_layer_b.py` at the sha256 of section 10, printed in (c), with
  `physverify/claimkinds.py` at the sha256 printed there. It is applied by us to a COPY of each accepted file;
  the delivered file is not rewritten. By section 10 neither file changes before v4 is scored except by a dated
  amendment with its diff, made before the next reader is started.
- *The checker pin.* Each set is scored with the checker at one commit of the main branch, its pin. The pin of
  a set is written into a file in the set's directory (`outside_v3/REREAD_PIN.md`, `outside_v4/V4_PIN.md`) and
  into a follow-up line below, and both are committed BEFORE the checker is run on anything derived from that
  set's readings. For v4 the freeze record (`outside_v4/FROZEN.md`, 2026-11-28) already precedes any run: no
  checker has been run on v4. The pin of v3's re-read need not be a pin of its first reading
  (`outside_v3/V3_PIN.md`); the first reading's scores are not changed by the re-read.
- *The narrowing rule applies*: a verdict on a special case passes to the printed sentence one way only. For a
  universal sentence a refutation passes and a verification does not; for an existential sentence the reverse;
  with no quantifier on record the result is UNKNOWN. **Every reading leaves the sentence's quantifier on record
  itself.** The frozen schema already forces it: the validator rejects a claim whose `quantifier` does not have
  exactly the four slots `scheme`, `cfl`, `params`, `data`, each from a closed list. The earlier sets lacked
  this: the readings of the second set record no quantifier, and the first reading of v3 was scored with the
  collector's `quantifier_kind` and a judgement of the scorer about which parameter it describes. In the later
  readings the quantifier used by the rule is the reader's, from those four slots, and the collector's
  `quantifier_kind` is used for no verdict. An item with a reason code has no quantifier and no verdict: it is
  a gap.
- *Words.* A field is one item scored once: `alone` against `expected_alone`, `with_hypotheses` against
  `expected_with_hypotheses`; each item has the two. An item is *stated* when a specification of at least one
  of its claims is written in the checker's formal language, from the claim kind layer B gives, and run. A
  field is *decided on a special case* when the checker answers VERIFIED or REFUTED for what was run; *decided
  as printed* when, after the narrowing rule, a VERIFIED or REFUTED holds for the printed sentence. A field
  decided as printed is a *match* when the verdict agrees with an expected value TRUE or FALSE, and *wrong*
  when it contradicts it; a field whose expected value is UNSURE is not scored; every other field is a *gap*.
- *The primary endpoint* is, for v4 and reader `r1`: the number of fields decided as printed, with its split
  into match and wrong, out of the fields whose expected value is TRUE or FALSE. Reported beside it and not the
  endpoint: the same for `r2`; items stated; fields decided on a special case; the counts by reason code and by
  layer-B miss; the same table for the re-read of v3, labelled as not out-of-sample. Which reader is `r1` is
  fixed by the order in which the sessions are started, before either has delivered. The alternative, to score
  only items on which the two readers agree, was not taken: the first reading of v3 scored its first reader and
  reported the second as a sensitivity number, and this section keeps that.
- *The scorer.* No existing script applies unchanged. `outside_v3/run_v3.py` scores readings of another shape
  (a reader's own specification and its list of narrowed parameters, with the collector's `quantifier_kind`)
  at two fixed pins. A scorer for layer-A readings must be written. It has to fix what this section leaves
  open: how a layer-B entry becomes a specification the checker runs, how the four quantifier slots map to the
  narrowing rule, and how the verdicts of an item's several claims give the verdict of its two fields. **It is
  written, tested on synthetic readings and committed before the first reader of the re-read of v3 is started,
  and its path and sha256 are added to the follow-up lines below in that commit.** It is not changed between
  the two sets except by a dated amendment with its diff. It is not written in the commit of this section.

**(h) Exposure to v4 so far**, from the records, of every session other than the collector:

- the policy author (section 6): five commit subjects of the collection, which name the topics of three
  sources and the size of the set (84 items, 1 known-false); the names of the v3 and v4 test files;
- the reviser of the policy (9.6 v): the two directory names;
- `benchmark/WHO_READ_WHAT.md` records nothing further: "readers, scorer: none yet";
- the session that wrote this section, the two briefs, the view script and `accept.py`. It opened
  `outside_v4/FROZEN.md` and `outside_v4/README.md` in full: the ten source identifiers with their item counts,
  the aggregate counts of the expected values, of `quantifier_kind` and of the property tags, and the meaning
  of each field. It ran scripts over `outside_v4/items.jsonl` and over the view that printed the number of
  lines and the names of the keys, and nothing else. It counted the lines of `known_false.jsonl`,
  `skipped.jsonl`, `ERRATA.md` and `SOURCES.md` (1, 57, 0, 85) without opening them. One search printed two
  lines of `tests/test_outside_v4_schema.py` (field names). One `git log` of the directory printed the first
  forty characters of the subjects of the thirteen collection commits, which name each source by number and by
  a few words of its topic. It printed, opened or quoted no sentence, scheme, hypothesis, expected value or
  justification of v4, and it wrote no reading. Of v3 it opened `FROZEN.md`, `README.md`, `V3_PIN.md`,
  `strip_v3.py`, the head and the scoring function of `run_v3.py`, and the same counts of keys; no item text.

Not recorded, and therefore not claimed: whether any other session that worked in this repository since
2026-11-28 opened a file of v4. The files were in every working tree. No record says that one did.

What a reader of v4 can have seen of v4 before it reads: nothing through the sandbox of (e). What it may hold
from the model's training about the published sources of v4 is outside any control of ours.

**(i) Frozen from this section on.** The rule of section 10, restated: until v4 is scored, the policy, the
validator, the two views, the two briefs, the view script, `accept.py`, `benchmark/reading_layer_b.py` and
`physverify/claimkinds.py` are not edited. Any change to one of them is a dated amendment in this file that
gives the diff and the new sha256, committed before the next reader is started; a reader started before such a
change is reported with the files it was given. `tests/test_later_readings.py` holds the hashes of (c). The rule
at the end of 9.9 stays in force although a reader in the sandbox sees no commit subject: until v4 is scored,
commit subjects on the main branch name no result, no item, no topic of an item, no check and no rule.

**Follow-up lines** (dated, appended only; nothing above is changed by them):

<!-- later-readings-followup:begin -->
- 2026-11-30, before any reader was started. This section was first committed with the views at
  `benchmark/outside_v3/view.jsonl` and `benchmark/outside_v4/view.jsonl`, each written by a script in its
  set's directory. A test tied to the paper lists the files of `benchmark/outside_v4/` and failed on the two
  new files, so views and script moved to `benchmark/later_readings/` (`view_v3.jsonl`, `view_v4.jsonl`,
  `strip_views.py`). The bytes of the two views did not change (same sha256). The briefs changed in the path
  of the view only, twice each, and so did their sha256. In the text above, changed in place: the paths, the
  hash list, and the sentence in (c) on the run of the validator in a bare folder, which now lists what the
  folder held. Nothing else was changed.
- 2026-11-30, before any reader was started. The mapping from the four quantifier slots, the polarity and the
  direction of a reading to the narrowing rule, which (g) left to the scorer, is fixed by
  `benchmark/later_readings/carry_rule.json` (sha256
  `fdf5cb883addde44af58c977093eb865ef2477feb065637078f9a3b33e3d3fd0`), a table of 288 rows with one reason each.
  In place of a yes/no "narrowed", the writer of a specification records for each slot how the specification
  relates to the sentence (`same`, `narrowed`, `widened`, `incomparable`), and for the cfl slot whether the
  decided statement covers a range of CFL numbers or one value. cfl `unstated` has the class `neither`: no
  verdict passes to such a claim. One sensitivity is declared: a second lookup in which cfl `unstated` has the
  class `existential_bound`; it is reported beside the endpoint and is never the endpoint. The directions
  `sufficient` and `none` are scored by the rows; `necessary` and `equivalent` get no claim kind and never reach
  the scorer. The verdict words are data of the file too: only the words of its key `decisive` (VERIFIED,
  REFUTED) have rows; for a word of `carries_nothing` (every other word the checker or the runner can give for
  a claim) the scorer makes no lookup and the field is undecided; a word in neither list is a refusal. The file
  was written without opening any item, view or reading of v3 or v4, and no checker was
  run. The scorer holds no rule of its own: it looks rows up in this file and refuses to score on a missing
  row, a double row or a row marked as an input error. `tests/test_carry_rule.py` checks every row against a
  search over small finite models and holds this hash; `benchmark/later_readings/CARRY_RULE.md` shows the same
  table to a reader and is written from the file by `benchmark/later_readings/carry_rule_doc.py`.
- 2026-11-30, before any reader was started. The file of the line above was replaced by a second version:
  `benchmark/later_readings/carry_rule.json` (sha256
  `6a15cfb34d54fbbe68c62f358d6e63bf5c211819b6f9d4956c6fc4e29be992be`), 528 rows. The earlier sha256
  (`fdf5cb883addde44af58c977093eb865ef2477feb065637078f9a3b33e3d3fd0`) is void. Why: the first version took the
  decided statement to have the sentence's quantifier in each slot ('for some' on an existential slot), and the
  checker never decides that; the decided statement is now what the checker decides, "for every member of the
  specification's set, in every slot, the property holds". A relation is now a relation of sets only (the
  specification's set against the sentence's), and the note that made `narrowed` and `incomparable` stand for a
  relation of quantifiers is gone. Also new: the class `not_applicable` (cfl `not_applicable`, params `none`, data
  `not_applicable`: the claim has nothing in the slot), apart from `fixed` (one named member); the `spec_cfl`
  value `some_bound`, for the one claim kind that states "there is a bound below which"
  (`stable_for_small_cfl`); the `spec_cfl` value `none`, for a specification with no CFL number in its
  statement; the key `exchange`, the one exchange of VERIFIED and REFUTED (negative polarity), as data. Rows
  whose `passes` changed (true, false or input error), counted on the 272 rows whose key is in both versions:
  66, by class existential 22, fixed 32, existential_bound 8, universal 4. Of the 64 rows of the class
  `not_applicable` that have a `spec_cfl` of the first version, 24 differ from the first version's `fixed` row of
  the same slot, relation, `spec_cfl` and verdict (cfl 16, params 4, data 4). The other 192 rows have a
  `spec_cfl` value that the first version did not have. `sensitivity`, `direction`, `order`, `decisive` and
  `carries_nothing` did not change. No item, view or reading was opened and no checker was run.
  `tests/test_carry_rule.py` checks every row against a search over finite models written from the model and
  not from the rows, one slot at a time and two slots at a time, and compares the file's hash with this line,
  the last that records it.
- 2026-11-30, before any reader was started. **The pin.** Both later readings are scored with the checker at commit
  `dbcf669` of the main branch (`dbcf669ff824acfeb90a216455cb9177e3748dd7`). The pin files are
  `benchmark/later_readings/REREAD_PIN.md` and `benchmark/later_readings/V4_PIN.md`. This corrects the names and
  the place given in (g) (`outside_v3/REREAD_PIN.md`, `outside_v4/V4_PIN.md`): nothing is added to a set's
  directory before it is read. It is also stronger than (g), which asks for the pin before the checker is run: each
  pin file is committed before the first READER of its set is started, and the runner refuses otherwise. How, from
  `benchmark/LATER_RUNNER.md`: "The runner takes the LAST commit that touches it as "the pin commit" and refuses a
  readings file that was not committed after it"; it also refuses when "the pin file is not committed, or differs
  on disk". The runner does not import the checker of the working tree: "The pin is checked out with `git worktree
  add --detach` in a temporary directory outside the repository", the subprocess runs with the pin's root on its
  path, and a run stops, and writes nothing, "when `physverify` was not imported from the pin's checkout, the
  checkout is not at the pin or is not clean". A later move or edit of a file on the main branch therefore changes
  no verdict.
- 2026-11-30, before any reader was started. **Lean.** No Lean runs for the later readings. The pin's Lean store is
  carried, not re-measured. The pin files say: "Before this file was written we checked that
  `measure_lean.lean_key` at the pin equals the store's `key` (digest `b89134dffe34`); the runner checks it again
  at every run", and "The store is a carried store. It records no Lean run of its own: its 686 theorem files are
  text-identical to those of the measured run it was carried from." A specification written for these readings has
  its theorems in no store, so its verdict keeps the label of the exact check: "A theorem that no store holds is
  answered "not measured", which the checker treats as a failed call: no label is upgraded on it"
  (`benchmark/LATER_RUNNER.md`). A Lean run on such specifications, if it is ever done, is a separate dated step
  after the score, and it changes no verdict and no score. That an unmeasured answer changes no status is asserted
  at every run ("A verdict's status is taken from the checker's report before any Lean answer, and the run asserts
  that the answers changed no status"; the run stops when "an answer from the Lean store changed the status of a
  check or a verdict"), and it was tried once: in
  `tests/test_run_later.py::test_theorems_are_answered_from_the_store_or_counted_as_not_measured` one new
  specification states 1 theorem that no store holds; its verdict stays VERIFIED with the guarantee `exact`, and
  its Lean field reads "not measured".
- 2026-11-30, before any reader was started. **A third role: the spec writer.** (g) says that a specification is
  "written in the checker's formal language, from the claim kind layer B gives", and does not say by whom. Decided:
  - TWO spec writers per set, one for the reading of reader `r1` and one for the reading of reader `r2` ((g) scores
    `r2` too; an earlier draft of ours gave `r2` no specifications, and this corrects it).
    `benchmark/LATER_RUNNER.md`: "There are two spec writer sessions per set, one for r1's readings file and one
    for r2's. Each is given only its own reader's file, never the other reader's and never the other writer's
    bundle." Each is a session in the sandbox of (e), started only after BOTH readings of the set are committed,
    audited and accepted (the runner refuses when "a bundle is not committed after the readings files of BOTH
    readers").
  - A spec writer is given: the view of the set; its reader's accepted reading; the layer-B entry of each claim of
    that reading; the documents `docs/spec-format.md`, `docs/reconstruction-spec-format.md`, `docs/claim-kinds.md`,
    `docs/systems.md`; every file under `schemes/` (the example specifications); and its brief,
    `benchmark/later_readings/spec_writer_brief.md`, as its prompt. The list of documents is the tuple
    `WRITER_FILES` of `tests/test_writer_files.py`, which is the authority: `docs/class-theorems.md` and
    `docs/limiters.md` were on the list as planned and are EXCLUDED by that test (each has a line with a name of an
    outside set; the format document carries their material), and `docs/schemes.md` is not given (it names an item
    of an outside set with its verdict). The layer-B entries are a file we generate,
    `benchmark/later_readings/layer_b_<set>_<reader>.json` (`layer_b_v3_r1.json`, ..., `layer_b_v4_r2.json`): a
    copy of the accepted readings file on which `python benchmark/reading_layer_b.py <the copy> --write` was run,
    which sets `layer_b` on every claim; the delivered readings file is not touched, and the copy is committed
    before the writer is started. NOT given: any code of the checker (a writer cannot run a check), any expected
    value, any earlier reading, specification or verdict of any outside set, the other reader's reading, the rule
    file, the runner or its document, the policy (the brief quotes the table of its rule 1.3 and its rule 1.4,
    which the writer needs for one value, below).
  - `tests/test_writer_files.py::test_no_file_given_to_the_writer_names_an_item_a_source_or_a_spec_file_of_an_outside_set`
    holds that no file on that list contains an item id or a source id of any of the four outside sets, nor the
    name of a specification file of one unless the same name is the name of a file under `schemes/`, nor the path
    of the benchmark directory. The test does not print how many names that exception drops (it asserts a number
    from 0 to 39); computed with its function `matched_names` on the commit this line was written on, it is 0.
  - `docs/claim-kinds.md` is a table a layer-A reader must not see. The spec writer sees it, after layer A is
    committed, and can change neither a reading nor a layer-B entry.
  - For each claim with a candidate kind the writer writes one specification or one reason code from a closed list.
    `benchmark/LATER_RUNNER.md`: "`reason` is one of `no-formula-in-item`, `parameter-not-given`,
    `outside-documented-fragment`, `spec-invalid`"; by the runner's code the first three are the spec writer's, and
    the last is also what the runner gives a specification that is still invalid after the one repair round. A
    claim without a candidate kind gets no entry.
  - ONE claim per reader's claim: one specification, one kind, one statement. The writer may not add a second
    claim, for instance to say "exactly order p": neither the format nor layer B can say it in one claim, and a
    denial of a higher order is the reader's to record, by polarity. The reconstruction document shows a second
    claim with `expect` for "exactly p"; the brief forbids it. What the runner enforces: every claim with a
    candidate kind "has exactly one entry", and a reconstruction specification's "`claims` list must hold exactly
    one entry of each kind the bundle uses it for (with two it would be open which one answers the reader's
    claim)". In a scheme or class specification `claims` is an object, with one key per parameter.
  - For each specification the writer records, for each of the two fields, the relation of the specification to the
    claim in each of the four slots, a word of `relations` of `benchmark/later_readings/carry_rule.json` (`same`,
    `narrowed`, `widened`, `incomparable`; version 2 adds no relation and makes each a relation of sets only), and
    `spec_cfl`, a word of the file's `spec_cfl` (`range`, `value`, and in version 2 `some_bound` and `none`; `any`
    is the file's word for the other three slots and is not recorded by a writer). The slot values are the
    reader's, read from the sentence alone.
  - The writer records ONE extra value per claim with a specification, `cfl_with_hypotheses`: the cfl slot as
    policy rules 1.3 and 1.4 give it for the sentence together with the item's `hypotheses` field.
    `benchmark/LATER_RUNNER.md`: "`alone` is looked up with the reader's four values"; "`with_hypotheses` is looked
    up with the reader's scheme, params and data values and the spec writer's `cfl_with_hypotheses`". That value is
    the writer's and not the blind reader's, and the results page says so "at the endpoint and in the heading of
    every `with_hypotheses` column". Its agreement is not measured against a bar. One number is reported: how often
    the two writers of a set record the same value, on the claims on which `r1` and `r2` agree at layer A and for
    which both writers gave a specification (point 9 of "What a run does" in the runner's document). The primary
    endpoint of (g) is unchanged.
  - The tag `context_hypotheses` leaves no slot unrecorded. Policy 3.2: "Conditions that only the item's
    `hypotheses` field lists are not recorded. If the sentence opens with one of the markers of
    `context_hypotheses`, that single tag records that its conditions are outside it." Policy 3.3: "None is flagged
    when `context_hypotheses` is present." So with the tag a missing CFL condition is not flagged, and the cfl slot
    is what rule 1.3 (and 1.4) gives for the sentence.
  - "Under a CFL condition" with no number. Where layer B gives the kind that states a bound
    (`stable_for_small_cfl`, `spec_cfl` `some_bound`), nothing is chosen. Otherwise the specification takes the
    range (0, c] with c the largest bound the item prints; if the item prints none, the writer chooses c and
    records the note `cfl_chosen_by_writer` in the entry's `notes` list. The runner's tuple `WRITER_NOTES` is the
    closed list of notes (`param_chosen_by_writer`, `cfl_chosen_by_writer`), and "The runner counts the entries
    with each note, per reader, on the results page."
  - A parameter that the sentence does not print and the specification must fix (the eps of a WENO weight, a
    speed). Where the reader's params class has a set (`universal`, `existential`), the params relation is
    `narrowed`. Where the reader recorded params `none`, the class is `not_applicable` (the params slot has no
    class `fixed` in version 2) and the rule file makes `narrowed` an input error; the writer then records
    `incomparable` in both fields, so nothing passes, with the note `param_chosen_by_writer`. We lose the field,
    and never pass a verdict for a parameter we chose. Confirmed in the runner: the note is admitted for that class
    only ("where the reader's params class is `universal` or `existential` ... the note there is a bundle error
    that names the item, the claim and the class"), and "any other params relation beside this note makes the
    runner refuse the bundle".
  - The same holds in the scheme slot, by the rule file and with no note to count it: where the reader recorded
    scheme `single` (class `fixed`), `narrowed` is an input error. A specification that must fix something there
    that the sentence leaves open (the flux of "a scalar conservation law", the sign of a speed) is recorded
    `incomparable`, and nothing passes. The brief gives the writer the pairs of class and relation that the rule
    file marks as input errors, without saying which verdicts pass, and tells it to record `incomparable` where the
    true relation is not available.
  - `spec_cfl`, by the rule file and its page: `range` also for the kinds whose key is one number c and whose
    statement is over every CFL number up to c (`monotone_under_cfl`, `positive_depth_under_cfl`, `ssp_preserves`);
    `value` only for a statement at one CFL number; `some_bound` only for `stable_for_small_cfl` (the page: "the
    one kind that does not state "for every member of a set""); `none` when no CFL number occurs in the
    specification's statement. The kinds decided on the specification's own data have a set of one member, "which
    is `narrowed` against a sentence that is universal over data" (the page). `some_bound` VERIFIED on a class
    means that each scheme has its bound, not one bound for all (the file: "a bound on the CFL number may depend on
    the scheme and on the parameters"); the brief says so.
  - The rule file's `about` says "no claim kind states a denial". We qualify it here without changing the file: it
    is true of the kinds a reading can get through layer B, not of the whole registry. Four kinds of the theory
    layer (`dim_mismatch`, `law_vs_evidence`, `orbit_excluded`, `trajectory_vs_evidence`) and `exact_order_p` state
    a denial. Layer B reaches none of them; the docstring of `benchmark/reading_layer_b.py` lists among the "kinds
    no row reaches": "`exact_order_p` and every kind of the variational, conserved, derivation and theory layers
    (not about schemes for conservation laws)".
  - CFL ranges in a specification are ranges of the SIGNED number nu = a dt/dx, closed, and tested at every real nu
    in them. `docs/spec-format.md`, 3.1: "nu = a*dt/dx with the sign of a: the claim is for every real nu with lo
    <= nu <= hi; lam > 0 is not assumed"; ""CFL number at most 1" is `["0", "1"]` for each of the three keys; for a
    < 0 it is `["-1", "0"]`". The writer writes "CFL at most c" as [0, c] with the sign of a ([-c, 0] for a < 0),
    never [-c, c]. Against a sentence's (0, c] the range [0, c] is recorded `same`. The reason is an argument and
    not a proof per kind: for these kinds a violation is a strict inequality that is continuous in nu, so a failure
    at nu = 0 implies one at small nu > 0; and for a specification that divides by the mesh ratio the checker at
    the pin itself counts no refutation at nu = 0 (the same section: "A refutation whose witness is at nu = 0 is
    not counted for a spec that divides by `lam`: the row is `UNKNOWN`"); the runner does nothing for it. If the
    sentence does not fix the sign of a and the specification does, that is `narrowed` on the scheme slot where the
    reader's scheme class has a set, and the case of the point above where it is `fixed`. The keys that are one
    bound (`monotone_cfl`, `entropy_stability.cfl`) assume a positive mesh ratio; `ssp.cfl` is the range 0 <= nu <=
    c, "so an SSP spec needs a > 0".
  - An order sentence gets the ONE kind layer B names: `lookup` "returns the first row of `ROWS` that matches", and
    the writer has no choice of kind. Two consequences are known before any reading, from the table of
    `benchmark/reading_layer_b.py` and from `docs/spec-format.md`, 3.6. An `order_of_accuracy` reading of one
    scheme without region `everywhere` goes to `consistent_order_p` (row B15; B14 takes `everywhere`), which
    answers UNKNOWN for a limiter scheme or a nonlinear flux: a lost field, not an error. A `convergence_rate`
    reading goes to a float study (rows B16 to B18) that "reads p as "p, within the tolerance", not as "at least
    p"", tolerance 0.2; an observed order above that band is SUSPICIOUS, a word of `carries_nothing`. No wrong
    verdict follows from either.
  - Where a sentence says "at least order p", the specification states the reading's order p.
  - The writer chooses no field: "ONE spec is run once", and both expected fields get their verdicts from the same
    checker verdict through the rule file, each with its own relations.
  - The writer delivers ONE file, the bundle (`specs.json` in its folder), committed with its manifest to the path
    the pin file names (`benchmark/later_readings/specs_<set>_<reader>.json`) BEFORE any checker run on the set.
    Its shape is in `benchmark/LATER_RUNNER.md`, section "The specs bundle": `reader`, `readings_sha256`, `entries`
    and `specs`. The brief asks for one more top-level key, `document_gaps` (defects of the documents); the runner
    does not read it.
  - Validation before the run, at the pin, is `--validate-specs`. It "reads every spec of the first draft **without
    running any check**" and "is four things": the parse at the pin; known keys (every key under `claims` is one
    the pin reads for the kinds the specification is used for, from `benchmark/later_readings/spec_keys.json`;
    every top-level field is one the layer's document lists); ranges, bounds and lists (a range key with lo > hi is
    refused, a bound of the wrong sign is refused, an empty list at a key of the type `nonempty_list` is refused,
    among them the `hypotheses` of `cell_average_max_principle`); and the symbols of a scheme specification (no
    undeclared symbol in a flux or an update). For a reconstruction specification also: no `eps` where the weights
    need it, no `n_cp` with the regime `critical`, a claim entry whose kind is none of the layer, and "a `claims`
    list with no entry, or more than one, of a kind the bundle uses the spec for". Whether a specification states
    the claim "is not judged at all". ONE repair round, on validation errors only: a fresh session in the sandbox
    gets its first bundle and the validation file with the error strings; both bundles are kept; the number of
    repaired specifications is reported. A specification that still fails is not stated, with the reason
    `spec-invalid`. A specification that passes validation and fails at the run gets no repair, is scored
    SPEC_ERROR and is reported in a row of its own; nothing is repaired after a verdict exists.
  - The VOID rules of (e) and (f) for a reader apply to a spec writer's session and to a repair session: the audit
    of the log, the list of files given, the prompt. One addition, for every sandbox session of these readings,
    readers included: a refusal by the model provider's interface BEFORE the output file exists, where the audit
    shows only reads of the files given, is a RESTART, not a void; it is counted and reported with its reason.
    After an output file exists it is a void. The runner does not compare a writer's manifest with the list above
    (it checks the list of a reader's manifest only); that comparison is ours, as the audit is.
- 2026-11-30, before any reader was started. **Faults of the checker at the pin, found before any reading.** One
  family: a claim is a statement about every member of a set the specification gives, and where the specification
  leaves that set empty the pin can answer VERIFIED. `docs/FAULTS.md` has three rows of 2026-11-30 for it. The
  first: "The scheme checker does not refuse `claims.positive_cfl` written `[lo, hi]` with lo > hi: the positivity
  check is then about an empty range"; status "not fixed, on main and at `dbcf669`". The second: "The cell-average
  checker took `reconstruction.hypotheses` as an empty list ... `cell_average_max_principle` was decided", for any
  range of the mesh ratio; status "fixed on main: `UNKNOWN`, "bad spec: hypotheses is a non-empty list". Not fixed
  at `dbcf669` by decision: the pin stays". The third, the family: two more inputs found by reading
  (`claims.tvd_cfl` with lo > hi on a specification written as an update; a negative `claims.monotone_cfl`) and one
  more found by a sweep (a negative `claims.entropy_stability.cfl`); status "not fixed, on main and at `dbcf669`,
  for the 18". The sweep (`benchmark/later_readings/empty_set_sweep.py`, its table
  `benchmark/later_readings/empty_set_sweep.json`, `tests/test_empty_set_sweep.py`) puts the value that empties the
  set at every range, bound and list key of the key file. Counted by us from the rows of the table: 255 inputs over
  47 pairs of kind and key; 60 read VERIFIED at the pin and 59 on main (the faults file classes 19 and 18 of them
  as wrong; the others are the verdict of the same specification without the input, or a bound 0 that leaves one
  point); validation refuses 244. The other 11 are an empty list at five keys of the type `list`:
  `claims.stated_identity.domain` 7, and 1 each at `claims.ssp_class.families`, `claims.ssp_class.conditions`,
  `claims.tvd_monotone_class.conditions` and `claims.tvd_limiter_class.pieces`. There the empty list is a statement
  and not an empty set: "an empty list is a value with a meaning and is not refused:
  `claims.stated_identity.domain` and `claims.ssp_class.families` (the same as the absent key),
  `claims.ssp_class.conditions`, `claims.tvd_monotone_class.conditions` and `claims.tvd_limiter_class.pieces` (no
  condition: a larger class)" (`benchmark/LATER_RUNNER.md`). Of these 11, 3 read VERIFIED, 3 REFUTED and 5 UNKNOWN,
  the same at the pin and on main; the faults file: "none of them reads `VERIFIED` through the list". The pin is
  NOT moved. Every wrong VERIFIED of the family is kept out of the score by validation, which refuses the input
  before any check. After a set is scored, every specification whose VERIFIED reached a field is run again on main
  with the faults fixed, and the result is reported BESIDE the score and never replaces it. That is a separate
  command; it does not exist yet (`benchmark/LATER_RUNNER.md`, "Later": "Not done now").
- 2026-11-30, before any reader was started. **The two format documents are new.** `docs/spec-format.md` (sha256
  `61a85fab4639d7100cb2ce94096d1b6299b6cf53fa451847d822b93792d1e330`) and `docs/reconstruction-spec-format.md`
  (sha256 `0da7f70206120f48ba45e804d63888a8f49fba7be2a844dbde1f3d18cd3bd657`), each hash taken after the pilot
  fixes below. They were written after the pin and after the items of v4 existed, by sessions that were forbidden
  the files of the two unread sets. They are true of the pin by test:
  `tests/test_spec_format_doc.py::test_true_of_the_pin` and
  `tests/test_reconstruction_spec_format_doc.py::test_true_of_the_pin` run every tagged block against `physverify/`
  of `dbcf669`. The record of their session logs, as checked by us on 2026-11-30 (a scan of every tool call for a
  path under an outside set, and of every call AND every result for each item id and source id of the four outside
  sets): the session that wrote `docs/spec-format.md` named no path under any outside set and did not read
  `run_v3.py`; one item id of set 1 was in a result, because it read `docs/schemes.md`, which quotes it (not a file
  of an outside set). The session that wrote the reconstruction document named `benchmark/outside`,
  `benchmark/outside/specs` and `benchmark/outside_v2` (globs, to count field names; these sets are already scored,
  so this is NOT a void), nothing of v3 or v4, and no item id or source id of any set was in a result. The session
  that fixed the documents after the pilots named no outside path; THREE item ids of v3, of one source, were in one
  result, a grep outline of a test file of the runner's branch, where they are the ids of that test's synthetic
  set; it wrote none. Pilots, before the hashes: (i) one sandbox session given `docs/spec-format.md` alone and
  three textbook sentences fixed by us without sight of v4. The first session was refused by the provider's
  interface after one read, with no output, and was restarted once with the wording of its output field changed (a
  restart, not a second round). Result: 3 of 3 verdicts as expected at the pin, with the caveat that two of the
  three specifications were copied from blocks of the document. (ii) One session given both documents and one
  sentence fixed by us (fifth order in smooth regions, third at a critical point): 3 of 3 as expected, the two
  critical-point verdicts derived by the writer. FOUR pilot sentences in all. The gaps the pilots reported were
  fixed in the documents before the hashes: commits `09e485b`, `1bfce00` and `0040c64`, the last three of `git log
  --oneline -- docs/spec-format.md docs/reconstruction-spec-format.md`. One round; no second pilot.
- 2026-11-30, before any reader was started. **From claims to fields, and the runner's own words.** The rule file
  has its own line above; this adds only how the verdicts of an item's several claims give a field's verdict, which
  (g) left to the scorer. As `field_verdict` of `benchmark/run_later.py` does it: the field is REFUTED as printed
  if any claim of the item is REFUTED as printed; VERIFIED as printed only if EVERY claim of the item is VERIFIED
  as printed, so a claim with a reason code, a claim without a candidate kind (among them every claim of direction
  `necessary` or `equivalent`, which layer B gives no kind) and a claim whose specification never ran each block
  VERIFIED; SPEC_ERROR if neither holds and a specification of the item failed at the run; otherwise `UNDECIDED`.
  `NOT_PASSED` is the runner's word for a claim: the checker's verdict was decisive and not every slot's row let it
  pass; it "is not the checker's `NOT_REFUTED` and decides nothing". `UNDECIDED` is its word for a field: "neither
  refuted nor verified by all of the item's claims". Neither is a verdict word, neither is in the rule file, and
  neither is looked up. In the scores a field that is `UNDECIDED` is a gap; SPEC_ERROR and, in the sensitivity run
  only, LOOKUP_ERROR are counted in columns of their own.
- 2026-11-30, before any reader was started. **The key file.** Which keys a specification may carry for a claim
  kind is in `benchmark/later_readings/spec_keys.json` (sha256
  `80abacb3aec8a435edef66d68e126ad67142f33bb3d3763f933e852b8c43b88c`): 34 kinds, and every list key has a type,
  `nonempty_list` or `list`. It is generated from the tables of the two format documents (`benchmark/run_later.py
  --spec-keys --write`) and never edited by hand. The runner validates no specification and runs nothing until a
  follow-up line records the hash, which is this line: it reads every "`path` (sha256 `...`)" between the follow-up
  markers of this section, and a later line for the same path wins. Two rows of the documents list fewer keys than
  the pin reads, known before any reading and left as they are. A `shock_speed` block in a specification that is
  used only for a `conservative` claim is refused, although the study bears on that claim at the pin: this one can
  lose a field. `ssp_preserves` sets `positive_cfl` or `tvd_cfl` itself (at the pin, `physverify/schemes/ssp.py`
  writes the range into a copy of the specification), so a specification that carries one of them for that kind
  alone is refused by validation, and no verdict is reachable with the key that is not reachable without it. No
  verdict changed. The exposure of the session that wrote the validation is in the line on the scorer, below.
- 2026-11-30, before any reader was started. **The scorer.** As (g) requires: `benchmark/run_later.py` (sha256
  `bb26926fdf192fa39d86ccc9afa9dddfd081a785e09b3e286e4fdf6e6dbd90cb`), at commit `78a813e` of the main branch; its
  document is `benchmark/LATER_RUNNER.md`. In one sentence, what it refuses (the document lists 20 refusals and the
  stops of a run): a delivery out of order (pin, then readings, then bundles after both readings, then validation,
  then at most one repair, then one run), a delivered file that was edited or has no manifest of its own commit, a
  reader's manifest that does not list exactly the recorded files and brief from one commit of main, a file whose
  sha256 is not the one this section records, a reading the acceptance script does not accept or with the bytes of
  a voided file, a bundle that breaks a rule of the bundle, and an entry for which the rule file has no single row
  or an error row. It holds no rule of its own for passing a verdict: the classes of the slot values, the
  relations, `spec_cfl`, `exchange`, `decisive` and `carries_nothing` are read from the rule file.
  `tests/test_run_later.py::test_the_runner_and_its_page_name_no_item_no_source_and_no_spec_file_of_an_outside_set`
  holds that the runner and its document contain no item id, no source id and no specification file name of an
  outside set.
- 2026-11-30, before any reader was started. **What the sessions that wrote the scorer saw: an addition to the
  exposure list of (h).** The logs of the five sessions that wrote the runner, its validation and the sweep were
  checked by us with the scan of the line on the format documents.
  - No item id and no source id of v4 occurs in any call or any result of any of these five sessions, nor of the
    three sessions of the format documents: 84 ids, 10 source ids, none shared with an earlier set. Of v4, the
    first runner session listed the file names of its directory (and wrote the two pin files there, since moved).
    The second listed its file names other than the .jsonl files and printed the COUNT of the table rows of its
    `FROZEN.md` (10) and the header line, no row; a test of it reads the source ids of v4 by program and prints
    none.
  - v3 WAS SEEN by the session that wrote the first version of the runner. It read `run_v3.py` whole; greps of the
    README and of `FROZEN.md`; the first 600 characters of `TRANSLATION.md`; the names of the specification files
    of the first reading and the head of them; `validate_specs.py`; the first two lines of `stripped.jsonl` (300
    characters each); the line count of `known_false.jsonl`; and it PRINTED the first 40 of the 69 items of
    `items.jsonl` as id, both expected fields and property. It built the synthetic set of `tests/test_run_later.py`
    from 8 of those items: the constant `IDS` of that test on main holds 8 item ids of 4 sources, and its
    assertions and comments write out the expected fields of 5 of them. A script of that session loaded every .json
    file under `benchmark/` except those of v4, among them the readings and the verdicts of v3, and printed only
    counts of key names.
  - The second runner session: `run_v3.py` by grep; listings of the directories of sets 1 to 3; the first table
    rows of the `FROZEN.md` of v3 (6 source ids) and of the SOURCES files of sets 1 and 2; 400 characters of the
    items file of set 1; the ids and verdicts of the synthetic set in a test output.
  - The validation session printed the first 600 characters of one specification file of set 1 and the first 600 of
    ONE specification file of the first reading of v3, to learn the format; the ids of the synthetic set; nothing
    of v4. The sweep session and the session that typed the list keys named the two unread directories only as
    exclusions of a search; the first of them saw three ids of v3 in an outline of the test file.
  - `tests/test_run_later.py` names 8 items of v3, 5 of them with their expected fields (the synthetic set). It is
    given to no session, reader or writer: the reader's file list is held by `tests/test_later_readings.py`
    (`READER_FILES`, in `test_the_hashes_printed_in_section_11_are_those_of_the_committed_files`) and the writer's
    by `tests/test_writer_files.py` (`WRITER_FILES`, in
    `test_the_names_are_read_and_the_list_is_what_the_writer_gets`), and neither list has it.
  - OUR RULING. None of these sessions is a reader or a spec writer. Nothing is void for v4. For v3: the runner and
    its test were written by a session that knew the expected fields of 40 of its 69 items. The rule that passes a
    verdict to a printed claim is not in the runner but in the rule file, written by another session whose log
    names no outside set, from a principle stated before it and checked against a model. This section already
    declares the re-read of v3 not out-of-sample and never the primary endpoint; this is one more reason, and we
    state it as such. We do not rewrite the runner.
  - Limits of the scan. It finds paths and ids, not paraphrase; item text without its id escapes the id scan (the
    two lines of `stripped.jsonl` above are such text, found by their path). The two pilot sessions ran in the
    sandbox and are covered by its audit, not by this scan. The session logs are kept outside the repository, so
    the scan can be made again by whoever holds the logs and not from the tree alone; a tool for it is being added
    to the repository separately.
- 2026-11-30, before any reader was started. **The manifest.** The name asked for in (f): the manifest of a
  delivered file is `<the file's path>.clean.json`, beside the file and added in the same commit. Its fields, as
  `benchmark/LATER_RUNNER.md` gives the shape a sealed session commits from 2026-11-30 on and as the synthetic
  manifests of `tests/test_run_later.py` have it: `output_sha256`; `team` (a team; no name of a person, a session
  or an agent); `brief_sha256` (the sha256 of the brief file as written, equal to `sha256sum` of the brief in
  `benchmark/later_readings/`); `prompt_sha256` (the brief as wrapped by the tool; the text of the prompt is not
  committed); `session_log` (a bare file name); `model`; `effort`; `files`, a list of `{from, path, sha256}` with
  `path` = `/work/<path in the repository, directories kept>` and `from` = `main@<commit>:<path in the
  repository>`. The runner also reads `tool_calls` and `tool_calls_naming_outside_paths` when they are there and
  prints them; it requires neither. No manifest is committed yet, so no further field is stated here; the fields of
  the first manifest are recorded in a follow-up line when it is committed. A manifest holds no absolute path of
  the machine. What the runner compares: `output_sha256` with the delivered file (every manifest); of a reader's
  manifest, each `sha256` of `files` with the line of that file in the marked block of (c), the set of paths with
  the three reader files of the set, every `from` with one commit of main (written into the verdict file's header
  and printed on the page), and `brief_sha256` with the line of the set's brief in the marked block;
  `prompt_sha256` must be recorded and be the same for the two readers of a set, and is compared with nothing in
  this section; a manifest with the key `owner` is refused. A void reading is replaced in two commits, as the
  runner requires: one that moves the void file and its manifest to `benchmark/later_readings/void/`, and a later
  one that adds the fresh reader's file and manifest.
- 2026-11-30, before any reader was started. **The layout of the sandbox.** A file named by its path in the
  repository keeps its directories in the session's folder (`benchmark/reading_schema.py` is at
  `benchmark/reading_schema.py` under the folder); a file given by an absolute path is placed at the top of the
  folder under its base name. This was read by us from the tool's code on 2026-11-30; the tool is not in this
  repository. Every file a reader or a spec writer gets is named by its repository path, so nothing is flattened.
  The reader briefs allow for either layout ("If the files lie directly in the folder and not under the paths
  above, use their file names alone, here and in the command of step 5."), and no brief was changed.
- 2026-11-30, before any reader was started. **Commit subjects (i).** The rule at the end of (i) was not kept to
  the letter, and we say what the records show. `git log --format=%s` on the main branch from the commit of 9.9
  (`693daff`, not counted) to `78a813e` prints 120 subjects, 37 of them after the commit of this section
  (`e4b6741`). By our reading of each, 94 of the 120 name a result, a check or a rule (26 of the 37): fault rows
  with their verdict words, the checks of the checker by name, the rules of the runner, counts of the paper. The
  count rests on a judgement of where naming begins; that most subjects do is not in doubt. One case named: the
  paper pass merged at `e13bc86` (subjects `ff5a303` and `3edf951`) names a lemma and a result of the FIRST reading
  of v3 (one class reading, and the verdict word its verified class gives). What we verified by reading the 120
  subjects: none holds a string of the form of an item id or of a source id; the outside sets whose items, sources
  or results a subject names are sets 1, 2 and 3; v4 is named as a set only (three subjects: the scorer's first
  commit, the move of the pin files, the two fault rows), with no item, no source and no result. The topics of v4
  were not opened for this check, so that no subject touches a topic of an item of v4 is not verified beyond that.
  The rule of (i) is hereby read as: until v4 is scored, no commit subject on the main branch names an item, a
  source, a topic or a result OF v4 or of the re-read of v3. A reader or a spec writer in the sandbox sees no
  subject at all.
- 2026-11-30, before any reader was started. **The brief of the spec writer and the files a spec writer is given.**
  One brief for both sets and both writers of a set: it names the view, the reading and the layer-B file by the
  start of their names, and the writer takes `r1` or `r2` from the name of the reading. The brief:
  `benchmark/later_readings/spec_writer_brief.md` (sha256
  `77e9ef1d64307f009a0419b2d27bef0c749f774071c60b2d2ac5360af93b6df9`). The files, each under its path in the
  writer's folder, with the sha256 it has on the commit this line was written on (the two format documents as in
  the line above): `docs/claim-kinds.md` (sha256
  `495186bf7474e6df632f12f966a1ee2cbbfc73bcfcd29342e37a29b77fd5da76`); `docs/systems.md` (sha256
  `233ae4030b2f5d10c6429e990ad5304422fcd79f9634032613bdbcf756d08062`); and the 51 files under `schemes/`:
  `schemes/advection-lax-friedrichs.json` (sha256
  `9f4d786b63b20de249de2536d3fcc45a51c859829fede515fc18c010b524bdd5`); `schemes/advection-lax-wendroff.json`
  (sha256 `2f1f520a6a65b1c26d6632617f1b37c0ad3ef8dab5049812134add29105964e8`); `schemes/advection-upwind.json`
  (sha256 `4c989e34b8d44f80f97e958452c9108f74e3f2db461269e9a8f704930fce8519`);
  `schemes/broken-advection-downwind.json` (sha256
  `fc3e1825774aaa4d96881caa479d34f1cbf1aa02c62bf9cfdf4fbc3f4251ed58`);
  `schemes/broken-advection-fake-second-order.json` (sha256
  `89f93301a7a9ccf38d60e879832ea28d76835e23264b519ad89a0a9295b57323`); `schemes/broken-advection-ftcs.json` (sha256
  `48b0955a69b4604988cc11fc1f2a1349697dc547efcc9f0cedb38eae2b533e26`);
  `schemes/broken-advection-inconsistent-flux.json` (sha256
  `02a957c1d42c368d8849e1e451cb21c39a8580f099903118b581eb5e0ab9f60f`);
  `schemes/broken-advection-lax-friedrichs-wide-cfl.json` (sha256
  `d917d2173e467d553babdbda238f6a22dad98fbbffe4f1b4355aa28069aa755d`);
  `schemes/broken-advection-lax-wendroff-monotone.json` (sha256
  `255c9de0d8f7b0286f3d2f8ecf1ef6b94e0601e6980f2ee880991651a6928d52`);
  `schemes/broken-burgers-nonconservative.json` (sha256
  `e6a2b96a46417155fe90e3ac1acd679214cd33def303d25be144b96582b82aac`);
  `schemes/broken-burgers-roe-no-entropy-fix.json` (sha256
  `67532b33318c49ee91562d677179eea4d6c033a124dc6716fef814d762297958`);
  `schemes/broken-burgers-rusanov-wide-cfl.json` (sha256
  `6ee97d539441770089a09b95795122be754681ad91cc65adbead5a3467297284`); `schemes/broken-burgers-scaled-flux.json`
  (sha256 `c53194f8dda275669ea47fd2faad39a42d633930392349c826b29870273cc9e9`);
  `schemes/burgers-engquist-osher.json` (sha256
  `06026543bede816e5578cf5fba0eb019d7a798f5a46dc83aa5ef0b2714252edc`); `schemes/burgers-lax-friedrichs.json`
  (sha256 `aa11c7e3d9bf5a6b9463f7895c0f281c544c61f9ba1edd2b8c3689f5d5db7d72`);
  `schemes/burgers-roe-harten-fix.json` (sha256
  `562eec9a2539c123c223259e1883b6c7747fda463003bfcc46a698dc3130b99d`); `schemes/burgers-rusanov.json` (sha256
  `fb7c63fd77bfa24f66602b7bfeb197d55851e961ff231373d5cc144baf964e15`); `schemes/identity/amplification-upwind.json`
  (sha256 `ba74aa1c0febfca6d93015024acdc6101d242491285d390720c55ad8aa4690a6`);
  `schemes/identity/broken-amplification-upwind.json` (sha256
  `30d2ccf98afb7e5930adf9470a4fd43fbe87e24bcb6b62b3131661a7ba1eeb7c`);
  `schemes/identity/broken-entropy-balance-burgers-printed.json` (sha256
  `64d36def8056116c09504e4baee5def45f27344dd2f29db93220c61f62853562`);
  `schemes/identity/broken-entropy-balance-zero-flux-printed.json` (sha256
  `4c11bbf5380e1e810bac0e8dc68b496d6e88fd7cb6a114321a97800f9d77f1bd`);
  `schemes/identity/broken-entropy-pair-burgers.json` (sha256
  `e57eb14df6e95b1a0917dcb721c0c71a54b9eb227c588c5a8c14900a5935e4bb`);
  `schemes/identity/broken-viscosity-lax-friedrichs.json` (sha256
  `1ecbca01626789ef16a58c01713f0f488a4ffc6984bf7b5bd1ef5ef20b7c66fd`);
  `schemes/identity/entropy-balance-burgers-corrected.json` (sha256
  `54ff9e0cd08607f70200c3a08b265d1aa61c9a5637a0966039e3d13d089f1bb2`);
  `schemes/identity/entropy-balance-zero-flux-corrected.json` (sha256
  `75ad63106ba7ca96958c346b0447cdd2d6632b62e47e3b7dd8d3f8f54767de28`);
  `schemes/identity/entropy-conservative-burgers.json` (sha256
  `c6efccd2c5f193c92e6266852eb3e3096b813618e47be98ed1124c096daa203d`);
  `schemes/identity/entropy-pair-burgers-exp.json` (sha256
  `b4e9e90baade87a8fc630918fce23e3a53305db1dbd4c72ce19dbfd9b6e5e07d`);
  `schemes/identity/entropy-pair-burgers-log.json` (sha256
  `fb7cb3166ec2c7dda1c33e39c61a6b4eaa3705c714dfb6ec92a6c9d8eb9cf6a1`); `schemes/identity/entropy-pair-burgers.json`
  (sha256 `ac37e322d8489186bb00b42e21b4e370d1d31a33041ef2271769de344f7a7a81`);
  `schemes/identity/viscosity-lax-friedrichs.json` (sha256
  `8e85c4d5c10e79efbdda09dc87f54354b78b216b85fa3f7a447986e97fe46869`); `schemes/limiters/advection-minmod.json`
  (sha256 `ca5fe92a042546deada179200c22d1421f0ca873902be37932eb2606b694cd96`);
  `schemes/limiters/advection-superbee.json` (sha256
  `bfe3a81a5fdd7d556646109ab48a40b5783c95a71c76b7a3ec28e8608271dda5`);
  `schemes/limiters/broken-advection-lw-flux-form-tvd.json` (sha256
  `ebef539cc8f9f872dc28404b96e4cea35a6c332ae6a7eea30cb16c290c8ae2e2`);
  `schemes/limiters/broken-advection-minmod-monotone.json` (sha256
  `b360efe3532c03174a9f88fc9237f01bfb1c9997054be9f0e5791472ab7fe89e`);
  `schemes/limiters/broken-advection-minmod-second-order.json` (sha256
  `731ca5953ccb5876266e55b6455609f159c674ead410b034c5ae44f031f8aeff`);
  `schemes/limiters/broken-advection-superbee-monotone.json` (sha256
  `0459ff90efbaeb70e065c69cc30f5138eba04fdd3111c05f4f570fdbdac7bfc6`);
  `schemes/limiters/broken-advection-superbee-wide-cfl.json` (sha256
  `6d07766bc3f9adc509916054195ec26acada0091a809e7ac1cde95de7d000768`);
  `schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json` (sha256
  `5a3854b6ff16e96c22d3d520b0aeb022c46152fd2537d699fd3b69449c933640`);
  `schemes/limiters/burgers-muscl-minmod-rusanov.json` (sha256
  `d448d672040ef4851024a8c3df863224c674fa83e49687f98bd6a9cf11923c2b`);
  `schemes/ssp/advection-muscl-minmod-negative-weights.json` (sha256
  `ef5fd1c81a65817194ca54b3a945c8606d822675fdafddc8a5557ce96b28f653`);
  `schemes/ssp/advection-muscl-minmod-rk4.json` (sha256
  `27f1556f7dd29f124b0836414806bf9b419ef47166565dcf362b1bf1400da9b9`);
  `schemes/ssp/advection-muscl-minmod-ssprk33-max-principle.json` (sha256
  `310f07c573a35f55aecf3de84c0c206fc19d8f1885afbc54ff60e50cfd98180e`);
  `schemes/ssp/advection-muscl-minmod-ssprk33.json` (sha256
  `a622708ba25d3a84703c26fc17535320f464409f214dc4f6d6e15cd04876c32e`);
  `schemes/ssp/advection-muscl-minmod-ssprk54.json` (sha256
  `c4e05a3221a2247513bf2eea9bb5269b38cb9b9facd24e95fd656222c13021d1`); `schemes/ssp/advection-upwind-rk4.json`
  (sha256 `62ae1fe30bd74698865f1205441d8065d44b6f3712edc30d4c0e48f42900a6b5`);
  `schemes/ssp/advection-upwind-ssprk33.json` (sha256
  `0b064d548bfb93c8d4e7b5d9b9aeae0276c646c6bc10e803b2cc9e93cca282bf`);
  `schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json` (sha256
  `83d6c7dafee821e589ffd3e2f282f0a8f0d0e4614f1d3274a237e517f2cd6cdf`);
  `schemes/systems/broken-shallow-water-elliptic.json` (sha256
  `870363e930e3172037657af3f162c8c7cc5be0c88678416acb05bbc4258f13a8`);
  `schemes/systems/broken-shallow-water-nonconservative.json` (sha256
  `c4690ddd540b2a2a20af01e862f19c7e30567f0962df8f69d263241d511d1be8`);
  `schemes/systems/shallow-water-lax-friedrichs.json` (sha256
  `b8a3c5acc053c4d820a9f31c06113fbf6661ccaf77401d55a7ee6664c185e50b`); `schemes/systems/shallow-water-rusanov.json`
  (sha256 `d869473fabe3c380dc7f825c39b2094978ef6b552b27e9e868376603349b228f`). Also given, and recorded elsewhere:
  the view of the set (its sha256 is in the marked block of (c)), the reader's accepted reading (its manifest) and
  the layer-B file made from it (it does not exist before the reading). `tests/test_spec_writer_brief.py` fails
  when the brief or one of these files does not have its hash here, when the list is not the list of
  `tests/test_writer_files.py`, and when the list holds a path under an outside set or code of the checker. A
  change to one of them before the spec writers of v4 have delivered needs a new dated line. The hashes are not
  added to the marked block of (c): the runner reads from that block only the files of the pin file (the reader's
  files, the briefs of the readers, the frozen files, the acceptance script and the items), and none of those
  changed.
- 2026-11-30, before any reader was started. **A limit of the pin: a number with a very large exponent.** Found on
  2026-11-30, before any spec writer exists. The parser of the pin (`physverify/expr.py` at `dbcf669`) reads a
  number token exactly: a token with an exponent is handed whole to an exact rational. A numeric literal with a
  very large exponent (the case met: a digit string, the letter e and an exponent of 13 digits) makes it compute an
  exact power of ten that never finishes: no answer, no verdict. What follows is read from `benchmark/run_later.py`
  on main and was not run; the input that hangs was not run by the session that wrote this line. Validation calls
  the pin's parse with NO time limit: `parse_error` (called by `validate`, from `pin_validate`) calls the pin's
  `expr.parse` directly, and the subprocess of `at_the_pin` is started without one. At the run, each
  specification's checks go through the time-limit mechanism of the scorer of the first reading of v3
  (`_with_timeout`, in `pin_run`), of which the runner's document says "No timeout is set (as for set 3; the
  mechanism is kept)"; whether that mechanism interrupts this computation is UNTESTED. Our ruling: if the
  validation of a writer's bundle does not return, the operator stops it. The specification that does not parse is
  treated exactly as a specification that fails the parse: it goes to the one repair round like any parse failure,
  and if it still does not parse after that round it is never run. We never edit a writer's specification. The
  field is lost and counted, with the reason. No verdict can come of such a literal. Not settled by this line, and
  to be settled by a dated line before the first bundle is validated: how the validation file of such a bundle is
  written by a runner that is not changed (validation is one command over the whole bundle, and it does not
  return), and under which word the lost field is counted (the runner's document gives a specification that is
  invalid after the repair round the reason `spec-invalid`, and gives SPEC_ERROR to one that passes validation and
  fails at the run). The runner is not changed (its sha256 above stands); the fault is on the list for the
  checker's next change. The brief of the spec writer gets one sentence for it, in the line below.
- 2026-11-30, before any reader was started. **The brief of the spec writer, second version.** For the limit of the
  line above the brief got one rule, "Write numbers as fractions or short decimals; no exponent notation", and its
  worked case of the params slot now writes its eps as a fraction. Nothing else in it changed. The brief is now
  `benchmark/later_readings/spec_writer_brief.md` (sha256
  `191215fc718ac61eeb7865673ae2a3e1351cc5dba7aa0adceddbd3434261074d`); the sha256 recorded for it two lines above
  is void. No spec writer was started with either version. The other files a spec writer is given did not change.
- 2026-12-01, after the readings of the re-read of v3 were delivered and before any spec writer was started.
  **Rulings before the spec writers.** Nothing here changes a reading, the policy, the rule file, the runner or the
  scorer.
  - (0) **The first two re-readings of v3 are VOID.** The re-readers of sessions w0376 (`r1`) and w0377 (`r2`) were
    given `benchmark/later_readings/reader_brief_v3.md` as a file besides the three `reader_files` of
    `REREAD_PIN.md`: VOID by (e) ("a session that was given a file that is not in the list of (c)"); the error was
    ours, when the sessions were started. The runner's `--check` refused both, for this and for unequal
    `prompt_sha256`. The cause of the latter, reproduced by program from the two manifests and the template of the
    tool that starts a session: the prompt is the template filled with the list of files, the session's title, the
    brief and the name of the output, and the only difference was the title ('reader v3 r1' / 'reader v3 r2'). Both
    files and their manifests were moved to `benchmark/later_readings/void/` in commit `de1f390`; each place now has
    one void (the limit is three). Fresh readers: commits `6de431d` (`r1`, session w0384) and `d8dcef2` (`r2`, session
    w0385), started with exactly the `reader_files` as files, the brief only as the prompt's task, and the same
    title for both, so that the two prompts are byte-identical. The readers of v4 are started the same way. No pin,
    policy or runner change. The fresh readers: audits of 18 and 17 tool calls, none naming a path outside `/work`;
    each manifest lists exactly the three `reader_files`; `brief_sha256`
    b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a; both `prompt_sha256`
    77b7a38ca60446e3d565368e113cb0c829d36968a65004f3248961e0bfec1f61 (equal); `accept.py` ACCEPTED both (69 items,
    0 errors, the frozen policy hash, 0 length mismatches; gaps 31 and 17); the runner's `--check` on
    `REREAD_PIN.md` at `d8dcef2`: "the order and manifest checks pass", exit 0. Both on claude-opus-5-5, effort
    medium.
  - (1) **The voided pair, as delivered** (kept as the record of what they were). `accept.py` accepted both (69
    items each, 0 validator errors, the frozen policy hash, 0 length mismatches; gaps 32 and 18): `accept.py`
    checks the schema and the policy hash, not the list of files. Commits `dda51a7` (`r1`) and `a5b79f2` (`r2`);
    manifests `readings_v3_r1.json.clean.json` and `readings_v3_r2.json.clean.json` (now under `void/` as
    `readings_v3_r{1,2}.void1.json.clean.json`); `brief_sha256`
    b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a. The audit of `r2` flagged one tool call as
    naming a path outside `/work`; on inspection the flagged tokens were slashes inside text written to a file
    ("(1.5a)/(2.1)", "N1 / N2"), not paths. Recorded; this alone did not void it.
  - (2) **The model, under (b).** Both readers of the re-read of v3 ran on claude-opus-5-5, effort medium. The first
    reading of v3 (the A1 reader session of 2026-11-28, before any model was pinned for our sessions) ran on
    claude-opus-5-5 as well; that is taken from the session's log, not from a manifest (none existed then), and its
    effort was not recorded. So the reader of the first reading and the re-readers share a model family and a model.
    That is a limitation (correlated readers, limit 6a), not a strength. Many checker and paper sessions between
    2026-11-28 19:33 and 2026-12-01 00:38 ran on claude-fable-5-2. The readers of v4 run on the same model, with
    the same effort, as the re-readers of v3.
  - (3) **No time limit in the runner; a detect-only tool before a bundle is committed.** No time limit is set at
    the run or at validation (`TIMEOUT` is None). Instead the detect-only tool `tools/spec_answer.py` (sha256
    `f59fd463454958cbfa320a1c283df26c61fd73051ec6aded963a35bafd789106`), on main at `66e7818`, is run on every
    spec of a bundle BEFORE the bundle is committed at the pin's path: one subprocess per spec, 60 s counted after
    the pin's import, the import bounded by 300 s, killed with its process group; exit 0 every spec answered, 3 a
    spec has no answer, 2 an error (among them a spec on which `validate` raises). It is run twice per bundle,
    with no other worker session active. A spec has "no answer" when it has no answer within 60 s on both runs
    (within one run the tool already tries such a spec once more, alone).
  - (4) **A bundle with a spec that has no answer** (the frozen fallback of `benchmark/LATER_RUNNER.md`: "a fresh
    spec-writer session replaces it"). The bundle is kept at a side path as a record and is not committed at the
    pin's path; a FRESH spec writer replaces it. At most TWO replacements per set and reader, counted and reported;
    after that the bundle is "not delivered" and its fields are lost. No spec is substituted by a stub, and no
    bundle is edited (its manifest's hash forbids it).
  - (5) **Repair sessions.** A repair bundle that cannot be delivered (a spec with no answer by (3), or a void) is
    replaced by ONE fresh repair session; if that also fails, the first draft stands: with no repair bundle the
    runner scores the first draft, its invalid specs are never run and their entries are `spec-invalid` (read
    from the runner, and tested at the pin, point (9)). A repair session is given exactly two files, the first
    bundle and the committed validation file of it, each under its path, and its brief as its prompt; it delivers
    one repair bundle in the shape of `benchmark/LATER_RUNNER.md`, holding only specs whose first draft has an error
    in the validation file, with no entries. The brief tells it nothing about the items beyond what the two files
    hold. The VOID and RESTART rules of the line on the spec writer apply to it. The brief:
    `benchmark/later_readings/repair_brief.md` (sha256
    `7a4d8f2748add538346ab2d2f8d609690a20a660bb910439a084a72d02385d2e`), frozen from this line on.
  - (6) **What we claim of the time limit.** Only this: a spec on which the pin's parser gives no answer never
    reaches the runner. A check that never ends inside the runner would hang the run; none is known. If one
    happens, the run is stopped and a dated ruling is added here before anything resumes.
  - (7) **The data slot, not the scheme slot.** A specification that fixes the flux, or the sign of the speed,
    where the sentence leaves it open narrows the DATA slot: by policy rule 2.1 the flux and the speed are data of
    the problem ("nothing in it is left free except the data of the problem (the flux f, the speed a, ...)"), not
    something of the scheme. This CORRECTS the line on the spec writer above, which recorded such a case on the
    scheme slot (`incomparable` where the reader's scheme is `single`, `narrowed` where it has a set), and in the
    same respect the sentence of `benchmark/LATER_RUNNER.md` that puts a condition "on the flux, the problem" on the
    scheme slot; neither file is edited. A condition on a coefficient of the scheme stays on the scheme slot. Where
    the reader's data class admits no `narrowed` (`fixed`, `not_applicable`), the writer records `incomparable` and
    nothing passes, by the general rule of the brief. The brief of the spec writer, third version, says this in two
    places (the slot list and the rule on the sign of the speed) and nothing else in it changed:
    `benchmark/later_readings/spec_writer_brief.md` (sha256
    `f6baf9e1dda334179fbeaacee1566f6044c08481171ed7a42fb736d6ae5faa5a`). The sha256 of the second version
    (`191215fc718ac61eeb7865673ae2a3e1351cc5dba7aa0adceddbd3434261074d`) is void. No spec writer was started with
    any version.
  - (8) **Exposure records**, additions to (h) and to the line on what the sessions that wrote the scorer saw.
    - (a) As the team recorded it, verbatim: "w0364 (2026-11-30, a worker session, not a reader; Fable 5.2), the
      program-only scan of the spec files of the first reading of set 3: one search for the string outside_v3 over
      benchmark/**/*.{py,md} printed lines of files inside benchmark/outside_v3 (TRANSLATION.md 3 lines, one naming
      the spec file three-point-monotone-flux-class.json; V3_PIN.md 8 lines of hashes and freeze statements;
      V3_RESULTS.md 1 line; run_v3.py 7 lines; strip_v3.py and validate_specs.py one docstring line each) and one
      line of benchmark/outside_v4/SOURCES.md naming the source files of sets 2 and 3. No item text, no id of an
      item or source of any set, no key value, no spec content, nothing of set 4 beyond that one line. A breach of
      its brief, reported by the session itself and confirmed by our own scans of its log. The scan's integer (1
      file, 1 value, 0 emptying) does not cover the specs behind the scored verdicts, which are embedded in the
      readings files; see the w0373 line." The record it cites is on main at `0065b92`.
    - (b) The scan of the readings (w0373, part 1), verbatim with one correction made by our scan of its session:
      "The specs the scorers of the three outside sets actually ran for the blind readings (a spec file with the
      override merged in, and the claim entries built from params) were rebuilt by the scorers' own functions and
      scanned by program with the same keys as the empty-set scan, integers only: sets 1, 2, 3: 11, 18 and 3 specs;
      6, 11 and 1 of them behind a reading that reads VERIFIED; 0 emptying. No readings or items file of set 3 or 4
      was displayed; the set-3 scorer's code was (see the w0373 record below)." This covers every spec behind a
      VERIFIED blind reading, the nine blind VERIFIED verdicts of the paper among them. Commit `03e4350`.
    - (b2) Records under (h), verbatim, from `tools/session_scan.py` run on both session logs; they supersede our
      earlier wording on w0378 and our statement that w0373 had no access to `outside_v3`, which the scan showed
      wrong: "w0373 (2026-11-30/12-01, a worker, not a reader; Fable 5.2): saw item ids of set 3 in the code of its
      scorer benchmark/outside_v3/run_v3.py (read to rebuild the scored specs by the scorer's own functions, as its
      brief required) and in one grep of FAULTS.md and the paper-number test; no item text, no readings content
      displayed; nothing of set 4 (session_scan: no id of set 4 in any call or result)." "w0378 (12-01, a worker;
      Opus 5.5): one source id of set 3 in a grep of run_v3.py (caused by a wrong path in its brief) and item ids of
      set 3 in tests/test_run_later.py, which it read for helpers; no item text; nothing of set 4." Our first
      statement (no access to `outside_v3`) was wrong, and the scan corrected it before it was printed here. OUR
      RULING: recorded, not void: no reader or spec writer saw any of this, and the readers and writers in the
      sandbox receive only their listed files. The limit of the session scan: it cannot see a paraphrase, quoted
      text without its id, or what a program read without printing it.
    - (c) No amendment of the brief of the spec writer from the no-answer sweep (`docs/no_answer_sweep.json`: 45 of
      67 inputs give no verdict on some carrier, six root causes, no wrong verdict). Why: telling writers to avoid
      the checker's weak inputs would shape what they write by the checker's limits; the detect-only tool of (3) and
      the fresh writer of (4) handle a spec with no answer instead. Recorded as a fact and not as a rule: the
      headroom of the repository's own committed examples, re-measured by w0383, is a decimal exponent of at most
      18 in absolute value, an integer power of 4 and a min/max nesting depth of 3.
  - (9) **Tested at the pin (w0378).** (a) With no repair bundle, the runner's checks accept at `--check` and at
    the run, invalid specs are never run, and their entries are `spec-invalid`. (b) The empty object `{}` passes
    validation for every scheme kind.
  - (10) **A correction of a frozen document; no code change.** `benchmark/LATER_RUNNER.md` says that a spec no
    entry names "is not validated and never run". The code validates it: `kinds_of` gives every spec of the bundle,
    `pin_validate` and `pin_run` call `validate` on each (the key checks find no kind and skip it; the parse runs).
    So such a spec can also hang validation; the tool of (3) covers it. The code is what runs and the sentence of
    the document is wrong. The document is not edited.
- 2026-12-01, after layer B was applied to the two readings of the re-read of v3 and before any spec writer was
  started. **Set 3: layer B gives no claim a kind; the spec writers of set 3 are not run.** The layer-B copies,
  made as this section says (a copy of each readings file, then `reading_layer_b.py <copy> --write`; layer A not
  touched): `benchmark/later_readings/layer_b_v3_r1.json` (sha256
  `09b8a24ef550fa21814746dd4ba3c7380d211cc21c8a7bcc35f57697621f164c`) and
  `benchmark/later_readings/layer_b_v3_r2.json` (sha256
  `0b61d395459aabc1922c1aa6ee8176ee770e1f6c702c292874d2d6197f820b95`). Layer B gives a kind to 0 of 151 claims
  (78 of `r1` and 73 of `r2`, all of scope `class`). The misses, `r1` / `r2`: existential scheme 8 / 7; no row
  47+22+1 / 37+28+1, that is, the family is in no row 47 / 37, the family matches a row but the property does not
  22 / 28, and the property matches but another condition of the row fails 1 / 1; direction 0 / 0. Recounted by
  program from the two files and `lookup` of `benchmark/reading_layer_b.py` (counts only); `lookup` gives every
  stored entry again, and layer A of each copy equals its readings file. OUR RULING: the spec writers of set 3 are
  not run, because their input is empty, and no spec bundle exists for set 3 (none of the paths of the pin's
  `specs`, `specs_repaired`, `validation` or `verdicts`). No row of the layer-B table is changed for these
  readings. Any new class rows are written later, from the documents and the checker only, and frozen before the
  readings of v4 are read; v4 judges them. What this is: the limit of the layer-B vocabulary on outside sentences
  that the policy foresaw (the policy's section 7, judgement call 12: "a measured limit of the vocabulary, not a
  reading error"). What it is not: a judgement on whether class claims can be checked; the checker ships three
  class kinds (`ssp_class_preserves`, `tvd_monotone_class`, `tvd_limiter_class`), and no sentence of these readings
  was mapped to one by the frozen table. **The runner.** Before this line `--check` on `REREAD_PIN.md` passed
  without a word on kinds, and validation, the run and `--render` refused with "no specs bundle ... for the primary
  reader", as if a bundle were missing. The point (a) says the re-read of v3 is scored and its record committed
  before any reader of v4, and the pin of v4 names that record (`after_record`, the results page `RESULTS_v3.md`),
  which only `--render` writes: unchanged, the runner could never write it and no reading of v4 could be accepted.
  The change, one function and its page, placed after `main` so that no line that `tools/spec_answer.py` and its
  tests cite moves: when no claim of either reading has a candidate kind (`no_kind`), `--check` passes and prints
  "NO KIND FOR ANY CLAIM; NOTHING SCORED: ..."; `--validate-specs`, `--run` and `--rerun` refuse with that sentence;
  `--render` writes the results page with that sentence, the layer-B misses of each reader and the agreement of the
  two readers, and no endpoint and no score. For every set with a candidate kind nothing changes. Tested in
  `tests/test_run_later.py::test_a_set_in_which_no_claim_has_a_kind_is_recorded_as_such_and_never_scored`. The
  runner is now `benchmark/run_later.py` (sha256
  `b44949ef51b7e19535b264a634c77b4dc8dfe53d47a8e9f596fcceeb7c25cc40`); the sha256 recorded for it above is void.
  `benchmark/LATER_RUNNER.md` is not edited and says nothing of such a set; this line is its rule. The page is not
  committed by this line; committing it is the record of point (a). The sentence of `docs/FAULTS.md` (the row of
  the empty-set sweep) that "the specs of the re-read will pass the runner's validation" no longer applies: there
  are none. That file is not edited here (it is an input of the paper's numbers); this line wins.
- 2026-12-01 (amendment). docs/spec-format.md changes from sha256
  61a85fab4639d7100cb2ce94096d1b6299b6cf53fa451847d822b93792d1e330 to
  9a18bde49831ba738c485bcdc9e64aaa6e3043a3adbc2c68b752531a0a686074. Three behaviours it documented changed in the
  checker: inputs that are ill-posed (a reversed interval, a negative bound, a parameter that is not a number, a
  formula undefined at some state the claim quantifies over) are now answered MALFORMED with a witness, where the
  document said VERIFIED, UNKNOWN or an error. No reading or spec of a later set was written against the old text:
  the set-3 spec writers were not run (line of 2026-12-01 above) and no v4 reader has started. Specs of earlier sets
  were written and scored against 61a85fab4639d7100cb2ce94096d1b6299b6cf53fa451847d822b93792d1e330 and keep those
  scores; the new text is frozen with the v4 pin. The file in force for the runner: `docs/spec-format.md` (sha256
  `9a18bde49831ba738c485bcdc9e64aaa6e3043a3adbc2c68b752531a0a686074`).
- 2026-12-01, before any reader of v4 was started (as far as the record of this repository shows; a reader of v4
  started before this line lands is reported with the files it was given, as (i) says). **An edit of
  `physverify/claimkinds.py`: seven class kinds are added, and nothing else changes.** Declared here before the
  commits that make it, as (i) requires. The added kinds: `local_max_principle_monotone_class`,
  `tvd_monotone_class_exists`, `local_max_principle_monotone_class_exists`, `tvd_limiter_class_exists`,
  `ssp_class_preserves_exists`, `godunov_order_barrier`, `conservation_class` (decided by checks in
  `physverify/schemes/harten_class.py`, `class_exists.py`, `class_theorems.py`; their Lean meaning theorems are in
  `lean/PhysVerify/Harten.lean` and the new `lean/PhysVerify/ClassKinds.lean`, not compiled on the machine that
  wrote them). The existential kinds state their quantifier in the registry: "some member of the class has the
  property", decided by one member, never refuted; "some member fails the property" is the universal kind negated,
  not a new kind. `godunov_order_barrier` states its direction: the positive form is "at most first order", and
  "monotone linear schemes are second order" is the same kind negated. **What does not change:** every line of the
  file outside the added entries and their comments is byte-identical, so no gloss, quantifier, layer, parameter or
  meaning theorem of an existing kind moves, and the generated table gains seven rows and changes no other line.
  **Who sees it:** no layer-A reader (section 1 and the policy: a layer-A reader does not open the registry or its
  table). **Rows:** no row of `ROWS` is added or changed by this line; rows for the new kinds are written later from
  the documents and the checker only, and frozen before the readings of v4 are read (the line above). A brief of
  the claim shapes each new kind expects is `python -m physverify.claimkinds_readme --shapes` (outside the hashed
  file). **The hashes:** sha256 of `physverify/claimkinds.py` before the edit
  `4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090`, after it `physverify/claimkinds.py` (sha256
  `1fa4b8ce89d5923326f7d277f426f80cde979fa4140917ce647e3bb68bcc1c9e`); this line supersedes the hash the list of
  (c) gives for the file, which is not edited (the runner reads such a line, a later one winning). **What this line
  does not move:** `CLAIMKINDS_SHA256` in `benchmark/reading_layer_b.py` stays the hash above it, the registry
  `ROWS` was last checked against, and so does every pin: the runner checks that the registry at a pin's
  `checker_commit` is the one of `CLAIMKINDS_SHA256` (`at_pin`), so moving the hash alone would break every pinned
  run. The hash moves together with the rows for the new kinds and the pin of v4, in the step that writes those
  rows; until then `tests/test_reading_layer_b.py::test_recorded_hash_is_the_registry_at_head` fails, as it is
  meant to when the registry changes. **Set 3** keeps its layer-B copies as they were made (registry at the hash
  above); they are not re-run. **The diff**, complete (the `index` line left out):

      diff --git a/physverify/claimkinds.py b/physverify/claimkinds.py
      --- a/physverify/claimkinds.py
      +++ b/physverify/claimkinds.py
      @@ -197,6 +197,14 @@ KINDS: dict[str, dict] = {
                             "every periodic state: TV(u^{n+1}) <= TV(u^n)",
               "layers": ["schemes"], "meaning": "tvd_monotone_class_meaning",
               "params": {"conditions": {"schemes": "claims.tvd_monotone_class.conditions"}}},
      +    "local_max_principle_monotone_class": {
      +        "gloss": "every three-point conservative scheme whose flux F has difference quotients (dF/da, dF/db) in "
      +                 "[a_lo, a_hi] x [b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, "
      +                 "keeps the local maximum principle",
      +        "quantifier": "for every (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions, every F with those bounds, "
      +                      "every periodic state and every i: min(u_i-1, u_i, u_i+1) <= u_i^{n+1} <= max(u_i-1, u_i, u_i+1)",
      +        "layers": ["schemes"], "meaning": "local_max_principle_monotone_class_meaning",
      +        "params": {"conditions": {"schemes": "claims.local_max_principle_monotone_class.conditions"}}},
           "tvd_limiter_class": {
               "gloss": "every flux-limited (Sweby) scheme for linear advection whose limiter phi(r) meets the stated "
                        "piecewise bounds is TVD for 0 <= nu <= nu_max",
      @@ -206,6 +214,70 @@ KINDS: dict[str, dict] = {
               "params": {"pieces": {"schemes": "claims.tvd_limiter_class.pieces"},
                          "nu_max": {"schemes": "claims.tvd_limiter_class.nu_max"},
                          "zero_left": {"schemes":"claims.tvd_limiter_class.zero_for_nonpositive_r?"}}},
      +    # existential forms of the class kinds (physverify/schemes/class_exists.py). The positive form is "some member
      +    # of the class has the property". "Some member of the class fails the property" is NOT one of these kinds: it
      +    # is the universal class kind above, NEGATED.
      +    "tvd_monotone_class_exists": {
      +        "gloss": "some three-point conservative scheme whose flux has difference quotients in [a_lo, a_hi] x "
      +                 "[b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, is TVD",
      +        "quantifier": "there exist (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions and an F with those bounds "
      +                      "such that for every periodic state: TV(u^{n+1}) <= TV(u^n). VERIFIED by one member the "
      +                      "check finds, never refuted; 'some member is not TVD' is tvd_monotone_class negated",
      +        "layers": ["schemes"], "meaning": None,
      +        "params": {"conditions": {"schemes": "claims.tvd_monotone_class_exists.conditions"}}},
      +    "local_max_principle_monotone_class_exists": {
      +        "gloss": "some three-point conservative scheme whose flux has difference quotients in [a_lo, a_hi] x "
      +                 "[b_lo, b_hi], with the stated polynomial conditions on those bounds and lam = dt/dx, keeps the local "
      +                 "maximum principle",
      +        "quantifier": "there exist (lam, a_lo, a_hi, b_lo, b_hi) satisfying the conditions and an F with those bounds "
      +                      "such that for every periodic state and every i: min(u_i-1, u_i, u_i+1) <= u_i^{n+1} <= "
      +                      "max(u_i-1, u_i, u_i+1). VERIFIED by one member the check finds, never "
      +                      "refuted; 'some member breaks it' is local_max_principle_monotone_class negated",
      +        "layers": ["schemes"], "meaning": None,
      +        "params": {"conditions": {"schemes": "claims.local_max_principle_monotone_class_exists.conditions"}}},
      +    "tvd_limiter_class_exists": {
      +        "gloss": "some flux-limited (Sweby) scheme for linear advection whose limiter phi(r) meets the stated "
      +                 "piecewise bounds is TVD for 0 <= nu <= nu_max",
      +        "quantifier": "there exists phi with lo(r) <= phi(r) <= hi(r) on each stated piece (and phi = 0 on r <= 0 if "
      +                      "stated) such that for every nu in [0, nu_max] and every periodic state: TV(u^{n+1}) <= "
      +                      "TV(u^n). VERIFIED by one limiter the check finds, never refuted; 'some limiter "
      +                      "of the class is not TVD' is tvd_limiter_class negated",
      +        "layers": ["schemes"], "meaning": None,
      +        "params": {"pieces": {"schemes": "claims.tvd_limiter_class_exists.pieces"},
      +                   "nu_max": {"schemes": "claims.tvd_limiter_class_exists.nu_max"},
      +                   "zero_left": {"schemes": "claims.tvd_limiter_class_exists.zero_for_nonpositive_r?"}}},
      +    "ssp_class_preserves_exists": {
      +        "gloss": "some explicit s-stage Runge-Kutta method in Shu-Osher form whose coefficients satisfy the stated "
      +                 "linear conditions keeps every convex property forward Euler keeps, under dt <= c dt_FE",
      +        "quantifier": "there exist alpha, beta satisfying the conditions such that for every convex set S, every F with "
      +                      "forward Euler keeping S on [0, dt_FE], every u^n in S and every dt in [0, c dt_FE]: every stage "
      +                      "is in S. VERIFIED by one method the check finds, never refuted; 'some method "
      +                      "of the class does not keep it' is ssp_class_preserves negated",
      +        "layers": ["schemes"], "meaning": None,
      +        "params": {"stages": {"schemes": "claims.ssp_class_preserves_exists.stages"},
      +                   "c": {"schemes": "claims.ssp_class_preserves_exists.c"},
      +                   "conditions": {"schemes": "claims.ssp_class_preserves_exists.conditions?"},
      +                   "families": {"schemes": "claims.ssp_class_preserves_exists.families?"}}},
      +    # Godunov's order barrier (physverify/schemes/class_theorems.py). THE VERDICT DIRECTION: the positive form is
      +    # "at most first order". "Monotone linear schemes are (can be) second order" is this kind NEGATED, REFUTED with
      +    # the reason; it is not another kind.
      +    "godunov_order_barrier": {
      +        "gloss": "every linear scheme v_i = sum_j c_j u_{i+j} that is monotone (c_j >= 0) and consistent with "
      +                 "u_t + a u_x = 0 (sum_j c_j = 1, sum_j j c_j = -nu) is at most first order, for every nu that is not "
      +                 "an integer (at an integer nu the exact shift is a member: excluded)",
      +        "quantifier": "for every non-integer nu in the stated range (every nu if none) and all c_j on the stated "
      +                      "stencil (any finite stencil if none) with c_j >= 0, sum_j c_j = 1, sum_j j c_j = -nu: "
      +                      "sum_j j^2 c_j != nu^2. 'Such schemes are second order' is this kind negated",
      +        "layers": ["schemes"], "meaning": "godunov_order_barrier_meaning",
      +        "params": {"stencil": {"schemes": "claims.godunov_order_barrier.stencil?"},
      +                   "nu_range": {"schemes": "claims.godunov_order_barrier.nu_range?"}}},
      +    "conservation_class": {
      +        "gloss": "every scheme in conservation form v_i = u_i - lam (F_{i+1/2} - F_{i-1/2}), one flux value per "
      +                 "interface computed by any formula from the stated stencil, conserves sum_i u_i on periodic grids",
      +        "quantifier": "for every flux F_{i+1/2} = Phi(u_{i+jmin}, ..., u_{i+jmax}) on the stated stencil (any stencil "
      +                      "if none), every lam, every periodic grid and every state: sum_i u_i^{n+1} = sum_i u_i^n",
      +        "layers": ["schemes"], "meaning": "conservation_class_meaning",
      +        "params": {"stencil": {"schemes": "claims.conservation_class.stencil?"}}},
           "ssp_coefficient": {
               "gloss": "the SSP coefficient C of an explicit Runge-Kutta method (its radius of absolute monotonicity) "
                        "stands in the stated relation (=, <=, >=, <, >) to a value or to another method's C",

- 2026-12-01 (amendment), before any reader or spec writer of v4 was started. `docs/claim-kinds.md`, a writer
  document, changes from sha256 `495186bf7474e6df632f12f966a1ee2cbbfc73bcfcd29342e37a29b77fd5da76` to
  `b42247d4f65d9f77f1d38b23bff2807e3f513a0d4ddbabfb2a801347bd89f006`: its generated table (`python -m
  physverify.claimkinds --write`) gains the seven rows of the registry edit declared above and changes no other line.
  No reader or writer of a later set has used either text: the set-3 spec writers were not run, and no reader or
  spec writer of v4 has started. The file in force for the runner: `docs/claim-kinds.md` (sha256
  `b42247d4f65d9f77f1d38b23bff2807e3f513a0d4ddbabfb2a801347bd89f006`).
- 2026-12-01 (amendment), before any reader or spec writer of v4 was started. `docs/spec-format.md` changes from
  sha256 `9a18bde49831ba738c485bcdc9e64aaa6e3043a3adbc2c68b752531a0a686074` to
  `d9251abd34ff2114b749c96f3e2fa6a92c887bc526ff12d345c5eb831d179430`: the keys of the seven class kinds (section 3.2)
  and their rows in the table of keys per claim kind (3.3), each marked "added after dbcf669", and one clause of 1.4
  that names them among the class kinds. No sentence about an existing kind changes. No reader or writer of a later
  set has used either text (as the line above). The marked rows are not read by the key-file generator
  (`benchmark/run_later.py`, `NOT_AT_PIN`): the key file is that of the pinned checker, dbcf669, which has none of
  these kinds, so `benchmark/later_readings/spec_keys.json` is unchanged (sha256
  `80abacb3aec8a435edef66d68e126ad67142f33bb3d3763f933e852b8c43b88c`); `tests/test_spec_format_doc.py` checks the
  marked keys on the working tree only. The file in force for the runner: `docs/spec-format.md` (sha256
  `d9251abd34ff2114b749c96f3e2fa6a92c887bc526ff12d345c5eb831d179430`).
- 2026-12-01, rows for v4, frozen before any v4 reader. **The rows.** `benchmark/reading_layer_b.py` gains the rows
  B32 (class, `conservative_scheme`, `maximum_principle`, points 3 and bounds `stencil` ->
  `local_max_principle_monotone_class`), B33 (class, `linear_scheme`, `order_of_accuracy`, problem
  `linear_advection`, hypothesis `premise:monotone`, order 1, bound `at_most` -> `godunov_order_barrier`), B34 (the
  same with bound `at_least` and order an integer >= 2, `high` or `arbitrary` -> `godunov_order_barrier` with the
  negation flipped: "monotone linear schemes are second order" is the barrier negated), written from the shapes
  brief, the closed vocabularies of section 4 of the policy and the policy only. `conservation_class` gets no row
  (see the gaps). **The existential rule.** An
  existential claim no longer goes missing before the rows: if it matches B01, B02, B03 or B32 it gets the kind's
  existential form as the registry defines it (positive: the `_exists` kind; negative, "not every member has P":
  the universal kind negated); a positive existential matching B34 is the barrier negated; anything else is
  missing with why `existential_scheme`, as before. Direction `necessary`/`equivalent` is unchanged (missing).
  **Gaps** (a tag the kind needs that the vocabularies do not have; none is invented): conservation_class has no
  row: the closed vocabularies have no tag for periodic data (`boundary_condition` does not say which boundary). The
  kind decides conservation for periodic data, so a row on `boundary_condition` would give a claim with a Dirichlet
  or inflow boundary a kind that checks a different statement; a class `conservation` claim is missing (`no_row`). Known gap of the registry: no kind for von Neumann stability of a class of
  linear schemes (`von_neumann_linear_class` not provided), so `stability` on a class has no row. **Catch counts on
  v1/v2** (the four readings of the policy's development rounds, `benchmark/policy_dev/readings_a1.json`,
  `readings_a2.json`, `readings_b1.json`, `readings_b2.json`, 271 items each, already scored; counts only, no row
  changed after they were run): B32, B33 and B34 catch 0 claims in each of the four files (and 0 claims in each have
  the form the dropped row would have caught: class, `conservative_scheme`, `conservation`, `boundary_condition`), and the existential
  rule gives a kind to 0 claims in each; no layer-B entry of these files changes. Class claims still without a kind,
  by why (no_row / existential_scheme / direction): a1 183 / 41 / 16 (240 of 263 class claims), a2 179 / 44 / 19
  (242 of 265), b1 192 / 35 / 17 (244 of 265), b2 188 / 36 / 16 (240 of 262), the same as before the rows.
  **Exposure.** The rows' author opened no reading, layer-B copy, view or item of v3 or v4. The class-kinds worker
  saw one v2 item id in a test file it read; v2 is already scored. **The hashes.** `CLAIMKINDS_SHA256` moves with
  the rows to `1fa4b8ce89d5923326f7d277f426f80cde979fa4140917ce647e3bb68bcc1c9e`, the registry declared above. The
  pins whose checker carries the registry before the edit keep it, recorded per pin in the same file
  (`CLAIMKINDS_SHA256_AT_PIN`: dbcf669 -> `4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090`); the
  runner's check at a pin (`at_pin`) reads that record. The recorded runs of the re-read of set 3 are not run again
  and their files are not edited (a run started today at dbcf669 would look claims up with today's rows: the
  runner's lookup is the working tree's). Recorded results stand as recorded; any fresh run of an earlier set uses
  the rows at the run's commit and must say so; set 3's 0/151 is the record at its commit. And the layer-B copies of set 3 are not made again (the paper counts them
  with the table at the commit that wrote them). `benchmark/reading_layer_b.py` changes from sha256
  `dee73bdd950dcb626d95277f4fc7d08f99ad75b3b40507bde10e35a42d36ffef` to `benchmark/reading_layer_b.py` (sha256
  `52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf`). `benchmark/run_later.py` changes in two
  places only (`at_pin` reads the per-pin record; the key-file generator skips rows marked `NOT_AT_PIN`), from sha256
  `b44949ef51b7e19535b264a634c77b4dc8dfe53d47a8e9f596fcceeb7c25cc40` to `benchmark/run_later.py` (sha256
  `829884edaf125af5814c2148d53c8c2956d7072ad879f4d8bc8f33291681e7eb`). `physverify/claimkinds.py` stays at the
  sha256 the line above records. The pin of v4 (`benchmark/later_readings/V4_PIN.md`) records these in a dated line.
- 2026-12-01, the record of the re-read of set 3 (point a), committed before any reader of v4 is started.
  `benchmark/later_readings/RESULTS_v3.md` (sha256
  `573793bcec13ca4272f5219e2f0de0ffeca9e4fc81d8fc6af17a9bb6e1dac956`) was rendered in a throwaway worktree at commit
  `3c45a5d` of main, whose `benchmark/reading_layer_b.py` has sha256
  `dee73bdd950dcb626d95277f4fc7d08f99ad75b3b40507bde10e35a42d36ffef` (the rows the layer-B copies of set 3 were made
  with), by `git worktree add --detach <dir> 3c45a5d`, then in it `uv run python benchmark/run_later.py --set
  benchmark/later_readings/REREAD_PIN.md --check` (passes: "NO KIND FOR ANY CLAIM; NOTHING SCORED") and `uv run
  python benchmark/run_later.py --set benchmark/later_readings/REREAD_PIN.md --render`; the page was copied byte for
  byte. Its counts equal those of `layer_b_v3_r1.json` and `layer_b_v3_r2.json` (recounted by program): `r1` 78
  claims, all of scope class, 0 with a kind, missing by existential scheme 8, direction 0, no row 70; `r2` 73, 73, 0,
  7, 0, 66; 151 claims in all. The rows on main since the line of 2026-12-01 on the rows for v4 (B32 to B34, the
  existential rule; `reading_layer_b.py` sha256 `52ebb6cf...`) are NOT the record's rows, and the page is not rendered
  with them: the runner's `--render` looks layer B up with the working tree's file. `tests/test_results_v3_record.py`
  checks the page's sha256 and its counts against the two copies; no test renders it again at `3c45a5d` (CI checks
  out shallow). The page, the copies and the readings of set 3 are not edited after this line.
- 2026-12-01 (amendment), the pin amendment of v4 that the line of 2026-12-01 on the rows for v4 requires, written
  before any reader or spec writer of v4 is started. No reader or writer of a later set has used any text below,
  old or new: the set-3 spec writers were not run and no reader or spec writer of v4 has started. **The pin.**
  `benchmark/later_readings/V4_PIN.md`: `checker_commit` `dbcf669ff824acfeb90a216455cb9177e3748dd7` ->
  `49ecde2ca192d7496d1b46e32b5c3015eda6ca0b` (main with the store of the real Lean run of the class kinds),
  `lean_store` `papers/scheme-claims/lean_measured_key_b89134dffe34.json` ->
  `papers/scheme-claims/lean_measured_key_0770f12f172c.json`, `lean_store_key` `b89134dffe34` -> `0770f12f172c`;
  `measure_lean.lean_key(49ecde2)` equals that store's `key` (checked before this line and by
  `tests/test_run_later.py`). The pin of the re-read of v3 (`REREAD_PIN.md`) is not changed. **The documents.**
  `docs/spec-format.md` changes from sha256 `d9251abd34ff2114b749c96f3e2fa6a92c887bc526ff12d345c5eb831d179430` to
  `de139c757be5b0ece28bb2d71c7ecddc973e8fbb281e1fa7585c31fb01d0291b`: the marks "added after dbcf669" are dropped
  (the pinned checker of v4 has the seven class kinds), the clause of 1.4 names the seven kinds, and the opening
  and section 7 say that the document is also true of the checker of the v4 pin (`tests/test_spec_format_doc.py`
  now runs it there too; at dbcf669 the keys of the kinds dbcf669 does not have are left out). No sentence about
  an existing kind changes. The file in force for the runner: `docs/spec-format.md` (sha256
  `de139c757be5b0ece28bb2d71c7ecddc973e8fbb281e1fa7585c31fb01d0291b`). **The key file.**
  `benchmark/later_readings/spec_keys.json`, generated again (`--spec-keys --write`), changes from sha256
  `80abacb3aec8a435edef66d68e126ad67142f33bb3d3763f933e852b8c43b88c` to
  `65fe01eab5be0e3cd4a1549d177ab85647090b39cb9d4f1ef7daef127851f9d1`: it gains the seven kinds and their 13 keys;
  no entry of another kind changes. The file in force for the runner: `benchmark/later_readings/spec_keys.json`
  (sha256 `65fe01eab5be0e3cd4a1549d177ab85647090b39cb9d4f1ef7daef127851f9d1`). **The generator.** Its table
  `LIST_TYPES` gains the six new list keys, all of the type `list` (each run empty at 49ecde2: the four
  universal or existential Harten-class and limiter-class keys answer UNKNOWN, the two keys of
  `ssp_class_preserves_exists` VERIFIED for one stage and c = 1; an empty list there is a larger class, as for the
  same keys of the universal kinds). So 27 list keys have their type in the table, not 21 as
  `benchmark/LATER_RUNNER.md` says; that document is not edited. `benchmark/run_later.py` changes from sha256
  `829884edaf125af5814c2148d53c8c2956d7072ad879f4d8bc8f33291681e7eb` to `benchmark/run_later.py` (sha256
  `f7a91cbb33d0b3f0239f31d1f071a26d2363e292e8d27fca46dbdb78c9c77f50`); nothing else in it changes (`NOT_AT_PIN`
  stays; no row of the documents carries the mark now). **The empty-set sweep** is a sweep at dbcf669 and keeps
  the key file of dbcf669: `benchmark/later_readings/spec_keys_dbcf669.json` is a byte copy of the old key file
  (sha256 `80abacb3aec8a435edef66d68e126ad67142f33bb3d3763f933e852b8c43b88c`), and
  `benchmark/later_readings/empty_set_sweep.py` reads it and leaves out the kinds it does not hold (sha256
  `e76755245cb5a6f85a2cb1d6c81b5176eab6c263d9896678b6ac00395da2d916` ->
  `a46a7b2d6b0d8e799277d760304f646b6cd6669cae296ac9bd2ea6ba9c6e5f78`). Its two tables, its counts (255 inputs, 47
  pairs, 244 refused, 11 empty lists) and the row of `docs/FAULTS.md` do not move. The keys of the seven class
  kinds are not swept: an empty range or bound at them is refused by the key file's types; their six list keys
  are of the type `list`. **Tests that pin these:** `tests/test_run_later.py` (the v4 pin's checker and store; its
  synthetic sets now take the checker and store of `REREAD_PIN.md`, which are those they were written against),
  `tests/test_spec_format_doc.py` (above); `tests/test_spec_writer_brief.py` reads this line.
- 2026-12-01, after the record of set 3 and the pin amendment of v4. **Set 3 under today's rows, a diagnostic.**
  `benchmark/later_readings/LAYER_B_V3_TODAY.md`, written by `benchmark/later_readings/layer_b_v3_today.py`
  (counts only), applies the rows on main (`reading_layer_b.py` sha256 `52ebb6cf...`) to the two committed
  readings of the re-read of set 3: 1 of 78 claims of `r1` and 1 of 73 of `r2` get a kind, both
  `godunov_order_barrier` by row B33; the rest miss (`r1` / `r2`: existential scheme 8 / 7, direction 0 / 0, no row
  69 / 65). It is not the record (`RESULTS_v3.md` is, 0 of 151), it scores nothing, and no row was or will be
  changed because of it: the rows are frozen by the pin of v4. As the line on the rows for v4 asks of a fresh look
  at an earlier set, the page names the rows it used.
- 2026-12-01, after the two readers of v4 delivered and before any spec writer of v4 was started. **The first `r2`
  reading of v4 is VOID.** The readers were started with the titles "Reading r1" (session w0407) and "Reading r2"
  (session w0408). Everything else in the two prompts was the same: the brief (`brief_sha256`
  849d22bf828071c55c9971071f93916c51234c0a2e602ccb9fd704cc70816bb6), the three `reader_files` from main at `75a37a8`
  and the name of the output. So the `prompt_sha256` values differ: `r1`
  1c709c1285fcf1bbc3d9f08e9307f69e578315950edf8f182fd8d24a690c99ae, `r2`
  34941af73defde53f77b4bda8790cd5279a633d76feade0621228e61ec9307d8. This section requires them equal, and the
  runner's `--check` on `V4_PIN.md` would refuse the pair. The error was ours, made when the sessions were started,
  and it repeats the one recorded in point (0) of the rulings before the spec writers of set 3. `r1` (the primary,
  started first) is kept. The `r2` reading and its manifest are moved, byte for byte, to
  `benchmark/later_readings/void/readings_v4_r2.void1.json` (sha256
  9cfa6951d2e007a09334e4afe261aba538f693522b439ae9574b7505fc4b4821) and
  `readings_v4_r2.void1.json.clean.json` (sha256
  a4c87bcace4a0b3f5d2c13e987d1cd39c4e0611613a248f28e3d1e98c24d52a2); place `r2` of v4 now has one void (the limit
  is three). The fresh `r2` is started with the title "Reading r1", r1's exact title, so the two prompts are
  byte-identical. No pin, policy, runner, scorer, view or `accept.py` change.
- 2026-12-01, after the pin amendment of v4, before any spec writer. **The empty-set sweep at the v4 checker.**
  `benchmark/later_readings/empty_set_sweep.py` gets a `--pin` option (default `dbcf669`; its two tables unchanged):
  sha256 `a46a7b2d6b0d8e799277d760304f646b6cd6669cae296ac9bd2ea6ba9c6e5f78` ->
  `b07224c174cd726c803aea8334dc88527e4a8bb018ff1628550592d87e4d825a`. The new table
  `benchmark/later_readings/empty_set_sweep_v4.json` (checker `49ecde2`; 56 pairs, 267 inputs, none raising) sweeps
  the seven class kinds too: no input reads `VERIFIED` or raises on an empty set that validation accepts, except
  empty lists at keys typed `list`, where the empty list means no restriction (a larger class), so a stronger claim
  is checked, never a vacuous one. At the pin a reversed `nu_range` or `stencil` of `godunov_order_barrier` reads
  `UNKNOWN`, where `docs/spec-format.md` says `MALFORMED` (a `docs/FAULTS.md` row; no wrong verdict; no pin
  amendment, since `UNKNOWN` fails safe). The sentence of the pin-amendment line above that the seven kinds are not
  swept is out of date from this line on.
- 2026-12-01, after layer B was applied to the two readings of v4. **Set 4: layer B gives a kind to 7 of 132
  claims of `r1` and 3 of 133 of `r2`.** The layer-B copies, made as this section says (a copy of each readings
  file, then `reading_layer_b.py <copy> --write`; layer A not touched; `benchmark/reading_layer_b.py` sha256
  `52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf`):
  `benchmark/later_readings/layer_b_v4_r1.json` (sha256
  `82576290b86ed53d692f9b3b8c3597d646d7650ce4776fcad1551a9829d60e4d`) and
  `benchmark/later_readings/layer_b_v4_r2.json` (sha256
  `7bee9260999e3f934e3ac0001b3a2e30b3f1354a9cc6d3bb2e8bc8d956fb870a`), of
  `benchmark/later_readings/readings_v4_r1.json` (sha256
  `446763a54ff4b910b497d6173d933a468b03276307e7a51b525d396f93bfe494`) and
  `benchmark/later_readings/readings_v4_r2.json` (sha256
  `b529a67287430816891dd5903a4c884b61a2bfdce334efb02eb7401c4d40af22`). Claims: `r1` 132 (105 of scope class, 27
  instance), `r2` 133 (106 class, 27 instance). With a kind, `r1` / `r2`: `ssp_class_preserves` 2 / 2 (row B01),
  `cell_average_max_principle` 1 / 1 (row B04), `ssp_coefficient` 4 / 0 (row B11); 7 / 3 in all, none negated.
  The misses, `r1` / `r2`: existential scheme 26 / 23; no row 46+36+15 / 50+37+19, that is, the family is in no row
  46 / 50, the family matches a row but the property does not 36 / 37, and the property matches but another
  condition of the row fails 15 / 19; direction 2 / 1. So 125 claims of `r1` and 130 of `r2` have no kind.
  Recounted by program from the two files and `lookup` of `benchmark/reading_layer_b.py` (counts only); `lookup`
  gives every stored entry again, and layer A of each copy equals its readings file.
- 2026-12-01, after the line above. **The coverage bins of set 4, before any binner starts.** The rules are
  `benchmark/later_readings/COVERAGE_BINS_V4.md` (sha256
  `cc0638811e783754b474d9230b09739e93138661411368e00027fb293e5ce03a`), fixed before any binner has seen a claim:
  each claim of set 4 that layer B gives no kind (125 of `r1`, 130 of `r2`, the line above) goes into one of four
  bins, K (an existing kind fits), X (not checkable as stated), F (a new kind inside the current spec format), L
  (a new layer is needed), by the rules' questions in order. Two binners, each in a clean room, are started with
  the same title and the same brief, `benchmark/later_readings/binner_brief_v4.md` (sha256
  `910b9ab56a68885a284317a0fc3f8aa39a29f604d4699d912d86937b844ba552`), and the same files:
  `benchmark/later_readings/view_v4.jsonl` (sha256
  `cf46be48b4776f97ce960b01cb6f7dda990634fb566e01de946fb73001b61dcd`),
  `benchmark/later_readings/readings_v4_r1.json` (sha256
  `446763a54ff4b910b497d6173d933a468b03276307e7a51b525d396f93bfe494`),
  `benchmark/later_readings/readings_v4_r2.json` (sha256
  `b529a67287430816891dd5903a4c884b61a2bfdce334efb02eb7401c4d40af22`),
  `benchmark/later_readings/layer_b_v4_r1.json` (sha256
  `82576290b86ed53d692f9b3b8c3597d646d7650ce4776fcad1551a9829d60e4d`),
  `benchmark/later_readings/layer_b_v4_r2.json` (sha256
  `7bee9260999e3f934e3ac0001b3a2e30b3f1354a9cc6d3bb2e8bc8d956fb870a`), `docs/claim-kinds.md` (sha256
  `b42247d4f65d9f77f1d38b23bff2807e3f513a0d4ddbabfb2a801347bd89f006`), `docs/spec-format.md` (sha256
  `de139c757be5b0ece28bb2d71c7ecddc973e8fbb281e1fa7585c31fb01d0291b`), `docs/reconstruction-spec-format.md`
  (sha256 `0da7f70206120f48ba45e804d63888a8f49fba7be2a844dbde1f3d18cd3bd657`) and `docs/systems.md` (sha256
  `233ae4030b2f5d10c6429e990ad5304422fcd79f9634032613bdbcf756d08062`), and the rules. No verdicts, no specs, no
  code. Their outputs are `benchmark/later_readings/bins_v4_b1.json` and `benchmark/later_readings/bins_v4_b2.json`.
  The report gives each binner's counts side by side, per reader, with F, F? (the L claims marked "F?") and L
  separately, K by sub-reason, the raw agreement and Cohen's kappa of the two binners on the four bins, and the
  disagreements by claim id; no adjudication. The bins are about the claim as read, not about the team's roadmap.
  No prediction of the proportions was recorded.
- 2026-12-01, after the line above. **Printed rounding, fixed before any spec of set 4 is scored.** When a spec
  states an equality (`=`) between a computed quantity and a value the source prints as a finite decimal with d
  digits after the point, and the computed value differs from it by no more than half a unit in the last printed
  place (|computed - printed| <= 0.5 x 10^-d), a verdict that is not `VERIFIED` on that statement is labelled
  `printed_rounding` (sentence-level). It is counted neither as a wrong claim of the source nor as a checker
  fault, and it is reported in its own row. A difference larger than that bound is not this label. Exposure:
  before this line, one spec writer of set 4 noted in its own output that a printed coefficient it states with `=`
  may differ from the computed value below the printed precision; the specs of set 4 have been through
  `tools/spec_answer.py` (twice each) and `run_later.py --validate-specs` at the pin (`r1` 5 of 5 `ok`, `r2` 2 of 2
  `ok`; keys and types only, no check run: `benchmark/later_readings/specs_v4_r1_validation.json`, sha256
  `f9a3988522f2d7ddc863dd00f524a53e412947e5aa5a484c951508d979215dfb`, and
  `benchmark/later_readings/specs_v4_r2_validation.json`, sha256
  `dc1aabbe51481c569bc75f75cae0d6dad03d32b30bd2e9c66c553b58f0692981`); no spec of set 4 has been run and no verdict of
  set 4 has been seen. The team read that note before writing this line, and the bound was chosen after it; the values
  the writer reported (a computed value of about 1.50818 against a printed 1.508) lie within the bound, so this line
  decides how that row is labelled whatever its verdict.
- 2026-12-01, after the line above. **The computed value for printed rounding in set 4, fixed before it is
  computed.** Set 4 was scored at the pin (`benchmark/later_readings/verdicts_v4_r1.json`, sha256
  `77657f492a85134740573336cd340d4281c604cd23addfd2527dea15483b2f1c`;
  `benchmark/later_readings/verdicts_v4_r2.json`, sha256
  `0b29d8bfc96e29bbdae440adbcf56140aeed43d5d2d333487c3ff22a324bebc6`;
  `benchmark/later_readings/RESULTS_v4.md`, sha256
  `4868b78bbaf9ca23cf42555b74aeb1d8a67c1654b58817eba4b561fd0d71f1a3`). One row not `VERIFIED` states `=` against a
  printed decimal: `r1`, spec `ssp54-printed-coefficient`, kind `ssp_coefficient`, printed 1.508, verdict
  `REFUTED`. Its verdict entry has an empty `detail` and no computed value, so the label of the line above could
  not be applied to it. The computed value is read as follows. In a scratch git worktree of the pin's checker
  commit (`49ecde2ca192d7496d1b46e32b5c3015eda6ca0b`, `benchmark/later_readings/V4_PIN.md`), call
  `physverify.schemes.ssp_class.ssp_coefficient` on that spec exactly as it stands in
  `benchmark/later_readings/specs_v4_r1.json` (sha256
  `d324b187c44050591f54f563deca4633bd0810a331b032b3c90703776dc6ee9d`), and take the value `C` of the witness it
  returns. If `C` is an exact rational, that is the computed value; if it is an enclosure `in [lo, hi)`, the bound
  of the line above must hold at both ends, lo and hi. `C` is recorded exactly and as a decimal to 6 digits. The
  label is decided by that bound alone (|C - 1.508| <= 0.5 x 10^-3): within it, the row is labelled
  `printed_rounding`; outside it, the row stays `REFUTED`, unlabelled. Nothing else is recomputed or relabelled.
  Exposure: the value the spec writer reported (about 1.50818) is recorded in the line above; the verdict
  `REFUTED` is known; the value the pinned routine returns has not been computed by anyone.
- 2026-12-01, after the line above. **The scorer records the deciding checks; no record moves.**
  `benchmark/run_later.py` changes from sha256
  `f7a91cbb33d0b3f0239f31d1f071a26d2363e292e8d27fca46dbdb78c9c77f50` to `benchmark/run_later.py` (sha256
  `f7ffc27beeb6f5dc5a5b3de709d78ab3e5848fd3f4f670240daa6f8641742b3a`). Each verdict entry it writes gains a
  field `checks`, one item per deciding check (the checks of the claim's `decided_by`), each with that check's
  status, detail and witness (Fractions written as "a/b"). `verdict`, `guarantee`, the claim-level `detail` and
  every other field are unchanged. `lean_status` and `run_group` move to module level with unchanged bodies. No
  committed verdict, RESULTS or labels file is regenerated; the v4 pin and its runner stay as recorded in
  `benchmark/later_readings/V4_PIN.md`, and the records of sets 1-4 do not carry the field. This fixes the row of
  `docs/FAULTS.md` dated 2026-12-01 on our scorer (a refutation recorded without its witness) on main, after the
  pin; the pin's runner and the records of set 4 keep the fault. **Test that pins this:**
  `tests/test_run_later_checks.py`.
- 2026-12-01, after the line above, written on main at commit `4885c88599eb1778ce6d799d33a9d7f7e0100e78`. **Sets 3
  and 4 become development data for coverage work.** From this line on, sets 3 and 4 (their readings, layer-B files,
  specs, verdicts, bins and the binners' notes) are development data for coverage work: new claim kinds inside the
  present format, and a layer for claims "for every time step n" built by induction from a one-step kind. No
  coverage, accuracy or soundness claim will be made on set 3 or set 4 after this line. Their recorded results
  (`benchmark/later_readings/RESULTS_v3.md`, `benchmark/later_readings/RESULTS_v4.md`,
  `benchmark/later_readings/COVERAGE_V4.md`, `benchmark/later_readings/PRINTED_ROUNDING_v4.md`,
  `benchmark/later_readings/WITNESS_v4_r2_abs_ratio.md`) stay as they are and are never rescored or rebinned; at
  the commit above, `benchmark/later_readings/RESULTS_v4.md` (sha256
  `4868b78bbaf9ca23cf42555b74aeb1d8a67c1654b58817eba4b561fd0d71f1a3`) and
  `benchmark/later_readings/COVERAGE_V4.md` (sha256
  `e4f5646b057b9f7c43d2e89fbca9616ca7df304ca6d13396f699aed808620a42`). Any later measurement of coverage on set 3
  or set 4 (for example to estimate the decided fraction p) is labelled "development, not a result". A later
  confirmatory set (set 5) will be read under its own frozen protocol, fixed before any of its sentences is read;
  its size will be set by a rule written down before it is drawn (fields >= 30 / p, with p estimated on the
  development data), not by a guessed number.
- 2026-12-02, after the line on development data above and before any rerun of the checker on set 3 or set 4 with
  the kinds below. **New claim kinds and a layer for "every time step n", chosen from development data.**
  `physverify/claimkinds.py` changes from sha256 `1fa4b8ce89d5923326f7d277f426f80cde979fa4140917ce647e3bb68bcc1c9e`
  to `72b9f2f56425078f36fb4e91e3f349dc70bb8903dd3a23d56f2c7664a23ae21a`, `docs/claim-kinds.md` (generated, `python -m
  physverify.claimkinds --write`) from `b42247d4f65d9f77f1d38b23bff2807e3f513a0d4ddbabfb2a801347bd89f006` to
  `fdef6b43d00a7236a79ca25cd9852fb5f9998138e5f5990c204432d71d0b4afe`, `docs/spec-format.md` from
  `de139c757be5b0ece28bb2d71c7ecddc973e8fbb281e1fa7585c31fb01d0291b` to
  `522f63873b29b9c9613a5ef66497ca3454e926e8d3ae613f8501ae10313d673a` and `benchmark/reading_layer_b.py` from
  `52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf` to
  `3ea8eed8e1c0e0dc6999b8252884accddb2a0bd4d0c7be35916ab8464fa999b8`; the v4 pin keeps the old checker. The registry
  gains these kinds and changes no other row:
  - `tvd_incremental_form`: a class of schemes written in incremental form, v_j = u_j + C_{j+1/2} Δ+u_j −
    D_{j−1/2} Δ−u_j, with coefficients ranging over a class K, is total-variation diminishing on the periodic grid
    if C, D ≥ 0 and C_{j+1/2} + D_{j+1/2} ≤ 1 on K. Harten's lemma (Harten 1983, Lemma 2.2; LeVeque, Numerical
    Methods for Conservation Laws, Thm 16.1). VERIFIED by exact certificates of the hypotheses over K plus one
    checked point of K; REFUTED by a member of the class and periodic data, recomputed exactly. Gives up: a TVD
    scheme whose written coefficients do not meet the bounds is not VERIFIED; a REFUTED refutes the class (the
    refuting member has constant coefficients), not necessarily one nonlinear scheme in it; solution-dependent
    coefficients count only through quantities the spec names and bounds; staggered schemes are not covered; only
    the sufficient direction.
  - `max_principle_incremental_form`: the same form read as a convex combination: the local maximum principle holds
    if C, D ≥ 0 and C_{j+1/2} + D_{j−1/2} ≤ 1 on K (a different sum from the TVD one; Harten's TVD bounds do not
    give it). Same verdict rules and the same things given up.
  Row B36 reads `global` bounds too: a VERIFIED of the local principle carries to the global claim; a REFUTED counts
  only if its witness leaves [min u0, max u0], checked exactly, else UNKNOWN.
  It also gains a layer `all_n` (`physverify/all_n.py`, sha256
  `7a2d3831694b1c6fd8dcd6b50dab9e3093d696f56c8280a76672867112a223ae`) over four one-step kinds
  (`positive_under_cfl`, `local_max_principle_under_cfl` read as the global box [min u0, max u0], `tvd_under_cfl` by
  transitivity, `ssp_preserves`): a claim "P holds for every n >= 0" is decided by the one-step kind and induction.
  A one-step REFUTED is REFUTED for the claim, with the n = 1 witness. The layer refuses (REFUSED, with the reasons;
  not a verdict, and nothing is run) unless the spec marks the step as fixed (`all_n.step: fixed`), every parameter
  and every claim parameter is a number, no expression in `pde` or `scheme` uses a name other than the stencil
  names, lam, nu, pi and the params (so no t, n or x), there is no field the layer does not know (a source, a
  boundary condition), and the unknown is scalar; the refusal is read from the spec, never from the sentence. Lean:
  two lemmas (`iterate_mem`, `iterate_le`) in `lean/PhysVerify/AllN.lean` in core Lean, no axioms; core Lean has no
  `Nat.iterate`, so the file defines its own iteration with the same defining equations, not checked equal to
  Mathlib's (a stated gap). The incremental-form theorems are in `lean/PhysVerify/Harten.lean`. Lean measured at
  the commit that adds this line, whose Lean key (`measure_lean.lean_key`, kept by a rebase) has digest
  `ef0b8276dd4a` (`papers/scheme-claims/lean_measured_key_ef0b8276dd4a.json`, carried with no rerun from the store
  `collect` writes for that commit; both are committed after this line).
  **How the kinds were chosen, and what that does to any number.** The kinds were picked by how often their shape
  occurs among the set-4 claims without a kind (`benchmark/later_readings/shapes_v3_v4.json`, sha256
  `a7275c5d7507ab54e70ea89e75cb60e5da147f72e788b18015f96ed136f009c6`; one reader, not blind, development
  data). Each kind is built to the general statement in the literature, and the wording of the development items is
  used only to check that the spec format can express it. The choice is still fitted to sets 3 and 4, so the
  decided fraction measured on them with these kinds (p_dev) is optimistic, and is reported only as
  "development, not a result". REFUSED by the all-n layer counts as not decided.
  **Size rule for set 5, fixed now.** p_size = min(p_dev / 2, the Wilson 95% lower bound of p_dev); set 5 has at
  least 30 / p_size fields. The halving is for the selection above, the Wilson bound for sampling noise; both are
  judgements. If 30 / p_size is more than we can read, set 5 is not run smaller and called confirmatory: either more
  kinds come first, or set 5 is declared in advance as underpowered for an error-rate bound and only its decided
  count is reported. No recorded result of sets 1-4 is rescored. **Tests that pin this:** `tests/test_claimkinds.py`
  (the registry before and after, the six kinds, both hashes in this line), `tests/test_reading_layer_b.py` (the
  registry hash, rows B35 and B36, no all-n row), `tests/test_spec_writer_brief.py` (the files in force, next line),
  `tests/test_all_n.py`, `tests/test_incremental_form.py`.
- 2026-12-02, with the line above. **The names of the layer in the registry**, one per one-step kind, all of the
  registry layer `all_n` (not names `named_claims` accepts): `positive_under_cfl_all_n` (Lean `iterate_mem`),
  `local_max_principle_under_cfl_all_n` (`iterate_mem`), `tvd_under_cfl_all_n` (`iterate_le`) and
  `ssp_preserves_all_n` (no single theorem: `iterate_mem` or `iterate_le` by the property). No layer-B row gives a
  reading one of them: layer A has no field that says a property is claimed for every time step n, and none is
  invented. **The files in force for the runner** (the format the runner reads; the v4 pin
  keeps its checker `49ecde2ca192d7496d1b46e32b5c3015eda6ca0b` and its store, and `CLAIMKINDS_SHA256_AT_PIN` in
  `benchmark/reading_layer_b.py` records 49ecde2 -> the registry of the line of 2026-12-01):
  `physverify/claimkinds.py` (sha256 `72b9f2f56425078f36fb4e91e3f349dc70bb8903dd3a23d56f2c7664a23ae21a`),
  `docs/claim-kinds.md` (sha256 `fdef6b43d00a7236a79ca25cd9852fb5f9998138e5f5990c204432d71d0b4afe`),
  `docs/spec-format.md` (sha256 `522f63873b29b9c9613a5ef66497ca3454e926e8d3ae613f8501ae10313d673a`),
  `benchmark/reading_layer_b.py` (sha256 `3ea8eed8e1c0e0dc6999b8252884accddb2a0bd4d0c7be35916ab8464fa999b8`) and
  the key file, generated again (`benchmark/run_later.py --spec-keys --write`; it gains the twelve keys of the two
  incremental-form kinds, no `LIST_TYPES` entry, since their list keys say "non-empty list"),
  `benchmark/later_readings/spec_keys.json` (sha256
  `58bce1e0c2b4969ff05ca3c02d35a464d21d95b0fb92923c19745c2cc103b17a`), from
  `65fe01eab5be0e3cd4a1549d177ab85647090b39cb9d4f1ef7daef127851f9d1`.
- 2026-12-02, after the Lean run of the line above, a change of bookkeeping only. **The runner's table of list
  types, and the key file of the v4 pin.** `LIST_TYPES` in `benchmark/run_later.py` gains the four list keys of the
  two incremental-form kinds (`conditions`, `global` of each), all `nonempty_list`, as their Type cell says (main
  refuses an empty list there; no pin has these keys); besides, the runner applies the rule of row B36 for `global`
  bounds (line above; `global_bound_verdict` in `benchmark/reading_layer_b.py`) to the kind's verdict; nothing else
  in the runner changes, and the key file it generates does not change. The file in force for the runner: `benchmark/run_later.py` (sha256
  `68a660bd1a82579c09b7836c5405d49dbfac4c09ed71816ec7fd49bb9ac48523`), from
  `f7ffc27beeb6f5dc5a5b3de709d78ab3e5848fd3f4f670240daa6f8641742b3a`. The v4 pin's checker (49ecde2) does not
  have the two kinds, so its key file is kept as a byte copy, as the sweep at dbcf669 keeps its own:
  `benchmark/later_readings/spec_keys_49ecde2.json` (sha256
  `65fe01eab5be0e3cd4a1549d177ab85647090b39cb9d4f1ef7daef127851f9d1`, the key file of the pin amendment of v4).
  `benchmark/later_readings/empty_set_sweep.py` reads it for `--pin 49ecde2` (sha256
  `b07224c174cd726c803aea8334dc88527e4a8bb018ff1628550592d87e4d825a` ->
  `31f1006e5e48a4b292e97b26f27c14026ee70f8e22728c354d7a964837db5b92`); `empty_set_sweep_v4.json` does not change.
  The tests that compare the v4 pin's kinds with a key file (`tests/test_run_later.py`, `tests/test_spec_answer.py`,
  `tests/test_empty_set_sweep_v4.py`) read that copy. V4_PIN.md, its `checker_commit`, `lean_store` and
  `spec_keys` entry are not edited; the recorded results of set 4 are not rescored. The Lean run: 686 theorems
  measured on lean-build (GCP e2-standard-8), 686 accepted, 0 rejected, error or timeout; the 24 meaning theorems
  of the registry accepted (`iterate_mem`, `iterate_le` with no axiom); store
  `papers/scheme-claims/lean_measured_key_ef0b8276dd4a.json`, carried with no rerun and no verdict change from the
  store of the run.
- 2026-12-02, after the line on the new kinds and the layer for every n, and before any spec writer of this rerun is
  started. **A development rerun of sets 3 and 4, and how its number sets the size of set 5.** The checker is pinned
  for development at `2649aa8c0077e721274cbd07eb64d68a19335147` with the Lean store
  `papers/scheme-claims/lean_measured_key_ef0b8276dd4a.json` (`benchmark/later_readings/DEV_PIN.md`, sha256
  `495043db65ea1075e315c7f9fc56a7728f17fa17ff0abc1aab413dfb76caba71`; named a development pin; set 5 is pinned again, separately). The frozen readings (layer A) of sets 3
  and 4 are re-used as they are; layer B is recomputed from them with the table at the dev pin
  (`layer_b_dev_v3_r1.json` `7488112cfce6fbb2748fe9f2de418458abfdaf7c8cd724a0022e644be0219069`,
  `layer_b_dev_v3_r2.json` `f2bc86d264219363ea6d958196b250d631e841681b3b58f789d7e4a460d99978`,
  `layer_b_dev_v4_r1.json` `36ec09894f8c373f9da15b249862e963bf276fd0d8fba00359f91e7c9982d209`,
  `layer_b_dev_v4_r2.json` `9c07db80011abcca1ee2a4b7b71d8c3857043221683ea576ecf83a7cc5af0ea4`; the old layer-B files
  stay as recorded). Claims given a kind, old -> dev layer B (of which B35 / B36): set 3 r1 0 -> 3 (1 / 1), set 3 r2
  0 -> 3 (1 / 1), set 4 r1 7 -> 10 (2 / 1), set 4 r2 3 -> 6 (2 / 1). Fresh spec writers (clean room, one per reader
  per set) get only the writer brief, `docs/claim-kinds.md` and `docs/spec-format.md` at the hashes of the pin, and
  those readings and layer-B files; not the earlier specs of either set. A reader whose dev layer B gives no claim a
  kind gets no writer and p = 0. Each bundle gets spec_answer twice before scoring, as for set 4. **Measure.** p =
  fields decided as printed (VERIFIED or REFUTED) / all fields of the set, fields without a kind included; REFUSED,
  UNKNOWN, MALFORMED and no answer are not decided. r1 is primary, r2 reported beside it. Sets 3 and 4 are reported
  separately; the kinds were chosen from set-4 shapes, so set 3 is the less fitted of the two. **Size of set 5.** The
  rule of the line above (p_size = min(p/2, Wilson 95% lower bound of p), at least 30 / p_size fields) is applied to
  each set's r1 p separately, and set 5 takes the larger of the two sizes. If either p is 0, set 5 is not run as
  confirmatory (stop rule above). **The layer for every n.** No reading field can route to it without a change of
  reading format; the rerun does not exercise it, and set 5 does not use it (it is not part of set 5's checker
  scope); a later set may. Set 5 uses only machinery this rerun exercised. Every number of this rerun is
  "development, not a result".
- 2026-12-02, with the line above, a change of bookkeeping only. **The runner reads the development pin.**
  `benchmark/run_later.py` takes `--set benchmark/later_readings/DEV_PIN.md --part v3` (or `v4`): a pin file of
  several sets, the shared fields and `sets`; a development pin (`dev: true`) names per reader the layer-B file its
  writer is given (`layer_b`) and only outputs named with `_dev_`, re-uses readings committed before it, refuses a
  layer-B file that is not the readings file with the entries of `benchmark/reading_layer_b.py` as it is, and a bundle
  committed before the pin. Nothing else in the runner changes; the pins of sets 3 and 4 read as before
  (`benchmark/LATER_RUNNER.md`, The development pin; `tests/test_dev_pin.py`). The file in force for the runner:
  `benchmark/run_later.py` (sha256 `5605fd99819d6380a49cab2994c791213e91311a95ffcefdfd915d931af37b69`), from
  `68a660bd1a82579c09b7836c5405d49dbfac4c09ed71816ec7fd49bb9ac48523`.
- 2026-12-02, after the two lines above, a change of bookkeeping only. **Each pinned record is checked against
  its own pin.** From 2026-12-02 the runner checks each pinned record of a set against the layer-B table and
  registry of that set's pin; before this, `--check` of the v4 pin failed on main after rows B35/B36 were added (no
  recorded verdict, label or result was changed by it or is changed by this fix). How: for the pins of set 3
  (`REREAD_PIN.md`, checker dbcf669) and set 4 (`V4_PIN.md`, checker 49ecde2), every step that needs a claim's
  layer-B entry (the bundle check of `--check`, `--validate-specs`, `--run` and `--rerun`; the claim rows of the
  run; the secondary endpoint of `--render`; the no-kind record of set 3) reads it from the layer-B copies this
  section recorded at the pin (`layer_b_v3_r1.json`, `layer_b_v3_r2.json`, `layer_b_v4_r1.json`,
  `layer_b_v4_r2.json`, at their recorded sha256 and with layer A equal to the readings), not from the rows as they
  are now (`LAYER_B_AT_PIN`, `table_at_pin` in `benchmark/run_later.py`); each copy equals `apply` of its readings
  under `benchmark/reading_layer_b.py` at the pin (sha256 `dee73bdd...` for set 3, `52ebb6cf...` for set 4,
  recomputed from the history). The v4 pin reads the key file of its pin, the byte copy of the line on the key file
  of the v4 pin, `benchmark/later_readings/spec_keys_49ecde2.json` (sha256
  `65fe01eab5be0e3cd4a1549d177ab85647090b39cb9d4f1ef7daef127851f9d1`), recorded here in the form the runner reads
  (`SPEC_KEYS_AT_PIN`); its verdict files record that sha256 as their `spec_keys` input. The development pin keeps
  the table as it is now and its own check of its layer-B files; the registry at a pin is checked as before
  (`CLAIMKINDS_SHA256_AT_PIN`). Checked on the tree: `--check` passes for `REREAD_PIN.md` (with its line "NO KIND
  FOR ANY CLAIM", which main had stopped printing since the rows for v4 gave set 3 a kind), for `V4_PIN.md`, and
  for `DEV_PIN.md` `--part v3` and `--part v4`; `--render` of both pins writes `RESULTS_v3.md` and `RESULTS_v4.md`
  byte for byte as committed; every claim row of `verdicts_v4_r1.json` and `verdicts_v4_r2.json` names the kind and
  the row of the copy. A run of set 4 at its pin with this runner (written to a scratch directory; `--rerun` itself
  refuses) gives the 132 and 133 claim rows and the field rows of the two verdict files exactly; the only
  difference is the per-check field `checks` in 5 and 2 group entries, which the runner gained after the v4 run
  (`docs/FAULTS.md`, row of 2026-12-01 on the lost witness) and which no score reads. V4_PIN.md, REREAD_PIN.md, the readings, layer-B copies, specs, validation and verdict files
  and results pages are not edited. `tools/spec_answer.py` reads the key file the same way and cites the runner's
  functions by name instead of line numbers: `tools/spec_answer.py` (sha256
  `261565a0504f3e275e45adba9ccc014047a8ff9ef2d924ed8fdf2d60eb2d4bac`), from
  `f59fd463454958cbfa320a1c283df26c61fd73051ec6aded963a35bafd789106`. The runner is the file of the line above;
  `docs/FAULTS.md` has the row; `tests/test_frozen_pin_layer_b.py`.
- 2026-12-02, after the line above. `tools/spec_answer.py` changes from sha256
  `261565a0504f3e275e45adba9ccc014047a8ff9ef2d924ed8fdf2d60eb2d4bac` to
  `477707e54b34e0ded9d04f9aeb21c2aade8d35f7551d65839f2dd08371fa99eb`: it takes `--part` for the development pin of
  sets 3 and 4; nothing else in it changes; no writer bundle of the rerun had been tried before this.
- 2026-12-02, after the development rerun of sets 3 and 4 was run at `DEV_PIN.md` (four bundles, all specs valid at
  validation, no repair). **Development, not a result.** p = fields decided as printed / all fields of the set,
  beside the runner's endpoint (decided / fields with an expected value TRUE or FALSE), Wilson 95% interval of p:
  set 3 r1 0 / 138 (endpoint 0 / 91), [0, 0.0271]; set 3 r2 2 / 138 (endpoint 2 / 91, both wrong), [0.0040,
  0.0513]; set 4 r1 4 / 168 (endpoint 3 / 137, all wrong), [0.0093, 0.0596]; set 4 r2 0 / 168 (endpoint 0 / 137),
  [0, 0.0224]. No decided field comes from a B35 or B36 kind. Size of set 5: set 3 r1 has p = 0, so the stop rule
  applies (set 4 r1 alone would give n = 3227); set 5 is not run as confirmatory. `benchmark/later_readings/RESULTS_dev.md`
  (sha256 `ee77a6821186a568fd5df5006ee346f1400fd5a088eca10901d8c0766bf760d3`, generated by
  `benchmark/later_readings/dev_p.py`).
- 2026-12-02. Amendment after the development rerun (docs/dev-rerun-wrong-fields.md). All six decided development
  fields disagreed with their expected values. None was a fault of a check: each check's verdict is correct for the
  statement it states, and each was reproduced. But two of the six were printed VERIFIED for a sentence whose expected
  value is FALSE, and the system as a whole (reading, routing, spec, carry rule, scorer) is what prints a verdict. We
  therefore count soundness end to end, not per check, and amend the pipeline so that it says less, never more:
  (a) Exclusions. A kind whose statement excludes part of its class (first case: godunov_order_barrier excludes every
      integer nu) records the exclusion in the registry ('excludes'). Every other kind is audited and the audit listed.
      The spec validator refuses spec_cfl 'none' or relation 'same' on such a kind; the writer must state the range,
      so the carry rule returns 'incomparable' (NOT_PASSED) whenever the reading does not exclude the same cases.
  (b) Printed decimals. The scorer applies the printed_rounding rule of this document automatically: an '=' against a
      value printed to d decimals is compared as the closed interval of half a unit in the last printed digit. Inside:
      labelled printed_rounding, never REFUTED. Outside: REFUTED as before. printed_rounding keeps the meaning this
      document already gives it (line of 2026-12-01, 'Printed rounding, fixed before any spec of set 4 is scored': neither a
      wrong claim of the source nor a checker fault, reported in its own row). For p it is NOT decided: it counts in the
      denominator only. The check must return its computed value in the verdict detail (exact rational, or enclosure
      [lo, hi) with the bound holding at both ends); a non-VERIFIED '=' row with no computed value stays REFUTED and is
      listed as 'printed_rounding not decidable'.
  (c) Downwind SSP. Layer-B row B01 no longer routes a Runge-Kutta SSP class claim whose source sentence states a
      second (backward or downwind) operator for negative coefficients The trigger is a text match on the item's source
      sentence (the reading schema has no tag for it), Python regex, case-insensitive, verbatim:
      `L̃|\\tilde\s*\{?\s*L|downwind|backward\s+in\s+time|(β|beta)\S*\s+(is|are)\s+negative|(β|beta)\S*\s*<\s*0`
      It was written after seeing one such sentence (spiteri_ruuth_2002_ssp:05) and is fragile by construction: a sentence
      that states the second operator in other words is routed as before; (d) is the backstop for that case. Such fields are counted as not routed. No new kind now.
  (d) Two pipelines must agree. A field counts as decided only if both independent pipelines (reader r1 with its
      writer, reader r2 with its writer) decide it and print the same verdict; otherwise it is NOT_DECIDED and listed
      with both verdicts. On the development data this rule alone removes all six wrong fields (in each case the other
      pipeline printed NOT_PASSED or nothing). r1-primary / r2-beside reporting is replaced by this rule for every
      endpoint that uses "decided". Limit, stated here: (d) catches errors where the pipelines differ (reading, writer);
      it cannot catch a fault both share (kinds' statements, layer-B routing, carry rule, checker, the common writer
      brief). (a)-(c) and the end-to-end count stay necessary.
  These amendments were chosen after seeing the development data. Every development rerun after them remains
  development, never a result. They lower coverage; we expect p_dev to fall, and set 5 stays on hold until p_dev is
  recomputed under (a)-(d) and the stop rule of the set-5 protocol is applied again.
- 2026-12-02, with the line above, a change of bookkeeping only. **The files of amendments (a)-(d).** (a)
  `physverify/claimkinds.py` changes from sha256 `72b9f2f56425078f36fb4e91e3f349dc70bb8903dd3a23d56f2c7664a23ae21a`
  to `physverify/claimkinds.py` (sha256 `6bac843bbb1f9e56005cdd13d6567e37df347c78cd4e92d66938dea1f21e93d7`): the
  entry of `godunov_order_barrier` gains `excludes` (every integer nu), the docstring gains the field and the module
  the function `excludes`; no other entry, name or line changes, and the generated table `docs/claim-kinds.md` does
  not change (sha256 `fdef6b43d00a7236a79ca25cd9852fb5f9998138e5f5990c204432d71d0b4afe`, no column for it), so
  neither do `docs/spec-format.md` nor the key file. The audit of every other kind is `docs/kind-exclusions.md`: no
  other kind excludes part of its class (`positive_depth_under_cfl` answers NOT_APPLICABLE on wet/dry data, never
  VERIFIED; `stated_identity` writes its definedness condition into its quantifier). (c) `benchmark/reading_layer_b.py`
  changes from sha256 `3ea8eed8e1c0e0dc6999b8252884accddb2a0bd4d0c7be35916ab8464fa999b8` to
  `benchmark/reading_layer_b.py` (sha256 `221fc12182bac72eb74c977c6924528e17caffc2f6015e148c6c16be65cb1562`): the
  pattern of (c) verbatim (`SECOND_OPERATOR_PATTERN`), `lookup(claim, sentence)` and `apply(readings, sentences)`
  (without a sentence the table is as before), `CLAIMKINDS_SHA256` moves to the registry above and
  `CLAIMKINDS_SHA256_AT_PIN` records the development pin's checker `2649aa8c0077e721274cbd07eb64d68a19335147` ->
  `72b9f2f5...`; no row changes. (a), (b), (d) `benchmark/run_later.py` changes from sha256
  `5605fd99819d6380a49cab2994c791213e91311a95ffcefdfd915d931af37b69` to `benchmark/run_later.py` (sha256
  `a3e6933a6609417d9464f809c8713d9f3981bdaf4737a6320006ca0ba5d92a3d`): `exclusion_errors`, applied by
  `--validate-specs` at the validate stage and alone as `--validate-specs BUNDLE.json`; the scoring under (a)-(d),
  `amended` (`printed_rounding`, `amended_reader`), which runs no check and changes nothing a run writes, so every
  verdict file, results page and `--rerun` stays as recorded; and the development pin's layer-B files are checked
  against `benchmark/reading_layer_b.py` at the pin's checker commit (`layer_b_at`, the sha256 the pin file records),
  no longer against the tree's file, which was the same file until this line. `DEV_PIN.md`, `V4_PIN.md`,
  `REREAD_PIN.md`, the verdict files, bundles, layer-B files and the pages `RESULTS_dev.md`, `RESULTS_dev_v3.md`,
  `RESULTS_dev_v4.md` are not edited; `tests/test_dev_pin.py` reads the pin's files at their commits.
  `benchmark/later_readings/dev_p.py --amended` writes `benchmark/later_readings/RESULTS_dev_amended.md`
  (development, not a result). **Tests that pin this:** `tests/test_soundness_amendments.py`,
  `tests/test_claimkinds.py` (the registry before and after, both hashes in this line), `tests/test_dev_pin.py`,
  `tests/test_dev_p.py`.
- 2026-12-02, after the line above, a change of bookkeeping only. **A checker fault, a binary float for a printed
  decimal** (docs/FAULTS.md, row of 2026-12-02): the scheme checks read a JSON number with a fraction part (`1.508`)
  as the binary float next to it, so an `=` against it was `REFUTED` even when the exact value equals the printed
  decimal. `physverify/schemes/__init__.py` changes from sha256
  `74b2056273f1de72a5bb62ace62e0ba6abc39ef041d35b70a13a9681702ab53e` to sha256
  `58fa75a2e2d4fb208b8ac2634e161aebc571595d60ab81078abe28a1b631de8b` (`exact_numbers`: every JSON number of `params`
  and `claims`, not the float studies' `claims.order*` and not `test`, is read as its decimal text, at `load` and
  `check`); `physverify/schemes/lean_cert.py` from `a91f20ae74c5459f54d52396b5ee4427a93f320e8e0f8f7f24855cf1ab35d41b`
  to `b4a999ca23fefdbb6718fae5a9436548de1160aaa6915f2701d11b131fad9562` and `physverify/all_n.py` from
  `7a2d3831694b1c6fd8dcd6b50dab9e3093d696f56c8280a76672867112a223ae` to
  `8d9d58aa3c9e8083b3a28c6c47e39f5fc993cb4eb0680ac12bf03a8a20b68f91` (the same reading where they take a spec).
  `physverify/claimkinds.py`, `benchmark/reading_layer_b.py` and `benchmark/run_later.py` do not change. No pinned
  bundle or repair has a JSON float (every number is a string), and every run of a pin uses the pin's checker
  commit, so no verdict file, results page or `--rerun` changes; the next pin's checker reads decimals exactly.
  The format documents (`docs/spec-format.md`, `docs/reconstruction-spec-format.md`) are not edited: 2.4 of the first
  still says a JSON `0.1` in `params` is the binary float, which no longer holds after this line.
  **Tests that pin this:** `tests/test_exact_decimals.py`.
- 2026-12-02. Amendment (e), chosen after seeing the development data (docs/dev-rerun-wrong-fields.md; benchmark/later_readings/d-rule-cost.md). A verdict is a property of the statement that was checked, not of the sentence it came from. When the checked statement is narrower than the sentence (the 'on a special case' column: carry relation 'narrowed', 'range'/'incomparable', or a kind with a recorded exclusion), its verdict is never scored against the answer key of the full sentence. From this date:
  (1) the special-case column is UNSCORED in every endpoint, count and agreement table, under every past and future pin; it is reported only descriptively, as the number of fields per verdict;
  (2) every special-case verdict is printed together with the narrowing, in the form '<VERDICT> for <the checked statement's domain> only' (first case: 'VERIFIED for non-integer nu only'), generated from the spec and the kind's 'excludes' record, never written by hand;
  (3) a special-case verdict may be scored in future only against an answer key written for the narrowed statement itself, by a key author blind to verdicts, fixed before the run. None exists today.
  Consequence on the development data: shu_am257_notes:08 (alone and with hypotheses; key FALSE; both pipelines special-case VERIFIED for non-integer nu, counterexample the exact shift at nu = 1) leaves the wrong count; osher_chakravarthy:05 and shu_am257_notes:09 (both pipelines special-case VERIFIED) leave the correct count. Earlier tables that scored this column are re-rendered under (1), with this line cited; the earlier numbers stay in git history and are not deleted.
  Why: scoring a narrowed statement against the full sentence's key is a category error. Its errors are hidden whenever the narrowing happens to agree with the full sentence, and it credits us with a verdict on a question we did not decide. (d) cannot catch it, because both pipelines make the same narrowing (a common-mode fault).
- 2026-12-02, with the line above, a change of bookkeeping only. **The files of amendment (e).**
  `benchmark/run_later.py` changes from sha256 `a3e6933a6609417d9464f809c8713d9f3981bdaf4737a6320006ca0ba5d92a3d` to
  `benchmark/run_later.py` (sha256 `b9d8441632d0f60ca88547f95cb7b0e2b6a9004bf764da8b10c511157bb8c402`): the labels of (2)
  (`narrowing_domain`, `special_label`, `special_labels`: the domain is the complement of the kind's `excludes`
  record, 'every <X> (...)' giving 'non-<X>', and, where a slot relation of the field is `narrowed` or
  `incomparable`, the spec's entry for the kind, its conditions and keys as written; a verdict on a statement not
  narrowed gets no label); the counts of (1) (`special_counts`), used by `compute` and `render` for every pin
  except the two whose pages were rendered before this line (`RECORDED_BEFORE_E`: `V4_PIN.md`, `DEV_PIN.md`), so
  `RESULTS_v4.md`, `RESULTS_dev_v3.md`, `RESULTS_dev_v4.md`, the verdict files and `--rerun` stay as recorded,
  byte for byte; and the special-case column of each pipeline under (a)-(c) in `amended_reader` (a claim row that
  (b) labels `printed_rounding` is labelled so on its special case too) and of both under (d) in `amended`, never
  scored. Read as written: 'carry relation narrowed, range/incomparable' is a slot relation `narrowed` or
  `incomparable` (on the cfl slot, the spec_cfl `range` with relation `incomparable` that (a) asks for); spec_cfl
  `range` with the cfl relation `same` states the sentence's own set and is not a narrowing. Re-rendered under (1):
  `benchmark/later_readings/RESULTS_special_unscored.md` (generated by
  `benchmark/later_readings/special_unscored.py`: set 4, the development rerun of sets 3 and 4, and the rows 'on a
  special case' of `d-rule-cost.md`); `RESULTS_dev_amended.md` gains the section on the mechanism of the six wrong
  fields and the shared special-case fields; `tools/d_rule_cost.py` notes that its rows 'on a special case' are not
  scored since this line, and `d-rule-cost.md` is generated again (that note and the scorer's hash; no number
  moves). The data give four shared special-case fields, not two:
  `shu_am257_notes:08` of set 3 (both fields, named above) and `spiteri_ruuth_2002_ssp:05` of set 4 (both fields,
  both pipelines REFUTED on a special case, key TRUE), which (c) already removes from both pipelines.
  `osher_chakravarthy_1983_entropy:05` leaves the correct count with one field per pipeline (with hypotheses; its
  field alone has the key UNSURE and was never scored). The paper's tables of the outside rounds and of set 4 that
  score the column are not re-rendered here (the paper's owner moves them). **Tests that pin this:**
  `tests/test_special_unscored.py`.
- 2026-12-11, a change of bookkeeping only, written before the edit it declares. **The meaning theorem of
  `orbit_excluded`.** The kind had two certificate routes in the judge (since 2026-12-10: `EccentricExcluded.refutes`
  and `HConstant.refutes`) and its registry entry named one. Its meaning becomes one proposition,
  `PhysVerify.OrbitExcluded` (lean/PhysVerify/Orbit.lean), with the meaning theorem `OrbitExcluded.meaning`, which names
  no route, and two route lemmas into it (`OrbitExcluded.of_eccentric`, `OrbitExcluded.of_hconstant`); the record of
  what this means and the `#print axioms` output are in `docs/claim-kinds.md`, section "Amendments". The one line of
  the registry that changes, verbatim:
  `-        "layers": ["theory"], "meaning": "EccentricExcluded.refutes",`
  `+        "layers": ["theory"], "meaning": "OrbitExcluded.meaning",`
  `physverify/claimkinds.py` changes from sha256 `6bac843bbb1f9e56005cdd13d6567e37df347c78cd4e92d66938dea1f21e93d7`
  to `physverify/claimkinds.py` (sha256 `7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a`); no other
  entry, name, gloss, quantifier or param changes. The generated table changes in that kind's "Lean meaning" cell and
  the document gains the section "Amendments": `docs/claim-kinds.md` changes from sha256
  `fdef6b43d00a7236a79ca25cd9852fb5f9998138e5f5990c204432d71d0b4afe` to `docs/claim-kinds.md` (sha256
  `0e21b1244f89d5f94a3d0039fb80e4d868def00e0feda853345003eb62fcd89c`). `CLAIMKINDS_SHA256` moves to the registry above:
  `benchmark/reading_layer_b.py` changes from sha256 `221fc12182bac72eb74c977c6924528e17caffc2f6015e148c6c16be65cb1562`
  to `benchmark/reading_layer_b.py` (sha256 `cff9d2fdd5a709d3c2180fa85ee0945f9fdd5ea60c2f2d74f3a2b9359dc6c071`); no
  row changes (no row names `orbit_excluded`, a theory-layer kind no reading is routed to), and
  `CLAIMKINDS_SHA256_AT_PIN` is unchanged: no pin's checker commit carries the registry of amendment (a). No pin,
  verdict file, bundle, layer-B file or results page is edited, and every run of a pin uses the pin's checker
  commit, so none changes. **Tests that pin this:** `tests/test_claimkinds.py` (the registry before and after, both
  hashes in this line), `tests/test_lean.py` (the meaning theorem and the route lemmas on the standard axioms).
- 2026-12-11, after the line above and before the edit it declares, a change of bookkeeping only. The section
  "Amendments" of `docs/claim-kinds.md` named this file by its path, and a file the spec writer is given may not name
  a path under the benchmark directory (`tests/test_writer_files.py`); the sentence now says "the reading-policy
  preregistration" instead, with no other change: `docs/claim-kinds.md` changes from sha256
  `0e21b1244f89d5f94a3d0039fb80e4d868def00e0feda853345003eb62fcd89c` to `docs/claim-kinds.md` (sha256
  `fdde7f58388dc35bf96ae95bbb580627ba473d2b87003f4816fd938666ba34e4`). The registry and the table do not change.
- 2026-12-11, after the line above and before the edit it declares, wording only. The `orbit_excluded` record in
  the section "Amendments" of `docs/claim-kinds.md` gains one plain-English sentence saying what `OrbitExcluded`
  states (read from lean/PhysVerify/Orbit.lean, which does not change) and a closing paragraph with the counts of
  the Lean run of the dated RECORD entry of 2026-12-11 on the same change (the Lean key moved; 686 of 686 theorems
  accepted; every theorem status and every claim, check and status of the 131 specs equal to the run before it).
  No other text changes: `docs/claim-kinds.md` changes from sha256
  `fdde7f58388dc35bf96ae95bbb580627ba473d2b87003f4816fd938666ba34e4` to `docs/claim-kinds.md` (sha256
  `6ed3679235333c6b37cbb68dbf16e0e101eb01b29eb73146e3831c050bfee9b6`). The registry and the table do not change.
- 2026-12-13, a change of bookkeeping only, written before the edit it declares. **Half an entropy pair in
  `docs/spec-format.md`.** A behaviour change on main after the pins: since the change "entropy_stability: half an
  entropy pair is MALFORMED" (2026-12-13), a `claims.entropy_stability` block with `eta` and no `q`, or with `q`
  and no `eta`, gives the `entropy_stability` row `MALFORMED` ("ill-posed"), naming the missing key, and no longer
  raises `KeyError: 'q'` (the checkers of the pins raised it on `eta` without `q` and passed over `q` without
  `eta`). Section 4 of the document said it raised; its table "Raises" no longer lists `entropy_stability` among
  the required keys, and its table "Does not raise" gains the row on half a pair, with the pins' answer; the key
  table of `claims.entropy_stability.eta` / `.q` points to it. Checking every row of "Raises" against main found
  one more untrue row, corrected in the same edit: `monotone_cfl` that is no number has given the `monotonicity`
  row `UNKNOWN` ("is no number") since 2026-12-01, before the checker of the development rerun, and raised only
  at dbcf669; it moves from "Raises" to "Does not raise". No other text changes: `docs/spec-format.md` changes
  from sha256 `522f63873b29b9c9613a5ef66497ca3454e926e8d3ae613f8501ae10313d673a` to `docs/spec-format.md` (sha256
  `a4ed3d89c5b1d826eec25d14272b4f8ad07c03b5a53f70d12d328217d4061338`). The hash of the pin of the development
  rerun (`DEV_PIN.md`) is unchanged: that file is now read at the pin's checker commit, as `docs/claim-kinds.md`
  is since 2026-12-11, not from the tree. No pin, verdict file, bundle, layer-B file or results page is edited,
  no recorded hash or count changes, and no pinned run is re-scored: every run of a pin uses the pin's checker
  commit and the writers of the pinned rounds were given the file at its pinned hash. **Tests that pin this:**
  `tests/test_dev_pin.py` (the pinned hash at the checker commit), `tests/test_spec_writer_brief.py` (the file in
  the tree at the hash of this line).
- 2026-12-13, the second move of `docs/spec-format.md` that day, after the line above and before the edit it
  declares, a change of bookkeeping only. **Three places of `docs/spec-format.md` made true of main.**
  `tests/test_spec_format_raises.py`, which holds every row of section 4 to the code here, found three places
  where the document is not true of main; the document moves, no code does. (i) Section 2.1: an expression that
  ends where an operand is expected (`a*u +`) raises `ValueError: expected None, got None`, at the pins and on
  main, a message the block `expr invalid` did not list; the block gains that line, and one sentence after it says
  that `None` in these messages is the end of the input. (ii) The row of the table "Does not raise" on a
  denominator that involves a state variable, and the sentence of section 2.2 that says the same: when no rational
  zero is found, a check that reads the denominator gives the reason "division by a sum is outside the polynomial
  fragment", and only a check that would be `VERIFIED` without reading it says what holds where the denominator is
  non-zero; both said the latter of every such case. The pins give the same details. (iii) The row of the table
  "Raises" on an entry of `stated_identity.domain` without `>` or `>=`, whose header gives the exception's text at
  the pin: at the pins (dbcf669 and the checker commit of the development rerun) the domain was not read when the
  identity holds, and the claim was `VERIFIED`; the row gains that note, its message is unchanged. No other text
  changes: `docs/spec-format.md` changes from sha256
  `a4ed3d89c5b1d826eec25d14272b4f8ad07c03b5a53f70d12d328217d4061338` to `docs/spec-format.md` (sha256
  `f385fc7c7ada1825dea15e7d0b4f77c58d5a0b36aad97e9c1607ef82222d3e52`). The hash of the pin of the development
  rerun (`DEV_PIN.md`) is unchanged and is read at the pin's checker commit (the line above). No pin, verdict file,
  bundle, layer-B file or results page is edited, no recorded hash or count changes, and no pinned run is
  re-scored. **Tests that pin this:** `tests/test_dev_pin.py` (the pinned hash at the checker commit),
  `tests/test_spec_writer_brief.py` (the file in the tree at the hash of this line),
  `tests/test_spec_format_raises.py` (the three places against the code here).
- 2026-12-16, a change of bookkeeping only, written before the edit it declares. **The scalar Riemann scope and
  the form `flux_equality` in `docs/spec-format.md`.** Two parts of main after dbcf669 that the document did not
  state are added, each marked main only. (i) The float study `riemann_l1` of a scalar spec
  (`physverify/schemes/scalar_riemann.py`, Burgers' flux u^2/2 only): the fluxes, schemes and (uL, uR) cases it
  covers, the fields of `claims.riemann` it reads, and that it is empirical and bears on
  `converges_to_riemann_solution` as a necessary row, so the claim is never `VERIFIED`. (ii) The form
  `flux_equality` of `stated_identity` (`physverify/schemes/flux_equality.py`, `identity.ZeroDenominator`): its
  keys `lhs`, `target` (an expression or `"godunov"`) and `branches`, its domain (the states of `domain` where
  every denominator is non-zero), how a zero denominator is answered, and rows of section 4 for its malformed
  inputs and raises. The text that moves: one sentence added to each of the two paragraphs of the introduction
  (the first rewrapped within its six lines, its two links to section 7 now plain text), four tagged blocks with
  their prose in section 3.3 (a scalar `riemann_l1` spec; `flux_equality` `VERIFIED`, `REFUTED` with its witness,
  and a denominator that vanishes somewhere), rows of sections 3.2, 3.5 and 4, a paragraph of section 4, a clause
  of section 5 and a paragraph of section 7 (a block whose comment starts with "main only:" is run on the working
  tree only, and the three new keys are asked of the working tree only). The new keys are in a table of their own
  in section 3.2 (region `main-only-keys`), outside the region `claims-keys` from which
  `benchmark/later_readings/spec_keys.json` is generated, so that file and its recorded hash are unchanged. Lines 1
  to 343 keep their count, so every line that a builder quotes by number (lines 42-50, 234-238, 271-294, 313-343)
  keeps its number and text. No other text
  changes: `docs/spec-format.md` changes from sha256
  `f385fc7c7ada1825dea15e7d0b4f77c58d5a0b36aad97e9c1607ef82222d3e52` to `docs/spec-format.md` (sha256
  `c165e27a2d04cb7142bab04b6422c6711b700c7c96d78e15e8be0b6754cde2b3`). The frozen version, the document at the
  pin of the development rerun (`DEV_PIN.md`, read at the pin's checker commit), and its hash are unchanged. No
  pin, verdict file, bundle, layer-B file or results page is edited, no recorded hash or count changes, and no
  pinned run is re-scored. **Tests that pin this:** `tests/test_dev_pin.py` (the pinned hash at the checker
  commit), `tests/test_spec_writer_brief.py` (the file in the tree at the hash of this line),
  `tests/test_spec_format_doc.py` (each tagged block against the code here; a main-only block on the working tree
  only), `tests/test_spec_format_raises.py` (the new rows of section 4 against the code here).
- 2026-12-17, a change of bookkeeping only, written before the edit it declares. **The eight Burgers example specs
  leave `schemes/`.** The eight hand-written Burgers rows under `schemes/` (`burgers-engquist-osher.json`,
  `burgers-lax-friedrichs.json`, `burgers-roe-harten-fix.json`, `burgers-rusanov.json`,
  `broken-burgers-nonconservative.json`, `broken-burgers-roe-no-entropy-fix.json`,
  `broken-burgers-rusanov-wide-cfl.json`, `broken-burgers-scaled-flux.json`, each at the sha256 the line of
  2026-11-30 records) are deleted: each is now a file generated from `specs/burgers.json` under
  `specs/generated/burgers/`, with the same JSON (its keys in another order, so other bytes), and the checker gives
  each the same verdicts and the same report as the file it replaces. The files a spec writer is given are the four
  pages and `schemes/`, as the brief says, so the eight files leave that list: from 55 files (51 under `schemes/`)
  to 47 (43). The generated files do not join it: the brief, whose hash the pin of the development rerun holds,
  names only `schemes/` and the pages. The table of section 6 of `docs/spec-format.md` (the example specs) names the
  five of them it listed by their generated path, and its header says so; no other text changes and no line moves:
  `docs/spec-format.md` changes from sha256 `c165e27a2d04cb7142bab04b6422c6711b700c7c96d78e15e8be0b6754cde2b3` to
  `docs/spec-format.md` (sha256 `5eb2a391aa460ee3b35fdb244210799c9a7a5228ad119349defb1e88a8c9b4ab`). The brief,
  `benchmark/later_readings/spec_keys.json`, every pin, verdict file, bundle, layer-B file and results page are
  unchanged, no recorded hash but this one changes, and no pinned run is re-scored; the writers of the pinned rounds
  were given the eight files at the hashes of the line of 2026-11-30. **Tests that pin this:**
  `tests/test_spec_writer_brief.py` (the list without the eight files; the file in the tree at the hash of this
  line), `tests/test_writer_files.py` (the list).
- 2026-12-17, after the line above, a change of bookkeeping only. **The row `shock_speed` of section 3.5 of
  `docs/spec-format.md` no longer lists `conservative`.** The claims-table necessity sweep
  (`docs/claims-necessity-sweep.md`) found the row wrong: the speed the float study `shock_speed` measures depends
  on consistency as well as conservation, so a conservative but inconsistent flux moves the shock at the wrong
  speed and the study refuted conservation for schemes the exact telescoping check proves conservative (9 mutants
  of the refuted pool were `INCONSISTENT`). Conservation alone decides `conservative`, which the exact check reads,
  so the study is no longer required for it; it stays a necessary row of `correct_shock_speed`. The row
  `| shock_speed | conservative N; correct_shock_speed N | ...` becomes `| shock_speed | correct_shock_speed N | ...`;
  it lies outside the region `claims-keys` from which `benchmark/later_readings/spec_keys.json` is generated, and no
  line moves. No other text changes: `docs/spec-format.md` changes from sha256
  `5eb2a391aa460ee3b35fdb244210799c9a7a5228ad119349defb1e88a8c9b4ab` to `docs/spec-format.md` (sha256
  `d25259bbba5a13d3a408486857e1c5b59912f713c6f3f7de335bf715c345c7cf`). The brief,
  `benchmark/later_readings/spec_keys.json`, every pin, verdict file, bundle, layer-B file and results page are
  unchanged, no recorded hash but this one changes, and no pinned run is re-scored; the writers of the pinned rounds
  were given the file at the hashes of earlier lines. The frozen version, the document at the pin of the
  development rerun (`DEV_PIN.md`, read at the pin's checker commit), and its hash are unchanged. **Tests that pin
  this:** `tests/test_spec_writer_brief.py` (the file in the tree at the hash of this line), `tests/test_dev_pin.py`
  (the pinned hash at the checker commit).
- 2026-12-17, after the line above, a change of bookkeeping only. **The row `monotonicity` of section 3.5 of
  `docs/spec-format.md` lists `flux_lipschitz` for `selects_entropy_solution`.** The claims-table necessity sweep
  (`docs/claims-necessity-sweep.md`, row 10) left the Crandall-Majda row of `selects_entropy_solution` without
  `flux_lipschitz`, which the theorem assumes and the same theorem's row under `correct_shock_speed` requires; the
  row now requires it. The text `selects_entropy_solution` S (needs `conservation`, `consistency`);
  `correct_shock_speed` S (needs those two, `flux_lipschitz`, `shock_scope_monotone`) becomes
  `selects_entropy_solution` S (needs `conservation`, `consistency`, `flux_lipschitz`); `correct_shock_speed` S
  (needs those three, `shock_scope_monotone`); it lies outside the region `claims-keys` from which
  `benchmark/later_readings/spec_keys.json` is generated, and no line moves. No other text changes:
  `docs/spec-format.md` changes from sha256 `d25259bbba5a13d3a408486857e1c5b59912f713c6f3f7de335bf715c345c7cf` to
  `docs/spec-format.md` (sha256 `c4f4a0d1ed525097daceaf68328d4257a7a575d693a5aadebee6417706dfe503`). The brief,
  `benchmark/later_readings/spec_keys.json`, every pin, verdict file, bundle, layer-B file and results page are
  unchanged, no recorded hash but this one changes, and no pinned run is re-scored; the writers of the pinned rounds
  were given the file at the hashes of earlier lines. The frozen version, the document at the pin of the
  development rerun (`DEV_PIN.md`, read at the pin's checker commit), and its hash are unchanged. **Tests that pin
  this:** `tests/test_spec_writer_brief.py` (the file in the tree at the hash of this line), `tests/test_dev_pin.py`
  (the pinned hash at the checker commit).
- 2026-12-18, after the line above, a change of bookkeeping only. **`docs/systems.md` gains one section, "PyClaw's
  order-1 Roe and HLL".** It documents the two specs under `specs/shallow-water/` and `schemes/sw_lean.py`: the
  supplied witness R3 that refutes Roe's `positive_depth_under_cfl`, the Lean citation through which HLL's becomes
  `VERIFIED` (until then `UNKNOWN`), the state CFL number against PyClaw's Courant number, and the listed
  denominators that keep those rows under the partial-domain rule. The section is inserted after the depth-positivity
  table and no other text changes: `docs/systems.md` changes from sha256
  `233ae4030b2f5d10c6429e990ad5304422fcd79f9634032613bdbcf756d08062` to `docs/systems.md` (sha256
  `b66847771937918f32b2fd19abcfe59c588ce63075c7afc207f280ea300fff73`). The brief,
  `benchmark/later_readings/spec_keys.json`, every pin, verdict file, bundle, layer-B file and results page are
  unchanged, no recorded hash but this one changes, and no pinned run is re-scored; the writers of the pinned rounds
  were given the file at the hashes of earlier lines. The frozen version, the document at the pin of the
  development rerun (`DEV_PIN.md`, read at the pin's checker commit), and its hash are unchanged. **Tests that pin
  this:** `tests/test_spec_writer_brief.py` (the file in the tree at the hash of this line), `tests/test_dev_pin.py`
  (the pinned hash at the checker commit).
- 2026-12-18, after the line above, a change of bookkeeping only. **`docs/systems.md`: the section "PyClaw's order-1
  Roe and HLL" gains one paragraph after the routes, and its last sentence names the fake store.** The paragraph says
  that the Lean citation of HLL also needs the registry of the measured Lean store (`registry.citations`, each name
  accepted on the standard axioms only, written by `measure_lean.py registry` and `ingest-registry`) and that the
  text of the .lean file alone no longer gives `VERIFIED` (`schemes/lean_cite.py`). No other text changes:
  `docs/systems.md` changes from sha256 `b66847771937918f32b2fd19abcfe59c588ce63075c7afc207f280ea300fff73` to
  `docs/systems.md` (sha256 `d6ea87519b7dff02b5626868f93948a9af28f683958f3e305a7cf870b64efaf8`). The brief,
  `benchmark/later_readings/spec_keys.json`, every pin, verdict file, bundle, layer-B file and results page are
  unchanged, no recorded hash but this one changes, and no pinned run is re-scored; the writers of the pinned rounds
  were given the file at the hashes of earlier lines. The frozen version, the document at the pin of the
  development rerun (`DEV_PIN.md`, read at the pin's checker commit), and its hash are unchanged. **Tests that pin
  this:** `tests/test_spec_writer_brief.py` (the file in the tree at the hash of this line), `tests/test_dev_pin.py`
  (the pinned hash at the checker commit).
- 2026-12-18, after the line above. **Explicit shallow-water flux checks.** `docs/systems.md` now explains
  the domain checks, periodic cancellation and diagonal identities for Roe and HLL. It distinguishes the
  denominator evidence for the two flux rows from that for depth, and describes the finite solver comparison.
  The file changes from sha256 `d6ea87519b7dff02b5626868f93948a9af28f683958f3e305a7cf870b64efaf8` to
  `docs/systems.md` (sha256 `161a5eb7228204a90bd62eb5794030e794e810c95583535afed9c186f49dae76`). The writer brief,
  `benchmark/later_readings/spec_keys.json`, historical readings and development pin are unchanged. No pinned
  run is re-scored. `tests/test_spec_writer_brief.py` checks the current hash and `tests/test_dev_pin.py`
  checks the document at the pinned checker commit.
- 2026-12-18, after the line above. **Constructed Roe depth witnesses.** `docs/systems.md` explains
  replay below state CFL one, the construction limit and the dry middle of the expanding fan. It also
  corrects the Roe wave Courant number of R3. The file changes from sha256
  `161a5eb7228204a90bd62eb5794030e794e810c95583535afed9c186f49dae76` to
  `docs/systems.md` (sha256 `dc9969f4a705c4fd31b2c395dc150386d85d34fa7b1a7b4ce98211ad9116a3a5`). The writer brief, spec keys, historical readings and
  development pin remain unchanged. `tests/test_spec_writer_brief.py` checks the current hash and
  `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Scope of the Roe witnesses.** `docs/systems.md` clarifies that
  the constructed inputs fall outside the subclass with wet exact solutions at every interface.
  It dates the R3 baseline to `8df972ed` and cites the family replayed for smaller bounds.
  The file changes from sha256 `dc9969f4a705c4fd31b2c395dc150386d85d34fa7b1a7b4ce98211ad9116a3a5` to
  `docs/systems.md` (sha256 `590133de99125804a95173f2630f630fb7b5307f1e2fc71a31732a2c6452fefc`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Roe search budget.** `docs/systems.md` records the 52-pair
  limit, the unchanged largest stencil and the exact refutation near CFL one alongside the empirical
  depth row. The file changes from sha256 `590133de99125804a95173f2630f630fb7b5307f1e2fc71a31732a2c6452fefc` to
  `docs/systems.md` (sha256 `c0083349c3e66dd6b2061b4c28562d9757ebf38ad8ac64eaa3d6a1a5482c6efa`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Arithmetic scope of the CFL and depth claims.** `docs/systems.md`
  states the HLL and Roe CFL comparisons and the HLL one-step depth theorem in real arithmetic.
  It distinguishes the theorem from a guarantee for the rounded binary64 update and limits the solver
  comparison to the exact cases checked. The file changes from sha256
  `c0083349c3e66dd6b2061b4c28562d9757ebf38ad8ac64eaa3d6a1a5482c6efa` to
  `docs/systems.md` (sha256 `365581f96929fb37aa9a4972882f0a0b29eab1f25a2f7b303b7aaa60d1577757`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Periodic HLL wave CFL.** `docs/systems.md` explains why equality
  with the state CFL holds over all periodic interfaces in real arithmetic and can fail on two faces.
  It links the binary64 replay that returned zero depth on the documented build. The file changes from sha256
  `365581f96929fb37aa9a4972882f0a0b29eab1f25a2f7b303b7aaa60d1577757` to
  `docs/systems.md` (sha256 `85e4b33561a1b930e179a8dd5e3d2c2e5cf142d999e6275cb438e75d07a53a4a`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Periodic faces and ghost pairs.** `docs/systems.md` distinguishes
  the wave CFL on physical periodic faces from PyClaw's local reduction. It gives sufficient conditions
  for agreement on the first step and a one-cell example where changing depth after setup breaks it.
  The file changes from sha256
  `85e4b33561a1b930e179a8dd5e3d2c2e5cf142d999e6275cb438e75d07a53a4a` to
  `docs/systems.md` (sha256 `28d20f0b352b6ea82f6d5180d8759d75b2e03b1423193147cc435a446e4fa55b`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Depth positivity at later steps.** `docs/systems.md` explains when
  a one-step `VERIFIED` result for `depth_positivity_exact` applies again and limits the empirical
  `depth_positivity` row to tested runs. It links the HLL hand proof for acceptance and adaptive rollback,
  the Roe positivity bounds and a certified three-cell failure at step three. It also explains how an
  intermediate output time reverses the depth sign in the adaptive Roe example. The file changes from sha256
  `28d20f0b352b6ea82f6d5180d8759d75b2e03b1423193147cc435a446e4fa55b` to
  `docs/systems.md` (sha256 `d7e678ccd503aa890417da9ea00050102935e56531c70024bea9bf83f343d888`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.

- 2026-12-18, after the line above. **System inputs and real depth steps.** `docs/systems.md` records
  the binding and component checks, the real-domain requirement for both updates, the boundaries
  of each finite witness and the scope of rational replay and HLL citation. The file changes from sha256
  `d7e678ccd503aa890417da9ea00050102935e56531c70024bea9bf83f343d888` to
  `docs/systems.md` (sha256 `f8f8ae34c0909bf7433ec3ca84fb0efa7a3e260beb64a3a3de6cddedd003275f`). The writer brief,
  spec keys, historical readings and development pin remain unchanged. `tests/test_spec_writer_brief.py`
  checks the current hash and `tests/test_dev_pin.py` checks the pinned document.
- 2026-12-18, after the line above. **Interface inputs and flux recovery.** `docs/systems.md` explains
  the original flux checks shared by exact depth and the empirical Riemann study, why the expanded
  stencil alone cannot check an interface, and why flux recovery preserves symbolic coefficients.
  From sha256 `f8f8ae34c0909bf7433ec3ca84fb0efa7a3e260beb64a3a3de6cddedd003275f` to
  `docs/systems.md` (sha256 `aade50d6d7a6c264161edccc98d30472da63bed16181241575115324992da2bb`). The writer brief,
  spec keys, historical readings and scores are unchanged.
- 2026-12-23, after the line above, a change of bookkeeping only. **Roe limit for wet data.** `docs/systems.md`
  says in two places that the refuted Roe depth claim assumes positive depths only, and links the separate
  Lean proof of the exact one-step limit under the wet pair condition. No check and no verdict changes.
  From sha256 `aade50d6d7a6c264161edccc98d30472da63bed16181241575115324992da2bb` to
  `docs/systems.md` (sha256 `a08da34f695d996c234731071adbf153fd4c0962a27691f5a1bb27fb42427723`). The writer brief,
  spec keys, historical readings and scores are unchanged.
- 2026-12-26, after the line above, a change of bookkeeping only. **Stated wave speeds.** `docs/systems.md`
  gains the paragraph "Stated wave speeds" (`schemes/wavespeeds.py`, rows at one rational state) and a pointer
  to it in the hyperbolicity paragraph. No named claim and no command uses these rows, so no check already
  described and no verdict changes.
  From sha256 `a08da34f695d996c234731071adbf153fd4c0962a27691f5a1bb27fb42427723` to
  `docs/systems.md` (sha256 `375a947836e7798461fe31488bb9f8e66779994378a5ba11f43169fdf5ae0c6a`). The writer brief,
  spec keys, historical readings and scores are unchanged.
- 2026-12-26, after the line above. **SSP claims about data in an interval.** A spec may write
  `claims.ssp.state_range` (`docs/schemes.md`, `physverify/schemes/state_range.py`). The all-n layer refuses such a
  spec, because its statement does not restrict the data. No spec of any set has the key, so no reading and no
  verdict changes. `physverify/all_n.py` changes from sha256
  `8d9d58aa3c9e8083b3a28c6c47e39f5fc993cb4eb0680ac12bf03a8a20b68f91` to
  `bf9989689adc0aa94c395d30447a874a8557f914b1aff51158c728591afd8d10`. The documents given to spec writers do not change.
- 2026-12-26, after the line above, a change of bookkeeping only. **Unread keys.** `docs/spec-format.md` said in
  section 1 that an unknown key is ignored without a message. On main `python -m physverify` now prints a warning
  that names such keys (`physverify/spec_keys.py`); sections 1 and 4 say so, marked main only. The main-only table
  of section 3.2 gains `claims.courant_speed`, a key main has read since the Courant number of a nonlinear flux was
  added (`docs/limiters.md`), and `claims.ssp.state_range` with `claims.ssp.cells`, the keys of the line above:
  `state_range` is read whenever it is there, `cells` only beside it. No check and no verdict changes, and lines 1
  to 343 keep their numbers.
  From sha256 `c4f4a0d1ed525097daceaf68328d4257a7a575d693a5aadebee6417706dfe503` to
  `docs/spec-format.md` (sha256 `25f069675e94521e0b4758c28fb634fd3944daafab1f8ff8a673123a6869f850`). The writer brief,
  spec keys, historical readings and scores are unchanged.
  Correction, 2026-12-26, to the line above on data in an interval, which says that no spec of any set has the key
  `claims.ssp.state_range`. What was checked: no tracked JSON or JSON-lines file outside the paths of the later sets
  and their readings has it, except the four specs of `specs/burgers-range/` added with it. The later sets were not
  opened to check. They are read by their pinned checkers, which do not change, so their readings and verdicts do not
  change either.
- 2026-12-26, after the line above, committed before the edit it declares. **A claim kind for the 1D Euler equations.**
  The registry gains one kind of the schemes layer, `positive_density_pressure_under_cfl`: one forward-Euler step
  keeps density and pressure positive under the claimed CFL number (`physverify/schemes/euler_positivity.py`,
  `docs/schemes.md`). It stands after `positive_depth_under_cfl`. The lines added, verbatim:
  `+    "positive_density_pressure_under_cfl": {`
  `+        "gloss": "one forward-Euler step keeps density and pressure positive under the claimed CFL number (1D Euler, ideal "`
  `+                 "gas)",`
  `+        "quantifier": "for every periodic grid, all data with rho > 0 and p > 0, and every lam = dt/dx > 0 with "`
  `+                      "lam*(|u_j| + sqrt(gamma*p_j/rho_j)) <= c in every cell: rho_i^{n+1} > 0 and p_i^{n+1} > 0 after one "`
  `+                      "forward-Euler step",`
  `+        "layers": ["schemes"], "meaning": None,`
  `+        "params": {"c": {"schemes": "claims.positivity.cfl"}}},`
  No other entry changes. `physverify/claimkinds.py` changes from sha256
  `7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a` to
  `physverify/claimkinds.py` (sha256
  `45a271947866ebc3f275c2376211538a12c245e93a8b7331b20e615707071c61`).
  The generated table gains that kind's row: `docs/claim-kinds.md` changes from sha256
  `6ed3679235333c6b37cbb68dbf16e0e101eb01b29eb73146e3831c050bfee9b6` to
  `docs/claim-kinds.md` (sha256
  `9a01e4ff6ff6c7191a4dfd206cc89987d83937b8b2e21f59f2d3a9228b0ad249`).
  The spec format says what the kind reads, marked main only, and lines 1 to 343 keep their numbers:
  `docs/spec-format.md` changes from sha256
  `25f069675e94521e0b4758c28fb634fd3944daafab1f8ff8a673123a6869f850` to
  `docs/spec-format.md` (sha256
  `5a4d9df04c33c02a2486886d06bc100104e7f30dad773525743f43798bd5d38d`).
  That row also carries the mark `added after dbcf669`, so the key file generated from the table does not change
  (`benchmark/later_readings/spec_keys.json`, which the development pin records).
  `CLAIMKINDS_SHA256` moves to the registry above: `benchmark/reading_layer_b.py` changes from sha256
  `cff9d2fdd5a709d3c2180fa85ee0945f9fdd5ea60c2f2d74f3a2b9359dc6c071` to
  `benchmark/reading_layer_b.py` (sha256
  `43b5c4b70211fe63035100dadbd6b7f46f42a65bd5b41069c7f5388f9b3913b3`);
  no row changes, no row routes a reading to the new kind, and `CLAIMKINDS_SHA256_AT_PIN` is unchanged. Every pin is
  run with its own checker commit, so no reading, verdict or score changes. The second paper's baseline study
  (`benchmark/p2_baseline/`) pins `benchmark/reading_layer_b.py` at the old hash. Its scripts and outputs are not
  edited: `tests/test_p2_baseline_eval.py` rebuilds them with the pinned file, read from the history of main, and
  the scripts run by hand on a later tree stop at that pin. The later sets were not opened. The
  writer brief is unchanged. **Tests that pin this:** `tests/test_claimkinds.py`.
- 2026-12-26, after the line above, committed before the edit it declares. **A key under `pde` or `scheme` that no check
  reads makes the claims about them UNKNOWN.** On main such a key was ignored with a warning. Now every named claim
  about the pde and the scheme is UNKNOWN and names the key, one that would be REFUTED included
  (`physverify/schemes/step_keys.py`). A class claim keeps its verdict, MALFORMED stays, and so do the check rows. An
  unread key elsewhere stays a warning. The spec format says so, marked main only, and lines 1 to 343 keep their
  numbers: `docs/spec-format.md` changes from sha256
  `5a4d9df04c33c02a2486886d06bc100104e7f30dad773525743f43798bd5d38d` to
  `docs/spec-format.md` (sha256
  `69cbc656a8f89e2e05c3342da09e21f9da83e145d8e44b38e9ad0d86803a58ce`).
  0 of the 369 tracked specs have such a key (`benchmark/differential/UNREAD_KEYS.md`), so none of their verdicts
  moves. This covers the tracked specs only, not the later sets, which were not opened. The pinned checkers do not
  change, so no reading, verdict or score made with them changes. The writer brief and
  `benchmark/later_readings/spec_keys.json` are unchanged. **Tests that pin this:** `tests/test_spec_keys.py`,
  `tests/test_spec_format_raises.py`.
- 2026-12-26, after the line above, committed before the edit it declares. **A claim kind for the 1D Maxwell
  equations.** The registry gains one kind of the schemes layer, `em_energy_nonincreasing_under_cfl`: one time step
  does not increase the discrete electromagnetic energy under the claimed CFL number
  (`physverify/schemes/maxwell_energy.py`, `docs/schemes.md`). It stands after `positive_density_pressure_under_cfl`.
  The lines added, verbatim:
  `+    "em_energy_nonincreasing_under_cfl": {`
  `+        "gloss": "one time step does not increase the discrete electromagnetic energy under the claimed CFL number (1D "`
  `+                 "vacuum Maxwell)",`
  `+        "quantifier": "for every periodic grid, all data and every lam = dt/dx > 0 with v*lam <= c (v the speed of light): "`
  `+                      "H^{n+1} <= H^n after one time step, with H = sum_i (E_i^2 + v^2*B_i^2)/2",`
  `+        "layers": ["schemes"], "meaning": None,`
  `+        "params": {"c": {"schemes": "claims.em_energy.cfl"}}},`
  No other entry changes. `physverify/claimkinds.py` changes from sha256
  `45a271947866ebc3f275c2376211538a12c245e93a8b7331b20e615707071c61` to `physverify/claimkinds.py` (sha256
  `36494a9196a5098fd940f896016f99ae7f734fac34bd758545d5080928a5d212`). The generated table gains that kind's row:
  `docs/claim-kinds.md` changes from sha256 `9a01e4ff6ff6c7191a4dfd206cc89987d83937b8b2e21f59f2d3a9228b0ad249` to
  `docs/claim-kinds.md` (sha256 `ad9b9aa99642e22f253d8593600a9f67a39e6e11de640994c91538733fe44454`). The spec format
  says what the kind reads, marked main only, and lines 1 to 343 keep their numbers: `docs/spec-format.md` changes
  from sha256 `69cbc656a8f89e2e05c3342da09e21f9da83e145d8e44b38e9ad0d86803a58ce` to `docs/spec-format.md` (sha256
  `40c1f66b5de2d16e0af95712c1f3da75cd782a1732edbd7bfc2efd3927b506fe`). That row also carries the mark `added after
  dbcf669`, so the key file generated from the table does not change (`benchmark/later_readings/spec_keys.json`, which
  the development pin records). `CLAIMKINDS_SHA256` moves to the registry above: `benchmark/reading_layer_b.py`
  changes from sha256 `43b5c4b70211fe63035100dadbd6b7f46f42a65bd5b41069c7f5388f9b3913b3` to
  `benchmark/reading_layer_b.py` (sha256 `7d46d622b6a6cecb8449b571d9124ed0e6f769d31a21940ae74fdf626e99e63e`); no row
  changes, no row routes a reading to the new kind, and `CLAIMKINDS_SHA256_AT_PIN` is unchanged. Every pin is run with
  its own checker commit, so no reading, verdict or score changes. The second paper's baseline study
  (`benchmark/p2_baseline/`) keeps its pin of `benchmark/reading_layer_b.py`, as the line on the 1D Euler equations
  says. The later sets were not opened. The writer brief is unchanged. **Tests that pin this:**
  `tests/test_claimkinds.py`.

<!-- later-readings-followup:end -->
