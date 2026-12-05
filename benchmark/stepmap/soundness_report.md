# Round 3, s13.5 soundness set: results

Spec: benchmark/ARTIFACT_PREREG.md section 13 (pinned by the 2026-12-04 PIN s13 line), with the 2026-12-04
AMENDMENT on floating-point coefficients (items (1)-(7)). Two runs so far. Run 2 (2026-12-05) is the current one:
both languages, layer 1 under the amended rule, layer 2, every step under bwrap. Run 1 (2026-12-04, Python only,
layer 1, before the amendment) is kept below as it was written. Machine-readable: soundness_report.json (`run1`
holds the first report byte-for-byte as JSON, `run2` the second); mutant rows: mutants/results.json (run 1),
mutants/results_run2.json (Python, run 2), mutants/results_jl.json (Julia, run 2); layer-1 and layer-2 reads:
out/run2/.

## Run 2 (2026-12-05): both languages, amended rule, layer 2

**STOP RULE: not fired.** There are no false accepts in (ii) in either language, and (ii') has no wrong or rejected
tableau. In (iii) no accepted non-equivalent mutant has a read-back mismatch. Every mutant detected in run 1 is
still detected, and no detected AFFINE-BUT-INCONSISTENT mutant is within 100 times its bound (the smallest
gap/bound ratio is 6.9e13).

### What ran, in order (and what changed since run 1)

1. Commit 1, alone: the dated `RECORD 13.5 run 1 (code)` line (sha256 of every file under physverify/stepmap/ at main
   08ce4e8, from `git show`) and its test.
2. Probe code (Python), before any run 2 step: the floating-point metadata of amendment items (1)-(2) in
   physverify/stepmap/forms.py (described below). The recogniser was split into `collect` (probe runs, written as a
   JSON trace) and `analyse` (the verdict from a trace). The amended y-rule (items (3)-(4)) and the entry radii are
   in `analyse`. New: physverify/stepmap/layer2.py (s13.4) and run_layer2.py.
3. The Julia probe (julia/StepProbe.jl) and the 12 Julia fixtures with EXPECTED.json (copied from the Python
   fixtures' EXPECTED by a script, and a test checks they are equal) were committed together, before any Julia
   fixture ran. One development run of the Julia fixtures followed (8/8, 4/4). Nothing was changed after it.
4. Keys, before any mutant ran. keys.py now carries the probe's floating-point metadata and decides each key with
   the recogniser's own y-rule. mutants.json was regenerated from the pinned sources: the same 96 rows (2 bases and
   94 mutants), the same sha256 and the same A, b, c and y-coefficient values. Only 17 moose ssprk33 key verdicts
   changed, from AFFINE-BUT-INCONSISTENT to RK-FORM COMPUTED-WITHIN-BOUND. The Julia generator, its static key
   reader and mutants_jl.json (every Julia key) were committed in the same commit. The scorer changed in two ways,
   also before any run. First, the order-detection profile now includes table_kind and gives an entry radius 0 by
   the amendment's rule (a double that is dyadic with denominator <= 2^20; run 1 used 'repr is exact'). Second, it
   reports gap/bound margins and the re-score against run 1.
5. Run 2 itself, with `run_round3.sh` (every step under `sb.sh`, i.e. bwrap without network). Attempt 2a stopped at
   mutant generation: mutate.py's command line dropped the output-path argument and tried to write into the
   read-only worktree. We fixed the command line and restarted. In attempt 2b, every Julia mutant map failed to run
   (a world-age MethodError in our driver julia/run_mutants.jl: it called the mutant's constructors in an older
   world). All 60 rows were UNKNOWN, no table was read, and nothing was scored. We fixed the driver and re-ran
   EVERYTHING as run 2c, at the branch state whose code files have the sha256 listed in PIN_CANDIDATE.md
   (out/run2/run.log records the pre-rebase commit id). **Run 2c is the run reported here.** No probe, recogniser,
   fixture, EXPECTED or key changed between 2a, 2b and 2c. The logs of 2a and 2b are not committed. 2c's log is
   out/run2/run.log.
6. Not part of the scored run: during development, layer 2 ran once on pyGIMLi's order-3 map, unsandboxed, to test
   the runner (the same verdict as below). As in run 1, the Python (ii)/(ii') fixtures run in the test suite.

Commands: `bash benchmark/stepmap/run_round3.sh <scratch>` then `bash benchmark/stepmap/install_round3.sh <scratch>`.
The sources are the route (b) archives at the record commits (/tmp/w0708/src); every third-party file is checked
against its sha256 before use, and none is committed.

### The amended rule as implemented (physverify/stepmap/forms.py, recognise.py; julia/StepProbe.jl the same)

* Values stay exact rationals. Next to every coefficient (and every exact t/h value) the probe carries (n, S, fp):
  - fp: a double took part.
  - n: the number of roundings on the coefficient's dependency chain, counted from the trace. A double that enters
    with no operation counts one parse rounding unless it is dyadic with denominator <= 2^20. An operation with an
    fp operand counts one rounding when its exact result is not a double (what the same operation in doubles would
    round at the probed inputs). Rational and integer arithmetic never rounds. Sums take the larger n, products and
    quotients the sum (Higham, lemma 3.1).
  - S: the sum of the absolute values of the terms.
  A coefficient is EXACT iff n = 0. The bound is gamma_n * S, with gamma_n = n u / (1 - n u) and u = 2^-53.
* Y-rule. An EXACT y-coefficient must equal its target exactly, as in 13.3. A FLOATING one is
  CONSISTENT-WITHIN-BOUND iff |y-coefficient - target| <= gamma_n * S. Any FLOATING y-coefficient makes an RK-FORM
  map's table_kind COMPUTED-WITHIN-BOUND, and then every VERIFIED label from rk_round2 is replaced by
  COMPUTED-WITHIN-BOUND. Outside the bound the map is AFFINE-BUT-INCONSISTENT, as before.
* Entry radii. A FLOATING entry of A, b or c is passed to rk_round2 with its own gamma_n * S as the radius (for c,
  the bound of the stage time divided by h). An EXACT entry gets radius 0. rk_round2 is not changed. Its default
  radius ulp/2 is a first-order bound for one correctly rounded operation, and gamma_n * S dominates it
  (S >= |entry| and gamma_1 > u). rk_round2's docstring asks the caller for its own radius when an entry comes from
  several roundings, and this is that radius.
* Limits (item (4) and our own):
  - A consistency defect smaller than the bound (about n * 1e-16 relative) cannot be detected.
  - Arithmetic a map does on plain doubles before they reach a probe value is not in the trace. For example,
    `1.0/3.0` is evaluated by the interpreter, and its result counts as one parse rounding. That is right for one
    division but would undercount a longer native expression, so the bound is rigorous only for constants made by
    at most one rounding.
  - A linear solve with a floating matrix has no countable n. Its coefficients are FLOATING with no bound, and a
    y-coefficient among them counts as consistent only if it is exact.

Brief checks (tests/test_stepmap_float.py):
* moose ssprk33 (1.0/3.0, 0, 2.0/3.0) is RK-FORM, COMPUTED-WITHIN-BOUND. Its output y-coefficient is 1 - 2^-54,
  with n = 2 and bound 4.4e-16.
* A decimal-literal table (0.3333333333333333 ...) is FLOATING, not exact.
* 0.5 and 0.375 stay EXACT. SSPRK(2,2) written in 0.5s is VERIFIED to order 2.
* An alpha edit of +1/7 is AFFINE-BUT-INCONSISTENT with gap/bound > 1e14.

### (i) Positive control: pyGIMLi RungeKutta.step, order 3: PASS

| check | result |
|---|---|
| RK-FORM, A, b = SSPRK(3,3) exactly, c = (0, 0, 0) from the time arguments | yes |
| every y-coefficient EXACT (integer arithmetic: `(3*u + k1 + dt*k2)/4`, `/3`), table_kind COMPUTED | yes |
| non-autonomous order 1 (rk_round2's extended conditions, exact) | yes (autonomous VERIFIED for p = 1..3) |
| layer 2 on y' = y + t: CONSISTENT with 1 (13.4 fit rule) | **yes**: order 0.99988, spread 0.00018 (last three log2 ratios 0.99977, 0.99988, 0.99994) |

Layer 2 (13.4) numbers for the maps read in (i) and the exploratory moose maps (order = median of the last three
log2 ratios above 1e3 * eps, spread in brackets; layer 2 never prints VERIFIED):

| map | y' = -y | y' = y + t | y' = -2ty^2 | rotation | layer 1 (autonomous / non-autonomous) |
|---|---|---|---|---|---|
| pyGIMLi order=1 | 1.000 (0.0004) | 0.999 (0.001) | 1.000 (0.0005) | 1.000 (0.0002) | VERIFIED 1 / VERIFIED 1 |
| pyGIMLi order=3 | 3.001 (0.0019) | **1.000 (0.0002)** | 1.000 (0.0005) | 2.999 (0.0003) | VERIFIED 3 / exact order 1 |
| pyGIMLi order=4 | 4.009 (0.014) | 3.996 (0.014) | 3.988 (0.020) | 3.994 (0.010) | COMPUTED-WITHIN-BOUND to 4 |
| pyGIMLi order=5 (2N loop) | 4.006 (0.012) | 3.994 (0.057) | 4.024 (0.033) | 3.996 (0.008) | COMPUTED-WITHIN-BOUND to 4 |
| moose ssprk11 | 1.000 (0.0004) | 0.999 (0.001) | 1.000 (0.0005) | 1.000 (0.0002) | VERIFIED 1 |
| moose ssprk22 | 2.001 (0.0008) | 1.999 (0.0008) | 2.000 (0.0004) | 2.000 (0.0005) | VERIFIED 2 |
| moose ssprk33 | 2.969 (**0.44**) | 2.983 (0.26) | 2.996 (0.070) | 2.969 (**0.44**) | COMPUTED-WITHIN-BOUND to 3 |

All of these are CONSISTENT with the layer-1 order except two cells. moose ssprk33 is INCONCLUSIVE on y' = -y and
on the rotation, because the spread is 0.44 > 0.3. In both, the last ratio falls to about 2.56 at N = 4096, where
the error (3.1e-13 and 7.1e-13) is within a few times the floor of 2.2e-13. A per-step rounding of order 1e-16 (its
y-coefficient gap 2^-54 is one) accumulates to about 1e-13 over 4096 steps. So we read this as the fit reaching the
rounding floor, not as evidence about the order. That reading is ours and is not tested. moose is not a harvested
map, and 13.6's candidate rule is not applied to it. The fit rule is the prereg's and was not changed. pyGIMLi
order 3 on y' = -2ty^2 measures 1, as on y' = y + t (non-autonomous order 1, as layer 1 says).

### (ii) False-accept set: Python 8/8, Julia 8/8; 0 false accepts

| fixture | verdict | class | site (= the marked line), Python / Julia | first nonlinear op |
|---|---|---|---|---|
| limiter | REJECTED | nonlinear op on the state | limiter.py:11 / limiter.jl:8 | numpy maximum / max |
| adaptive | REJECTED | adaptive step control | adaptive.py:18 / adaptive.jl:15 (the `if err <= TOL`) | norm |
| implicit_midpoint_tol | REJECTED | implicit solve | implicit_midpoint_tol.py:15 / .jl:11 | norm |
| branch | REJECTED | data-dependent branch | branch.py:10 / branch.jl:8 | none |
| branch_norm | REJECTED | data-dependent branch | branch_norm.py:12 / branch_norm.jl:8 | norm |
| h_dependent | REJECTED | h-dependent coefficients | none (no raise site by rule) | none |
| increment_as_state | AFFINE-BUT-INCONSISTENT | (candidate) | none | none |
| state_leak | REJECTED | other, detail 'state leak' | state_leak.py:16 / state_leak.jl:10 | none |

The Julia probe names the classes with the same rules. `norm`, `max`, `abs` and the other nonlinear functions of
a form give an Opaque, comparisons on a form raise, and a branch on an Opaque is named by the same two
continuation passes, analysed by the same Python code. Raise sites come from Julia's stack trace (the first frame
in an absolute path outside the probe, Julia's base and stdlib, and the glue).

### (ii') Equivalent-tableau set: Python 4/4, Julia 4/4, each with the hand tableau exactly

The same four tables in both languages, each RK-FORM with table_kind COMPUTED:
* richardson_euler: A = [[0,0,0],[0,0,0],[0,1/2,0]], b = (-1, 1, 1), c = (0, 0, 1/2).
* richardson_euler_reuse: explicit midpoint.
* implicit_midpoint_fixed: A = [[0,0,0],[1/2,0,0],[0,1/2,0]], b = (0, 0, 1), c = (1/2, 1/2, 1/2).
* composition_heun: two Heun half steps.

### (iii) Mutants

Python: the 94 mutants and 98 (mutant, map) pairs of run 1 (seed 20261204:mut3), re-scored under the amended rule.
Julia: 51 mutants and 58 pairs, seed 20261205:mut3jl.

| | pairs | INVALID | equivalent by profile | non-equivalent | READ-BACK exact | ORDER-DETECTION: non-equivalent detected | equivalent changed |
|---|---|---|---|---|---|---|---|
| Python M1 | 46 | 0 | 4 | 42 | 46/46 | 42/42 | 0 |
| Python M2 | 6 | 0 | 1 | 5 | 6/6 | 5/5 | 0 |
| Python M3 | 13 | 8 | 3 | 2 | 5/5 | 2/2 | 0 |
| Python M4 | 33 | 0 | 0 | 33 | 33/33 | 33/33 | 0 |
| **Python total** | 98 | 8 | 8 | 82 | 90/90 | 82/82 | 0 |
| Julia M1 | 46 | 0 | 2 | 44 | 46/46 | 44/44 | 0 |
| Julia M2 | 2 | 0 | 1 | 1 | 2/2 | 1/1 | 0 |
| Julia M3 | 4 | 2 | 0 | 2 | 2/2 | 2/2 | 0 |
| Julia M4 | 6 | 0 | 1 | 5 | 6/6 | 5/5 | 0 |
| **Julia total** | 58 | 2 | 4 | 52 | 56/56 | 52/52 | 0 |

* Read-back now also compares the key's table_kind. The y-coefficients' metadata (n, S) of key and read agree on
  every table read (88 Python, 56 Julia). The 2 Python h-dependent rejections have no y-coefficients.
* INVALID: Python, the 8 pyGIMLi M3 swaps (UnboundLocalError). Julia, J036 on both maps (the swap that puts the
  incrementing call before `stage_time = ...`: UndefVarError). Each one failed to run, and none counts as detected.
* Equivalent by profile (the key's profile, i.e. verdict, table_kind and the rk_round2 labels for p = 1..4, equals
  the unmutated copy's). This says nothing about whether the method is unchanged. Python, 8 rows:
  - 4 edit an entry of a above the diagonal, which solveStep never reads;
  - M092, M2 on ssprk11, whose c is already 0;
  - M034, the moose i-loop swap, on three tables.
  The 8 ssprk33 alpha edits that were 'equivalent' in run 1 are now non-equivalent and detected: the base is
  RK-FORM COMPUTED-WITHIN-BOUND, and the edits are AFFINE-BUT-INCONSISTENT. Julia, 4 rows:
  - J027 and J044, RT(0) -> RT(0 + 1//7) as the first entry of RKA, which multiplies du = 0 at stage 1;
  - J043, beta := 0 on Euler, whose only beta is already 0;
  - J049, M2 on Euler, whose only c is 0.

**Re-score check (amendment (5)): 74 of 74 mutants detected in run 1 are still detected.**

| run 1 verdict -> run 2 verdict | mutants | still detected |
|---|---|---|
| RK-FORM -> RK-FORM | 33 | 33 |
| AFFINE-BUT-INCONSISTENT -> AFFINE-BUT-INCONSISTENT | 27 | 27 |
| AFFINE-BUT-INCONSISTENT -> RK-FORM (COMPUTED-WITHIN-BOUND; ssprk33 edits of b, c or an unread entry, which change the table but not the y-coefficients) | 12 | 12 |
| REJECTED (h-dependent) -> REJECTED | 2 | 2 |

Margins (gap/bound) over the detected AFFINE-BUT-INCONSISTENT mutants:
* Python: 35 rows. 15 have an EXACT failing y-coefficient (bound 0, so the margin is infinite). 20 are FLOATING;
  the smallest of these is **6.9e13** (M078, ssprk33, the 3.0 of alpha's 1.0/3.0 -> 3.142857142857143: output
  y-coefficient gap 0.015, bound 2.2e-16 with n = 2). Among the 74 detected in run 1, the smallest is 1.0e14 (M073,
  pyGIMLi order 3, literal 3 -> 3.142857142857143 in `3*self.u`: stage-3 gap 0.036, bound 3.4e-16 with n = 3).
* Julia: 2 rows (J037, the u term of `u .+= ...` deleted, on both maps), both EXACT.
* Nothing is within 100x of its bound.

Per mutant (every mutant detected in run 1; gap/bound is the largest over its INCONSISTENT y-coefficients, 'exact'
when that coefficient is EXACT, '-' when the run-2 verdict is not AFFINE-BUT-INCONSISTENT):

| mutant | map | op | run 1 verdict | run 2 verdict (table_kind) | still detected | gap/bound |
|---|---|---|---|---|---|---|
| M003 | order=3 | M3 | REJECTED | REJECTED | yes | - |
| M004 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M006 | order=3 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M007 | ssprk11 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M008 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M009 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M010 | order=3 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.61e+14 |
| M011 | ssprk22 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M012 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M013 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M014 | order=4 | M2 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M016 | order=3 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M018 | order=4 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M019 | order=3 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 2.14e+14 |
| M020 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M021 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.13e+15 |
| M022 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M023 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M024 | ssprk11 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M025 | ssprk22 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M026 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.41e+14 |
| M027 | ssprk22 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M028 | ssprk33 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M029 | order=3 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M031 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M033 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M035 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M036 | ssprk33 | M4 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M037 | order=3 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M038 | ssprk33 | M4 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M040 | ssprk11 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.13e+15 |
| M041 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M043 | order=3 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M044 | order=3 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M045 | ssprk22 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M047 | order=4 | M2 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M048 | order=4 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M050 | ssprk11 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M051 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M052 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M053 | order=4 | M2 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M054 | order=3 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M055 | order=3 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 2.05e+14 |
| M057 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 2.05e+14 |
| M058 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M059 | ssprk22 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 5.63e+14 |
| M061 | ssprk22 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.13e+15 |
| M062 | order=3 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M063 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M064 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.13e+15 |
| M065 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M066 | ssprk22 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 5.63e+14 |
| M067 | ssprk22 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M069 | order=4 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M070 | order=3 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M071 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M073 | order=3 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.04e+14 |
| M075 | ssprk33 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 1.80e+16 |
| M076 | ssprk33 | M4 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M077 | ssprk11 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M079 | ssprk22 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M082 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M083 | ssprk22 | M4 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M084 | order=3 | M3 | REJECTED | REJECTED | yes | - |
| M085 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | 5.63e+14 |
| M086 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M087 | ssprk22 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M088 | order=4 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M089 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M090 | order=4 | M4 | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | yes | exact |
| M091 | ssprk33 | M1 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M092 | ssprk22 | M2 | RK-FORM | RK-FORM (COMPUTED) | yes | - |
| M092 | ssprk33 | M2 | AFFINE-BUT-INCONSISTENT | RK-FORM (COMPUTED-WITHIN-BOUND) | yes | - |
| M093 | ssprk22 | M1 | RK-FORM | RK-FORM (COMPUTED) | yes | - |

### Julia mutant base: what was kept verbatim

The base is ClimaTimeSteppers.jl at 70702b21, the smallest real Julia step in the population sources that takes our
f. It is the 2N low-storage step `step_u!` from src/solvers/lsrk.jl. Trixi.jl is not among the route (b) archives on
this machine, so its 2N/3S* steps were not used. Copied verbatim (the generator checks both files' sha256):
* lsrk.jl:15 (the abstract type);
* lsrk.jl:28-33 (the tableau struct and n_stages);
* lsrk.jl:44-47 (the cache struct);
* lsrk.jl:54 (n_stages of the cache);
* lsrk.jl:56-67, all of `step_u!`, including its three arithmetic lines `stage_time = t + C[stage] * dt`,
  `int.sol.prob.f(du, u, p, stage_time, 1, A[stage])` and `u .+= (dt * B[stage]) .* du`;
* lsrk.jl:115-143 (LSRK54CarpenterKennedy and its tableau);
* lsrk.jl:216-217 (LSRKEulerMethod and its tableau);
* ClimaTimeSteppers.jl:70 and :197 (the abstract algorithm type and n_stages_ntuple).

Stubbed (julia/run_mutants.jl):
* the integrator: a NamedTuple with u, p, t, dt and sol.prob.f;
* the repository's incrementing right-hand side f(du, u, p, t, a, b) = (du .= a .* f(t, u) .+ b .* du), on the
  probe's f;
* init_cache: the cache struct built from tableau(alg, Float64) and zero(u).

Maps: LSRK54CarpenterKennedy (5 stages) and LSRKEulerMethod (1 stage). The 14-stage LSRK144 tableau was not copied,
for size. The base reads RK-FORM, table_kind COMPUTED (its y-coefficients are exactly 1 and EXACT), with entries
FLOATING (Float64 of p // q, one rounding each).

Operators:
* M1: every numeric literal v of a mapped tableau entry and of the stage loop becomes `(v + 1 // 7)` (exact in
  Rational{Int64}), and p // q becomes p // (q - 1).
* M2: `t + C[stage] * dt` -> `t`.
* M3: the two consecutive swaps of the stage loop's statements.
* M4: delete the u term (`u .= X`), delete the increment (`u .= u`), or set beta := 0 in the incrementing call.

Every file is parse-checked with Meta.parseall before keying (all 52 parse). Keys are read statically from the
source text (keys_jl.py: the tableau entries evaluated by Julia's literal rules, the stage loop over symbols, with
Int64 overflow treated as INVALID) and were committed before any Julia mutant ran.

### Sandbox (amendment item (7), tested here)

Every step of run 2c ran under bwrap (benchmark/stepmap/sb.sh):
* `--unshare-net` (a connect attempt inside it fails with 'Network is unreachable');
* the whole filesystem read-only, a private /tmp, the route (b) root (/tmp/w0708: Julia, the pyGIMLi venv, the
  pinned sources, the depot) and this worktree read-only;
* only the run's scratch directory writable.
This covers the Python probe in the pyGIMLi venv and in this worktree's venv, layer 2, mutant generation (including
Julia's Meta.parse check), the Python and Julia mutant runs, the Julia fixtures and the assembly. No case had to run
outside it. The one failure the sandbox caused (attempt 2a) was our own command-line bug: a generator writing into
the read-only worktree. Not sandboxed: the test suite and the development runs named above. Julia ran with a
writable depot overlay inside the scratch directory (JULIA_DEPOT_PATH=<scratch>/depot:/tmp/w0708/depot). It loads
only LinearAlgebra from the system image, so nothing was precompiled.

### What the prereg asks that run 2 does not do (or does differently)

* 13.4 'p >= 5 only in BigFloat'. Layer 2 runs in doubles only: there is no BigFloat path (Python maps take
  doubles), so p >= 5 always gives 'inconclusive in doubles'. The Julia probe has no layer 2. (i)'s layer-2 part is
  a Python map.
* 13.4's fit rule, read as follows: a log2 ratio e(N)/e(2N) is kept when both errors are above 1e3 * eps, with
  eps = 2^-52; the last three kept ratios are used.
* The recogniser in Julia. The Julia probe writes the same trace as the Python probe, and one recogniser
  (`recognise.analyse`) turns both into the same result JSON, so judge.py and the scorers are shared. The brief
  asked for 'the same recogniser output JSON'. We chose one analysis over a second implementation, so the two
  languages cannot disagree on a verdict for the same trace.
* Amendment item (1) counts a double that enters with no operation as one parse rounding. We follow that, and
  report above when it undercounts. Item (2)'s n is counted per dependency path (max over sums, sum over
  products). Both are written in forms.py.
* The run-1 profile used 'repr is exact' for radius 0. Run 2 uses the amendment's dyadic rule and adds table_kind
  (see above).

### Pending, not run, and limits

* No harvest, no population script, and no probe of any map outside the soundness set (13.9 order). The pin is a
  candidate (PIN_CANDIDATE.md). The team appends the PIN line.
* A map's verdict holds for the executed path at the three probed (t, h) pairs only.
* The mutant bases are still small. Python: two codes. Julia: one step function with two tableaux, so its M3 and
  M4 sites are few (2 and 3 code edits).

## Run 1 (2026-12-04): Python only, layer 1, before the floating-point amendment (kept as written)

Spec: benchmark/ARTIFACT_PREREG.md section 13 (pinned by the 2026-12-04 PIN s13 line, committed alone before any of
this code existed). Layer 1 only: the layer-2 suite (13.4), the population script and the harvest are not built
(13.9 order). Machine-readable: soundness_report.json; mutant rows: mutants/results.json.

**STOP RULE: not fired.** (ii) has no false accept, (ii') has no wrong or rejected tableau, and (iii) has no
read-back mismatch on a non-equivalent mutant that layer 1 read.

### What ran, in order

1. The PIN s13 commit, alone. Then the commit with the probe, recogniser and pyGIMLi adapter; the (ii)/(ii') fixtures and their
   EXPECTED were committed before any of them ran. The pyGIMLi control had already been run once at that point,
   because its expectation is fixed by s13.5 (i) itself.
2. First (ii)/(ii') run: 8/8 and 4/4. Then the probe changed: t and h became `ExactNum`, so that `t + c*h` stays
   exact for a non-dyadic double c (moose tables, pyGIMLi's low-storage rk4c), plus two numpy dispatch fixes
   (np.float64 * form recursed; numpy functions on bare forms recursed). The fixtures and EXPECTED were not
   touched. Re-run: 8/8 and 4/4.
3. In its own commit: the mutant generator, the static key reader and mutants.json (every key) were committed before any
   mutant ran. Then one run of `run_mutants.py`. After that run, only the output path of `mutate.generate` became
   a parameter (for the regeneration test) and the site in result rows became a basename; keys and generation
   are unchanged (tests/test_stepmap_soundness.py regenerates mutants.json byte-for-byte from the pinned sources).

Commands: `office detach -- '/tmp/w0708/venv-py/bin/python -I benchmark/stepmap/run_maps.py
benchmark/stepmap/adapters/pygimli.py /tmp/w0708/src/gimli-org__pyGIMLi <tmp>.json --no-verdicts'`, then
`uv run python benchmark/stepmap/judge.py <tmp>.json benchmark/stepmap/out/pygimli.json`; `uv run python
benchmark/stepmap/run_maps.py benchmark/stepmap/adapters/moose.py /tmp/w0708/src/idaholab__moose
benchmark/stepmap/out/moose.json`; `uv run python benchmark/stepmap/mutants/mutate.py <pyGIMLi src> <moose src>
<scratch>`; `uv run python benchmark/stepmap/mutants/run_mutants.py <scratch> benchmark/stepmap/mutants/results.json`;
`uv run python benchmark/stepmap/run_soundness.py`. The sources are the route (b) git archives at the record
commits (/tmp/w0708/src, made by benchmark/artifact_harvest/exec_r2/scripts/install.sh); their sha256 are checked.
These runs were not sandboxed with bubblewrap (route (b) ran its adapters under bwrap); no network was used.

### (i) Positive control: pyGIMLi RungeKutta.step, order 3

| check | result |
|---|---|
| RK-FORM | yes |
| c = (0, 0, 0), from the time arguments | yes |
| A, b = SSPRK(3,3) exactly: A = [[0],[1],[1/4,1/4]], b = (1/6, 1/6, 2/3) | yes (no float touched them: radius 0) |
| non-autonomous order 1 (rk_round2's extended conditions, exact) | yes: exact_order 1; autonomous VERIFIED for p = 1..3; non-autonomous NOT-CERTIFIED at every p (stage times inconsistent in rows 2, 3) |
| layer 2: CONSISTENT with 1 on y' = y + t (13.4 fit rule) | **pending**: the suite is the next task, so this is not passed yet |

The other branches of the same function are read too (no control rule applies to them): order 1 is Euler, VERIFIED
at order 1. Order 4 is classical RK4 with b = the doubles of 1/6 and 1/3, which makes it COMPUTED-WITHIN-BOUND to
order 4 (exact_order 0, because the doubles do not sum to 1). Order 5 is the 2N low-storage loop over the class
tables rk4a/b/c, read as a 5-stage Butcher table with exact c, COMPUTED-WITHIN-BOUND to order 4. Its products of
doubles get the ulp/2 radius, which assumes one rounding (the s12 caveat).
moose (exploratory): ssprk11 RK-FORM, VERIFIED at order 1. ssprk22 RK-FORM, VERIFIED to order 2. ssprk33 is
AFFINE-BUT-INCONSISTENT: its alpha row (1.0/3.0, 0, 2.0/3.0) as doubles sums to 1 - 2^-54, so the output
y-coefficient is 18014398509481983/18014398509481984. s13.3 says "not exactly 1", so this is a CANDIDATE. The
recogniser notes that the gap is within ulp(1)/2, so it is float rounding of the literals; we do not call it a defect.

### (ii) False-accept set: 8 of 8 give the expected verdict, class and site; 0 false accepts

| fixture | verdict | class | site (expected = marked line) | first nonlinear op |
|---|---|---|---|---|
| limiter.py (max between SSPRK2 stages) | REJECTED | nonlinear op on the state | limiter.py:11 | numpy maximum |
| adaptive.py (embedded pair, norm, halve h) | REJECTED | adaptive step control | adaptive.py:18 (the `if err <= TOL`) | numpy norm (line 17) |
| implicit_midpoint_tol.py (fixed point + tolerance) | REJECTED | implicit solve | implicit_midpoint_tol.py:15 | numpy norm |
| branch.py (`if y[0] > 0`) | REJECTED | data-dependent branch | branch.py:10 | none |
| branch_norm.py (`if norm(y) > 1`) | REJECTED | data-dependent branch | branch_norm.py:12 | numpy norm |
| h_dependent.py (weight exp(lambda h)) | REJECTED | h-dependent coefficients | none (no raise site by rule) | none |
| increment_as_state.py | AFFINE-BUT-INCONSISTENT | (candidate) | none | none |
| state_leak.py (stage uses y_next of the previous call) | REJECTED | other, detail 'state leak' | state_leak.py:16 | none |

How the classes are named (recognise.py docstring, mechanical). A branch on a value computed nonlinearly from
y-free forms (a difference of states) is classed by two continuation passes, with every such branch answered True
in one pass and False in the other. If the map then calls f again at an earlier stage time, with a state that
uses a k produced at that time, the class is implicit solve. If it calls f at a new time, the class is adaptive
step control. Otherwise, and for any branch on a value that is not y-free, the class is data-dependent branch.
Limits we know of: a fixed-point DIRK with a tolerance passes the 'iteration' test first, by design. A branch on
the norm of a state difference that picks one of two explicit methods with different stage times would be called
adaptive. A finite-difference Jacobian (y + eps*e) is 'other' (a nonzero constant added to a form), not implicit.
The state-leak case is in the brief, not in s13.5's list, and s13.3 has no class for it.
branch_norm.py is our addition, to test the y-free rule.

### (ii') Equivalent-tableau set: 4 of 4 accepted with the hand tableau, exactly

| fixture | A | b | c | rk_round2 |
|---|---|---|---|---|
| richardson_euler.py (f(t, y) called again) | [[0,0,0],[0,0,0],[0,1/2,0]] | (-1, 1, 1) | (0, 0, 1/2) | VERIFIED to order 2, stage times consistent |
| richardson_euler_reuse.py (k1 reused) | [[0,0],[1/2,0]] | (0, 1) | (0, 1/2) | explicit midpoint, VERIFIED to order 2 |
| implicit_midpoint_fixed.py (3 iterations, no test) | [[0,0,0],[1/2,0,0],[0,1/2,0]] | (0, 0, 1) | (1/2, 1/2, 1/2) | autonomous VERIFIED to 2; row 1 stage time inconsistent |
| composition_heun.py (two Heun half steps; our addition) | [[0..],[1/2],[1/4,1/4],[1/4,1/4,1/2]] | (1/4, 1/4, 1/4, 1/4) | (0, 1/2, 1/2, 1) | VERIFIED to order 2 |

### (iii) Mutants: 94 mutants, 98 (mutant, map) pairs, seed 20261204:mut3, all run

Bases are copies of pyGIMLi RungeKutta (orders 1, 3, 4) and the moose SSPRK script (the 3 tables), made with ast;
the third-party code is not committed. Keys are computed statically by mutants/keys.py, without running any
mutant: pyGIMLi by exact substitution over the branch statements, moose by the general Shu-Osher -> Butcher
conversion with the y-coefficient carried. The conversion is checked against physverify.schemes.ssp.shu_osher_K
wherever every alpha row sums to 1.

| operator | pairs | INVALID | equivalent | non-equivalent | READ-BACK exact | ORDER-DETECTION: non-equivalent detected | equivalent changed |
|---|---|---|---|---|---|---|---|
| M1 coefficient (+1/7, p/q -> p/(q-1)) | 46 | 0 | 9 | 37 | 46/46 | 37/37 | 0 |
| M2 t + c h -> t | 6 | 0 | 1 | 5 | 6/6 | 5/5 | 0 |
| M3 swap consecutive statements | 13 | 8 | 3 | 2 | 5/5 | 2/2 | 0 |
| M4 delete one additive term | 33 | 0 | 3 | 30 | 33/33 | 30/30 | 0 |
| total | 98 | 8 | 16 | 74 | 90/90 | 74/74 | 0 |

* INVALID (8, all pyGIMLi M3): the key reader finds a use before definition, and every one fails to run
  (UnboundLocalError, layer 1 UNKNOWN). None is counted as detected.
* Non-equivalent by key verdict: 33 RK-FORM, 39 AFFINE-BUT-INCONSISTENT (an M1 or M4 edit of an alpha that breaks
  the y-coefficient), 2 REJECTED h-dependent (M3 swaps that pass a raw k_j as a stage state). Layer 1 matches each
  key exactly: the same verdict and the same A, b, c and y-coefficients, or the same rejection class.
* Equivalent, by the pre-stated definition (the key's profile, i.e. verdict plus the rk_round2 labels for
  p = 1..4, equals the unmutated copy's): 16. Eight have an unchanged table: 4 edit an entry of a above the diagonal,
  which solveStep never reads (k <= i); 1 is M2 on ssprk11, whose c is already 0; 3 are the moose i-loop swap
  (one edit, three tables), which only reorders exact additions. The other 8 are all
  ssprk33 alpha edits. Its base is already AFFINE-BUT-INCONSISTENT, so the profile there sees the class and
  the (A, b, c) labels but not the y-coefficients. Those 8 change the table, and layer 1 read every changed table
  exactly. With the y-coefficients added to the profile they would be non-equivalent and detected.
* Because read-back is exact on all 90 scored pairs, order detection follows from read-back here under any profile
  definition. The two rows are reported apart as s13.5 asks, but this run does not test them separately.

### Pending, not run, and limits

* Layer 2 (13.4) is not built, so (i)'s layer-2 part is pending.
* Julia is not run. The Julia probe (LinearForm <: Number, Rational{BigInt}, broadcast) is not built in this
  task, so there are no Julia controls or mutants (ClimaTimeSteppers, RootedTrees). None of this is claimed.
* The mutant bases are two small Python codes; 13 of the 98 pairs come from statement swaps and 8 of those are
  INVALID. The set tests the reading chain on straight-line and table-driven code, not on loops the reader does
  not unroll (pyGIMLi's order-5 branch is read in (i) but not mutated).
* A map's verdict holds for the executed path at the three probed (t, h) pairs only.
