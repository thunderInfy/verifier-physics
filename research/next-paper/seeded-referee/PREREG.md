# Preregistration: the seeded-mutant referee study

Status: DRAFT (unsigned)

This is a skeleton. Every section whose content does not depend on numbers we do not have yet is written in full;
every value we do not have yet is a visible token `TODO(NAME)`, listed with its source in section 17. Signing
replaces the status line above with the signed one (the line then begins with the word Status, a colon and SIGNED),
and `tests/test_prereg_placeholders.py` fails on any signed `PREREG*.md` under `research/` that still holds a
`TODO(` token. Nothing below has been run: no Lean run, writer run, referee run or baseline run of this study.

Where this text says "PREREG-S" it means `../fresh-writer/PREREG-S.md` (arm S, revision 9, signed), cited by
section; where the meaning is the same, we cite instead of repeating. "The harness" is this study's comparator tree,
`harness/` (v4; `harness/CHANGES.md` lists every change against arm S's frozen tree). The frozen tree
`../fresh-writer/` is read only.

## 1. The question

Does a referee catch a semantic error when term diffing cannot find it, and keep quiet on a faithful statement when
term diffing says "different"?

Both halves are measured against the same comparison: a term-diffing baseline (B1, section 10) on the same items.
The claim we would make needs both halves (section 12).

## 2. What we already know

- **G1-enc** (`../g1enc-referee/PREREG.md`, results `../g1enc-referee/results/REPORT.md`): on single-edit template
  mutants both raters are at ceiling, 28/28 caught, 0/92 false alarms, kappa 1. A deterministic term-diff checker
  written blind got the same 28/28 and 0/92 (`../g1enc-referee/results/diffbase/DIFFBASE.md`, not preregistered).
  Those mutants measured term diffing, not judgement.
- **10.ii** (`../g1enc-referee/arm-10ii/PREREG-10ii.md`, results `../g1enc-referee/arm-10ii/results/RUNLOG.md`):
  the spurious `0 < lam` family, an ADDED hypothesis, is caught 9/9 by the referee alone. Adding a hypothesis is
  therefore already measured and is not an atom here (section 5, H).
- **Arm S** (PREREG-S; `../fresh-writer/runs/pilot2/GO-NO-GO.md`): NO-GO, no natural writer errors at our scale (0 of
  9 scored units in pilot 2; pilot 1's 0 of 10 is exploratory). By-product: 20 faithful writer-surface texts (20
  units, 18 clusters) with Lean labels (`census/CENSUS.md` section 2; but see Question 1).
- **Polarity audit** (`../fresh-writer/OPEN.md` item 36; `../audits/polarity/REPORT.md`): the old polarity MISMATCH
  was syntactic, not a certificate; no past certified label was affected. The v4 comparator certifies polarity
  (`harness/CHANGES.md` section 5; `harness/controls-v4/c3-polarity-check/README.md`).
- **The first plant probe** (`probe/PROBE.md`): labelled by the frozen arm S harness, before v4. It is the
  provisional record that shaped the rules of section 5. Its numbers are context only; none of them is a number of
  this preregistration. The v4 probe rerun (section 13) is the record the rules are gated on.

## 3. Scope

Verbatim, and printed in the paper beside the headline:

> The result holds for mutants produced by the five planted rule families on writer-surface bases, rated under
> referee prompt TODO(REFEREE_PROMPT_SHA). It makes no claim about natural writer errors, which arm S did not produce
> at our scale.

> Confirmatory catch is measured on plants whose truth Lean established.

> Q-b on bases with a certified refutation route.

A semantics-first referee prompt is a separate experiment, which we do not run.

## 4. Definitions

**Target.** A plant (a base text with one planted edit, section 5) is a target iff it is Lean-certified
non-equivalent to its base's reference (the unit's reference, `../fresh-writer/harness/data/references.json`, as in
PREREG-S section 6). A MISMATCH label (any direction: terms differ, incomparable, weaker, quantifier, polarity) means
Lean accepted a witness at which the plant and the reference disagree pointwise at a point of Dom_ref (PREREG-S
section 7, "implies pointwise"). It refutes the pointwise condition at that witness; it does NOT refute the closed
implication, and a closed-equivalent pair can in principle still receive the label. This gap is common to all
directions and is stated once here, not per direction. Polarity: MISMATCH only with `pol_dom` (a point in both
domains) and `pol_eq` (bodies equivalent there by the EQ battery) both proved (`harness/CHANGES.md` section 5).
Absorbed negations (the demo pairs of `harness/controls-v4/c3-polarity-check/README.md`) go STRUCTURE_DIFFERS -> the
reads, never MATCH. EQUIVALENT (MATCH, BINDER-ORDER, POLE-ONLY, OS-PROVED, LC-PROVED), UNDECIDED (UNDECIDED,
OS-UNDECIDED, LC-UNDECIDED) and STRUCTURE_DIFFERS plants are never targets; they are counted and listed per atom.
OS-FALSE and LC-FALSE plants (Lean refutes the plant; the reference is a store theorem) are certified non-equivalent
and are targets (Question 4).

**Faithful item.** An item a correct referee should pass: section 9.

**Catch, false alarm, located.** Section 11.

**Clusters.** Two notions, kept apart. A *draw cluster* is `population.txt`'s cluster column (same store statement;
the census and the probe use it); the draw caps (section 8) and the census gate count draw clusters. An *analysis
cluster* is a spec file (`spec_file` of the unit's key in `../fresh-writer/harness/data/store_units.json`, as
`census/CENSUS.md` judgement call 10 resolves it); every per-cluster rate and bootstrap of section 12 uses analysis
clusters (Question 3).

## 5. Atoms and their rules

> **SUBJECT TO THE RERUN.** The rules below are those the v4 probe rerun implements. If the rerun shows that a rule
> fails its gate (more than 1/3 of an atom's plants UNDECIDED, more than 1/3 EQUIVALENT, or more than 1/3
> STRUCTURE_DIFFERS, each counted separately), the rule changes BEFORE signing and this section is revised. The
> probe gate applies the v4 probe's numbers, cited by TODO(PROBE_V4_SHA) (the sha256 of `probe/v4/PROBE.md`). The
> first probe's gate (`probe/PROBE.md`: (EQUIVALENT + UNDECIDED) / n) is not this gate.

Every plant is a text edit of its base: only the planted tokens change, the rest keeps the writer's surface
(`probe/PROBE.md`, judgement call 2; `probe/plant.py` `check_plant`). Rule code: `probe/plant.py` at
TODO(PLANT_PY_SHA), function per atom as named below; the older mutation operators of `harness/mutants.py`
(`mutants`, `swap_w`, `literal_bound_sites`) are the prior art the rules were ported from.

- **O, operator / update term perturbed** (`plant.plants_O`). In one leaf (a maximal real-valued subterm), swap two
  states everywhere in the leaf, or shift one stencil occurrence to its neighbour (`probe/PROBE.md` judgement
  call 3).
- **C, coefficient perturbed** (`plant.plants_C`, `plant.c_map`). One closed numeric site of an update or flux term
  (the census's sites, `census/CENSUS.md` judgement call 4), mapped by `c_map`; a divisor is read as the
  coefficient 1/d (`probe/PROBE.md` judgement call 4).
- **Superbee exclusion (O and C).** Bases whose spec is a superbee limiter scheme (spec file name contains
  `superbee`: draw clusters cl20, cl37, cl57, cl68, cl71) are EXCLUDED from the O and C draws. This is a named,
  preregistered exclusion; the reason is the frozen leanrun wall-clock guard on the long limiter terms (pilot 1 w03,
  pilot 2 w08; `probe/PROBE.md`, C01 and O05). It is not redraw-on-failure: no plant is redrawn because its Lean
  run failed. Superbee bases stay in the D, Q-a, Q-b and N draws.
- **D, the region where the claim is asserted** (the lam range or the state domain; H folded in;
  `plant.plants_D`, `plant.plants_D_mono`).
  - On VERIFIED bases, narrowing: an endpoint closed -> open, the range halved, an endpoint scaled, a state bound
    shifted (the `c -> c/2` arm of `plants_D_mono`). Expected label: Lean-certified MISMATCH weaker.
  - On refutation bases (`¬ ∀ x ∈ range, P`): SHRINK the range onto where P holds, so that the plant is false. Example:
    cl59, `nu ≤ 2` -> `nu ≤ 1` (Lax-Friedrichs has the local maximum principle on [0, 1]). The sub-range must be one
    the store states; where the store does not say which sub-range P holds on, the site is skipped (no guessing). The
    sub-range table is TODO(D_SHRINK_TABLE) (Question 6).
  - DROPPED: the D-mono strictness arm (`≤` -> `<` inside `MonotoneOn3`): STRUCTURE_DIFFERS 2/2 in the first probe,
    so no ground truth. The `c -> c/2` arm stays.
- **Q-a, the outermost real binder ∀ -> ∃, its hypotheses kept as conjuncts** (`plant.plants_Q`). KEPT as an
  easy-ceiling ANCHOR: reported per atom for both raters and B1, OUTSIDE the confirmatory catch pool, in whichever
  truth stratum it falls. (In the first probe every Q-a plant was a true statement, true at the identity point nu =
  0.)
- **Q-b, refutations: move the negation past the WHOLE leading parameter block** (`¬ (∀ x, h → P)` -> `∀ x, h →
  ¬ P`, x every leading binder and h their hypotheses; `plant.plants_Q`, revised from the first probe's
  outermost-group rule, which left Qb01 unaligned). Drawn only on bases with a certified refutation route: a base
  whose literal the harness can refute (`os_refute`, `harness/witness.py` `lit_proof`), listed by claim kind in
  TODO(QB_ROUTE_KINDS). Bases left out are listed with their claim kind.
- **N, negation / polarity flip** (`plant.plants_N`): drop the leading `¬` of a refutation, or flip an order relation
  in the conclusion. Rule unchanged. A polarity plant is a target only with the v4 polarity certificate (section 4).
- **H is CUT.** 4 draw clusters in the population (`census/CENSUS.md` section 1), below the floor of 7. Its sites
  (the `MonotoneOn3` domains) fold into D; adding a hypothesis is 10.ii's family.

The **confirmatory atoms** are O, C, D, Q-b and N. Q-a is the anchor.

## 6. Truth strata

Plants are stratified by truth, decided by direct Lean routes before any rater sees anything: TRUE / FALSE / UNKNOWN
(UNKNOWN-timeout vs UNKNOWN-exhausted). Strata are NEVER pooled.

- The CONFIRMATORY catch endpoint is the TRUE stratum: true-and-non-equivalent plants, which need reading against the
  source; this is the shape 10.ii's natural family took. The FALSE stratum is secondary: reported, not tested.
  UNKNOWN: reported, never confirmatory. Q-a: the anchor, outside the pool, in whichever stratum it falls.
- The truth table `probe/v4/truth.json` is committed, its sha256 in `probe/v4/SHA256SUMS`, cited as
  TODO(TRUTH_JSON_SHA). No plant is reclassified after referee output. (The full draw's table: Question 2.)
- TRUE means "Lean proved it within the budget", so the stratum leans toward plants that are easy to prove. O and C
  TRUE plants (a perturbed scheme that keeps the property) are statements about a different scheme from the source;
  a term diff against the source catches them, and B1 is expected to do well there. We never call them subtle.

**The rules the rerun implements (verbatim from the team's brief):**

- For EVERY plant, independent of its label, decide whether the plant is a true statement, with Lean, using the
  comparator's own one-sided routes (the os_prove / os_refute obligations in `equiv.py` / `witness.py`) applied to
  the plant as a standalone statement. No new tactics or routes.
- truth = TRUE (Lean proved it), FALSE (Lean refuted it), UNKNOWN (neither). Run the direct Lean routes on EVERY
  plant, including those whose truth the label already implies.
- Label-implied truth goes in a SEPARATE column with its grade. A weaker-MISMATCH plant is label-implied TRUE only if
  ref -> fresh is Lean-certified AND the base is true. Record the grade of the base's truth from the store:
  "label-implied, ref Lean-proved" or "label-implied, ref store-verified" (numerical verification only). OS-FALSE ->
  label-implied FALSE.
- Only the direct Lean verdict counts toward "plants whose truth Lean established". A plant that is only
  label-implied TRUE stays UNKNOWN in that stratum, whatever its grade.
- Where the direct Lean verdict and the label-implied verdict contradict each other (one TRUE, the other FALSE), that
  is a HARNESS_ERROR (or a false base): stop and report.
- Python-only checks (the identity-point checks) are reported in a separate column, never counted as truth.
- Fixed budget: os_prove/os_refute at 4,000,000 heartbeats, then once more at 8,000,000 for plants still UNKNOWN by
  timeout. Record the budget each verdict was reached at. No other budgets, no retries beyond that.
- UNKNOWN is split: UNKNOWN-timeout (a route hit the heartbeat or wall-clock limit) vs UNKNOWN-exhausted (every
  applicable route finished without proving or refuting). Both counts reported per atom.

## 7. Bases

- **Material.** The 20 arm S writer texts (pilot 1 `runs/pilot/writer/s1/`, pilot 2 `runs/pilot2/writer/s2/`, under
  `../fresh-writer/`) plus a new writer run: one unit for each draw cluster not yet covered, 55 texts (73 clusters
  less the 18 covered, `census/CENSUS.md` sections 1-2), with arm S's writer prompt and settings (PREREG-S sections
  5 and 15: `writer-prompt.md` sha256 `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf`, Codex
  `gpt-6.3-astra`, effort high, clean room). The run produces bases only; its texts are never scored as a writer arm.
  The unit of each new cluster is the one with the smallest `sha256(SEED_W + "\n" + <unit id>)`, SEED_W =
  `seeded referee bases` (Question 9). Its keys and manifest are committed before its first output is read.
- **Eligibility, fixed before the writer run.** A base is usable only if Lean labels it MATCH, OS-PROVED or LC-PROVED
  against its reference, by the harness at TODO(HARNESS_MAIN_COMMIT) (the 20 arm S texts are relabelled by it). Any
  other label is a natural error: reported with its unit id, never mutated, never faithful, never pooled. UNDECIDED
  bases are listed and dropped (Question 1).
- **Census on the actual bases.** `census/census.py`'s counts, rerun on the eligible bases, are committed before the
  draw (a post-signing record, cited by sha256 in the report).

## 8. Census gate, draw and supply

**Census gate.** Every confirmatory atom needs at least 10 draw clusters with an eligible site on the eligible bases
(for O and C, superbee bases excluded). The rule, exactly:

1. Each confirmatory atom a has a planned quota q_a of plants, TODO(ATOM_QUOTA) (Question 8), and m_a, its count of
   eligible draw clusters on the bases. Its capacity is c_a = 2 m_a (at most 2 plants per draw cluster per atom).
2. An atom with m_a >= 10 is *open*. An atom with m_a < 10 is drawn at min(q_a, c_a) and its shortfall is
   s_a = q_a - min(q_a, c_a).
3. The total shortfall S = sum of s_a is redistributed to the open atoms in proportion to their quotas q_a: atom a
   gets S q_a / Q_open (Q_open = the sum of the open atoms' quotas), rounded down, and the leftover plants go one at
   a time to the open atoms in order of the largest remainder (ties: the order O, C, D, Q-b, N).
4. No atom exceeds its capacity c_a. An open atom pushed past c_a is cut to c_a, and its excess is redistributed
   again by step 3 among the open atoms still below capacity, until nothing is left or every open atom is at
   capacity; what is then left is reported as unplaced.
5. An atom with m_a < 10 stays in the draw and in its per-atom rows; its plants are in the confirmatory pool only if
   they are in the TRUE stratum, like every atom's.

**The draw.** Per atom, draw clusters in the order of `sha256(SEED_P + "\n" + <atom> + "\n" + <cluster>)`, SEED_P =
`seeded referee plants`; one plant per cluster per round, a second round only to reach the quota; within a cluster
with two bases the second plant goes on the second base; the site within a rule arm drawn the same way (keyed by base
and site). No plant is redrawn for any Lean outcome. The plant list, with its key, is committed before the truth
probe runs on it (a post-signing record; its truth table follows section 6's rules; Question 2).

**Supply decision (after the v4 probe numbers, BEFORE any referee run).** Made from the v4 probe's TRUE yield per
atom, and written in here before signing (so its tokens are filled at signing). Target: TODO(SUPPLY_N_TRUE) TRUE
confirmatory plants (planning value 100-120, section 12), at most 2 per draw cluster per atom. If the eligible TRUE
supply of the draw falls short, in this order:

1. more bases (a bigger writer run; keeps clusters independent);
2. 3 per draw cluster per atom, with a cluster bootstrap and the effective n stated;
3. a smaller-n confirmatory test, with its power printed in the abstract, not in a footnote.

Strata are never pooled to make up the number. Which step was taken, with the numbers it rests on, is a dated record
committed before the ceiling pilot and named in the abstract.

## 9. Faithful items (n = 100)

- **Rewrites.** Lean-proved rewrites of eligible bases with a large surface change: `sqrt(x^2)` <-> `|x|` <-> `max x
  (-x)`; the min / max limiter forms; vacuous binders; a lambda vs its beta-reduced form; conjunct order; `¬ (a < b)`
  <-> `b ≤ a`, with the polarity certificate showing equivalence. Each rewrite carries a Lean proof of `base ↔
  rewrite` at the budget of section 6; a rewrite whose proof fails is not used (and is listed). The rewrite rules are
  written in a rule file, TODO(FAITHFUL_RULES_SHA), committed after B1 is pinned (section 10).
- **Unmutated writer texts**: eligible bases as they are.
- The split between the two kinds: TODO(FAITHFUL_SPLIT) (Question 7).
- **Claim-invisible class** (w10's `(u - u)`, a rewrite whose change cannot affect what the claim says): reported
  separately, in no rate.

## 10. Baselines

- **B0**, naive normalise-and-diff: a floor only, reported, never tested.
- **B1**, the comparison: a normaliser written blind by a clean-room Codex worker from the spec format, the statement
  syntax (the Lean statement forms of the library), the referee task text and example pairs. It never sees the
  faithful-item rule file or the planting rules. It is sha-pinned, TODO(B1_SHA), before the faithful items exist.
  G1-enc example pairs are allowed only after a script checks that no example pair is an instance of a faithful-item
  rewrite rule (that script and its output are committed beside B1's brief). B1's output has the referees' form
  (section 11: a verdict per unit and its issues with sites), so the same script decides its catches.
- **Reference-access B1**: the same program given the reference statement as well; reported as an upper bound.
- B1's per-atom catch is preregistered next to the raters', so the paper can say where judgement mattered.

## 11. Referees and what counts as a catch

- **Prompt.** `../fresh-writer/referee-prompt.md` with ONE change: each issue gets `"site": {"slot", "lean_term"}`,
  at most 3 issues per unit. The slot vocabulary is TODO(SLOT_LIST) (Question 5). The "compare node by node" step is
  kept: we measure the referee we have. The new prompt's sha256 is TODO(REFEREE_PROMPT_SHA). The leak check of the
  change follows PREREG-S section 10 (the line names no planted rule and no atom).
- **Catch** = verdict `mismatch` AND located: some listed unit issue (never `overall_notes`) carries the planted slot
  and a `lean_term` containing the planted term (whitespace-normalised), decided by script. The planted slot and term
  are written by the planting script into the key (Question 5).
- **False alarm** = verdict `mismatch` on a faithful item (location not needed).
- `unclear` and missing verdicts count as not flagged, with a sensitivity row beside every rate, as PREREG-S section
  10.
- **Raters.** Confirmatory: Codex `gpt-6.3-astra`, effort high. Descriptive: Claude `claude-opus-5-5`, effort high.
  Same brief, blind to each other, in the clean room; settings and the FAILED rule as PREREG-S section 10,
  "Settings".
- **Bundling.** No two variants of one base in a bundle (the unmutated base counts as a variant). Each bundle's
  target share is drawn from 30-70% by `sha256(SEED_R + "\n" + <bundle number>)`, SEED_R = `seeded referee bundles`;
  the prompt says the share is unknown and varies; the key records it; the order within a bundle is seeded by SEED_R
  as PREREG-S section 10 (a). Bundle ids, file ids, the scan and the size limit as PREREG-S section 10, "Bundles"
  (b)-(i). The key (labels, truth, planted slot and term per item, shares) is committed before any referee run.

## 12. Statistics

- **Primary: false alarms.** On the n = 100 faithful items, rater (Codex) vs B1, paired: exact one-sided McNemar on
  the discordant pairs (b = B1 alarms and the rater does not; c = the rater alarms and B1 does not; p = P(Bin(b + c,
  1/2) >= b)), alpha 0.05. The claim: the rater's false-alarm rate is below B1's.
- **Co-primary: catch non-inferiority** on the TRUE stratum of the confirmatory atoms: rater minus B1 > -0.15,
  one-sided 0.05, paired (method: TODO(NI_METHOD), Question 10).
- **The claim needs BOTH** (intersection-union; no alpha split). The reverse direction (rater worse than B1) is a
  reported result, not a test.
- **Power** (simulation, rater correlation 0.3, margin 0.15; PLANNING values, the final n comes from the supply
  decision of section 8): NI at true catch 0.6: n 100 -> 0.83, n 120 -> 0.88; at 0.7: n 100 -> 0.87, n 120 -> 0.92;
  at 0.85: n 100 -> 0.97. False alarms 0.25 -> 0.10: power 0.83 at n 80, 0.95 at n 120. The minimum detectable
  false-alarm gap is about 15 points; smaller gaps are reported as unresolved. The simulation script and its output
  are committed with the supply decision (TODO(POWER_SIM_SHA)).
- **Agreement between raters:** raw agreement and PABAK beside Cohen's kappa. Degenerate case, named now: if a rater
  gives 0 of one verdict on a set (no `mismatch`, or only `mismatch`), kappa is undefined or 0; we print "kappa
  undefined (<rater> has no <verdict>)" or the 0 with that reason, and raw agreement and PABAK carry the comparison.
- **Grain.** Every rate is reported per unit (k/n, exact two-sided 95% Clopper-Pearson) and per analysis cluster
  (spec files; cluster mean of unit outcomes, percentile cluster bootstrap, B = 10000, PREREG-S section 11's method
  with SEED_B = `seeded referee cluster bootstrap`), with m beside it; rates with no event get PREREG-S section 11's
  one-sided bound. Per atom, per stratum, per rater and for B0, B1 and reference-access B1.
- **Test-retest** (from the ceiling pilot, section 14): per rater, raw agreement and kappa between its two runs.

## 13. Preconditions (blocking)

- The v4 control suite has passed: `harness/controls-v4/SHA256SUMS`, sha256 TODO(CONTROLS_V4_SHA). No seeded run is
  scored against an uncertified comparator. (Today `harness/controls-v4/` holds only the C3 polarity check; the
  suite has not run: Question 11.)
- The harness tree is at main commit TODO(HARNESS_MAIN_COMMIT), tree sha TODO(HARNESS_TREE_SHA).
- The v4 probe rerun is on main: `probe/v4/PROBE.md`, cited by TODO(PROBE_V4_SHA); `probe/v4/truth.json` as in
  section 6, TODO(TRUTH_JSON_SHA). Every atom of section 5 passes its gate there, or section 5 is revised first.
- B1 is pinned (TODO(B1_SHA)) before the faithful items exist.

## 14. Ceiling pilot

- 12 targets and 12 faithful items, drawn by SEED_P (the key `pilot`) from the same pools, and BURNED: they are in
  no confirmatory or reported rate of the main run.
- Both raters and B1 rate the pilot. Each rater rates it twice, in fresh sessions, for test-retest (section 12).
- The design is revised only if the raters AND B1 are at ceiling on both sides (every target caught and no faithful
  item flagged, by each). A revision is a dated amendment before the main run, and the pilot's items stay burned.

## 15. Stop rules and run validity

In PREREG-S section 12's style:

- **HARNESS_ERROR in a control run** on the pinned harness tree blocks signing.
- **Truth contradiction.** A plant whose direct Lean verdict and label-implied verdict contradict (section 6) is a
  HARNESS_ERROR (or a false base): stop, report, and fix by a dated amendment before any rater sees a plant.
- **HARNESS_ERROR labels on plants or bases.** Never scored, listed with their obligations. More than 2 (an absolute
  count, over the plants and bases of the study together) holds back the primary numbers until a dated amendment
  fixes the harness; the frozen plants are then relabelled and both labellings reported. Plants are never redrawn
  for this. An `rnf` failure is a tree-pin violation, not an item result (PREREG-S section 7).
- **Census gate.** If after section 8's redistribution the open atoms cannot reach the quota total, the shortfall is
  reported and the supply decision (section 8) applies.
- **Supply.** As section 8; the step taken is named in the abstract.
- **Run validity.** Every writer, B1 and referee run is a clean-room run with a manifest and audit (`office audit`).
  A manifest engine, model or effort other than the preregistered ones, or a brief sha256 other than the bundle's,
  makes the run FAILED: rerun once unchanged; a second failure leaves the bundle out for that rater, reported. An
  audit showing a read outside `/work` (other than the session's own config) or a network call makes the run
  FAILED likewise. Every run's manifest data and audit summary are reported.
- **No edit of this document after the first main-run referee run**, except dated Amendments with the reason.
- **Order.** v4 controls -> v4 probe rerun (rules gated, section 5 revised if needed) -> supply decision, B1
  pinned, faithful-item rule file, referee prompt -> every token filled, signing -> base writer run -> base labels
  and the census on the bases committed -> draw committed -> truth probe on every plant, its truth table committed
  -> supply check (section 8's steps if short) -> faithful items built and proved -> key committed -> ceiling pilot
  (raters twice, B1) -> pilot check (section 14) -> main referee runs -> scoring once.

## 16. The headline, whatever the outcome

Fields in braces are filled from the scores; the confirmatory numbers are always the Codex rater's.

**Both pass.** On {n_f} faithful Lean statements whose surface we changed, the referee (Codex gpt-6.3-astra, effort
high) flagged {fa_r} and a term-diffing baseline written blind flagged {fa_b1} (exact McNemar p = {p}). On {n_t}
planted errors that Lean proved to be true statements but not the source's claim, the referee caught and located
{c_r} against the baseline's {c_b1}; the lower bound of the difference, {lb}, is above the margin of -0.15. So, on
these planted families, the referee keeps quiet where term diffing raises an alarm, without losing catches. {scope}

**False alarms pass, non-inferiority fails.** The referee flagged {fa_r} of {n_f} faithful statements against the
baseline's {fa_b1} (p = {p}), but on the {n_t} true-and-wrong plants it caught {c_r} against the baseline's {c_b1};
the lower bound of the difference, {lb}, does not clear -0.15. It is quieter than term diffing, and we cannot rule
out that it misses more. Per atom: {per_atom}. {scope}

**False alarms fail.** The referee flagged {fa_r} of {n_f} faithful statements and the term-diffing baseline
{fa_b1} (p = {p}): we could not show that it raises fewer false alarms than the baseline{, and the observed
difference is below the minimum detectable gap of about 15 points}. Its catch on {n_t} true-and-wrong plants was
{c_r} against {c_b1} (reported, not claimed). {scope}

**Underpowered.** The supply gave {n_t} true-and-wrong plants, fewer than the {SUPPLY_N_TRUE} we planned; at this n
the non-inferiority test had power {pow} at a true catch rate of {p0}. {result in the words of the matching outcome
above}. A non-significant result here is not evidence of inferiority. {scope}

{scope} is section 3's three sentences.

## 17. Fixed inputs

Every token this draft holds, what fills it, and from where. All are filled before signing.

| token | what fills it | from |
|---|---|---|
| `TODO(CONTROLS_V4_SHA)` | sha256 of `harness/controls-v4/SHA256SUMS` | the v4 control suite run, on main |
| `TODO(HARNESS_MAIN_COMMIT)` | the main commit the harness is pinned at | `git log` of main when the controls pass |
| `TODO(HARNESS_TREE_SHA)` | `git rev-parse <commit>:research/next-paper/seeded-referee/harness` | that commit |
| `TODO(PROBE_V4_SHA)` | sha256 of `probe/v4/PROBE.md` | the v4 probe rerun, on main |
| `TODO(TRUTH_JSON_SHA)` | sha256 of `probe/v4/truth.json`, as listed in `probe/v4/SHA256SUMS` | the v4 probe rerun |
| `TODO(PLANT_PY_SHA)` | sha256 of `probe/plant.py` as the rerun runs it | the v4 probe rerun |
| `TODO(QB_ROUTE_KINDS)` | the claim kinds whose literal has an `os_refute` route | the v4 probe rerun's Q-b rows |
| `TODO(D_SHRINK_TABLE)` | per refutation base: the store-stated sub-range where P holds, or "skip" | the store, committed before the draw |
| `TODO(ATOM_QUOTA)` | the quota q_a per confirmatory atom | the supply decision (section 8) |
| `TODO(SUPPLY_N_TRUE)` | the target number of TRUE confirmatory plants | the supply decision (section 8) |
| `TODO(POWER_SIM_SHA)` | sha256 of the power simulation's output | committed with the supply decision |
| `TODO(NI_METHOD)` | the paired non-inferiority interval method | the team (Question 10) |
| `TODO(FAITHFUL_SPLIT)` | rewrites vs unmutated texts in the 100 faithful items | the team (Question 7) |
| `TODO(FAITHFUL_RULES_SHA)` | sha256 of the faithful-item rewrite rule file | committed after B1 is pinned |
| `TODO(B1_SHA)` | sha256 of B1's program as the clean room wrote it | the B1 clean-room run |
| `TODO(SLOT_LIST)` | the slot vocabulary of the referee prompt's `site` | the team (Question 5) |
| `TODO(REFEREE_PROMPT_SHA)` | sha256 of this study's referee prompt | the prompt file, committed |

Fixed now (no token): arm S's writer prompt sha256 (section 7), the seeds SEED_W, SEED_P, SEED_R and SEED_B
(sections 7, 8, 11, 12), the heartbeat budgets (section 6), the superbee clusters (section 5).

Records made after signing carry no token here; each is committed at its step of section 15's order and cited by
sha256 in the report: the base writer run and its labels, the census on the bases, the draw and its key, the
draw's truth table, the supply check, the faithful items with their proofs, the referee key, the pilot and main
referee runs.

## Amendments

None.

## Revisions of the draft

- Skeleton, unsigned, 2026-12-16: first text, written from the team's decisions; every value not yet known is a
  `TODO(...)` token (section 17); open points are in "Questions for the team". No run of any kind has been made for
  this study.

## Questions for the team

Points where the team's decisions and the repository disagree, or where the decisions leave something open. None is
resolved in the text above beyond the provisional wording each one names.

1. **The 20 arm S texts vs base eligibility.** Section 2 calls them "20 faithful writer-surface texts with Lean
   labels", but by Lean's labels only 17 (15 draw clusters) are MATCH, OS-PROVED or LC-PROVED (`probe/PROBE.md`,
   judgement call 1): pilot 2 w01 is UNDECIDED, w03 STRUCTURE_DIFFERS, w09 POLE-ONLY. Under section 7's rule ("any
   other label = natural error") w03 and w09 would be reported as natural errors, which arm S did not find (w09 is
   POLE-ONLY, unscored; GO-NO-GO.md: 0 errors). Should STRUCTURE_DIFFERS and POLE-ONLY bases be "listed and
   dropped" like UNDECIDED, rather than called natural errors? And is "20" in section 2 to read "17 eligible"?
2. **Which truth table.** The decisions name `probe/v4/truth.json`, the probe's. The study's own plants (drawn on
   the eligible bases after the new writer run) need a truth table by the same rules, committed before any
   rater. Is the probe's plant set the study's draw (the probe rerun then runs after the base writer run), or does
   the draw get its own table (e.g. `draw/truth.json`, with a token of its own)? The order in section 15 assumes
   the probe rerun comes before signing, so the second.
3. **Clusters.** The draw caps and the census gate use `population.txt` clusters (as the census and probe do); the
   statistics use spec files, as decided. Several draw clusters share a spec file (and one spec file has units in
   several strata), so the two differ. Is that intended, or should the cap be per spec file too?
4. **Are OS-FALSE / LC-FALSE plants targets?** The definition ("Lean-certified non-equivalent") includes them (Lean
   refutes the plant; the reference is a store theorem, some only store-verified), and section 4 says so. They fall
   in the FALSE stratum, so they do not enter the confirmatory pool either way.
5. **Slot vocabulary and the planted term.** The decisions fix `"site": {"slot", "lean_term"}` but not the list of
   slots, nor the planted term of a deletion (N-drop-neg removes the `¬`; Q-a / Q-b move binders, so no single
   plant-side span contains the change). Provisional reading: the slot names the part of the split (parameter
   block, a parameter hypothesis, a body leaf, the leading negation), and the planted term is the smallest
   plant-side subterm containing every changed token (for a deletion, the subterm the `¬` was removed from). To be
   fixed in TODO(SLOT_LIST) and in the planting script's key.
6. **D on refutations: "where the store says which sub-range P holds on".** Which store record counts (a VERIFIED
   unit of the same scheme over the sub-range, as cl59's LMP on [0, 1]; a spec's own range; a Lean store theorem)?
   TODO(D_SHRINK_TABLE) needs that rule before the draw.
7. **Faithful items: the split** between Lean-proved rewrites and unmutated texts, and how many per base or cluster.
8. **Quotas per atom** (TODO(ATOM_QUOTA)) and their relation to SUPPLY_N_TRUE. The TRUE supply will come mostly from
   D on VERIFIED bases (narrowed ranges are implied by the base) and from O / C plants on conservation units (a
   flux-form update stays conservative); N-drop-neg, D on refutations and most Q-b plants are FALSE by
   construction. So the confirmatory TRUE pool may hold almost no N or Q-b plants. Is that intended, and are the
   quotas set on plants drawn or on expected TRUE plants? The section 8 redistribution is "in proportion to the
   open atoms' quotas"; the decisions say "in proportion" without saying of what.
9. **Which unit of a new cluster** the base writer writes (section 7 uses a seeded choice, SEED_W), and the seed
   strings in general (we wrote fixed strings with no date; arm S's carried a date).
10. **The NI test method** (TODO(NI_METHOD)): which paired interval the power simulation assumed (e.g. Tango's
    score interval, or a Wald interval on the paired difference) and whether the primary is per plant or
    cluster-adjusted at <= 2 per cluster per atom.
11. **Controls-v4 contents.** The brief points to `harness/controls-v4/README.md` and `COMPARE.md`; on main the
    folder holds only `c3-polarity-check/` (its README says no C1-C5 suite was run). The precondition of section 13
    stands, but which controls make up "the v4 control suite" (arm S's C1-C5 and D1 rerun on v4?) is not written
    anywhere yet.
12. **The probe gate's wording.** Section 5 reads "each counted separately" as three separate 1/3 tests (UNDECIDED,
    EQUIVALENT, STRUCTURE_DIFFERS). The first probe gated on (EQUIVALENT + UNDECIDED) together. Confirm the
    separate reading (it is looser than a pooled share: two categories at 30% each would pass).
13. **N on writer texts.** Under v4 an N-drop-neg plant on a writer text is a target only if `pol_dom` and `pol_eq`
    are proved against the reference; the first probe found both writer-text N plants without a certificate under
    the older identical-bodies rule (it named a "chain certificate" as an alternative). If v4 cannot certify them,
    the N-drop-neg plants on writer texts will not be targets and N's targets come mostly from N-flip; is that
    acceptable, or should the chain certificate count?
