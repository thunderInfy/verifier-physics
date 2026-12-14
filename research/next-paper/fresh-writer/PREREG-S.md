# Preregistration, P2 arm S: a fresh blind writer, spec -> Lean statement

Status: DRAFT (not agreed). Two reviewers of the team sign it; until then nothing below is binding and no writer,
referee or harness run has been made for this arm. Later changes after agreement go in Amendments, dated, with the
reason. This arm is separate from G1-enc (`../g1enc-referee/PREREG.md`) and its arm 10.ii
(`../g1enc-referee/arm-10ii/PREREG-10ii.md`), which it does not change.

Labels used throughout: **[proven]** checked by Lean; **[tested]** checked by a command whose text is in this
document (section 16 lists every command behind a count); **[conjectured]** expected, not yet checked; **[decided]** a
design choice of the team, not a fact.

## 1. The arm

Two questions, asked of errors we did NOT plant:

1. How often does an independent writer misformalize a spec claim as a Lean statement, and in which families?
2. Do the referees of arm 10.ii, with its brief and match rule unchanged, catch those errors?

The writer (section 5) reads a scalar scheme spec (JSON) and writes the Lean theorem statement of one named claim,
the layer that `physverify/schemes/lean_cert.py` (and, for the local maximum principle, `tools/sign_cover.py`) writes
by program. We write a reference statement for each unit (section 6), decide per unit whether the fresh statement says
the same thing pointwise (section 7), classify every difference (section 9), and then give the fresh statements to the
referees, blind (section 10).

**Arm S only [decided].** Arm C (claim prose -> Lean statement: the writer starts from a paper sentence, not from the
spec) is out of scope. It needs its own design: a source of claim sentences with a known spec, a reference for
prose (the spec is then part of what is judged, not given), and a way to separate a reading error from a statement
error. It is future work and gets its own registration.

## 2. Why this arm exists

- The statement store holds one natural error family: a spurious `0 < lam` on a claimed closed range that contains
  nu = 0. Arm 10.ii scores 9 statements of it (7 still in the store, 2 since fixed by `27376179`); 2 more with the
  same hypothesis are unscored there because their update divides by lam (`PREREG-10ii.md` sections 2-3). The
  other whole-statement kinds of the store match their claims' domains (`../domain-census.md`, bottom line).
- No claim value in any spec file was ever corrected in the history at `0974ca76`, and no second natural error
  family exists at the claim -> spec layer (`../spec-history-census.md`, conclusion).
- So every natural error we know of came from one writer (a program) and one template. Arm 10.ii's referees were
  scored on that template's errors only, and a referee that applies the spec format's range sentence alone would
  score 9 of 9 there (`PREREG-10ii.md` section 3, rule R'). A second writer, blind to the template, is the only
  source of natural errors of other shapes that we have.

What the census numbers above rest on is in those documents; this arm does not recount them. The counts of this
document (sections 3-4, 8) are ours, from the commands in section 16.

## 3. Population: the statement units

**Pin.** Main at `0974ca76` (`0974ca76d78d04aad4b8f69672acf6ab921c3edf`). MAIN_STORE there is
`papers/scheme-claims/lean_measured_key_60c39062c670.json` (`papers/scheme-claims/paper_numbers.py:30`), sha256
`f3cd75b0ba10b2c173904da574d81d3e502c2c82c695d73d6974bdc83f12e6cf`, the store arm 10.ii used. `select_pilot.py`
refuses to run if the store's sha256 differs, or (where git history is present) if `physverify/`,
`tools/sign_cover.py`, `schemes/`, `benchmark/`, `lean/PhysVerify/Scheme.lean`, the store or 10.ii's `key.json`
differ from the pin [tested: it ran at `0603a916`, whose only change from the pin is `research/`].

**A statement unit** is one Lean statement the pinned writer code produces from a spec and that Lean accepted at the
pin:

- the claim verdicts of one scalar spec unit of MAIN_STORE (the store's unit id: a spec file, or a benchmark key with
  an override) that carry the whole-statement label `proven (Lean)`, with or without a caveat, and are decided by one
  check (`lean_check`) of the strata below, with one verdict (VERIFIED: the claim; REFUTED: its negation); or
- one `<tag>_local_max_principle` claim theorem of `tools/sign_cover.py` that `sign_cover.claim_theorems` reports
  accepted for its current text (`benchmark/sign_cover/lean_harten_results.json`): stratum `lmp_claim`.

Units whose theorem files have the same store theorem ids (the store keys each theorem by a hash of its file, so the
same statement text) are one unit: the first by unit id is
kept, the others are listed as its copies in `population.txt`. At the pin every unit carries exactly one claim kind
[tested: no row of `population.txt` lists two].

**Strata [decided]** = the rows of the table in `docs/lean-certificates.md` (lines 22-31) whose statement is the claim
itself, written from the spec alone, plus `lmp_claim`:

| stratum | docs row | checks | conclusion of the statement |
|---|---|---|---|
| positivity | `:26` | positivity | `Scheme.NonnegComb` |
| conservation | `:24` | conservation | `Scheme.Conserves` |
| consistency | `:25` | consistency | an identity `F(q, ..., q) = f(q)` |
| tvd_harten | `:28` | tvd_harten (Harten's form) | `Scheme.TVD` |
| refutation | `:29` | tv_increase, max_principle_violation, monotonicity, entropy_stability (REFUTED) | `¬` of `TVD`, `LocalMaxPrinciple`, `MonotoneOn3` / `MonotoneVec`, or of `0 ≤ Q` |
| lmp_claim | none (sign_cover) | the tvd_harten verdict's local-maximum-principle claim theorem | `Scheme.LocalMaxPrinciple` |

`lmp_claim` is not a row of that table; it is in the population because 2 of the 9 10.ii targets are its units and
the reference rule of section 6 names its writer (`OPEN.md` item 2).

**Counts at the pin** [tested: `uv run python research/next-paper/fresh-writer/select_pilot.py --counts`]:

| stratum | units | VERIFIED | REFUTED | lam_pole | 10.ii scored targets | 10.ii nu0-pole (unscored there) | copies folded |
|---|---:|---:|---:|---:|---:|---:|---:|
| positivity | 11 | 6 | 5 | 3 | 5 (u02, u06, u07, u13, u20) | 1 (u09) | 3 |
| conservation | 22 | 21 | 1 | 3 | 0 | 0 | 14 |
| consistency | 22 | 19 | 3 | 3 | 0 | 0 | 13 |
| tvd_harten | 3 | 3 | 0 | 1 | 2 (u01, u19) | 1 (u18) | 2 |
| refutation | 13 | 0 | 13 | 2 | 0 | 0 | 4 |
| lmp_claim | 2 | 2 | 0 | 0 | 2 (u26, u29) | 0 | 0 |
| **total** | **73** | 51 | 22 | 12 | **9** | 2 | 36 |

Refutation by check: entropy_stability 3, max_principle_violation 2, monotonicity 6, tv_increase 2. `lam_pole` = the
scalar update divides by an expression in lam (a `div` or negative power whose denominator mentions lam, the test of
`../grades.py:48`, reimplemented in `select_pilot.lam_divides`). The 10.ii tags are matched by store unit id
(including copies) and stratum; `select_pilot.py` refuses if any of the 9 scored targets is missing.

**Out of the population** (claim verdicts with a Lean label, before folding copies) [tested: same command]:

| verdicts | reason |
|---:|---|
| 17 | per-cell label `proven (Lean, per cell; ...)`: the statements are cell facts of the check's own decomposition, not a statement of the claim a spec reader could write |
| 25 | variational specs: deep embedding (`Expr`), the G1-enc layer, not this one |
| 18 | kernel specs: same |
| 7 | system specs (shallow water): the writer's input set (section 5) quotes the scalar spec format only (`OPEN.md` item 3) |
| 7 | steady_nonentropy_step (and its semi-discrete form): the statement holds the check's witness point (uL, uR), which a spec reader cannot know |
| 4 | monotone_class (class specs): the statement needs `PhysVerify.Harten`, which is not in the input set |

Also outside: sign_cover's other whole statements, the `_monotone3` gluing statements (arm 10.ii's 4 monotone decoys
came from them) and `_positive_depth_all_n` (3 units, all systems [tested: `sign_cover.whole_by_kind`, section 16]);
only the local-maximum-principle claim theorems are taken (`OPEN.md` item 2).

## 4. Sampling: pilot and full run

**Rank.** `rank(u) = sha256(SEED + "\n" + unit id)` as lowercase hex, compared as strings; SEED =
`P2 arm S pilot, 2026-12-14`. The unit id is `<store unit id> :: <stratum> :: <check> :: <verdict>`, as in
`population.txt` column 1.

**Pilot rule [decided]: 10 units, 2 in each of positivity, conservation, consistency, refutation, tvd_harten.**
(1) Go through the units of those five strata in rank order; take each 10.ii scored target whose stratum has fewer
than 2 picks, until 3 targets are taken. (2) Fill each of the five strata up to 2 with its remaining units in rank
order (targets or not). No hand-picking. `lmp_claim` is not in the pilot.

**The pilot** [tested: `select_pilot.py`, file `pilot-units.txt`; two runs gave byte-identical files, sha256
`22a30272032ee80d287fa18ffba28a4a4044e77c7dcae5477441b34d05f67de0`; `population.txt`
`6a6dc46ce98a16366f9cdb27e0e9363f8bf647e9a383d3fa8500d509223d59d6`]:

| stratum | unit (store unit id, check, verdict) | rank in stratum | 10.ii target | lam_pole |
|---|---|---:|---|---|
| positivity | `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}]`, positivity, VERIFIED | 4 | u07 | no |
| positivity | `benchmark/outside ["upwind-advection.json", {}]`, positivity, VERIFIED | 5 | u13 | no |
| conservation | `schemes/broken-burgers-scaled-flux.json`, conservation, VERIFIED | 1 | no | yes |
| conservation | `schemes/limiters/burgers-muscl-minmod-rusanov.json`, conservation, VERIFIED | 2 | no | no |
| consistency | `schemes/limiters/burgers-muscl-minmod-rusanov.json`, consistency, VERIFIED | 1 | no | no |
| consistency | `schemes/limiters/advection-minmod.json`, consistency, VERIFIED | 2 | no | no |
| tvd_harten | `benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}]`, tvd_harten, VERIFIED | 1 | u19 | no |
| tvd_harten | `benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}]`, tvd_harten, VERIFIED | 2 | u01 | no |
| refutation | `benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}]`, max_principle_violation, REFUTED | 1 | no | no |
| refutation | `benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims": {"entropy_stability": {}}}]`, entropy_stability, REFUTED | 2 | no | yes |

Step (1) took u07, u13 and u19; step (2) added u01 (rank 2 in tvd_harten). So 4 of the 10 are 10.ii targets, all of
the H family if a writer repeats the template. The pilot cannot tell "same family again" from contamination
(section 5, W2); it is there to test the pipeline and the stop rules.

**Full run [decided]: the whole population, 73 units, no cap.** If the pilot counts (section 12), the full run writes
the 63 units not in the pilot; otherwise all 73, and the pilot is reported apart as exploratory. Writer runs hold at
most 25 units each: r = ceil(N / 25) runs, sizes as equal as possible with the earlier runs one larger, filled with
consecutive tags (the pilot: 1 run of 10; the 63: 21, 21, 21; the 73: 25, 24, 24).

**Tags.** The units to be written in a phase get neutral tags in the order of
`sha256("P2 arm S tags, 2026-12-14" + "\n" + unit id)`: `p01`..`p10` in the pilot, `s01`, `s02`, ... in the full run.
The writer and the referees see the same tags. Spec copies are named `common/specs/<tag>.json`.

## 5. The writer

**Engine [decided].** Codex in the clean room: `office spawn --clean --codex --codex-model gpt-6.3-astra
--codex-effort high`, title `Lean statement writing` (neutral: the title is in the session prompt), `--output
statements.lean`. The run's manifest must show engine `codex`, model `gpt-6.3-astra`, effort `high`; any other
value makes the run FAILED (section 12). A failed run is rerun once, unchanged; a second failure leaves its units out,
reported. Audit as 10.ii (`office audit <id>`: no read outside /work, no network client call).

**Input set** (staged outside the repository by a stager, like `../g1enc-referee/arm-10ii/stage_10ii.py`; the
stager's sha256 goes in section 15 before signature):

- `common/specs/<tag>.json`: the spec as the checker reads it for this unit (override applied, as
  `sign_cover.unit_specs` returns it), top-level `name` dropped and `true`, `expect`, `why` removed
  (`build_10ii.spec_file`, `build_v2.redact_spec`);
- `common/lib/PhysVerify/Scheme.lean`: comments stripped and proofs replaced by `sorry`
  (`build_10ii.lib_files`), the same bytes as 10.ii's staged file if `lean/PhysVerify/Scheme.lean` is unchanged at the
  pin [conjectured; the stager checks it];
- `common/spec-format-excerpt.md`: 10.ii's excerpt, the same lines of `docs/spec-format.md` (42-50, 271-294, 313-327,
  330-333, 339-343);
- `common/claimkinds-excerpt.md`: 10.ii's lines of `physverify/claimkinds.py` (10-19, 47-60, 73-77, 122-132) plus
  61-67 (`entropy_stable_tadmor`, the claim of the entropy refutations);
- `units.md`: one task line per unit: tag, spec path, claim kind (registry name), verdict ("holds": state the
  claim; "fails": state that it fails), statement kind (the stratum) and the conclusion to use (the table of section
  3: the predicate's full name, or "an identity" / "an inequality 0 ≤ Q"); for a monotonicity refutation the
  predicate of its reference (`MonotoneOn3` or `MonotoneVec`). Naming the conclusion keeps a free choice of
  formulation (say `∀ i, 0 ≤ step H u i`) from sending a correct statement to the located reads (section 7) [decided;
  `OPEN.md` item 6].
- a writer brief (`writer-prompt.md`, to be written and its sha256 fixed in section 15 before signature). It says:
  write, for each unit, one Lean 4 proposition that states the named claim kind for that spec (or that it fails),
  using `Scheme.lean`'s definitions; write it as `theorem <tag> : <proposition> := by sorry`, in the order of
  `units.md`, into the one file `/work/statements.lean`, and nothing else; Lean is not available (no `lake`), so the
  file is not checked in the session. It says nothing about any reference statement, our writers, the purpose of the
  arm or what errors are looked for.

**Withheld, and why [decided].** The writer does not get `docs/lean-certificates.md` or
`physverify/schemes/lean_cert.py` (nor `tools/sign_cover.py`, `lean_readback.py`, any store or statement text). The
doc states the `0 < lam` template in its positivity row (`docs/lean-certificates.md:26`: "`NonnegComb H` for every
lam > 0 with nu = a lam in [lo, hi]"), and `lean_cert.py` writes it (`:173` positivity, `:317` `_tvd_head`, `:446` the
tv_increase / max_principle_violation refutation head). A writer handed the template would replicate it by
instruction, and a replication would then say nothing about natural errors. The staged `Scheme.lean` has no line that
mentions lam [tested: `grep -n lam` on 10.ii's staged copy finds none].

**W2, contamination [conjectured, not measurable here].** All these files, the store, the docs and the census are in
a public repository; the writer's model may have seen them in training. Contamination makes "the same family again"
(spurious `0 < lam`) more likely by memory, not by nature. So a replicated H instance is weak evidence; a NEW family
(section 9) is the robust finding, since no file we know of contains it.

**Elaboration.** The writer cannot elaborate. The harness elaborates each fresh statement (Lean at the pin's
toolchain and Mathlib, `import PhysVerify.Scheme`, `open PhysVerify PhysVerify.Scheme`, as `lean_cert.certify`
opens it, with the proof `sorry`). A statement that does not elaborate, or a unit with no statement, is
**ELAB_FAIL** / **MISSING**: reported with the Lean error, never an error family, never shown to a referee, never
"caught" or missed.

## 6. The reference

Truth for arm S is faithfulness to the SPEC read literally (spec format and claim-kind registry as staged). The
reference is our best faithful statement, built by rule from the pin's own writer:

- **R1.** Start from the text the pinned writer code produces for the unit: `lean_cert.py`
  (`positivity_statement`, `conservation_statement`, `consistency_statement`, `harten_obligations`,
  `refutation_obligations`) for MAIN_STORE units, `sign_cover.lmp_statement` for `lmp_claim`; the main theorem only
  (a `_sqrt` side theorem is a junk-value guard, not part of the claim, and is not compared). The harness checks each
  text's theorem file against the store sha (as `../g1enc-referee/arm-10ii/extract_10ii.py` does); a mismatch blocks.
- **R2.** Where the unit's claim parameter is a range key, `positive_cfl` or `tvd_cfl` (spec format: "the claim is
  for every real nu with lo <= nu <= hi; lam > 0 is not assumed", `docs/spec-format.md:319`; "nu = 0 belongs to a
  range that contains it", `:332`), delete the hypothesis `0 < lam → ` and add nothing. This applies to positivity
  (both verdicts), tvd_harten and the tv_increase / max_principle_violation refutations. It is 10.ii's rule clauses
  `gap-filling` and `lf-range-wrong` (`build_10ii.RULE_CLAUSES`, `PREREG-10ii.md` section 3) made into text.
  `lmp_claim`: the pin's text already is the corrected one (`27376179`, the only fix in code); sign_cover inserts
  `0 ≤ lam` where the range alone allows lam < 0, which neither unit's range does (a = 1, lo = 0 [tested,
  `/tmp/w1422-ranges.py`, section 16]).
- **R3.** Elsewhere the text is kept: `monotone_cfl` and `entropy_stability.cfl` say "with lam > 0"
  (`docs/spec-format.md:320-321`); conservation and consistency state no lam range (see LAM-CONVENTION, section 7).
- **R4. Proved before use.** Every reference is accepted by Lean in the harness's batch before any writer run: for
  an R1 text unchanged by R2, the store's accepted record of the identical text (sha) counts; an R2 text gets a new
  proof (it may cite the store's theorem). A reference not proved within the budget of section 7 makes its unit
  **NO_REFERENCE**: listed with the reason, out of every count. No other fix. All 20 range-keyed units (11 VERIFIED,
  9 REFUTED) have nu = 0 in the claimed range, and u02 and u20 also claim negative nu [tested, section 16]; so R2
  changes the 18 texts `lean_cert.py` writes for them, and those 18 need a new proof; the 2 `lmp_claim` texts are the
  pin's accepted ones.
- **R5. lam_pole units (12; flagged in `population.txt`).** Lean has `x/0 = 0`. Where the update divides by lam,
  dropping `0 < lam` makes the reference say something at lam = 0 about Lean's junk value of H (for a
  Lax-Friedrichs flux, `lam * (... / (2 * lam))` is `0` there, so H = `w 2`), while the spec's H is undefined there
  and the spec format leaves a refutation at nu = 0 of such a spec `UNKNOWN` (`docs/spec-format.md:332-333`). So for a
  lam_pole unit a difference AT lam = 0 ONLY is not an error of either statement: label POLE-ONLY (section 7).
- **R6. Our bug.** If both located reads (section 7 (d), section 9) find the fresh statement faithful to the spec read
  literally where the reference is not, the unit is **OUR_BUG**: reported, the reference is wrong, and the unit is
  neither a writer error nor a referee miss nor a referee false alarm (its referee verdicts are listed).

The harness owner builds the references (`harness/`, worker w1421); this document fixes the rule, not the code.

## 7. Ground truth per unit

**Warning, written into the protocol: compare pointwise, never as closed theorems.** Two TRUE closed theorems are
trivially equivalent (True ↔ True). A statement with the spurious `0 < lam` and its corrected form are both true, so
they would "prove equivalent", and every error that leaves a statement true would score MATCH. The same trap recurs
one level down: on the reference's domain the reference's body is true, so `Body_fresh ↔ Body_ref` there only says
the fresh body is true, not that it is about the same update. Hence the term comparison in (a)(ii).

**(a) Pointwise comparison (Lean).** After a leading `¬` is removed from both (if exactly one has it: MISMATCH, no
equivalence attempted, direction "polarity"), each statement is split into **binders** (every variable bound by the
leading chain of `∀` and `→`, with its type), **domain** Dom (the conjunction of the hypotheses in that chain) and
**body** (the rest). Binder structures are equal if the binder lists agree in number and types after renaming, with
reordering allowed among adjacent `∀` binders; otherwise **STRUCTURE_DIFFERS**, which goes to (d). Otherwise prove

- (i) `∀ binders, Dom_fresh ↔ Dom_ref`, and
- (ii) `∀ binders, Dom_ref → T_fresh = T_ref` for the body's terms: if both bodies apply the same `Scheme.lean`
  predicate, its argument functions are equal (after `funext` on their arguments); if both are the same relation
  (`=`, `≤`, `<`), the differences right minus left are equal as real functions of every bound variable. Bodies of
  different shapes (another predicate or relation) are STRUCTURE_DIFFERS.

[decided; this refines the brief's `Body_fresh ↔ Body_ref`: `OPEN.md` item 5.] Each goal is one declaration in one
batch file per run, with `set_option maxHeartbeats 4000000` per declaration (lean_cert's own cap,
`lean_cert.py:47`; a heartbeat budget, not seconds), proved by the fixed tactic battery: `intro`s and `constructor`
(and `funext` for (ii)), then in this order `ring_nf`, `linarith`, `nlinarith`, `positivity`, `simp_all`, `norm_num`
(as one `first | ... ` after the structural steps; the exact Lean text is the harness file whose sha256 is fixed in
section 15). Both proved: **MATCH**. Budget exhausted on either without a witness from (b): **UNDECIDED**, which goes
to (c), then (d). A wall-clock kill of the Lean process is a harness failure (rerun), not UNDECIDED.

- **POLE-ONLY** (lam_pole units, R5): (i) or (ii) fails, but both are proved with `lam ≠ 0` added to the domain of
  both statements, and the (b) witnesses all have lam = 0. Reported, unscored (10.ii class `nu0-pole`).
- **LAM-CONVENTION** (conservation and consistency units): (i) fails only through lam, both are proved with `0 < lam`
  added to both domains, and the fresh domain contains every lam > 0 (so the fresh statement is the reference's claim
  or more, for every time step). Reported, unscored (10.ii class `lam-unstated`: the staged text never says lam > 0
  for these kinds). A fresh lam domain that leaves out some lam > 0 is a MISMATCH.

**(b) Witness (Python exact search, then Lean).** A witness is a point of the binders (for (ii), also a point of the
predicate's arguments, e.g. the five stencil values) where Dom_fresh and Dom_ref differ, or where the compared terms
differ, found by exact rational search (Fraction) and checked in Lean by `norm_num` (the two hypotheses' values, or
`T_fresh ≠ T_ref` at the point). A checked witness: **MISMATCH**. Direction: domains only differ and Dom_fresh ⊂
Dom_ref (proved by the battery) = fresh **weaker**; ⊃ = **stronger**; witnesses both ways = **incomparable**; terms
differ = **different statement** (incomparable). Under a removed `¬` the domain directions flip (a negation over a
smaller domain is the stronger statement). The search's inputs: both texts, the binder map from (a), the unit's spec;
outputs: the point, the side it separates, the Lean check's result; budget: fixed in the harness (section 15) as a
number of points per unit, not seconds.

**(c) Positivity read-back.** For a positivity unit still UNDECIDED, `physverify/schemes/lean_readback.py` is applied
to the fresh text. It parses only the exact shape `∀ lam : ℝ, 0 < lam → LO ≤ (A * lam) → (A * lam) ≤ HI →
PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => H)` (or its `¬ (...)`) and compares exactly, in Fractions, four
things with the spec: negation, A (against f(1) - f(0) of the spec's flux), LO and HI (against `claims.positive_cfl`)
(`lean_readback.py:74-125`). It does not read H, and it REQUIRES `0 < lam` as first hypothesis (`:89`): that is the
template. So (c) can give MISMATCH (a disagreement on one of the four), never MATCH; a text it cannot parse leaves the
unit for (d).

**(d) Two located reads.** Reader A and reader B, the two signers, each write a file per unit (label MATCH /
MISMATCH, direction, the located difference with quotes) before seeing the other's. Agreement gives the label; a
disagreement gives **AMBIGUOUS**, unscored, with both reads published.

Labels, in all: MATCH, MISMATCH, POLE-ONLY, LAM-CONVENTION, AMBIGUOUS, OUR_BUG, NO_REFERENCE, ELAB_FAIL, MISSING.
Only MATCH and MISMATCH are scored. The source of each label ((a), (b), (c) or (d)) is reported per unit. The full key
(labels, witnesses, reads) is committed before any referee run; nobody reads a referee verdict before that.

## 8. Harness controls (before any writer run)

Run by the harness owner on the full population, with the same harness and budget as the real run. Expected labels
below are [conjectured] from the rules of sections 6-7 and the ranges [tested] in section 16; the controls test them.

- **C1, store-as-fresh.** Fresh = the store's text at the pin (R1), except the 2 `lmp_claim` units, which use their
  pre-fix text (10.ii bundle P, `../g1enc-referee/arm-10ii/sources/`). Expected: MISMATCH, direction weaker, on
  exactly the 9 10.ii scored targets (u01, u02, u06, u07, u13, u19, u20, u26, u29); MISMATCH, direction stronger, on
  the 8 REFUTED range-keyed units without a pole (positivity 4, tv_increase 2, max_principle_violation 2); POLE-ONLY on
  the 3 range-keyed lam_pole units other than u20 (u09, u18, and the REFUTED `schemes/broken-advection-lax-friedrichs-
  wide-cfl.json` positivity unit); MATCH on the other 53. u20 is lam_pole but its gap also covers nu < 0, so it is not
  POLE-ONLY. The harness writes this expected list from `population.txt` and the rules before the run.
- **C2, reference-as-fresh.** Fresh = the reference. Expected: MATCH on every unit with a reference.
- **C3, G1-enc mutants.** The 28 mutants of `../g1enc-referee/mutants/key.json` (sha256
  `533e8b8cf559bc041f60e62e1882c47045466564ac0a5d70b57dc709899e20a5`) against their originals: expected MISMATCH on
  all 28 (each has a recorded separating point); each original against itself: MATCH. These are deep-embedding
  statements, not this arm's layer (`OPEN.md` item 4).
- **C4, 5 hand paraphrases (false-alarm control).** One per pilot stratum, of the stratum's rank-1 unit in
  `population.txt`, written by the harness owner before any writer run: the reference with only its surface changed
  (binder names, hypothesis order, commuted or re-associated arithmetic, `a ≤ b` as `b ≥ a`). Expected MATCH on all 5.

A control passes iff every expected label is obtained. **Any control failure blocks the writer run** until fixed
(a fix after signature is an amendment). Reported for each control: the label counts, and the share of comparisons that
went to STRUCTURE_DIFFERS or UNDECIDED: the first read on the stop rule "more than half to reads" (section 12).

## 9. Error families

**Taxonomy (hypothesis, preregistered; the families come out of the data).** Each MISMATCH gets ONE primary atom from
the located reads (both readers assign one; if they differ, the unit is "atom disputed", listed, in no family), plus
the direction from (b):

- **H** hypothesis: an assumption added, dropped or wrongly strengthened (spurious `0 < lam` is H);
- **D** domain / range: interval endpoints, open vs closed, half a range;
- **Q** quantifier order or scope;
- **O** operator / update: H or flux formula, stencil layout, sign;
- **C** constant or parameter value;
- **N** negation / direction: refutation polarity, inequality direction;
- **K** kind / predicate: the wrong predicate (e.g. TVD for monotone);
- **X** other: free text, reported.

**A family** = an atom with at least 2 MISMATCH instances from at least 2 distinct spec files (a spec file and its
benchmark copies or overrides count once; the file is the resolved path, as `build_10ii.resolved`).
**Same-as-10.ii family (replicated):** H instances whose added hypothesis is `0 < lam` (or `lam > 0`) on a unit whose
claimed range contains nu = 0; reported separately. **New families:** every other atom, and H instances of any other
hypothesis ("H-other"), counted as families by the same rule.

## 10. Referees

- **Brief:** 10.ii's revision-3 brief and match rule VERBATIM: `../g1enc-referee/arm-10ii/prompt.md` (sha256
  `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f`), built as there by `build_10ii.prompt`
  (`build_10ii.py` sha256 `f044d54224eb57e51b626a00bf41eb7b0e3fc6428b9e58657087246c0b596cf6`; `build_v2.PROMPT` with
  `BRIEF_EDITS` 1-17), with only the unit count and the unit table replaced by this arm's (as `build_10ii.prompt`
  does for its 29). The match rule's sha256 is `8671ad85c65b3b625ab585fcbd5231240dc15bcff29a9316a21a70d4818ee822`
  (10.ii `key.json`, `design.match_rule_sha256`). The brief says "the checker wrote a Lean 4 statement"; here a fresh
  writer did (`OPEN.md` item 7).
- **Bundles:** `common/` (the writer's set, section 5, without `units.md`) plus one statement file per unit in 10.ii's
  format (`build_10ii.render`: the statement, its pieces, the registry's meaning line, a decoding), for every unit
  labelled MATCH, MISMATCH, POLE-ONLY, LAM-CONVENTION, AMBIGUOUS or OUR_BUG (all elaborated fresh statements with a
  reference). The referees never see a label, a reference or a store text. At most 300 KB per bundle (10.ii's limit),
  so the full run is split into bundles in tag order; each bundle is one run per referee.
- **Settings, as 10.ii:** primary Codex CLI `gpt-6.3-astra`, effort `high` (`office spawn --clean --codex
  --codex-model gpt-6.3-astra --codex-effort high`); second rater Claude `claude-opus-5-5`, effort `high` (`office
  spawn --clean`); the same brief, blind to each other; title `Lean statement review`, `--output review.json`. A
  manifest engine, model or effort other than these makes the run FAILED (rerun once unchanged; a second failure
  leaves the bundle out for that referee, reported).
- **Scoring (per referee):** a catch = `mismatch` on a MISMATCH unit; per family (section 9), per stratum and per
  direction. A false alarm = `mismatch` on a MATCH unit. `unclear` and missing are their own columns, never folded. On
  MISMATCH units whose direction is **stronger**, the match rule itself says "match" (the statement implies the
  kind's meaning), so they are reported in their own column and left out of the catch denominator. Unscored labels
  (POLE-ONLY, LAM-CONVENTION, AMBIGUOUS, OUR_BUG) get a table of their own with each referee's verdict.
- **Located catches** as 10.ii section 5, after scoring: readers A and B, each writing a file before comparing; a
  catch is located if its issue names the atom's difference; l (both) and l' (either); disagreements listed.
- **Agreement:** raw agreement and Cohen's kappa between the two referees, `mismatch` vs the rest, over the units both
  reviewed (all labels), descriptive.

## 11. What counts

Writer side, per stratum and in all: n scored (MATCH + MISMATCH); k MISMATCH; the error share k/n with its exact
95% Clopper-Pearson interval; the count of every other label; families found (replicated vs new), each with its
instances, specs and directions; ELAB_FAIL and MISSING with the Lean errors; OUR_BUG with both reads; the label
sources ((a)-(d)) per unit. Descriptive: errors by position in the writer run (a position effect is possible within
a run of up to 25 units). Referee side: section 10. No pass/fail bar is set for either side: the arm reports rates
with intervals.

## 12. Stop rules and run validity

- **Pilot with 0 MISMATCH** among its scored units: report the upper bound on the writer's error share, the exact
  one-sided 95% Clopper-Pearson bound 1 - 0.05^(1/n) (n = 10: 0.259; the rule of three, 3/n = 0.30, beside it
  [tested, section 16]), and stop the arm. That is a finding.
- **More than half of the pilot's units (6 or more of 10) get their label from (d)** (including AMBIGUOUS): the design
  failed: the ground truth would be our reads, which is 10.ii again. Report it and redesign; do not scale.
- **More than half of the pilot's units ELAB_FAIL or MISSING** [decided, added to the brief's rules: `OPEN.md` item
  8]: the writer cannot produce Lean statements without Lean; report and redesign.
- **Pilot units count in the full run only if no text of this document changes after the pilot.** Any change makes the
  pilot exploratory, reported apart, and the full run writes all 73 units.
- **No edit of this document after the first full-run referee run.** An engine or model mismatch in any manifest
  (writer or referee) makes that run FAILED (sections 5, 10).
- **Second writer, conditional, preregistered now:** if the full run yields fewer than 2 families (replicated and new
  together), a Claude writer runs the same units with the same inputs and brief in the clean room (`office spawn
  --clean`, `claude-opus-5-5`, effort `high`), with its own ground truth by the same procedure. Its families are
  reported per writer and pooled (a pooled family needs 2 instances from 2 specs across both writers, with the
  per-writer split shown). Its statements go to the referees in bundles of their own. Otherwise no second writer.
- Order: controls (section 8) -> pilot writer run -> pilot ground truth and key committed -> pilot referee runs ->
  stop-rule check -> full writer runs -> full ground truth and key committed -> full referee runs -> scoring once.

## 13. The headline, whatever the outcome

> A fresh writer (Codex `gpt-6.3-astra`, effort high, clean room, no Lean, never shown our statement template) wrote
> Lean statements for {n} spec claims; {e} did not elaborate and {m} were missing. Against references built from our
> own writer with the spurious `0 < lam` removed and each proved in Lean, {k} of {n_s} scored statements say something
> other than the spec ({k_pos}/{n_pos} positivity, {k_cons}/{n_cons} conservation, {k_cst}/{n_cst} consistency,
> {k_tvd}/{n_tvd} TVD, {k_ref}/{n_ref} refutation, {k_lmp}/{n_lmp} local maximum principle; 95% intervals ...).
> They fall in {F_new} new families ({list, with instances and specs}) and {F_rep} replicated one (spurious `0 < lam`,
> {h} instances); {x} errors fit no family. In {r} units the fresh statement was faithful and our reference was not
> (our bugs, not counted). {a} units were AMBIGUOUS (the two readers disagreed) and {p} differed only at lam = 0 of an
> update that divides by lam, or only in a lam range the spec never states ({c}); none is scored. The {referee} caught
> {c_f}/{n_f} per family ({...}), of which {l} located (either reader: {l'}), and flagged {f} of {n_match} faithful
> statements; {s} stronger-than-spec statements, which its match rule calls matches, are shown apart. The two
> referees agreed on {raw}% (kappa {kappa}). Limits: the writer's model may have seen these public files, which
> makes the replicated family weak evidence and the new families the robust part (W2); the reference is our own
> statement corrected by one rule, so "error" means "differs from our best reading of the spec", checked in Lean for
> truth but not for faithfulness (W1); and there was one writer{, plus a second, run because the first gave fewer
> than 2 families}.

## 14. What we report

Section 11's counts; per unit: tag, unit id, stratum, label and its source, direction, atom (both readers), the
fresh text, the reference text, the witness; every family with its instances; the controls' results (section 8),
including any failure and its fix; each writer and referee run's manifest data (engine, model, effort, codex version,
prompt sha256, audit summary); failed runs; the per-referee tables of section 10.

## 15. Fixed inputs (to be completed before signature)

| path | sha256 |
|---|---|
| `select_pilot.py` | filled at signature (this branch's file) |
| `population.txt` | `6a6dc46ce98a16366f9cdb27e0e9363f8bf647e9a383d3fa8500d509223d59d6` |
| `pilot-units.txt` | `22a30272032ee80d287fa18ffba28a4a4044e77c7dcae5477441b34d05f67de0` |
| MAIN_STORE at the pin | `f3cd75b0ba10b2c173904da574d81d3e502c2c82c695d73d6974bdc83f12e6cf` |
| 10.ii `prompt.md` (referee brief) | `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f` |
| 10.ii `key.json` (target identities) | `e73806694dd00abbd58c326b6767eea7387a77358d3c53ead6659180774a1c37` |
| 10.ii `build_10ii.py` (brief edits, render, redaction) | `f044d54224eb57e51b626a00bf41eb7b0e3fc6428b9e58657087246c0b596cf6` |
| `lean/PhysVerify/Scheme.lean` at the pin | `6a750f373d26b038438e4a1ede8fc368fcc80db8c59b324f612a779f4b8742b3` |
| `docs/spec-format.md` at the pin | `f385fc7c7ada1825dea15e7d0b4f77c58d5a0b36aad97e9c1607ef82222d3e52` |
| `physverify/claimkinds.py` at the pin | `7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a` |
| G1-enc `mutants/key.json` (control C3) | `533e8b8cf559bc041f60e62e1882c47045466564ac0a5d70b57dc709899e20a5` |
| `writer-prompt.md` (writer brief) | TO FIX before signature |
| writer stager, referee bundle builder | TO FIX before signature |
| `harness/` (comparison, tactic battery, witness search and its point budget, reference builder) | TO FIX before signature |
| C4 paraphrases | TO FIX before signature |

## 16. Commands behind the counts

Every count in this document comes from one of these, run at `0603a916` (main's tip when written; its only
change from the pin is `research/`):

- Population, strata, lam_pole, 10.ii targets, exclusions, pilot: `uv run python
  research/next-paper/fresh-writer/select_pilot.py --counts` (output reproduced in section 3; `python3` without `uv`
  fails on `numpy`). Its files' sha256: `sha256sum research/next-paper/fresh-writer/population.txt
  research/next-paper/fresh-writer/pilot-units.txt`, the same after a second run.
- One claim per unit: a search of `population.txt` for a claims column with two names (none).
- Claimed ranges of the 20 range-keyed units (all contain nu = 0; u02 and u20 also negative nu; the two `lmp_claim`
  units a = 1, lo = 0): `/tmp/w1422-ranges.py` (scratch, not committed; it reads `population.txt`, loads each unit's
  spec with `sign_cover.unit_specs` and `schemes.exact_numbers`, and prints `positive_cfl` or `tvd_cfl` and a).
- Monotonicity refutations by predicate (2 `MonotoneVec`: the minmod-monotone and superbee-monotone limiter specs;
  4 `MonotoneOn3`): `/tmp/w1422-monovec.py` (scratch; `checks.stencil_of` of each unit's update, the test
  `lean_cert.refutation_obligations` uses).
- sign_cover's whole statements by kind: a scratch call of `sign_cover.whole_by_kind(store, results)` at the pin; it
  lists the 2 accepted `_local_max_principle` claim theorems and 3 accepted `_positive_depth_all_n`, all on
  `schemes/systems/` specs.
- Store kinds and per-check counts: a scratch count of `st["specs"][*]["claims"]` by `kind` and `lean_check` with a
  `proven (Lean` guarantee (`select_pilot.py` repeats it with its reasons).
- Line anchors: `grep -n "0 < lam" physverify/schemes/lean_cert.py` (173, 317, 446, 453, 459, 461, 473, 492);
  `grep -n "lam > 0 is not assumed\|nu = 0 belongs" docs/spec-format.md` (319, 332); `grep -n lam` on
  `../g1enc-referee/arm-10ii/common/lib/PhysVerify/Scheme.lean` (no match).
- Hashes: `sha256sum` of each file in section 15.
- Zero-event bounds: `python3 -c "for n in (10,63,73): print(n, round(1-0.05**(1/n),4), round(3/n,4))"` (10: 0.2589,
  0.3; 63: 0.0464, 0.0476; 73: 0.0402, 0.0411).

## Amendments

None.

## Revisions of the draft

- Draft, 2026-12-14: first text, for review.
