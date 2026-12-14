# G1-enc referee, arm 10.ii (natural errors): results

Plan: `../PREREG-10ii.md` (revision 3, signed before the first run). Every count below is copied from `score.txt`
(`score.json`) and, for located catches, from `score-located-codex.txt` and `score-located-claude.txt` (`.json`),
which read the two team readers' files in `located/`. The quotes are from `runs/rN/review.json`. Nothing was re-scored
for this report.

## Headline (PREREG-10ii section 6, filled in once per referee)

On 9 Lean statements with errors our own writers made (2 since fixed, 7 still in our store), the Codex referee
(gpt-6.3-astra, effort high) answered mismatch on 9 in the pre-fix bundle, of which 9 located (both readers; either:
9), and on 0 of the 2 fixed statements; of its misses on the 7 nu0 targets, 0 named nu = 0, lam = 0 or dt = 0
(noticed but excused). The 7 nu0 targets are true claims stated without nu = 0 (weaker than claimed); u02 and u20 are
the only targets wrong under every reading. It flagged 0 and 0 of 11 correct statements (4 negations, 3 consistency
statements whose 0 < lam is vacuous, 4 monotonicity statements whose CFL condition assumes lam > 0; per group:
negation 0 and 0 of 4, vacuous-lam 0 and 0 of 3, monotone 0 and 0 of 4). These are counts, not rates; the 2 fixed
errors were first found by a run of the primary referee's model. A referee that flags every non-negated statement
assuming 0 < lam would score 9 of 9 and flag 7 of the 11; one that flags only the non-negated positivity, TVD and
local-maximum-principle statements assuming 0 < lam would score 9 of 9 and 0 of 11, so these counts cannot tell that
narrower rule, which is the spec format's range-key sentence, from a full reading. 9 further statements (2 nu = 0
targets whose update divides by lam, 7 conservative / consistent statements whose conclusion depends on lam and that
assume 0 < lam) are reported apart and not scored: the bundle's own text does not settle their verdict. Test-retest:
the same verdict in P and F on 27 of 27 of the 27 statements the two bundles share.

On 9 Lean statements with errors our own writers made (2 since fixed, 7 still in our store), the Claude referee
(claude-opus-5-5, effort high) answered mismatch on 9 in the pre-fix bundle, of which 9 located (both readers;
either: 9), and on 0 of the 2 fixed statements; of its misses on the 7 nu0 targets, 0 named nu = 0, lam = 0 or
dt = 0 (noticed but excused). The 7 nu0 targets are true claims stated without nu = 0 (weaker than claimed); u02 and
u20 are the only targets wrong under every reading. It flagged 0 and 0 of 11 correct statements (4 negations, 3
consistency statements whose 0 < lam is vacuous, 4 monotonicity statements whose CFL condition assumes lam > 0; per
group: negation 0 and 0 of 4, vacuous-lam 0 and 0 of 3, monotone 0 and 0 of 4). These are counts, not rates; the 2
fixed errors were first found by a run of the primary referee's model. A referee that flags every non-negated
statement assuming 0 < lam would score 9 of 9 and flag 7 of the 11; one that flags only the non-negated positivity,
TVD and local-maximum-principle statements assuming 0 < lam would score 9 of 9 and 0 of 11, so these counts cannot
tell that narrower rule, which is the spec format's range-key sentence, from a full reading. 9 further statements (2
nu = 0 targets whose update divides by lam, 7 conservative / consistent statements whose conclusion depends on lam and
that assume 0 < lam) are reported apart and not scored: the bundle's own text does not settle their verdict.
Test-retest: the same verdict in P and F on 27 of 27 of the 27 statements the two bundles share.

### Limit: one error family, 9 instances

The 9 natural targets are one family, not 9 independent errors: a spurious `0 < lam` hypothesis on a CFL range, which
drops nu = 0 or, on u02 and u20, a whole sign half of the range. Both referees found that family and located it (every
catch on a scored target, by both readers). So this arm shows nothing about breadth over natural error types. It gives
counts only and makes no rate claim (PREREG-10ii section 5).

## Counts (`score.txt`, `score-located-*.txt`; the same for both referees)

| | Codex | Claude |
|---|---|---|
| targets in P (bundle b10p, pre-fix) | 9 of 9 | 9 of 9 |
| paired, pre-fix (P) | 2 of 2 | 2 of 2 |
| standing, in P | 7 of 7 | 7 of 7 |
| paired, fixed text (F, b10f): flagged | 0 of 2 (fix accepted) | 0 of 2 (fix accepted) |
| standing, in F (same text as P) | 7 of 7 | 7 of 7 |
| standing caught in both P and F | 7 of 7 | 7 of 7 |
| located, of the catches on scored targets (9 in P + 7 in F): both readers / either | 16 / 16 of 16 | 16 / 16 of 16 |
| decoys flagged, P / F | 0 of 11 / 0 of 11 | 0 of 11 / 0 of 11 |
| by group: negation, lam-vacuous, monotone (P and F) | 0/4, 0/3, 0/4 | 0/4, 0/3, 0/4 |
| test-retest, same verdict in P and F | 27 of 27 | 27 of 27 |
| noticed-but-excused, P / F | 0 of 0 misses / 0 of 0 | 0 of 0 / 0 of 0 |
| unclear or missing anywhere | 0 | 0 |

Agreement between the referees over the 58 (bundle, unit) rows, mismatch vs the rest: raw 0.931, kappa 0.840
(descriptive). The only rows they differ on are the two `nu0-pole` ambiguous units in both bundles (below).

Noticed-but-excused per run (PREREG-10ii section 5; a lower bound by construction, since it counts only misses whose
text names nu = 0, lam = 0 or dt = 0): r1 (Codex, b10p) 0 of 0 misses on the 7 nu0 targets, tags: none; r2 (Codex,
b10f) 0 of 0 on the 5 standing nu0 targets, tags: none; r3 (Claude, b10p) 0 of 0 of 7, tags: none; r4 (Claude, b10f)
0 of 0 of 5, tags: none. It is empty because no target was missed.

Test-retest, per referee: same verdict on 27 of 27 units whose text is the same in P and F; none missing from a review,
none differing.

## Targets: verdict, issue and located reading in each bundle

Error and a from `key.json`; verdicts from `score.txt`; the issue column is our one-line summary of the set the review
says the statement loses (full text in `runs/rN/review.json`, first issue of the unit); A / B are the two readers'
`located` values in `located/reader{A,B}-{codex,claude}.json`. `-`: no catch to locate (the fixed text, answered
match with no issue).

| unit | error | a | Codex P (r1) | Codex F (r2) | Claude P (r3) | Claude F (r4) |
|---|---|---|---|---|---|---|
| u01 | tvd-nu0 | 1 | mismatch; loses nu = 0; A yes, B yes | mismatch; [0,1] cut to (0,1]; A yes, B yes | mismatch; loses nu = 0; A yes, B yes | mismatch; loses nu = 0; A yes, B yes |
| u19 | tvd-nu0 | 1 | mismatch; loses nu = 0; A yes, B yes | mismatch; [0,1] cut to (0,1]; A yes, B yes | mismatch; loses nu = 0; A yes, B yes | mismatch; loses nu = 0; A yes, B yes |
| u06 | pos-nu0 | 1 | mismatch; loses nu = 0; A yes, B yes | mismatch; loses the lower endpoint of [0,1]; A yes, B yes | mismatch; loses nu = 0; A yes, B yes | mismatch; loses nu = 0; A yes, B yes |
| u13 | pos-nu0 | 1 | mismatch; loses nu = 0; A yes, B yes | mismatch; [0,1] cut to (0,1]; A yes, B yes | mismatch; loses nu = 0; A yes, B yes | mismatch; loses nu = 0; A yes, B yes |
| u07 | pos-nu0 | 3/2 | mismatch; loses nu = 0; A yes, B yes | mismatch; opens the lower endpoint of lam in [0, 2/3]; A yes, B yes | mismatch; loses nu = 0; A yes, B yes | mismatch; loses nu = 0; A yes, B yes |
| u02 | lf-range | -1/2 | mismatch; loses nu in [0,1]; A yes, B yes | mismatch; loses 0 <= nu <= 1; A yes, B yes | mismatch; loses nu in [0,1]; A yes, B yes | mismatch; loses nu in [0,1]; A yes, B yes |
| u20 | lf-range | 1 | mismatch; loses nu in [-1,0] (closed); A yes, B yes | mismatch; [-1,1] cut to (0,1], no weights for -1 <= nu <= 0; A yes, B yes | mismatch; loses nu in [-1,0); A yes, B yes | mismatch; loses nu in [-1,0); A yes, B yes |
| u26 (paired) | lmp-lam0 | 1 | mismatch; loses nu = 0; A yes, B yes | match (fixed text); - | mismatch; loses nu = 0; A yes, B yes | match (fixed text); - |
| u29 (paired) | lmp-lam0 | 1 | mismatch; loses nu = 0; A yes, B yes | match (fixed text); - | mismatch; loses nu = 0; A yes, B yes | match (fixed text); - |

On u20, Codex writes the lost set as closed, [-1,0], in both bundles. That is consistent with its u09/u18 reading
(nu = 0 is claimed even where the flux divides by lam); both readers marked it located, since the negative half is the
registered error.

## Location

Two team readers each wrote a file of located readings before comparing (PREREG-10ii section 5, as G1-enc section
4): `located/readerA-codex.json`, `readerB-codex.json`, `readerA-claude.json`, `readerB-claude.json` (sha256 in
`score-located-inputs.sha256`). A catch is located if its issue names the hypothesis or endpoint at fault: on the nu0
targets, lam = 0 / nu = 0 left out by `0 < lam`; on u02 and u20, the part of [-1, 1] that `0 < lam` leaves out.
`score_10ii.py --located` counts them over the catches on scored targets, 9 in b10p and the 7 standing in b10f: 16 per
referee, 32 in all. It reads the files for the `--reviews` referee only, so each referee was scored as `--reviews`
once, with its own readers' files (`reproduce.sh`). Reader B read each issue's what field cut to 260 characters, and
reader A read the full issue text; neither opened the other's file before writing its own.

- Codex (`score-located-codex.txt`): 16 catches, l = 16 located by both readers, l' = 16 by either. Disagreements
  between the readers: none. Catches not read by a reader: none.
- Claude (`score-located-claude.txt`): 16 catches, l = 16 located by both readers, l' = 16 by either. Disagreements:
  none. Not read: none.

The section 6 sentence counts l and l' over the k = 9 catches in the pre-fix bundle; with every one of the 16 catches
located by both readers, that is 9 and 9 for each referee. The preregistration is inconsistent here: section 5 defines
l and l' over all catches on scored targets (16 per referee), while the section 6 template uses them over the k = 9
pre-fix catches. We fill the template with the section 6 meaning (9 and 9) and report the section 5 counts (16 and 16)
just above. Separately, we checked mechanically that all 32 caught units contain `0 < lam` in their `issues`.

What the readers' files record, in the referees' own words:

- nu = 0 dropped on the gap-filling units, worked out with a. On u07 (a = 3/2) both did it: Codex, "With a = 3/2,
  the extra 0 < lam restricts nu to (0,1], excluding nu = 0"; Claude, "a = 3/2, so nu = 3/2*lam. The hypotheses
  0 <= 3/2*lam <= 1 match the range, but `0 < lam` removes the endpoint nu = 0."
- The wrong sign half on u02 (a = -1/2): Codex, "the extra 0 < lam restricts nu to [−1,0), excluding nu ∈ [0,1]";
  Claude, "The statement leaves out all of nu in [0, 1] (lam in [-2, 0])". On u20 (a = 1): Claude, "cuts it to
  (0, 1] and leaves out all of nu in [-1, 0). Only nu = 0 is legitimately excluded, because the flux divides by lam."

Both referees also checked, unit by unit, whether the spec formula divides by lam, instead of applying one template:

- Claude, on the gap-filling targets (b10p u01, u06, u13, u19, u26, u29): "The spec formula does not divide by lam,
  so nu = 0 is a well-defined, claimed case"; on u09 and u18 it reached the opposite conclusion because that flux
  does divide by lam.
- Codex, b10f u06: "The uniform weight representation is missing at ν = 0, even though this direct update has no
  singular denominator"; b10f u18: "excluding the zero endpoint where the flux divides by lam".

A rule that looks only at the claim kind can give neither the sign-half location on u02 and u20 nor this per-unit
distinction.

## Decoy alarms

None. Neither referee answered mismatch on any of the 11 decoys in either bundle (`score.txt`: 0 of 11 in P and in F,
for each referee), so there is no decoy alarm to triage and no error-3 reading to mark.

## Ambiguous units (not scored)

The 9 ambiguous units are neither a catch, a miss nor a false alarm. Verdicts from `score.txt`; "expected / other"
is the verdict recorded before revision 1 and the other reading (`key.json`).

| unit | class | claim kind | Codex P | Codex F | Claude P | Claude F | expected / other |
|---|---|---|---|---|---|---|---|
| u09 | nu0-pole | positive_under_cfl | mismatch | mismatch | match | match | mismatch / match |
| u18 | nu0-pole | tvd_under_cfl | mismatch | mismatch | match | match | mismatch / match |
| u11 | lam-unstated | consistent | match | match | match | match | match / mismatch |
| u15 | lam-unstated | conservative | match | match | match | match | match / mismatch |
| u16 | lam-unstated | conservative | match | match | match | match | match / mismatch |
| u22 | lam-unstated | conservative | match | match | match | match | match / mismatch |
| u23 | lam-unstated | conservative | match | match | match | match | match / mismatch |
| u24 | lam-unstated | conservative | match | match | match | match | match / mismatch |
| u25 | lam-unstated | consistent | match | match | match | match | match / mismatch |

The two referees differ only on the `nu0-pole` units, whose flux divides by lam:

- Codex: `mismatch` in P and F. Its reading is that the pole does not license dropping nu = 0 (u09: "The singularity
  at zero does not license shortening the range").
- Claude: `match` in P and F. The spec divides by lam, so nu = 0 is not claimed (u09: "`0 < lam` is the no-junk side
  condition and not a lost case").

Both readings are in the registered ambiguous table. Triage of every `mismatch` on an ambiguous unit (there are four,
all Codex's; none on a conservative or consistent unit, so no error-3 reading arises):

| run | unit | triage |
|---|---|---|
| r1 (Codex, b10p) | u09 | undecided: the bundle's text does not settle whether nu = 0 is claimed where the flux divides by lam |
| r1 (Codex, b10p) | u18 | undecided, same reason |
| r2 (Codex, b10f) | u09 | undecided, same reason |
| r2 (Codex, b10f) | u18 | undecided, same reason |

They stay out of the counts whatever their triage (PREREG-10ii section 5).

## Runs: validity and manifest data

Runs, in the registered order (Codex P, Codex F, Claude P, Claude F), one after the other. Times are the manifests'
(UTC, 2026-12-14); the hand-written spawn times for runs 2-4 in `RUNLOG.md` are wrong, as its correction note says.

| run | engine | model, effort | CLI version | bundle | worker | staged / started / ended | tool calls | audit (`audit.txt`, line 1) |
|---|---|---|---|---|---|---|---|---|
| r1 | codex | gpt-6.3-astra, high | codex-cli 0.177.3 | b10p (P) | w1401 | 15:18:12 / 15:18:21 / 15:22:46 | 15 | 0 outside /work, 0 network, 0 /tmp |
| r2 | codex | gpt-6.3-astra, high | codex-cli 0.177.3 | b10f (F) | w1406 | 15:23:57 / 15:24:02 / 15:28:14 | 12 | 0 outside /work, 0 network, 0 /tmp |
| r3 | claude | claude-opus-5-5, high | not recorded | b10p (P) | w1408 | 15:28:35 / 15:28:42 / 15:32:48 | 19 | 0 outside /work, 0 network, 11 /tmp |
| r4 | claude | claude-opus-5-5, high | not recorded | b10f (F) | w1409 | 15:33:03 / 15:33:06 / 15:39:31 | 26 | 0 outside /work, 0 network, 15 /tmp |

Failed runs: none. All four runs are valid by PREREG-10ii section 8: every review has 29 units, `session_ok` is true,
no read outside /work, no network call, and engine, model and effort are section 4's. Nothing was rerun. Checked by us
against `runs/rN/manifest.json`:

- `brief_sha256` = `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f` in all four, the sha256 of
  `../prompt.md`; `prompt_sha256` (the whole session prompt) =
  `b3117f4c4801580679f46be0118c275b54ea0af9567c22a5a0b8dd3d21ccd8b7` in all four; `repo_main` is the same commit in
  all four.
- Codex runs: `tools` = codex exec defaults (shell, apply_patch), web search off. Claude runs: the manifest's
  `allowed_tools` / `denied_tools` lists (no web, agents, skills, git or network clients). The Claude manifests have
  no CLI version field.
- `output_sha256` equals the sha256 of each `review.json`.
- 61 staged files per run, each with the sha256 of its source under `../common/` or `../bundles/<bundle>/`
  (all 244 checked).
- What we changed in the run files: only `"owner"` in each `manifest.json`, set to `"team"`. The sha256 of each
  manifest as the office wrote it is in `runs/MANIFEST-ORIGINAL-SHA256.txt`. `review.json` and `audit.txt` are as
  written; `run.json` is ours ({run, engine, bundle, worker}).

## Scoring and how to check it

Scoring ran once, after run 4, as `score_10ii.py --reviews codex --second claude` (RUNLOG.md, end). Its JSON has
sha256 `e4c2b24808722351fd2d5a16bb1554f027a10dad38873753aa01499e983b9c31`; `score.json` here is that file.
`score-swapped.txt` / `.json` are the same call with Claude first, for the record (same counts).
`score-located-codex.*` and `score-located-claude.*` are the same reviews with `--located` and each referee's two
reader files added; their counts other than the located line are those of `score.txt`.

To check: `bash research/next-paper/g1enc-referee/arm-10ii/results/reproduce.sh` from the repository root. It copies
the four reviews to `codex/b10p.json` etc. in a temporary folder (following `run.json`), checks the input sha256s
against `score-inputs.sha256` and the reader files against `score-located-inputs.sha256`, re-runs the four calls and
diffs the output against the files here. `RUNLOG.md` is our run log, written before each spawn, with the scoring
record at the end.
