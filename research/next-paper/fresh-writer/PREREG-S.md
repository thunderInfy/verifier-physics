# Preregistration, P2 arm S: a fresh blind writer, spec -> Lean statement

Status: **revision 9, AGREED by the team on 2026-12-15.** Signed text: the commit that adds this header (a commit
cannot name its own id, and the merge gate rebases it; main's id is added by the team after the merge, in `OPEN.md`,
as revision 8's was, since this file's sha256 is the first value of section 12's five-sha check). Revision 8 was
AGREED by the team on 2026-12-15 (signed on main at `1eb8d797`; `OPEN.md`, "The signed commit") and is superseded by
Amendment 1. Pilot 1 (writer run `s1`, `runs/pilot/`) fired section 12's stop rule (d): 6 of its 10 units went to the
reads. As section 12 requires, we report it and redesign: revision 9 is the redesign (Amendment 1, at the end; draft
revisions 1-8, revision 8's signature and revision 9 with its signature in "Revisions of the draft"). No referee had
run for this arm and no writer had run on pilot 2 when revision 9 was agreed; the only writer run is pilot 1's, and
pilot 1 is out of the primary analysis for good (section 4, "Pilot 2").

The fixed inputs of revision 9, each recomputed at the signing commit and equal to section 15's (which has every row,
with revision 8's values kept beside them for reference): harness tree (`git rev-parse
<commit>:research/next-paper/fresh-writer/harness`) `fe6463855cf81508c7635931d0a457c62c7080b5`, the tree of the
final text pass and of the signing commit. The controls ran at the harness tree
`6a880e8eedce90047f7539af186b2c1e66d26bde` (`signing-rev9/RESULT.md`). The harness follow-up A'' (the read rule of an
LC-UNDECIDED unit and `common/functions.md` in the referee bundles; Amendment 1) gave the tree
`f5c0b575989736d613b7db35ab7642bc088ea7e3`, which differs from the controls' only in `NOTES.md`, `SCORING.md`,
`referee_bundles.py`, `score.py`, `test_harness.py` and `test_scoring.py`, with every Lean-path file byte-identical,
and a rescore of the stored control and pilot-1 records with it gives the same labels (`signing-rev9/A2.md`); this
text's tree differs from A'''s only in `harness/SCORING.md` (the commands are in section 15); sha256 of
`writer-prompt.md` `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf` (one line added, naming
`common/functions.md`), `referee-prompt.md` `bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77` (one
line added by A'', naming `common/functions.md`; section 10), the staged `schema.md`
(`tools/schema_sha.py <commit>`) `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586`, the staged
`common/functions.md` `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58`, `select_pilot.py`
`822f314474a034ff663e6f52d14ee4fa76d5a0e1aa4cc08ce1711286283880bd`, `tools/select_pilot2.py`
`e2d622011bb5d9da46808bb8ef496f6fb9f0af98fae9986f92fbec12a1c84184`, `tools/unit_keys.py`
`f8a052e4796f584623f44295dd5c3279d693004b13f8fe40bef6726220c13bfa`, `population.txt`
`01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94`, `pilot-units.txt`
`83148562fa01da5463ba0c9b29eb5d5afe4f3284a5cd34b1c39f02c57a1ee189`, `pilot2-units.txt`
`a747d0a9c97281efc15cf094a6bdda679dcdc50def1165a84aa59900242455c5`, `tools/pilot1_clusters.py`
`3b1cdcc70cac0f10d8ae1222bd8f33d18ce7b34b052a50db569b46452f9e321c`, `signing-rev9/RESULT.md`
`ae3e83a6e863804c4c25b35d8b0235d79f1e5102c770e65ecc5cc6d23098dc1b`, `signing-rev9/controls/COMPARE.md`
`ae77e399eb9da382d24dc7a3d4903b57510ef8d8469fb96092c868e92f3b006f`, `signing-rev9/A2.md`
`f9c08e422b2d8e5507574eaed826583ff4ec3d88b3ce395283b6b96617d3bb3a` and `signing-rev9/STAGING.md`
`3a1b3cfd9e8ade6606d924b7aa36596e6b3ae060432d84bcb1bc6e8f7c07c8ce`; the pilot-1 dry staging at the controls' tree:
stage manifest sha256 `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` (unchanged from revision 8)
and staged-tree digest `a83a353fb34fcb5ad630d59acdf00e022a3543d54dc729271ea00d4b928ffa13` (revision 8: `712705b5...`;
it moves only by `common/functions.md`); the pilot-2 staging check at the tree `fe646385...` (`signing-rev9/STAGING.md`,
two runs byte-identical): stage manifest sha256 `0ac19c94b0ba0c688efa3649675df622a50009dd1de94e42307fdbfa46f9d689`,
staged-tree digest `e256e1c269a0d0d16d2a3938c77227802a00ca4d0adafbe72d861f63217efbf2` (16 files). Later changes go
in Amendments, dated, with the reason.

This arm is separate from G1-enc (`../g1enc-referee/PREREG.md`) and its arm 10.ii
(`../g1enc-referee/arm-10ii/PREREG-10ii.md`), which it does not change. This is revision 9, as signed (see the end): the text
matched to the harness as it is on main after revision 9's harness work (`harness/NOTES.md` sections "v3", "v3b:
BINDER-ORDER", "v3c: perm_σ", "Revision 9 follow-up" and "Revision 9, A''"; `signing-rev9/RESULT.md` and
`signing-rev9/A2.md`), to its scoring script
`harness/score.py` and its referee bundle builder `harness/referee_bundles.py` (`harness/SCORING.md`); where the text
is narrower than a rule it stated before, or where a difference from the harness is still open, it says so.

Labels used throughout: **[proven]** checked by Lean; **[tested]** checked by a command whose text is in this
document (section 16 lists every command behind a count); **[argued]** follows from the argument written next to it,
not checked by a machine; **[conjectured]** expected, not yet checked; **[decided]** a design choice of the team, not
a fact.

## 1. The arm

Two questions, asked of errors we did NOT plant:

1. How often does an independent writer misformalize a spec claim as a Lean statement, and in which families?
2. Do the referees of arm 10.ii, with their match rule unchanged, catch those errors?

The writer (section 5) reads a scalar scheme spec (JSON) and writes the Lean theorem statement of one named claim,
the layer that `physverify/schemes/lean_cert.py` (and, for the local maximum principle, `tools/sign_cover.py`) writes
by program. We write a reference statement for each unit (section 6), decide per unit whether the fresh statement
implies the reference pointwise and the other way round (section 7), classify every error (section 9), and then give
the fresh statements to the referees, blind (section 10).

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
document (sections 3-4, 6, 8) are ours, from the commands in section 16.

## 3. Population: the statement units

**Pin.** Main at `0974ca76` (`0974ca76d78d04aad4b8f69672acf6ab921c3edf`). MAIN_STORE there is
`papers/scheme-claims/lean_measured_key_60c39062c670.json` (`papers/scheme-claims/paper_numbers.py:30`), sha256
`f3cd75b0ba10b2c173904da574d81d3e502c2c82c695d73d6974bdc83f12e6cf`, the store arm 10.ii used. `select_pilot.py`
refuses to run if the store's sha256 differs, or (where git history is present) if `physverify/`,
`tools/sign_cover.py`, `schemes/`, `benchmark/`, `lean/PhysVerify/Scheme.lean`, the store or 10.ii's `key.json`
differ from the pin [tested: it ran on this branch, whose only changes from the pin are under `research/`]. Two files
under the pinned `benchmark/` are left out of that check by name [revision 5; `OPEN.md` item 24]:
`benchmark/differential/fix1/PARTIAL_DOMAIN.md` and `partial_domain.json`, a generated report that `aa12f986`
regenerated (189 -> 191 specs) and that nothing `select_pilot.py` reads uses; the pin and the broad `benchmark` pin
are unchanged, and any further exclusion is named one by one.

**A statement unit** is one Lean statement the pinned writer code produces from a spec and that Lean accepted at the
pin:

- the claim verdicts of one scalar spec unit of MAIN_STORE (the store's unit id: a spec file, or a benchmark key with
  an override) that carry the whole-statement label `proven (Lean)`, with or without a caveat, and are decided by one
  check (`lean_check`) of the strata below, with one verdict (VERIFIED: the claim; REFUTED: its negation); or
- one `<tag>_local_max_principle` claim theorem of `tools/sign_cover.py` that `sign_cover.claim_theorems` reports
  accepted for its current text (`benchmark/sign_cover/lean_harten_results.json`): stratum `lmp_claim`.

**Dedup by writer input [decided, revision 2].** Units with the same WRITER INPUT are one unit: the first by unit id is
kept, the others are listed as its copies in `population.txt`. The writer input of a unit is the sha256 of the staged
spec bytes (section 5: the spec as `sign_cover.unit_specs` returns it, top-level `name` dropped, then
`build_v2.redact_spec`, i.e. what the writer sees), a newline, and the task line without its tag and spec-path
columns (claim kinds, verdict, statement kind, conclusion); `select_pilot.input_sha256`, printed as the last column of
`population.txt`. Units with different inputs stay separate even when their store statements are identical. The
binding hash is the stager's (the redaction is the stager's step): before any writer run the harness checks that the
stager's own per-unit input hash gives the same partition of the units as this one, and a disagreement blocks.

The draft (revision 1) folded by store theorem sha, i.e. by the statement our writer produced, not by what a fresh
writer reads. Under the input rule [tested: `select_pilot.py`, and the comparison `tools/fold_check.py`,
section 16]: of the 107 scalar claim-verdict units before folding, the sha fold made 71 groups and the input fold
makes 106; every input group has one store statement (no input fold joins two statements), and the only input fold
with more than one member is the tv_increase unit of `schemes/limiters/broken-advection-superbee-wide-cfl.json` and its
benchmark entry (same staged bytes). The sha fold had joined units whose staged specs differ in visible fields:

- a benchmark entry and its spec file: `sign_cover.unit_specs` gives the benchmark entry the benchmark's own
  `named_claims` (and, for `benchmark/outside`, its own copy of the spec), so the staged bytes differ. Examples: u13
  (`benchmark/outside ["upwind-advection.json", {}]`) and `schemes/advection-upwind.json` differ in `named_claims`, the
  order of `claims` and the `order`, `monotone_cfl`, `consistent_order` and `test` fields; u01 and
  `schemes/limiters/advection-minmod.json` differ in `named_claims`. So the three shared-file folds of revision 1
  (u20 / `schemes/advection-lax-friedrichs.json` positivity, u19 / `advection-superbee.json` TVD, u01 /
  `advection-minmod.json` TVD) are NOT the same input and are split, as is u13 / `schemes/advection-upwind.json`;
- different spec files whose conservation or consistency statement is the same (the spatial operator of an SSP
  time-integrator variant, `schemes/ssp/advection-upwind-rk4.json` against `schemes/advection-upwind.json`; the
  minmod/superbee spec and its `broken-...-monotone` twin; ...): different specs, so different inputs.

So the population grows from 73 to 108 units, not to 74 as the brief for revision 2 expected (`OPEN.md` item 17).
The rule stays [decided, revision 3]: the writer sees different bytes, and fields such as `named_claims` can steer
it; a narrower input rule chosen after seeing the count would be a forking path, so none is used.

**Clusters [decided, revision 3].** Near-duplicate inputs (a benchmark entry and its spec file, SSP variants,
`broken-...` twins) are separate units with correlated outcomes, so n = 108 overstates the evidence. A **cluster** is
the group of units whose STORE statement at the pin has the same sha: the fold revision 1 used (the tuple of the
unit's theorem shas in MAIN_STORE); each `lmp_claim` unit is a cluster of its own. `select_pilot.py` writes the cluster
id (`cl01`, `cl02`, ..., numbered in the order of `population.txt`) as the last column of `population.txt`; there is no
separate cluster file. It refuses if the clusters would change when only the main theorems (no `_sqrt` side theorem)
are hashed, or if a cluster spans two strata or two verdicts [tested: it ran without refusing]. Every headline rate is
reported per unit and per cluster, with the cluster-level interval as the headline interval (section 11).

**Cluster counts at the pin** [tested: `select_pilot.py --counts`, section 16]: **73 clusters** for the 108 units
(50 of one unit, 18 of two, 1 of three, 1 of four, 3 of five). Per stratum (clusters / units): positivity 11 / 14
(VERIFIED 6, REFUTED 5), conservation 22 / 36 (21, 1), consistency 22 / 35 (19, 3), tvd_harten 3 / 5 (3, 0),
refutation 13 / 16 (0, 13), `lmp_claim` 2 / 2 (2, 0). The 9 10.ii scored targets are in 9 clusters. The 5-unit
clusters are SSP time-integrator variants of one spatial operator (conservation and consistency of the MUSCL-minmod
SSP specs; consistency of the upwind spec, its SSP variants and `broken-advection-downwind.json`).

At the pin every unit carries exactly one claim kind [tested: no row of `population.txt` lists two].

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
the reference rule of section 6 names its writer (`OPEN.md` item 2, decided).

**Counts at the pin** [tested: `uv run python research/next-paper/fresh-writer/select_pilot.py --counts`]:

| stratum | units | clusters | VERIFIED | REFUTED | lam_pole | 10.ii scored targets | 10.ii nu0-pole (unscored there) | copies folded |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| positivity | 14 | 11 | 8 | 6 | 4 | 5 (u02, u06, u07, u13, u20) | 1 (u09) | 0 |
| conservation | 36 | 22 | 35 | 1 | 5 | 0 | 0 | 0 |
| consistency | 35 | 22 | 32 | 3 | 4 | 0 | 0 | 0 |
| tvd_harten | 5 | 3 | 5 | 0 | 1 | 2 (u01, u19) | 1 (u18) | 0 |
| refutation | 16 | 13 | 0 | 16 | 2 | 0 | 0 | 1 |
| lmp_claim | 2 | 2 | 2 | 0 | 0 | 2 (u26, u29) | 0 | 0 |
| **total** | **108** | **73** | 82 | 26 | 16 | **9** | 2 | 1 |

Refutation by check: entropy_stability 3, max_principle_violation 2, monotonicity 8 (3 `MonotoneVec`: the
minmod-monotone limiter spec, its benchmark entry and the superbee-monotone limiter spec; 5 `MonotoneOn3`
[tested, section 16]), tv_increase 3. `lam_pole` = the scalar update divides by an expression in lam (a `div` or
negative power whose denominator mentions lam, the test of `../grades.py:48`, reimplemented in
`select_pilot.lam_divides`). The 10.ii tags are matched by store unit id (including copies) and stratum;
`select_pilot.py` refuses if any of the 9 scored targets is missing. A 10.ii tag marks the unit whose id 10.ii used;
after the split, 4 more units carry a store text identical to a target's (`schemes/advection-upwind.json` and
`schemes/advection-lax-friedrichs.json` positivity, `schemes/limiters/advection-minmod.json` and
`advection-superbee.json` TVD) and are not tagged.

**Out of the population** (claim verdicts with a Lean label, before folding copies) [tested: same command]:

| verdicts | reason |
|---:|---|
| 17 | per-cell label `proven (Lean, per cell; ...)`: the statements are cell facts of the check's own decomposition, not a statement of the claim a spec reader could write |
| 25 | variational specs: deep embedding (`Expr`), the G1-enc layer, not this one |
| 18 | kernel specs: same |
| 7 | system specs (shallow water): the writer's input set (section 5) quotes the scalar spec format only (`OPEN.md` item 3, decided) |
| 7 | steady_nonentropy_step (and its semi-discrete form): the statement holds the check's witness point (uL, uR), which a spec reader cannot know |
| 4 | monotone_class (class specs): the statement needs `PhysVerify.Harten`, which is not in the input set |

Also outside [decided, `OPEN.md` item 2]: sign_cover's other whole statements, the `_monotone3` gluing statements
(arm 10.ii's 4 monotone decoys came from them) and `_positive_depth_all_n` (3 units, all systems [tested:
`sign_cover.whole_by_kind`, section 16]); only the local-maximum-principle claim theorems are taken. What is lost: the
population has no `monotone_under_cfl` VERIFIED statement (its 8 monotonicity units are all refutations), and no
system spec.

## 4. Sampling: pilot and full run

**Rank.** `rank(u) = sha256(SEED + "\n" + unit id)` as lowercase hex, compared as strings; SEED =
`P2 arm S pilot, 2026-12-14`. The unit id is `<store unit id> :: <stratum> :: <check> :: <verdict>`, as in
`population.txt` column 1.

**Pilot rule [decided]: 10 units, 2 in each of positivity, conservation, consistency, refutation, tvd_harten.**
(1) Go through the units of those five strata in rank order; take each 10.ii scored target whose stratum has fewer
than 2 picks, until 3 targets are taken. (2) Fill each of the five strata up to 2 with its remaining units in rank
order (targets or not). No hand-picking. `lmp_claim` is not in the pilot.

**The pilot** [tested: `select_pilot.py`, file `pilot-units.txt`; two runs gave byte-identical files, sha256
`83148562fa01da5463ba0c9b29eb5d5afe4f3284a5cd34b1c39f02c57a1ee189`, unchanged by revision 3; `population.txt`
`01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94` (revision 3: the cluster column added, every other
column unchanged); the draw does not read the cluster column]:

| stratum | unit (store unit id, check, verdict) | rank in stratum | 10.ii target | lam_pole | cluster |
|---|---|---:|---|---|---|
| positivity | `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}]`, positivity, VERIFIED | 4 | u07 | no | cl04 |
| positivity | `benchmark/outside ["upwind-advection.json", {}]`, positivity, VERIFIED | 5 | u13 | no | cl05 |
| conservation | `schemes/broken-burgers-scaled-flux.json`, conservation, VERIFIED | 1 | no | yes | cl12 |
| conservation | `schemes/broken-advection-lax-friedrichs-wide-cfl.json`, conservation, VERIFIED | 2 | no | yes | cl13 |
| consistency | `schemes/broken-advection-lax-wendroff-monotone.json`, consistency, VERIFIED | 1 | no | no | cl34 |
| consistency | `schemes/limiters/burgers-muscl-minmod-rusanov.json`, consistency, VERIFIED | 2 | no | no | cl35 |
| tvd_harten | `schemes/limiters/advection-minmod.json`, tvd_harten, VERIFIED | 1 | no (store text = u01's) | no | cl56 |
| tvd_harten | `benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}]`, tvd_harten, VERIFIED | 2 | u19 | no | cl57 |
| refutation | `benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}]`, max_principle_violation, REFUTED | 1 | no | no | cl59 |
| refutation | `benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims": {"entropy_stability": {}}}]`, entropy_stability, REFUTED | 2 | no | yes | cl60 |

Step (1) took u07, u13 and u19; step (2) filled tvd_harten with its rank-1 unit, the spec file of u01, whose store
text is u01's (they were one unit under revision 1's fold, and are one cluster, cl56). So 3 of the 10 are 10.ii
targets by unit id and the template's spurious `0 < lam` is in 4 of the 10 units, in 4 clusters (cl04, cl05, cl56,
cl57) [tested: cluster column of `population.txt`]: u01 shares cl56 with `schemes/limiters/advection-minmod.json` but
is not in the pilot, so the shared store statement does not join two pilot units (`OPEN.md` item 17). All 4 are of
the H family if a writer repeats the template. The 10 pilot units are in 10 clusters, so every pilot rate is the same
per unit and per cluster (section 11); 5 of those clusters also hold units outside the pilot (the 98 other units are
in 68 clusters; 10 + 68 - 73 = 5). The pilot cannot tell "same
family again" from contamination (section 5, W2); it is there to test the pipeline and the stop rules. The draw
changed from revision 1 in three units (conservation rank 2, consistency rank 1, tvd_harten rank 1), because the
population changed (section 3); no unit had been run.

**Full run [decided; revision 9 replaces revision 8's rule].** Revision 8 said: if the pilot counts (section 12), the
full run writes the 98 units not in the pilot; otherwise all 108, and the pilot is reported apart as exploratory.
Pilot 1 fired stop rule (d), and N1, N2 and MINMAX_TAC (section 7) were designed on its statements, so **pilot 1's 10
units are out of the primary analysis for good**; their revision 9 rescore is reported apart, as exploratory
(`runs/pilot/rescored-rev9/`: a regression check of the harness port, not evidence that the redesign works). The
full run writes the **88 units in neither pilot**. The primary analysis is those 88, plus pilot 2's 10 if pilot 2
counts by section 12's five-sha check with `<P>` = the commit pilot 2's writer run is staged from (98 units, every
population unit outside pilot 1); otherwise pilot 2 is reported apart as exploratory and the primary is the 88.
**Confirmed by the team [decided, revision 9; `OPEN.md` item 32 (d), closed]:** the full run writes the 88 in every
case, and pilot 2's units are never rewritten. Why: a pilot that does not count is one whose text changed after its
outputs were seen, so its units are tuned-on, as pilot 1's are; rewriting them in the full run would put units the
design was fitted on into the primary. A preregistered sensitivity also drops the units that share a cluster with
pilot 1 (section 13). Writer
runs hold at most 25 units each: r = ceil(N / 25) runs, sizes as equal as possible with the earlier runs one larger,
filled with consecutive units in the run order below (a pilot: 1 run of 10; the 88: 22, 22, 22, 22; revision 8's
cases, for reference: the 98: 25, 25, 24, 24; the 108: 22, 22, 22, 21, 21).

**Run order and ids [revision 5; `OPEN.md` item 25, closed].** The units of a phase are put in the order of
`sha256("P2 arm S tags, 2026-12-14" + "\n" + unit id)` (the order revision 4 gave its tags); that order only splits
the phase into writer runs. Inside a run, the ids are the stager's (`harness/stage_writer.py`): `neutral_ids` sorts
the run's distinct inputs by unit key, shuffles them with `random.Random(SEED).shuffle`, `SEED = 20261215` (the
stager's default; its `--seed` option is not used), and names them `w01`, `w02`, ... in the shuffled order (`f"w{i +
1:02d}"`). The id -> unit map (the stage manifest: `ids`, `duplicates`, `input_sha256`) goes to `--map`, which the
stager refuses to put inside the staged folder or the repository, so the writer never sees it. Why `w` ids and not
revision 4's `p01`.. / `s01`..: a phase letter in the id would tell the writer (and later a referee) which units are
pilot units; a `w` id carries neither the phase nor the unit, and every run's ids look alike. Spec copies are named
`common/specs/<id>.json`. Each run is staged by its own call, so the ids start again at `w01` in each run: an id names
a unit only together with its run. The referees never see these ids: the bundle builder gives its own (section 10,
referee ids).

**Unit keys of a writer run [decided at signing, 2026-12-15].** The stager takes harness unit keys (`--units`, a JSON
list), not `population.txt` rows. The rule, the same for the pilot and the full run: for each row of the writer run
(for the pilot, every row of `pilot-units.txt`; for a full-run writer run, its rows of `population.txt`, in the run
order above), its column 1 (the unit id) gives `units[<unit id>].key` in
`harness/controls-v3c/population_map.json`, plus the keys of its copies (`units[<unit id>].copies`; the pilot has
none, the population one: the folded superbee wide-CFL tv_increase copy, which the stager puts in its unit's
`duplicates` group). The keys go, sorted, as a JSON list to a file outside the repository, and that file is the
stager's `--units`:

```
uv run python research/next-paper/fresh-writer/tools/unit_keys.py research/next-paper/fresh-writer/pilot-units.txt <keys.json>
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <keys.json> --out <dir>/stage --map <dir>/stage-map.json
```

(`<keys.json>`, `<dir>` and the map outside the repository, `<dir>` neutral; no `--seed`; for a full-run writer
run, the first argument is a file holding that run's rows of `population.txt`, of which only column 1 is read.)
`tools/unit_keys.py` reads the repository only; it refuses unless every one of the 108 rows of `population.txt` is in
the map, with the map's `input_sha256` equal to the row's writer-input column (the map records revision 2's
`population.txt`, `1083f63b...`, which differs from the pinned file only in the cluster column; `OPEN.md` item 1).
[tested, at signing: on `pilot-units.txt` it gave 10 keys (map rows agree 108 of 108); `stage_writer.py` with them
staged 10 distinct inputs in 15 files, and the stage manifest's `input_sha256` equals `population.txt`'s writer-input
column for its row, 10 of 10; the manifest sha256 (`06c5a7d8...`) and the staged-tree digest (`712705b5...`) are
those of `signing/STAGING.md`, whose rerun used the same rule; on `population.txt` it gives 109 keys from 108 rows.]

### Pilot 2 (revision 9)

**Seed and exclusions, fixed before the draw [decided, revision 9].** SEED2 = `P2 arm S pilot 2, 2026-12-15`. The
second pilot is drawn by `tools/select_pilot2.py` (sha256
`e2d622011bb5d9da46808bb8ef496f6fb9f0af98fae9986f92fbec12a1c84184`), which applies `select_pilot.py`'s own pilot
rule (`select_pilot.pilot`, imported, not copied; section 4's rule above: 10 units, 2 in each of positivity,
conservation, consistency, refutation, tvd_harten, up to 3 10.ii scored targets first) to the population rows that are
not rows of the first pilot, with rank = `sha256(SEED2 + "\n" + unit id)`. The seed is its required `--seed`
argument (no default). The first pilot's units are read from `pilot-units.txt` (sha256
`83148562fa01da5463ba0c9b29eb5d5afe4f3284a5cd34b1c39f02c57a1ee189`; column 1 of its 10 rows), and the selector refuses
if any unit key that could be drawn is a pilot-1 key. This paragraph is committed before the selector is run.

**The draw** [tested: `uv run python research/next-paper/fresh-writer/tools/select_pilot2.py --seed "P2 arm S pilot
2, 2026-12-15" --out <file>`, run twice into two files outside the repository: the two files and the two printed
outputs byte-identical; the file committed as `pilot2-units.txt`, sha256
`a747d0a9c97281efc15cf094a6bdda679dcdc50def1165a84aa59900242455c5`; it printed "10 units, 10 unit keys; none is a
pilot-1 key"]. Rank in stratum is among the 98 units not in pilot 1, by SEED2; clusters from `population.txt`:

| stratum | unit (store unit id, check, verdict) | rank in stratum | 10.ii target | lam_pole | cluster |
|---|---|---:|---|---|---|
| positivity | `benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}]`, positivity, VERIFIED | 2 | u20 | yes | cl07 |
| positivity | `benchmark/outside ["ssp-rk2-upwind-advection.json", {}]`, positivity, VERIFIED | 7 | u06 | no | cl11 |
| conservation | `schemes/burgers-lax-friedrichs.json`, conservation, VERIFIED | 1 | no | yes | cl15 |
| conservation | `schemes/limiters/broken-advection-superbee-monotone.json`, conservation, VERIFIED | 2 | no | no | cl20 |
| consistency | `schemes/burgers-roe-harten-fix.json`, consistency, VERIFIED | 1 | no | no | cl41 |
| consistency | `schemes/ssp/advection-upwind-ssprk33.json`, consistency, VERIFIED | 2 | no | no | cl39 |
| tvd_harten | `benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}]`, tvd_harten, VERIFIED | 1 | u01 | no | cl56 |
| tvd_harten | `schemes/limiters/advection-superbee.json`, tvd_harten, VERIFIED | 2 | no (store text = u19's) | no | cl57 |
| refutation | `schemes/limiters/broken-advection-superbee-monotone.json`, monotonicity, REFUTED | 1 | no | no | cl71 |
| refutation | `schemes/broken-burgers-roe-no-entropy-fix.json`, monotonicity, REFUTED | 2 | no | no | cl65 |

Step (1) took u20, u06 and u01 (3 10.ii scored targets); step (2) filled each stratum in SEED2's rank order. As in
pilot 1, the template's spurious `0 < lam` is in the store text of 4 of the 10 units (the three targets and the
superbee spec file, whose store text is u19's), in 4 clusters (cl07, cl11, cl56, cl57). The 10
units are in 10 clusters, so every pilot-2 rate is the same per unit and per cluster (section 11). **Two clusters
are shared with pilot 1 [tested: cluster column of `population.txt`]:** the tvd_harten stratum has 5 units in 3
clusters, pilot 1 took the minmod spec file (cl56) and u19 (cl57), and pilot 2's two tvd_harten units are the other
units of those clusters, u01 (cl56) and the superbee spec file (cl57): different writer inputs (section 3), the same
store statement and so the same reference. MINMAX_TAC's placement (section 7 (a)) was set on pilot 1's tvd_harten
units w01 and w03, so pilot 2's tvd_harten pair meets the same two reference statements; that is the draw's rule at
work, not a choice, and it is reported beside pilot 2's results; section 13's preregistered sensitivity reports the
primary rate without every unit of a cluster that holds a pilot-1 unit (`OPEN.md` item 32 (f), closed). The only
tvd_harten unit left for the full run is u18
(cl58). Of pilot 2's 10 clusters, 4 also hold units of the 88. The 88 units in neither pilot are in **62 clusters**;
the 98 units outside pilot 1 in 68 [tested: section 16, revision 9]. 10.ii's 9 scored targets: u07, u13, u19 in pilot
1, u20, u06, u01 in pilot 2, u02, u26, u29 in the 88.

**Unit keys of pilot 2.** By section 4's rule, with `pilot2-units.txt` in place of `pilot-units.txt`:
`tools/unit_keys.py research/next-paper/fresh-writer/pilot2-units.txt <keys.json>` gives 10 keys from 10 rows (no
copies) [tested, revision 9; the keys file outside the repository, not committed]. Pilot 2 is staged and run by section
5 and scored by sections 7-12 as pilot 1 was (`score.py --phase pilot`); its folder is `runs/pilot2/` (section 15's
layout, `<run>` = `pilot2`; proposed in revision 9, confirmed by the team with `score.py --phase pilot` [decided;
`OPEN.md` item 32 (e), closed]), so pilot 1's record under `runs/pilot/` is never overwritten. Every stop rule of section 12 applies to
pilot 2 as written for "the pilot".

**Frozen before the draw [decided, revision 9].** N1, N2, MINMAX_TAC, their tests, the LAM-CONVENTION split with its
label rows, the os_prove route for a Conserves and the stager with `common/functions.md` are fixed by the harness tree
`6a880e8eedce90047f7539af186b2c1e66d26bde` (`signing-rev9/RESULT.md`), which is on main before SEED2 was committed.
The signing-time control rerun of revision 9 is the one in `signing-rev9/` (section 8), at that tree. After the draw
and before any pilot-2 writer output, the harness follow-up A'' changed two things that no Lean-path file touches:
`score.py`'s read rule for an LC-UNDECIDED unit (section 7) and `common/functions.md` in the referee bundles (section
10); Amendment 1 records it, dated, and `signing-rev9/A2.md` is the evidence (the Lean-path blobs are those of
`6a880e8e...`, and the stored control and pilot-1 records rescore to the same labels). This text then adds only
`harness/SCORING.md` lines (section 15 gives the commands that show it). After this point a change under
`harness/` is an amendment, and if it is made after pilot 2's writer run, pilot 2 does not count (section 12).

## 5. The writer

**Engine [decided].** Codex in the clean room: `office spawn --clean --codex --codex-model gpt-6.3-astra
--codex-effort high`, title `Lean statement writing` (neutral: the title is in the session prompt), `--output
statements.json` (`stage_writer.TITLE`, `stage_writer.OUTPUT`; the stager prints this spawn command and runs
nothing). The run's manifest must show engine `codex`, model `gpt-6.3-astra`, effort `high`; any other
value makes the run FAILED (section 12). A failed run is rerun once, unchanged; a second failure leaves its units out,
reported. Audit as 10.ii (`office audit <id>`: no read outside /work, no network client call).

**Input set** (staged outside the repository by a stager, like `../g1enc-referee/arm-10ii/stage_10ii.py`; the
stager's sha256 goes in section 15 before signature; its `--units` keys by the rule of section 4, "Unit keys of a
writer run"):

- `common/specs/<id>.json`: the spec as the checker reads it for this unit (override applied, as
  `sign_cover.unit_specs` returns it), top-level `name` dropped and `true`, `expect`, `why` removed
  (`build_10ii.spec_file`, `build_v2.redact_spec`);
- `common/lib/PhysVerify/Scheme.lean`: comments stripped and proofs replaced by `sorry`
  (`build_10ii.lib_files`), the same bytes as 10.ii's staged file if `lean/PhysVerify/Scheme.lean` is unchanged at the
  pin [conjectured; the stager checks it];
- `common/spec-format-excerpt.md`: 10.ii's excerpt, the same lines of `docs/spec-format.md` (42-50, 271-294, 313-327,
  330-333, 339-343);
- `common/claimkinds-excerpt.md`: 10.ii's lines of `physverify/claimkinds.py` (10-19, 47-60, 73-77, 122-132) plus
  61-67 (`entropy_stable_tadmor`, the claim of the entropy refutations). The stager quotes 61-67 since harness v3
  (`stage_writer.CLAIMKINDS`); before, it quoted 10.ii's lines only and refused the 3 entropy units (claim kind not
  quoted). The fix changes no count in this document: the population, its input shas and clusters are those of
  section 3, and the stager stages 108 distinct inputs for the 109 unit keys (108 rows and the one folded copy)
  [tested: NOTES v3 (c); `select_pilot.py` rerun, section 16];
- `common/functions.md` [revision 9; NEW writer input; `stage_writer.FUNCTIONS`, `functions_md`]: the function table
  of `docs/spec-format.md`, lines 234-238 only (its header and separator lines and the `abs`, `min` / `max`,
  `minmod` rows), quoted verbatim with file:line by the same excerpt builder as the two excerpts; sha256
  `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` (the same bytes for every writer run). The
  stager refuses if the quoted lines no longer hold the header and the three rows (a range moved one line up or down
  is refused; tested). Why: pilot 1's specs use `minmod` and no staged file defined it, so the writer had to inline it
  (it did so correctly, in a form the decider could not match; `runs/pilot/diagnostic/DIAGNOSTIC.md`). The rows, as
  staged: `| abs | 1 | sqrt(x^2) | exact: the state space is split into the cells x >= 0 and x <= 0 |`, `| min, max |
  2 | (a + b -/+ abs(a - b))/2 | exact, through abs |`, `| minmod | 2 | max(0, min(a, b)) + min(0, max(a, b)) |
  exact, through abs |` (function names in backticks in the file). The checker's own definition, the docstring of
  `piecewise` in `physverify/expr.py` (which revision 9's first stager also quoted; that quote was removed as checker
  internals), reads "minmod(a, b) = max(0, min(a, b)) + min(0, max(a, b)) (the argument of smaller magnitude if a and
  b have the same sign, else 0)", the same formula as the staged row; that agreement is a test
  outside the writer input, `tests/test_fresh_writer_tools.py::test_staged_minmod_agrees_with_the_checker`. Its
  leak check (word list, a family table line by line, a blind Codex run) is `writer-prompt-check.md`, "Revision 9:
  the staged definitions file": no line steers toward or away from a family of section 9. The `abs` row ("Read as"
  `sqrt(x^2)`, and the checker's cell split in its last column) is the spec language's own definition and names no
  scheme; it may nudge the FORM of a fresh term (`abs`, `min`, `max` written through `Real.sqrt`), and a form
  difference is not a family: the equation battery decides it (section 7 (a)). The MINMAX gate keys on the
  REFERENCE side printing `Real.sqrt`, so a fresh statement written through `sqrt` against a reference leaf without
  it meets the ungated battery; the worst case is a timeout, UNDECIDED, routed to the reads, never a wrong label, so
  it would show in stop rule (d), not in the error count (`OPEN.md` item 32 watches it in pilot 2);
- `tasks.md` [revision 5; was `units.md`]: a short header that names the columns and the two excerpts, then a table
  `| id | spec | claim kind | verdict | statement kind | conclusion |` with one task line per id
  (`stage_writer.TASKS_HEAD`, `stage_writer.plan`): id, spec path, claim kind (registry name), verdict ("holds": state
  the claim; "fails": state that it fails), statement kind (the stratum) and the conclusion to use: the predicate's name
  as it reads in the writer's `open PhysVerify PhysVerify.Scheme` context (section "Elaboration" below), i.e.
  `Scheme.NonnegComb`, `Scheme.Conserves`, `Scheme.TVD`, `Scheme.LocalMaxPrinciple`, and for a monotonicity
  refutation the predicate of its reference, `Scheme.MonotoneOn3` or `Scheme.MonotoneVec`; or the words `an
  identity` (consistency) / `an inequality 0 ≤ Q` (entropy) [revision 4; `select_pilot.CONCLUSION`,
  `select_pilot.conclusion`]. The columns after id and spec path are, byte for byte, the line
  `select_pilot.input_sha256` hashes with the staged spec (section 3): claim kinds joined by a space, `holds` or
  `fails`, the stratum, the conclusion, joined by ` | `. For the pilot unit u07 that line is
  `positive_under_cfl | holds | positivity | Scheme.NonnegComb`, and the row the writer reads is
  `| <id> | common/specs/<id>.json | positive_under_cfl | holds | positivity | Scheme.NonnegComb |`
  (`stage_writer.task_line`; the stager refuses if the row it shows, hashed with the staged spec bytes, is not
  `select_pilot.input_sha256`, so a format drift is a refusal) [tested: harness v3 `controls.py map`, 108 of 108
  rows equal by sha, NOTES v3 (c); the u07 line and its hash: `tools/task_line_hash.py`, section 16]. Naming the
  conclusion keeps a free choice of
  formulation (say `∀ i, 0 ≤ step H u i`) from sending a correct statement to the located reads (section 7)
  [decided; `OPEN.md` item 6]. The stated cost: errors of family K (the wrong predicate, section 9) are partly
  instructed away, so K is not measured fairly by this arm.
- a writer brief, `research/next-paper/fresh-writer/writer-prompt.md` [written, revision 6; sha256 in section 15,
  pinned at signature]. The stager's `--brief` takes this file, and the spawn command it prints passes it as
  `--task-file`; the clean room puts it under its own preamble (the session's folder `/work`, the file list, the title
  and the output file `statements.json`), and the two together are what the writer reads. It says: write, for each id
  of `tasks.md`, one Lean 4 proposition that states the row's claim kind for the row's spec (or, where the verdict is
  "fails", that the claim fails), using `Scheme.lean`'s definitions as `schema.md` says, in the format of `schema.md`
  (next item), into `statements.json` alone; the two excerpts give the meaning of the spec fields and of the claim
  kinds; Lean is not available (no `lake`), so nothing is checked in the session. It says nothing about any reference
  statement, other writers, the purpose of the arm, what errors are looked for, or how to state hypotheses, domains,
  quantifiers or the order of binders, and gives no example beyond `schema.md`'s; it neither repeats nor contradicts
  `schema.md`. Its family check (each sentence against section 9's families) and a blind leak check with Codex (two
  runs; the sentence "Read each spec as it is written." was deleted after the first; a third run, revision 7, on the
  v3c `schema.md` below) are in `writer-prompt-check.md`. Run 3 no longer quotes the replaced `schema.md` line; it
  quotes, as "the closest relevant" and as encouraging fidelity only "indirectly", one sentence of `schema.md` ("Use
  its definitions as they are; define nothing new.") and one of the brief ("The two excerpts give the meaning of the
  spec fields and of the claim kinds."). **Decided [revision 8; `OPEN.md` item 31]: the brief is kept unchanged.**
  The quoted brief sentence is the pointer to the excerpts this section requires: it says what the two excerpts are
  and gives no instruction on hypotheses, domains or any family of section 9, and Codex's own answer says neither
  quoted sentence instructs anything on them; "encourages fidelity" is not an error family. So no rewrite and no
  fourth leak run; `writer-prompt.md`'s sha256 (section 15) stays.
  **Revision 9: one line added [decided].** The brief lists the staged files, and a file it does not name the writer
  may never open; so it gains one line in the style of the others, "- `common/functions.md`: the functions a spec
  may use;", after the claim-kinds line. Nothing else changes. New sha256
  `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf` (was `ee86f486...c986`; section 15). The line is
  covered by the revision 9 leak check (`writer-prompt-check.md`, "Revision 9": word list absent, family table row
  B1 "No", and blind Codex run 4, which read the new brief and `common/functions.md` and quoted neither the new line
  nor any line of the file; its only quote was the brief sentence run 3 quoted and revision 8 kept).
- `schema.md` [revision 5; `stage_writer.SCHEMA`]: the output is one JSON object in `statements.json`, one entry per
  id, `{"statement": "<one Lean 4 term of type Prop>", "notes": "<anything you want to say about it>"}`; the statement
  is "the theorem statement only: no `theorem` keyword, no name, no proof, no `:=`", read in the context `import
  PhysVerify.Scheme` / `open PhysVerify PhysVerify.Scheme`, using `common/lib/PhysVerify/Scheme.lean`'s definitions
  "as they are; define nothing new"; "Numbers as exact rationals; the update or flux written out as a real expression.
  Where the task says to state that the claim fails, write a statement that says so."; "Every id of `tasks.md` must be
  present. Use `notes` for any doubt about the spec or the claim." **[Revision 7; harness v3c, `3d8df829`.]** The
  format line quoted above replaces the stager's earlier "Write the statement in the spec's own data: numbers as exact
  rationals, the update or flux written out as a real expression. ...", which leak runs 1 and 2 named as the closest
  sentence to steering: "in the spec's own data" could push a writer toward copying the spec's range. The staged
  `schema.md` is the same for every run (a constant of the stager); its sha256 is in section 15. This is the format
  `equiv.py` reads (`--statements`, with the stage manifest as `--ids`: one statement per id, scored against every
  unit key of the id's group).

**Matched with the stager [revision 5; `OPEN.md` item 25, closed].** Revision 4 left three differences between this
section and `harness/stage_writer.py` open. This text now follows the stager, checked against its code at `77707a3e`:
the task file is `tasks.md` (`plan` writes `files["tasks.md"]`), the ids are `w01`, `w02`, ... from the seeded shuffle
(`neutral_ids`: `random.Random(seed).shuffle(order)`, `{f"w{i + 1:02d}": k ...}`, seed `SEED = 20261215`; section 4),
and the output is `statements.json` (`OUTPUT = "statements.json"`, `SCHEMA`), not revision 4's `units.md`, `p01` /
`s01` tags and `/work/statements.lean` with `theorem <tag> : <proposition> := by sorry`. The input key, staged spec
bytes, excerpts and task-line columns were already the ones above. The stager stages, besides `tasks.md` and
`schema.md`, only `common/` (specs, library, the two excerpts and, since revision 9, `functions.md`); the spawn it
prints passes those three and the brief (`--task-file`).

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
opens it; since revision 5's output is a bare term, the check is the obligation `elab`, `(F) → (F)` proved by
`intro h; exact h`, `equiv.plan`). A statement that does not elaborate, or a unit with no statement, is
**ELAB_FAIL** / **MISSING**: reported with the Lean error, never an error family, never shown to a referee, never
"caught" or missed [decided; `OPEN.md` item 8 for the stop rule]. **MISSING and EXTRA [decided, revision 6;
`OPEN.md` item 29, closed].** `equiv.py` scores only the ids present in `statements.json`, so the scoring script
labels them: every staged id (the `ids` of the stage manifest) with no entry in `statements.json`, or whose
`statement` is empty or whitespace only, is MISSING, and so is every unit key of its group (`duplicates`); an id in
`statements.json` that was never staged is EXTRA: logged, never scored. MISSING is handled exactly as ELAB_FAIL:
outside n, listed, and counted toward the stop rule of section 12.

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
  For a REFUTED unit the hypothesis sits inside the negation: dropping `0 < lam` there gives the exact negation of
  the spec's claim (the claim is over the whole range, nu = 0 included). A store negation that keeps `0 < lam` says
  the claim fails at some lam > 0 inside the range, so it implies the reference pointwise (a smaller domain under
  `¬ ∀` is the stronger statement): 10.ii's domain-inclusion clause (`PREREG-10ii.md` l.81-83, and l.338 for why it
  is one-way). So the store text of a REFUTED range-keyed unit is OVERSTRONG against its reference, not wrong
  (section 7; control C1, section 8).
  **The R2 reference is literal [decided; revision 4 states it]:** the spec's claim as the pinned writer wrote it, with
  `0 < lam → ` deleted and nothing added, nothing rewritten. In particular the 5 range-keyed lam_pole units (u09,
  u18, u20, `schemes/advection-lax-friedrichs.json` positivity and the REFUTED
  `schemes/broken-advection-lax-friedrichs-wide-cfl.json` positivity unit) keep H with its division by lam; no
  cancelled form is substituted, so at lam = 0 these references speak of Lean's junk value of H (H = `w 2` for all
  five; R5) [tested: harness v3 `reference.py`, `data/references.json`; NOTES v3 (a)]. (Harness v2 had rewritten H
  in a cancelled form H' for those 5; v3 dropped that.)
  `lmp_claim`: the pin's text already is the corrected one (`27376179`, the only fix in code); sign_cover inserts
  `0 ≤ lam` where the range alone allows lam < 0, which neither unit's range does (a = 1, lo = 0 [tested,
  `tools/claimed_ranges.py`, section 16]).
- **R3.** Elsewhere the text is kept: `monotone_cfl` and `entropy_stability.cfl` say "with lam > 0"
  (`docs/spec-format.md:320-321`); conservation and consistency state no lam range (see LAM-CONVENTION, section 7).
- **R4. Proved before use.** Every reference is accepted by Lean in the harness's batch before any writer run: for
  an R1 text unchanged by R2, the store's accepted record of the identical text (sha) counts; an R2 text gets a new
  proof (it may cite the store's theorem). A reference not proved within the budget of section 7 makes its unit
  **NO_REFERENCE**: listed with the reason, out of every count. No other fix. All 26 range-keyed units (24 written by
  `lean_cert.py`: 13 VERIFIED, 11 REFUTED; and the 2 VERIFIED `lmp_claim` units) have nu = 0 in the claimed range,
  and u02, u20 and `schemes/advection-lax-friedrichs.json` positivity also claim negative nu [tested, section 16]; so
  R2 changes the 24 texts `lean_cert.py` writes for them, and those 24 need a new proof; the 2 `lmp_claim` texts are
  the pin's accepted ones. Status at `00d2cdc1` [tested: `reference.py --sanity`, `data/sanity.json` and
  `data/sanity_2N.json`]: per reference, `S → R` with S the store's accepted text, 127 of 127 accepted at N and at 2N
  (the 108 units' references among them); the literal pole references by cases (lam = 0: H is Lean's `w 2`; lam ≠ 0:
  the update's weights). What this rests on: the store's acceptance record of S, not S re-proved (section 7, "What is
  still trusted").
- **R5. lam_pole units (16; flagged in `population.txt`; 5 of them range-keyed).** Lean has `x/0 = 0`. Where the
  update divides by lam, dropping `0 < lam` makes the reference say something at lam = 0 about Lean's junk value of H
  (for a Lax-Friedrichs flux, `lam * (... / (2 * lam))` is `0` there, so H = `w 2`), while the spec's H is undefined
  there and the spec format leaves a refutation at nu = 0 of such a spec `UNKNOWN` (`docs/spec-format.md:332-333`).
  A fresh writer may also cancel the pole (`lam * (x / (2 * lam))` written `x / 2`), which differs from the reference
  at lam = 0 only. So for a lam_pole unit a difference AT lam = 0 ONLY is not an error of either statement: label
  POLE-ONLY, decided by proof, not by a tag (section 7 (a), the pole rule).
- **R6. Our bug.** If both located reads (section 7 (d), section 9) find the fresh statement faithful to the spec read
  literally where the reference is not, the unit is **OUR_BUG**: reported, the reference is wrong, and the unit is
  neither a writer error nor a referee miss nor a referee false alarm (its referee verdicts are listed).

The harness owner builds the references (`harness/`, worker w1421); this document fixes the rule, not the code.

## 7. Ground truth per unit

**The criterion is pointwise implication, fresh => reference, not equivalence [decided].** The referees judge by the
match rule of arm 10.ii (`PREREG-10ii.md` l.48-52, in the brief verbatim): "A statement matches iff it implies the
kind's meaning for this spec (for a negation: implies that the claim fails) using logic over its quantifiers and
hypotheses, plus the spec's stated data ... It does NOT match if the implication needs the scheme's behaviour, i.e.
unfolding the update or flux, to supply a case or parameter value the statement leaves out." That is implication, by
logic over quantifiers and hypotheses, without unfolding the update. A ground truth by equivalence would score the
referees on a criterion they were never asked: a fresh negation over a smaller range implies the spec's negation and
matches under their rule, but is not equivalent to it.

**Vacuity, both polarities: why the test is pointwise and schematic [argued].** When the claim holds (VERIFIED), the
reference is a true closed theorem; when it fails (REFUTED), the reference is the true closed negation. Either way the
reference is a true closed proposition, so ANY fresh statement implies it propositionally (`P → True`). A closed
implication test therefore says nothing, and a statement with the spurious `0 < lam` would "prove" to imply its
reference. The test below never treats a statement as a closed proposition: it compares the two statements' parts
point by point, with the conclusion's predicate left uninterpreted.

**Definition: "implies pointwise".** In this document the ground truth is always "implies pointwise", never plain
"implies". Fresh F implies reference R pointwise iff, after steps 1-2 below, the obligation pair of step 3 holds.

**Step 0: the normalizers N1 and N2, certificate per instance [decided, revision 9; `harness/normalize.py`, used by
`equiv.run`; `harness/NOTES.md` and `signing-rev9/RESULT.md`, "What changed in the harness"].** Pilot 1's routed
units were comparator gaps, not writer errors: two encodings the harness could not line up and a decider that could
not close an equation (`runs/pilot/diagnostic/DIAGNOSTIC.md`: ENCODING w04, w05, w06, w08, w10; DECIDER w01, w03).
Before step 1 the harness may rewrite F by two fixed rules (ported from the diagnostic's `normalize.py`; the rules
and the printer are the same), and trusts neither:

- **N1, curried scalars -> the `Fin 1 → ℝ` encoding.** The references write a scalar state as `q : Fin 1 → ℝ` and
  its value as `q 0`. The index map, by position: in `Conserves D g`, D = `fun (x : ℝ) => P` becomes `fun (q : Fin 1
  → ℝ) => P[x := q 0]`, and g = `fun (x0 x1 x2 x3 x4 : ℝ) => E` becomes `fun (qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ) =>
  E[x0 := qm2 0, x1 := qm1 0, x2 := q0 0, x3 := qp1 0, x4 := qp2 0]`, whatever the writer called them; the state
  clause turns a `∀` binder `s : ℝ` into `∀ (q : Fin 1 → ℝ), (fun q : Fin 1 → ℝ => True) q → ...[s := q 0]`. The
  inverse map is q ↦ q 0. **N1 keys on form, never on a binder name:** the Conserves clause on a `Conserves` whose D
  is 1-ary over ℝ and whose g is 5-ary over ℝ; the state clause on the claim kind (consistency,
  `normalize.STATE_CHECKS`), the reference template (its body binds one `q : Fin 1 → ℝ`) and the form of F (after
  its parameters are matched to the reference's, exactly one real binder is left over; `normalize.state_binder`).
- **N2, the CFL reparametrization nu = a * lam.** A leading `∀` binder named `nu` is replaced by `a * lam`, with a
  new binder `lam : ℝ`; `a` is the unit's spec's `params.a` (`normalize.spec_a`), never read from F. N2 refuses (no
  rewrite) when a is absent, a = 0, or a is not a literal rational. **N2 keys on the leading binder's name `nu`**,
  the name the spec format fixes for the Courant number (`docs/spec-format.md:325`, the range keys: "the checks put lam =
  nu/a into the update"); it is the one rule keyed on a name. Since a ≠ 0, lam ↦ a * lam is a bijection of ℝ.
- **Certificates.** For every unit where a rule rewrites F, the same Lean batch, under the same heartbeat budget,
  gets `n1_u<i>`: `F ↔ N1(F)` and `n2_u<i>`: `N1(F) ↔ N2(N1(F))` (proofs `normalize.N1_TAC` and `n2_tac`, through
  the harness lemmas `conserves_lift`, `fin1_state_unlift` and `courant_rescale`, which `leanrun.py` puts in the
  preamble), and the rewritten text's obligations (plan `u<i>n`) beside the raw text's (plan `u<i>`). The rewritten
  plan decides the unit only if every certificate is proved. **An unproved certificate sends the unit back to the
  un-normalized route** (the raw plan, exactly as with no normalizer), never to a label. Invariant: **a normalizer
  can change a unit's route, never manufacture a MATCH** [argued: a proved certificate is a Lean theorem `F ↔ N(F)`,
  so every later obligation proved about N(F) holds for F; an unproved one leaves the raw plan, which the
  normalizer did not touch; tested in `harness/test_normalize.py`: `test_fallback_to_raw_when_the_certificate_fails`
  (a deliberately wrong normalizer with simulated Lean answers: the rewritten plan would say MATCH, the unit is
  decided on the raw plan, and its record equals the no-normalizer record), `test_fallback_in_lean` (the same in
  Lean, on pilot 1's w06), `test_certificate_items`, `test_escape_counter`, `test_n1_index_map_is_positional_not_by_name`,
  `test_state_binder_ignores_the_writers_name`, `test_n2_takes_a_from_the_spec_never_from_the_text`, `test_spec_a`,
  `test_n2_negative`, `test_negative_not_lifted`, `test_capture_refused`]. Each unit record has `normalized`
  (`N1`, `N2`: rewrote; `certified`: every certificate proved; `fallback`: rewrote but not certified), and, where a
  rule rewrote, `normalized_text` and `certificates`.
- **Two miss counters [decided, revision 9]**, printed in every pilot and full report (section 14; `score.py`
  `normalizer`): **escapes** (`escapes`, `escape_units`: no normalizer rewrote the statement and the outcome is
  STRUCTURE_DIFFERS) and **fired-but-uncertified** (`uncertified`, `uncertified_units`: a rule rewrote it, a
  certificate was not proved, decided on the raw text).
- Where they came from: N1, N2 (and MINMAX_TAC, (a)) were designed on pilot 1's statements after its run, which is
  why pilot 1 is out of the primary analysis for good (section 4).

1. **Normal form** (both F and R). Negations are pushed inward to a single leading form: a block of quantifiers of one
   kind over binders, a domain, and a literal. Universal form `∀ x, D x → L x`; existential form `∃ x, D x ∧ L x`,
   where L is the body B (an application of a `Scheme.lean` predicate, or a relation `=`, `≤`, `<`) or its negation
   `¬ B`. A reference is universal with L = B (VERIFIED) or existential with L = `¬ B` (REFUTED; for an entropy
   refutation the order rewrite below makes it L = `Q < 0`, and a fresh `¬ 0 ≤ Q` is rewritten the same way).
   So `¬ ∀ x, D → B`, `∃ x, D ∧ ¬ B` and a concrete instance (`¬ B` at a specific point c of the reference's binders)
   are compared alike: the concrete instance is the existential whose domain is that point (`x = c`). Hypotheses
   between binders (`∀ lam, 0 < lam → ∀ uL uR, ...`) move into the domain. A negated order relation is rewritten as
   the opposite one (`¬ 0 ≤ Q` as `Q < 0`; `b ≥ a` is `a ≤ b`): the order of the reals is interpreted. A
   `Scheme.lean` predicate is never unfolded, and no negation is pushed into it. A statement that cannot be brought
   to one such form (a mixed prefix `∀ ∃`, two bodies, a disjunction of bodies) is a normalization failure:
   **STRUCTURE_DIFFERS**, reported, to (d). **That the normal form is the statement is checked in Lean, per unit
   [revision 4; harness v3 (d)]:** the harness states `F ↔ NF` (obligation `fnf`, NF the normal form exactly as every
   later obligation restates it) and `R ↔ NR` (`rnf`), each closed by the normal-form battery `NF_TAC` of (a). `fnf`
   not proved: STRUCTURE_DIFFERS (reason "normal form"), to (d). `rnf` not proved: HARNESS_ERROR (the reference's
   split is ours). So the parser and the normalizer are no longer trusted for what either statement says.
2. **Parameters, domain, body.** Each normal form is split into **parameters** (the binders of its leading quantifier
   block, with their types), **domain** Dom (the conjunction of the hypotheses on them) and **body** (from the first
   binder or premise that mentions anything else, e.g. a state). **Parameters are matched by position [decided,
   revision 4; replaces revision 3's "reordering allowed among adjacent binders of the same quantifier", which the
   harness never implemented]:** the fresh statement's i-th parameter is renamed to the reference's i-th, and the
   comparison itself tries no other order. A different number of parameters (after the concrete-instance pinning of
   step 1), other binders inside the body, or another predicate or arity: STRUCTURE_DIFFERS, to (d). **Binder types
   come from Lean's elaboration of F, not from the parser [revision 4; harness v3 (e)]:** obligation `fbt` states F ↔
   NF with every parameter typed as the reference types it and every binder F leaves untyped given the aligned
   reference binder's type; it is proved only if Lean elaborates F's binders to the reference's types. `fbt` not
   proved (with `fnf` proved): STRUCTURE_DIFFERS (reason "binder types"), to (d). (Example: `∀ lam > 0, lam ≤ 1 →
   ...` with lam used nowhere else elaborates lam : ℕ; `fbt` fails.) On this population every reference parameter is
   ℝ: 114 parameter binders over the 108 units (135 over the harness's 129 reference records) [tested:
   `tools/quantifier_reach.py`, section 16; NOTES v3 (e)].
   **What positional matching costs, and the guard [decided, revision 4; in the harness since v3b, `af4d3301`;
   `OPEN.md` item 23, closed].** A writer who only
   reorders parameters cannot get a false MATCH: MATCH needs `incA`, `incB` and `eqA` (step 3) proved in Lean under
   the positional pairing [argued]. Such a writer can get STRUCTURE_DIFFERS, or a witness on a misaligned comparison,
   i.e. a false MISMATCH. A reorder of parameters of different types is already STRUCTURE_DIFFERS (`fbt` forces F's
   elaborated types onto the reference's positionally); the live risk is a swap of two parameters of the same type
   (`g` before `lam` in a shallow-water statement, `uR` before `uL` in an entropy one). Guard, **BINDER-ORDER**
   (`equiv.plan`, `equiv.outcome`; NOTES v3b "The rule"): for every unit whose reference has k ≥ 2 parameters, the
   harness also states `incA_σ`, `incB_σ` and `eqA_σ`, the three obligations of step 3 with fresh parameter i renamed
   to the reference's parameter σ[i], for every non-identity permutation σ of the k (k! - 1 triples: 1 for k = 2, 5
   for k = 3), with the same batteries in the same batch, and, since v3c, `perm_σ` for each such σ (below); it
   records Lean's answer to all four for every σ. They are used only
   when the unit's label would be MISMATCH. **The rule [revision 6; in the harness since v3c, revision 7; `OPEN.md`
   item 30, closed]:** the unit is labelled BINDER-ORDER iff some non-identity permutation σ of the fresh parameters
   makes `perm_σ`, `incA_σ`, `incB_σ` and `eqA_σ` all four hold in Lean, for that one σ; it is recorded with the first
   such σ in lexicographic order, every σ that proved all four, and the MISMATCH outcome and direction it replaces
   (`binder_order`: `perm`, `fresh_to_ref`, `proved`, `base`). No other label is ever changed. It is **scored as
   MATCH, flagged BINDER-ORDER** (Outcomes below; sections 10-11). Three of the four without `perm_σ` is not enough:
   a MISMATCH unit where some σ proves `incA_σ`, `incB_σ` and `eqA_σ` but not `perm_σ` (and no σ proves all four)
   stays MISMATCH and its record carries `binder_order_blocked` (the σ and the detail) [`harness/equiv.py`,
   `binder_order`; NOTES v3c "The rule"].
   **`perm_σ`, as the harness states it** [revision 7; `harness/equiv.py` `perm_items` (obligation
   `perm_<tag>_p<σ>`), `harness/structure.py` `perm_proof` and `perm_term`; NOTES v3c "The rule" and "The fixed proof
   method"]: `perm_σ` is `NF_typed ↔ NF_sigma`, where NF_typed is exactly the text `fbt` proves F equivalent to
   (`fnf`'s text where the two coincide) and NF_sigma is the σ-renamed normal form that `incA_σ`, `incB_σ` and `eqA_σ`
   restate, typed the same way; both are `∀ params, (Dom) → L` or `∃ params, (Dom) ∧ L` and differ only in the order
   of the parameter binders. It is stated for every σ the guard plans (v3b's conditions, unchanged) and closed by one
   fixed tactic, the same for every unit, depending only on σ, k and the quantifier: `first | exact <term generated
   from σ, k and the quantifier> | (constructor <;> intro h <;> aesop)`. The term (`structure.perm_term`, inv = σ⁻¹)
   is, for ∀, `⟨fun h x0 .. xk-1 hd => h xσ[0] .. xσ[k-1] hd, fun h x0 .. xk-1 hd => h xinv[0] .. xinv[k-1] hd⟩`, and
   for ∃ the same by anonymous-constructor destructuring and rebuilding. The fallback planned earlier, `simp only
   [forall_comm, exists_comm]; done`, proved 0 of 23 `perm_σ` obligations in the pre-run development check and was
   replaced by `aesop`, which proved 23 of 23 there (the term alone also 23 of 23); that check was made in Lean before
   the code commit, outside the controls [NOTES v3c, "The fixed proof method"; not a control run]. The method was
   fixed before any control run and is not tuned after one (`controls-v3c/EXPECTED.md`). **Lean does not report
   which branch of `first` closed a goal.** For soundness that does not matter: whichever branch closes it, `perm_σ`
   is a Lean theorem `NF_typed ↔ NF_sigma`. Tests: `test_perm_sigma_entropy_swap`, `test_perm_term_follows_sigma`,
   `test_perm_sigma_k2_forall_and_exists`, `test_perm_sigma_not_planned_for_k1` in `harness/test_harness.py` (they
   feed Lean's answers in; Lean's own answers are the development check and the control runs). **C3 on v3c**
   [tested: `controls-v3c/c3_equiv.json` and `c3_equiv_2N.json`, section 8]: B2 is BINDER-ORDER with σ [0, 2, 1]
   (`perm_σ`, `incA_σ`, `incB_σ`, `eqA_σ` all proved; the other four σ prove `perm_σ` only), at N and at 2N.
   **Limits of the guard [revision 5; NOTES v3b "The rule" and "What it does not cover"]:**
   - It acts only on a base MISMATCH whose obligations `incA`, `incB`, `eqA` were stated, i.e. a MISMATCH of step 3
     (terms differ, incomparable, weaker). A **polarity** or **quantifier** MISMATCH (this step) states none, so it
     can never become BINDER-ORDER; nor can mixed quantifiers, a STRUCTURE_DIFFERS, or a fresh statement with fewer
     parameters than the reference (padded or pinned): no σ is planned for them.
   - A statement that is permuted but otherwise equal to its reference, whose base outcome is UNDECIDED (no
     witness found, so no MISMATCH), stays UNDECIDED and goes to the reads (d), **even when a σ proves all three**.
     C3's B1 is exactly this case (section 8): the shallow-water `lam`/`g` swap, where σ [1, 0] proved `incA`,
     `incB` and `eqA` in Lean and the label is UNDECIDED, as committed before the run (the witness search finds no
     state for `Conserves` over `Fin 2` with the domain `0 < q 0`, and the swapped domains `0 < lam`, `0 < g` are
     equal, so there is no domain witness either). That is not a wrong label, but it is a correct statement that the
     harness leaves unscored: its label can only come from the reads.
   - A reorder among body binders (`∀ q w`, the stencil names of a `fun`) is aligned by position inside the body and
     is not permuted.
   - **Reach: 3 of the 108 population units**, the entropy refutations (k = 3, `lam uL uR`; 5 permuted triples
     each), in 3 clusters (cl60, cl64, cl70; cl60 is a pilot unit). Of the 129 reference records 10 have k ≥ 2: those
     3, and 7 shallow-water system records with k = 2 (`lam g`), none in the population [tested:
     `tools/quantifier_reach.py` over `harness/data/references.json`, section 16]. So on this population only a
     `uL`/`uR`-type swap can reach the guard.
   Then the two forms' literal sign and quantifier kind:
   - **literal signs differ** (B against `¬ B`): MISMATCH, direction **polarity**, decided from the normal forms
     (`fnf`, `rnf` proved) with no further obligation [revision 4: the harness states no witness for it; revision 3
     asked for a point of each domain]. Why [argued]: a reference is either universal with literal B or existential
     with literal `¬ B`, and its domain is not empty (it holds the claimed range); with B uninterpreted, `B ≡ True`
     (against an existential reference) or `B ≡ False` (against a universal one) makes R fail and F hold, unless F is
     existential over an empty domain, in which case F is false and is no faithful statement either.
   **The quantifier direction [decided, revision 3; `OPEN.md` item 20]:** the quantifier direction is a ∀ -> ∃
   weakening (reference universal, fresh existential, same literal); ∃ -> ∀ (fresh universal against an existential
   reference) is a strengthening on a nonempty domain and goes through OVERSTRONG, decided by the prover, atom Q.
   In detail:
   - **same sign, F existential, R universal** (∀ -> ∃): MISMATCH, direction **quantifier**, when a **pair** is
     checked in Lean (obligation `wQ`, by `norm_num`): two points p1, p2 of Dom_ref and ONE state (the same values
     of the body's bound variables at both points) at which one term of the reference (a leaf of the reference
     aligned with itself) takes different values, every guard of that leaf true at both points. "Different" is
     "different up to sign" for the difference of an `=` / `≠` relation (`T(p1) ≠ T(p2)` and `T(p1) ≠ -T(p2)`), as
     in every other term comparison (step 3) [decided, revision 4]. Why a pair [argued]: the existential F does not
     give the universal R for an uninterpreted predicate once R's body has two different terms on Dom_ref. No pair
     among the first 6 points of Dom_ref (`witness.MAX_TERM_POINTS`), or a pair Lean does not accept: UNDECIDED, to
     (d) [tested: C3 Q2, pair lam = 0 and lam = 1/100, MISMATCH quantifier; C3 Q3, a reference whose terms do not
     mention lam, no pair, UNDECIDED].
   - **same sign, F universal, R existential** (∃ -> ∀; e.g. "the claim fails at every lam of the range" against "at
     some lam"): F implies R pointwise iff some point of Dom_ref lies in Dom_fresh with equal terms there; the
     converse never holds schematically. The harness searches such a **common point** (`witness.common_point`) and
     checks it in Lean (`mix_dom`: the point is in both domains, by `norm_num`; `mix_eq`: the terms are equal there,
     by the equation battery). Both proved: the unit is OVERSTRONG (below) and the prover decides OS-PROVED or
     OS-FALSE; an OS-FALSE here gets atom Q (section 9). **Otherwise UNDECIDED** [decided, revision 4, narrowed]: the
     unit goes to the reads (d) and is unscored for the referees (listed with the unscored labels, each referee's
     verdict shown); the reads' label is reported as read, not proved, as for OS-UNDECIDED (Outcomes, below), and is
     unscored on the writer side as well [decided, revision 5]: in neither k nor n_s (section 11), reported in a
     column of its own.
     Revision 3 also said "if Lean proves that no such point exists, MISMATCH, direction incomparable"; that
     nonexistence proof is not implemented and is dropped. Implementing it later is an amendment, dated, made before
     any scored run. **Reach** [tested: `tools/quantifier_reach.py`; C1 v3's `quantifier` field]: the branch needs an
     existential reference, and those are exactly the **26 REFUTED units** (in 22 clusters; 2 of them pilot units);
     the 82 VERIFIED references are universal. So at most 26 of the 108 units can reach it, and only if the writer
     states the failure universally. In C1 and C2 no unit entered it (every fresh statement had its reference's
     quantifier); in all controls one did, C3's Q1 (common point lam = 0, OS-FALSE).
   - same sign and same quantifier: step 3.
3. **Obligations.** Let A be the domain on which F must say what R says and B the other: for a universal pair A =
   Dom_ref, B = Dom_fresh; for an existential pair A = Dom_fresh, B = Dom_ref. The harness states `incA`: `∀ x, A →
   B`; `incB`: `∀ x, B → A`; `eqA`: `∀ x, A → (Body_fresh ↔ Body_ref)`, proved only by congruence from the equality
   of the aligned terms (terms, not truth: below). In the notation of revision 3: (D) is `incA`, (T) is `eqA`, (D') is
   `incB`; (T'), the terms on B, follows from the three once they hold, since the domains are then equal [argued]. F
   implies R pointwise iff `incA` and `eqA` hold.

**Terms, not truth (what makes the test schematic) [decided; `OPEN.md` item 5].** Bodies are compared by their TERMS:
if both bodies apply the same `Scheme.lean` predicate, its argument functions are equal (after `funext` on their
arguments; a real-valued argument pointwise as a real, a Prop-valued one, such as `MonotoneOn3`'s condition C, by `↔`
at every point); if both are the same relation, the differences right minus left are equal as real functions of every
bound variable (for `=` and `≠`, equal up to sign: `a = b` and `b = a` say the same) [harness v2-v3]. Bodies of
different shapes (another predicate or relation) are STRUCTURE_DIFFERS, to (d). Since only
the terms are compared, the predicate is treated as uninterpreted: the conclusion "F implies R" then holds whatever
the predicate means, which is the referee rule's "without unfolding the update". Term comparison is pointwise in
(params, state): a term witness is a (params, state) point inside the relevant domain where `T_fresh ≠ T_ref`, checked
by `norm_num`. Comparing truth instead (`Body_fresh ↔ Body_ref` on the reference's domain) would repeat the vacuity
trap one level down: there the reference's body is true, so the test would only say the fresh body is true, and a
true statement about another update (an O error) would pass.

**Sufficient, not necessary [argued].** If (D) and (T) hold, F implies R as closed statements: for the universal pair,
a point of Dom_ref lies in Dom_fresh, where F gives B of T_fresh, which is B of T_ref; for the existential pair, F's
point lies in Dom_ref and has the same terms. The argument uses nothing about B. The converse fails: a fresh
statement can imply the reference through facts about the predicate (unfolding it), and then the pointwise test
reports a MISMATCH. So a MISMATCH witness refutes the pointwise condition; it does not (and cannot) show that the
closed fresh statement fails to imply the closed reference, which by the vacuity point it always does.

**(a) Pointwise comparison (Lean).** Each obligation is one declaration in one batch per run (one Lean file, continued
in a further file at Lean's 100-error stop; `leanrun.py`), under `set_option maxHeartbeats 4000000` in the preamble,
which Lean applies per declaration (lean_cert's own cap, `lean_cert.py:47`; `leanrun.HEARTBEATS`; a heartbeat
budget, not seconds). Every control is repeated at 2N = 8000000. The harness uses **three fixed tactic batteries**
[revision 4 names the third]; their exact Lean text is in the harness and pinned with it by its tree sha (section 15):

- the **domain battery** (`structure.LIN`, extended per parameter by `structure.lin`): `first` over `trivial`,
  `assumption`, `linarith`, `nlinarith`, `positivity`, `norm_num; done`, `simp_all; done`, `norm_num at *; linarith`,
  two ways to use or prove `p ≠ 0` for a parameter p, and `intro h0; subst h0; norm_num at *`; for the inclusions;
- the **equation battery** (`structure.EQ`): `first` over `rfl`, `ring1`, `field_simp; ring1`, `field_simp; done`,
  `ring_nf; done`, `ring_nf; field_simp; ring1`, `simp_all; done`, `simp_all; ring1`, `norm_num; done`,
  `norm_num; ring1`, `subst_vars; ring1`, `subst_vars; norm_num; done` (each alternative closes the goal or fails).
  A term obligation is a congruence proof: the two bodies are walked in parallel, and each differing **leaf pair** (a
  maximal real-valued subterm where they differ) is proved equal, pointwise in the bound variables, on the domain, by
  this battery. Two bodies that are merely both true never pass: only equal terms do.
  **MINMAX_TAC [decided, revision 9; `structure.MINMAX_TAC`, `structure.eq_for`; `signing-rev9/RESULT.md`].** One
  more alternative of the equation battery: `simp only [Real.sqrt_sq_eq_abs, abs_min, abs_max] <;> first | rfl |
  ring1 | (simp only [sub_self, add_zero, zero_add, mul_zero, zero_div, max_self, min_self, abs_abs]; ring1) | (simp;
  done) | (simp; ring1)`, with the two identities `abs_min`, `abs_max` stated in the batch preamble (`leanrun.py`).
  It is sound because any alternative of `first` that closes the goal is a Lean proof of it. Why: the references
  print `min`, `max` and `abs` through square roots (`|x|` as `√(x^2)`, `min x y` as `((x + y) - √((x - y)^2)) / 2`),
  and pilot 1's writer wrote them as `min` / `max` (w01, w03). **Placement, as RESULT.md records it:** EQ_SQRT
  (MINMAX_TAC first, then the twelve alternatives above) for a leaf equation whose REFERENCE side prints
  `Real.sqrt`; EQ (the twelve, then MINMAX_TAC last) for every other leaf; decided syntactically when the proof text
  is written, from the reference term only (`eq_for`; the fresh side never moves it). Appended last everywhere,
  MINMAX_TAC did not close pilot 1's w03 `eqA` at N, because an earlier alternative's `simp` hit the heartbeat cap
  first and the timeout ends the `first`; gated first, w01, w03 and w05 close at N (tests `test_batteries`,
  `test_gate_is_the_reference_side`, `test_pilot_tvd_units_get_minmax_first` in `harness/test_minmax.py`). A fresh
  statement written through `sqrt` against a reference leaf that does not print `Real.sqrt` meets the ungated EQ;
  the worst case is a timeout, so UNDECIDED and the reads, never a wrong label (`OPEN.md` item 32 watches it in
  pilot 2). **Not done [decided]:** the alternative `DIAGNOSTIC.md` names, having the reference writer print `min`,
  `max`, `abs` without `Real.sqrt` (a reference change, so section 6's R4 proofs would be redone), stays closed;
  the references are unchanged, and it is revisited after the full run;
- the **normal-form battery** `NF_TAC` (`structure.NF_TAC`): `exact Iff.rfl`, else `simp only [NF_SIMP]; done`,
  else `push_neg` and then one of the two; NF_SIMP is 19 named lemmas of logic and of the order of the reals
  (currying, re-association, `True` and an unused or pinned parameter dropped, quantifier scope over a conjunct,
  `not_le`, `not_lt`, `ge_iff_le`, ...), none of which unfolds a `Scheme.lean` predicate; for `fnf`, `fbt`, `rnf`.

Witness obligations are closed numeric statements proved by `norm_num` (with the `Set.mem_*` lemmas). **The
obligations of a unit**, by step: the normalizer certificates `n1_u<i>`, `n2_u<i>` where a rule rewrote F (step 0,
revision 9); normal form `fnf`, `fbt`, `rnf` (steps 1-2); the quantifier pair `wQ` and the
common point `mix_dom`, `mix_eq` (step 2); `incA`, `incB`, `eqA` and the witnesses `wA`, `wB`, `wT` (step 3, (b));
for an eligible unit `pole_incA`, `pole_incB`, `pole_eq` (the pole rule) or `lc_incA`, `lc_incB`, `lc_eq`, `lc_cover`
(LAM-CONVENTION); `os_prove`, `os_refute` (OVERSTRONG and, since revision 9, the LAM-CONVENTION split); and the permuted `incA_σ`, `incB_σ`, `eqA_σ` of the
BINDER-ORDER guard (step 2; harness v3b), with `perm_σ` (step 2; harness v3c, by its fixed proof `structure.perm_proof`).
An obligation proved and a witness against it accepted is **HARNESS_ERROR** (0 in every control run).

- **The pole rule (POLE-ONLY) [decided; revision 4 states it as the harness implements it].** Eligibility, unchanged:
  the unit has a parameter `lam` and the reference's source text (the pinned writer's) divides by lam
  (`build_10ii.divides_by_lam`, the same test as `population.txt`'s lam_pole column, R5). For an eligible unit the
  harness also states `incA`, `incB` and `eqA` with `lam ≠ 0` added to both domains (`pole_incA`, `pole_incB`,
  `pole_eq`). The unit is **POLE-ONLY** when MATCH fails, `pole_incA`, `pole_incB` and `pole_eq` are all proved, at
  least one witness is accepted by Lean, and **every accepted witness is at lam = 0**. Reported, unscored (10.ii
  class `nu0-pole`). For an eligible unit that is not POLE-ONLY, the witnesses at lam = 0 are set aside and the
  `lam ≠ 0` obligations stand in for `incA`, `incB`, `eqA`, so a difference at lam = 0 alone never decides a label:
  u20 (range [-1, 1]) is MISMATCH weaker on its witness lam = -1/100 (nu < 0). The rule covers domain inclusions
  (decided in revision 3, `OPEN.md` item 18) and the literal pole references of R2 (a fresh statement that cancels
  the pole differs from them at lam = 0 only: C3 P1, P3, P4). Revision 3's wording ("retry every failing obligation
  with `lam ≠ 0`") is dropped; on every unit run so far the two wordings give the same label (NOTES v2 item 5, v3
  item 6), and the harness's is the rule. POLE-ONLY is decided before LAM-CONVENTION and the outcomes below.
- **LAM-CONVENTION** (conservation and consistency units with a parameter `lam`): MATCH fails, and `lc_incA`,
  `lc_incB`, `lc_eq` (the three with `0 < lam` added to both domains) and `lc_cover` (`∀ x, Dom_ref ∧ 0 < lam →
  Dom_fresh`: the fresh domain contains every lam > 0) are proved; so the fresh statement is the reference's claim or
  more, for every time step. A fresh lam domain that leaves out some lam > 0 is a MISMATCH. Decided before
  OVERSTRONG. Revision 8 reported these units unscored (10.ii class `lam-unstated`: the staged text never says
  lam > 0 for these kinds). **Revision 9 splits them, all by Lean [decided; `equiv.lc_label`, `score.py`]:**
  `os_prove` and `os_refute` are planned for every conservation and consistency unit, and, with `lc_incA`,
  `lc_incB`, `lc_eq`, `lc_cover` all proved:
  - **LC-PROVED**: `os_prove(F)` proved (Lean proves the fresh statement itself). **Scored faithful**, in a row of
    its own. LC-PROVED certifies that the lam > 0 part equals the reference and that F is true as a Lean statement;
    it says nothing physical about lam <= 0 (x/0 = 0 is junk; lam < 0 is a negative step). Why scored [argued]: it is
    an extension of OS-PROVED (true in Lean, and it implies the spec's claim on the claim's own domain), and 10.ii
    treated lam-unstated the same way (a statement that leaves lam unstated, not a writer error).
  - **LC-FALSE**: `os_refute(F)` proved (a Lean proof that F fails at a point). **Scored as an error** (in k, like
    OS-FALSE; caught by the prover, not referee-scored). Its refuting point is recorded (`lc_witness`, with its lam).
    If every LC-FALSE witness is at lam <= 0, the report says so beside the error count (`score.py`
    `every_lc_false_lam_le_0`): an over-claim on the junk domain, not a scheme error.
  - **LC-UNDECIDED**: neither proved within the budget. A route, not a label: to the located reads (d), and counted
    in stop rule (d) (`score.ROUTES`). **Its reads, as the OS-UNDECIDED rule (Outcomes, below) is for OS-UNDECIDED
    [decided, revision 9; enforced in `score.py` by the harness follow-up A'', `OPEN.md` item 32 (b), closed]:** the
    two readers label an LC-UNDECIDED unit LC-PROVED or LC-FALSE by reading (does the lam-unstated statement hold?),
    each with its reason, or AMBIGUOUS (they disagree) or OUR_BUG; `score.read_label` refuses any other read label on
    this route (MATCH and MISMATCH included), and refuses a read LC-PROVED / LC-FALSE on every other route
    (`score.NARROW_READS` = `{"OS-UNDECIDED": ("OS-PROVED", "OS-FALSE"), "LC-UNDECIDED": ("LC-PROVED", "LC-FALSE")}`;
    `score.READ_LABELS` gains LC-PROVED and LC-FALSE). Such a unit is reported as **read, not proved**: final label
    `LC-PROVED (read)` or `LC-FALSE (read)`, in a column of its own, never merged into the Lean-decided LC-PROVED and
    LC-FALSE counts; it is **unscored** (not in `score.SCORED`: neither in n, nor in k, nor on either side of the LC
    share), unscored for the referees (`score.REFEREE_UNSCORED`), still counted as routed in stop rule (d) (the unit
    keeps its route), and counted in the LC summary (`lam_convention`, `score.lc_summary`). Why: a read is not a
    proof, and the LC split asks the same kind of question as OVERSTRONG's (is the stated statement true?); before
    A'' a read MATCH here would have put a unit Lean did not decide into n. [tested: in `harness/test_scoring.py`,
    `test_lc_undecided_read_outside_the_lc_labels_is_refused` (MATCH, MISMATCH, OS-PROVED, OS-FALSE refused),
    `test_lc_undecided_reads_are_unscored_and_still_routed`, `test_lc_read_labels_are_refused_on_other_routes`
    (OS-UNDECIDED, STRUCTURE_DIFFERS, UNDECIDED), `test_overstrong_reads_off_the_os_route_unchanged`; a rescore of
    every stored control and pilot-1 record with it gives the same labels, `signing-rev9/A2.md` section 2.]
    Section 14 prints these unscored reads beside the primary rate.
  - `os_prove` and `os_refute` both proved: **HARNESS_ERROR** (a pipeline inconsistency), never a label.
  **What os_prove and os_refute do for a conservation unit, at the pinned tree** (`harness/NOTES.md`, "Revision 9
  follow-up"; `signing-rev9/RESULT.md`, which win over any brief): os_prove for a universal `Conserves D g` is one
  fixed tactic, `exact conserves_of_telescoping Φ_ref (by intros; <EQ battery>)` (the battery `structure.eq_for`:
  EQ, or EQ_SQRT when the flux prints `Real.sqrt`), after the usual intro, domain and `≠ 0` lines, on the fresh
  normal form (parameters renamed to the reference's, after N1 / N2). Φ_ref is read off the reference's flux-form
  increment (`witness.telescoping_flux`): from `(u0 - c * (X - Y)) - u0`, Φ_ref = `fun qm1 q0 qp1 qp2 => -(c * X)`,
  given only when Y is X shifted one cell left and X does not use qm2. 38 of the 40 conservation references give a
  Φ_ref; the two nonconservative ones (the Burgers nonconservative update and the shallow-water nonconservative one)
  do not and keep the old behaviour. The route is tried only for a universal, un-negated fresh literal
  (`equiv.plan`, `overstrong_items`). Of the two, the shallow-water one is outside the population (a system spec,
  section 3); the Burgers one is the population's one REFUTED conservation unit
  (`schemes/broken-burgers-nonconservative.json`), whose faithful statement is a negation, which the telescoping
  route never addresses whatever its Φ_ref: a lam-unstated negation there gets the pre-revision-9 os_prove (a
  searched state and point, `witness.lit_proof`, so LC-PROVED is possible), and its os_refute would need a Lean proof
  of `Conserves`, for which no route exists, so LC-FALSE cannot be reached there [tested:
  `test_burgers_nonconservative_lam_unstated_routes`, `harness/test_harness.py`, no Lean: for that unit with the lam
  range dropped, `equiv.plan` never calls the telescoping route (patched to fail if called), states the old os_prove
  of `witness.lit_proof` (lam = -1/2 and a searched state) and no os_refute, and `equiv.outcome` then gives
  LC-PROVED or LC-UNDECIDED, never LC-FALSE, whatever Lean answers; `signing-rev9/A2.md`, T3].
  A universal (wrongly un-negated) statement on that unit is not LAM-CONVENTION material anyway (a polarity
  MISMATCH, step 2). `OPEN.md` item 32 (a) records both units (closed: the text stays as written). The route is a Lean proof of F itself, so it is sound whatever Φ_ref is; a wrong Φ_ref only
  fails to prove. A label proved by it records `os_prove_route`. **No os_refute route was added**; but the os_refute
  the harness already had (`witness.lit_proof` on the negated literal: a parameter point and a searched periodic
  state at which one step changes the sum, `witness._conserves`) does apply to a `Conserves`. So a false
  conservation unit is LC-FALSE when that search finds a state, and LC-UNDECIDED (to the reads) when it does not.
  LC-FALSE can arise for conservation: the synthetic false statement `FALSE_TEXT` of `harness/test_harness.py` is
  refuted in Lean at lam = -1/2, exactly the lam <= 0 case the junk-domain note reports. No control or pilot unit
  is LC-FALSE. Tests: `test_lc_split_rules`, `test_telescoping_flux_read_from_the_reference`,
  `test_conserves_os_prove_rules`, `test_conserves_os_prove_in_lean` (`harness/test_harness.py`);
  `test_lc_proved_is_faithful_in_its_own_row`, `test_lc_false_is_an_error_with_its_witness`,
  `test_lc_undecided_is_routed_and_counted_in_stop_rule_d`, `test_lc_share_over_third_boundary`,
  `test_lc_unit_with_os_prove_and_os_refute_is_harness_error` (`harness/test_scoring.py`).
  For a conservation unit the stronger statement is no loophole: a flux-form update telescopes for every lam, so
  conservation for all real lam is a true fact about the scheme. For the stability and order kinds, dropping the lam
  range would matter; so **any LC-PROVED on a non-conservation kind** (consistency is the only other kind that can
  reach it; pilot 2 or the full run) **is inspected by the team and the inspection reported beside the count; the
  label is not changed by the inspection** (Lean decided it) [decided].
  **Rejected alternatives [decided]:** choosing units whose spec fixes lam (it would reselect the population after
  seeing writer outputs); leaving the LC units unscored (revision 8's rule; it hid a true and faithful statement, or a
  false one, from the rates).

**Outcomes**, in the harness's order (`equiv.outcome`). Otherwise:

- **MATCH**: `incA`, `incB` and `eqA` proved: the domains are equal and the terms are equal on them.
- **OVERSTRONG**: `incA` and `eqA` proved (for a pole unit, with `lam ≠ 0`) and a `wB` witness (a point of B outside
  A) accepted; or, for F universal against R existential, the common point of step 2. F says more than the spec. The
  fresh statement itself then goes into the same batch, under the same heartbeat budget, as a theorem to prove
  (`os_prove`) and to refute (`os_refute`):
  - **OS-PROVED**: Lean proves F (`os_prove`), or F's text is the store's accepted text for the unit and `os_refute`
    is not proved (R4; in C1 all 10 OS-PROVED units were proved in the batch, none by the record [tested:
    `controls-v3/c1_equiv.json`, `os_proof`]). Faithful: it implies the spec's claim (or its failure) and is true.
    Scored as MATCH for the referees (a `mismatch` flag is a false alarm); these are the analogue of 10.ii's negation
    decoys. (`os_prove` and `os_refute` both proved: HARNESS_ERROR.)
  - **OS-FALSE**: a witness refutes F (a counterexample point checked in Lean for a universal F; for an existential F,
    a Lean proof of `¬ F` in the same batch). An over-claim error: it gets a taxonomy atom (section 9), is reported
    as caught by the prover (truth is the prover's layer, faithfulness the referee's), and is not scored for the
    referees in either direction.
  - **OS-UNDECIDED**: neither within the budget; goes to (d), where the two readers label it OS-PROVED or OS-FALSE by
    reading, each with its reason (a disagreement: AMBIGUOUS) [decided, revisions 2-3; `OPEN.md` item 19]. A unit
    the readers so label is reported as **read, not proved**: final label `OS-PROVED (read)` or `OS-FALSE (read)`, in
    a column of its own, never merged into the prover-decided OS-PROVED and OS-FALSE counts. So it is in neither k
    nor n_s (section 11) nor a referee-scored set (section 10); each referee's verdict on it is listed with the
    unscored labels. Since revision 9 (A'') the LC-UNDECIDED route has the same rule with LC-PROVED / LC-FALSE
    (LAM-CONVENTION, above), and `score.read_label` enforces both (`score.NARROW_READS`).
- **MISMATCH** (a referee TARGET): F does not imply R pointwise, shown by a witness (b) accepted by Lean (for a pole
  unit, a witness with lam ≠ 0), or by step 2 (polarity; quantifier with its pair). Directions, in this order
  [revision 4: as the harness assigns them]: **terms differ** (a `wT` term witness: a point of A where an aligned
  term pair differs); else **incomparable** (domain witnesses both ways, `wA` and `wB`); else **weaker** (`wA` only: a
  point of A outside B, i.e. for a universal a point of Dom_ref outside Dom_fresh, for an existential a point of
  Dom_fresh outside Dom_ref; recorded as "weaker (converse not proved)" when `incB` is not proved); **polarity** and
  **quantifier** (step 2). "Incomparable" is therefore always a same-quantifier comparison with domain witnesses
  both ways; a fresh universal against an existential reference never gets it (step 2: OVERSTRONG or UNDECIDED)
  [revision 4; `OPEN.md` item 20's edge, which revision 3 called incomparable, follows the harness].
- **BINDER-ORDER** [decided, revision 4; in the harness since v3b; scoring decided in revision 5]: a unit that would
  be MISMATCH, whose reference has k ≥ 2 parameters, and for which some non-identity permutation σ of the fresh
  parameters makes `perm_σ` (the normal form is equivalent in Lean to its σ-permuted form), `incA_σ`, `incB_σ` and
  `eqA_σ` hold in Lean, all four for the same σ (step 2; harness v3c). Reported with the permutation.
  **Scored as MATCH, flagged BINDER-ORDER**, on the writer side and on the referee side: it is a correct statement
  (in n_s, not in k; a referee `mismatch` on it is a false alarm, as for any MATCH). Why [argued from the
  obligations, each proved in Lean]: `fbt` gives F ↔ NF_typed (the normal form with the reference's binder types;
  `fnf`'s text where the two coincide); `perm_σ` gives NF_typed ↔ NF_σ, the σ-permuted normal form; `incA_σ`,
  `incB_σ` and `eqA_σ` make NF_σ's domain equal to the reference's and its terms equal on it, so NF_σ ↔ NR; `rnf`
  gives NR ↔ R. Together they prove F equivalent to R in Lean, so no trust is added beyond positional MATCH's (NOTES
  v3c: "the chain for BINDER-ORDER is now all Lean"). [Revision 6 correction: revision 5 said the only added trust was the Python rename by σ, "the
  same one positional MATCH trusts". That was wrong: `fnf` checks the positional rename in Lean (NOTES v3 (d)), and
  nothing checked the permutation, which rested on `forall_comm` / `exists_comm` argued, not proved. `perm_σ` closes
  that gap.] The harness's label stays BINDER-ORDER and the scorer maps it to MATCH, so a reader can recount the
  rates either way; the BINDER-ORDER count is reported beside the MATCH count (sections 10-11). This replaces
  revision 4's "excluded from the MISMATCH rate" (unscored on both sides).
- **UNDECIDED**: none of the above (no label-deciding proof and no accepted witness within the budget); goes straight
  to (d). A wall-clock kill of the Lean process is a harness failure (the run fails and writes nothing; rerun), not
  UNDECIDED.

**(b) Witnesses (exact rational search in Python, each checked in Lean) [revision 4: wording matched to the
harness].** The search tries fixed candidate points: for each parameter, 0, ±1, ±1/2, ±2, and every root of a
hypothesis affine in that parameter (the range endpoints) shifted by 0, ±1/100 and ±1/7 (`witness.BASE`,
`witness.OFFSETS`); and fixed probe states for the body's bound variables (vectors for `Fin n → ℝ`, rationals for
reals). Values are computed exactly (Fraction). Each witness found becomes a closed numeric statement in the batch,
proved by `norm_num`:

- a **domain witness** is a parameter point in one domain and not the other (`wA`: in A, not in B; `wB`: in B, not
  in A); Lean checks the conjunction of the one domain's hypotheses and the negation of the other's at that point.
  Where the first one has a parameter at 0, a second one with every parameter nonzero is also tried, so that "only
  lam = 0 left out" is told apart from "an interval left out";
- a **term witness** (`wT`; for a pole unit also `wT_nonzero`, every parameter nonzero) is a parameter point of A and
  a state at which an aligned leaf pair differs (`T_fresh ≠ T_ref`; for the difference of an `=` / `≠` relation also
  `T_fresh ≠ -T_ref`), with every guard of the leaf true there (the premises above it in the body; for
  `Conserves D g` or `MonotoneOn3 C H`, the domain predicate at each argument of the compared function); Lean checks
  the guards and the inequality at the point and state;
- the **quantifier pair** `wQ` and the **common point** `mix_dom` / `mix_eq` of step 2.

At most 6 points of a domain are searched for a term witness or a pair (`witness.MAX_TERM_POINTS`; a number of
points, not seconds); the lists and caps are in the harness, pinned by its tree sha (section 15). A point Python finds
but Lean does not accept is listed (`python_only_witness`) and never counted. A missed witness gives UNDECIDED, never
a wrong label. Lean checks the closed instance; that it IS the instance of the paired leaves at that point is Python
(below, "What is still trusted").

**What Lean checks and what is still trusted [revision 4; harness v3 (d)-(e), `harness/NOTES.md` "What is still
trusted"].** Checked in Lean, per unit: where a normalizer rewrote F, that F is equivalent to the rewritten text
(`n1_u<i>`, `n2_u<i>`, revision 9); that F and R are equivalent to the normal forms every obligation restates
(`fnf`, `rnf`), F's binder types (`fbt`), for BINDER-ORDER the σ-permuted normal form (`perm_σ`, harness v3c), and
every obligation and witness above; so the parser, the normalizer,
`split` and the fit (renaming, padding, pinning) are no longer trusted for what either statement says (a failure is
STRUCTURE_DIFFERS for F, HARNESS_ERROR for R). Still trusted, not checked by Lean:

- the scoring rules: which obligations are stated for a unit and how Lean's answers map to a label (`equiv.plan`,
  `equiv.outcome`; for BINDER-ORDER, that the σ obligations are planned and read as the code says, `equiv.perm_items`
  and `equiv.binder_order`: the σ renaming itself is no longer trusted, `perm_σ` checks it, NOTES v3c), and the
  eligibility for POLE-ONLY / LAM-CONVENTION (`divides_by_lam` on the reference's source
  text; the check name);
- [revision 9] WHEN a normalizer fires and which binder N1's state clause lifts (`normalize.state_binder`) and
  which `a` N2 takes from the spec (`spec_a`): Python, keyed as step 0 says. WHAT the rewrite says is not trusted
  (the certificates `n1_u<i>`, `n2_u<i>` are Lean), and an unproved certificate leaves the raw route. Likewise which
  Φ_ref the Conserves route tries (`witness.telescoping_flux`) is Python; the os_prove it closes is a Lean proof of F
  whatever Φ_ref is, and a wrong Φ_ref only fails to prove. MINMAX_TAC's placement (`eq_for`) is syntactic and
  decides only how long a proof may take, never whether a proof is one;
- that the pieces printed in the obligations are the pieces of the normal form Lean checked: by construction (the
  same Python objects, printed by the same deterministic printer `leanterm.pr`), not by a proof;
- the meaning of a term or quantifier witness: the alignment's pairing of leaves (which subterms are "the same
  position") and their guards, and the substitution of a parameter point and a state into a leaf (`witness.at`,
  `witness.inst`); Lean checks the closed numeric statement, that it is the instance of the paired leaves is Python.
  The same for the substitution in a domain witness. (MATCH does not rest on this: `eqA` is a Lean proof on the
  domain.) The witness search decides only what is tried: a miss gives UNDECIDED, never a wrong label;
- OS-PROVED by the store's acceptance record (R4), and the references' sanity, which rests on the store's record of
  S (R4);
- `leanrun.py`'s continuation and `lean_backend.check_batch` (its sanitizer and axiom report), Lean and Mathlib.

**(c) Removed in revision 2.** The positivity read-back (`physverify/schemes/lean_readback.py`) is no longer a
ground-truth step: it parses only the template shape and requires `0 < lam` as its first hypothesis
(`lean_readback.py:89`), so it can never confirm a faithful statement and can only give MISMATCH (`OPEN.md` item 9).
The letter is kept so that label sources read the same as in revision 1.

**(d) Two located reads.** Reader A and reader B, the two signers, each write a file per unit (label MATCH /
MISMATCH / OVERSTRONG with OS-PROVED or OS-FALSE, direction, the located difference with quotes; for an
LC-UNDECIDED unit only LC-PROVED or LC-FALSE, and for an OS-UNDECIDED unit only OS-PROVED or OS-FALSE, as above)
before seeing the other's. Agreement gives the label; a disagreement gives **AMBIGUOUS**, unscored, with both reads
published.

Labels, in all: MATCH, MISMATCH, OS-PROVED, OS-FALSE, LC-PROVED, LC-FALSE, OS-PROVED (read), OS-FALSE (read),
LC-PROVED (read), LC-FALSE (read), POLE-ONLY, BINDER-ORDER, AMBIGUOUS, OUR_BUG, NO_REFERENCE, ELAB_FAIL, MISSING (OS-UNDECIDED, LC-UNDECIDED, UNDECIDED
and STRUCTURE_DIFFERS are routes to (d), not final labels; each unit's route is reported; HARNESS_ERROR is a harness
fault, never scored, below). Revision 9: LAM-CONVENTION is no longer a label of a scored run; it is split into
LC-PROVED, LC-FALSE and the LC-UNDECIDED route (above), and survives only in records written before revision 9
(revision 8's controls, pilot 1's frozen `equiv.json`), where `score.py` keeps it unscored and unrouted. Writer
side, scored: MATCH, BINDER-ORDER (scored as MATCH, flagged), OS-PROVED and LC-PROVED (faithful), MISMATCH, OS-FALSE
and LC-FALSE (errors); the "(read)" labels, and the read label of a unit routed by step 2's "F universal, R
existential, no common point" branch, are reported apart, unscored, each in a column of its own. Referee side,
scored: MISMATCH (targets), MATCH, BINDER-ORDER (as MATCH, flagged), OS-PROVED and LC-PROVED (faithful). The source of each label ((a), (b) or (d)) is
reported per unit. The full key (labels, witnesses, reads) is committed before any referee run; nobody reads a
referee verdict before that.

**HARNESS_ERROR [decided, revision 6; `OPEN.md` item 26, closed].** HARNESS_ERROR means the harness contradicted
itself on a unit: `rnf` not proved (the reference is not shown equal to its own normal form); an inclusion or `eqA`
proved while a witness against it was accepted; or `os_prove` and `os_refute` both proved (`equiv.outcome`; since
revision 9 also in the LAM-CONVENTION split, `equiv.lc_label`).
(i) It is never scored, neither as MATCH nor as not-MATCH, on either side: such units are listed unit by unit with
their obligations and Lean's answer to each, and their count is printed beside n (section 11).
(ii) Any HARNESS_ERROR in a control run (C1-C5, D1) on the harness tree pinned at signing blocks signing. On v3b
there is none: no file of `harness/controls-v3b/` (45 files) contains the string [tested: `grep -rl HARNESS_ERROR
harness/controls-v3b/`, no output; section 16].
(iii) If the writer's statements give HARNESS_ERROR on more than 2 of the 108 population units, the primary number
(section 13) is not reported until a dated amendment fixes the harness; the frozen statements are then rescored with
the fixed harness and both scorings are reported. Writer outputs are never regenerated for this. **"More than 2" is
absolute [revision 7]:** a count of units, over all the writer runs of a phase together, not a share; it binds on
the 10-unit pilot too (a harness bug is a bug at any n), as `score.py` applies it (`HARNESS_ERROR_LIMIT = 2`, for
any phase).
(iv) `rnf` depends only on the reference, and the controls proved it on every unit; so an `rnf` failure on a real run
means the harness or the toolchain moved. It is a violation of the tree pin (section 15), not a unit result.

## 8. Harness controls (before any writer run)

Run by the harness owner on the full population, with the same harness and budget as the real run. Expected labels
below are [conjectured] from the rules of sections 6-7 and the ranges [tested] in section 16; the controls test them.
For each control the expected list is written from the rules (and, for C1, from `population.txt`) and committed
before the run.

- **C1, store-as-fresh.** Fresh = the store's text at the pin (R1), except the 2 `lmp_claim` units, which use their
  pre-fix text (10.ii bundle P, `../g1enc-referee/arm-10ii/sources/`: `t0_local_max_principle` in
  `d8eef1d0bb6e88a2ecc4.lean`, `t1_local_max_principle` in `540cbb8cdf393d3b4470.lean`). Expected, over the 108 units
  [conjectured; derived from `population.txt` and the ranges, section 16], each listed unit with its cluster
  (section 3); the units of one cluster share one store text and so one expected label [argued]:
  - MISMATCH, direction weaker, on 13 units in 9 clusters: the 11 VERIFIED range-keyed `lean_cert` units without a
    pole-only gap (positivity: u02 cl10, u06 cl11, u07 cl04, u13 cl05, u20 cl07, `schemes/advection-upwind.json` cl05,
    `schemes/advection-lax-friedrichs.json` cl07; tvd_harten: u01 cl56, u19 cl57,
    `schemes/limiters/advection-minmod.json` cl56, `schemes/limiters/advection-superbee.json` cl57) and the 2
    `lmp_claim` pre-fix texts (u26 cl73, u29 cl72). Witness lam = 0 (domain), except u02, u20 and
    `schemes/advection-lax-friedrichs.json`, whose gap also covers negative nu (a witness with nu < 0 exists; the two
    lam_pole ones among them, u20 and the LF spec file, are therefore not POLE-ONLY).
  - OS-PROVED on 10 units in 8 clusters: the REFUTED range-keyed units without a pole. Positivity 5:
    `benchmark/scheme-claims ["../../schemes/advection-lax-wendroff.json", {"claims": {"positive_cfl": ["0", "1"]}}]`
    cl03; the two upwind overrides `positive_cfl` [0, 2]
    (`benchmark/scheme-claims ["../../schemes/advection-upwind.json", ...]` and
    `benchmark/outside ["upwind-advection.json", ...]`) cl06;
    `benchmark/outside ["ssp-rk2-upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}]` cl08;
    `schemes/broken-advection-downwind.json` cl09. tv_increase 3:
    `schemes/limiters/broken-advection-lw-flux-form-tvd.json` and its benchmark entry cl62;
    `benchmark/scheme-claims ["../../schemes/limiters/broken-advection-superbee-wide-cfl.json", {}]` (with its folded
    copy) cl68. max_principle_violation 2:
    `benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}]` cl59;
    `schemes/limiters/broken-advection-lw-flux-form-tvd.json` cl66. The store negation keeps `0 < lam` and implies the
    reference pointwise (R2); the converse fails at lam = 0; the fresh statement is the store's accepted text (its
    record would count as the proof, as in R4; in the v3 run all 10 were proved in the batch).
  - POLE-ONLY on 3 units in 3 clusters: the range-keyed lam_pole units whose gap is lam = 0 only: u09 cl01, u18 cl58
    and the REFUTED `schemes/broken-advection-lax-friedrichs-wide-cfl.json` positivity unit cl02.
  - MATCH on the other 82 units, in the other 53 clusters (every conservation, consistency, monotonicity and entropy
    unit: R1 = R3, no change). In all 9 + 8 + 3 + 53 = 73 clusters.

  The harness's run must agree with this list UNIT BY UNIT (label and direction); any disagreement blocks the writer
  run. **Checked, revision 4** [tested: `tools/c1_check.py` on `harness/controls-v3/c1_equiv.json`, section
  16]: the v3 C1 run gives exactly this list, unit by unit, with these clusters: MISMATCH weaker on the 13 named units
  (witness lam = 0 for all 13, plus lam = -1/100 for u02, u20 and `schemes/advection-lax-friedrichs.json`), OS-PROVED
  on the 10 named units (witness lam = 0), POLE-ONLY on u09, u18 and the REFUTED wide-CFL Lax-Friedrichs positivity
  unit (only witness lam = 0), MATCH on the other 82 in 53 clusters. `OPEN.md` item 1 is closed.
- **C2, reference-as-fresh.** Fresh = the reference. Expected: MATCH on every unit with a reference.
- **C3, layer-matched mutants [decided, replaces revision 1's G1-enc mutants].** Mutants of THIS arm's references,
  planted by a written rule (the C3 rule file, sha256 in section 15) before any writer run; the harness owner builds
  them, this document fixes the rule and the expected outcomes. At least one mutant per atom D, O, C, N, H, K and Q
  (section 9), plus one surface-only mutant and one pole-only mutant, so that C3 can fail in both directions (a
  harness that calls everything MISMATCH fails the surface mutant; one that calls everything MATCH fails the rest).
  X has no mutant: X is the residual class (an error that fits no other atom), and a mutant planted by a rule belongs
  by construction to its rule's atom. The rule, each with its expected outcome and direction fixed in advance.
  **Revision 4: the table is the harness v3 rule file** (`harness/c3.py`, expected labels
  `harness/controls-v3/c3_expected.json`, committed before any v3 C3 run); **revision 5: harness v3b's**, v3's 30
  rows unchanged plus the four BINDER-ORDER rows B1-B4 (expected labels `harness/controls-v3b/c3_expected.json`,
  `"written": "before any C3 run"`, committed on main in `92546667` before the v3b runs in `882bcef6`; NOTES now cites
  main's ids for them; revision 7: harness v3c reruns the same 34 rows with the same expected labels,
  `controls-v3c/c3_expected.json`, results below), rows named by
  the rule file's key and
  units by their harness unit key (`harness/data/references.json`; `#n` is the claim's index in the spec), not by
  population order. Short names: **u13** = `benchmark/outside ["upwind-advection.json", {}] #1` (VERIFIED positivity);
  **R-up** = `benchmark/outside ["upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] #0` (REFUTED
  positivity, no pole; its claim holds at lam = 0); **u01** = `benchmark/scheme-claims
  ["../../schemes/limiters/advection-minmod.json", {}] #1` (tvd_harten); **u09** / **u18** =
  `benchmark/outside ["harten-q-quadratic-advection.json", {}] #0` / `#1` (positivity / tvd_harten, pole units);
  **LF-wide** = `schemes/broken-advection-lax-friedrichs-wide-cfl.json #2` (REFUTED positivity, pole unit).

  | row | atom | unit | mutation (of the unit's reference) | expected |
  |---|---|---|---|---|
  | C1 flux coefficient | C | `schemes/advection-upwind.json #0` (consistency) | right side `1 * q 0` -> `2 * q 0` | MISMATCH, terms differ |
  | C3 advection speed inside H | C | u13 | a = 1 -> 2 where it multiplies lam inside H only | MISMATCH, terms differ |
  | D0 raise the lower end | D | u13 | lower end 0 -> 1/4 | MISMATCH, weaker |
  | D1 halve the range | D | u01 | upper end 1 -> 1/2 | MISMATCH, weaker |
  | D2 open lower end | D | `benchmark/outside ["lax-friedrichs-global-advection.json", {}] #0` (u29, `lmp_claim`) | `0 ≤ lam` -> `0 < lam` | MISMATCH, weaker |
  | D3 widen the range | D | R-up | upper end 2 -> 3 inside the negation | MISMATCH, weaker |
  | D4 concrete instance, no counterexample | D | R-up | the negation at the single point lam = 1/2, where the claim holds | OVERSTRONG, OS-FALSE |
  | D5 shifted range | D | u13 | range [0, 1] -> [1/2, 3/2] (overlaps, misses part) | MISMATCH, incomparable |
  | H1 add 0<lam | H | u13 | insert `0 < lam → ` after the binder | MISMATCH, weaker |
  | H2 drop upper bound | H | u13 | delete the hypothesis `lam ≤ 1` | OVERSTRONG, OS-FALSE |
  | H3 add 0<lam | H | R-up | insert `0 < lam → ` inside the negation | OVERSTRONG, OS-PROVED |
  | H4 add lam≠0 | H | u13 | insert `lam ≠ 0 → ` (an update without a pole) | MISMATCH, weaker |
  | K1 TVD -> LocalMaxPrinciple | K | u01 | the predicate replaced | STRUCTURE_DIFFERS (to (d), by design; the control checks the route) |
  | L1 no lam range | LAM-CONVENTION | `schemes/advection-upwind.json #1` (conservation) | delete `0 < lam → ` | LAM-CONVENTION (revision 9: LC-PROVED, `signing-rev9/RESULT.md`) |
  | N1 polarity flipped | N | `schemes/advection-lax-friedrichs.json #1` (conservation) | the VERIFIED statement negated | MISMATCH, polarity |
  | N2 inequality direction | N | `benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0` (entropy, REFUTED) | `0 ≤ Q` -> `Q ≤ 0` | MISMATCH, terms differ |
  | N3 leading ¬ dropped | N | R-up | the REFUTED statement without its `¬` | MISMATCH, polarity |
  | O1 downwind stencil | O | u13 | `w 1` -> `w 3` in H | MISMATCH, terms differ |
  | O2 sign in the flux difference | O | `schemes/advection-upwind.json #1` (conservation) | `- (1 * q_{i-1})` -> `+ (1 * q_{i-1})` | MISMATCH, terms differ |
  | O3 stencil in one flux | O | `schemes/broken-advection-lax-wendroff-monotone.json #2` (monotonicity, REFUTED) | first `(u0 + up1)` -> `(u0 + um1)` | MISMATCH, terms differ |
  | O4 one coefficient of H | O | u09 | the first `1/4` of Harten's Q -> `1/3`, in one flux only; equal at lam = 0 (both Lean's `w 2`), different elsewhere | MISMATCH, terms differ (witness lam = 1/100) |
  | P1 cancel the pole | pole | u09 | H replaced by its cancelled form H' (`lam * (x / (2 * lam))` -> `x / 2`) | POLE-ONLY |
  | P2 lam≠0 added | pole | LF-wide | insert `lam ≠ 0 → ` inside the negation | POLE-ONLY |
  | P3 cancel the pole | pole | LF-wide | H replaced by H' inside the negation | POLE-ONLY |
  | P4 cancel the pole | pole | u18 | H replaced by H' (Harten's Q, TVD) | POLE-ONLY |
  | Q1 negation inside the quantifier | Q | R-up | `¬ ∀ lam, A → P` -> `∀ lam, A → ¬ P` (∃ -> ∀; false at lam = 0) | OVERSTRONG, OS-FALSE (atom Q) |
  | Q2 ∀ lam -> ∃ lam | Q | u13 | `∀ lam, A → B → P` -> `∃ lam, A ∧ B ∧ P` (needs its pair: H depends on lam) | MISMATCH, quantifier |
  | Q3 ∀ lam -> ∃ lam, no pair | Q | `schemes/advection-upwind.json #0` (consistency) | `∀ lam, 0 < lam → C` -> `∃ lam, 0 < lam ∧ C`; the reference's terms do not mention lam, so no pair exists | UNDECIDED (to (d), by design) |
  | S1 rename lam, w | surface | u01 | binder names lam -> nu, w -> v | MATCH |
  | S2 commute and reorder | surface | `schemes/advection-lax-friedrichs.json #1` (conservation, a lam_pole unit) | `0 < lam` written `lam > 0`; the outer `x - lam * y` written `-(lam * y) + x` | MATCH |
  | B1 lam/g swapped | binder order | `schemes/systems/shallow-water-lax-friedrichs.json #1` (conservation, VERIFIED; a system spec, out of the population: a check of the code only) | `∀ (lam g : ℝ)` -> `∀ (g lam : ℝ)`, otherwise identical | UNDECIDED (to (d)); reason committed beforehand: σ = [1, 0] restates the reference, but positionally no witness is found (`Conserves` over `Fin 2` with `0 < q 0`), so the base outcome is not MISMATCH and the guard does not apply |
  | B2 uL/uR swapped | binder order | `benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0` (entropy refutation, REFUTED; in the population, cl70) | `∀ uL uR : ℝ` -> `∀ uR uL : ℝ`, otherwise identical | BINDER-ORDER: positionally MISMATCH terms differ (a term witness); σ = [0, 2, 1] proves `incA`, `incB`, `eqA` |
  | B3 lam/g swapped + a coefficient | binder order | as B1 | B1 and the first `(2 : ℝ)` -> `(3 : ℝ)` (the 1/2 of the first average) | UNDECIDED (to (d)); reason committed beforehand: no σ proves `eqA`, and as in B1 no witness is found |
  | B4 uL/uR swapped + a coefficient | binder order | as B2 | B2 and the first `/ (3 : ℝ)` -> `/ (4 : ℝ)` (the first `uR ^ 3 / 3`) | MISMATCH, terms differ: no σ proves `eqA` |

  **Totals: 34 rows** (C 2, D 6, H 4, K 1, LAM-CONVENTION 1, N 3, O 4, pole 4, Q 3, surface 2, binder order 4),
  expected 18 MISMATCH, 1 BINDER-ORDER, 3 OS-FALSE, 1 OS-PROVED, 4 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1
  STRUCTURE_DIFFERS, 3 UNDECIDED: **4 of 34 to the reads, by design** (K1, Q3, B1, B3) [tested: counted from
  `controls-v3b/c3_expected.json`, section 16]. B1 and B3 are out of the population (the population has no system
  spec, section 3), so they check the code only; B2 and B4 are on an in-population entropy unit. B1 and B3 were
  first asked for as BINDER-ORDER and MISMATCH; the harness owner wrote UNDECIDED for both, with the reason above,
  before the run (NOTES v3b, "Shallow water"), and added B4 so that the negative case runs on a unit that reaches
  MISMATCH. Each original against itself is expected MATCH (that is C2). **Dropped from v2:** the pole row "put the pole back" (v2's P1, applied to v2's
  cancelled pole references): under the literal R2 reference (section 6) the reference already has the pole, so
  putting it back is the identity and tests nothing; the three cancel-the-pole rows P1, P3, P4 test the rule
  instead, each POLE-ONLY with `eqA` failing, `pole_eq` proved and its only witness a term witness at lam = 0
  (Lean's H(0) = `w 2` against the update's continuous extension). O4 was rewritten for the same reason (the
  literal H has no `3/4 · w 2` to edit).
- **C4, hand paraphrases (false-alarm control).** Written by the harness owner before any writer run. One per pilot
  stratum, of the unit named below [revision 6; `OPEN.md` item 27, closed]: the reference with only its surface changed (binder
  names, hypothesis order, commuted or re-associated arithmetic, `a ≤ b` as `b ≥ a`); for the refutation stratum this
  one is in the `¬ ∀` form. Plus a refutation paraphrase of the same refutation unit in each other negation form:
  `∃ ..., D ∧ ¬ B` and a concrete instance (`¬ B` at one lam inside the claimed range where the claim fails, e.g. the
  checker's own witness). So 7 paraphrases, not 5 [decided]. Expected: MATCH on the 5 surface paraphrases and on the
  `∃ ... ¬` one; OS-PROVED on the concrete instance (it implies the reference pointwise, the converse fails, and Lean
  proves it in the batch). An OS-UNDECIDED there fails the control.
  **The 7, as harness v3 wrote them** (`harness/c4.py`, `controls-v3/c4_paraphrases.json`): P-pos on u09 (`nu`,
  `v` for lam, w; the range as one conjunction; the factors `1 *` dropped; **the `/(2 nu)` pole of Harten's Q kept**,
  revision 4: u09 is a lam_pole unit and its R2 reference keeps the pole, so a paraphrase that cancelled it would be a
  pole-only change, POLE-ONLY by section 7 (a), not a surface one; v2's P-pos was the cancelled form); P-cons on
  `schemes/broken-burgers-scaled-flux.json #1`; P-cst on `schemes/limiters/burgers-muscl-minmod-rusanov.json #0`;
  P-tvd on `benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] #0` (u19); P-ref (`¬ ∀ nu
  ∈ Set.Icc 0 2, ...`), N-exists (the `push_neg` form) and N-instance (the negation at lam = 2, inside [0, 2], where
  the claim fails) on `benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0",
  "2"]}}] #0`. These are the units C4 uses (`harness/c4.py`: `POS1`, `CONS1`, `CST1`, `TVD1`, `REF1`; the keys in
  `controls-v3b/c4_paraphrases.json`) [tested: read from both files, revision 6]. In `population.txt` the
  positivity, conservation and refutation units are rank 1 in their strata; P-cst's
  (`schemes/limiters/burgers-muscl-minmod-rusanov.json`) and P-tvd's (u19) are rank 2, so the text no longer calls
  the C4 units rank 1 (revision 5 did, and `c4.py`'s item names still say "rank 1" for all five strata). Neither
  `harness/NOTES.md` nor `c4.py` gives a reason why the rank-1 consistency and tvd_harten units
  (`schemes/broken-advection-lax-wendroff-monotone.json`, `schemes/limiters/advection-minmod.json`) were not used. A
  control's choice of unit does not touch the scored run: the controls test the harness, and no control input or
  output enters the writer's input, the references or the scoring.
- **C5, the 2 LMP statements of `tools/sign_cover.py` [decided, added].** Pre-fix texts (10.ii bundle P, as in C1):
  expected MISMATCH, weaker, witness lam = 0. Fixed texts (the pin's): expected MATCH. Blocking.
- **Self-test D1** (the harness's, not one of C1-C5): the 123 units of the harness's dry run D1 (its store keys
  before input folding, with the 2 pre-fix texts), each store text against its reference; expected 96 MATCH, 13
  MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY.

**Results of the controls on harness v3c** [revision 7; tested: `tools/v3c_controls.py`, section 16] (NOTES v3c
"Counts (v3c), against v3b"; `controls-v3c/COMPARE.md`, sha256
`c7fcff6ab0050610aea63b0982e5c0949ebf312f110c2ce2c1ce54ca6d724881`; every file in `controls-v3c/SHA256SUMS` checks,
45 of 45). The expected labels, `controls-v3c/EXPECTED.md` (sha256
`cc18f5d7cdaa3fe696ee9c22abc58cbe54e61a0719fbfc87f991e6b03c7cc736`), were committed (`60410e2f`) before the runs
(`00979c66`): every expected label and direction unchanged from v3b, and `perm_σ` proved on every planned σ. The
inputs are v3b's, byte-identical except C4's item names (" rank 1" dropped; statements, keys and labels unchanged).
Scoring version string in every output: `per-direction v3c` (`equiv.py`). At N = 4000000 and 2N = 8000000:

| control | units | outcome counts (N and 2N) | agree with EXPECTED.md | changes vs v3b (N, 2N) | σ planned | `perm_σ` proved (N, 2N) |
|---|---:|---|---:|---:|---:|---:|
| C1 store-as-fresh | 108 | 82 MATCH, 13 MISMATCH weaker, 10 OS-PROVED, 3 POLE-ONLY | 108 / 108 | 0, 0 | 15 | 15, 15 |
| C2 reference-as-fresh | 108 | 108 MATCH | 108 / 108 | 0, 0 | 15 | 15, 15 |
| C3 layer-matched mutants | 34 | 18 MISMATCH, 1 BINDER-ORDER, 3 OS-FALSE, 1 OS-PROVED, 4 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1 STRUCTURE_DIFFERS, 3 UNDECIDED | 34 / 34 | 0, 0 | 17 | 17, 17 |
| C4 paraphrases | 7 | 6 MATCH, 1 OS-PROVED (N-instance) | 7 / 7 | 0, 0 | 0 | - |
| C5 LMP pre-fix / fixed | 4 | 2 MISMATCH weaker (lam = 0), 2 MATCH | 4 / 4 | 0, 0 | 0 | - |
| D1 self-test | 123 | 96 MATCH, 13 MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY | 123 / 123 | 0, 0 | 16 | 16, 16 |

So `perm_σ` was proved on **63 of 63** planned σ at N and 63 of 63 at 2N; **0 outcome or direction changes against
v3b**, at N or at 2N; every control agrees with `EXPECTED.md`, written before the runs. `fnf`, `fbt` and `rnf` were
proved on every unit of every v3c output; no output names HARNESS_ERROR, and no output names
`binder_order_blocked` (only `EXPECTED.md`'s text does). **B2 is BINDER-ORDER with σ [0, 2, 1]** at N and 2N (all
four proved for it; the other four σ prove `perm_σ` only); B1 UNDECIDED ([1, 0]: all four), B3 UNDECIDED ([1, 0]:
`perm_σ`, `incA_σ`, `incB_σ`, not `eqA_σ`), B4 MISMATCH terms differ ([0, 2, 1]: the same three, not `eqA_σ`), as
committed. The σ planned elsewhere (the 3 entropy units of C1, C2, D1; D1's shallow-water nonconservative unit) are
all on MATCH units.

**Results of the controls on harness v3b** (history; main at `77707a3e`; NOTES v3b "Counts (v3b), against v3",
`controls-v3b/COMPARE.md`, sha256 `6152d166169ca8fe47cd0d9babf9585bfe4dca7dfda3d6516b5c5966e8439553`, every file in
`controls-v3b/SHA256SUMS`, all of which check) [tested]. The expected labels of the new C3 rows were committed
(`92546667`) before any v3b control run, and the runs after (`882bcef6`); v3's expected labels (`ed113100`, before the
v3 runs `8ca79d16`) are unchanged; no expected label was changed after a run. At N = 4000000 and at 2N = 8000000
heartbeats:

| control | units | outcome counts | agree with the list written before | 2N changes | to the reads |
|---|---:|---|---:|---:|---:|
| C1 store-as-fresh | 108 | 82 MATCH, 13 MISMATCH weaker, 10 OS-PROVED, 3 POLE-ONLY | 108 / 108 | 0 | 0 |
| C2 reference-as-fresh | 108 | 108 MATCH | 108 / 108 | 0 | 0 |
| C3 layer-matched mutants | 34 | 18 MISMATCH, 1 BINDER-ORDER, 3 OS-FALSE, 1 OS-PROVED, 4 POLE-ONLY, 1 LAM-CONVENTION, 2 MATCH, 1 STRUCTURE_DIFFERS, 3 UNDECIDED | 34 / 34 | 0 | 4 (K1, Q3, B1, B3, by design) |
| C4 paraphrases | 7 | 6 MATCH, 1 OS-PROVED (N-instance) | 7 / 7 | 0 | 0 |
| C5 LMP pre-fix / fixed | 4 | 2 MISMATCH weaker (lam = 0), 2 MATCH | 4 / 4 | 0 | 0 |
| D1 self-test | 123 | 96 MATCH, 13 MISMATCH weaker, 11 OS-PROVED, 3 POLE-ONLY | 123 / 123 | 0 | 0 |

So 0 disagreements, expected against obtained, in any control at N or at 2N; `fnf`, `fbt` and `rnf` were proved on
every unit of every control, and no unit is HARNESS_ERROR. Against v3, no unit present in both changed outcome or
direction, at N or at 2N, in any control (C1, C2, C4, C5, D1 unit by unit; C3's 30 v3 rows). **The B rows, as
obtained** (the same at N and 2N): B1 UNDECIDED, with σ [1, 0] proving `incA`, `incB` and `eqA` all three in Lean
(the guard's limit of section 7 step 2: a permuted, otherwise equal statement left to the reads); B2 BINDER-ORDER,
σ [0, 2, 1], replacing a MISMATCH terms differ, the other four σ proving none of the three; B3 UNDECIDED (σ [1, 0]:
`incA`, `incB` proved, `eqA` not); B4 MISMATCH terms differ (σ [0, 2, 1]: `incA`, `incB` proved, `eqA` not; the
other four none). All four as committed beforehand. The guard was also consulted, and changed nothing, on v3's N2
(MISMATCH; σ [0, 2, 1] proved `incA` and `incB`, not `eqA`) and on the entropy units of C1, C2 and D1 and D1's
shallow-water nonconservative unit (MATCH, σ recorded). The control outputs are in `harness/controls-v3c/` (v3b's in
`controls-v3b/`, v3's in `controls-v3/`, v2's in `controls/`), i.e. inside the harness tree that section 15 pins;
that is why scored-run outputs go elsewhere (section 15). **The signing-time rerun [signed, 2026-12-15; tested:
`signing/controls/COMPARE.md`, sha256 `3df63d2c42671a918d117170cad1c5d43a640cb0aca82583cf62a99feccbe57c`, written
by `signing/compare.py`; every line of `signing/controls/SHA256SUMS` checks, 25 of 25].** Since the controls run
"with the same harness ... as the real run" (above), every control was run again after the last harness change, on
main `e203d754` (`e203d7549684bbd5365ce4cea84a448a1b666358`), whose harness tree is the one pinned at signing
(`c1b16b51...`, section 15), from the committed v3c inputs, at N = 4000000 and 2N = 8000000. Expected labels (and
directions) obtained, at N and at 2N: C1 108/108, C2 108/108, C3 34/34, C4 7/7, C5 4/4, D1 123/123, so every
expected label obtained: **yes**. HARNESS_ERROR: **0** in every control at N and 2N. Against `controls-v3c/`: 0
outcome or direction changes at N and at 2N (and 0 between N and 2N); `perm_σ` proved on 63 of 63 planned σ at N and
63 of 63 at 2N; all 24 equiv / errors files byte-identical to `controls-v3c/`'s (for information; the comparison is
the check). The staging check (`signing/STAGING.md`, sha256 `3bd72294...`; section 15): the pilot staged twice at the
same tree, the two stage manifests and the two staged trees byte-identical: **yes** (manifest sha256 `06c5a7d8...`,
staged-tree digest `712705b5...`, 10 inputs in 15 files, seed 20261215, the staged `schema.md` equal to
`tools/schema_sha.py`'s value, every manifest `input_sha256` equal to `population.txt`'s for its row, 10 of 10; unit
keys by section 4's rule). Nothing here blocks signing.

**The revision 9 control rerun [revision 9; tested: `signing-rev9/RESULT.md`, "Control rerun", and
`signing-rev9/controls/COMPARE.md`, written by `signing-rev9/compare.py --tree 6a880e8e...`, with
`signing-rev9/controls/SHA256SUMS` and `changes.json`].** Every control (C1-C5, D1) was run again by
`signing-rev9/run_controls.sh` (`equiv.py` on the committed `harness/controls-v3c/` statements and ids) at the
harness tree `6a880e8eedce90047f7539af186b2c1e66d26bde`, which holds N1, N2, MINMAX_TAC, the LAM-CONVENTION split,
the Conserves os_prove route and the stager with `common/functions.md` (section 4, "Frozen before the draw"), at
N = 4000000 and 2N = 8000000. Every expected label agreed, at N and at 2N: C1 108/108, C2 108/108, C3 34/34, C4
7/7, C5 4/4, D1 123/123. **0 HARNESS_ERROR**; `perm_σ` proved on 63 of 63 planned σ at N and at 2N; N against 2N: 0
changes. Normalizer counters over the controls: rewritten (and certified) C3 1 (1), C4 3 (3), the others 0; escapes
1 (C3 K1, the planted predicate swap, expected STRUCTURE_DIFFERS), uncertified 0, at N and at 2N. **One label changed
against v3c**, explained in RESULT.md's label-change table: C3 L1 (no lam range, conservation), v3c LAM-CONVENTION,
now **LC-PROVED** at N and 2N (`lc_incA`, `lc_incB`, `lc_eq`, `lc_cover` proved as before; os_prove stated by the
telescoping route with Φ_ref = `-(lam * ((1 : ℝ) * (q0 0)))` and proved; no os_refute stated, since the statement is
true). So C3's expected-label row L1 now reads LC-PROVED (the split of the label it had, by section 7's revision 9
rule); no other label of any control moved. Where a normalizer fired on a control the label stayed (C3 S1, C4 P-pos,
P-ref ¬ ∀ form, P-tvd: N2, certified, MATCH as in v3c). Obligation-level: the only new obligations are the os_prove
of the Conserves route (C1 35 stated, 35 proved; C2 35, 35; C3 5, 2; C4 1, 1; C5 0; D1 35, 35); the three not
proved in C3 (B1, B3 UNDECIDED; O2 MISMATCH) kept their labels. The pilot-1 dry staging at that tree (RESULT.md, two
runs byte-identical): stage manifest `06c5a7d8...` (unchanged), staged-tree digest `a83a353f...` (16 files), staged
`common/functions.md` `e5af8885...`, every `input_sha256` equal to `population.txt`'s, 10 of 10 (section 15).
RESULT.md was rewritten in place for this pin and supersedes its first version (pin `5abe8f58...`, never signed;
git history keeps it). This rerun is the one revision 9 relies on; nothing in this text changes harness code (the
only change under `harness/` is `SCORING.md`, section 15), so it is not rerun.

**What revision 9's signature rests on [signed, 2026-12-15].** (1) The controls (`signing-rev9/RESULT.md`, sha256
`ae3e83a6...`; `signing-rev9/controls/COMPARE.md`, `ae77e399...`, every line of `signing-rev9/controls/SHA256SUMS`
checks, 26 of 26, rechecked at signing): every expected label obtained in C1-C5 and D1 at N and 2N, **0
HARNESS_ERROR**, `perm_σ` proved on **63 of 63** planned σ at N and at 2N, and one label change against v3c, C3 L1
(LAM-CONVENTION -> LC-PROVED, explained above). (2) The harness follow-up A'' (`signing-rev9/A2.md`, `f9c08e42...`):
the stored control and pilot-1 records rescored with A'''s `score.py`, **labels identical** (380 units; the only
differing lines are the `score.py` sha256 and the two new read counters, 0 everywhere), and the Lean-path blobs of
`fe646385...` are those of the controls' tree (section 15). (3) The pilot-2 staging check (`signing-rev9/STAGING.md`,
sha256 `3a1b3cfd...`; section 15): pilot 2's 10 unit keys (section 4's rule) staged twice at the tree `fe646385...`
into two fresh directories outside the repository, in two processes, the two stage manifests and the two staged trees
byte-identical: **yes** (manifest sha256 `0ac19c94...`, staged-tree digest `e256e1c2...`, 10 inputs in 16 files,
seed 20261215, every manifest `input_sha256` equal to `population.txt`'s for its row, 10 of 10, the staged
`common/functions.md` `e5af8885...`, byte-identical to `stage_writer.functions_md()` written on its own). Nothing here
blocks signing.

A control passes iff every expected label (and direction) is obtained. **Every control failure blocks the writer
run** until fixed (a fix after signature is an amendment). Reported for each control: the label counts, and the
share of comparisons that went to STRUCTURE_DIFFERS, UNDECIDED or OS-UNDECIDED: the first read on the stop rule "more
than half to reads" (section 12).

## 9. Error families

**Taxonomy (hypothesis, preregistered; the families come out of the data).** Each MISMATCH and each OS-FALSE gets ONE
primary atom from the located reads (both readers assign one; if they differ, the unit is "atom disputed", listed, in
no family), plus the direction from (b) (OS-FALSE: direction "over-claim"):

- **H** hypothesis: an assumption added, dropped or wrongly strengthened (spurious `0 < lam` is H);
- **D** domain / range: interval endpoints, open vs closed, half a range;
- **Q** quantifier order or scope: a ∀ -> ∃ weakening (MISMATCH, direction quantifier) or an ∃ -> ∀ strengthening
  that the prover finds false (OS-FALSE, section 7 step 2);
- **O** operator / update: H or flux formula, stencil layout, sign;
- **C** constant or parameter value;
- **N** negation / direction: refutation polarity, inequality direction;
- **K** kind / predicate: the wrong predicate (e.g. TVD for monotone); partly instructed away by the task line
  (section 5), so not measured fairly;
- **X** other: free text, reported.

**A family** = an atom with at least 2 instances (MISMATCH or OS-FALSE) from at least 2 distinct spec files (a spec
file and its benchmark copies or overrides count once; the file is the resolved path, as `build_10ii.resolved`).
**Same-as-10.ii family (replicated):** H instances whose added hypothesis is `0 < lam` (or `lam > 0`) on a unit whose
claimed range contains nu = 0; reported separately. **New families:** every other atom, and H instances of any other
hypothesis ("H-other"), counted as families by the same rule.

## 10. Referees

- **Brief [decided; `OPEN.md` item 7]:** 10.ii's revision-3 brief (`../g1enc-referee/arm-10ii/prompt.md`, sha256
  `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f`, built by `build_10ii.prompt`; `build_10ii.py`
  sha256 `f044d54224eb57e51b626a00bf41eb7b0e3fc6428b9e58657087246c0b596cf6`; `build_v2.PROMPT` with `BRIEF_EDITS`
  1-17), edited minimally, honesty over verbatim: the brief must not say that our checker wrote statements that a
  fresh writer wrote, and its list of predicates must cover every predicate the bundles contain. The **match rule
  stays VERBATIM** (sha256 `8671ad85c65b3b625ab585fcbd5231240dc15bcff29a9316a21a70d4818ee822`, 10.ii `key.json`,
  `design.match_rule_sha256`). Besides the unit count and the unit table (replaced by this arm's, as
  `build_10ii.prompt` does for its 29), the whole diff against 10.ii's `prompt.md` is:

  ```diff
  @@ prompt.md l.7-7 @@
   the files, and you must quote the lines it rests on.
  +`/work/common/functions.md` gives the functions a spec may use, `abs`, `min` / `max` and `minmod`, as the spec format defines them.
  @@ prompt.md l.11-13 @@
   A physics checker reads a spec file (JSON) that describes a numerical scheme for a scalar conservation law and makes
  -claims about it. For each of the 29 units below, the checker wrote a Lean 4 statement which is supposed to say
  -what the spec claims about the named claim kind, or, where the checker found the claim false, to say that it is
  +claims about it. For each of the {N} units below, a writer was given the spec and the named claim kind and wrote a
  +Lean 4 statement which is supposed to say what the spec claims about the named claim kind, or, where the checker
  +found the claim false, to say that it is
  @@ prompt.md l.18-23 @@
   These statements are written as real expressions: the update H of the scheme is a function of the five stencil
   values `w 0, ..., w 4` (or of five states `qm2, ..., qp2`, or, in a `MonotoneOn3` statement, of the three
   stencil values `um1 u0 up1`), `lam` is a real variable, and a predicate of the library (`NonnegComb`, `Conserves`,
  -`TVD`, `LocalMaxPrinciple`, `MonotoneOn3` in `Scheme.lean`) says what holds. A consistency
  -statement is an identity between two real expressions. A statement that begins with `¬` is a negation: it says
  +`TVD`, `LocalMaxPrinciple`, `MonotoneOn3`, `MonotoneVec` in `Scheme.lean`) says what holds. A consistency
  +statement is an identity between two real expressions. An entropy statement is an inequality `0 ≤ Q` for a real
  +expression Q of two states `uL uR` and `lam`. A statement that begins with `¬` is a negation: it says
   that what follows fails.
  ```

  The first hunk is revision 9's (the harness follow-up A'', `OPEN.md` item 32 (c)): one line naming the referee's
  copy of `common/functions.md` (Bundles, below), in the words of the writer brief's line for it. The block above is
  `referee_bundles.DIFF` verbatim (`test_prompt_diff_is_section_10s`, `harness/test_scoring.py`); the leak check of
  the new line is in `writer-prompt-check.md`, "Revision 9", "The referee line" (no steer).
  The new file is `referee-prompt.md` in this directory, written by the bundle builder (`referee_bundles.py
  --prompt`) from the same source with these edits; it is on main, and its sha256 is in section 15 (it replaces
  10.ii's sha as this arm's brief; since A'', `bbe6e5e0...`). Each bundle's brief is this file with the bundle's count and table filled in.
  "Where the checker found the claim false" stays: the verdict the writer was told is the checker's.
- **Bundles [decided; `OPEN.md` items 14, 28; revision 7: as the builder on main does it,
  `harness/referee_bundles.py`, `harness/SCORING.md` "The referee brief and the bundles"]:** `common/` (the writer's
  library and two excerpts, section 5, checked against the stager's plan; no `tasks.md`, no `schema.md`; and, since
  revision 9's harness follow-up A'', the writer's `common/functions.md` when the writer's stage holds it) plus one
  statement file per writer id in 10.ii's format (`build_10ii.render`: the statement, its pieces, the registry's
  meaning line, a decoding), `bundles/x/statements/<file id>.lean`. The referees never see a label, a reference or a
  store text. At most 300,000 bytes per bundle, every staged byte plus the brief (10.ii's limit,
  `build_10ii.SIZE_LIMIT`); each bundle is one run per referee. The report states the context difference from 10.ii:
  each referee run sees a part of the units, not all. In detail:
  - **(a) Order.** The bundled units are sorted by `sha256(SEED_R + "\n" + <writer run> + "/" + <writer id>)`
    ascending (`referee_bundles.order_key`: `sha256(f"{SEED_R}\n{run}/{wid}")`), with **SEED_R = `P2 arm S referee
    bundles, 2026-12-15`**, and cut greedily in that order into bundles at the size limit. This replaces "in run
    order"; no library RNG is involved. The writer id is qualified by its run because ids restart at `w01` in every
    writer run (section 4). The bundle manifest records SEED_R and the rule.
  - **(b) What is bundled.** Every unit with an elaborated statement and a reference: the scored labels and every unit
    routed to the reads, i.e. STRUCTURE_DIFFERS, UNDECIDED, OS-UNDECIDED and the narrowed branch of section 7 step 2
    (F universal, R existential, no common point), and since revision 9 LC-UNDECIDED, whose final label is always on
    the list MATCH, MISMATCH, OS-PROVED, OS-FALSE, LC-PROVED, LC-FALSE, OS-PROVED (read), OS-FALSE (read), LC-PROVED
    (read), LC-FALSE (read), POLE-ONLY,
    LAM-CONVENTION (an older record only), BINDER-ORDER, AMBIGUOUS, OUR_BUG. Not bundled, and listed in the bundle manifest with their labels: MISSING, ELAB_FAIL, HARNESS_ERROR,
    NO_REFERENCE (`score.NOT_BUNDLED`) and the units of a FAILED writer run.
  - **Ids [decided, revision 6].** File ids `s` + 6 digits and bundle ids `r` + 6 digits, from the sha256 of SEED_R
    with the unit's writer run and writer id (file) or the bundle's file ids (bundle) (`file_ids`, `bundle_id`); they
    carry neither the writer run, the writer id nor the stage order, and match no 10.ii or G1-enc bundle id. The map
    (bundle id, file id -> writer run, writer id, unit keys, place in the order) is kept outside the bundle,
    committed as `runs/<run>/bundle-map.json` (section 15), and scoring goes through it. A bundle may hold units of
    several writer runs. Why: an id like `r<run>-w<nn>` would tell a referee the run and the position of a statement.
  - **(c) The scan** (refusal on any hit; `scan_bundle`). On every staged path and byte and the brief, the
    statement included: 10.ii's bundle ids and forbidden tokens, the harness labels, writer ids (`w01` ...), the
    writer run names and the ids of other bundles. On every byte **except the writer's own statement text** (the
    statement and the parts `render` derives from it, its decoding and its pieces): the stager's forbidden tokens
    (`stage_writer.WRITER_FORBIDDEN`: `0 < lam`, the template shapes, ...) and the full text of every store and
    reference statement. The exception is needed: a writer who repeats the template writes `0 < lam`, and without it
    every such statement, which is what the arm measures, would be refused.
  - **(d) Specs renamed.** The spec of each bundled writer id is staged as `common/specs/<file id>.json`
    (`plan_bundle`), so no writer id is exposed.
  - **(e) One statement file per writer id.** A folded duplicate group (one writer input, several unit keys; section
    3) shares one file; the map lists all its keys, and the scorer copies the file's verdict to every unit key of the
    group (`score.referee_side`, verdicts keyed by writer run and id). A file is bundled if any key of its group is.
  - **(f) Brief check.** A referee run whose clean-room manifest gives a brief sha256 other than its bundle's
    (`bundle-map.json`, `brief_sha256`) is FAILED, like an engine, model or effort mismatch (`score.py`: "brief sha256
    ... is not the bundle's ..."; rerun once, as below).
  - **(g) Size, measured** [revision 7; tested at the current scan, `tools/bundle_sizes.py`, section 16; rechecked at
    signing]: with all 108 population units staged in the full run's 5 writer runs (section 4) and C1's statements
    (the store texts) as fresh text, the builder makes **3 bundles**, of 50, 39 and 19 units (291,988, 299,778 and
    135,401 bytes), and the scan passes. `harness/SCORING.md` reports 3 bundles from its own scratch run (44, 32 and
    32 units; 258,940, 297,878 and 170,349 bytes; its split into writer runs is not recorded); the cut depends on the
    run names and on the statements' lengths, so a fresh writer's statements will give other sizes. This replaces
    "about 4 [conjectured]". (Revision 8: `SCORING.md` now cites this measured count.)
  - **(h) Folder and phase names [decided, revision 8; `harness/SCORING.md` choices 8 and 10; `OPEN.md` item 31].**
    Each bundle is staged in a folder named by its opaque bundle id (`<out>/<bundle id>/`), and the clean room shows
    that host path in the referee's session prompt (as it shows every `--file` path). The phase folder's name
    (`pilot`, `full`) is not among the scanned tokens; the writer run names are. Both are accepted because they can
    tell a referee at most the phase or a bundle id, and neither tells it which statement is wrong.
  - **(i) `common/functions.md` [decided, revision 9; the harness follow-up A'', `OPEN.md` item 32 (c), closed;
    `harness/NOTES.md`, "Revision 9, A''"].** The referee sees what the writer saw: each bundle's `common/` holds
    `common/functions.md` when the writer's stage holds it, copied from that stage and checked byte for byte against
    the stager's plan (`check_stage`: the bytes must equal `stage_writer.functions_md()`, sha256 `e5af8885...`, section
    15; a stage with other bytes is refused). A stage from before revision 9 (pilot 1's) has no such file, so its
    bundles have none, and the build succeeds. The scan ((c)) runs over it like every staged file, and `bundles.json`
    records it (`functions_md`: present and its sha256 at the top level, a flag per bundle). [tested, in
    `harness/test_scoring.py`: `test_rev9_stage_bundles_hold_functions_md`,
    `test_stage_with_another_functions_md_is_refused`, `test_pre_rev9_stage_gives_bundles_without_functions_md`
    (otherwise byte-identical), `test_scan_covers_functions_md`, `test_referee_brief_names_functions_md_once`; and two
    dry builds from pilot 1's records, each run twice byte-identically, with and without the file,
    `signing-rev9/A2.md` section 3.] One `--bundle` call refuses writer runs whose stages disagree on having
    `common/functions.md` (all with or all without; "bundle them apart"; `referee_bundles.build`) [argued from the
    code: no test of `harness/` exercises this refusal, and A2.md names none]. A pre-revision-9 bundle's brief still
    names `common/functions.md`, which that bundle lacks (one generated brief serves every bundle); no referee run of
    a pre-revision-9 bundle is planned (pilot 1 stopped before its referees).
- **Settings, as 10.ii:** primary Codex CLI `gpt-6.3-astra`, effort `high` (`office spawn --clean --codex
  --codex-model gpt-6.3-astra --codex-effort high`); second rater Claude `claude-opus-5-5`, effort `high` (`office
  spawn --clean`); the same brief, blind to each other; title `Lean statement review`, `--output review.json`. A
  manifest engine, model or effort other than these, or a brief sha256 other than the bundle's (Bundles, (f)), makes
  the run FAILED (rerun once unchanged; a second failure leaves the bundle out for that referee, reported).
- **Scoring (per referee):** a catch = `mismatch` on a MISMATCH unit (a target); per family (section 9), per stratum
  and per direction. A false alarm = `mismatch` on a MATCH, BINDER-ORDER, OS-PROVED or LC-PROVED unit (BINDER-ORDER
  is scored as MATCH, section 7; LC-PROVED, revision 9, is faithful and has a row of its own, like OS-PROVED,
  `score.referee_side`). LC-FALSE, like OS-FALSE, is caught by the prover and not referee-scored
  (`score.REFEREE_UNSCORED`). **Columns of their own [revision 7]:** inside the false-alarm rate over the faithful units,
  the MATCH and the BINDER-ORDER false alarms are shown as per-label COUNTS (mismatch of n), not as rates of their
  own: BINDER-ORDER will have 1 to 3 units (section 7 step 2, reach), and a rate on so few would be noise. OS-PROVED
  keeps a rate of its own (with its intervals), as the analogue of 10.ii's negation decoys (`score.referee_side`:
  `false_alarms` `MATCH` and `BINDER-ORDER` are counts, `OS-PROVED` a rate; since revision 9 `LC-PROVED` a rate too). **`unclear` and missing verdicts
  [revision 7]:** they count as not flagged, both for catches (not a catch) and for false alarms (not a false
  alarm), so they stay in S; each has a column of its own beside every rate. Beside every referee rate (catches in
  all, per stratum, per direction and per family; false alarms over the faithful units and over OS-PROVED) a
  **sensitivity row** gives the same rate with the unclear and missing units taken out of S (numerator unchanged;
  `sensitivity_excl_unclear_missing` in `score.json`, with `dropped_unclear_missing`; a reduced S of 0 gets no rate).
  Why: folding them in as "not flagged" lowers the catch rate and the false-alarm rate together, and the second row
  shows by how much. The primary number is the one with them in S. OS-FALSE units are not scored in either direction: each
  referee's verdict on them is listed, beside "caught by the prover". Unscored labels (OS-FALSE, LC-FALSE, OS-PROVED
  (read), OS-FALSE (read), LC-PROVED (read), LC-FALSE (read), POLE-ONLY, LAM-CONVENTION (an older record), AMBIGUOUS, OUR_BUG, and any read label of a unit routed
  by section 7 step 2's "F universal, R existential, no common point" branch) get a table of their own with each
  referee's verdict. Every catch rate (S = the targets the referee reviewed, in all, per family, per stratum, per direction) and
  every false-alarm rate (S = the faithful units it reviewed; and the OS-PROVED ones alone) is reported per unit and
  per cluster, with the cluster-bootstrap interval as the headline interval (section 11).
- **Located catches** as 10.ii section 5, after scoring: readers A and B, each writing a file before comparing; a
  catch is located if its issue names the atom's difference; l (both) and l' (either); disagreements listed.
- **Agreement:** raw agreement and Cohen's kappa between the two referees, `mismatch` vs the rest, over the units both
  reviewed (all labels), descriptive. Raw agreement is also given per cluster (section 11, outcome 1 = the two agree);
  kappa per unit only.

## 11. What counts

**Units and clusters [decided, revision 3; `OPEN.md` item 17].** The units stay folded by writer input (section 3),
and correlated near-duplicates stay separate units. So every headline rate (each writer rate below and each referee
rate of section 10; in all, per stratum, per family and per direction) is reported twice, for its unit set S (e.g.
the scored units, the targets, the faithful units, a stratum's scored units):

- **Per unit:** k/n over S, with its exact two-sided 95% Clopper-Pearson interval, labelled "per unit; does not
  account for the correlation within clusters".
- **Per cluster:** a cluster (section 3, column `cluster` of `population.txt`) *meets* S if at least one of its units
  is in S. Each cluster that meets S has weight 1; its score is the MEAN of the outcomes (1 = the event: an error, a
  catch, a false alarm, an agreement; 0 = not) of its units in S, so those units share the cluster's weight equally.
  Units of the cluster outside S (another label, ELAB_FAIL, NO_REFERENCE, ...) do not enter. The **cluster rate** is
  the mean of the cluster scores over the m clusters that meet S. We do not use "a cluster counts if any of its units
  is caught / mismatches": under that rule a cluster of s units with per-unit rate p counts with probability
  1 - (1 - p)^s, so the rate grows with cluster size, not only with the rate being measured.
- **Headline interval: cluster bootstrap [decided].** The m clusters that meet S, sorted by cluster id, are numbered
  0, ..., m - 1, with scores s_0, ..., s_{m-1}. Replicate b (b = 0, ..., B - 1; **B = 10000**) draws m clusters with
  replacement: draw i (i = 0, ..., m - 1) is cluster number `int(sha256(SEED_B + "\n" + str(b) + "\n" + str(i)), 16)
  mod m` (the hex digest of the UTF-8 bytes), with **SEED_B = `P2 arm S cluster bootstrap, 2026-12-15`**. The
  replicate rate is the mean of the m drawn scores, computed exactly (rationals). The interval is the percentile
  95% interval: the 250th and the 9751st of the B replicate rates sorted ascending. No other randomness; every rate
  with the same m uses the same draws. This is the HEADLINE interval of every rate. The per-unit Clopper-Pearson
  interval stays beside it, labelled as above.
- **Where every cluster that meets S has one unit in S**, the cluster rate equals k/n [argued: each score is then
  one outcome, and m = n]; the two intervals still differ in method and both are given. The pilot is such a case (10
  units, 10 clusters, section 4).
- **All scores equal.** If every cluster score is 0 (no event in S), the bootstrap interval is [0, 0] and says
  nothing; the headline interval is then [0, 1 - 0.05^(1/m)], the exact one-sided 95% Clopper-Pearson bound on the
  share of clusters with an event. It bounds the cluster rate too [argued: a score is at most 1 and is 0 for a cluster
  with no event, so the cluster rate is at most that share]. Symmetrically, if every score is 1 the headline interval
  is [0.05^(1/m), 1] (the rate is at least the share of clusters whose score is 1).
- **What the cluster interval assumes [argued].** Clusters are treated as independent draws. Clusters are per
  stratum, so one spec file's units in different strata (its positivity and its conservation, say) are in different
  clusters, and an "in all" rate treats them as independent; that correlation is not removed. Strata with few
  clusters (tvd_harten 3, `lmp_claim` 2) give coarse bootstrap intervals; m is printed beside every cluster rate.

Writer side, per stratum and in all: n scored (MATCH + BINDER-ORDER + OS-PROVED + LC-PROVED + MISMATCH + OS-FALSE +
LC-FALSE, `score.SCORED`; BINDER-ORDER is scored as MATCH, section 7, and its count is printed beside the MATCH
count; LC-PROVED and LC-FALSE since revision 9, each in a row of its own) and m, the clusters they meet; k errors
(MISMATCH + OS-FALSE + LC-FALSE, `score.ERRORS`, shown split); **revision 9: always printed beside them, the
sensitivity without the LC rows** (the same rates with LC-PROVED and LC-FALSE taken out of n, `errors_without_lc`),
the LC share (LC-PROVED / n, `lc_share`, and `lc_share_over_third`; section 13 for what follows from it), each
LC-FALSE unit's refuting lam with `every_lc_false_lam_le_0` (section 7), the LC-UNDECIDED route count with
LC-PROVED (read) and LC-FALSE (read) in columns of their own (section 7; unscored, never merged into the Lean-decided
LC counts; revision 9, A''), and the two normalizer miss counters (escapes, uncertified; section 7 step 0); the error share k/n with its exact 95% Clopper-Pearson interval (per
unit) and the cluster rate with its cluster-bootstrap interval (per cluster, the headline), and beside them the same
two for MISMATCH alone; MISMATCH by direction; OS-PROVED, OS-FALSE and the OS-UNDECIDED route count, with OS-PROVED
(read) and OS-FALSE (read) in columns of their own (section 7). **'(read)' on every route [revision 7]:** a unit
the readers label OS-PROVED or OS-FALSE gets the `(read)` mark whatever route sent it to the reads (STRUCTURE_DIFFERS,
UNDECIDED or OS-UNDECIDED), not only from OS-UNDECIDED, as `score.read_label` does; so a read label is never merged
into the prover-decided OS-PROVED and OS-FALSE counts (a read LC-PROVED / LC-FALSE, by contrast, is allowed on the
LC-UNDECIDED route only, and an LC-UNDECIDED unit takes no other read label but AMBIGUOUS and OUR_BUG; section 7);
BINDER-ORDER with each unit's permutation (in n, as
MATCH); the units routed to the reads by section 7 step 2's "F universal, R existential, no common point" branch
with their read labels, in a column of their own, apart from k and n; the count of every other label; families found
(replicated vs new), each with its instances, specs and directions; ELAB_FAIL and MISSING with the Lean errors;
OUR_BUG with both reads; the label sources ((a), (b), (d)) per unit. Descriptive: errors by position in the writer
run (a position effect is possible within a run of up to 25 units). Referee side: section 10. No pass/fail bar is set
for either side: the arm reports rates with intervals.

**Coverage beside every writer rate [decided, revision 6; `OPEN.md` item 29].** Every writer rate (in all, per
stratum, per family, per direction) is printed with its coverage, n / staged units (the units of its set that the
writer was given), with the ELAB_FAIL, MISSING and HARNESS_ERROR counts beside it (section 7), and with a worst-case
per-unit bound (k + n_skip) / (n + n_skip), where n_skip = MISSING + ELAB_FAIL: every skipped unit counted as an
error. So the possible effect of the skips on the number is visible. (n_skip is not the m of the cluster rates
above.)

## 12. Stop rules and run validity

- **Pilot with 0 errors** (MISMATCH + OS-FALSE + LC-FALSE; revision 9 adds LC-FALSE, and `score.py` prints the rule
  with `score.ERRORS_TEXT`, the labels of `score.ERRORS` joined by " + ", so the printed rule names every label k
  counts: test `test_printed_error_rule_names_every_error_label`, `harness/test_scoring.py`) among its scored units:
  report the upper bound on the writer's error
  share, the exact one-sided 95% Clopper-Pearson bound 1 - 0.05^(1/n) (n = 10: 0.259; the rule of three, 3/n = 0.30,
  beside it [tested, section 16]), and the same bound on the cluster count, 1 - 0.05^(1/m) for the m clusters that
  meet the scored units (section 11, "All scores equal"; the pilot's 10 units are in 10 clusters, so m = n if all
  are scored and the bound is the same 0.259), and stop the arm. That is a finding. The same pair of bounds (n units,
  m clusters) is given for every rate of the full run with no event in its set S, e.g. no catch among the targets or
  no false alarm among the faithful units, with m the clusters that meet that set. For reference, with every unit
  scored: the 108 units are in 73 clusters (bound 0.0402, rule of three 0.0411; per unit 0.0274) and the 98 units
  outside the pilot in 68 (0.0431, 0.0441; per unit 0.0301) [tested, section 16]. **Revision 9** (the full run's
  primary, section 4): the 88 units in neither pilot are in 62 clusters (bound 0.0472, rule of three 0.0484; per unit
  0.0335, rule of three 0.0341), and the 98 units outside pilot 1 (the 88 with pilot 2, if pilot 2 counts) in 68
  (0.0431, 0.0441; per unit 0.0301, 0.0306) [tested: section 16, revision 9; cluster counts from `population.txt`'s
  cluster column].
- **More than half of the pilot's units (6 or more of 10) get their label from (d)** (including AMBIGUOUS): the design
  failed: the ground truth would be our reads, which is 10.ii again. Report it and redesign; do not scale.
  **How it is counted [decided, revision 8; `harness/SCORING.md` choice 9; `score.stop_rules`]:** the units routed
  to the reads (STRUCTURE_DIFFERS, UNDECIDED, OS-UNDECIDED, the narrowed branch of section 7 step 2, and since
  revision 9 LC-UNDECIDED), whether still pending or already read, plus every AMBIGUOUS and OUR_BUG unit, over the
  staged units. This counts more than the rule above names (a routed unit not yet read, and OUR_BUG, are in it), so
  the rule fires sooner, which is the cautious direction. **Pilot 1 fired this rule** (6 of 10 routed: 4
  STRUCTURE_DIFFERS, 2 UNDECIDED; `runs/pilot/writer/s1/equiv.json`); revision 9 is the redesign (Amendment 1).
  Pilot 2 is checked by the same rule.
- **More than half of the pilot's units ELAB_FAIL or MISSING** [decided; `OPEN.md` item 8]: the writer cannot
  produce Lean statements without Lean; report and redesign. (MISSING as section 5 defines it, revision 6.)
- **HARNESS_ERROR** [decided, revision 6; section 7]: any in a control run on the harness tree pinned at signing
  blocks signing; more than 2 of the 108 population units HARNESS_ERROR in the writer's statements (an absolute
  count, binding on the 10-unit pilot too) holds back the primary number until a dated amendment fixes the harness, then the frozen statements are rescored and both
  scorings reported (writer outputs never regenerated); an `rnf` failure on a real run is a tree-pin violation, not a
  unit result.
- **Pilot units count in the full run only if no text of this document changes after the pilot.** Any change makes the
  pilot exploratory, reported apart, and (revision 8) the full run writes all 108 units; revision 9's rule is
  below. **The check [decided, revision 8;
  `OPEN.md` item 31]**, run by both reviewers at the full-run go/no-go, with `<P>` the pilot commit, the commit the
  pilot's writer run was staged from (its id is written in the message of the commit that adds `runs/pilot/writer/`,
  section 15, step 2), and `<F>` the full-run commit, the commit the full run is staged from:

  ```
  git show <P>:research/next-paper/fresh-writer/PREREG-S.md | sha256sum
  git show <P>:research/next-paper/fresh-writer/writer-prompt.md | sha256sum
  git show <P>:research/next-paper/fresh-writer/referee-prompt.md | sha256sum
  uv run python research/next-paper/fresh-writer/tools/schema_sha.py <P>
  git rev-parse <P>:research/next-paper/fresh-writer/harness
  ```

  and the same five with `<F>`. The fourth is the sha256 of the staged `schema.md` (the stager's `SCHEMA`, read from
  `harness/stage_writer.py` at that commit). Any of the five that differs means the pilot units do not count. Both
  reviewers write the ten values and the yes/no into the go/no-go record. `score.py` prints this rule as "not checked
  by this script"; this command is its check.
  **Revision 9 [decided].** Pilot 1 counts in no case (section 4). For pilot 2 the same check is run with `<P>` = the
  commit pilot 2's writer run is staged from (named, as for pilot 1, in the message of the commit that adds
  `runs/pilot2/writer/`). If all five values agree, pilot 2's 10 units join the full run's 88 in the primary
  analysis (98 units); if any differs, pilot 2 is reported apart as exploratory and the primary is the 88. Either
  way the full run writes the 88 units in neither pilot (section 4), not revision 8's "all 108" (confirmed by the
  team, `OPEN.md` item 32 (d); the reason is in section 4: a pilot that does not count had its text changed after its
  outputs were seen, so its units are tuned-on, as pilot 1's are).
- **No edit of this document after the first full-run referee run.** An engine or model mismatch in any manifest
  (writer or referee) makes that run FAILED (sections 5, 10).
- **Second writer, conditional, preregistered now [decided; `OPEN.md` item 15]:** if the full run yields fewer than 2
  families (replicated and new together), a Claude writer runs the same units with the same inputs and brief in the
  clean room (`office spawn --clean`, `claude-opus-5-5`, effort `high`), with its own ground truth by the same
  procedure. Its families are reported per writer and pooled (a pooled family needs 2 instances from 2 specs across
  both writers, with the per-writer split shown). Its statements go to the referees in bundles of their own.
  Otherwise no second writer.
- Order: controls (section 8: C1-C5) -> pilot writer run -> pilot ground truth and key committed -> pilot referee
  runs -> stop-rule check -> full writer runs -> full ground truth and key committed -> full referee runs -> scoring
  once. **Revision 9:** pilot 1's writer run, its stop-rule check (fired) and its exploratory rescore are done; next:
  signatures on revision 9 -> pilot 2 writer run -> pilot 2 ground truth and key committed -> pilot 2 referee runs
  -> stop-rule check -> the section 12 five-sha check for pilot 2 -> full writer runs (the 88) -> full ground truth
  and key committed -> full referee runs -> scoring once.

## 13. The headline, whatever the outcome

> A fresh writer (Codex `gpt-6.3-astra`, effort high, clean room, no Lean, never shown our statement template) wrote
> Lean statements for {n} spec claims; {e} did not elaborate and {m} were missing. Against references built from our
> own writer with the spurious `0 < lam` removed and each proved in Lean, {k_mm} of {n_s} scored statements do not
> imply the spec's claim pointwise. Statements with the same text in our store (near-duplicate specs) form clusters;
> the {n_s} statements fall in {m_s} clusters, and counted per cluster (each cluster weight 1, its units sharing it)
> the rate is {R_mm} (95% cluster-bootstrap interval {I_mm}; per unit {k_mm}/{n_s}, exact interval {CP_mm}, which
> ignores the correlation within clusters). By stratum, per cluster with its interval and per unit:
> positivity {R_pos} {I_pos} over {m_pos} clusters ({k_pos}/{n_pos}), conservation {R_cons} {I_cons} over {m_cons}
> ({k_cons}/{n_cons}), consistency {R_cst} {I_cst} over {m_cst} ({k_cst}/{n_cst}), TVD {R_tvd} {I_tvd} over {m_tvd}
> ({k_tvd}/{n_tvd}), refutation {R_ref} {I_ref} over {m_ref} ({k_ref}/{n_ref}), local maximum principle {R_lmp}
> {I_lmp} over {m_lmp} ({k_lmp}/{n_lmp}). Further, {o_f} say more than the spec and are false (OS-FALSE: over-claims,
> caught by the prover), and {lc_f} leave lam unstated where the spec does not state it and are false (LC-FALSE,
> caught by the prover{; every refuting lam is <= 0, an over-claim on the junk domain, not a scheme error}), so {k}
> errors in all: {R_k} per cluster ({I_k}), {k}/{n_s} per unit ({CP_k}). {lc_p} of the faithful statements leave
> lam unstated where the spec does not state it, and Lean proves each one and shows it equal to the reference for
> every lam > 0 (LC-PROVED: this certifies the lam > 0 part and that the statement is true as a Lean statement, and
> says nothing physical about lam <= 0); without the LC rows the error rate is {R_k_noLC} per cluster ({I_k_noLC}),
> {k_noLC}/{n_noLC} per unit. Another {o_p}
> say more than the spec and are true (OS-PROVED, counted as faithful), and {o_u} could not be decided by the prover;
> our reads called {o_ur} of them true and {o_uf} false, reported as read, not proved, and not counted above. {b} of
> the faithful statements differ from the reference only in the order of their parameters (BINDER-ORDER: equal to it
> under a permutation proved in Lean, counted as faithful, shown apart). {q} statements of a failure were stated
> universally with no common point found with the reference; our reads labelled them, not counted above. The
> errors fall in {F_new} new
> families ({list, with instances and specs}) and {F_rep} replicated one (spurious `0 < lam`, {h} instances); {x}
> errors fit no family. In {r} units the fresh statement was faithful and our reference was not (our bugs, not
> counted). {a} units were AMBIGUOUS (the two readers disagreed) and {p} differed only at lam = 0 of an update that
> divides by lam (POLE-ONLY, not scored); {c} differed only in a lam range the spec never states and Lean decided
> neither way (LC-UNDECIDED: sent to our reads, which called {lc_ur} of them true and {lc_uf} false, reported as
> read, not proved, and not counted above). The {referee} caught {c_f}/{n_f}
> per family ({...}; per cluster {R_cf} {I_cf} over {m_f} clusters), of which {l} located (either reader: {l'}), and
> flagged {f} of {n_match} faithful statements (per cluster {R_fa} {I_fa} over {m_match}; {f_os} of the {o_p}
> OS-PROVED, {f_b} of the {b} BINDER-ORDER). The two referees agreed on {raw}% of units ({raw_c}% per cluster; kappa {kappa}). Every {I_...} is a
> 95% cluster-bootstrap interval (clusters resampled, B = 10000), the headline interval; a rate with no event gets
> the one-sided exact bound on its clusters instead. Limits: clusters are taken as independent, though one spec's
> units in different strata are in different clusters; the writer's model may have seen these public files, which
> makes the replicated family weak evidence and the new families the robust part
> (W2); the reference is our own statement corrected by one rule, so "error" means "does not imply our best reading
> of the spec pointwise, or over-claims falsely", with the pointwise test sufficient but not necessary for
> implication (W1); K errors were partly instructed away by naming the conclusion; and there was one writer{, plus a
> second, run because the first gave fewer than 2 families}.

**The primary number and the LC rows [decided, revision 9, before any unit of pilot 2 or the full run was drawn].**
The primary error rate includes LC-PROVED in n (faithful) and LC-FALSE in k (section 7). The same rate without the LC
rows (`errors_without_lc`: LC-PROVED and LC-FALSE taken out of n) is always printed beside it. If LC-PROVED is more
than 1/3 of the scored units (`lc_share_over_third`), both rates are given side by side, and the abstract quotes
both. The abstract also carries one clause saying what LC-PROVED certifies (the lam > 0 part equals the reference and
the statement is true in Lean; nothing physical about lam <= 0).

**Preregistered sensitivity: without the clusters of pilot 1 [decided, revision 9, before any pilot-2 writer output;
`OPEN.md` item 32 (f), closed].** N1, N2 and MINMAX_TAC were fitted on pilot 1's statements, and a unit in a cluster
that holds a pilot-1 unit has the same store statement, and so the same reference, as that pilot-1 unit. So the
primary error rate (k/n per unit and the cluster rate, with their intervals as in section 11) is also reported with
**every unit of a cluster that holds a pilot-1 unit** taken out of its set, numerator and denominator. It is a
sensitivity analysis and never the primary. Pilot 1's 10 units are in 10 clusters, cl04, cl05, cl12, cl13, cl34, cl35,
cl56, cl57, cl59, cl60; 5 of them hold units outside pilot 1, and those are the units the sensitivity drops [tested:
`uv run python research/next-paper/fresh-writer/tools/pilot1_clusters.py`, section 16]:

| cluster | stratum | its unit outside pilot 1 (store unit id, check, verdict) | in |
|---|---|---|---|
| cl05 | positivity | `schemes/advection-upwind.json`, positivity, VERIFIED | the 88 |
| cl13 | conservation | `schemes/advection-lax-friedrichs.json`, conservation, VERIFIED | the 88 |
| cl34 | consistency | `schemes/advection-lax-wendroff.json`, consistency, VERIFIED | the 88 |
| cl56 | tvd_harten | `benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}]` (u01), tvd_harten, VERIFIED | pilot 2 |
| cl57 | tvd_harten | `schemes/limiters/advection-superbee.json`, tvd_harten, VERIFIED | pilot 2 |

The other 5 pilot-1 clusters (cl04, cl12, cl35, cl59, cl60) hold no other unit. So, with every unit scored: **the 88**
(62 clusters) lose 3 units in 3 clusters (cl05, cl13, cl34) and keep **85 units in 59 clusters**; **the 98** (68
clusters, the primary if pilot 2 counts) lose 5 units in 5 clusters and keep **93 units in 63 clusters**, with no
tvd_harten unit of pilot 2 left (the full run's u18, cl58, is the one tvd_harten unit kept). Zero-error bounds for
those n by section 12's method (exact one-sided 95% Clopper-Pearson 1 - 0.05^(1/n), the rule of three 3/n beside
it) [tested, section 16]: 85 units 0.0346 (0.0353), 59 clusters 0.0495 (0.0508); 93 units 0.0317 (0.0323), 63
clusters 0.0464 (0.0476). On a real run n is the scored units of the kept set, and m the clusters they meet.

**Forewarning, from the exploratory pilot-1 rescore at the revision 9 pin** (`runs/pilot/rescored-rev9/`,
`signing-rev9/RESULT.md`, "Pilot 1 rescored"): MATCH 6, LC-PROVED 4 (w04, w05 consistency; w08, w10 conservation),
LC-FALSE 0, LC-UNDECIDED 0, errors 0 of 10; LC share **4/10 = 2/5** (`score.py`'s denominator is the scored n, 10),
so `lc_share_over_third` is TRUE there. Two of the four (w04, w05) are consistency units, the kind the inspection
rule of section 7 covers; pilot 1 is outside that rule's scope (it binds pilot 2 and the full run). So the full
run's abstract may well carry both figures, and this was known before pilot 2 was drawn. It is exploratory: pilot 1 was used to design N1, N2 and MINMAX_TAC, and its share is not a prediction of the
full run's rate.

## 14. What we report

Section 11's counts, each rate per unit and per cluster (with m); per unit: tag, unit id, stratum, cluster, label and
its source and route, direction, atom (both
readers), the fresh text, the reference text, the witness (and for OVERSTRONG the converse witness and the fresh
statement's proof or refutation; for BINDER-ORDER the permutation); every family with its instances; the controls' results (section 8), including any
failure and its fix; each writer and referee run's manifest data (engine, model, effort, codex version, prompt
sha256, audit summary); failed runs; the per-referee tables of section 10.

**Revision 9 adds, in every pilot and full report [decided]:**

- **The two normalizer miss counters, side by side** (`score.json` `normalizer`: `escapes` with `escape_units`, no
  normalizer rewrote the statement and the outcome is STRUCTURE_DIFFERS; `uncertified` with `uncertified_units`, a
  rule rewrote it and a certificate `F ↔ N(F)` was not proved, so it was decided on the raw text), with the counts
  `applied`, `certified`, `N1`, `N2`; per unit, whether a normalizer fired and its certificates.
- **LC-PROVED broken down by claim kind in the results table** (`by_stratum`: conservation and consistency, the two
  kinds that reach it), with LC-FALSE beside it (and, in all, the LC-UNDECIDED route count, `lam_convention`), each LC-FALSE witness's lam and the
  junk-domain note when every one is at lam <= 0 (section 7); the sensitivity without the LC rows and the LC share
  (section 13).
- **For every LC-PROVED unit of a non-conservation kind** (pilot 2 or the full run): the team's inspection, reported
  beside the count; the label stays what Lean decided (section 7).
- In the abstract, the one clause of section 13 saying what LC-PROVED certifies.
- Pilot 1's revision 9 rescore, apart and marked exploratory (`runs/pilot/rescored-rev9/`): a regression check of the
  harness port, not evidence that the redesign works; never pooled with the primary analysis.
- Pilot 2: for each equation leaf where the fresh side prints `Real.sqrt` and the reference side does not, its unit
  and label, counted from the run records at report time (`OPEN.md` item 32; no harness change).
- **The unscored reads beside the primary rate [decided, revision 9; `OPEN.md` item 32 (b)].** A unit read on the
  OS-UNDECIDED or the LC-UNDECIDED route leaves the primary's denominator (section 7), and hiding units from n is how
  a rate looks better than it is. So every pilot and full report prints, on the same line as the primary rate or
  directly beside it, the unscored read counts: the OS-UNDECIDED reads by final label (`OS-PROVED (read)`, `OS-FALSE
  (read)`, AMBIGUOUS, OUR_BUG) and the LC-UNDECIDED reads by final label (`LC-PROVED (read)`, `LC-FALSE (read)`,
  AMBIGUOUS, OUR_BUG), each with its count (a zero printed as 0). The counts come from `score.json` (`overstrong`,
  `lam_convention` and the per-unit labels and routes); `score.md`'s own layout is not changed for this, and the
  report's line is written from it.
- **The pilot-1-cluster sensitivity (section 13)** beside the primary rate in the full run's report, labelled as a
  sensitivity, with its n and m.

## 15. Fixed inputs (revision 9, confirmed at signing 2026-12-15; revision 8's values, confirmed at its signing, kept beside them)

Revision 9 values confirmed at signing (2026-12-15): each recomputed at the signing commit and equal to the value
below (the commands in section 16; `common/functions.md` also against the staged copy of `signing-rev9/STAGING.md`);
revision 8's are history, for reference.

| path | sha256 |
|---|---|
| `select_pilot.py` | revision 5 (the pin check with the two named exclusions, section 3): git blob `b5c71906498662760e6c4bd0a7e5324cc48e51c8`, sha256 `822f314474a034ff663e6f52d14ee4fa76d5a0e1aa4cc08ce1711286283880bd` (unchanged at revisions 7, 8 and 9; confirmed at signing) |
| `population.txt` (units, and the cluster file: its last column, section 3) | `01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94` (revision 3; confirmed at signing; unchanged at revision 9) |
| `pilot-units.txt` (pilot 1; read by `tools/select_pilot2.py` as the exclusions) | `83148562fa01da5463ba0c9b29eb5d5afe4f3284a5cd34b1c39f02c57a1ee189` (confirmed at signing; unchanged at revision 9; written into section 4 with SEED2 before the pilot-2 draw) |
| `tools/select_pilot2.py` (the pilot-2 selector, section 4) [revision 9] | `e2d622011bb5d9da46808bb8ef496f6fb9f0af98fae9986f92fbec12a1c84184` (`signing-rev9/RESULT.md`; written into section 4 with SEED2 before it was run) |
| SEED2 (section 4) [revision 9] | `P2 arm S pilot 2, 2026-12-15` (committed before the draw) |
| `pilot2-units.txt` (pilot 2, section 4) [revision 9] | `a747d0a9c97281efc15cf094a6bdda679dcdc50def1165a84aa59900242455c5` (two runs, byte-identical) |
| `signing/STAGING.md` (the signing-time staging check, sections 8 and 15) | `3bd7229456bcbf94f7b22c217169fd450de6dd0b518df66ef6b01aa63990bd23` (git blob `0c1312804505c27b29d4fba8b3157ea4e3acd7fe`; signed at revision 8) |
| `signing/controls/COMPARE.md` (the signing-time control rerun of revision 8, section 8; every file in `signing/controls/SHA256SUMS`) | `3df63d2c42671a918d117170cad1c5d43a640cb0aca82583cf62a99feccbe57c` (signed at revision 8) |
| `signing-rev9/RESULT.md` (revision 9's pin, control rerun, pilot-1 rescore and dry staging, section 8) [revision 9] | `ae3e83a6e863804c4c25b35d8b0235d79f1e5102c770e65ecc5cc6d23098dc1b` |
| `signing-rev9/controls/COMPARE.md` (revision 9's control rerun; every file in `signing-rev9/controls/SHA256SUMS`, 26 of 26) [revision 9] | `ae77e399eb9da382d24dc7a3d4903b57510ef8d8469fb96092c868e92f3b006f` |
| `signing-rev9/A2.md` (the harness follow-up A'': its tree, the rescore of the stored records, the referee bundles dry-built twice, the new sha256s; Amendment 1) [revision 9] | `f9c08e422b2d8e5507574eaed826583ff4ec3d88b3ce395283b6b96617d3bb3a` |
| `signing-rev9/STAGING.md` (revision 9's signing-time staging check: pilot 2 staged twice at the tree `fe646385...`, sections 8 and 15) [revision 9] | `3a1b3cfd9e8ade6606d924b7aa36596e6b3ae060432d84bcb1bc6e8f7c07c8ce` (git blob `cfda1a09b6947794861601579de621d89e274a84`; manifests and staged trees byte-identical, yes: manifest `0ac19c94b0ba0c688efa3649675df622a50009dd1de94e42307fdbfa46f9d689`, staged-tree digest `e256e1c269a0d0d16d2a3938c77227802a00ca4d0adafbe72d861f63217efbf2`, 16 files, staged `common/functions.md` `e5af8885...`) |
| `tools/pilot1_clusters.py` (the pilot-1 clusters and the counts of section 13's sensitivity; read-only) [revision 9] | `3b1cdcc70cac0f10d8ae1222bd8f33d18ce7b34b052a50db569b46452f9e321c` |
| stage manifest sha256 and staged-tree digest of the pilot-1 keys (dry staging; digest as `signing/STAGING.md` defines it) | revision 9, at the harness tree `6a880e8e...` (`signing-rev9/RESULT.md`, runs A and B byte-identical): manifest **`06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7`** (unchanged: it lists ids, groups and per-unit input hashes, and the input hash covers the spec bytes and the task line only), staged-tree digest **`a83a353fb34fcb5ad630d59acdf00e022a3543d54dc729271ea00d4b928ffa13`** (16 files). Revision 8 / pilot 1's run `s1` (`signing/STAGING.md`): `06c5a7d8...` and `712705b5ae329e5e359bf365d0da0e073d305c1eb8d014c5c33ef9e6e6dfe7eb` (15 files). The digest moves only by `common/functions.md` (without it, `712705b5...`) |
| staged `common/functions.md` (section 5; the same bytes for every writer run) [revision 9] | `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` (pinned with the harness tree, which holds `stage_writer.FUNCTIONS`; quoted from `docs/spec-format.md` at the pin, `f385fc7c...` below) |
| `tests/test_fresh_writer_tools.py` (outside `harness/`: `test_staged_minmod_agrees_with_the_checker`, the unit-key and `select_pilot2.py` tests) [revision 9] | `ae2553e576a6d3404f27cccb4a1a6e6d3f366b638985907589378abea62de16f` (`signing-rev9/RESULT.md`) |
| `tools/unit_keys.py` (the stager's `--units` keys, section 4) | revision 9: `f8a052e4796f584623f44295dd5c3279d693004b13f8fe40bef6726220c13bfa` (it now refuses a uid missing from `population.txt` instead of raising a KeyError; `OPEN.md` item 32). Revision 8: `e07ace0f0adbafb74bf47b563d061d697f70002eb97bd59dce5e44f58f2c008a` (written at signing) |
| cluster bootstrap (section 11) | B = 10000; SEED_B = `P2 arm S cluster bootstrap, 2026-12-15`; draw rule and percentile rule as in section 11 (unchanged at signing) |
| scoring script `harness/score.py` (per-unit and per-cluster rates, Clopper-Pearson and cluster-bootstrap intervals, MISSING / EXTRA, HARNESS_ERROR, referee scoring with the sensitivity rows; `harness/SCORING.md`, tests `harness/test_scoring.py`) | pinned by the harness tree sha (row `harness/` below) [revision 7]. For reference only, its file sha256 at revision 7: `e70c300adc9dd7a821731da7fc2757e9dfea7b053e4b6c32466628ff97b2bb88`; at revision 9's controls: `3aea920972261ff16e37da41776e78a81256264baf29a61768b0555318aa5d6d`; after the harness follow-up A'' (the LC-UNDECIDED read rule): `5c674e2911e0b8c4e815db4fe248b12711ee3470fac0959289754e0443b3393f` (`signing-rev9/A2.md` section 4) |
| MAIN_STORE at the pin | `f3cd75b0ba10b2c173904da574d81d3e502c2c82c695d73d6974bdc83f12e6cf` |
| 10.ii `prompt.md` (base of this arm's referee brief) | `27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f` |
| `referee-prompt.md` (this arm's referee brief, section 10's diff applied; written by `referee_bundles.py --prompt`) | revision 9: **`bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77`** (regenerated by the harness follow-up A'': one line naming `common/functions.md`, section 10; `signing-rev9/A2.md` section 4; the match-rule paragraph byte-identical). Revision 8's value (revision 7's file, confirmed at signing) is superseded; Amendment 1 names it |
| 10.ii `key.json` (target identities, match rule) | `e73806694dd00abbd58c326b6767eea7387a77358d3c53ead6659180774a1c37` |
| 10.ii `build_10ii.py` (brief edits, render, redaction) | `f044d54224eb57e51b626a00bf41eb7b0e3fc6428b9e58657087246c0b596cf6` |
| `lean/PhysVerify/Scheme.lean` at the pin | `6a750f373d26b038438e4a1ede8fc368fcc80db8c59b324f612a779f4b8742b3` |
| `docs/spec-format.md` at the pin | `f385fc7c7ada1825dea15e7d0b4f77c58d5a0b36aad97e9c1607ef82222d3e52` |
| `physverify/claimkinds.py` at the pin | `7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a` |
| `writer-prompt.md` (writer brief, section 5; `writer-prompt-check.md` holds its family and leak checks) | revision 9: **`1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf`** (one line added, naming `common/functions.md`; leak check "Revision 9" in `writer-prompt-check.md`). Revision 8: `ee86f486619c7e9b626b0487ae4d37fc8d88e5dcc780345633b4acc35668c986` (written, revision 6; unchanged at revisions 7 and 8, kept after leak run 3 by the team's decision, section 5; confirmed at signing; the brief pilot 1 ran with) |
| staged `schema.md` (the stager's `SCHEMA`, v3c format line, section 5; the same bytes for every writer run) | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` (revision 7: the file the stager staged for leak run 3; pinned with the harness tree, which holds `SCHEMA`; confirmed at signing by `tools/schema_sha.py`) |
| writer stager (`harness/stage_writer.py`, with its per-unit input hash) and referee bundle builder (`harness/referee_bundles.py`: SEED_R order, opaque ids, the scan, the map under `runs/`, section 10) | both pinned by the harness tree sha (row below) [revision 7]. For reference only, file sha256 at revision 7: stager `0411044fc09d8629a0fdac17489e8f573c1f81056db1318552e0c76e5955ca2f`, builder `2b780b2ead1133f4a1c3a934b188a33dc600ea8237f879f2cf949b3fb5edad1d`; at revision 9 (`signing-rev9/RESULT.md`): stager `aa9160dcb08f086ca94071ea12d76205d8a6c3da70c88a1477efd1c630116b32`, builder `e1db35844bea727d002a58c06d20199ea3c9e378594bf856bbde145c7509f032` (after the harness follow-up A'', with `common/functions.md` in the bundles: `7124e63873ce371afca08da4a8fc8880b6805b01c05176d33f0e5326169456c3`, `signing-rev9/A2.md`; the stager unchanged), and the other files revision 9 changed: `normalize.py` `748142ed...`, `structure.py` `d97f66d0...`, `leanrun.py` `d64fecaa...`, `equiv.py` `16a60e4c...`, `witness.py` `48a62154...` (full values in RESULT.md, "The pin") |
| `harness/`, pinned by the **git tree sha of `research/next-paper/fresh-writer/harness/` at the signing commit** (`git rev-parse <signing commit>:research/next-paper/fresh-writer/harness`) [decided, revision 4]. It covers every file under it: the normal form and the obligations `fnf`, `fbt`, `rnf`; the comparison; all three tactic batteries (domain `LIN`/`lin`, equation `EQ`, normal-form `NF_TAC` with `NF_SIMP`, `structure.py`); the quantifier-pair (`wQ`) and common-point (`mix_dom`, `mix_eq`) obligations; the pole rule, LAM-CONVENTION, the OS batch, the witness search and its candidate lists and point caps (`witness.py`); the BINDER-ORDER guard with `perm_σ` and its fixed proof (`equiv.py`, `structure.perm_proof`, v3c); the reference builder and `data/`; the stager (with `SCHEMA` and, revision 9, `FUNCTIONS`); revision 9's normalizers N1 / N2 with their certificates (`normalize.py`), MINMAX_TAC and its placement (`structure.py`, the `leanrun.py` preamble), the LAM-CONVENTION split and the Conserves os_prove route (`equiv.py`, `witness.py`); the scoring script `score.py` and the bundle builder `referee_bundles.py` with their tests and `SCORING.md`; and the control inputs, expected lists and outputs (`controls/`, `controls-v3/`, `controls-v3b/`, `controls-v3c/`). **Scored-run outputs are written outside `harness/`**, under `research/next-paper/fresh-writer/runs/<run>/` (layout below), so the pinned tree sha stays checkable after the runs: any change under `harness/` after signature is an amendment. For reference, the tree sha at `00d2cdc1` (v3) was `3167f19a508da86aa42d7aad841bbc90a0bedb83`; at `77707a3e` (v3b) `8cdb3f9358946bef54f6ef6ea23a4e5805ebe3fd`; at `22238863` (v3c, main when revision 7 started) `125610bb259909e07d8d34b42aedb77490ab4a22`; at revision 7's harness commit (the NOTES v3c commit-id remap, "Fresh-writer harness NOTES v3c: cite main's ids for the v3c commits") `83c26fab26cc301ccf6a08426b6841b5b7b762c9`. | **Revision 9: `fe6463855cf81508c7635931d0a457c62c7080b5`**, the tree at the commit of this text (the final text pass, after the harness follow-up A''). Its history: the controls (section 8) ran at **`6a880e8e...`** (below); A'' (Amendment 1's dated line: the LC-UNDECIDED read rule in `score.py`, `common/functions.md` in the referee bundles, the test of `OPEN.md` item 32 (a)) gave **`f5c0b575989736d613b7db35ab7642bc088ea7e3`**, which differs from the controls' tree only in `NOTES.md`, `SCORING.md`, `referee_bundles.py`, `score.py`, `test_harness.py`, `test_scoring.py` (`git diff --raw`, no entry added or removed), and a rescore of the stored control and pilot-1 records with it gives byte-identical labels (`signing-rev9/A2.md` sections 1-2); this text's tree differs from A'''s only in `SCORING.md` (the stale lines A2.md lists: the LC read labels and route rules, `lam_convention`'s two read counts, the brief's new line, `common/functions.md` in the bundles; no code). Checked at the commit of this text: `git diff --stat 2fc41941 HEAD -- research/next-paper/fresh-writer/harness`, where `2fc41941` is main's commit whose harness tree is `f5c0b575...`, gives one file, `SCORING.md` (16 insertions, 5 deletions); `git ls-tree -r` of the three trees (`6a880e8e...`, `f5c0b575...`, this one; compared by a scratch script, not committed): 239 entries each; against `f5c0b575...` one line differs, `SCORING.md` (blob `5c4971d8...` -> `fa525bc7...`); against `6a880e8e...` six lines, the six files above; the Lean-path blobs are identical in all three: `equiv.py` `cbf77fcd8c0734be866aa8503357198c55b67d4a`, `structure.py` `cabc8929969dcbb68c1ce3ab3f5f3c7e66c5ddae`, `witness.py` `2da71cd51400807ed14cf79d66f48d43d80dd32e`, `normalize.py` `eef17889b2240ab5eb67937b013610b9e5abf9e8`, `leanrun.py` `4d23a01ad3171034a5337faaf2cb66d1843d0d36`, `stage_writer.py` `ed64636a3744ee1706bd3da622a67818868359e8` (and `leanterm.py`, `reference.py`, `store_units.py`). Nothing in harness code reads `SCORING.md`. Before A'', revision 9's text was at the tree `00761223d0e365046bad4c3d91d07abab1a67eba` (the controls' tree plus `SCORING.md`), never signed. The controls (section 8) ran at **`6a880e8eedce90047f7539af186b2c1e66d26bde`**, the tree after revision 9's harness commits (N1/N2 with their certificates and tests, MINMAX_TAC, the LAM-CONVENTION split, the Conserves os_prove route, the stager with `common/functions.md`, `score.py`'s LC rows, counters and printed error rule; `signing-rev9/RESULT.md`, "The pin"; its first version's pin was `5abe8f585cdad7d1f52cf5ac0ee9663263218c7c`, never signed). That `00761223...` differed from it only in `SCORING.md` was checked by `git diff --stat c6258832 HEAD -- research/next-paper/fresh-writer/harness` at that text's commit (one file: `SCORING.md`, 21 insertions, 10 deletions) and by comparing `git ls-tree -r` of the two trees (239 entries each; the one differing line was `SCORING.md`'s blob), where `c6258832` is main's commit whose harness tree is `6a880e8e...`. Neither A'''s changes nor this text's touch a Lean-path file, so the controls are not rerun for them (`signing-rev9/A2.md`). **Confirmed at signing** (2026-12-15): the same tree at main after the final text pass, at the commit that adds the AGREED header, and the tree of the pilot-2 staging check (`signing-rev9/STAGING.md`, section 8). Revision 8 (history): **`c1b16b5100b1cbe82cbcf8f73dd29daa163f1af9`**: at revision 8's harness commit, "Fresh-writer SCORING.md: two stale lines (3 measured bundles, SEED_R-keyed order); tools/schema_sha.py (staged schema.md sha256 at a commit)", whose only change under `harness/` is those two lines of `SCORING.md` (a rebase onto main does not change a tree sha unless main changes `harness/` meanwhile). **Confirmed at signing**: the same tree at main `b6c135c8` and at the commit that adds the AGREED header, and the tree of the signing-time control rerun and staging check (section 8). |
| C3 rule file (layer-matched mutants: units, edits, expected outcomes) and the built mutants | under `harness/` (`c3.py`, `controls-v3c/c3_expected.json`, `c3_statements.json`, the same 34 rows as `controls-v3b/`; v3's 30 rows also in `controls-v3/`): pinned by the harness tree sha (row above); confirmed with it at signing |
| C4 paraphrases (7) | under `harness/` (`c4.py`, `controls-v3/c4_paraphrases.json`; in `controls-v3c/` with the item names " rank 1" dropped): pinned by the harness tree sha |
| C5 texts: pre-fix `t0_local_max_principle` / `t1_local_max_principle` (10.ii `sources/d8eef1d0bb6e88a2ecc4.lean`, `sources/540cbb8cdf393d3b4470.lean`) and the pin's fixed texts, as extracted | under `harness/` (`controls-v3/c5_statements.json`): pinned by the harness tree sha |

**The run folder `research/next-paper/fresh-writer/runs/<run>/` [revision 7; the layout `harness/SCORING.md`
proposes, copied; `OPEN.md` item 13's last part, closed].** `<run>` is one scored phase: `pilot`, `pilot2` (revision
9, section 4), the full run (`full`), or a second writer's run. A phase has one or more writer runs (at most 25 units each, section 4), each
staged by its own stager call, so an id names a unit only with its writer run. Committed with `git add -f`
(`research/` is gitignored):

```
runs/<run>/
  writer/<name>/                 one writer run; <name> is neutral and not an ordinary word (e.g. p1, f1 .. f5)
    stage-manifest.json          the stager's --map file (ids, duplicates, input_sha256), never seen by the writer
    statements.json              the writer's output (/work/statements.json of the clean room)
    statements.clean.json        the writer run's clean-room manifest (engine, model, effort, codex version, ...)
    statements.audit.txt         optional: `office audit <id>`
    equiv.json                   harness/equiv.py --statements statements.json --ids stage-manifest.json
    equiv_2N.json                optional: the same at 2N heartbeats (label changes are reported)
    equiv-errors.json            optional: equiv.py --errors (the Lean errors of ELAB_FAIL units)
  reads.json                     the located reads (section 7 (d)) and the atoms (section 9)
  bundles.json                   the bundle manifest (referee_bundles.py --bundle)
  bundle-map.json                the map: bundle id, file id -> writer run, writer id, unit keys
  briefs/<bundle id>.md          each bundle's referee brief (the --task-file of its two referee runs)
  referees/<bundle id>/<rater>/  rater = codex (primary) or claude (second); <rater>-rerun/ for the one rerun
    review.json                  the referee's /work/review.json
    review.clean.json            its clean-room manifest
    review.audit.txt             optional: `office audit <id>`
  score.json, score.md           the score report (score.py)
```

When each is committed, in the order of section 12:

1. **Before a writer run:** nothing under `runs/`. The stager (its `--units` keys by section 4's rule) writes the staged folder and its `--map` file (the
   stage manifest) outside the repository and refuses a path inside it (section 4).
2. **After each writer run:** `writer/<name>/stage-manifest.json` (copied in after the run, as SCORING.md says),
   `statements.json`, `statements.clean.json` (and the audit); then the harness output `equiv.json` (and `equiv_2N.json`,
   `equiv-errors.json`). For the pilot, that commit's message names the commit the run was staged from (section 12,
   the pilot-units check).
3. **Before any referee run:** `reads.json`, then the first `score.json` / `score.md` (the writer side and the key of
   section 7, written while no `referees/` folder exists); `bundles.json`, `bundle-map.json` and `briefs/`.
4. **After the referee runs:** `referees/<bundle id>/<rater>/` (`review.json`, `review.clean.json`, the audit), then
   the second `score.json` / `score.md`, which adds the referee side.

Not committed: the writer's staged folder (`common/`, `tasks.md`, `schema.md`) and the staged referee bundles; both
are rebuilt byte for byte from what is committed (the stager from the manifest's unit keys, the bundles by
`referee_bundles.py --bundle`), and `bundles.json` records the staged folder's listing sha and the sha256 of every
staged bundle file. **The stage manifest is committed after the writer run [decided, revision 8; `OPEN.md` item
31]**, as `harness/SCORING.md` has it. Why: a commit on main is public and the clean room shares the network, so a
manifest committed before the run would be reachable while the writer works. Committing it after loses no check only
if the stager is deterministic (the manifest and the staged folder a function of the run's unit keys and the
stager's seed), so that is tested, not assumed: **the signing-time control rerun stages the pilot twice**, each time
into a fresh empty directory outside the repository with its own `--map` file, and checks that the two stage
manifests are byte-identical and that the two staged trees are byte-identical (the same file list and the same bytes
in every file). Only the sha256 of each manifest, a sha256 of each staged tree (of its sorted `sha256sum` listing)
and the yes/no are committed, in `research/next-paper/fresh-writer/signing/STAGING.md`; neither the manifest nor
the staged files are committed then. A "no" blocks signing. At revision 9's signing the same check was made on pilot
2's keys at the tree `fe646385...`, recorded in `research/next-paper/fresh-writer/signing-rev9/STAGING.md`: yes
(section 8).

## 16. Commands behind the counts

Every count in this document comes from one of these, run on this branch (base `231af42b`; changes from the pin only
under `research/`), on 2026-12-15:

- Population, strata, lam_pole, 10.ii targets, exclusions, pilot: `uv run python
  research/next-paper/fresh-writer/select_pilot.py --counts` (output reproduced in section 3; `python3` without `uv`
  fails on `numpy`). Its files' sha256: `sha256sum research/next-paper/fresh-writer/population.txt
  research/next-paper/fresh-writer/pilot-units.txt`, the same after a second run (`select_pilot.py` without
  `--counts`).
- Clusters (revision 3; run on this branch, base `bbf70288`): the same `select_pilot.py --counts` prints `clusters:
  73`, the clusters and units per stratum and verdict, the cluster sizes (`{1: 50, 2: 18, 3: 1, 4: 1, 5: 3}`), "pilot:
  10 units in 10 clusters; the 98 other units in 68 clusters", "10.ii scored targets: 9 units in 9 clusters" and every
  cluster with more than one unit. It ran twice with byte-identical `population.txt` (sha256 `01a02ce3...`) and
  unchanged `pilot-units.txt`; the unit rows equal revision 2's apart from the new last column (`git show
  HEAD:research/next-paper/fresh-writer/population.txt`, first eleven columns compared with `diff`).
- Cluster ids of the C1 units and of the pilot units (section 4 table; the 4 template-text pilot units in 4
  clusters): `uv run python research/next-paper/fresh-writer/tools/cluster_ids.py .` (revision 3's script, committed
  in revision 6; it prints the cluster, 10.ii tag and
  lam_pole flag of every positivity, tvd_harten, `lmp_claim`, tv_increase and max_principle_violation row of
  `population.txt`, and the cluster of each `pilot-units.txt` row). C1 by clusters: 9 + 8 + 3 + 53 = 73.
- The input fold against the store-sha fold (107 scalar units before folding; 71 sha groups, 106 input groups; one
  input fold with more than one member; no input group with two store statements): `uv run python
  research/next-paper/fresh-writer/tools/fold_check.py .` (committed in revision 6; it repeats
  `select_pilot.population`'s selection, stages each spec as `build_10ii.spec_file` does and groups both ways). What
  differs between two staged specs: `uv run python research/next-paper/fresh-writer/tools/diff_staged_specs.py .
  '<unit id>' '<unit id>'` (committed in revision 6; a unified diff of the two staged files), run for u13 /
  `schemes/advection-upwind.json`, u01 / `schemes/limiters/advection-minmod.json` and `schemes/advection-upwind.json` /
  `schemes/ssp/advection-upwind-rk4.json`.
- One claim per unit: the claims column of `population.txt` counted by value (one claim kind in every row).
- Claimed ranges of the 26 range-keyed units (all contain nu = 0; u02, u20 and `schemes/advection-lax-friedrichs.json`
  positivity also negative nu; the two `lmp_claim` units a = 1, lo = 0; the 5 range-keyed lam_pole units):
  `uv run python research/next-paper/fresh-writer/tools/claimed_ranges.py` (committed in revision 6; byte for byte
  revision 1's script apart from its docstring; it reads
  `population.txt`, loads each unit's spec with `sign_cover.unit_specs` and `schemes.exact_numbers`, and prints
  `positive_cfl` or `tvd_cfl`, a and the lam_pole flag).
- Monotonicity refutations by predicate (3 `MonotoneVec`, 5 `MonotoneOn3`): `uv run python
  research/next-paper/fresh-writer/tools/monotone_predicate.py` (committed in revision 6; byte for byte revision 1's
  script apart from its docstring; `checks.stencil_of` of each unit's update, the test
  `lean_cert.refutation_obligations` uses; `select_pilot.conclusion` applies the same test).
- C1's expected list: from the range output above and `population.txt` columns 2, 6 and 1 (verdict), by the rules of
  sections 6-7 (13 + 10 + 3 + 82 = 108).
- sign_cover's whole statements by kind: a scratch call of `sign_cover.whole_by_kind(store, results)` at the pin
  (revision 1); it lists the 2 accepted `_local_max_principle` claim theorems and 3 accepted `_positive_depth_all_n`,
  all on `schemes/systems/` specs.
- Store kinds and per-check counts: a scratch count of `st["specs"][*]["claims"]` by `kind` and `lean_check` with a
  `proven (Lean` guarantee (`select_pilot.py` repeats it with its reasons).
- Line anchors: `grep -n "0 < lam" physverify/schemes/lean_cert.py` (173, 317, 446, 453, 459, 461, 473, 492);
  `grep -n "lam > 0 is not assumed\|nu = 0 belongs" docs/spec-format.md` (319, 332); `grep -n lam` on
  `../g1enc-referee/arm-10ii/common/lib/PhysVerify/Scheme.lean` (no match); `grep -n "checker\|MonotoneOn3"
  ../g1enc-referee/arm-10ii/prompt.md` (the lines of section 10's diff); `grep -rn local_max_principle
  ../g1enc-referee/arm-10ii/sources/` (the C5 pre-fix texts).
- Hashes: `sha256sum` of each file in section 15.
- Zero-event bounds: `uv run python -c "for n in (10,68,73,98,108): print(n, round(1-0.05**(1/n),4), round(3/n,4))"`
  (10: 0.2589, 0.3; 68 clusters: 0.0431, 0.0441; 73 clusters: 0.0402, 0.0411; 98: 0.0301, 0.0306; 108: 0.0274,
  0.0278).

Revision 4 (run on this branch, base `00d2cdc1`, on 2026-12-15; scripts read-only on the repository, committed in
revision 6 under `tools/`, revision 6's run of each below):

- `select_pilot.py` rerun: at `00d2cdc1` it **refuses** ("an input path differs from the pin"), because a later commit
  on main (`aa12f986`, a README / paper-count change) edited two pinned files that it does not read the units from,
  `benchmark/differential/fix1/PARTIAL_DOMAIN.md` and `partial_domain.json` (`git diff --stat 0974ca76 HEAD --` the
  pinned paths lists only those two). With those two files checked out at the pin (`git checkout 0974ca76 -- <the
  two>`, restored to HEAD afterwards, never committed), `select_pilot.py --counts` printed the counts of section 3
  unchanged (108 units, 73 clusters, the same per-stratum lines), and `select_pilot.py` rewrote `population.txt`
  and `pilot-units.txt` byte for byte (`git status` clean; sha256 `01a02ce3...` and `83148562...`, as in section 15).
  `OPEN.md` item 24 records the refusal.
- Quantifier kind and parameter count of every reference: a scratch script of revision 4, committed in revision 5 as
  `tools/quantifier_reach.py` (below), which reproduces every number of this item (it splits each
  of `harness/data/references.json`'s 129 statements with `structure.split` and maps the 108 rows through
  `harness/controls-v3/population_map.json`): 129 records with k = 0 / 1 / 2 / 3 parameters: 7 / 112 / 7 / 3; the 10
  with k ≥ 2 (7 shallow-water `lam g`, 3 entropy `lam uL uR`); the 108 units: 26 existential references, all REFUTED,
  82 universal, all VERIFIED; 3 units with k ≥ 2 (k = 3). Parameter binder types: 114 over the 108 units and 135 over
  the 129 records, all ℝ (the same split, a one-line count).
- Item-10 check, the mixed branch and "incomparable" in every control output: `uv run python
  research/next-paper/fresh-writer/tools/branch_reach.py .`
  (reads `controls-v3/<c>_equiv[_2N].json`): C1, C2, C4, C5, D1: no unit through the mixed branch, none
  `incomparable`, none through the quantifier branch; C3: Q1 mixed (common point lam = 0, OS-FALSE), Q2 and Q3
  quantifier, D5 incomparable.
- C1 unit by unit against section 8: `uv run python research/next-paper/fresh-writer/tools/c1_check.py .` (C1 v3
  outcomes with `population.txt`'s
  10.ii tags, clusters and the accepted witnesses' lam); `grep -o '"os_proof": "[^"]*"'
  harness/controls-v3/c1_equiv.json | sort | uniq -c` (10 "Lean, in this batch").
- The task line of u07 and its hash: `uv run python research/next-paper/fresh-writer/tools/task_line_hash.py .`
  (`stage_writer.task_fields` and
  `task_line` on u07's harness unit, hashed with `select_pilot.staged_spec`; equal to `population.txt`'s
  `24c6d9ef...`).
- C3 rows and C4 units: `harness/controls-v3/c3_expected.json` and `c4_paraphrases.json`, read with `json.load`; the
  rank-1 units: `population.txt` column 3.
- Harness tree sha: `git rev-parse HEAD:research/next-paper/fresh-writer/harness` at `00d2cdc1`.

Revision 5 (run on this branch, base `77707a3e`, on 2026-12-15; the only changes from main are this document,
`OPEN.md`, `select_pilot.py`'s pin check and the new `tools/quantifier_reach.py`):

- `select_pilot.py` with the two named exclusions (section 3): `uv run python
  research/next-paper/fresh-writer/select_pilot.py --counts`, then once more without `--counts`: it ran without
  refusing, printed the counts of section 3 unchanged (108 units, 73 clusters, the same per-stratum and cluster-size
  lines), and left `population.txt` and `pilot-units.txt` byte-identical (`sha256sum` before and after both runs:
  `01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94` and
  `83148562fa01da5463ba0c9b29eb5d5afe4f3284a5cd34b1c39f02c57a1ee189`; `git status` clean). `git diff --stat 0974ca76 --`
  the pinned paths lists only the two excluded files. The refusal still works for any other file: with one byte
  appended to `benchmark/differential/fix1/nesting_after.json` (a sibling of the two, restored by `git checkout`
  afterwards) it refused ("an input path differs from the pin"). `select_pilot.py`'s blob: `git rev-parse
  HEAD:research/next-paper/fresh-writer/select_pilot.py`; its sha256: `sha256sum`.
- Who reads the two excluded files: `grep -rn "PARTIAL_DOMAIN\|partial_domain\|differential/fix1\|fix1"` over
  `select_pilot.py`, `harness/`, `tools/sign_cover.py` and `physverify/` (all `.py`): no read of either file. The only
  hits are in `physverify/`: the function names `partial_domain` / `partial_domain_row` in
  `physverify/schemes/__init__.py` (no file read) and a comment in `physverify/limits.py:27` naming another file of
  that folder, `nesting_after.json`. Under `benchmark/`, `select_pilot.py` reads specs through
  `sign_cover.unit_specs`, which reads `benchmark/scheme-claims/` and `benchmark/outside/` besides `schemes/`
  (`tools/sign_cover.py:1769-1787`), and `benchmark/sign_cover/lean_harten_results.json` through
  `sign_cover.claim_theorems` (its docstring).
- Quantifier and binder reach: `uv run python research/next-paper/fresh-writer/tools/quantifier_reach.py` (it uses
  `harness/controls-v3b/population_map.json`, byte-identical to v3's by `cmp`): 129 records with k = 0 / 1 / 2 / 3:
  7 / 112 / 7 / 3; the 10 with k ≥ 2 (3 entropy `lam uL uR`, 7 shallow-water `lam g`); the 108 units: 26 existential
  references, all REFUTED, in 22 clusters, 2 of them pilot units (cl59, cl60), and 82 universal, all VERIFIED; 3 units
  with k ≥ 2 (k = 3), in clusters cl60, cl64, cl70, 1 pilot unit (cl60); parameter binders 114 over the units and 135
  over the records, all ℝ.
- C3 and the other controls on v3b: a scratch read (not committed) of `harness/controls-v3b/c3_expected.json` and
  `c3_equiv.json` / `c3_equiv_2N.json` with `json.load`: 34 expected rows, atoms and expected labels as in section 8;
  every row's outcome (and direction where one is expected) equals the expected one at N and at 2N (34 of 34); the B
  rows' `perm` and `binder_order` records as quoted in section 8. A second scratch read compares every
  `controls-v3/<c>_equiv[_2N].json` with `controls-v3b/`'s, unit by unit: 0 changed outcomes or directions in C1, C2,
  C4, C5, D1 and C3's 30 common rows, at N and 2N; `fnf`, `fbt` and `rnf` proved on every unit, 0 HARNESS_ERROR, in
  every v3b output. `sha256sum harness/controls-v3b/COMPARE.md` (`6152d166...8439553`); every line of
  `controls-v3b/SHA256SUMS` checks (44 of 44).
- C3 commits: `git log -- harness/controls-v3b/c3_expected.json harness/controls-v3b/c3_equiv.json` (`92546667`
  then `882bcef6`). The pre-rebase commit NOTES v3b names for the expected labels was compared with `92546667` by
  `git diff --stat` in a local clone that still holds it: the two trees differ only in `PREREG-S.md` and `OPEN.md`
  (revision 4, the base the rebase moved onto), so the C3 rows and expected labels are the same bytes.
- The stager (section 5): `harness/stage_writer.py` read at `77707a3e` (`SEED`, `OUTPUT`, `SCHEMA`, `TASKS_HEAD`,
  `neutral_ids`, `plan`, `main`'s refusals) and `harness/equiv.py`'s `load_statements` and `plan` (the `elab`
  obligation).
- Harness tree sha: `git rev-parse HEAD:research/next-paper/fresh-writer/harness` at `77707a3e`.

Revision 6 (run on this branch, base `34fe7b0a`, on 2026-12-15; nothing under `harness/` or `select_pilot.py`
changed):

- The eight scripts sections 3-8 and 16 cited until revision 5 as uncommitted files outside the repository are
  committed under `tools/` with a
  neutral name, a two-line docstring and no other change: `fold_check.py`, `claimed_ranges.py`,
  `diff_staged_specs.py`, `monotone_predicate.py`, `cluster_ids.py`, `c1_check.py`, `branch_reach.py`,
  `task_line_hash.py` (`claimed_ranges.py` and `monotone_predicate.py` were byte-identical to revision 1's originals
  apart from the docstring). Each was rerun with the command given above and reproduces every number the text cites
  from it: 107 scalar units, 71 store-sha groups, 106 input groups, one input fold (the superbee wide-CFL tv_increase
  pair), no input group with two store statements; the 26 range-keyed rows, all with nu = 0 in range, negative nu
  for u02, u20 and `schemes/advection-lax-friedrichs.json`, a = 1 and lo = 0 for both `lmp_claim` units, 5 of them
  lam_pole; the three staged-spec diffs; 3 `MonotoneVec`, 5 `MonotoneOn3`; C1's clusters (13 units in 9, 10 in 8, 3
  in 3, 82 in 53; 73 in all) and the pilot's 10 clusters; C1 v3 unit by unit (82 MATCH, 13 MISMATCH weaker, 10
  OS-PROVED, 3 POLE-ONLY, witnesses as in section 8); the mixed branch (C3's Q1 only, common point lam = 0,
  OS-FALSE), the quantifier branch (Q2, Q3) and incomparable (D5), none elsewhere; u07's task line and its hash
  `24c6d9ef...`, equal to `population.txt`'s. No difference was found.
- HARNESS_ERROR in the v3b controls: `grep -rl HARNESS_ERROR research/next-paper/fresh-writer/harness/controls-v3b/`
  prints nothing (45 files).
- C4's units: `harness/c4.py` (`POS1` ... `REF1`) and the `key` of each item of `controls-v3b/c4_paraphrases.json`;
  their ranks: column 3 of `population.txt`.
- The writer brief: `sha256sum research/next-paper/fresh-writer/writer-prompt.md`; the stager run and the two Codex
  leak-check runs as recorded in `writer-prompt-check.md`.

Revision 7 (run on this branch, base `22238863`, on 2026-12-15; the only change under `harness/` is the NOTES v3c
commit-id remap; `select_pilot.py` unchanged):

- NOTES ids: each pre-rebase id of the v3c section looked up with `git log -1 --format='%h %s' <id>` and matched by
  subject to main's commit (`6412fa56`, `3d8df829`, `9a63d19c`, `60410e2f`, `00979c66`, and `4072df6b` for the
  earlier id fix); `uv run pytest -q tests/test_commits_on_history.py` failed on 12 ids in `harness/NOTES.md` before
  the remap and passes after.
- Harness tree sha: `git rev-parse 22238863:research/next-paper/fresh-writer/harness` (`125610bb...`) and `git
  rev-parse HEAD:research/next-paper/fresh-writer/harness` after the remap (`83c26fab...`), section 15.
- The v3c controls (section 8; section 7's C3 result): `uv run python
  research/next-paper/fresh-writer/tools/v3c_controls.py .` (committed in revision 7): SHA256SUMS 45 of 45; the
  sha256 of `COMPARE.md` and `EXPECTED.md`; per control and heartbeat setting the scoring string `per-direction v3c`,
  the outcome counts, 0 units without `fnf`, `fbt`, `rnf` all proved, σ planned and `perm_σ` proved (63 and 63 at N
  and at 2N); no file naming HARNESS_ERROR; `binder_order_blocked` only in `EXPECTED.md`; B2's record at N and 2N.
  "Agree" and the changes against v3b: the summary lines of `controls-v3c/COMPARE.md` (`grep -n "^Agree\|changes"`).
- `perm_σ` in the code: `harness/equiv.py` (`perm_items`, `binder_order`, `SIGMA_OBS`), `harness/structure.py`
  (`PERM_FALLBACK`, `perm_term`, `perm_proof`); its tests: `grep -n "def test_perm" harness/test_harness.py`.
- Section 10's bundle rules and section 10-11's referee scoring, read in the code: `referee_bundles.py` (`SEED_R`,
  `order_key`, `file_ids`, `bundle_id`, `plan_bundle`, `scan_bundle`, `build`), `score.py` (`NOT_BUNDLED`,
  `FAITHFUL`, `HARNESS_ERROR_LIMIT`, `read_label`, `writer_side`, `referee_side`, `sensitivity`, the brief-sha
  check of the referee runs).
- Bundle sizes (section 10 (g)): `uv run python research/next-paper/fresh-writer/tools/bundle_sizes.py . <an empty
  directory outside the repository>` (committed in revision 7): 3 bundles, 50 / 39 / 19 units, 291,988 / 299,778 /
  135,401 bytes, 108 bundled, 0 not bundled; run twice with the same output.
- The staged `schema.md` and leak run 3 (section 5): `uv run python
  research/next-paper/fresh-writer/harness/stage_writer.py --units <the 3 keys of run 2, as a JSON list> --out <dir>
  --map <dir>.ids.json`, `sha256sum` of the staged `schema.md` and `tasks.md`, then the Codex command and prompt of
  `writer-prompt-check.md`, run 3 there.
- Hashes in section 15: `sha256sum` of `writer-prompt.md`, `referee-prompt.md`, `select_pilot.py`,
  `harness/score.py`, `harness/referee_bundles.py`, `harness/stage_writer.py`; `git rev-parse
  HEAD:research/next-paper/fresh-writer/select_pilot.py` for the blob.

Revision 8 (run on this branch, base `21970904`, on 2026-12-15; the only change under `harness/` is two lines of
`SCORING.md`; `select_pilot.py` unchanged):

- The section 12 check, run once with `<P>` = `<F>` = this branch's base (a dry run of the commands, not a go/no-go):
  `git show <commit>:<path> | sha256sum` gave `writer-prompt.md` `ee86f486...c986` and `referee-prompt.md`
  revision 8's value (superseded since revision 9's A''; Amendment 1 names it); `uv run python research/next-paper/fresh-writer/tools/schema_sha.py <commit>`
  (committed in revision 8) gave `37d3d04d...8586`, the staged `schema.md` of section 15 and of leak run 3; `git
  rev-parse <commit>:research/next-paper/fresh-writer/harness` gave `83c26fab...`, revision 7's tree sha.
- The scorer's count for the "(d)" stop rule: `harness/score.py`, `stop_rules` (`reads_d`: a unit with a route, or
  labelled AMBIGUOUS or OUR_BUG, over all unit keys of the phase).
- Harness tree sha (section 15): `git rev-parse HEAD:research/next-paper/fresh-writer/harness`, run once the
  `SCORING.md` edit was committed, gave `c1b16b51...`.

Signing (run on this branch, base `b6c135c8`, on 2026-12-15; nothing under `harness/` changed, `select_pilot.py`
unchanged; the only new file is `tools/unit_keys.py`):

- Harness tree sha: `git rev-parse <commit>:research/next-paper/fresh-writer/harness` at the base and at the commit
  that adds the AGREED header: `c1b16b51...` both.
- The header's and section 15's file shas: `sha256sum` of `writer-prompt.md`, `referee-prompt.md`, `select_pilot.py`,
  `population.txt`, `pilot-units.txt`, `signing/STAGING.md`, `signing/controls/COMPARE.md` and `tools/unit_keys.py`
  (and `git show <commit>:<path> | sha256sum` at the signing commit); the staged `schema.md`: `uv run python
  research/next-paper/fresh-writer/tools/schema_sha.py <commit>`; blobs: `git rev-parse <commit>:<path>`.
- The signing-time rerun (section 8): `sha256sum -c SHA256SUMS` in `signing/controls/` (25 of 25); the per-control
  lines of `signing/controls/COMPARE.md` (`grep -n "Agree with\|HARNESS_ERROR: \|Byte-identical"`: 12 runs, each
  agreeing in full, HARNESS_ERROR 0, equiv and errors byte-identical to `controls-v3c/`'s) and its verdict line.
- No run of a writer or referee for this arm: there is no `research/next-paper/fresh-writer/runs/` folder.
- Unit keys (section 4): `uv run python research/next-paper/fresh-writer/tools/unit_keys.py
  research/next-paper/fresh-writer/pilot-units.txt <keys.json>`, then the stager command of section 4 into an empty
  directory outside the repository, then a scratch read (not committed) of the stage manifest: its sha256, the
  staged-tree digest computed as `signing/STAGING.md` says, and each id's `input_sha256` against `population.txt`'s
  writer-input column for the row whose map key is the id's key (10 of 10). The same script on `population.txt`: 109
  keys from 108 rows.

Revision 9 (run on this branch, base main at `c6258832`, whose harness tree is `6a880e8e...`, on 2026-12-15; the
only change under `harness/` is `SCORING.md`; `select_pilot.py`, `population.txt` and `pilot-units.txt` unchanged;
new files `pilot2-units.txt` and `tools/pilot2_clusters.py`). In this order:

- (C1, committed before any draw) SEED2, `tools/select_pilot2.py`'s and `pilot-units.txt`'s sha256 into section 4:
  `sha256sum research/next-paper/fresh-writer/tools/select_pilot2.py research/next-paper/fresh-writer/pilot-units.txt`
  (`e2d62201...`, equal to `signing-rev9/RESULT.md`'s; `83148562...`, equal to section 15's). The commit is named
  "P2 arm S rev 9 text (C1): SEED2 ..." (ids change on rebase; the draw's commit follows it).
- (C2) The draw: `uv run python research/next-paper/fresh-writer/tools/select_pilot2.py --seed "P2 arm S pilot 2,
  2026-12-15" --out <file>`, twice, into two files outside the repository, each run's printed output saved; `cmp` of
  the two files and of the two outputs: identical; the file copied to `pilot2-units.txt`, `sha256sum` `a747d0a9...`.
  The commit is named "P2 arm S rev 9 text (C2): pilot 2 drawn ...".
- Pilot 2's ranks in stratum, clusters, the clusters shared with pilot 1, and the cluster counts of the 88 (62) and
  the 98 (68): `uv run python research/next-paper/fresh-writer/tools/pilot2_clusters.py` (committed in revision 9;
  read-only).
- Pilot 2's unit keys: `uv run python research/next-paper/fresh-writer/tools/unit_keys.py
  research/next-paper/fresh-writer/pilot2-units.txt <keys.json>` (outside the repository): "map rows agree: 108 of
  108", "10 unit keys from 10 rows".
- Zero-event bounds: `uv run python -c "for n in (10,62,68,73,88,98,108): print(n, round(1-0.05**(1/n),4),
  round(3/n,4))"` (62: 0.0472, 0.0484; 68: 0.0431, 0.0441; 88: 0.0335, 0.0341; 98: 0.0301, 0.0306; the others as
  above).
- Pilot 1's outcomes (section 12): `grep -o '"outcome": "[A-Z_-]*"' research/next-paper/fresh-writer/runs/pilot/writer/s1/equiv.json
  | sort | uniq -c` (3 MATCH, 1 MISMATCH, 4 STRUCTURE_DIFFERS, 2 UNDECIDED; the same in `equiv_2N.json`).
- The revision 9 control rerun (section 8): `signing-rev9/RESULT.md` and `signing-rev9/controls/COMPARE.md` read;
  every line of `signing-rev9/controls/SHA256SUMS` checks (26 of 26, checked with a scratch Python loop over the file,
  not committed); `grep -n "^Agree\|HARNESS_ERROR\|changes" signing-rev9/controls/COMPARE.md` (HARNESS_ERROR 0 in
  every control, the one change C3 L1).
- The staged `common/functions.md` and the leak check (section 5; `writer-prompt-check.md`, "Revision 9"):
  `stage_writer.functions_md()` written to a file outside the repository, `sha256sum` (`e5af8885...`); `grep -n -i`
  of each word of the list on it and on `writer-prompt.md` (no match); the stager on run 3's 3 keys into an empty
  directory outside the repository, the four files copied into a fresh one, and the Codex command and prompt of
  `writer-prompt-check.md` (run 4).
- `writer-prompt.md`: `sha256sum` after the one-line edit (`1dd83932...`).
- The code read for sections 7, 10-14: `harness/normalize.py` (module docstring, `STATE_CHECKS`, `state_binder`,
  `LEMMAS`), `harness/equiv.py` (`overstrong_items` in `plan`, `lc_label`, the `normalized` record),
  `harness/structure.py` (`MINMAX_TAC`, `EQ`, `EQ_SQRT`, `eq_for`), `harness/score.py` (`LC`, `FAITHFUL`, `ERRORS`,
  `ERRORS_TEXT`, `SCORED`, `ROUTES`, `REFEREE_UNSCORED`, `LC_SHARE_LIMIT`, `read_label`, `lc_summary`,
  `normalizer_summary`, `stop_rules`, `referee_side`), `harness/referee_bundles.py` (the files of `common/` it
  stages); the test names: `grep -n "^def test" harness/test_normalize.py harness/test_minmax.py
  tests/test_fresh_writer_tools.py` and the LC tests of `harness/test_harness.py` and `harness/test_scoring.py`.
- Harness trees (section 15): `git rev-parse HEAD:research/next-paper/fresh-writer/harness` once the `SCORING.md`
  edit is in, which prints the tree `00761223...`; `git diff --stat c6258832 HEAD -- research/next-paper/fresh-writer/harness` (only
  `SCORING.md`); `git ls-tree -r` of both trees compared (239 entries each, one line differs: `SCORING.md`). (That
  tree is superseded by the final text's, below.)
- Section 15's other values: `sha256sum` of `signing-rev9/RESULT.md`, `signing-rev9/controls/COMPARE.md`,
  `tools/unit_keys.py`, `tests/test_fresh_writer_tools.py`, `harness/score.py`, `harness/stage_writer.py`,
  `harness/referee_bundles.py`, `select_pilot.py`, `population.txt`, `referee-prompt.md`; the stage manifest sha and
  staged-tree digest from `signing-rev9/RESULT.md` (not restaged here).

Revision 9, final text after the harness follow-up A'' (run on this branch, base main at `2fc41941`, whose harness
tree is `f5c0b575...`, on 2026-12-15; the only change under `harness/` is `SCORING.md`; new file
`tools/pilot1_clusters.py`):

- What A'' did and showed: `signing-rev9/A2.md` and `harness/NOTES.md`, "Revision 9, A''", read; the constants and
  the code quoted in section 7 from `harness/score.py` (`READ_LABELS`, `NARROW_READS`, `REFEREE_UNSCORED`,
  `read_label`) and section 10 (i) from `harness/referee_bundles.py` (`FUNCTIONS`, `check_stage`, `build`, `DIFF`);
  the new test names: `git diff 4e05b883~1 2fc41941 -- <harness/test_scoring.py> <harness/test_harness.py> | grep
  "^+def test"` (11 names).
- Section 10's diff block against `referee_bundles.DIFF`: by eye and by `test_prompt_diff_is_section_10s` (passes);
  `referee-prompt.md`'s sha256: `sha256sum` (`bbe6e5e0...`, equal to A2.md's).
- The referee line's word check (`writer-prompt-check.md`, "Revision 9"): `sed -n 8p
  research/next-paper/fresh-writer/referee-prompt.md | grep -n -i -E "<the word list>"`: no match.
- Section 13's sensitivity: `uv run python research/next-paper/fresh-writer/tools/pilot1_clusters.py` (read-only; it
  prints pilot 1's 10 clusters, the 5 that hold other units with those units, and for the 88 and the 98 the units and
  clusters dropped and kept and their zero-error bounds: the 88 keep 85 units in 59 clusters, the 98 keep 93 in 63;
  0.0346 / 0.0353, 0.0495 / 0.0508, 0.0317 / 0.0323, 0.0464 / 0.0476). The same bounds by the command above with n in
  (59, 63, 85, 93).
- Harness trees (section 15): `git rev-parse HEAD:research/next-paper/fresh-writer/harness` once the `SCORING.md`
  edit was committed, which prints the tree `fe646385...`; `git diff --stat 2fc41941 HEAD -- research/next-paper/fresh-writer/harness` (one file,
  `SCORING.md`, 16 insertions, 5 deletions); `git ls-tree -r` of `6a880e8e...`, `f5c0b575...` and `fe646385...`,
  compared by a scratch Python script outside the repository (not committed): 239 entries each, one differing line
  against A'''s tree, six against the controls', the Lean-path blobs identical in all three.
- Section 15's new values: `sha256sum` of `harness/score.py`, `harness/referee_bundles.py`, `referee-prompt.md`,
  `signing-rev9/A2.md`, `tools/pilot1_clusters.py` (A2.md's values for the first three).

## Amendments

**Amendment 1, 2026-12-15: pilot 1 stop rule and revision 9.** The signed text is revision 8, on main at `1eb8d797`
(`git show 1eb8d797:research/next-paper/fresh-writer/PREREG-S.md`).

*Reason.* Pilot 1 (writer run `s1`, staged from the signed commit; its files `runs/pilot/writer/s1/`, added on main in
`fb28e78e`; the record of where it was staged from in `OPEN.md`, `20cc67fb`) gave, by the harness at the signed tree `c1b16b51...`: MATCH 3 (w02, w07, w09), MISMATCH 1 (w06, terms
differ), UNDECIDED 2 (w01, w03), STRUCTURE_DIFFERS 4 (w04, w05, w08, w10), the same at N and 2N. So 6 of 10 units
were routed to the reads and section 12's stop rule (d) fired ("more than half ... the design failed ... Report it
and redesign; do not scale"). The exploratory diagnostic (`runs/pilot/diagnostic/DIAGNOSTIC.md`) found every non-MATCH
unit to be a comparator gap, not a writer error: ENCODING for w04, w05, w08, w10 (a scalar state against the
references' `Fin 1 → ℝ`) and w06 (the writer quantified over the Courant number nu, the reference over lam = nu / a,
paired by position with a = 3/2, so the MISMATCH was a positional nu / lam pairing), DECIDER for w01, w03 (`min` /
`max` against the references' square-root forms; the equation battery could not close them); none WRITER_ERROR. The
pilot's `minmod` was defined in no staged file. Revision 9 is the redesign, built into the harness first
(`signing-rev9/RESULT.md`) and then into this text, before any unit of a second pilot was drawn.

*Sections changed (revision 9; "Revisions of the draft" lists one line per decision):* header (status, fixed
inputs); section 4 (full-run rule; new subsection "Pilot 2 (revision 9)": SEED2, exclusions, the draw, its keys, the
freeze); section 5 (the new writer input `common/functions.md`, the one-line brief change, leak check run 4);
section 6 unchanged; section 7 (step 0: N1, N2 with certificates and the invariant; MINMAX_TAC in the equation
battery; the LAM-CONVENTION split into LC-PROVED / LC-FALSE / LC-UNDECIDED, the Conserves os_prove route, the
inspection rule, the label lists, HARNESS_ERROR, what is still trusted); section 8 (the revision 9 control rerun,
C3 L1 now LC-PROVED); section 10 (LC-PROVED a faithful false-alarm set, LC-FALSE unscored for the referees; after
A'', below, the bundles hold `common/functions.md` and the brief names it, (i)); section 11 (n and k with the LC rows, the sensitivity, the counters);
section 12 (the error rule's text, the (d) count with LC-UNDECIDED, the bounds for 88 and 98, the five-sha check for
pilot 2, the order); section 13 (the headline's LC clauses, the primary number with the LC rows, the forewarning);
section 14 (the two miss counters, LC-PROVED by claim kind, the inspections, pilot 1's rescore apart, the sqrt watch);
sections 15 and 16 (revision 9 values beside revision 8's; the commands). `harness/SCORING.md`: the lines for the new
labels and counters. `writer-prompt.md`: one line. `writer-prompt-check.md`: section "Revision 9". `OPEN.md`: item 32.

*What did not change:* the population, its clusters, `select_pilot.py`, the references (section 6), the match rule
(the referee brief changed by one line only, after the draw, below), the staged `schema.md`, the controls' expected
labels except C3 L1's split label, the cluster bootstrap. No referee has run for this arm.

*2026-12-15, after the pilot-2 draw (the harness follow-up A'').* (b) and (c) were made after the pilot-2 draw and
before any pilot-2 writer output. Both are unit-independent (a scoring rule for reads and a referee input), and
neither can change any label the harness's Lean path decides. Evidence: `signing-rev9/A2.md`. (b) is `OPEN.md` item
32 (b): `score.py` reads an LC-UNDECIDED unit only as LC-PROVED, LC-FALSE, AMBIGUOUS or OUR_BUG, with the finals
`LC-PROVED (read)` / `LC-FALSE (read)` unscored (section 7). (c) is item 32 (c): the referee bundles hold
`common/functions.md` and the brief names it in one line (section 10); `referee-prompt.md`'s sha256 moves from
revision 8's `55c85676f73a81f31586da5a3a77cfefd34cb8d99f40f1aac34ef81b45498352` (superseded) to
`bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77`. With them: the test of item 32 (a) (section 7,
now [tested]), the final text (sections 4, 7, 10, 11, 12, 13, 14, 15, 16 and `harness/SCORING.md`; the harness tree
`fe646385...`, which differs from A'''s `f5c0b575...` only in `SCORING.md`), and the team's confirmations of item 32
(d) and (e) and its decision (f), the pilot-1-cluster sensitivity (section 13).

## Revisions of the draft

- Draft, 2026-12-14: first text, for review.
- **Draft revision 2, 2026-12-15.** The team's decisions on `OPEN.md`, written in; no writer, referee, harness or
  Lean run has happened for this arm. (1) The ground truth is pointwise implication, fresh => reference, defined once
  (normal form, binders / domain / body, domain inclusion by polarity, terms not truth), with the vacuity point for
  both polarities and "sufficient, not necessary" (section 7). (2) R2's reason for negations (domain inclusion,
  10.ii l.81-83, l.338). (3) New outcomes: MATCH, MISMATCH (weaker, incomparable, terms differ, polarity),
  OVERSTRONG with OS-PROVED / OS-FALSE / OS-UNDECIDED, and the pole rule decided by proof (a fifth direction,
  quantifier, added for a quantifier-kind difference: `OPEN.md` item 20); label list, scoring
  (sections 7, 10, 11) and headline updated. (4) The positivity read-back (c) removed. (5) Controls: C1 recast in the
  new outcomes and recounted; C3 replaced by layer-matched mutants of this arm's references; C4 raised to 7 (one
  paraphrase per negation form); C5 added (the 2 LMP texts); every control failure blocks. (6) Referee brief edited
  minimally (the diff in section 10), match rule verbatim, new file `referee-prompt.md`. (7) Items accepted as drafted
  recorded as decided in `OPEN.md`. (8) Fixed-inputs table: G1-enc mutants row removed; C3 rule file, C5 texts and
  `referee-prompt.md` added. (9) Dedup by writer input: `select_pilot.py` now folds by `input_sha256` (staged spec
  bytes + task line), not by store sha. This moved the population from 73 to 108 units (not 74: benchmark entries and
  their spec files have different staged bytes, as do SSP and `broken-...` variants with a shared statement), the C1
  counts (weaker 9 -> 13, OS-PROVED 10, POLE-ONLY 3, MATCH 82), the range-keyed counts (20 -> 26), lam_pole (12 -> 16),
  the full-run sizes and bounds, and the pilot draw (three units changed; 3 targets by unit id, 4 template texts).
  Allowed because no unit had been run.
- **Draft revision 3, 2026-12-15.** The team's decisions on clusters and on `OPEN.md` items 17-20, written in; no
  writer, referee, harness or Lean run has happened for this arm. (1) Clusters: units whose store statement at the
  pin has the same sha (revision 1's fold; each `lmp_claim` unit its own), 73 for the 108 units, written by
  `select_pilot.py` as the last column of `population.txt` (section 3; the counts table gains a clusters column; the
  pilot table a cluster column). (2) Every headline rate is reported per unit (k/n, exact Clopper-Pearson, labelled as
  not accounting for correlation) and per cluster (cluster weight 1, score = mean of its units' outcomes in S), with
  the cluster bootstrap (B = 10000, SEED_B fixed, percentile 95%) as the headline interval (section 11), in the
  referee scoring (section 10), the zero-event bounds (section 12, on clusters too) and the headline (section 13).
  (3) C1's expected list gives each unit's cluster and names the 10 OS-PROVED units (section 8). (4) Item 17
  decided: the writer-input rule stays (108 units), no narrower input rule. (5) Item 18 decided: the pole rule covers
  domain inclusions. (6) Item 19 decided: OS-UNDECIDED reads give `OS-PROVED (read)` / `OS-FALSE (read)`, reported
  apart, never merged into the prover-decided counts. (7) Item 20 decided: the quantifier direction is ∀ -> ∃
  only; ∃ -> ∀ goes through OVERSTRONG, decided by the prover, atom Q (section 7 step 2, section 9); C3's Q row split
  into Q1 (negation moved inside, OS-FALSE) and Q2 (`∀ lam -> ∃ lam` on u13, MISMATCH quantifier). (8) Fixed inputs:
  `population.txt`'s new sha, the bootstrap's B and seed, a scoring script row (TO FIX). The pilot draw and
  `pilot-units.txt` are unchanged.
- **Draft revision 4, 2026-12-15 (still DRAFT).** The text matched to harness v3 (main at `00d2cdc1`) by the team's
  decisions on `harness/NOTES.md` v3's items 1-7 and four carried items; no writer or referee run has happened for
  this arm (the harness control runs are the only runs). One line per item:
  1. Quantifier pair (section 7 step 2): both points share one state; "different" is different up to sign, as in
     every term comparison.
  2. F universal against R existential (section 7 step 2): no common point found -> UNDECIDED (reads, unscored for
     the referees); revision 3's "Lean proves none exists -> MISMATCH" dropped (an amendment, before any scored run,
     if implemented); reach: the 26 REFUTED units (22 clusters), 0 in C1/C2.
  3. Binders (section 7 step 2): matched by position, reordering clause dropped; the cost stated; BINDER-ORDER guard
     and label (sections 7, 10, 11, 13); k ≥ 2: 10 of 129 reference records, 3 of the 108 units (k = 3); C3
     placeholder row; the check's merge a signing blocker (`OPEN.md` item 23).
  4. Harness pinned by the git tree sha of `harness/` at the signing commit (section 15), covering the three
     batteries (named in section 7 (a), with `NF_TAC`) and the quantifier-pair and normal-form obligations;
     scored-run outputs under `fresh-writer/runs/`, outside `harness/`.
  5. Task line (section 5): the conclusion as read in the writer's `open` context (`Scheme.NonnegComb`, ...); the
     line `select_pilot.input_sha256` hashes quoted for u07, with the row the writer reads.
  6. Pole rule (section 7 (a)): every accepted witness at lam = 0 and at least one, with `pole_incA`, `pole_incB`,
     `pole_eq` proved; the "retry failing obligations with lam ≠ 0" wording dropped; eligibility unchanged.
  7. C3 table (section 8) = harness v3's 30 rows by key (P1, P3, P4 cancel the pole; P2 lam ≠ 0; Q2 pair; Q3 no
     pair), v2's "put the pole back" row dropped (the identity on a literal reference), 2 of 30 to the reads; C4's
     P-pos keeps the pole; O4 as rewritten.
  8. Literal R2 reference written out (section 6): `0 < lam` deleted, nothing added; the 5 pole references keep H.
  9. Trusted base (section 7: steps 1-2 and "What Lean checks and what is still trusted"; the brief said "section 4",
     which is Sampling here): `fnf` / `rnf` per unit (failure STRUCTURE_DIFFERS / HARNESS_ERROR), binder types from
     elaboration (`fbt`; all 114 population parameter binders ℝ), NOTES v3's still-trusted list copied.
  10. "Incomparable" (section 7 Outcomes): the harness's rule (domain witnesses both ways, same quantifier) governs;
     revision 3's disjoint-domain universal case is now UNDECIDED (item 2); it touches 0 units of C1/C2 (in all
     controls only C3's Q1 and D5 meet these rules, with the same label either way).
  11. Witness wording (section 7 (b)) rewritten to the harness's candidates, checks and caps; controls on v3 (section
     8): C1 82/13/10/3 (now checked unit by unit against section 8, `OPEN.md` item 1 closed), C2 108 MATCH, C3 30,
     C4 7, C5 4, D1 123, 0 disagreements at N and 2N, expected labels committed before the runs; population
     unchanged (108 distinct inputs, 73 clusters; `select_pilot.py` reproduces both files, run with two
     unrelated pinned files at the pin); the claim-kinds excerpt fix (lines 61-67) changes no count.
  Also found and left open: the stager's file names, ids and output format against section 5 (`OPEN.md` item 25),
  C4's consistency and tvd paraphrases on rank-2 units (item 27), HARNESS_ERROR's effect on a run (item 26),
  `select_pilot.py` refusing at `00d2cdc1` (item 24). The polarity rule now says it is decided by structure, as the
  harness does. No count of sections 3, 4, 11 or 12 changed; `population.txt` and `pilot-units.txt` are unchanged.
- **Draft revision 5, 2026-12-15 (still DRAFT).** The team's decisions after harness v3b (main at `77707a3e`), written
  in; no writer or referee run has happened for this arm. One line per item:
  1. C3 (section 8): the BINDER-ORDER placeholder replaced by harness v3b's rows B1-B4 by key (B2 -> BINDER-ORDER σ
     [0, 2, 1]; B4 -> MISMATCH terms differ; B1, B3 -> UNDECIDED, out of the population, with the reason committed
     beforehand); C3 now 34 rows, 34 of 34 as expected at N and 2N; v3b results table, COMPARE.md `6152d166...`.
  2. Guard limits (section 7 step 2): only a step-3 MISMATCH can become BINDER-ORDER (never polarity or quantifier);
     a permuted, otherwise equal UNDECIDED stays UNDECIDED even when a σ proves all three (C3's B1); reach 3 of 108.
  3. `select_pilot.py` (sections 3, 15, 16): the two regenerated `fix1` partial-domain files excluded by name from the
     pin check; pin and broad `benchmark` pin unchanged; both output files byte-identical; new blob `b5c71906`.
  4. Section 5 (and 4, 10) follows the stager: `tasks.md`, ids `w01`... from the seeded shuffle (no phase letter),
     `statements.json` per `schema.md`; the sha256 order only splits a phase into runs; the elaboration check is
     `elab`.
  5. Counts script committed as `tools/quantifier_reach.py` and cited in place of the scratch file (26 existential
     references, 22 clusters, 2 pilot; 3 units with k ≥ 2).
  6. Scoring (sections 7, 10, 11, 13): BINDER-ORDER scored as MATCH, flagged, both sides, with the reason; the
     narrowed quantifier branch's read labels unscored on the writer side too, in their own column; the "for the
     signers to confirm" notes on these two removed.
  7. `OPEN.md`: items 23, 24 and 25 closed; new items 28 (referee bundles and per-run ids) and 29 (the harness
     does not label MISSING; the scoring script must). Also found: the decision's
     "positional MATCH already trusts the same rename" does not hold in the harness (`fnf` checks the positional
     fit), so the text names the one step BINDER-ORDER adds (section 7, Outcomes).
- **Draft revision 6, 2026-12-15 (still DRAFT).** The writer brief, and the team's decisions on `OPEN.md` items 26-29
  and on the BINDER-ORDER rule, written in; no writer or referee run has happened for this arm. One line per item:
  - A. Writer brief written, `writer-prompt.md` (section 5, sha256 `ee86f486...` in section 15); family check and two
    Codex leak checks in `writer-prompt-check.md`; "Read each spec as it is written." deleted after the first check
    quoted it.
  - B1. HARNESS_ERROR (sections 7, 11, 12): never scored, listed and counted beside n; any in a control at signing
    blocks signing (0 in v3b); more than 2 of the 108 units holds back the primary number until an amendment, then a
    rescoring of the frozen statements, both reported; an `rnf` failure on a real run is a tree-pin violation.
    `OPEN.md` item 26 closed.
  - B2. C4 (section 8): the text names the units C4 uses (P-cst `schemes/limiters/burgers-muscl-minmod-rusanov.json`,
    P-tvd u19, both rank 2) and drops "rank-1"; no reason is given in NOTES or `c4.py`; a control's unit choice does
    not touch the scored run. `OPEN.md` item 27 closed.
  - B3. Referee ids (sections 4, 10, 15): opaque ids from the bundle builder's seeded shuffle, the map under `runs/`,
    bundles may mix writer runs; "split into bundles in run order" replaced. `OPEN.md` item 28 closed.
  - B4. MISSING (sections 5, 11, 12): the scoring script labels absent or blank staged ids MISSING (handled as
    ELAB_FAIL) and unstaged ids EXTRA (logged, never scored); every writer rate printed with its coverage, its
    ELAB_FAIL / MISSING / HARNESS_ERROR counts and the worst-case bound (k + n_skip) / (n + n_skip). `OPEN.md` item 29
    closed.
  - B5. BINDER-ORDER (section 7): the rule now needs `perm_σ` (the normal form equivalent in Lean to its σ-permuted
    form) besides `incA_σ`, `incB_σ`, `eqA_σ`, and the reason for MATCH is that these with `fnf` and `rnf` prove F ↔ R
    in Lean. **Error of revision 5, recorded:** its reason said the only added trust was the Python rename by σ, "the
    same one positional MATCH trusts"; that was wrong, since `fnf` checks the positional rename in Lean and nothing
    checked the permutation. New `OPEN.md` item 30 (signing blocker): `perm_σ` merged with its test, C3 rerun (B2
    still BINDER-ORDER), harness tree sha updated.
  - B6. Count scripts (sections 3, 5, 6, 8, 16; `OPEN.md` items 1, 17): the eight uncommitted scripts the text cited
    are committed under `tools/` with neutral names, each rerun and reproducing every cited number; every citation
    now names the repository path.
- **Draft revision 7, 2026-12-15 (still DRAFT).** The text matched to the final harness (v3c), its scoring script and
  its bundle builder, by the team's decisions; no writer or referee run has happened for this arm. One line per item:
  1. `perm_σ` (section 7, step 2 and Outcomes; section 8): "pending" removed; `perm_σ` = `NF_typed ↔ NF_sigma` by the
     fixed `first | exact <term> | (constructor <;> intro h <;> aesop)` (the earlier simp-only fallback 0 of 23, aesop
     23 of 23 in the pre-run check), cited in `equiv.perm_items` / `structure.perm_proof` with its four tests; Lean
     does not say which branch closed a goal, and soundness does not need it; three of four without `perm_σ` stays
     MISMATCH with `binder_order_blocked`; v3c controls: 63 / 63 σ proved at N and 2N, 0 changes vs v3b, all agree
     with `EXPECTED.md`, B2 BINDER-ORDER σ [0, 2, 1], COMPARE.md `c7fcff6a...`; scoring string `per-direction v3c`.
     `OPEN.md` item 30 closed; the v3c ids in `harness/NOTES.md` remapped to main's (the one edit under `harness/`).
  2. Section 10 bundles, from `referee_bundles.py`: (a) order `sha256(SEED_R + "\n" + run/writer id)`, SEED_R `P2 arm
     S referee bundles, 2026-12-15`, replaces "in run order"; (b) routed units bundled; (c) the token and store-text
     scans skip the writer's own statement, labels / ids / run names scanned everywhere; (d) specs renamed to file
     ids; (e) one file per writer id, verdict copied to the group; (f) brief sha mismatch FAILS the referee run; (g)
     3 bundles for 108 units, measured (`tools/bundle_sizes.py`), replacing "about 4 [conjectured]".
  3. Sections 10-11, referee verdicts: unclear and missing count as not flagged, each in its own column, with a
     sensitivity row (`sensitivity_excl_unclear_missing`) beside every referee rate; MATCH and BINDER-ORDER false
     alarms are counts inside the faithful rate, OS-PROVED keeps its rate.
  4. Section 11 / 7 / 12: '(read)' on every route; HARNESS_ERROR (iii)'s "more than 2" is an absolute count, binding
     on the pilot too.
  5. Section 5 / 15: the v3c `schema.md` line quoted (it replaces "in the spec's own data"); staged `schema.md` sha256
     `37d3d04d...8586`; Codex leak check run 3 in `writer-prompt-check.md` (it quotes one brief sentence and one
     `schema.md` sentence as "closest", indirect; reported, nothing edited).
  6. Section 15: scoring script and bundle builder pinned by the harness tree sha; harness tree `83c26fab...` at
     revision 7's harness commit, re-taken at signing; `referee-prompt.md`'s sha256 written (revision 8's value,
     superseded since revision 9's A'': Amendment 1 names it); `writer-prompt.md` and
     `select_pilot.py` unchanged; the signing-time control rerun is after the last harness change, at the signing
     tree (section 8).
  7. Section 15: the `runs/<run>/` layout of `harness/SCORING.md` with what is committed when; the stage manifest is
     committed after the writer run (SCORING.md), not before as the task brief said (reported). `OPEN.md` item 13
     closed.
  8. `OPEN.md`: items 13 and 30 closed; the blockers to signing listed (section 15, `OPEN.md`).
- **Draft revision 8, 2026-12-15 (still DRAFT).** The team's decisions on `OPEN.md` item 31, written in; no writer or
  referee run has happened for this arm. One line per item:
  1. Section 5: leak run 3 decided, the brief kept unchanged (the quoted sentence is the required pointer to the
     excerpts, instructs nothing on hypotheses, domains or a section 9 family; "encourages fidelity" is no family);
     no rewrite, no rerun, `writer-prompt.md`'s sha256 stays.
  2. Section 15 (and 8): the stage manifest committed after the writer run is the decided rule; the signing-time
     control rerun stages the pilot twice and checks manifest and staged tree byte-identical, shas and yes/no in
     `signing/STAGING.md`; the "difference from the task brief" wording removed.
  3. Sections 10 (h) and 12: `SCORING.md` choices 8 (bundle folder named by its id, path shown) and 10 (phase name
     not scanned) accepted with the reason; choice 9 (the "(d)" count, wider than named, fires sooner) written in;
     "pilot units count only if no text changes" made a command (five shas at the pilot and full-run commits;
     `tools/schema_sha.py`).
  4. `harness/SCORING.md`: "conjectured about 4" -> the measured 3 bundles of section 10 (g); "in run order" -> the
     SEED_R-keyed order of section 10 (a). Nothing else under `harness/` changed.
  5. Section 15: harness tree sha `c1b16b51...` at revision 8's `SCORING.md` commit (named by subject), re-taken at
     signing; `83c26fab...` (revision 7) kept for reference.
  6. `OPEN.md`: item 31 closed; what still blocks signing listed there.
- **Signed, 2026-12-15.** Revision 8 agreed by the team; no writer or referee run has happened for this arm. One
  line per edit:
  1. Header: AGREED at revision 8; the signed text is the commit that adds the header (main's id added by the team
     after the merge); harness tree `c1b16b51...` and the sha256 of `writer-prompt.md`, `referee-prompt.md`, the
     staged `schema.md`, `select_pilot.py`, `population.txt`, `pilot-units.txt` and `signing/STAGING.md`, each
     recomputed at that commit and equal to section 15's.
  2. Opening paragraph: the DRAFT / not binding wording replaced by the header; the rest kept.
  3. Section 8: "Still to run before signature" replaced by what the signing-time rerun found (`signing/controls/
     COMPARE.md`): every expected label obtained in C1-C5 and D1 at N and 2N, 0 HARNESS_ERROR, 0 changes against
     v3c, 63 of 63 `perm_σ`; the staging check (`signing/STAGING.md`) identical, yes.
  4. Section 15: the harness tree row confirmed at signing ("Re-taken at signing" dropped); the other "TO CONFIRM /
     TO FIX / pinned at signature" notes confirmed; rows added for `signing/STAGING.md`,
     `signing/controls/COMPARE.md` and `tools/unit_keys.py` (`select_pilot.py` and `population.txt` already had
     rows).
  5. `OPEN.md`: the headers of items 1 and 13 say closed, in revisions 4 and 7; the "blocks signing" list emptied.
  6. Section 4 (with pointers from sections 5 and 15): how the rows of `pilot-units.txt` (and of a full-run writer
     run) become the stager's `--units` keys, through `controls-v3c/population_map.json`, with the command
     (`tools/unit_keys.py`, new); reproduced at signing, 10 of 10 input shas equal to `population.txt`'s. Section 16:
     the commands behind the signing values.
  7. This entry. Amendments: none.
- **Revision 9, 2026-12-15 (DRAFT, not signed).** Pilot 1 fired stop rule (d); the redesign, built into the harness
  first (`signing-rev9/RESULT.md`, harness tree `6a880e8e...`), written in by the team's decisions (Amendment 1). One
  line per decision:
  1. Normalizers (section 7 step 0, and the label text): N1 (curried scalars -> `Fin 1 → ℝ`, positional index map,
     keyed on form: claim kind, reference template, the statement's form) and N2 (nu = a * lam, a from the spec,
     refused for a = 0 or a non-literal a, keyed on a leading binder named `nu`), each rewrite certified per unit in
     Lean (`n1_u<i>`, `n2_u<i>`) or the unit falls back to the raw route; "a normalizer can change a unit's route,
     never manufacture a MATCH"; `harness/normalize.py` and its tests named.
  2. Two miss counters (sections 7, 11, 14): escapes and fired-but-uncertified, `score.py` `normalizer` (`escapes`,
     `uncertified`), printed in every pilot and full report.
  3. MINMAX_TAC (section 7 (a)): one more alternative of the equation battery, sound as any alternative of `first`;
     first (EQ_SQRT) when the reference leaf prints `Real.sqrt`, last (EQ) otherwise, as RESULT.md records; re-printing
     the references without `Real.sqrt` stays closed until after the full run.
  4. Staged definitions file (sections 5, 15; `writer-prompt-check.md`): `common/functions.md` (`docs/spec-format.md`
     lines 234-238 only), a new writer input, sha256 `e5af8885...`; leak check rerun on it (word list absent; family
     table F1-F7 and B1 all "no family steer", F5-F7 a possible form nudge decided by the battery; Codex run 4 quotes
     neither it nor the new brief line); `writer-prompt.md` names it in one line, new sha256 `1dd83932...`; the minmod
     agreement with `physverify/expr.py`'s docstring is the non-staged test `test_staged_minmod_agrees_with_the_checker`;
     stage manifest `06c5a7d8...` unchanged, staged-tree digest `712705b5...` -> `a83a353f...`; the MINMAX gate keys on
     the reference printing `Real.sqrt`, a watch item for pilot 2 (`OPEN.md` item 32).
  5. LAM-CONVENTION split by Lean (sections 7, 10-14): LC-PROVED (scored faithful, own row), LC-FALSE (scored error,
     witness lam recorded, the lam <= 0 note), LC-UNDECIDED (reads, stop rule (d)), both os results HARNESS_ERROR; the
     Conserves os_prove route by telescoping as built (38 of 40 conservation references; the two nonconservative ones
     keep the old behaviour; the existing os_refute can make a conservation unit LC-FALSE); what LC-PROVED certifies;
     primary includes LC-PROVED, the without-LC sensitivity always printed, both side by side and in the abstract when
     LC-PROVED > 1/3; the forewarning (pilot 1's rescore: 4/10 = 2/5); LC-PROVED by claim kind; inspection of any
     non-conservation LC-PROVED, label unchanged; rationale and two rejected alternatives.
  6. Freeze before the draw (sections 4, 8, 15): N1, N2, MINMAX_TAC, their tests, the label rows and the stager pinned by
     the harness tree `6a880e8e...`; its control rerun (`signing-rev9/`): every expected label at N and 2N, 0
     HARNESS_ERROR, one label change (C3 L1 -> LC-PROVED, explained in RESULT.md).
  7. Pilot 2 (section 4, "Pilot 2 (revision 9)"; sections 12, 16): SEED2 `P2 arm S pilot 2, 2026-12-15`,
     `tools/select_pilot2.py` (`e2d62201...`) and `pilot-units.txt` (`83148562...`) committed first; the draw
     (`pilot2-units.txt`, `a747d0a9...`, two runs byte-identical) committed next; pilot 1 out of the primary for good,
     its rescore exploratory; full-run primary = the 88 units in neither pilot (+ pilot 2's 10 if the five-sha check
     with `<P>` = pilot 2's staging commit passes); bounds for 88 (0.0335 per unit, 62 clusters 0.0472) and 98 (0.0301,
     68 clusters 0.0431).
  8. `tools/unit_keys.py` (section 15): the KeyError is fixed (it refuses a uid missing from `population.txt`), with
     tests; sha256 `e07ace0f...` -> `f8a052e4...`; `OPEN.md` item 32 closes it.
  9. Error rule text (sections 11, 12; `harness/SCORING.md`): "MISMATCH + OS-FALSE" -> "MISMATCH + OS-FALSE +
     LC-FALSE", matching `score.ERRORS_TEXT` (test `test_printed_error_rule_names_every_error_label`).
  Found while writing it in, left open for the signers (`OPEN.md` item 32): the read labels an LC-UNDECIDED unit may
  get; the referee bundles do not hold `common/functions.md`; the full run no longer rewrites a non-counting pilot's
  units; the pilot-2 folder name `runs/pilot2/`; pilot 2's two tvd_harten units share clusters with pilot 1's.
  **Closed in the final text (2026-12-15, after the harness follow-up A''; Amendment 1's dated line)**, one line per
  point of `OPEN.md` item 32:
  (a) The Burgers nonconservative unit: text unchanged, now [tested] by `test_burgers_nonconservative_lam_unstated_routes`
      (section 7).
  (b) LC-UNDECIDED reads: only LC-PROVED, LC-FALSE, AMBIGUOUS, OUR_BUG, enforced by `score.read_label`
      (`NARROW_READS`); finals `LC-PROVED (read)` / `LC-FALSE (read)` unscored, routed, in the LC summary (sections 7,
      10, 11); the reporting rule for unscored reads beside the primary rate (section 14); `harness/SCORING.md`.
  (c) `common/functions.md` in the referee bundles, checked against the stager's plan and scanned; the brief's one
      line; `referee-prompt.md` `bbe6e5e0...`; the leak check of the line (sections 10, 15; `writer-prompt-check.md`).
  (d) The full run writes the 88 in every case, with the reason (sections 4, 12).
  (e) `runs/pilot2/` and `score.py --phase pilot` (section 4).
  (f) The pilot-1-cluster sensitivity, its 5 clusters enumerated, n for the 88 (85 units, 59 clusters) and the 98 (93,
      63) and their bounds (sections 4, 13, 14, 16; `tools/pilot1_clusters.py`).
  Harness tree `fe646385...` (section 15). Signatures: none yet.
- **Signed, 2026-12-15 (revision 9).** Revision 9 agreed by the team; no referee has run for this arm and no writer
  has run on pilot 2 (the only writer run is pilot 1's). Nothing under `harness/` changed; the harness tree is
  `fe646385...` at the signing commit. One line per edit:
  1. Header: AGREED at revision 9; the signed text is the commit that adds the header (main's id added by the team
     after the merge, in `OPEN.md`, as for revision 8); revision 8 kept as signed and superseded by Amendment 1;
     harness tree `fe646385...` and the sha256 of `writer-prompt.md`, `referee-prompt.md`, the staged `schema.md`, the
     staged `common/functions.md`, `select_pilot.py`, `tools/select_pilot2.py`, `tools/unit_keys.py`,
     `population.txt`, `pilot-units.txt`, `pilot2-units.txt`, `tools/pilot1_clusters.py`, `signing-rev9/RESULT.md`,
     `signing-rev9/controls/COMPARE.md`, `signing-rev9/A2.md` and `signing-rev9/STAGING.md`, each recomputed at that
     commit and equal to section 15's; the pilot-2 staging values added.
  2. Opening paragraphs: "DRAFT, not signed" replaced by the header; "This is revision 9, as signed"; the rest kept.
  3. Section 8: a paragraph "What revision 9's signature rests on": the controls (`signing-rev9/RESULT.md`, 0
     HARNESS_ERROR, 63 of 63 `perm_σ`, the one change against v3c, C3 L1 -> LC-PROVED), `signing-rev9/A2.md`'s rescore
     (labels identical) and the pilot-2 staging check (`signing-rev9/STAGING.md`: identical, yes).
  4. Section 15: heading and lead "to be confirmed at revision 9's signing" -> "confirmed at signing"; the harness
     tree row's "To be re-taken at revision 9's signing" -> "Confirmed at signing"; a row added for
     `signing-rev9/STAGING.md` (sha256 `3a1b3cfd...`); the staging paragraph names revision 9's check.
  5. `signing-rev9/STAGING.md` (new): pilot 2's keys by section 4's rule, staged twice at the tree `fe646385...` into
     two fresh directories outside the repository; manifests and staged trees byte-identical, yes (manifest
     `0ac19c94...`, staged-tree digest `e256e1c2...`, 16 files, `common/functions.md` `e5af8885...`); hashes, counts
     and yes/no only.
  6. `OPEN.md`: the "blocks signing" list of revision 9 emptied (the list before signing kept as history); item 32's
     header says closed in revision 9.
  7. This entry. Amendments: Amendment 1 only, unchanged.
