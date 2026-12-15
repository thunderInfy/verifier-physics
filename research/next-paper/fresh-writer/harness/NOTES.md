# Fresh-writer harness: notes

2026-12-14 (v2 2026-12-15: the sections from "v2" on; v3 2026-12-15: the section "v3", which supersedes
the parts of the earlier sections it names; v3b 2026-12-15: the section "v3b: BINDER-ORDER"; v3c 2026-12-15: the section "v3c: perm_σ" at the end). The machinery for the P2 arm S experiment: a fresh writer maps a spec to a Lean statement, and we decide
per unit whether that statement says what our statement writer's corrected statement says. This folder builds the
references, stages the writer's input, and decides equivalence; it runs no writer and no referee. Labels below:
**[tested]** shown by a dry run, a Lean run or a test in this folder; **[code]** read from the code, not run;
**[untested]**.

## Files

| file | what |
|---|---|
| `store_units.py` | the units and their statement texts at the pin -> `data/store_units.json` |
| `reference.py` | the reference per unit -> `data/references.json`; `--sanity`: the Lean check -> `data/sanity.json` |
| `leanterm.py` | parser, printer, exact evaluator for our Lean term fragment |
| `structure.py` | split into parameters / domain / body; body alignment; the proofs of obligations (i) and (ii) |
| `witness.py` | rational witness search and the Lean obligations that check a witness |
| `equiv.py` | statements.json + references -> `equiv.json`, one Lean batch per run |
| `leanrun.py` | the one Lean batch (`lean_backend.check_batch`), heartbeat preamble, error extraction |
| `stage_writer.py` | the writer's clean-room folder, scanned; refuses a leaky one; prints the spawn command; stages each distinct writer input once (v2) |
| `mutants.py`, `dryrun.py`, `report.py` | D3's planted errors; the dry runs; `dryrun/TABLES.md` |
| `test_harness.py` | pure-Python tests (parser, split, alignment, witnesses, stager, v2 rules) |
| `controls.py` | v2: population map, rule-derived C1 list, C1-C5 inputs, runs, `controls/COMPARE.md` |
| `c3.py`, `c4.py` | v2: C3 mutant rules with expected labels; C4 hand paraphrases (`controls/`) |
| `dryrun/` | first-version dry-run inputs and outputs (`dryrun/README.md`) |
| `controls/` | v2 control inputs, expected lists (committed before the runs) and outputs (kept as v2's record) |
| `controls-v3/` | v3 control inputs, expected lists (committed before the runs) and outputs (section "v3") |
| `controls-v3b/` | v3b: v3's inputs copied, C3 rows B1-B4, outputs (section "v3b") |
| `controls-v3c/` | v3c: v3b's inputs (C4 items renamed only), `EXPECTED.md`, outputs (section "v3c"); `controls.py`, `c3.py`, `c4.py` write here |

## The pin and the units

- Pin: the store `papers/scheme-claims/lean_measured_key_60c39062c670.json` (arm 10.ii's MAIN_STORE), at the branch's
  base (main at 0603a916). The store holds only the sha of each theorem file, not its text, so `store_units.py`
  runs the checker's own Lean path for each unit (`measure_lean.units()`) with Lean answered from the store
  (`measure_lean.Replay`, as arm 10.ii's `extract_10ii.py` does) and keeps every captured file whose sha the store
  records for the unit, in order, with an `accepted` record. It asserts that the checker here writes no file the store
  lacks, so the texts are the ones Lean accepted. [tested: it ran to the end; 129 records]
- A unit is one claim verdict whose guarantee is a whole-statement Lean label and whose deciding check is in
  `PILOT_CHECKS`: positivity, conservation, consistency, tvd_harten (whole statement) and the refutations
  (tv_increase, max_principle_violation, monotonicity, entropy_stability, the two steady_nonentropy_step forms).
  Its statement is its one theorem that is not a `_sqrt` side theorem; the `_sqrt` theorems are not compared. The 6
  system units (one theorem per component) are kept with `multi: true` and left out of every run.
- Added from arm 10.ii's `sources/` (sha-checked by its builder): the two local-maximum-principle units (sign_cover)
  in their text at this commit, plus their pre-fix texts as `variant: pre-fix`, and the four monotone units.
- Totals: 129 records = 121 store verdicts (6 of them system units, left out) + the 4 monotone and 2
  local-maximum-principle units + the 2 pre-fix texts. The runs use 121 units (115 store, 4 monotone, 2
  local-maximum-principle); D1 adds the 2 pre-fix texts (123). 89 distinct statement texts among the 129 records
  (several readings share a spec). `store_units.py --check` reproduces the file byte for byte [tested].
- The PREREG worker's `select_pilot.py` was not there while this was written, so the harness enumerates on its own
  and takes any unit list as input (`stage_writer.py --units`, `equiv.py` keyed by unit). If the pilot's selection
  differs, nothing here changes: every store unit of the pilot kinds has a reference.

## The reference

`reference.py`. The reference is the store's statement (what `lean_cert.py`, or `tools/sign_cover.py`, writes), with
one change: where the claim is read on a closed range of nu (positivity, tvd_harten, tv_increase,
max_principle_violation: `positive_cfl` / `tvd_cfl`), the hypothesis `0 < lam` is dropped. The remaining
hypotheses are checked to be exactly lo <= a*lam <= hi (the spec's lo, hi; a from the flux) at the endpoints, nu = 0,
just outside and the midpoint (`range_check`, 0 problems). [tested]

- 27 references differ from the store: the 8 positivity and 5 TVD VERIFIED units, the 12 refutations of those kinds
  (6 positivity, 4 tv_increase, 2 max_principle_violation), and the 2 pre-fix texts (whose reference is the fixed
  text). The two local-maximum-principle claim theorems are unchanged: their text at this commit already states the
  closed range (the fix). Conservation, consistency, monotone and the other refutations keep `0 < lam`: no spec states
  a closed range for them (the domain census's reading, lam = dt/dx > 0).
- **lam in a denominator (junk values).** Where H divides by lam and the range contains nu = 0, H at lam = 0 is
  Lean's junk value (x/0 = 0), not the update. The reference then writes H in its cancelled normal form H' (the
  package's own `poly.from_expr` normal form of the spec's update, printed by `lean_cert.poly_lean`): H' = H for
  lam != 0, and H'(0) is the update evaluated at lam = 0 (its continuous extension), as PREREG-10ii's "H at lam = 0"
  reading. These units carry the flag `pole` (5):

  | unit | check | verdict | arm 10.ii |
  |---|---|---|---|
  | `benchmark/outside ["harten-q-quadratic-advection.json", {}] #0` | positivity | VERIFIED | u09 (ambiguous nu0-pole) |
  | `benchmark/outside ["harten-q-quadratic-advection.json", {}] #1` | tvd_harten | VERIFIED | u18 (ambiguous nu0-pole) |
  | `benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0` | positivity | VERIFIED | u20 (lf-range) |
  | `schemes/advection-lax-friedrichs.json #2` | positivity | VERIFIED | (same text as u20) |
  | `schemes/broken-advection-lax-friedrichs-wide-cfl.json #2` | positivity | REFUTED | - |

  The reference takes the spec format's closed range for u09 and u18; by the team's 13 Dec reading (range (0, hi]
  for a removable pole) they would be unchanged. A fresh writer who writes the closed range with H still dividing by
  lam gets UNDECIDED on these units (probe, below): the bodies differ only at lam = 0, where both are true.
- **Sanity** (one batch, `reference.py --sanity`): per unit, `S → R` with S the statement the store records as
  accepted (its text sha-checked when recovered) and R the reference: 127 of 127 accepted, at N and at 2N [tested].
  How: R = S, `id` (102, of which 6 are the left-out system units); positivity VERIFIED, directly from the
  non-negative weights of H' on the closed range (8; S not used); TVD of the one linear three-point update (Harten Q),
  directly in Harten's form (1); the 4 limiter TVD units by cases on lam (lam > 0 from S; lam = 0 because H(0) = u0
  identically; lam < 0 excluded by the range); the 12 negations by weakening S (its failing lam is positive). Not
  stated: the 2 pre-fix variants (not references). So every corrected positivity and TVD reference, the 9 standing
  10.ii targets included, is proved on its closed range; every corrected refutation is checked from S. What this
  rests on: the store's acceptance record of S (the measured run) plus this batch; S itself was not re-proved here.
  The first sanity run rejected one bridge; the cause was a harness bug (`ring` inside `first | ...` falls back to
  `ring_nf` and ends the `first` without closing the goal), fixed in every battery, not a reference problem.

## The criterion

**The trap.** Two closed true statements are equivalent, so `fresh ↔ reference` is vacuous for a true claim. The
harness compares pointwise and structurally, as the brief sets out: `structure.split` cuts each statement into its
real parameters (the leading `∀` binders of type ℝ), its domain (every hypothesis on the parameters, flattened at
`∧`; binder predicates `∀ lam > 0,`, `(h : 0 < lam)` binders and `lam ∈ Set.Icc a b` included) and its body (from
the first binder or premise that mentions anything else, a state, a grid size). The fresh parameters are renamed
positionally to the reference's.

- (i) `∀ params, Dom_fresh ↔ Dom_ref`, proved by splitting every conjunction and closing each atom with the battery
  (linarith, nlinarith, positivity, norm_num, simp_all).
- (ii) `∀ params, Dom_ref → (Body_fresh ↔ Body_ref)`, stated as in the brief.

**A gap in (ii), and what is implemented.** (ii) is still vacuous one level down: at a fixed lam, two bodies that are
both true are equivalent. Example (`dryrun/probe_vacuity.json`): for upwind positivity, a fresh statement
`∀ lam, 0 ≤ lam → lam ≤ 1 → NonnegComb (fun w => w 2)` (the identity update, a different scheme) has the reference's
domain and a body that is true at every lam, as the reference's is, so (ii) holds and the literal criterion says
MATCH. So the harness proves (ii) only by congruence: `structure.align` walks both bodies node by node (the same
connective, quantifier, predicate by its short name, and arity) down to the maximal real-valued subterms, and the
proof of (ii) is `forall_congr'` / `imp_congr` / `and_congr` / `congrArg₂` at the nodes, a rewrite of each whole lambda
argument of a predicate, and at each pair of differing leaves an equation `leaf_fresh = leaf_ref`, pointwise in the
bound state variables, on the domain, closed by the leaf battery (ring1, field_simp, ring_nf, simp_all, norm_num).
(ii) is therefore accepted only when the bodies are equal as terms where the domain holds; never because both are
true. On the probe the identity update comes out UNDECIDED, not MATCH [tested].

**What this criterion cannot see** [tested, the probe]: a consistency statement is a true identity `F(q, q) = f(q)`,
so its two sides are equal terms, and a tautology such as `q 0 = q 0` aligns leaf for leaf with them: MATCH. No
pointwise criterion separates a true identity from a tautology; the meaning of a consistency statement is in its
syntax (that the left side is the spec's flux). Consistency units need a located read or a syntactic check (e.g. the
fresh left side must be the spec's numerical flux at (q, q) as a term in uL, uR before the diagonal); not built.
Conservation is not affected: there the compared leaf is H - u0 as a function of the stencil.

**A sounder variant, proposed, not implemented:** a term witness. Where (ii) fails and no body witness exists (both
bodies true), a Lean-checked point `H_fresh(w0) ≠ H_ref(w0)` at a parameter in the domain shows that the statement is
about a different scheme. The brief's MISMATCH needs a point where one body holds and the other fails, which a
different-but-also-positive scheme never gives, so these units stay UNDECIDED and go to located reads; a term witness
would say why.

## Outcomes (equiv.py)

- **ELAB_FAIL**: `F → F` does not elaborate (import PhysVerify.Scheme, open PhysVerify PhysVerify.Scheme). Never
  MISMATCH.
- **STRUCTURE_DIFFERS**: the split or the alignment fails: another number of real parameters, polarity (one is a
  negation), another predicate or arity, other binders inside the body. Recorded with the detail; such a unit goes to
  located reads. The parser not reading a text is also STRUCTURE_DIFFERS (if Lean elaborates it).
- **MATCH**: (i) and (ii) both accepted by Lean.
- **MISMATCH(direction, witness)**: at least one witness accepted by Lean. A domain witness is a rational point where
  one domain holds and the other fails (`Dr(p) ∧ ¬ Df(p)` by norm_num); candidates are 0, +-1, +-1/2, +-2 and every
  root of a hypothesis affine in one parameter (the range endpoints) with +-1/100 and +-1/7, so the endpoints, nu = 0,
  just outside and negative lam are all tried. A body witness is a point of both domains where one body holds and
  the other fails, with a Lean proof of each side: NonnegComb is decided exactly (weights, `nonnegComb_of`,
  `not_nonnegComb`); TVD, LocalMaxPrinciple, Conserves, MonotoneOn3 and the identities are refuted by searched
  states; that the reference body holds, where it is not proved directly, comes from the reference statement itself
  (the obligation is `R → ...`, R checked by the sanity run). Direction: a point the reference covers and the fresh
  statement leaves out, or where the fresh body holds and the reference's fails, is evidence the fresh statement is
  **weaker**; the converse, **stronger**; both, **incomparable**; for a negation the two swap (¬ reverses
  implication). Where the first domain witness has a parameter at 0, a second one with every parameter nonzero is
  also checked, so "only lam = 0 left out" is told apart from "an interval left out" (the LF units get lam = -1/100).
- **UNDECIDED**: neither. A witness found by Python only is listed (`python_only_witness`), never counted.
- **HARNESS_ERROR**: MATCH and a witness both accepted. Cannot happen unless the harness is wrong; 0 in every run.
- Batch: every obligation of a run in one Lean file (`check_batch`), continued in a further file when Lean stops at
  its 100-error limit (`maxErrors`; it is read from the command line only, so `set_option maxErrors` in the file does
  nothing, tried): the theorems before the stop keep their results, the rest go to the next file in the same order
  (`leanrun.py`; `lean_files` in each output). A theorem Lean did not reach for any other reason, or a wall-clock
  timeout (a crash guard only), fails the run: nothing is written (exit 2). Found the hard way: a first D3 run read
  181 mutants after the stop as ELAB_FAIL; that run was discarded.

## Heartbeats

N = 400000 (`leanrun.HEARTBEATS`), set as `set_option maxHeartbeats N` in the batch preamble. Lean counts heartbeats
per declaration, so this is the same limit as `set_option maxHeartbeats N in` before each theorem; check_batch's
sanitizer refuses `set_option` inside a proof. Every dry run and the sanity run were repeated at 2N = 800000: no
obligation's outcome changed, so no unit's outcome or direction changed (D1-D4: `dryrun/<run>_equiv_2N.json`; sanity
127/127 at both, `dryrun/sanity_2N.json`) [tested]. The harness's own obligations are small (mostly `Iff.rfl`,
linarith on a few atoms, ring on one leaf, norm_num at a point); N is twice Lean's default.

## Dry runs (first version)

`dryrun/TABLES.md` (generated). D1 123 units: 96 MATCH, 27 MISMATCH; D2 121/121 MATCH; D3 283 mutants: 12 MATCH, 199 MISMATCH, 72 UNDECIDED; D4 8/8 MATCH; the same at 2N. (The table the previous worker left uncommitted said D3 197 / 74; its own d3_equiv.json already said 199 / 72: the table was older than the run.)

## Where the code or the data did not match the brief

1. **The store holds no statement texts**, only shas: they are recovered by replaying the checker against the store
   (above), the method arm 10.ii's extractor uses.
2. **D1 is not "MISMATCH on exactly the 9 standing targets".** MISMATCH comes out exactly where the reference differs
   from the store (27 units, 0 deviations), which is the 9 standing targets plus:
   - 4 VERIFIED units whose statement is the same text as a standing target's on another reading of the same spec
     (`schemes/advection-lax-friedrichs.json #2`, `schemes/advection-upwind.json #2`,
     `schemes/limiters/advection-minmod.json #2`, `schemes/limiters/advection-superbee.json #2`); arm 10.ii kept one
     unit per statement text. fresh_weaker, witness lam = 0.
   - the 2 pre-fix local-maximum-principle texts (fresh_weaker, lam = 0): the error the team fixed, found again.
   - the 12 refutations of the range kinds, including arm 10.ii's 4 negation decoys (u12, u17, u27, u28):
     **fresh_stronger**, lam = 0. The store says the claim fails for some lam with 0 < lam; the reference, that it
     fails somewhere in the closed range. The store's statement implies the reference's (that is arm 10.ii's
     "domain inclusion" clause, under which they match) but is not equivalent to it, and the brief's criterion
     requires equal domains. If the experiment wants arm 10.ii's one-way rule for negations, `fresh_stronger` on a
     negated unit is the outcome to map to a match; the harness reports it and does not fold it.
   The LF targets' witness is lam = 0 (the first candidate), with a second, nonzero one at lam = -1/100 (nu < 0).
3. **D3 cannot use the G1-enc v2 mutants as they are**: all of them are deep-embedding statements (kernel and
   variational kinds; `../../g1enc-referee/mutants/key.json`), none of a pilot kind. `mutants.py` applies the same
   operator list (a-i of mutate.py's docstring; g has no counterpart) to the references of the 29 arm-10.ii units and
   of the first unit of each (check, verdict) group that arm does not cover (35 units, 230 mutants). There is no
   equality filter (mutate.py's sympy step): a mutant equal to its reference is a correct MATCH; those are listed.
4. **(ii) is stated as in the brief but proved by congruence only** (above, "A gap in (ii)").
5. **Heartbeats in the preamble**, not `set_option ... in` per theorem (same limit; the sanitizer refuses the latter).
   **"One batch" is one file continued at Lean's 100-error stop** (above); D3 needs several files.
6. **Sanity is `S → R`** with S's acceptance taken from the store's record, not S re-proved (the superbee TVD proof
   alone needed a 3600 s retry in the measured run). Every reference of a changed unit is proved from that.
7. **Witness statements.** The steady_nonentropy_step statements (7) are the checker's witness identities at a
   chosen (uL, uR), not a statement of the claim; a fresh writer cannot be expected to reproduce them. They are in
   D1/D2 (MATCH) and should be left out of the pilot or judged by located reads.
8. **Statement unit = the main theorem.** The `_sqrt` side theorems are not compared; system units are left out.

## Commands

From the repository root. Lean: `lake exe cache get && lake build PhysVerify.Scheme` in `lean/` (about 10 min here).

```
uv run python research/next-paper/fresh-writer/harness/store_units.py            # ~6 min, no Lean (--check)
uv run python research/next-paper/fresh-writer/harness/reference.py              # references (--check)
uv run python research/next-paper/fresh-writer/harness/reference.py --sanity     # ~3 min Lean
uv run python research/next-paper/fresh-writer/harness/dryrun.py build
uv run python research/next-paper/fresh-writer/harness/dryrun.py run D1          # D2 D3 D4; --heartbeats 800000
uv run python research/next-paper/fresh-writer/harness/dryrun.py report          # dryrun/TABLES.md
uv run pytest -q research/next-paper/fresh-writer/harness/
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units units.json \
    --out /tmp/fw/<run> --map /tmp/fw/<run>.ids.json [--brief <brief.md>]
uv run python research/next-paper/fresh-writer/harness/equiv.py --statements <statements.json> \
    --ids /tmp/fw/<run>.ids.json --out <equiv.json>
```

## Tested and not tested

- Tested: the replay recovery of every statement; the references' range check; sanity (127/127, N and 2N); D1-D4
  and the probe (tables above); the stager on the 29 arm-10.ii units (0 scan hits; its specs, library and excerpts
  are byte-identical to arm 10.ii's `common/`); the stager's refusal on a leaky folder and an unknown unit, and the
  parser, split, alignment and witness search (test_harness.py, 28 tests).
- Not tested: any real fresh writer's text (its variety is only guessed by D4's eight paraphrases); `∃`-binders,
  `if`, `|x|`, `max`/`min` in a fresh statement through Lean (parsed and evaluated in Python only); body witnesses
  for MonotoneOn3 and Conserves through Lean beyond what D3 happened to exercise (see TABLES.md); the spawn command
  (printed, never run).

## v2 (2026-12-15)

Items of the v2 brief, in the order they were committed. The first version's outputs (`dryrun/`) are kept as its
record.

### Input dedup (`stage_writer.py`, item 4) [code; tested]

Key = sha256(the staged spec bytes as `B.spec_file` writes them + `\n` + the unit's `tasks.md` line with the id
removed: the id column and the id in the spec path). Units with one key are staged once, under the first unit key of
the group in sorted order; the `--map` file is now the stage manifest `{ids, duplicates, input_sha256}`, and
`equiv.py --ids` scores the one fresh statement of an id against every unit of its group.

- **The brief's expected collapse does not hold** [tested]: the Lax-Friedrichs, minmod and superbee pairs across the
  two stores do NOT collapse under this key. The `benchmark/scheme-claims` copy of a root spec stages a
  `named_claims` list with the benchmarked claim only (the Lax-Friedrichs copy also has no `test` block), and the
  writer sees those bytes; every other field is equal (`test_input_dedup_collapses_identical_inputs_only`). Over the
  121 harness units one pair collapses: the superbee wide-CFL tv_increase reading in both stores. Root
  `schemes/advection-upwind.json #2` stays apart from `outside upwind-advection.json #1`, as the brief expects. The
  key was kept as decided; the test asserts what the data gives.
- **Against population.txt on main (bbf70288, 108 units, folded by writer input)** [tested, `controls.py map`]: every
  row maps to exactly one harness unit key, and the partition is the same as this key's (the one fold is the same
  superbee wide-CFL pair). The sha strings differ on all 108 rows: `select_pilot.input_sha256` hashes PREREG-S
  section 5's task line (claims, holds / fails, stratum, conclusion), the stager its own `tasks.md` line (claim
  field, claim kind with its registry gloss, task). The stager's task line is not yet the PREREG's (it does not name
  the conclusion predicate, `OPEN.md` item 6): to be aligned when the writer stager is fixed for signature.

### Per-direction scoring (`structure.py`, `equiv.py`, item 1) [code; tested in test_harness.py; run in C1-C5]

- **Normal form** (`structure.split`): one block of one quantifier over the real parameters, a domain, a literal.
  `¬ ∀ x, D → B` and `∃ x, D ∧ ¬ B` are one form (quantifier `exists`, literal `¬ B`); a leading `¬` flips the
  quantifier and the literal. Order literals are read with the order of the reals: `a < b` is `¬ (b ≤ a)`, `a ≠ b` is
  `¬ (a = b)`, so `¬ 0 ≤ Q` and `Q < 0` are one literal (PREREG-S revision 2, section 7 step 1).
- **Step 2** (the literal and the quantifier): literal signs differ -> MISMATCH `polarity`; fresh existential against
  a universal reference -> MISMATCH `quantifier` (both decided by structure, no Lean obligation); fresh universal
  against an existential reference -> OVERSTRONG if a common point of the two domains with equal terms is checked in
  Lean (`mix_dom`, `mix_eq`), else UNDECIDED.
- **Obligations** (same quantifier). A is the domain on which the fresh statement must say what the reference says:
  universal `A = Dom_ref`, existential `A = Dom_fresh`; B the other. `incA: A ⊆ B`, `incB: B ⊆ A`, `eqA`: the bodies'
  terms equal on A, by the leaf alignment and the EQ battery (congruence; never "both bodies true"). A relation
  `l R r` between real terms is one leaf, `r - l` (up to sign for `=` / `≠`), closed by an equation of the two
  differences and linarith.
- **Witnesses**: domain points in A \ B (wA) and B \ A (wB), and a **term witness** (wT, new): a parameter point of A
  and a state (vectors for `Fin n → ℝ`, rationals for reals) where a leaf pair differs, with every guard of the leaf
  true there (the premises above it; for `Conserves D g` / `MonotoneOn3 C H`, the domain predicate at each argument
  of the compared function), checked by `norm_num` on the closed instance. The old body witness (one body true, the
  other false) is gone: a term witness is what the term criterion needs.
- **Labels**, in this order: ELAB_FAIL; MISMATCH polarity / quantifier; STRUCTURE_DIFFERS (to the reads);
  HARNESS_ERROR (an inclusion or eqA proved and a witness against it); MATCH (incA, incB, eqA); POLE-ONLY;
  LAM-CONVENTION; OVERSTRONG (incA and eqA proved, a wB witness accepted) -> OS-PROVED (the fresh statement proved
  in the batch, or, PREREG-S rev. 2 C1, its text is the store's accepted text for the unit: R4) / OS-FALSE (its
  negation proved in the batch) / OS-UNDECIDED (to the reads); MISMATCH with a witness: `terms differ` (wT),
  `incomparable` (wA and wB), `weaker` (wA, incB proved); else UNDECIDED, which goes straight to the reads (no
  read-back step).
- **The fresh statement proved or refuted** (`witness.lit_proof`): an existential by a point of its domain where the
  body's decider settles the literal in Lean (NonnegComb weights, TVD / LMP / Conserves / MonotoneOn3 / identity
  refutations by searched states); a universal when every parameter is pinned (a concrete point), or for NonnegComb of
  an update linear in the stencil (its weights, `nonnegComb_of`, the battery), or for an identity (intros, EQ). Any
  other universal stays OS-UNDECIDED.

### Concrete instances (item 2) [code; tested]

A fresh statement with no parameter where the reference has some: parameters the reference's body never uses are
added with no hypothesis (`∀ lam, B` with lam not in B says B: a consistency statement without lam); a used
parameter is pinned at the point where every aligned leaf of the reference equals the fresh one at the probe states
(`witness.pin_point`: the reference's candidate points and every p/q with q <= 12, |p/q| <= 4). The concrete
instance is then the statement over the domain `lam = c`, with the reference's quantifier (at one point ∀ and ∃ say
the same): a concrete negation is an existential at a point. No such point: STRUCTURE_DIFFERS.

### POLE-ONLY and LAM-CONVENTION (item 3) [code; tested; run in C1, C3]

Decided by the proofs; eligibility only from the reference: POLE-ONLY needs a parameter `lam` and a reference whose
source text (the pinned writer's) divides by lam (`build_10ii.divides_by_lam`, the same test as population.txt's
lam_pole column); LAM-CONVENTION a conservation or consistency reference with a parameter `lam`.

- POLE-ONLY: MATCH fails, `pole_incA`, `pole_incB`, `pole_eq` (the three with `lam ≠ 0` added to both domains) are all
  proved, at least one witness is accepted, and every accepted witness has lam = 0. For a pole unit that is not
  POLE-ONLY, the witnesses at lam = 0 are set aside and the lam ≠ 0 obligations stand in for incA, incB, eqA (R5: a
  difference at lam = 0 only is not an error), so u20 (range [-1, 1]) is MISMATCH weaker on its nu < 0 witness.
- LAM-CONVENTION: MATCH fails and `lc_incA`, `lc_incB`, `lc_eq` (with `0 < lam` added to both domains) and
  `lc_cover` (`Dom_ref ∧ 0 < lam → Dom_fresh`: the fresh domain holds every lam > 0) are proved. Checked before
  OVERSTRONG: a conservation statement with no lam range is LAM-CONVENTION, not OS.
- Tests: u09's store text with the pole obligations proved -> POLE-ONLY; u20's store text with `pole_incA` failing ->
  MISMATCH weaker; u09 with eligibility off -> MISMATCH (test_rules_pole_only_vs_u20).

### Heartbeats (v2)

N = 4000000 (`leanrun.HEARTBEATS`), PREREG-S section 7 (a) (lean_cert's own cap; the first version used 400000,
recorded in each `dryrun/` file); every control is repeated at 2N = 8000000 (`controls.py run <C> --heartbeats
8000000`, outputs `_2N`).

### Known limits of the normal form [code]

- Untyped binders count as ℝ. Lean elaborates the fresh text itself (`elab`), but the obligations restate it from the
  split: a parameter Lean infers as ℕ (`∀ lam > 0, ...` with lam used nowhere else) would be compared as a real.
- No obligation checks that the split's normal form is the fresh text (`F ↔ NF`): the parser and `split` are
  trusted for that (tests: parser round trip, the four negation forms, the order literals).
- A fresh existential against a universal reference is MISMATCH `quantifier` by structure; PREREG-S asks for a
  witness (two points of the reference's domain with different term values), which is not written.

### Controls C1-C5 and the self-test (`controls.py`, `c3.py`, `c4.py`, items 5-9) [run]

All at N = 4000000 and 2N = 8000000, on the population of main at bbf70288 (108 units), after the rebase. Order of
the commits: the C3 rule file and its expected labels first, then the population map, the rule-derived C1 list, C4,
C2, C5 and self-test inputs, then the runs. (A development run of the same code in a scratch copy came first; no
expected label was changed after it.) Unit-by-unit tables: `controls/COMPARE.md`; sha256 of every file:
`controls/SHA256SUMS`.

| control | units | outcome counts (N) | agree with the list written before | 2N changes |
|---|---:|---|---:|---:|
| C1 store-as-fresh | 108 | 82 MATCH, 13 MISMATCH weaker, 10 OS-PROVED, 3 POLE-ONLY | 108 / 108 | 0 |
| C2 reference-as-fresh | 108 | 108 MATCH | 108 / 108 | 0 |
| C3 layer-matched mutants | 27 | 17 MISMATCH, 3 OS-FALSE, 1 OS-PROVED, 2 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1 STRUCTURE_DIFFERS | 27 / 27 | 0 |
| C4 paraphrases | 7 | 6 MATCH, 1 OS-PROVED (the concrete instance) | 7 / 7 | 0 |
| C5 LMP pre-fix / fixed | 4 | 2 MISMATCH weaker (lam = 0), 2 MATCH | 4 / 4 | 0 |
| self-test (the 123 units of D1) | 123 | 96 MATCH, 13 MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY | 123 / 123 | 0 |

- **Population map** (item 5): every one of the 108 rows maps to exactly one harness unit key
  (`controls/population_map.json`). None of the 6 left-out shallow-water units is in population.txt (it has no
  system spec).
- **C1, the rule-derived list** (`controls/c1_expected.json`, from population.txt's verdict and lam_pole columns and
  the spec ranges): 13 weaker (u01, u02, u06, u07, u13, u19, u20, u26, u29 and the root files
  `schemes/advection-upwind.json`, `schemes/advection-lax-friedrichs.json`, `schemes/limiters/advection-minmod.json`,
  `schemes/limiters/advection-superbee.json`, which input dedup unfolds), 10 OS-PROVED, 3 POLE-ONLY (u09, u18, the
  REFUTED wide-CFL Lax-Friedrichs positivity unit), 82 MATCH: the same units as PREREG-S revision 2 section 8. The
  brief's draft numbers (9 / 8 / 3 / 53; weaker 10 with root upwind) were for the 73-unit population of 231af42b; on
  that population the rules give exactly 9 / 8 / 3 / 53 (development run, 73 / 73 agree).
- C1's witnesses: lam = 0 for every weaker unit, plus lam = -1/100 (nu < 0) for u02, u20 and
  `schemes/advection-lax-friedrichs.json` (so u20 and the LF root file, both lam_pole, are not POLE-ONLY); the 10
  OS-PROVED were all proved in Lean in the batch (a counterexample inside the store's `0 < lam` domain), none by the
  store record.
- **Share to the reads** (STRUCTURE_DIFFERS, UNDECIDED, OS-UNDECIDED): C1 0 / 108, C2 0, C3 1 / 27 (K1, by
  design), C4 0, C5 0.
- C3 covers each atom H, D, Q, O, C, N, K at least once (PREREG-S rev. 2's table rows included: D0, D5, O4, C3, N3,
  H1, H3, K1, Q2, S1/S2), over positivity, conservation, consistency, tvd_harten, refutation and lmp_claim; it can fail
  both ways (2 surface mutants must MATCH; 2 pole-only mutants must not be MISMATCH).

### The 12 first-version D3 mutants that came out MATCH (item 10)

Each was a MATCH because Lean proved the leaf equations of the congruence (the old (ii)); in each the edit sits where
it cannot change the value of the term. None is a harness miss, so there is no fix.

| unit (check) | mutation | why the term is unchanged |
|---|---|---|
| bsc LW, positive_cfl [0, 1] (positivity, REFUTED) | power 2 -> 1 | `(1 : ℝ) ^ 2` -> `(1 : ℝ) ^ 1`: a power of a = 1 |
| bsc broken-burgers-roe #0 (steady_nonentropy_step) | literal 2 -> 3 | `√(((1 + 1) / 2)²) · (1 - 1) / 2`: the edited `(1 + 1) / 2` is multiplied by `1 - 1 = 0` (uL = uR at that term of the witness) |
| same | power 2 -> 1 | `(1 : ℝ) ^ 2` -> `^ 1` (u = 1 at the witness point) |
| bsc broken-burgers-roe #1 (steady_nonentropy_step_semidiscrete) | literal 2 -> 3 | `√(((-1 + 1) / 2)²) · (1 - (-1)) / 2` -> `/ 3`: the factor `√0 = 0` |
| same | power 2 -> 1 | `(1 : ℝ) ^ 2` -> `^ 1` |
| broken-advection-fake-second-order #1 (conservation) | power 2 -> 1 | `(1 : ℝ) ^ 2` -> `^ 1` (a² with a = 1) |
| broken-advection-lax-wendroff-monotone #1 (conservation) | power 2 -> 1 | the same |
| broken-advection-lax-friedrichs-wide-cfl #0 (consistency) | literal 2 -> 3 | `(q 0 - q 0) / (2 lam)` -> `/ (3 lam)`: the numerator is 0 on the diagonal F(q, q) |
| limiters/broken-advection-minmod-monotone #0 (consistency) | literal 2 -> 3 | the minmod of the two differences `q 0 - q 0 = 0`, divided by 2 -> 3: 0 either way |
| same | power 2 -> 3 | `(0 - minmod(0, 0) / 2) ^ 2` -> `^ 3`: 0 either way |
| same | `-` -> `+` | `√((d1 - d2)²)` -> `√((d1 + d2)²)` with d1 = d2 = 0 on the diagonal |
| ssp/advection-muscl-minmod-ssprk54 #1 (conservation) | `-` -> `+` | `√((0 - X)²)` -> `√((0 + X)²)`: equal for every state (a square) |

### Where the brief, PREREG-S (rev. 2, on main) and the harness disagree (reported, not resolved here)

1. **Input dedup** (above): the brief expected the LF, minmod and superbee pairs to collapse; under the decided key
   they do not. Kept the key. Same partition as population.txt; other sha strings (task-line format).
2. **C4's concrete instance**: the brief says all C4 items must MATCH; under the brief's own per-direction rule a
   single point inside a closed range is strictly stronger than the range, so it is OVERSTRONG. PREREG-S rev. 2
   expects OS-PROVED, which is the label written before the run and obtained.
3. **Direction names**: the brief lists weaker | incomparable; PREREG-S rev. 2 has weaker, incomparable (domain
   witnesses both ways), terms differ, polarity, quantifier. The harness uses PREREG-S's.
4. **Pole references**: PREREG-S R2 says "delete `0 < lam →` and add nothing"; the first version's references
   (reference.py) also rewrite H of the 5 range-keyed lam_pole units in its cancelled form H'. C1 is the same either
   way (POLE-ONLY / weaker), but a fresh statement that cancels the pole MATCHes the harness's reference where
   PREREG-S's literal R2 reference would make it POLE-ONLY; and PREREG-S's C3 pole row ("cancel the pole") is the
   identity on the harness's references, so C3 uses the converse edit (P1: the pole put back -> POLE-ONLY). The team
   should pick one reference form; not changed here (outside the brief's items).
5. **The pole rule's wording**: PREREG-S retries each failing obligation with `lam ≠ 0`; the harness proves
   pole_incA, pole_incB, pole_eq and requires every accepted witness at lam = 0 and at least one witness. Same
   outcome on every unit run; stated so the text and the code can be matched at signature.
6. **MISMATCH quantifier** is decided by structure; PREREG-S asks for a witness pair, not written (above).
7. **Heartbeats**: the first version used 400000; PREREG-S (draft and rev. 2) says 4000000. v2 uses 4000000.
8. **The stager's task line** is not PREREG-S section 5's (no conclusion predicate); not changed (item 4 keys on
   the stager's line, as the brief says).
9. C3 names its units by key, not "by population order" as PREREG-S rev. 2 section 8 says.

## v3 (2026-12-15)

Five changes the team decided before signature, then every control rerun. Commits, in this order: the code and tests
(`6136d177`), the expected labels of every control (`ed113100`, before any v3 control run), the runs (`8ca79d16`), these notes. v2's inputs and
outputs stay in `controls/`; v3's are in `controls-v3/` (`controls.py`, `c3.py`, `c4.py` now write there). Items 1, 6
and 8 of the list above ("Where the brief, PREREG-S ... disagree") and the second and third "Known limits of the
normal form" are resolved by (a)-(e) below; item 4 is resolved by (a).

### (a) Pole reference = literal R2 [code; tested; run]

`reference.py`: the 5 pole references (u09, u18, u20, `schemes/advection-lax-friedrichs.json #2`, the REFUTED
`broken-advection-lax-friedrichs-wide-cfl.json #2`) are now the store text with `0 < lam → ` deleted and nothing
added: H keeps its `/(2 lam)`, so at lam = 0 the reference speaks of Lean's junk value of H (H(0) = w 2 for all
five). The cancelled-H' rewrite is gone; the flag `pole` remains as a note and changes no text. Nothing else
special-cases lam = 0: the existing pole obligations (`pole_incA`, `pole_incB`, `pole_eq`, with `lam ≠ 0` on both
sides) are what handles it. R4: the sanity proofs of the two VERIFIED positivity pole references and the TVD one now
go by cases (lam = 0: weights 0 0 1 0 0, resp. C = D = 0; lam ≠ 0: the update's weights, the identity by
`field_simp; ring`); the REFUTED one is the plain weakening of S. Sanity: 127 of 127 accepted at N and at 2N
(`data/sanity.json`, `data/sanity_2N.json`).

C3's pole row is now the real test. P1 (u09, positivity), P3 (the REFUTED LF wide-CFL unit) and P4 (u18, TVD) cancel
the pole (H replaced by H', `c3._cancel_pole`, the text v2's reference had): each came out POLE-ONLY, with eqA
failing, `pole_eq` proved, and its only witness a term witness at lam = 0 (H(0) = w 2 against H'(0), the update's
continuous extension). v2's P1 ("pole put back" into the cancelled reference) is the identity on a literal reference
and is dropped. P2 (`lam ≠ 0 →` added inside the negation) is kept: it still tests a DOMAIN difference at lam = 0
only (witness wB at lam = 0), POLE-ONLY. O4 had to be rewritten (the literal H has no `3/4 · w 2`): the first `1/4` of
Harten's Q made `1/3` in one flux; the terms agree at lam = 0 (both Lean's w 2) and differ elsewhere: MISMATCH terms
differ, witness lam = 1/100. C4's positivity paraphrase was v2's cancelled form; under (a) that is a pole-only change,
so it was rewritten as a surface paraphrase keeping `(nu ^ 2 + 1 / 4) / (2 * nu)`: MATCH (the leaf equation closed
by `ring1` without `lam ≠ 0`).

C1 is unchanged by (a): the store texts of u09, u18 and the REFUTED LF unit now differ from their references by `0 <
lam` only (POLE-ONLY, witness lam = 0); u20 and the LF root file also by nu < 0 (MISMATCH weaker, witnesses lam = 0
and lam = -1/100).

### (b) MISMATCH quantifier needs a witness pair [code; tested; run]

`witness.quantifier_pair`, called by `equiv.plan` for a fresh existential against a universal reference: the
reference's own terms (`structure.align(r, r, keep=True)`, every leaf), the first `MAX_TERM_POINTS` points of Dom_ref
among the usual candidates, the usual probe states; the first two points and one state where a reference term takes
different values (an `=` / `≠` difference: different up to sign), with every guard of the leaf true at both points.
Its obligation `wQ` (`Dom(p1) ∧ Dom(p2) ∧ guards ∧ T(p1) ≠ T(p2)`, by norm_num) is in the batch; the witness is
recorded with `on: "quantifier"` and `lean`. Accepted -> MISMATCH quantifier; none found, or not accepted -> UNDECIDED
(to the reads), with the reason in `detail`. PREREG-S was not changed.

Runs: 2 fresh existentials against a universal reference in all controls, both in C3. Q2 (upwind positivity): pair
lam = 0 and lam = 1/100, accepted, MISMATCH quantifier. Q3 (new, upwind consistency `∃ lam, 0 < lam ∧ C`): the
reference's only term (the difference of the two sides of `1 · q 0 = 1 · q 0`) is free of lam, so **no pair** exists: UNDECIDED, as
written beforehand. So 1 of 2 quantifier units had no pair (C1, C2, C4, C5, D1 have none).

### (c) Stager task line = PREREG-S section 5 [code; tested; run]

`stage_writer.py`: the `tasks.md` line is `| tag | common/specs/<tag>.json | claim kind | holds / fails | statement
kind | conclusion |`, the conclusion named (`select_pilot.conclusion`: the predicate, `an identity`, `an inequality
0 ≤ Q`; `MonotoneOn3` / `MonotoneVec` for a monotonicity refutation). The input key is `select_pilot.input_sha256`
itself, loaded from `../select_pilot.py` and called (one implementation; the claim-kind gloss and claim-parameter
columns of v2 are gone). The stager also builds the visible line from the same fields and refuses (`line_problems`)
if its staged spec bytes differ from `select_pilot.staged_spec` or if the visible line hashed with them is not
`input_sha256`: a format drift is a refusal, not a silent change of key. The dedup key moves with it.

Found while staging the whole population: the stager quoted 10.ii's claim-kinds excerpt only, without
`physverify/claimkinds.py` lines 61-67 (`entropy_stable_tadmor`) that PREREG-S section 5 adds, so it refused the 3
entropy units (claim kind not quoted). Fixed (`stage_writer.CLAIMKINDS`); outside the five items, a pre-existing
stager gap (v2 never staged the full population).

Result [tested]: `controls.py map` (it now stops on any disagreement): **108 of 108 population.txt rows match by
sha** (the stager's key equals the last column byte for byte), 1 folded copy (the superbee wide-CFL tv_increase
pair) with the same input, 0 copies with another input. The stager, run on the 109 keys (108 rows + the copy),
stages **108 distinct inputs**, scan 0 hits; the manifest's 108 shas are exactly population.txt's. The unit count
is 108, as before, so no expected list had to be recounted for (c); RULES text unchanged.

### (d) F iff NF in Lean [code; tested; run]

Per unit three more obligations in the batch, closed by one fixed tactic (`structure.NF_TAC`): `exact Iff.rfl`, else
`simp only [NF_SIMP]; done`, else `push_neg` and then one of the two. NF_SIMP is 19 lemmas: `and_imp, and_assoc,
true_and, and_true, true_implies, forall_const, exists_const, exists_eq_left, forall_eq, exists_prop, not_not, ne_eq,
not_le, not_lt, gt_iff_lt, ge_iff_le, imp_forall_iff, exists_and_left, exists_and_right` (currying of the domain,
re-association, `True` and an unused or pinned parameter dropped, the order of the reals, quantifier scope over a
conjunct). None unfolds a Scheme.lean predicate.

- `fnf`: `F ↔ NF`, NF = `structure.nf_text` of the fitted split as written (`∀ params, (Dom) → L` or `∃ params, (Dom)
  ∧ L`, the very pieces every other obligation restates; F's own binder annotations kept). Not proved ->
  STRUCTURE_DIFFERS, `nf_failed: fnf`, reason "normal form".
- `rnf`: `R ↔ NR`, the reference and its normal form. Not proved -> HARNESS_ERROR (the reference's split is ours).
- `fbt`: item (e).

Order of labels: ELAB_FAIL; STRUCTURE_DIFFERS (no split); HARNESS_ERROR (rnf); STRUCTURE_DIFFERS (fnf, then fbt);
STRUCTURE_DIFFERS (alignment); MISMATCH polarity; quantifier; the rest as v2. Development check (hand-written texts,
not control statements, `/tmp/w1432-nfdev.py`): the battery first failed on the entropy reference, whose split reads
`∀ uL uR : ℝ` after `0 < lam` as parameters (NF `∃ lam uL uR, 0 < lam ∧ ...` against push_neg's `∃ lam, 0 < lam ∧ ∃
uL uR, ...`); `exists_and_left/right` were added; then every form closed (curried and conjoined domains, `∈ Set.Icc`
binders, `∃ lam > 0`, `¬ ∀` / `∃ ... ∧ ¬`, the concrete instance, the padded consistency statement, the entropy
reference in all three forms).

**Runs: 0 failures.** fnf, fbt and rnf proved on every unit of every control at N and at 2N: C1 108, C2 108, C3 30,
C4 7, C5 4, D1 123.

**What is still trusted** (not checked by Lean):
- The scoring rules: which obligations are stated for a unit and how Lean's answers map to a label (`equiv.plan`,
  `equiv.outcome`), and the eligibility for POLE-ONLY / LAM-CONVENTION (`divides_by_lam` on the reference's source
  text, the check name).
- That the pieces printed in the obligations are the pieces of the NF Lean checked: by construction (the same Python
  objects, printed by the same deterministic printer `leanterm.pr`), not by a proof.
- The meaning of a term or quantifier witness: the alignment's pairing of leaves (which subterms are "the same
  position") and their guards, and the substitution of a parameter point and a state into a leaf (`witness.at`,
  `witness.inst`). Lean checks the closed numeric statement; that it is the instance of the paired leaves is Python.
  (MATCH does not rest on this: eqA is a Lean proof of `Bf ↔ Br` on the domain.) The same for the substitution in a
  domain witness (`at`, a numeral for each parameter).
- The witness search itself only decides what is tried (a miss gives UNDECIDED, never a wrong label).
- OS-PROVED by the store's acceptance record (R4), and the references' sanity, which rests on the store's record of S.
- `leanrun.py`'s continuation and `lean_backend.check_batch` (its sanitizer and axiom report), Lean and Mathlib.
No longer trusted: the parser, the normalizer and `split` for what the fresh or reference statement says (fnf, rnf),
and the fit (renaming, padding, pinning: part of the NF that fnf checks).

### (e) Binder types from elaboration [code; tested; run]

`fbt`: `F ↔ NF_typed`, the normal form with every parameter typed ℝ and every binder F leaves untyped inside the body
given the aligned reference binder's type (`structure.annotate`); F's own written types are kept (a written type
different from the reference's is already a structure difference in `align`). Lean elaborates F by itself, so the
obligation is proved only if F's elaborated binder types are the reference's. Not proved (fnf proved) ->
STRUCTURE_DIFFERS, `nf_failed: fbt`, reason "binder types". When NF_typed is the same text as NF, fbt is fnf (one
theorem). Every obligation after it restates NF_typed's body. Non-real binders are not refused:
`structure.split_against` reads an untyped binder past the reference's parameter count as the start of the body, so
an untyped ℕ index is paired with the reference's binder and gets its type.

Development check in Lean (same file): `∀ lam > 0, lam ≤ 1 → NonnegComb (fun w => w 2)` against upwind positivity:
Lean elaborates lam : ℕ, fnf proved, fbt not proved -> STRUCTURE_DIFFERS (binder types), where v2 would have compared
it as a real. A legitimate ℕ index (`∀ n, 0 ≤ ((2 * n : ℕ) : ℝ) * lam` against a reference `∀ (n : ℕ), ...`): fbt
proved. An untyped index used as a real (`0 ≤ n * lam`, n : ℝ by elaboration) against the reference's ℕ: fbt not
proved. Tests: `test_binder_types_from_elaboration` (the ℕ parameter against a real reference; the ℕ index kept; a
written ℤ against ℕ), `test_reference_parameters_are_real`.

**Are all reference binders ℝ today?** [tested, `/tmp/w1432-binders.py` over the 129 references] Every parameter
binder is written ℝ (135 of 135), and no binder of any reference is untyped. Body binders are ℝ (43) or state
vectors `Fin n → ℝ` (310: `fun` and `∀` over `Fin 1`, `Fin 2`, `Fin 5`); no reference has an ℕ (or any other
non-real scalar) binder. So on this population the rule coincides with "refuse a non-ℝ parameter" at the parameter
level; inside bodies it compares against `Fin n → ℝ` and ℝ. Runs: fbt proved on every control unit (0 binder-type
failures; every control statement is fully typed or elaborates to the reference's types).

### Counts (v3), against v2

All at N = 4000000 and 2N = 8000000. Unit-by-unit tables: `controls-v3/COMPARE.md` (sha256
`764216c2bffacbe36c81c3e7fbba0a53cd1947547790731e8bcd4f606ba5fa01`); every file's sha256: `controls-v3/SHA256SUMS`.
Commands: as v2 (`controls.py map | expect | build | run <C> [--heartbeats 8000000] | compare`, `c3.py`, `c4.py`,
`reference.py --sanity [--heartbeats 8000000 --out data/sanity_2N.json]`); the runs took about 32 min in all here.

| control | units | outcome counts (N), v3 | agree | 2N changes | v2 |
|---|---:|---|---:|---:|---|
| C1 store-as-fresh | 108 | 82 MATCH, 13 MISMATCH weaker, 10 OS-PROVED, 3 POLE-ONLY | 108 / 108 | 0 | same counts, 108 / 108 |
| C2 reference-as-fresh | 108 | 108 MATCH | 108 / 108 | 0 | same |
| C3 layer-matched mutants | 30 | 17 MISMATCH, 3 OS-FALSE, 1 OS-PROVED, 4 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1 STRUCTURE_DIFFERS, 1 UNDECIDED | 30 / 30 | 0 | 27 units: 17 / 3 / 1 / 2 / 1 / 2 / 1 / 0 |
| C4 paraphrases | 7 | 6 MATCH, 1 OS-PROVED | 7 / 7 | 0 | same counts |
| C5 LMP pre-fix / fixed | 4 | 2 MISMATCH weaker, 2 MATCH | 4 / 4 | 0 | same |
| self-test (D1's 123 units) | 123 | 96 MATCH, 13 MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY | 123 / 123 | 0 | same |

What moved and why: C1, C2, C5 and D1 have the same labels unit by unit as v2 (C2's inputs changed in the 5 pole
references, both sides literal now; C1's pole units now differ from their references in the domain only). C3 went
from 27 to 30 mutants: +2 POLE-ONLY (P3, P4: cancel the pole), +1 UNDECIDED (Q3: quantifier, no pair); P1 changed
meaning (pole put back -> cancel the pole), still POLE-ONLY; O4 rewritten, still MISMATCH terms differ; Q2 is now
MISMATCH quantifier by a Lean-checked pair rather than by structure. C4's P-pos was rewritten (pole kept), still
MATCH. Share to the reads: C3 2 / 30 (K1 STRUCTURE_DIFFERS by design, Q3 UNDECIDED by design), every other control 0.

**Disagreements, expected vs got: none**, in any control, at N or at 2N. No expected label was changed after a run.

### What in PREREG-S (rev. 2) we found ambiguous or not matched (reported, not changed)

1. Section 7 step 2, quantifier: "Dom_ref has two points with different term values". Not said: whether the two
   points share one state (the harness uses one state for both), and what "different" means for a relation's
   difference (the harness: different up to sign for = / ≠, as for every other term comparison).
2. Section 7 step 2, F universal against R existential: "MISMATCH (quantifier) if Lean proves that none [no common
   point with equal terms] exists" is not implemented: such a unit is UNDECIDED when no point is found.
3. Section 7 step 2, binders: "reordering allowed among adjacent binders of the same quantifier" is not implemented;
   parameters are matched by position (a reordered pair would fail incB/eqA or give witnesses, never a false MATCH).
4. Section 7 (a) names two batteries (domain, equation) whose text section 15 fixes; v3 adds a third (NF_TAC) and the
   quantifier-pair and normal-form obligations, which section 15's harness sha should now cover.
5. Section 5 names the conclusion "the predicate's full name"; select_pilot (whose line the stager now shows) writes
   `Scheme.NonnegComb` etc., not `PhysVerify.Scheme.NonnegComb`. Either reads in the writer's `open` context.
6. The pole rule's wording (v2 item 5) is unchanged: the harness requires every accepted witness at lam = 0 and at
   least one; the text retries failing obligations with `lam ≠ 0`. Same outcome on every unit run.
7. Section 8's C3 table has one pole row ("cancel the pole"); C3 has three such rows plus the lam ≠ 0 row, and a
   quantifier row with no pair (Q3), so that (b)'s UNDECIDED branch is exercised; C4's positivity paraphrase changed
   with (a). Rows are still named by key, not by population order (v2 item 9).

## v3b: BINDER-ORDER (2026-12-15)

Parameters are still matched by position. On top of that there is one preregistered guard. Commits, in this order:
code and tests (`af4d3301`), C3 rows B1-B4 with their expected labels (`92546667`, before any v3b run), the runs
(`882bcef6`), these notes. v3's files stay in `controls-v3/`.

### The rule [code; tested; run]

"A MISMATCH unit is BINDER-ORDER if some non-identity permutation of the fresh parameters makes incA, incB and eqA
hold in Lean."

- `equiv.plan`: for a reference with k ≥ 2 parameters, for every non-identity permutation σ of the fresh parameters
  (k = 2: 1, k = 3: 5), `incA_σ`, `incB_σ`, `eqA_σ`. Each is the incA / incB / eqA text with fresh parameter i renamed
  to the reference's parameter σ[i] instead of i, with the same batteries, in the same Lean batch. They are planned
  for every such unit whatever its base outcome, and used only when the base outcome is MISMATCH. The label order is
  v3's, then the guard last. No other label is ever changed.
- Every unit record has `params` (`fresh`: names as written, `fresh_types`: written type or null, `ref`). When the σ
  obligations are planned it also has `perm` (`{"[σ]": {"incA", "incB", "eqA"}}`, every σ with Lean's answers, also
  when none proves and when the base outcome is not MISMATCH). A BINDER-ORDER unit has `binder_order` (`perm`: the
  first σ in lexicographic order that proves all three, `fresh_to_ref`, `proved`: every such σ, `base`: the
  MISMATCH outcome and direction it replaces). BINDER-ORDER is its own label, so it is outside the MISMATCH count.
- Where the σ obligations are not planned (k ≥ 2, `perm_note` says why), there is no incA / incB / eqA to permute:
  a polarity or quantifier MISMATCH, mixed quantifiers, a structure difference, or a fresh statement with fewer
  parameters (padded or pinned). So a polarity or quantifier MISMATCH can never become BINDER-ORDER, and the rule
  text reads that way ("makes incA, incB and eqA hold": they are not stated). The preregistration should say so.
- Tests (`test_harness.py`, 61 in all, v3 56): a k = 2 swap → BINDER-ORDER with σ recorded. The same swap plus a
  term change stays MISMATCH. The shallow-water swap gets σ = [1, 0] with `eqA_σ` by `Iff.rfl`, but stays UNDECIDED
  (next section). A k = 1 unit has no σ obligations and no `perm`. The entropy uL / uR swap → BINDER-ORDER with
  [0, 2, 1]; un-negated it is a polarity MISMATCH with no σ. The k = 2 positive uses a synthetic reference
  `∀ (lam a : ℝ)` with an asymmetric domain, because no data reference gives a k = 2 MISMATCH (below).

### Shallow water: the guard cannot fire there (expected and got; differs from the brief)

The brief expected B1 (shallow-water lam / g swap) → BINDER-ORDER and B3 (swap + coefficient) → MISMATCH. Both are
UNDECIDED, as written before the run. The base outcome is not MISMATCH, so the guard does not apply. A MISMATCH needs
a Lean-checked witness, and the witness search finds none for a `Conserves` over `Fin 2` with the domain `0 < q 0`.
The guard needs q 0 > 0 at all five stencil arguments, and the probe states are assigned by rotation
(`witness.state_envs`). Every window of five consecutive vectors of `STATE_VECS` contains one whose first entry is
-1/2 or 0, so no state passes. The domains of a lam / g swap are equal (`0 < lam`, `0 < g`), so there is no domain
witness either. In Lean, B1's σ = [1, 0] proved incA, incB and eqA, and B3's σ proved incA and incB but not eqA.
Both were recorded and left UNDECIDED (to the reads), which is the guard's "never change another label" seen in Lean.
The same holds for every shallow-water conservation reference (LF, Rusanov, elliptic, nonconservative). In the
consistency ones the lam / g difference is multiplied by `q 0 - q 0`, so a swap there is already MATCH positionally.
Shallow water is not in the population. If the team wants swaps there to reach MISMATCH, the fix is in the state
search (an all-positive rotation), which changes witnesses elsewhere and was not touched here. B4 (an entropy swap
plus a coefficient change, MISMATCH) was added so that the negative case runs on a unit that reaches MISMATCH.

### Counts (v3b), against v3

N = 4000000 and 2N = 8000000. Unit-by-unit tables: `controls-v3b/COMPARE.md` (sha256
`6152d166169ca8fe47cd0d9babf9585bfe4dca7dfda3d6516b5c5966e8439553`). Every file: `controls-v3b/SHA256SUMS`. Inputs
other than C3 are v3's, byte-identical after `controls.py build`. C3 is v3's 30 rows plus B1-B4. The runs took about
44 min here.

| control | units | outcome counts (N), v3b | agree | 2N changes | v3 |
|---|---:|---|---:|---:|---|
| C1 store-as-fresh | 108 | 82 MATCH, 13 MISMATCH weaker, 10 OS-PROVED, 3 POLE-ONLY | 108 / 108 | 0 | same, unit by unit |
| C2 reference-as-fresh | 108 | 108 MATCH | 108 / 108 | 0 | same |
| C3 mutants | 34 | 18 MISMATCH, 1 BINDER-ORDER, 3 OS-FALSE, 1 OS-PROVED, 4 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1 STRUCTURE_DIFFERS, 3 UNDECIDED | 34 / 34 | 0 | 30 rows, same labels; + B1-B4 |
| C4 paraphrases | 7 | 6 MATCH, 1 OS-PROVED | 7 / 7 | 0 | same |
| C5 LMP pre-fix / fixed | 4 | 2 MISMATCH weaker, 2 MATCH | 4 / 4 | 0 | same |
| self-test (D1) | 123 | 96 MATCH, 13 MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY | 123 / 123 | 0 | same |

**Disagreements, expected vs got: none.** No unit present in v3 changed outcome or direction, at N or 2N.

C3's B rows: B1 UNDECIDED (σ [1, 0]: incA, incB, eqA all proved). B2 BINDER-ORDER, perm [0, 2, 1], base MISMATCH
terms differ; the other four σ failed incA, incB and eqA. B3 UNDECIDED (σ: incA, incB proved, eqA not). B4 MISMATCH
terms differ (no σ proves eqA). Where else the guard was consulted: v3's N2 (entropy, `0 ≤ Q` → `Q ≤ 0`) is a MISMATCH
with a `perm` record, where σ [0, 2, 1] proved incA and incB but not eqA, so it stays MISMATCH. The 3 entropy units of
C1, C2 and D1, and D1's shallow-water nonconservative unit, are MATCH, with σ recorded (eqA_σ not proved: the entropy
term is not symmetric in uL, uR).

### Which population units can reach BINDER-ORDER

Of the 129 references, 10 have k ≥ 2. The 3 entropy references (k = 3: lam, uL, uR) are all population units:
`benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims": {"entropy_stability": {}}}]`,
`benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}]` and `schemes/broken-burgers-roe-no-entropy-fix.json`
(refutation, entropy_stability, REFUTED). The 7 shallow-water references (k = 2: lam, g) are in no population row,
because population.txt has no system spec. One of them, the nonconservative one, is in the self-test. So **3 of 108
population units** can reach BINDER-ORDER. The other 105 have k = 1 or 0 and plan no σ.

### What it does not cover

- A reordering among body binders (`∀ uL uR` after a body binder, `∀ q w`, the stencil names of a `fun`). Those are
  aligned by position inside the body (`structure.align`), and the guard permutes only the parameters the split
  reads. In the entropy references uL, uR are parameters (the split reads `∀ lam, 0 < lam → ∀ uL uR` as one block of
  3), so their swap is covered.
- A reorder combined with a renaming of the reference's names is covered: σ maps positions, not names (the test's
  `∀ (a lam : ℝ)` and B2 both rename too).
- A reorder in a statement with fewer parameters (padded or pinned): no σ is planned.
- A reorder where the base outcome is not MISMATCH (UNDECIDED for lack of a witness, as in shallow water): left to the
  reads, by the rule.
- Trusted, not checked in Lean: that F with its parameter block reordered says the same as F. That is
  `forall_comm` / `exists_comm` for one block of real parameters of one quantifier, after `fnf` / `fbt` checked F
  against its positional normal form. The σ normal form itself is not restated as an `F ↔ NF_σ` obligation (the
  brief fixed the obligations to incA_σ, incB_σ, eqA_σ). Closed in v3c: perm_σ is that obligation (next section).

## v3c: perm_σ (2026-12-15)

v3b's one unchecked step is now a Lean obligation. Commits, in this order: the code and tests (`6412fa56`), two edits
the team added to the brief (`3d8df829`: stage_writer SCHEMA, format line only; `9a63d19c`: C4 items named by stratum
only), the control inputs and `controls-v3c/EXPECTED.md` (`60410e2f`, before any v3c run), the runs (`00979c66`),
these notes. Scoring version "per-direction v3c". v3b's files stay in `controls-v3b/`.

### The rule [code; tested; run]

"A MISMATCH unit is BINDER-ORDER if some non-identity permutation σ of the fresh parameters makes perm_σ (the normal
form is equivalent to its σ-permuted form), incA_σ, incB_σ and eqA_σ hold in Lean."

- `perm_σ` (`perm_<tag>_p<σ>`), stated for every σ the guard plans (v3b's conditions, unchanged; a σ whose
  alignment fails states none of the four): `(NF_typed) ↔ (NF_σ)`. NF_typed is exactly the text `fbt` proves F
  equivalent to (fnf's text when the two coincide; `p["fbt_text"]`). NF_σ is `structure.nf_text` of the σ-renamed
  split that incA_σ / incB_σ / eqA_σ restate, typed the same way. Both are `∀ params, (Dom) → L` / `∃ params, (Dom)
  ∧ L` and differ only in the order of the parameter binders. So the chain for BINDER-ORDER is now all Lean: F ↔
  NF_typed (fbt), NF_typed ↔ NF_σ (perm_σ), NF_σ against NR (incA_σ, incB_σ, eqA_σ), R ↔ NR (rnf).
- Every `perm["<σ>"]` entry has a fourth field `perm` (Lean's answer for perm_σ), on every unit where σ is planned,
  whatever the outcome. `binder_order.proved` lists only σ with all four proved. A MISMATCH unit where some σ proves
  incA_σ, incB_σ and eqA_σ but not perm_σ (and no σ proves all four) stays MISMATCH and records
  `binder_order_blocked` (`sigmas`, `detail`).

### The fixed proof method (written into the code before any control run)

`structure.perm_proof(σ, quantifier)`, the same for every unit; it depends on σ, k and the quantifier only:
`first | exact <term> | (constructor <;> intro h <;> aesop)`. The term (`structure.perm_term`), with inv = σ⁻¹:

- ∀: `⟨fun h x0 .. xk-1 hd => h xσ[0] .. xσ[k-1] hd, fun h x0 .. xk-1 hd => h xinv[0] .. xinv[k-1] hd⟩`;
- ∃: `⟨fun ⟨x0, .., xk-1, hd⟩ => ⟨xinv[0], .., xinv[k-1], hd⟩, fun ⟨x0, .., xk-1, hd⟩ => ⟨xσ[0], .., xσ[k-1], hd⟩⟩`
  (anonymous-constructor destructuring and rebuilding).

Development check in Lean before the code commit (`/tmp`, not a control run; 23 perm_σ obligations: the entropy
uL / uR swap and the entropy reference, 5 σ each; the k = 2 swap in ∀ and ∃ (negation) form; a k = 3 reference with
a 3-cycle in ∀ and ∃ form, 5 σ each, so σ is told from σ⁻¹; the shallow-water swap). The term alone proved 23 of 23.
The brief's suggested fallback `simp only [forall_comm, exists_comm]; done` alone proved 0 of 23, so it is not used.
`constructor <;> intro h <;> aesop` alone proved 23 of 23, and it is the fallback. Lean does not report which branch
of `first` closed a goal. Either way perm_σ is the Lean theorem `NF_typed ↔ NF_σ`; the fixed method is the
preregistration, and Lean's soundness is the guarantee.

Tests (`test_harness.py`, 65; v3b 61): the B2-like entropy swap states perm_σ for all 5 σ with the fixed ∃ proof,
its left side fbt's text, and for [0, 2, 1] a right side that is the reference's own normal form; all four proved ->
BINDER-ORDER; incA_σ, incB_σ, eqA_σ proved and perm_σ not -> MISMATCH with `binder_order_blocked`. The term on a
3-cycle (σ against σ⁻¹, ∀ and ∃). The k = 2 synthetic swap in ∀ and ∃ form: perm_σ stated, BINDER-ORDER with it,
MISMATCH without. k = 1: no perm_σ. The tests feed Lean's answers in (no Lean in this file). Lean's own answers are
the development check above and the runs below (B2 and the entropy units).

### Counts (v3c), against v3b

N = 4000000 and 2N = 8000000. Unit-by-unit tables, the changes against v3b and every planned σ:
`controls-v3c/COMPARE.md` (sha256 `c7fcff6ab0050610aea63b0982e5c0949ebf312f110c2ce2c1ce54ca6d724881`). Every file:
`controls-v3c/SHA256SUMS`. Inputs: v3b's, byte-identical after `c3.py`, `c4.py`, `controls.py build`, except C4's item
names (" rank 1" dropped: the consistency and tvd_harten items are rank 2 in their strata; contents unchanged). The
runs took 43 min here.

| control | units | outcome counts (N) | agree | 2N changes | changes vs v3b (N, 2N) | σ planned | perm_σ proved (N, 2N) |
|---|---:|---|---:|---:|---:|---:|---:|
| C1 | 108 | 82 MATCH, 13 MISMATCH weaker, 10 OS-PROVED, 3 POLE-ONLY | 108 / 108 | 0 | 0, 0 | 15 | 15, 15 |
| C2 | 108 | 108 MATCH | 108 / 108 | 0 | 0, 0 | 15 | 15, 15 |
| C3 | 34 | 18 MISMATCH, 1 BINDER-ORDER, 3 OS-FALSE, 1 OS-PROVED, 4 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1 STRUCTURE_DIFFERS, 3 UNDECIDED | 34 / 34 | 0 | 0, 0 | 17 | 17, 17 |
| C4 | 7 | 6 MATCH, 1 OS-PROVED | 7 / 7 | 0 | 0, 0 | 0 | - |
| C5 | 4 | 2 MISMATCH weaker, 2 MATCH | 4 / 4 | 0 | 0, 0 | 0 | - |
| self-test (D1) | 123 | 96 MATCH, 13 MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY | 123 / 123 | 0 | 0, 0 | 16 | 16, 16 |

**Expected vs got: as written in `EXPECTED.md`.** No label moved and no unit changed outcome or direction against
v3b, at N or 2N. perm_σ was proved on all 63 planned σ at N and all 63 at 2N, with none `not_stated` and no
`binder_order_blocked` anywhere. The incA_σ, incB_σ and eqA_σ answers are v3b's, σ by σ (0 differences).

C3's B rows (perm, incA, incB, eqA per σ): B1 UNDECIDED, [1, 0] all four. B2 BINDER-ORDER, perm [0, 2, 1] (all four);
the other four σ have perm_σ only. B3 UNDECIDED, [1, 0] perm, incA, incB, not eqA. B4 MISMATCH terms differ, [0, 2,
1] perm, incA, incB, not eqA. N2 MISMATCH terms differ, the same as B4. The σ planned elsewhere are the 3 entropy
units (C1, C2, D1, 5 σ each) and D1's shallow-water nonconservative unit (1 σ); every one is MATCH.

### Commit ids in this file

Pre-rebase ids replaced by main's, matched by commit subject (`4072df6b`), after checking every id cited under
`harness/` with `git merge-base --is-ancestor <id> HEAD`: v3b's code, C3 rows and runs are now cited as `af4d3301`,
`92546667`, `882bcef6`; v3's as `6136d177`, `ed113100`, `8ca79d16`. Already on history: `0603a916`, `231af42b`,
`bbf70288`. The v3c commits above were cited by their pre-rebase ids too; they are now main's ids, matched by
subject the same way (code and tests, SCHEMA line, C4 names, inputs and EXPECTED.md, runs: `6412fa56`, `3d8df829`,
`9a63d19c`, `60410e2f`, `00979c66`). The pre-rebase ids are not written here: they are in no clone of main, and the
history test (`tests/test_commits_on_history.py`) rejects them. No other file under `harness/` cites a commit id.

### What it still does not cover

As v3b (body-binder reorderings, padded or pinned statements, a reorder whose base outcome is not MISMATCH). The
trusted list of v3 still applies. The σ renaming is no longer on it: what remains is that the σ obligations are
planned and read as the code says (`equiv.perm_items`, `equiv.binder_order`).

## Revision 9 follow-up (2026-12-15): Conserves os_prove, stager trim, label text

Three review findings, put in before the harness is frozen for the second pilot. The pin, the control rerun and the
pilot-1 rescore at the new tree are in `../signing-rev9/RESULT.md` (it supersedes the earlier record there).

### os_prove for a Conserves statement [code; tested; run]

Before this, os_prove / os_refute had no route that could prove a universal `Conserves D g`, so a conservation unit
whose writer drops the lam range ended LC-UNDECIDED even when its statement is true (control C3 L1; pilot 1 w08,
w10). Conservation of a flux-form update telescopes for every lam, so the library lemma `conserves_of_telescoping`
proves it once its potential Φ is given.

- **The route** (`witness.conserves_proof`, called by `equiv.plan` when `witness.lit_proof` has no proof of a
  universal, un-negated fresh literal): the statement is the fresh normal form (`∀ params, (Dom) → (Conserves D g)`,
  the parameters already renamed to the reference's by the fit, after N1/N2), and the proof is one fixed tactic,
  `exact conserves_of_telescoping Φ_ref (by intros; <EQ battery>)`, after the usual intro / domain / `≠ 0` lines.
  The battery is `structure.eq_for(X)`: EQ, or EQ_SQRT (MINMAX_TAC first) when the flux prints `Real.sqrt`.
- **Φ_ref** (`witness.telescoping_flux`) is read off the reference's increment, which lean_cert writes as
  `fun qm2 qm1 q0 qp1 qp2 => (u0 - c * (X - Y)) - u0`: Φ_ref = `fun qm1 q0 qp1 qp2 => -(c * X)`, given only when Y
  is X shifted one cell left (simultaneous renaming) and X does not use qm2, i.e. when the reference's own increment
  is Φ_ref's telescoping difference. 38 of the 40 conservation references give one; the nonconservative Burgers
  update (Y is not X shifted) and the shallow-water nonconservative one (not of that form) do not, and those units
  keep the old behaviour. The plan and an LC-PROVED / OS-PROVED label proved by this route keep `os_prove_route`
  (`by`, `phi`).
- **Soundness.** os_prove is a Lean proof of the fresh statement itself, so it is sound whatever Φ_ref is; a wrong
  or unsuitable Φ_ref only fails to prove (the unit then stays LC-UNDECIDED, routed to the reads, never an error).
  The consistency guard (os_prove and os_refute both proved: HARNESS_ERROR) is untouched.
- **No os_refute route was added for Conserves.** But the os_refute the harness already had (`witness.lit_proof` on
  the negated literal: a parameter point and a searched periodic state where one step changes the sum,
  `witness._conserves`) does apply to a Conserves. So a false fresh Conserves without the lam range is LC-FALSE when
  that search finds a state (tested: `FALSE_TEXT` in `test_harness.py`, refuted at lam = -1/2 in Lean) and
  LC-UNDECIDED (to the reads) when it does not. The brief's sentence "LC-FALSE cannot arise for conservation" does
  not hold for this harness and is not written here as a rule; no control or pilot unit reaches LC-FALSE.
- Tests (`test_harness.py`): Φ_ref read from the references (upwind; update-form upwind, which is a flux difference
  too; a 4-point MUSCL flux; none for the two nonconservative ones); the rules with simulated Lean answers (os_prove
  proved -> LC-PROVED with the route; not proved -> LC-UNDECIDED; FALSE_TEXT's os_refute -> LC-FALSE; both ->
  HARNESS_ERROR; no telescoping route for a negated Conserves); and in Lean (`test_conserves_os_prove_in_lean`,
  skipped without Mathlib): C3 L1's statement proved; a true variant with increment `-|lam| * (q0 0 - qm1 0)` (equal
  to the reference's for lam > 0, not Φ_ref's difference for lam < 0) not proved; FALSE_TEXT not proved, refuted.
- Development check before the control run (`/tmp`, one Lean batch at N): the tactic as written proved the os_prove
  of C3 L1 and of pilot 1 w08 and w10 (their N1-normalized texts) on the first try, 3 of 3, 5 s in all. Not tuned
  after that; the control and pilot runs are in `../signing-rev9/RESULT.md`.

### The staged definitions file (stager)

`common/functions.md` quotes only `docs/spec-format.md:234-238`: the function table's header (with its separator
line) and the `abs`, `min` / `max`, `minmod` rows. The `physverify/expr.py:151-155` docstring is no longer staged
(it named the checker's AST, its Lean mirror and `sign_cells`). The anchor refusal covers the header and the three
rows (a range moved one line up or down is refused; tested). That the staged minmod row and `piecewise`'s docstring
state the same definition is now a test outside the writer input (`tests/test_fresh_writer_tools.py`,
`test_staged_minmod_agrees_with_the_checker`).

### score.py label text

The pilot zero-error rule and the rates line print `score.ERRORS_TEXT` (the labels of ERRORS joined by " + ":
MISMATCH + OS-FALSE + LC-FALSE), so the printed rule names every label k counts. Test:
`test_printed_error_rule_names_every_error_label` (`test_scoring.py`).

## Revision 9, A'' (2026-12-15): reads of an LC-UNDECIDED unit; functions.md in the referee bundles

Two changes the team decided before signing revision 9 (`OPEN.md` item 32 (b), (c)), and a test for 32 (a). Neither
touches the equivalence path (`equiv.py`, `structure.py`, `witness.py`, the normalizers, `leanrun.py`,
`stage_writer.py` are byte-identical), so no equivalence label can move; the controls are not rerun. The evidence
for the new pin is `../signing-rev9/A2.md`.

### The read rule on LC-UNDECIDED (`score.py`) [code; tested]

Before, `read_label` restricted only the OS-UNDECIDED route: a read MATCH on an LC-UNDECIDED unit was scored as
MATCH, so a reader could put a unit Lean did not decide into n. Now LC-UNDECIDED behaves as OS-UNDECIDED
(`score.NARROW_READS`): it accepts only LC-PROVED, LC-FALSE, AMBIGUOUS and OUR_BUG (anything else refused), and an
LC-PROVED / LC-FALSE read is refused on every other route. The final labels `LC-PROVED (read)` / `LC-FALSE (read)`
are unscored (not in `SCORED`: not in n, k or the LC share), in `REFEREE_UNSCORED`, counted in `lam_convention`
(`lc_summary`), and the unit keeps its route, so it stays counted in stop rule (d). Why: a read is not a proof; the
OS-UNDECIDED rule already says so, and the LC split is the same kind of question (does the lam-unstated statement
hold?). OS-PROVED / OS-FALSE reads on STRUCTURE_DIFFERS and UNDECIDED stay allowed, as before (SCORING.md choice 4).
Tests (`test_scoring.py`): MATCH, MISMATCH, OS-PROVED, OS-FALSE on LC-UNDECIDED refused; LC-PROVED / LC-FALSE reads
unscored, routed, in `lam_convention`; LC-* reads refused on OS-UNDECIDED, STRUCTURE_DIFFERS, UNDECIDED; an
OS-PROVED read on STRUCTURE_DIFFERS unchanged.

### `common/functions.md` in the referee bundles (`referee_bundles.py`) [code; tested]

The referee must see the definitions the writer saw. Each bundle's `common/` now holds `common/functions.md` when
the writer's stage does; `check_stage` requires its bytes to equal `stage_writer.functions_md()` (sha256
`e5af8885...`). A stage without it (before revision 9: pilot 1) gives bundles without it and the build succeeds.
The writer runs of one build must agree (all with or all without; else refused). `bundles.json` records it
(`functions_md`: present and sha256 at the top level, a flag per bundle); `scan_bundle` scans it like every staged
file. The brief names the file in one line, added by `DIFF` after line 7 of 10.ii's `prompt.md` (the end of the
paragraph that lists `/work/common/`): "`/work/common/functions.md` gives the functions a spec may use, `abs`,
`min` / `max` and `minmod`, as the spec format defines them." `referee-prompt.md` regenerated with `--prompt`, and
PREREG-S section 10's diff block holds the new hunk (`test_prompt_diff_is_section_10s`). The match-rule paragraph is
byte-identical. One file serves every bundle, so a pre-revision-9 bundle's brief also names the file it lacks; no
referee run of such a bundle is planned (pilot 1 stopped before its referees). Tests (`test_scoring.py`): a revision
9 stage's bundles hold the plan's bytes; a changed `functions.md` is reported by `check_stage` and refused by
`build`; a stage without it builds bundles without it, otherwise byte-identical; the scan finds a planted label,
writer id, forbidden token or reference text in it; the brief names it once.

### OPEN 32 (a), tested [test only]

`test_burgers_nonconservative_lam_unstated_routes` (`test_harness.py`, no Lean): for the nonconservative Burgers
unit (the one REFUTED conservation unit, no Φ_ref) with the lam range dropped, `equiv.plan` never calls the
telescoping route (patched to fail if called), states the old os_prove (`witness.lit_proof`: lam = -1/2 and a state)
and no os_refute; `equiv.outcome` then gives LC-PROVED or LC-UNDECIDED, never LC-FALSE, whatever Lean answers. As
OPEN 32 (a) argued.
