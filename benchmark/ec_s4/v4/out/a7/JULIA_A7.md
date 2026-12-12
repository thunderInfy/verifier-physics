# A7 toys in Julia (real StaticArrays)

Julia and StaticArrays: 1.10.14 StaticArrays 1.9.26. julia_f5.py's driver and label rule, unchanged: include src/ToyPkg.jl, build CompressibleEulerEquations1D(1.4) (InviscidBurgersEquation1D() for Burgers), call flux_toy(u_ll, u_rr, 1, equations) on SVector{3, Float64} states (SVector{1, Float64}) at 24 distinct and 4 equal pairs. Label: EC (both < 1e-10), not EC (either > 1e-06), undecided, or error. Regenerate: `uv run python benchmark/ec_s4/v4/julia_a7.py`.

| toy | entry | rule | expected | Julia | tadmor / consistency or error | as expected |
|---|---|---|---|---|---|---|
| helper_real_typed | D1 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| helper_forward_pair | D2 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| helper_float32_and_real | D3 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| helper_integer_only | D4 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64) | yes |
| helper_forward_most_specific | D5 | A7a | error (StackOverflowError) | error | StackOverflowError: StackOverflowError: | yes |
| callee_svector_int_param | D6 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching cons2prim(::SVector{3, Float64}, ::Main.ToyPkg.CompressibleEulerEquations1D{Float64})  Closest candidates are:   cons2prim(!Matc | yes |
| callee_abstractvector_state | D7 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| callee_abstractvector_tuple_arg | D8 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching unpack3(::Tuple{Float64, Float64, Float64})  Closest candidates are:   unpack3(!Matched::AbstractVector)    @ Main.ToyPkg ~/dev/ | yes |
| key_equations_float64 | D9 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| key_equations_real | D10 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.ToyPkg.CompressibleEulerEquations1D{Float64})  Closest ca | yes |
| key_equations_subtype | D11 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| ctor_outer_real | D12 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| ctor_outer_integer | D13 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching Main.ToyPkg.CompressibleEulerEquations1D(::Float64)  Closest candidates are:   Main.ToyPkg.CompressibleEulerEquations1D(::RealT, | yes |
| callee_two_ordered | D14 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| callee_float_literal_arg | D15 | A7a | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| helper_where_integer | D16 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64) | yes |
| key_equations_real_wrong | D17 | A7a | error (MethodError) | error | MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.ToyPkg.CompressibleEulerEquations1D{Float64})  Closest ca | yes |
| ret_float64_callee | N1 | A7b | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| typed_local_float64 | N2 | A7b | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| assert_float64 | N3 | A7b | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| key_return_int | N4 | A7b | error (InexactError) | error | InexactError: InexactError: Int64(-0.009376498993386051) | yes |
| ctor_typed_local_int | N5 | A7b | error (InexactError) | error | InexactError: InexactError: Int64(2.5000000000000004) | yes |
| annotation_unread_function | N6 | A7b | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_allowlisted_extra | P1 | A7c | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_include_subdir | P2 | A7c | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_eval_unused | P3 | A7c | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_base_show_own_type | P4 | A7c | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_macro_definition_unused | P5 | A7c | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_indexed_iterate_piracy | P6 | A7c | not EC | not EC | 0.42055035602534596 / 1.3744519054280966 | yes |
| pkg_getproperty_piracy | P7 | A7c | not EC | not EC | 0.3902699958197701 / 1.382465338159078 | yes |
| pkg_global_unrelated | P8 | A7c | EC | EC | 9.642225820323191e-17 / 7.746162921495438e-17 | yes |
| pkg_import_getindex | P9 | A7c | not EC | not EC | 0.7321699099528163 / 1.4391908456906235 | yes |
| pkg_callable_typeof | P10 | A7c | not EC | not EC | 0.3774462983516023 / 1.3538749636969076 | yes |
| burgers_allowlisted_extra | P11 | A7c | EC | EC | 1.199506197314547e-16 / 7.265315136015241e-17 | yes |
| burgers_unqualified_div | P12 | A7c | error | error | MethodError: MethodError: no method matching /(::Float64, ::Float64) You may have intended to import Base.:/  Closest candidates are:   /(::Float64, !Matched::Int64)    @ Ma | yes |

35 / 35 Julia labels as the entry expects.

