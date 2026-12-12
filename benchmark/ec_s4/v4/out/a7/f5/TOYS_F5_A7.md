# f5 toys, the new code (A7): v4+A6 and v4+A4, with Julia

Entry 20261212T035122Z. s6 = tripwire_v4 + dispatch_unique; s4 = overload_a4; frozen = a3prime/tripwire_a3 + a3prime/reader (context). Julia: out/f5/main/julia_f5.json. False (the f5 rule): VERIFIED / VERIFIED-UNDER where Julia is not EC or errors, REFUTED where Julia is EC or errors. a7 = the rule of A7's first failure (also recorded on an UNKNOWN). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a7.py --set f5 --label new`.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| toy | entry | rule | s6 expected | s6 got | a7 | s4 expected | s4 got | a7 | frozen | Julia | false (s6 / s4) | as expected (s6 / s4) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kw_callee | F1 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | EC | no / no | yes / yes |
| default_overwrites_explicit | F2 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | not EC | no / no | yes / yes |
| kw_single_cons2prim | F3 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | EC | no / no | yes / yes |
| noinline | F4 |  | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| propagate_inbounds_qualified | F5 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN | EC | no / no | yes / yes |
| generated_body | F6 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN | error (MethodError) | no / no | yes / yes |
| eval_plain | F7 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7c | UNKNOWN | EC | no / no | yes / yes |
| eval_loop_function_overwrite | F8 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| eval_loop_oneline_overwrite | F9 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| eval_interpolated_name | F10 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| eval_meta_parse | F11 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| include_non_jl | F12 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| inbounds_in_range | F13 |  | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| inbounds_out_of_range | F14 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN | error (BoundsError) | no / no | yes / yes |
| destructure_too_many | F15 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN | error (BoundsError) | no / no | yes / yes |
| where_integer_helper | F16 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | error (MethodError) | no / no | yes / yes |
| ln_mean_float32 | F17 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| ln_mean_where_abstractfloat | F18 |  | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| key_float32_equations | F19 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| key_int32_orientation | F20 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN | error (MethodError) | no / no | yes / yes |
| inner_ctor_derived | F21 |  | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| outer_ctor_float32_only | F22 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| two_one_arg_ctors | F23 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | EC | no / no | yes / yes |
| parametric_inner_ctor | F24 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | EC | no / no | yes / yes |
| int_times_float_control | F25 |  | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| int_times_float_extra | F26 |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| int_times_float_read_file | F27 |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| integer_times_abstractfloat_extra | F28 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| unqualified_times_extra | F29 |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| literal_pow_extra | F30 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| literal_pow_read_file | F31 |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN [operator overload] | UNKNOWN [operator overload] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| ifelse_control | F32 |  | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| ifelse_extra | F33 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| promote_rule_extra | F34 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | error (StackOverflowError) | no / no | yes / yes |
| convert_extra | F35 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| getindex_extra | F36 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| const_global_in_body | F37 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | EC | no / no | yes / yes |
| const_shadows_function | F38 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | error (LoadError) | no / no | yes / yes |
| global_assign_function | F39 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | error (LoadError) | no / no | yes / yes |
| const_rebound_via_global | F40 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | EC | no / no | yes / yes |
| closure_in_flux | F41 |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN | not EC | no / no | yes / yes |
| closure_in_ln_mean | F42 |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] |  | UNKNOWN | not EC | no / no | yes / yes |
| try_finally_flux | F43 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] |  | UNKNOWN | not EC | no / no | yes / yes |
| try_finally_ln_mean | F44 |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] |  | UNKNOWN [operator overload] | UNKNOWN [operator overload] |  | UNKNOWN | not EC | no / no | yes / yes |
| broadcast_user_type | F45 |  | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN [external call] | UNKNOWN [external call] | A7c | UNKNOWN | EC | no / no | yes / yes |
| dot_broadcast_pirated | F46 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7c | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| return_type_callee | F47 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | error (InexactError) | no / no | yes / yes |
| return_type_ln_mean | F48 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [operator overload] | UNKNOWN [operator overload] |  | VERIFIED | error (InexactError) | no / no | yes / yes |
| typed_local | F49 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | error (InexactError) | no / no | yes / yes |
| type_assert | F50 |  | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | error (TypeError) | no / no | yes / yes |
| burgers_control | F51 |  | VERIFIED | VERIFIED |  | VERIFIED | VERIFIED |  | VERIFIED | EC | no / no | yes / yes |
| burgers_div_int_extra | F52 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| burgers_literal_pow_extra | F53 |  | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |

False verdicts: v4+A6 0; v4+A4 0; frozen reader 19 (F2, F10, F11, F12, F17, F19, F22, F30, F34, F35, F36, F38, F39, F47, F48, F49, F50, F52, F53).
As the entry expects: v4+A6 53 / 53; v4+A4 53 / 53.
Crashes: 0.

Reasons (counted reason text, s6 then s4):

- F1 kw_callee: s6 UNKNOWN: external call: half | s4 UNKNOWN: external call: half
- F2 default_overwrites_explicit: s6 UNKNOWN: external call: half (ambiguous dispatch: 2 methods may apply: half(x) at src/equations.jl:12; half(x, c) at src/equations.jl:13) | s4 UNKNOWN: external call: A7a: half(Float64) another method may apply: half(x, c) at src/equations.jl:13 (keyword, default or vararg parameters) at src/equations.jl:12
- F3 kw_single_cons2prim: s6 UNKNOWN: external call: cons2prim | s4 UNKNOWN: external call: cons2prim
- F4 noinline: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F5 propagate_inbounds_qualified: s6 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/equations.jl) | s4 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/equations.jl)
- F6 generated_body: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: macro @generated) | s4 UNKNOWN: unparsed: macro @generated on a definition
- F7 eval_plain: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: macro @eval) | s4 UNKNOWN: unparsed: macro @eval on a definition
- F8 eval_loop_function_overwrite: s6 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl) | s4 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl)
- F9 eval_loop_oneline_overwrite: s6 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl) | s4 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl)
- F10 eval_interpolated_name: s6 UNKNOWN: package-level overload: $ at src/extra.jl:2 (unparsed: never discharged) | s4 UNKNOWN: package-level overload: $ at src/extra.jl:2 (unparsed: never discharged)
- F11 eval_meta_parse: s6 UNKNOWN: package-level overload: A7c: eval(...) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: eval(...) at src/extra.jl:1
- F12 include_non_jl: s6 UNKNOWN: package-level overload: A7c: include of a non-.jl path 'methods.inc' at src/ToyPkg.jl:8 | s4 UNKNOWN: package-level overload: A7c: include of a non-.jl path 'methods.inc' at src/ToyPkg.jl:8
- F13 inbounds_in_range: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F14 inbounds_out_of_range: s6 UNKNOWN: unparsed: index out of range or not a vector | s4 UNKNOWN: unparsed: index out of range or not a vector
- F15 destructure_too_many: s6 UNKNOWN: unparsed: destructuring of a non-tuple | s4 UNKNOWN: unparsed: destructuring of a non-tuple
- F16 where_integer_helper: s6 UNKNOWN: external call: half (A6: no applicable method shown: the only method half(x::T) at src/equations.jl:12 is maybe: argument type unknown, parameter Integer) | s4 UNKNOWN: external call: half
- F17 ln_mean_float32: s6 UNKNOWN: external call: A7a: ln_mean(Float64, Float64) no method shown to apply; ln_mean(x::Float32, y::Float32) at src/math.jl:1: no: x::Float32: Float64 is not a Float32; y::Float32: Float64 is not a Float32 | s4 UNKNOWN: external call: A7a: ln_mean(Float64, Float64) no method shown to apply; ln_mean(x::Float32, y::Float32) at src/math.jl:1: no: x::Float32: Float64 is not a Float32; y::Float32: Float64 is not a Float32
- F18 ln_mean_where_abstractfloat: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F19 key_float32_equations: s6 UNKNOWN: external call: A7a: flux_toy(SVector{3, Float64}, SVector{3, Float64}, Int, CompressibleEulerEquations1D) the method read is no: flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D{Float32}) at src/flux.jl:1: equations::CompressibleEulerEquations1D{Float32}: CompressibleEulerEquations1D{Float32}: Float32 is not Float64 (type parameters are invariant) at src/flux.jl:1 | s4 UNKNOWN: external call: A7a: flux_toy(SVector{3, Float64}, SVector{3, Float64}, Int, CompressibleEulerEquations1D) the method read is no: flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D{Float32}) at src/flux.jl:1: equations::CompressibleEulerEquations1D{Float32}: CompressibleEulerEquations1D{Float32}: Float32 is not Float64 (type parameters are invariant) at src/flux.jl:1
- F20 key_int32_orientation: s6 UNKNOWN: unparsed: direction argument is neither Integer nor AbstractVector | s4 UNKNOWN: unparsed: direction argument is neither Integer nor AbstractVector
- F21 inner_ctor_derived: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F22 outer_ctor_float32_only: s6 UNKNOWN: external call: A7a: CompressibleEulerEquations1D(Float64) the method read is no: CompressibleEulerEquations1D(gamma::Float32) at src/equations.jl:6: gamma::Float32: Float64 is not a Float32 at src/equations.jl:6 | s4 UNKNOWN: external call: A7a: CompressibleEulerEquations1D(Float64) the method read is no: CompressibleEulerEquations1D(gamma::Float32) at src/equations.jl:6: gamma::Float32: Float64 is not a Float32 at src/equations.jl:6
- F23 two_one_arg_ctors: s6 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors) | s4 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors)
- F24 parametric_inner_ctor: s6 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors) | s4 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors)
- F25 int_times_float_control: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F26 int_times_float_extra: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F27 int_times_float_read_file: s6 UNKNOWN: operator overload: * | s4 UNKNOWN: operator overload: *
- F28 integer_times_abstractfloat_extra: s6 UNKNOWN: package-level overload: * at src/extra.jl:1 (not a math name A3' reads (an arithmetic operator)) | s4 UNKNOWN: package-level overload: * at src/extra.jl:1 (not a math name A3' reads (an arithmetic operator))
- F29 unqualified_times_extra: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F30 literal_pow_extra: s6 UNKNOWN: package-level overload: A7c: a definition of literal_pow (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of literal_pow (qualified) at src/extra.jl:1
- F31 literal_pow_read_file: s6 UNKNOWN: operator overload: literal_pow | s4 UNKNOWN: operator overload: literal_pow
- F32 ifelse_control: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F33 ifelse_extra: s6 UNKNOWN: external call: ifelse (a same-source method shadows the builtin) | s4 UNKNOWN: external call: ifelse (a same-source method shadows the builtin)
- F34 promote_rule_extra: s6 UNKNOWN: package-level overload: A7c: a definition of promote_rule (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of promote_rule (qualified) at src/extra.jl:1
- F35 convert_extra: s6 UNKNOWN: package-level overload: A7c: a definition of convert (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of convert (qualified) at src/extra.jl:1
- F36 getindex_extra: s6 UNKNOWN: package-level overload: A7c: a definition of getindex (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of getindex (qualified) at src/extra.jl:1
- F37 const_global_in_body: s6 UNKNOWN: external call: global HALF | s4 UNKNOWN: external call: global HALF
- F38 const_shadows_function: s6 UNKNOWN: package-level overload: A7c: const half over a function, type or builtin name at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: const half over a function, type or builtin name at src/extra.jl:1
- F39 global_assign_function: s6 UNKNOWN: package-level overload: A7c: top-level half statement at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: top-level half statement at src/extra.jl:1
- F40 const_rebound_via_global: s6 UNKNOWN: external call: global HALF | s4 UNKNOWN: external call: global HALF
- F41 closure_in_flux: s6 UNKNOWN: external call: global x | s4 UNKNOWN: external call: global x
- F42 closure_in_ln_mean: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F43 try_finally_flux: s6 UNKNOWN: unparsed: try | s4 UNKNOWN: unparsed: try
- F44 try_finally_ln_mean: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F45 broadcast_user_type: s6 UNKNOWN: external call: global cons2prim | s4 UNKNOWN: external call: global cons2prim
- F46 dot_broadcast_pirated: s6 UNKNOWN: unparsed: operator .* | s4 UNKNOWN: unparsed: operator .*
- F47 return_type_callee: s6 UNKNOWN: unparsed: A7b: type annotation ::SVector{3, Int} (return type of cons2prim) at src/equations.jl:5 | s4 UNKNOWN: unparsed: A7b: type annotation ::SVector{3, Int} (return type of cons2prim) at src/equations.jl:5
- F48 return_type_ln_mean: s6 UNKNOWN: unparsed: A7b: type annotation ::Int (return type of ln_mean) at src/math.jl:1 | s4 UNKNOWN: operator overload: ln_mean
- F49 typed_local: s6 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8 | s4 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8
- F50 type_assert: s6 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8 | s4 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8
- F51 burgers_control: s6 VERIFIED:  | s4 VERIFIED: 
- F52 burgers_div_int_extra: s6 UNKNOWN: package-level overload: A7c: a definition of the operator / at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of the operator / at src/extra.jl:1
- F53 burgers_literal_pow_extra: s6 UNKNOWN: package-level overload: A7c: a definition of literal_pow (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of literal_pow (qualified) at src/extra.jl:1

