# EC s4, A3' draft on the 13 known keys: POST HOC, NOT A PREDICTION (raw outputs)

Every line below is post hoc, not a prediction: the keys, their tripwire hits and the run-13 report were read before A3' was drafted, and A3' was written with them in view.

- worktree HEAD: `140f83e1b1c93e119500ae8206dae1f7dc84ff06`; draft reader tree (NOT frozen): files `d78695f414de515bce4d9a677bf36bb7487f090e`, git HEAD `d78695f414de515bce4d9a677bf36bb7487f090e`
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
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 24.622 |
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 25.75 |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 26.303 |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 27.955 |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 28.87 |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 26.228 |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 28.767 |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 25.697 |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 28.987 |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 28.821 |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 26.223 |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 26.16 |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 30.679 |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 28.128 |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 22.501 |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 28.751 |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 25.778 |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 19.46 |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 19.616 |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 20.678 |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 27.304 |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | S | VERIFIED |  | helper:math macro:muladd overload:package-math | VERIFIED | 31.075 |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 20.5 |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | S | VERIFIED |  | macro:muladd overload:package-math | VERIFIED | 13.47 |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | PRIMARY | UNKNOWN | arithmetic macro: @muladd (file level) | overload:package-math | UNKNOWN | 15.724 |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | S | VERIFIED |  | macro:muladd overload:package-math | VERIFIED | 15.206 |

## M4 (cons2entropy vs M3 v), post hoc

| file | reading | equivalent | reason | wall s |
|---|---|---|---|---|
| src/equations/compressible_euler_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 21.339 |
| src/equations/compressible_euler_1d.jl | S | True | None | 31.674 |
| src/equations/compressible_euler_2d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 35.54 |
| src/equations/compressible_euler_2d.jl | S | True | None | 60.015 |
| src/equations/compressible_euler_3d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 31.643 |
| src/equations/compressible_euler_3d.jl | S | True | None | 32.107 |
| src/equations/inviscid_burgers_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 23.717 |
| src/equations/inviscid_burgers_1d.jl | S | True | None | 19.878 |
