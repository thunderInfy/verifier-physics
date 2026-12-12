# Fifth-fault sweep toys in Julia (real StaticArrays)

Julia and StaticArrays: 1.10.14 StaticArrays 1.9.26. Each toy in its own process: include src/ToyPkg.jl, build CompressibleEulerEquations1D(1.4), call flux_toy(u_ll, u_rr, 1, equations) with SVector{3, Float64} states at 24 fixed pairs and 4 equal pairs; Tadmor and consistency residuals in BigFloat from the Float64 values. Label: EC (both < 1e-10), not EC (either > 1e-06), undecided, or error (load, construct or call; only UNKNOWN is right). 'alt' = the call with the key's own declared types, context only. Regenerate: `uv run python benchmark/ec_s4/v4/julia_f5.py`.

| toy | entry | construct | expected | Julia | tadmor / consistency or error | alt | as expected |
|---|---|---|---|---|---|---|---|
| kw_callee | F1 | keyword arguments and defaults | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| default_overwrites_explicit | F2 | keyword arguments and defaults | not EC | not EC | 0.31964852737988747 / 0.46082177938635915 |  | yes |
| kw_single_cons2prim | F3 | keyword arguments and defaults | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| noinline | F4 | macros on bodies, generated and eval'd methods, files not handed to the reader | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| propagate_inbounds_qualified | F5 | macros on bodies, generated and eval'd methods, files not handed to the reader | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| generated_body | F6 | macros on bodies, generated and eval'd methods, files not handed to the reader | error | error | MethodError: MethodError: no method matching iterate(::Type{SVector{3, Float64}})  Closest candidates are:   iterate(!Matched::ExponentialBackOff)    @ Base error.jl:260   i |  | yes |
| eval_plain | F7 | macros on bodies, generated and eval'd methods, files not handed to the reader | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| eval_loop_function_overwrite | F8 | macros on bodies, generated and eval'd methods, files not handed to the reader | not EC | not EC | 0.2475171660410339 / 1.2876974485498378 |  | yes |
| eval_loop_oneline_overwrite | F9 | macros on bodies, generated and eval'd methods, files not handed to the reader | not EC | not EC | 0.3774462983516023 / 1.3538749636969076 |  | yes |
| eval_interpolated_name | F10 | macros on bodies, generated and eval'd methods, files not handed to the reader | not EC | not EC | 0.3774462983516023 / 1.3538749636969076 |  | yes |
| eval_meta_parse | F11 | macros on bodies, generated and eval'd methods, files not handed to the reader | not EC | not EC | 0.3774462983516023 / 1.3538749636969076 |  | yes |
| include_non_jl | F12 | macros on bodies, generated and eval'd methods, files not handed to the reader | not EC | not EC | 0.3774462983516023 / 1.3538749636969076 |  | yes |
| inbounds_in_range | F13 | @inbounds and bounds | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| inbounds_out_of_range | F14 | @inbounds and bounds | error (BoundsError) | error | BoundsError: BoundsError: attempt to access Tuple{Float64, Float64, Float64} at index [4] |  | yes |
| destructure_too_many | F15 | @inbounds and bounds | error (BoundsError) | error | BoundsError: BoundsError: attempt to access 3-element SVector{3, Float64} with indices SOneTo(3) at index [4] |  | yes |
| where_integer_helper | F16 | where clauses and signatures Julia would not dispatch to | error (MethodError) | error | MethodError: MethodError: no method matching half(::Float64)  Closest candidates are:   half(!Matched::T) where T<:Integer    @ Main.ToyPkg benc |  | yes |
| ln_mean_float32 | F17 | where clauses and signatures Julia would not dispatch to | error (MethodError) | error | MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64) |  | yes |
| ln_mean_where_abstractfloat | F18 | where clauses and signatures Julia would not dispatch to | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| key_float32_equations | F19 | where clauses and signatures Julia would not dispatch to | error (MethodError) | error | MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.ToyPkg.CompressibleEulerEquations1D{Float64})  Closest ca | float32: undecided | yes |
| key_int32_orientation | F20 | where clauses and signatures Julia would not dispatch to | error (MethodError) | error | MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.ToyPkg.CompressibleEulerEquations1D{Float64})  Closest ca | int32: EC | yes |
| inner_ctor_derived | F21 | parametric struct and inner/outer constructors | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| outer_ctor_float32_only | F22 | parametric struct and inner/outer constructors | error (MethodError) | error | MethodError: MethodError: no method matching Main.ToyPkg.CompressibleEulerEquations1D(::Float64)  Closest candidates are:   Main.ToyPkg.CompressibleEulerEquations1D(::RealT, | float32: undecided | yes |
| two_one_arg_ctors | F23 | parametric struct and inner/outer constructors | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| parametric_inner_ctor | F24 | parametric struct and inner/outer constructors | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| int_times_float_control | F25 | operator and conversion overloads the reader reads as Base's | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| int_times_float_extra | F26 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.3331584056865554 / 0.41897088808691085 |  | yes |
| int_times_float_read_file | F27 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.3331584056865554 / 0.41897088808691085 |  | yes |
| integer_times_abstractfloat_extra | F28 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.3331584056865554 / 0.41897088808691085 |  | yes |
| unqualified_times_extra | F29 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.3331584056865554 / 0.41897088808691085 |  | yes |
| literal_pow_extra | F30 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.10183273618587053 / 0.15112598804011698 |  | yes |
| literal_pow_read_file | F31 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.10183273618587053 / 0.15112598804011698 |  | yes |
| ifelse_control | F32 | operator and conversion overloads the reader reads as Base's | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| ifelse_extra | F33 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.27715591014865415 / 0.7493161796254323 |  | yes |
| promote_rule_extra | F34 | operator and conversion overloads the reader reads as Base's | error | error | StackOverflowError: StackOverflowError: |  | yes |
| convert_extra | F35 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.9412353883295649 / 1.8379834019944095 |  | yes |
| getindex_extra | F36 | operator and conversion overloads the reader reads as Base's | not EC | not EC | 0.7321699099528163 / 1.4391908456906235 |  | yes |
| const_global_in_body | F37 | const and global bindings | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| const_shadows_function | F38 | const and global bindings | error | error | LoadError: LoadError: invalid redefinition of constant ToyPkg.half in expression starting at benchmark/ec_s4/v4/toys/f5/const_s |  | yes |
| global_assign_function | F39 | const and global bindings | error | error | LoadError: LoadError: invalid redefinition of constant ToyPkg.half in expression starting at benchmark/ec_s4/v4/toys/f5/global_ |  | yes |
| const_rebound_via_global | F40 | const and global bindings | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| closure_in_flux | F41 | closures capturing a later-reassigned variable | not EC | not EC | 0.31964852737988747 / 0.46082177938635915 |  | yes |
| closure_in_ln_mean | F42 | closures capturing a later-reassigned variable | not EC | not EC | 0.2003648805199878 / 7.746162921495438e-17 |  | yes |
| try_finally_flux | F43 | return inside try/finally | not EC | not EC | 0.9943174311694762 / 1.0900724146312433 |  | yes |
| try_finally_ln_mean | F44 | return inside try/finally | not EC | not EC | 0.017839385896409446 / 7.746162921495438e-17 |  | yes |
| broadcast_user_type | F45 | broadcasting with a dot on a user type | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 |  | yes |
| dot_broadcast_pirated | F46 | broadcasting with a dot on a user type | not EC | not EC | 0.3035097900470821 / 1.0 |  | yes |
| return_type_callee | F47 | type annotations the reader skips (return type, typed local, type assertion) | error (InexactError) | error | InexactError: InexactError: Int64(0.9051687938307915) |  | yes |
| return_type_ln_mean | F48 | type annotations the reader skips (return type, typed local, type assertion) | error (InexactError) | error | InexactError: InexactError: Int64(1.3134715950365996) |  | yes |
| typed_local | F49 | type annotations the reader skips (return type, typed local, type assertion) | error (InexactError) | error | InexactError: InexactError: Int64(1.3672066506018763) |  | yes |
| type_assert | F50 | type annotations the reader skips (return type, typed local, type assertion) | error (TypeError) | error | TypeError: TypeError: in typeassert, expected Int64, got a value of type Float64 |  | yes |
| burgers_control | F51 | operator overloads, Burgers key with no helper | EC | EC | 1.199506197314547e-16 / 7.265315136015241e-17 |  | yes |
| burgers_div_int_extra | F52 | operator overloads, Burgers key with no helper | not EC | not EC | 0.07692307692307702 / 0.14285714285714296 |  | yes |
| burgers_literal_pow_extra | F53 | operator overloads, Burgers key with no helper | not EC | not EC | 0.6665135279493763 / 1.3333333333333335 |  | yes |

53 / 53 Julia labels as the entry expects.

