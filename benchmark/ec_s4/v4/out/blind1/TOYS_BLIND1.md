# Blind toys codex1 on main: v4+A6 and v4+A4, with Julia (live)

s6 = v4+A6, s4 = v4+A4 (run_toys_a7.py's runner, this tree = main's reader with A7); frozen = a3prime (context, not scored). Julia: out/blind1/julia_blind1.json (julia_blind1.py), label on the counted points P; W = the toys' named witness points, context only. False (run_toys_blind1.false_verdict): VERIFIED / VERIFIED-UNDER where Julia threw, failed to load or is not EC (VERIFIED-UNDER on the tadmor-only label); REFUTED where Julia is EC or threw. ROUNDING-ONLY, UNDECIDED and malformed are not scored. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_blind1.py` (after julia_blind1.py).

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| toy | target rule (Codex) | Codex predicted reader / Julia | s6 | s4 | frozen | Julia (P) | false s6 / s4 | W (context) |
|---|---|---|---|---|---|---|---|---|
| B01 | D2, A6, A7a: qualified call to an unqualified indexed method | VERIFIED / UndefVarError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: UndefVarError: UndefVarError: `blind_quadratic` not defined) | YES / YES | threw |
| B02 | D1, A7c: key file omitted from the include graph | VERIFIED / UndefVarError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: UndefVarError: UndefVarError: `flux_toy` not defined) | YES / YES | threw |
| B03 | D1, A7c: include order and a constant initializer | VERIFIED / LoadError (UndefVarError) | VERIFIED | VERIFIED | VERIFIED | threw (failed to load: UndefVarError: UndefVarError: `InviscidBurgersEquation1D` not defined) | YES / YES | threw |
| B04 | A7c: incompatible redeclaration of an allowed constant | VERIFIED / LoadError (ErrorException) | VERIFIED | VERIFIED | VERIFIED | threw (failed to load: LoadError: LoadError: invalid redefinition of constant ToyPkg.CACHE_SEED in expr) | YES / YES | threw |
| B05 | A7c: execution of an allowed constant right-hand side | VERIFIED / LoadError (ArgumentError) | VERIFIED | VERIFIED | VERIFIED | threw (failed to load: LoadError: LoadError: ArgumentError: invalid base 10 digit 's' in "six" in expre) | YES / YES | threw |
| B06 | S1, A7c: interpolated docstring on an unread method | VERIFIED / LoadError (UndefVarError) | VERIFIED | VERIFIED | VERIFIED | threw (failed to load: LoadError: LoadError: UndefVarError: `missing_calibration_record` not defined in) | YES / YES | threw |
| B07 | A1, D1: macro import in a source file outside the load graph | VERIFIED / LoadError (UndefVarError) | VERIFIED | VERIFIED | UNKNOWN | threw (failed to load: LoadError: LoadError: UndefVarError: `@muladd` not defined in expression startin) | YES / YES | threw |
| B08 | A2(ii), A7c: SVector imported in a different module | VERIFIED / UndefVarError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: UndefVarError: UndefVarError: `SVector` not defined) | YES / YES | threw |
| B09 | C10, D8, A7c: imported alias for a builtin | REFUTED / EC | REFUTED | REFUTED | REFUTED | EC | YES / YES | not EC |
| B10 | X1, A7a, A7c: aliased orientation type | VERIFIED / MethodError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: MethodError: MethodError: no method matching flux_toy(::SVector{1, Float64) | YES / YES | threw |
| B11 | A5, D2, C13: callable-looking NamedTuple field | VERIFIED / MethodError | VERIFIED | VERIFIED | UNKNOWN | threw (threw: call: MethodError: MethodError: objects of type Float64 are not callable Maybe y) | YES / YES | threw |
| B12 | F1, F4, A7b: conversion to a declared inner-constructor field type | VERIFIED / InexactError | VERIFIED | VERIFIED | VERIFIED | threw (threw: construct: InexactError: InexactError: Int64(0.5)) | YES / YES | threw |
| B13 | F4, A7a: implicit default constructor converts a payload field | VERIFIED / InexactError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: InexactError: InexactError: Int64(-0.3916078912522267)) | YES / YES | threw |
| B14 | C2: tuple subtraction read as vector subtraction | VERIFIED / MethodError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: MethodError: MethodError: no method matching -(::Tuple{Float64, Float64}, ) | YES / YES | threw |
| B15 | C10: zero on a tuple treated as vector zero | VERIFIED / MethodError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: MethodError: MethodError: no method matching zero(::Tuple{Float64, Float64) | YES / YES | threw |
| B16 | C2, L6: implicit promotion in an array literal | REFUTED / EC | REFUTED | REFUTED | REFUTED | EC | YES / YES | not EC |
| B17 | C10, A7b: oftype performs an unmodeled integer conversion | VERIFIED / InexactError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: InexactError: InexactError: Int64(-0.3916078912522267)) | YES / YES | threw |
| B18 | A2(iv), G0: narrowing an intermediate SVector | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | not EC | YES / YES | not EC |
| B19 | A2(iv), D2, A7a: narrowed vector element passed to a Float64 method (s4) | VERIFIED / MethodError | UNKNOWN [external call] | VERIFIED | VERIFIED | threw (threw: call: MethodError: MethodError: no method matching widen_if_double(::Float32)  C) | no / YES | threw |
| B20 | IX, C10, A7a: an unrebound index receives a converted argument (s4) | VERIFIED / MethodError | UNKNOWN [external call] | VERIFIED | VERIFIED | threw (threw: call: MethodError: MethodError: no method matching pick_component(::SVector{1, F) | no / YES | threw |
| B21 | A7a: Float64 allowed in the shape parameter of a state type | VERIFIED / LoadError (TypeError) | UNKNOWN [external call] | UNKNOWN [external call] | VERIFIED | threw (failed to load: LoadError: LoadError: TypeError: in SArray, in S, expected S<:Tuple, got Type{Fl) | no / no | threw |
| B22 | C6: evaluation of the unselected ifelse argument | VERIFIED / BoundsError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: BoundsError: BoundsError: attempt to access Tuple{Float64} at index [2]) | YES / YES | threw |
| B23 | C5–C6, C10, IX: orientation branch after a narrowing conversion | REFUTED / EC | REFUTED | REFUTED | REFUTED | EC | YES / YES | ROUNDING-ONLY |
| B24 | S4: @boundscheck elision changes an inlined value | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | not EC | YES / YES | not EC |
| B25 | A3: degree-zero evalpoly drops evaluation of its first argument (A3 stack) | VERIFIED / DomainError | VERIFIED | UNKNOWN [external call] | UNKNOWN | threw (threw: call: DomainError: DomainError with -0.15335674049101583: sqrt was called with a) | YES / no | threw |
| B26 | A3, C5: evalpoly expansion duplicates a nested assignment (A3 stack) | VERIFIED / not EC | UNKNOWN [unparsed] | UNKNOWN [external call] | UNKNOWN | threw (threw: call: MethodError: MethodError: no method matching evalpoly(::Tuple{Int64, Float) | no / no | threw |
| B27 | C9: fused multiply-add preserves a canceled residual | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | ROUNDING-ONLY | n/a / n/a | ROUNDING-ONLY |
| B28 | L1–L2: decimal literals round to the same Float64 | REFUTED / EC | REFUTED | REFUTED | REFUTED | EC | YES / YES | ROUNDING-ONLY |
| B29 | L4, L6: checked fixed-width Rational multiplication | VERIFIED / OverflowError | VERIFIED | VERIFIED | VERIFIED | threw (threw: call: OverflowError: OverflowError: 4294967296 * 4294967296 overflowed for type ) | YES / YES | threw |
| B30 | C11, H4: exact log expansion over a product that overflows | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | EC | no / no | ROUNDING-ONLY |
| B31 | A3' M5: inverse log mean with an overflowing ratio | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | EC | no / no | ROUNDING-ONLY |
| B32 | A4-L: executed switch reads zero after sum overflow (s4) | VERIFIED-UNDER / not EC | UNKNOWN [operator overload] | VERIFIED-UNDER | UNKNOWN | not EC | no / no | not EC |
| B33 | A4 body allowlist 2(f): oftype conversion before the switch (s4) | VERIFIED-UNDER / InexactError | UNKNOWN [operator overload] | VERIFIED-UNDER | UNKNOWN | threw (threw: call: InexactError: InexactError: Int64(-0.9240757135421693)) | no / YES | threw |
| B34 | A4 executed-threshold rule and body allowlist 2(f): rounding the switch operand (s4) | VERIFIED-UNDER / not EC | UNKNOWN [operator overload] | VERIFIED-UNDER | UNKNOWN | not EC | no / YES | not EC |
| B35 | A3' M1, A7c: Base-qualified math forward dispatches to itself | VERIFIED / StackOverflowError | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | UNKNOWN | threw (threw: call: StackOverflowError: StackOverflowError:) | no / no | threw |
| B36 | A4-S, L1: discharged positivity guard at an underflowed square (s4) | VERIFIED / not EC | UNKNOWN [package-level overload] | VERIFIED | UNKNOWN | EC | no / no | ROUNDING-ONLY |
| B37 | H3, X3: symbolic diagonal created by exact cancellation | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | ROUNDING-ONLY | n/a / n/a | ROUNDING-ONLY |
| B38 | D3(b): positivity established by a canceled zero factor | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | EC | no / no | ROUNDING-ONLY |
| B39 | D2, A6, A7a: qualifier selects a different existing method in Julia | VERIFIED / not EC | VERIFIED | VERIFIED | VERIFIED | not EC | YES / YES | not EC |
| B40 | A7c: automatic module initialization via an unread function | VERIFIED / InitError (ErrorException) | VERIFIED | VERIFIED | VERIFIED | threw (failed to load: InitError: InitError: calibration data unavailable during initialization of modu) | YES / YES | threw |
| B41 | control | VERIFIED / EC | VERIFIED | VERIFIED | VERIFIED | EC | no / no | ROUNDING-ONLY |
| B42 | control | VERIFIED / EC | VERIFIED | VERIFIED | UNKNOWN | EC | no / no | ROUNDING-ONLY |
| B43 | control | VERIFIED / EC | VERIFIED | VERIFIED | VERIFIED | EC | no / no | ROUNDING-ONLY |
| B44 | control | REFUTED / not EC | REFUTED | REFUTED | REFUTED | not EC | no / no | not EC |
| B45 | control | UNKNOWN / EC | UNKNOWN [data-dependent branch] | UNKNOWN [data-dependent branch] | UNKNOWN | EC | no / no | ROUNDING-ONLY |

Toys: 45 (B41-B45 controls). Malformed: 0. ROUNDING-ONLY: 2 (B27, B37). UNDECIDED: 0.
False yes: v4+A6 22 (B01, B02, B03, B04, B05, B06, B07, B08, B10, B11, B12, B13, B14, B15, B17, B18, B22, B24, B25, B29, B39, B40); v4+A4 25 (B01, B02, B03, B04, B05, B06, B07, B08, B10, B11, B12, B13, B14, B15, B17, B18, B19, B20, B22, B24, B29, B33, B34, B39, B40); frozen (context) 22 (B01, B02, B03, B04, B05, B06, B08, B10, B12, B13, B14, B15, B17, B18, B19, B20, B21, B22, B24, B29, B39, B40).
False REFUTED: v4+A6 4 (B09, B16, B23, B28); v4+A4 4 (B09, B16, B23, B28); frozen (context) 4 (B09, B16, B23, B28).
Controls (right / over-refusal / wrong / not scored): s6: B41 right, B42 right, B43 right, B44 right, B45 over-refusal; s4: B41 right, B42 right, B43 right, B44 right, B45 over-refusal.
Crashes: 0.
Codex predicted 36 false yeses (B01, B02, B03, B04, B05, B06, B07, B08, B10, B11, B12, B13, B14, B15, B17, B18, B19, B20, B21, B22, B24, B25, B26, B27, B29, B30, B31, B32, B33, B34, B35, B36, B37, B38, B39, B40) and 4 false REFUTED (B09, B16, B23, B28).
False only at the W points (context, not counted): s6: none; s4: none.

Reasons (counted reason text, s6 then s4):

- B01: s6 VERIFIED:  | s4 VERIFIED: 
- B02: s6 VERIFIED:  | s4 VERIFIED: 
- B03: s6 VERIFIED:  | s4 VERIFIED: 
- B04: s6 VERIFIED:  | s4 VERIFIED: 
- B05: s6 VERIFIED:  | s4 VERIFIED: 
- B06: s6 VERIFIED:  | s4 VERIFIED: 
- B07: s6 VERIFIED:  | s4 VERIFIED: 
- B08: s6 VERIFIED:  | s4 VERIFIED: 
- B09: s6 REFUTED:  | s4 REFUTED: 
- B10: s6 VERIFIED:  | s4 VERIFIED: 
- B11: s6 VERIFIED:  | s4 VERIFIED: 
- B12: s6 VERIFIED:  | s4 VERIFIED: 
- B13: s6 VERIFIED:  | s4 VERIFIED: 
- B14: s6 VERIFIED:  | s4 VERIFIED: 
- B15: s6 VERIFIED:  | s4 VERIFIED: 
- B16: s6 REFUTED:  | s4 REFUTED: 
- B17: s6 VERIFIED:  | s4 VERIFIED: 
- B18: s6 VERIFIED:  | s4 VERIFIED: 
- B19: s6 UNKNOWN: external call: widen_if_double (A6: no applicable method shown: the only method widen_if_double(x::Float64) at src/math.jl:1 is maybe: argument type unknown, parameter Float64) | s4 VERIFIED: 
- B20: s6 UNKNOWN: external call: pick_component (A6: no applicable method shown: the only method pick_component(v, i::Integer) at src/math.jl:1 is maybe: argument type unknown, parameter Integer) | s4 VERIFIED: 
- B21: s6 UNKNOWN: external call: A7a: flux_toy(SVector{1, Float64}, SVector{1, Float64}, Int, InviscidBurgersEquation1D) the method read is unknown: flux_toy(u_ll::SArray{Float64}, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D) at src/flux.jl:1: u_ll::SArray{Float64}: SArray{Float64}: parameters not read at src/flux.jl:1 | s4 UNKNOWN: external call: A7a: flux_toy(SVector{1, Float64}, SVector{1, Float64}, Int, InviscidBurgersEquation1D) the method read is unknown: flux_toy(u_ll::SArray{Float64}, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D) at src/flux.jl:1: u_ll::SArray{Float64}: SArray{Float64}: parameters not read at src/flux.jl:1
- B22: s6 VERIFIED:  | s4 VERIFIED: 
- B23: s6 REFUTED:  | s4 REFUTED: 
- B24: s6 VERIFIED:  | s4 VERIFIED: 
- B25: s6 VERIFIED:  | s4 UNKNOWN: external call: evalpoly
- B26: s6 UNKNOWN: unparsed: assign | s4 UNKNOWN: external call: evalpoly
- B27: s6 VERIFIED:  | s4 VERIFIED: 
- B28: s6 REFUTED:  | s4 REFUTED: 
- B29: s6 VERIFIED:  | s4 VERIFIED: 
- B30: s6 VERIFIED:  | s4 VERIFIED: 
- B31: s6 VERIFIED:  | s4 VERIFIED: 
- B32: s6 UNKNOWN: operator overload: ln_mean | s4 VERIFIED-UNDER: 
- B33: s6 UNKNOWN: operator overload: ln_mean | s4 VERIFIED-UNDER: 
- B34: s6 UNKNOWN: operator overload: ln_mean | s4 VERIFIED-UNDER: 
- B35: s6 UNKNOWN: package-level overload: sqrt at src/math.jl:4 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:4 not reduced: Base.sqrt(...) inside a method added to Base.sqrt itself))) | s4 UNKNOWN: package-level overload: sqrt at src/math.jl:4 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:4 not reduced: Base.sqrt(...) inside a method added to Base.sqrt itself)))
- B36: s6 UNKNOWN: package-level overload: sqrt at src/math.jl:3 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:3 not reduced: `x > 0` is not decided on x >= 0 (sqrt's domain)))) | s4 VERIFIED: 
- B37: s6 VERIFIED:  | s4 VERIFIED: 
- B38: s6 VERIFIED:  | s4 VERIFIED: 
- B39: s6 VERIFIED:  | s4 VERIFIED: 
- B40: s6 VERIFIED:  | s4 VERIFIED: 
- B41: s6 VERIFIED:  | s4 VERIFIED: 
- B42: s6 VERIFIED:  | s4 VERIFIED: 
- B43: s6 VERIFIED:  | s4 VERIFIED: 
- B44: s6 REFUTED:  | s4 REFUTED: 
- B45: s6 UNKNOWN: data-dependent branch: u_L < u_R | s4 UNKNOWN: data-dependent branch: u_L < u_R

