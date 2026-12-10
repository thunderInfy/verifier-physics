# EC s4 run 14, part (a): the 13 known keys, POST HOC ON KNOWN KEYS

Every line, count and table below is post hoc on known keys: these keys, their tripwire hits and the run-13 report were read before A3' was written. Not evidence of generality; never pooled with batch D.

- (post hoc on known keys) run14.py sha256 `e85db5201aac320f2cbeda4f8b1a0ad285fa2d1ac916bc571344a83845b5c451` (the worktree HEAD at start is in SUMMARY.json only: a branch commit id changes on rebase)
- (post hoc on known keys) frozen reader tree `9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad`; reader tree guard: enforced pin 20261210T224000Z-ec-s4-addendum-reader-3.md -> benchmark/ec_s4/ADDENDUM_READER_3.md sha256 2310e788f1ba1a33125708efb48c30d19dbe1c09de7f13742215847ad14eb624; Freeze: reader tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad
- (post hoc on known keys) clone `trixi-framework/Trixi.jl` at `bf8b8f74d37311527e0cd5a83a212543689bb077`, clean = True
- (post hoc on known keys) Python 3.12.15; TIMEOUT 1200 s wall clock per key per reading
- (post hoc on known keys) A3' tripwire: A2 fired = True; after A3': fired = False, 15 discharged, 0 remaining
  - (post hoc on known keys) discharged: log at ext/TrixiAMDGPUExt.jl:22: A3'-4: device override (@device_override), not read
  - (post hoc on known keys) discharged: log at ext/TrixiAMDGPUExt.jl:25: A3'-4: device override (@device_override), not read
  - (post hoc on known keys) discharged: log at ext/TrixiCUDACoreExt.jl:21: A3'-4: device override (@device_override), not read
  - (post hoc on known keys) discharged: log at ext/TrixiCUDACoreExt.jl:23: A3'-4: device override (@device_override), not read
  - (post hoc on known keys) discharged: log at ext/TrixiMetalExt.jl:21: A3'-4: device override (@device_override), not read
  - (post hoc on known keys) discharged: sqrt at src/auxiliary/math.jl:89: A3'-1: accepted
  - (post hoc on known keys) discharged: sqrt at src/auxiliary/math.jl:95: A3'-1: accepted
  - (post hoc on known keys) discharged: sqrt at src/auxiliary/math.jl:96: A3'-1: accepted
  - (post hoc on known keys) discharged: log at src/auxiliary/math.jl:137: A3'-1: accepted
  - (post hoc on known keys) discharged: log at src/auxiliary/math.jl:138: A3'-1: accepted
  - (post hoc on known keys) discharged: log at src/auxiliary/math.jl:139: A3'-1: accepted
  - (post hoc on known keys) discharged: inv_ln_mean at src/auxiliary/math.jl:236: A3'-1: accepted
  - (post hoc on known keys) discharged: inv_ln_mean at src/auxiliary/math.jl:238: A3'-1: accepted
  - (post hoc on known keys) discharged: ln_mean at src/auxiliary/math.jl:196: A3'-1: accepted
  - (post hoc on known keys) discharged: ln_mean at src/auxiliary/math.jl:198: A3'-1: accepted

## Counts (post hoc on known keys)

| reading | VERIFIED | REFUTED | UNKNOWN | label |
|---|---|---|---|---|
| PRIMARY | 0 | 0 | 13 | post hoc on known keys |
| S | 13 | 0 | 0 | post hoc on known keys |

## Per key (post hoc on known keys)

| # | key | reading | counted verdict | reason | tags | reader alone | wall s | label |
|---|---|---|---|---|---|---|---|---|
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.821 | post hoc on known keys |
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.707 | post hoc on known keys |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 18.478 | post hoc on known keys |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.611 | post hoc on known keys |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.75 | post hoc on known keys |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 18.011 | post hoc on known keys |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.662 | post hoc on known keys |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.447 | post hoc on known keys |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.415 | post hoc on known keys |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.489 | post hoc on known keys |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 20.382 | post hoc on known keys |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 22.582 | post hoc on known keys |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 20.106 | post hoc on known keys |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 18.305 | post hoc on known keys |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 21.991 | post hoc on known keys |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 19.745 | post hoc on known keys |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 21.417 | post hoc on known keys |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 19.805 | post hoc on known keys |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 18.572 | post hoc on known keys |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 18.939 | post hoc on known keys |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 19.497 | post hoc on known keys |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 18.184 | post hoc on known keys |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 11.813 | post hoc on known keys |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | S | VERIFIED |  | macro:muladd overload:package-math | VERIFIED | 12.212 | post hoc on known keys |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 11.995 | post hoc on known keys |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | S | VERIFIED |  | macro:muladd overload:package-math | VERIFIED | 13.07 | post hoc on known keys |

## M4 (cons2entropy vs M3 v) (post hoc on known keys)

| file | reading | equivalent | reason | wall s | label |
|---|---|---|---|---|---|
| src/equations/compressible_euler_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 17.912 | post hoc on known keys |
| src/equations/compressible_euler_1d.jl | S | True | None | 17.459 | post hoc on known keys |
| src/equations/compressible_euler_2d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 17.61 | post hoc on known keys |
| src/equations/compressible_euler_2d.jl | S | True | None | 17.292 | post hoc on known keys |
| src/equations/compressible_euler_3d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 17.322 | post hoc on known keys |
| src/equations/compressible_euler_3d.jl | S | True | None | 17.308 | post hoc on known keys |
| src/equations/inviscid_burgers_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 12.066 | post hoc on known keys |
| src/equations/inviscid_burgers_1d.jl | S | True | None | 11.665 | post hoc on known keys |
