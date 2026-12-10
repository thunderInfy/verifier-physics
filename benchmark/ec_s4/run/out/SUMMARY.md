# EC s4 run on the 13 in-stage keys: raw outputs (no interpretation)

- main commit (worktree HEAD at start): `bfe75bdacdd23057e55b5673953485fc31ce5553`
- reader tree: `ad8d00613b9ec0cf799cd4788fedfffb4334794b`
- guard: reader tree guard: enforced pin 20261210T120157Z-ec-s4-addendum-reader-2.md -> benchmark/ec_s4/ADDENDUM_READER_2.md sha256 4e04f241bd8295d2970e913f05f99d97b20a598560051900110752a343883910; Freeze: reader tree ad8d00613b9ec0cf799cd4788fedfffb4334794b
- clone: `trixi-framework/Trixi.jl` at `bf8b8f74d37311527e0cd5a83a212543689bb077`, clean = True
- Python 3.12.15 (CPython)
- TIMEOUT: 1200 s wall clock per key per reading (fixed before the first key ran); reader's own limit 600 per check (ec_check.LIMIT_SECONDS, N6)
- file set given to check_key: every *.jl under the clone's src/, keyed by repo-relative path
- tripwire (A2 + A2.1): 325 files (src/ and ext/, list in tripwire.json), fired = True, hits = 15

  - sqrt at src/auxiliary/math.jl:89 (unqualified): every argument builtin numeric or unannotated (Real)
  - sqrt at src/auxiliary/math.jl:95 (unqualified): every argument builtin numeric or unannotated (Float64)
  - sqrt at src/auxiliary/math.jl:96 (unqualified): every argument builtin numeric or unannotated (Float32)
  - log at src/auxiliary/math.jl:137 (unqualified): every argument builtin numeric or unannotated (Real)
  - log at src/auxiliary/math.jl:138 (unqualified): every argument builtin numeric or unannotated (Float64)
  - log at src/auxiliary/math.jl:139 (unqualified): every argument builtin numeric or unannotated (Float32)
  - log at ext/TrixiAMDGPUExt.jl:22 (qualified): every argument builtin numeric or unannotated (Float64)
  - log at ext/TrixiAMDGPUExt.jl:25 (qualified): every argument builtin numeric or unannotated (Float32)
  - log at ext/TrixiCUDACoreExt.jl:21 (qualified): every argument builtin numeric or unannotated (Float64)
  - log at ext/TrixiCUDACoreExt.jl:23 (qualified): every argument builtin numeric or unannotated (Float32)
  - log at ext/TrixiMetalExt.jl:21 (qualified): every argument builtin numeric or unannotated (Float32)
  - inv_ln_mean at src/auxiliary/math.jl:236 (unqualified): applicable to Float64 (Real, Real); 2 applicable definitions of inv_ln_mean
  - inv_ln_mean at src/auxiliary/math.jl:238 (unqualified): applicable to Float64 (RealT, RealT); 2 applicable definitions of inv_ln_mean
  - ln_mean at src/auxiliary/math.jl:196 (unqualified): applicable to Float64 (Real, Real); 2 applicable definitions of ln_mean
  - ln_mean at src/auxiliary/math.jl:198 (unqualified): applicable to Float64 (RealT, RealT); 2 applicable definitions of ln_mean

Tripwire fired, so by A2 every key's verdict is UNKNOWN 'package-level overload' (hits above, also in every per-key
file's "tripwire" field). The "verdict" column below is the reader's verdict, recorded for the record and not counted.
(This paragraph was added by hand after the run; nothing else in out/ was edited.)

| # | key | reading | verdict | reason code | reason | tags | wall s |
|---|---|---|---|---|---|---|---|
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 12.453 |
| 1 | compressible_euler_1d.jl:379 flux_chandrashekar (integer orientation) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 15.434 |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.74 |
| 2 | compressible_euler_1d.jl:422 flux_ranocha (integer orientation) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.538 |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.708 |
| 3 | compressible_euler_1d.jl:454 flux_ranocha (normal vector) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.394 |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.801 |
| 4 | compressible_euler_2d.jl:608 flux_chandrashekar (integer orientation) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.394 |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.61 |
| 5 | compressible_euler_2d.jl:648 flux_chandrashekar (normal vector) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 16.988 |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 13.166 |
| 6 | compressible_euler_2d.jl:695 flux_ranocha (integer orientation) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 14.241 |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.899 |
| 7 | compressible_euler_2d.jl:733 flux_ranocha (normal vector) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.717 |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 12.701 |
| 8 | compressible_euler_3d.jl:649 flux_chandrashekar (integer orientation) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 12.095 |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.405 |
| 9 | compressible_euler_3d.jl:701 flux_chandrashekar (normal vector) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.37 |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 12.111 |
| 10 | compressible_euler_3d.jl:754 flux_ranocha (integer orientation) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.458 |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.578 |
| 11 | compressible_euler_3d.jl:803 flux_ranocha (normal vector) | S | UNKNOWN | operator overload | operator overload: sqrt | macro:muladd | 11.237 |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 11.82 |
| 12 | inviscid_burgers_1d.jl:117 flux_ec (integer orientation) | S | VERIFIED | None | None | macro:muladd | 12.91 |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | PRIMARY | UNKNOWN | arithmetic macro | arithmetic macro: @muladd (file level) |  | 14.01 |
| 13 | inviscid_burgers_1d.jl:127 flux_ec (normal vector) | S | VERIFIED | None | None | macro:muladd | 11.691 |

## M4 (cons2entropy vs M3 v), raw

| file | reading | equivalent | reason | wall s |
|---|---|---|---|---|
| src/equations/compressible_euler_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 11.496 |
| src/equations/compressible_euler_1d.jl | S | None | external call: field equations.gamma (struct body not read: AbstractCompressibleEulerEquations (line 35)) | 12.448 |
| src/equations/compressible_euler_2d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 11.772 |
| src/equations/compressible_euler_2d.jl | S | None | external call: field equations.gamma (struct body not read: AbstractCompressibleEulerEquations (line 41)) | 13.012 |
| src/equations/compressible_euler_3d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 18.09 |
| src/equations/compressible_euler_3d.jl | S | None | external call: field equations.gamma (struct body not read: AbstractCompressibleEulerEquations (line 46)) | 14.329 |
| src/equations/inviscid_burgers_1d.jl | PRIMARY | None | arithmetic macro: @muladd (file level) | 21.088 |
| src/equations/inviscid_burgers_1d.jl | S | True | None | 15.892 |
