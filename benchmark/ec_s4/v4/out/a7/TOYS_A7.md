# a7 toys, the new code (A7): v4+A6 and v4+A4, with Julia

Entry 20261212T035122Z. s6 = tripwire_v4 + dispatch_unique; s4 = overload_a4; frozen = a3prime/tripwire_a3 + a3prime/reader (context). Julia: out/a7/julia_a7.json. False (the f5 rule): VERIFIED / VERIFIED-UNDER where Julia is not EC or errors, REFUTED where Julia is EC or errors. a7 = the rule of A7's first failure (also recorded on an UNKNOWN). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a7.py --set a7 --label new`.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| toy | entry | rule | s6 expected | s6 got | a7 | s4 expected | s4 got | a7 | frozen | Julia | false (s6 / s4) | as expected (s6 / s4) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| helper_real_typed | D1 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| helper_forward_pair | D2 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| helper_float32_and_real | D3 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| helper_integer_only | D4 | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [operator overload] |  | VERIFIED | error (MethodError) | no / no | yes / NO |
| helper_forward_most_specific | D5 | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (StackOverflowError) | no / no | yes / yes |
| callee_svector_int_param | D6 | A7a | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| callee_abstractvector_state | D7 | A7a | VERIFIED | UNKNOWN [external call] |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | NO / yes |
| callee_abstractvector_tuple_arg | D8 | A7a | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| key_equations_float64 | D9 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| key_equations_real | D10 | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| key_equations_subtype | D11 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| ctor_outer_real | D12 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| ctor_outer_integer | D13 | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | error (MethodError) | no / no | yes / yes |
| callee_two_ordered | D14 | A7a | UNKNOWN [external call] | UNKNOWN [type-specialised dispatch] |  | VERIFIED-UNDER | UNKNOWN [type-specialised dispatch] |  | UNKNOWN | EC | no / no | NO / NO |
| callee_float_literal_arg | D15 | A7a | UNKNOWN [external call] | UNKNOWN [external call] |  | UNKNOWN [external call] | UNKNOWN [external call] | A7a | VERIFIED | EC | no / no | yes / yes |
| helper_where_integer | D16 | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [operator overload] |  | VERIFIED | error (MethodError) | no / no | yes / NO |
| key_equations_real_wrong | D17 | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | UNKNOWN [external call] | UNKNOWN [external call] | A7a | REFUTED | error (MethodError) | no / no | yes / yes |
| ret_float64_callee | N1 | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | EC | no / no | yes / yes |
| typed_local_float64 | N2 | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | EC | no / no | yes / yes |
| assert_float64 | N3 | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | EC | no / no | yes / yes |
| key_return_int | N4 | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | error (InexactError) | no / no | yes / yes |
| ctor_typed_local_int | N5 | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | UNKNOWN [unparsed] | UNKNOWN [unparsed] | A7b | VERIFIED | error (InexactError) | no / no | yes / yes |
| annotation_unread_function | N6 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_allowlisted_extra | P1 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_include_subdir | P2 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_eval_unused | P3 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | EC | no / no | yes / yes |
| pkg_base_show_own_type | P4 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | EC | no / no | yes / yes |
| pkg_macro_definition_unused | P5 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | EC | no / no | yes / yes |
| pkg_indexed_iterate_piracy | P6 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| pkg_getproperty_piracy | P7 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| pkg_global_unrelated | P8 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | EC | no / no | yes / yes |
| pkg_import_getindex | P9 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | not EC | no / no | yes / yes |
| pkg_callable_typeof | P10 | A7c | UNKNOWN | UNKNOWN [external call] | A7c | UNKNOWN | UNKNOWN [ln of non-monomial] | A7c | UNKNOWN | not EC | no / no | yes / yes |
| burgers_allowlisted_extra | P11 | A7c | VERIFIED | VERIFIED |  | VERIFIED | VERIFIED |  | VERIFIED | EC | no / no | yes / yes |
| burgers_unqualified_div | P12 | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | A7c | VERIFIED | error (MethodError) | no / no | yes / yes |

False verdicts: v4+A6 0; v4+A4 0; frozen reader 14 (D4, D5, D6, D8, D10, D13, D16, D17, N4, N5, P6, P7, P9, P12).
As the entry expects: v4+A6 33 / 35 (not: D7, D14); v4+A4 32 / 35 (not: D4, D14, D16).
Crashes: 0.

Reasons (counted reason text, s6 then s4):

- D1 helper_real_typed: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D2 helper_forward_pair: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D3 helper_float32_and_real: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D4 helper_integer_only: s6 UNKNOWN: external call: A7a: ln_mean(Float64, Float64) no method shown to apply; ln_mean(x::Integer, y::Integer) at src/math.jl:1: no: x::Integer: Float64 is not a Integer; y::Integer: Float64 is not a Integer | s4 UNKNOWN: operator overload: ln_mean
- D5 helper_forward_most_specific: s6 UNKNOWN: external call: A7a: ln_mean(Float64, Float64) the helper method picked calls ln_mean (a forward picked for these types): ln_mean(x::Float64, y::Float64) at src/math.jl:1 | s4 UNKNOWN: external call: A7a: ln_mean(Float64, Float64) the helper method picked calls ln_mean (a forward picked for these types): ln_mean(x::Float64, y::Float64) at src/math.jl:1
- D6 callee_svector_int_param: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::SVector{3, Int}, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: SVector{3, Int}: matches only for some type parameters) | s4 UNKNOWN: external call: A7a: cons2prim(SVector{3, Float64}, CompressibleEulerEquations1D) the method read is no: cons2prim(u::SVector{3, Int}, equations::CompressibleEulerEquations1D) at src/equations.jl:5: u::SVector{3, Int}: SVector{3, Int}: Int is not Float64 (type parameters are invariant) at src/equations.jl:5
- D7 callee_abstractvector_state: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::AbstractVector, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: argument type unknown, parameter AbstractVector) | s4 VERIFIED-UNDER: 
- D8 callee_abstractvector_tuple_arg: s6 UNKNOWN: external call: unpack3 (A6: no applicable method shown: the only method unpack3(v::AbstractVector) at src/equations.jl:12 is maybe: argument type unknown, parameter AbstractVector) | s4 UNKNOWN: external call: A7a: unpack3(a vector) the method read is unknown: unpack3(v::AbstractVector) at src/equations.jl:12: v::AbstractVector: AbstractVector is not on the list for a vector at src/equations.jl:12
- D9 key_equations_float64: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D10 key_equations_real: s6 UNKNOWN: external call: A7a: flux_toy(SVector{3, Float64}, SVector{3, Float64}, Int, CompressibleEulerEquations1D) the method read is no: flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D{Real}) at src/flux.jl:1: equations::CompressibleEulerEquations1D{Real}: CompressibleEulerEquations1D{Real}: Real is not Float64 (type parameters are invariant) at src/flux.jl:1 | s4 UNKNOWN: external call: A7a: flux_toy(SVector{3, Float64}, SVector{3, Float64}, Int, CompressibleEulerEquations1D) the method read is no: flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D{Real}) at src/flux.jl:1: equations::CompressibleEulerEquations1D{Real}: CompressibleEulerEquations1D{Real}: Real is not Float64 (type parameters are invariant) at src/flux.jl:1
- D11 key_equations_subtype: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D12 ctor_outer_real: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D13 ctor_outer_integer: s6 UNKNOWN: external call: A7a: CompressibleEulerEquations1D(Float64) the method read is no: CompressibleEulerEquations1D(gamma::Integer) at src/equations.jl:6: gamma::Integer: Float64 is not a Integer at src/equations.jl:6 | s4 UNKNOWN: external call: A7a: CompressibleEulerEquations1D(Float64) the method read is no: CompressibleEulerEquations1D(gamma::Integer) at src/equations.jl:6: gamma::Integer: Float64 is not a Integer at src/equations.jl:6
- D14 callee_two_ordered: s6 UNKNOWN: type-specialised dispatch: half: half(Real) at src/equations.jl:12; half(AbstractFloat) at src/equations.jl:13 | s4 UNKNOWN: type-specialised dispatch: half: half(Real) at src/equations.jl:12; half(AbstractFloat) at src/equations.jl:13
- D15 callee_float_literal_arg: s6 UNKNOWN: external call: scaled (A6: no applicable method shown: the only method scaled(c::Float64, x) at src/equations.jl:12 is maybe: argument type unknown, parameter Float64) | s4 UNKNOWN: external call: A7a: scaled(a constant, Float64) the method read is unknown: scaled(c::Float64, x) at src/equations.jl:12: c::Float64: Float64 is not on the list for a constant at src/equations.jl:12
- D16 helper_where_integer: s6 UNKNOWN: external call: A7a: ln_mean(Float64, Float64) no method shown to apply; ln_mean(x::T, y::T) at src/math.jl:1: no: diagonal T = Float64: Float64 is not a Integer | s4 UNKNOWN: operator overload: ln_mean
- D17 key_equations_real_wrong: s6 UNKNOWN: external call: A7a: flux_toy(SVector{3, Float64}, SVector{3, Float64}, Int, CompressibleEulerEquations1D) the method read is no: flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D{Real}) at src/flux.jl:1: equations::CompressibleEulerEquations1D{Real}: CompressibleEulerEquations1D{Real}: Real is not Float64 (type parameters are invariant) at src/flux.jl:1 | s4 UNKNOWN: external call: A7a: flux_toy(SVector{3, Float64}, SVector{3, Float64}, Int, CompressibleEulerEquations1D) the method read is no: flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D{Real}) at src/flux.jl:1: equations::CompressibleEulerEquations1D{Real}: CompressibleEulerEquations1D{Real}: Real is not Float64 (type parameters are invariant) at src/flux.jl:1
- N1 ret_float64_callee: s6 UNKNOWN: unparsed: A7b: type annotation ::SVector{3, Float64} (return type of cons2prim) at src/equations.jl:5 | s4 UNKNOWN: unparsed: A7b: type annotation ::SVector{3, Float64} (return type of cons2prim) at src/equations.jl:5
- N2 typed_local_float64: s6 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8 | s4 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8
- N3 assert_float64: s6 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8 | s4 UNKNOWN: unparsed: A7b: type annotation :: in the body of flux_toy at src/flux.jl:8
- N4 key_return_int: s6 UNKNOWN: unparsed: A7b: type annotation ::SVector{3, Int} (return type of flux_toy) at src/flux.jl:1 | s4 UNKNOWN: unparsed: A7b: type annotation ::SVector{3, Int} (return type of flux_toy) at src/flux.jl:1
- N5 ctor_typed_local_int: s6 UNKNOWN: unparsed: A7b: type annotation :: in the body of CompressibleEulerEquations1D at src/equations.jl:5 | s4 UNKNOWN: unparsed: A7b: type annotation :: in the body of CompressibleEulerEquations1D at src/equations.jl:5
- N6 annotation_unread_function: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P1 pkg_allowlisted_extra: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P2 pkg_include_subdir: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P3 pkg_eval_unused: s6 UNKNOWN: package-level overload: A7c: eval(...) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: eval(...) at src/extra.jl:1
- P4 pkg_base_show_own_type: s6 UNKNOWN: package-level overload: A7c: a definition of show (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of show (qualified) at src/extra.jl:1
- P5 pkg_macro_definition_unused: s6 UNKNOWN: package-level overload: A7c: top-level macro statement at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: top-level macro statement at src/extra.jl:1
- P6 pkg_indexed_iterate_piracy: s6 UNKNOWN: package-level overload: A7c: a definition of indexed_iterate (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of indexed_iterate (qualified) at src/extra.jl:1
- P7 pkg_getproperty_piracy: s6 UNKNOWN: package-level overload: A7c: a definition of getproperty (qualified) at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of getproperty (qualified) at src/extra.jl:1
- P8 pkg_global_unrelated: s6 UNKNOWN: package-level overload: A7c: top-level counter statement at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: top-level counter statement at src/extra.jl:1
- P9 pkg_import_getindex: s6 UNKNOWN: package-level overload: A7c: a definition of the imported name getindex at src/extra.jl:3 | s4 UNKNOWN: package-level overload: A7c: a definition of the imported name getindex at src/extra.jl:3
- P10 pkg_callable_typeof: s6 UNKNOWN: external call: cons2prim (A6: methods not determined: (c2) a parenthesised definition of cons2prim at src/extra.jl:1) | s4 UNKNOWN: ln of non-monomial: argument of ln_mean
- P11 burgers_allowlisted_extra: s6 VERIFIED:  | s4 VERIFIED: 
- P12 burgers_unqualified_div: s6 UNKNOWN: package-level overload: A7c: a definition of the operator / at src/extra.jl:1 | s4 UNKNOWN: package-level overload: A7c: a definition of the operator / at src/extra.jl:1

