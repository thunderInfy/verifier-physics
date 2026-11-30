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
<!-- later-readings-followup:end -->
