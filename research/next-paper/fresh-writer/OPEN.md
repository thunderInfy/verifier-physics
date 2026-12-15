# Arm S PREREG draft: open points

Every place where the code or data did not match a task brief for `PREREG-S.md`, or where the draft makes a choice
a brief did not make. Nothing here was worked around silently. Since draft revision 2 (2026-12-15) each item is
marked **decided** (with the decision, now written into `PREREG-S.md`) or **open** (with why). The signers confirm
the open ones before signing. Draft revision 3 (2026-12-15) decides items 17-20 and adds clusters (item 17).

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
   harness owner builds them; the rule file's sha goes in section 15.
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
    that way. (PREREG section 7 (a), referenced from R5.)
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
21. **C4 has 7 paraphrases, not 5: decided.** The requirement of one refutation paraphrase per negation form
    (`¬ ∀`, `∃ ... ¬`, a concrete instance) adds two to the five per-stratum ones; the concrete instance is expected
    OS-PROVED, the others MATCH.
22. **C5 added: decided.** The 2 LMP statements of `tools/sign_cover.py`: pre-fix texts MISMATCH weaker (witness
    lam = 0), fixed texts MATCH; blocking.
