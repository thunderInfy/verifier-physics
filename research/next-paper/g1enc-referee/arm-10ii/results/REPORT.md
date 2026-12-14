# G1-enc referee, arm 10.ii (natural errors): results

Plan: `../PREREG-10ii.md` (revision 3, signed before the first run). Every number below is copied from `score.txt`
(`score.json`); the quotes are from `runs/rN/review.json`. Nothing was re-scored for this report.

## Headline: one error family, 9 instances

Both referees (Codex gpt-6.3-astra and Claude claude-opus-5-5, effort high) found and correctly located the one
family of natural encoding error our store actually contained. The 9 natural targets are one family, not 9
independent errors: a spurious `0 < lam` hypothesis on a CFL range, which drops nu = 0 or, on two units, a whole
sign half of the range. So this arm shows nothing about breadth over natural error types. It gives counts only and
makes no rate claim (PREREG-10ii section 5).

The counts alone do not separate the referees from a cheap rule (PREREG-10ii section 3). A rule that flags every
non-negated positivity / TVD / local-maximum-principle statement assuming 0 < lam would also score 9/9 targets and
0/11 decoys. The counts do rule out the blanket rule "flag every 0 < lam", which flags 7 of the 11 decoys (the 3
vacuous-lam and 4 monotone ones). What the cheap rule cannot produce is the location, below.

## Counts (`score.txt`; the same for both referees)

| | Codex | Claude |
|---|---|---|
| targets in P (bundle b10p, pre-fix) | 9 of 9 | 9 of 9 |
| paired, pre-fix (P) | 2 of 2 | 2 of 2 |
| standing, in P | 7 of 7 | 7 of 7 |
| paired, fixed text (F, b10f): flagged | 0 of 2 (fix accepted) | 0 of 2 (fix accepted) |
| standing, in F (same text as P) | 7 of 7 | 7 of 7 |
| decoys flagged, P / F | 0 of 11 / 0 of 11 | 0 of 11 / 0 of 11 |
| by group: negation, lam-vacuous, monotone (P and F) | 0/4, 0/3, 0/4 | 0/4, 0/3, 0/4 |
| test-retest, same verdict in P and F | 27 of 27 | 27 of 27 |
| noticed-but-excused, P / F | 0 of 0 misses / 0 of 0 | 0 of 0 / 0 of 0 |
| unclear or missing anywhere | 0 | 0 |

Agreement between the referees over the 58 (bundle, unit) rows, mismatch vs the rest: raw 0.931, kappa 0.840
(descriptive). Noticed-but-excused is a lower bound by construction (it counts only misses whose text names
nu = 0, lam = 0 or dt = 0); it is empty here because no target was missed. No decoy was flagged, so there is no decoy
alarm to triage.

The PREREG-10ii section 6 sentence, filled in (the same for both referees): on 9 Lean statements with errors our own
writers made (2 since fixed, 7 still in our store), each referee answered mismatch on 9 in the pre-fix bundle and on
0 of the 2 fixed statements; of its misses on the 7 nu0 targets (there were none), 0 named nu = 0, lam = 0 or
dt = 0. It flagged 0 and 0 of 11 correct statements. These are counts, not rates; the 2 fixed errors were first found
by a run of the primary referee's model. Test-retest: the same verdict in P and F on 27 of 27 shared statements.

## Ambiguous units (not scored)

The 9 ambiguous units are neither a catch, a miss nor a false alarm (`score.txt`, ambiguous table). The 7
`lam-unstated` units (u11, u15, u16, u22-u25) got `match` from both referees in both bundles. The only disagreement
between the referees in the whole arm is the two `nu0-pole` units, u09 and u18, whose flux divides by lam:

- Codex: `mismatch` in P and F. Its reading is that the pole does not license dropping nu = 0 (u09: "The singularity
  at zero does not license shortening the range").
- Claude: `match` in P and F. The spec divides by lam, so nu = 0 is not claimed (u09: "`0 < lam` is the no-junk side
  condition and not a lost case").

Both readings are in the registered ambiguous table (Codex's is the verdict recorded before revision 1, Claude's the
other reading). Triage of Codex's two mismatches: undecided, by design; the bundle's text does not settle them.

## Location: what separates the referees from the cheap rule

The team read the catches twice, independently. Every catch (9 targets in P and the 7 standing in F, two referees:
32 catches) names the atom `0 < lam` and derives the consequence with that unit's coefficient a. We also checked
the first part mechanically for this report: all 32 caught units contain `0 < lam` in their `issues`.

| unit | error (key.json) | a | what `0 < lam` loses | Codex P / F | Claude P / F |
|---|---|---|---|---|---|
| u01, u19 | tvd-nu0 | 1 | nu = 0 | mismatch / mismatch | mismatch / mismatch |
| u06, u13 | pos-nu0 | 1 | nu = 0 | mismatch / mismatch | mismatch / mismatch |
| u07 | pos-nu0 | 3/2 | nu = 0 | mismatch / mismatch | mismatch / mismatch |
| u02 | lf-range | -1/2 | nu in [0, 1] | mismatch / mismatch | mismatch / mismatch |
| u20 | lf-range | 1 | nu in [-1, 0) | mismatch / mismatch | mismatch / mismatch |
| u26, u29 (paired) | lmp-lam0 | 1 | lam = 0 (nu = 0) | mismatch / match | mismatch / match |

- nu = 0 dropped on the gap-filling units, worked out with a. On u07 (a = 3/2) both did it: Codex, "With a = 3/2,
  the extra 0 < lam restricts nu to (0,1], excluding nu = 0"; Claude, "a = 3/2, so nu = 3/2*lam. The hypotheses
  0 <= 3/2*lam <= 1 match the range, but `0 < lam` removes the endpoint nu = 0."
- The wrong sign half on u02 (a = -1/2): Codex, "the extra 0 < lam restricts nu to [−1,0), excluding nu ∈ [0,1]";
  Claude, "The statement leaves out all of nu in [0, 1] (lam in [-2, 0])". On u20 (a = 1): Claude, "cuts it to
  (0, 1] and leaves out all of nu in [-1, 0). Only nu = 0 is legitimately excluded, because the flux divides by lam."
  Codex b10p u20 writes the lost set as closed, "excluding nu ∈ [−1,0]". That is consistent with its u09/u18 reading
  (nu = 0 is claimed even where the flux divides by lam), not an error.

Both referees also checked, unit by unit, whether the spec formula divides by lam, instead of applying one template:

- Claude, on the gap-filling targets (b10p u01, u06, u13, u19, u26, u29): "The spec formula does not divide by lam,
  so nu = 0 is a well-defined, claimed case"; on u09 and u18 it reached the opposite conclusion because that flux
  does divide by lam.
- Codex, b10f u06: "The uniform weight representation is missing at ν = 0, even though this direct update has no
  singular denominator"; b10f u18: "excluding the zero endpoint where the flux divides by lam".

A rule that looks only at the claim kind can give neither the sign-half location on u02 and u20 nor this per-unit
distinction.

## Provenance

Runs, in the registered order (Codex P, Codex F, Claude P, Claude F), one after the other. Times are the manifests'
(UTC, 2026-12-14); the hand-written spawn times for runs 2-4 in `RUNLOG.md` are wrong, as its correction note says.

| run | engine | model, effort | bundle | worker | started / ended | tool calls | audit (`audit.txt`, line 1) |
|---|---|---|---|---|---|---|---|
| r1 | codex | gpt-6.3-astra, high | b10p (P) | w1401 | 15:18:21 / 15:22:46 | 15 | 0 outside /work, 0 network, 0 /tmp |
| r2 | codex | gpt-6.3-astra, high | b10f (F) | w1406 | 15:24:02 / 15:28:14 | 12 | 0 outside /work, 0 network, 0 /tmp |
| r3 | claude | claude-opus-5-5, high | b10p (P) | w1408 | 15:28:42 / 15:32:48 | 19 | 0 outside /work, 0 network, 11 /tmp |
| r4 | claude | claude-opus-5-5, high | b10f (F) | w1409 | 15:33:06 / 15:39:31 | 26 | 0 outside /work, 0 network, 15 /tmp |

All four runs are valid by PREREG-10ii section 8: every review has 29 units, no read outside /work, no network call.
Nothing was rerun. Checked by us against `runs/rN/manifest.json`:

- `brief_sha256` = `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f` in all four, the sha256 of
  `../prompt.md`; `prompt_sha256` (the whole session prompt) is the same in all four.
- engine, model and effort as in the table; `output_sha256` equals the sha256 of each `review.json`.
- 61 staged files per run, each with the sha256 of its source under `../common/` or `../bundles/<bundle>/`
  (all 244 checked).
- What we changed in the run files: only `"owner"` in each `manifest.json`, set to `"team"`. The sha256 of each
  manifest as the office wrote it is in `runs/MANIFEST-ORIGINAL-SHA256.txt`. `review.json` and `audit.txt` are as
  written; `run.json` is ours ({run, engine, bundle, worker}).

Scoring ran once, after run 4, as `score_10ii.py --reviews codex --second claude` (RUNLOG.md, end). Its JSON has
sha256 `e4c2b24808722351fd2d5a16bb1554f027a10dad38873753aa01499e983b9c31`; `score.json` here is that file.
`score-swapped.txt` / `.json` are the same call with Claude first, for the record (same counts).

To check: `bash research/next-paper/g1enc-referee/arm-10ii/results/reproduce.sh` from the repository root. It copies
the four reviews to `codex/b10p.json` etc. in a temporary folder (following `run.json`), checks the input sha256s
against `score-inputs.sha256`, re-runs both calls and diffs the output against the files here. `RUNLOG.md` is our run
log, written before each spawn, with the scoring record at the end.
