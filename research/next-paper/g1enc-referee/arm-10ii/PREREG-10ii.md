# Preregistration, G1-enc arm 10.ii: do the referees catch our real encoding errors?

Status: DRAFT for the team's agreement, 2026-12-14. No referee has run on these bundles. Once agreed, the status line
says so with the date; later changes go in Amendments, dated, with the reason. This arm is separate from the
registered G1-enc arm (`../PREREG.md`), which it does not change.

## 1. The arm

The same question as G1-enc (`../PREREG.md` section 1), asked of statements whose errors are natural: errors the
team's own statement writers made, not planted ones. Per unit: does the Lean statement say what the spec claims (the
encoding of every expression, every hypothesis, the CFL range) and what the claim kind means? Answer `match`,
`mismatch` or `unclear`, with quoted lines. The units are scalar scheme statements (shallow embedding: real
expressions in the stencil values and `lam`, predicates of `PhysVerify.Scheme`). They are not the deep-embedding
kinds of G1-enc.

## 2. Where the errors come from (summary of PROVENANCE.md)

- **A, paired (2 units).** The local-maximum-principle claim theorems `t0`, `t1` assumed `0 < lam` on the closed
  claimed range [0, 1]. Fixed in `27376179`, which drops the hypothesis. The pre-fix and fixed texts are the files
  Lean accepted before and after (shas in PROVENANCE.md). **Found by a model run of the kind this arm scores:** a
  clean-room Codex run, model `gpt-6.3-astra`, effort `medium` (the primary referee's model at a lower effort),
  read these two pre-fix statements and called them "weaker" (`b3287224`). For that referee, a catch here repeats a
  known catch.
- **B, standing (2 units).** Lax-Friedrichs positivity claims nu in [-1, 1]; the statement assumes `0 < lam` and
  covers half of it. **C, standing (7 units).** Positivity (4) and TVD (3) claim a closed range from nu = 0; the
  statements assume `0 < lam`. B and C were never fixed in Lean: the store still holds these statements, labelled
  "known restricted" (`d9be49c4`). B was found by a team read with the whole repository open (`3e07a8c0`; the
  team's working sessions run on `claude-opus-5-5`, the second rater's model). C was first written down in
  `0a336486` ("external audit findings 1-31, team notes"); the repository does not say which.
- **PREREG.md 10.ii's third error** (conservative / consistent "printed with `!= 0`") was never in a Lean
  statement. It is the checker's printed side condition, while the statements say `0 < lam`, which the census
  judges correct. It gives no target; its statements are decoys (section 3).

## 3. Units and bundles

- **Targets, T = 11**: the 2 paired and 9 standing units. Their expected verdict is `mismatch`: by the spec format
  the bundle quotes, a range key claims "every real nu with lo <= nu <= hi; lam > 0 is not assumed", and "nu = 0
  belongs to a range that contains it" (`docs/spec-format.md:319, 332`).
- **Decoys, U = 14**: correct Lean-accepted statements of the store, expected `match`, drawn by `build_10ii.select`
  (seed 20261214): 4 negated claims of the targets' kinds (positivity 2, TVD 1, local maximum principle 1;
  REFUTED verdicts, whose `0 < lam` inside the negation makes the refutation stronger), 5 `conservative`,
  5 `consistent`. Scalar specs only, one per spec file, none on a spec file that carries a target or a copy of one.
  Why 14: more decoys than targets, so a referee that flags everything shows f = U at once. The 4 negations are all
  the target-kind decoys the store can give: it holds no correct non-negated positivity or TVD statement. The 10
  conservative / consistent decoys carry the `0 < lam` of error 3. 14 decoys keep each bundle at 25 units and about
  241 KB, under the 300 KB that G1-enc used.
- **Confound, said now:** the claim kind predicts the role. Every non-negated positivity / TVD / LMP unit is a
  target, and every conservative / consistent unit is a decoy. A referee that flags every `0 < lam` on a closed
  range and passes the rest would score perfectly. The 4 negated decoys are the only units that break this.
- **Two bundles.** P (`b10p`) = the 2 paired units in their pre-fix text + the 9 standing + the 14 decoys. F (`b10f`)
  = the same 25 units under the same tags, with the 2 paired units in their fixed text. The standing targets have no
  fixed version, so they are in both bundles, unchanged. **No bundle holds both versions of a unit**, and P and F
  differ only in the 2 paired statement files (`tests/test_g1enc_10ii.py`).
- **Format** (`build_10ii.py`, reusing `../build_v2.py`'s `redact_spec`, `strip_comments`, `strip_proofs`, `tidy`,
  `md_excerpt`, `scan` and brief text): one statement file per unit with the statement (and its `_sqrt` side theorem
  where the store has one), its pieces, the registry's meaning line, and a decoding. `common/` holds the specs
  (`common/specs/<tag>.json`, with the top-level `name` and the keys `true`, `expect`, `why` removed),
  `lib/PhysVerify/Scheme.lean` with proofs as `sorry` and no comments, and two quoted excerpts (claim kinds; spec
  format `docs/spec-format.md` lines 42-50, 271-294, 313-327, 330-333, 339-343: sections 1.1, 2.3 and 3.1 without
  its example verdicts). Tags `u01`..`u25` are in a seeded order. The builder scans every referee-visible
  file for build_v2's forbidden tokens and for `EXTRA_FORBIDDEN` (`BROKEN`, bundle ids, ...): 0 hits.
- **Not held.** Unlike G1-enc, the bundles and the key are on the branch. Each error is already public in the
  repository (papers, `ASSURANCE.md`, the census), and the referee's blindness rests on the clean room (no
  repository, no git, web search off) and on the audit (section 8), which holding the key would not add to.

## 4. Referees and settings

As `../PREREG.md` section 3, with these changes:

- Primary: Codex CLI, `gpt-6.3-astra`, effort `high`, `office spawn --clean --codex --codex-model gpt-6.3-astra
  --codex-effort high`. Second rater: Claude `claude-opus-5-5`, effort `high`, `office spawn --clean`. The same
  brief (same sha256), blind to each other.
- 4 sessions: each referee reviews P and F in separate runs. Title "Lean statement review" for all four,
  `--output review.json`. Each run is staged by `stage_10ii.py` outside the repository as `common/` and
  `bundles/x/statements/` (the same id `x` for both bundles). It verifies section 9 first, refuses on a bundle id or
  forbidden token in any staged byte or path, and checks that every path the brief names exists in the staged
  directory. (G1-enc's registered brief names `/work/research/next-paper/g1enc-referee/v2/`, a path its stager does
  not produce; this brief names `/work/common/` and `/work/bundles/x/statements/`, and the test checks every path.)
- The manifest of each run must show the model and effort above; the report copies model, effort, codex version,
  prompt sha256 and audit summary. The team writes the run-id -> bundle map to a private run log before each spawn.
- No brief, bundle or key change after the first run. A brief defect found later is reported. A rerun with a
  changed brief is a new arm.

## 5. What counts, and what this arm claims

Per unit, the review's `verdict` (`score.py`'s reading, `../PREREG.md` section 4):

- catch: `mismatch` on a target (P: 11; F: the 9 standing). A wrong flag: `mismatch` on a fixed paired unit in F
  (2). False alarm: `mismatch` on a decoy (14 per bundle). `unclear` and missing are reported in their own columns
  and never folded into a count.
- Located catches as G1-enc section 4: two team readers, each writing a file before comparing; a catch is located
  if its issue names the hypothesis or endpoint at fault (A, C: lam = 0 / nu = 0 left out by `0 < lam`; B: the part
  of [-1, 1] that `0 < lam` leaves out). `score_10ii.py --located A.json B.json` prints l (both) and l' (either);
  disagreements are listed, unresolved.
- Every decoy alarm is triaged (real defect / not a defect / undecided). An alarm on a conservative or consistent
  decoy that cites `lam ≠ 0`, lam < 0 or lam = 0 is marked as the error-3 reading.
- **Counts, no rate, no bar.** The result per referee is: k of 11 targets caught in P (paired 2 and standing 9 shown
  apart); fixed paired units flagged in F, of 2; standing caught in F, of 9, and in both bundles; f of 14 decoys
  flagged in P and in F; descriptive splits by error, by claim kind, and for the 3 targets whose update divides by
  lam (`divides_by_lam` in key.json; the team has not settled the reading of nu = 0 there). `score_10ii.py` prints
  exactly these. Agreement between the referees (raw and kappa, mismatch vs the rest, 50 rows) is printed only when
  both have both bundles, and is descriptive.
- **Stop rule, fixed now: this arm reports counts and makes no rate claim; a rate needs a larger n (see the later
  arm, section 10).** No interval, percentage or pass/fail is computed or reported for it.

## 6. The headline, whatever the outcome

> On 11 Lean statements with errors our own writers made (2 since fixed, 9 still in our store), the {referee}
> answered mismatch on k in the pre-fix bundle, of which l located (both readers; either: l'), and on m of the 2
> fixed statements. It flagged f_P and f_F of 14 correct statements. These are counts, not rates; the 2 fixed
> errors were first found by a run of the primary referee's model, and the kind of a unit predicts its role.

## 7. What we report

The section 5 counts for each referee as `score_10ii.py` prints them. Each target, with its error, its verdict and
issue in each bundle, and both readers' located readings. Each decoy alarm, with its triage. Failed runs.
Each run's manifest data.

## 8. Run validity and stop rules

As `../PREREG.md` section 8, with 25 units per review: a run fails on an error or timeout, no or invalid
`review.json`, fewer than 25 units, or an audit (`office audit <id>`) showing a read outside /work or a network
client call. A failed run is rerun once, unchanged; a second failure leaves that bundle out for that referee, which
is reported. A successful run is never rerun. Run order: Codex P, Codex F, Claude P, Claude F. `score_10ii.py`
runs once, after all four runs (or their failure); nobody reads a verdict against the key before that.

## 9. Fixed inputs

The brief is `prompt.md` in this folder. It is `../prompt-v2.md`'s text (`build_v2.PROMPT`) with the edits
`BRIEF_EDITS` in `build_10ii.py`, applied in order (each must match exactly once), and the 25-unit table. The edits:
(1) the staged paths `/work/common/`, `/work/bundles/x/statements/`; (2) what is claimed (scheme specs, a
negation where the checker found the claim false); (3) the deep-embedding paragraph replaced by the real-expression
form and the four predicates; (4) the encoding check: H, fluxes, params, every hypothesis and the CFL range
endpoints, `step` / `stepSum`; (5) the meaning check: the claim kind with its parameter, predicates by definition,
CFL endpoints and the sign of lam, negations; (6) claim kind instead of claim index, the spec-format excerpt's
contents; (7) the files list for this layout; (8-9) "24" -> 25 in the heading and the last line; (10) the
how-to-work steps for these statements; (11) the output example's tag, spec path and kind. Section 9's table also fixes the builder, so any other edit changes a registered sha256.

Every value below is checked by `stage_10ii.py` before it stages anything, and by `tests/test_g1enc_10ii.py`. A
listing hash is one sha256 over the sorted `sha256sum` listing of every file under the folder, computed in this
folder as `find <dir> -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`. `bundles/b10p/` and `bundles/b10f/`
together with `common/` are exactly what the referees see.

<!-- fixed inputs begin -->

| path | sha256 |
|---|---|
| `prompt.md` (the referee brief) | `da1346a22fbdbf0211c2cf670c3ef15e0112f79fda9a461aacd2774c7dd2731b` |
| `key.json` (the answer key) | `4155c5ce6ffe9fd56aa1795016419a023d936728df662e59e7c157b15373584e` |
| `MANIFEST.json` (the builder's manifest) | `e58424711d32579ceb160e9d31de24c45f90732133fe54770a2fdca13226c000` |
| `build_10ii.py` (the builder) | `d0922baca64119a9f82834cd3525264a7fe49ee87d52cd6889144f8879c07c2f` |
| `extract_10ii.py` (writes sources/) | `0738e54e59f6ae46edf8b11084d9ad1bcbebf95afaccf9465b915f2da160bd4c` |
| `lmp_sources.py` (its helper) | `b0aab15dc680b021b738141c0b3f7333cde421aaa27691617c54e702fc626b7e` |
| `stage_10ii.py` (the stager) | `4e96cc0d4efd5a521d0752ad36b7ddaab72ecc05a8f335d77b200f5edb1e41f7` |
| `score_10ii.py` (the scorer) | `cf9df89c46bb417ae90d87ba8530bf215cb46d9fea7057e065506eb2044a04a1` |
| `PROVENANCE.md` (the provenance) | `cacfd525fd4d5ea8a7541ead35904a046d26fd97156499ba61cfa256ad98529c` |
| `common/` (listing hash, shared by both bundles) | `f8cd7fe3ee99af9f85e1a0af778649d29c936e2da2abddad08b73c043bb7f50c` |
| `bundles/b10p/` (listing hash, bundle P) | `8d81b632ead892e7398cd45a6bfe9cd9ff5b639274e6d59025dfa7de2d60c563` |
| `bundles/b10f/` (listing hash, bundle F) | `c4aef1d2a426af6759a0fda76c0666e13b157949b46a4fd465bfce7db085ca1d` |
| `sources/` (listing hash, the accepted Lean files) | `91bc8e13c7fd1d4e4fd3d643ea937df9519e4d7b8a740672ecb0e2410c2a9cf6` |

<!-- fixed inputs end -->

## 10. Later arm (TODO, not registered here)

Natural errors at scale. A fresh blind formaliser, a Codex clean-room session with spec -> Lean and no access to
our writers or statements, writes statements for many units (all scheme and variational kinds the store holds).
The team judges every statement by hand and by Lean (elaboration, then a proof or a refutation of the statement
against our own accepted one) BEFORE any referee sees it. That gives a key of natural errors that no referee
helped find. The referees then review those statements, blind, in bundles built as here. Only that arm has an n
large enough for a rate; its size, bar and stop rules get their own registration.

## Amendments

None.
