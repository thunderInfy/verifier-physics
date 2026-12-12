# Audit of the workshop paper (papers/workshop-exact-checker)

Done before the rewrite; locations are lines of `main.tex` after it. Status: **matches** (the record says what
the paper says), **fixed** (it did not; the paper or the generator was changed), **softened** or **could not
trace** (no record found; the claim was softened or cut, no source invented).

## 1. The 30 "empty-domain" generated cases: 24 empty domains and 6 undefined terms

The old paper printed `diff.empty` = 30 as "spellings built to empty the claim's domain" (old lines 72, 216, 236,
253-256 and the abstract: "on 12 of 30 claims over an empty domain"). The 30 cases with `purpose: well_formed` in
`benchmark/differential/results_full.json`, by the well-formedness rule's own reason (`well_formed.why`):

| sort | cases | generated case | checker | solvers | rule flags |
|---|---|---|---|---|---|
| empty domain | 6 | `monotone_cfl` bound -1/2 (negative) | VERIFIED (6) | holds: agreement | 6 |
| empty domain | 6 | `positive_cfl` range reversed (lo > hi) | VERIFIED (6) | holds: agreement | 6 |
| empty domain | 6 | `von_neumann_cfl` range reversed | UNKNOWN (6) | holds: not compared | 6 |
| empty domain | 6 | `tvd_cfl` range reversed (kind `local_max_principle_under_cfl`) | raises ValueError (4), UNKNOWN (2) | holds: not compared | 6 |
| **undefined term** | 6 | `positive_under_cfl`, flux times `uR/uR` | UNKNOWN (6) | `not_defined`: a denominator vanishes at a checked point (u_R = 0); no solver asked | 6 |

The 12 wrong VERIFIEDs are g486, g490, g495, g498, g502, g508 (negative bound) and g491, g492, g497, g506, g510,
g513 (reversed `positive_cfl` range). The undefined-term cases are g488, g489, g500, g507, g512, g514.
`paper_numbers.differential` now asserts that every agreeing wrong VERIFIED is in the empty-domain part and that no
undefined-term case reads VERIFIED. The per-row split above comes from a one-off listing of `well_formed.why` and
`checker` per case; the paper prints only the totals.

Totals: **24 empty domains** (reversed range or negative bound; 12 wrong VERIFIED that the solvers share, 8
UNKNOWN, 4 raised an error; the rule flags all 24) and **6 undefined expressions** (`uR/uR`; the domain is not
empty; checker UNKNOWN; the encoding found the vanishing denominator and asked no solver; the rule flags all 6).
This matches `RESULTS_FULL.md` (its emptying table: UNKNOWN 14 = 8 + 6, VERIFIED 12, ValueError 4; `not defined`
6) and `PREREG_FULL.md` section 3.4 ("reversed range, negative bound" or "the denominator question (`uR/uR`)").

Fix: `papers/scheme-claims/paper_numbers.py::differential` now splits the 30 from those records (new keys
`diff.empty.domain` = 24, `diff.empty.domain.agree` = 12, `diff.empty.domain.flagged` = 24, `diff.undefined` = 6,
`diff.undefined.flagged` = 6, `diff.undefined.verified` = none), with asserts that the parts add up to the
summary's 30 / 12 / 30. The long paper prints the new keys (its Table `tab:diff` and the blind-spot item), as its
key test requires; `numbers.tex` there gained six lines, every old value unchanged. The workshop paper now says 12
of 24 empty domains in the abstract, the design paragraph, Table 1 and the blind-spot paragraph, and gives the 6
undefined terms separately.

**Left for a decision (not changed here):** the long paper's abstract ("on 12 of 30 claims over an empty domain")
and its blind-spot sentence ("On 12 of 30 spellings that empty a domain"), and the generated sentence of
`benchmark/differential/RESULTS_FULL.md` that the latter copies, carry the same loose label. Both sentences are
pinned verbatim by `tests/test_paper_numbers.py` (`test_the_differential_sentences_are_the_generated_ones`,
line ~4159) and `tests/test_differential.py` (line ~365), and RESULTS_FULL.md is a run record written by
`report.py`; changing them is outside this task's scope. The long paper now prints the 24 + 6 split right after
the pinned blind-spot sentence.

## 2. Lean acceptance: 596/598, then 598/598

| claim | location | source record | status |
|---|---|---|---|
| pinned run: 596 of 598 theorems accepted, 107 specs, 2026-11-28, 20 min each | abstract; main.tex:220-222 | `lean_measured_b2cafbe.json`: summary `theorems 598, accepted 596, rejected 2` (`s0_tvd_harten`, `s0_consistency_0`), `limits.per_theorem_s 1200` | matches |
| 1 tactic error, 1 heartbeat cap; no verdict changed | main.tex:222-223 | same store, Lean's messages classified by `lean_current`; Lean never feeds a verdict (judge design) | matches |
| after two planner fixes: 598 of 598 over the pin's specs, 600 of 600 over 115 specs, at fee9d14 | abstract; main.tex:223-225 | `lean_measured_fee9d14.json`: summary `specs 115, theorems 600, accepted 600`; `lean_current` counts the theorems over the pin's 107 specs (598, all accepted). Recorded at 16025b9 on the branch, rebased to fee9d14 on main (`file_commit_note`) | matches |
| "two planner fixes" | main.tex:223 | commit a457c7a (between b2cafbe and fee9d14): "Lean planner: tactic chains survive an early-closed goal; superbee TVD haves clear their context" | matches (commit id not printed in the paper: it is not a generated key) |
| accepted = no error and only propext, Classical.choice, Quot.sound | main.tex:142-144 | each theorem's `axioms` field in the stores | matches |
| what acceptance guarantees / does not | main.tex:225-228 | design (statements written by trusted Python, proof by the untrusted planner; cover in Python; empirical float64 checks are never replayed) | new text; states the limits the long paper gives, upgrades nothing |
| Rusanov at c = 1: Lean accepts both theorems | main.tex:164 | `lean_measured_b2cafbe.json`, spec `schemes/broken-burgers-rusanov-wide-cfl.json`: `s0_monotonicity_ref` and `s0_monotonicity_ref_sqrt` accepted | matches |

## 3. Factual claims (not numbers)

| claim | location | source record | status |
|---|---|---|---|
| no tool takes a given scheme and a named property and returns an exact counterexample or a certificate a proof assistant replays; tools exist for parts (Phocus, the DSL pipeline of arXiv:2503.13877, CAD von Neumann conditions, NodePy) | intro (review r1, N1) | a literature search of December 2026 (the review brief; results not stored in this repository); each new reference checked against its DOI record, arXiv or JOSS page | **narrowed** (review r1): scope stated as that search; the old "our searches could have missed one" is dropped |
| preregistration committed before the first result, unchanged since | main.tex:183 | `git log` of `benchmark/differential/PREREG_FULL.md`: one commit 4e2f53f, 2026-12-01 02:06 UTC; first results f95ee10, 03:59 UTC; the long paper says a test checks this | matches |
| the test's well-formedness rule written after faults 1, 2 and 6 were known | main.tex:189-190 | `ENCODING.md` first commit 77a79b7, 2026-11-30 23:25 UTC; FAULTS.md rows of 2026-11-29 (zero denominators) and fault 6 found 2026-11-30 | matches |
| the encoding shares the checker's expression parser | main.tex:184-185 | `benchmark/differential/ENCODING.md`, `encode.py` | matches (as the long paper states) |
| sentence equivalent except `tvd_under_cfl` (Harten sufficient, few-cell grid necessary) | main.tex:186-188 | `PREREG.md` / `ENCODING.md` relation column; `results_full.json` `relation` | matches |
| irrational models: agreement rests on the sat answer, as preregistered | main.tex:211-213 | `paper_numbers._irrational_models` over `full_rows.jsonl`; `PREREG.md` | matches |
| invalid entropy pair counted as fails, kept as preregistered | main.tex:215-216 | `unknown_classes.json` (classes B-pair, B-convexity), `UNKNOWN_INVESTIGATION.md` | matches |
| c = 334/1000 and c = 1/2 give REFUTED | main.tex:172 | `tests/test_schemes.py` (lines ~607, ~638), `rusanov_bounds` | matches |
| every bound c > 1/3 fails: parametric check `monotonicity_sharp`, proven (Lean), standard axioms; family ours, untrusted; rational values tests only | the paragraph "Every bound above 1/3 fails" (review r1, N6) | `parametric/burgers-rusanov-monotone-sharp.record.json`, `tests/test_monotone_sharp.py`, `paper_numbers.py::rusanov_monotone_sharp` (keys `sharp.facts`, `sharp.theorems`, `sharp.tested`); `test_sharpness_of_one_third_is_printed_as_the_parametric_check_proven_in_lean` | matches (replaces the old row "the bound 1/3 is our derivation, not a verdict") |
| relation table says the c = 1 check is EQUIVALENT to the claim | main.tex:163-164 | relation table in `physverify/schemes/claims.py` (as in the long paper) | matches (not re-read row by row here) |
| fault list (1)-(10) and their status | main.tex:242-253 | `docs/FAULTS.md` rows classified by `FAULT_ROWS`; the long paper's fault paragraphs | matches; "fault 1 below is a known breach" (Scope) said "is" while the list says fault 1 is fixed (now UNKNOWN): **fixed** to "was" |
| fault 6 fixed; the fixed checker calls such input ill-posed | abstract; blind-spot paragraph ("fixed before the commit Section 3 describes") | long paper, fault 6 paragraph (fixed in the key-path batch); `tests/test_differential_fix1.py::test_no_emptying_spelling_reads_verified_or_raises_after_the_fix` | matches (review r1, N5: no status "now") |
| Harten's lemma proved in Lean | main.tex:265 | `lean/PhysVerify/Harten.lean` | matches |
| four unformalised theorems printed as premises | main.tex:263-265 | long paper, trust section (Lax-Richtmyer, Lax-Wendroff, Crandall-Majda, Tadmor) | matches |
| "We contribute no new decision procedure" (two solvers decided cases the checker left UNKNOWN) | related work (review r1, N3) | `diff.nc.unknown.coverage` = 11 | matches |
| what the paper contributes, (a)-(d), scoped to the cases tested | related work (review r1, N3) | design (claim-kind registry, three-valued judge with premises, counterexamples, Lean replay of Farkas certificates); the blind spot of section 5 | new text; (a) says the statements are written once "in one place a reviewer can read", not that a specialist reviewed them (none did; see What is trusted) |

## 4. Generated numbers

Every number goes through `\rn`/`\rv` from `numbers.tex`, copied by `sync_numbers.py` from
`papers/scheme-claims/numbers.tex`; `tests/test_paper_numbers.py` reruns each function and compares
(`lean_replay` by an inputs hash). Each row: key and value, where it is printed, the function and the records it
reads.

| claim | location | source record | status |
|---|---|---|---|
| `lean.pin.keycommit` = b2cafbe | main.tex:220 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.pin.date` = 2026-11-28 | main.tex:220 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.pin.specs` = 107 | main.tex:221 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.pin.theorems` = 598 | main.tex:71, 221 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.pin.accepted` = 596 | main.tex:70, 221 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.pin.tactic` = 1 | main.tex:222 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.pin.heartbeat` = 1 | main.tex:223 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.fixed.commit` = fee9d14 | main.tex:223 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.fixed.theorems` = 600 | main.tex:225 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.fixed.accepted` = 600 | main.tex:224 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.fixed.specs` = 115 | main.tex:225 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.fixed.pin.theorems` = 598 | main.tex:72, 224 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.fixed.pin.accepted` = 598 | main.tex:71, 224 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `lean.all.limit` = 20\,min | main.tex:221 | `lean_replay_all`: papers/scheme-claims/lean_measured_b2cafbe.json (limits.per_theorem_s = 1200 s) | matches |
| `rusanov.c1.state` = $39/40, 19/20, 1/40$ | main.tex:162 | `rusanov_bounds`: the checker run on schemes/broken-burgers-rusanov-wide-cfl.json (and its c = 1/3 twin) | matches |
| `rusanov.c1.before` = $2433/3200$ | main.tex:162 | `rusanov_bounds`: the checker run on schemes/broken-burgers-rusanov-wide-cfl.json (and its c = 1/3 twin) | matches |
| `rusanov.c1.after` = $60481/80000$ | main.tex:163 | `rusanov_bounds`: the checker run on schemes/broken-burgers-rusanov-wide-cfl.json (and its c = 1/3 twin) | matches |
| `rusanov.c1.raised` = $24/25$ | main.tex:162 | `rusanov_c1_mechanism`: exact evaluation of the spec's own H (paper_numbers.py) | matches |
| `rusanov.third.cells` = 32 | main.tex:166 | `rusanov_bounds`: the checker run on schemes/broken-burgers-rusanov-wide-cfl.json (and its c = 1/3 twin) | matches |
| `rusanov.third.partials` = 96 | main.tex:167 | `rusanov_bounds`: the checker run on schemes/broken-burgers-rusanov-wide-cfl.json (and its c = 1/3 twin) | matches |
| `table.claims` = 36 | main.tex:123 | `table_size`: physverify/schemes/claims.py (the relation table) | matches |
| `table.rows` = 56 | main.tex:124 | `table_size`: physverify/schemes/claims.py (the relation table) | matches |
| `cert.superbee.cells` = 50 | main.tex:139 | `certificate_examples`: the checker's superbee certificate | matches |
| `lean.pin.notaccepted` = 2 | main.tex:222 | `lean_current`: papers/scheme-claims/lean_measured_b2cafbe.json (pin), lean_measured_fee9d14.json (fixed run) | matches |
| `trust.size.percent` = 74 | main.tex:261 | `trust_size`: docs/TRUST.md, Size table, total row | matches |
| `replay.lines` = 149 | main.tex:134 | `replay_module`: physverify/schemes/replay.py, counted by docs/TRUST.md's rule | matches |
| `faults.rows` = 39 | main.tex:242 | `known_faults`: docs/FAULTS.md table, classified by FAULT_ROWS | matches |
| `faults.told` = 10 | main.tex:242 | `known_faults`: docs/FAULTS.md table, classified by FAULT_ROWS | matches |
| `emptyset.wrong.main` = 18 | main.tex:247 | `empty_set_fault`: the committed empty-set sweep table (fault of 2026-11-30) | matches |
| `judge.lines` = 86 | main.tex:127 | `judge_size`: physverify/schemes/claims.py, functions listed in docs/TRUST.md | matches |
| `judge.functions` = 11 | main.tex:127 | `judge_size`: physverify/schemes/claims.py, functions listed in docs/TRUST.md | matches |
| `families.kinds` = 47 | main.tex:107 | `claim_families`: physverify claim-kind registry | matches |
| `diff.cases` = 486 | main.tex:68, 180, 194 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.generated` = 516 | main.tex:180 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.kinds` = 8 | main.tex:68, 180, 194 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.schemekinds` = 27 | main.tex:68, 195 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.agree` = 428 | main.tex:69, 198 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.weaker` = 1 | main.tex:69, 199 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.disagree` = none | main.tex:200 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.notcompared` = 57 | main.tex:70, 211 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.nc.sufficient` = 32 | main.tex:201 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.nc.unknown` = 20 | main.tex:214 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.nc.timeout` = 5 | main.tex:204 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.empty` = 30 | main.tex:181 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches; the label was wrong (all 30 called empty-domain), **fixed** |
| `diff.empty.domain` = 24 | main.tex:74, 181, 205, 233 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | **fixed**: new key (split of the 30) |
| `diff.empty.domain.agree` = 12 | main.tex:74, 205, 234 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | **fixed**: new key (split of the 30) |
| `diff.empty.domain.flagged` = 24 | main.tex:205, 236 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | **fixed**: new key (split of the 30) |
| `diff.undefined` = 6 | main.tex:182, 206, 237 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | **fixed**: new key (split of the 30) |
| `diff.undefined.flagged` = 6 | main.tex:206, 238 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | **fixed**: new key (split of the 30) |
| `diff.undefined.verified` = none | main.tex:206 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | **fixed**: new key (split of the 30) |
| `diff.limit` = 60 | main.tex:186, 204 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.nc.unknown.coverage` = 11 | main.tex:95, 202, 214 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.nc.unknown.pair` = 9 | main.tex:203, 215 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |
| `diff.fails.unchecked` = 7 | main.tex:212 | `differential`: benchmark/differential/results_full.json (summary, cases), RESULTS_FULL.md, unknown_classes.json, full_rows.jsonl | matches |

## 5. Cut caveats

Cut in the 16% shortening. Each caveat went out together with the claim it qualified, so no claim is left
standing without its caveat. Listed for the reviewer to check:

1. **Mutation run** (old Trusted paragraph): "a mutation run's tests caught 195 of 300 sampled faults, missed 97
   and timed out on 8, which measures the tests, not the checker". The numbers and their caveat are both gone; the
   exact checks are still called "trusted and tested, not proven".
2. **Crandall-Majda corollary** (old section 4.2): the certificate at c = 1/3 plus conservation and consistency
   gives a *conditional* VERIFIED that the scheme selects the entropy solution, "resting on the Crandall-Majda
   theorem (not formalised; printed as a premise) and on an uncertified cover of the states by cells". Claim and
   caveats both cut. The Trusted paragraph still names Crandall-Majda among the unformalised premises, and the
   Certificates and Lean paragraphs still say that the cover is not certified.
3. **Rusanov mechanism** (old c = 1 paragraph): the partial derivative 1 - w_i + w_{i+1}/2 - w_{i-1}/2 = -17/40
   on the sign cell, "our explanation; the checker certified the pair only". Explanation and caveat both cut (keys
   `rusanov.c1.partial` no longer printed).
4. **The reading of "CFL <= 1" and "monotone"** (old formal-reading paragraph): "(``CFL <= 1'' at each cell of
   the stencil, ``monotone'' for the fully discrete H)". Partly kept: the text still states the formal claim (all
   states with lambda |u_j| <= 1 for each j; H non-decreasing in each argument) and "This is our reading; another
   intended meaning needs another reading".
5. **"A sufficient sentence that fails says nothing of the claim"** (old Result paragraph): cut from the prose;
   Table 1's row "not compared: the sentence is only sufficient, and the solvers say fails" and the Design
   paragraph's sufficient/necessary sentence remain.
6. **Literature searches**: "In two literature searches, which can miss things" became "We know of no tool ...;
   our searches could have missed one" (the search records are not in the repository; see section 3).

Secondary detail cut, with no caveat attached: the fix1 out-of-sample run (435 cases, 25 -> 1 UNKNOWN, 0
disagreements); the 9 / 2 split of the 11 coverage losses; the Lean companion that rules out sqrt(x) = 0 for x < 0;
the superbee TVD theorem as the heartbeat-cap failure; the affine Farkas lemma remark; the Bernstein details (each
stencil coefficient in nu, or 1 - |g|^2 in nu and z = cos theta, factors 1 +- z divided out); "waves move at most
one cell per step"; the label definitions in the Claims paragraph (the labels are defined in the Lean paragraph);
Table 1 of the old paper (claim kinds by family; four examples now inline); the "for all real x_1..x_n" form of the
encoded sentence; the list of what the preregistration fixed (now "the design"). The old Figure 1 (the spec's
raw JSON, `rusanov_excerpt.tex`) is replaced by the TikZ pipeline diagram (`arch_figure.tex`), and the copied
excerpt file is no longer synced.

## 6. Word count

Body (from `\begin{document}` to `\label{body:end}`, `wc -w` on the .tex source; the figure is `\input` in both
versions, as the old JSON excerpt was): **2708 before, 2276 after (-16.0%)**. The new Lean-guarantee and
related-work text is included in the "after" count.
