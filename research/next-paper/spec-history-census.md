# Spec-history census: claim fields in spec files that a later commit corrected

2026-12-14. Read-only census. Every count below is **from the git history at commit `0974ca76`** (first-parent
history of main up to that commit). No solver, checker or Lean run was made. The statement layer is not recounted:
the three statement errors of `research/next-paper/g1enc-referee/arm-10ii/PROVENANCE.md` (A: `lam = 0` left out of
the two local-maximum-principle claim theorems; B: Lax-Friedrichs positivity on [-1, 1] stated for `0 < lam`; C: the
`nu = 0` endpoint of the positivity/TVD statements) and the `lam` domain of `research/next-paper/domain-census.md` are
taken as given. The spec side of A, B and C never changed: no `positive_cfl` or `tvd_cfl` value in any spec file was
ever edited (the Lax-Friedrichs `positive_cfl` is `["-1", "1"]` from the file's first commit, `7afc9033`).

## Bottom line

- **No error shape reaches 6 clean instances. None reaches 2.** In the spec files proper (`schemes/`,
  `benchmark/{scheme-claims,outside,outside_v2,outside_v3,classes,variational,kernels,reconstruction}/`, `claims/`,
  `theories/`, `parametric/`) not one claim value was ever corrected: 19 of these JSON files were ever modified (17
  under `schemes/`, one variational, one reconstruction; the 5 class specs were only renamed, byte for byte), and
  every claim-field change in them adds a claim or a study case (class ii), except one kind relabel (class iii).
- Counting the claim readings of `benchmark/scheme-claims/claims.json` and the claims pipeline of rounds 5 to 7 as well,
  there is **1 class-(i) correction** (an order filled from a method name, round 5) and **3 class-(iii)** changes, each
  of a different shape.
- So no second natural error family exists at the claim->spec layer in this history. The natural errors the team
  found are all at the statement layer (PROVENANCE.md).

## Method

1. `git log --first-parent -M --name-status 0974ca76 -- '*.json' '*.jsonl'`: every JSON/JSONL file ever added,
   modified or renamed (3,370 paths). For each modifying commit (M or R), both blobs were parsed and flattened to
   leaves (a list of scalars, such as a range `["0", "1"]` or `named_claims`, is one leaf), and every changed leaf was
   recorded: 120,287 leaf changes (scratch script, not committed; renames followed with `-M`, so `schemes/classes/` ->
   `benchmark/classes/` in `48f0c424` is one file, changed in no leaf).
2. Kept: leaves that are a claim field, i.e. under `claims`, `named_claims`, `domain`, `conditions`, `parameters`, a
   symbol's `positive`, a claim `kind`/`claim`, a reading's `reading`/`formalization` (kind, override, relation),
   `expect`/`true` of a stated claim. Every other leaf of every spec file was also listed: the only ones that changed
   were two `name` strings (`31f2218c`, `bfd19376`) and `test.*` study data. Neither is a claim.
3. Excluded as not a spec (listed so nobody re-checks them): run outputs and stores (`papers/`, `benchmark/ec_s4/`
   outputs, `benchmark/sign_cover/lean_*_results.json`, `stepmap`, `crosscheck_*`, `mutation`, `differential`,
   `later_readings` sweeps, `claims_r5` manifests/slots, `imex_s2` inputs); the Julia reader's toy oracles
   (`benchmark/ec_s4/**/toys*`, `MANIFEST.json` `expected.*`: test labels of a checker under development, not claims);
   the published-sentence layer (`benchmark/outside*/items.jsonl`, `known_false.jsonl`, ERRATA: the one change to an
   existing item is a page number, `51460573`); the key/registry files (`later_readings/spec_keys.json`,
   `carry_rule.json`: types and key lists); and copies under `research/` (the arm-10ii `common/specs/uNN.json` changes
   in `98a40f87` are the revision-2 tag re-draw: the same spec files under new tags).
4. Two corrections that live outside any JSON history were found by reading `docs/FAULTS.md` ("Faults of our claims
   pipeline") and `benchmark/claims_r7/`; they are in the table with the commits that record them. A search of all
   commit subjects for "wrong range/sign/domain/claim", "corrected the spec/claim" and similar found nothing else.
5. Classes: **(i)** a wrong claim corrected, arguable from the commit message or diff alone; **(ii)** refinement or
   extension, the old claim was not wrong; **(iii)** unclear.

**Deduplication rule** (as PROVENANCE.md): one spec file (with its renames and every copy of it under `research/` or
`papers/`) counts once; one reading of `claims.json` counts once; a commit that makes the same edit in several spec
files is one row, and its instances are the distinct spec files. For class (i)/(iii) the instance is the one claim
corrected.

## Every claim-changing commit

### Spec files

| commit | date | file(s) | old -> new | class | why |
|---|---|---|---|---|---|
| `40b1cb2c` | 11-26 | 4 Burgers specs (`burgers-{engquist-osher,lax-friedrichs,rusanov}`, `broken-burgers-nonconservative`) | `claims.shock_speed` absent -> 2 cases, `x0` 1/4 | ii | new claim data: "shock-speed claims for the conservative and non-conservative Burgers specs" |
| `26fe62e1` | 11-26 | same 4 | 2 shock cases -> 4 (adds (1, -1), (1, -1/2)) | ii | added cases: "transonic Riemann cases" |
| `afc392a5` | 11-26 | 3 Burgers specs | `entropy_rarefaction` added; `entropy_stability` `{}` (LF: `cfl` "1") added | ii | new claims: "entropy claims for the Burgers specs" |
| `e24c3878` | 11-26 | 14 specs | `named_claims` absent -> list | ii | claims declared for the first time: "specs declare them" |
| `ffce5602` | 11-26 | 5 Burgers specs | `named_claims` += `selects_entropy_solution_semidiscrete` | ii | a new, weaker kind added beside the old one; nothing removed |
| `31f2218c` | 11-26 | 8 specs | `monotone_cfl` added (1, 1/3, 11/10), `named_claims` += `monotone_under_cfl` | ii | new claim kind |
| `7a85ff47` | 11-26 | 5 advection specs | `consistent_order`, `von_neumann_cfl` added (`["-1","1"]`, `["0","1"]`, `["0","11/10"]`) | ii | "exact order claims on the advection specs" |
| `4188a05f` | 11-26 | 4 specs | `named_claims` += `stable_for_small_cfl` | ii | new claim kind |
| `f5eac688` | 11-26 | `schemes/limiters/advection-minmod.json` | `claims` `{}` -> `tvd_cfl` `["0","1"]`, `order_l1.combined` 2 | ii | the spec gets its limiter claims when five-point stencils arrive (`3657b5b3`); `{}` claimed nothing |
| `bfd19376` | 11-26 | 2 limiter specs | `named_claims` += `local_max_principle_under_cfl` | ii | new claim kind |
| `b9366595` | 11-27 | `benchmark/variational/oscillator-rectangle-rule.json` | claim 4: `consistent_order_p`, p 1, `true: false` -> `exact_order_p`, p 1, `true: false`; new claim `consistent_order_p` p 1 `true: true` | **iii** | "consistent_order_p means order at least p (as in the scheme layer); new exact_order_p". The kind was redefined; under its old (exact-order) meaning the old claim was right, under the new meaning its label would be wrong. Whether this is a wrong claim or a registry change depends on which definition one takes |

Not a claim field: `e2ebdb63` (`benchmark/reconstruction/eno/eno3-tie-left.json`, a `why` string; the message says "No
'c', 'expect', 'confidence' or claim is touched").

### Claim readings (`benchmark/scheme-claims/claims.json`: our paper-style claims and their formalizations)

| commit | date | claim, reading | old -> new | class | why |
|---|---|---|---|---|---|
| `ccbf51a5` | 11-26 | C07 r1, r2; C08 r1 | `unformalized` -> `monotone_under_cfl` on a spec | ii | a missing check filled; no claimed value changed |
| `36160668` | 11-26 | C04 r2 | `positive_under_cfl`, override `positive_cfl` `["0","2"]`, relation `sufficient` -> `von_neumann_stable_under_cfl`, `von_neumann_cfl` `["0","2"]`, relation `necessary` | ii | the old formalization was labelled a sufficient proxy (verdict UNKNOWN, gap "missing check"); same range, exact check |
| `36160668` | 11-26 | C01 r2; C19 r1, r3; new C19 r4 | `unformalized` -> `consistent_order_p`; C19 r1 text "global error" -> "global error in l2 or L1, refining dx at fixed dt/dx", override `order.combined` 1 | ii | sharpened wording, new formalizations |
| `9bbd5d87` | 11-26 | C06 r1 (third component) | `unformalized` -> `stable_for_small_cfl` | ii | a missing kind filled |
| `6843f5ff` | 11-26 | C18 r2; new C18 r3, r4; C02 r2; new C21, C22 | C18 r2 "order 2 including at smooth extrema (pointwise, L-inf)" -> "... as a global error in the max norm (L-inf), on sine data"; the pointwise half moves to the new r3 (truncation) | ii | one ambiguous reading split in two; neither half was claimed wrong |
| `a3de4c57` | 11-26 | C12 r1, new C12 r2, r3; C13 r1, new r2 | "shocks at the Rankine-Hugoniot speed" -> "(unconditional)", plus a conditional reading | ii | split into conditional/unconditional readings |
| `a3de4c57` | 11-26 | C19 r4 | "order 1 in dx at fixed small dt" -> "order 1 in dx when dx is refined at a fixed dt small enough that the CFL condition a dt/dx <= 1 holds at the finest dx" | **iii** | new `why`: "refining dx at a fixed dt that violates the CFL condition at the finer grids makes upwind unstable, and then the reading is false". That argues the literal old text was too wide, but the old `why` already said "under the CFL condition", the formalization (spec and override) did not change, and the commit calls it "states the CFL condition at the finest dx". Arguably (i); counted (iii) |
| `bc2f68b5` | 11-26 | new C23 | added | ii | new claim |

Verdict-only commits (`0657f8dc`, `4172909c`, `3d46c868`) change `actual`/`gap` fields and no claim field.

### Claims pipeline of rounds 5 to 7 (claims read from published code)

| commit | date | claim | old -> new | class | why |
|---|---|---|---|---|---|
| `8c3dae2a`, `7d579dcd` (recorded); fill by `benchmark/claims_r5/resolve.py` `fill` | 12-08 | mberto79/XCALibre.jl #5 (`RK4`) | order 4 (filled from the name "RK4" via the closed list) -> "true order at most 2" (dated correction lines, `benchmark/claims_r7/corrections_r7.py`) | **i** | `AUDIT_FILL_R7.md`: "the docstring the writers saw says these schemes 'are not time accurate', and the update rule gives order at most 2. That claim was wrong, and we wrote it." Not in any JSON's history: the order is computed by the resolver, and the correction is a dated line beside the report |
| `558700b0` | 12-09 | GeoscienceAustralia/anuga_core #3, #4 (`benchmark/claims_r7/anuga_ct/DOMAINS_R7.json`) | domain "shallow-water Domain (stricter reading; see STOP)", status "defaulted (ambiguous)" -> `Generic_Domain`, "settled (ruling)" | **iii** | a flagged default for an ambiguous case, settled by a preregistered ruling ("graded statement narrowed"); the commit does not say the old reading was wrong |

Not claim changes: `3924baaa` (`INPUTS_R6.json`: which keys get a fresh writer).

## Count per error shape (from the git history at `0974ca76`)

| shape | class (i) instances | class (iii) instances | commits | decoy candidates under DECOYS.md |
|---|---|---|---|---|
| parameter value filled from a method name, against the evidence (order 4 for a scheme of order <= 2) | 1 | 0 | `8c3dae2a`, `7d579dcd` | the audit's other 6 name-based fills (3 round-4 names measured and met, 3 round-5 fills "consistent with or silent on their order"). Only the first 3 are known correct, and by measurement, not by text a referee sees; whether any is arguable from referee-visible text alone was not checked. At most 6, likely fewer |
| claim kind redefined under a stated claim (exact order vs order at least p) | 0 | 1 | `b9366595` | correct `consistent_order_p` / `exact_order_p` claims exist in `benchmark/variational/` and the scheme specs, arguable from the registry gloss; not counted, the shape has no clean instance |
| a reading missing a stability (CFL) condition on a refinement claim | 0 (1 if C19 r4 is read as (i)) | 1 | `a3de4c57` | C19 r1 ("refining dx at fixed dt/dx") and the CFL-scoped readings of C19 r4 itself would be decoys; not counted, same reason |
| ambiguous domain settled by a ruling | 0 | 1 | `558700b0` | none: a ruling, not text |
| range too wide / wrong endpoint / wrong sign convention **in a spec file** | **0** | 0 | (none) | n/a |

Distinct class-(i) instances in total: **1**. Class (iii): **3** (`b9366595` one claim, `a3de4c57` one reading,
`558700b0` one ruling that settles the domain of two claims of one repository in the same way, counted once).

## Conclusion

No error shape reaches 6 clean instances; the largest has 1. In the scheme, class, variational, conserved-quantity and
theory spec files, the git history at `0974ca76` contains no corrected claim value at all: every claim-field edit adds a
claim, a kind or a study case, and the one kind change (`b9366595`) follows a redefinition of the kind. The single
clean claim->spec error is the round-5 order filled from the name "RK4" (`8c3dae2a`), in the claims pipeline, not in a
spec file, and with no text-arguable decoys established. A second natural error family for a decoy-scored arm does not
exist in this history; any such arm would have to plant its errors.
