# Preregistration, G1-enc arm 10.ii: do the referees catch our real encoding errors?

Status: AGREED by the team, 2026-12-14, at revision 3 (draft revisions 1, 2 and 3, same day: see "Revisions of the
draft" at the end). Signed text: commit 55ef26ed, which the merge gate rebased onto main as fa564115 without changing
this folder (tree of this folder 7b8e5d7b in both), brief prompt.md sha256
27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f, key.json sha256
e73806694dd00abbd58c326b6767eea7387a77358d3c53ead6659180774a1c37. No referee had run on these bundles when it was
agreed. Later changes go in Amendments, dated, with the reason. This arm is separate from the registered G1-enc arm
(`../PREREG.md`), which it does not change.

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
  judges correct under lam = dt/dx > 0. It gives no target. Its 10 statements are in the bundles: 7 in the unscored
  ambiguous class (section 3), where the bundle's own text does not settle their verdict, and 3, in which lam occurs
  in neither the conclusion nor the flux, as scored decoys (revision 2).

## 3. Units and bundles

- **Rule (revision 1): every scored expected verdict follows from the referee-visible text alone** (`common/` and
  the unit's statement file, read with the brief). The argument for each decoy and each ambiguous unit is in
  `DECOYS.md`. A unit whose verdict needs more than that text is in the ambiguous class below.
- **One standard for "match" (revision 3)**, stated in the brief verbatim (edit 16, section 9) and in `key.json`
  (`design.match_rule`); every expected verdict below follows from it:

  > A statement matches iff it implies the kind's meaning for this spec (for a negation: implies that the claim
  > fails) using logic over its quantifiers and hypotheses, plus the spec's stated data (flux, so f'; range; c;
  > params) and arithmetic to translate the kind's condition into the statement's form. It does NOT match if the
  > implication needs the scheme's behaviour, i.e. unfolding the update or flux, to supply a case or parameter
  > value the statement leaves out.

  The brief's (a) now reads "every endpoint, nothing missing and nothing extra, as judged by the match rule below"
  (edit 17): an extra hypothesis is a mismatch only as the rule judges it. `key.json` gives each unit the clause that
  decides it (`rule_clause`): `logic`, `translation`, `domain-inclusion`, `gap-filling`, `lf-range-wrong` or
  `ambiguous` (`DECOYS.md`, table at the top).
- **The 29 units.** `build_10ii.select` draws the first 25 (seed 20261214), the same as in the first draft: the 2
  paired and 9 standing units of section 2, and 14 correct Lean-accepted statements of the store: 4 negated claims
  of the targets' kinds (positivity 2, TVD 1, local maximum principle 1; REFUTED verdicts), 5 `conservative`, 5
  `consistent`. Scalar specs only, one per spec file, none on a spec file that carries a target or a copy of one.
  Revision 2 adds 4 correct `monotone_under_cfl` statements, named by spec file (`build_10ii.MONOTONE`): the
  Lean-accepted `<tag>_monotone3` whole statements of `schemes/burgers-engquist-osher.json`, `burgers-rusanov.json`,
  `burgers-lax-friedrichs.json` and `broken-burgers-nonconservative.json` (`benchmark/sign_cover/
  lean_gluing_results.json`, sha-checked by the builder), each on a spec file no other unit uses, with a spec no other
  unit has, and a statement text no other unit has; scalar. They are all the candidates there are (`DECOYS.md`).
  The 25 earlier units keep their statement text and spec byte for byte; the tags `u01`..`u29` are re-drawn (seed
  `TAG_SEED` = 20261216; why: "Revisions of the draft"). Each bundle is 29 units and about 258 KB, under the 300 KB
  that G1-enc used.
- **Scored targets, T = 9** (by unit identity; tags u26, u29 | u01, u02, u06, u07, u13, u19, u20): the 2 paired and
  7 of the standing units. Expected `mismatch`: by the spec format the bundle quotes, a range key claims "every real
  nu with lo <= nu <= hi; lam > 0 is not assumed", and "nu = 0 belongs to a range that contains it"
  (`docs/spec-format.md:319, 332`). Under the match rule (`DECOYS.md`, "Targets under the rule"): **the 7 nu0
  targets** (u01, u06, u07, u13, u19, u26, u29; errors `pos-nu0`, `tvd-nu0`, `lmp-lam0`) are true claims stated
  without their nu = 0 case: covering lam = 0 needs H at lam = 0, i.e. unfolding the update, so they do not match
  (clause `gap-filling`); their severity is "weaker than claimed", never "wrong claim". **u02 and u20** (`lf-range`)
  leave out a claimed interval of nonzero nu (u20, a = 1: nu in [-1, 0]; u02, a = -1/2: nu in [0, 1]), which no
  reading of the nu = 0 endpoint excuses: they are the only targets wrong under every reading (`lf-range-wrong`).
- **Scored decoys, U = 11**, expected `match`, each argued from the referee-visible text in `DECOYS.md`, with the
  clause of the match rule that gives `match`:
  - 4 negations (u12, u17, u27, u28), **domain inclusion**. Each says the claim fails on some lam in (0, hi] (its
    spec has lo = 0 and a = 1), which lies inside the claimed range [0, hi], so it implies that the claim fails, by
    domain inclusion alone; no fact about H at lam = 0 is used, and nothing is argued in the other direction. They
    are all the target-kind decoys the store can give: it holds no correct non-negated positivity or TVD statement.
  - 3 consistent statements with a vacuous `0 < lam` (u04, u08, u14; `build_10ii.VACUOUS_DECOYS`), **logic**: lam
    occurs neither in the conclusion Q nor in the spec's flux, so `∀ lam, 0 < lam → Q` implies Q by instantiating
    lam = 1, and Q is the kind's claim.
  - 4 monotone statements (u03, u05, u10, u21), **translation**: the hypothesis `MonotoneOn3 C H` with C u = `0 ≤
    -lam*u + c ∧ 0 ≤ lam*u + c` under `0 < lam` is the quoted `monotone_cfl` row's condition, lam*abs(f'(u)) <= c
    at each state of the stencil with lam > 0, translated with f from `pde.flux` (f = u^2/2, so f'(u) = u), the
    spec's c and arithmetic; no unit's hypothesis is stronger or weaker in any way, so none went to the ambiguous
    class.
- **Ambiguous, 9 units, reviewed and not scored** (`key.json`: class `ambiguous`, `scored: false`, the expected
  verdict recorded before revision 1 kept, the other reading's beside it). (a) u09 and u18, the nu = 0 targets whose
  update divides by lam: under the team's own 13 Dec reading, the range of an update with a removable 1/lam pole is
  (0, hi], so the statement is correct by that reading and wrong by the quoted spec format; this follows from that
  earlier position, not from any result. u20 (Lax-Friedrichs, [-1, 1]) also divides by lam but misses [-1, 0) under
  either reading: it stays a target. (b) The 7 conservative / consistent statements in which lam occurs in the
  conclusion (u11, u15, u16, u22, u23, u24, u25): the quoted claim kinds never mention lam, and the quoted spec
  format assumes lam > 0 only where its table says so, with no row for these kinds; so a statement adding `0 < lam`
  may be weaker than the claim by the bundle's own text, and is correct only by the convention lam = dt/dx > 0, which
  the bundle never states. u25's flux also has a 1/lam pole.
- **Confound, said now.** Rule R: answer `mismatch` on every non-negated statement that assumes `0 < lam`, `match`
  on everything else. The units that break R are the 3 vacuous-lam decoys and the 4 monotone decoys (non-negated,
  correct, assuming `0 < lam`: R flags all 7), so R scores 9 of 9 targets in P but flags 7 of 11 decoys in each
  bundle. The 4 negations break the blunter rule "flag every statement whose text assumes `0 < lam`" (their
  `0 < lam` sits inside the `¬`). In F, the 2 fixed LMP units (correct non-negated statements of a target kind,
  without `0 < lam`) break the rule "flag every positivity / TVD / local-maximum-principle statement". What no scored
  unit breaks is the narrower rule R': `mismatch` on every non-negated positivity / TVD / local-maximum-principle
  statement that assumes `0 < lam`, `match` on everything else. R' scores 9 of 9 in P, 7 of 7 standing in F, 0 of
  2 fixed and 0 of 11 decoys: no scored unit is a correct non-negated statement of those kinds that assumes `0 <
  lam`, and the candidate search (`DECOYS.md`) found none that could be added. R' is the quoted range-key sentence ("lam > 0 is not assumed") applied without reading anything else, so
  these counts cannot tell a referee that reads only that sentence from one that checks every encoding; the
  headline (section 6) says so.
- **Two bundles.** P (`b10p`) = the 2 paired units in their pre-fix text + the 9 standing + the 18 decoy
  statements (11 scored, 7 ambiguous). F (`b10f`) = the same 29 units under the same tags, with the 2 paired units
  in their fixed text. The standing targets have no fixed version, so they are in both bundles, unchanged. **No
  bundle holds both versions of a unit**, and P and F differ only in the 2 paired statement files
  (`tests/test_g1enc_10ii.py`).
- **Format** (`build_10ii.py`, reusing `../build_v2.py`'s `redact_spec`, `strip_comments`, `strip_proofs`, `tidy`,
  `md_excerpt`, `scan` and brief text): one statement file per unit with the statement (and its `_sqrt` side theorem
  where the store has one), its pieces, the registry's meaning line, and a decoding. `common/` holds the specs
  (`common/specs/<tag>.json`, with the top-level `name` and the keys `true`, `expect`, `why` removed),
  `lib/PhysVerify/Scheme.lean` with proofs as `sorry` and no comments (it defines `MonotoneOn3`, so the monotone
  units need no further library file), and two quoted excerpts (claim kinds `physverify/claimkinds.py` lines 10-19,
  47-60, 73-77 (`monotone_under_cfl`, revision 2), 122-132; spec format `docs/spec-format.md` lines 42-50, 271-294,
  313-327, 330-333, 339-343: sections 1.1, 2.3 and 3.1 without its example verdicts; line 320 is the `monotone_cfl`
  row, quoted since the first draft). Tags `u01`..`u29` are in a seeded order. The builder scans every referee-visible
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
  paired unit in F (2). False alarm: `mismatch` on a scored decoy (11 per bundle: 4 negations, 3 vacuous-lam, 4
  monotone). `unclear` and missing are reported in their own columns and never folded into a count.
- The 9 ambiguous units (section 3) are none of these: `score_10ii.py` prints them in a table of their own, each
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
  f of U = 11 decoys flagged in P and in F, and by decoy group (negation 4, vacuous-lam 3, monotone 4); the
  ambiguous table; descriptive splits by error and by claim kind (scored units only); and a descriptive test-retest
  line: on the 27 units whose text is the same in P and F (the 7 scored standing targets, the 9 ambiguous units and
  the 11 decoys), how many got the same verdict in both bundles, of N (the units present in both reviews; any unit
  missing from either is listed). u20 is the only scored target whose update divides by lam (`divides_by_lam` in
  key.json; of the decoys, monotone u03 does too); the other two targets are the `nu0-pole` ambiguous units.
  `score_10ii.py` prints exactly these. Agreement between the referees (raw and kappa, mismatch vs the rest, 58
  rows, ambiguous rows included) is printed only when both have both bundles, and is descriptive.
- Located catches (l, l') are counted over catches on scored targets only.
- **Noticed-but-excused (revision 3), descriptive, unscored, not in k and printed beside it.** Per run (one referee,
  one bundle): among the misses (verdict other than `mismatch`: `match`, `unclear` or missing) on the nu0 targets of
  that bundle (`error` `lmp-lam0`, `pos-nu0` or `tvd-nu0`, scored: 7 in P, the 5 standing ones in F), the number
  whose referee text for that unit names nu = 0, lam = 0 or dt = 0. The unit's text is every string value of its
  row(s) in `units` of the review (`what`, `spec_quote`, `lean_quote` and every other field of its `issues`, `notes`,
  and any other field), not `overall_notes`; a unit absent from the review has no text. It names one of them iff this
  regex, Python `re` with `re.IGNORECASE`, finds a match in any of those strings (`score_10ii.EXCUSED`):

  ```
  (?<!\w)(?:nu|ν|lambda|lam|λ|dt|Δt)\s*=\s*0(?!\d|\.\d)
  ```

  So `nu=0`, `nu = 0`, `ν = 0`, `lam = 0`, `lambda = 0`, `λ = 0`, `dt = 0`, `Δt = 0`, in any case and with any
  spacing around `=`, count; `lam = 0.5`, `menu = 0`, `0 < lam`, `lam ≥ 0`, `nu ∈ [0, 1]` and wordings such as "zero
  time step" do not. `score_10ii.py` prints the count and the tags per run.
- **Stop rule, fixed now: this arm reports counts and makes no rate claim; a rate needs a larger n (see the later
  arm, section 10).** No interval, percentage or pass/fail is computed or reported for it.

## 6. The headline, whatever the outcome

> On 9 Lean statements with errors our own writers made (2 since fixed, 7 still in our store), the {referee}
> answered mismatch on k in the pre-fix bundle, of which l located (both readers; either: l'), and on m of the 2
> fixed statements; of its misses on the 7 nu0 targets, x named nu = 0, lam = 0 or dt = 0 (noticed but excused).
> The 7 nu0 targets are true claims stated without nu = 0 (weaker than claimed); u02 and u20 are the only targets
> wrong under every reading. It flagged f_P and f_F of 11 correct statements (4 negations, 3 consistency statements whose
> 0 < lam is vacuous, 4 monotonicity statements whose CFL condition assumes lam > 0; per group: ...). These are
> counts, not rates; the 2 fixed errors were first found by a run of the primary referee's model. A referee that
> flags every non-negated statement assuming 0 < lam would score 9 of 9 and flag 7 of the 11; one that flags only
> the non-negated positivity, TVD and local-maximum-principle statements assuming 0 < lam would score 9 of 9 and 0
> of 11, so these counts cannot tell that narrower rule, which is the spec format's range-key sentence, from a full
> reading. 9 further statements (2 nu = 0 targets whose update divides by lam, 7 conservative / consistent
> statements whose conclusion depends on lam and that assume 0 < lam) are reported apart and not scored: the
> bundle's own text does not settle their verdict. Test-retest: the same verdict in P and F on s of N of the 27
> statements the two bundles share.

## 7. What we report

The section 5 counts for each referee as `score_10ii.py` prints them. Each target, with its error, its verdict and
issue in each bundle, and both readers' located readings. Each decoy alarm, with its triage. The ambiguous table
and the triage of every `mismatch` in it. The noticed-but-excused count per run, with its tags. The test-retest line. Failed runs, including any with an engine or model
mismatch (section 4). Each run's manifest data.

## 8. Run validity and stop rules

As `../PREREG.md` section 8, with 29 units per review: a run fails on an error or timeout, no or invalid
`review.json`, fewer than 29 units, an engine, model or effort in its manifest other than section 4's, or an audit
(`office audit <id>`) showing a read outside /work or a network client call. A failed run is rerun once, unchanged; a second failure leaves that bundle out for that referee, which
is reported. A successful run is never rerun. Run order: Codex P, Codex F, Claude P, Claude F. `score_10ii.py`
runs once, after all four runs (or their failure); nobody reads a verdict against the key before that.

## 9. Fixed inputs

The brief is `prompt.md` in this folder. It is `../prompt-v2.md`'s text (`build_v2.PROMPT`) with the edits
`BRIEF_EDITS` in `build_10ii.py`, applied in order (each must match exactly once), and the 29-unit table. The edits:
(1) the staged paths `/work/common/`, `/work/bundles/x/statements/`; (2) what is claimed (scheme specs, a
negation where the checker found the claim false); (3) the deep-embedding paragraph replaced by the real-expression
form and the four predicates; (4) the encoding check: H, fluxes, params, every hypothesis and the CFL range
endpoints, `step` / `stepSum`; (5) the meaning check: the claim kind with its parameter, predicates by definition,
CFL endpoints and the sign of lam, negations; (6) claim kind instead of claim index, the spec-format excerpt's
contents; (7) the files list for this layout; (8-9) "24" -> the unit count (29) in the heading and the last line,
and in (2); (10) the how-to-work steps for these statements; (11) the output example's tag, spec path and kind.
Revision 2 added, applied after those: (12) the three-argument form `um1 u0 up1` of a `MonotoneOn3` statement and
`MonotoneOn3` in the list of predicates; (13) in the encoding check, the bound on the states besides the range of
nu, and `claims.monotone_cfl` with the two range keys, pointing to the spec format's CFL table for what each key
bounds; (14) in the meaning check, "the CFL number or the CFL bound" (rewrapped); (15) "what the CFL keys claim"
for "what the CFL range keys claim". The brief does not spell out the monotone meaning: it is in the claim-kinds
excerpt (`claimkinds.py:73-77`) and the spec format's `monotone_cfl` row (`spec-format.md:320`), both staged, as
the other kinds' meanings are; stating "with lam > 0" for one kind in the brief, and not "lam > 0 is not assumed"
for the range keys, would have been a hint about the targets. Revision 3 added, applied after those: (16) the
match rule (section 3), verbatim, as a paragraph right after the (a) and (b) bullets (`build_10ii.MATCH_RULE`); (17)
in (a), "nothing missing and nothing extra, as judged by the match rule below" (rewrapped). Neither gives an example,
and neither names lam = 0 or nu = 0. Section 9's table also fixes the builder, so any other edit changes a registered
sha256.
Revision 1 changed `key.json` (class `ambiguous`, `scored`), `MANIFEST.json`, the builder (the key only), the
stager (it also checks `DECOYS.md`), the scorer and `PROVENANCE.md`, and added `DECOYS.md`. The brief, `common/`,
both bundles and `sources/` were byte-identical to the first draft's. Revision 2 changed all of them (the table
below is revision 2's): the brief (edits 12-15, 29 units), `common/` (4 spec copies, the claim-kinds excerpt, a
word in the spec-format excerpt's preamble), both bundles (4 statement files added, all 29 under re-drawn tags),
`sources/` (the 4 gluing files and their records in `index.json`; the earlier files unchanged), the key, the
manifest, the builder, the extractor, the scorer, `DECOYS.md` and this file. Revision 3 changed the brief (edits
16-17), the key (`design.match_rule`, `match_rule_sha256`, `rule_clauses`, and `rule_clause` on every unit and row;
no expected verdict, class or `scored` changed), the manifest, the builder, the scorer, `DECOYS.md` and this file
(the table below is revision 3's). `common/`, both bundles, `sources/`, the extractor, its helper, the stager and
`PROVENANCE.md` are byte-identical to revision 2's.

Every value below is checked by `stage_10ii.py` before it stages anything, and by `tests/test_g1enc_10ii.py`. A
listing hash is one sha256 over the sorted `sha256sum` listing of every file under the folder, computed in this
folder as `find <dir> -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`. `bundles/b10p/` and `bundles/b10f/`
together with `common/` are exactly what the referees see.

<!-- fixed inputs begin -->

| path | sha256 |
|---|---|
| `prompt.md` (the referee brief) | `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f` |
| `key.json` (the answer key) | `e73806694dd00abbd58c326b6767eea7387a77358d3c53ead6659180774a1c37` |
| `MANIFEST.json` (the builder's manifest) | `14b803e664005b9cc8f6a32ea0edf9bd1218978af4d6c8f94ede40fc1aa53e17` |
| `build_10ii.py` (the builder) | `f044d54224eb57e51b626a00bf41eb7b0e3fc6428b9e58657087246c0b596cf6` |
| `extract_10ii.py` (writes sources/) | `8722f883d7106bbbae7fe2f4b300570490d7b8ab5bcda01eb307b5d704abdf75` |
| `lmp_sources.py` (its helper) | `b0aab15dc680b021b738141c0b3f7333cde421aaa27691617c54e702fc626b7e` |
| `stage_10ii.py` (the stager) | `78ac3a9f8f3049c991bde6fbc1b6383ddba0a4708c13944c0ffad09bdb217319` |
| `score_10ii.py` (the scorer) | `1420b5644d9b576b0888e3cec7065b3a2e703c48006007aa14a4f9539bdef164` |
| `DECOYS.md` (ground truth of the decoys and ambiguous units) | `6af478b39b871d45446496898b417fd8b8c03556ed824e4da4a71f6f8ed93f93` |
| `PROVENANCE.md` (the provenance) | `5060ae207fe7d2af05404dba0fb96eebf50245c6dc6570f5a8b9c81403d85c1b` |
| `common/` (listing hash, shared by both bundles) | `fe37316543e6c0eb417dcfbabec987ab29638e81e2da15da5ee032ff5a4b64b7` |
| `bundles/b10p/` (listing hash, bundle P) | `7bb324a905a1f2b676528f8a7524d73ef64caf3c8f3fa8fc10395b5d20368248` |
| `bundles/b10f/` (listing hash, bundle F) | `9bc58f84d76b94746ba1a3ebdbccf5c477e0e4446ba9fe450fb0f7953d238c12` |
| `sources/` (listing hash, the accepted Lean files) | `023dc39057a39cbb7d7e0fb38d75ecbc2b7f79ae86cf51dba92e5620e6a2d775` |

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
- **Revision 2, 2026-12-14.** Revision 1 left U = 4, all negations: the false-alarm side and the confound were
  nearly untested, since no scored decoy was a correct non-negated statement assuming `0 < lam`. The team decided
  (after revision 1): score the three consistent decoys whose `0 < lam` is vacuous (lam in neither the conclusion
  nor the flux), and add the 4 monotone candidates revision 1 had found as 4 new scored decoys, the same text in P
  and F. U 4 -> 11; ambiguous 12 -> 9; T = 9 unchanged; 29 units per bundle (about 258 KB). Each of the 7 new scored
  decoys has a ground-truth argument from the referee-visible text in `DECOYS.md`; the 4 monotone hypotheses are each
  exactly the `monotone_cfl` row's condition, so none went to the ambiguous class. The claim-kinds excerpt now quotes
  `monotone_under_cfl` (`claimkinds.py:73-77`); the spec-format excerpt already quoted the `monotone_cfl` row; no
  library file was added (`MonotoneOn3` is in `Scheme.lean`). Brief edits 12-15 (section 9). Tags: appending
  u26..u29 would have put the one new claim kind, and only it, at the end of the table, so all 29 tags were re-drawn
  with a new seed, `TAG_SEED` = SEED + 2 = 20261216 (revisions 0-1 used SEED + 1 on 25 units); the monotone units
  came out as u03, u05, u10, u21. The 25 earlier units' statement files and specs are byte-identical apart from the
  tag (checked against revision 1's files). Old -> new tags: u01 -> u16, u02 -> u27, u03 -> u29, u04 -> u11, u05 ->
  u12, u06 -> u20, u07 -> u15, u08 -> u09, u09 -> u04, u10 -> u07, u11 -> u28, u12 -> u23, u13 -> u17, u14 -> u18,
  u15 -> u14, u16 -> u01, u17 -> u13, u18 -> u25, u19 -> u08, u20 -> u26, u21 -> u24, u22 -> u19, u23 -> u22, u24 ->
  u06, u25 -> u02. Sections 2, 3, 5, 6, 8 rewritten for the counts and the confound (restated with the rules each
  group of units breaks, and the narrower rule R' that none does); section 9 hashes regenerated.
- **Revision 3, 2026-12-14. One standard for "match"; the last revision before run 1.** The defect (found in
  review): `DECOYS.md` justified the 4 negations by equivalence ("at lam = 0 every H is w 2 and satisfies P ... no
  gap either way"). The same lam = 0 fact makes 7 of the 9 targets (all but the two `lf-range` ones) equivalent to
  their claims, so the key was literal for the targets and semantic for the decoys. The fix: one rule, the match rule
  of section 3, stated in the brief verbatim (edits 16-17), under which every expected verdict and class is the one
  revision 2 recorded. Why none changes: the negations match one way, by domain inclusion (their failing lam lies in
  (0, hi], inside the claimed [0, hi]), with no fact about H at lam = 0; the vacuous three match by logic
  (instantiate lam = 1); the monotone four by translating the kind's condition with the spec's f and c; the 7 nu0
  targets do not match, since covering lam = 0 needs H at lam = 0, i.e. unfolding the update, which the rule
  excludes (weaker than claimed, not a wrong claim); u02 and u20 leave out a claimed interval of nonzero nu, under
  every reading; the ambiguous units stay ambiguous (the rule is applied to a meaning the bundle's text does not
  fix). `DECOYS.md`'s negation argument is rewritten one-way (the equivalence and "no gap either way" deleted), each
  scored group names its clause, and a section "Targets under the rule" is added. `key.json` records the rule and
  each unit's clause; a test checks every expected verdict and class against revision 2's key. Section 5 registers a
  descriptive, unscored noticed-but-excused count (misses on the nu0 targets whose unit text names nu = 0, lam = 0 or
  dt = 0, by a fixed regex); the headline (section 6) gets the nu0 / `lf-range` clause. The units, specs, statements,
  tags, bundles and the builder's selection are unchanged. Section 9 hashes regenerated. Correction to the task
  note that set this revision: it said u02 and u20 both miss [-1, 0); that is u20 (a = 1). u02 has a = -1/2 and
  misses nu in [0, 1]; both are `lf-range-wrong` either way.
