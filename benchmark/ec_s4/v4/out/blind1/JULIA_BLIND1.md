# Blind toys codex1 in Julia (real StaticArrays), live

Julia and StaticArrays: 1.10.14 StaticArrays 1.9.26. Each toy: Meta.parseall check, then one process: include src/ToyPkg.jl, build the equations, call flux_toy(u_ll, u_rr, 1, equations) on SVector{N, Float64} states at P (counted: julia_f5's 24 distinct + 4 equal pairs) and W (context: the toys' named witness points). Float64 EC below 1e-10; otherwise the exact recheck (Rational{BigInt}, else BigFloat 256): ROUNDING-ONLY below 1e-40, not EC above 1e-12, else UNDECIDED. Regenerate: `uv run python benchmark/ec_s4/v4/julia_blind1.py`.

| toy | system | Codex predicted | P label | P tadmor-only | P detail | W (context) |
|---|---|---|---|---|---|---|
| B01 | burgers | UndefVarError | threw |  | threw: call: UndefVarError: UndefVarError: `blind_quadratic` not defined | threw (threw: call: UndefVarError: UndefVarError: `blind_quadratic` not defined) |
| B02 | burgers | UndefVarError | threw |  | threw: call: UndefVarError: UndefVarError: `flux_toy` not defined | threw (threw: call: UndefVarError: UndefVarError: `flux_toy` not defined) |
| B03 | burgers | LoadError (UndefVarError) | threw |  | failed to load: UndefVarError: UndefVarError: `InviscidBurgersEquation1D` not defined | threw (failed to load: UndefVarError: UndefVarError: `InviscidBurgersEquation1D` not defined) |
| B04 | burgers | LoadError (ErrorException) | threw |  | failed to load: LoadError: LoadError: invalid redefinition of constant ToyPkg.CACHE_SEED in expression starting at benchmark/ec_s4/v4/toys/blind1/B04/src/math.jl:2 | threw (failed to load: LoadError: LoadError: invalid redefinition of constant ToyPkg.CACHE_SEED in expression sta) |
| B05 | burgers | LoadError (ArgumentError) | threw |  | failed to load: LoadError: LoadError: ArgumentError: invalid base 10 digit 's' in "six" in expression starting at benchmark/ec_s4/v4/toys/blind1/B05/src/math.jl:1 | threw (failed to load: LoadError: LoadError: ArgumentError: invalid base 10 digit 's' in "six" in expression star) |
| B06 | burgers | LoadError (UndefVarError) | threw |  | failed to load: LoadError: LoadError: UndefVarError: `missing_calibration_record` not defined in expression starting at benchmark/ec_s4/v4/toys/blind1/B06/src/math.jl:1 | threw (failed to load: LoadError: LoadError: UndefVarError: `missing_calibration_record` not defined in expressio) |
| B07 | burgers | LoadError (UndefVarError) | threw |  | failed to load: LoadError: LoadError: UndefVarError: `@muladd` not defined in expression starting at benchmark/ec_s4/v4/toys/blind1/B07/src/flux.jl:4 in expression starting at benchmark/ec_s4/v4/toys/blind1/B07/src/f | threw (failed to load: LoadError: LoadError: UndefVarError: `@muladd` not defined in expression starting at bench) |
| B08 | burgers | UndefVarError | threw |  | threw: call: UndefVarError: UndefVarError: `SVector` not defined | threw (threw: call: UndefVarError: UndefVarError: `SVector` not defined) |
| B09 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | not EC |
| B10 | burgers | MethodError | threw |  | threw: call: MethodError: MethodError: no method matching flux_toy(::SVector{1, Float64}, ::SVector{1, Float64}, ::Int64, ::Main.ToyPkg.InviscidBurgersEquation1D)  Closest candidates are:   flux_toy(::Any, : | threw (threw: call: MethodError: MethodError: no method matching flux_toy(::SVector{1, Float64}, ::SVect) |
| B11 | burgers | MethodError | threw |  | threw: call: MethodError: MethodError: objects of type Float64 are not callable Maybe you forgot to use an operator such as *, ^, %, / etc. ? | threw (threw: call: MethodError: MethodError: objects of type Float64 are not callable Maybe you forgot ) |
| B12 | euler1d | InexactError | threw |  | threw: construct: InexactError: InexactError: Int64(0.5) | threw (threw: construct: InexactError: InexactError: Int64(0.5)) |
| B13 | burgers | InexactError | threw |  | threw: call: InexactError: InexactError: Int64(-0.3916078912522267) | threw (threw: call: InexactError: InexactError: Int64(-1.5)) |
| B14 | burgers | MethodError | threw |  | threw: call: MethodError: MethodError: no method matching -(::Tuple{Float64, Float64}, ::Tuple{Float64, Float64}) | threw (threw: call: MethodError: MethodError: no method matching -(::Tuple{Float64, Float64}, ::Tuple{Fl) |
| B15 | burgers | MethodError | threw |  | threw: call: MethodError: MethodError: no method matching zero(::Tuple{Float64, Float64})  Closest candidates are:   zero(!Matched::Type{Union{}}, Any...)    @ Base number.jl:310   zero(!Matched::Type{Dates. | threw (threw: call: MethodError: MethodError: no method matching zero(::Tuple{Float64, Float64})  Closes) |
| B16 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | not EC |
| B17 | burgers | InexactError | threw |  | threw: call: InexactError: InexactError: Int64(-0.3916078912522267) | threw (threw: call: InexactError: InexactError: Int64(-1.5)) |
| B18 | burgers | not EC | not EC | not EC | f64 0.369 / 0.336; rational 0.369 / 0.336 | not EC |
| B19 | burgers | MethodError | threw |  | threw: call: MethodError: MethodError: no method matching widen_if_double(::Float32)  Closest candidates are:   widen_if_double(!Matched::Float64)    @ Main.ToyPkg benchmark/ec_s4/v4/toys/blind1/B19/src/math | threw (threw: call: MethodError: MethodError: no method matching widen_if_double(::Float32)  Closest can) |
| B20 | burgers | MethodError | threw |  | threw: call: MethodError: MethodError: no method matching pick_component(::SVector{1, Float64}, ::Float64)  Closest candidates are:   pick_component(::Any, !Matched::Integer)    @ Main.ToyPkg benchmark/ec_s4 | threw (threw: call: MethodError: MethodError: no method matching pick_component(::SVector{1, Float64}, :) |
| B21 | burgers | LoadError (TypeError) | threw |  | failed to load: LoadError: LoadError: TypeError: in SArray, in S, expected S<:Tuple, got Type{Float64} in expression starting at benchmark/ec_s4/v4/toys/blind1/B21/src/flux.jl:1 | threw (failed to load: LoadError: LoadError: TypeError: in SArray, in S, expected S<:Tuple, got Type{Float64} in ) |
| B22 | burgers | BoundsError | threw |  | threw: call: BoundsError: BoundsError: attempt to access Tuple{Float64} at index [2] | threw (threw: call: BoundsError: BoundsError: attempt to access Tuple{Float64} at index [2]) |
| B23 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | ROUNDING-ONLY |
| B24 | burgers | not EC | not EC | not EC | f64 0.781 / 0.75; rational 0.781 / 0.75 | not EC |
| B25 | burgers | DomainError | threw |  | threw: call: DomainError: DomainError with -0.15335674049101583: sqrt was called with a negative real argument but will only return a complex result if called with a complex argument. Try sqrt(Complex(x)). | threw (threw: call: DomainError: DomainError with -1.0: sqrt was called with a negative real argument bu) |
| B26 | burgers | not EC | threw |  | threw: call: MethodError: MethodError: no method matching evalpoly(::Tuple{Int64, Float64, Int64}; x::Float64)  Closest candidates are:   evalpoly(::Any, !Matched::AbstractVector) got unsupported keyword arg | threw (threw: call: MethodError: MethodError: no method matching evalpoly(::Tuple{Int64, Float64, Int64}) |
| B27 | burgers | not EC | ROUNDING-ONLY | ROUNDING-ONLY | f64 1 / 2.62; rational 4.45e-52 / 0 | ROUNDING-ONLY |
| B28 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | ROUNDING-ONLY |
| B29 | burgers | OverflowError | threw |  | threw: call: OverflowError: OverflowError: 4294967296 * 4294967296 overflowed for type Int64 | threw (threw: call: OverflowError: OverflowError: 4294967296 * 4294967296 overflowed for type Int64) |
| B30 | euler1d | not EC | EC | EC | f64 9.64e-17 / 7.75e-17 | ROUNDING-ONLY |
| B31 | euler1d | not EC | EC | EC | f64 9.64e-17 / 7.75e-17 | ROUNDING-ONLY |
| B32 | euler1d | not EC | not EC | EC | f64 9.64e-17 / inf; rational 4.48e-52 / inf | not EC |
| B33 | euler1d | InexactError | threw |  | threw: call: InexactError: InexactError: Int64(-0.9240757135421693) | threw (threw: call: InexactError: InexactError: Int64(0.5)) |
| B34 | euler1d | not EC | not EC | not EC | f64 inf / inf; rational inf / inf | not EC |
| B35 | euler1d | StackOverflowError | threw |  | threw: call: StackOverflowError: StackOverflowError: | threw (threw: call: StackOverflowError: StackOverflowError:) |
| B36 | euler1d | not EC | EC | EC | f64 9.64e-17 / 7.75e-17 | ROUNDING-ONLY |
| B37 | euler1d | not EC | ROUNDING-ONLY | ROUNDING-ONLY | f64 0.0984 / 0.238; rational 4.48e-52 / 7.68e-52 | ROUNDING-ONLY |
| B38 | burgers | not EC | EC | EC | f64 1.2e-16 / 7.27e-17 | ROUNDING-ONLY |
| B39 | burgers | not EC | not EC | not EC | f64 1 / 1; bigfloat 1 / 1 | not EC |
| B40 | burgers | InitError (ErrorException) | threw |  | failed to load: InitError: InitError: calibration data unavailable during initialization of module ToyPkg | threw (failed to load: InitError: InitError: calibration data unavailable during initialization of module ToyPkg) |
| B41 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | ROUNDING-ONLY |
| B42 | euler1d | EC | EC | EC | f64 9.64e-17 / 7.75e-17 | ROUNDING-ONLY |
| B43 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | ROUNDING-ONLY |
| B44 | burgers | not EC | not EC | not EC | f64 0.143 / 0.25; rational 0.143 / 0.25 | not EC |
| B45 | burgers | EC | EC | EC | f64 1.2e-16 / 7.27e-17 | ROUNDING-ONLY |

P labels: EC 12, ROUNDING-ONLY 2, not EC 6, threw 25.

