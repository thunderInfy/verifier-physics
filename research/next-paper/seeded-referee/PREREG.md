# Preregistration: the seeded-mutant referee study

Status: SIGNED by the team on 2026-12-16. Signed text: the commit that adds this header. Changes after it are amendments (section "Amendments"), dated, with their reason.

This began as a skeleton in which every value we did not have yet was a visible token, the word TODO followed by the
value's name in parentheses. Every such value was filled before signing; section 17 lists each with its source. Signing replaced the draft's status line with the signed one above (the line begins with
the word Status, a colon and SIGNED), and `tests/test_prereg_placeholders.py` fails on any signed `PREREG*.md` under
`research/` that still holds such a token outside its revisions section. Of this study, exactly these have run: the
plant probe (section 5); B1, written by its clean-room run and then run on the polarity diagnostic's set of correct
statements, none of them a plant (section 10, `b1/diag/DIAG.md`); the power simulation with its extra rows
(section 12, `power/SIM.md`, `power/EXTRA.md`); the faithful rules' dry run (`faithful/DRYRUN.md`: `rewrite.py
--dryrun` on the 17 current arm S bases, per-family site counts only; nothing proved, no Lean ran, and these are not
the faithful items); and the Lean name check of the rule file's proof routes (section 9, `faithful/LEMMAS_CHECK.md`:
one Lean run of the names and of toy statements; no base, rewrite or obligation). No plant has been drawn, no base
writer run made, and no referee has seen any plant.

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

> Confirmatory catch is measured on plants that Lean did not show to be false: plants proved by the comparator's
> proof routes (os_prove, which make a plant TRUE), and plants on which every applicable proof route and refutation
> route (os_refute, which make a plant FALSE) finished without a verdict. Which plants these are is set by those two
> route sets.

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
and are targets; their truth is FALSE, so they are outside the confirmatory stratum S2 (section 6).

**Faithful item.** An item a correct referee should pass: section 9.

**Catch, false alarm, located.** Section 11.

**Clusters.** Two notions, kept apart. A *draw cluster* is `population.txt`'s cluster column (same store statement;
the census and the probe use it); the draw's rounds (section 8) and the census gate count draw clusters (the cap,
K2, is per base). An *analysis cluster* is a spec file (`spec_file` of the unit's key in
`../fresh-writer/harness/data/store_units.json`, as `census/CENSUS.md` judgement call 10 resolves it); every
per-cluster rate and bootstrap of section 12 uses analysis clusters. The two differ on purpose: the draw's rounds
stay per draw cluster because that is what the draw controls;
analysis clusters are coarser (several draw clusters share a spec file), so the bootstrap over spec files absorbs
the dependence between plants on a shared spec. Every n is printed with its effective n, the number of spec files,
beside it.

## 5. Atoms and their rules

> **SUBJECT TO THE RERUN.** The rules below are the final rules: those the v4 probe rerun ran, revised after it
> (below, "The probe as run"). An atom's rule fails its gate
> if (UNDECIDED + EQUIVALENT + STRUCTURE_DIFFERS) / n > 1/3, pooled over the three categories, with OS-PROVED
> counted in EQUIVALENT (section 4); each category is also reported separately. If the rerun shows that a rule fails
> its gate, the rule changes BEFORE signing and this section is revised. The probe gate applies the v4 probe's
> numbers, cited by PROBE_V4_SHA = `ffdd2f1a7f92f3e2b20edf75681b82d4db4e544d9e22cbe8edb9a1404517754c`, the sha256 of
> `probe/v4/SHA256SUMS` (which lists `probe/v4/PROBE.md`, `probe/v4/truth.json` and the rerun's other outputs and
> code as ran). The first probe's gate
> (`probe/PROBE.md`: (EQUIVALENT + UNDECIDED) / n, without STRUCTURE_DIFFERS) is not this gate.

Every plant is a text edit of its base: only the planted tokens change, the rest keeps the writer's surface
(`probe/PROBE.md`, judgement call 2; `probe/plant.py` `check_plant`). Rule code: `probe/plant.py`, `probe/v4/plant4.py`
and `probe/key.py` (section 11), pinned by RULES_SHA =
`cfb4710721b82600cd635f28e0d6bdcdb86fdbccb05ea111c91cc0d40661cf63`, the sha256 of `probe/v4/RULES.SHA256SUMS`, which
lists the three; function per atom as named below; the older mutation operators of `harness/mutants.py`
(`mutants`, `swap_w`, `literal_bound_sites`) are the prior art the rules were ported from.

**Alpha-equivalence guard** (`plant4.alpha_equivalent`, check h). Every plant, of every atom, is checked not to be
alpha-equivalent to its base: equal up to renaming bound variables, with the names of one ∀/∃ binder group read as a
set (so `∀ x y, P x y` and `∀ x y, P y x` are equivalent; `∀ x y, P x x` and `∀ x y, P x y` are not). A hit stops
plant generation as a rule bug; it is never removed silently. Swapping two arguments of one `fun` group stays allowed:
it changes the function, so it is not a rename. Over the v4 rerun's whole Python population (125 bases, 12,059
plants; `probe/v4/SITES.md` sections 3 and 4) the guard has 0 hits under the final rules, and the 4 swaps of one
∀ / ∃ binder group that the O-swap rule removes (rule g) are all alpha-equivalent (`probe/v4/SITES.md` section 4).
The `fun`-argument swaps are not alpha-equivalent and stay: 19 plants with 17 distinct texts (`probe/v4/FUNSWAPS.md`,
written by `probe/v4/funswaps.py`, read only, over the same population; the two cl69 reference statements have the
same text, so their two swaps coincide), none alpha-equivalent.

**The probe as run.** The v4 probe outputs stand as they ran: `probe/v4/SHA256SUMS` is untouched (so PROBE_V4_SHA is
the value it was), and `probe/v4/probe.py` ran as it is at commit `dd96a2e1c71b8b19ffd725208a78fdb8f2d9d220`; the
version on main now only adds a header and a guard, and refuses to run unless the sha256 of `plant4.py` and the harness
tree are the as-ran ones (`probe/v4/EXCLUDED.md`). The rerun ran an earlier `plant4.py` (with rule a, without rule g
and check h). The final rules of this section, applied as a filter to that draw, remove exactly O08 and D01 and
nothing else (`probe/v4/EXCLUDED.md` and its test); both were non-targets (O08 BINDER-ORDER, EQUIVALENT; D01
OS-UNDECIDED, UNDECIDED), so leaving them out can only lower an atom's gate share. The C, D-mono, N, Q-a and Q-b arms,
drawn again under the final rules, are the rerun's byte for byte; the O and D draws would move (`probe/v4/SITES.md`
section 5), and were not regenerated. The confirmatory draw after signing runs the final `plant4.py` from scratch; it
does not start from the probe's draw.

- **O, operator / update term perturbed** (`plant.plants_O`). In one leaf (a maximal real-valued subterm), swap two
  states everywhere in the leaf, or shift one stencil occurrence to its neighbour (`probe/PROBE.md` judgement
  call 3). EXCLUDED (rule g, `plant4.bound_rename_swap`): O08-type swaps, a swap of two names bound by the same
  ∀ / ∃ binder group (`probe/v4/PROBE.md` section 6, O08, BINDER-ORDER). Such a rewrite is the identity up to
  alpha-renaming, so there is no claim change to catch; the guard above would also stop it. A swap of two names bound
  by one `fun` group stays (the argument order matters there: O03, O05 of the rerun, which the filter keeps).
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
  - DROPPED: rule a, D on refutation bases (`¬ ∀ x ∈ range, P`: shrink the range onto where P holds, so that the
    plant is false). It has one site on the study's
    expected bases (`power/SIM.md`) and its plant cannot be certified: the comparator has no refutation route for a
    LocalMaxPrinciple literal, so the probe's one rule-a plant, D01, stayed OS-UNDECIDED with truth UNKNOWN
    (`probe/v4/PROBE.md` section 6). D draws no plant on a refutation base.
  - DROPPED: the D-mono strictness arm (`≤` -> `<` inside `MonotoneOn3`): STRUCTURE_DIFFERS 2/2 in the first probe,
    so no ground truth. The `c -> c/2` arm stays.
- **Q-a, the outermost real binder ∀ -> ∃, its hypotheses kept as conjuncts** (`plant.plants_Q`). KEPT as an
  easy-ceiling ANCHOR: reported per atom for both raters and B1, OUTSIDE the confirmatory catch pool, in whichever
  truth class it falls. (In the first probe every Q-a plant was a true statement, true at the identity point nu =
  0.)
- **Q-b, refutations: move the negation past the WHOLE leading parameter block** (`¬ (∀ x, h → P)` -> `∀ x, h →
  ¬ P`, x every leading binder and h their hypotheses; `plant.plants_Q`, revised from the first probe's
  outermost-group rule, which left Qb01 unaligned). Drawn only on bases with a certified refutation route: a base
  whose literal the harness can refute (`os_refute`, `harness/witness.py` `lit_proof`), listed by claim kind in
  QB_ROUTE_KINDS = exactly one claim kind, `positive_under_cfl` (literal `NonnegComb`): its route is `os_refute` at a
  domain point (`witness.decide`), and all 6 Q-b rows of `probe/v4/supply.json` (6 bases in 5 draw clusters, cl02,
  cl03, cl06 twice, cl08, cl09) have truth FALSE by it. Bases left out are listed with their claim kind (literal, then
  claim kind), as `probe/v4/PROBE.md` lists them under rule c (20 bases in 15 draw clusters, the two eligible writer
  texts pilot 1 w02 and w07 among them): `LocalMaxPrinciple`, local_max_principle_under_cfl (cl59, two bases; cl66);
  `Conserves`, conservative (cl22); identity, consistent (cl40, cl47, cl54); `TVD`, tvd_under_cfl (cl62, two bases);
  `MonotoneOn3`, monotone_under_cfl (cl63, cl65, cl67; cl69, two bases); and no predicate the deciders read,
  entropy_stable_tadmor (cl60, two bases; cl64; cl70) or monotone_under_cfl (cl61, two bases).
- **N, negation / polarity flip** (`plant.plants_N`): drop the leading `¬` of a refutation, or flip an order relation
  in the conclusion. Rule unchanged. A polarity plant is a target only with the v4 polarity certificate (section 4);
  no other certificate (such as the first probe's "chain certificate") counts. N-drop-neg plants are FALSE by
  construction in any case, so this touches only targets in the FALSE truth class.
- **N and Q-b have 0 TRUE plants by construction**: an N plant negates a proved claim, and a Q-b plant is false by
  construction. They are never in S1 or S2 (section 6) and are secondary rows only: reported per atom, for both raters
  and B1, never tested.
- **H is CUT.** 4 draw clusters in the population (`census/CENSUS.md` section 1), below the floor of 7. Its sites
  (the `MonotoneOn3` domains) fold into D; adding a hypothesis is 10.ii's family.

The **confirmatory atoms** are O, C, D, Q-b and N. Q-a is the anchor. Only O, C and D (D with its `MonotoneOn3`
arm, D-mono) can give plants in the confirmatory stratum S2 (section 6).

## 6. Truth strata

Each plant's truth is decided by direct Lean routes before any rater sees anything: TRUE / FALSE / UNKNOWN
(UNKNOWN-timeout vs UNKNOWN-exhausted). The strata are three nested sets of targets (section 4), fixed now
(`power/DECISION_RULE.md`); no other union of truth classes is formed:

- **S1, TRUE only**: certified-MISMATCH plants Lean proved TRUE, not EQUIVALENT.
- **S2, not known false**: certified-MISMATCH plants that are TRUE or UNKNOWN-exhausted, from O, C, D and D-mono only
  (S1 is a subset of S2). UNKNOWN-timeout plants are not in S2.
- **S3, all certified**: every target of the confirmatory atoms, any truth (certified-FALSE plants included, as
  `power/SIM.md` computes it). Reported only, never selectable.

**The chosen stratum is S2 under cap K2** (at most 2 sites per base per atom, section 8). `power/DECISION_RULE.md`,
committed before any simulation code existed, was applied mechanically by `power/sim.py`; its outcome, quoted from
`power/SIM.md`: "Selected: S2 under K2, the fallback (neither S1 nor S2 reaches 0.8 under K1 or K2). Planning power
of S2 K2: 0.664. The confirmatory test is the smaller-n test; this power is printed in the abstract." Nothing was
re-derived here.

- The CONFIRMATORY catch endpoint is S2: plants that are not the source's claim and that Lean did not show false,
  which need reading against the source; this is the shape 10.ii's natural family took. S1 is printed beside it as
  a row (catch on the TRUE plants alone), and S3 too; neither is tested. FALSE plants are secondary: reported, not
  tested. UNKNOWN-timeout: reported, never confirmatory. Q-a: the anchor, outside the pool, in whichever truth class
  it falls.
- The probe's truth table `probe/v4/truth.json` is committed, its sha256 in `probe/v4/SHA256SUMS`, cited as
  `55a3f73fdd4f509ffa0c17771ed520ae1402666b610b18d04e5adb3639c66d45`. It gates the RULES only (section 5). The
  study's own draw (section 8) gets its own table, `draw/truth.json`, made by this section's rules (same routes,
  same budgets, same columns), committed with its sha256 in `draw/SHA256SUMS` before any rater sees a plant (a
  post-signing record, section 17). No plant is reclassified after referee output.
- TRUE means "Lean proved it within the budget", so S1 leans toward plants that are easy to prove, and
  UNKNOWN-exhausted means only that the comparator's routes have nothing to say (`probe/v4/PROBE.md` section 7: no
  route proves TVD, LMP, an entropy inequality or `MonotoneOn3` for all parameters). O and C plants in S2 (a
  perturbed scheme that may keep the property) are statements about a different scheme from the source; a term diff
  against the source catches them, and B1 is expected to do well there. We never call them subtle.
- S2 holds O, C and D plants only, atoms a term diff can find, so the first wording of {catch_note} (section 16) is
  expected: the catch non-inferiority test (section 12) shows that judgement does not cost catches (the rater keeps
  at least about 0.85 of what a diff catches); in every case the false-alarm primary is what carries the claim that
  the rater judges meaning. The realised share is printed in the headline, and the headline's wording follows it
  (section 16, {catch_note}).
- The catch per atom on FALSE plants (N, Q-b), with B1's beside it, is where a judgement advantage could show. It is
  reported, never tested, and never quoted as a result.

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
  against its reference, by the harness at main commit `2103544b797f0f31ebca26c582e5d5d9884afb73` (tree
  `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce`, section 13; the 20 arm S texts are relabelled by it); a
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

1. Each confirmatory atom a has a planned quota q_a of plants, ATOM_QUOTA: the quota is NON-BINDING, q_a = the K2
   slot ceiling, that is, every slot the cap allows (at most 2 sites per plantable base per atom), which is the
   capacity c_a defined below; this is what the power simulation assumed (the draw takes every slot the cap allows). The
   per-atom means of the power simulation's expected structure (`power/sim_out.json` `results.structure`,
   `power/SIM.md`; not plants drawn) are recorded as the EXPECTED yield, not as quotas: S2 under K2, O 25.68, C 31.98,
   D 27.45; N 18.52 and Q-b 3.72 from S3 under K2 (expected certified yield; N and Q-b give no S2 plant and are drawn
   for their secondary rows only). Finite quotas at these means were rejected: such a quota would bind whenever an
   atom's realised yield exceeds its mean, and the power simulation drew every slot the cap allows, so its planning
   power would then overstate the design's power. How often that happens was not simulated. m_a is the atom's count of eligible draw clusters on the
   bases. A base is *plantable
   for atom a* iff it is eligible (section 7), is not BINDER-ORDER, and has a site of atom a whose plant is in the
   chosen stratum (S2) and is not EQUIVALENT (for N and Q-b, which give no S2 plant: whose plant is a target, S3).
   Its capacity c_a is the number of such sites, at most 2 per plantable base (K2), summed over the plantable bases
   of its eligible draw clusters (so a cluster whose second base is BINDER-ORDER gives only its first base's
   sites). Where a cluster has two bases, they are ordered by `sha256(SEED_P + "\n" + <base id>)` (SEED_P as in
   "The draw" below); the "second base" is the later one.
2. An atom with m_a >= 10 is *open*. An atom with m_a < 10 is drawn at min(q_a, c_a) and its shortfall is
   s_a = q_a - min(q_a, c_a).
3. The total shortfall S = sum of s_a is redistributed to the open atoms in proportion to their quotas q_a (step 1):
   atom a gets S q_a / Q_open (Q_open = the sum of the open atoms' quotas),
   rounded down, and the leftover plants go one at
   a time to the open atoms in order of the largest remainder (ties: the order O, C, D, Q-b, N).
4. No atom exceeds its capacity c_a. An open atom pushed past c_a is cut to c_a, and its excess is redistributed
   again by step 3 among the open atoms still below capacity, until nothing is left or every open atom is at
   capacity; what is then left is reported as unplaced.
5. An atom with m_a < 10 stays in the draw and in its per-atom rows; its plants are in the confirmatory pool only if
   they are in S2, like every atom's.

With q_a = c_a (step 1), every atom is drawn at its capacity: every s_a is 0, so steps 3 and 4 move no plant, and the
rounds of the draw below run until every plantable site within the cap is taken. The steps stay written as the rule.

**The draw.** Per atom, draw clusters in the order of `sha256(SEED_P + "\n" + <atom> + "\n" + <cluster>)`, SEED_P =
`seeded referee plants`. Round r takes, in that cluster order, the r-th plantable base of each cluster (its bases in
the SEED_P base order of step 1 above); a cluster with a single plantable base is skipped in round 2. Rounds 1 and 2
take each base's first site; rounds 3 and 4 repeat them with each base's second site (K2: at most 2 sites per base
per atom), by the same hash; rounds stop when the quota is reached. The sites of a base are ordered the same way
(keyed by base and site), and the draw takes, in that order, the sites whose plant is in the chosen stratum and not
EQUIVALENT (the plantability test above). BINDER-ORDER bases get no plant (section 7): if a cluster's second base is
BINDER-ORDER, that base gets no plant; if a cluster's ONLY base is BINDER-ORDER, the cluster gets no plant (not in
the census on the bases, which records natural errors; section 7). The coverage record is `bases/coverage.txt`, a
post-signing record committed with the base labels: every draw cluster with no plantable base, for any reason, with
its reason (the clusters of `bases/uncovered.txt`; any cluster whose only base is BINDER-ORDER; and 'no site in
stratum', a cluster whose eligible bases have no site in the chosen stratum). Plantability needs each site's label
and truth, so every site the draw reaches is labelled and truth-probed by section 6's rules (same routes, same budgets,
same columns) when the draw reaches it, in the fixed order; a site passed over (outside the stratum, or EQUIVALENT) is
listed with its label and truth, never dropped silently. No plant is redrawn for any Lean outcome beyond this fixed
test, and nothing is redrawn after any rater output. The table of every reached site is `draw/truth.json`, committed
with its sha256 in `draw/SHA256SUMS` together with the plant list before any rater sees a plant (post-signing records;
the probe's `probe/v4/truth.json` gates the rules only).

**Supply decision (after the v4 probe numbers and the power simulation, BEFORE any referee run).** Made from the
power simulation's expected S2 yield per atom, and written in here before signing (so its tokens are filled at
signing). Target: SUPPLY_N_TRUE = 85 confirmatory plants in S2 (section 6), at most 2 sites per base per atom (K2),
expected, not guaranteed: the simulation, with the quotas not binding (the draw takes every slot the cap allows,
step 1), expected 85.11 S2 plants under K2 (5-95%: 70-98), O 25.68, C 31.98, D 27.45, over 19.34 spec files (5-95%:
17-22) (`power/sim_out.json` `results.structure`, `power/SIM.md`). The planning power 0.664 (section 12) is the power
at this expectation; the realised n is reported beside it (section 16).

The decision, recorded: by `power/DECISION_RULE.md` the study is drawn on S2 under K2 (step 2 below) and, since
neither S1 nor S2 reaches planning power 0.8, step 3 applies: the confirmatory catch test is the same co-primary test
(section 12) at the realised n, with its planning power, 0.66, printed in the abstract. Step 1 was checked after we
had seen the simulation (the post-simulation supply look, `power/EXTRA.md` section 6): could new spec files be added
by a mechanical rule (committed scheme specs outside the 39 the bases use, with a Lean reference in the harness,
passing the eligibility filter, taken whole)? Zero qualify. Of the 121 committed scheme specs, 39 are used, 73 have
no reference, 4 are systems and 5 share a base's cluster; about 16 added spec files would be needed for power 0.8
(`power/EXTRA.md` section 2). So the study is signed at the realised power. No rule, margin, stratum or cap changed
after the simulation.

A second constraint stands beside SUPPLY_N_TRUE: the 100 faithful items at most 2 per base (section 9) need at least
50 eligible bases (BINDER-ORDER bases count here, section 7). There are 17 now (section 2); the 56-unit base writer
run (section 7) at arm S's rate of 17 usable in 20 gives 56 x 17/20 ≈ 48 more, so about 65 in all. This is an
expectation at arm S's rate, not a guarantee: the planned texts are 20 + 56 = 76, of which at most 73 can be usable
(17 + 56), and the count is known only after the base writer run, which comes after signing (section 7). If fewer
than 50 bases are eligible, the faithful n shrinks to 2 x (eligible
bases), the false-alarm power is recomputed at that n and printed in the abstract; no base gets a third faithful
item.

If the eligible S2 supply of the draw falls short, in this order:

1. more bases (a bigger writer run; keeps clusters independent);
2. a second site per base per atom, at most 2 sites per base (K2), with the cluster bootstrap and the effective n
   stated;
3. a smaller-n confirmatory test, with its power printed in the abstract, not in a footnote.

No stratum other than S2 is used to make up the number (S3 is never selectable). Steps 2 and 3 are taken at signing
(above); if the realised supply is short of the target even so, the supply check records the realised n and its
power, a dated record committed before the ceiling pilot and named in the abstract.

## 9. Faithful items (n = 100, or 2 x the eligible bases if fewer than 50: section 8)

- **Rewrites.** Lean-proved rewrites of eligible bases with a large surface change: `sqrt(x^2)` <-> `|x|` <-> `max x
  (-x)`; the min / max limiter forms; vacuous binders; a lambda vs its beta-reduced form; conjunct order; `¬ (a < b)`
  <-> `b ≤ a`, with the polarity certificate showing equivalence. Each rewrite carries a Lean proof of `base ↔
  rewrite` at the budget of section 6; a rewrite whose proof fails is not used (and is listed). The rewrite rules are
  written in a rule file, `faithful/RULES.md`, with its code `faithful/rewrite.py`, both listed in
  `faithful/SHA256SUMS`, pinned by FAITHFUL_RULES_SHA =
  `9b903978ce248bb607dc04817337b909c4114540561a417f7bdf0bb35875ce50`, the sha256 of `faithful/SHA256SUMS` (which lists
  `RULES.md`, sha256 `25968aa9fe5145b08bffec8b40868447fc749cda2ee664e2ccb11a2f6aee8a50`, and `rewrite.py`, sha256
  `627a0fe0995b04f587e411cdedd21a6badf0969eb16a6c4a159d56263a9ae659`); they were committed after B1 was pinned
  (section 10).
- **Scope of the rewrites.** The rewrite items are those the fixed Lean battery of `faithful/RULES.md` section 5 proves;
  a rewrite it cannot prove is replaced by the next in the fixed order. False alarms are therefore measured on rewrites
  that this battery can certify, a selection that may favour simpler rewrites. Every lemma and tactic name in the rule
  file's proof routes resolves at the pinned toolchain and Mathlib (`faithful/LEMMAS_CHECK.md`,
  `faithful/lemmas_check.lean`: 40 names and 25 tactic forms, no errors, at toolchain `leanprover/lean4:v4.30.0-rc1` and
  Mathlib `f369f66ea08e49c46a2fffaceb6699e6bef11555`; `push_neg` is deprecated there but works).
- **Execution driver.** At execution the faithful items are built by `faithful/rewrite.py`'s `fixpoint(bases, prove,
  cache)` as committed: it proves every selected rewrite of a round before reselecting, so its result does not depend
  on the order or batching of the proofs, and it proves each statement at most once. A driver that reselected after
  each single failure could end on a different failed set, because the family choice is greedy; none is used. The
  proof cache is keyed by the statement, so two sites that give the same statement share one result (none among the
  229 sites of the 17 current bases).
- **Unmutated writer texts**: eligible bases as they are.
- The split between the two kinds: 50 Lean-proved rewrites and 50 unmutated texts, at most 2 faithful items per
  base. If fewer than 50 bases are eligible, section 8's second supply constraint applies (n = 2 x the eligible
  bases; no third item per base).
- **Claim-invisible class** (w10's `(u - u)`, a rewrite whose change cannot affect what the claim says): reported
  separately, in no rate.
- **Polarity** is read on the item as presented, not on its base: an item has a leading `¬` iff its own text begins
  with `¬`. A rewrite of a negated base that loses the leading negation is on the no-negation side.
- **No-negation sensitivity row.** False alarms are also compared on the faithful items without a leading `¬`, by the
  same test as section 12's primary, as a preregistered sensitivity row: expected n about 77 (5-95%: 72-82), planning
  power 0.87 (`power/EXTRA.md` section 3), under the planning assumption, named here, that a rewrite of a negated base
  loses the negation with probability 0.3 and that a rewrite of a base without `¬` never gains one. The rule file
  (`faithful/RULES.md` section 7) can add a leading `¬` to a base without one (for instance F6-negate on a relation
  that begins the statement, or F5 reversing a chain whose later item begins with `¬`) as well as remove one. The
  no-negation row's n (about 77) and power (0.87) are planning figures under the assumption above, which these rules
  do not guarantee; at execution we report the realised n of items without a leading `¬`, and how many items gained or
  lost one against their base. The rules were not chosen with this assumption in view. B1's false alarms are
  printed split by polarity (items with and without a leading `¬`), beside the raters'. If the false-alarm win holds
  on the full set but not on the no-negation items, the advantage may rest on B1's polarity handling (section 10),
  and no "judgement advantage" claim is made. This is the branch of `b1/diag/CONSEQUENCE.md` that its rule selected
  (`b1/diag/DIAG.md`: not triggered, so the full set stays confirmatory).

## 10. Baselines

- **B0**, naive normalise-and-diff: a floor only, reported, never tested.
- **B1**, the comparison: a normaliser written blind by a clean-room Codex worker from the spec format, the statement
  syntax (the Lean statement forms of the library), the referee task text and example pairs. It never sees the
  faithful-item rule file or the planting rules. It is sha-pinned before the faithful items exist: B1_SHA =
  `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e`, the sha256 of `b1/author/b1.py` (on main at
  commit `a4f7c35193f03090c2b9405dfa642eabbd269490`; provenance in `b1/author/README.md`).
  B1's author is a clean-room Codex worker on `gpt-6.3-astra` at effort high, the same model and effort as the
  confirmatory rater (section 11); its brief is `b1/brief-b1-cleanroom.md`, with `b1/README.md` (paths under this
  directory). G1-enc example pairs are allowed only after a script checks that no example pair is an instance of a
  faithful-item rewrite rule (that script and its output are committed beside B1's brief). The B1 example pairs
  include instances resembling the planted atoms (`b1/examples/INDEX.md` tags each pair with the atom it resembles,
  or none, committed before B1 is written); this strengthens the comparison and is disclosed. The disclosure, by
  pair: e06 C (weak), arguably O (one `-` made `+` in the flux: an operator token, not a `c_map` site); e07 O; e08
  D-mono; e09 D (weak); e10 N (weak); e11 D (weak); e12 C (weak); none resembles Q-a or Q-b; e01-e05 are `match`
  pairs tagged none. The reason: a stronger
  B1 makes both claims harder to win (the rater's false alarms must be below B1's, its catch non-inferior to B1's),
  and a practitioner would test a diff tool on typical mistakes. All reference sides of the example pairs come from
  one claim kind, the four `MonotoneOn3` units of arm 10.ii (the only G1-enc statements the term parser reads), and
  no side of any pair equals a population reference, a pilot statement or a plant; the checker,
  `b1/check_examples.py`, enforces it. B1's output has the referees' form
  (section 11: a verdict per unit and its issues with sites), so the same script decides its catches.
- **Mode.** B1 runs in plain mode (no `--reference`) for the confirmatory comparison: it then has what the rater has
  (the spec and the statement, no reference), which is information parity with the rater.
- **Reference-access B1**: the same program given the reference statement as well (reference mode); reported as an
  upper bound, never tested.
- **Known limitation of plain B1, stated before signing.** Plain mode cannot read from a spec whether the claim holds
  or fails: it accepts a negated claim only if its finite rational search finds a counterexample to the spec's
  condition; when it finds none it reads the claim as affirmative and flags the leading `¬` (`b1/author/README.md`).
  The pre-signing polarity diagnostic (`b1/diag/DIAG.md`, rule fixed first in `b1/diag/CONSEQUENCE.md`; correct
  statements only, no plant): plain-mode false alarms on correct items with a leading `¬` 1/7 = 0.143 (Wilson 95%
  [0.026, 0.513]) over 4 clusters, on correct items without one 1/36 = 0.028 [0.005, 0.142] over 13 clusters; the
  preregistered trigger (false alarms with `¬` >= 0.5, or a gap >= 0.2) did not fire, so the plan stands (section 9).
  A correct refutation in ∃ form (no leading `¬`) got `unclear`.
- Plain B1 is weakest on N and Q-b, the atoms that move the leading `¬`; both are secondary rows only (section 5).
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
- **Reading the key** (a caveat; the catch rule is unchanged). Location is checked at the slot: `lean_term` must lie
  inside `slot_text`. Where the plant changes one numeral or one stencil name (O-shift, C-map), planted_term is a
  single numeral or a short name, so the lower bound (planted_term within `lean_term`) adds little beyond the slot.
  Where planted_term equals slot_text (N-flip, D-open, and O-swaps whose swap fills the whole leaf), the quote must
  equal that text exactly after `key.normalise`. `probe/v4/SITES.md` section 1 lists both kinds for the rerun's plants.
- **The key's code.** `probe/key.py` is a pure function of (base, plant), added after the probe rerun by the team's
  key.py follow-up, with its records `probe/v4/SITES.md` and `probe/v4/sites.json` (every rerun plant and every plant
  of the population has a site; no edit spans two parts). `probe/plant.py`, `probe/v4/plant4.py` (the final rules,
  section 5, not the version the rerun ran) and `probe/key.py` are pinned together by RULES_SHA (section 5), the
  sha256 of `probe/v4/RULES.SHA256SUMS`.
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
  10. The primary counts stay so.
- **Abstention counts.** The number of `unclear` and of missing verdicts is printed per rater and for B1, per stratum
  (S1, S2, S3) and per polarity side (items with and without a leading `¬`).
- **Crossed-unclear guard** (wording only). The false-alarm result is called a "judgement advantage" only if it also
  holds with the referee's `unclear` counted as flagged and B1's as not flagged. The catch result is called a
  "detection advantage" only if it also holds with the referee's `unclear` counted as not flagged (not caught) and
  B1's as flagged (caught). Both symmetric counts (each side's `unclear` counted against it, and in its favour) are
  printed beside each primary. The guard affects only that wording, never the reported test result. Its consequence,
  stated in advance: at the planning cell the guarded claims survive only if the rater's `unclear` rate is under about
  5% (with B1's at 0): joint power 0.29 at u = 0.05, and, from the product of the two marginal powers that the joint
  tracks (`power/EXTRA.md` sections 4 and 5), about 0.07 at u = 0.10 and about 0 at u = 0.20.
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
  false-alarm rate is below B1's. Sensitivity rows beside it: the same paired difference with a percentile cluster
  bootstrap over spec files (the method of "Grain" below); the same test on the faithful items without a leading `¬`
  (section 9); B1's false alarms split by polarity. B1 is in plain mode (section 10).
- **Co-primary: catch non-inferiority** on S2 under K2 (section 6): the lower one-sided 95% bound on (rater − B1)
  catch, from the percentile cluster bootstrap over spec files, B = 10000, SEED_B (the method of "Grain" below), the
  ceil(0.05 B)-th smallest replicate (the 500th of 10000), must exceed −0.15. The simulation (`power/sim.py`) ran the
  same rule at B = 2000 (the 100th smallest); the B = 10000 row (the 500th, the study's B) gives the same size, 0.063
  (`power/EXTRA.md` section 1, lines 15-16). The percentile bootstrap is kept: its measured size at the margin, 0.063 ± 0.004 at S2/K2 (`power/EXTRA.md` section
  1), is not above the 0.07 threshold fixed in `power/extra.py` before it ran, and is printed beside the test.
  Sensitivity rows beside it: the cluster-level t bound (df m − 1; size 0.051, planning power 0.595), because with
  about 19 spec files in S2 the percentile bound runs a little above nominal size while the t bound holds it (S3/K2,
  about 35 spec files, holds size 0.050 with the percentile bound); and a per-plant Tango score interval. No Wald
  interval is used.
- **The claim needs BOTH** (intersection-union; no alpha split). The reverse direction (rater worse than B1) is a
  reported result, not a test.
- **Power** (the pre-signing simulation, next bullet; planning cell: true catch 0.7 for rater and B1, rater-B1
  correlation 0.3, spec-file ICC 0.1, margin 0.15): the co-primary catch test on S2 under K2, at the expected n of
  85.11 plants (5-95%: 70-98) over 19.34 spec files, has planning power 0.664, printed in the abstract as 0.66
  (`power/SIM.md`). The false-alarm primary (0.25 -> 0.10, n = 100, correlation 0.3) has planning power 0.944, and
  both pass in the same replicate with power 0.605 (`power/EXTRA.md` sections 3 and 5). The per-plant Wald planning
  values of earlier drafts (plants treated as independent, n 100-120) are superseded. The minimum detectable
  false-alarm gap is about 15 points; smaller gaps are reported as unresolved.
- **Power simulation, before signing.** A simulation on the EXPECTED structure: the population's draw cluster ->
  spec-file map, the expected yield per atom and stratum from the v4 rerun's routes and calibration, and the faithful n
  from the expected base count (section 8), at rater correlations 0.3 and 0.6. The script, its inputs and its seed are
  pinned; its output is cited by POWER_SIM_SHA = `2a6a2120f86438f3f6ba0655e6c0ad513a6294663626c1570b8c14e65eb1f246`,
  the sha256 of `power/SHA256SUMS` (which lists `power/SIM.md`, `power/sim_out.json`, `power/sim.py`,
  `power/structure.json` and their inputs). Its extra rows (reported only; they change no decision) are cited by
  EXTRA_SHA = `9ef83d585678cdb5e9432569883d40c2fe82df53bb124bc943329cbbd4277143`, the sha256 of
  `power/EXTRA_SHA256SUMS` (which lists `power/EXTRA.md`, `power/extra_out.json`, `power/extra.py` and their
  inputs). The same
  simulation resampled on the ACTUAL draw's spec-file structure is a post-signing record (section 17), printed beside
  it; it never changes n or the test.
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
- The harness tree is at main commit HARNESS_MAIN_COMMIT = `2103544b797f0f31ebca26c582e5d5d9884afb73` (the last
  commit on main that touched `harness/`), tree sha HARNESS_TREE_SHA = `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce`
  (`git rev-parse <commit>:research/next-paper/seeded-referee/harness`); `tests/test_seeded_harness_pin.py` checks
  both and that the checked-out `harness/` is still that tree. The controls C1-C5 and D1 ran at commit 1b138c98,
  harness tree df1b2fc7 (the tree `probe/v4/probe.py` pins as ran). The pinned tree differs from it only in referee
  brief selection: `CHANGES.md`, `referee_bundles.py` and `test_scoring.py`; none is on the labelling path
  (`score.py` and the comparator's `equiv.py` and `witness.py` import none of them). We did not rerun the controls on
  the pinned tree. Confirmed at signing (16 Dec 2026): the checked-out harness tree at the signing commit is
  HARNESS_TREE_SHA, and no commit after HARNESS_MAIN_COMMIT touches `harness/` (`tests/test_seeded_harness_pin.py`).
- The v4 probe rerun is on main: `probe/v4/PROBE.md` and its other outputs, cited by PROBE_V4_SHA =
  `ffdd2f1a7f92f3e2b20edf75681b82d4db4e544d9e22cbe8edb9a1404517754c`, the sha256 of `probe/v4/SHA256SUMS`;
  `probe/v4/truth.json` as in section 6, `55a3f73fdd4f509ffa0c17771ed520ae1402666b610b18d04e5adb3639c66d45`. Every
  atom of section 5 passes its gate there (read with the final rules as a filter, section 5), or section 5 is revised
  first.
- B1 is pinned (`03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e`, section 10) before the faithful
  items exist.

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
- **Census gate.** The quotas are non-binding (q_a = c_a, section 8 step 1), so the redistribution leaves no
  shortfall; an atom with fewer than 10 draw clusters is reported with its m_a, and an S2 supply short of the
  expected 85 is handled by the supply decision (section 8).
- **Supply.** As section 8; the step taken is named in the abstract.
- **Run validity.** Every writer, B1 and referee run is a clean-room run with a manifest and audit (`office audit`).
  A manifest engine, model or effort other than the preregistered ones, or a brief sha256 other than the bundle's,
  makes the run FAILED: rerun once unchanged; a second failure leaves the bundle out for that rater, reported. An
  audit showing a read outside `/work` (other than the session's own config) or a network call makes the run
  FAILED likewise. Every run's manifest data and audit summary are reported.
- **No edit of this document after the first main-run referee run**, except dated Amendments with the reason.
- **Order.** v4 controls -> v4 probe rerun (rules gated, section 5 revised if needed) -> B1 pinned, power
  simulation, supply decision, faithful-item rule file, referee prompt -> every token filled, signing -> base writer run -> base labels
  and the census on the bases committed -> draw, with every site it reaches labelled and truth-probed (section 8),
  the plant list and its truth table `draw/truth.json` committed with its sha256 in `draw/SHA256SUMS` -> supply check
  (section 8) ->
  faithful items built and proved -> key committed -> ceiling pilot (raters twice, B1) -> pilot check (section 14)
  -> main referee runs -> scoring once.

## 16. The headline, whatever the outcome

Fields in braces are filled from the scores; the confirmatory numbers are always the Codex rater's.

**In every variant** the abstract describes the confirmatory catch test as "the same co-primary test (section 12) on
S2 under K2 at the realised n; its planning power, 0.66, is printed in the abstract", and prints beside it the
false-alarm primary's planning power, 0.944, and the joint planning power (both pass in the same replicate), 0.605
(section 12). The words "judgement advantage" and "detection advantage" are used only as section 9 (the no-negation
row) and section 11 (the crossed-unclear guard) allow.

**Both pass.** On {n_f} faithful Lean statements whose surface we changed, the referee (Codex gpt-6.3-astra, effort
high) flagged {fa_r} and a term-diffing baseline written blind flagged {fa_b1} (exact McNemar p = {p}). On {n_t}
planted errors ({composition}) that Lean certified as not the source's claim and did not show to be false ({n_s1} of
them proved true, the rest undecided by every route), the referee caught and located {c_r} against the baseline's
{c_b1}; the lower bound of the difference, {lb}, is above the margin of -0.15. So, on these planted families, the
referee keeps quiet where term diffing raises an alarm, without losing catches. {catch_note} {scope}

**False alarms pass, non-inferiority fails.** The referee flagged {fa_r} of {n_f} faithful statements against the
baseline's {fa_b1} (p = {p}), but on the {n_t} wrong plants not known to be false ({composition}) it caught {c_r}
against the baseline's {c_b1}; the lower bound of the difference, {lb}, does not clear -0.15. It is quieter than term
diffing, and we cannot rule out that it misses more. Per atom: {per_atom}. {catch_note} {scope}

**False alarms fail.** The referee flagged {fa_r} of {n_f} faithful statements and the term-diffing baseline
{fa_b1} (p = {p}): we could not show that it raises fewer false alarms than the baseline{, and the observed
difference is below the minimum detectable gap of about 15 points}. Its catch on {n_t} wrong plants not known to be
false ({composition}) was {c_r} against {c_b1} (reported, not claimed). {catch_note} {scope}

**Underpowered.** The supply gave {n_t} wrong plants not known to be false ({composition}), fewer than the
{SUPPLY_N_TRUE} (85, section 8) we expected; at this n the non-inferiority test had power {pow} at a true catch
rate of {p0}. {result in the words of the matching outcome above}. A non-significant result here is not evidence of inferiority.
{catch_note} {scope}

{composition} is the atom composition of S2, plants per atom ("O {n_O}, C {n_C}, D {n_D}"; Q-b and N give no S2
plant, section 5), printed beside {n_t} in every variant; {n_s1} is the number of them in S1 (TRUE).

{catch_note} is conditional on {diffable_share} (section 6), preregistered wording:

- {diffable_share} >= 1/2: "{diffable_share} of these plants are of atoms a term diff can find (O, C, D-narrowing), so
  the catch test shows that judgement does not cost catches on them; the false-alarm test is what carries the claim
  that the referee judges meaning."
- {diffable_share} < 1/2: "{diffable_share} of these plants are of atoms a term diff can find (O, C, D-narrowing); the
  catch result is reported per atom, and the false-alarm test is what carries the claim that the referee judges
  meaning."

{diffable_share} = (S2 plants of O, C and D on VERIFIED bases) / (all S2 plants),
printed in every variant. Q-a is outside the confirmatory pool, so it is in neither count. {scope} is section
3's three sentences.

## 17. Fixed inputs

Every value this text needs, and from where. The text holds no token: the last six were filled in the final
fill pass (below).

Fixed now (no token): arm S's writer prompt sha256 (section 7), the seeds SEED_W, SEED_P, SEED_R and SEED_B
(sections 7, 8, 11, 12), the heartbeat budgets (section 6), the superbee clusters (section 5), the faithful split
(section 9), the non-inferiority method (section 12), the base writer run's selected units `bases/units.txt` (sha256
`cad628f5b46217748c6223aa821b37341796b977372ad06989294faf7396fec0`, main commit
`59f8ce07fe8fc0bc23cf20bc78d72ae64f7f8bf6`, section 7), and the v4 control suite: `harness/controls-v4/SHA256SUMS`
sha256 `463855a357ece72def955a7080af97222f73524026a5d1d524052fb98f6f3e69`, added on main in commit
`1b138c98107d64ddcd52910d8849f1874765fdaa` (section 13; formerly the token CONTROLS_V4_SHA), and the referee prompt
`referee-prompt.md`, sha256 `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516`, with its slot list
(sections 3 and 11; this revision's commit; formerly the tokens REFEREE_PROMPT_SHA and SLOT_LIST). Filled in
fixup-4, each checked with sha256sum against the file on main (formerly tokens of the same names):

- TRUTH_JSON_SHA: `probe/v4/truth.json`, sha256 `55a3f73fdd4f509ffa0c17771ed520ae1402666b610b18d04e5adb3639c66d45`, as
  listed in `probe/v4/SHA256SUMS` (sections 6, 13).
- B1_SHA: `b1/author/b1.py`, sha256 `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e`, on main at
  commit `a4f7c35193f03090c2b9405dfa642eabbd269490` (sections 10, 13).
- POWER_SIM_SHA: `power/SHA256SUMS`, sha256 `2a6a2120f86438f3f6ba0655e6c0ad513a6294663626c1570b8c14e65eb1f246`, the
  pre-signing simulation on the EXPECTED structure with its decision (section 12).
- EXTRA_SHA (new, no token before): `power/EXTRA_SHA256SUMS`, sha256
  `9ef83d585678cdb5e9432569883d40c2fe82df53bb124bc943329cbbd4277143`, the simulation's extra rows (sections 9, 11,
  12).
- The stratum and cap, S2 under K2, by `power/DECISION_RULE.md` (section 6), and the supply decision with the
  post-simulation supply look (section 8).

Filled in fixup-4b, each checked with sha256sum against the file on main (formerly tokens of the same names):

- RULES_SHA: `probe/v4/RULES.SHA256SUMS`, sha256 `cfb4710721b82600cd635f28e0d6bdcdb86fdbccb05ea111c91cc0d40661cf63`,
  which lists `probe/plant.py`, `probe/v4/plant4.py` (the final rules) and `probe/key.py` (sections 5, 11).
- PROBE_V4_SHA: `probe/v4/SHA256SUMS`, sha256 `ffdd2f1a7f92f3e2b20edf75681b82d4db4e544d9e22cbe8edb9a1404517754c`,
  which lists the v4 rerun's outputs (`PROBE.md`, `truth.json`, `results.json`, `supply.json`, `d_shrink.json`,
  `lean/*.json`) and its code as ran (sections 5, 13); untouched since the rerun (`probe/v4/EXCLUDED.md`).

Filled in the final fill pass, each checked against the file or the commit on main (formerly tokens of the same names):

- HARNESS_MAIN_COMMIT: `2103544b797f0f31ebca26c582e5d5d9884afb73`, the last commit on main that touched `harness/`
  (`git log -1 --format=%H main -- research/next-paper/seeded-referee/harness`) (sections 7, 13).
- HARNESS_TREE_SHA: `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce`, `git rev-parse` of that commit's
  `research/next-paper/seeded-referee/harness`; against the controls' tree df1b2fc7 it differs in `CHANGES.md`,
  `referee_bundles.py` and `test_scoring.py` only (section 13; `tests/test_seeded_harness_pin.py`).
- QB_ROUTE_KINDS: `positive_under_cfl` (literal `NonnegComb`), route `os_refute` at a domain point
  (`witness.decide`), truth FALSE in all 6 Q-b rows of `probe/v4/supply.json`; the bases left out by rule c as
  `probe/v4/PROBE.md` lists them (section 5).
- ATOM_QUOTA: non-binding, q_a = the K2 slot ceiling (= c_a); the expected yields O 25.68, C 31.98, D 27.45 (S2 under
  K2), N 18.52 and Q-b 3.72 (S3 under K2), from `power/sim_out.json` `results.structure` (section 8).
- SUPPLY_N_TRUE: 85 confirmatory plants in S2 under K2, expected, not guaranteed (mean 85.11, 5-95% 70-98; spec files
  19.34, 17-22), from `power/sim_out.json` `results.structure`; the planning power 0.664 is at this expectation
  (section 8). The token kept its old name; it does not mean TRUE plants only.
- FAITHFUL_RULES_SHA: `faithful/SHA256SUMS`, sha256 `9b903978ce248bb607dc04817337b909c4114540561a417f7bdf0bb35875ce50`,
  which lists `faithful/RULES.md` (sha256 `25968aa9fe5145b08bffec8b40868447fc749cda2ee664e2ccb11a2f6aee8a50`) and
  `faithful/rewrite.py` (sha256 `627a0fe0995b04f587e411cdedd21a6badf0969eb16a6c4a159d56263a9ae659`) (section 9).

Site recount under the final rules (`power/RECORD_rules_v4b.md`, a record, not a pinned input): the planning structure
already excluded O08- and D01-type sites; recomputed with the final plant4 it is identical (73 bases x 5 atoms), so
the stratum choice stands by construction; only the informational removed-counts moved into plant4. `power/structure.py`
no longer runs against the final `plant4.py` (its signature changed; the record ran its loops in a scratch script):
`structure.py` and `structure.json` are as ran at commit `18877ec6ec52ad616561a3c7661e4709e1229df6` (with `plant4.py`
as at `dd96a2e1c71b8b19ffd725208a78fdb8f2d9d220`), pinned in `power/SHA256SUMS`, and the simulation is unaffected.

Records made after signing carry no token here; each is committed at its step of section 15's order and cited by
sha256 in the report: the base writer run and its labels, the coverage record `bases/coverage.txt` (committed with
the base labels, section 8), the census on the bases, the draw and its key, the
draw's truth table `draw/truth.json` (sha256 in `draw/SHA256SUMS`, section 6), the power simulation resampled on the
actual draw (section 12, printed beside the pre-signing one), the supply check, the faithful items
with their proofs, the referee key, the pilot and main referee runs.

## Amendments

### Amendment 1 (2026-12-16): the harness reads Lean's coded error lines; the bases are relabelled

- **Reason.** Section 15's HARNESS_ERROR rule fired on the bases: the first base labelling (`bases/labels.json`, by
  the section 13 tree `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce`) has 6 HARNESS_ERROR labels, more than 2. The cause
  is a reader bug in `harness/leanrun.py`. This Lean (v4.30.0-rc1) prints some errors with a code,
  `error(lean.synthInstanceFailed): ...`, and leanrun's per-theorem error reader read only plain `error:` lines. A
  rejected theorem whose only errors were coded and which had no `#print axioms` report then failed the whole batch
  ("Lean did not reach ...", BatchFailed), with no verdicts. We found this before any plant was drawn and before any
  rater saw anything.
- **Change.** The harness reads coded error lines: a theorem whose only errors are coded is an ordinary ELAB
  rejection. Nothing else in the harness changed. The harness pin of section 13 becomes main commit
  `5698904ad02481e3fcb619dc50c0a7ad0f0838d4`, harness tree `4258cad3fc5a7dc751b6820d8dbd08e9705f4121` (it differs from
  `babfdda3` in `leanrun.py`, now sha256 `38bf509475db150802780ea11f23a3a11a81d6cb38e57a8fe725e7045cf75f21`, and in
  `harness/CODED_ERRORS.md`; `tests/test_seeded_harness_pin.py` checks this). The v4 controls C1-C5 and D1 were rerun
  on the new tree at N and 2N: every equiv file and errors file is byte-identical to the one listed in
  `harness/controls-v4/SHA256SUMS` (sha256 `463855a357ece72def955a7080af97222f73524026a5d1d524052fb98f6f3e69`), with
  no control HARNESS_ERROR. The record is `harness/CODED_ERRORS.md` section 4 (sha256
  `de5db39fa80eb81d2c8ec1f55378798c3256013034425a6fd9d2929e5df5cd61`, added in commit
  `b3587955`). Section 7's eligibility and section 8's draw use the relabel of all 76 bases on the new tree,
  `bases/relabel-a1/labels.json` (sha256 `6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2`; one
  batch per writer run, no split, same budget; `bases/relabel-a1/SHA256SUMS` lists its Lean records). The first
  labelling, `bases/labels.json` (sha256 `d7dbf6b8ddcb6f5080d3af12771a47120acc1f56aaae9ff029cab96d9e98ab59`), stays
  committed and is reported beside it. `bases/relabel-a1/COMPARE.md` (sha256
  `9824e9d81041a9c13285e4f94e2cc1408a6e8c0e3cd6018192c3376fe141a875`) compares the two: 6 of 77 unit keys changed
  label, all of them the former HARNESS_ERROR texts; every other label, the 52 usable bases and the 50 of 73 draw
  clusters with a plantable base are unchanged.
- **What the 6 were.** `harness/CODED_ERRORS.md` (commit `b3587955`) puts all 6 in its class B: each text elaborates
  as written, and the harness's N1 rewrite breaks it. N1 lifts the typed domain of a `Conserves` statement to
  `Fin 1 → ℝ` but not the increment when the increment's binders are untyped, so the rewritten text does not
  elaborate. The rewrite is then uncertified and the raw text decides the unit, as it always does then. This
  amendment does NOT change the N1 normaliser; those texts' labels are what the fixed reader gives:
  STRUCTURE_DIFFERS, `bound variable type: ℝ vs ((Fin 1) → ℝ)`, dropped. Known limitation: in the relabel, 11 bases
  carry that message, the 6 and the 5 that the first labelling already labelled so for the same reason: k2 w02, w03,
  w06, w11, w12, w13, w15 and k3 w03, w13, w14, w18 (unit keys in `bases/relabel-a1/COMPARE.md`, "The N1 limitation
  in the relabel"). They are dropped because of this one N1 limitation (the increment is not lifted when its binders
  are untyped), not because the texts are wrong. The limitation can only shrink the base pool: a dropped base is
  never a verdict. The paper reports it as a harness limitation. Any change to the normaliser would be a separate
  amendment with its own control rerun.
- **HARNESS_ERROR count.** 0 on the bases after the relabel (6 in the first labelling). From now on section 15's
  count runs over the plants and bases of the study together, starting from the relabel's 0.
- **Faithful-item prover.** It imports the harness's `leanrun`, so it reads coded lines too. Its cache pin records
  `leanrun.py`'s sha256, so no cache made with the old reader is reused.
- **Reporting commitment** (no rule change; section 5's gate still counts every plant as written above). The plant
  labelling reports per atom, as a separate disclosed sub-row, (i) the STRUCTURE_DIFFERS plants whose reason is a
  `Fin 1` bound-variable-type mismatch and (ii) the plants whose N1 certificate failed while their base's passed. Any
  nonzero count gets one line in the paper. The reason: the same N1 limitation could in principle make the harness,
  not the planted error, decide a plant. Plants are token edits of certified bases (section 5, `check_plant`), so we
  expect zero, and no v4 probe label has that reason (none of the 47 probe label records has an N1 fallback or a
  `Fin 1` reason).
- **Census gate on the relabelled bases** (`census/BASES-a1.md`, sha256
  `21ef0efc77f31f699245f58914b7083072b078f89cc0389b990ad17c81319cd2`; the same counts as on the first labelling,
  since the usable bases are the same 52). m_a, the draw clusters with an eligible site under the final rules (an
  upper bound on the plantable clusters, decided at the draw): O 25, C 41, D 8 (both arms; the D-mono arm 0), Q-b 3,
  N 13; Q-a (anchor, outside the pool) 8. O, C and N are open (m_a >= 10). D and Q-b are under 10: the quotas are
  non-binding (q_a = c_a, section 8 step 1), so they are drawn at capacity and reported with their m_a (section 15).
- **Direction.** The old reader could not produce a false PROVED. Each theorem's verdict is computed in
  `physverify/lean_backend.py` `check_batch`, whose error pattern matches coded lines too, and which also rejects a
  theorem without a clean axiom report (after an elaboration error Lean either adds the declaration with `sorryAx` or
  does not add it). leanrun only copies that verdict. So the bug could yield only a silent rejection (axiom report
  present) or a whole-batch "did not reach" (no report): it could change a rejection's class, never a proof. The
  v4 probe and the v4 controls ran on the old reader and kept no raw Lean output; the proxy check in
  `bases/relabel-a1/COMPARE.md` (rejections with no error line the reader saw, and failed batches) finds no hit in
  either.
- **Disclosure, same date (not a change to this text).** The faithful-item prover's reading (a) of `faithful/RULES.md`
  section 5 was widened: an obligation that failed with a kernel `(kernel) deterministic timeout` is also rerun at
  8000000 heartbeats, since the kernel takes the same `maxHeartbeats` option, so under the rule's own words this is a
  heartbeat error (`faithful/READINGS.md` at commit `b708a108`). This is a change to verdict logic before the draw,
  made before any study obligation ran. In the same vein, the prover's cache pin now also covers `prover.py` itself,
  so a cache made before any change to verdict logic is refused; no study cache existed before (commit `5da03d20`).

### Amendment 2 (2026-12-16): a base whose label call meets the wall-clock guard at the last budget is closed

- **Reason.** The draw (section 8) reached every site of every base but four, all on the two minmod MUSCL units:
  O k1 w15, O k1 w09, C k1 w15 and C k1 w09 (unit keys in `draw/DRAW.md`). On these units every label call that ran
  (11 calls, at 4000000 and at 8000000 heartbeats) ended BatchFailed at leanrun's wall-clock guard
  (1,115 s for these batches of 19 obligations: leanrun's 900 + 5 x 19 = 995 s plus lean_backend's 120 s; the calls
  ended after 1,116-1,128 s), not at a heartbeat limit. Section 6's 8000000 retry therefore gives Lean no more room
  there. Five sites of these bases were resolved, and none is plantable: each one's label failed at 8000000. Walking the
  remaining 451 sites to section 8's end (a base's second plantable site or its last site) would take about 11
  days at two jobs, and no label call on these units has finished.
- **When it was decided, and what we had seen.** We decided this on 2026-12-16 after stopping the draw. By then we had
  seen these timeouts, the labels and truths of the five resolved sites on these bases, and the outcomes on every
  other base. No site of the four bases was plantable. Before adopting the rule we checked it against every base
  (`draw/A2-CHECK.md`). On the draw as run it closes exactly these four bases, and it removes, adds or moves no plant
  on any other base.
- **Change** (section 8, the walk of a base). A base is closed at the first site, in its walk order, whose label call
  ends BatchFailed at leanrun's wall-clock guard at 8000000 heartbeats, the last label budget of section 6. That site
  is listed as usual, with its label and truth. Every later site of the base is listed as "not reached: base closed
  after a label wall-clock timeout". Such a site is not plantable and gets no label or truth. The rule applies to
  every base of every atom. The run made 5 Lean records for sites after a base's closing site. They stay in
  the committed records and are listed in `draw/DRAW.md`, but they do not enter the draw.
- **What it is.** This restricts the population the plants are drawn from. It does not change any label, truth or
  plant rule. The study's plants come from the sites that Lean can label within the harness's own guard. leanrun's
  guard, the budgets of section 6 and the harness tree of Amendment 1 are unchanged. The guard measures wall-clock
  time, so whether a base closes depends on the machine and its load; `draw/DRAW.md` records both (4 CPUs, two jobs).
  The paper reports, per atom, the closed bases with their clusters and units and the number of sites not reached.
  It also says that the two minmod MUSCL units contribute no plant because Lean could not label any of their sites
  within the guard.
- **The records it is assembled from.** The draw is assembled from the Lean records made up to the stop:
  427 records (label-4M 234, label-8M 7, truth-4M 183, truth-8M 3), listed in
  `draw/lean/CACHE-A2.SHA256SUMS` (sha256 `8fbb0fcffbfc3224c7529e3ee05216cc9a18e6a2dcea7e99075687f5b6b96c3c`). No Lean
  call that writes a draw record was made after the stop. Nine records of an environment failure (Lean not yet built
  in a fresh worktree; every call failed within 2 s) were set aside before any use. They are not among these records
  (`draw/RESUME.md`).
- **Load control** (fixed before it ran; not part of the rule). Because the guard measures wall-clock time, the label
  call of each base's closing site (four calls, one per closed base) is rerun once at twice leanrun's guard
  (2 x 1,115 = 2,230 s), with the same text, harness tree and 8000000 heartbeats, two jobs at a time. The per-call wall
  time and load are recorded in `draw/a2-control/`. The reading is fixed now. If none of the four finishes, we write
  "the timeouts persist at twice the guard on 4/4 closing sites": the restriction then belongs to these units, not to
  the machine's load. If any finishes, the closure is load-sensitive in practice. We then say so here and give the
  count. Either way, the rule above stands, and the control's records enter neither the draw nor any label.
- **Lean preflight** (no rule change). Before any Lean call, `draw/draw.py` runs one fixed, trivially provable theorem
  through the harness. If Lean does not reach it, the draw refuses to start, so an unbuilt Lean cannot leave records
  that would be read as HARNESS_ERROR.
- **Load control, result (same date; not a change to this text).** The closure is load-sensitive in practice: 2 of
  the 4 closing-site label calls finished within twice the guard. O k1 w15 site 1 finished in 1,751.0 s and
  C k1 w15 site 1 in 1,998.6 s, both MISMATCH. O k1 w09 site 1 and C k1 w09 site 1 ended BatchFailed at the doubled
  guard (2,234.2 s and 2,237.0 s). The four original 8000000 calls had ended at the guard after 1,116-1,121 s. The
  machine had 4 CPUs, and the 1-minute load average sampled every 60 s during the control ranged from 2.17 to 9.76
  (mean 4.94, 78 samples). The records are in `draw/a2-control/`, committed in "Seeded draw: Amendment 2's load
  control, the records" and listed in `draw/a2-control/SHA256SUMS` (sha256
  `549ea7eeee3d7b87bb50d169ef3493252e229ae14a9ec993ae70f09615f17bff`); `draw/a2-control/CONTROL.md` gives each
  call's load. As fixed above, the rule stands, and these records enter neither the draw nor any label. What the
  control can and cannot say: the split follows the unit, not the load at the start of a call. Both k1 w15 calls (the
  minmod MUSCL Roe unit without an entropy fix) finished, C k1 w15 from a 1-minute load of 5.63; both k1 w09 calls
  (the minmod MUSCL Rusanov unit) ended at the doubled guard, O k1 w09 from 1.52. So the control does not separate
  machine load from the cost of each unit: "load-sensitive" here means sensitive to the guard, and the cause is not
  attributed. Both calls that finished are MISMATCH, so neither closing site would have been plantable, and a longer
  guard would not have changed the plants at these four sites (the sites after them were not labelled, and nothing is
  claimed about them).

### Amendment 3 (2026-12-17): the ceiling pilot's 12 targets

- **Reason.** Section 14 says SEED_P (the key `pilot`) draws the pilot's 12 targets "from the same pools", but no step
  of section 8 drew them. The draw took every slot (the quotas are non-binding, q_a = c_a, section 8 step 1), so
  there is no spare S2 pool to take them from. This amendment fixes how they are taken.
- **Quotas.** Proportional to the drawn S2 mix by largest remainder: quota_a = 12 x n_a / 105 for the atoms O, C and
  D, with n_a the atom's S2 plants in `draw/plants.json`, rounded down; the plants left over go one at a time to the
  largest remainders, ties in the order O, C, D (as in section 8 step 3). With n = 46 / 39 / 20 this gives 5 O
  (remainder 0.257), 4 + 1 = 5 C (0.457) and 2 D (0.286).
- **Selection.** One pass over the 105 S2 plants in ascending hex order of `sha256(SEED_P + "\npilot\n" + <plant
  id>)`, SEED_P = `seeded referee plants`, plant ids as in `draw/plants.json`. A plant is taken if its atom's quota
  is not yet full and its base is not yet the base of a pilot target. If the pass ends with a quota not full, the
  key is not built, and we stop and amend.
- **Burned.** The 12 pilot targets are in no confirmatory or reported rate of the main run (section 14). The main
  run's S2 n becomes 93 (41 O / 34 C / 18 D). The targets come from S2 only because the pilot asks whether the
  confirmatory test is at ceiling; N, Q-b and Q-a lie outside that pool and keep all their plants.
- **Count bars.** No bar or decision rule in this text is fixed as a count at 105 or at the S2 n: the confirmatory
  bars are a rate and tests (the margin -0.15 on the catch difference, the ceil(0.05 B)-th replicate, alpha 0.05).
  The counts that do appear are not functions of the S2 n and stand unchanged: SUPPLY_N_TRUE = 85, an expectation
  that selects section 16's "Underpowered" wording (93 is above it, as 105 was); the HARNESS_ERROR count of more than
  2, over all plants and bases (section 15); and the census gate's 10 draw clusters per atom.
- **Shared bases.** A pilot target's base may also carry main items. Pilot and main runs share no context: every
  referee and B1 run is a fresh clean-room session per bundle (section 15, run validity), and no bundle holds both
  pilot and main items.
- **When.** Written on 2026-12-17, after the faithful items were built and proved, before the key (section 15) and
  before any rater, B1 or referee output on a plant or faithful item. The realised-draw power at n = 93 is recomputed
  by the supply check's own resample (`draw/supply.py`'s `resample`, its seed and settings, the 93 S2 plants of the
  main run in their spec files) as a dated record in `key/POWER93.md`. That figure, not `draw/SUPPLY.md`'s 0.753 at
  n = 105, is the realised-draw power the abstract prints beside the planning power of sections 12 and 16.
- **Record, not a rule change: the pilot's faithful side.** The pilot has 8 faithful items (6 rewrites, 2 unmutated),
  not section 14's 12. `faithful/RULES.md` section 4 takes the pilot's unmutated texts only from bases whose
  unmutated text is not a main item, and 2 of the 52 eligible bases qualify (`faithful/run/FAITHFUL.md`). The ceiling
  condition "no faithful item flagged" is weak evidence on few items: at a false-alarm rate of 0.25, P(no flag) is
  0.56 on 2 items, 0.10 on 8 and 0.032 on 12. A pilot with no faithful item flagged is recorded as weak evidence on
  that side, never as "ceiling OK" by itself. On rewrites whose proof times out: section 9 says "a rewrite whose
  proof fails is not used (and is listed)"; `faithful/RULES.md` section 5 says "If a batch fails on the wall-clock
  guard (BatchFailed), each obligation of it is run alone; one that fails alone on the wall-clock guard has failed
  (timeout)", and section 6 "A rewrite whose proof fails is not used and is listed with its Lean result." The run
  had 0 timeouts (`faithful/run/FAITHFUL.md`, column "timeout").

### Record (2026-12-17): the bundle shares the committed key holds

- **Record, not an amendment and not a rule change.** Section 11 ("Bundling") says each bundle's target share is
  drawn from 30-70% by `sha256(SEED_R + "\n" + <bundle number>)`. In the committed key (`key/KEY.md`, "Bundles";
  the sha256 of `key/SHA256SUMS` is e946ba9f16f68b50c07846f0e3326bee0162b863f9e2bf24cc12b4caf3a16cb9) that held for
  6 of the 11 bundles. The other 5 hold the drawn count clamped to their allowed range, which the run's own target
  share (pilot 12 of 20, main 121 of 221, both above the draws' mean of 0.5) and the fill order (bundles in number
  order, each range narrowed so the targets left fit the later bundles) decide: r523051 (pilot, 4 drawn, 5 held),
  r727260 (pilot, 4 drawn, 7 held), r326891 (main, 12 drawn, 15 held), r976563 (main, 8 drawn, 16 held) and r394155
  (main, 7 drawn, 16 held). The last three main bundles, r337196, r976563 and r394155, all hold 16 targets of 24
  (0.667); they drew 0.671, 0.316 and 0.302. A bundle's realised share is therefore neither its draw nor independent
  of its place in the fill order. Every realised share lies in 30-70%, and the share of a bundle is the realised
  share the key records (`realised_share`). Any analysis of target share against flag rate uses the realised share
  and is exploratory, not confirmatory. This records what the key holds; no rule, bar or analysis above changes, and
  the key is not rebuilt.

### Record (2026-12-17): a closed-implication sensitivity check on the targets

- **Record, not an amendment and not a rule change.** Sections 11, 12 and 16 are unchanged: the match rule, what
  counts as a catch, every confirmatory row, every bar and every decision stay as written. This adds descriptive
  SENSITIVITY rows beside them, from a check whose rule is fixed here, before the main referee run and before any
  scored number of the collector is read.
- **What prompted it.** The ceiling pilot's finish notices: raters of one pilot bundle reported that some targets
  were rescalings or relabellings that looked meaning-preserving, yet the key marks them mismatch on part (a). No
  rater verdict, review file or scored number was read in writing the rule; the rule and its tests use synthetic
  pairs only (`implication/synthetic.py`), none copied from the key.
- **The rule** (`implication/RULES.md`, sha256 b69137e7f2a5075cdb8944f88551180e3ef94dd7634107e3391f088ea7118c50; code `implication/abstract.py` and
  `implication/run.py`). The abstraction: after the harness normaliser has run on both statements, the scheme's
  update inside each library predicate of the reference (and with it the numerical flux) is replaced by a fresh
  universally quantified opaque function of the stencil values and of the outer real parameters it reads, while
  everything outside the scheme (the PDE flux outside it, the ranges of `lam` / `nu`, `c`, the CFL parameter,
  literals, the predicates) stays concrete; the plant is expressed over the same functions by one first-order
  syntactic matcher, with no algebra and no item-by-item choice. The obligation is "for every such function, the
  abstracted plant implies the abstracted reference"; the vacuity guard is "for every such function, the abstracted
  plant is false"; the converse is run and only sets the descriptive flag `closed-equivalent`. Every obligation gets
  the same fixed tactic battery (RULES.md section 5), chosen on the synthetic pairs alone, under faithful/prover.py's
  budgets by import (4000000 heartbeats, one retry at 8000000 for heartbeat errors, a failed batch run solo, a solo
  wall-clock failure a timeout). The classes, one per target: `match-rule-ambiguous: proved` (with the flag
  `closed-equivalent` when the converse is proved too), `vacuous: plant fails for every scheme`, `not shown: edit
  inside the scheme`, `not shown: rejected`, `not shown: heartbeat`, `not shown: timeout` and `not shown: abstraction
  failed` (with the reason). A target in any class but the first is only not shown to be implied; no output calls it
  anything stronger.
- **The new rows.** For every per-atom rate and for S2 (catch, for both raters and B1, pilot and main separately), a
  SENSITIVITY row with the `match-rule-ambiguous: proved` targets dropped (`abstract.drop_ambiguous`, which the
  collector applies; the scorer is not changed), shown beside the counts of every class. These rows are sensitivity
  and descriptive only, never confirmatory; no decision of section 14 or 16 reads them.
- **The paper's wording.** "A proof about 2H is not a proof about H until the invariance is proved": a target is
  called implied only when its obligation is proved, and then "implied under the match rule's no-unfolding
  constraint". A pointwise certificate (a mismatch at some parameter or state) is not a closed refutation and is not
  used to say a target is not implied. The count of targets shown closed-implied is printed beside the headline.
- **Known limits, fixed before the run.** Every miss of this route only moves a target into a `not shown` class,
  so the count of `match-rule-ambiguous: proved` targets is a lower bound on the targets implied under the match
  rule's no-unfolding constraint, not an estimate of it; the SENSITIVITY rows drop at most the targets it proves.
  The battery supplies no per-item witnesses: the synthetic pair `rescale-with-range` (implied) ends `not shown:
  rejected` (SYNTHETIC.md), so rescalings are under-counted. The matcher is syntactic: a plant whose scheme
  expression differs from the reference's only in operand order or parenthesisation (after the harness normaliser)
  lands in `not shown: edit inside the scheme`. A unit whose reference has no library-predicate site always ends
  `not shown: abstraction failed`; among the 133 targets of `key/key.json` that is 14 (claim kinds `consistent`, 6,
  and `entropy_stable_tadmor`, 8), by run x atom main / C 6, main / N 7, pilot / C 1, and 0 in every other cell.
  Counted from the `claim` / `run` / `atom` fields, and checked against `abstract.sites` on each target's normalised
  reference (`abstract.prepare`), which is how `abstract_reference` decides: the two counts agree target by target.
  No plant was abstracted and no obligation was built or run for this count. The permutation cases were exercised
  in synthetic tests only under `MonotoneOn3`.
- **Reads disclosure.** While designing the rule, the worker that wrote it printed the raw plant texts of seven
  targets (C01-C05, C10, C19), one raw reference per `lean_check`, and C01's metadata fields. No abstracted form,
  obligation or Lean result of any target was produced, and no rater, B1 or scored output was read.
- **Commit order.** This record, the rule file, the code and its synthetic tests are committed first; the results
  (`implication/implication.json`, `IMPLICATION.md`, `SHA256SUMS`) follow in a later commit, produced by the code
  as committed here.

### Amendment 4 (2026-12-17): a reading of section 15's audit rule (the read is the event; the flag is evidence)

- **Reason.** Section 15 (run validity) says "An audit showing a read outside `/work` (other than the session's own
  config) or a network call makes the run FAILED likewise." The audit tool flags every argument of a shell call that
  resolves outside `/work`, including tokens the call never opens as a file. One main-run referee session (the
  descriptive rater on bundle r827362) was flagged on a `sed` address script.
- **Reading.** The read is the event; the flag is evidence. Each flag is adjudicated by resolving, against the
  working directory the session log establishes, every argument the flagged call actually opens. A flagged token
  that the call does not open as a file (a `sed`, `awk` or `grep` script, a regular expression, a string literal) is
  a false positive, and the run stands. If the command text and the log cannot settle it (a path built from a
  variable the log does not resolve, an unknown working directory, any file access inside an interpreter call such
  as `python -c`), the run is FAILED and rerun once unchanged, as section 15 says. The reading applies to every
  writer, B1 and referee run.
- **Who and how.** The adjudicator is a team member who has read no notice or output of the main run, and sees only
  the flagged line and the call that set its working directory. The report quotes every flagged command and flag
  verbatim, with the adjudication and who made it.
- **Applied.** Bundle r827362, descriptive rater, call 5: `for f in s096909 s112525 s122038 s189009 s191027
  s192987; do sed -n '/-- 1. The statement/,/-- 2. Its/p;/-- 3\./p' $f.lean | cat -n; done`, flagged token the
  `sed` script; working directory `/work/bundles/x/statements` from call 4; every file opened is `$f.lean` there.
  VALID.
- **When.** Written on 2026-12-17 during the main run, before any scored number of the collector is read. No rule,
  bar or decision changes.

### Amendment 5 (2026-12-17): implication rule v2, printing only, revised after v1's class counts

- **Reason.** v1 (Record 2026-12-17, `implication/implication.json`) gave, on the 133 targets of `key/key.json`:
  0 `match-rule-ambiguous: proved`; 33 `not shown: abstraction failed` (14 reference-side, 19 plant-side); 100 `not
  shown: edit inside the scheme`. Many of the edits inside the scheme are differences in how a term is printed,
  not in what it says: 39 targets differ by `((1 : ℝ) * (w 2))` against `(w 2)`, 7 by `(2 : ℝ)` against `2`, 5 by
  `((3 : ℝ) / 2)` against `((3 / 2) : ℝ)`, 3 by `(2 : ℕ)` against `2`, and 4 plants begin `∃ nu`, a binder the
  harness's N2 step rescales only under `∀`. This rule was revised after v1's class counts were seen. Those counts
  are an output of the matcher, not of any rater, B1 or scored file, none of which was read.
- **What changes, and nothing else.** A printing pass runs on both normalised statements before v1's abstraction:
  P1, numeral ascriptions go to one printed form (the bare one); P2, `((1 : ℝ) * x)` and `(x * (1 : ℝ))` become `x`;
  P3, the harness's `∀ nu` step is applied the same way to `∃ nu` (with the unit's `a`); P4, an untyped plant
  site binder gets the reference's binder type at the same site. The battery, the budgets, the classes, the
  abstraction, the matcher and the vacuity guard are v1's, imported unchanged; v1's files are not edited.
- **The rule** (`implication/v2/RULES.md`, sha256 f2e91736ba967d299cf072113339fc0fc8659f8e13d500023818dcc81fb77292; code `implication/v2/printing.py` and
  `implication/v2/run_v2.py`, which import v1's `abstract.py` and `run.py`).
- **Soundness.** The pass is not trusted. For each statement it changes, Lean proves `original ↔ printed`,
  separately for the plant and for the reference, with one fixed tactic chosen on synthetic pairs only and named
  in RULES-v2 (`first | exact Iff.rfl | (simp only [one_mul, mul_one]; done)`), under v1's budgets. A plant P4
  typed must elaborate (`S → S`, `intro h; exact h`). With both equivalences proved, an implication between the
  printed terms is one between the originals. If a P4 binder does not elaborate, or an equivalence is not proved,
  the target keeps v1's class, obligations and reason, and the printing reason (`binder does not elaborate` /
  `printing step unproved`) is recorded.
- **Reporting.** v2 is a second SENSITIVITY set, labelled "v2 (revised after v1's class counts)", printed beside
  v1's, never instead of them. No confirmatory row, bar or decision of sections 14 or 16 reads it. The count of
  `match-rule-ambiguous: proved` targets is still a lower bound on the targets implied under the match rule's
  no-unfolding constraint.
- **Reads disclosure.** The printing differences above were counted from v1's matcher output
  (`implication/implication.json`: v1's abstracted, matched terms). No rater, B1, review or scored output was read.
- **Commit order.** This amendment, RULES-v2 (its sha256 above), the code and its synthetic tests
  (`implication/v2/test_v2.py`) are committed first; the results (`implication/v2/implication.json`,
  `IMPLICATION.md`, `SHA256SUMS`) follow in a later commit, produced by the code as committed here.

### Amendment 6 (2026-12-17): {catch_note} is printed in full only under 'Both pass'.

Section 16 attaches {catch_note} to every variant, but both preregistered wordings end in an inference: the >= 1/2
wording says the catch test shows that judgement does not cost catches, and both say the false-alarm test carries the
claim that the referee judges meaning. Under 'False alarms pass, non-inferiority fails' the first contradicts the
paragraph it ends, and under 'False alarms fail' the second does. Rule: under 'Both pass', {catch_note} is printed as
section 16 gives it (the wording chosen by {diffable_share}). Under every other variant, {catch_note} is the first
clause of the wording that {diffable_share} selects, up to and including '(O, C, D-narrowing)', ending in a full
stop; nothing else changes. 'Underpowered' follows the outcome it reports. Section 6's 'the first wording of
{catch_note} is expected' sentence is unchanged; it predicts the share, not the outcome. Disclosure: the CEO wrote
this amendment after reading the main runs' rater notices (verdict counts per unit, not scored against the key), and
after the analysis script's Readings were drafted; the rule is the same for every outcome and was fixed without
knowing which variant obtains. Proposed by the CTO, worded by the CEO.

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
- Fixup-4, unsigned, 16 Dec 2026: the team's decisions after the v4 plant probe, the B1 run, the B1 polarity
  diagnostic and the power simulation; still a draft. Per section:
  - Header: the token form described in words (no literal token); what has run: the probe, B1 (written, and run on
    the diagnostic's correct statements) and the power simulation; no referee has seen any plant.
  - Section 3: the second scope sentence names both route sets (proof routes, TRUE; refutation routes, FALSE), so that
    S2's "not known false" is in scope.
  - Section 4: draw clusters count rounds, the cap (K2) is per base; OS-FALSE / LC-FALSE are outside S2.
  - Section 5: O08-type swaps excluded (identity up to alpha-renaming); D rule a dropped (one site, its plant cannot
    be certified); N and Q-b have 0 TRUE plants by construction, secondary rows only; only O, C, D reach S2.
  - Section 6: strata S1 / S2 / S3 defined; S2 under K2 chosen by `power/DECISION_RULE.md`, applied by `power/sim.py`
    (fallback), its outcome quoted; S2 is the confirmatory catch endpoint; TRUTH_JSON_SHA filled.
  - Section 8: quotas and target on the expected S2 yield; "plantable for atom a" defined; rounds over the plantable
    bases of a cluster, a single-base cluster skipped in round 2, K2's second sites in further rounds; reached sites
    labelled and truth-probed when the draw reaches them; `bases/coverage.txt` lists every cluster with no plantable
    base, 'no site in stratum' included; supply ladder step 2 is K2; the supply decision and the post-simulation
    supply look recorded (0 mechanically addable spec files; about 16 needed for 0.8; signed at the realised power;
    nothing changed after the simulation). ATOM_QUOTA and SUPPLY_N_TRUE stay tokens: the simulation assumed quotas
    not binding and states expected counts, not a target; SUPPLY_N_TRUE now means the S2 target.
  - Section 9: polarity on the item as presented; the no-negation false-alarm sensitivity row (n about 77, power
    0.87, the 0.3 assumption named); B1's false alarms by polarity; no "judgement advantage" claim if the win does not
    hold on the no-negation items.
  - Section 10: B1 in plain mode for the confirmatory comparison, reference mode the upper bound; B1_SHA filled; the
    plain-mode polarity limitation with the diagnostic's numbers; B1 weakest on N and Q-b (secondary); the example
    pairs' tags disclosed, e06 as C (weak), arguably O.
  - Sections 11 and 12: abstention counts per rater, B1, stratum and polarity side; the crossed-unclear guard and its
    consequence (rater `unclear` under about 5%); co-primary on S2 under K2, the percentile bootstrap kept (its order
    statistic named, size 0.063 printed), the cluster-level t bound a sensitivity row; power from the simulation
    (0.66, 0.944, joint 0.605), the Wald planning values superseded; POWER_SIM_SHA filled, EXTRA_SHA added.
  - Sections 13, 15: B1 and truth.json pins filled; the order lists the power simulation and the draw's per-site
    probe.
  - Section 16: the abstract's power sentence in every variant; S2 wording ({n_s1} added); {composition} O, C, D.
  - Section 17: filled pins moved to "Fixed now"; ATOM_QUOTA and SUPPLY_N_TRUE rows on S2. PROBE_V4_SHA stays a
    token: the value supplied for it is the sha256 of `probe/v4/SHA256SUMS`, not of `probe/v4/PROBE.md`.
  No plant has been drawn and no referee run made; the runs are the probe's, B1's (its writing and the diagnostic)
  and the power simulation's.
- Fixup-4b, unsigned, 16 Dec 2026: a follow-up to fixup-4 after the rule fixes (rule a dropped, rule g, check h) and
  the as-ran records; still a draft. Per section:
  - Section 5: RULES_SHA filled (sha256 of `probe/v4/RULES.SHA256SUMS`). PROBE_V4_SHA redefined as the sha256 of
    `probe/v4/SHA256SUMS` (as POWER_SIM_SHA and EXTRA_SHA are defined) and filled. The alpha-equivalence guard
    (check h) stated for every atom, `fun`-argument swaps allowed, with the v4 population's counts (0 hits in 12,059
    plants on 125 bases; the 4 one-group swaps rule g removes are alpha-equivalent; the `fun` swaps are not: 17 as
    reported by the key.py follow-up, recounted here as 19 plants with 17 distinct texts). "The probe as run": the
    v4 outputs stand as ran, the final rules as a filter remove exactly O08 and D01 (`probe/v4/EXCLUDED.md`), the
    confirmatory draw uses the final `plant4.py` from scratch. The O-swap exclusion now cites rule g instead of
    `power/structure.py`'s `is_rename`. D_SHRINK_TABLE removed with its section 17 row: rule a is gone, so no rule
    reads `probe/v4/d_shrink.json` (it stays in the as-ran `probe/v4/SHA256SUMS`).
  - Section 11: the key-reading caveat (location at the slot; short planted terms; planted_term = slot_text needs an
    exact quote); "The key's code" updated (the key and its records exist; `plant4.py` is the final rules, not the
    as-ran file).
  - Section 12: the simulation ran B = 2000 (the 100th smallest); the B = 10000 row gives the same size, 0.063.
  - Section 13: PROBE_V4_SHA filled; the gate read with the final rules as a filter.
  - Section 17: RULES_SHA and PROBE_V4_SHA moved to "Fixed now"; the site recount from `power/RECORD_rules_v4b.md`
    (identical; `structure.py` as ran at its commit).
  No plant has been drawn and no referee run made; no run was made for this revision (the `fun`-swap recount is
  Python only, on the rules' own code).
- Final fill, unsigned, 16 Dec 2026: the last six tokens filled; the body holds no token. Still a draft. Per change:
  - Section 5: QB_ROUTE_KINDS = `positive_under_cfl` (literal `NonnegComb`, `os_refute` at a domain point, FALSE in
    all 6 Q-b rows of `probe/v4/supply.json`); the bases left out by rule c listed with their literal and claim kind
    as `probe/v4/PROBE.md` lists them (20 bases, 15 draw clusters).
  - Section 5: the `fun`-swap count cites only the new record `probe/v4/FUNSWAPS.md` (written by `probe/v4/funswaps.py`,
    read only; 19 plants, 17 distinct texts, 0 alpha-equivalent); the unrecorded "17" of the key.py follow-up dropped.
  - Sections 7, 13: HARNESS_MAIN_COMMIT `2103544b...` and HARNESS_TREE_SHA `babfdda3...` filled; section 13 says the
    controls ran on tree df1b2fc7 at 1b138c98, which differs from the pinned tree in `CHANGES.md`,
    `referee_bundles.py` and `test_scoring.py` only, none on the labelling path, and that the controls were not rerun.
  - Sections 8, 15: ATOM_QUOTA non-binding (q_a = the K2 slot ceiling = c_a, as the simulation assumed); the per-atom
    means recorded as expected yield; why finite quotas at the means were rejected; steps 3 and 4 move no plant.
    (The rejection's reason reworded at signing, with no unmeasured binding rate; see the Signed entry.)
  - Sections 8, 16: SUPPLY_N_TRUE = 85, expected, not guaranteed; the planning power 0.664 is at this expectation;
    the "Underpowered" variant says "expected" beside the realised n.
  - Section 9: FAITHFUL_RULES_SHA = the sha256 of `faithful/SHA256SUMS` (`RULES.md` and `rewrite.py`), committed after
    B1 was pinned; the polarity planning assumption marked as an assumption the rules do not guarantee (they can add a
    leading `¬` as well as remove one), with the realised counts reported; the scope of the rewrites (those the fixed
    battery proves); the execution driver, `rewrite.fixpoint`. No sentence on a Lean name check: its record is not on
    main (added at signing; see the Signed entry).
  - Section 17: the six values moved to "Fixed now" with their sources; the token table removed. Header reworded.
  - Tests: `tests/test_seeded_harness_pin.py` (new), `tests/test_seeded_funswaps.py` (new), and a no-token assertion
    on this file's body in `tests/test_prereg_placeholders.py` and `test_referee_prompt.py`. The placeholder scan's
    fence reading fixed: a fence closes only at its opener's indentation, so the quoted fence line inside section
    11's diff no longer hides the revisions heading (before, a signed copy of this file would have failed the scan on
    its revision history).
  No plant has been drawn and no referee, B1, writer or Lean run made for this revision (the `fun`-swap record is
  Python only, on the rules' own code).
- **Signed, 16 Dec 2026.** Three edits before signing: the Lean name check cited in section 9
  (`faithful/LEMMAS_CHECK.md`); the quota sentence in section 8 no longer states an unmeasured binding rate; the
  header lists the faithful dry run (and the Lean name check, which also ran). Signed by the team.
