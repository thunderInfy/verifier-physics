# Arm S PREREG draft: open points

Every place where the code or data did not match a task brief for `PREREG-S.md`, or where the draft makes a choice
a brief did not make. Nothing here was worked around silently. Since draft revision 2 (2026-12-15) each item is
marked **decided** (with the decision, now written into `PREREG-S.md`) or **open** (with why). The signers confirm
the open ones before signing. Draft revision 3 (2026-12-15) decides items 17-20 and adds clusters (item 17).
Draft revision 4 (2026-12-15) matches the text to harness v3 (main at `00d2cdc1`): it closes item 1, updates items 4,
13, 18 and 20, and adds items 23-27. Draft revision 5 (2026-12-15) writes in the team's decisions after harness v3b
(main at `77707a3e`): it closes items 23, 24 and 25, settles the two "for the signers to confirm" readings of items
20 and 23, and adds items 28 and 29. Draft revision 6 (2026-12-15) writes the writer brief (`writer-prompt.md`, item
13), closes items 26, 27, 28 and 29 with the team's decisions, and adds item 30 (the BINDER-ORDER rule's `perm_σ`).
Draft revision 7 (2026-12-15) matches the text to harness v3c, `harness/score.py` and `harness/referee_bundles.py`,
closes items 13 and 30, and adds item 31 (what revision 7 found). Draft revision 8 (2026-12-15) writes in the team's
decisions on item 31 and closes it. PREREG-S was signed at revision 8 (AGREED, 2026-12-15). Pilot 1 then fired the
stop rule (d); revision 9 (2026-12-15) is the redesign and adds item 32; its final text closes item 32's points
(a)-(f) after the harness follow-up A''. PREREG-S was signed at revision 9 (AGREED, 2026-12-15).

**Blocking signature of revision 9:** nothing. PREREG-S is AGREED at revision 9 (signed 2026-12-15; its header). The
one blocker listed before signing is done:
- **both signatures**: done, with the fixed inputs of the PREREG-S header and section 15 recomputed at the signing
  commit and equal to the text's (harness tree `fe646385...`, `writer-prompt.md`, `referee-prompt.md`, the staged
  `schema.md`, the staged `common/functions.md`, `select_pilot.py`, `tools/select_pilot2.py`, `tools/unit_keys.py`,
  `tools/pilot1_clusters.py`, `population.txt`, `pilot-units.txt`, `pilot2-units.txt`, `signing-rev9/RESULT.md`,
  `signing-rev9/controls/COMPARE.md`, `signing-rev9/A2.md`); and pilot 2 staged twice at that tree, stage manifest
  and staged tree byte-identical, yes (`signing-rev9/STAGING.md`, PREREG sections 8 and 15).

Main's id of the revision 9 signing commit is added here by the team after the merge, as for revision 8 (below).

**Blocking signature of revision 9 before signing** (history; done at signing, above): only both signatures; the
harness, its control rerun with 0 HARNESS_ERROR and every expected label (`signing-rev9/RESULT.md`), SEED2 and the
pilot-2 draw (PREREG section 4), the leak check of the new writer input (`writer-prompt-check.md`, "Revision 9"), the
harness follow-up A'' (`signing-rev9/A2.md`), the leak check of the new referee line and the final text were done,
and every point (a)-(f) of item 32 was closed (2026-12-15, final text).

**Blocking signature of revision 8** (history): nothing. PREREG-S is AGREED at revision 8 (signed 2026-12-15; its
header). Both blockers listed after revision 8 are done:
- **the signing-time control rerun**: done. Every control (C1-C5, D1) rerun on the harness tree pinned at signing
  (`c1b16b51...`), at N and 2N: every expected label obtained (C1 108/108, C2 108/108, C3 34/34, C4 7/7, C5 4/4, D1
  123/123), 0 HARNESS_ERROR, 0 changes against v3c (`signing/controls/COMPARE.md`); the pilot staged twice, stage
  manifest and staged tree byte-identical, yes (`signing/STAGING.md`);
- **the signatures**: done, with the fixed inputs confirmed at the signing commit (PREREG header and section 15:
  harness tree `c1b16b51...`, `select_pilot.py`, `writer-prompt.md`, `referee-prompt.md`, the staged `schema.md`,
  `population.txt`, `pilot-units.txt`, `signing/STAGING.md`); the readings marked "for the signers to confirm" in
  items 17, 19, 26 and 29 are signed as PREREG-S states them.

The signing also wrote in one gap the rerun found: how `pilot-units.txt` rows become the stager's `--units` keys
(PREREG section 4, `tools/unit_keys.py`).

**The signed commit (2026-12-15).** PREREG-S was signed on main at `1eb8d79755a32c0b5f0c48c43bb1fe0c816c9f4a`
(fast-forward, no rewrite; CI run 49527356786 passed on it). The PREREG-S header says the team adds main's commit id
after the merge; it is carried here, not in `PREREG-S.md`, because `PREREG-S.md`'s sha256 is the first of the five
pilot-units-check values (section 12), so editing it after the pilot commit would make the pilot exploratory. The
pilot writer run was staged from that commit on 2026-12-15 (run `s1`, stage manifest `06c5a7d8...`, staged-tree digest
`712705b5...`, both equal to `signing/STAGING.md`); its files are in `runs/pilot/writer/s1/`.

**The signed commit of revision 9 (2026-12-15).** PREREG-S was signed at revision 9 on main at
`b6ad12745e282ce82082a1af47907e2a77391fe2` (fast-forward; CI run 49605835138 passed on its gate). As for revision 8,
main's id is carried here, not in `PREREG-S.md`, whose sha256 is the first of the five pilot-units-check values
(section 12). Pilot 2's writer run was staged from main `a6a629247016fc36dab4c0c534f2dd545b7d9ab0` on 2026-12-15 (the
next commit, which changes only `OPEN.md`; run `s2`, stage manifest `0ac19c94...`, staged-tree digest `e256e1c2...`,
both equal to `signing-rev9/STAGING.md`); its files are in `runs/pilot2/writer/s2/`.

**Blocking signature after revision 8** (history; done at signing, above): the signing-time control rerun; the
signatures with the fixed inputs.

Nothing else found blocked signing: the harness, the scorer, the bundle builder, `referee-prompt.md` and the
`runs/<run>/` layout are on main (item 13), `perm_σ` is merged, tested and run (item 30), and item 31's points are
decided and written in (revision 8).

**Blocking signature after revision 7** (history; superseded by the list above): the signing-time control rerun;
the signatures with the fixed inputs (harness tree `83c26fab...` then); and item 31 for the team to decide.

**Blocking signature after revision 6** (history; superseded by the list above):
- item 13, the parts still not written: `referee-prompt.md`, the referee bundle builder (seeded shuffle and opaque
  ids, item 28), the scoring script (MISSING / EXTRA, coverage and the worst-case bound, item 29; HARNESS_ERROR
  handling, item 26; BINDER-ORDER mapped to MATCH) and the layout of `runs/<run>/`;
- item 30: `perm_σ` merged in the harness with its test, C3 rerun (B2 still BINDER-ORDER), the harness tree sha in
  PREREG section 15 updated;
- every control rerun on the harness tree pinned at signing (it will not be `77707a3e`'s `8cdb3f93...` once item 30
  lands), with 0 HARNESS_ERROR (item 26 (ii)); the harness tree sha and `select_pilot.py`'s sha confirmed in section
  15 at the signing commit;
- `writer-prompt.md`'s sha256 (`ee86f486...`, written in revision 6) confirmed at signing, and the one sentence the
  leak check pointed at that is not in the brief but in the stager's `schema.md` ("Write the statement in the spec's
  own data: ...") looked at by the harness owner (`writer-prompt-check.md`; not changed here: `harness/` is out of
  this revision's scope).

1. **Store-as-fresh (control C1): decided, recast; closed in revision 4** (the one check once PENDING is done,
   below). Revision 1 expected "MISMATCH on exactly the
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
   the 10 OS-PROVED were all proved in the batch, none by the store record [tested: `tools/c1_check.py`, PREREG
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
13. **Closed in revision 7: every part written and on main** (was "Open: not yet written, needed before signature";
    PREREG section 15): `writer-prompt.md`; the writer stager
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
    **Revision 6:** `writer-prompt.md` is written (PREREG section 5; sha256 `ee86f486...` in section 15; its checks in
    `writer-prompt-check.md`). Still not written: `referee-prompt.md`, the referee bundle builder (now with item 28's
    seeded shuffle, opaque ids and the id map under `runs/`), the scoring script (now also items 26 and 29) and the
    layout of `runs/<run>/`.
    **Closed in revision 7.** Every part is on main: `referee-prompt.md` (sha256 `55c85676...`, written by
    `referee_bundles.py --prompt`), the bundle builder `harness/referee_bundles.py` (item 28: SEED_R order, opaque
    `s`/`r` ids, the map `runs/<run>/bundle-map.json`), the scoring script `harness/score.py` (items 26 and 29,
    BINDER-ORDER mapped to MATCH, the narrowed branch outside k and n, the referee sensitivity rows), both tested in
    `harness/test_scoring.py` and pinned by the harness tree sha, and the layout of `runs/<run>/` (proposed in
    `harness/SCORING.md`, now in PREREG section 15 with what is committed when). The folder `runs/` itself does not
    exist yet: the first scored run creates it, as the layout says.
14. **Referee bundles are split: decided (accepted).** 108 units need about four bundles per referee (10.ii: 29
    units, about 258 KB, limit 300 KB). Each referee run sees a part of the units; the report states this context
    difference from 10.ii. **Revision 7:** measured with the builder, 3 bundles for the 108 units with C1's statements
    (50, 39, 19 units; `tools/bundle_sizes.py`, PREREG section 10 (g)); a fresh writer's statements will give other
    sizes.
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
    `select_pilot.py --counts`, `tools/cluster_ids.py`]. The draft says "4 of 10 units, 4 clusters".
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
26. **HARNESS_ERROR in a scored run: closed in revision 6.** The harness labels a unit HARNESS_ERROR when an
    obligation and a witness against it are both accepted, when `os_prove` and `os_refute` are both proved, or when
    `rnf` fails (0 in every control run). Revision 5 did not say what it does to a scored run.
    **Revision 6 (decided by the team), PREREG sections 7, 11, 12:** HARNESS_ERROR means the harness contradicted
    itself. (i) Never scored, neither MATCH nor not-MATCH; listed unit by unit with its obligations; counted beside n.
    (ii) Any HARNESS_ERROR in a control at signing blocks signing; the v3b control outputs have none (`grep -rl
    HARNESS_ERROR harness/controls-v3b/`: no file of 45). (iii) More than 2 of the 108 population units HARNESS_ERROR
    in the writer's statements: the primary number is not reported until a dated amendment fixes the harness; the
    frozen statements are then rescored and both scorings reported; writer outputs are never regenerated for this.
    (iv) An `rnf` failure on a real run means the harness or toolchain moved (rnf depends only on the reference, and
    the controls proved it): a tree-pin violation, not a unit result. Wording note: the decision said "if a writer
    run gives more than 2 of the 108 population units"; since one writer run holds at most 25 units and the threshold
    is out of 108, the text counts over the writer's statements of the arm, all runs together. The signers confirm
    or change that reading.
27. **C4's consistency and tvd paraphrases are not of the rank-1 units: closed in revision 6.** PREREG section 8 said each C4
    paraphrase is of its stratum's rank-1 unit in `population.txt`. Harness v3's P-cst is of
    `schemes/limiters/burgers-muscl-minmod-rusanov.json` (consistency rank 2; rank 1 is
    `schemes/broken-advection-lax-wendroff-monotone.json`) and P-tvd of u19 (tvd_harten rank 2; rank 1 is
    `schemes/limiters/advection-minmod.json`); positivity (u09), conservation and refutation are rank 1. Either the
    text names these units, or the two paraphrases are rewritten on the rank-1 units and C4 rerun.
    **Revision 6 (decided by the team):** the text names the units C4 uses (`harness/c4.py`'s `POS1` ... `REF1`, the
    same keys in `controls-v3b/c4_paraphrases.json`) and no longer calls them rank 1; P-cst and P-tvd are rank 2 in
    `population.txt` column 3. Neither `harness/NOTES.md` nor `c4.py` gives a reason for not using the rank-1 units,
    and `c4.py`'s item names still say "rank 1" for all seven items (a label only; not changed, `harness/` is out of
    scope). A control's unit choice does not touch the scored run (PREREG section 8).
28. **Referee bundles against the per-run writer ids: closed in revision 6 (the builder stays in item 13).** Since
    revision 5 the writer's ids are the stager's, and each writer run is staged by its own call, so the ids start again
    at `w01` in every run (PREREG section 4). A referee bundle that held units of two writer runs would then hold one
    id twice. The referee bundle builder (not yet written, item 13) must either keep each bundle to the units of one
    writer run (at most 25 units, within 10.ii's 300 KB if its 29 units took about 258 KB) or give the referees ids of
    its own; PREREG section 10 then names which. Not decided by the team; found while writing item 25 in.
    **Revision 6 (decided by the team), PREREG sections 4, 10, 15:** the bundle builder gives each bundle opaque ids
    from a seeded shuffle (the seed in the bundle manifest); the map (bundle id -> writer run, writer id, unit keys)
    is kept outside the bundle, committed under `fresh-writer/runs/`, and scoring goes through it. Bundles may then
    hold units of several writer runs; "split into bundles in run order" is replaced by the builder's shuffled
    order. Why: an id like `r<run>-w<nn>` would tell a referee the run and position of a statement.
29. **MISSING is not produced by the harness: closed in revision 6 (the scoring script stays in item 13).** `equiv.py`'s
    `load_statements` scores the ids present in `statements.json`; an id of the stage manifest with no entry there gets
    no unit record at all (no `MISSING` anywhere under `harness/`, by grep). PREREG section 5 counts such a unit as
    MISSING; so the scoring script must compare the manifest's ids with the statements and label the absent ones
    MISSING, or the harness must. Found while checking item 25 against the code.
    **Revision 6 (decided by the team), PREREG sections 5, 11, 12:** the scoring script labels MISSING every staged id
    (the stage manifest's `ids`) with no entry in `statements.json` or an empty / whitespace-only statement; an id in
    `statements.json` that was never staged is EXTRA: logged, never scored. MISSING is handled exactly as ELAB_FAIL:
    outside n, listed, counted toward section 12's stop rule. Every writer rate is printed with its coverage (n /
    staged units), its ELAB_FAIL, MISSING and HARNESS_ERROR counts, and a worst-case bound (k + n_skip) / (n + n_skip),
    n_skip = MISSING + ELAB_FAIL (every skip counted as an error). Two choices of the text, for the signers: the
    decision called the skips m; the text says n_skip, because m is the number of clusters in section 11; and a
    MISSING id makes every unit key of its group (`duplicates`) MISSING, as one statement scores the whole group.
30. **BINDER-ORDER needs a Lean-checked permutation (`perm_σ`): open (revision 6), SIGNING BLOCKER.** Revision 5's
    reason for scoring BINDER-ORDER as MATCH said the only added trust was the Python rename by σ, the same one
    positional MATCH trusts. That was wrong: `fnf` checks the positional rename in Lean, and nothing checked the
    permutation. **Decided by the team, PREREG section 7:** BINDER-ORDER iff some non-identity permutation σ of the
    fresh parameters makes `perm_σ` (the normal form is equivalent in Lean to its σ-permuted form), `incA_σ`,
    `incB_σ` and `eqA_σ` hold in Lean; with `fnf` and `rnf` they prove F ↔ R in Lean, so no trust is added beyond
    positional MATCH's. Blocks signing until: the `perm_σ` check is merged in the harness with its test, C3 is rerun
    (B2 still BINDER-ORDER), and the harness tree sha in PREREG section 15 is updated (another worker is adding the
    check to `harness/`).
    **Closed in revision 7; all three hold.** (1) Merged with its test: `perm_σ` = `NF_typed ↔ NF_sigma` is stated in
    `harness/equiv.py` (`perm_items`) and closed by the fixed `structure.perm_proof` (`first | exact <term from σ, k
    and the quantifier> | (constructor <;> intro h <;> aesop)`); a σ needs all four of `perm_σ`, `incA_σ`, `incB_σ`,
    `eqA_σ`, and three without `perm_σ` stays MISMATCH with `binder_order_blocked` (`equiv.binder_order`); tests
    `test_perm_sigma_entropy_swap`, `test_perm_term_follows_sigma`, `test_perm_sigma_k2_forall_and_exists`,
    `test_perm_sigma_not_planned_for_k1` (`harness/test_harness.py`). (2) C3 rerun: B2 is BINDER-ORDER with σ [0, 2,
    1] at N and 2N (`controls-v3c/c3_equiv*.json`); `perm_σ` proved on 63 of 63 planned σ at N and at 2N, 0 outcome
    changes against v3b, every control as `controls-v3c/EXPECTED.md` (written before the runs); COMPARE.md sha256
    `c7fcff6a...24881`. (3) The harness tree sha in PREREG section 15 is updated (`83c26fab...`, after this revision's
    NOTES id remap; re-taken at signing). The planned simp-only fallback proved 0 of 23 in the pre-run development
    check and was replaced by `aesop` (23 of 23); Lean does not report which branch of `first` closed a goal, which
    does not matter for soundness (PREREG section 7).
31. **Found in revision 7, for the team (none changes code; none was edited here): closed in revision 8.**
    - **Leak check run 3** (`writer-prompt-check.md`, on the v3c `schema.md`, sha256 `37d3d04d...8586`): Codex no
      longer quotes the replaced `schema.md` line. It quotes two sentences as "the closest relevant", which
      "indirectly encourage fidelity" and of which "neither explicitly instructs" anything on hypotheses or domains:
      `schema.md`'s "Use its definitions as they are; define nothing new." and the brief's "The two excerpts give the
      meaning of the spec fields and of the claim kinds." (family check row 10; section 5 requires the pointer to the
      excerpts). Run 1's sentence that was deleted was described in nearly the same words. Whether this is a steering
      sentence under that rule is a team decision. If the brief changes, its sha256 (PREREG section 15) moves and the
      leak check reruns.
    - **Stage-manifest commit timing:** the task brief for revision 7 said the stage manifest and map are committed
      before the writer runs; `harness/SCORING.md` copies the manifest into `runs/<run>/writer/<name>/` after the
      writer run. PREREG section 15 follows the file and says so. (A commit on main is public and the clean room
      shares the network, which argues for "after"; the manifest is deterministic from the unit keys and the seed.)
    - **`SCORING.md`'s choices not yet in PREREG** ("Choices made where PREREG-S or the brief left room"): 8, each
      bundle is staged in a folder named by its (opaque) bundle id, and the clean room shows that host path in the
      session prompt; 9, section 12's "more than half of the pilot's units get their label from (d)" is counted as the
      units routed to the reads (pending or read) plus AMBIGUOUS and OUR_BUG, over the staged units (PREREG section 12
      names AMBIGUOUS only), and "pilot units count in the full run only if no text changes" is printed as not
      checked; 10, the phase folder's name is not scanned for in the bundles. Choices 1-7 are now in PREREG sections
      7, 10, 11.
    - **Stale text under `harness/`, not edited (out of scope):** `SCORING.md` choice 1 still says section 10 cuts
      bundles "in run order" and its bundle paragraph that section 10 "conjectured about 4"; both are now replaced in
      PREREG section 10.

    **Closed in revision 8 (decided by the team), point by point:**
    - Leak check run 3 (PREREG section 5): the brief is kept unchanged. The quoted brief sentence is the pointer to
      the excerpts that section 5 requires; it says what the excerpts are and gives no instruction on hypotheses,
      domains or any section 9 family, and Codex's own answer says neither quoted sentence instructs anything on them.
      "Encourages fidelity" is not an error family. No rewrite, no rerun; `writer-prompt.md`'s sha256 stays
      (`ee86f486...`). `writer-prompt-check.md` records the decision under run 3.
    - Stage-manifest timing (PREREG section 15): committed after the writer run, as `SCORING.md` has it (the repo is
      public and the clean room shares the network). The signing-time control rerun stages the pilot twice and checks
      that the manifest and the staged tree are byte-identical; only the shas and the yes/no are committed, in
      `fresh-writer/signing/STAGING.md`. The "difference from the task brief" wording is removed.
    - `SCORING.md` choices 8-10 (PREREG sections 10 (h) and 12): 8 and 10 accepted (they can tell a referee the phase
      or a bundle id, neither tells it which statement is wrong); 9 written in, with the note that it counts more than
      section 12 named, so the rule fires sooner. "Pilot units count only if no text changes" is now a command both
      reviewers run at the full-run go/no-go: the sha256 of `PREREG-S.md`, `writer-prompt.md`, `referee-prompt.md`,
      the staged `schema.md` (`tools/schema_sha.py`) and the harness tree sha, at the pilot commit and at the
      full-run commit (PREREG section 12).
    - Stale `SCORING.md` lines: fixed (the one edit under `harness/`): the measured 3 bundles of PREREG section 10 (g),
      and the SEED_R-keyed order of section 10 (a). Harness tree sha after it: `c1b16b51...` (PREREG section 15).
32. **Revision 9: pilot 1's stop rule and the redesign (2026-12-15): closed in revision 9** (every point decided and
    written in, (1)-(9) and (a)-(f) below; PREREG-S signed at revision 9, 2026-12-15). Pilot 1 (run `s1`) gave MATCH 3,
    MISMATCH 1, UNDECIDED 2, STRUCTURE_DIFFERS 4: 6 of 10 routed, so stop rule (d) fired (PREREG section 12). The
    exploratory diagnostic (`runs/pilot/diagnostic/DIAGNOSTIC.md`) found every non-MATCH unit a comparator gap
    (ENCODING w04, w05, w06, w08, w10; DECIDER w01, w03), none a writer error. The harness side of the redesign is on
    main (`signing-rev9/RESULT.md`, harness tree `6a880e8e...`); the text is PREREG-S revision 9 (Amendment 1).
    **Closed in revision 9 (decided by the team; decision numbers as in PREREG's revision 9 entry):**
    - (1) N1 / N2 normalizers, certificate per instance, raw-route fallback, "a normalizer can change a unit's route,
      never manufacture a MATCH" (PREREG section 7 step 0).
    - (2) The two miss counters, escapes and fired-but-uncertified, in every pilot and full report (sections 7, 11,
      14; `score.py` `normalizer`).
    - (3) MINMAX_TAC in the equation battery, placed as RESULT.md records (EQ_SQRT when the reference prints
      `Real.sqrt`, else last); re-printing the references without `Real.sqrt` stays closed until after the full run.
    - (4) `common/functions.md` staged as a new writer input; the brief names it in one line (sha256 `1dd83932...`);
      the leak check rerun on both (`writer-prompt-check.md`, "Revision 9": no family steer; Codex run 4 quotes
      neither).
    - (5) LAM-CONVENTION split by Lean into LC-PROVED (faithful), LC-FALSE (error), LC-UNDECIDED (reads); the
      Conserves os_prove route as built; primary with LC-PROVED, sensitivity always, both in the abstract over 1/3;
      the forewarning (pilot 1's rescore 4/10); inspection of any non-conservation LC-PROVED (sections 7, 13, 14).
    - (6) Frozen before the draw at the harness tree `6a880e8e...`, with its control rerun (0 HARNESS_ERROR; one
      label change, C3 L1 -> LC-PROVED).
    - (7) Pilot 2: SEED2 and the selector's sha committed before the draw; `pilot2-units.txt` committed after;
      pilot 1 out of the primary for good; full-run primary the 88 (+ pilot 2's 10 if it counts); bounds for 88 and 98.
    - (8) **`tools/unit_keys.py` KeyError: closed.** Fixed on main ("rev 9 tools (A3b)"): a uid missing from
      `population.txt` (or a short row) is now refused with `REFUSED:` instead of raising a KeyError; tests
      `test_unit_keys_refuses_uid_absent_from_both`, `test_unit_keys_refuses_uid_absent_from_population_txt` and
      `test_unit_keys_pilot_still_gives_its_ten_keys` (`tests/test_fresh_writer_tools.py`). sha256 now `f8a052e4...`
      (PREREG section 15; was `e07ace0f...`).
    - (9) The printed error rule names LC-FALSE ("MISMATCH + OS-FALSE + LC-FALSE", `score.ERRORS_TEXT`; test
      `test_printed_error_rule_names_every_error_label`); PREREG sections 11-12 and `harness/SCORING.md` now say so.
    **Watch item for pilot 2 (no change now): fresh `sqrt` against an ungated reference leaf.** The MINMAX gate keys
    on the REFERENCE side printing `Real.sqrt` (`structure.eq_for`), so a fresh statement written through `sqrt`
    (which the staged `abs` row, "Read as sqrt(x^2)", may invite) against a reference leaf that does not print it
    meets the ungated EQ battery (MINMAX_TAC last). Worst case: a timeout, UNDECIDED, the reads; never a wrong label,
    so it shows in stop rule (d), not in the error count. **Measurable:** the pilot-2 report counts the equation
    leaves where the fresh side prints `Real.sqrt` and the reference side does not, each with its unit's label,
    counted from the run records (`equiv.json`'s obligations and texts) at report time, with no harness change. **If
    any such leaf's unit is UNDECIDED**, a symmetric gate (MINMAX_TAC first when either side prints `Real.sqrt`) is
    the fix after pilot 2, and that is a harness change under section 12 (an amendment, a new pin and a control
    rerun; pilot 2 would then be exploratory).
    **Closed in the final text of revision 9 (2026-12-15; decided by the team; (b) and (c) built by the harness
    follow-up A'', `signing-rev9/A2.md`, harness tree `f5c0b575...`; the final text's tree `fe646385...` differs from
    it only in `harness/SCORING.md`; PREREG Amendment 1's dated line):**
    - (a) **Closed: the text stays, now [tested].** `test_burgers_nonconservative_lam_unstated_routes`
      (`harness/test_harness.py`, no Lean) shows the lam-unstated Burgers negation never takes the telescoping route,
      gets `witness.lit_proof`'s os_prove and no os_refute, so LC-PROVED or LC-UNDECIDED, never LC-FALSE. Went to
      PREREG section 7 (LAM-CONVENTION, "What os_prove and os_refute do for a conservation unit").
    - (b) **Closed: enforced in `score.py`.** An LC-UNDECIDED unit is read only as LC-PROVED, LC-FALSE, AMBIGUOUS or
      OUR_BUG (`score.NARROW_READS`); LC-* reads are refused on every other route; `LC-PROVED (read)` / `LC-FALSE
      (read)` are unscored (outside n, k and the LC share), still routed for stop rule (d), counted in
      `lam_convention`. Reporting rule: every pilot and full report prints the unscored read counts (OS-UNDECIDED and
      LC-UNDECIDED reads, each by final label) beside the primary rate. Went to PREREG sections 7, 10, 11, 14 and
      `harness/SCORING.md`.
    - (c) **Closed: the bundles hold `common/functions.md`** when the writer's stage does, checked against the stager's
      plan (`e5af8885...`) and scanned; the brief names it in one line; `referee-prompt.md` now `bbe6e5e0...`; the
      leak check of the line: no steer (`writer-prompt-check.md`, "Revision 9", "The referee line"). Went to PREREG
      sections 10 (diff block and Bundles (i)), 15 and Amendment 1. One point is argued, not tested: the refusal of
      one `--bundle` call over writer runs whose stages disagree on the file has no test (PREREG section 10 (i)).
    - (d) **Closed: confirmed.** The full run writes the 88 in every case; pilot 2's 10 join the primary only if
      pilot 2 counts. Reason: a pilot that does not count had its text changed after its outputs were seen, so its
      units are tuned-on, like pilot 1's. Went to PREREG sections 4 and 12.
    - (e) **Closed: confirmed.** `runs/pilot2/` and `score.py --phase pilot` (PREREG section 4).
    - (f) **Closed: a preregistered sensitivity.** The primary rate is also reported without every unit of a cluster
      that holds a pilot-1 unit: cl05, cl13, cl34 (one unit each in the 88) and cl56, cl57 (pilot 2's two tvd_harten
      units); the 88 keep 85 units in 59 clusters, the 98 keep 93 in 63 (`tools/pilot1_clusters.py`). Went to PREREG
      sections 4, 13, 14 and 16.
    The points as they were written before the decisions (history):
    - (a) **The two conservation references without a Φ_ref.** 38 of 40 conservation references give the telescoping
      route a Φ_ref; the Burgers nonconservative update and the shallow-water nonconservative one do not. The brief
      said a lam-unstated unit there is LC-UNDECIDED by construction. As built, that is not quite so: the shallow-water
      one is outside the population (system spec); the Burgers one (`schemes/broken-burgers-nonconservative.json`) is
      the population's one REFUTED conservation unit, whose faithful statement is a negation, which the telescoping
      route never addresses (it is tried only for a universal, un-negated literal, `equiv.plan`); its lam-unstated
      negation gets the old os_prove (`witness.lit_proof`, a searched point and state), so LC-PROVED is possible there,
      and LC-FALSE is not reachable (no route proves a `Conserves`) [argued from the code; not run]. PREREG section 7
      states this. Nothing to change; listed so the signers see it.
    - (b) **Read labels of an LC-UNDECIDED unit.** `score.read_label` restricts the reads only on the OS-UNDECIDED
      route. A read MATCH on an LC-UNDECIDED unit is scored as MATCH (not as LC-PROVED, and not "(read)"); the
      analogue of OS-UNDECIDED would be `OS-PROVED (read)` / `OS-FALSE (read)`, unscored. PREREG section 7 says the
      text fixes no rule. Options: write the OS-UNDECIDED rule for LC-UNDECIDED into PREREG (the readers then follow
      it; `score.py` does not check it), or also enforce it in `score.py` (a harness change: new pin, controls rerun).
    - (c) **The referee bundles do not hold `common/functions.md`.** `referee_bundles.py` stages the library and the
      two excerpts only (PREREG section 10, Bundles). A referee sees `minmod` in a spec with no staged definition, as
      pilot 1's writer did. The referee brief (`referee-prompt.md`) and the match rule are unchanged by revision 9.
      Adding it would change the bundles and the builder (a harness change).
    - (d) **A non-counting pilot's units are not rewritten.** Revision 8: if the pilot did not count, the full run
      wrote all 108 (the pilot's units again). Revision 9, as decided: the full run writes the 88 in every case, and
      pilot 2's 10 join the primary only if pilot 2 counts; otherwise the primary is the 88. PREREG sections 4 and 12
      say so; the signers confirm that this is the intended reading.
    - (e) **Pilot 2's folder name** `runs/pilot2/` (PREREG section 4; the brief named none) and `score.py --phase
      pilot` for it: for the signers to confirm.
    - (f) **Pilot 2's tvd_harten units share clusters with pilot 1's** (u01 with the minmod spec file in cl56, the
      superbee spec file with u19 in cl57): the same store statements and references as pilot 1's w01 / w03, on which
      MINMAX_TAC's placement was set. It is the draw's rule (3 tvd_harten clusters, 5 units, pilot 1 took one unit of
      cl56 and one of cl57), not a choice; PREREG section 4 reports it, and the pilot-2 report should show it beside
      the tvd_harten results.
33. **Arm S stopped after pilot 2 (2026-12-15): closed (NO-GO).** PREREG-S section 12's first stop rule fired: 0
    errors (MISMATCH + OS-FALSE + LC-FALSE) among pilot 2's 9 scored units. Both referee runs on bundle r453239 ran
    (w1463 Codex, w1464 Claude; neither FAILED) and were scored; the section 12 five-sha check agrees at the staging
    commit and at the stop commit. No full writer run of the 88, and no second (Claude) writer: its rule is
    conditioned on the full run's family count. The record: `runs/pilot2/GO-NO-GO.md`.
34. **Harness gap, the referee copy-in: open (fix only if the harness is used again).** The clean room's save-as
    commit failed for both pilot-2 referee runs (the repo's root `.gitignore` lists `research/`; its `git add` has no
    `-f`). `harness/SCORING.md` documents the copy-in of the writer run's output and manifest (as
    `statements.clean.json`, public form) but not the referee runs': `referee_bundles.py`'s printed spawn commands
    have no save path, and `score.py` reads `review.clean.json`, a name the clean room's save-as does not produce (it
    writes `<output>.clean.json`, i.e. `review.json.clean.json`). Without a `review.clean.json` the scorer marks the
    referee run FAILED, so the copy-in is required. Pilot 2's step E used the writer-run procedure
    (`runs/pilot2/GO-NO-GO.md`, "Harness gap"). Options: document the referee copy-in (the public-form
    `review.clean.json`) in `SCORING.md`, or make the scorer accept `review.json.clean.json`. To be fixed only if the
    harness is used again (e.g. the seeded-mutant referee work); not an amendment of revision 9 (the harness is
    frozen under it).
    **Closed (2026-12-15): fixed in the seeded-referee tree, commit 713b607b, see `seeded-referee/harness/CHANGES.md`
    section 2.** The copy-in source was later set to `state/clean/<id>/` there (CHANGES.md 5.6). The arm S tree is unchanged.
35. **Harness labels in `score.md` that do not match what is counted: open (fix only if the harness is used again).**
    (i) The referee false-alarm line is headed "mismatch on MATCH / BINDER-ORDER / OS-PROVED" but its count includes
    LC-PROVED (pilot 2: 0/9 = MATCH 0/5 + LC-PROVED 0/4, which is section 10's faithful set). (ii) The agreement line
    prints "per cluster" before `_rate_md`, which prints the per-unit rate and then the per-cluster one, so the
    per-unit rate is labelled per cluster. Counts are right; only labels are wrong. Pilot 2's record
    (`runs/pilot2/GO-NO-GO.md`) notes both. Not an amendment of revision 9 (the harness is frozen under it).
    **Closed (2026-12-15): fixed in the seeded-referee tree, commit e00dd175, see `seeded-referee/harness/CHANGES.md`
    section 3.** The arm S tree is unchanged.
36. **Polarity is not a certificate: open (fix only if the harness is used again); no past label affected.**
    `harness/equiv.py:189-191` sets `step2 = ("polarity", ...)` when `fs.neg != rs.neg`, i.e. one statement's literal
    has a leading `¬` and the other's doesn't (`structure.literal`, a syntactic count). It runs before the alignment
    check, and `base_outcome` (`:470-471`) then returns MISMATCH direction `polarity` with only `elab`, `fnf` and
    `rnf` behind it: no witness, no `¬ (F ↔ R)`. Every other MISMATCH direction rests on a Lean-accepted witness
    (`:472-479`, `:492-519`). PREREG-S section 7's argument for the rule (`PREREG-S.md:738-743`) needs the same body B
    on both sides, which the harness never checks. Equivalent pairs do get the label: `∀ x : ℝ, 0 ≤ x → ¬ (x < 0)`
    against `∀ x : ℝ, 0 ≤ x → 0 ≤ x` (a bare `x` is not arithmetic, so `x < 0` is not flipped), and a de Morgan pair
    (`audits/polarity/demo.py`, Lean answers simulated). **No past label is affected**
    (`research/next-paper/audits/polarity/REPORT.md`, audited at main `4c3b0b75`, harness tree `fe646385...`). The
    only committed polarity MISMATCH records are C3's N1 and N3 (24 records: six control sets at N and 2N). In each,
    F is `¬ (R)` or R is `¬ (F)` character for character, so the label rests on `¬ ((¬ B) ↔ B)`, proved in core Lean
    with no axioms (`audits/polarity/Polarity.lean`). No scored run (pilot 1, its rev-9 rescore, pilot 2) has a
    polarity MISMATCH, and no paper under `papers/` cites one. The fix is a polarity certificate obligation in the
    next harness tree: align the bodies and prove `B_fresh ↔ B_ref` by the EQ battery, or state `¬ (F ↔ R)` with a
    witness; otherwise UNDECIDED, to the reads. `score.source_of` should also stop filing polarity under "(a) the Lean
    obligations". The arm S rev-9 tree stays frozen; this is not an amendment of revision 9.
    The reading-agreement scores the papers cite were checked record by record at main `eaefdf49`, and none is
    affected: of their disagreements, three differ in polarity and all three are genuine (one reader states a
    negative claim the other does not state), none an equivalent polarity form
    (`research/next-paper/audits/polarity/READING_AGREEMENT.md`).
    **Closed (2026-12-16): fixed in the seeded-referee tree (v4 polarity certificate), commit f37d7172, see
    `seeded-referee/harness/CHANGES.md` section 5 and `seeded-referee/harness/controls-v4/README.md`.** The arm S tree
    and its labels are unchanged.
