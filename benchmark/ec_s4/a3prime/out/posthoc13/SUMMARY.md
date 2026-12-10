# EC s4, A3' draft on the 13 known keys: POST HOC, NOT A PREDICTION (raw outputs)

Every line below is post hoc, not a prediction: the keys, their tripwire hits and the run-13 report were read before A3' was drafted, and A3' was written with them in view.

- worktree HEAD: `e2f48d9e2e1531cd47e2ebb9e47747118ef03ca3`; draft reader tree (NOT frozen): files `9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad`, git HEAD `9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad`
- clone: `trixi-framework/Trixi.jl` at `bf8b8f74d37311527e0cd5a83a212543689bb077`, clean = True
- Python 3.12.15 (CPython); TIMEOUT 1200 s per key per reading
- A3' tripwire: A2 fired = True; after A3': fired = False, 15 discharged, 0 remaining

  - discharged: log at ext/TrixiAMDGPUExt.jl:22: A3'-4: device override (@device_override), not read
  - discharged: log at ext/TrixiAMDGPUExt.jl:25: A3'-4: device override (@device_override), not read
  - discharged: log at ext/TrixiCUDACoreExt.jl:21: A3'-4: device override (@device_override), not read
  - discharged: log at ext/TrixiCUDACoreExt.jl:23: A3'-4: device override (@device_override), not read
  - discharged: log at ext/TrixiMetalExt.jl:21: A3'-4: device override (@device_override), not read
  - discharged: sqrt at src/auxiliary/math.jl:89: A3'-1: accepted
  - discharged: sqrt at src/auxiliary/math.jl:95: A3'-1: accepted
  - discharged: sqrt at src/auxiliary/math.jl:96: A3'-1: accepted
  - discharged: log at src/auxiliary/math.jl:137: A3'-1: accepted
  - discharged: log at src/auxiliary/math.jl:138: A3'-1: accepted
  - discharged: log at src/auxiliary/math.jl:139: A3'-1: accepted
  - discharged: inv_ln_mean at src/auxiliary/math.jl:236: A3'-1: accepted
  - discharged: inv_ln_mean at src/auxiliary/math.jl:238: A3'-1: accepted
  - discharged: ln_mean at src/auxiliary/math.jl:196: A3'-1: accepted
  - discharged: ln_mean at src/auxiliary/math.jl:198: A3'-1: accepted
- scope line: covers CPU dispatch; extension overrides in ext/TrixiAMDGPUExt.jl, ext/TrixiCUDACoreExt.jl, ext/TrixiMetalExt.jl are not read
- preference settings (package defaults): log = 'log_Trixi_NaN' (_PREFERENCE_LOG, src/Trixi.jl:20); sqrt = 'sqrt_Trixi_NaN' (_PREFERENCE_SQRT, src/Trixi.jl:19)

| # | key | reading | counted verdict (post hoc) | reason | tags | reader alone | wall s |
|---|---|---|---|---|---|---|---|
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.486 |
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 16.53 |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.742 |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 16.75 |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.907 |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.753 |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.279 |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.617 |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.242 |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 16.895 |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.865 |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 16.802 |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.868 |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 16.783 |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.744 |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.403 |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 16.657 |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.533 |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.427 |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 17.4 |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 17.314 |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 16.689 |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 12.038 |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | S | VERIFIED |  | macro:muladd overload:package-math | VERIFIED | 11.881 |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 11.693 |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | S | VERIFIED |  | macro:muladd overload:package-math | VERIFIED | 11.643 |

## M4 (cons2entropy vs M3 v), post hoc

| file | reading | equivalent | reason | wall s |
|---|---|---|---|---|
| src/equations/compressible_euler_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 16.443 |
| src/equations/compressible_euler_1d.jl | S | True | None | 16.591 |
| src/equations/compressible_euler_2d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 16.61 |
| src/equations/compressible_euler_2d.jl | S | True | None | 16.936 |
| src/equations/compressible_euler_3d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 17.964 |
| src/equations/compressible_euler_3d.jl | S | True | None | 17.081 |
| src/equations/inviscid_burgers_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 11.682 |
| src/equations/inviscid_burgers_1d.jl | S | True | None | 11.818 |
