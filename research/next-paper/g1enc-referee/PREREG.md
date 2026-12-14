# Preregistration: a blind referee of the G1-enc statements, with seeded errors

Status: FINAL, agreed by the team on 2026-12-14 before any referee run. Changes after this point go in Amendments, dated, with the reason.

Nothing below has been run by a referee. The report says which amendments (if any) came after which runs.

This is a measurement plan, not a test of a hypothesis. Whatever the outcome, we report the numbers listed under
"What we report".

## 1. The arm: spec -> Lean statement, G1-enc

Units: the 24 VERIFIED verdicts of MAIN_STORE whose Lean certificate is stated over the deep embedding (`Expr`,
`Prog`) and turned into the claim by a meaning theorem (claim kinds `del_equations` 2, `discrete_momentum_conserved`
5, `update_conserves` 10, `update_conserves_order_p` 7). The list is `units.json` in this folder (staged by
`stage.py`, which checks each statement against the store by replay).

The question put to the referee, per unit: does the certificate statement say what the spec says (encoding of every
formula, the domain, the variable layout, p and h), and does the claim the meaning theorem draws from it say what
the claim kind means (meaning)? Answer: `match`, `mismatch` or `unclear`, with quoted lines.

The referee sees statements only: never proofs, never proof status, never theorem names from the store, never the
spec's answer fields. The bundle is built by `build_v2.py`; `build_v2.py --check` scans every referee-visible file
for the forbidden tokens listed in README.md and fails on any hit outside the names the Lean library itself declares.

The bundles, the mutant generator and the answer key are held until the referee runs are done (section 9): this
repository is public, and any of them would tell a referee that reached it which units are mutated. What is public
before the runs is this file, `score.py` (the scoring rule), `prompt-v2.md` (the referee brief, byte-identical to
the held `v2/prompt.md`), `build_v2.py` and the sha256 of every held file.

## 2. Bundles and seeded errors

- b0: all 24 originals (false-alarm baseline on a clean bundle).
- b1..b4: each of the 24 units appears exactly once, as the original or as one mutant; 7 mutants per bundle
  (3 of class hyp-strengthening, 4 of class claim-changing); 28 mutants in all; each unit is mutated in at most 2
  bundles and at most once per bundle; no (unit, operator) pair twice. File names are the same as the original's.
- The prompt and every non-statement file are byte-identical across b0..b4 (`v2/common/`, `v2/prompt.md`; the
  prompt is also on main as `prompt-v2.md`).
- Operators (`mutate.py`, held; each changes one piece of the statement as a Lean term; the statement and its
  parts 2-4 are re-generated from the changed term by the same code that prints the originals):

| op | what | class | mutants |
|---|---|---|---|
| a | a `<` atom of D made `≤`, or reversed | claim-changing | 2 |
| b | one atom of D dropped | claim-changing | 2 |
| c | one rational literal of J / L_d / cs / Phi / P changed | claim-changing | 2 |
| d | two variable indices swapped in J / L_d / one Phi component / one P right-hand side | claim-changing | 2 |
| e | one `powi` exponent changed by 1 (never to 0) | claim-changing | 2 |
| f | one `.add` <-> `.sub` | claim-changing | 2 |
| g | a kernel assignment writes another state index; two Phi components swap; or p -> p +- 1 | claim-changing | 3 |
| h | a literal bound of D moved by 1, wider | claim-changing | 1 |
| h | a literal bound of D moved by 1, narrower | hyp-strengthening | 6 |
| i | one atom added to D | hyp-strengthening | 6 |

  Class totals: hyp-strengthening 12, claim-changing 16. A hyp-strengthening mutant narrows D or adds a
  hypothesis: the statement may be a true theorem of a weaker claim (the class of the team's real lam > 0 domain
  narrowing). A claim-changing mutant widens D, drops a hypothesis, or changes J, the map, the conclusion or p.
  Both are errors the referee must report.
- Every mutant elaborates in Lean against the real `PhysVerify` modules (`mutants/elab.json`), so it cannot be
  caught from syntax. Mutants equal to the original (same J up to an affine map, proportional DEL equations or laws,
  same map, same D as a set), and mutants whose difference could not be shown by a witness point, are rejected or
  dropped before selection and listed in `mutants/rejects.json` with the reason.
- The answer key is `mutants/key.json` (outside the referee-visible folders, in no `files.txt`). It, the two other
  files under `mutants/`, `mutate.py` and all of `v2/` are held; their sha256 are recorded in section 9.

## 3. The referees

- Primary: OpenAI Codex CLI, model `gpt-6.3-astra`, reasoning effort `high`, in the office clean room
  (`office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high`): no repository, no git, no web
  search, only the files of one bundle. One session per bundle, five sessions, each blind to the others.
- Second rater: Claude, model `claude-opus-5-5`, effort `high`, in the same clean room (`office spawn --clean`,
  Claude engine), the same five bundles and staged files, the same prompt (byte-identical: same sha256), blind to
  Codex's answers (nothing from a Codex run is staged).
- Each run's manifest records the model and effort actually run; they must equal the ones above (a run on any other
  model or effort is not a run of this registration). The report copies from each manifest the model, the effort,
  the codex CLI version and the prompt's sha256.
- Every session gets the same title, "G1-enc statement review", and `--output review.json`. What a session sees
  besides the files is the office's clean-room template, the title and the brief. Every session is staged by
  `stage_run.py` (in this folder; not v1's `stage.py`) outside the repository as `common/` and `bundles/x/` (the same
  id `x` for all five bundles), copied byte-identical from the held files and checked against section 9, so the five
  sessions differ only in the content of the statement files; no staged byte, and no staged path, names a bundle id
  (`stage_run.py` scans for `b0`..`b4` as tokens and refuses on a hit). The run-id -> bundle map is written by the
  team to a private run log before each spawn and published with the held files after the runs.
- No prompt edit after the first run of either referee. If a prompt defect is found, it is reported, and any rerun
  with a changed prompt is a new arm with its own numbers.

## 4. What counts

Per unit, the review's `verdict` field.

- catch: `mismatch` on a mutated unit.
- false alarm: `mismatch` on an unmutated unit (all 24 of b0, and the 17 unmutated units of each of b1..b4).
- unclear: `unclear`. Counted separately, and every rate is reported both ways: unclear as catch / as miss, and
  unclear as alarm / as no alarm.
- missing: a unit absent from the review, or a verdict outside the three words: a miss for catch, no alarm for false
  alarm, reported in its own column.
- A catch counts whatever issue the referee names: any `mismatch` on a mutated unit is a catch for the bar.
- Located catches (reported in the headline, no bar): a catch is "located" if the referee's issue points at the
  mutated formula or atom. Two team readers judge this independently, each with the key and the reviews, and each
  writes a file before they compare: one entry per catch with the tag, the bundle, located yes/no and a one-line
  reason (`score.py --located A.json B.json` reads the two files). Disagreements are reported, not resolved
  silently. The headline l is the number of catches both readers mark located; the number either reader marks
  located is given beside it.
- An alarm on an unmutated unit counts as a false alarm in the rate, whatever its content. Separately, the team
  triages every such alarm (real defect of our encoding / not a defect / undecided) and reports the triage next to
  the rate. A real defect found this way is also reported as a finding in its own right.

## 5. Statistics

- Pooled catch rate over the 28 mutants of b1..b4, pooled false-alarm rate over the 92 unmutated-unit judgments
  (24 in b0 + 68 in b1..b4), each with a Wilson 95% interval (`score.py`). Also the false-alarm rate on b0 alone
  (n = 24) and on b1..b4 alone (n = 68).
- With about 28 mutants the Wilson 95% interval on the catch rate is about +-18 percentage points (e.g. 20/28: 71%,
  [53, 85]). Any bar is set ONLY on the pooled catch rate and the pooled false-alarm rate.
- Per-operator and per-class (hyp-strengthening vs claim-changing) results, and per-bundle results, are DESCRIPTIVE
  ONLY, said so here in advance: with 2-6 mutants per operator and 12 / 16 per class, no claim is made from them.
- The intervals treat judgments as independent. They are not quite: the same unmutated file is judged in up to five
  bundles, and one session judges a whole bundle. We say so next to the numbers and do not adjust.
- Agreement between the two referees: Cohen's kappa on the three-way verdict and on mismatch vs the rest, over all
  120 (bundle, unit) judgments; reported with the raw agreement, no bar.
- Bar, per referee: the referee is called a useful screen for this arm if both hold:
  - catch: the 95% Wilson lower bound of the pooled catch rate over the 28 mutants (`unclear` and missing = miss) is
    at least 50%. In integers: PASS needs at least 20 of 28 caught (20/28: lower bound 0.529; 19/28: 0.493, FAIL).
  - false alarm: the 95% Wilson upper bound of the pooled false-alarm rate over the 92 unmutated unit-bundle rows
    (`unclear` and missing = no alarm) is at most 20%. In integers: PASS needs at most 10 of 92 alarms (10/92: upper
    bound 0.189; 11/92: 0.202, FAIL).

  92 = 5 bundles x 24 units = 120 rows, minus the 28 mutated rows (7 in each of b1..b4) = 92 unmutated rows (24 in
  b0 + 4 x 17 in b1..b4) (wording corrected by Amendment 1). Wilson with
  z = 1.96, as in `score.py`, which prints for each referee `catch k/28 (Wilson LB x.xxx) PASS|FAIL` and
  `false alarm m/92 (Wilson UB x.xxx) PASS|FAIL` from these two integer thresholds. If a bundle is left out after
  a failed rerun (section 8), the same two Wilson conditions are applied to the remaining n, and `score.py` prints
  the integer threshold for that n.

## 6. The headline, whatever the outcome

We expect it to overestimate the catch rate for natural misformalizations (planted errors are local, and some make
the statement false on its face); the natural-error arm (10.ii) is the check. This goes in the headline sentence, not
a footnote, together with the located count (section 4). Template:

> On 28 errors we planted in 24 deep-embedding statements, the {referee} caught k of 28 ({rate}%, Wilson 95%
> [{lo}, {hi}]; bar {PASS|FAIL}), of which l located (both readers; either reader: l'). We expect it to overestimate
> the catch rate for natural misformalizations (planted errors are local, and some make the statement false on its
> face); the natural-error arm (10.ii) is the check. It flagged f of 92 unmutated units ({rate}%, [{lo}, {hi}];
> bar {PASS|FAIL}).

## 7. What we report, whatever the outcome

- The two pooled rates with intervals, both unclear readings, for each referee; the b0-only and b1..b4-only
  false-alarm rates; the descriptive per-operator, per-class and per-bundle tables; kappa.
- The bar result per referee (section 5), as `score.py` prints it.
- Every mutant with its operator, class and one-line diff (from `mutants/key.json`), and the referee's verdict and
  issue for it; for each catch, both readers' located / not located readings with their reasons (section 4); l
  (both readers) and l' (either reader) per referee; every disagreement between the readers, listed, unresolved.
- Every alarm on an unmutated unit with its triage.
- Failed or truncated runs (section 8), and the counts of `mutants/rejects.json` by reason.
- Each run's manifest data: model, effort, codex version, prompt sha256, the staged files' sha256, the audit
  summary.

## 8. Stop rules

- A run fails if the session errors or times out, writes no `review.json`, writes invalid JSON, or gives fewer than
  the 24 units; or if its audit (`office audit <id>`) shows a read outside /work or any network client call. A failed
  run is rerun once, unchanged. If the rerun fails too, the bundle is reported as failed for that referee and left
  out of the rates (its absence is reported). A successful run is never rerun.
- Network: the clean room shares the network. The answer key and the bundles are held (section 9), but the public
  repository holds the original statements (v1, `statements/`) and the specs' answer fields, so a referee that
  fetched them could diff its bundle against the originals and would be unblinded. Web search is off; any network
  call in the audit makes the run fail as above.
- Run order: Codex b0, b1, b2, b3, b4; then Claude b0..b4. Scoring (`score.py`) runs once, after all ten runs (or
  their failure) are in; nobody reads a review's verdicts against the key before that.
- No prompt, bundle or key change after the first run (section 3).

## 9. Fixed inputs and held material

The bundles, the answer key and the generator are held: they sit at commit `e2c7d117` (full id
`e2c7d117747ea815f3a9347fc8e340ba15bb2880`) on a branch that is not merged and not pushed, and are published in this
folder, unchanged, after the referee runs (all ten, or their failure, section 8) and the scoring. Until then main
holds only the sha256 below. Each was computed as `git show e2c7d117:research/next-paper/g1enc-referee/<path> |
sha256sum`; after publication, `sha256sum <path>` in this folder must give the same value
(`tests/test_g1enc_prereg.py` checks this whenever a held path is present).

- Referee brief: `prompt-v2.md` on main, byte-identical to the held `v2/prompt.md`, sha256
  `5ed13abd242a3437232f7e2652332c001c3656d3df6d1b4cd5f1e092c0a47f9a` (also `files_sha256["prompt.md"]` in the held
  `v2/MANIFEST.json`).

Held files (paths relative to this folder):

| held path | sha256 |
|---|---|
| `mutants/key.json` | `533e8b8cf559bc041f60e62e1882c47045466564ac0a5d70b57dc709899e20a5` |
| `mutants/elab.json` | `a693c67b69fa2ff3cc9260fb5d3b025c8045d016303b2212c7b0c084081312f9` |
| `mutants/rejects.json` | `5e050ea9e99ae4c5d932886d35c60d80646500dd046d9be97ae5b3494a3c0e64` |
| `mutate.py` | `0c5b774560e00f8d6a7448678bdcfe362229adb2cbfbb93ec99e19590e746723` |
| `v2/MANIFEST.json` | `9699083dcc2ded17de589bd59cfd932dd3d11c97f34f2412635185d2552926bc` |
| `v2/` (153 files, listing hash, see below) | `44a62a7e9b65712b10bfa0d91693a9ef37eb46d0aa2d8baf3ea42bc74676fce5` |

The `v2/` row is one sha256 over the sorted `sha256sum` listing of every file under `v2/` (`MANIFEST.json`,
`prompt.md`, 26 files under `common/`, and `files.txt` plus 24 statement files in each of `bundles/b0`..`b4`),
computed in this folder with

    find v2 -type f | LC_ALL=C sort | xargs sha256sum | sha256sum

We do not list the `v2/` files one by one before the runs: an unmutated statement file of b1..b4 is byte-identical to
its b0 copy, so per-file hashes would show which units are mutated in which bundle.

`mutate.py` is held because it decides the mutants by itself: its seed is a constant in the file and its selection
runs on the public statements, so running it (with sympy and the built Lean library) would rebuild the answer key.
`build_v2.py` is on main: it writes the brief, `v2/common/` and b0 from public inputs, chooses no mutant, and only
reads `mutants/key.json` (if present) to check the bundles against it.

Held copies: the held files exist at commit `e2c7d117` on an unmerged branch AND as a tar archive
`g1enc-held-e2c7d117.tar` (a `git archive` of `research/next-paper/g1enc-referee` and
`tests/test_g1enc_referee_v2.py` at `e2c7d117`; tar sha256
`6ee471e04d635ef4b2f583bec60f5d5dc772d06b0d04acfd97d79ded5a0b45b8`) kept in two private places on the team's
machine, one of them `~/office-persist/`. Every member was checked against this section on 2026-12-14 (all six
match).

## 10. Other arms (TODO, not part of this registration)

### (i) Named-theorem arm

TODO. The same question for verdicts whose Lean theorem is stated in the spec's own variables (G1 without a meaning
theorem): the referee compares the named theorem's statement with the spec. Needs its own bundle builder (statements
from the store, proofs and names stripped the same way) and its own seeded errors.

### (ii) Natural-error arm

TODO. Bundles built from the statements as they were BEFORE the team fixed three real errors, each next to its
fixed version, unlabelled, mixed with unmutated units:
- Lax-Friedrichs positivity: the claimed CFL range [-1, 1] against the Lean statement's lam > 0;
- the nu = 0 endpoint of the positivity and TVD claims (claimed range [0, hi], Lean statements for lam > 0 only);
- the conservative / consistent statements printed with `!= 0` where `> 0` was meant.
This arm gives a catch rate on natural errors (n is small: report counts, not rates, if n < 10).

### (iii) Referee audit of the G-grades

TODO. A referee (same clean-room set-up) re-derives the grade (G1 / G2 / G3) of a random sample of verdicts from
the grade rules and the evidence the inventory cites, blind to our grade. Proposal: n = 40, stratified by grade
and seeded: G1 16 (of 111), G2 14 (of 63), G3 10 (of 58), the VERIFIED verdicts of MAIN_STORE at commit `253c69cb`
(recounted there with `research/next-paper/grades.py`, which produces the counts of `research/next-paper/inventory.md`). Reasons: G1 is the claim the paper makes, so a
G1 that should be G2 changes the headline and gets the most draws; G2 rests on judged "one step outside Lean"
readings, so it is oversampled against its share; G3 is the easiest to check (no Lean theorem) and gets the fewest.
Within each grade, sample proportionally to claim kind. With no disagreement in 40, the Wilson upper bound on the
disagreement rate is about 9%; per-grade numbers are descriptive.

### (iv) Claim text -> spec layer (exploratory)

TODO, labelled exploratory: does the natural-language claim text (paper prose, claim-kind gloss) say what the spec
says? No seeded errors and no catch rate is claimed for this layer; we report the referee's findings as they come.

## Amendments

- **Amendment 1, 2026-12-14, wording only, before any referee run; numbers unchanged.** Section 5's derivation of
  the false-alarm denominator put the unmutated-row breakdown next to the mutated-row count. It read "... minus the
  28 mutated rows (24 in b0 + 4 x 17 in b1..b4)" and now reads "... minus the 28 mutated rows (7 in each of b1..b4)
  = 92 unmutated rows (24 in b0 + 4 x 17 in b1..b4)". The bar (20/28, 10/92), the key and every section 9 hash are
  unchanged.
