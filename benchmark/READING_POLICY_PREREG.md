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
