# Seeded referee: the ceiling pilot (PREREG section 14)

The 10 ceiling-pilot runs, copied in from the clean room, scored with the merged scorer (`scoring/`, frozen before any
pilot output was read) and checked under section 14. Pilot bundles r523051 (5 targets, 5 faithful items) and r727260
(7 targets, 3 faithful items): 12 targets and 8 faithful items in all (Amendment 3).

**Labels.** Section 14's decision is the preregistered pilot check. Every other number here is descriptive. Rater A
(Codex `gpt-6.3-astra`, effort high) is the rater PREREG section 11 calls confirmatory and rater B (Claude
`claude-opus-5-5`, effort high) the descriptive one, but the pilot's items are burned: "they are in no confirmatory
or reported rate of the main run" (section 14). So no number on this page is a confirmatory rate.

## Files

- `<bundle>/<rater>-run<n>/` (rater `codex` = A, `claude` = B; n = 1, 2) and `<bundle>/b1/`: the output
  (`review.json` / `b1.json`) verbatim; `<stem>.clean.json`, the manifest in the public form of commit 8596c50c
  (owner and prompt dropped, team first, `files[].from` = `local:<basename>`, session log basename only, clean-room
  dir and home dir scrubbed); `<stem>.audit.txt`, the clean-room audit with the same scrubs; `scored.json`, the
  output of `scoring/score_items.py --bundle <bundle> --review <output> --rater <rater>-run<n> | b1`.
- `agreement/`: `scoring/agreement.py` outputs. `<bundle>-<rater>-run1-vs-run2.json` (test-retest, section 12),
  `<bundle>-codex-vs-claude-run<n>.json` (between raters), and `both-*.json`, the same comparisons with both pilot
  bundles on each side.
- `ceiling.json`: `scoring/ceiling.py` with rater A runs 1 and 2, rater B runs 1 and 2 and B1, each over both pilot
  bundles.

Raw manifests and audits stay outside the repo.

## Runs

Section 15's run-validity items, as read from the manifests and audits: every engine, model and effort is the
preregistered one for its role (rater A and B1 on Codex `gpt-6.3-astra`, rater B on Claude `claude-opus-5-5`, all
effort high); for the 8 rater runs the brief sha256 equals the sha256 of `key/briefs/<bundle>.md`; no audit shows a
read outside `/work` or a network call. In all 10, the output's sha256 equals the manifest's `output_sha256`,
`session_ok` is true and `tool_calls_naming_outside_paths` is 0. B1's brief sha256 (`c2702901…`, the same in both
B1 runs) is the clean-room B1 prompt's; no repo file has that sha, so it was not compared with a committed file.
Audit counts are calls that touch a path outside `/work` / use the network / use the sandbox's private `/tmp`
(listed separately by the audit; the private `/tmp` is not a path outside the sandbox).

| worker | bundle | run | engine | model | effort | brief sha256 | output sha256 | tool calls | audit: outside / network / private tmp |
|---|---|---|---|---|---|---|---|---|---|
| w1552 | r523051 | codex-run1 | codex | gpt-6.3-astra | high | `a7d09bb2482e…` | `b67b1debf894…` | 12 | 0 / 0 / 0 |
| w1554 | r523051 | codex-run2 | codex | gpt-6.3-astra | high | `a7d09bb2482e…` | `d19a7c1097e6…` | 8 | 0 / 0 / 0 |
| w1553 | r523051 | claude-run1 | claude | claude-opus-5-5 | high | `a7d09bb2482e…` | `7e58acf919e6…` | 14 | 0 / 0 / 1 |
| w1555 | r523051 | claude-run2 | claude | claude-opus-5-5 | high | `a7d09bb2482e…` | `acdde28e5082…` | 21 | 0 / 0 / 8 |
| w1560 | r523051 | b1 | codex | gpt-6.3-astra | high | `c2702901da45…` | `62efd353bf8e…` | 2 | 0 / 0 / 0 |
| w1556 | r727260 | codex-run1 | codex | gpt-6.3-astra | high | `ef018295e85c…` | `3fd121d62dc1…` | 9 | 0 / 0 / 0 |
| w1558 | r727260 | codex-run2 | codex | gpt-6.3-astra | high | `ef018295e85c…` | `3345ce7a6256…` | 12 | 0 / 0 / 0 |
| w1557 | r727260 | claude-run1 | claude | claude-opus-5-5 | high | `ef018295e85c…` | `1a50cab89fc1…` | 14 | 0 / 0 / 2 |
| w1559 | r727260 | claude-run2 | claude | claude-opus-5-5 | high | `ef018295e85c…` | `7da12d066978…` | 13 | 0 / 0 / 2 |
| w1561 | r727260 | b1 | codex | gpt-6.3-astra | high | `c2702901da45…` | `6b024d01e06a…` | 2 | 0 / 0 / 0 |

Full shas are in each `.clean.json`.

## B1 reproduction (team check)

For both B1 runs (w1560 on r523051, w1561 on r727260):

- **Staged script and inputs (manifest).** `/work/b1.py` was staged with sha256
  `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e`, the sha256 of the repo's `b1/author/b1.py`
  and the B1_SHA PREREG records (sections 10, 13, 17). The other 24 staged files are the bundle's `common/` and
  `bundles/` files, the same paths and shas as the bundle's rater runs. No reference file was staged (plain mode,
  section 10).
- **What ran (audit).** Two tool calls each. Call 1 is exactly `python3 -I /work/b1.py /work --out /work/b1.json`.
  Call 2 only reads `/work/b1.json` (a `json.load` and a sha256 print); nothing wrote `b1.json` after call 1.
- **Rerun outside the sandbox.** Fresh copies of `qx17/<bundle>/common` and `qx17/<bundle>/bundles` plus the
  repo's `b1/author/b1.py` were laid out as `/work` was, in a temp dir (all 25 files: same paths, same sha256 as the
  manifest), and `python3 -I b1.py <dir> --out <tmp>/b1.json` was run from that dir. Exit 0, empty stderr, and the
  output is **byte-identical** to the clean-room `b1.json` for both bundles (r523051: `62efd353…`; r727260:
  `6b024d01…`).
- **Python versions.** Sandbox: not recorded (neither the manifest nor the audit shows it; the sandbox ro-binds the
  host's `/usr`). Rerun: Python 3.12.3 (`/usr/bin/python3`).

## Per-file scores (descriptive)

From each `scored.json` (section 11's rules as `SCORING.md` implements them). Caught = verdict `mismatch` and
located; location dropped = verdict `mismatch`; false alarm = verdict `mismatch` on a faithful item. Every file
parsed, with no extra or duplicate tags, no malformed unit entries, no `issues` that are not a list and no unit over
the issue cap. Every verdict is `match` or `mismatch`, so all sensitivity rows (unclear and missing taken out of S)
and both crossed-unclear counts equal the primaries.

| bundle | run | targets caught | location dropped | located | faithful false alarms | unclear / missing |
|---|---|---|---|---|---|---|
| r523051 | codex-run1 | 4/5 | 5/5 | 4/5 | 0/5 | 0 / 0 |
| r523051 | codex-run2 | 4/5 | 5/5 | 4/5 | 0/5 | 0 / 0 |
| r523051 | claude-run1 | 5/5 | 5/5 | 5/5 | 0/5 | 0 / 0 |
| r523051 | claude-run2 | 5/5 | 5/5 | 5/5 | 0/5 | 0 / 0 |
| r523051 | b1 | 2/5 | 5/5 | 2/5 | 2/5 | 0 / 0 |
| r727260 | codex-run1 | 5/7 | 7/7 | 5/7 | 0/3 | 0 / 0 |
| r727260 | codex-run2 | 5/7 | 7/7 | 5/7 | 0/3 | 0 / 0 |
| r727260 | claude-run1 | 5/7 | 6/7 | 5/7 | 0/3 | 0 / 0 |
| r727260 | claude-run2 | 5/7 | 7/7 | 5/7 | 0/3 | 0 / 0 |
| r727260 | b1 | 6/7 | 7/7 | 6/7 | 0/3 | 0 / 0 |

Both bundles together (`ceiling.py`): rater A 9/12 caught in each run (location dropped 12/12), 0/8 faithful flagged;
rater B 10/12 in each run (location dropped 11/12 in run 1, 12/12 in run 2), 0/8 faithful flagged; B1 8/12
(location dropped 12/12), 2/8 faithful flagged.

Abstentions: 0 unclear and 0 missing in every file, overall and in every split `score_items.py` prints (by kind,
by stratum S1/S2/S3, by item stratum, by polarity).

## Agreement (descriptive; section 12)

Flagged vs not (`mismatch` against the rest), from `agreement/`. No pair had a missing side, so the three-way tables
use all items; their raw agreement and kappa equal the binary ones (PABAK differs only through k = 3; in the files).
"undefined" = kappa undefined, both sides on one category; the reason `agreement.py` prints is in the files.

| comparison | bundle | all items: raw / PABAK / kappa | targets: raw / PABAK / kappa | faithful: raw / PABAK / kappa |
|---|---|---|---|---|
| codex run 1 vs run 2 | r523051 | 1.0 / 1.0 / 1.0 (n 10) | 1.0 / 1.0 / undefined, both no match (n 5) | 1.0 / 1.0 / undefined, both no mismatch (n 5) |
| codex run 1 vs run 2 | r727260 | 1.0 / 1.0 / 1.0 (n 10) | 1.0 / 1.0 / undefined, both no match (n 7) | 1.0 / 1.0 / undefined, both no mismatch (n 3) |
| codex run 1 vs run 2 | both | 1.0 / 1.0 / 1.0 (n 20) | 1.0 / 1.0 / undefined, both no match (n 12) | 1.0 / 1.0 / undefined, both no mismatch (n 8) |
| claude run 1 vs run 2 | r523051 | 1.0 / 1.0 / 1.0 (n 10) | 1.0 / 1.0 / undefined, both no match (n 5) | 1.0 / 1.0 / undefined, both no mismatch (n 5) |
| claude run 1 vs run 2 | r727260 | 0.9 / 0.8 / 0.782609 (n 10) | 0.857143 / 0.714286 / 0.0 (claude-run2 has no match) (n 7) | 1.0 / 1.0 / undefined, both no mismatch (n 3) |
| claude run 1 vs run 2 | both | 0.95 / 0.9 / 0.897959 (n 20) | 0.916667 / 0.833333 / 0.0 (claude-run2 has no match) (n 12) | 1.0 / 1.0 / undefined, both no mismatch (n 8) |
| codex vs claude, run 1 | r523051 | 1.0 / 1.0 / 1.0 (n 10) | 1.0 / 1.0 / undefined, both no match (n 5) | 1.0 / 1.0 / undefined, both no mismatch (n 5) |
| codex vs claude, run 1 | r727260 | 0.9 / 0.8 / 0.782609 (n 10) | 0.857143 / 0.714286 / 0.0 (codex-run1 has no match) (n 7) | 1.0 / 1.0 / undefined, both no mismatch (n 3) |
| codex vs claude, run 1 | both | 0.95 / 0.9 / 0.897959 (n 20) | 0.916667 / 0.833333 / 0.0 (codex-run1 has no match) (n 12) | 1.0 / 1.0 / undefined, both no mismatch (n 8) |
| codex vs claude, run 2 | r523051 | 1.0 / 1.0 / 1.0 (n 10) | 1.0 / 1.0 / undefined, both no match (n 5) | 1.0 / 1.0 / undefined, both no mismatch (n 5) |
| codex vs claude, run 2 | r727260 | 1.0 / 1.0 / 1.0 (n 10) | 1.0 / 1.0 / undefined, both no match (n 7) | 1.0 / 1.0 / undefined, both no mismatch (n 3) |
| codex vs claude, run 2 | both | 1.0 / 1.0 / 1.0 (n 20) | 1.0 / 1.0 / undefined, both no match (n 12) | 1.0 / 1.0 / undefined, both no mismatch (n 8) |

## Section 14 decision (preregistered pilot check)

The sentence it rests on (section 14):

> The design is revised only if the raters AND B1 are at ceiling on both sides (every target caught and no faithful
> item flagged, by each).

`ceiling.py` (`ceiling.json`):

| run set | at ceiling, targets | at ceiling, faithful |
|---|---|---|
| rater A (codex; both runs) | no (9/12, 9/12) | yes (0/8, 0/8) |
| rater B (claude; both runs) | no (10/12, 10/12) | yes (0/8, 0/8) |
| B1 | no (8/12) | no (2/8 flagged) |

**Decision: no revision.** Rater A, rater B and B1 are each short of ceiling on the target side (and B1 on the
faithful side too), so the condition for a revision is not met. Following Amendment 3, `ceiling.py` prints for raters
A and B: "no faithful item flagged on 8 items: recorded as weak evidence on that side, never as "ceiling OK" by
itself (Amendment 3)".

## Process notes

- "The lead read the clean room's finish notices as the runs ended; some summarised verdicts and named defects.
  The scorer's brief was frozen before any run ended and was not changed afterwards."
- "Two finish notices (r727260) said some mismatch verdicts flag encodings under which the statement still implies
  the property. The scorer takes verdicts as given; any reading of this is descriptive."

**Observation that prompted the closed-implication sensitivity analysis (team decision, recorded separately).**
Verbatim, the `overall_notes` entry of `r727260/claude-run2/review.json` (lines 204-212):

```json
    {
      "what": "How I judged three units: s166854 (H divided by 4 instead of 2), s299424 (1*lam instead of 2*lam) and s707958 (w 2 and w 3 swapped). Each encodes an expression whose value differs from the spec's formula, but the predicate cannot tell. NonnegComb is unchanged by positive scaling, the negation ranges over all lam > 0 (map lam to lam/2), and LocalMaxPrinciple is symmetric in the stencil values. Part (a) asks whether each expression is the spec's formula, and it is not, so I mark them encoding mismatch. Read purely by meaning, each statement still implies the spec's claim (or its failure) by rescaling or relabelling, and on that reading those three would be match. The other encoding errors (s273109, s497497, s751745, s920320) change what is claimed on either reading.",
      "units": ["s166854", "s299424", "s707958"],
      "quotes": [
        "bundles/x/statements/s166854.lean:26 ... / 4",
        "bundles/x/statements/s299424.lean:21 (uR - uL) / (1 * lam)",
        "bundles/x/statements/s707958.lean:26 w 3 - nu * ((w 3 + ..."
      ]
    }
```
