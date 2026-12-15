# Arm S PREREG draft: open points

Every place where the code or data did not match a task brief for `PREREG-S.md`, or where the draft makes a choice
a brief did not make. Nothing here was worked around silently. Since draft revision 2 (2026-12-15) each item is
marked **decided** (with the decision, now written into `PREREG-S.md`) or **open** (with why). The signers confirm
the open ones before signing. Draft revision 3 (2026-12-15) decides items 17-20 and adds clusters (item 17).
Draft revision 4 (2026-12-15) matches the text to harness v3 (main at `00d2cdc1`): it closes item 1, updates items 4,
13, 18 and 20, and adds items 23-27. Draft revision 5 (2026-12-15) writes in the team's decisions after harness v3b
(main at `77707a3e`): it closes items 23, 24 and 25, settles the two "for the signers to confirm" readings of items
20 and 23, and adds items 28 and 29.

**Blocking signature after revision 5** (details in the items): `writer-prompt.md`, `referee-prompt.md`, the referee
bundle builder, the scoring script and the layout of `runs/<run>/` (item 13); the referee bundles against the
per-run ids (item 28); who labels MISSING (item 29); what HARNESS_ERROR does to a scored run (item 26); C4's consistency and tvd paraphrases on
rank-2 units (item 27); and the harness tree sha and `select_pilot.py`'s sha confirmed in section 15 at the signing
commit, with every control rerun on that tree if it is not `77707a3e`'s (`8cdb3f93...`, PREREG section 8).

1. **Store-as-fresh (control C1): decided, recast; one check PENDING.** Revision 1 expected "MISMATCH on exactly the
   9 10.ii targets", which did not hold as stated (the 2 LMP units' store text is already fixed; the negated
   range-keyed refutations are not wrong). Decided: C1 uses the 2 LMP units' pre-fix text and is stated in the new
   outcomes (PREREG section 8). On the 108 units after item 17's dedup: MISMATCH weaker on 13 (the 11 VERIFIED
   range-keyed `lean_cert` units without a pole-only gap, and the 2 LMP pre-fix texts), OS-PROVED on 10 (REFUTED
   range-keyed, no pole), POLE-ONLY on 3 (u09, u18, the REFUTED wide-CFL Lax-Friedrichs positivity unit), MATCH on
   82 (in clusters, revision 3: 9, 8, 3 and 53 of the 73; PREREG section 8 gives each listed unit's cluster).
   Derived from the rules and `population.txt` before any run; the harness's run must agree unit by unit, and a
   disagreement blocks the writer run. **PENDING:** the harness's dry run (`harness/dryrun/d1_equiv.json`) is not on
   main at revision 2, so its unit-by-unit check against this list has not been made. (Context only: the harness's
   early count over its unfolded store keys, 15 weaker / 12 stronger / 96 match, is consistent with this list: the 13
   weaker plus the 2 domain-only pole units u09 and u18 give 15; the 10 OS-PROVED plus the REFUTED pole unit plus the
   folded superbee-wide-cfl copy give 12. Not checked unit by unit.) Revision 3: the harness's control runs reached
   main while revision 3 was written (`b5d5a2c0`); `harness/controls/COMPARE.md` there reports C1 counts 82 / 13 / 10
   / 3 (the same as this list) and "Agree: 108 of 108" against the harness's own rule-derived list. Revision 3 did
   not compare that list with PREREG section 8 unit by unit, so the item stays PENDING on that check only.
   **Closed in revision 4:** the v3 C1 run (`harness/controls-v3/c1_equiv.json`) gives PREREG section 8's list unit by
   unit, with its clusters and witnesses (lam = 0 everywhere, plus lam = -1/100 for u02, u20 and the LF root file);
   the 10 OS-PROVED were all proved in the batch, none by the store record [tested: `/tmp/w1435-c1check.py`, PREREG
   section 16]. Context only: `controls-v3/population_map.json` records the sha256 of revision 2's `population.txt`
   (`1083f63b...`), not revision 3's (`01a02ce3...`); the two differ only in the cluster column, which the map does
   not read, and the map's 108 input shas equal the current file's last-but-one column.
2. **`lmp_claim` stratum: decided (accepted as drafted).** 2 units, full run only, not in the pilot. sign_cover's
   other whole statements are excluded: the `_monotone3` gluing statements (the source of 10.ii's 4 monotone decoys)
   and `_positive_depth_all_n` (systems). What is lost: the population has no `monotone_under_cfl` VERIFIED statement
   (all 8 monotonicity units are refutations) and no system spec.
3. **System specs excluded (7 verdicts): decided (accepted).** The writer's input set quotes the scalar spec format
   only; systems would need another excerpt and the `Fin 2` state layout. Lost: see item 2.
4. **Control C3: decided, replaced.** The G1-enc mutants were on another layer (deep embedding). C3 is now a set of
   layer-matched mutants of this arm's references, planted by a written rule before any writer run: at least one per
   atom D, O, C, N, H, K, Q, a surface-only mutant (expected MATCH) and a pole-only mutant (expected POLE-ONLY),
   each with its expected outcome and direction (PREREG section 8). X has no mutant (the residual class). The
   harness owner builds them; the rule file's sha goes in section 15. Revision 4: PREREG section 8's table is now
   harness v3's 30 rows by key (`harness/c3.py`), pinned with the harness tree; v2's "put the pole back" row is
   dropped (the identity on a literal R2 reference); a BINDER-ORDER row is a placeholder until item 23's merge.
   Revision 5: the placeholder is replaced by harness v3b's rows B1-B4 (34 rows; 34 of 34 as expected at N and 2N).
5. **(ii) compares terms, not truth: decided (kept).** It is what makes the test schematic: the predicate is left
   uninterpreted, so the test holds whatever it means, which is the referee rule's "without unfolding the update".
   The criterion itself is now pointwise implication, fresh => reference, not equivalence (PREREG section 7), because
   the referees' match rule is implication (`PREREG-10ii.md` l.48-52). Cost kept: harmless reformulations of the
   body (another but equivalent predicate form) go to STRUCTURE_DIFFERS and then to the reads.
6. **The task line names the conclusion's predicate: decided (accepted).** Stated cost, in PREREG sections 5 and 9:
   K errors (wrong predicate) are partly instructed away, so K is not measured fairly.
7. **Referee brief: decided, edited minimally.** "The checker wrote" is replaced by wording that says a writer,
   given the spec and the claim, wrote the statement; `MonotoneVec` and the entropy inequality `0 ≤ Q` are added to
   the predicate list. The match rule stays verbatim. PREREG section 10 shows the exact diff against 10.ii's
   `prompt.md`; the new file `referee-prompt.md` is written before signature and gets its own sha in section 15.
8. **ELAB_FAIL / MISSING stop rule: decided (accepted).** More than half of the pilot ELAB_FAIL or MISSING: report
   and redesign.
9. **Positivity read-back (c): decided, removed.** `lean_readback.py` parses only the template shape and requires
   `0 < lam` (`lean_readback.py:89`), so it can only give MISMATCH, never confirm a faithful statement. UNDECIDED now
   goes straight to the reads (d).
10. **`python3 select_pilot.py` fails** (`ModuleNotFoundError: numpy`): decided: run it as `uv run python ...`; two
    runs give byte-identical files.
11. **The pilot's targets: decided (accepted).** Revision 1's draw had 4 targets (the tvd_harten fill took u01).
    After item 17's dedup the draw changed in three units: it has 3 10.ii targets by unit id (u07, u13, u19), and the
    tvd_harten fill now takes `schemes/limiters/advection-minmod.json`, whose store text is u01's. So 4 of the 10
    still carry the template's `0 < lam`, as before.
12. **Units are claim verdicts, not check results: decided (accepted).**
13. **Open: not yet written, needed before signature** (PREREG section 15): `writer-prompt.md`; the writer stager
    (with its per-unit input hash, item 17) and the referee bundle builder; `referee-prompt.md` (item 7); the harness
    (`harness/`, worker w1421: normal form, both batteries, pole rule, OS batch, witness search and its point budget);
    the C3 rule file and mutants (item 4); the 7 C4 paraphrases (item 21); the extracted C5 texts; the scoring
    script (per-unit and per-cluster rates with both intervals, item 17). Their sha256 go in
    the fixed-inputs table. Open because they do not exist yet.
    **Revision 4 status:** the harness (v3, with the stager, the C3 rule file and mutants, the 7 C4 paraphrases and the
    C5 texts) is on main and is pinned by its tree sha at signature (PREREG section 15). Still not written:
    `writer-prompt.md`, `referee-prompt.md`, the referee bundle builder, the scoring script, and the layout of
    `fresh-writer/runs/<run>/` (which staged files, maps and outputs are committed there; it must stay outside
    `harness/`). **Revision 5:** unchanged; the harness is now v3b (`77707a3e`, tree `8cdb3f93...`, with the
    BINDER-ORDER guard). The scoring script must map the harness label BINDER-ORDER to MATCH (flagged) and keep the
    narrowed quantifier branch's read labels out of k and n (PREREG sections 7, 11).
14. **Referee bundles are split: decided (accepted).** 108 units need about four bundles per referee (10.ii: 29
    units, about 258 KB, limit 300 KB). Each referee run sees a part of the units; the report states this context
    difference from 10.ii.
15. **Second writer's settings: decided (accepted):** `claude-opus-5-5`, effort `high`.
16. **Readers: decided (accepted):** "reader A and reader B, the two signers".
17. **Dedup by writer input, 108 units: decided (revision 3).** Keep the writer-input rule (fold by the sha256 of the
    staged spec bytes plus the task line without its id column): 108 units, no narrower input rule. The writer sees
    different bytes, and fields such as `named_claims` can steer it; narrowing the key after seeing the count would
    be a forking path. Background (revision 2): the brief for revision 2 expected 73 -> 74 (only u13 /
    `schemes/advection-upwind.json` split); checked, the three shared-file folds (u20, u19, u01 with their spec
    files) do not stay, since `sign_cover.unit_specs` gives a benchmark entry the benchmark's own `named_claims` (and,
    for `benchmark/outside`, its own spec copy), and conservation and consistency statements shared by different
    spec files (SSP variants, `broken-...` twins) split too. Of 107 scalar units before folding, the input rule makes
    106 groups (sha fold: 71); with the 2 `lmp_claim` units, 108. **Correlation, decided:** near-duplicate units are
    correlated, so every headline rate is reported per unit AND per cluster, with the cluster-level interval as the
    headline interval (PREREG sections 3, 10-13):
    - cluster = the units whose store statement at the pin has the same sha (revision 1's fold; each `lmp_claim`
      unit its own); written by `select_pilot.py` as the last column of `population.txt` (no separate file).
      Derived: **73 clusters** (positivity 11, conservation 22, consistency 22, tvd_harten 3, refutation 13,
      `lmp_claim` 2; sizes 50 x 1, 18 x 2, 1 x 3, 1 x 4, 3 x 5);
    - cluster rate over a unit set S: each cluster meeting S has weight 1, its score the mean of its units' outcomes
      in S; not "the cluster counts if any unit is caught / mismatches", which grows with cluster size;
    - headline interval: cluster bootstrap, B = 10000, SEED_B `P2 arm S cluster bootstrap, 2026-12-15`, percentile
      95% (the draw rule is written out in PREREG section 11, sha256-based like the rank, so no library RNG is
      involved); the per-unit k/n with its exact Clopper-Pearson interval stays, labelled as per unit and not
      accounting for correlation;
    - two precisions the brief did not spell out, written in the draft for the signers to confirm: (a) with no event
      in S the bootstrap interval is [0, 0], so the headline interval is then the one-sided exact bound on the
      cluster count, 1 - 0.05^(1/m), which also bounds the cluster rate (argued in section 11); symmetrically for
      all events; (b) clusters are per stratum, so an "in all" rate still treats one spec's units in different strata
      as independent; this is stated as a limit, not removed.
    **Discrepancy with the brief (pilot):** the brief expected the pilot's `0 < lam` template texts to be "4 of 10
    units, 3 clusters", since `schemes/limiters/advection-minmod.json` and u01 share one store statement. They do
    (cl56), but u01 is not in the pilot: the 4 template-text pilot units (u07, u13, the minmod spec file, u19) are in
    4 clusters (cl04, cl05, cl56, cl57), and the 10 pilot units are in 10 clusters [tested:
    `select_pilot.py --counts`, `/tmp/w1428-clusters.py`]. The draft says "4 of 10 units, 4 clusters".
18. **The pole rule covers domain inclusions: decided (revision 3, as drafted).** The rule agreed with the harness
    owner names the body's differing leaf pairs; the store's own lam_pole texts (u09, u18, the REFUTED wide-CFL LF
    positivity unit) differ from their references only in the domain (`0 < lam` against `0 ≤ lam`), so failing domain
    inclusions are retried under `lam ≠ 0` as well. Agreed: the harness owner's derivation already treats u09 and u18
    that way. (PREREG section 7 (a), referenced from R5.) Revision 4: the rule is now worded as the harness implements
    it: `pole_incA`, `pole_incB`, `pole_eq` (with `lam ≠ 0` on both sides) proved, at least one witness accepted, every
    accepted witness at lam = 0; for a pole unit that is not POLE-ONLY the lam = 0 witnesses are set aside. The
    "retry each failing obligation" wording is gone; eligibility (`divides_by_lam`) is unchanged.
19. **OS-UNDECIDED in the reads: decided (revision 3, as drafted, with one addition).** Each reader labels an
    OS-UNDECIDED unit OS-PROVED or OS-FALSE by reading, with the reason; a disagreement is AMBIGUOUS. Prover-decided
    OS-FALSE counts as a writer error (in k, shown split from MISMATCH), since it gets a taxonomy atom; it is never
    referee-scored. Addition: a unit the readers label by reading is reported as "read, not proved" (final labels
    `OS-PROVED (read)` / `OS-FALSE (read)`, own columns) and never merged into the prover-decided counts. How the
    draft applies "never merged": the "(read)" labels are in neither k nor n_s nor a referee-scored set; each
    referee's verdict on them is listed with the unscored labels (PREREG sections 7, 10, 11, 13). The signers confirm
    this reading (the alternative, counting them in k / n with a split, would merge them into the rates).
20. **The quantifier direction: decided (revision 3).** Wording, now in PREREG section 7 step 2: "the quantifier
    direction is a ∀ -> ∃ weakening (reference universal, fresh existential, same literal); ∃ -> ∀ (fresh universal
    against an existential reference) is a strengthening on a nonempty domain and goes through OVERSTRONG, decided by
    the prover, atom Q". C3's Q rows now match: Q1, negation moved inside (`¬ ∀ A → P` -> `∀ A → ¬ P`), false at
    lam = 0, expected OVERSTRONG, OS-FALSE, atom Q; Q2, `∀ lam -> ∃ lam` on u13's reference, expected MISMATCH,
    quantifier. Atom Q (section 9) names both. One edge the wording leaves open, filled in the draft for the signers to
    confirm: a fresh universal whose domain shares no point (with equal terms) with the existential reference's does
    not imply it; revision 2 called that MISMATCH quantifier; the draft now calls it MISMATCH, direction incomparable,
    since the quantifier direction is ∀ -> ∃ only.
    **Revision 4 (decided by the team):** that edge is narrowed to what the harness does. The "Lean proves no common
    point exists -> MISMATCH" branch is not implemented and is dropped; a fresh universal against an existential
    reference with no common point found (or none accepted) is UNDECIDED, goes to the reads, and is unscored for the
    referees; implementing the nonexistence proof later is a dated amendment before any scored run. "Incomparable" is
    the harness's rule only (domain witnesses both ways, same quantifier). Reach: the 26 REFUTED units (all the
    existential references; 22 clusters; 2 pilot units); in C1 and C2 no unit entered the branch, so the change
    touches 0 units there (in all controls only C3's Q1, common point lam = 0, OS-FALSE either way). Also decided: the
    quantifier pair shares one state and "different" is different up to sign. **Revision 5 (decided by the team):**
    the reads' label of such a unit is unscored on the writer side as well as for the referees (in neither k nor n_s),
    reported in a column of its own, as read, not proved.
21. **C4 has 7 paraphrases, not 5: decided.** The requirement of one refutation paraphrase per negation form
    (`¬ ∀`, `∃ ... ¬`, a concrete instance) adds two to the five per-stratum ones; the concrete instance is expected
    OS-PROVED, the others MATCH.
22. **C5 added: decided.** The 2 LMP statements of `tools/sign_cover.py`: pre-fix texts MISMATCH weaker (witness
    lam = 0), fixed texts MATCH; blocking.
23. **Binder order: decided (revision 4); closed in revision 5 (the check is on main).** Parameters are matched by position (revision 3's "reordering allowed among adjacent binders" was never
    implemented and is dropped). A pure reorder cannot give a false MATCH but can give STRUCTURE_DIFFERS or a false
    MISMATCH; mixed-type reorders are STRUCTURE_DIFFERS already (`fbt`). Guard: for a MISMATCH unit whose reference
    has k ≥ 2 parameters, `incA`, `incB`, `eqA` are restated for every non-identity permutation of the fresh
    parameters; if one makes all three hold in Lean, the unit is BINDER-ORDER, reported with the permutation and
    excluded from the MISMATCH rate (PREREG sections 7, 8, 10, 11, 13). Counts [tested, `tools/quantifier_reach.py`
    since revision 5]: 10
    of the 129 reference records have k ≥ 2 (7 with k = 2, the shallow-water `lam g` records, none in the population;
    3 with k = 3, the entropy refutations `lam uL uR`), the count the decision was made on; in the 108-unit population only those 3
    (cl60, cl64, cl70; cl60 in the pilot), so here only a `uL`/`uR`-type swap can occur. A separate worker is adding
    the check; at `00d2cdc1` it is not in the harness, and C3 has a placeholder row.
    **Revision 5, closed.** The check is on main: code and tests in `af4d3301` (`equiv.plan` / `equiv.outcome`; five
    `test_binder_order_*` tests in `test_harness.py`), C3 rows B1-B4 with their expected labels in `92546667`
    (before any v3b run), the runs in `882bcef6`, NOTES in `77707a3e`; all four are ancestors of main. C3: 34 rows, 34
    of 34 as expected at N and 2N; B2 -> BINDER-ORDER σ [0, 2, 1]; B4 -> MISMATCH terms differ; B1, B3 -> UNDECIDED
    (shallow water, out of the population; no witness, so no base MISMATCH), B1's σ [1, 0] nonetheless proving all
    three in Lean; C1, C2, C4, C5, D1 unchanged unit by unit at N and 2N; `controls-v3b/COMPARE.md` sha256
    `6152d166...8439553` (each checked from the files). **Scoring decided by the team:**
    BINDER-ORDER is scored as MATCH, flagged (writer and referee side), replacing revision 4's "excluded"; the
    harness label stays BINDER-ORDER and the scorer maps it. The guard's limits are now in PREREG section 7 step 2
    (only a step-3 MISMATCH can become BINDER-ORDER; a permuted, otherwise equal UNDECIDED stays UNDECIDED, as B1;
    reach 3 of 108). One point of the decision's reason did not hold in the files and is reported, not changed: it
    said positional MATCH already trusts the same Python rename; in the harness `fnf` checks F against the
    positionally fitted normal form in Lean (NOTES v3 (d)), while for σ there is no `F ↔ NF_σ` obligation (NOTES v3b,
    "What it does not cover"). So BINDER-ORDER adds one trusted step (the σ rename, sound by `forall_comm` /
    `exists_comm` on one block of real parameters), which PREREG section 7 now names.
24. **`select_pilot.py` refuses at `00d2cdc1`: closed in revision 5.** Its pin check (`git diff --quiet 0974ca76 -- <pinned paths>`)
    fails because a later commit on main (`aa12f986`) edited `benchmark/differential/fix1/PARTIAL_DOMAIN.md` and
    `partial_domain.json`, which are under the pinned `benchmark/` but which it does not read the units from. With
    those two files checked out at the pin (in the worktree only, restored after), it reproduced `population.txt` and
    `pilot-units.txt` byte for byte (PREREG section 16). Every further commit under the pinned paths will do the same.
    For the owner of `select_pilot.py` to decide before signature: narrow `PINNED_PATHS` to what it reads, or pin the
    contents it reads by sha256 instead of by git diff, or keep the refusal and document the checkout.
    **Revision 5 (decided by the team):** the two files are excluded by name (`PINNED_EXCLUDE`, git pathspecs
    `:(exclude)benchmark/differential/fix1/PARTIAL_DOMAIN.md` and `:(exclude)...partial_domain.json`, with a dated
    comment); the pin `0974ca76` and the broad `benchmark` pin are unchanged, and future exclusions are named one by
    one. Nothing `select_pilot.py`, `harness/`, `tools/sign_cover.py` or `physverify/` reads uses the two files (grep:
    no read; the only hits are the function names `partial_domain*` in `physverify/schemes/__init__.py` and a comment
    in `physverify/limits.py` about another file). On main it ran without refusing and left `population.txt`
    (`01a02ce3...`) and `pilot-units.txt` (`83148562...`) byte-identical; with another file of the same folder changed
    it still refuses. New blob `b5c71906...`, sha256 `822f3144...` (PREREG sections 3, 15, 16).
25. **The stager against PREREG section 5: closed in revision 5.** Not covered by the revision-4 decisions; the text
    of section 5 is unchanged and flags it. `harness/stage_writer.py` writes `tasks.md` (section 5: `units.md`),
    uses ids `w01`, `w02`, ... in a seeded shuffle (section 4: tags `p01`.. / `s01`.. in a sha256 order), and asks
    for `statements.json` with the statement as a term plus `notes` (section 5: `/work/statements.lean` with `theorem
    <tag> : ... := by sorry`). The task-line columns, the input key, the staged spec bytes and the excerpts agree. One
    of the two must move; the output format also decides what `equiv.py` reads.
    **Revision 5 (decided by the team):** the text follows the stager, checked against its code: task file `tasks.md`
    (`plan`), ids `w01`, `w02`, ... from `random.Random(20261215).shuffle` of the run's sorted unit keys
    (`neutral_ids`), output `statements.json` per `schema.md` (`OUTPUT`, `SCHEMA`), which is what `equiv.py
    --statements ... --ids <stage manifest>` reads. Why the `w` ids: `p01` / `s01` tags would tell the writer (and a
    referee) which units are pilot units. The sha256 order of revision 4's tags now only splits a phase into writer
    runs (PREREG sections 4-5). Consequence left open: item 28.
26. **HARNESS_ERROR in a scored run: open.** The harness labels a unit HARNESS_ERROR when an obligation and a
    witness against it are both accepted, when `os_prove` and `os_refute` are both proved, or when `rnf` fails (0 in
    every control run). The draft does not say what it does to a scored run (block the run until fixed, or report
    the unit and leave it out). PREREG section 7 calls it a harness fault, never a final label.
27. **C4's consistency and tvd paraphrases are not of the rank-1 units: open.** PREREG section 8 says each C4
    paraphrase is of its stratum's rank-1 unit in `population.txt`. Harness v3's P-cst is of
    `schemes/limiters/burgers-muscl-minmod-rusanov.json` (consistency rank 2; rank 1 is
    `schemes/broken-advection-lax-wendroff-monotone.json`) and P-tvd of u19 (tvd_harten rank 2; rank 1 is
    `schemes/limiters/advection-minmod.json`); positivity (u09), conservation and refutation are rank 1. Either the
    text names these units, or the two paraphrases are rewritten on the rank-1 units and C4 rerun.
28. **Referee bundles against the per-run writer ids: open (revision 5), SIGNING BLOCKER with item 13.** Since
    revision 5 the writer's ids are the stager's, and each writer run is staged by its own call, so the ids start again
    at `w01` in every run (PREREG section 4). A referee bundle that held units of two writer runs would then hold one
    id twice. The referee bundle builder (not yet written, item 13) must either keep each bundle to the units of one
    writer run (at most 25 units, within 10.ii's 300 KB if its 29 units took about 258 KB) or give the referees ids of
    its own; PREREG section 10 then names which. Not decided by the team; found while writing item 25 in.
29. **MISSING is not produced by the harness: open (revision 5), for the scoring script (item 13).** `equiv.py`'s
    `load_statements` scores the ids present in `statements.json`; an id of the stage manifest with no entry there gets
    no unit record at all (no `MISSING` anywhere under `harness/`, by grep). PREREG section 5 counts such a unit as
    MISSING; so the scoring script must compare the manifest's ids with the statements and label the absent ones
    MISSING, or the harness must. Found while checking item 25 against the code.
