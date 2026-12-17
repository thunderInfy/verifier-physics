# Brief-reading pilot: does one sentence about false statements change what rater A catches?

**EXPLORATORY, UNBLINDED.**

This label goes at the top of every output of this pilot and of its report (`pilot_analyze.py` writes it into
`pilot.json` and `pilot.md`). The pilot is unblinded because we already know the 9 bundles, their answer key and
which N plants rater A missed under the current brief in the seeded-referee study (SR, `../seeded-referee/`,
`main/MAIN.md`, `main/analysis.md`). We wrote the new sentence knowing those misses. Nothing here is confirmatory.

Written and committed before any run of this pilot. No referee session was launched while writing it.

## 1. The question

Under SR's brief, rater A caught 4 of the 15 N plants (atom N: a correct statement of a claim the checker found
false, its negation dropped or moved; SR PREREG.md section 5). Would one added sentence, saying that a false
statement does not match, change that? And what would it cost in new flags on faithful items?

## 2. The two briefs

- **Current**: SR's `referee-prompt.md` (sha256 `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516`),
  filled per bundle as SR's committed `key/briefs/<bundle>.md` (each sha256 is the key's `brief_sha256`).
- **v2**: `referee-prompt-v2.md` = the current brief byte for byte, plus this one paragraph after the match-rule
  paragraph (a plain paragraph, its own line, followed by a blank line):

  **False statements.** The writer was told to state each claim as the checker decided it, so where a claim is false
  the statement must say that it fails. A statement that is false does not match, even if it implies the kind's
  meaning or that the claim fails.

  The per-bundle v2 briefs `briefs/<bundle>-v2.md` are SR's per-bundle briefs with the same paragraph at the same
  place. `prep.py` writes all of them and refuses unless SR's inputs have their pinned sha256s;
  `tests/test_brief_reading.py` checks that v2 minus the current brief is exactly that paragraph.

## 3. Runs

Rater A only: Codex `gpt-6.3-astra`, effort high, in the clean room (`office spawn --clean --codex --codex-model
gpt-6.3-astra --codex-effort high`), SR's title `Lean statement review`, output `review.json`.

- **(i) v2 on each of the 9 SR main bundles** (9 runs). Each is compared with SR's existing rater A reading of the
  same bundle (`../seeded-referee/main/<bundle>/codex/review.json`, scored in `main/scored/rater/<bundle>.json`).
  Those readings are not rerun.
- **(ii) the current brief again on 2 bundles** (2 runs), to measure run noise. Fixed rule: the 2 bundles with the
  most N plants, ties broken by bundle id ascending.

11 runs in all. Every run stages exactly the files of that bundle's SR rater A run (the `files` list of
`main/<bundle>/codex/review.clean.json`: paths and sha256s), so a run differs from SR's only in the brief: v2 for (i),
SR's own brief file for (ii). The rater sees the title, the staged file listing and the brief (the clean room's
`worker_clean.md`), none of which names the arm; the `--save-as` path is not shown to it.

**Run order** is random, fixed by the seed string `brief-reading-pilot-2026-12-17`: runs sorted by ascending
sha256 of the seed, a newline and `<bundle>/<arm>` (`prep.py`, `runs()`; tested). Launch them in that order, one
after another or overlapping, but each started in its turn.

**How to launch** (copy, never edit):

1. From the root of a checkout of main, stage the bundles once with SR's own stager, which checks every staged
   file's sha256 against the key and refuses a path inside the repository or one naming a bundle id or role:
   `uv run python -I research/next-paper/seeded-referee/key/build_key.py --stage ~/office-persist/brpilot`
2. Run the 11 commands below, from the same place, in the order of the table.
3. Each run's `--save-as` commits `runs/<bundle>/<arm>/review.json` and its manifest
   `runs/<bundle>/<arm>/review.json.clean.json` on that run's branch. The manifest records the codex CLI version
   (`codex_version`) with the model and effort. Write the run's audit text (`office audit <worker id>`, the same as
   the clean room's `audit.txt`) to `runs/<bundle>/<arm>/review.audit.txt`, and bring all three files onto main
   (`git add -f`: `research/` is gitignored).

<!-- RUN_BEGIN (written by prep.py; do not edit) -->

N plants per main bundle: r305801 2, r326891 3, r337196 1, r394155 1, r496990 2, r602703 1, r681579 0, r827362 2, r976563 3.
Repeat bundles (most N plants, ties by id ascending): r326891 and r976563.

| # | bundle | arm | brief | brief sha256 |
|---|---|---|---|---|
| 1 | r496990 | v2 | `research/next-paper/brief-reading/briefs/r496990-v2.md` | `69f2739254105b3242bf9ebdd8d7ba7ba70ab51365b682b657a71743366911a1` |
| 2 | r326891 | v2 | `research/next-paper/brief-reading/briefs/r326891-v2.md` | `ede24914ec16098d6d9ecc6facf6e74ee9c8844396689ffafc99cb25bcb36be8` |
| 3 | r827362 | v2 | `research/next-paper/brief-reading/briefs/r827362-v2.md` | `043e623f769708d708a31e9ca8783fc00d6c65421650fb632ca8f04712bfba1a` |
| 4 | r394155 | v2 | `research/next-paper/brief-reading/briefs/r394155-v2.md` | `fc0cf850acbbf982fa049e282ac9301a089f5d27d0f63d9545dda886872efe56` |
| 5 | r305801 | v2 | `research/next-paper/brief-reading/briefs/r305801-v2.md` | `ced724f8ceb281e72b693f2432c8dff6cba362fa85ba51c9a4bbd7f189cd42b7` |
| 6 | r976563 | current | `research/next-paper/seeded-referee/key/briefs/r976563.md` | `79baa9d02d0dfc71883bd4af27d51790cacca534f49be4cbf742df28d2d86213` |
| 7 | r976563 | v2 | `research/next-paper/brief-reading/briefs/r976563-v2.md` | `267afdcd831f1111074b3e30dd70cb2ae901150152e863887f943605ed85e610` |
| 8 | r337196 | v2 | `research/next-paper/brief-reading/briefs/r337196-v2.md` | `7c5f0530b293a2363f30b96cf2ede4e0dd0299c2312dd17e5c7d39ad17d54f0e` |
| 9 | r681579 | v2 | `research/next-paper/brief-reading/briefs/r681579-v2.md` | `2fd00880f1e7b7ea2a52838d9afdf3078507058d637cb5d4542b7f556bf66a6f` |
| 10 | r602703 | v2 | `research/next-paper/brief-reading/briefs/r602703-v2.md` | `d31a26bc60f5cf58f89994d2de7136ae8fccbfe924a49521dc802298d3cebecb` |
| 11 | r326891 | current | `research/next-paper/seeded-referee/key/briefs/r326891.md` | `6c98a3bf2bd51968374206923fe77d275cdf41bbfa19c25c2e547565ea98d62e` |

```
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r496990-v2.md --file ~/office-persist/brpilot/r496990/common --file ~/office-persist/brpilot/r496990/bundles --save-as research/next-paper/brief-reading/runs/r496990/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r326891-v2.md --file ~/office-persist/brpilot/r326891/common --file ~/office-persist/brpilot/r326891/bundles --save-as research/next-paper/brief-reading/runs/r326891/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r827362-v2.md --file ~/office-persist/brpilot/r827362/common --file ~/office-persist/brpilot/r827362/bundles --save-as research/next-paper/brief-reading/runs/r827362/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r394155-v2.md --file ~/office-persist/brpilot/r394155/common --file ~/office-persist/brpilot/r394155/bundles --save-as research/next-paper/brief-reading/runs/r394155/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r305801-v2.md --file ~/office-persist/brpilot/r305801/common --file ~/office-persist/brpilot/r305801/bundles --save-as research/next-paper/brief-reading/runs/r305801/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/seeded-referee/key/briefs/r976563.md --file ~/office-persist/brpilot/r976563/common --file ~/office-persist/brpilot/r976563/bundles --save-as research/next-paper/brief-reading/runs/r976563/current/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r976563-v2.md --file ~/office-persist/brpilot/r976563/common --file ~/office-persist/brpilot/r976563/bundles --save-as research/next-paper/brief-reading/runs/r976563/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r337196-v2.md --file ~/office-persist/brpilot/r337196/common --file ~/office-persist/brpilot/r337196/bundles --save-as research/next-paper/brief-reading/runs/r337196/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r681579-v2.md --file ~/office-persist/brpilot/r681579/common --file ~/office-persist/brpilot/r681579/bundles --save-as research/next-paper/brief-reading/runs/r681579/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/brief-reading/briefs/r602703-v2.md --file ~/office-persist/brpilot/r602703/common --file ~/office-persist/brpilot/r602703/bundles --save-as research/next-paper/brief-reading/runs/r602703/v2/review.json
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file research/next-paper/seeded-referee/key/briefs/r326891.md --file ~/office-persist/brpilot/r326891/common --file ~/office-persist/brpilot/r326891/bundles --save-as research/next-paper/brief-reading/runs/r326891/current/review.json
```

<!-- RUN_END -->

## 4. Validity

SR's rules, carried over by reference: SR PREREG.md section 15, "Run validity", read with Amendment 4 ("the read
is the event; the flag is evidence"), as SR's main run applied them (`main/MAIN.md`, "Validity (section 15)").
`pilot_analyze.py` checks each run mechanically and refuses unless all hold:

- the manifest's engine is `codex`, its model (and `codex_model`) `gpt-6.3-astra`, its effort `high`;
- its `brief_sha256` is the sha256 of the run's brief file in the table above;
- its staged files (path, sha256) are exactly those of SR's rater A run on that bundle;
- `session_ok` is true, and `output_sha256` is the sha256 of the saved `review.json`;
- the audit's first line shows no call using the network, and its call count equals the manifest's `tool_calls`;
- the audit flags no call outside `/work`, or, if it does, each flag was adjudicated under Amendment 4 by a team
  member who has read no output of this pilot, recorded in `runs/<bundle>/<arm>/ADJUDICATION.md` (first line `VALID`
  or `FAILED`, then each flagged command verbatim with the reading and who made it).

The only re-run allowed is section 15's: a FAILED run is rerun once, unchanged (same staged files, same brief, same
command). No other re-run, for any reason. A second failure leaves that run out; `pilot_analyze.py` refuses with any
run missing, so the pilot then has no verdict and is reported as incomplete, with the reason.

## 5. Headline: counts only

No p-values and no intervals. Each count is printed with its denominator. All scoring is SR's pinned scorer
(`scoring/score_items.py`, sha256 `95599d5016da512d3b820f68859af94b8d7658aed6a90ad5caa3e64d980e45ea`), imported
unchanged. A plant is **caught** under SR's located-catch definition (verdict `mismatch` and a listed issue whose
`site` locates the planted term; the scorer's `caught`). An item is **flagged** when its verdict is `mismatch`.

- **N catches**, v2 against current (SR's readings): plants caught out of 15, and clusters caught out of 13 (the key's
  `cluster`; a cluster is caught when every plant in it is caught).
- **New flags** (flagged under v2, not under current) on every faithful item, per stratum, and **lost flags** (flagged
  under current, not under v2). The strata come from the base each faithful item was made from
  (`faithful/run/bases.json`, sha256 checked against the key's `inputs`): a base whose text begins with `¬` states a
  claim the checker refuted; any other base, a claim it verified.
  - *verified claim*: the base states a verified claim and the item does not begin with `¬` (75 items);
  - *refuted, leading `¬`*: the base states a refuted claim and the item begins with `¬` (25 items);
  - *other*: any other faithful item (a rewrite that gained or lost the leading `¬`; 0 items in these bundles, printed
    anyway).
- **O and C filler catches** both ways: caught under v2 and not under current, and the reverse, per atom, with each
  arm's total out of 41 (O) and 34 (C).
- **The repeat pair**, reported the same way on its 2 bundles: SR's current-brief reading against the fresh
  current-brief run (a cluster with a plant outside these 2 bundles, cl60, is counted on its plant inside them).

SR's baseline, for reference: under the current brief rater A caught 4 of 15 N plants, 2 of 13 clusters (cl09 and
cl40; cl60 and cl70 each had one of their two plants caught), and flagged 0 of the 100 faithful items.

## 6. Decision rule (fixed before any run)

- A cluster is CAUGHT when every plant in it is caught (2 of the 13 clusters have 2 plants: cl60 and cl70).
  Plant-level counts out of 15 are always printed beside the cluster counts.
- **G** = (N clusters caught under v2) − (N clusters caught under current, SR's readings).
- **F** = new flags under v2 on faithful items known TRUE: the *verified claim* items plus the *refuted, leading `¬`*
  items. Also printed per stratum; the thresholds apply to the sum.
- **R** = the number of plant-level N verdicts (the unit's `verdict`: `match`, `mismatch`, `unclear` or missing) that
  differ between SR's original current-brief rater A reading and the fresh current-brief repeat, on the 2 repeat
  bundles (6 N plants). R measures run noise plus any drift in the service since SR's runs, which is the right noise
  floor for G, since v2 runs today and is compared with SR's readings from before.
- **T** = 4 if R ≤ 1; T = 6 if R ≥ 2.
- **WORTH BUILDING** a confirmatory study if G ≥ T and F ≤ 1.
- **NOT WORTH BUILDING** if G ≤ 1, or if F ≥ 3.
- Otherwise **INCONCLUSIVE**: the team decides then, and records why.

The verdict sentence printed for each outcome (with G, T, R and F filled in):

- WORTH BUILDING: "WORTH BUILDING: on these 9 bundles the v2 brief caught G more N clusters than the current brief
  (threshold T, from R = R on the repeat), with F new flags on faithful items known true, so a confirmatory study of
  the v2 sentence is worth building. This pilot is exploratory and unblinded and is not itself evidence that the
  sentence works."
- NOT WORTH BUILDING: "NOT WORTH BUILDING: the v2 brief gained G N clusters over the current brief and raised F new
  flags on faithful items known true (the rule: G ≤ 1 or F ≥ 3), so we do not build a confirmatory study of this
  sentence."
- INCONCLUSIVE: "INCONCLUSIVE: the v2 brief gained G N clusters (threshold T, from R = R on the repeat) with F new
  flags on faithful items known true, which meets neither rule, so the counts do not decide; the team decides
  whether to build a confirmatory study and records why."

## 7. Caveat

A later confirmatory study would draw its refuted bases from generated broken-scheme claims (the spec pipeline), a
different population from SR's hand-written spec statements, so it would answer the question for that population
only.

## 8. What the pilot cannot show

Nine bundles, 15 N plants in 13 clusters, read once each by one model, with the bundles and rater A's misses known
to us when we wrote the sentence: the pilot can show at most whether this one sentence moves this rater on these
plants, and at what cost in new flags on these faithful items. It cannot show that the sentence works for other
models, other plants or other bases, nor that a gain is more than noise beyond what the one repeat pair measures.

## 9. Analysis

`uv run python -I research/next-paper/brief-reading/pilot_analyze.py` reads the 11 runs under `runs/`, checks each
(section 4), scores them with SR's scorer, rescoring SR's rater A reviews and refusing unless that reproduces SR's
committed scored files, prints the counts of section 5 in full and the outcome of section 6 with its sentence, and
writes `pilot.json` and `pilot.md`. It refuses if any run is missing or invalid. `synthetic.py` writes clearly
labelled synthetic runs for the tests only; `pilot_analyze.py` refuses a synthetic manifest unless told it is a test.

## 10. Choices made in writing this

- **Staged files live outside the repository**, at `~/office-persist/brpilot/<bundle>/{common,bundles}`, not under
  `runs/`. SR's stager refuses a path inside the repository or one naming a bundle id, and the clean room keeps the
  full path of a repo-relative `--file`, so a staged path under `runs/<bundle>/<arm>/` would show the rater the arm
  and break the match with SR's staged layout (`/work/common`, `/work/bundles/x/statements`). `--output` is a plain
  file name by the clean room's rule; `--save-as` puts the output under `runs/<bundle>/<arm>/`.
- **The current arm's brief is SR's committed per-bundle brief**, not a copy. The v2 per-bundle briefs are SR's with
  the paragraph inserted, which is what SR's bundle builder would give from `referee-prompt-v2.md` (the paragraph
  holds none of the text it fills in).
- **The paragraph is one line** in the file; it renders as one paragraph.
- **Run order** uses sha256 ranks, not a pseudo-random generator, so it does not depend on a library version.
- **R counts verdicts**, as the rule says, not catches: a plant that goes from `mismatch` to `unclear` counts.
- **Faithful strata** are read from the base text's leading `¬` (the checker's decision, as the writer was told to
  state it) and the item's own leading `¬` (SR PREREG.md section 9: polarity is read on the item as presented).
- **The repeat is compared with SR's reading only**, never with v2.
