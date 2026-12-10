# EC s4 A3' draft: report (toys, reruns, the 13 keys post hoc)

Written as the draft for the team's review; FROZEN 2026-12-10 after the conditions C1-C4 (sections 8, 9): reader
tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad, pinned by benchmark/prereg/20261210T224000Z-ec-s4-addendum-reader-3.md. Rules: `benchmark/ec_s4/ADDENDUM_READER_3.md`. Every result on the 13
keys below is **post hoc, not a prediction**: A3' was written after the keys, their tripwire hits and the run-13
report had been read. Batch D was not read, searched for or requested.

Code the runs used: the draft reader `benchmark/ec_s4/a3prime/reader`, git tree
d78695f414de515bce4d9a677bf36bb7487f090e for the review draft; every run of sections 1-5 was redone on the final
tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad after the team's conditions (sections 8 and 9), and the committed
outputs (out/, rerun/) are those of the final tree. The frozen reader `benchmark/ec_s4/reader` is unchanged (tree ad8d00613b9ec0cf799cd4788fedfffb4334794b),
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

## 8. The team's conditions before the freeze (C1-C3)

The team approved A3' with conditions C1-C5. Each was done in its own commits, expectations before code or runs.

**C1 (M2 suffix = type).** A3'-1 M2 now says the intrinsic's suffix fixes T (f64 Float64, f32 Float32, f16
Float16) and the ccall's return type, its one-element argument tuple, the method's parameter type and a return
annotation, if any, must all be T; a mismatch refuses with R0.6's text. Six toys (written before the code ran): f32
intrinsic in a Float64 method, return type, argument tuple, method type, return annotation (all UNKNOWN), one
matching f64 + f32 package (VERIFIED). First run 35 / 35; 16 new unit cases.

**C2 (scope in the verdict text).** The counted verdict text (tripwire_a3.combine) and the reader's certificate
(`scope_assumptions`) carry, after the ext/ scope line: per M5 series helper `<helper> read as the exact log mean;
the source's series differs by <= <bound> (relative)`; per M2 intrinsic `trusts LLVM intrinsic <name> = IEEE <f>`;
and `under the package default preferences: <setting=value, ...>` when a preference decided a `@static if`. An
x == y helper gets no line (exact off the diagonal, equal on it). The lines come from the reader's judgments and the
tripwire's discharges (a discharged hit is part of why the key is not UNKNOWN). The exact expected lines were
written for the 14 VERIFIED / REFUTED toys and two new toys (Bool preference, log intrinsic) before the code ran;
first run 37 / 37.

**C3 (targeted mutation round).** `mutate_a3.py`, cases and expectations in `mutation_a3/CASES.json` (committed
before the run), results in `mutation_a3/COUNTS.md`, `RESULTS.json`. 189 small packages over A3'-1..5, each wrong
case a near-miss of a correct one; truth 'correct' (59), 'wrong' (108) or 'refuse' (22: undecided by the rules,
e.g. a guard `x <= 0` on sqrt, a preference from ENV, a C1 type mismatch, a name used only in a macro).

| group | cases | correct | wrong / refuse | false V counted | false V reader alone | crash | false R on correct | UNKNOWN on correct |
|---|---|---|---|---|---|---|---|---|
| G1 package sqrt/log | 49 | 14 | 35 | 0 | 0 | 0 | 0 | 1 |
| G2 M2 intrinsics | 24 | 8 | 16 | 0 | 0 | 0 | 0 | 0 |
| G3 log-mean helpers | 50 | 16 | 34 | 0 | 0 | 0 | 0 | 2 |
| G4 preferences | 20 | 6 | 14 | 0 | 0 | 0 | 0 | 0 |
| G5 extensions | 11 | 4 | 7 | 0 | 0 | 0 | 0 | 0 |
| G6 number types | 10 | 3 | 7 | 0 | 0 | 0 | 0 | 0 |
| G7 unused names | 12 | 4 | 8 | 0 | 0 | 0 | 0 | 2 |
| G8 parser fixes | 13 | 4 | 9 | 0 | 0 | 0 | 0 | 0 |
| all | 189 | 59 | 130 | **0** | **0** | **0** | 0 | 5 |

Bar met on the first run: 0 false VERIFIED (counted, and the reader alone on every src-only wrong / refuse case), 0
crashes. Predicted verdict met: counted 182 / 189, reader alone 183 / 189. All seven misses are on the safe side:
- over-refusal not predicted (2): `inv_ln_mean`'s x == y branch written `inv(x)` (M5 reads `1 / x`, not `inv`);
  a module-local `exp` no read body names: the reader alone accepts it (unused rule) but the A3' tripwire keeps the
  A2 hit, since A3'-T has no 'unused' discharge ground (the rule as written; not changed);
- five wrong parser-fix cases (wrong cons2prim after a declaration; constructor storing inv(gamma - 2), promote or
  new() arguments swapped) read UNKNOWN (ln of a non-monomial, denominator sign, constructor not storing .gamma)
  where we predicted REFUTED.
Over-refusal predicted and seen (3): guard `x < -1` (value right, non-zero constant), `promote(y, x)` (value right,
M4 needs x, y in order), an unused module-local `inv` (not an R0.8 name).

**A bug found in self-review after C3 (fixed; not a rule change).** C1 made `ec_jl._parse_signature` return a
sixth value. The frozen A2 scan (`benchmark/ec_s4/run/tripwire.py`) unpacks five and catches only
JuliaParseError / IndexError, so after the freeze (when it imports the A3' ec_jl) it would have raised on every
parsed definition. Fixed by keeping the five-value function and adding `_parse_signature_rt`. Before / after: the
reader tree moved from 1aa1bafae21bbae9d61ad3f2cf48ade7378e787f to 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad; on the
new tree the A3' toys (37 / 37), the C3 round (identical counts) and round 1 again (identical) were rerun with the
rest of C4 (section 9). `a2_ecjl_equivalence.py` (`mutation_a3/A2_ECJL_EQUIVALENCE.md`): the A2 scan with the
run-13 ec_jl and with the A3' ec_jl gives identical hits on 328 packages (C3 cases, A3' toys, every *.jl under
benchmark/ec_s4, the run-13 clone's src/ + ext/), 0 crashes.

## 9. C4: the existing evidence rerun on the final draft tree

Tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad (every output records it); one detached script ran them in order.

| run | review draft (d78695f) | final tree (9f06731) |
|---|---|---|
| A3' toys | 29 / 29 | 37 / 37 (29 + 6 C1 + 2 C2) |
| C3 targeted round | (new) | 189 cases: false V 0 / 0, crash 0, false R on correct 0, UNKNOWN on correct 5 |
| round 1 again, pass 1 / pass 2 | 42 failed, 230 passed / 1 failed, 271 passed | the same (the same tests fail) |
| mutation round 2 rerun A / B / C: false V, false R, crash | 0, 0, 0 each | 0, 0, 0 each; 0 of 7004 cases changed verdict or reason against the refreeze rerun |
| Julia differential A / B / C: mismatches on VERIFIED / REFUTED toys | 0 / 0 / 0 | 0 / 0 / 0; agree / mismatch / julia-error / skipped A 2407/0/0/29, B 1417/0/1/12, C 1313/0/0/7 (unchanged); crosscheck 0 of 7004 differ |
| the 13 keys (POST HOC) | S VERIFIED 13 / 13, PRIMARY UNKNOWN 'arithmetic macro' 13 / 13 | the same, re-check ok; tripwire 15 / 15 discharged; the verdict texts carry the C2 lines |

The A2 scan equivalence (section 8) was also run on this tree: 0 differences, 0 crashes on 328 packages.

## 7. Not done / doubtful

- The A3' toys and the C3 cases were not run in Julia; their labels are by construction (each wrong case changes
  the value on the admissible domain by a factor or term, or is left undecided by the rules).
- C3 is a round we wrote ourselves for rules we wrote: its 0 false VERIFIED bounds nothing beyond its 130 near-miss
  shapes (rule of three: a false-VERIFIED rate under about 3/130 = 2.3% on THIS distribution only).
- The differential checks the reading against Julia on the round-2 toys, which never reach the new allowances.
- AbstractSIMD is treated as "no number" by R2's classification (not same-source). In VectorizationBase it is
  declared a subtype of Real, as far as we remember (not checked here); it is never selected for a Float64.
- The series bound 2^-52 is our choice of threshold.
