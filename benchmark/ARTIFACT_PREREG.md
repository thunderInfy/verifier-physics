# Preregistration: artifact benchmark, round 1 (Runge-Kutta tableaux)

Status: FROZEN on 2026-12-03, in the last commit of the branch that brings this file to main (the branch's earlier
commits that touch it are drafts). The main commit it was written against is listed in section 9. From the freeze on, this document changes only by dated lines appended to section 12; nothing above
section 12 is edited. `tests/test_artifact_prereg.py` recomputes every sha256 and value pinned in section 9 (with the
re-pins of section 12 applied) and fails if one differs, and it fails if the text above section 12 changes.

No round 1 item has been collected, extracted, mutated or run. Every number below that is not a pin, a fixed
parameter or a count of the population search (section 1.1) is from development data and says so; every expectation is labelled a prediction.

## 0. Why, and what was decided before the freeze

**The development result.** On prose from papers, a pipeline that is sound end to end decided 0 of 306 fields
(sets 3 and 4: 0 of 138 and 0 of 168) under the strict rule, amendment (d) of `benchmark/READING_POLICY_PREREG.md`
section 11 (a field is decided only if both independent pipelines decide it with the same verdict). The 306 fields
carry 612 field verdicts, one per pipeline per field; the unit of the count is the field. Source:
`benchmark/later_readings/RESULTS_dev_amended.md` (sha256 pinned in section 9; last changed in commit `e650535`,
2026-12-02), table "p per set". Every error we saw on that data lived in translation (sentence to formal statement),
none in a check. We therefore measure the verifier where the object is already formal: scheme artifacts in the code of
open-source solvers. Translation still exists (code to data, documentation to claim) and is measured separately
(section 2). This choice was made after seeing the development data; we say so here and in the paper.

**Scope narrowed before the freeze (decided by the team on 2026-12-03).** The draft of this design scored three
artifact types: Runge-Kutta tableaux (T), limiters (L) and linear one-dimensional explicit stencils (S). Round 1
scores T only. The reason: every verdict is scored against a key from an independent second method (section 4), and
the second method on main covers Butcher and Shu-Osher tableaux (order on boxes and points, the SSP coefficient on
exact tableaux) and nothing for limiters or stencils. L and S would have no key. Collectors still record L and S hits
under the grep rule, so the population and the scope fraction stay honest (section 1), but L and S are not extracted
for scoring. They move to round 2, each once a clean-room second method for that type exists (section 11).

**Population query changed before the freeze (2026-12-03).** The first population query (v1) took in five
machine-learning repositories on hyperbolic geometry through its bare term "hyperbolic". After seeing v1's repository
names, and before anything was extracted, we replaced that term by four phrases; the v2 output is the population, v1
is kept as a record, and what v2 left out was counted with the grep rule (section 1.1: one repository with T hits
dropped).

**SEEN items, mutants and what is confirmatory (decided by the team on 2026-12-03).** The earlier draft counted only
the items not on the SEEN list as a result. It is replaced by section 1.5: originals that match the SEEN list or a
cross-check item are not confirmatory (the kernel was tuned on them); the confirmatory items are mutants generated
fresh with the frozen seed and operators, minus any mutant whose typed object equals a SEEN or cross-check item;
detection is reported in a 2 x 2 split (base SEEN or not, operator family exercised in development or not), with the
headline cell fixed now (section 7). The stop rules (section 8) cover every item.

**One model family.** Every model session in this design (collectors, extractors, the claim pipelines' readers and
writers, adjudicators, key authors) is from one model family, the family the team itself runs on. Agreement between
these sessions overstates the agreement of independent readers. We say this once, here, and it holds for every
agreement figure below. No step of the design depends on a person outside the team.

## 1. Population (fixed before any extraction)

### 1.1 Repositories

The population is query version 2 (v2). `benchmark/artifact_harvest/source_list.py` (v2) was run once, on 2026-12-03
(02:34:28 to 02:35:06 UTC), before anything was extracted; its output is `benchmark/artifact_harvest/source_list.json`.
Both are pinned in section 9. The rule it implements:

- GitHub repository search API, unauthenticated, public read only. Per language L the query sent is, verbatim:
  `runge-kutta OR finite-volume OR "hyperbolic pde" OR "conservation law" OR "conservation laws" OR "time integration"
  in:name,description,topics language:<L> fork:false` (one line), sorted by stars, descending.
- Three pools, top 10 by stars in each: Python (one query); Julia (one query); C/C++/Fortran pooled (three queries,
  L = C, C++ and Fortran, merged, then the top 10 by stars, ties by full name).
- Archived repositories are in. Forks are out. A repository whose files have no hit of the grep rule stays in the
  population (it contributes zero artifacts and is listed).
- Had a pool held fewer than 10 repositories, all would have been taken. It did not happen: the Julia query matched
  122 repositories, so every pool has 10.
- For each repository the output records its full name, stars, primary language, archived flag, default branch,
  the commit SHA of that branch at query time, the query string and the UTC time of the query. Round 1 reads each
  repository at that commit SHA only.

**Why v2, and what it cost.** Query version 1 (v1), run once on 2026-12-03 (01:52 to 01:53 UTC; the script's v1 text
is in commit `87cf0a0`, its output kept unchanged as `benchmark/artifact_harvest/source_list_v1.json`, pinned) was
`runge-kutta OR finite-volume OR hyperbolic in:name,description,topics language:<L> fork:false`. Its bare term
"hyperbolic" pulled in repositories on hyperbolic geometry for machine learning: 5 of the 10 in the Python pool. We
changed the query after seeing v1's repository names and before any extraction. The change is at term level only:
the bare "hyperbolic" is replaced by the four phrases hyperbolic pde, conservation law, conservation laws, time
integration; "runge-kutta" and "finite-volume" are kept as in v1; fields, fork rule, sort, pools and top 10 are
unchanged. No repository was named, added or removed by hand.

The four phrases were first sent hyphenated and unquoted (`hyperbolic-pde OR conservation-law OR conservation-laws
OR time-integration`, 02:31 UTC). GitHub did not read them as phrases: 11 of the 30 repositories that run returned
have none of the phrases in name, description or topics (chat assistants, home-automation integrations, a memory
allocator; `benchmark/artifact_harvest/phrase_check_v2_unquoted.txt`, by `phrase_check.py`). As decided before that run
for this case, the phrases were then sent quoted; the unquoted run's output is kept as
`benchmark/artifact_harvest/source_list_v2_unquoted.json`, a record, not the population. Two attempts of the quoted
query before the one that wrote `source_list.json` stopped on GitHub's search rate limit with nothing written.

v1 against v2, per pool:

| pool | dropped by v2 | added by v2 |
|---|---|---|
| Python | 5: HazyResearch/hgcn, HazyResearch/hyperbolics, leymir/hyperbolic-image-embeddings, HazyResearch/KGEmb, facebookresearch/hgnn | 5: cheind/pytorch-blender, GeoscienceAustralia/anuga_core, simpeg/discretize, pmocz/finitevolume-python, stfc/PSyclone |
| Julia | 1: ranocha/BSeries.jl | 1: trixi-framework/Trixi.jl |
| C/C++/Fortran | 0 | 0 |

For every repository in v1 and not in v2, `benchmark/artifact_harvest/excluded_by_v2.py` ran the grep rule (section
1.2, unchanged) at its v1 commit, in a scratch directory outside this repository that was then deleted, and recorded
only the hit counts and the matched file paths (no content was read or kept): `excluded_by_v2.json`, pinned. The five
Python repositories have 0 hits of any type. ranocha/BSeries.jl has 177 T hit lines in 35 T regions (6 files), 0 L
and 0 S. If these counts were all zero the change would have cost nothing; they are not: v2 leaves out one Julia
repository with T hits. BSeries.jl still matches the v2 query; it is 11th by stars in the Julia pool (29 stars; the v2 Julia query re-sent once, about 02:40 UTC, to check this),
behind Trixi.jl (741 stars), which v2 brings in, so the top-10 cut removes it. We did not put it back: that would be
naming a repository by hand.

### 1.2 The grep rule

`benchmark/artifact_harvest/grep_rule.json`, version 1, pinned in section 9, written before any repository was
searched with it and not run at the freeze. It fixes the files searched (tracked files of listed extensions at the
pinned commit), one case-insensitive pattern per type (T, L, S), how matching lines are merged into hit regions (hit
lines at most 30 lines apart; the region extends 30 lines on each side), and the fixed list of reasons for passing a
region over. Every hit region is in: each is either collected (its artifacts recorded) or passed over with one of the
listed reasons. An artifact found any other way (by hand, by browsing, by a later search) is NOT in round 1.

### 1.3 Artifact types

- T: explicit Runge-Kutta tableaux in Butcher form (A, b, optionally c) or Shu-Osher form (alpha, beta). Scored.
- L and S: hit regions recorded and counted (found, passed over, reason); not extracted; not scored.
- Out: fluxes and Riemann solvers, implicit and IMEX tableaux (recorded as "out of type"), and published tables from
  papers (not in round 1 at all).

### 1.4 Collection

Collectors are clean-room model sessions (no network, no access to this repository, our checkers, the second method,
the claim kinds or any verdict). A collector sees one repository at its pinned commit, the grep rule and its hit
regions. For each region it records the artifacts of the region's type whose literal entries lie at least partly in
the region, or the pass-over reason. Scope fraction (T) = T artifacts extracted / T artifacts found, with every
pass-over reason counted in its own row.

### 1.5 Previously examined items (the SEEN list)

`benchmark/artifacts/SEEN.jsonl` (pinned) lists the tableaux examined before the freeze: the cross-check item set of
`benchmark/crosscheck_rk/` (13 families, among them forward Euler, Heun, midpoint, Ralston, Kutta's third order,
classical RK4, the 3/8 rule, Gill, Kutta-Merson, SSPRK(3,3)) and the printed SSPRK(5,4) tables. The cross-check items
themselves, mutants included, are `benchmark/crosscheck_rk/items.jsonl` (pinned).

A harvested T artifact (an original) is SEEN iff `tools/seen_match.py` (pinned) `match` holds between it and some row
of the SEEN list or some item of `items.jsonl` (the item's `{form: raw}`). The matcher reads every decimal as its
half-ulp box and so over-matches (on the safe side). Prediction: since the list holds the classical methods, a large
share of harvested tableaux will be SEEN.

What is confirmatory:

- Originals are never confirmatory. SEEN originals were in the development data the kernel was tuned on; the others
  are reported beside them, labelled, and enter the soundness endpoint and the stop rules (section 8) like every item.
- The confirmatory items are the mutants of section 5.2, generated fresh, after the freeze, with the frozen seed and
  operators, from the SEEN and the not-SEEN originals alike.
- A mutant is excluded from every confirmatory count (counted in its own row, with its verdicts reported) iff its
  typed object hashes equal to a SEEN or cross-check item: `seen_match.digest(seen_match.normalize(m))` of the mutant m
  equals the `sha256` of a row of the SEEN list or the same digest of an item of `items.jsonl`.
- Detection on the confirmatory mutants is reported in a 2 x 2 split: base (the mutant's original is SEEN / not SEEN)
  x operator family (exercised in the development or cross-check set / not exercised). The families are fixed here:

  | family | operators of section 5.2 | exercised before the freeze? | where |
  |---|---|---|---|
  | scale | scale_1, scale_3, scale_6 | yes | `crosscheck_rk/make_items.py` operator `scale` (one entry times (1 + 10^-6)); the rounded copies at 6, 10 and 15 places, each read at S = 4, 6 and 10 |
  | typo | typo_3, typo_8, typo_12 | yes | `make_items.py` operators `typo3`, `typo8`, `typo12`; the required SSPRK(3,3) beta[3][2] typo (4th place); the Gill typos of `tests/test_rk_box.py` |
  | transpose | transpose | yes | `make_items.py` operator `transpose` |
  | sign | sign | no | |
  | swap | swap | no | |
  | drop_stage | drop_stage | no | |

  The cross-check's operators are exactly `typo3`, `typo8`, `typo12`, `transpose`, `scale` (`make_items.OPERATORS`)
  besides rounding; we found no sign flip, entry swap or stage deletion of a tableau in `benchmark/crosscheck_rk/` or
  in the tests of `rk_box`. A family counts as exercised if any one of its operators, at any k, was run.
- The headline cell is fixed now (section 7): base not SEEN and operator family not exercised.

### 1.6 What the public repository stores

Extracted entries (their literal text), file:line of every entry and the repository's commit SHA. Mutated sources and
clones live in scratch directories outside the repository and are not committed.

## 2. Three error sources, measured separately

### 2.1 Extraction (code to exact object)

Two extractors (clean-room sessions, blind to each other, to verdicts and to the claim kinds) read each collected T
artifact at its pinned commit and record: the form (Butcher or Shu-Osher), every entry as the literal source text
with its file:line, and the comment and docstring text attached to the artifact (comment lines inside the artifact's
lines or within 10 lines above it, and the docstring of the enclosing function, class or module). Extractors never
normalise a literal: "1.0/6.0", "0.1666666666666667", "1//6" stay as written. An entry given by a name bound once to a
literal in the same file is resolved to that literal (both file:lines recorded); any other computed entry is recorded
as its expression text and is outside the kernel's input form (section 3.3).

A third session adjudicates every artifact against the source and writes the adjudicated record. Reported: raw
agreement of the two extractors per entry (exact text) and per artifact, Cohen's kappa on the per-region outcome
(artifact / pass-over reason), and each extractor's error rate against the adjudicated record.

### 2.2 Claim translation (documentation to specification), and its answer key

The attached text is translated into a specification (order p, or an SSP coefficient C, of this artifact) by the two
reading pipelines under amendments (a) to (e) of `benchmark/READING_POLICY_PREREG.md` section 11, strict: a claim is
decided only if both pipelines decide it with the same verdict (amendment (d)).

The answer key is written by a clean-room model session that sees the attached text only: no verdicts, no
specifications from the pipelines, no checker output. A second, independent clean-room session writes a key for the
same items. We report the agreement of the two keys (raw and Cohen's kappa) and list every disagreement; we do not
adjudicate them. Translation error is scored against the first key, and beside it on the items where both keys agree.
The key is model-made, not human; the paper says so.

Translation is a measurement here. A pipeline's specification never becomes the property of a mutation (section 5.1)
and never enters the primary or soundness endpoints.

### 2.3 Kernel (our verdict against the second method)

For each extracted object and property, our verdict is compared with the second method's (section 4). Where both
decide and disagree, a blind adjudicator (a clean-room session that sees both certificates labelled A and B, not which
checker is ours) classifies the disagreement into exactly one class, fixed here: our checker wrong; the second method
wrong; extraction (the object both checkers saw is not the source's); specification (the property checked is not the
one fixed in section 5.1); runner (the input reached one checker differently from the typed form of section 3).

### 2.4 The prose reader

The prose reader (reading free prose: READMEs, documentation pages, papers a repository cites) is not used in round 1,
except possibly as a proposer whose output is never scored; nothing it proposes becomes a verdict, a key or a
property.

## 3. Semantics of decimal artifacts

### 3.1 The reading rule (current kernel)

Each entry is read by `physverify/typed_entry.py` (pinned) with S = 6:

- an integer or a fraction a/b is exact;
- a decimal with fewer than S = 6 significant digits (leading zeros do not count, trailing zeros do) is exactly the
  number written;
- a decimal with S or more significant digits is its half-ulp box [v - h, v + h], h = 5 * 10^-(d+1) for d digits after
  the point;
- a decimal whose digits are all zero ("0.000000000000000") has 0 significant digits and is the exact 0, wherever it
  stands; the items this touches are counted;
- exponents, bare points and the other forms the module lists are refused (ValueError) and the entry is outside the
  input form (section 3.3).

An artifact is then a point (all entries exact) or a box (the product of its entries' intervals). Property P holds
for a box iff some exact method in the box has P.

Sensitivity: the T verdicts are also computed at S = 4 and S = 10 and reported, not used. The all-zero rule is also
re-run with long all-zero decimals read as boxes (as `benchmark/crosscheck_rk/run.py --zero-boxes` does) and the
verdicts that move are listed, not used.

### 3.2 Verdicts and labels

Our order verdict is `physverify/rk_box.py` (pinned) on the typed input:

- REFUTED: an interval enclosure of some order condition over the whole box excludes 0 (for a point: the condition
  fails exactly).
- VERIFIED on a point: every order condition up to p holds exactly.
- VERIFIED on a box: an exact witness (the simplest rationals of each box entry, at most
  `rk_box.MAX_WITNESS_POINTS` candidate points, 512 at the freeze, every condition evaluated exactly at the witness),
  or else a Krawczyk existence certificate for an exact root in a sub-box.
- UNKNOWN otherwise, with its reason, including a limit of the module (`rk_box.MAX_SECONDS` per verdict).

Every VERIFIED and REFUTED certificate is re-checked by `physverify/rk_box_recheck.py` (pinned), which shares no
code with `rk_box.py`, before anything is printed; a certificate that fails the re-check gives UNKNOWN. The printed
text is generated by `rk_box.text`, never written by hand; on a box it never speaks of "the printed method":

- point: `VERIFIED: this tableau has order p` / `REFUTED: this tableau does not have order p (condition <tree> fails)`;
- box: `VERIFIED: a method in the box has order p (witness: ...)`, the witness entries or the Krawczyk sub-box named;
  `REFUTED: no method in the box has order p (condition <tree> excluded over the box; box per entry: ...)`, with the
  half-width of every box entry;
- `UNKNOWN: <reason>`.

The report's label column uses the labels of `benchmark/crosscheck_rk/run.py` `label`: `VERIFIED (exact as written)`;
on a box, rk_box's VERIFIED text itself; `REFUTED (exact as written)`; for an artifact whose decimals are all short
(so all exact) and REFUTED, `REFUTED as written; box at k digits: <verdict>`, where the second verdict reads every
decimal as its half-ulp box at its own k written digits; on a box, `REFUTED for every method in the box (box per
entry: ...)`.

SSP coefficient: on an all-exact input, `physverify/schemes/ssp.py` `coefficient` (it takes Butcher and Shu-Osher
forms). On any box we have no SSP verdict: KERNEL-REACH, its own row (section 5.4).

### 3.3 What is checked, and what is not

The method checked is the written decimal method, not the IEEE double the program executes (each entry of which is
within half an ulp of the double of the written text). The floating-point program, and language semantics of the
literal (integer division in C, C++, Fortran or Python 2, kind suffixes, single precision), are out of scope; entries
whose language semantics differ from the rational reading (an integer quotient such as `1/6` in C) are counted and
listed, and the verdict uses the rational reading.

A mechanical, frozen mapping (not yet on main; see section 10) turns each extracted literal into the typed form: a
literal of the reading rule's forms goes to `typed_entry` as written; a quotient of two such literals ("1.0/6.0",
Julia "1//6") is exact if both operands are exact, and outside the input form otherwise; a literal with a decimal
exponent ("1.5e-3", "1.5d-3") is rewritten by moving the point ("0.0015"), which keeps its significant digits and the
place of its last written digit, and the rewrite is counted; Fortran kind suffixes ("_dp", "d0") and C suffixes
("f", "L") are stripped and counted. Anything else (names not resolvable by section 2.1, sqrt, arithmetic) is outside
the input form: the artifact is counted in its own row and gets no verdict.

## 4. The second method (the key)

`secondmethod/secondmethod_rk.py` (pinned, with its clean-room manifest `secondmethod_rk.py.clean.json`) was written
in a clean room and shares no code with `physverify` or any harvested repository. It implements the same box
semantics by an independent algorithm: REFUTED by natural interval extension with bisection; VERIFIED by exact
evaluation on points, by an exact rational witness (simplest rationals, then printed values), or by Poincare-Miranda
on a square subsystem; Shu-Osher input through its own exact conversion with the row-sum conditions; the SSP
coefficient on exact tableaux only, using the monotonicity of the feasible set in r (Kraaijevanger 1991; its sample
checks are implementation sanity only). It is given the same typed input as our kernel (exact entries as "p/q", a box
entry as its written decimal, whose half-ulp box both checkers read identically; asserted per entry, as in
`benchmark/crosscheck_rk/run.py`).

- Where the second method is UNKNOWN the item has no key: counted, unscored. Our VERIFIED or REFUTED on an unkeyed
  item is its own row, outside agreement; its soundness there rests on the independent re-check (section 3.2), also
  its own row. The unkeyed share is reported per source repository (the keyed set over-represents fully decimal
  tableaux).
- Time limit: 900 s wall per second-method call, on the machine class fixed here: a 2-vCPU x86-64 cloud VM (Intel
  Xeon at 2.20 GHz), 8 GB RAM, Linux, CPython 3.12, at most two checker processes at once. The limit is
  machine-dependent: in the development cross-check one item ran 899.4 s against the same 900 s limit
  (`benchmark/crosscheck_rk/RESULTS.md`). A TIMEOUT is UNKNOWN for that item: the item is unkeyed and counted in its
  own TIMEOUT row. Our own kernel's limit (`rk_box.MAX_SECONDS`, 120 s) is machine-dependent in the same way; past it
  our verdict is UNKNOWN.
- The second method does not decide the SSP coefficient on a box (it answers 'ssp on box not implemented').
- Before the freeze, the development cross-check (`benchmark/crosscheck_rk/`, 1044 items; development, not a result)
  found 0 disagreements where both decide.

## 5. Mutation set (main measurement)

### 5.1 The property, fixed before mutation

For each extracted T artifact, before any mutant exists:

- if both answer keys (section 2.2) agree on a claim of the attached text (an order p, an SSP coefficient C), that
  claim is the property;
- otherwise the property is order p, the largest p <= 5 that the second method VERIFIES on the original; and, for an
  all-exact original whose exact SSP coefficient C > 0, also "SSP coefficient >= C";
- an artifact with no property (the second method verifies no order) is not mutated; counted.

Detection = we REFUTE the property on the mutant.

### 5.2 Operators (T only)

Mutants are made in SOURCE: a literal is edited in a scratch copy of the repository file, and the mutated object is
re-extracted mechanically (diff-guided from the adjudicated record), so B1 and we see the same mutant. Mutations act on
the raw literal text; the reading rule of section 3.1 is applied again to the result, and changes of width class
(exact to box or back) are reported per operator. Entries eligible: every numeric literal of the artifact except the
structural zeros on and above the diagonal of a Butcher A.

Ten operators, fixed:

1-3. scale_k, k in {1, 3, 6}: v -> v (1 + s 10^-k), s = +1 or -1 by the seed; written as the exact finite decimal
   of the product.
4-6. typo_k, k in {3, 8, 12}: the k-th significant digit replaced by a different digit (by the seed).
7. transpose: two adjacent differing digits of one literal swapped.
8. sign: the sign of one nonzero entry flipped.
9. swap: two entries with different text swapped.
10. drop_stage: one stage removed (its row and column of A, its b and c entries; in Shu-Osher form its row and
   column of alpha and beta), only where this is a pure deletion of literals from array literals.

Three mutants per artifact per operator, chosen with the seed 20261203 (a `random.Random` seeded with the string
`"20261203:<artifact id>:<operator>:<n>"`), distinct where possible. An operator that does not apply (typo_12 on a
literal with fewer than 12 significant digits, transpose on a literal whose digits are all equal, drop_stage on a
one-stage method or a non-array layout) is counted per operator, not skipped silently.

### 5.3 Keys and rows

The key of a mutant is the second method's verdict on the property. Key VERIFIED = an equivalent mutant (the property
still holds): its own row, outside the detection rate. Key REFUTED = non-equivalent: in the detection denominator.
Key UNKNOWN or TIMEOUT: unkeyed, counted. Our UNKNOWN on a keyed non-equivalent mutant is a miss, in the denominator.
Per-artifact cluster counts are reported beside every rate (mutants of one artifact are not independent; the Wilson
intervals do not account for this).

### 5.4 KERNEL-REACH

Neither our kernel nor the second method decides an SSP coefficient on a box. A mutant whose property is an SSP
coefficient and whose typed form has a box entry has no key: it is counted in its own KERNEL-REACH row, out of the
detection rate, never dropped silently. The same row holds Shu-Osher inputs refused at the front door by
`ssp.shu_osher_K` (row sums not exactly 1) for the SSP property.

### 5.5 Blinding

The runner and every adjudicator receive items in a seeded shuffled order under identifiers that do not say whether
an item is an original or a mutant.

## 6. Baselines

### 6.1 B1: the repository's own test suite

On each repository: the suite runs on the original first; if it does not pass there, B1 is unusable for that
repository (counted). B1 detects a mutant iff the suite passes on the original and fails on the mutant. Test command
by a fixed rule: Python `python -m pytest -q` at the repository root; Julia `Pkg.test()` of the package; C, C++,
Fortran the documented CMake/CTest build and test if there is one, else B1 is not run (counted).

Sandbox, for every B1 step: bubblewrap as for the clean-room sessions, the scratch copy of the repository as the only
writable directory, read-only system directories, no home directory, 2 CPUs, 10 min wall per run, no network while
tests run. Dependencies are installed in a separate preparation step per repository, in the same sandbox, with
network on and only the package manager run (no test is run in it), 30 min wall; a repository whose preparation fails
or whose tests need the network is B1 'not run', counted. Total B1 budget per round: 2 h of test wall time, mutants
taken in a seeded order; past the budget a mutant is 'not run', counted. Nothing of B1 runs before the freeze.

Prediction, stated up front: most B1 runs will not run (build times of the C++ and Fortran codes on 2 CPUs, the 2 h
budget), so B2 carries the comparison.

### 6.2 B2: our own empirical check (T only)

Written and frozen (committed and pinned by a dated line) before any mutant is generated. Order: integrate in IEEE
double with N = 16, 32, ..., 1024 steps on (P1) y' = y (1 - y), y(0) = 1/2, t in [0, 2]; (P2) y' = y cos t, y(0) = 1,
t in [0, 1] (exact y = exp(sin t)); (P3) u' = -v (u^2 + v^2), v' = u (u^2 + v^2), (u, v)(0) = (1, 0), t in [0, 2]
(exact (cos t, sin t)); the observed order is the least-squares slope of log error against log step over the N whose
error exceeds 1e-13. B2 says "order p fails" iff the observed order on some problem is below p - 0.5. SSP: forward
Euler first-order upwind for u_t + u_x = 0, 200 cells, periodic, step initial data, Courant number 0.99 C, 100 steps;
B2 says "SSP coefficient >= C fails" iff total variation grows by more than 1e-12 (relative) in some step. Tolerances
are the ones written here; B2's false-alarm rate on the originals is reported.

## 7. Endpoints

- SOUNDNESS, reported first: every VERIFIED of ours where the second method REFUTES the property (originals,
  equivalent mutants, non-equivalent mutants). Bar: 0. One case is the run's headline. Beside it, every REFUTED of
  ours where the second method VERIFIES.
- HEADLINE, fixed before any data: the detection rate on the keyed non-equivalent confirmatory mutants (section 1.5)
  of the cell "base not SEEN and operator family not exercised" (operators sign, swap, drop_stage), Wilson 95%
  (z = 1.959964). It is the headline only if that cell holds n >= 20 keyed non-equivalent mutants. Otherwise there is
  no headline, and the four cells of the 2 x 2 split are reported side by side, each with its counts and Wilson 95%
  interval. Cells are never pooled into a headline, and no other cell is promoted to headline after the data.
- PRIMARY: detection rate on keyed non-equivalent confirmatory mutants, in the four cells of the 2 x 2 split (Wilson
  95%, every cell printed whatever the headline), and PER OPERATOR within each cell, beside B1 and B2 on the same
  mutants (caught by us / by the baseline / both / neither). An operator with fewer than 10 keyed non-equivalent
  mutants in a cell gets counts, not a rate. Apart from the headline cell, which pools only the three operators of the
  not-exercised families, no detection rate pooled over operators or over cells is printed (the large perturbations
  would inflate it). The same tables over all mutants, the excluded ones (section 1.5) included and labelled, are
  printed beside them, not as results.
- SECONDARY: UNKNOWN rate; extraction, translation and kernel error rates (section 2); decided fraction of the doc
  claims under (d); scope fraction; unkeyed share per source; width-class changes per operator; the KERNEL-REACH,
  TIMEOUT, outside-input-form, not-applicable, SEEN and excluded-mutant rows; our verdicts on the originals (SEEN and
  not SEEN), labelled not confirmatory; sensitivity at S = 4 and S = 10.

## 8. Stop and honesty rules

- A VERIFIED of ours that the second method REFUTES: stop, classify (section 2.3), add a row to `docs/FAULTS.md`,
  before anything else is reported.
- Our checker and the second method both decide and disagree on any item (the rule of the development cross-check
  runner, `benchmark/crosscheck_rk/run.py`, which stops at the first such item): stop and classify. On originals this
  includes our false alarms.
- Both stop rules cover EVERY item: originals and mutants, SEEN and not SEEN, excluded mutants (section 1.5) too. SEEN
  and exclusion change only the label "confirmatory", never whether we stop.
- Predictions stay predictions: for example "B2 misses digit typos past k of about 6" is not printed unless measured.
- Development numbers (the cross-check, section 0) are never reported as round 1 results.

## 9. Pins

Main when this document was written: `b6a2313e524259d429d022c2135cf2be36260728`.

Files (path, sha256). The test reads this table, then applies the PIN lines of section 12 in order; the last pin of a
path wins.

| path | sha256 |
|---|---|
| `physverify/rk_box.py` | `452aba3d7fb8e3683475ac242d6bd434232d74e14bf4bea88ca9eee9c216d6a7` |
| `physverify/rk_box_recheck.py` | `8c56a43176cdbf2abef72a32780df8af8e02a87b2504eac58694fc82c0c4c79a` |
| `physverify/typed_entry.py` | `a85e908ca222befb097e6db1ffdd832978f3e2ae8ad64b704b472ac35a3b1497` |
| `secondmethod/secondmethod_rk.py` | `72233acd6f280a9f3dcb3808bbdff76ac609360db3dd59a152842c82d17527f8` |
| `secondmethod/secondmethod_rk.py.clean.json` | `1f0adbc07211b5f5dc718cf7443e97f1617753bb34884348445bddea2888f428` |
| `benchmark/artifacts/SEEN.jsonl` | `78dee185b17a7165a076db05d29cf445caed660f1908bcd932c05bbd57051230` |
| `tools/seen_match.py` | `099c74529a1e4e7104feb87c13616dc7f540013f43ff3d70f5558212f3af3dd8` |
| `benchmark/artifact_harvest/grep_rule.json` | `076b8365b0dbf0c1ca7e9eda14e96fe5807e48b85a9f0450afca418fbc825836` |
| `benchmark/crosscheck_rk/items.jsonl` | `2b35730506072962c0b9120a3fd2d06efdb2554164da3b86dbeef210098df25d` |
| `benchmark/artifact_harvest/source_list.py` | `3762979cac3ec847e41e3eb752628c0fad2b70c472da22fe8683bfa1de9c63fd` |
| `benchmark/artifact_harvest/source_list.json` | `e4bdf9c5c5db32f4c7fba52d8930acbb191abf7624e514fbf4a7ef5828500cc6` |
| `benchmark/artifact_harvest/source_list_v1.json` | `31f907a669953602aa0ada0cd796cd1839813c5e7f2c93f0a27877644f5db89c` |
| `benchmark/artifact_harvest/source_list_v2_unquoted.json` | `3677947fdb96e5cba8b69a104733d9d10b1adf496c92221be9a1868f5aaed2a9` |
| `benchmark/artifact_harvest/phrase_check.py` | `11f17b6c3d21cb2d8d9a014578159f63e58971dd668c51d11f074a4efc57d345` |
| `benchmark/artifact_harvest/phrase_check_v2_unquoted.txt` | `cd5ec1cadf906af929346d3e286f9af7c5d6fc68014c905ce0b4e57f59742d3a` |
| `benchmark/artifact_harvest/excluded_by_v2.py` | `5957c36c27a8667a11f83a5626d023c5a64fded988d9598e7d374848ef1f3474` |
| `benchmark/artifact_harvest/excluded_by_v2.json` | `007fff82bb86f64fd78cbb9c9304107c5b0eabebb9f1a6e92d4ac5ddf33f5966` |
| `benchmark/later_readings/RESULTS_dev_amended.md` | `b73f41fdf5d0cbf59175321d8148b8d073be6b599e14ae33a3613f53c3386303` |

Values (name, value, where the test reads it in the code). The test applies the VALUE lines of section 12 the same
way.

| name | value | read from |
|---|---|---|
| `typed_entry.S` | `6` | default of the parameter S of `physverify.typed_entry.typed_entry` |
| `rk_box.MAX_WITNESS_POINTS` | `512` | `physverify.rk_box.MAX_WITNESS_POINTS` |
| `rk_box.MAX_SECONDS` | `120.0` | `physverify.rk_box.MAX_SECONDS` |
| `second_method.TIMEOUT_SECONDS` | `900` | `SECOND_TIMEOUT` in `benchmark/crosscheck_rk/run.py` (the round 1 runner uses the same constant) |

Re-pin form, the only way a pin changes after the freeze: a dated line in section 12, one per line, exactly

    - YYYY-MM-DD PIN `<path>` sha256 `<64 lowercase hex>`: <reason>
    - YYYY-MM-DD VALUE `<name>` = `<value>`: <reason>

A PIN line may also add a path not in the table (for the files of section 10 when they are committed).

## 10. Where the draft and the code on main differ, and what is not on main yet

The draft of this design was written before some of the code; where they disagreed, the code on main was followed.

1. The draft's semantics ("VERIFIED = Krawczyk on a square subsystem", printed as "some exact tableau within the
   printed precision has order p") is replaced by section 3: on main a box VERIFIED is first an exact witness, then
   Krawczyk, and the text says "a method in the box has order p (witness: ...)".
2. The draft's labels "VERIFIED for some method within +-h of the written entries" and "VERIFIED (box) printed with
   the widest half-width" are not what the code prints; section 3.2 lists the code's labels (a box REFUTED gives the
   half-width of every entry; a box VERIFIED names its witness).
3. The draft read a printed zero as exact only on and above the diagonal of A, and kept a box for printed zeros
   below it, in b and in c. `typed_entry` reads every all-zero decimal as exact 0, wherever it stands; section 3.1
   follows the code and adds the zero-box sensitivity run.
4. The draft described the second method's verification as Miranda only; on main it first tries an exact rational
   witness, then Poincare-Miranda (section 4).
5. Our SSP verdict on exact input is `ssp.coefficient`, which takes both Butcher and Shu-Osher forms; the
   development cross-check used it on Shu-Osher items only.
6. The engineering design page the draft was based on is not on main; this document relies on the draft and the code.

Not on main at the freeze; each is committed and pinned by a PIN line in section 12 before its first use, and must
implement what is written here: the round 1 runner (typed input to both checkers, labels, rows); the literal-to-typed
mapping of section 3.3; the mutation generator of section 5.2; the B1 sandbox runner; B2; the briefs of the
collector, extractor, adjudicator and key-author sessions. A cap on collection effort, if one becomes necessary, is set
by a dated line before the first extraction and applied by a seeded sample of hit regions.

## 11. Round 2 (a note, not part of round 1)

Limiters (L) and stencils (S) are scored once a clean-room second method exists for each. Their operators, from the
draft: limiter: move a breakpoint, change a slope, remove a clamp; stencil: perturb one weight, shift one index. Their
B2: total-variation growth on a step for limiters, observed order for stencils. Published tables may also enter there.

## 12. Dated lines

- 2026-12-03 Reporting only (no endpoint, bar, stop rule or headline choice changes): wherever the detection rate of the section 7 headline cell (base not SEEN x family not exercised) is printed, in the results file or the paper, the detection rates of B2 and, where it ran, B1 on the SAME cell are printed beside it, each with counts and a Wilson 95% interval, with this sentence: the cell is the headline because it is the one the kernel could not have been tuned for, not because it is the hardest. If B2 detects all or nearly all of the cell, the report says the cell is easy.
- 2026-12-03 Reporting only: the report states that query v2 still admits off-topic repositories (example: cheind/pytorch-blender, admitted through one of the query phrases, which we read as "time integration"). They stay in by the rule and contribute what the grep finds.
- 2026-12-03 Reporting only: the cost of v2 is reported as the T hit lines of ranocha/BSeries.jl under the v1 commit (177, from benchmark/artifact_harvest/excluded_by_v2.json) beside the total T hit lines of the v2 population once harvest counts exist, not only as "one repository".
- 2026-12-03 Reporting only: equivalent mutants. The report gives at least one worked example of a mutant whose property still holds, and counts equivalent mutants per claimed order. Mechanism, measured on benchmark/crosscheck_rk at S=6: of the 794 mutants there, 29 get VERIFIED from the second method (and from ours); all 29 claim order 1 and all edit A[2][1] only (midpoint 5, heun 4, ralston2 10, sqrt2rk2 10). Order 1 reads only sum_i b_i = 1, so an edit of A cannot change it; the other 61 order-1 mutants edit b and are all REFUTED. It is not a perturbation landing inside a half-ulp box. Example: a typo in a_21 of the midpoint method changes the tableau but not its order-1 claim, which reads only the weights b; that mutant is equivalent and is not counted as a miss.
- 2026-12-03 PIN `benchmark/artifact_harvest/source_list_v1.py` sha256 `c24db64c09cf8cbece5584219688eee72dde4c41891c3aa34839905160a73ad9`: the v1 query script, byte-identical to benchmark/artifact_harvest/source_list.py in commit 87cf0a0 (the script_sha256 recorded in source_list_v1.json); kept, not run.
- 2026-12-03 Commit 87cf0a0, named in section 1.1 as holding the v1 script text, is not on the public history (a rebase dropped it). Its script is kept byte-identical as benchmark/artifact_harvest/source_list_v1.py (pinned above); the output source_list_v1.json was already pinned in section 9.
- 2026-12-03 Collection scope (decided from benchmark/artifact_harvest/hits.json counts only, before any region was opened): no cap and no sampling; all 1568 T regions in 15 repositories are collected, in 31 collector sessions of at most 80 regions each, split consecutively in region-id order (benchmark/artifact_harvest/collector_chunks.py, sha256 617605010dbc5a43aa954c8cc1e2f50ccaf87da528f3f3e75fd662b14a12fb39). Duplicate artifacts across chunks are merged by file and literal lines before extraction.
- 2026-12-03 Reporting only: one repository holds 1052 of the 1568 T regions. Every endpoint is reported per repository as well as pooled; the headline-cell detection rate is also printed with the largest-contributing repository left out (a sensitivity line, never the headline); each 2x2 cell prints the number of distinct base artifacts and of repositories behind its mutants, since mutants of one artifact are not independent and a Wilson interval over mutants overstates precision.
- 2026-12-03 PIN `benchmark/artifact_harvest/briefs/collector_T.md` sha256 `09cc6842376f6c03cb7ace26f22555dc4e59a1e92cb145aa2233b321adfbec57`: the collector brief, used verbatim for every collector session. It is narrower than s1.4: a collector sees only the files holding >= 1 region of its chunk (whole files, at the pinned commit), grep_rule.json verbatim and its chunk's regions.json, not the whole repository. Explicit RK coefficient layouts outside s1.3's two forms (low-storage 2N/2S, others) are recorded with type_T false and reported in their own row ("explicit RK found, outside the round-1 forms, not extracted"); they are never converted. A region whose artifact continues into a file not given is passed over as "unreadable: continues outside the provided files".
- 2026-12-03 Scope cases, prompted by the location output of collector sessions w0505 (SciML/RootedTrees.jl) and w0504 (CliMA/ClimaTimeSteppers.jl); written before any extraction, with no coefficient entries seen by us. Collectors keep only locating; the adjudicator applies these rules from code structure, blind to verdicts. (a) Commented-out code and (b) docstring or doctest examples are collected, extracted and adjudicated `inactive`. Their originals are checked and reported in their own row, and the section 8 soundness stop rules apply to them as to every item. They are NOT mutated: a repository test (B1) cannot see dead text, so the comparison has no meaning there. This narrows the section 5 mutation base to `active` artifacts. (c) The explicit half of an additive or IMEX pair is IN as type T if and only if the code builds it as a standalone explicit method; if it exists only inside the additive object it is OUT ("IMEX, out of type"). (d) Multirate coefficient sets (e.g. MIS, Wicker-Skamarock) are explicit RK found outside the round-1 forms: recorded with type_T false and counted in that row, not extracted. (e) A Butcher matrix A given as literal data with the weights b derived by code (e.g. b taken from the last row of A) is not a literal (A, b) pair: OUT of type T for round 1, counted in the outside-the-round-1-forms row. Nodes c derived by code do not matter, since c is optional in s1.3. Re-runs: every collector output and manifest is kept. If a chunk is re-run, the first complete output counts; a re-run replaces only a session that ended without writing output, and both are kept and reported.
- 2026-12-03 Step code (written AFTER seeing seven collector location outputs; the case was raised by those of GeoscienceAustralia/anuga_core c1 and c2, conservation-laws/ryujin and cselab/aphros; no coefficient entries seen by us). (f) An explicit RK step written as code, with literal stage-combination weights (e.g. vector-update calls such as saxpy or sadd) rather than as a coefficient table, is IN as type T in Shu-Osher form if and only if every alpha_ik and every beta_ik is fixed by literals in the code, and OUT (to the outside-the-round-1-forms row) otherwise, e.g. when any weight is a run-time parameter or computed. beta_ik is the product of the literal factors multiplying dt*L(u_k) after purely syntactic distribution (e.g. 1/4 * (u1 + dt*L(u1)) gives beta = 1/4 * 1 = 1/4; a bare dt*L(u_k) has factor 1); no algebraic simplification beyond multiplying literals. Every stage must call the same right-hand-side operator (same function name and argument pattern); a different operator in some stage (splitting, IMEX, or a limiter that may sit inside L) puts the artifact OUT, to the other-forms row. The adjudicator tags these artifacts `step_code` and every endpoint is reported in two rows, T in tables and T in step code. The rule applies by adjudication to every collector output, those already collected included (e.g. an artifact a collector recorded as other_explicit_rk is re-tagged from its recorded location); no collector is re-run for it. Tableaux written in comment documentation (e.g. Doxygen/LaTeX) are documentation under (b), `inactive`. If a documentation tableau disagrees with the step code or table of the same scheme in the same repository, the adjudicator counts it in a row of its own and the report gives it; it does not change any endpoint.
- 2026-12-03 PIN `benchmark/artifact_harvest/briefs/extractor_T.md` sha256 `b4bafe69e0d0f6e1c0db4cb7bbee15d7baba75b4b8220d094e62435c95a127f3`: the extractor brief, used verbatim for every extractor session and for the blind re-adjudication (see the PIN extraction line below).
- 2026-12-03 PIN `benchmark/artifact_harvest/briefs/adjudicator_T.md` sha256 `e781e2363f676cebf863bf11938a1600aefd05c88d8d7401a66985e483775168`: the adjudicator brief, used verbatim for every adjudicator session.
- 2026-12-03 PIN `benchmark/artifact_harvest/briefs/scope_rules.md` sha256 `8df02097492dd6f6f0fd106238ff349ac5d8fe8db72e0ac272169cc963c5188c`: section 1.3 and the two section-12 scope lines (Scope cases, Step code), verbatim, written by make_scope_rules.py; given verbatim to every extractor and adjudicator session.
- 2026-12-03 PIN `benchmark/artifact_harvest/extraction_agreement.py` sha256 `db416946a3e08d3215368aa5f95188eb6f5fbe688fb42ed328fae58e86d50e90`: computes every extraction agreement figure of section 2.1.
- 2026-12-03 PIN `benchmark/artifact_harvest/escape_blocked.py` sha256 `edcee63921b738cf23943a1352e7fe64e50135428d3459bcfe0f48efc81a44b3`: stores third-party text that a repository word filter blocks with JSON \u escapes.
- 2026-12-03 PIN extraction (written before any extraction; the design follows section 2.1): the extractor brief, the adjudicator brief, scope_rules.md (section 1.3 and the two section-12 scope lines, verbatim) and extraction_agreement.py are pinned by the four PIN lines above. Each of the 31 collector chunks (collector_chunks.json) gets two extractor sessions, blind to each other and to the collector, each seeing the same files the collector saw plus scope_rules.md, and one adjudicator session that also sees both extractor records (labels P and Q assigned by random.Random("20261203:pq:<chunk>")) and the collector record, decides from the source, and writes only the adjudicated record and an artifact matching; every agreement figure (per entry, per artifact, Cohen's kappa per region outcome, error rates against the adjudicated record) is computed by extraction_agreement.py, never by a model. Blind re-adjudication: 4 chunks drawn by random.Random("20261203:readj") (readj_chunks.json) are re-done with the extractor brief by a session that sees no P, Q or collector record; its agreement with the adjudicated record is its own row (its artifacts are matched to the adjudicated ones by the script: same file, overlapping lines, one to one). A literal is numeric literals (with type or kind suffixes) combined only by + - * / and parentheses; other entries are recorded as expressions and are outside the input form under section 3.3 (own row, no verdict, not mutated). Third-party text that a repository word filter blocks is stored with JSON \u escapes by `benchmark/artifact_harvest/escape_blocked.py` (pinned above; parsed values unchanged, each decoded string verified at its source file:line, escape map without the decoded text).
- 2026-12-03 FREEZE scope (written before any extractor, adjudicator or re-adjudication session starts): scope_rules.md is frozen at this pin for round 1; a case it does not decide is recorded ambiguous:true with its own count and no rule is added until round 2, where any such rule is marked designed-after.
- 2026-12-03 AMEND escape_blocked.py (written after the tool refused the adflow collector record, before any escaped record landed): prose fields may be escaped only for a blocked substring that is also escaped in a verbatim-source field of the same record, same identifier and same source line; anything else in prose still refuses; --verify unchanged; the escape map holds no decoded text. Re-pinned: escape_blocked.py sha256 5494bfc87dcd43542434d8f042eb1d8a18bddff1d2484f7a9e27e77254ae5509.
- 2026-12-03 AMEND escape_blocked.py, second (written after the amended tool refused one prose field of the adflow collector record, a pass-over region note naming the identifier at its declaration line, before any escaped record landed): a prose occurrence with no in-scope tie may be escaped only if its identifier is strictly longer than the blocked word it contains and the escape map cites a source file:line where that exact identifier occurs, which --verify checks against the pinned source; an identifier equal to a blocked word always refuses and is decided by hand. Correction to the previous AMEND line: its "--verify unchanged" means the check of verbatim strings against the source is unchanged; --verify also gained a check that every prose escape rides on a listed verbatim occurrence in its scope. The earlier PIN and AMEND lines stay. Re-pinned: escape_blocked.py sha256 6e63d0f5864b48a3e5ba8ba63e3b60c04dd6561088d657f4baaef88c15607d25.
- 2026-12-03 AMEND escape_blocked.py, third (written after the adflow collector output was seen: four name_in_code fields join two source names with ' / ', which --verify refused as not verbatim; applies to all records): name_in_code is a label that no checker or agreement script reads (tested: perturbing it leaves extraction_agreement.py output byte-identical, tests/test_name_in_code_invariance.py, on a synthetic chunk and on every committed collector record that has one; no other .py under benchmark/artifact_harvest/ names the key), so it is escaped and verified as a prose field: each identifier in it ties to a verbatim field of its own artifact (entry text, factors, attached text) or cites a source file:line as in the second AMEND line; it is no longer checked verbatim, and no prose field can ride on it; there is no special case for ' / '. The verbatim check of entry text, factors and attached text is unchanged. The earlier PIN and AMEND lines stay. Re-pinned: escape_blocked.py sha256 faa0a29c4e485b0f98f6ba2d7669a208df8a7cb1d2acedccc2d43c72466718ab.
- 2026-12-03 PIN round-1 loader and runner (written after the 97 extraction records landed on main, before the loader, the runner or any agreement script was run on any of them; the guard rules were designed after seeing the anuga, ClimaTimeSteppers, ryujin, Fortran-Astrodynamics-Toolkit, moose and Trixi.jl c14 extraction outputs and the w0551 fixture, so they are NOT blind to those repositories, and every refusal row is reported with its cause): benchmark/artifact_harvest/loader.py sha256 46367d2fd98144a0d14613d019958ae3e6256c3240dfdb9c977d0288b60b6fce, benchmark/artifact_harvest/run_round1.py sha256 14af52d1ea8b8d0aec1bb8f8537f1befc68677e94bc931d40fe97af72739df06, benchmark/artifact_harvest/agreement_exploratory.py sha256 5b85f5f57eda9a70a2a4ae37754372ab169aedddde3876845cc26d13901033f5 (EXPLORATORY rows only; the headline agreement is extraction_agreement.py as pinned above). The module docstring of loader.py is the rule text. Literal forms our pinned typed_entry.py refuses (Fortran 1.d0, trailing-dot 1., digit separators, hex) are refusals caused by our parser, not by the repositories, and are counted per form. The third escape_blocked.py AMEND's sentence that no other script names name_in_code is superseded: loader.py names it only in its two schema-whitelist lines, and the claim that no verdict depends on it is carried by tests/test_loader_followup.py (label-field invariance with a mutation check). The G10 rule that every occurrence of a claimant's text on its line must be maximal was added after a hole was found in review (b = [0.5, 0.5*x]), as were the literal-inside-a-call and sign-lost refusals (sqrt(2.0) typed as 2.0; u - 0.5*dt*L(u) losing the sign).
- 2026-12-04 DESIGN round 2 (written after round 1 (benchmark/artifact_harvest/round1/) and the EXPLORATORY execution spike (exec_spike/) and pyGIMLi check (findings/) were seen; NOT blind to them; before any round-2 code, brief or adapter exists). Population unchanged: the 1568 regions and the 74 type-T artifacts of the landed adjudicated records at their pinned commits; no repository or artifact is added because a method works on it. Two routes, reported separately and together:
  (a) TEXT, schema v2: a new extractor/adjudicator brief pair (v2, pinned before use) adds first-class fields for what round-1 extractors had to invent (divisor of an entry, the source occurrence a factor comes from, an implicit unit coefficient, the lexical scope a name is resolved in); a new literal parser typed_entry_v2.py (pinned before use) adds Fortran exponent-letter d/D literals, trailing-dot and digit-separator literals; typed_entry.py and every round-1 number stay unchanged. Re-extraction (two blind extractors + adjudicator, round-1 protocol), blind by instruction AND by file absence (the v2 briefs say not to seek round-1, spike or finding outputs, and the clean room contains none; the network is shared, which the paper states), runs on every chunk whose round-1 adjudicated record holds at least one artifact; chunks with none carry their round-1 pass-overs unchanged, and the report says so. A schema-v2 loader (pinned before it sees round-2 records) keeps every round-1 guard; each new field gets its own guard and its own refusal cause.
  (b) EXECUTION as a guard-clearing second method, never a replacement: an artifact refused by the round-1 loader (or the v2 loader) for a LEXICAL cause only (maximal literal, coverage, incomplete, outside input form; NOT schema) is accepted iff an adapter that CALLS repository code (a constructor or function returning the table, or the step function with only its right-hand side, or the methods it calls on an object the adapter built, replaced by the tagging probe) reproduces every adjudicated position (executed double == nearest double of the adjudicated literal; exact rational equality where the code computes exactly) and yields no extra non-c coefficient. Adapters that select and evaluate source statements (as the spike's RootedTrees adapter did) are reported but clear nothing. No third-party file is edited; code that will not take exact or symbolic types is 'not executable with exact types', counted. Every adapter is committed with its sha256 and file:line call path, and runs under bubblewrap without network after an offline install.
  CONTROL for (b), fixed now: the set = round-1 typed artifacts whose cited lines are executable code (non-code, docstring and commented-out artifacts excluded up front: of round 1's 3 typed, T0013.2 is excluded as commented out). Each must be reproduced position by position under the rule above, else route (b) stops and nothing it produced counts. Route (b) results on the 21 artifacts the spike already extracted are tagged seen_by_spike and reported apart from the rest.
  TABLE KIND (decided mechanically by the v2 parser from the literal text, never by an extractor): every typed entry and item carries table_kind. INTENDED = an integer, an integer quotient or an exact rational literal (1/6, 1//6, Rational). WRITTEN-DECIMAL = a literal with a decimal point or an exponent (0.5, 0.1481..., 10-digit tableaux); its value is the exact rational of the decimal string. COMPUTED = the binary doubles the code uses (route (b)); each double is an exact rational. An item takes the weakest kind among its entries (INTENDED > WRITTEN-DECIMAL > COMPUTED). Verdict order, every kind: the conditions are first checked exactly on the entries' rational values; if they hold the verdict is VERIFIED with its table_kind (the table as written or computed satisfies them; e.g. Heun or SSPRK(2,2) written with 0.5 and 1.0). If they fail and the item is INTENDED: REFUTED. If they fail for WRITTEN-DECIMAL, the written-precision box (half a unit in each entry's last written digit) is checked with rk_box and its re-check: WITHIN-WRITTEN-PRECISION = an exact table in the box is certified to have order p; NOT-WITHIN-WRITTEN-PRECISION = some condition is excluded over the box; otherwise UNDECIDED. If they fail for COMPUTED: COMPUTED-WITHIN-BOUND = every condition's enclosure over the a-priori rounding box contains 0 (a necessary condition, not certified); COMPUTED-OUTSIDE-BOUND = some enclosure excludes 0, re-checked on the enclosing decimal box; otherwise UNDECIDED; the rounding radius is stated in every COMPUTED verdict. Only VERIFIED and WITHIN-WRITTEN-PRECISION are certified. Where an artifact has more than one kind (text and execution), every verdict is reported.
  CANDIDATE DEFECTS: a negative verdict on a real record (REFUTED, NOT-WITHIN-WRITTEN-PRECISION, COMPUTED-OUTSIDE-BOUND, or non-autonomous NOT CERTIFIED with inconsistent observed c) is reported as a CANDIDATE defect. It is called a defect only after an independent check with the repository's own code (a convergence study as in benchmark/artifact_harvest/findings/, or route (b) reproducing the table) confirms it. Until then it may be an extraction error. The round-2 report also counts typed_entry_v2 refusals by reason (Refused.reason), one row per reason.
  STAGE TIMES (lesson of the pyGIMLi check, findings/pygimli_rk3_stage_time.md: its A and b are a correct SSPRK(3,3), the defect is entirely in c, which round 1 neither recorded nor checked): every typed item carries the c the code USES (route (b) reads it from the time argument passed to each right-hand-side call; route (a) records it only where the source states it, else c is 'not observed'). The checker adds a stage-time consistency check c_i = sum_j a_ij, the condition under which the autonomous order conditions imply the non-autonomous ones (sufficient, not necessary). An order claim p is reported separately for autonomous problems (A, b only) and for non-autonomous ones: with consistent observed c, the autonomous verdict carries over; with inconsistent observed c the verdict is 'order p certified for autonomous problems only; non-autonomous order NOT CERTIFIED' (optionally, if cheap, the extended conditions on (A, b, c), the time component treated as a partitioned method, are evaluated and the highest order met is reported); with c not observed the non-autonomous verdict is 'c not observed'. The pyGIMLi order-1 result stays an empirical convergence finding, labelled so.
  Reported: typed count per route and per repository, refusal causes (v1 and v2 side by side), route agreement, checker verdicts per p and per table_kind, the guard false-alarm count on the executable subset (stated as selected by 'runs', not random). Headline: share of the 74 typed by (a), by (b), by either, against round 1's 3.
  PRE-STATED INTERPRETATION (written before anything of round 2 runs): if routes (a) and (b) together type fewer than 20 of the 74 type-T artifacts (counting seen_by_spike ones), we conclude that text extraction into a fixed form is not the bottleneck to fix next, and round 3 changes the unit of verification rather than the form.
- 2026-12-04 PIN round 2 (before any round-2 extraction, loader or adapter runs on a harvested record): at main 47479c1, sha256 physverify/typed_entry_v2.py f03fc38ee32a65f312c1824beaaa01d30877122adc059397a179c66922fb51b3, physverify/rk_round2.py fb337abe72b4b1aa5f4a9b5f4636d6ae34b7791f80b451a7de3b90b462321c6b, benchmark/artifact_harvest/briefs/extractor_T_v2.md 7fdae1f526d405e2fbd76896d06d7d50b3b0254fc3931c0240c7c10b38360ebe, benchmark/artifact_harvest/briefs/adjudicator_T_v2.md ed9b7bcbbb54604e822097105fd20d9a8b28b93d8cb388450b87c3805d883000. Round-2 extraction runs these briefs on the 13 chunks whose round-1 adjudicated record holds at least one artifact (counts.artifacts >= 1), two blind extractors and one adjudicator each, outputs under benchmark/artifact_harvest/extracted_v2/. Re-adjudication as in round 1: 4 of those 13 chunks, drawn by benchmark/artifact_harvest/readj_draw_v2.py (seed 20261204:readj2; readj_chunks_v2.json sha256 3c69db5c3758d3dccbe3105aa119402155a70ebafa395c67ea42fd3bbb7af19f), are re-done by one more blind session with the v2 extractor brief, which sees neither the two extractions nor the adjudication (by instruction and by absence), and is compared against the v2 adjudicated record, reported beside round 1's 0.297 missing on 64 entries. The schema-v2 loader and the execution adapters are pinned by their own lines before they see a round-2 record.
- 2026-12-04 PIN round-2 loaders (before either loader or the runner runs on a round-2 extraction record; benchmark/artifact_harvest/extracted_v2/ is not yet on main): at main 673ec6c, sha256 benchmark/artifact_harvest/loader_v2.py 5d37e637e9bddfb12f8a15776c255ac0711ebfacf5fa62eadf13ada903232fe7, benchmark/artifact_harvest/loader_v2_r56.py 60fbfe83ae94e2af425c647e7a756982a5517d2c5f2ce7da9985b53149b5485e, benchmark/artifact_harvest/run_round2_text.py b4a0233718341e5bef274de9a4ed19e2fa06e309b26f342c0a68416e47d33ab5. PRIMARY: the headline (the typed count of the 74 type-T artifacts, compared with the pre-stated threshold of 20) uses loader_v2.py only, which was written blind to round-2 outputs. SECONDARY: loader_v2_r56.py adds R5 (an absent step-code Shu-Osher term is read as 0 only when the stage statement is covered mechanically in full, with an operand check) and R6 (a repeated step-code term is summed when the entries cite distinct occurrences in one statement); both rules were designed AFTER we saw round-2 outputs. Its counts are reported next to the primary ones, labelled post-hoc, with a per-artifact delta (run_round2_text.py --rules both, rules_compare.md), and never replace the headline; r56 is stricter than the rules as first stated, since it adds the operand check and requires every token to be covered. KNOWN BLIND-LOADER DEFECT, found before any run and left unfixed on purpose so the pin stays blind: when two implicit_unit alphas sit at one position, the last one wins silently (1, not 2); r56 refuses such pairs, and any artifact typed by the blind loader but not by r56 for this reason is reported as a blind-loader defect, not as a verdict. KNOWN REACH LIMIT: the real pyGIMLi record (T0002.2) types under neither loader (the round-1 G3 call on a bare-unit line; B2: k1/k2/k3 rebound), and only its stage times c = (0,0,0) are read, so the text route as built cannot reach the flagship stage-time defect; that stays an empirical convergence finding (findings/pygimli_rk3_stage_time.md), and reaching it is route (b)'s job. SCOPE OF THIS RUN: route (a) (text) only. The pre-stated 20-of-74 interpretation is about routes (a) and (b) together; if route (b) has not been run when results are reported, the report states the (a)-only count against 20, says (b) is outstanding, and draws no round-3 conclusion from (a) alone. CLEAN-ROOM AUDIT: 39 of the 43 round-2 session manifests have 1 to 5 tool calls flagged as naming a path outside /work; spot audits (w0677, w0690, w0701 and others) found only regex and pipe slashes in grep/sed/cut arguments and the sandbox's own /tmp scratch, and no file outside /work was read.
- 2026-12-04 DEVIATION round-2 agreement (written after the round-2 run of 2026-12-04 and before any round-2 agreement number was computed): the pinned benchmark/artifact_harvest/extraction_agreement.py (unchanged, sha256 `db416946a3e08d3215368aa5f95188eb6f5fbe688fb42ed328fae58e86d50e90`) refused round2_text/agree_input because an adjudicated artifact holds two entries at one position (jacobwilliams__Fortran-Astrodynamics-Toolkit__c1of1 T0002.1, src/rk_module.f90 338-348, beta[4][1] and beta[4][2] twice each: a repeated step-code term). This was found when the run happened; no agreement number had been computed, for any chunk. Rule: EXCLUDED = every adjudicated type-T artifact, in any of the 13 chunks, holding >= 2 entries at one `pos`, found mechanically over all chunks, not only the first one the script hit. A count of positions over every adjudicated record of agree_input (no agreement computed) gives N = 1, the artifact named above (13 entries, 11 distinct positions); benchmark/artifact_harvest/agreement_round2_excl.py finds and lists N and every EXCLUDED artifact again. Figure (i) UPPER: the pinned script, unchanged, run through its own entry point on a copy of agree_input (round2_text/agree_excl/) from which each EXCLUDED adjudicated artifact (with its `matching` row) and the P, Q, L and readj artifacts matched to it are removed. The match is extraction_agreement.mechanical_matching (the pinned function); for P, Q and L it must equal the adjudicator's `matching` row, else the script refuses. Biased upward: the excluded artifacts are the hard case. Figure (ii) CONSERVATIVE: the raw counts of (i) plus, for each EXCLUDED artifact, each of its distinct entry positions added to the entry universe and counted as missing for P, Q and (in chunks with readj.json) readj, and as not agreeing for P vs Q; at artifact level each EXCLUDED artifact is added to the type-T and all-artifact universes and counted as wrong for P, Q and (in readj chunks) readj, and as not agreeing for P vs Q. Region-level figures are those of (i) (no region is removed). (ii) is computed from numerators and denominators, not from rates. Round 1 had no repeated positions (the strict script accepted it), so round 1's readj figure 0.297 (19 missing of 64 entries) compares only with the population definition of figure (i); both figures are reported side by side. The pinned script is not changed (no multiset positions).
- 2026-12-04 AMENDMENT route (b) (before any round-2 adapter output exists; decided by the team before any round-2 adapter was built or run; written blind to benchmark/artifact_harvest/extracted_v2/, using only the cause names of round1/loader_S6.jsonl and round2_text/loader_v2.jsonl and the cause-name tables of round2_text/report.md). (1) CONTROL: the pinned control set (round-1 typed artifacts whose cited lines are executable: SciML/RootedTrees.jl T0015.1, a doctest, and T0019.1, a test; T0013.2 excluded as commented out) consists of inline tables that only statement evaluation can run, which the DESIGN line says clears nothing; read literally, (b) would stop at the control. Amendment: the control checks the reproduction chain, not guard clearing, so the control artifacts may be run by statement evaluation; each must reproduce every round-1 typed position under the pinned equality rule (executed double == nearest double of the literal; exact equality where the code computes exactly); T0019.1's written 1 / 6 evaluates to Float64 and is reported COMPUTED. A failed control = route (b) STOPS and nothing it produced counts. (2) C-CONTROL (gating): the tagging probe run on pyGIMLi's order-3 step (pygimli/solver/solver.py 2775-2781) must read stage times c = (0, 0, 0), the value established independently by findings/pygimli_rk3_stage_time.md (convergence study); any other reading = the probe's c-reading is broken and route (b) STOPS. (3) EXPLORATORY row (not gating): the 6 probe-run step-code artifacts (pyGIMLi 3, moose 3) against their round-1 adjudicated positions. (4) LEXICAL CAUSES, by principle: a refusal cause is lexical iff it refuses a READING OF TEXT (literal occurrence, coverage, bare unit, implicit unit, divisor, completeness of what was read, a value text reading cannot produce); it is not lexical if it refuses the record's structure or schema. TEST: an artifact qualifies iff EVERY cause in a loader's all_causes is lexical, for the round-1 loader (round1/loader_S6.jsonl) OR the v2 blind loader (round2_text/loader_v2.jsonl); either suffices (the DESIGN line: "round-1 loader (or the v2 loader)"). Every cause name occurring in the all_causes of those two files, with its class: LEXICAL: "G10 '/'", "G10 other", "G11 RHS subscript", "G11 other", "G13 name bound more than once", "G13 name not resolved in the file", "G2 verbatim", "G3 bare unit", "G8 incomplete", "arithmetic or other form", "computed", "divisor_refused", "factor hidden in name", "factor hidden in name: stage vector", "implicit_unit_refused", "literal inside call", "occurrence reused", "outside the given files", "quotient (box operand, zero or signed denominator)", "sign lost", "typed_entry refused the literal form: other", "typed_entry refused the literal form: trailing dot"; NOT LEXICAL: "G1 invented off-schema field", "G1 schema other". Standing rulings (team, 2026-12-04), also for names that do not occur in the two files: LEXICAL = G10 (incl. '/'), G11 (no_code, <form>, RHS subscript), G3 bare unit, G8 incomplete, G2 verbatim, G13 (name bound more than once / bound value not a literal / name not resolved in the file), sign lost, literal inside call, factor hidden in name (incl. stage vector), occurrence reused, arithmetic or other form, outside input form, maximal literal, coverage, typed_entry literal-form refusals, exponent rewrite loses the box, quotient (box operand, zero or signed denominator), typed_entry_v2 reasons, implicit_unit_refused, divisor_refused, factor_source_refused, scope_refused, time_arg_refused, step_coverage_unparsed, step_term_unclaimed, step_operand_mismatch, computed, computed via shared default, outside the given files, step-code product with a box factor; NOT LEXICAL = every G1 variant (schema other, invented off-schema field, position recorded twice, R6 refused), schema_unknown_field, out-of-shape nonzero, shu_osher_alpha_sum, not_type_T, no v2 artifact, mapping 'other'. A cause name met by the route (b) runner that is in neither list stops the run. G3 (bare unit) is lexical on the principle (it refuses reading an implicit factor 1 from text), and this matters for pyGIMLi, whose three artifacts are refused by the v2 blind loader for lexical causes only (T0002.1 and T0002.2 with G3 bare unit as the leading cause). Correction made before this line was written: 'arithmetic or other form' was first placed among the non-lexical causes in the brief; it refuses a value text reading cannot produce, so it is lexical. (5) ADAPTERS: ACCEPTING adapters call repository code (a constructor or function returning the table; the step function with only its right-hand side replaced by the tagging probe; methods on an object the adapter built). NON-ACCEPTING adapters are reported and clear nothing: statement selection and evaluation (the RootedTrees.jl inline tables), and any adapter whose position mapping comes from the record rather than from the code's own structure; XCALibre.jl _rk_alpha (tuple element k -> beta[k][k-1]) is NON-ACCEPTING unless the step that consumes it runs under the probe. (6) CEILING, computed before the run: moose T0030.1-3 have a G1 cause under both loaders (not qualifying); Trixi.jl T1007.2 (methods_SSP.jl 41-47) is a comment block, not code; ClimaTimeSteppers.jl's 3 are already typed by (a); XCALibre.jl is non-accepting; anuga_core's stage arithmetic runs in compiled code that does not build on this VM. Accepting-reachable beyond (a): pyGIMLi's 3 at most. Union with (a)'s 12: at most 15 of 74, so (a) and (b) together cannot reach 20, and the PRE-STATED INTERPRETATION of the DESIGN line is TRIGGERED NOW, before (b) runs: text extraction into a fixed form is not the bottleneck to fix next, and round 3 changes the unit of verification. Beside it, always: 35 of the 74 (Fortran, C, C++) are not executable ON THIS VM (no C++ or Fortran compiler, no root); that is a toolchain limit, not a limit of the method. Route (b) is still run, for the pyGIMLi stage-time reading by execution and for the reproduction chain. The PIN line with the adapter hashes comes later, in its own commit, after review and before any adapter sees a round-2 record.
- 2026-12-04 PIN route (b) (before run_route_b.py runs on any round-2 record): at main ebc5270, sha256 benchmark/artifact_harvest/exec_r2/adapters/CliMA__ClimaTimeSteppers.jl.jl 86ddcf13da68a3e19759c89720bbf401c5aab06e6ab29883da7af4e615b90894, benchmark/artifact_harvest/exec_r2/adapters/SciML__RootedTrees.jl.jl 45dd934ff67f941aabf7920841e27140e767082dc4aaaf826af4d095f392820b, benchmark/artifact_harvest/exec_r2/adapters/gimli-org__pyGIMLi.py f9293f9269fedb570b2f83010a3ac3bbc7f93eafac2d38edc234e16830c4c2a8, benchmark/artifact_harvest/exec_r2/adapters/idaholab__moose.py b9f4253655f62280e3b1dee6b1a9b0e061764303e24d512d6396db94f6452e52, benchmark/artifact_harvest/exec_r2/adapters/mberto79__XCALibre.jl.jl d4ed3301d8a0d32b55891033bd3ba603a39ca4ad18dcea7affde7a8b00b640ad, benchmark/artifact_harvest/exec_r2/probe.py 9fc4571e95d34367f7bb4e091cca7c79bce4821932e5dc1006b35f3903ad5f48, benchmark/artifact_harvest/exec_r2/run_adapter.py 9a13d26bc471274eabf7a3385886e7d4ff585823022c7a284b86f6befffb386d, benchmark/artifact_harvest/exec_r2/run_adapter.jl 4cb947f6fd694e8db2e05c9f0b6d98cd22df88cb3785d7b2db2247ef90e42565, benchmark/artifact_harvest/exec_r2/stmt_eval.jl 1486a6f9e30b5ea23451584b61bbf82d61cb82dd2fb72f4928bae0689451de4d, benchmark/artifact_harvest/exec_r2/run_route_b.py 9f9c9f89fbd333c46f86f1729d3dca9ce8095005e4c5595b205a2535ba34463d, benchmark/artifact_harvest/exec_r2/manifest.json 76067cb951d6d1f98426854f5a6b8472deed4c821b0333ebfc7fbe02f42af8bc; control.json CONTINUE (T0015.1 6/6, T0019.1 12/12 COMPUTED, pyGIMLi c = (0,0,0)). Double radius: rk_round2's default radius ulp/2 assumes one correctly rounded operation per coefficient; the adapters do not check this; it is stated in every COMPUTED verdict; pyGIMLi computes exactly (radius 0). 'Not executable on this VM' for C files means: the file sits in a C++ project or meson build needing a C++ compiler (gcc exists, g++ and gfortran do not).
- 2026-12-04 CORRECTION to PIN route (b): pyGIMLi T0002.1 and T0002.2 compute exactly (radius 0); T0002.3's b is computed in floating point (1./6.) and gets the ulp/2 radius; this was visible in exec_r2/out before the PIN and does not change any verdict rule.

## 13. Round 3: the executed step map (preregistered 2026-12-04, before any round-3 code or harvest exists)

- 13.0 WHY. Round 2's pre-stated interpretation was triggered before route (b) ran: the text and execution routes together cannot type 20 of the 74 (ceiling <= 15; s12 amendment). Round 3 therefore changes the unit of verification, from a coefficient table read from text to the step map the code executes. Caveat carried forward: 35 of the 74 are compiled-language artifacts that are not executable on this machine; that limit belongs to the toolchain here, not to the method.
- 13.1 UNIT. A step map Phi_h(t, y; f) -> y_next, called through the repository's own public API with the right-hand side f supplied by us, at the pinned source commit. An optional claim (advertised order p, from docstring, name, cited paper or test) is translated separately from text and never changes a verdict; it can only create CANDIDATEs (13.6).
- 13.2 POPULATION (declared before harvest). Step maps reachable from a public API in Python or Julia in the repositories of source_list (round 1/2) plus any repository the existing grep rule adds, enumerated by a pinned script, listed with file:line before any probe runs. Excluded by rule, with counts: compiled languages (not executable here), maps needing network or GPU, maps whose API cannot take a user f. The 74 round-1 artifacts are a SECONDARY cross-check (13.7), not the population.
- 13.3 LAYER 1, STRUCTURAL (the only certifying layer). The probe passes exact linear forms in y and the k_j through f. Any nonlinear operation on a form raises, and the raise records the op, its file:line in repository code, and a named class: implicit solve, adaptive step control, nonlinear op on the state (limiter, max/abs, norm), data-dependent branch, other. h = 2^-m and dyadic t keep doubles exact.
  - The map is RK-FORM on this path iff every f call's state argument and the returned y_next are affine in y and earlier k_j, and the trace structure and the number of f calls are identical at 3 (t, h) pairs (path stability; a differing count = REJECTED 'data-dependent branch'). Then A, b are read from the forms and c from the time arguments: read from two pairs, checked at the third (two pairs only determine a line). The same three h check that h*a_ij/h is constant; otherwise REJECTED 'h-dependent coefficients' (exponential/Rosenbrock-like).
  - AFFINE-BUT-INCONSISTENT: if the coefficient of y in a stage argument or in y_next is not exactly 1 under the map's declared API contract (returns the new state, or returns the increment; declared per map in the population list before probing), the map is NOT rejected: it is a CANDIDATE consistency defect (13.6).
  - For an RK-FORM map, rk_round2 gives the autonomous and non-autonomous order profiles from the read (A, b, c) with table_kind COMPUTED (exact where the code is exact). The verdict holds for the executed path at the probed inputs only; the report says so.
- 13.4 LAYER 2, MEASURED (empirical; never prints VERIFIED). Closed-form suite: y' = -y; y' = y + t; y' = -2 t y^2; the 2D rotation. N = 2^k, k = 3..12. Order = median of the last 3 log2 error ratios above a 1e3*eps floor; CONSISTENT with p iff within 0.2 and spread <= 0.3, else INCONCLUSIVE; p >= 5 only in BigFloat, else 'inconclusive in doubles'.
- 13.5 SOUNDNESS FIRST (built and run before any harvest; Y = 0).
  - (i) Positive control: pyGIMLi's step must read c = (0,0,0), non-autonomous order 1, and layer 2 must be CONSISTENT with 1 under the 13.4 fit rule on y' = y + t.
  - (ii) False-accept set: hand-written steps that are not fixed-step RK on the probed path: a limiter between stages, an adaptive step controller, implicit midpoint by fixed-point iteration WITH a convergence test (norm/tolerance), a data-dependent branch, h-dependent weights, and an increment-returning step declared as 'state' (must come out AFFINE-BUT-INCONSISTENT). Every one must be rejected with the right class (or flagged, for the last).
  - (ii') Equivalent-tableau set (positive; tests that the recogniser reads behaviour, not names): linear combinations of RK steps ARE RK methods, so Richardson extrapolation of Euler and fixed-point iteration with a FIXED iteration count must be ACCEPTED, with the read tableau equal to the one computed by hand in exact arithmetic. A rejection here is a failure.
  - (iii) Mutants: AST/token edits on copies of real step code: M1 coefficient; M2 t + c h -> t; M3 swap two consecutive stage statements (a swap creating use-before-definition = INVALID, counted apart); M4 delete one additive alpha or beta term from one stage statement. Each key is computed exactly from the edit (edited (alpha, beta) -> Butcher by our incremental-form code), never by running it. Mutants that don't parse or run are INVALID, never 'detected'. READ-BACK (layer 1 recovers the mutated table) and ORDER-DETECTION (the verdict changes where the key says it must) are reported apart; equivalent mutants get their own row.
  - STOP RULE: any read-back mismatch on an accepted non-equivalent mutant, any false accept in (ii), or any wrong tableau in (ii'), means layer 1 certifies nothing in round 3. We fix the cause and re-pin before any harvest.
- 13.6 VERDICTS AND CANDIDATES. Per map: RK-FORM with order profile (autonomous and non-autonomous), AFFINE-BUT-INCONSISTENT (candidate), REJECTED (class + raise site), or UNKNOWN. A CANDIDATE defect arises where layer 1 and layer 2 disagree, or where either falls below a translated claim. It is confirmed only by the other layer plus a human reading the cited code; until then the wording is 'candidate', never 'bug'.
- 13.7 REPORTED. Headline: share of in-scope step maps ACCEPTED as RK-FORM and certified. Also rejections by class, with raise sites; UNKNOWN; layer-2 consistency; candidates; the 13.5 results; the cross-check against the 74 (where text route (a) typed a table and layer 1 traced the same method, do they agree exactly?).
  - Rejection evidence: a rejection counts as a structural verdict only if it carries a raise site in repository code and a named class. A pinned random sample of rejections, n = min(30, #rejections), seeded and stratified by class (proportional, at least 1 per class), is hand-checked against the cited line (0 errors in 30 gives a 95% upper bound of about 10%). If ANY sampled rejection has a wrong raise site or class, rejections stop counting toward X except the hand-checked ones. No raise site = UNKNOWN, which never counts.
- 13.8 PRE-STATED INTERPRETATION (written before any probe runs on a harvested map). X = 50%: if (accepted + rejections with a confirmed raise site) is under 50% of in-scope maps, the recogniser is the bottleneck and round 4 works on it, not on coverage. If 13.5 stops, round 3 reports soundness failure as its result.
- 13.9 BUILD ORDER. Pin this section -> probe + recogniser + false-accept set + mutant generator, run 13.5 -> pin those artifacts by sha256 -> layer-2 suite -> population script, pinned -> harvest + run -> report.
- 2026-12-04 PIN s13 (before any round-3 probe, recogniser, mutant or harvest code exists): at main 1bb04dc, sha256 of s13 text (heading to the line before this one) = f12f37e5e08281e5945ec1f52a22c3944c44d3c4ca8509d7e843c7f8e275ca1b. Byte rule: from the first byte of the line starting '## 13. ' to the end of the line before this one, that line's newline included, UTF-8 bytes as stored.
- 2026-12-04 RECORD 13.5 run 1 (Python only; before the floating-point amendment below; not a harvest PIN): sha256 of the files that produced benchmark/stepmap soundness run 1, at main 08ce4e8: benchmark/stepmap/adapters/moose.py 972cb66c63e3e3071bc28254897fca315706d4727e1f33f81b432e0d11ae42e6; benchmark/stepmap/adapters/pygimli.py 2267b3de38c3836b2661e12a8e0f72d817b7091a3adc6eefba157e56033c03af; benchmark/stepmap/equivalent/composition_heun.py 55879fed3491c282d6001e56c90baca643e048a98d65bcb0473b2dc2e7d8d6f9; benchmark/stepmap/equivalent/implicit_midpoint_fixed.py 475645252bcc1d3d0472afb4035726f7618abd0910eb3861f6a7a36e611e76d3; benchmark/stepmap/equivalent/richardson_euler.py 2591aeb4a02046824ae0d502d2caa3b58c43fbc131e67b6e68937c36741d163d; benchmark/stepmap/equivalent/richardson_euler_reuse.py 0e913d94f3774c6b3e1b7b136cecf62fdd50510de95e5ebe9dfd0a6aad4cf146; benchmark/stepmap/false_accept/adaptive.py 95d3649441b4d19001efaffd1dc47f95a18af8819d2653c7c213662cb5603eb4; benchmark/stepmap/false_accept/branch.py ef5be48ab7125ad784a4038de45f3f880f2983ebad21bdd83586483a54f20ce2; benchmark/stepmap/false_accept/branch_norm.py a881e1c661fef6e2416b5039de949643fb3b7637d23073fe02657592e2fdb29f; benchmark/stepmap/false_accept/h_dependent.py a573bb36316f2858c4d8666f93e4f44f99bb865cb3bfe83207d9d33e7c2502ba; benchmark/stepmap/false_accept/implicit_midpoint_tol.py 4f2f087265150a11eecaf46633d7fdcdec37438d67e4a70d46133f762834d0aa; benchmark/stepmap/false_accept/increment_as_state.py 5ff96e611ce0daf7c562c4c0c628f9f3f070a46bf0b00576a86af37d0c040468; benchmark/stepmap/false_accept/limiter.py d6008ff190f7837fc087ad4be93469f13317cb6c8a614153d0eb99e48826e325; benchmark/stepmap/false_accept/state_leak.py 015db9283bb8adf7b29cc12e441e8e46b5bf6e902e273ae2bdbd0f76bf145c27; benchmark/stepmap/fixtures.py a53f2a4824ee5565dcf4c7705d5cc36f606a72afa1a980ec1f7087beadda092a; benchmark/stepmap/judge.py 01c6da16e763b1a160d7554cd0b7a4c4bd327f36e60237b2b6f667e3dba2d88d; benchmark/stepmap/mutants/keys.py ad928bac1858206fb6d91b15c1a1ba2dbdb4c88e46054c2e9590667ef0c42528; benchmark/stepmap/mutants/mutants.json 6ef0c3c12f95c4e63b7db118ffb6d6fc09745592df773103a70d76f2670eca91; benchmark/stepmap/mutants/mutate.py 7da9ee80ca944ba4bfbf9325503ff8e4bf9ee1ce672b134f182ff350dab7cfc4; benchmark/stepmap/mutants/results.json 6cd86daa2ef6b1291b542cc2d7ca26640804a82571cda9461098d7d6ce5fedf7; benchmark/stepmap/mutants/run_mutants.py 43ffcb5560b9a5e93aa8424a641c99d4c03f2f4d8e1ae86bc9f8e9bb57ae922a; benchmark/stepmap/out/moose.json 1b2b544f14fd8235750a24078bde99150c19a888934c3af90214533813ec5da4; benchmark/stepmap/out/pygimli.json 83fef67bac24ed820c4806fbc38a622141928d66750d54e63515de4ba19b7720; benchmark/stepmap/run_maps.py 3e412a8bf7e043c89658af26eee330e33d830fc1d726d37e49f5cf06d1d9dbbb; benchmark/stepmap/run_soundness.py c4098b4188a3c632cee557b0ce86645b6d77d648aa2c9c8420aa51098e745d77; benchmark/stepmap/soundness_report.json fd9a9c99ccc48c41ffcf81544a83886218589eefa128ed7447f3e7c5ebd3d99a; benchmark/stepmap/soundness_report.md 43edf816522475131a1391e45896f176aa8fd942c79f4f93079975f601d200ca.
- 2026-12-04 AMENDMENT 13.3 consistency rule for floating-point coefficients (written after the 13.5 soundness run on Python fixtures and mutants, before any harvest, any population script or any probe of a harvested map; prompted by the moose ssprk33 mutant base, whose alpha row (1.0/3.0, 0, 2.0/3.0) evaluates in doubles to a y-coefficient of 1 - 2^-54). (1) For each coefficient the probe reads, record whether it is EXACT or FLOATING. A coefficient produced by at least one floating-point operation in the probe's trace of executed operations is FLOATING. A double that enters with no operation in the trace (a literal or a constant) is EXACT only if it is dyadic with denominator <= 2^20 (e.g. 0.5, 0.25, 0.375); otherwise it is FLOATING with one parse rounding. Exact rationals and integer arithmetic are EXACT. (2) For a FLOATING y-coefficient carry the rigorous bound gamma_n * S, where gamma_n = n*u/(1 - n*u), u = 2^-53, n = the number of roundings on that coefficient's dependency chain counted from the trace (parse roundings included), and S = the sum of the absolute values of the terms; gamma_n dominates rk_round2's first-order bound, which is not changed. (3) If every coefficient entering a y-coefficient is EXACT, the 13.3 rule is unchanged: anything other than exactly 1 is AFFINE-BUT-INCONSISTENT. If at least one is FLOATING, the y-coefficient is CONSISTENT-WITHIN-BOUND iff |y-coeff - 1| <= the carried bound; the map is then RK-FORM with table_kind COMPUTED-WITHIN-BOUND and never prints VERIFIED; outside the bound it is AFFINE-BUT-INCONSISTENT as before. VERIFIED is always computed on the executed double values, so this rule cannot create a VERIFIED; it only decides between CANDIDATE and COMPUTED-WITHIN-BOUND, and its worst case (an exact-by-intent non-dyadic literal) is the conservative direction. (4) Stated limit: a real consistency defect smaller than the carried bound (about n*1e-16 relative) cannot be detected by this rule; the report says so. (5) Check, not a new headline: the 13.5 mutants are re-scored under this rule; every mutant previously detected via AFFINE-BUT-INCONSISTENT must still be detected, and the report gives the minimum gap/bound ratio over the detected mutants. Any previously detected mutant that is no longer detected, or whose gap is within 100 times its bound, is a read-back failure under the 13.5 STOP rule. (6) Mutants called equivalent are reported as 'equivalent by profile' (the order profile cannot see y-coefficients when the base is already AFFINE-BUT-INCONSISTENT); the report never says the method is unchanged. (7) 13.9 addition: the harvest and every probe of a harvested map run under the clean-room sandbox (bwrap); the 13.5 soundness runs did not, and the report says so.
- 2026-12-05 RECORD 13.5 run 1 (code) (companion to the RECORD 13.5 run 1 line above, which hashes benchmark/stepmap only; not a harvest PIN): sha256 of every file under physverify/stepmap/ at main 08ce4e8, each computed from git show 08ce4e8:<path>: physverify/stepmap/__init__.py 0fa6d95530f601ca3bbeac554e5641b08fb56d020ee37d53112dd15d76306638; physverify/stepmap/forms.py 77b75be7a418112c758d42ac71a239d648c54a8ae81f1ac88cf9a6c9b24e3422; physverify/stepmap/probe.py 0d8caf019f13e13e2609fb1c0c45a542b2734c100aedb73b7ad2523ad18caba5; physverify/stepmap/recognise.py 067e47a5bba7dbd83f5f5a4acfe3f51af251d1027f0ff9e07316a91c27cafad5.
- 2026-12-05 PIN 13.9 round-3 artifacts (after 13.5 run 2c, both languages, under bwrap and under the 2026-12-04 floating-point amendment; before any population script, harvest or probe of a harvested map): at main 32b192d, benchmark/stepmap/PIN_CANDIDATE.md has sha256 9a4778e5b0e3aee2cbaa4821ad83d51d36585b4a2bc75da1778801ca6196b509, and each of its 53 listed files has the sha256 given there. 13.5 run 2c result: STOP not fired. Python: false-accept 8/8, equivalent 4/4, read-back 90/90, non-equivalent mutants 82/82. Julia: 8/8, 4/4, 56/56, 52/52. Amendment rule 5 re-score: all 74 run-1 detections kept; minimum gap/bound ratio 6.9e13. Restarts disclosed: attempts 2a (command line) and 2b (Julia driver world-age bug, all UNKNOWN) were stopped with nothing scored and re-run as 2c with no probe, fixture or key change. Observed before harvest and NOT acted on: moose ssprk33 is layer-2 INCONCLUSIVE on y'=-y and on the rotation (spread 0.44 > 0.3; last ratio near the 1e3*eps floor); 13.4 is not amended, and the harvest reports INCONCLUSIVE counts. Stated limit: a constant computed with more than one double operation before the probe sees it is counted as one rounding, so its carried bound can be too small. This can produce a false CANDIDATE, never a false VERIFIED. Before any harvested CANDIDATE is reported as a defect, a person checks the provenance of its constants in the source and records the check. No BigFloat path: p >= 5 is reported as inconclusive in doubles (13.4).
- 2026-12-05 AMENDMENT (decided after seeing the s13.2 population counts in population.json and before any probe, layer 1 or layer 2 run on a listed map): (a) 13.8 is reported per stratum: DIRECT (adapter_kind != delegate, 242 maps, all run; headline) and DELEGATE (adapter_kind == delegate, 1123 maps; a seeded proportional sample of 150: Hamilton largest-remainder allocation of 150*N_r/1123 over repos, ties by repo name ascending, no forced minimum; within a repo the first n_r ids by sha256('20261205:deleg3|'+id) ascending; rates are estimates with 95% Wilson intervals, never pooled with DIRECT). No new classification is introduced. DELEGATE is not only plumbing: it contains real steppers that entered via F-delegate (e.g. Trixi PERK2/3/4 and 3Sstar step!). (b) Contract rule: no in-scope map declares state or increment, so every map is probed under both; ACCEPTED only if exactly one contract gives RK-FORM; both = AMBIGUOUS-CONTRACT (reported, not accepted); neither = rejection/UNKNOWN per 13.6. The rule is untested by 13.5, so the harvest first reruns the 13.5 fixtures and mutants (Python and Julia) under it; any verdict change, or increment_as_state not refused, is STOP. The rule lives in a new harvest driver; no 13.9-pinned file is edited, otherwise re-pin and rerun 13.5.
- 2026-12-05 PIN 13.2 round-3 population (after PIN 13.9 and the AMENDMENT above; before any harvest, any probe of a harvested map or any harvested result): at main 8dd36f4, benchmark/stepmap/PIN_POPULATION.md has sha256 64196e02effa8a8a89416f900b2fc4c47e828605e92d4275ac5a5f3518310437, and each of its 5 listed files has the sha256 given there; benchmark/stepmap/sample_delegate.py has sha256 ca5767fe7f605283def8ba3d10e170246bc7346d821840e2b3496e3c1e1e308e and benchmark/stepmap/delegate_sample.json has sha256 ac1372983f5e5a6eb6a1920f348bb8f4b4e0346b729aada08bcefe7267dd6a75 (hashes at the commit that adds them, made after main 8dd36f4; it is the parent of the commit adding this line). Population: 3528 candidates, 1365 in scope (Python 566, Julia 799), exclusions compiled language: 2079; needs network or GPU: 38; API cannot take a user f: 17; arithmetic in a compiled extension: 29; source does not parse: 0. The population script had two development runs, disclosed in PIN_POPULATION.md. The F-delegate route was added after dev run 1 because it had missed Trixi's PERK and 3Sstar steppers; the name, RHS and contract patterns did not change after any run. The generated population.md wrongly calls the 190 unread files 'too large'; they are symlinks (erratum disclosed in PIN_POPULATION.md; the generated file is left as is). Harvest set = all 242 DIRECT maps + the 150 sampled DELEGATE ids. The population is fixed from here on: a map outside this set is not harvested in round 3, and no map is added or removed after any result is seen.
- 2026-12-05 AMENDMENT C (replaces contract rule (b) of the AMENDMENT above; written after the harvest Step 0 gate fired and before any harvested map was probed): Rule (b) failed its own gate. Under it the 13.5 traces reproduced run 2c, but 4 verdicts changed from AFFINE-BUT-INCONSISTENT to ACCEPTED (increment_as_state in Python and Julia, mutant M077 ssprk11, Julia mutant J037 LSRKEulerMethod). Without a declared contract, a map that returns h*sum(b_i k_i) where y_{n+1} is due is indistinguishable by behaviour from a correct increment map, so 'exactly one contract fits' accepts the bug class those items encode. Rule (b) and AMBIGUOUS-CONTRACT are withdrawn. Rule C: the default contract is STATE (the map's output, whether returned or written into its state argument, is y_{n+1}); every verdict is the verdict under STATE, so rule C changes no verdict. A map whose STATE verdict is not RK-FORM but which is RK-FORM when read as an increment carries the flag INCREMENT-ONLY. In the harvest such a map is reported as 'AFFINE-BUT-INCONSISTENT, INCREMENT-ONLY: contract evidence needed', is never reported as a CANDIDATE defect, is counted in neither part of the 13.8 numerator, and its count is reported per stratum. Price: correct increment-returning maps get no credit in round 3; we prefer undercounting to certifying the bug class. All 195 run-2c gate items were run with a declared STATE contract (0 declared increment). Expected gate result under C, written before the run: 0 verdict changes against run 2c, and exactly 4 INCREMENT-ONLY flags, on increment_as_state (Python), increment_as_state (Julia), M077 ssprk11 and J037 LSRKEulerMethod. Gate: the harvest reruns the 13.5 fixtures and mutants (Python and Julia) under C, and the result must match this expectation exactly. If this gate fails, there is no further amendment in round 3: the round stops and reports the contract problem as its result. A duplicate harvest worker ran Step 0 only and was discarded unread; 0 harvested maps were scored by it. A contract taken mechanically from call sites is a possible later round, pinned separately; nothing from it is used in round 3.
- 2026-12-05 AMENDMENT D (round 3 adapters; written after the C gate passed and before any harvested map was called): (i) Record: a harvest worker under C committed an adapter rule (R0-R3) that gave 3 of 392 harvest maps an adapter, because its R2 refused every map whose f enters through an object, instance, local name, global method or delegate; this refused real step maps such as Trixi's step! (methods_2N.jl, methods_SSP.jl) and ClimaTimeSteppers' rosenbrock step_u!. The worker was stopped before the scored run; no harvested map was called. That rule is superseded here. (ii) Rule R2', applied to every map of the harvest set (242 DIRECT and the 150 of delegate_sample.json): R0 (pinned 13.5 adapters reused) and R1 (unreadable signature: no adapter) unchanged. For a map whose f enters through an object, instance, local name, global method or delegate, an adapter exists iff what the map needs can be built with the repository's own public constructor from only (right-hand side f, algorithm or tableau, initial state y0, step size h, start time t0); the map is called once and y_{n+1} is read from the state it returns or mutates. Argument and signature maps follow R3 by parameter name, and an R3 map without an R0 adapter gets the generic template. There is ONE template per (repository, object type), applied unchanged to every map of that type and instantiated per algorithm type the source pairs with it; no per-map edits. A template that fails to construct for a map gives UNKNOWN 'adapter construction failed: <error>' and is not patched. Every choice the source does not force is in the manifest. Any other map has 'no adapter' with one reason read from its code (cited path:line): 'not a step map' (quadrature, boundary condition, mesh adaptation, solver set-up, GUI, callback), 'needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)', 'f is not a right-hand side of y', or 'signature unreadable'. Each 'no adapter' reason is assigned before the run and frozen in the manifest; the manifest's sha256 is recorded in the run commit before the first harvested map is called. (iii) No peeking: before the run an adapter is checked only for 'constructs, and one step on a trivial problem returns a finite array of the right shape'; no reference value, order or verifier call. An adapter is our code, so its faults are ours: every CANDIDATE defect or REJECTED verdict on a map whose adapter came from an R2' template is labelled 'adapter-mediated' in the report and enters the 13.7 hand check, which must rule out an adapter fault before it is reported as a defect in the repository. (iv) Order: this line, then the rule text and templates with their manifest, then the environment summary, then the scored run. The final run commit reruns the 13.5 gate under C and must reproduce it exactly (195 = run 2c, 0 verdict changes, the same 4 INCREMENT-ONLY flags), else STOP. (v) Timeouts 600 s for the probe and 300 s for layer 2 (a deviation from the earlier 300 s per contract, fixed here before the run). Environments are installed outside the sandbox before the run; a repository that cannot be installed with what this machine has gives UNKNOWN 'environment' for all its maps; a fix to our own installer is logged and applied before the run. (vi) Reporting, fixed now: UNKNOWN counts by reason per stratum (no adapter: not a step map / needs mesh-solver / f not a right-hand side / signature unreadable; adapter construction failed; environment; timeout; crash). The 13.8 test stays over the pinned population; the report says plainly that 13.8 on DIRECT is low for population reasons (STEP_NAME matches quadrature 'integrate*' and similar) and that a corrected STEP_NAME is round-4 material, pinned separately. EXPLORATORY, never the 13.8 headline: the accepted rate among maps that got an adapter, per stratum.

## 14. Round 4 (preregistered 2026-12-05, after the round-3 hand check; items pinned one at a time)

- 2026-12-05 R4-(i) report rules (written after the round-3 13.7 hand check, benchmark/stepmap/HANDCHECK_RESULT.md, and before any round-4 code or run). Round-3 finding: all 4 round-3 CANDIDATE lines were produced by our report code, none by a repository (C1 a checker refusal read as order 0; C2 a branch-selector value read as an order claim; C3/C4 a NOT-CERTIFIED profile column read as order 0). (a) POSITIVE EVIDENCE: a verdict line is CANDIDATE only if the checker returned a certified value (an exact or within-bound order, or a certified table property) that contradicts the claim, or both layers returned values that contradict each other. (b) ABSENCE IS NOT A VALUE: every other state (checker refusal: unsupported size, order outside the decided range, timeout; a NOT-CERTIFIED column; a missing profile; a claim outside the decided range) is INCONCLUSIVE with its reason; it is never encoded as a number and never becomes a CANDIDATE. (c) CLAIM TRANSLATION: a claim is translated only from a stated order (a docstring, a comment on the code that runs, or a name under a naming convention the source documents), cited path:line; a parameter value that selects a branch is never itself an order claim. A configuration with no stated order has NO STATED CLAIM and cannot be a CANDIDATE. (d) COUNTS: the report's step-map upper bounds are counted from the frozen 'no adapter' reasons (reasons.json), not from run causes. (e) REMOVING A CLAIM NEVER REMOVES A FINDING THAT DOES NOT NEED ONE: evidence that compares the method with itself (autonomous against non-autonomous order mismatch, a layer-1 against layer-2 contradiction, a stage-time inconsistency) stays reportable for a configuration with NO STATED CLAIM. The report gives, per repository, the number of configurations that moved to NO STATED CLAIM under (c), so the price of the translation rule is visible. (f) EVERY CANDIDATE IS TRACED (extends PIN 13.9 from constants to the report-code path): every CANDIDATE, whatever its adapter (R0 pinned adapters included, not only R2' adapter-mediated ones), is traced to its code path in our report code and to the cited repository source, with the provenance of its constants checked as PIN 13.9 requires, before it is reported as a defect in a repository; the list of CANDIDATEs to trace is generated and committed before any trace starts. The check is done by a reviewing session whose output a founder reviews and records. Record: in round 3, PIN 13.9 required a constants-provenance check of every CANDIDATE before it is reported as a defect; it did not require tracing the report-code path, and that trace (which found all 4 to be report-code artifacts) was done on judgment after the report existed. The preregistered 13.7 hand check covered a random sample of rejections, and AMENDMENT D sent only R2'-adapter-mediated CANDIDATEs into it. PIN 13.9 says 'a person checks'; in round 3 the check was done by a model session (the hand-check worker) and reviewed by a founder, so 13.9's wording was not met as written; this line states the check as it is actually done. Tests committed with the code, before any rerun: replayed from the committed round-3 run state, C1 is INCONCLUSIVE (checker refusal), C2 is not a CANDIDATE (its claim is re-translated under (c)), C3 and C4 are not claim CANDIDATEs (layer 1 and layer 2 agree at order 1, non-autonomous); pyGIMLi order=3's known round-2 stage-time finding (exact non-autonomous order 1 against autonomous order 3) still comes out as a finding under (e), whatever claim order=3 gets under (c), including NO STATED CLAIM; a synthetic map with a certified order below its stated claim is still CANDIDATE, and one with two contradicting layer values is still CANDIDATE (so the rules cannot pass by never flagging); the step-map bounds on the round-3 run state are 30 DIRECT / 16 DELEGATE; the 13.5 gate under C reproduces unchanged (195 = run 2c, 0 verdict changes, the same 4 INCREMENT-ONLY flags). The round-3 report and its counts stay as generated; these rules produce round-4 reports only.
- 2026-12-05 R4-(i) DATA: standard method names (decided by the team after reviewing the R4-(i) implementation's claims table, before any round-4 run; changes no round-3 verdict). Under R4-(i)(c), a standard method name whose order is fixed by its definition counts as a stated order, cited path:line, iff the name occurs as a whole token (case-insensitive; '-', '_' and spaces equivalent) in a docstring, a comment or an identifier OF THE CODE THAT RUNS for that configuration (the executed function, its class, or the branch taken); a name met only in tests, gold-value scripts, examples or documentation elsewhere is not a stated order. The list is closed; no name is added after any round-4 result exists: order 1: 'forward Euler', 'explicit Euler', 'SSPRK11'; order 2: 'explicit midpoint', 'midpoint method', 'Heun's method', 'SSPRK22'; order 3: 'SSPRK33'; order 4: 'rk4', 'classical Runge-Kutta', 'classical RK4', 'SSPRK104'. Left out as ambiguous: bare 'Heun' (also names a third-order method), 'Ralston' (second- and higher-order variants), 'Euler' alone (explicit or implicit). Stage counts written next to a name ('4 step', '5 stages') are not orders. Effect on the R4-(i) claims table, recomputed by rule: pyGIMLi order=1 'explicit Euler' (solver.py:2769) -> stated order 1; the moose configurations get a stated order only if one of the names above occurs on the code that runs (round-3 cite was compute_gold_values.py, a gold-value script: not sufficient by itself).
- 2026-12-05 R4 REVIEW WORDING (decided by the team before any round-4 run; changes no verdict). Section 13 twice names a human reviewer: 13.6 (a candidate 'is confirmed only by the other layer plus a human reading the cited code') and PIN 13.9 ('a person checks the provenance of its constants in the source and records the check'). In this team's setup no human reads code: what actually happens is that a reviewing model session reads the cited code and writes its result, and a founder session (itself a model session; no human reads the code or the result) reviews and records that result. That is how the round-3 13.7 hand check and every round-3 confirmation were done, so the wording of 13.6 and 13.9 was not met as written; we disclose this rather than restate it. From here on, wherever section 13 or 14 says 'a person' or 'a human' for a check or a confirmation, it means a reviewing model session whose output a founder session (itself a model session) reviews and records, and every such confirmation in a report is labelled 'model-session review, founder-recorded'.
- 2026-12-05 R4-(ii) exact number type (written after the round-3 13.7 hand check and before any change to the Julia probe): round 3 left all 3 Trixi maps with R2' templates UNKNOWN because the probe's exact number type ExactNum lacks standard number-interface methods (an Int constructor reached through Base.sign; isfinite and decompose reached through isapprox in the step-size limiter). (0) DIAGNOSIS FIRST, committed before any change to the type: for each of the 3 failures, the failing call reproduced with a stack trace, and the call chain from the repository source (cited path:line) to the missing method; the R2' templates are run unchanged. (1) EXTENSION: ExactNum gains only standard Julia number-interface methods (construction and promotion from integers and rationals, isfinite, decompose, hash, zero, one, sign, and whatever the diagnosis shows the library reaches), each listed with the failing call that motivated it; every added method returns an exact value or raises; none goes through a floating-point value. (2) COMPARISONS ARE EXACT: every comparison the library reaches (isapprox, isfinite, sign, <, <=, ==, isless, iszero) is exact on ExactNum; isapprox is exact equality whatever rtol and atol say, or it raises; a tolerance is never honoured silently, so no floating-point slack can enter a result reported as exact. (3) SOUNDNESS BEFORE USE: a re-pin line for the changed probe files, then the 13.5 Julia fixtures, mutants and false-accept set rerun under AMENDMENT C with the extended type must reproduce run 2c exactly (verdicts and the Julia INCREMENT-ONLY flags); negative tests: a Float64 leaking into a trace is still caught, and isapprox(a, b; rtol = 0.1) with a != b is false or raises, never true. (4) The R2' templates are unchanged. The extended type is used only by round-4 runs; the round-3 report stays as generated.
- 2026-12-05 R4-(ii-b) probe form algebra (written after the R4-(ii) diagnosis and extension, before any round-4 scored run and before the re-pin of the Julia probe): with every ExactNum gap of R4-(ii) closed, the 3 Trixi maps with R2' templates stop at Base.muladd on the probe's linear-form type (LinearForm) under Trixi's @muladd (methods_2N.jl:154, methods_SSP.jl:212, methods_PERK2.jl:270, stack traces in benchmark/stepmap/r4_exactnum_diagnosis.md). R4-(ii) authorised ExactNum methods only, so this is a separate line. (1) LinearForm gains Base.muladd for the operand combinations the diagnosis shows (scalar x form + form, form x scalar + form) and no other method, each defined as the existing exact form operations a * b + c, so the coefficient read-back and the floating-point metadata (13.3 amendment) are exactly those of the unfused expression; no fused or rounded path. (2) Same soundness rule as R4-(ii) (3): the 13.5 Julia fixtures, mutants and false-accept set rerun under AMENDMENT C must reproduce run 2c exactly; a test shows muladd(a, x, y) and a * x + y give identical forms and metadata. (3) The 4 Trixi configurations may be observed only as 'constructs and steps / fails with X'; no verdict, order or table is recorded before the round-4 scored run. (4) One re-pin line for the Julia probe follows, after both R4-(ii) and R4-(ii-b) are on main. (5) STOPPING RULE: this is the last probe-extension line of round 4. Each such line is fitted to a failure already seen, and the probe is not tuned until a repository passes: if a Trixi map hits another missing method after this line, it is recorded UNKNOWN with cause 'probe coverage' and its stack trace, and no further extension line is written in round 4. (6) SCALARS: an ExactNum, Int or Rational scalar operand of muladd stays exact; a Float64 scalar operand records floating-point use exactly as a * x + y would; the test in (2) covers both.
- 2026-12-05 PIN R4 Julia probe (after R4-(ii) and R4-(ii-b) are on main, before any round-4 scored run, any round-4 probe of a harvested map or any round-4 result): at main 29fa71f, benchmark/stepmap/PIN_CANDIDATE_R4.md has sha256 c3955b29e9b2bd11f7d56b910b2229bd67fdbe56a6d6aaab5caede0d8649c492, and each file it lists has the sha256 given there; the only file whose hash differs from PIN 13.9 is benchmark/stepmap/julia/StepProbe.jl, now sha256 bcc79aaac63dcc3e66e55970076c193f236b19428ffa4cc52c8b7c23b7c5453a. Every round-4 probe runs with exactly these files; a change to any of them before the round-4 scored run needs a new dated line and a rerun of the 13.5 gate under AMENDMENT C. Both 13.5 gate reruns with the extended probe (R4-(ii): benchmark/stepmap/out/harvest_gate_r4_ii/; R4-(ii-b): benchmark/stepmap/out/harvest_gate_r4_iib/) reproduce run 2c exactly (195 items, 0 verdict changes, the same 4 INCREMENT-ONLY flags). DISCLOSURE: the R4-(ii) and R4-(ii-b) extensions were written after we saw where Trixi.jl's 3 R2'-template maps crash under the round-3 probe (stack traces only; no verdict, order, table or f-call result of any Trixi map was seen). Every round-4 verdict on a Trixi.jl map carries in the report the label 'probe extended after observing this repo's failure sites; no outcome observed'.
- 2026-12-05 R4-(iii) population gate (written after the round-3 harvest, using as input only the round-3 'no adapter' reasons in reasons.json: 346 not a step map, 33 needs mesh/solver set-up, 6 f not a RHS, 7 got an adapter; no round-3 verdict, order, table or candidate is an input; before any round-4 population run, probe or result). Round 3 selected candidates by name (STEP_NAME), and 346 of the 392 harvested maps were not step maps, so the 13.8 rate on DIRECT measured our name pattern more than the verifier. (1) GATE: in round 4 a function is in the population iff, read statically from its own signature and body, all three hold: (a) STATE: an array-like state is taken or mutated; (b) RHS: a callable right-hand side enters and is called with the state (or a stage of it) as an argument; (c) STEP SIZE: a scalar step size enters and multiplies a result of a right-hand-side call. Each of (a), (b), (c) may be met by a parameter or by an attribute of an object parameter, symmetrically; this allowance is motivated by Trixi.jl's steppers, which read the step size as integrator.dt, and is not a neutral choice. The name pattern STEP_NAME is no longer a gate; it is kept as a reported column. Scope, languages and exclusions are those of 13.2. (2) IMPLEMENTATION: a new benchmark/stepmap/population_r4.py; population.py (PIN 13.2) and every file in PIN_CANDIDATE_R4.md stay byte-identical; if a pinned file must change, the work stops and a dated line plus a 13.5 rerun come first. (3) DEVELOPMENT CHECK, run once on the round-3 harvest set (392) after this line and the code are committed: HARD REQUIREMENT, the gate keeps all 7 maps that got an adapter in round 3; losing any of them is STOP, not a number. PREDICTIONS, stated now and reported as met or missed with no retuning afterwards: at least 250 of the 346 'not a step map' are excluded; most of the 33 'needs mesh/solver set-up' are kept (the gate is not meant to exclude them); over the 1365 in-scope candidates of 13.2 the population falls to roughly 150 to 450. The gate's agreement with the round-3 labels is descriptive only: those labels are what the gate was designed against, so they are not a test of it. (4) The round-4 population over all 13.2 candidates is computed with the frozen gate and pinned (dated PIN line with hashes) before any round-4 probe; counts are reported separately for maps seen in round 3 and new maps. (5) Strata as in round 3: DIRECT all; DELEGATE a sample of 150 with the round-3 draw rule (Hamilton largest-remainder allocation over repos, ties by repo name, no forced minimum; within a repo the first n_r ids by sha256('20261205:deleg4|'+id) ascending). 13.8 is reported per stratum with 95% Wilson intervals, never pooled.
- 2026-12-05 R4-(iii) AMENDMENT one-level delegation (written after the R4-(iii) gate and its tests were committed, before the development check or any population run; no harvest map or population candidate has been gated). RECORD: the R4-(iii) gate as first pinned FAILED its hard 7/7 requirement, found by inspection before any run: while designing the gate, the implementing session read the source of the 7 round-3 adapter maps and found that Trixi.jl's PERK2 step! (paired_explicit_runge_kutta/methods_PERK2.jl:244) never calls the right-hand side in its own body; it hands the stages to helpers (PERK_k1!, PERK_k2!, PERK_ki!, lines 257-262), so the gate would exclude it. This is a STOP by inspection; the first gate and its code stay on main as committed. RULE: conditions (a), (b) and (c) of R4-(iii) are read over the function's own body together with the bodies of the functions it calls directly, one level only, when the call passes the state, the right-hand side or an object parameter carrying them, and the callee is defined in the same repository; deeper calls are not followed. This is the existing shape of the 13.2 F-delegate route, not a new kind of rule. DISCLOSURE: this amendment was written after reading the source of the 7 maps the hard requirement protects, so in round 4 the 7/7 keep is a consistency check only, not evidence that the gate finds step maps. The test of the gate is the unchanged predictions of R4-(iii) (3): at least 250 of the 346 'not a step map' excluded, most of the 33 'needs mesh/solver set-up' kept, the 1365 in-scope candidates falling to roughly 150 to 450; one-level reading makes the first of these harder to meet, and all are reported as met or missed with no retuning. Each kept map records whether it passed on its own body or through one level of delegation, and the report gives both counts. STOPPING RULE: this is the last amendment to R4-(iii) in round 4. The development check runs once; if it fails (7/7 not kept), round 4 runs on the PIN 13.2 population unchanged and the population gate moves to round 5.
- 2026-12-05 PIN R4 population (after R4-(iii) and its AMENDMENT one-level delegation are on main; before any round-4 scored run, any round-4 probe of a harvested map or any round-4 verdict): at main a42ae0f, benchmark/stepmap/PIN_POPULATION_R4.md has sha256 50dba3d23125a4ab25602d270306e37f85f08f14b8576fe0d98d0f261e8d429a, and each of its 5 listed files has the sha256 given there (population_r4.py ac80bc4edfa5e5c191c968055d18b818a30d55c1d6b221b72d61d59530ad4cd8, population_r4_jl.jl cdd25b96c6ff1a67d80aa73e06992b1bc64c5a459729d71b236ddec708145beb, population_r4.json 33823c27464b7e013f6291ada785652cba7b480839cb98f74cedbf5363e96ab0, sample_delegate_r4.py 69592d162c5166dc3469f269f16474c4b970acc69184e5dacef10415a238374e, delegate_sample_r4.json c1e4f0275c9d45eac55513dc68f1a4e5ba2d5977cc45e4d1a448b7e60b80c046). Development check run once (dev_check_r4.md): HARD 7/7 held (6 own body, 1 one level: Trixi.jl PERK2 step!, whose (a)(b)(c) are also met by PERK_ki! without the artefact below). Predictions as written: >=250 of 346 'not a step map' excluded MET (333); most of 33 'needs mesh/solver set-up' kept MISSED (2); 1365 -> roughly 150 to 450 MISSED (59). Population: 59 of 1365 in scope (own body 19, one level 40; DIRECT 14 of 242, DELEGATE 45 of 1123, all 45 taken, no draw; seen in round 3 23, new 36; Python 31, Julia 28). The population is pinned as it came out: the gate is not changed after the population run, and a map outside these 59 is not scored in round 4. KNOWN RULE ARTEFACT (disclosed, not fixed this round): the frozen own-body rule counts a loop index over an RHS buffer (for i in eachindex(integrator.du)) as an RHS result; it is the (c) evidence recorded for PERK_k2!. REPORT RULES for report_r4, chosen after seeing the population's composition (repository counts only) and before any round-4 verdict: (i) a per-repository table is mandatory, and every headline count or rate is given both over all 59 and over the 38 maps outside gimli-org/pyGIMLi (21 of 59); (ii) every proportion carries its n and a Wilson 95% interval; (iii) the report states that recall is low by construction: callee matching is liberal (simple name and arity, no Julia type resolution) and the population still came out at 59, with 0 kept in sintefmath/Jutul.jl (371 in scope), code-saturne/code_saturne (134) and GeoscienceAustralia/anuga_core (111), so the miss is the gate's structure, not its matching; the recall gap goes to round 5 under its own dated line and predictions; (iv) the pyGIMLi order-3 stage-time defect (findings/pygimli_rk3_stage_time.md) is reported as already known and is never counted as a round-4 discovery.
- 2026-12-06 RECORD round-4 scored run (after the run; changes no verdict): launch attempts 2. The first failed at sandbox set-up before any map ran (relative run directory; bwrap could not create its bind target; logs kept in benchmark/stepmap/out/harvest_r4_run_aborted_start/); code and run record were unchanged, so it counts as a failed launch, not a restart. An earlier complete run was voided because 5 comment lines in frozen files (3 in report and adapter code, 2 in adapter templates) named upstream record commits, which our history check rejects; the rerun differs from it in no verdict, table, claim line, count, trace list or 13.7 list (out/harvest_r4_void_run.md). The report's 'Starts: 1' means one scored start.

## 15. Round 5 (preregistered 2026-12-06, after the round-4 scored run; stage A docs-only claim files, stage B numerics)

- 15.0 QUESTION. Given only what a repository's documentation says about its time steppers, can a blind reader write typed claims that (i) name a function our checker can reach, and (ii) state an order we can then confirm or contradict? Stage A (15.A1 to 15.A6) measures (i) and domain coverage; stage B (15.B1 to 15.B7) scores (ii). Where both stages state a rule on the same point, the 15.A text is the stage A rule and the 15.B text the stage B rule.

### 15.A Stage A: docs-only claim files

- 15.A1 CLAIM LANGUAGE v0. One JSON object per claim; the loader refuses unknown fields. Fields:
  - repo (string): owner/name, fixed by us.
  - function (string): API name as written in the docs (often an algorithm type or solve call, not the step map); null if the docs never name one.
  - scheme (string): scheme name as the docs give it (e.g. "SSPRK33", "Heun").
  - tableau_source (enum cited / in_docs / unstated, plus a string): literature citation or doc location; never code.
  - order (int or null): claimed classical order p; null if the docs don't state one.
  - contract (enum STATE / INCREMENT / unstated): what one call returns.
  - eltype (string or unstated): number type the docs promise.
  - time_dependence (enum autonomous / non-autonomous / unstated): which ODE class the order claim covers.
  - method_class (enum explicit_rk / low_storage_rk / imex / implicit / multistep / other): as stated in the docs.
  - doc_evidence (list of {file, line range, quote <= 200 chars}): every field above must trace here, else unstated.
- 15.A2 READING RULES (pre-stated).
  - R5-1. time_dependence unstated => the order is read as non-autonomous (general y' = f(t, y)), the standard meaning of an RK order claim. An autonomous-only order counts only when the docs say "autonomous".
  - R5-2. Writers record order only as the docs state it (else null). At load time the SAME closed R4-(i) DATA name list (no additions) fills order for a null-order claim whose scheme name is on the list; such claims are labelled 'order via closed list' and counted separately. Null order and not on the list => recorded, not scorable.
  - R5-3. A field with no doc_evidence line must be unstated/null. Off-schema fields => file refused (as G1).
- 15.A3 WRITERS (clean room). Per repo, two independent `office spawn --clean` sessions. Files given: docs only (README, the docs/ tree, rendered docstrings with code bodies stripped by a script committed before stage A). No source bodies, no tests, no examples that contain code bodies, none of our results or prior rounds. The strip script and the per-repo file lists are committed and hashed before the first writer starts. Output: claims.json per writer and a `.clean.json` manifest; `office audit` must show no path outside the folder, else that writer's output is void and rerun once.
- 15.A4 AGREEMENT AND RESOLUTION (no code-seeing reader). Claims are matched across writers by (function, scheme). Agreement figure = matched claims with identical {order, contract, time_dependence, method_class} / union of claims, per repo. Disagreement rule, field-wise: the more conservative value wins (unstated over a value; lower order over higher only if both cite doc_evidence; otherwise unstated). Unmatched claims are kept, labelled single-writer. No third reader. The agreement figure is reported per repo, never pooled. Stated cost: taking the lower order lowers ORDER-BELOW sensitivity (fewer flags; false-positive side only); accepted (15.B7).
- 15.A5 DOMAIN RULE. IN DOMAIN: method_class in {explicit_rk, low_storage_rk}, function non-null, and in a language we probe (Julia, Python; compiled only if the compiled-language spike on flexi/ryujin has certified something by then, under its own dated line). Everything else is OUT OF DOMAIN with a reason code in {implicit, imex_implicit_part, multistep, compiled, no_function_named, other}. OOD counts per repo are a result (coverage of documented time-stepping claims), reported as such, never as failure. Stage B population = in-domain claims with order non-null.
- 15.A6 PREDICTIONS (pre-stated, from current knowledge; each recorded MET or MISSED).
  - P1. code_saturne: 0 in-domain claims (compiled), unless the compiled spike lands first.
  - P2. Jutul: the majority of claims OUT OF DOMAIN (implicit).
  - P3. pyGIMLi: at least one writer names the order-3 SSP RK stepper with order 3 (needed for the control, 15.B5).
  - P4. ClimaTimeSteppers and Trixi: >= 5 in-domain scorable claims each (claim level; whether they reach a step map depends on the blind adapter session's docs-name -> step-function resolution, 15.B3, recorded per claim as a non-forced choice).
  - P5. Agreement figure below 0.8 in at least half the repos (docs are vague; we expect writers to diverge on contract and time dependence).
  - CONTROL (stage A statement; the stage B rule is 15.B5 POSITIVE): pyGIMLi o3 -> CANDIDATE (certified non-autonomous order 1 < claimed 3). Reached and not flagged = STOP (soundness). Not reached = reach failure, reported.
- 15.A7 WHAT THIS ROUND CAN AND CANNOT SHOW. Can: whether documentation alone gives enough to address code; how much documented time stepping falls in our domain. Cannot: whether authors would write the same claims (docs-derived != author-written; labelled everywhere). Cost: 2 x 19 clean-room sessions, 2 at a time.

### 15.B Stage B: numerics, adapters, verdicts, controls, rates

- 15.B1 ORDER MEANING. A claimed order p with time dependence 'unstated' or 'non-autonomous' means order p for y' = f(t, y) (the standard meaning); 'autonomous' only when the docs say so (R5-1). For an RK method with c_i = sum_j a_ij (row-sum condition) autonomous and non-autonomous orders agree; a method violating it (pyGIMLi o3) can have autonomous order 3 and non-autonomous order 1. The checker reports both orders for every accepted map; the claim is compared with the one its time dependence selects.
- 15.B2 DOMAIN (decides IN / OUT OF DOMAIN before any probe; a rule, not a judgement). IN / OUT OF DOMAIN is decided from the docs' method_class by 15.A5, never from our reading of the code. Probe-side findings never reclassify: if a docs-'explicit_rk' function turns out to solve a system, adapt dt, or not be a one-step map, it is a reported disagreement (FUNCTION-NOT-A-STEP, with what was seen). An adaptive-only API that cannot fix dt: UNKNOWN (adapter), cause 'no fixed-dt entry', reported.
- 15.B3 ADAPTER (ours; blind to the claim's numerics).
  - INPUT: the adapter session gets the repo at its record commit and ONLY the claim's function field (an API name as the docs write it). It never sees the claim's scheme, tableau source, order, time dependence or contract, and no stage-A output beyond the function.
  - RESOLUTION: it maps the API name to the code path that executes one step (e.g. an algorithm type -> its step function), cited path:line, recorded per claim as a non-forced choice; unresolvable = NOT REACHED (resolution), counted per repo. Reach in P4 depends on this step.
  - ORDER FILL: writers record only docs-stated orders; at load time the R4-(i) DATA closed name list fills a null order (R5-2); 'order via closed list' is counted separately in every table.
  - CALL: the adapter builds the state (eltype per contract template), injects the probe RHS, fixes dt, calls once and reads the output. Every non-forced choice is recorded in the manifest (as s13).
  - FREEZE: ALL adapters and the manifest are committed BEFORE the first probe of any map (git order checked in review). A construct failure in the run = UNKNOWN (adapter); no fix-and-retry within the run.
  - CONTRACT: the probe handles contracts exactly as harvest.py implements AMENDMENT C (no new rule); the claim's contract field is compared afterwards, and a mismatch is a reported claim-vs-code disagreement, not a verdict change.
- 15.B4 VERDICTS (R4-(i) carried over unchanged).
  - Vocabulary: ACCEPTED (RK-FORM, table COMPUTED exact or WITHIN-BOUND) / UNKNOWN (cause) / INCONCLUSIVE (reason) / CANDIDATE.
  - CANDIDATE only with positive evidence (R4-(i)(a)): a certified order (for the time dependence of 15.B1) below the claimed p, a certified table property contradicting the claim's tableau source, or two layers contradicting each other. Absence is never a value (R4-(i)(b)).
  - Docs-vs-code disagreement classes, reported per repo: ORDER-BELOW (CANDIDATE); ORDER-ABOVE (certified above the claim: reported, not a defect); TABLEAU-MISMATCH (certified table != cited tableau; CANDIDATE only if the cited tableau is exact data we can load); CONTRACT-MISMATCH (reported); FUNCTION-NOT-A-STEP (the claim names a function the probe shows is not a one-step map: reported, a docs error or our reading).
  - Every CANDIDATE is traced (R4-(i)(f)) before it is called a defect, labelled 'model-session review, founder-recorded' (R4 REVIEW WORDING).
- 15.B5 CONTROLS (pre-stated; STOP rules).
  - POSITIVE: the pyGIMLi order=3 configuration. Expected: CANDIDATE ORDER-BELOW (non-autonomous order 1 < 3). Reached and not CANDIDATE = STOP (soundness). Not reached (no docs claim names it) = reported reach failure; then the control is run once with a founder-written claim labelled 'control claim, not docs-derived', outside every rate.
  - NEGATIVE: the round-4 ACCEPTED maps (CTS step_u!, Trixi 2N/SSP/3Sstar/PERK2, moose, pyGIMLi o1/o2) under their docs claims: expected no ORDER-BELOW. Any ORDER-BELOW on these is traced before anything else is reported.
  - GATE: the 13.5 fixtures and mutants are rerun first under the round-5 driver, with the same expected outcomes as the round-4 Step 0.
- 15.B6 RATES. Per repo and per stratum (docs-claim IN DOMAIN / OUT / NOT REACHED), n and a Wilson 95% interval on every proportion, never pooled across repos for a headline; pyGIMLi-excluded figures as in round 4.
- 15.B7 SETTLED RULES. (1) Tableau source in v0 is a name or citation only; TABLEAU-MISMATCH is therefore possible only via the defining tableaux of the closed R4-(i) DATA name list; typed tableaux come in claim language v1. (2) The 15.A4 conservative agreement rule (lower order wins) lowers ORDER-BELOW sensitivity; stated and accepted (false-positive side).
