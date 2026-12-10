# EC s4, M7 step 4: the frozen reader on the 13 in-stage keys (report)

The Julia differential (reading vs a real Julia 1.10) was run on the toy batches A/B/C only, never on the 13 keys.
After the refreeze it showed 0 VERIFIED/REFUTED mismatches. Before -> after, per batch, all toys (agree / mismatch /
julia-error / skipped), from `benchmark/ec_s4/differential/COUNTS.md` and `differential/rerun/COUNTS.md` as summarised
in `benchmark/ec_s4/RERUN_REPORT.md`: A 2393 / 14 / 0 / 29 -> 2407 / 0 / 0 / 29; B 1571 / 79 / 2 / 13 -> 1417 / 0 / 1 /
12; C 1350 / 23 / 0 / 7 -> 1313 / 0 / 0 / 7 (mismatches on VERIFIED/REFUTED toys: A 14 -> 0, B 74 -> 0, C 23 -> 0;
the 5 B mismatches before were on UNKNOWN toys, logged only). The differential replaced the registered helpers
ln_mean / inv_ln_mean by the exact log mean, so it does NOT test the [helper:math] name-trust (A5), and it skipped
near-diagonal points (log-mean arguments within 2^-20). The two mutation review rounds found 0 false VERIFIED of
5919 non-EC mutants, a bound for that mutant distribution only. One repository dominates: all 13 keys are
Trixi.jl's, so this is a study of that repository's fluxes, not a survey.

Scope. Every reading resolves dispatch as Julia would for Float64 states and parameters, and a VERIFIED is a statement about the formula that selects. Neither the verdict line nor the certificate says this. It covers no other number type: BigFloat, dual numbers and integer arguments are not read, and the reader treats Float32 values as Float64, so a method specialised on Float32 can be missed or chosen wrongly (addendum A5). R2 makes the reading UNKNOWN when a method of the same arity is specialised on another number type, but a single concrete method such as f(x::Float64) does not trigger it, and its VERIFIED still covers only Float64 calls. It is also exact real arithmetic on that formula, not a statement about rounding (see the [helper:math] and [lit:text] sentences where they appear).

## Headline

**The A2 package tripwire fired (15 hits). By A2 every one of the 13 keys is UNKNOWN 'package-level overload' under
both readings.** The reader's own readings were run for the record and are reported below as "not counted".

Raw outputs (committed before this report, d50f8fbd "EC s4: raw run outputs, 13 keys, primary and S"):
`out/SUMMARY.md` / `SUMMARY.json`, one JSON per key per reading, `out/tripwire.json`, `out/m4_*.json`. Run script
`run13.py` (committed before the run, bfe75bda, with `TIMEOUT_S = 1200`).

Run record: worktree HEAD at start bfe75bda (branched from main be272a18); reader tree
ad8d00613b9ec0cf799cd4788fedfffb4334794b (guard passed; enforced pin 20261210T120157Z-ec-s4-addendum-reader-2.md);
clone trixi-framework/Trixi.jl at bf8b8f74d37311527e0cd5a83a212543689bb077, working tree clean; CPython 3.12.15;
timeout 1200 s wall per key per reading (none hit; every run took 11-17 s); no crash, no rerun. File set given to
check_key: every *.jl under the clone's src/ (repo-relative paths).

## What is proved, tested, conjectured

- Proved (formal identity per N0, independently re-checked): under the S reading, keys 12 and 13 (Burgers
  `flux_ec`, orientation and normal) satisfy consistency and Tadmor's condition against the M3 pair as identities of
  real arithmetic, re-check ok, tags `[macro:muladd]`, no `[helper:math]` and no `[lit:text]` (literals read: `6`,
  and `1` for the normal form; all exact). **Not counted**: the tripwire makes both keys UNKNOWN.
- Tested: nothing on the keys beyond the reader. The Julia differential and mutation rounds are on toys only (first
  paragraph).
- Conjectured (our reading of the hits, not a rule): the tripwire hits are Trixi's own NaN-returning `sqrt` / `log`
  wrappers, GPU device overrides of `Trixi.log`, and the promote-and-forward pair of `ln_mean` / `inv_ln_mean`. For
  positive Float64 arguments each of them is the mathematical sqrt / ln / log mean, so we think the fire is a needless
  UNKNOWN in the exact-real sense. A2 is registered as a static rule and is applied as written.

## Step 2: tripwire (A2 + A2.1)

325 files (all *.jl under src/ and ext/; list in `out/tripwire.json`). Fired: yes. Prediction "does not fire",
P = 0.95 (ungraded): **wrong**.

| name | where | form | why |
|---|---|---|---|
| sqrt | src/auxiliary/math.jl:89 | unqualified | `sqrt(x::Real)` |
| sqrt | src/auxiliary/math.jl:95 | unqualified | `sqrt(x::Float64)` |
| sqrt | src/auxiliary/math.jl:96 | unqualified | `sqrt(x::Float32)` |
| log | src/auxiliary/math.jl:137 | unqualified | `log(x::Real)` |
| log | src/auxiliary/math.jl:138 | unqualified | `log(x::Float64)` |
| log | src/auxiliary/math.jl:139 | unqualified | `log(x::Float32)` |
| log | ext/TrixiAMDGPUExt.jl:22 | qualified | `Trixi.log(x::Float64)` |
| log | ext/TrixiAMDGPUExt.jl:25 | qualified | `Trixi.log(x::Float32)` |
| log | ext/TrixiCUDACoreExt.jl:21 | qualified | `Trixi.log(x::Float64)` |
| log | ext/TrixiCUDACoreExt.jl:23 | qualified | `Trixi.log(x::Float32)` |
| log | ext/TrixiMetalExt.jl:21 | qualified | `Trixi.log(x::Float32)` |
| ln_mean | src/auxiliary/math.jl:196, 198 | unqualified | `(::Real, ::Real)` and `(::RealT, ::RealT) where RealT<:Real`: 2 applicable |
| inv_ln_mean | src/auxiliary/math.jl:236, 238 | unqualified | same pattern: 2 applicable |

Read after the raw commit: the math.jl `sqrt` / `log` methods are inside `@static if` blocks keyed on a package
preference (`sqrt_Trixi_NaN`, `log_Trixi_NaN`, the defaults). They define Trixi's own `sqrt` / `log` (shadowing Base's
inside the module) that return NaN for negative arguments; the Float64 methods call the LLVM intrinsics. The
`Float16` methods (lines 97, 140) are not hits because Float16 is not in A2's list. The `ln_mean(x::Real, y::Real)`
method is `ln_mean(promote(x, y)...)`.

## Step 3: per-key verdicts

Counted verdict (A2): UNKNOWN 'package-level overload' for all 13 keys, both readings. The reader's readings below are
**not counted**.

| # | key | primary (not counted) | S (not counted) | tags (S) |
|---|---|---|---|---|
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar, orientation | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 2 | compressible_euler_1d.jl:422 flux_ranocha, orientation | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 3 | compressible_euler_1d.jl:454 flux_ranocha, normal | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar, orientation | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar, normal | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 6 | compressible_euler_2d.jl:695 flux_ranocha, orientation | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 7 | compressible_euler_2d.jl:733 flux_ranocha, normal | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar, orientation | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar, normal | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 10 | compressible_euler_3d.jl:754 flux_ranocha, orientation | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 11 | compressible_euler_3d.jl:803 flux_ranocha, normal | U arithmetic macro | U operator overload: sqrt | macro:muladd |
| 12 | inviscid_burgers_1d.jl:117 flux_ec, orientation | U arithmetic macro | **V** (re-check ok) | macro:muladd |
| 13 | inviscid_burgers_1d.jl:127 flux_ec, normal | U arithmetic macro | **V** (re-check ok) | macro:muladd |

All reasons in R0 order, for the Euler keys under S (from `reasons_all`): 11 'operator overload' (R0.6: `sqrt`,
`log`, `max`, `min` defined in src/auxiliary/math.jl, which the reading reads because `ln_mean` lives there), then 3-5
'external call' (R0.7): `cons2prim` ("a definition the reader did not index: src/equations/equations.jl") and the
field `equations.gamma` / `equations.inv_gamma_minus_one` ("struct body not read: AbstractCompressibleEulerEquations").
So without the tripwire and without the R0.6 refusal, every Euler key would still have been UNKNOWN 'external call'.
Read after the raw commit, two of these look like reader surface gaps (needless UNKNOWN; neither can produce a false
verdict). We did not fix them or rerun:
- `cons2prim`: the only "definition" in equations.jl is `function cons2prim end` (line 603), a declaration with no
  method. ec_jl.definition_names counts it, index_file does not index it, so D7 marks the name hidden and refuses.
- `equations.gamma`: `struct CompressibleEulerEquations1D{RealT <: Real} <:` has its supertype on the next line and
  an inner constructor. The reader reports the struct body as not read. We have not traced which part it fails on.

## Step 5: grading

Grading uses the counted verdicts (A2). The reader's readings are shown alongside, labelled "not counted".

### P1 (primary; P = 0.85): MISS

P1 says the primary gives 13/13 UNKNOWN 'arithmetic macro'. Counted primary: 13/13 UNKNOWN 'package-level overload'.
That is a miss. Not counted: the reader's primary reading did give 13/13 'arithmetic macro: @muladd (file level)'. The
fact behind P1 (every key's file is wrapped in a file-level `@muladd begin ... end`) holds. If the team rules that
P1 is graded on the reader's reading rather than the counted verdict, it is a hit. That is the team's call, and we
made no such ruling here.

### P3 (S6: P1 false, so graded on the primary)

S's counted table equals the primary's (13/13 UNKNOWN 'package-level overload') and is not counted twice.

| # | V | U | R | verdict | reason code | hit |
|---|---|---|---|---|---|---|
| 1 | 0.70 | 0.28 | 0.02 | UNKNOWN | package-level overload | no |
| 2 | 0.72 | 0.26 | 0.02 | UNKNOWN | package-level overload | no |
| 3 | 0.70 | 0.28 | 0.02 | UNKNOWN | package-level overload | no |
| 4 | 0.68 | 0.30 | 0.02 | UNKNOWN | package-level overload | no |
| 5 | 0.68 | 0.30 | 0.02 | UNKNOWN | package-level overload | no |
| 6 | 0.70 | 0.28 | 0.02 | UNKNOWN | package-level overload | no |
| 7 | 0.70 | 0.28 | 0.02 | UNKNOWN | package-level overload | no |
| 8 | 0.68 | 0.30 | 0.02 | UNKNOWN | package-level overload | no |
| 9 | 0.68 | 0.30 | 0.02 | UNKNOWN | package-level overload | no |
| 10 | 0.70 | 0.28 | 0.02 | UNKNOWN | package-level overload | no |
| 11 | 0.70 | 0.28 | 0.02 | UNKNOWN | package-level overload | no |
| 12 | 0.95 | 0.05 | 0.00 | UNKNOWN | package-level overload | no |
| 13 | 0.93 | 0.07 | 0.00 | UNKNOWN | package-level overload | no |

**Hits: 0 / 13.** Brier (sum over V/U/R of (p - o)^2, mean over 13; 0-2, lower is better): **1.1127** (uniform
forecast: 0.6667). Log score (mean ln p(observed)): **-1.4966** (uniform: -1.0986). No observed verdict had p = 0, so
no -inf. Both scores are worse than the uniform forecast.

Not counted, for the record only: graded on the reader's S readings (keys 1-11 U, 12-13 V), hits would be 2 / 13,
Brier 0.8419, log score -1.0711 (uniform 0.6667 / -1.0986).

### Ungraded, reported

- Tripwire: fired (prediction: no fire, P = 0.95). See step 2.
- Symmetry (P = 0.95 symmetric for all 13): computed for 2 keys only (12, 13 under S: both symmetric). The other
  readings stopped at a static refusal before any evaluation, so symmetry was not computed for keys 1-11 or for any
  primary reading. Not determined.
- M4 (source cons2entropy vs M3 v; P = 0.85 no finding beyond a positive affine change), from `out/m4_*.json`:
  inviscid_burgers_1d.jl under S: equivalent, a = 1, l = 0. The three Euler files: not compared. Primary: 'arithmetic
  macro'. S: 'external call: field equations.gamma', the same struct-read refusal as above. No finding; M4 is not
  determined for Euler.
- M5 (ln_mean float64 series error over the N4 sample: x/y in [1 - 2^-6, 1 + 2^-6], 10^4 points, seed 20261210,
  measured with the frozen `ec_m4.helper_float_error`; `m5_ln_mean.py`, numbers in `m5.json`). Trixi's helper switches
  to the series `(x + y) / (2 + 2/3 f2 + 2/5 f2^2 + 2/7 f2^3)` when f2 = ((x - y)/(x + y))^2 < 1e-4. On the sample
  f2 <= 6.2e-5, so every point takes the series branch. Max relative difference to the 200-bit exact log mean:
  **3.31e-16** for ln_mean with every muladd fused (3.32e-16 unfused) and 2.71e-16 for inv_ln_mean fused (2.73e-16
  unfused). That is about 1.5 ulp. The series truncation error (order f^8 <= ~2^-56) is below the rounding error
  here. This is a transcription of the Julia text into Python float64, written after the raw commit. It was not run in
  Julia, and which muladds Julia fuses depends on the CPU, so both variants are given.
- Certified REFUTED (P = 0.05): none. M8 not triggered.

### Refusal reasons by reading

| reading | counted | reader's own reason (not counted) |
|---|---|---|
| PRIMARY | package-level overload: 13 | arithmetic macro: 13 |
| S | package-level overload: 13 | operator overload: 11; (VERIFIED: 2) |

### A3 (exploratory)

Keys whose read files define getproperty / convert / zero / one / promote_rule: **0 of 13**. All five names are in
the reader's OVERLOAD_NAMES, and the certificates' `static.operator_overloads` list only `sqrt`, `log`, `max`, `min`
(src/auxiliary/math.jl, for the 11 Euler keys). Files read: the key's equations file, plus src/auxiliary/math.jl for
the Euler keys.

### R2 cost (team condition)

(a) Toy cost of R2, from `RERUN_REPORT.md` / `differential/ATTRIBUTION.md`. R2 moved 261 REFUTED toys to UNKNOWN; 97
of them were the cause-2 mismatches it was written for (`dispatch_float_trap`, `avg(::Float64, ::Float64)` +
`avg(::Real, ::Real)`: B 74, C 23). The other 164 REFUTED and 13 EC VERIFIED toys were correct before and moved to
UNKNOWN:

| sub-case | REFUTED -> UNKNOWN | EC VERIFIED -> UNKNOWN |
|---|---|---|
| generic beside `::Real` (`dispatch_real_trap`) | 88 (B 69, C 19) | 0 |
| `::Integer` beside generic (`dispatch_type_pres`) | 76 (B 67, C 9) | 13 (B 9, C 4) |
| other (`dispatch_float_trap` beyond the 97 cause-2 toys) | 0 | 0 |
| total | 164 | 13 |

Besides these, 60 toys that were already UNKNOWN had their recorded reason changed to R2.

(b) Any narrowing of R2 would be a new amendment for a later run; none is applied to this run.

(c) On this run: **0 of 13 keys went UNKNOWN by R2, under either reading.** No certificate lists
'type-specialised dispatch' in `reasons_all`, so no method triggered it. That `reasons_all` holds every static
reason, not only the first, is our reading of the certificates. The real-population cost of R2 on these 13 keys is
0. Caveat: R2 only sees functions the reading resolves. `cons2prim` was not resolved (refused as hidden), and
`ln_mean` / `inv_ln_mean` are exempt by name (A2's second bullet covers them, and it fired).

## Disclosures

- `run13.py` was committed before any key was read, with `TIMEOUT_S = 1200`. No time limit was changed and nothing was
  rerun.
- After the run, one paragraph was added by hand to `out/SUMMARY.md` before the raw commit. It says the tripwire
  fired, so the verdict column is the reader's and is not counted. Nothing else in `out/` was edited.
- The M4 comparison was run inside the run script, before the raw commit. The M5 transcription and measurement were
  made after it, from the Trixi source (allowed after step 4).
- The reader, tripwire, guard, prereg files and KEYS.* were not modified. `git rev-parse HEAD:benchmark/ec_s4/reader`
  is still ad8d00613b9ec0cf799cd4788fedfffb4334794b.

## Provenance note (added 2026-12-10, after the merge)

The ids cited above (bfe75bda, d50f8fbd, f4c17c21) are pre-rebase branch ids; none of them is an ancestor of main.
The merge rebased them. Matched by subject (`git log --format='%h %s'`), main has:

| cited above | on main | content | `git rev-parse <id>:benchmark/ec_s4/run` (main) |
|---|---|---|---|
| bfe75bda | 0ad68102 | run13.py, "committed before the run"; also the "worktree HEAD at start" | 097dff7177e90d1da927a835ce9e4094425f545f |
| d50f8fbd | 3ae5619b | raw outputs | 5fa94353002281980cb22a6beb3f5cc8509f753d |
| f4c17c21 | 271dc2de | this report | 49d629e7733718d328501d1a2d0b031359602bb1 |

Each subtree hash is the same for the pre-rebase id and its main counterpart, so the content is identical. The
order (run script, then raw outputs, then report) holds on main: 0ad68102, 3ae5619b, 271dc2de are consecutive, in
that order. Lines 21-25 above are left as they are.

## Reading of the miss (added 2026-12-10, after the report)

1. P1 is graded on the counted verdict (UNKNOWN 'package-level overload' for all 13), so it is a miss. The reader's
   own primary reading ('arithmetic macro @muladd' on 13/13) is reported above but not counted.
2. The claim that the tripwire hits are needless UNKNOWNs is a conjecture. The package overloads (sqrt/log in
   src/auxiliary/math.jl, the ln_mean/inv_ln_mean forwards, the GPU log overrides) do replace the Base methods, and
   whether they agree with Base on the admissible domain is untested here. A later dated amendment and run test it.
3. The real miss is our calibration: we predicted the wrong failure mode, and P3 scored below the uniform forecast.

## Lessons (added 2026-12-10, after the report)

P3 scored worse than the uniform forecast (Brier 1.11 vs 0.67). We priced the reader's own surface (macros,
overloads it might meet in the key's files) and never priced the package around the keys; the A2 tripwire was
predicted not to fire at P = 0.95 and fired with 15 hits. Next time, scan the package-level surface before
predicting.

A held-out-set finding for stage 4 is not stated here: its evidence (benchmark/ec_s4/heldout/) is not on main as of
2026-12-10, so we leave it out until it is.

2026-12-10, later: the held-out evidence is now on main (benchmark/ec_s4/heldout/). The packages in the General
registry whose latest version depends directly on Trixi.jl number 10 (REGISTRY.md). Rules M1-M3, unchanged, give 58
candidate keys in them, 0 in stage 4 (36 out for a nonconservative pair or bathymetry, 22 for another system;
HELDOUT_KEYS.md and HELDOUT_KEYS.json), so rule H3 (fewer than 5 in stage) holds and no rule was relaxed. The fallback,
the same rules on Trixi.jl 0.18.9, gives 44 keys, 13 in stage 4, all 13 among the known keys and 0 new
(FALLBACK_KEYS.md and FALLBACK_KEYS.json). So the run 13 sample (n = 13) all comes from one package, and that is itself
a result: no held-out stage-4 set exists under the preregistered rules. This is why batch D is authored; see
benchmark/prereg/20261210T153143Z-ec-s4-batch-d-decision.md.
