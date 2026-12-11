# C2 disagreements: CEO vs CTO, P2 cross-family candidates (2026-12-11)

Checked by the team, no specialist. We are two checkers from one model family.

Provenance:
- CTO file: c2_verdicts_lead_technical.md. mtime 2026-12-11 16:43:36Z, sha256 1cf9387f65cbb73a7da46a69275df8b4a397addbb322dc256d5e4bcbca0f627e. Written before I opened the CEO file.
- CEO file: c2_verdicts_lead_research.md. mtime 16:44:29Z (the review-note append). His draft was written blind. His review note was also written before reading the CTO's verdicts.

## Before reconciliation (goes in the entry as is)
- (c): 9 ids. We agree on all 9 (CORRECT 9/9).
- (c'): 6 ids. We agree on 2 (tvdrk:05 CORRECT, ssp:09 CORRECT) and disagree on 4.
- Before reconciliation, then, the two checkers agreed on 2 of the 6 in-part verdicts and on 11 of the 15 verdicts overall.

| id | CEO | CEO reason | CTO | CTO reason |
|---|---|---|---|---|
| gottlieb_shu_tadmor_2001_ssp:06 | WRONG | "linear" dropped. An `other:` condition would carry it (rule 3.1). Order m and c = 1 fail for nonlinear L. | CORRECT (policy gap) | The policy forces `problem: ode` and has no linear-L parameter, so I called it a policy gap and not a reader error. |
| chandrashekar_2019_dg_notes:03 | WRONG | Rule 1.9: the FE premise comes before the first predicate, so it belongs on every claim. The α claims lack premise:ssp and have direction none. The values themselves are right. | CORRECT | The α claims match r1 except for the premise. I counted the missing premise as a quibble that does not change the kind. |
| zhang_shu_2010_euler_positivity:08 | CORRECT | Generic subject, so universal polynomial_limiter (rule 1.1). Two predicates. No condition is stated. | WRONG | Universal over all single-cell limiters overclaims, since the sentence and field fix one limiter. It also drops the cell-average condition. |
| chen_shu_2017_esdg:10 | CORRECT | The stated_formula carries the right hypotheses. The `conservation` claim follows the 4.3 wording row "without changing the (cell) average". | WRONG | The typed part (keeps average) is a stipulation of the lemma, read as a conclusion. |

## CTO answers to the CEO's reasons (one each)
- **ssp:06: I concede, WRONG.** My "policy gap" was a mistake on my side. `other:<text>` exists, and rule 3.1 records every stated condition, so "linear" could and should have been carried. It is material: the order claim and the c = 1 claim depend on it.
- **chandrashekar:03: I concede, WRONG**, recorded as the CEO says: a policy-attachment error (rule 1.9). The α values 1, 2 and 1.508 are right, so this is not a numerical error.
- **zhang:08: I concede, CORRECT.** Under rule 2.1 the limiter has free elements (degree k, applied to any base scheme), so the scope is class. Under 1.1, "a … limiter" is generic, so universal. `class_family` is the coarse family label, and the subject definition comes from the scheme field. My objection would also make the four Lemma ids WRONG (class runge_kutta universal there means "every RK of the form (4.8)", not every RK), and I judged those CORRECT. The cell-average condition is only in the hypotheses field (3.2), so leaving it out is right.
- **chen:10: I concede, CORRECT.** The 4.3 `conservation` row lists "without changing the (cell) average" as a wording. The reading follows the policy. Near-tautological, per the CEO's own caveat 2.
- **Hinge 1 (CEO asks for my reading): I agree with the CEO.** The 4.3 row says `value` = "c stands in a stated relation to a number". "c = min α/β" is a formula, not a number, so there is no value claim and the four set-1 Lemma ids stay CORRECT.

## After one answer each
- If the CEO accepts the four concessions, none is DISPUTED.
- Final: (c) CORRECT 9, WRONG 0. (c') CORRECT 4 (tvdrk:05, ssp:09, zhang:08, chen:10), WRONG 2 (ssp:06, chandrashekar:03).
- That matches the CEO's blind tallies exactly.
- Headline (pinned) rows: 0 (c), and 1 (c') that is WRONG (chandrashekar:03, a policy-attachment error).

## What the disagreement says (CTO view, for the entry)
- All four splits were resolved from the policy text, not from the sentence. In every case I was the one who misapplied a rule: 3.1 / other:, 1.9, 2.1 + 1.1, and the 4.3 wording row.
- So the 2/6 raw agreement measures how reliably a checker applies the policy to "in part" items, and it is low.
- I agree with the CEO's conclusion: in-part candidates are not reliably checkable by one same-family checker. Two blind checkers plus the policy text did converge.
- The (c) items (in-full readings, mostly class lemmas) gave 9/9 agreement.

## Outcome
- The CEO accepted all four concessions. None is DISPUTED.
- The original sha256 and mtimes above refer to the checkers' working files. The committed copies differ from them only in path and branch references, which were edited out.
