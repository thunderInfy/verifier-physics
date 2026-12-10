# EC s4 A3' draft: report (toys, reruns, the 13 keys post hoc)

DRAFT for the team's review, NOT frozen. Rules: `benchmark/ec_s4/ADDENDUM_READER_3.md`. Every result on the 13
keys below is **post hoc, not a prediction**: A3' was written after the keys, their tripwire hits and the run-13
report had been read. Batch D was not read, searched for or requested.

Code the runs used: the draft reader `benchmark/ec_s4/a3prime/reader`, git tree
d78695f414de515bce4d9a677bf36bb7487f090e (the mutation rerun, the differential rerun and the post hoc run all
record it). The frozen reader `benchmark/ec_s4/reader` is unchanged (tree ad8d00613b9ec0cf799cd4788fedfffb4334794b),
its pin is still the enforced one, and `check_reader_tree()` passes.

## 1. Toys (written with their expected verdicts before the draft first ran on them)

29 toys, `reader/toys/a3prime/` (`make_toys.py`; expectations in `MANIFEST.json`), run by `run_toys.py`; table
in `out/TOYS.md`. Counted = A3' tripwire then reader; reader = the draft reader alone on src/.

| rule | toys | expected -> got |
|---|---|---|
| A3'-1 sqrt | NaN guard + intrinsics; Real-only guard | VERIFIED -> VERIFIED (2) |
| A3'-1 sqrt | off by 1.01; + 1e-14; guard on the wrong side; log intrinsic named sqrt | UNKNOWN -> UNKNOWN (4) |
| A3'-1 helpers | ln_mean = arithmetic mean; wrong series coefficient; series for f^2 < 1/4; exact formula with no x = y branch | UNKNOWN -> UNKNOWN (4) |
| A3'-1 helpers | x == y ? x : exact; Trixi-style promote forward + @evalpoly series + a MyVec method | VERIFIED -> VERIFIED (2) |
| A3'-1 package log in the helper | Base forward; 2 ln x | VERIFIED; UNKNOWN (as expected) |
| A3'-2 | default selects the true sqrt; default selects the wrong one; setting from ENV | VERIFIED; UNKNOWN; UNKNOWN |
| A3'-3 | Float64 intrinsic beside a wrong generic method (R2 reason); Float64 method alone | UNKNOWN (type-specialised dispatch); VERIFIED |
| A3'-4 | ext @device_override (scope line); ext CPU method 2 sqrt(x) | VERIFIED + scope line; UNKNOWN (reader alone VERIFIED: it reads src/ only) |
| A3'-5a | declaration + method elsewhere; declaration, no method | VERIFIED; UNKNOWN external call |
| A3'-5b | next-line supertype + inner promote constructor; same storing inv(gamma + 1); next-line supertype, no constructor | VERIFIED; REFUTED; VERIFIED |
| unused R0.8 names | module-local max unused; used; Base.max unused | VERIFIED; UNKNOWN; UNKNOWN |

Result: 29 / 29 as expected. Disclosed: the FIRST run was 26 / 29. Two misses were reason codes ('external call'
where R2's 'type-specialised dispatch' was expected: the refused overload was still D6-inlined and its ccall body
gave the lower-rank reason; the failing overload is no longer inlined) and one was a bug (the x == y helper form
re-evaluated the exact branch at x = y and divided by zero). The verdicts of those three toys were UNKNOWN,
UNKNOWN and UNKNOWN-instead-of-VERIFIED: none was a wrong VERIFIED / REFUTED. Before the first toy run the base
toy flux (no overload) was run once on the unchanged reader to check that it reads VERIFIED.

## 2. Round 1 again: the frozen reader's own tests on the draft

`rerun_reader_tests.py` (`out/READER_TESTS.md`): copies of `tests/test_ec_s4_reader.py`, `_adversarial`, `_r2`,
`_refreeze` with only the reader path changed.
- Pass 1 (as is): 42 failed, 230 passed. Every failure is one of the two intended changes: the adversarial suite's
  shared helper `(x - y) / log(x / y)` has no branch at x = y (M5 refuses it), or `ln_mean` is called with no
  definition in the source (no name trust).
- Pass 2 (that helper given `x == y ? x : ...`): 1 failed, 271 passed; the one failure is the no-definition case.
So beyond those two changes every frozen test, including all R0.6 / D8 refusal tests, passes on the draft. This
rerun found three draft bugs, fixed before the reruns below (commit "rerun the frozen reader's own tests...").

## 3. Mutation round 2 rerun (A+B+C)

`rerun/mutation/COUNTS.md`: round-2 generator and seeds, reader only.

| batch | cases | refreeze (before) false V / false R / crash | A3' draft (after) | per-case changes |
|---|---|---|---|---|
| A | 3326 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| B | 1975 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| C | 1703 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |

Not one of 7004 cases changed verdict or reason. These toys contain no package math overload, preference block,
declaration or next-line supertype, and their helpers have a series branch that M5 accepts: this rerun shows the
draft did not break the old surface; it does not test the new allowances (the A3' toys and the unit tests do).

## 4. Julia differential rerun (A/B/C)

`rerun/differential/COUNTS.md`: same harness and prereg (toys, points, thresholds, D5-D7), office Julia 1.10.14.

| batch | mismatches on VERIFIED/REFUTED toys, refreeze rerun (before) -> A3' draft (after) | agree / mismatch / julia-error / skipped, after (same as before) |
|---|---|---|
| A | 0 -> 0 | 2407 / 0 / 0 / 29 |
| B | 0 -> 0 | 1417 / 0 / 1 / 12 |
| C | 0 -> 0 | 1313 / 0 / 0 / 7 |

Mismatches on UNKNOWN toys: 0 in each batch. Crosscheck (D2 as amended in ADDENDUM_READER_2 B1) against the A3'
mutation rerun: 0 of 7004 toys differ. Same caveat as section 3: these toys do not reach the new allowances; and
the differential replaces the helpers by the exact log mean, so it never tests M5 either.

## 5. The 13 keys: POST HOC, NOT A PREDICTION

`out/posthoc13/` (`posthoc13.py`, the run13.py order). A3' tripwire: 15 A2 hits, all discharged: sqrt
(math.jl:89, 95, 96) and log (137, 138, 139) by M3 + M1 / M2 under the default settings sqrt = "sqrt_Trixi_NaN",
log = "log_Trixi_NaN" (src/Trixi.jl:19-20); ln_mean / inv_ln_mean (196 + 198, 236 + 238) by M4 + M5 (4-term
series for f^2 < 1e-4, truncation <= 1.11e-17); five `@device_override Trixi.log` in ext/ (AMDGPU 22, 25; CUDACore
21, 23; Metal 21): scope line "covers CPU dispatch; extension overrides in ext/TrixiAMDGPUExt.jl,
ext/TrixiCUDACoreExt.jl, ext/TrixiMetalExt.jl are not read".

| # | key | PRIMARY (post hoc) | S (post hoc) | tags (S) |
|---|---|---|---|---|
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar, orientation | U arithmetic macro | **V**, re-check ok | helper:math macro:muladd overload:package-math |
| 2 | compressible_euler_1d.jl:422 flux_ranocha, orientation | U arithmetic macro | **V**, re-check ok | same |
| 3 | compressible_euler_1d.jl:454 flux_ranocha, normal | U arithmetic macro | **V**, re-check ok | same |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar, orientation | U arithmetic macro | **V**, re-check ok | same |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar, normal | U arithmetic macro | **V**, re-check ok | same |
| 6 | compressible_euler_2d.jl:695 flux_ranocha, orientation | U arithmetic macro | **V**, re-check ok | same |
| 7 | compressible_euler_2d.jl:733 flux_ranocha, normal | U arithmetic macro | **V**, re-check ok | same |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar, orientation | U arithmetic macro | **V**, re-check ok | same |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar, normal | U arithmetic macro | **V**, re-check ok | same |
| 10 | compressible_euler_3d.jl:754 flux_ranocha, orientation | U arithmetic macro | **V**, re-check ok | same |
| 11 | compressible_euler_3d.jl:803 flux_ranocha, normal | U arithmetic macro | **V**, re-check ok | same |
| 12 | inviscid_burgers_1d.jl:117 flux_ec, orientation | U arithmetic macro | **V**, re-check ok | macro:muladd overload:package-math |
| 13 | inviscid_burgers_1d.jl:127 flux_ec, normal | U arithmetic macro | **V**, re-check ok | macro:muladd overload:package-math |

Every verdict text carries the ext/ scope line. Under S no key has any other reason left (`reasons_all` empty);
the certificates list the accepted methods with file:line and argument, `max` / `min` (math.jl:359, 378,
`@fastmath` varargs) as unused, and the AbstractSIMD methods of log and ln_mean as excluded. M4 under S: the
source cons2entropy equals the M3 v for all four files (run 13: not compared for Euler). For keys 12 and 13 the tag
overload:package-math comes from the package tripwire's discharges, not from their own reading (they call no
package math). Under PRIMARY nothing changes from run 13's reader reading: the file-level @muladd refuses.

## 6. Where we had to interpret the brief (also in the final message)

See the list in the final message to the team; the same points, with the rules, are in ADDENDUM_READER_3.md.

## 7. Not done / doubtful

- The A3' toys were not run in Julia; their labels are by construction (each wrong toy changes the value on the
  admissible domain by a factor or term).
- The differential checks the reading against Julia on the round-2 toys, which never reach the new allowances.
- AbstractSIMD is treated as "no number" by R2's classification (not same-source). In VectorizationBase it is
  declared a subtype of Real, as far as we remember (not checked here); it is never selected for a Float64.
- The series bound 2^-52 is our choice of threshold.
