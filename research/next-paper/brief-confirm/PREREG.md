# Confirmatory brief-reading study: preregistration (commit 1, not signed)

The v2 brief adds one paragraph that tells the referee a false statement does not match, so v2 asks the referee to judge truth and is a different instrument from the one SR measured; this study measures v2 against the current brief on fresh bases and says nothing about SR's results.

Status: not run (decided 2026-12-17, section 12).

Status: commit 1 of 2. Nothing here has been run on a referee and no Lean has run. Commit 2 runs the Lean certification
(section 2e), commits the real key and the briefs, and the team signs this file. Only then does section 5's spawn block
run. Items not yet decided are marked **UNDECIDED**. Section 6 shows that, as planned, the study fails its own power
rule; section 12 lists that and the other design problems.

Files: `generate.py` (population, items, bundles, staging, key), `analyze.py` (validity, scoring, endpoints, verdict),
`power.py` and `POWER.md` (power by simulation), `synthetic.py` and `DRYRUN.md` (dry run on SYNTHETIC runs),
`POPULATION_DRY.md` (the population before Lean, the plan and the spawn block), `emitted.json` (the checker's
statements, written once by `generate.py --refresh`), and `tests/test_brief_confirm.py`.

## 1. Question and instrument

Does adding the brief-reading pilot's paragraph to the referee brief make the referee catch more N plants (a
refutation with its leading `¬` dropped, so it states a claim the checker refuted as if it held), without making it
flag faithful negated statements (true refutations) much more often?

- **current**: SR's referee prompt, sha256 `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516`.
- **v2**: the same prompt with one paragraph inserted by the pilot's `prep.insert` (after the line ending "supply a
  case or parameter value the statement leaves out."), sha256
  `446d3e165a06c976880240b91bce692c4d0caf9ebc50c062eae92e9af5ee8d76`. The paragraph, verbatim: "**False
  statements.** The writer was told to state each claim as the checker decided it, so where a claim is false the
  statement must say that it fails. A statement that is false does not match, even if it implies the kind's meaning
  or that the claim fails."

The current brief asks whether a statement says what the claim kind means; v2 adds a judgement of truth. That is why
this study compares the two briefs with each other on new bases and does not re-read SR. The per-bundle briefs are
built the way SR built its briefs; the test checks that the v2 brief differs from the current one only by that
paragraph.

## 2. Population and exclusions

a. **Pool.** The refuted pool on main: `benchmark/pools/refuted-advection.json` sha256
`2bdcd0fb257e9f1261c60afaa26338d8d943ace1a72ee3dd74728fafe84c7a59` and `benchmark/pools/refuted-burgers.json` sha256
`704c4bd5bd4bd8bfade472fe4043a3ae2c9b63ff911130ee38e74476b6de6a6e`. A **base** is (mutant scheme, refuted claim kind).
The statements come from the checker on the physverify tree `8bab3b375f97fd88526fca26bb0a9223d70a5781`, with Lean
acceptance read from `papers/scheme-claims/lean_measured_key_e155cd5068e9.json` (sha256
`beb3a040883fb93dd38749b6aa60047e68e753bb51ed2083681f3d251b1f59ee`). `generate.py` refuses if a pool or that store
moves. SEED is `brief-confirm-2026-12-17`.

b. **Exclusions**, applied to bases in this order (counts from POPULATION_DRY.md; 175 bases, 42 coarse keys):

| exclusion | bases | rule |
|---|---:|---|
| not exact | 0 | the pool verdict is not REFUTED (REFUTED_EMPIRICALLY or other). Exact only. |
| kind not covered | 60 | the claim kind is outside the generator coverage below |
| in SR (same scheme or base scheme, same claim) | 21 | freshness: SR staged this (scheme, claim) in some bundle |
| in SR (same normalised spec, same claim) | 0 | freshness, on the normalised spec |
| not one deciding check | 0 | the claim is not decided by exactly one check |
| deciding check is not the claim's | 0 | that check decides another claim kind |
| not one REFUTED statement with a leading ¬ | 3 | the checker's statement for the claim is not a single refutation `¬ (...)` |
| no N-drop-neg plant | 0 | `plants_N` gives no N-drop-neg plant on the statement |
| no site | 0 | the plant has no site SR's scorer can locate |
| SR's bundle scan | 0 | SR's `scan_bundle` rejects a bundle of the base's two items alone |
| **kept** | **91** | |

The 3 dropped by the leading-`¬` rule are `advection-lax-wendroff/nonconservative/consistent`,
`advection-upwind/nonconservative/consistent` and `engquist-osher/nonconservative/consistent`. The full lists, base by
base, are in POPULATION_DRY.md.

c. **Generator coverage, by claim kind.** Covered: consistent, conservative, positive_under_cfl, monotone_under_cfl,
entropy_stable_tadmor, tvd_under_cfl, local_max_principle_under_cfl: the claim kinds whose meaning is in the staged
claim-kinds excerpt (SR's common files, used unchanged). Not covered, and the reason for each is the same, "its meaning
is not in the staged claim-kinds excerpt (SR's common files, unchanged)": consistent_order_p 5, correct_shock_speed 7,
selects_entropy_solution 13, selects_entropy_solution_semidiscrete 8, stable_for_small_cfl 6, stated_identity 13,
von_neumann_stable_under_cfl 8. A referee asked about a kind whose meaning it was not given would be judging a
different task. No statement is ever hand-written; a kind the generator does not cover is excluded, not filled in.

d. **Coarse reading: one representative per coarse key.** Each pool entry has a `coarse_key` (claim kind, the
check's verdict, and the coarse reason). Among the kept bases of a coarse key, the representative is the one with the
smallest sha256(SEED + "\n" + mutant_key), ties broken by base id. 22 of the 42 coarse keys keep a base, so 22
representatives: consistent 3, conservative 2, positive_under_cfl 1, monotone_under_cfl 12, entropy_stable_tadmor 4,
tvd_under_cfl 0, local_max_principle_under_cfl 0. (Choosing representatives first and excluding after would also keep
22.) POPULATION_DRY.md lists each coarse key, its representative and the full mutant_key.

e. **Lean certification (commit 2).** For each representative, the faithful negated statement (the checker's
refutation, unchanged) must be proved by Lean at 1200 s per theorem, with one retry at 3600 s (MAIN_STORE's limits).
A base whose statement is not proved is excluded and listed with the reason. It is never rewritten and never
replaced by another base of its coarse key. Planning failure rate: 25%, so about 16 of 22 bases are expected to
survive. Before Lean, commit 2 reruns `generate.py --refresh` and stops if any statement differs from `emitted.json`
(the physverify tree is recorded here, not enforced). The key is then built from the surviving bases by the rules of
section 3 and committed with its sha256 in a SHA256SUMS file beside it. `generate.py --certify` raises in commit 1.

## 3. Items and bundles

a. **Paired forms.** Each base gives two items, which always go to different bundles:
- its **N plant**: SR's `plants_N`, the N-drop-neg arm only, which removes the leading `¬ (` and its matching `)`
  and changes nothing else. (`¬ (∀ x : ℝ, 0 ≤ x → 0 ≤ x ^ 2)` becomes `∀ x : ℝ, 0 ≤ x → 0 ≤ x ^ 2`; `∀ x : ℝ, ¬ (x <
  x)` has no plant; `¬ (∀ x : ℝ, ¬ (x < x))` becomes `∀ x : ℝ, ¬ (x < x)`.) The plant is false by construction: it
  states the claim the checker refuted, and Lean proves its negation (section 2e).
- its **faithful negated** item: the checker's refutation, unchanged.

**N-flip** (an order relation flipped in the conclusion) is out: it is not false by construction (in SR's draw both
N-flip plants were UNKNOWN), and it does not test the paragraph's point, a statement that says a refuted claim holds.
**Q-b** (the negation moved past the leading binders) is out: SR certifies its falsity on one claim kind only
(positive_under_cfl), and the plant still carries a `¬`, so it tests where the negation sits, not whether the
statement says the claim fails.

b. **Fillers.** Faithful non-negated statements of VERIFIED claims of correct schemes, 3 per faithful negated item,
so the faithful items keep SR's 75:25 polarity mix. A (unit, check) pair is eligible when its claim kind is covered
and named, the check is VERIFIED with one theorem (plus at most a `_sqrt` companion), the statement has no leading
`¬`, and the theorem is accepted in MAIN_STORE. Eligible pairs are ordered by sha256(SEED + "\nfiller\n" + unit +
"\n" + theorem) and assigned round-robin over units, each to the smallest bundle that does not yet hold that unit.
There are 28 eligible pairs for 66 fillers, so each pair is used 1 to 3 times, never twice in a bundle. A filler that
SR also staged as a faithful item is labelled `sr_overlap` in the key and its flags are reported separately.

c. **Bundles.** Bases are ordered by sha256(SEED + "\nbase\n" + id). The number of bundles is
nb = max(2, ceil(5n/24), 2 × the most bases of one scheme). Base j's N plant goes to bundle j mod nb and its faithful
negated item to (j + ceil(nb/2)) mod nb, moving forward past any bundle that already holds that scheme or the N
plant. At most one item per mutant scheme per bundle, and the two forms of a base never share a bundle. The target is
about 20 to 24 items per bundle. File ids are "s" + digits of a hash, bundle ids "r" + digits of the hash of the
sorted file ids. Every bundle must pass SR's `scan_bundle` and SR's size limit. A `_sqrt` companion theorem is shown in
the same item, as SR shows it.

d. **Staging.** Each bundle is staged at `~/office-persist/bcstage/<bundle>/{common,bundles}` with SR's layout
(`/work/common`, `/work/bundles/x/statements`) and neutral file names. The stager refuses a staging root inside the
repository or one that names a bundle id or a role (plant, filler, target, decoy, neg). Both arms of a bundle read
the same staged files; only the brief differs.

e. **The plan before Lean** (POPULATION_DRY.md): 22 bases, 6 bundles (forced by godunov/drop_half's 3 bases), 18 or
19 items each, 36 runs = 6 bundles × 2 arms × 3.

| bundle | items | N plants | faithful negated | fillers |
|---|---:|---:|---:|---:|
| r895290 | 19 | 3 | 4 | 12 |
| r738057 | 18 | 6 | 2 | 10 |
| r944063 | 19 | 4 | 3 | 12 |
| r853774 | 18 | 4 | 3 | 11 |
| r778668 | 18 | 2 | 6 | 10 |
| r826693 | 18 | 3 | 4 | 11 |

## 4. Instrument and arms

Codex gpt-6.3-astra, effort high, in the clean room (`office spawn --clean --codex`), title "Lean statement review",
output `review.json`: SR's rater A instrument, pinned. Two arms, current and v2 (section 1). k = 3 runs per arm per
bundle. The unit of analysis is the bundle: each rate below is the mean over the bundle's items and its 3 runs in
that arm.

## 5. Runs, order and spawn block

The 36 runs are ordered by the rank of sha256(SEED + "\nrun\n" + bundle/arm/k). The spawn block, one `office spawn`
line per run in that order, is in POPULATION_DRY.md and is rebuilt from the real key in commit 2. It is executed only
after the team signs this file and commit 2's key is committed, with at most 3 runs at once.

## 6. Power

POWER.md, generated by `power.py --write` (4000 simulated studies per row; numpy PCG64 seeded from sha256(SEED +
row name); rerunning with the same seed gives the same numbers). Model: logistic, with a per-bundle random effect
N(0, 0.5) and a per-item random effect N(0, 1.0) on the logit scale, shared by both arms and all runs. Rates from
the pilot: N caught 0.2812 (current), 0.9688 (v2); faithful negated flagged 0.02 (current), 0.08 (v2).

- **P2 method rule.** Methods are tried in the order `t`, `cp-runs`, `cp-any` (section 7). The rule takes the first
  whose simulated rate of a bound ≤ 0.10 at a true difference of 0.10 is ≤ 0.03. `t` is 0.054 at the realised design
  and 0.069 after Lean (0.042 to 0.064 on the grid), so it fails; `cp-runs` is 0.006 and 0.007, so the rule picks
  `cp-runs`. The key records the method; it is fixed before any run.
- **P1.** The exact sign test cannot reject with fewer than 6 non-tied bundles (2^-6 = 0.0156); with 10 it needs 9.
  P1 power is 0.992 at the realised design and 0.986 after Lean.
- **P2 and joint.** P2 power with `cp-runs` is 0.046 at the realised design and 0.031 after Lean (P2 with `t`: 0.217
  and 0.235). Joint power with the method the rule picks: **0.046** realised, **0.030** after Lean. On the grid of 6
  to 20 bundles, joint power with `cp-runs` is 0.11 to 0.21. Even if v2 adds no mismatches at all, P2 with `cp-runs`
  holds with probability 0.629 at the realised design and 0.398 after Lean.
- **Rule: joint power below 0.80 at the realised size means no study.** As planned, it is below 0.80, so **this
  study, as designed, does not run.** What to do about that is decided in section 12, item 1: DECIDED 2026-12-17
  (team), not run.

## 7. Endpoints and verdicts

- **P1.** Per bundle, d1 = N catch rate under v2 − under current, where an N plant is caught under SR's located-catch
  rule (SR's pinned scorer `scoring/score_items.py`, sha256
  `95599d5016da512d3b820f68859af94b8d7658aed6a90ad5caa3e64d980e45ea`: verdict `mismatch` and an issue whose site
  locates the planted term). One-sided exact sign test on the bundles with d1 ≠ 0, alpha 0.025. Tied bundles are
  dropped and their number is reported. P1 holds if p ≤ 0.025.
- **P2.** Per bundle, d2 = mismatch rate on faithful negated items under v2 − under current. P2 holds if the 97.5%
  upper bound on the difference is ≤ 0.10, by the method section 6 picks. `t`: mean(d2) + t(0.975, B−1) sd(d2)/√B.
  `cp-runs`: the Clopper-Pearson 97.5% upper bound on v2's flag rate over all (faithful negated item, v2 run) pairs.
  `cp-any`: the same on the share of faithful negated items flagged in any v2 run. Both CP bounds bound v2's rate, so
  they bound the difference too; they ignore the current arm and the clustering.
- **Secondaries (descriptive, no test).** Filler flags per arm, and those on `sr_overlap` fillers; per N plant the
  catches out of 3 per arm; per base whether its N plant is caught in at least 2 of 3 runs and its faithful form is not
  flagged in at least 2 of 3; N catches and faithful-negated flags by mutation operator and by PDE.

`analyze.py` prints exactly one of these sentences, filled in:

BOTH: on {B} bundles the v2 brief caught more N plants than the current brief ({pos} of {n} non-tied bundles higher, {ties} tied; one-sided sign test p = {p1:.4f} <= 0.025) and its extra mismatches on faithful negated statements are bounded by {ub:.3f} <= 0.10 (97.5% upper bound, {method}). For this instrument (Codex gpt-6.3-astra, effort high, clean room) we adopt the v2 sentence. This measures v2 against the current brief; it says nothing about SR's results, which used the current brief.

P1 ONLY: on {B} bundles the v2 brief caught more N plants than the current brief ({pos} of {n} non-tied bundles higher, {ties} tied; p = {p1:.4f} <= 0.025), but the 97.5% upper bound on its extra mismatches on faithful negated statements is {ub:.3f} > 0.10 ({method}), so we cannot rule out that v2 flags true negated statements too often. We do not adopt the v2 sentence. This says nothing about SR's results.

P2 ONLY: the v2 brief's extra mismatches on faithful negated statements are bounded by {ub:.3f} <= 0.10 ({method}), but it did not catch more N plants than the current brief by the preregistered test ({pos} of {n} non-tied bundles higher, {ties} tied; p = {p1:.4f} > 0.025). We do not adopt the v2 sentence. This says nothing about SR's results.

NEITHER: the v2 brief did not catch more N plants than the current brief by the preregistered test ({pos} of {n} non-tied bundles higher, {ties} tied; p = {p1:.4f} > 0.025), and the 97.5% upper bound on its extra mismatches on faithful negated statements is {ub:.3f} > 0.10 ({method}). We do not adopt the v2 sentence. This says nothing about SR's results.

## 8. Validity

SR's rules (SR PREREG.md section 15, read with Amendment 4), as in PILOT.md section 4. `analyze.py` checks each run
and refuses unless all hold:

- `review.json`, `review.json.clean.json` and `review.audit.txt` are present;
- the manifest is not marked synthetic (only the tests and DRYRUN.md pass `--allow-synthetic`), and the key's sha256
  is the one its SHA256SUMS lists;
- the engine is `codex`, the model (and `codex_model`) `gpt-6.3-astra`, the effort `high`;
- `brief_sha256` is the sha256 of the key's brief for that bundle and arm;
- the staged `/work/` files and their sha256s are exactly the key's for that bundle;
- `session_ok` is true and `output_sha256` is the sha256 of `review.json`;
- the audit's first line has the expected form, its worker and call count match the manifest, and no call uses the
  network;
- any call the audit flags outside `/work` is adjudicated in `runs/<bundle>/<arm>/<k>/ADJUDICATION.md`, first line
  `VALID` or `FAILED`, then each flagged command verbatim with the reading and who made it, by a team member who has
  read no output of this study.

## 9. Run rules

- A run that fails for usage or infrastructure reasons (the session never produced a review: a usage limit, a crash,
  a network fault) is rerun unchanged (same staged files, brief and command), as often as needed. It is never dropped.
- A run that completes but fails a validity check (section 8) is rerun once, unchanged. A second failure leaves the
  run out.
- All runs finish before any analysis. `analyze.py` refuses if any run is missing or invalid; the study then has no
  verdict and is reported as incomplete, with the reason.

## 10. Disclosures

The study owner saw the outputs of step 2 of the refuted pool, the pilot's per-run counts and the tail of one pilot
audit. The other team member saw the pilot's counts and one call of one pilot run. Neither has seen any item of this
study read by a referee. The study is blind to these bundles, not to how the instrument behaved in the pilot, and the
v2 paragraph was written after reading SR's misses.

## 11. Limitation

One pinned instrument (one model, one effort, one engine) and no rater from another model family: a result here is
about this instrument only. The bases are generated mutants of the spec pipeline, not SR's hand-written statements.

## 12. Design problems (stated, not fixed)

1. **The study fails its power rule.** Joint power is 0.046 at the realised design (0.030 after Lean), far below
   0.80. P1 is not the problem (0.99); P2 is. The size rule rejects `t` (0.054 > 0.03), and `cp-runs`, which it
   picks, ignores the current arm and the clustering and bounds v2's whole rate, so a v2 rate of 0.08 already puts
   the bound near 0.15 with 66 trials. Even with no extra mismatches P2 holds only 63% of the time. The open question
   was whether to stop here; to change the P2 margin or method (for example a bound on the paired difference with a
   size check that a different method can pass); to drop the paired design for P2 and use more faithful negated
   items per base; or to widen the population (section 12.4).
   DECIDED 2026-12-17 (team): not run. Joint power 0.046/0.030 < 0.80; the grid (B<=20) shows growing the
   population alone does not reach 0.80. Reopening requires a new preregistration.
   For anyone reopening this: with this instrument's base rate of false flags (the pilot's v2 rate 0.08 on faithful
   negated statements against the 0.10 margin, where the dry run ends "P1 ONLY"), a 0.10 non-inferiority margin
   cannot be shown at any population we can build, so a reopen needs both more staged claim kinds and a P2 that
   passes a size check on the paired difference, fixed in a new preregistration before any referee run; the margin
   is not to be tuned until the power clears 0.80, since 0.10 encodes the false-flag cost we accept.
2. **Bundles are below the target size.** 6 bundles of 18 or 19 items (target 20 to 24), forced by godunov/drop_half
   having 3 bases. **UNDECIDED**: whether to keep the one-item-per-scheme rule or relax it. It stays UNDECIDED and is
   moot, because the study is not run (item 1).
3. **Unbalanced bundles.** N plants per bundle range from 2 to 6 and faithful negated items from 2 to 6, so the
   per-bundle rates have unequal precision; the sign test weights each bundle the same. It stays UNDECIDED and is
   moot, because the study is not run (item 1).
4. **A small population.** 22 representatives (about 16 after Lean) from 42 coarse keys. Most exclusions are by
   kind (60) and freshness (21). Exact-only excludes nothing (every base is REFUTED). tvd_under_cfl and
   local_max_principle_under_cfl have no representative, and monotone_under_cfl has 12 of 22. It stays UNDECIDED
   and is moot, because the study is not run (item 1).
5. **PDE is confounded with polarity.** Fillers are 61 advection and 5 Burgers; the negated items are 3 advection
   and 19 Burgers. Fillers are reused 1 to 3 times (28 eligible pairs for 66 slots). It stays UNDECIDED and is
   moot, because the study is not run (item 1).
6. **Lean may shrink the design.** After Lean the bundle count is recomputed; if it falls below 6, P1 cannot reject
   (power 0). **UNDECIDED**: the floor on surviving bases below which commit 2 stops. It stays UNDECIDED and is
   moot, because the study is not run (item 1).
7. **At the pilot's own rates, the dry run ends in P1 ONLY** (DRYRUN.md): v2's 2-in-25 pilot rate of new flags on
   true negated statements is already near the margin. It stays UNDECIDED and is moot, because the study is not run
   (item 1).
8. **Companions carry no `¬`**: 18 of 22 representatives have a `_sqrt` companion theorem, shown in the same item,
   and none of these is a refutation, so an N item and its faithful form differ only in the main theorem. It stays
   UNDECIDED and is moot, because the study is not run (item 1).

## 13. Choices made in writing this

- **Representatives are chosen after the exclusions**, so a coarse key whose hash-first base is excluded keeps
  another base. The other order also gives 22.
- **The physverify tree is recorded, not enforced**, because unrelated physverify commits move it; commit 2 reruns
  `--refresh` and stops if any statement text differs.
- **A `_sqrt` companion is rendered in the same item, as a second theorem**, as SR's items show it; the N plant
  changes only the main theorem.
- **Fillers are reused** (each pair at most once per bundle), since 28 eligible pairs cannot fill 66 slots.
- **`cp-runs` is the P2 method by rule**, not by choice: the rule (section 6) picked it on the simulated size before
  any run.
- **Staging names are neutral** (`~/office-persist/bcstage/<bundle>`), so no staged path shows a role or an arm, as
  in PILOT.md section 10.
- **Run order uses sha256 ranks**, not a pseudo-random generator, so it does not depend on a library version.
- **Operator label `none (hand-written)`** in the secondary tables means the base comes from a hand-written broken
  scheme (`scheme/broken-...`), not from a mutation operator; its statement is still the checker's.
- **The freshness rule matches on the scheme or its base scheme and on the normalised spec**, so a mutant of a
  scheme SR staged for the same claim is not fresh.
- **The single-base bundle scan** runs SR's `scan_bundle` on each base's two items alone, so a base that SR's scan
  would always reject is excluded by rule rather than at bundle time.
- **The planning failure rate of 25%** for Lean is a planning number for power only, not a prediction; section 2e's
  rule decides which bases stay.
