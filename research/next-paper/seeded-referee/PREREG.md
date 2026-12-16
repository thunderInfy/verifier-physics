# Preregistration: the seeded-mutant referee study

Status: DRAFT (unsigned)

This is a skeleton. Every section whose content does not depend on numbers we do not have yet is written in full;
every value we do not have yet is a visible token `TODO(NAME)`, listed with its source in section 17. Signing
replaces the status line above with the signed one (the line then begins with the word Status, a colon and SIGNED),
and `tests/test_prereg_placeholders.py` fails on any signed `PREREG*.md` under `research/` that still holds a
`TODO(` token outside its revisions section. Of this study, only the plant probe has run (section 5); no plant has
been drawn and no writer, referee or baseline run made.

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
  9 scored units in pilot 2; pilot 1's 0 of 10 is exploratory). By-product: 20 writer-surface texts (20 units, 18
  clusters) with Lean labels (`census/CENSUS.md` section 2), of which 17 (15 draw clusters) are usable by the first
  probe's labels (`probe/PROBE.md`, judgement call 1; pilot 2 w01 UNDECIDED, w03 STRUCTURE_DIFFERS, w09 POLE-ONLY:
  dropped, not errors); the relabel by the pinned harness decides (section 7).
- **Polarity audit** (`../fresh-writer/OPEN.md` item 36; `../audits/polarity/REPORT.md`): the old polarity MISMATCH
  was syntactic, not a certificate; no past certified label was affected. The v4 comparator certifies polarity
  (`harness/CHANGES.md` section 5; `harness/controls-v4/c3-polarity-check/README.md`).
- **The first plant probe** (`probe/PROBE.md`): labelled by the frozen arm S harness, before v4. It is the
  provisional record that shaped the rules of section 5. Its numbers are context only; none of them is a number of
  this preregistration. The v4 probe rerun (section 13) is the record the rules are gated on.

## 3. Scope

Verbatim, and printed in the paper beside the headline:

> The result holds for mutants produced by the five planted rule families on writer-surface bases, rated under
> referee prompt 6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516. It makes no claim about natural writer errors, which arm S did not produce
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
and are targets; they fall in the FALSE stratum, outside the confirmatory pool (section 6).

**Faithful item.** An item a correct referee should pass: section 9.

**Catch, false alarm, located.** Section 11.

**Clusters.** Two notions, kept apart. A *draw cluster* is `population.txt`'s cluster column (same store statement;
the census and the probe use it); the draw caps (section 8) and the census gate count draw clusters. An *analysis
cluster* is a spec file (`spec_file` of the unit's key in `../fresh-writer/harness/data/store_units.json`, as
`census/CENSUS.md` judgement call 10 resolves it); every per-cluster rate and bootstrap of section 12 uses analysis
clusters. The two differ on purpose: the draw cap stays per draw cluster because that is what the draw controls;
analysis clusters are coarser (several draw clusters share a spec file), so the bootstrap over spec files absorbs
the dependence between plants on a shared spec. Every n is printed with its effective n, the number of spec files,
beside it.

## 5. Atoms and their rules

> **SUBJECT TO THE RERUN.** The rules below are those the v4 probe rerun implements. An atom's rule fails its gate
> if (UNDECIDED + EQUIVALENT + STRUCTURE_DIFFERS) / n > 1/3, pooled over the three categories, with OS-PROVED
> counted in EQUIVALENT (section 4); each category is also reported separately. If the rerun shows that a rule fails
> its gate, the rule changes BEFORE signing and this section is revised. The probe gate applies the v4 probe's
> numbers, cited by TODO(PROBE_V4_SHA) (the sha256 of `probe/v4/PROBE.md`). The first probe's gate
> (`probe/PROBE.md`: (EQUIVALENT + UNDECIDED) / n, without STRUCTURE_DIFFERS) is not this gate.

Every plant is a text edit of its base: only the planted tokens change, the rest keeps the writer's surface
(`probe/PROBE.md`, judgement call 2; `probe/plant.py` `check_plant`). Rule code: `probe/plant.py`, `probe/v4/plant4.py`
and `probe/key.py` (section 11), pinned by TODO(RULES_SHA), the sha256 of `probe/v4/RULES.SHA256SUMS`, which lists
the three; function per atom as named below; the older mutation operators of `harness/mutants.py`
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
    cl59, `nu ≤ 2` -> `nu ≤ 1` (Lax-Friedrichs has the local maximum principle on [0, 1]). A sub-range counts only
    if a VERIFIED store unit of the same scheme states P on it, or a Lean store theorem does; a spec's own range
    alone does not count. Otherwise the site is skipped (no guessing). The sub-range table is
    `probe/v4/d_shrink.json`, from the v4 probe rerun, cited by its sha256 TODO(D_SHRINK_TABLE).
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
  in the conclusion. Rule unchanged. A polarity plant is a target only with the v4 polarity certificate (section 4);
  no other certificate (such as the first probe's "chain certificate") counts. N-drop-neg plants are FALSE by
  construction in any case, so this touches only targets in the FALSE stratum.
- **H is CUT.** 4 draw clusters in the population (`census/CENSUS.md` section 1), below the floor of 7. Its sites
  (the `MonotoneOn3` domains) fold into D; adding a hypothesis is 10.ii's family.

The **confirmatory atoms** are O, C, D, Q-b and N. Q-a is the anchor.

## 6. Truth strata

Plants are stratified by truth, decided by direct Lean routes before any rater sees anything: TRUE / FALSE / UNKNOWN
(UNKNOWN-timeout vs UNKNOWN-exhausted). Strata are NEVER pooled.

- The CONFIRMATORY catch endpoint is the TRUE stratum: true-and-non-equivalent plants, which need reading against the
  source; this is the shape 10.ii's natural family took. The FALSE stratum is secondary: reported, not tested.
  UNKNOWN: reported, never confirmatory. Q-a: the anchor, outside the pool, in whichever stratum it falls.
- The probe's truth table `probe/v4/truth.json` is committed, its sha256 in `probe/v4/SHA256SUMS`, cited as
  TODO(TRUTH_JSON_SHA). It gates the RULES only (section 5). The study's own draw (section 8) gets its own table,
  `draw/truth.json`, made by this section's rules (same routes, same budgets, same columns), committed with its
  sha256 in `draw/SHA256SUMS` before any rater sees a plant (a post-signing record, section 17). No plant is
  reclassified after referee output.
- TRUE means "Lean proved it within the budget", so the stratum leans toward plants that are easy to prove. O and C
  TRUE plants (a perturbed scheme that keeps the property) are statements about a different scheme from the source;
  a term diff against the source catches them, and B1 is expected to do well there. We never call them subtle.
- N-drop-neg plants, D plants on refutations and most Q-b plants are FALSE by construction, so the TRUE
  confirmatory pool is expected to be mostly O, C and D-narrowing plants: atoms a term diff can find. Where that
  expectation holds, the catch non-inferiority test (section 12) shows that judgement does not cost catches (the
  rater keeps at least about 0.85 of what a diff catches); in every case the false-alarm primary is what carries the
  claim that the rater judges meaning. The realised share is printed in the headline, and the headline's wording
  follows it (section 16, {catch_note}).
- The FALSE-stratum catch per atom (N, Q-b, D on refutations), with B1's beside it, is where a judgement advantage
  could show. It is reported, never tested, and never quoted as a result.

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
  `../fresh-writer/`) plus a new writer run, the base writer run, with arm S's writer prompt and settings (PREREG-S
  sections 5 and 15: `writer-prompt.md` sha256 `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf`,
  Codex `gpt-6.3-astra`, effort high, clean room). The run produces bases only; its texts are never scored as a writer
  arm.
- **The base writer run covers every draw cluster without a usable arm S base**: 73 less the 15 clusters with a usable
  arm S base (first probe's labels, `probe/PROBE.md` judgement call 1), so 58 clusters. Of these, 56 get a selected
  unit. 2 stay uncovered: cl65 and cl71, each holding a single population unit, which is pilot 2's dropped text (cl65:
  w03, STRUCTURE_DIFFERS; cl71: w01, UNDECIDED), so the never-rewrite rule below leaves no candidate. Both are
  refutation / monotonicity clusters, so that stratum has 2 fewer clusters with a base. cl07 (pilot 2 w09, POLE-ONLY)
  has other rows and gets a new unit.
- **Selection.** In each such cluster the unit is the one with the smallest `sha256(SEED_W + "\n" + <unit id>)`,
  SEED_W = `seeded referee bases`, among the rows NOT already written by arm S. A unit the writer has already written
  is never rewritten (that would be redraw-until-usable). A cluster with no such row stays uncovered and is listed in
  `bases/uncovered.txt`. The selected units are `bases/units.txt`, sha256
  `cad628f5b46217748c6223aa821b37341796b977372ad06989294faf7396fec0`, added on main in commit
  `59f8ce07fe8fc0bc23cf20bc78d72ae64f7f8bf6` (`bases/select_bases.py`; staging record `bases/STAGING.md`). If the v4
  relabel rescues pilot 2 w01, w03 or w09, that cluster simply has two bases, which the draw rule (section 8) already
  handles.
- **Run split.** ceil(N/25) runs (arm S's at-most-25 rule), earlier runs one unit larger (19, 19, 18 at N = 56),
  named k1, k2, ..., units assigned in the same SEED_W hash order.
- **Commitments:** the selected units and the stage manifests' sha256 and staged-tree digests (staged twice,
  byte-identical) are committed before the run; the manifests after it. The reason: main is public and the clean room
  shares the network (arm S's rule, `../fresh-writer/OPEN.md` item 31).
- **When.** The base writer run comes after signing (section 15's order). The reason: the rule file and the quotas are
  fixed before any base text is seen. The cost is that the >=50-base constraint is contingent at signing, which
  section 8 covers.
- **Eligibility, fixed before the writer run.** A base is usable only if Lean labels it MATCH, OS-PROVED or LC-PROVED
  against its reference, by the harness at TODO(HARNESS_MAIN_COMMIT) (the 20 arm S texts are relabelled by it); a
  BINDER-ORDER base is usable as faithful material only (below). A
  base with a CERTIFIED error label (MISMATCH in any direction, OS-FALSE, LC-FALSE) is a natural error: reported
  with its unit id, never mutated, never faithful, never pooled. A base with an UNCERTIFIED non-usable label
  (UNDECIDED, STRUCTURE_DIFFERS, POLE-ONLY, a timeout, HARNESS_ERROR) is listed and dropped, with no natural-error
  claim.
- **BINDER-ORDER bases: faithful material only.** BINDER-ORDER is a full Lean certificate (the four binder
  obligations proved; arm S's scorer counts it as faithful), so such a base is a correct text. But plants are labelled
  against the reference under the identity binder map, so on such a base every plant would inherit the base's binder
  MISMATCH, and that witness would certify nothing about the plant. Rule: a BINDER-ORDER base is usable as FAITHFUL
  material only (its unmutated text, and rewrites proved against the base itself, section 9). It counts toward the
  >=50-base faithful constraint (section 8), never receives plants, is not in the census on the bases, and carries no
  natural-error claim.
- **Census on the actual bases.** `census/census.py`'s counts, rerun on the eligible bases, are committed before the
  draw (a post-signing record, cited by sha256 in the report).

## 8. Census gate, draw and supply

**Census gate.** Every confirmatory atom needs at least 10 draw clusters with an eligible site on the eligible bases
(for O and C, superbee bases excluded). The rule, exactly:

1. Each confirmatory atom a has a planned quota q_a of plants, TODO(ATOM_QUOTA), set on the EXPECTED TRUE yield per
   atom from the v4 probe rerun (not on plants drawn), and m_a, its count of eligible draw clusters on the bases. Its
   capacity c_a is the number of plantable bases for atom a summed over its eligible draw clusters, at most 2 per
   cluster (a BINDER-ORDER base is not plantable, section 7), so a cluster whose second base is BINDER-ORDER counts
   1. Where a cluster has two bases, they are ordered by `sha256(SEED_P + "\n" + <base id>)` (SEED_P as in "The draw"
   below); the "second base" is the later one.
2. An atom with m_a >= 10 is *open*. An atom with m_a < 10 is drawn at min(q_a, c_a) and its shortfall is
   s_a = q_a - min(q_a, c_a).
3. The total shortfall S = sum of s_a is redistributed to the open atoms in proportion to their quotas q_a, that is,
   to their expected TRUE yields (step 1): atom a gets S q_a / Q_open (Q_open = the sum of the open atoms' quotas),
   rounded down, and the leftover plants go one at
   a time to the open atoms in order of the largest remainder (ties: the order O, C, D, Q-b, N).
4. No atom exceeds its capacity c_a. An open atom pushed past c_a is cut to c_a, and its excess is redistributed
   again by step 3 among the open atoms still below capacity, until nothing is left or every open atom is at
   capacity; what is then left is reported as unplaced.
5. An atom with m_a < 10 stays in the draw and in its per-atom rows; its plants are in the confirmatory pool only if
   they are in the TRUE stratum, like every atom's.

**The draw.** Per atom, draw clusters in the order of `sha256(SEED_P + "\n" + <atom> + "\n" + <cluster>)`, SEED_P =
`seeded referee plants`; one plant per cluster per round, a second round only to reach the quota; within a cluster
with two bases the second plant goes on the second base; the site within a rule arm drawn the same way (keyed by base
and site). BINDER-ORDER bases get no plant (section 7): if a cluster's second base is BINDER-ORDER, that base gets no
plant, so the cluster gives one plant per atom; if a cluster's ONLY base is BINDER-ORDER, the cluster gets no plant
and is listed with its reason in the coverage record (not in the census on the bases, which records natural errors;
section 7). The coverage record is `bases/coverage.txt`, a post-signing record committed with the base labels: every
draw cluster with no plantable base, with its reason (the clusters of `bases/uncovered.txt`, and any cluster whose
only base is BINDER-ORDER). No plant is redrawn for any Lean outcome. The plant list, with its key, is committed
before the truth probe runs on it (a post-signing record). Its truth table is `draw/truth.json`, made by section 6's rules (same
routes, same budgets, same columns) and committed with its sha256 in `draw/SHA256SUMS` before any rater sees a plant
(a post-signing record; the probe's `probe/v4/truth.json` gates the rules only).

**Supply decision (after the v4 probe numbers, BEFORE any referee run).** Made from the v4 probe's TRUE yield per
atom, and written in here before signing (so its tokens are filled at signing). Target: TODO(SUPPLY_N_TRUE) TRUE
confirmatory plants (planning value 100-120, section 12), at most 2 per draw cluster per atom.

A second constraint stands beside SUPPLY_N_TRUE: the 100 faithful items at most 2 per base (section 9) need at least
50 eligible bases (BINDER-ORDER bases count here, section 7). There are 17 now (section 2); the 56-unit base writer
run (section 7) at arm S's rate of 17 usable in 20 gives 56 x 17/20 ≈ 48 more, so about 65 in all. This is an
expectation at arm S's rate, not a guarantee: the planned texts are 20 + 56 = 76, of which at most 73 can be usable
(17 + 56), and the count is known only after the base writer run, which comes after signing (section 7). If fewer
than 50 bases are eligible, the faithful n shrinks to 2 x (eligible
bases), the false-alarm power is recomputed at that n and printed in the abstract; no base gets a third faithful
item.

If the eligible TRUE supply of the draw falls short, in this order:

1. more bases (a bigger writer run; keeps clusters independent);
2. 3 per draw cluster per atom, with a cluster bootstrap and the effective n stated;
3. a smaller-n confirmatory test, with its power printed in the abstract, not in a footnote.

Strata are never pooled to make up the number. Which step was taken, with the numbers it rests on, is a dated record
committed before the ceiling pilot and named in the abstract.

## 9. Faithful items (n = 100, or 2 x the eligible bases if fewer than 50: section 8)

- **Rewrites.** Lean-proved rewrites of eligible bases with a large surface change: `sqrt(x^2)` <-> `|x|` <-> `max x
  (-x)`; the min / max limiter forms; vacuous binders; a lambda vs its beta-reduced form; conjunct order; `¬ (a < b)`
  <-> `b ≤ a`, with the polarity certificate showing equivalence. Each rewrite carries a Lean proof of `base ↔
  rewrite` at the budget of section 6; a rewrite whose proof fails is not used (and is listed). The rewrite rules are
  written in a rule file, TODO(FAITHFUL_RULES_SHA), committed after B1 is pinned (section 10).
- **Unmutated writer texts**: eligible bases as they are.
- The split between the two kinds: 50 Lean-proved rewrites and 50 unmutated texts, at most 2 faithful items per
  base. If fewer than 50 bases are eligible, section 8's second supply constraint applies (n = 2 x the eligible
  bases; no third item per base).
- **Claim-invisible class** (w10's `(u - u)`, a rewrite whose change cannot affect what the claim says): reported
  separately, in no rate.

## 10. Baselines

- **B0**, naive normalise-and-diff: a floor only, reported, never tested.
- **B1**, the comparison: a normaliser written blind by a clean-room Codex worker from the spec format, the statement
  syntax (the Lean statement forms of the library), the referee task text and example pairs. It never sees the
  faithful-item rule file or the planting rules. It is sha-pinned, TODO(B1_SHA), before the faithful items exist.
  B1's author is a clean-room Codex worker on `gpt-6.3-astra` at effort high, the same model and effort as the
  confirmatory rater (section 11); its brief is `b1/brief-b1-cleanroom.md`, with `b1/README.md` (paths under this
  directory). G1-enc example pairs are allowed only after a script checks that no example pair is an instance of a
  faithful-item rewrite rule (that script and its output are committed beside B1's brief). The B1 example pairs
  include instances resembling the planted atoms (`b1/examples/INDEX.md` tags each pair with the atom it resembles,
  or none, committed before B1 is written); this strengthens the comparison and is disclosed. The reason: a stronger
  B1 makes both claims harder to win (the rater's false alarms must be below B1's, its catch non-inferior to B1's),
  and a practitioner would test a diff tool on typical mistakes. All reference sides of the example pairs come from
  one claim kind, the four `MonotoneOn3` units of arm 10.ii (the only G1-enc statements the term parser reads), and
  no side of any pair equals a population reference, a pilot statement or a plant; the checker,
  `b1/check_examples.py`, enforces it. B1's output has the referees' form
  (section 11: a verdict per unit and its issues with sites), so the same script decides its catches.
- **Reference-access B1**: the same program given the reference statement as well; reported as an upper bound.
- B1's per-atom catch is preregistered next to the raters', so the paper can say where judgement mattered.

## 11. Referees and what counts as a catch

- **Prompt.** `referee-prompt.md` in this directory, sha256
  `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516` (this revision's commit), written by
  `referee_prompt.py` from arm S's brief `../fresh-writer/referee-prompt.md` (sha256
  `bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77`, checked by the script) with ONE change, the
  diff below and nothing else: each issue of the output schema gets `"site": {"slot": "...", "lean_term": "..."}`,
  and one paragraph after the schema defines the slot kinds, asks for the smallest Lean subterm that contains
  everything objected to, copied verbatim from part 1, as `lean_term`, and allows at most 3 issues per unit.
  Everything else is arm S's brief byte for byte: "Some bundles may contain errors, possibly none." and the "compare node by node" step are kept (we
  measure the referee we have); `{N}` and the unit table are filled per bundle as in arm S. A slot is one of four
  kinds, the parts of the statement split. The slot list, verbatim as the prompt writes it:

  ```text
  - `parameters`: the binder block;
  - `hypothesis`: one hypothesis;
  - `body`: the conclusion;
  - `negation`: whether the statement begins with `¬`.
  ```

  Slot kinds carry no index: a referee that miscounts leaves would miss while B1, a script, never miscounts; the
  planted term does the localising. The `negation` line is not the first wording ("the statement's leading `¬`,
  present or missing"): the leak check judged "missing" a steer toward the atoms that remove a leading `¬`
  (`referee-prompt-check.md`, (b)). The diff, `referee_prompt.DIFF` verbatim (`test_referee_prompt.py` checks it
  against this block, and that the prompt changes only these two places):

  ```diff
  @@ referee-prompt.md l.144-144 @@
  -          "lean_quote": "the Lean text, with file:line"
  +          "lean_quote": "the Lean text, with file:line",
  +          "site": {"slot": "parameters | hypothesis | body | negation", "lean_term": "Lean text, verbatim from part 1"}
  @@ referee-prompt.md l.154-154 @@
   ```
  +
  +Each issue's `site` says where it is in part 1. Its `slot` is one of:
  +
  +- `parameters`: the binder block;
  +- `hypothesis`: one hypothesis;
  +- `body`: the conclusion;
  +- `negation`: whether the statement begins with `¬`.
  +
  +As its `lean_term`, quote the smallest Lean subterm that contains everything you object to, copied verbatim from part 1.
  +List at most 3 issues per unit.
  ```

  The `lean_term` line first read "quote the smallest Lean subterm you object to"; it was changed because, where the
  planted term is large (O-swap swaps states everywhere in a leaf, so the planted term is the whole leaf), "the
  smallest subterm you object to" invites a partial quote that fails the catch rule's lower bound, a handicap B1, a
  script, does not have.

  The leak check of the added lines (PREREG-S section 10's rule: they name no planted rule, no atom and no error
  family) is `referee-prompt-check.md`: a word list from the atoms and the planting rules, each added line against
  each atom and section 9's faithful-rewrite families, and a blind Codex run; its dated last section checks the
  changed `lean_term` line the same way.
- **Catch** = verdict `mismatch` AND some listed unit issue (never `overall_notes`) has `slot` equal to the planted
  slot kind AND the planted term is a substring of its `lean_term` AND its `lean_term` is a substring of the plant's
  `slot_text`, all after normalisation (below); decided by script. The planted term is the smallest plant-side
  subterm containing every changed token. slot_text is the enclosing part of the split: for body, the maximal
  real-valued leaf the edit is in (the leaf probe/plant.py edits); for hypothesis, that hypothesis; for parameters,
  the parameter block; for negation, the whole statement. In general, for slot = body, slot_text is the maximal
  real-valued leaf containing the edit if there is one, else the smallest Prop-valued subterm of the conclusion
  containing it (e.g. an order-relation flip of atom N: the atomic relation); planted_term as above. The key writes
  slot, planted_term and slot_text per item (probe/key.py); the catch script imports key.normalise. The upper bound
  (`lean_term` within `slot_text`) is there because without it, quoting the whole statement would always locate.
  Three cases are stated after this rule:
  - **Negation, by effect.** Any plant that changes whether the statement begins with `¬` gets slot = negation, even
    when other tokens change too. This covers Q-b, which drops the leading `¬` and adds an inner one, and N-drop-neg.
    For slot = negation plants, located = some listed unit issue has slot `negation`, and catch = verdict `mismatch`
    AND located; there is no term test (no lower bound, no upper bound). The reason: a statement has one leading `¬`,
    so the slot kind already localises; the planted term would be nearly the whole statement, and requiring it to be
    quoted would measure quoting, not judgement. The key still writes slot, planted_term and slot_text for the record.
  - **Q-a.** Q-a plants get slot = parameters, planted_term = the changed quantifier with its bound variable, and
    slot_text = the whole statement. Q-a location is loose by design: a referee that quotes the whole statement is
    located on Q-a. Q-a is an anchor outside the confirmatory pool (section 5), so this costs nothing confirmatory;
    the report says it once.
  - **Edits spanning two parts.** Any other plant whose edit spans two parts of the split makes `probe/key.py` raise;
    such plants are listed in the key's record, never silently assigned a slot.
- **The key's code.** `probe/key.py` is a pure function of (base, plant) that the team adds after the probe rerun;
  `probe/plant.py` and `probe/v4/plant4.py` stay as the rerun ran them. The three files are pinned together by
  TODO(RULES_SHA) (section 5). `probe/key.py` and its records `probe/v4/SITES.md` and `probe/v4/sites.json` come from
  the team's key.py follow-up, which also writes `probe/v4/RULES.SHA256SUMS`; none of these exists yet.
- **Normalisation** (`key.normalise`: one function, used by the key, the raters' scoring and B1's): whitespace
  collapse, plus exactly these ASCII / Unicode alias pairs:
  - `≤` `<=`
  - `≥` `>=`
  - `→` `->`
  - `↔` `<->`
  - `∧` `/\`
  - `∨` `\/`
  - `∀` `forall`
  - `∃` `exists`
  - `λ` `fun`

  `!` (Bool.not) and `!=` (bne) are NOT aliases of `¬` and `≠`: a referee writing them has written a different term.
  The reason for the pairs: a script baseline never writes the other spelling, so an un-normalised match would bias
  against the LLM.
- **Sensitivity row, location dropped**, beside the catch rate: catch = verdict `mismatch` alone, per rater and for
  B1.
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
  (b)-(i). The key (labels, truth, planted slot, term and slot_text per item, shares) is committed before any referee run.

## 12. Statistics

- **Primary: false alarms.** On the n = 100 faithful items (fewer only by section 8's second supply constraint),
  rater (Codex) vs B1, paired: exact one-sided McNemar per item on the discordant pairs (b = B1 alarms and the rater
  does not; c = the rater alarms and B1 does not; p = P(Bin(b + c, 1/2) >= b)), alpha 0.05. The claim: the rater's
  false-alarm rate is below B1's. Sensitivity row beside it: the same paired difference with a percentile cluster
  bootstrap over spec files (the method of "Grain" below).
- **Co-primary: catch non-inferiority** on the TRUE stratum of the confirmatory atoms: the lower one-sided 95% bound
  on (rater − B1) catch, from the percentile cluster bootstrap over spec files, B = 10000, SEED_B (the method of
  "Grain" below), must exceed −0.15. Sensitivity row beside it: a per-plant Tango score interval. No Wald interval
  is used.
- **The claim needs BOTH** (intersection-union; no alpha split). The reverse direction (rater worse than B1) is a
  reported result, not a test.
- **Power** (rater correlation 0.3, margin 0.15; planning values from a per-plant Wald simulation that treats plants
  as independent; optimistic, since one cluster can contribute up to 2 plants per atom; the final n comes from the
  supply decision of section 8): NI at true catch 0.6: n 100 -> 0.83, n 120 -> 0.88; at 0.7: n 100 -> 0.87, n 120
  -> 0.92; at 0.85: n 100 -> 0.97. False alarms 0.25 -> 0.10: power 0.83 at n 80, 0.95 at n 120. The minimum
  detectable false-alarm gap is about 15 points; smaller gaps are reported as unresolved.
- **Power simulation, before signing.** A simulation on the EXPECTED structure: the population's draw cluster ->
  spec-file map, the v4 rerun's expected TRUE yield per atom, and the faithful n from the expected base count (section
  8), at rater correlations 0.3 and 0.6. The script, its inputs and its seed are pinned; its output is cited by
  TODO(POWER_SIM_SHA). The same simulation resampled on the ACTUAL draw's spec-file structure is a post-signing record
  (section 17), printed beside it; it never changes n or the test.
- **Agreement between raters:** raw agreement and PABAK beside Cohen's kappa. Degenerate case, named now: if a rater
  gives 0 of one verdict on a set (no `mismatch`, or only `mismatch`), kappa is undefined or 0; we print "kappa
  undefined (<rater> has no <verdict>)" or the 0 with that reason, and raw agreement and PABAK carry the comparison.
- **Grain.** Every rate is reported per unit (k/n, exact two-sided 95% Clopper-Pearson) and per analysis cluster
  (spec files; cluster mean of unit outcomes, percentile cluster bootstrap, B = 10000, PREREG-S section 11's method
  with SEED_B = `seeded referee cluster bootstrap`), with m beside it; rates with no event get PREREG-S section 11's
  one-sided bound. Per atom, per stratum, per rater and for B0, B1 and reference-access B1. Every n is printed with
  its effective n (the number of spec files) beside it (section 4).
- **Test-retest** (from the ceiling pilot, section 14): per rater, raw agreement and kappa between its two runs.

## 13. Preconditions (blocking)

- The v4 control suite has passed: `harness/controls-v4/SHA256SUMS`, sha256
  `463855a357ece72def955a7080af97222f73524026a5d1d524052fb98f6f3e69` (main commit
  `1b138c98107d64ddcd52910d8849f1874765fdaa`). No seeded run is scored against an uncertified comparator. "The v4
  control suite" is arm S's controls C1-C5 and D1 rerun in the v4 tree at N and 2N heartbeats, with inputs
  byte-identical to v3c's and a population map byte-identical to v3c's, compared against v3c and the signed
  revision-9 run, every change traced to a rule; recorded in `harness/controls-v4/` `README.md`, `COMPARE.md` and
  `SHA256SUMS`. The v4 tree's regenerated population map differs from v3c's only in its `population_sha256` header
  (the cluster column added to `population.txt` is never read by the map); all 108 entries are identical, and the
  suite keeps v3c's bytes, whose hash is the one pinned in `harness/score.py`.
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
  and the census on the bases committed -> draw committed -> truth probe on every plant, its truth table
  `draw/truth.json` committed with its sha256 in `draw/SHA256SUMS` -> supply check (section 8's steps if short) ->
  faithful items built and proved -> key committed -> ceiling pilot (raters twice, B1) -> pilot check (section 14)
  -> main referee runs -> scoring once.

## 16. The headline, whatever the outcome

Fields in braces are filled from the scores; the confirmatory numbers are always the Codex rater's.

**Both pass.** On {n_f} faithful Lean statements whose surface we changed, the referee (Codex gpt-6.3-astra, effort
high) flagged {fa_r} and a term-diffing baseline written blind flagged {fa_b1} (exact McNemar p = {p}). On {n_t}
planted errors ({composition}) that Lean proved to be true statements but not the source's claim, the referee caught
and located {c_r} against the baseline's {c_b1}; the lower bound of the difference, {lb}, is above the margin of
-0.15. So, on these planted families, the referee keeps quiet where term diffing raises an alarm, without losing
catches. {catch_note} {scope}

**False alarms pass, non-inferiority fails.** The referee flagged {fa_r} of {n_f} faithful statements against the
baseline's {fa_b1} (p = {p}), but on the {n_t} true-and-wrong plants ({composition}) it caught {c_r} against the
baseline's {c_b1}; the lower bound of the difference, {lb}, does not clear -0.15. It is quieter than term diffing,
and we cannot rule out that it misses more. Per atom: {per_atom}. {catch_note} {scope}

**False alarms fail.** The referee flagged {fa_r} of {n_f} faithful statements and the term-diffing baseline
{fa_b1} (p = {p}): we could not show that it raises fewer false alarms than the baseline{, and the observed
difference is below the minimum detectable gap of about 15 points}. Its catch on {n_t} true-and-wrong plants
({composition}) was {c_r} against {c_b1} (reported, not claimed). {catch_note} {scope}

**Underpowered.** The supply gave {n_t} true-and-wrong plants ({composition}), fewer than the {SUPPLY_N_TRUE} we
planned; at this n the non-inferiority test had power {pow} at a true catch rate of {p0}. {result in the words of
the matching outcome above}. A non-significant result here is not evidence of inferiority. {catch_note} {scope}

{composition} is the atom composition of the TRUE stratum, plants per atom ("O {n_O}, C {n_C}, D {n_D}, Q-b {n_Qb},
N {n_N}"), printed beside {n_t} in every variant.

{catch_note} is conditional on {diffable_share} (section 6), preregistered wording:

- {diffable_share} >= 1/2: "{diffable_share} of these plants are of atoms a term diff can find (O, C, D-narrowing), so
  the catch test shows that judgement does not cost catches on them; the false-alarm test is what carries the claim
  that the referee judges meaning."
- {diffable_share} < 1/2: "{diffable_share} of these plants are of atoms a term diff can find (O, C, D-narrowing); the
  catch result is reported per atom, and the false-alarm test is what carries the claim that the referee judges
  meaning."

{diffable_share} = (TRUE confirmatory plants of O, C and D on VERIFIED bases) / (all TRUE confirmatory plants),
printed in every variant. Q-a is outside the confirmatory pool, so it is in neither count. {scope} is section
3's three sentences.

## 17. Fixed inputs

Every token this draft holds, what fills it, and from where. All are filled before signing.

| token | what fills it | from |
|---|---|---|
| `TODO(HARNESS_MAIN_COMMIT)` | the main commit the harness is pinned at | `git log` of main when the controls pass |
| `TODO(HARNESS_TREE_SHA)` | `git rev-parse <commit>:research/next-paper/seeded-referee/harness` | that commit |
| `TODO(PROBE_V4_SHA)` | sha256 of `probe/v4/PROBE.md` | the v4 probe rerun, on main |
| `TODO(TRUTH_JSON_SHA)` | sha256 of `probe/v4/truth.json`, as listed in `probe/v4/SHA256SUMS` | the v4 probe rerun |
| `TODO(RULES_SHA)` | sha256 of `probe/v4/RULES.SHA256SUMS`, which lists `probe/plant.py`, `probe/v4/plant4.py` and `probe/key.py` (sections 5, 11) | the key.py follow-up after the v4 rerun, with a test that regenerating the plant list from main reproduces the rerun's ids, rules and texts |
| `TODO(QB_ROUTE_KINDS)` | the claim kinds whose literal has an `os_refute` route | the v4 probe rerun's Q-b rows |
| `TODO(D_SHRINK_TABLE)` | sha256 of `probe/v4/d_shrink.json` (per refutation base: the sub-range where a VERIFIED same-scheme store unit or a Lean store theorem states P, or "skip"; section 5) | the v4 probe rerun |
| `TODO(ATOM_QUOTA)` | the quota q_a per confirmatory atom, on the expected TRUE yield per atom | the supply decision (section 8), from the v4 probe rerun |
| `TODO(SUPPLY_N_TRUE)` | the target number of TRUE confirmatory plants | the supply decision (section 8) |
| `TODO(POWER_SIM_SHA)` | sha256 of the output of the pre-signing power simulation on the EXPECTED structure (population draw cluster -> spec-file map, the v4 rerun's expected TRUE yield per atom, faithful n from the expected base count; rater correlation 0.3 and 0.6; script, inputs and seed pinned; section 12) | committed after the supply decision, before signing |
| `TODO(FAITHFUL_RULES_SHA)` | sha256 of the faithful-item rewrite rule file | committed after B1 is pinned |
| `TODO(B1_SHA)` | sha256 of B1's program as the clean room wrote it | the B1 clean-room run |

Fixed now (no token): arm S's writer prompt sha256 (section 7), the seeds SEED_W, SEED_P, SEED_R and SEED_B
(sections 7, 8, 11, 12), the heartbeat budgets (section 6), the superbee clusters (section 5), the faithful split
(section 9), the non-inferiority method (section 12), the base writer run's selected units `bases/units.txt` (sha256
`cad628f5b46217748c6223aa821b37341796b977372ad06989294faf7396fec0`, main commit
`59f8ce07fe8fc0bc23cf20bc78d72ae64f7f8bf6`, section 7), and the v4 control suite: `harness/controls-v4/SHA256SUMS`
sha256 `463855a357ece72def955a7080af97222f73524026a5d1d524052fb98f6f3e69`, added on main in commit
`1b138c98107d64ddcd52910d8849f1874765fdaa` (section 13; formerly the token CONTROLS_V4_SHA), and the referee prompt
`referee-prompt.md`, sha256 `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516`, with its slot list
(sections 3 and 11; this revision's commit; formerly the tokens REFEREE_PROMPT_SHA and SLOT_LIST).

Records made after signing carry no token here; each is committed at its step of section 15's order and cited by
sha256 in the report: the base writer run and its labels, the coverage record `bases/coverage.txt` (committed with
the base labels, section 8), the census on the bases, the draw and its key, the
draw's truth table `draw/truth.json` (sha256 in `draw/SHA256SUMS`, section 6), the power simulation resampled on the
actual draw (section 12, printed beside the pre-signing one), the supply check, the faithful items
with their proofs, the referee key, the pilot and main referee runs.

## Amendments

None.

## Revisions of the draft

- Skeleton, unsigned, 2026-12-16: first text, written from the team's decisions; every value not yet known is a
  `TODO(...)` token (section 17); open points are in "Questions for the team" (resolved and the section deleted in the
  next entry). No run of any kind has been made for this study.
- Team answers applied, unsigned, 2026-12-16: the 13 questions of the skeleton's "Questions for the team" were
  resolved by the team on 2026-12-16; the answers are in the body and that section is deleted. Per question:
  1. Section 7: usable bases are MATCH, OS-PROVED, LC-PROVED; certified error labels (MISMATCH, OS-FALSE, LC-FALSE)
     are natural errors; uncertified non-usable labels (UNDECIDED, STRUCTURE_DIFFERS, POLE-ONLY, timeout,
     HARNESS_ERROR) are listed and dropped. Section 2: 17 of the 20 arm S texts (15 draw clusters) usable by the
     first probe's labels, the relabel decides; no longer "20 faithful".
  2. Sections 6, 8, 15, 17: the draw gets its own truth table `draw/truth.json` (sha256 in `draw/SHA256SUMS`), a
     post-signing record; `probe/v4/truth.json` gates the rules only.
  3. Sections 4 and 12: both cluster notions kept (draw cap per draw cluster, inference on spec files); every n is
     printed with its effective n (spec files).
  4. Section 4: settled as written; pointer removed.
  5. Section 11: the slot rule and the planted-term rule are in the text; TODO(SLOT_LIST) stays as the exact slot
     list of the prompt file (section 17's row updated).
  6. Section 5 (D on refutations): which store records count for a sub-range; the table is
     `probe/v4/d_shrink.json` from the rerun, TODO(D_SHRINK_TABLE) its sha256 (section 17's row updated).
  7. Section 9: faithful split filled (50 rewrites + 50 unmutated texts, at most 2 per base); section 8: a second
     supply constraint (at least 50 eligible bases, else n = 2 x eligible bases, power recomputed and printed in
     the abstract). FAITHFUL_SPLIT removed from section 17.
  8. Section 8: quotas set on the expected TRUE yield per atom, redistribution in proportion to it; section 6:
     what the catch test shows and does not show, and the FALSE-stratum catch per atom reported, never tested;
     section 16: {composition} and {catch_note} in every headline variant; section 17's ATOM_QUOTA row updated.
  9. Section 7: settled as written; pointer removed.
  10. Section 12: NI method filled (cluster-bootstrap lower bound over spec files, Tango sensitivity row, no Wald);
      the false-alarm primary stays exact McNemar per item with a cluster-bootstrap sensitivity row; the power
      numbers relabelled as optimistic per-plant Wald planning values; TODO(POWER_SIM_SHA) is the rerun on the
      draw's spec-file structure (section 17's row updated). NI_METHOD removed from section 17.
  11. Section 13: the v4 control suite defined (C1-C5 and D1 in the v4 tree at N and 2N heartbeats, compared
      against v3c and the signed revision-9 run; README.md, COMPARE.md, SHA256SUMS); the remark on the folder's
      current contents removed.
  12. Section 5: the probe gate is one pooled share (UNDECIDED + EQUIVALENT + STRUCTURE_DIFFERS) / n > 1/3, OS-PROVED
      in EQUIVALENT, each category reported separately.
  13. Section 5 (N): no chain certificate; N-drop-neg plants are FALSE by construction, so this touches only
      FALSE-stratum targets.
- Second fixup, unsigned, 2026-12-16: team decisions A-H applied; still a draft. Per decision:
  A. Section 7: the base writer run covers the 58 draw clusters without a usable arm S base (73 less 15, not 55
     texts); 56 selected units (`bases/units.txt`, sha256 and main commit pinned), cl65 and cl71 uncovered
     (refutation / monotonicity has 2 fewer clusters with a base); selection among rows not written by arm S, no
     rewrite; run split k1-k3 (19, 19, 18); the commitment sentence replaced, with its reason; the run stays after
     signing, with its reason. Section 8: the >=50-base arithmetic redone (17 + about 48 = about 65 expected; 76
     planned texts, at most 73 usable).
  B. Section 7: BINDER-ORDER bases are faithful material only (count toward the >=50 bases, no plants, not in the
     census on the bases, no natural-error claim), with the reason; the eligibility sentence points to it; section 8
     notes that they count.
  C. Sections 12 and 17: TODO(POWER_SIM_SHA) is now the pre-signing simulation on the expected structure (rater
     correlation 0.3 and 0.6; script, inputs and seed pinned); the resample on the actual draw is a post-signing
     record added to section 17's list.
  D. Sections 6 and 16: {catch_note} is conditional on {diffable_share} (>= 1/2 or < 1/2, both wordings fixed),
     {diffable_share} defined and printed in every variant; section 6's sentence made conditional to match.
  E. Section 13: one sentence on the v4 population map (only the `population_sha256` header differs; 108 entries
     identical; v3c's bytes kept, the hash pinned in `harness/score.py`).
  F. Revisions: the skeleton entry's "Questions for the team" marked as resolved and deleted in the next entry.
  G. Sections 13 and 17: CONTROLS_V4_SHA filled with the sha256 of `harness/controls-v4/SHA256SUMS` on main and its
     main commit; its row moved to "Fixed now".
  H. Nothing else changed. No run of any kind has been made for this study.
- Referee prompt, leak check and catch rule, unsigned, 2026-12-16: team decisions 1-6 applied; still a draft. Per
  decision:
  1. Section 11: this study's referee prompt `referee-prompt.md`, written by `referee_prompt.py` from arm S's brief
     with one diff (each issue's `site`: four slot kinds, `lean_term` the smallest objected subterm verbatim from part
     1, at most 3 issues per unit); the diff quoted in section 11 and checked by `test_referee_prompt.py`.
  2. Section 11: leak check in `referee-prompt-check.md` (word list, line-by-atom and line-by-family table, one blind
     Codex run); the `negation` line reworded from "the statement's leading `¬`, present or missing" to "whether the
     statement begins with `¬`", for the reason given there.
  3. Section 11: catch rule replaced (slot kind, planted term within `lean_term`, `lean_term` within `slot_text`,
     after `key.normalise`); slot_text defined; `probe/key.py` named; the normalisation's nine alias pairs and the
     `!` / `!=` exclusion; the location-dropped sensitivity row; slot kinds carry no index, with the reason. The
     bundling line's key now also holds slot_text.
  4. Sections 3, 5, 11, 17: SLOT_LIST and REFEREE_PROMPT_SHA filled and moved to "Fixed now"; the token PLANT_PY_SHA
     renamed RULES_SHA, the sha256 of `probe/v4/RULES.SHA256SUMS` (`probe/plant.py`, `probe/v4/plant4.py`,
     `probe/key.py`), one line in section 5 and its row in section 17.
  5. Section 8: a BINDER-ORDER second base gets no plant (the cluster gives one plant per atom); a cluster whose only
     base is BINDER-ORDER gets none and is listed in the coverage record beside `bases/uncovered.txt`'s clusters.
  6. Revisions: this entry uses the new wording below; older entries keep theirs.
  No plant has been drawn and no rater run made; the only runs are the probe's (section 5). (The leak check's blind
  Codex run saw the prompt alone and rated no item.)
- Catch-rule completion, unsigned, 2026-12-16: team decisions 1-10 applied; still a draft. Per decision:
  1. Sections 3, 11, 17: the `lean_term` line now asks for "the smallest Lean subterm that contains everything you
     object to" (reason in section 11); prompt regenerated, new sha256 in all three; `referee-prompt-check.md` has a
     dated section on the changed line (word list, table row, one blind Codex run).
  2. Section 11: slot = negation by effect (Q-b and N-drop-neg included); such plants are located by the slot kind
     alone, no term test; the old N-drop-neg sentence replaced.
  3. Section 11: slot_text for body in general (the maximal real-valued leaf, else the smallest Prop-valued subterm of
     the conclusion containing the edit).
  4. Section 11: Q-a gets slot = parameters, planted_term = the changed quantifier and its bound variable, slot_text =
     the whole statement; location loose by design, at no confirmatory cost.
  5. Section 11: any other edit spanning two parts makes `probe/key.py` raise and is listed; the key's records
     `probe/v4/SITES.md`, `probe/v4/sites.json` and `probe/v4/RULES.SHA256SUMS` named.
  6. Sections 8 and 17: the two bases of a cluster ordered by SEED_P; c_a counts plantable bases (at most 2 per
     cluster) instead of 2 m_a; the coverage record is `bases/coverage.txt`, a post-signing record.
  7. Section 1 (header): only the plant probe has run.
  8. Section 1 (header) and `tests/test_prereg_placeholders.py`: a signed text may hold `TODO(` inside its revisions
     section only.
  9. `tests/test_seeded_referee_prompt.py`: the referee-prompt checks run in the merge gate.
  10. Section 10: B1's author (clean-room Codex, `gpt-6.3-astra`, effort high); example pairs resembling the atoms,
      tagged in `b1/examples/INDEX.md`, with the reason; example pairs from the four `MonotoneOn3` units of arm 10.ii
      only, none equal to a population reference, pilot statement or plant (`b1/check_examples.py`).
  No plant has been drawn and no rater run made; the only runs are the probe's (section 5).
