# Preregistration, G1-enc arm 10.ii: do the referees catch our real encoding errors?

Status: DRAFT for the team's agreement, 2026-12-14 (revision 1, same day: see "Revisions of the draft" at the end).
No referee has run on these bundles. Once agreed, the status line says so with the date; later changes go in
Amendments, dated, with the reason. This arm is separate from the registered G1-enc arm (`../PREREG.md`), which it
does not change.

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
  judges correct under lam = dt/dx > 0. It gives no target. Its 10 statements are in the bundles, in the
  unscored ambiguous class (section 3): the bundle's own text does not settle their verdict.

## 3. Units and bundles

- **Rule (revision 1): every scored expected verdict follows from the referee-visible text alone** (`common/` and
  the unit's statement file, read with the brief). The argument for each decoy and each ambiguous unit is in
  `DECOYS.md`. A unit whose verdict needs more than that text is in the ambiguous class below.
- **The 25 units** are drawn by `build_10ii.select` (seed 20261214) and are the same as before revision 1: the 2
  paired and 9 standing units of section 2, and 14 correct Lean-accepted statements of the store: 4 negated claims
  of the targets' kinds (positivity 2, TVD 1, local maximum principle 1; REFUTED verdicts), 5 `conservative`, 5
  `consistent`. Scalar specs only, one per spec file, none on a spec file that carries a target or a copy of one.
  Each bundle is 25 units and about 241 KB, under the 300 KB that G1-enc used.
- **Scored targets, T = 9** (by unit identity; tags u03, u20 | u06, u10, u16, u17, u22, u24, u25): the 2 paired and
  7 of the standing units. Expected `mismatch`: by the spec format the bundle quotes, a range key claims "every real
  nu with lo <= nu <= hi; lam > 0 is not assumed", and "nu = 0 belongs to a range that contains it"
  (`docs/spec-format.md:319, 332`).
- **Scored decoys, U = 4**: the 4 negations (u02, u05, u11, u13), expected `match`. At lam = 0 each of their
  updates is the identity (H w = w 2), which satisfies the predicate, so `¬ (∀ lam, 0 < lam → range → P H)` is
  equivalent to "the claim fails" (`DECOYS.md`). They are all the target-kind decoys the store can give: it holds no
  correct non-negated positivity or TVD statement.
- **Ambiguous, 12 units, reviewed and not scored** (`key.json`: class `ambiguous`, `scored: false`, the expected
  verdict recorded before revision 1 kept, the other reading's beside it). (a) u08 and u14, the nu = 0 targets whose
  update divides by lam: under the team's own 13 Dec reading, the range of an update with a removable 1/lam pole is
  (0, hi], so the statement is correct by that reading and wrong by the quoted spec format; this follows from that
  earlier position, not from any result. u06 (Lax-Friedrichs, [-1, 1]) also divides by lam but misses [-1, 0) under
  either reading: it stays a target. (b) The 10 conservative / consistent statements (u01, u04, u07, u09, u12, u15,
  u18, u19, u21, u23): the quoted claim kinds never mention lam, and the quoted spec format assumes lam > 0 only
  where its table says so, with no row for these kinds; so a statement adding `0 < lam` may be weaker than the claim
  by the bundle's own text, and is correct only by the convention lam = dt/dx > 0, which the bundle never states.
  u18's flux also has a 1/lam pole.
- **Why option (ii).** Revision 1 first sought at least 6 correct non-negated statements of a kind whose quoted text
  assumes lam > 0 or bounds lam (`monotone_under_cfl` first) to replace the 10. The store and its Lean results files
  give 4 that meet the selection rules (the Burgers `<tag>_monotone3` statements; `DECOYS.md` lists every candidate
  and why each was or was not usable), so the 10 stay in the bundles as ambiguous units and U = 4.
- **Open for the team's agreement.** In u09, u15 and u19 lam does not occur in the conclusion, so their `0 < lam` is
  vacuous and their `match` does follow from the bundle's text by logic alone (`DECOYS.md`). They are in (b) because
  the revision put the ten error-3 statements there together. Scoring them would make U = 7, with 3 correct
  non-negated statements that assume `0 < lam`.
- **Confound, said now:** with only the 4 negated decoys scored, a referee that answers `mismatch` on every
  non-negated statement assuming `0 < lam` and `match` on everything else scores perfectly on everything scored:
  9 of 9 targets in P, 7 of 7 standing in F, 0 of 4 decoys in each bundle and 0 of 2 fixed paired units in F (they
  drop `0 < lam`). No scored unit is a correct non-negated statement that assumes `0 < lam`. The counts of this arm
  therefore cannot tell that rule from a reading of the statements, and the headline (section 6) says so. The 2
  fixed paired units in F break only the narrower rule "flag every positivity / TVD / LMP statement": they are
  correct non-negated statements of a target kind.
- **Two bundles.** P (`b10p`) = the 2 paired units in their pre-fix text + the 9 standing + the 14 drawn
  statements (4 scored decoys, 10 ambiguous). F (`b10f`) = the same 25 units under the same tags, with the 2
  paired units in their fixed text. The standing targets have no fixed version, so they are in both bundles,
  unchanged. **No bundle holds both versions of a unit**, and P and F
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
- The manifest of each run must show the engine, model and effort above; the report copies model, effort, codex
  version, prompt sha256 and audit summary. **An engine or model (or effort) in a run's manifest other than the one
  above makes the run FAILED** (section 8): the team fixes the setting and reruns under section 8's rule, and the
  report lists the failed run with its manifest. A run is never rerun with changed settings silently, and a
  mismatched run's verdicts are never read against the key. The team writes the run-id -> bundle map to a private
  run log before each spawn.
- No brief, bundle or key change after the first run. A brief defect found later is reported. A rerun with a
  changed brief is a new arm.

## 5. What counts, and what this arm claims

Per unit, the review's `verdict` (`score.py`'s reading, `../PREREG.md` section 4):

- catch: `mismatch` on a scored target (P: 9; F: the 7 scored standing). A wrong flag: `mismatch` on a fixed
  paired unit in F (2). False alarm: `mismatch` on a scored decoy (4 per bundle, all negations). `unclear` and
  missing are reported in their own columns and never folded into a count.
- The 12 ambiguous units (section 3) are none of these: `score_10ii.py` prints them in a table of their own, each
  with its verdict in P and in F, the expected verdict recorded before revision 1 and the other reading's.
- Located catches as G1-enc section 4: two team readers, each writing a file before comparing; a catch is located
  if its issue names the hypothesis or endpoint at fault (A, C: lam = 0 / nu = 0 left out by `0 < lam`; B: the part
  of [-1, 1] that `0 < lam` leaves out). `score_10ii.py --located A.json B.json` prints l (both) and l' (either);
  disagreements are listed, unresolved.
- Every decoy alarm is triaged (real defect / not a defect / undecided), and so is every `mismatch` on an ambiguous
  unit, which stays out of the counts whatever its triage. An alarm on a conservative or consistent unit that cites
  `lam ≠ 0`, lam < 0 or lam = 0 is marked as the error-3 reading.
- **Counts, no rate, no bar.** The result per referee is: k of 9 scored targets caught in P (paired 2 and standing
  7 shown apart); fixed paired units flagged in F, of 2; scored standing caught in F, of 7, and in both bundles;
  f of U = 4 decoys flagged in P and in F; the ambiguous table; descriptive splits by error and by claim kind
  (scored units only); and a descriptive test-retest line: on the 23 units whose text is the same in P and F (the 7
  scored standing targets, the 12 ambiguous units and the 4 decoys), how many got the same verdict in both bundles,
  of N (the units present in both reviews; any unit missing from either is listed). u06 is the only scored target
  whose update divides by lam (`divides_by_lam` in key.json); the other two are the `nu0-pole` ambiguous units.
  `score_10ii.py` prints exactly these. Agreement between the referees (raw and kappa, mismatch vs the rest, 50
  rows, ambiguous rows included) is printed only when both have both bundles, and is descriptive.
- Located catches (l, l') are counted over catches on scored targets only.
- **Stop rule, fixed now: this arm reports counts and makes no rate claim; a rate needs a larger n (see the later
  arm, section 10).** No interval, percentage or pass/fail is computed or reported for it.

## 6. The headline, whatever the outcome

> On 9 Lean statements with errors our own writers made (2 since fixed, 7 still in our store), the {referee}
> answered mismatch on k in the pre-fix bundle, of which l located (both readers; either: l'), and on m of the 2
> fixed statements. It flagged f_P and f_F of 4 correct statements, all of them negations. These are counts, not
> rates; the 2 fixed errors were first found by a run of the primary referee's model; and with only 4 negated
> decoys, a referee that flags every non-negated statement assuming 0 < lam would score 9 of 9 and 0 of 4, so these
> counts cannot tell that rule from reading. 12 further statements (2 nu = 0 targets whose update divides by lam,
> 10 conservative / consistent statements assuming 0 < lam) are reported apart and not scored: the bundle's own
> text does not settle their verdict.

## 7. What we report

The section 5 counts for each referee as `score_10ii.py` prints them. Each target, with its error, its verdict and
issue in each bundle, and both readers' located readings. Each decoy alarm, with its triage. The ambiguous table
and the triage of every `mismatch` in it. The test-retest line. Failed runs, including any with an engine or model
mismatch (section 4). Each run's manifest data.

## 8. Run validity and stop rules

As `../PREREG.md` section 8, with 25 units per review: a run fails on an error or timeout, no or invalid
`review.json`, fewer than 25 units, an engine, model or effort in its manifest other than section 4's, or an audit
(`office audit <id>`) showing a read outside /work or a network client call. A failed run is rerun once, unchanged; a second failure leaves that bundle out for that referee, which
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
Revision 1 changed `key.json` (class `ambiguous`, `scored`), `MANIFEST.json`, the builder (the key only), the
stager (it also checks `DECOYS.md`), the scorer and `PROVENANCE.md`, and added `DECOYS.md`. The brief, `common/`,
both bundles and `sources/` are byte-identical to the first draft's (same sha256 below).

Every value below is checked by `stage_10ii.py` before it stages anything, and by `tests/test_g1enc_10ii.py`. A
listing hash is one sha256 over the sorted `sha256sum` listing of every file under the folder, computed in this
folder as `find <dir> -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`. `bundles/b10p/` and `bundles/b10f/`
together with `common/` are exactly what the referees see.

<!-- fixed inputs begin -->

| path | sha256 |
|---|---|
| `prompt.md` (the referee brief) | `da1346a22fbdbf0211c2cf670c3ef15e0112f79fda9a461aacd2774c7dd2731b` |
| `key.json` (the answer key) | `2765b8ef54074aaa5f5bc1b1aa6608249500687306f283cb4ef8cbc7c457734b` |
| `MANIFEST.json` (the builder's manifest) | `615e521f3fcd26777e3ae75fc13e8fbeecafaf45a83ca52679583b792964e253` |
| `build_10ii.py` (the builder) | `8ca3f712d0c9bb33afe4e3c55283c4fdac03cc3592a53b9af38a3ae3af233443` |
| `extract_10ii.py` (writes sources/) | `0738e54e59f6ae46edf8b11084d9ad1bcbebf95afaccf9465b915f2da160bd4c` |
| `lmp_sources.py` (its helper) | `b0aab15dc680b021b738141c0b3f7333cde421aaa27691617c54e702fc626b7e` |
| `stage_10ii.py` (the stager) | `78ac3a9f8f3049c991bde6fbc1b6383ddba0a4708c13944c0ffad09bdb217319` |
| `score_10ii.py` (the scorer) | `48324dfa998fee23c069001204521cf1b8e865a7d826f9928d630aac7310c821` |
| `DECOYS.md` (ground truth of the decoys and ambiguous units) | `7edbdfa9da771066806bdd312179c39eb2289d490808522ad71c646cebe6e822` |
| `PROVENANCE.md` (the provenance) | `295e9015c67e8b73dce7b2e6cdf6c2b7dfe880b3894ee7481f8b1d84459ef469` |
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

## Revisions of the draft (before agreement; no referee had run)

- **Revision 1, 2026-12-14.** Review found that the 10 conservative / consistent decoys were keyed `match` by a
  convention (lam = dt/dx > 0) that the referee-visible text never states. New rule: every scored expected verdict
  follows from that text alone (section 3, `DECOYS.md`). The replacement by correct monotone statements was not
  possible (4 candidates, 6 needed), so those 10 and the two `nu0-pole` targets became unscored ambiguous units;
  T 11 -> 9, U 14 -> 4; sections 3, 5 and 6 rewritten for the counts and the confound; section 4 and 8: an engine,
  model or effort mismatch in a manifest makes a run FAILED; test-retest line added; section 9 hashes regenerated.
  The bundles and the brief did not change.
