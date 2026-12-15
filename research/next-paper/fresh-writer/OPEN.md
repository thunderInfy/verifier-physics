# Arm S PREREG draft: open points

Every place where the code or data did not match a task brief for `PREREG-S.md`, or where the draft makes a choice
a brief did not make. Nothing here was worked around silently. Since draft revision 2 (2026-12-15) each item is
marked **decided** (with the decision, now written into `PREREG-S.md`) or **open** (with why). The signers confirm
the open ones before signing.

1. **Store-as-fresh (control C1): decided, recast; one check PENDING.** Revision 1 expected "MISMATCH on exactly the
   9 10.ii targets", which did not hold as stated (the 2 LMP units' store text is already fixed; the negated
   range-keyed refutations are not wrong). Decided: C1 uses the 2 LMP units' pre-fix text and is stated in the new
   outcomes (PREREG section 8). On the 108 units after item 17's dedup: MISMATCH weaker on 13 (the 11 VERIFIED
   range-keyed `lean_cert` units without a pole-only gap, and the 2 LMP pre-fix texts), OS-PROVED on 10 (REFUTED
   range-keyed, no pole), POLE-ONLY on 3 (u09, u18, the REFUTED wide-CFL Lax-Friedrichs positivity unit), MATCH on
   82. Derived from the rules and `population.txt` before any run; the harness's run must agree unit by unit, and a
   disagreement blocks the writer run. **PENDING:** the harness's dry run (`harness/dryrun/d1_equiv.json`) is not on
   main at revision 2, so its unit-by-unit check against this list has not been made. (Context only: the harness's
   early count over its unfolded store keys, 15 weaker / 12 stronger / 96 match, is consistent with this list: the 13
   weaker plus the 2 domain-only pole units u09 and u18 give 15; the 10 OS-PROVED plus the REFUTED pole unit plus the
   folded superbee-wide-cfl copy give 12. Not checked unit by unit.)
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
    the C3 rule file and mutants (item 4); the 7 C4 paraphrases (item 21); the extracted C5 texts. Their sha256 go in
    the fixed-inputs table. Open because they do not exist yet.
14. **Referee bundles are split: decided (accepted).** 108 units need about four bundles per referee (10.ii: 29
    units, about 258 KB, limit 300 KB). Each referee run sees a part of the units; the report states this context
    difference from 10.ii.
15. **Second writer's settings: decided (accepted):** `claude-opus-5-5`, effort `high`.
16. **Readers: decided (accepted):** "reader A and reader B, the two signers".
17. **Open (count and cost only): dedup by writer input gives 108 units, not 74.** The rule is the team's: fold by
    the sha256 of the staged spec bytes plus the task line without its id column. The brief for revision 2 expected
    73 -> 74 (only u13 / `schemes/advection-upwind.json` split) and the three shared-file folds (u20, u19, u01 with
    their spec files) to stay. Checked: they do not. `sign_cover.unit_specs` gives a benchmark entry the benchmark's
    own `named_claims` (and, for `benchmark/outside`, its own spec copy), so a benchmark entry and its spec file
    differ in visible fields (u01 / `advection-minmod.json`: `named_claims` only). Conservation and consistency
    statements shared by different spec files (SSP time-integrator variants, `broken-...` twins) also split. Of 107
    scalar units before folding, the input rule makes 106 groups (sha fold: 71); with the 2 `lmp_claim` units, 108.
    `select_pilot.py` now folds by input and refuses if one input group had two store statements (none does). Cost:
    about 1.5 times the writer, Lean and referee work of revision 1, and 4 more template-text units that are not
    10.ii-tagged (the spec files of u01, u19, u20 and u13). If the signers prefer a narrower input (e.g. only the
    fields a claim reads), that is a new rule and must be written before any run; the draft applies the rule as
    given.
18. **Open: the pole rule covers domain inclusions too.** The rule agreed with the harness owner names the body's
    differing leaf pairs. The store's own lam_pole texts (u09, u18, the REFUTED wide-CFL LF positivity unit) differ
    from their references only in the domain (`0 < lam` against `0 ≤ lam`), so the draft retries failing domain
    inclusions under `lam ≠ 0` as well. Without that, C1 would give u09 and u18 MISMATCH weaker and the REFUTED unit
    OS-PROVED. The harness owner should confirm. (The brief asked for the rule "in section 4"; section 4 is sampling,
    so it is in section 7 (a), referenced from R5.)
19. **Open: OS-UNDECIDED in the reads.** The brief sends OS-UNDECIDED to (d) without saying what the readers decide.
    The draft: each reader labels it OS-PROVED or OS-FALSE by reading, with the reason; a disagreement is AMBIGUOUS.
    Also a reading: OS-FALSE counts as a writer error (in k, shown split from MISMATCH), since it gets a taxonomy
    atom; it is never referee-scored.
20. **Open: a fifth MISMATCH direction, "quantifier".** The brief lists weaker, incomparable, terms differ, polarity.
    A fresh existential against a universal reference (same literal sign) is not a polarity flip, and a fresh
    universal against an existential reference can imply it pointwise (then OVERSTRONG). The draft separates these in
    section 7 step 2; the C3 Q mutant is expected "MISMATCH, quantifier".
21. **C4 has 7 paraphrases, not 5: decided.** The requirement of one refutation paraphrase per negation form
    (`¬ ∀`, `∃ ... ¬`, a concrete instance) adds two to the five per-stratum ones; the concrete instance is expected
    OS-PROVED, the others MATCH.
22. **C5 added: decided.** The 2 LMP statements of `tools/sign_cover.py`: pre-fix texts MISMATCH weaker (witness
    lam = 0), fixed texts MATCH; blocking.
