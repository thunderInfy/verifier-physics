# Reader v4 toys (STEP 1, A5): expected vs got, and every verdict that differs from the frozen reader

v4 = tripwire_v4.py + benchmark/ec_s4/v4/reader; frozen = a3prime/tripwire_a3.py + a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad, the frozen reader). Counted = tripwire then reader; reader = the reader alone on src/. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_v4.py`.

## A5 toys (entry 20261211T030746Z)

| toy | entry | expected | v4 counted | v4 reader | v4 tags | frozen reader | pass |
|---|---|---|---|---|---|---|---|
| nt_construct_field | T1 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| nt_shorthand_construct | T2 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: primitive_state: line 9: named tuple) | yes |
| nt_destructure | T3 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_destructure_reordered | T4 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_positional_destructure | T5 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: assign) | yes |
| nt_field_of_call | T6 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| nt_field_in_helper | T7 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (external call: field prim.p (argument type None)) | yes |
| nt_run14_shape | T8 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: primitive_state: line 11: named tuple) | yes |
| nt_flux_bug | T9 | REFUTED | REFUTED | REFUTED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_name | M1 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple has no field pres) | UNKNOWN (unparsed) | overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_destructure | M2 | UNKNOWN (unparsed) | UNKNOWN (external call: global p) | UNKNOWN (external call) | overload:package-math | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | NO: counted_reason_code, reader_reason_code |
| mut_local_named_like_field | M3 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_shorthand_takes_reassigned_local | M4 | REFUTED | REFUTED | REFUTED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: primitive_state: line 10: named tuple) | yes |
| mut_field_order_by_name | M5 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_order_positional | M6 | REFUTED | REFUTED | REFUTED | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: assign) | yes |
| mut_splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | UNKNOWN (unparsed) | overload:package-math | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| mut_splat_with_field | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | UNKNOWN (unparsed) | overload:package-math | UNKNOWN (unparsed: flux_toy: line 4: named tuple) | yes |
| mut_duplicate_field | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: primitive_state: line 9: named tuple with a repeated field name) | UNKNOWN (unparsed) | overload:package-math | UNKNOWN (unparsed: field access .rho) | yes |
| mut_positional_index | M10 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) | UNKNOWN (unparsed) | overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .v1) | yes |
| mut_returns_namedtuple | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: the method does not return a vector of scalars) | UNKNOWN (unparsed) | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_of_non_namedtuple_local | M12 | UNKNOWN (unparsed) | UNKNOWN (unparsed: field access .gamma) | UNKNOWN (unparsed) | helper:math overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_arith_on_namedtuple | M13 | UNKNOWN (unparsed) | UNKNOWN (unparsed: operator + on these operands) | UNKNOWN (unparsed) | overload:package-math parse:namedtuple | UNKNOWN (unparsed: field access .rho) | yes |
| mut_destructure_non_namedtuple | M14 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple destructuring of a value that is not a NamedTuple) | UNKNOWN (unparsed) | overload:package-math | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |

22 / 23 as expected.

Verdict or reason different from the frozen reader: 23 of 23.

| toy | frozen counted | v4 counted | frozen reader | v4 reader |
|---|---|---|---|---|
| nt_construct_field | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| nt_shorthand_construct | UNKNOWN: unparsed: primitive_state: line 9: named tuple | VERIFIED: None | UNKNOWN: unparsed: primitive_state: line 9: named tuple | VERIFIED: None |
| nt_destructure | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None |
| nt_destructure_reordered | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None |
| nt_positional_destructure | UNKNOWN: unparsed: assign | VERIFIED: None | UNKNOWN: unparsed: assign | VERIFIED: None |
| nt_field_of_call | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| nt_field_in_helper | UNKNOWN: external call: field prim.p (argument type None) | VERIFIED: None | UNKNOWN: external call: field prim.p (argument type None) | VERIFIED: None |
| nt_run14_shape | UNKNOWN: unparsed: primitive_state: line 11: named tuple | VERIFIED: None | UNKNOWN: unparsed: primitive_state: line 11: named tuple | VERIFIED: None |
| nt_flux_bug | UNKNOWN: unparsed: field access .rho | REFUTED: None | UNKNOWN: unparsed: field access .rho | REFUTED: None |
| mut_wrong_field_name | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: named tuple has no field pres | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: named tuple has no field pres |
| mut_wrong_field_destructure | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: external call: global p | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: external call: global p |
| mut_local_named_like_field | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| mut_shorthand_takes_reassigned_local | UNKNOWN: unparsed: primitive_state: line 10: named tuple | REFUTED: None | UNKNOWN: unparsed: primitive_state: line 10: named tuple | REFUTED: None |
| mut_field_order_by_name | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| mut_field_order_positional | UNKNOWN: unparsed: assign | REFUTED: None | UNKNOWN: unparsed: assign | REFUTED: None |
| mut_splat | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: splat | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: splat |
| mut_splat_with_field | UNKNOWN: unparsed: flux_toy: line 4: named tuple | UNKNOWN: unparsed: splat | UNKNOWN: unparsed: flux_toy: line 4: named tuple | UNKNOWN: unparsed: splat |
| mut_duplicate_field | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: primitive_state: line 9: named tuple with a repeated field name | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: primitive_state: line 9: named tuple with a repeated field name |
| mut_positional_index | UNKNOWN: unparsed: field access .v1 | UNKNOWN: unparsed: index out of range or not a vector | UNKNOWN: unparsed: field access .v1 | UNKNOWN: unparsed: index out of range or not a vector |
| mut_returns_namedtuple | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: the method does not return a vector of scalars | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: the method does not return a vector of scalars |
| mut_field_of_non_namedtuple_local | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: field access .gamma | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: field access .gamma |
| mut_arith_on_namedtuple | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: operator + on these operands | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: operator + on these operands |
| mut_destructure_non_namedtuple | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: named tuple destructuring of a value that is not a NamedTuple | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: named tuple destructuring of a value that is not a NamedTuple |

## A3' toys (37; expectations of make_toys.py)

| toy | entry | expected | v4 counted | v4 reader | v4 tags | frozen reader | pass |
|---|---|---|---|---|---|---|---|
| sqrt_nan_intrinsic |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| sqrt_nan_real_only |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| sqrt_off_by_factor |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (1.01 * Base.sqrt(x)) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_plus_epsilon |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (Base.sqrt(x) + 1.0e-14) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_guard_wrong_side |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: `x > zero(x)` is not decided on x >= 0 (sqrt's domain))))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_wrong_intrinsic |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10))) | UNKNOWN (type-specialised dispatch) |  | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10) | yes |
| m2_f32_intrinsic_in_float64_method |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f32 returns Float32; the ccall's return type is Float64)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| m2_return_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the ccall's return type is Float32)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| m2_argument_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 takes (Float64,); the ccall's argument types are (tuple))))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| m2_method_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float32) at src/math.jl:10 not reduced: llvm.sqrt.f64 is Float64 in and out; the method's argument is Float32)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| m2_float32_all_match |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| m2_return_annotation_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the method's return type is Float32)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| lnmean_named_but_arithmetic |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wrong_series_coefficient |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wide_switch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_no_diagonal_branch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_exact_with_diagonal |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| lnmean_promote_forward |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| log_package_forward |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| log_package_wrong_in_helper |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: log at src/math.jl:10 (A3'-1: not accepted (operator overload: log (log(Real) at src/math.jl:10 not reduced: (2 * Base.log(x)) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: log) | yes |
| pref_default_selects_true_sqrt |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| pref_default_selects_wrong_sqrt |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:13 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:13 not reduced: (2 * Base.sqrt(x)) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt) | yes |
| pref_not_static |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:11 (A3'-2: inside @static if at src/math.jl:10 whose condition is not decided statically (_PREFERENCE_SQRT is not a preference constant with a static default))) | UNKNOWN (operator overload) |  | UNKNOWN (operator overload: sqrt (inside @static if not decided: _PREFERENCE_SQRT is not a preference constant with a static default (src/math.jl:10))) | yes |
| c2_pref_bool_default |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| c2_log_intrinsic_in_helper |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| float64_only_with_wrong_generic |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10))) | UNKNOWN (type-specialised dispatch) |  | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10) | yes |
| float64_only_single_method |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| ext_device_override |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| ext_cpu_override_wrong |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12))) | VERIFIED |  | VERIFIED | yes |
| decl_with_methods |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| decl_without_methods |  | UNKNOWN (external call) | UNKNOWN (external call: cons2prim) | UNKNOWN (external call) | overload:package-math | UNKNOWN (external call: cons2prim) | yes |
| struct_nextline_ctor |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| struct_nextline_ctor_wrong |  | REFUTED | REFUTED | REFUTED | helper:math overload:package-math | REFUTED | yes |
| struct_nextline_no_ctor |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| unused_shadow_max |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | VERIFIED | yes |
| used_shadow_max |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | UNKNOWN (operator overload) | overload:package-math | UNKNOWN (operator overload: max) | yes |
| qualified_max_unused |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | UNKNOWN (operator overload) | overload:package-math | UNKNOWN (operator overload: max) | yes |

37 / 37 as expected.

Verdict or reason different from the frozen reader: 0 of 37.

