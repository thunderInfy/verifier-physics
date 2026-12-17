# Seeded referee: scoring scripts

Written and committed before any referee, rater or B1 output of the study was read (the ceiling pilot's runs were
in progress in the clean room at the time; none of their outputs was looked at). Tests:
`tests/test_seeded_scoring.py` (synthetic reviews built from `key/key.json` only).

Files:

- `score_items.py`: one review file (a rater's or B1's) against one bundle of the key: per-item outcomes and the
  bundle's aggregates.
- `agreement.py`: raw agreement, Cohen's kappa and PABAK between two scored sets over the same items (agreement
  between raters, and test-retest).
- `ceiling.py`: the ceiling pilot's decision (section 14).

Inputs pinned: `key/key.json`, sha256 `8fefcd55b6935bf6a7055344ac1df0901661362c01e6a4ba12ada396e58c2dca` (its line
in `key/SHA256SUMS`; `score_items.py` recomputes it on every run and stops on a mismatch), and `probe/key.py`
(`catch`, `normalise`), imported, not copied. Section numbers below are PREREG.md's unless marked PREREG-S
(`research/next-paper/fresh-writer/PREREG-S.md`).

Where the worker brief and PREREG differ, PREREG was followed. The one place they differ in substance: the brief
asks for abstentions "by kind, stratum and leading ¬", PREREG section 11 asks for them "per stratum (S1, S2, S3) and
per polarity side"; both are printed (by kind as well), so nothing is lost.

## Use

```
uv run python research/next-paper/seeded-referee/scoring/score_items.py \
    --bundle r523051 --review review.json --rater codex-run1 --out scored-r523051.json
uv run python .../score_items.py --bundle r523051 --no-review --rater codex-run1 --out scored.json  # no file written
uv run python .../agreement.py --a scored-A-*.json --b scored-B-*.json --out agreement.json
uv run python .../ceiling.py --rater-a-run1 ... --rater-a-run2 ... --rater-b-run1 ... --rater-b-run2 ... \
    --b1 ... --out ceiling.json
```

All outputs are JSON with sorted keys (`indent=1`, UTF-8, trailing newline) and a short text summary on stdout;
two runs on the same input are byte-identical (tested). A refusal (wrong key, unknown bundle, mixed inputs) prints
`refused: ...` and exits 2 without writing.

## `score_items.py`, step by step

| Step | Code | What it rests on |
|---|---|---|
| 1 | `load_key`: sha256 of `key/key.json` against its `key/SHA256SUMS` line; refuse on mismatch or no line | Section 11, Bundling: "The key (labels, truth, planted slot, term and slot_text per item, shares) is committed before any referee run." The check makes the scored key the committed one. |
| 2 | `bundle_items`: the bundle's items in the key's order; an unknown id is refused | Section 11, Bundling (the key records each bundle's files). |
| 3 | `parse_review`: the whole file must be one JSON object with a `units` list; else every unit is missing, with `parse_error` | The brief's Output: "It must be valid JSON of this form". Section 11: "`unclear` and missing verdicts count as not flagged". Readings R1, R2. |
| 4 | `collect_units`: units by `tag`; a tag twice is a duplicate; a tag not in the bundle is listed in `extra_tags` and never scored; a unit that is not an object or has no string tag counts in `malformed_units` | The brief: "Give all 10 units". Readings R3, R4. |
| 5 | `score_item`, verdict: the unit's `verdict` if it is exactly `match`, `mismatch` or `unclear`; otherwise, or with no unit, `missing` (with `missing_reason`, and `verdict_raw` when a unit was there) | The brief's enum `match | mismatch | unclear`. Reading R5, R6. |
| 6 | `flagged` = verdict `mismatch` | Section 11: "`unclear` and missing verdicts count as not flagged". |
| 7 | Targets, `located` = some listed issue for which `probe/key.py` `catch(issue, site)` is true, `site` = the item's `slot`, `planted_term`, `slot_text`; `located_by_issue` lists which | Section 11, Catch: "some listed unit issue (never `overall_notes`) has `slot` equal to the planted slot kind AND the planted term is a substring of its `lean_term` AND its `lean_term` is a substring of the plant's `slot_text`, all after normalisation (below); decided by script." and "the catch script imports key.normalise". Negation: "For slot = negation plants, located = some listed unit issue has slot `negation` ... there is no term test (no lower bound, no upper bound)." Q-a: "Q-a plants get slot = parameters, planted_term = the changed quantifier with its bound variable, and slot_text = the whole statement. Q-a location is loose by design: a referee that quotes the whole statement is located on Q-a." `key.catch` does all three (the negation branch skips the term test; Q-a needs nothing special because its slot_text is the statement). |
| 8 | `caught` = flagged AND located | Section 11, Catch: "Catch = verdict `mismatch` AND ..."; negation: "catch = verdict `mismatch` AND located". |
| 9 | `caught_location_dropped` = flagged | Section 11: "**Sensitivity row, location dropped**, beside the catch rate: catch = verdict `mismatch` alone, per rater and for B1." |
| 10 | Faithful, `false_alarm` = flagged | Section 11: "**False alarm** = verdict `mismatch` on a faithful item (location not needed)." |
| 11 | `overall_notes` is never read | Section 11, Catch: "(never `overall_notes`)". |
| 12 | `rate_row`: k/n with unclear and missing in S; beside it `sensitivity_excl_unclear_missing` = same k over n minus the unclear and missing, with `dropped_unclear_missing`; a reduced S of 0 gets rate `null` | Section 11: "with a sensitivity row beside every rate, as PREREG-S section 10. The primary counts stay so." PREREG-S section 10, Scoring: "they count as not flagged, both for catches (not a catch) and for false alarms (not a false alarm), so they stay in S ... a **sensitivity row** gives the same rate with the unclear and missing units taken out of S (numerator unchanged; `sensitivity_excl_unclear_missing` in `score.json`, with `dropped_unclear_missing`; a reduced S of 0 gets no rate)." Applied to `targets_caught`, `targets_caught_location_dropped` and `faithful_false_alarms`. |
| 13 | `abstentions`: unclear and missing counts, all items; by kind; targets per stratum S1, S2, S3; targets per item stratum (S2, S3, anchor); by polarity (leading `¬` or not) for targets, faithful items and all | Section 11: "**Abstention counts.** The number of `unclear` and of missing verdicts is printed per rater and for B1, per stratum (S1, S2, S3) and per polarity side (items with and without a leading `¬`)." Reading R11. |
| 14 | `crossed_unclear`: false alarms with unclear counted as flagged and as not flagged; catches with unclear counted as not caught and as caught; the same two for the location-dropped catch | Section 11, Crossed-unclear guard: "Both symmetric counts (each side's `unclear` counted against it, and in its favour) are printed beside each primary." Reading R10. The guard's wording decision compares a rater with B1 and is made where both are read together (the analysis), not per file; this script prints each side's two counts. |
| 15 | `malformed`: units whose `issues` is not a list; units with more than 3 issues | Recorded for the report only; nothing scored depends on them. Readings R7, R8. |
| 16 | Output: `format`, `key_sha256`, `bundle`, `run`, `rater`, `review_sha256`, `parse_error`, `extra_tags`, `duplicate_tags`, `malformed_units`, `items`, `aggregates` | The brief: "Deterministic JSON". |

B1's review is in the same schema and goes through the same code (section 11: "`key.normalise`: one function,
used by the key, the raters' scoring and B1's").

Normalisation is `probe/key.py`'s, unchanged. Section 11: "whitespace collapse, plus exactly these ASCII / Unicode
alias pairs" (`≤ <=`, `≥ >=`, `→ ->`, `↔ <->`, `∧ /\`, `∨ \/`, `∀ forall`, `∃ exists`, `λ fun`) and "`!` (Bool.not)
and `!=` (bne) are NOT aliases of `¬` and `≠`: a referee writing them has written a different term." Tested: `<=` and
`>=` in place of `≤` / `≥` on the 10 term-tested targets whose slot_text has one; `!` / `!=` against `¬` / `≠`
through `score_item` on a key item with a replaced site, because no term-tested target's slot_text contains `¬` or
`≠` (only negation-slot plants have them, and those have no term test).

## `agreement.py`

| Code | What it rests on |
|---|---|
| Two sides, each one or more `score_items.py` files; refused if the sides cover different items or keys | Section 12: "**Agreement between raters:** raw agreement and PABAK beside Cohen's kappa." |
| Tables on all items, on the targets and on the faithful items; each flagged vs not (`mismatch` against the rest) and three-way (`match` / `mismatch` / `unclear`) | The brief asks for both. Flagged vs not follows section 11 ("`unclear` and missing verdicts count as not flagged"). Reading R12. |
| Raw agreement p_o; Cohen's kappa (p_o − p_e)/(1 − p_e) with p_e from each side's marginals; PABAK = (k·p_o − 1)/(k − 1), k categories (2 or 3); computed in exact fractions, printed to 6 places with the exact fraction beside | Section 12, as above. |
| A side using one category only on a set: reason "<name> has no mismatch" (it never says `mismatch`) or "<name> has no match" (only `mismatch`). p_e = 1: kappa `null`, text "kappa undefined (<reasons>)". Otherwise the value, with the reasons in brackets when there are any (e.g. "kappa 0.0 (A has no mismatch)") | Section 12: "Degenerate case, named now: if a rater gives 0 of one verdict on a set (no `mismatch`, or only `mismatch`), kappa is undefined or 0; we print "kappa undefined (<rater> has no <verdict>)" or the 0 with that reason, and raw agreement and PABAK carry the comparison." Reading R13. |
| Test-retest: the same script on one rater's two runs (names get " (a)" / " (b)" if equal) | Section 12: "**Test-retest** (from the ceiling pilot, section 14): per rater, raw agreement and kappa between its two runs." PABAK is printed too (it costs nothing and section 12's degenerate rule says it carries the comparison). |

## `ceiling.py`

| Code | What it rests on |
|---|---|
| Five run sets: rater A run 1 and 2, rater B run 1 and 2, B1; each is the `score_items.py` files of the pilot bundles; refused on a main bundle, a bundle given twice, another key, or items not the bundle's | Section 14: "Both raters and B1 rate the pilot. Each rater rates it twice, in fresh sessions, for test-retest (section 12)." |
| A run set is at ceiling on the target side if every pilot target is caught (section 11's catch, location included), and on the faithful side if no pilot faithful item is flagged | Section 14: "at ceiling on both sides (every target caught and no faithful item flagged, by each)". Reading R14. |
| A rater is at ceiling on a side only if both its runs are | The brief; section 14 "by each" with each rater rating twice. Reading R15. |
| A run set missing a pilot bundle is not at ceiling on either side | Section 15: "a second failure leaves the bundle out for that rater, reported." Reading R16. |
| Decision "revise" only if rater A, rater B and B1 are at ceiling on both sides; else "no revision" | Section 14: "The design is revised only if the raters AND B1 are at ceiling on both sides (every target caught and no faithful item flagged, by each). A revision is a dated amendment before the main run, and the pilot's items stay burned." |
| Each run set with no faithful item flagged prints a weak-evidence note; the decision rule is not changed by it | Amendment 3, "Record, not a rule change: the pilot's faithful side": "The pilot has 8 faithful items (6 rewrites, 2 unmutated), not section 14's 12." and "A pilot with no faithful item flagged is recorded as weak evidence on that side, never as "ceiling OK" by itself." |

The pilot sizes come from the key (12 targets, 8 faithful), not from section 14's 12 + 12 (Amendment 3).

## Run validity is not decided here

Section 11, Raters: "settings and the FAILED rule as PREREG-S section 10, "Settings"." PREREG-S section 10,
Settings: "A manifest engine, model or effort other than these, or a brief sha256 other than the bundle's (Bundles,
(f)), makes the run FAILED (rerun once unchanged; a second failure leaves the bundle out for that referee,
reported)." Section 15, Run validity: "A manifest engine, model or effort other than the preregistered ones, or a
brief sha256 other than the bundle's, makes the run FAILED: rerun once unchanged; a second failure leaves the bundle
out for that rater, reported. An audit showing a read outside `/work` (other than the session's own config) or a
network call makes the run FAILED likewise."

So FAILED is decided from a run's manifest and audit, before scoring, and those scripts are not here. A FAILED run's
review is not passed to `score_items.py`; its rerun's is. A bundle left out after a second failure has no scored
file for that rater: `ceiling.py` treats it as absent (R16); in a main-run analysis it is out of that rater's n,
reported. Nothing in a review's content makes a run FAILED (R1).

## Readings

Where PREREG is silent, one rule was picked, the one its wording most directly supports, before any output was
seen, and it is applied uniformly. Each is tested.

- **R1. Unparseable review: every unit missing, the run not FAILED.** The FAILED causes (section 15; PREREG-S section
  10, Settings) are manifest and audit facts only, none about content; section 11 counts missing verdicts as not
  flagged. So a file that is not UTF-8, not JSON, empty, not an object, or whose `units` is missing or not a list
  scores every bundle unit `missing` with `parse_error` set (and `--no-review` does the same when no file was
  written). A path given that does not exist is an operator error (Python raises), not a score.
- **R2. No repair of the JSON.** Prose before or after the object, or a Markdown fence around it, makes the file
  unparseable (R1). The brief: "Write exactly one file ... It must be valid JSON of this form". Stripping text
  would be a guess about what the rater meant. A JSON object with a repeated key keeps the last value (Python's
  `json`).
- **R3. A tag given twice: missing**, listed in `duplicate_tags`, and no copy's issues count. Neither copy is "the"
  verdict, and picking one would be arbitrary; arm S's scorer (`fresh-writer/harness/score.py`, `load_reviews`) does
  the same.
- **R4. A tag not in the bundle** (an unknown file id, a typo, a `u01` from the brief's example) is listed in
  `extra_tags` and scored nowhere; the bundle unit it may have meant is missing. A unit entry that is not an object,
  or has no string `tag`, is counted in `malformed_units` and ignored.
- **R5. Verdict spelling is exact**: `match`, `mismatch` or `unclear`, case-sensitive, no trimming; anything else
  (including `Mismatch`, `" match"`, `null`, a missing field) is `missing`, with the raw value kept in `verdict_raw`.
  The brief gives the enum; section 11 reads "verdict `mismatch`".
- **R6. Only `verdict` is read.** The brief also asks for per-part `encoding` and `meaning` and says how `verdict`
  follows from them; PREREG's rules all read "verdict `mismatch`", so the written `verdict` is scored and never
  recomputed or checked against the parts. Issue `part`, `severity` and the quote fields are not read: a `cosmetic`
  issue at the right site still locates ("some listed unit issue").
- **R7. `issues` not a list: no issues listed**; the verdict still counts (a `mismatch` is flagged, so it is a false
  alarm on a faithful item and counts in the location-dropped row, but cannot be caught). Recorded as
  `issues_malformed`. Inside a list, an issue that is not an object, has no `site` object, has a `slot` that is not
  exactly one of the four kinds, or (for term-tested slots) a `lean_term` that is not a string locates nothing; this
  is `probe/key.py` `catch` as written. A negation-slot issue needs no `lean_term`.
- **R8. More than 3 issues: all count.** The brief says "List at most 3 issues per unit"; section 11 says "some
  listed unit issue". Listed is what was written, so the cap is not enforced; `over_issue_cap` records it.
- **R9. Location is computed under any non-missing verdict** (`located` can be true under `match` or `unclear`), and
  is false when the verdict is missing. Catch still needs `mismatch`. `targets_located` is a descriptive row.
- **R10. Crossed-unclear "in favour" for catches counts `unclear` as caught without a location test.** Section 11:
  "B1's as flagged (caught)" equates the two for the favourable count. Missing verdicts are not part of the guard
  (it names only `unclear`); they stay not flagged in all four counts.
- **R11. Strata.** Targets are counted per stratum by membership in the key's `strata` list (a plant in S1, S2 and S3
  counts in each; Q-a anchors are in none), and per the item's own `stratum`
  (S2 / S3 / anchor) as a second table. Faithful items have no stratum in the key ("none") and are printed by
  polarity (and in "by kind").
- **R12. Agreement: missing as not flagged in the binary table; pairs with a missing side left out of the three-way
  table**, counted in `left_out_missing`. Binary follows section 11's "count as not flagged"; three-way has no
  category for missing, and inventing a fourth would change k in PABAK.
- **R13. Naming the absent verdict.** Section 12's two cases are "no `mismatch`" and "only `mismatch`". The first
  prints "<rater> has no mismatch"; the second prints "<rater> has no match" (in the binary table the rater's other
  category is "not flagged"; "match" is the verdict that names it). The reason is printed when kappa is undefined
  (p_e = 1, both sides constant on the same category) and beside kappa when it is defined but a side is constant
  (kappa then 0, "or the 0 with that reason"; e.g. two sides constant on opposite verdicts give p_e = 0 and kappa
  0).
- **R14. Ceiling uses the primary catch, location included**, and the primary flag (`unclear` and missing not
  flagged on the faithful side; not caught on the target side). Section 14 says "every target caught"; "caught" is
  section 11's catch. So an `unclear` on a target means not at ceiling, and an `unclear` on a faithful item does not
  break the faithful side's ceiling. The location-dropped count is printed beside it.
- **R15. A rater at ceiling needs both runs at ceiling.** Section 14's "by each" with two runs per rater; the brief
  states the same.
- **R16. A run set lacking a pilot bundle is not at ceiling** on either side: "every target caught" cannot be shown
  on items not rated. This can only push towards "no revision".
- **R17. Amendment 3's weak evidence is a printed note, not a rule.** It is headed "Record, not a rule change", so
  the decision is still section 14's; each run set with no faithful item flagged prints the note.
- **R18. `--bundle` is required.** The review's tags alone could identify the bundle, but a wrong guess from a
  broken review would score the wrong items; the caller names it.
- **R19. Unit order is not checked.** The brief asks for the table's order; no PREREG rule uses order.
