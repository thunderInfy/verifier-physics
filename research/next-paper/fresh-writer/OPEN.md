# Arm S PREREG draft: open points

Every place where the code or data did not match the task brief for `PREREG-S.md`, or where the draft makes a choice
the brief did not make. Nothing here was worked around silently: each item says what the draft does now. The
reviewers decide each one before signing.

1. **"Store-as-fresh gives MISMATCH on exactly the 9 10.ii targets": not as stated.** At the pin the store holds 9
   statements with the spurious `0 < lam` (10.ii's 7 scored standing targets plus u09 and u18, the two nu0-pole
   units), and 10.ii's 9 *scored* targets include the 2 local-maximum-principle units, whose store text at the pin
   is already the fixed one (`27376179`, an ancestor of `0974ca76`). Also, the reference rule (R2) drops `0 < lam`
   inside the negated range-keyed refutations, so their store text becomes a stronger statement. The draft's C1
   therefore uses the 2 LMP units' pre-fix text (10.ii bundle P) and expects: weaker MISMATCH on exactly the 9
   scored targets, stronger MISMATCH on 8 REFUTED range-keyed units, POLE-ONLY on 3 lam_pole units (u09, u18 and the
   REFUTED wide-CFL Lax-Friedrichs positivity unit), MATCH on the other 53 (section 8). These expectations are
   derived from the rules and the tested ranges, not run.
2. **The docs table has no row for sign_cover's claim theorems.** 2 of the 9 targets are `<tag>_local_max_principle`
   theorems from `tools/sign_cover.py`, not `lean_cert.py`. The draft adds a stratum `lmp_claim` (2 units, full run
   only, not in the pilot). sign_cover's other whole statements (`_monotone3` gluing statements, the source of 10.ii's
   4 monotone decoys; `_positive_depth_all_n`, systems) are left out. Include the gluing statements as a further
   stratum? They would add monotone_under_cfl VERIFIED statements, which the population now lacks.
3. **System specs are excluded (7 verdicts).** The writer's input set is 10.ii's `common/` style, whose spec-format
   excerpt covers scalar specs only. Adding systems needs another excerpt (`docs/spec-format.md` systems section)
   and the `Fin 2` state layout.
4. **Control C3 (G1-enc mutants) is on another layer.** The 28 mutants are deep-embedding statements (`Expr`,
   `DELVerified`, `UpdateVerified`, ...), not scheme statements. The harness's split into binders / domain / body
   and its witness search would have to handle that form for this control alone. Alternatives: keep C3 as is (it
   tests the comparison logic on known separating points, `mutants/key.json` "decision"), or replace it by mutants
   of this arm's references (planted by rule before the writer run).
5. **(ii) compares terms, not truth values.** The brief's (ii) is `∀ params, Dom_ref → (Body_fresh ↔ Body_ref)`. The
   reference is a true theorem, so on its domain `Body_ref` is true and (ii) only says the fresh body is true there:
   a fresh statement about a different update that happens to be true (an O error) would score MATCH, which is the
   brief's own True-iff-True trap one level down. The draft compares the body's terms (the predicate's argument
   functions, or right-minus-left of a relation) pointwise. Cost: harmless reformulations of the body (another but
   equivalent predicate form) go to STRUCTURE_DIFFERS and then to the reads. The battery also gets `funext` as a
   structural step.
6. **The task line names the conclusion's predicate.** The brief says the task line names "the claim and the
   statement kind". The draft also names the predicate the statement concludes with (`NonnegComb`, `Conserves`,
   `TVD`, `LocalMaxPrinciple`, `MonotoneOn3` / `MonotoneVec`, or "an identity" / "an inequality 0 ≤ Q"). Without it
   a correct statement in another form goes to STRUCTURE_DIFFERS, which feeds the "more than half to reads" stop
   rule. The cost: K-family errors (wrong predicate) become rarer and are partly instructed away.
7. **The verbatim referee brief says "the checker wrote a Lean 4 statement".** In this arm a fresh writer did. Also
   its list of predicates names `NonnegComb`, `Conserves`, `TVD`, `LocalMaxPrinciple`, `MonotoneOn3`, not
   `MonotoneVec` (2 refutation units) or the entropy inequality (3 refutation units); both are in the staged
   `Scheme.lean` / claim-kinds excerpt. The draft keeps the brief verbatim as the design says. Edit it (a new
   brief, a new sha) or keep it?
8. **Added stop rule.** More than half of the pilot ELAB_FAIL or MISSING: report and redesign. The brief has no rule
   for a writer that cannot produce statements Lean elaborates; without one the pilot could have few scored units
   and still "pass".
9. **`lean_readback.py` cannot confirm a MATCH.** It parses only the template shape and requires `0 < lam` as first
   hypothesis (`lean_readback.py:89`), and it does not read H. So (c) can give MISMATCH on negation, a, lo or hi,
   never MATCH, and it reads a fresh statement without `0 < lam` as "not readable". The brief says it "counts as
   ground truth if (a)/(b) are inconclusive"; the draft limits it to MISMATCH.
10. **`python3 select_pilot.py` fails** (`ModuleNotFoundError: numpy`, through `physverify.schemes`). Run it as
    `uv run python research/next-paper/fresh-writer/select_pilot.py`; two runs gave byte-identical files.
11. **The pilot draws 4 targets, not 3.** The rule takes 3 targets first, then fills each stratum in rank order; the
    fill of tvd_harten took its rank-2 unit, which is u01, also a target. The brief says "at least 3", so this is
    within it; noted because 4 of 10 pilot units are then template-family candidates.
12. **Units are claim verdicts, not check results.** A first version counted check results; it took the TVD theorem
    of `benchmark/outside ["lax-friedrichs-global-advection.json", {}]`, which Lean accepted but which states no claim
    of that spec (the spec claims the local maximum principle, not tvd_under_cfl). The committed script counts claim
    verdicts, so that theorem is out and tvd_harten has 3 units (10.ii's u01, u18, u19).
13. **Not yet written, needed before signature** (section 15 of the PREREG): the writer brief `writer-prompt.md`, the
    writer stager and the referee bundle builder, the harness (`harness/`, worker w1421) with its tactic battery text
    and its witness-search point budget, and the 5 C4 paraphrases. Their sha256 go in the fixed-inputs table.
14. **Referee bundles are split.** The 10.ii bundles held 29 units in about 258 KB under a 300 KB limit; 73 units
    need about three bundles per referee. Each referee run then sees a third of the units, a context difference from
    10.ii that the report must state.
15. **Second writer's settings were not given.** The brief says "Claude, clean room"; the draft fixes
    `claude-opus-5-5`, effort `high` (10.ii's second-rater settings).
16. **Reads by the two signers.** The brief names the two readers by role; the public repository may not, so the
    draft says "reader A and reader B, the two signers".
