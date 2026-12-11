# Paper 2 baseline: the O1 rule applied to the existing primary reader outputs

Plan entry: `benchmark/prereg/20261211T032608Z-paper2-nonmodel-baseline-plan.md` (R5, R6, OPEN O1-O3). This file
is a STEP 2 prep report, not a prereg entry. It decides nothing; the freeze entry (STEP 3) fixes O1-O3.

## What was run, in which order

1. `benchmark/p2_baseline/score.py` was written from the definitions in its docstring (the paper's "stated none in
   full and 16 in part or as a special case", the plan's R5 and O1, `benchmark/outside/README.md` on readings, and
   `benchmark/READING_POLICY.md` on layer A and layer B), and committed (7048634f; 86dee0c7 after the rebase onto
   the plan entry 4c7c4a06, same file; sha256
   `cf880864e4a70b537981a28025ca98210d2b8fc6fb5ad7055e2880a320dcbaf7`) before it was run on any reading.
2. It was then run once, unchanged, on the primary reader outputs of R4a (`uv run python -I
   benchmark/p2_baseline/score.py`). Nothing was tuned after the run. No translator exists; nothing else was run on
   an eval sentence.

## Output of that run (verbatim; `tests/test_p2_baseline_score.py` checks it is still what the scorer prints)

```
set 1: 42 sentences; in full 0, in part 3, none 39
set 2: 91 sentences; in full 0, in part 11, none 80
set 3: 69 sentences; in full 0, in part 2, none 67
set 4: 84 sentences; in full 3, in part 1, none 80
set dev: 138 sentences; in full 0, in part 31, none 107
sets 1-3: 202 sentences; in full 0, in part 16, stated 16, none 186
stated sentences of sets 1-4, with the conditions that make each 'in part':
  set 1 gottlieb_shu_1998_tvdrk:04: in part; unformalised component; narrowing
  set 1 gottlieb_shu_tadmor_2001_ssp:06: in part; unformalised component; narrowing
  set 1 gottlieb_shu_tadmor_2001_ssp:08: in part; unformalised component; narrowing
  set 2 kurganov_tadmor_2000_central:07: in part; relation other than same; narrowing
  set 2 guermond_popov_2016_invariant_domains:01: in part; narrowing
  set 2 guermond_popov_2016_invariant_domains:02: in part; narrowing
  set 2 guermond_popov_2016_invariant_domains:04: in part; unformalised component; narrowing
  set 2 guermond_popov_2016_invariant_domains:05: in part; narrowing
  set 2 chen_shu_2017_esdg:08: in part; narrowing
  set 2 chen_shu_2017_esdg:09: in part; narrowing
  set 2 barsukow_uzh_notes:01: in part; narrowing
  set 2 barsukow_uzh_notes:06: in part; narrowing
  set 2 barsukow_uzh_notes:12: in part; narrowing
  set 2 barsukow_uzh_notes:13: in part; narrowing
  set 3 shu_am257_notes:02: in part; unformalised component; narrowing; states_sentence false
  set 3 shu_am257_notes:09: in part; narrowing; states_sentence false
  set 4 spiteri_ruuth_2002_ssp:04: in full; -
  set 4 spiteri_ruuth_2002_ssp:05: in full; -
  set 4 zhang_xia_shu_2012_triangles:06: in full; -
  set 4 chandrashekar_2019_dg_notes:03: in part; claim without a kind
dev split (R6 denominators, exposed sentences excluded: 0): rate A denominator (primary stated in full or in part) 31; rate B denominator (primary stated in full) 0; rate B has no denominator
```

## Reproduction table

| set | paper (number key) | paper value | scorer: in full | scorer: in part | scorer: stated | agrees |
|---|---|---|---|---|---|---|
| 1 clean | `heldout.clean.stated` | 3 | 0 | 3 | 3 | yes |
| 2 clean | `v2.clean.stated` | 11 | 0 | 11 | 11 | yes |
| 3 | `v3.new.stated` | 2 | 0 | 2 | 2 | yes |
| sets 1-3 | `blind.stated` / "none in full" | 16 / 0 | 0 | 16 | 16 | yes |
| 4 | `v4.r1.stated` (a spec of at least one claim was run) | 3 | 3 | 1 | 4 | differs by definition (below) |

Sets 1-3: the rule gives the paper's 0 in full and 16 stated, and the per-set counts too. Every stated sentence of
sets 1-3 carries a narrowing, so condition (5) alone makes them all "in part"; the other conditions are listed
per sentence above and do not change any count. There is no discrepancy to report.

Set 4, both ways. Under R5's definition (a claim layer B typed) the primary reader r1 stated 4 sentences; the
paper's `v4.r1.stated` counts 3 (a spec was run). The one difference is `zhang_xia_shu_2012_triangles:06`: layer B
typed its claim (`cell_average_max_principle`, rule B04), but the spec writer wrote no spec for it (reason
`outside-documented-fragment` in `benchmark/later_readings/specs_v4_r1.json`), so nothing was run. The three
spec-run sentences (`chandrashekar_2019_dg_notes:03`, `spiteri_ruuth_2002_ssp:04`, `:05`) are all among the 4.

A point for the freeze entry (not tuned, only reported): under the layer-A rule, 3 set 4 sentences come out "in
full", while sets 1-3 have none. The layer-A format has no `narrowing` field. A reader records every determinate
part as a claim, so "every claim typed" is the only test of completeness the format allows, and the rule cannot see
when the kind layer B picked covers a narrower class than the printed one. The paper's appendix says each class
kind's class is narrower than the printed one. The set-4 "in full" count is therefore an upper bound under this
rule, and `ssp_class_preserves` (`spiteri_ruuth_2002_ssp:04`, `:05`) and `cell_average_max_principle`
(`zhang_xia_shu_2012_triangles:06`) are the cases to read. The baseline's output is in the same layer-A format and
is sorted by the same function, so the comparison between baseline and reader is like for like either way.

## O3: rate A and rate B denominators on the dev split

Primary reader outputs on the 138 dev sentences (R4a: `dev_readings.json` for the 99, `heldout_readings.json` for
set 1's 35 contaminated ids, `outside_v2/readings.json` for set 2's 4), sorted by the same sets 1-3 rule. None of
the 9 exposed sentences of R2b is a dev id, so none is excluded.

- Rate A denominator (primary stated in full or in part): **31**.
- Rate B denominator (primary stated in full): **0**. Rate B has no denominator, so the baseline's competence at
  full statements is untested on dev, as O3 anticipated.

## Note on the dev file (Part A)

`benchmark/p2_baseline/dev_sentences.json` holds no eval id and no sentence equal to an eval sentence, and none of
the 9 policy-quoted eval sentences. But when every non-word character is dropped before comparing, one dev sentence
matches an eval sentence. The plan's check (whitespace and punctuation normalised) did not list this pair:

- dev `zhang_shu_2010_maxprinciple:15`: "The result is also valid for any passive convection equation with
  divergence-free velocity coefficients."
- eval `zhang_xia_shu_2012_triangles:12` (set 4, and one of the 9 policy-quoted sentences of R2b): the same words,
  with "divergencefree".

R2 flags `zhang_xia_shu_2012_triangles:12` only for a shared 60-character prefix. In fact it is the same sentence
up to a hyphen, from a different paper by overlapping authors. It is already left out of R6/R7 as exposed (R2b).
The dev split is a RULE of the plan, so this file does not remove it. The freeze entry should list the pair, and
either keep the dev sentence (the eval one is excluded from scoring anyway) or drop it by a dated entry. The test
pins the pair so any change to the dev file shows.

## O2 proposal: how the four refusal reasons are carried (a proposal, not a decision)

`benchmark/reading_schema.py` allows an item to be either `claims` or one layer-A `reason` (`illegible`,
`not-checkable`, `unresolved-reference`). That is a different closed list, and it cannot mark a refusal for part of
a sentence that also has claims. Proposal:

- The translator writes two files per run: `readings.json` (layer A; `validate_file` with no error) and
  `refusals.json`, a sidecar keyed by id.
- `readings.json` holds one item per input id, in input order. For a sentence with at least one claim, the item is
  the claims. For a sentence refused whole, the item is `{"id", "reason": "not-checkable", "note": "baseline
  refusal, see refusals.json"}`, so that `validate_file(obj, item_ids=<the 286 ids>)` still checks coverage and
  order. The layer-A reason is only a placeholder, and the sidecar carries the real reason.
- `refusals.json`: `{"translator_sha256", "rules_sha256", "items": [{"id", "scope": "whole" | "part", "reason":
  "class-of-schemes" | "no-kind" | "unparsed" | "out-of-scope", "rule": <id of the rule that fired>, "span": <the
  refused words, verbatim from the sentence>}]}`. There may be several entries per id (one per refused part), each
  with exactly one reason.
- Checks, in a test written with the freeze: every reason is in the closed list. Every id whose readings item is a
  reason item has exactly one `whole` refusal and no claims. Every `part` refusal belongs to an id with claims.
  Every `span` is a substring of its sentence.
- R1a's `no-kind` column (claims layer B leaves untyped) is computed from layer B at scoring time. It is not
  written by the translator, so the sidecar's `no-kind` (rules map no kind) and layer B's untyped claims stay two
  separate counts and are both printed.
