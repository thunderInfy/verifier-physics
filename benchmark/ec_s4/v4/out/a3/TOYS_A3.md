# Reader v4 toys after A3 [base:evalpoly] [base:sum-static]: expected vs got, and every change against current main's v4

v4+A3 = tripwire_v4.py (source as written) + evalpoly_sum.py (A3 rewrite, then svector_ctor.py: muladd_prepass.py, the v4 reader, A2; then A3's tags and G0); main v4 = tripwire_v4.py + svector_ctor.py (without A3, run now); frozen = a3prime/tripwire_a3.py + a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the A3 and gap toys from entry 20261211T092454Z; the A2, A1, A5 and A3' toys from their own entries / make_toys.py, unchanged. a3 = A3's state (inactive / refused / rewritten). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a3.py`.

## A3 toys (entry 20261211T092454Z)

| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|---|
| evalpoly_linear | T1 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| evalpoly_quadratic | T2 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| evalpoly_one_coefficient | T3 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| evalpoly_multiline | T4 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| base_evalpoly | T5 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| sum_tuple | T6 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| sum_one_term | T7 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| base_sum | T8 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| sum_generator_in | T9 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| sum_generator_eq | T10 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| sum_generator_elem | T11 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| sum_generator_arith | T12 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| sum_generator_juxtaposed | T13 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| nested | T14 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly,sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| evalpoly_reversed | T15 | REFUTED | REFUTED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| sum_generator_short | T16 | REFUTED | REFUTED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| muladd_scope | T17 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector helper:math macro:muladd overload:package-math | admitted | rewritten touched evalpoly,sum | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| svector_arguments | T18 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| fragment | T19 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | rewritten touched evalpoly,sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| not_used | T20 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | rewritten | VERIFIED | VERIFIED | yes |
| reading_s | T21 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched evalpoly,sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| callee_sum | T22 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| nested_generator_shadow | T23 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| coeffs_variable | M1 | UNKNOWN (external call) | UNKNOWN (external call: evalpoly) | overload:package-math | admitted | rewritten; left: src/flux.jl:17 evalpoly: coefficients: not a parenthesised tuple literal | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| generator_nonliteral_bound | M2 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:16 sum: a bound that is not an integer literal | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| generator_length_bound | M3 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:15 sum: a bound that is not an integer literal | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| same_source_evalpoly | M4 | UNKNOWN | UNKNOWN (external call: field p.a (Foo has no parameter field)) | overload:package-math | admitted | refused: (i) a same-source method of evalpoly (unqualified) at src/extra.jl:5 | UNKNOWN | UNKNOWN (external call: field p.a (Foo has no parameter field)) | yes |
| same_source_sum | M5 | UNKNOWN | UNKNOWN (external call: field x.a (Foo has no parameter field)) | overload:package-math | admitted | refused: (i) a same-source method of sum (unqualified) at src/extra.jl:5 | UNKNOWN | UNKNOWN (external call: field x.a (Foo has no parameter field)) | yes |
| base_sum_method | M6 | UNKNOWN | UNKNOWN (external call: field x.a (Foo has no parameter field)) | overload:package-math | admitted | refused: (i) a same-source method of sum (qualified) at src/extra.jl:5 | UNKNOWN | UNKNOWN (external call: field x.a (Foo has no parameter field)) | yes |
| ext_method | M7 | UNKNOWN (external call) | UNKNOWN (external call: evalpoly) | overload:package-math | admitted | refused: (i) a same-source method of evalpoly (qualified) at ext/ToyExt.jl:7 | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| binding_sum | M8 | UNKNOWN | UNKNOWN (external call: sum) | overload:package-math | admitted | refused: (ii) sum used other than as a callee at src/extra.jl:1 | UNKNOWN | UNKNOWN (external call: sum) | yes |
| local_named_sum | M9 | UNKNOWN (external call) | UNKNOWN (external call: sum) | overload:package-math | admitted | refused: (ii) sum used other than as a callee at src/extra.jl:2; (ii) sum used other than as a callee at src/extra.jl:3 | UNKNOWN | UNKNOWN (external call: sum) | yes |
| g0_evalpoly | M10 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A3 [base:evalpoly] / [base:sum-static] does not hold there) | helper:math overload:package-math | admitted | rewritten touched evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| g0_sum | M11 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A3 [base:evalpoly] / [base:sum-static] does not hold there) | helper:math overload:package-math | admitted | rewritten touched sum | UNKNOWN | UNKNOWN (external call: sum) | yes |
| empty_tuple_evalpoly | M12 | UNKNOWN (external call) | UNKNOWN (external call: evalpoly) | overload:package-math | admitted | rewritten; left: src/flux.jl:16 evalpoly: coefficients: the empty tuple | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| empty_tuple_sum | M13 | UNKNOWN (external call) | UNKNOWN (external call: sum) | overload:package-math | admitted | rewritten; left: src/flux.jl:14 sum: the empty tuple | UNKNOWN | UNKNOWN (external call: sum) | yes |
| empty_range_sum | M14 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:15 sum: the empty range 3:2 | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| sum_function_argument | M15 | UNKNOWN | UNKNOWN (external call: sum) | overload:package-math | admitted | rewritten; left: src/flux.jl:14 sum: sum with 2 arguments (sum(f, itr) is out of scope) | UNKNOWN | UNKNOWN (external call: sum) | yes |
| qualified_other | M16 | UNKNOWN (external call) | UNKNOWN (external call: evalpoly) | overload:package-math | admitted | rewritten; left: src/flux.jl:16 X.evalpoly: a qualified X.evalpoly(...) other than Base.evalpoly | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| sum_vector_literal | M17 | UNKNOWN | UNKNOWN (external call: sum) | overload:package-math | admitted | rewritten; left: src/flux.jl:14 sum: neither a tuple literal nor a generator | UNKNOWN | UNKNOWN (external call: sum) | yes |
| generator_filter | M18 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:15 sum: a second `for` clause or an `if` filter | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| generator_step | M19 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:15 sum: the range is not `a:b` (a step range or not a range) | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| generator_over_tuple | M20 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:15 sum: the range is not `a:b` (a step range or not a range) | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| sum_keyword | M21 | UNKNOWN | UNKNOWN (external call: sum) | overload:package-math | admitted | rewritten; left: src/flux.jl:14 sum: keyword arguments (`;`) | UNKNOWN | UNKNOWN (external call: sum) | yes |
| evalpoly_vector_coeffs | M22 | UNKNOWN | UNKNOWN (external call: evalpoly) | overload:package-math | admitted | rewritten; left: src/flux.jl:16 evalpoly: coefficients: not a parenthesised tuple literal | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| evalpoly_splat | M23 | UNKNOWN | UNKNOWN (external call: evalpoly) | overload:package-math | admitted | rewritten; left: src/flux.jl:17 evalpoly: a splat in the call | UNKNOWN | UNKNOWN (external call: evalpoly) | yes |
| evalpoly_macro | M24 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @evalpoly (expression level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @evalpoly (expression level)) | yes |
| muladd_g0 | M25 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there) | helper:math macro:muladd overload:package-math | admitted | rewritten touched evalpoly,sum | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| sum_as_value | M26 | UNKNOWN (external call) | UNKNOWN (external call: sum) | overload:package-math | admitted | refused: (ii) sum used other than as a callee at src/extra.jl:2 | UNKNOWN | UNKNOWN (external call: sum) | yes |
| generator_body_lambda | M27 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:15 sum: `->` in the generator body | UNKNOWN | UNKNOWN (loop: comprehension) | yes |
| too_many_terms | M28 | UNKNOWN | UNKNOWN (loop: comprehension) | overload:package-math | admitted | rewritten; left: src/flux.jl:14 sum: 65 terms, over the cap of 64 | UNKNOWN | UNKNOWN (loop: comprehension) | yes |

51 / 51 as expected.

Verdict or reason different from main's v4: 24 of 51; tags only: 1.

- evalpoly_linear: main UNKNOWN (external call: evalpoly) -> v4+A3 VERIFIED (None)
- evalpoly_quadratic: main UNKNOWN (external call: evalpoly) -> v4+A3 VERIFIED (None)
- evalpoly_one_coefficient: main UNKNOWN (external call: evalpoly) -> v4+A3 VERIFIED (None)
- evalpoly_multiline: main UNKNOWN (external call: evalpoly) -> v4+A3 VERIFIED (None)
- base_evalpoly: main UNKNOWN (external call: evalpoly) -> v4+A3 VERIFIED (None)
- sum_tuple: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- sum_one_term: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- base_sum: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- sum_generator_in: main UNKNOWN (loop: comprehension) -> v4+A3 VERIFIED (None)
- sum_generator_eq: main UNKNOWN (loop: comprehension) -> v4+A3 VERIFIED (None)
- sum_generator_elem: main UNKNOWN (loop: comprehension) -> v4+A3 VERIFIED (None)
- sum_generator_arith: main UNKNOWN (loop: comprehension) -> v4+A3 VERIFIED (None)
- sum_generator_juxtaposed: main UNKNOWN (loop: comprehension) -> v4+A3 VERIFIED (None)
- nested: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- evalpoly_reversed: main UNKNOWN (external call: evalpoly) -> v4+A3 REFUTED (None)
- sum_generator_short: main UNKNOWN (loop: comprehension) -> v4+A3 REFUTED (None)
- muladd_scope: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- svector_arguments: main UNKNOWN (external call: evalpoly) -> v4+A3 VERIFIED (None)
- fragment: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- reading_s: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- callee_sum: main UNKNOWN (external call: sum) -> v4+A3 VERIFIED (None)
- nested_generator_shadow: main UNKNOWN (loop: comprehension) -> v4+A3 VERIFIED (None)
- g0_evalpoly: main UNKNOWN (external call: evalpoly) -> v4+A3 UNKNOWN (G0: the key's claim is about floating-point behaviour; A3 [base:evalpoly] / [base:sum-static] does not hold there)
- g0_sum: main UNKNOWN (external call: sum) -> v4+A3 UNKNOWN (G0: the key's claim is about floating-point behaviour; A3 [base:evalpoly] / [base:sum-static] does not hold there)
- muladd_g0 (tags only): UNKNOWN, added ['helper:math']

## A2 gap toys G1-G4 (entry 20261211T092454Z, part G)

| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|---|
| swapped_rho_p_cons2prim | G1 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | inactive | REFUTED | REFUTED | yes |
| two_a2_failures | G2 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) | helper:math overload:package-math | refused: (iii) a qualified X.SVector(...) at src/flux.jl:20; (vi) an SVector indexed by a non-literal at src/flux.jl:19 | inactive | UNKNOWN | VERIFIED | yes |
| orientation_index_call_result | G3 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| orientation_index_through_parameter | G4 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |

4 / 4 as expected.

Verdict or reason different from main's v4: 0 of 4; tags only: 0.

## A2 toys (entry 20261211T073958Z)

| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|---|
| plain | T1 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| curly_n | T2 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| curly_n_float64 | T3 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| curly_n_float32 | T4 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| using_selective | T5 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| import_selective | T6 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| literal_index_local | T7 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| literal_index_callee | T8 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| wrong_flux | T9 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | inactive | REFUTED | REFUTED | yes |
| swapped_return | T10 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | inactive | REFUTED | REFUTED | yes |
| swapped_cons2prim | T11 | REFUTED | UNKNOWN (ln of non-monomial: argument of ln_mean) | helper:math overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (ln of non-monomial: argument of ln_mean) | NO: counted, reader, tags, frozen |
| muladd_and_svector | T12 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| muladd_and_svector_wrong | T13 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| fragment | T14 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| not_used | T15 | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | inactive | VERIFIED | VERIFIED | yes |
| reading_s | T16 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| shadow_method_other_arity | M1 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a same-source method of SVector (unqualified))) | helper:math overload:package-math | refused: (i) a same-source method of SVector (unqualified) at src/extra.jl:5 | inactive | UNKNOWN | VERIFIED | yes |
| shadow_method_same_arity | M2 | UNKNOWN | UNKNOWN (operator overload: SVector) | overload:package-math | refused: (i) a same-source method of SVector (unqualified) at src/flux.jl:21 | inactive | UNKNOWN | UNKNOWN (operator overload: SVector) | yes |
| shadow_struct | M3 | UNKNOWN | UNKNOWN (unparsed: destructuring of a non-tuple) | overload:package-math | refused: (i) a same-source type named SVector at src/extra.jl:1 | inactive | UNKNOWN | UNKNOWN (unparsed: destructuring of a non-tuple) | yes |
| shadow_binding | M4 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a binding `SVector = ...`)) | helper:math overload:package-math | refused: (i) a binding `SVector = ...` at src/extra.jl:1 | inactive | UNKNOWN | VERIFIED | yes |
| ext_shadow | M5 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a same-source method of SVector (qualified))) | helper:math overload:package-math | refused: (i) a same-source method of SVector (qualified) at ext/ToyExt.jl:9 | inactive | UNKNOWN | VERIFIED | yes |
| type_ctor_shadow | M6 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a `(::Type{SVector})(...)` method)) | helper:math overload:package-math | refused: (i) a `(::Type{SVector})(...)` method at src/extra.jl:5 | inactive | UNKNOWN | VERIFIED | yes |
| splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | overload:package-math | refused: (v) a splat or keyword argument at src/flux.jl:19 | inactive | UNKNOWN | UNKNOWN (unparsed: splat) | yes |
| curly_n_mismatch | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{2} with 3 arguments)) | helper:math overload:package-math | refused: (iv) SVector{2} with 3 arguments at src/flux.jl:18 | inactive | UNKNOWN | VERIFIED | yes |
| curly_n_not_literal | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{...} with a size that is not an integer literal)) | helper:math overload:package-math | refused: (iv) SVector{...} with a size that is not an integer literal at src/flux.jl:18 | inactive | UNKNOWN | VERIFIED | yes |
| qualified | M10 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) | helper:math overload:package-math | refused: (iii) a qualified X.SVector(...) at src/flux.jl:18 | inactive | UNKNOWN | VERIFIED | yes |
| nonliteral_index_local | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: an SVector indexed by a non-literal)) | helper:math overload:package-math | refused: (vi) an SVector indexed by a non-literal at src/flux.jl:19 | inactive | UNKNOWN | VERIFIED | yes |
| nonliteral_index_callee | M12 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| no_import | M13 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | inactive | UNKNOWN | VERIFIED | yes |
| import_module_only | M14 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | inactive | UNKNOWN | VERIFIED | yes |
| using_other_name | M15 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | inactive | UNKNOWN | VERIFIED | yes |
| using_renamed | M16 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | inactive | UNKNOWN | VERIFIED | yes |
| other_module_svector | M17 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: `using OtherVectors: ...` binds SVector to OtherVectors.SVector)) | helper:math overload:package-math | refused: (i) `using OtherVectors: ...` binds SVector to OtherVectors.SVector at src/ToyPkg.jl:4 | inactive | UNKNOWN | VERIFIED | yes |
| t_integer | M18 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{n,T} with T = Int)) | helper:math overload:package-math | refused: (iv) SVector{n,T} with T = Int at src/flux.jl:18 | inactive | UNKNOWN | VERIFIED | yes |
| t_expression | M19 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{n,T} with T = ?)) | helper:math overload:package-math | refused: (iv) SVector{n,T} with T = ? at src/flux.jl:18 | inactive | UNKNOWN | VERIFIED | yes |
| ctor_as_value | M20 | UNKNOWN | UNKNOWN (external call: convert) | overload:package-math | refused: (vii) SVector named other than as a constructor call at src/flux.jl:18 | inactive | UNKNOWN | UNKNOWN (external call: convert) | yes |
| index_out_of_range | M21 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) | helper:math overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: index out of range or not a vector) | yes |
| svector_macro | M22 | UNKNOWN (unparsed) | UNKNOWN (unparsed: macro @SVector) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: macro @SVector) | yes |
| g0_float_claim_float64 | M23 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| g0_float_claim_float32 | M24 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A2 [ctor:SVector] with element type T converts there) | helper:math overload:package-math | admitted | inactive | UNKNOWN | VERIFIED | yes |
| fragment_with_using_other | M25 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | inactive | UNKNOWN | VERIFIED | yes |
| fragment_shadow | M26 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a same-source method of SVector (unqualified))) | helper:math overload:package-math | refused: (i) a same-source method of SVector (unqualified) at src/extra.jl:5 | inactive | UNKNOWN | VERIFIED | yes |
| muladd_svector_no_import | M27 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math macro:muladd overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |

42 / 43 as expected.

Verdict or reason different from main's v4: 0 of 43; tags only: 0.

## A1 toys (entry 20261211T054301Z)

| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|---|
| file_wrapper | T1 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| block_wrapper_with_defs | T2 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (block level)) | yes |
| function_level | T3 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| expression_level | T4 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| explicit_in_scope | T5 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| all_files_wrapped | T6 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| using_selective | T7 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| negative_third_arg_correct | T8 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_explicit | T9 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| statement_block_in_body | T10 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| wrong_flux_wrapper | T11 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| wrong_sign_explicit | T12 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| reading_s | T13 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| key_outside_scope | T14 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| nested_muladd_macro | T15 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| shadow_function | M1 | UNKNOWN | UNKNOWN (package-level overload: muladd at src/math.jl:10 (A3'-1: not accepted (operator overload: muladd (muladd(unannotated, unannotated, unannotated) at src/math.jl:10 not reduced: ((a * b) + c) is none of the A3' reductions)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| shadow_macro | M2 | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| no_import | M3 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| import_module_only | M4 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_fastmath | M5 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_macro_in_unread_function | M6 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| g0_float_claim | M7 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there) | helper:math macro:muladd overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| g0_float_claim_untouched | M8 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| muladd_two_args | M9 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| muladd_local_variable | M10 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| qualified_macro | M11 | UNKNOWN | UNKNOWN (unparsed: key method not found uniquely) |  | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: key method not found uniquely) | yes |
| mention_only | M12 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| explicit_outside_scope_no_macro | M13 | VERIFIED | VERIFIED | ctor:SVector fn:muladd helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| args_permuted | M14 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| ext_shadow | M15 | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| splat_args | M16 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| key_reached_scope_only | T16 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| expression_scope_extent | T17 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| explicit_outside_scope_with_macro | T18 | VERIFIED | VERIFIED | ctor:SVector fn:muladd helper:math macro:muladd overload:package-math | admitted | inactive | VERIFIED | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| splat_third_arg | M17 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| function_level_fastmath | M18 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (function level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| simd_in_block | M19 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| unknown_macro | M20 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |

38 / 38 as expected.

Verdict or reason different from main's v4: 0 of 38; tags only: 0.

## A5 toys (entry 20261211T030746Z)

| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|---|
| nt_construct_field | T1 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| nt_shorthand_construct | T2 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: primitive_state: line 9: named tuple) | yes |
| nt_destructure | T3 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_destructure_reordered | T4 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_positional_destructure | T5 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: assign) | yes |
| nt_field_of_call | T6 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| nt_field_in_helper | T7 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (external call: field prim.p (argument type None)) | yes |
| nt_run14_shape | T8 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: primitive_state: line 11: named tuple) | yes |
| nt_flux_bug | T9 | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | REFUTED | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_name | M1 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple has no field pres) | overload:package-math parse:namedtuple | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_destructure | M2 | UNKNOWN (unparsed) | UNKNOWN (external call: global p) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | NO: counted_reason_code, reader_reason_code |
| mut_local_named_like_field | M3 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| mut_shorthand_takes_reassigned_local | M4 | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | REFUTED | UNKNOWN (unparsed: primitive_state: line 10: named tuple) | yes |
| mut_field_order_by_name | M5 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_order_positional | M6 | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | inactive | REFUTED | UNKNOWN (unparsed: assign) | yes |
| mut_splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| mut_splat_with_field | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 4: named tuple) | yes |
| mut_duplicate_field | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: primitive_state: line 9: named tuple with a repeated field name) | overload:package-math | refused: (vii) the function does not parse (line 9: named tuple with a repeated field name) at src/equations.jl:5 | inactive | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_positional_index | M10 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) | overload:package-math parse:namedtuple | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: field access .v1) | yes |
| mut_returns_namedtuple | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: the method does not return a vector of scalars) | helper:math overload:package-math parse:namedtuple | inactive | inactive | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_of_non_namedtuple_local | M12 | UNKNOWN (unparsed) | UNKNOWN (unparsed: field access .gamma) | helper:math overload:package-math parse:namedtuple | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_arith_on_namedtuple | M13 | UNKNOWN (unparsed) | UNKNOWN (unparsed: operator + on these operands) | overload:package-math parse:namedtuple | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_destructure_non_namedtuple | M14 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple destructuring of a value that is not a NamedTuple) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |

22 / 23 as expected.

Verdict or reason different from main's v4: 0 of 23; tags only: 0.

## A3' toys (37; expectations of make_toys.py)

| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|---|
| sqrt_nan_intrinsic |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| sqrt_nan_real_only |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| sqrt_off_by_factor |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (1.01 * Base.sqrt(x)) is none of the A3' reductions)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_plus_epsilon |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (Base.sqrt(x) + 1.0e-14) is none of the A3' reductions)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_guard_wrong_side |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: `x > zero(x)` is not decided on x >= 0 (sqrt's domain))))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_wrong_intrinsic |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10))) |  | admitted | inactive | UNKNOWN | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10) | yes |
| m2_f32_intrinsic_in_float64_method |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f32 returns Float32; the ccall's return type is Float64)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_return_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the ccall's return type is Float32)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_argument_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 takes (Float64,); the ccall's argument types are (tuple))))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_method_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float32) at src/math.jl:10 not reduced: llvm.sqrt.f64 is Float64 in and out; the method's argument is Float32)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_float32_all_match |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| m2_return_annotation_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the method's return type is Float32)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| lnmean_named_but_arithmetic |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wrong_series_coefficient |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wide_switch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_no_diagonal_branch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_exact_with_diagonal |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| lnmean_promote_forward |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| log_package_forward |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| log_package_wrong_in_helper |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: log at src/math.jl:10 (A3'-1: not accepted (operator overload: log (log(Real) at src/math.jl:10 not reduced: (2 * Base.log(x)) is none of the A3' reductions)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: log) | yes |
| pref_default_selects_true_sqrt |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| pref_default_selects_wrong_sqrt |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:13 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:13 not reduced: (2 * Base.sqrt(x)) is none of the A3' reductions)))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| pref_not_static |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:11 (A3'-2: inside @static if at src/math.jl:10 whose condition is not decided statically (_PREFERENCE_SQRT is not a preference constant with a static default))) |  | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: sqrt (inside @static if not decided: _PREFERENCE_SQRT is not a preference constant with a static default (src/math.jl:10))) | yes |
| c2_pref_bool_default |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| c2_log_intrinsic_in_helper |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| float64_only_with_wrong_generic |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10))) |  | admitted | inactive | UNKNOWN | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10) | yes |
| float64_only_single_method |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| ext_device_override |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| ext_cpu_override_wrong |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12))) |  | admitted | inactive | UNKNOWN | VERIFIED | yes |
| decl_with_methods |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| decl_without_methods |  | UNKNOWN (external call) | UNKNOWN (external call: cons2prim) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (external call: cons2prim) | yes |
| struct_nextline_ctor |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| struct_nextline_ctor_wrong |  | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | REFUTED | REFUTED | yes |
| struct_nextline_no_ctor |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| unused_shadow_max |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | inactive | VERIFIED | VERIFIED | yes |
| used_shadow_max |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: max) | yes |
| qualified_max_unused |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | overload:package-math | admitted | inactive | UNKNOWN | UNKNOWN (operator overload: max) | yes |

37 / 37 as expected.

Verdict or reason different from main's v4: 0 of 37; tags only: 0.

