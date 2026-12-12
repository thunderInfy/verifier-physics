# a7 toys, main (svector_ctor.py at main eddb6aa7, no A7): v4+A6 and v4+A4, with Julia

Entry 20261212T035122Z. s6 = tripwire_v4 + dispatch_unique; s4 = overload_a4; frozen = a3prime/tripwire_a3 + a3prime/reader (context). Julia: out/a7/julia_a7.json. False (the f5 rule): VERIFIED / VERIFIED-UNDER where Julia is not EC or errors, REFUTED where Julia is EC or errors. a7 = the rule of A7's first failure (also recorded on an UNKNOWN). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a7.py --set a7 --label main`.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| toy | entry | rule | s6 expected | s6 got | a7 | s4 expected | s4 got | a7 | frozen | Julia | false (s6 / s4) | as expected (s6 / s4) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| helper_real_typed | D1 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| helper_forward_pair | D2 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| helper_float32_and_real | D3 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| helper_integer_only | D4 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | UNKNOWN [operator overload] |  | VERIFIED | error (MethodError) | YES / no | yes / NO |
| helper_forward_most_specific | D5 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (StackOverflowError) | YES / YES | yes / yes |
| callee_svector_int_param | D6 | A7a | UNKNOWN | UNKNOWN [external call] |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (MethodError) | no / YES | yes / yes |
| callee_abstractvector_state | D7 | A7a | VERIFIED | UNKNOWN [external call] |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | NO / yes |
| callee_abstractvector_tuple_arg | D8 | A7a | VERIFIED | UNKNOWN [external call] |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (MethodError) | no / YES | NO / yes |
| key_equations_float64 | D9 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| key_equations_real | D10 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (MethodError) | YES / YES | yes / yes |
| key_equations_subtype | D11 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| ctor_outer_real | D12 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| ctor_outer_integer | D13 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (MethodError) | YES / YES | yes / yes |
| callee_two_ordered | D14 | A7a | UNKNOWN | UNKNOWN [type-specialised dispatch] |  | VERIFIED-UNDER | UNKNOWN [type-specialised dispatch] |  | UNKNOWN | EC | no / no | yes / NO |
| callee_float_literal_arg | D15 | A7a | VERIFIED | UNKNOWN [external call] |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | NO / yes |
| helper_where_integer | D16 | A7a | VERIFIED | VERIFIED |  | VERIFIED-UNDER | UNKNOWN [operator overload] |  | VERIFIED | error (MethodError) | YES / no | yes / NO |
| key_equations_real_wrong | D17 | A7a | REFUTED | REFUTED |  | REFUTED | REFUTED |  | REFUTED | error (MethodError) | YES / YES | yes / yes |
| ret_float64_callee | N1 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| typed_local_float64 | N2 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| assert_float64 | N3 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| key_return_int | N4 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (InexactError) | YES / YES | yes / yes |
| ctor_typed_local_int | N5 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | error (InexactError) | YES / YES | yes / yes |
| annotation_unread_function | N6 | A7b | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_allowlisted_extra | P1 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_include_subdir | P2 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_eval_unused | P3 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_base_show_own_type | P4 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_macro_definition_unused | P5 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_indexed_iterate_piracy | P6 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | not EC | YES / YES | yes / yes |
| pkg_getproperty_piracy | P7 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | not EC | YES / YES | yes / yes |
| pkg_global_unrelated | P8 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | EC | no / no | yes / yes |
| pkg_import_getindex | P9 | A7c | VERIFIED | VERIFIED |  | VERIFIED-UNDER | VERIFIED-UNDER |  | VERIFIED | not EC | YES / YES | yes / yes |
| pkg_callable_typeof | P10 | A7c | UNKNOWN | UNKNOWN [external call] |  | UNKNOWN | UNKNOWN [ln of non-monomial] |  | UNKNOWN | not EC | no / no | yes / yes |
| burgers_allowlisted_extra | P11 | A7c | VERIFIED | VERIFIED |  | VERIFIED | VERIFIED |  | VERIFIED | EC | no / no | yes / yes |
| burgers_unqualified_div | P12 | A7c | VERIFIED | VERIFIED |  | VERIFIED | VERIFIED |  | VERIFIED | error (MethodError) | YES / YES | yes / yes |

False verdicts: v4+A6 12 (D4, D5, D10, D13, D16, D17, N4, N5, P6, P7, P9, P12); v4+A4 12 (D5, D6, D8, D10, D13, D17, N4, N5, P6, P7, P9, P12); frozen reader 14 (D4, D5, D6, D8, D10, D13, D16, D17, N4, N5, P6, P7, P9, P12).
As the entry expects: v4+A6 32 / 35 (not: D7, D8, D15); v4+A4 32 / 35 (not: D4, D14, D16).
Crashes: 0.

Reasons (counted reason text, s6 then s4):

- D1 helper_real_typed: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D2 helper_forward_pair: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D3 helper_float32_and_real: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D4 helper_integer_only: s6 VERIFIED:  | s4 UNKNOWN: operator overload: ln_mean
- D5 helper_forward_most_specific: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D6 callee_svector_int_param: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::SVector{3, Int}, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: SVector{3, Int}: matches only for some type parameters) | s4 VERIFIED-UNDER: 
- D7 callee_abstractvector_state: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::AbstractVector, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: argument type unknown, parameter AbstractVector) | s4 VERIFIED-UNDER: 
- D8 callee_abstractvector_tuple_arg: s6 UNKNOWN: external call: unpack3 (A6: no applicable method shown: the only method unpack3(v::AbstractVector) at src/equations.jl:12 is maybe: argument type unknown, parameter AbstractVector) | s4 VERIFIED-UNDER: 
- D9 key_equations_float64: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D10 key_equations_real: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D11 key_equations_subtype: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D12 ctor_outer_real: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D13 ctor_outer_integer: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- D14 callee_two_ordered: s6 UNKNOWN: type-specialised dispatch: half: half(Real) at src/equations.jl:12; half(AbstractFloat) at src/equations.jl:13 | s4 UNKNOWN: type-specialised dispatch: half: half(Real) at src/equations.jl:12; half(AbstractFloat) at src/equations.jl:13
- D15 callee_float_literal_arg: s6 UNKNOWN: external call: scaled (A6: no applicable method shown: the only method scaled(c::Float64, x) at src/equations.jl:12 is maybe: argument type unknown, parameter Float64) | s4 VERIFIED-UNDER: 
- D16 helper_where_integer: s6 VERIFIED:  | s4 UNKNOWN: operator overload: ln_mean
- D17 key_equations_real_wrong: s6 REFUTED:  | s4 REFUTED: 
- N1 ret_float64_callee: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- N2 typed_local_float64: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- N3 assert_float64: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- N4 key_return_int: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- N5 ctor_typed_local_int: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- N6 annotation_unread_function: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P1 pkg_allowlisted_extra: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P2 pkg_include_subdir: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P3 pkg_eval_unused: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P4 pkg_base_show_own_type: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P5 pkg_macro_definition_unused: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P6 pkg_indexed_iterate_piracy: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P7 pkg_getproperty_piracy: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P8 pkg_global_unrelated: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P9 pkg_import_getindex: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- P10 pkg_callable_typeof: s6 UNKNOWN: external call: cons2prim (A6: methods not determined: (c2) a parenthesised definition of cons2prim at src/extra.jl:1) | s4 UNKNOWN: ln of non-monomial: argument of ln_mean
- P11 burgers_allowlisted_extra: s6 VERIFIED:  | s4 VERIFIED: 
- P12 burgers_unqualified_div: s6 VERIFIED:  | s4 VERIFIED: 

