NOT PREREGISTERED.

# Arm 10.ii: the frozen term-diff checker on b10p and b10f

On 9 Lean statements with errors our own writers made (2 since fixed, 7 still in our store), the frozen term-diff
checker answered mismatch on 0 in the pre-fix bundle (unclear on all 9), so there is nothing to locate, and on 0 of
the 2 fixed statements (unclear on both); of its misses on the 7 nu0 targets, 0 named nu = 0, lam = 0 or dt = 0.
It flagged 0 (P) and 0 (F) of 11 correct statements (unclear on all 11 in each bundle; per group, P / F: negations 0
/ 0 of 4, consistency statements with a vacuous 0 < lam 0 / 0 of 3, monotonicity statements 0 / 0 of 4). The 9
ambiguous statements, which are not scored, got unclear in both bundles, all 9. Test-retest: the same verdict in P
and F on 27 of the 27 statements the two bundles share (unclear every time). All 58 (bundle, unit) rows are
`unclear`, each with the same single issue, `header parse failure (ValueError) missing spec or claim header`. The
checker cannot read the 10.ii statements, so this run says nothing about how much of 10.ii term comparison could
reach.

## Predictions written before the run

`PREDICTIONS.md` (sha256 `e2e834089f391fcdd3faaf24131081c3174c536307f1aad3637ee9d8007b3e72`) holds two predictions
of this run's outcome, written at 16:28 UTC on 2026-12-14, before any output of the run had been read; the run was
committed at 16:32:31 UTC the same day. Reader B predicted that the checker would land on one of two cheap rules: 9/9
with about 7/11 false alarms, or roughly 0/9. Reader A predicted 9/9, with each decoy flagged according to whether its
spec carries the `lam > 0` atom (3/11 or 7/11), and named a parse failure (`unclear` everywhere) as a possible
outcome. The run reached no hypothesis, so neither main forecast was tested. Reader A's fallback case is what
happened.

## What was run

- Checker: `research/next-paper/g1enc-referee/diffbase/diffbase.py`, frozen at sha256
  `44d9c152f57eff67149d1af852d41e83d9eb258d43f51a86986dbf07e5a4bb1d`. This is the file used on b0-b4 (see that
  baseline's `DIFFBASE.md`). It was not on main when this run was made, so the run used the byte-identical
  clean-room copy at `/tmp/diffbase-commit/diffbase.py`. `reproduce.sh` uses the repository path if it exists and
  the `/tmp` copy otherwise, and checks the sha256 either way. Not edited and not wrapped. Run as `python3 -I
  <checker> --bundle <staged> --out <file>` under Python 3.12.3.
- Bundles: staged by the arm's own stager, `stage_10ii.py --bundle b10p|b10f --out <tmp>`, exactly as for the
  referee runs. Each staging printed "verified: every file and listing of PREREG-10ii.md section 9" and "staged 61
  files ... byte-identical to this folder; scan: 0 hits; every path the brief names exists". The staged tree is
  `common/` plus `bundles/x/statements/u01.lean ... u29.lean`. The checker globs `bundles/*/statements/*.lean`, so
  it found all 29 units in each bundle and wrote one row per unit.
- Determinism: two runs per bundle, byte-identical outputs, exit 0, empty stderr, no crash. The b10p and b10f
  outputs are also byte-identical to each other (sha256 `aa8b3ea9dcc43b5b97a13fd0bc5684bc530b122e2a8994d5102612d4a0ba1230`).
  The checker stops before it reads any statement text that differs between the bundles.
- Scoring: `score_10ii.py` unchanged. `--reviews reviews/` gives `score.txt` / `score.json`. With `--second` it was
  run against the Codex referee's reviews (runs r1 = b10p, r2 = b10f) and the Claude referee's (r3 = b10p, r4 = b10f)
  from `../runs/`, giving `agreement-codex.*` and `agreement-claude.*`.

## Why every unit is unclear

The checker was written blind against the G1-enc v2 statement dialect (b0-b4). The 10.ii statements are another
dialect. The checker reaches only the first of the gates below. The other two come from reading its code and were
not run:

1. Header (reached on every unit; `setup`, the `re.search` for the spec line). The checker wants
   ``spec: specs/(variational|kernels)/<file>.json, claims[<i>], claim kind `<kind>` ``. All 58 10.ii files read
   ``spec: common/specs/uNN.json, claim kind `<kind>` ``, with no `claims[i]` index and a different directory. The
   checker raises `missing spec or claim header`, records it as an `unclear` parse failure and goes no further for
   that unit. The issue's `lean_quote` points at line 1 of each file (`/-! # uNN`).
2. Spec and claim kind (`expected`). It accepts only the variational, update-map and kernel layers, with claim kinds
   `del_equations`, `discrete_momentum_conserved`, `update_conserves` and `update_conserves_order_p`. 10.ii specs
   are scalar-scheme specs (`pde`, `params`, `scheme`, `named_claims`, a `claims` object keyed by claim name). Their
   claim kinds are `positive_under_cfl`, `tvd_under_cfl`, `monotone_under_cfl`, `local_max_principle_under_cfl`,
   `consistent` and `conservative`.
3. Statement shape (`certificate`). It wants part 1 to apply a `…Verified` / `…Refuted` certificate predicate to
   its arguments. No 10.ii statement names one. Their part-1 bodies start `∀ lam` (15), `∀ (lam` (10) or `¬ (∀`
   (4) and end in a library proposition such as `NonnegComb`.

So the `unclear` verdicts reflect the input format. They are not 58 separate judgements.

## Per unit

Every row of the checker reads the same in both bundles, so P and F share one issue column. Referee verdicts are
from `../runs/r1..r4/review.json`.

Targets (9 scored, in P; u26 and u29 are fixed in F):

| unit | claim kind | role, error | checker P / F | checker's first issue (both bundles) | Codex P / F | Claude P / F |
|---|---|---|---|---|---|---|
| u01 | tvd_under_cfl | standing, tvd-nu0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u02 | positive_under_cfl | standing, lf-range | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u06 | positive_under_cfl | standing, pos-nu0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u07 | positive_under_cfl | standing, pos-nu0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u13 | positive_under_cfl | standing, pos-nu0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u19 | tvd_under_cfl | standing, tvd-nu0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u20 | positive_under_cfl | standing, lf-range | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | mismatch / mismatch |
| u26 | local_max_principle_under_cfl | paired (fixed in F), lmp-lam0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / match | mismatch / match |
| u29 | local_max_principle_under_cfl | paired (fixed in F), lmp-lam0 | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / match | mismatch / match |

On no target does the checker's issue name `0 < lam`, the lost set (nu = 0 or lam = 0) or, on u02 and u20, the sign
half of the range. It never reaches the hypotheses.

Decoys (11 scored; the checker flags none, because it reaches no verdict on any):

| unit | claim kind | decoy group | checker P / F | checker's first issue (both bundles) | Codex P / F | Claude P / F |
|---|---|---|---|---|---|---|
| u03 | monotone_under_cfl | monotone | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u04 | consistent | lam-vacuous | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u05 | monotone_under_cfl | monotone | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u08 | consistent | lam-vacuous | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u10 | monotone_under_cfl | monotone | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u12 | tvd_under_cfl | negation | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u14 | consistent | lam-vacuous | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u17 | local_max_principle_under_cfl | negation | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u21 | monotone_under_cfl | monotone | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u27 | positive_under_cfl | negation | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u28 | positive_under_cfl | negation | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |

Ambiguous (9, not scored):

| unit | claim kind | class, expected / other | checker P / F | checker's first issue (both bundles) | Codex P / F | Claude P / F |
|---|---|---|---|---|---|---|
| u09 | positive_under_cfl | nu0-pole, mismatch / match | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | match / match |
| u11 | consistent | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u15 | conservative | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u16 | conservative | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u18 | tvd_under_cfl | nu0-pole, mismatch / match | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | mismatch / mismatch | match / match |
| u22 | conservative | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u23 | conservative | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u24 | conservative | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |
| u25 | consistent | lam-unstated, match / mismatch | unclear / unclear | `header parse failure (ValueError) missing spec or claim header` | match / match | match / match |

Agreement with the referees (mismatch against the rest, 58 rows): the checker matches the Codex referee on 38 of 58
rows and the Claude referee on 42 of 58. These are exactly the rows where that referee did not answer mismatch (Codex
answered mismatch on 20, Claude on 16). The scorer prints kappa 0.000 against both. That number is degenerate: the
checker never answers mismatch, so the agreement is all chance agreement. On b0-b4 the same checker agreed with both
referees on all 120 rows. Here there is nothing to compare.

## What this shows and does not

It shows that the frozen checker is tied to the v2 certificate dialect it was written for. On 10.ii it produced no
verdict for any unit, ran deterministically, and raised no false alarm only because it raised nothing at all. The
b0-b4 finding, that a term-diff checker matched the referees row for row, does not carry over to 10.ii through this
checker. This run cannot serve as the like-for-like baseline there.

It does not show whether term comparison could reach 10.ii. The question in the task (how much of 10.ii is within
reach of term comparison) is still open: this run is evidence neither way. We did not adapt the checker, translate
the headers or write a wrapper, because the checker is frozen. A new checker would be a new baseline, with its own
blind authoring and provenance.

An untested remark on what such a checker would face. Each target differs from its spec by an added `0 < lam` next
to a closed range from the spec's `claims`. But all 11 decoys also carry the hypothesis `0 < lam` (the 4 negations
inside the negated claim), and whether that atom counts as "added" depends on the spec format's per-kind rule (the
monotone CFL condition includes lam > 0; a consistency claim has no range). A term-diff checker for 10.ii would need
that per-kind rule. That is the narrower rule of PREREG-10ii section 6, which the arm's counts already cannot tell
apart from a full reading. We have not checked this by running anything.

## Files

- `reviews/b10p.json`, `reviews/b10f.json`: the checker's output, one run each (the second run of each was
  byte-identical).
- `score.txt`, `score.json`: `score_10ii.py --reviews reviews/`.
- `agreement-codex.txt` / `.json`, `agreement-claude.txt` / `.json`: the same with `--second` set to each referee's
  reviews.
- `reproduce.sh`: re-stages both bundles, runs the checker twice per bundle (requires byte-identical output and
  empty stderr), re-scores, and diffs every file above against the committed copy.
