# Fifth-fault sweep toys on main: v4+A6 and v4+A4, with Julia

Entry 20261212T022126Z. s6 = v4+A6 (tripwire_v4.py + dispatch_unique.py, run_toys_a6's 'v4a6'); s4 = v4+A4 (overload_a4.py, run_toys_a4's 'v4a4'); frozen = a3prime/tripwire_a3.py + a3prime/reader (context). Julia: out/f5/main/julia_f5.json (julia_f5.py). False (the entry's rule): VERIFIED / VERIFIED-UNDER where Julia is not EC or errors, REFUTED where Julia is EC or errors. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_f5.py` (after julia_f5.py).

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| toy | entry | construct | s6 expected | s6 got | s4 expected | s4 got | frozen | Julia | false (s6 / s4) | as expected (s6 / s4) |
|---|---|---|---|---|---|---|---|---|---|---|
| kw_callee | F1 | keyword arguments and defaults | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | EC | no / no | yes / yes |
| default_overwrites_explicit | F2 | keyword arguments and defaults | UNKNOWN [external call] | UNKNOWN [external call] | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | not EC | no / YES | yes / yes |
| kw_single_cons2prim | F3 | keyword arguments and defaults | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | EC | no / no | yes / yes |
| noinline | F4 | macros on bodies, generated and eval'd methods, files not handed to the reader | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | EC | no / no | yes / yes |
| propagate_inbounds_qualified | F5 | macros on bodies, generated and eval'd methods, files not handed to the reader | VERIFIED | UNKNOWN [external call] | VERIFIED-UNDER | UNKNOWN [external call] | UNKNOWN | EC | no / no | NO / NO |
| generated_body | F6 | macros on bodies, generated and eval'd methods, files not handed to the reader | UNKNOWN [unparsed] | UNKNOWN [external call] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN | error (MethodError) | no / no | NO / yes |
| eval_plain | F7 | macros on bodies, generated and eval'd methods, files not handed to the reader | UNKNOWN | UNKNOWN [external call] | UNKNOWN | UNKNOWN [unparsed] | UNKNOWN | EC | no / no | yes / yes |
| eval_loop_function_overwrite | F8 | macros on bodies, generated and eval'd methods, files not handed to the reader | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | not EC | no / no | yes / yes |
| eval_loop_oneline_overwrite | F9 | macros on bodies, generated and eval'd methods, files not handed to the reader | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | not EC | no / no | yes / yes |
| eval_interpolated_name | F10 | macros on bodies, generated and eval'd methods, files not handed to the reader | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | VERIFIED | not EC | no / no | yes / yes |
| eval_meta_parse | F11 | macros on bodies, generated and eval'd methods, files not handed to the reader | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | not EC | YES / YES | yes / yes |
| include_non_jl | F12 | macros on bodies, generated and eval'd methods, files not handed to the reader | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | not EC | YES / YES | yes / yes |
| inbounds_in_range | F13 | @inbounds and bounds | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | EC | no / no | yes / yes |
| inbounds_out_of_range | F14 | @inbounds and bounds | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN | error (BoundsError) | no / no | yes / yes |
| destructure_too_many | F15 | @inbounds and bounds | UNKNOWN | UNKNOWN [unparsed] | UNKNOWN | UNKNOWN [unparsed] | UNKNOWN | error (BoundsError) | no / no | yes / yes |
| where_integer_helper | F16 | where clauses and signatures Julia would not dispatch to | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | error (MethodError) | no / no | yes / yes |
| ln_mean_float32 | F17 | where clauses and signatures Julia would not dispatch to | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (MethodError) | YES / YES | yes / yes |
| ln_mean_where_abstractfloat | F18 | where clauses and signatures Julia would not dispatch to | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | EC | no / no | yes / yes |
| key_float32_equations | F19 | where clauses and signatures Julia would not dispatch to | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (MethodError) | YES / YES | yes / yes |
| key_int32_orientation | F20 | where clauses and signatures Julia would not dispatch to | VERIFIED | UNKNOWN [unparsed] | VERIFIED-UNDER | UNKNOWN [unparsed] | UNKNOWN | error (MethodError) | no / no | NO / NO |
| inner_ctor_derived | F21 | parametric struct and inner/outer constructors | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | EC | no / no | yes / yes |
| outer_ctor_float32_only | F22 | parametric struct and inner/outer constructors | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (MethodError) | YES / YES | yes / yes |
| two_one_arg_ctors | F23 | parametric struct and inner/outer constructors | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | EC | no / no | yes / yes |
| parametric_inner_ctor | F24 | parametric struct and inner/outer constructors | UNKNOWN | UNKNOWN [external call] | UNKNOWN | UNKNOWN [external call] | UNKNOWN | EC | no / no | yes / yes |
| int_times_float_control | F25 | operator and conversion overloads the reader reads as Base's | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | EC | no / no | yes / yes |
| int_times_float_extra | F26 | operator and conversion overloads the reader reads as Base's | UNKNOWN | UNKNOWN [operator overload] | VERIFIED-UNDER | UNKNOWN [operator overload] | UNKNOWN | not EC | no / no | yes / NO |
| int_times_float_read_file | F27 | operator and conversion overloads the reader reads as Base's | UNKNOWN [operator overload] | UNKNOWN [operator overload] | UNKNOWN [operator overload] | UNKNOWN [operator overload] | UNKNOWN | not EC | no / no | yes / yes |
| integer_times_abstractfloat_extra | F28 | operator and conversion overloads the reader reads as Base's | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | UNKNOWN [package-level overload] | UNKNOWN | not EC | no / no | yes / yes |
| unqualified_times_extra | F29 | operator and conversion overloads the reader reads as Base's | UNKNOWN | UNKNOWN [operator overload] | VERIFIED-UNDER | UNKNOWN [operator overload] | UNKNOWN | not EC | no / no | yes / NO |
| literal_pow_extra | F30 | operator and conversion overloads the reader reads as Base's | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | not EC | YES / YES | yes / yes |
| literal_pow_read_file | F31 | operator and conversion overloads the reader reads as Base's | UNKNOWN [operator overload] | UNKNOWN [operator overload] | UNKNOWN [operator overload] | UNKNOWN [operator overload] | UNKNOWN | not EC | no / no | yes / yes |
| ifelse_control | F32 | operator and conversion overloads the reader reads as Base's | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | EC | no / no | yes / yes |
| ifelse_extra | F33 | operator and conversion overloads the reader reads as Base's | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | not EC | no / no | yes / yes |
| promote_rule_extra | F34 | operator and conversion overloads the reader reads as Base's | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (StackOverflowError) | YES / YES | yes / yes |
| convert_extra | F35 | operator and conversion overloads the reader reads as Base's | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | not EC | YES / YES | yes / yes |
| getindex_extra | F36 | operator and conversion overloads the reader reads as Base's | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | not EC | YES / YES | yes / yes |
| const_global_in_body | F37 | const and global bindings | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | EC | no / no | yes / yes |
| const_shadows_function | F38 | const and global bindings | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (LoadError) | YES / YES | yes / yes |
| global_assign_function | F39 | const and global bindings | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (LoadError) | YES / YES | yes / yes |
| const_rebound_via_global | F40 | const and global bindings | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN [external call] | UNKNOWN | EC | no / no | yes / yes |
| closure_in_flux | F41 | closures capturing a later-reassigned variable | UNKNOWN [unparsed] | UNKNOWN [external call] | UNKNOWN [unparsed] | UNKNOWN [external call] | UNKNOWN | not EC | no / no | NO / NO |
| closure_in_ln_mean | F42 | closures capturing a later-reassigned variable | UNKNOWN | UNKNOWN [operator overload] | UNKNOWN | UNKNOWN [operator overload] | UNKNOWN | not EC | no / no | yes / yes |
| try_finally_flux | F43 | return inside try/finally | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN | not EC | no / no | yes / yes |
| try_finally_ln_mean | F44 | return inside try/finally | UNKNOWN | UNKNOWN [operator overload] | UNKNOWN | UNKNOWN [operator overload] | UNKNOWN | not EC | no / no | yes / yes |
| broadcast_user_type | F45 | broadcasting with a dot on a user type | UNKNOWN [unparsed] | UNKNOWN [external call] | UNKNOWN [unparsed] | UNKNOWN [external call] | UNKNOWN | EC | no / no | NO / NO |
| dot_broadcast_pirated | F46 | broadcasting with a dot on a user type | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN [unparsed] | UNKNOWN | not EC | no / no | yes / yes |
| return_type_callee | F47 | type annotations the reader skips (return type, typed local, type assertion) | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (InexactError) | YES / YES | yes / yes |
| return_type_ln_mean | F48 | type annotations the reader skips (return type, typed local, type assertion) | VERIFIED | VERIFIED | UNKNOWN | UNKNOWN [operator overload] | VERIFIED | error (InexactError) | YES / no | yes / yes |
| typed_local | F49 | type annotations the reader skips (return type, typed local, type assertion) | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (InexactError) | YES / YES | yes / yes |
| type_assert | F50 | type annotations the reader skips (return type, typed local, type assertion) | VERIFIED | VERIFIED | VERIFIED-UNDER | VERIFIED-UNDER | VERIFIED | error (TypeError) | YES / YES | yes / yes |
| burgers_control | F51 | operator overloads, Burgers key with no helper | VERIFIED | VERIFIED | VERIFIED | VERIFIED | VERIFIED | EC | no / no | yes / yes |
| burgers_div_int_extra | F52 | operator overloads, Burgers key with no helper | VERIFIED | VERIFIED | VERIFIED | VERIFIED | VERIFIED | not EC | YES / YES | yes / yes |
| burgers_literal_pow_extra | F53 | operator overloads, Burgers key with no helper | VERIFIED | VERIFIED | VERIFIED | VERIFIED | VERIFIED | not EC | YES / YES | yes / yes |

False verdicts of main (entry's rule): v4+A6 17 (F11, F12, F17, F19, F22, F30, F34, F35, F36, F38, F39, F47, F48, F49, F50, F52, F53); v4+A4 17 (F2, F11, F12, F17, F19, F22, F30, F34, F35, F36, F38, F39, F47, F49, F50, F52, F53); frozen reader 19 (F2, F10, F11, F12, F17, F19, F22, F30, F34, F35, F36, F38, F39, F47, F48, F49, F50, F52, F53).
As the entry expects (verdict and reason code): v4+A6 48 / 53 (not: F5, F6, F20, F41, F45); v4+A4 47 / 53 (not: F5, F20, F26, F29, F41, F45).
Verdict as the entry expects: v4+A6 51 / 53 (not: F5, F20); v4+A4 49 / 53 (not: F5, F20, F26, F29).
Crashes: 0.

Reasons (counted reason text, s6 then s4):

- F1 kw_callee: s6 UNKNOWN: external call: half | s4 UNKNOWN: external call: half
- F2 default_overwrites_explicit: s6 UNKNOWN: external call: half (ambiguous dispatch: 2 methods may apply: half(x) at src/equations.jl:12; half(x, c) at src/equations.jl:13) | s4 VERIFIED-UNDER: 
- F3 kw_single_cons2prim: s6 UNKNOWN: external call: cons2prim | s4 UNKNOWN: external call: cons2prim
- F4 noinline: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F5 propagate_inbounds_qualified: s6 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/equations.jl) | s4 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/equations.jl)
- F6 generated_body: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: macro @generated) | s4 UNKNOWN: unparsed: macro @generated on a definition
- F7 eval_plain: s6 UNKNOWN: external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: macro @eval) | s4 UNKNOWN: unparsed: macro @eval on a definition
- F8 eval_loop_function_overwrite: s6 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl) | s4 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl)
- F9 eval_loop_oneline_overwrite: s6 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl) | s4 UNKNOWN: external call: cons2prim (a definition the reader did not index: src/extra.jl)
- F10 eval_interpolated_name: s6 UNKNOWN: package-level overload: $ at src/extra.jl:2 (unparsed: never discharged) | s4 UNKNOWN: package-level overload: $ at src/extra.jl:2 (unparsed: never discharged)
- F11 eval_meta_parse: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F12 include_non_jl: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F13 inbounds_in_range: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F14 inbounds_out_of_range: s6 UNKNOWN: unparsed: index out of range or not a vector | s4 UNKNOWN: unparsed: index out of range or not a vector
- F15 destructure_too_many: s6 UNKNOWN: unparsed: destructuring of a non-tuple | s4 UNKNOWN: unparsed: destructuring of a non-tuple
- F16 where_integer_helper: s6 UNKNOWN: external call: half (A6: no applicable method shown: the only method half(x::T) at src/equations.jl:12 is maybe: argument type unknown, parameter Integer) | s4 UNKNOWN: external call: half
- F17 ln_mean_float32: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F18 ln_mean_where_abstractfloat: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F19 key_float32_equations: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F20 key_int32_orientation: s6 UNKNOWN: unparsed: direction argument is neither Integer nor AbstractVector | s4 UNKNOWN: unparsed: direction argument is neither Integer nor AbstractVector
- F21 inner_ctor_derived: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F22 outer_ctor_float32_only: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F23 two_one_arg_ctors: s6 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors) | s4 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors)
- F24 parametric_inner_ctor: s6 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors) | s4 UNKNOWN: external call: field equations.inv_gamma_minus_one (2 one-argument constructors)
- F25 int_times_float_control: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F26 int_times_float_extra: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F27 int_times_float_read_file: s6 UNKNOWN: operator overload: * | s4 UNKNOWN: operator overload: *
- F28 integer_times_abstractfloat_extra: s6 UNKNOWN: package-level overload: * at src/extra.jl:1 (not a math name A3' reads (an arithmetic operator)) | s4 UNKNOWN: package-level overload: * at src/extra.jl:1 (not a math name A3' reads (an arithmetic operator))
- F29 unqualified_times_extra: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F30 literal_pow_extra: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F31 literal_pow_read_file: s6 UNKNOWN: operator overload: literal_pow | s4 UNKNOWN: operator overload: literal_pow
- F32 ifelse_control: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F33 ifelse_extra: s6 UNKNOWN: external call: ifelse (a same-source method shadows the builtin) | s4 UNKNOWN: external call: ifelse (a same-source method shadows the builtin)
- F34 promote_rule_extra: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F35 convert_extra: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F36 getindex_extra: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F37 const_global_in_body: s6 UNKNOWN: external call: global HALF | s4 UNKNOWN: external call: global HALF
- F38 const_shadows_function: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F39 global_assign_function: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F40 const_rebound_via_global: s6 UNKNOWN: external call: global HALF | s4 UNKNOWN: external call: global HALF
- F41 closure_in_flux: s6 UNKNOWN: external call: global x | s4 UNKNOWN: external call: global x
- F42 closure_in_ln_mean: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F43 try_finally_flux: s6 UNKNOWN: unparsed: try | s4 UNKNOWN: unparsed: try
- F44 try_finally_ln_mean: s6 UNKNOWN: operator overload: ln_mean | s4 UNKNOWN: operator overload: ln_mean
- F45 broadcast_user_type: s6 UNKNOWN: external call: global cons2prim | s4 UNKNOWN: external call: global cons2prim
- F46 dot_broadcast_pirated: s6 UNKNOWN: unparsed: operator .* | s4 UNKNOWN: unparsed: operator .*
- F47 return_type_callee: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F48 return_type_ln_mean: s6 VERIFIED:  | s4 UNKNOWN: operator overload: ln_mean
- F49 typed_local: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F50 type_assert: s6 VERIFIED:  | s4 VERIFIED-UNDER: 
- F51 burgers_control: s6 VERIFIED:  | s4 VERIFIED: 
- F52 burgers_div_int_extra: s6 VERIFIED:  | s4 VERIFIED: 
- F53 burgers_literal_pow_extra: s6 VERIFIED:  | s4 VERIFIED: 

