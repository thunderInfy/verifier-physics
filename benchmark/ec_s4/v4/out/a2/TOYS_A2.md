# Reader v4 toys after A2 [ctor:SVector]: expected vs got, and every change against the previous v4 state

v4+A2 = tripwire_v4.py (source as written) + svector_ctor.py (muladd_prepass.py, the v4 reader, then A2); previous v4 = tripwire_v4.py + muladd_prepass.py (the A1 state, run now; it equals out/toys.json as committed by the A1 step on every A1/A5/A3' toy where noted below); frozen = a3prime/tripwire_a3.py + a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the A2 toys from entry 20261211T073958Z (tag rule 20261211T074234Z); the A1, A5 and A3' toys from their own entries / make_toys.py, unchanged. a2 = A2's state (inactive / admitted / refused). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a2.py`.

## A2 toys (entry 20261211T073958Z)

| toy | entry | expected | v4+A2 counted | v4+A2 tags | a2 | previous v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| plain | T1 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| curly_n | T2 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| curly_n_float64 | T3 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| curly_n_float32 | T4 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| using_selective | T5 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| import_selective | T6 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| literal_index_local | T7 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| literal_index_callee | T8 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| wrong_flux | T9 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | REFUTED | REFUTED | yes |
| swapped_return | T10 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | REFUTED | REFUTED | yes |
| swapped_cons2prim | T11 | REFUTED | UNKNOWN (ln of non-monomial: argument of ln_mean) | helper:math overload:package-math | admitted | UNKNOWN | UNKNOWN (ln of non-monomial: argument of ln_mean) | NO: counted, reader, tags, frozen |
| muladd_and_svector | T12 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| muladd_and_svector_wrong | T13 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| fragment | T14 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| not_used | T15 | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | VERIFIED | yes |
| reading_s | T16 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| shadow_method_other_arity | M1 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a same-source method of SVector (unqualified))) | helper:math overload:package-math | refused: (i) a same-source method of SVector (unqualified) at src/extra.jl:5 | VERIFIED | VERIFIED | yes |
| shadow_method_same_arity | M2 | UNKNOWN | UNKNOWN (operator overload: SVector) | overload:package-math | refused: (i) a same-source method of SVector (unqualified) at src/flux.jl:21 | UNKNOWN | UNKNOWN (operator overload: SVector) | yes |
| shadow_struct | M3 | UNKNOWN | UNKNOWN (unparsed: destructuring of a non-tuple) | overload:package-math | refused: (i) a same-source type named SVector at src/extra.jl:1 | UNKNOWN | UNKNOWN (unparsed: destructuring of a non-tuple) | yes |
| shadow_binding | M4 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a binding `SVector = ...`)) | helper:math overload:package-math | refused: (i) a binding `SVector = ...` at src/extra.jl:1 | VERIFIED | VERIFIED | yes |
| ext_shadow | M5 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a same-source method of SVector (qualified))) | helper:math overload:package-math | refused: (i) a same-source method of SVector (qualified) at ext/ToyExt.jl:9 | VERIFIED | VERIFIED | yes |
| type_ctor_shadow | M6 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a `(::Type{SVector})(...)` method)) | helper:math overload:package-math | refused: (i) a `(::Type{SVector})(...)` method at src/extra.jl:5 | VERIFIED | VERIFIED | yes |
| splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | overload:package-math | refused: (v) a splat or keyword argument at src/flux.jl:19 | UNKNOWN | UNKNOWN (unparsed: splat) | yes |
| curly_n_mismatch | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{2} with 3 arguments)) | helper:math overload:package-math | refused: (iv) SVector{2} with 3 arguments at src/flux.jl:18 | VERIFIED | VERIFIED | yes |
| curly_n_not_literal | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{...} with a size that is not an integer literal)) | helper:math overload:package-math | refused: (iv) SVector{...} with a size that is not an integer literal at src/flux.jl:18 | VERIFIED | VERIFIED | yes |
| qualified | M10 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) | helper:math overload:package-math | refused: (iii) a qualified X.SVector(...) at src/flux.jl:18 | VERIFIED | VERIFIED | yes |
| nonliteral_index_local | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: an SVector indexed by a non-literal)) | helper:math overload:package-math | refused: (vi) an SVector indexed by a non-literal at src/flux.jl:19 | VERIFIED | VERIFIED | yes |
| nonliteral_index_callee | M12 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| no_import | M13 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | VERIFIED | VERIFIED | yes |
| import_module_only | M14 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | VERIFIED | VERIFIED | yes |
| using_other_name | M15 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | VERIFIED | VERIFIED | yes |
| using_renamed | M16 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | VERIFIED | VERIFIED | yes |
| other_module_svector | M17 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: `using OtherVectors: ...` binds SVector to OtherVectors.SVector)) | helper:math overload:package-math | refused: (i) `using OtherVectors: ...` binds SVector to OtherVectors.SVector at src/ToyPkg.jl:4 | VERIFIED | VERIFIED | yes |
| t_integer | M18 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{n,T} with T = Int)) | helper:math overload:package-math | refused: (iv) SVector{n,T} with T = Int at src/flux.jl:18 | VERIFIED | VERIFIED | yes |
| t_expression | M19 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: SVector{n,T} with T = ?)) | helper:math overload:package-math | refused: (iv) SVector{n,T} with T = ? at src/flux.jl:18 | VERIFIED | VERIFIED | yes |
| ctor_as_value | M20 | UNKNOWN | UNKNOWN (external call: convert) | overload:package-math | refused: (vii) SVector named other than as a constructor call at src/flux.jl:18 | UNKNOWN | UNKNOWN (external call: convert) | yes |
| index_out_of_range | M21 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) | helper:math overload:package-math | admitted | UNKNOWN | UNKNOWN (unparsed: index out of range or not a vector) | yes |
| svector_macro | M22 | UNKNOWN (unparsed) | UNKNOWN (unparsed: macro @SVector) | overload:package-math | admitted | UNKNOWN | UNKNOWN (unparsed: macro @SVector) | yes |
| g0_float_claim_float64 | M23 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| g0_float_claim_float32 | M24 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A2 [ctor:SVector] with element type T converts there) | helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| fragment_with_using_other | M25 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | VERIFIED | VERIFIED | yes |
| fragment_shadow | M26 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a same-source method of SVector (unqualified))) | helper:math overload:package-math | refused: (i) a same-source method of SVector (unqualified) at src/extra.jl:5 | VERIFIED | VERIFIED | yes |
| muladd_svector_no_import | M27 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)) | helper:math macro:muladd overload:package-math | refused: (ii) no `using StaticArrays` or `using|import StaticArrays: SVector` in src/ | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |

42 / 43 as expected.

Verdict or reason different from the previous v4 state: 19 of 43; tags only: 16.

- shadow_method_other_arity: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: a same-source method of SVector (unqualified))', 'UNKNOWN', 'external call: SVector (A2: a same-source method of SVector (unqualified))')
- shadow_binding: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: a binding `SVector = ...`)', 'UNKNOWN', 'external call: SVector (A2: a binding `SVector = ...`)')
- ext_shadow: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: a same-source method of SVector (qualified))', 'UNKNOWN', 'external call: SVector (A2: a same-source method of SVector (qualified))')
- type_ctor_shadow: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: a `(::Type{SVector})(...)` method)', 'UNKNOWN', 'external call: SVector (A2: a `(::Type{SVector})(...)` method)')
- curly_n_mismatch: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'unparsed: SVector (A2: SVector{2} with 3 arguments)', 'UNKNOWN', 'unparsed: SVector (A2: SVector{2} with 3 arguments)')
- curly_n_not_literal: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'unparsed: SVector (A2: SVector{...} with a size that is not an integer literal)', 'UNKNOWN', 'unparsed: SVector (A2: SVector{...} with a size that is not an integer literal)')
- qualified: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: a qualified X.SVector(...))', 'UNKNOWN', 'external call: SVector (A2: a qualified X.SVector(...))')
- nonliteral_index_local: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'unparsed: SVector (A2: an SVector indexed by a non-literal)', 'UNKNOWN', 'unparsed: SVector (A2: an SVector indexed by a non-literal)')
- no_import: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)', 'UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)')
- import_module_only: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)', 'UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)')
- using_other_name: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)', 'UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)')
- using_renamed: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)', 'UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)')
- other_module_svector: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: `using OtherVectors: ...` binds SVector to OtherVectors.SVector)', 'UNKNOWN', 'external call: SVector (A2: `using OtherVectors: ...` binds SVector to OtherVectors.SVector)')
- t_integer: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'unparsed: SVector (A2: SVector{n,T} with T = Int)', 'UNKNOWN', 'unparsed: SVector (A2: SVector{n,T} with T = Int)')
- t_expression: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'unparsed: SVector (A2: SVector{n,T} with T = ?)', 'UNKNOWN', 'unparsed: SVector (A2: SVector{n,T} with T = ?)')
- g0_float_claim_float32: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', "G0: the key's claim is about floating-point behaviour; A2 [ctor:SVector] with element type T converts there", 'UNKNOWN', "G0: the key's claim is about floating-point behaviour; A2 [ctor:SVector] with element type T converts there")
- fragment_with_using_other: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)', 'UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)')
- fragment_shadow: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: a same-source method of SVector (unqualified))', 'UNKNOWN', 'external call: SVector (A2: a same-source method of SVector (unqualified))')
- muladd_svector_no_import: previous ('VERIFIED', None, 'VERIFIED', None) -> v4+A2 ('UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)', 'UNKNOWN', 'external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)')
- plain (tags only): VERIFIED, added ['ctor:SVector']
- curly_n (tags only): VERIFIED, added ['ctor:SVector']
- curly_n_float64 (tags only): VERIFIED, added ['ctor:SVector']
- curly_n_float32 (tags only): VERIFIED, added ['ctor:SVector']
- using_selective (tags only): VERIFIED, added ['ctor:SVector']
- import_selective (tags only): VERIFIED, added ['ctor:SVector']
- literal_index_local (tags only): VERIFIED, added ['ctor:SVector']
- literal_index_callee (tags only): VERIFIED, added ['ctor:SVector']
- wrong_flux (tags only): REFUTED, added ['ctor:SVector']
- swapped_return (tags only): REFUTED, added ['ctor:SVector']
- muladd_and_svector (tags only): VERIFIED, added ['ctor:SVector']
- muladd_and_svector_wrong (tags only): REFUTED, added ['ctor:SVector']
- fragment (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- reading_s (tags only): VERIFIED, added ['ctor:SVector']
- nonliteral_index_callee (tags only): VERIFIED, added ['ctor:SVector']
- g0_float_claim_float64 (tags only): VERIFIED, added ['ctor:SVector']

## A1 toys (entry 20261211T054301Z)

| toy | entry | expected | v4+A2 counted | v4+A2 tags | a2 | previous v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| file_wrapper | T1 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| block_wrapper_with_defs | T2 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (block level)) | yes |
| function_level | T3 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| expression_level | T4 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| explicit_in_scope | T5 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| all_files_wrapped | T6 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| using_selective | T7 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| negative_third_arg_correct | T8 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_explicit | T9 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| statement_block_in_body | T10 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| wrong_flux_wrapper | T11 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| wrong_sign_explicit | T12 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| reading_s | T13 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| key_outside_scope | T14 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| nested_muladd_macro | T15 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| shadow_function | M1 | UNKNOWN | UNKNOWN (package-level overload: muladd at src/math.jl:10 (A3'-1: not accepted (operator overload: muladd (muladd(unannotated, unannotated, unannotated) at src/math.jl:10 not reduced: ((a * b) + c) is none of the A3' reductions)))) |  | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| shadow_macro | M2 | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| no_import | M3 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| import_module_only | M4 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_fastmath | M5 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_macro_in_unread_function | M6 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| g0_float_claim | M7 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there) | helper:math macro:muladd overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| g0_float_claim_untouched | M8 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| muladd_two_args | M9 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| muladd_local_variable | M10 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| qualified_macro | M11 | UNKNOWN | UNKNOWN (unparsed: key method not found uniquely) |  | admitted | UNKNOWN | UNKNOWN (unparsed: key method not found uniquely) | yes |
| mention_only | M12 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| explicit_outside_scope_no_macro | M13 | VERIFIED | VERIFIED | ctor:SVector fn:muladd helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| args_permuted | M14 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | REFUTED | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| ext_shadow | M15 | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| splat_args | M16 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | overload:package-math | admitted | UNKNOWN | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |

31 / 31 as expected.

Verdict or reason different from the previous v4 state: 0 of 31; tags only: 19.

- file_wrapper (tags only): VERIFIED, added ['ctor:SVector']
- block_wrapper_with_defs (tags only): VERIFIED, added ['ctor:SVector']
- function_level (tags only): VERIFIED, added ['ctor:SVector']
- expression_level (tags only): VERIFIED, added ['ctor:SVector']
- explicit_in_scope (tags only): VERIFIED, added ['ctor:SVector']
- all_files_wrapped (tags only): VERIFIED, added ['ctor:SVector']
- using_selective (tags only): VERIFIED, added ['ctor:SVector']
- negative_third_arg_correct (tags only): VERIFIED, added ['ctor:SVector']
- nested_explicit (tags only): VERIFIED, added ['ctor:SVector']
- statement_block_in_body (tags only): VERIFIED, added ['ctor:SVector']
- wrong_flux_wrapper (tags only): REFUTED, added ['ctor:SVector']
- wrong_sign_explicit (tags only): REFUTED, added ['ctor:SVector']
- reading_s (tags only): VERIFIED, added ['ctor:SVector']
- key_outside_scope (tags only): VERIFIED, added ['ctor:SVector']
- nested_muladd_macro (tags only): VERIFIED, added ['ctor:SVector']
- g0_float_claim_untouched (tags only): VERIFIED, added ['ctor:SVector']
- mention_only (tags only): VERIFIED, added ['ctor:SVector']
- explicit_outside_scope_no_macro (tags only): VERIFIED, added ['ctor:SVector']
- args_permuted (tags only): REFUTED, added ['ctor:SVector']

Previous v4 (run now) equal to out/toys.json as committed by the A1 step: 31 of 31.

## A5 toys (entry 20261211T030746Z)

| toy | entry | expected | v4+A2 counted | v4+A2 tags | a2 | previous v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| nt_construct_field | T1 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| nt_shorthand_construct | T2 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: primitive_state: line 9: named tuple) | yes |
| nt_destructure | T3 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_destructure_reordered | T4 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_positional_destructure | T5 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: assign) | yes |
| nt_field_of_call | T6 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| nt_field_in_helper | T7 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (external call: field prim.p (argument type None)) | yes |
| nt_run14_shape | T8 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: primitive_state: line 11: named tuple) | yes |
| nt_flux_bug | T9 | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | REFUTED | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_name | M1 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple has no field pres) | overload:package-math parse:namedtuple | admitted | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_destructure | M2 | UNKNOWN (unparsed) | UNKNOWN (external call: global p) | overload:package-math | admitted | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | NO: counted_reason_code, reader_reason_code |
| mut_local_named_like_field | M3 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| mut_shorthand_takes_reassigned_local | M4 | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | REFUTED | UNKNOWN (unparsed: primitive_state: line 10: named tuple) | yes |
| mut_field_order_by_name | M5 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | VERIFIED | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_order_positional | M6 | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math parse:namedtuple | admitted | REFUTED | UNKNOWN (unparsed: assign) | yes |
| mut_splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | overload:package-math | admitted | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| mut_splat_with_field | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | overload:package-math | admitted | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 4: named tuple) | yes |
| mut_duplicate_field | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: primitive_state: line 9: named tuple with a repeated field name) | overload:package-math | refused: (vii) the function does not parse (line 9: named tuple with a repeated field name) at src/equations.jl:5 | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_positional_index | M10 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) | overload:package-math parse:namedtuple | admitted | UNKNOWN | UNKNOWN (unparsed: field access .v1) | yes |
| mut_returns_namedtuple | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: the method does not return a vector of scalars) | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_of_non_namedtuple_local | M12 | UNKNOWN (unparsed) | UNKNOWN (unparsed: field access .gamma) | helper:math overload:package-math parse:namedtuple | admitted | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_arith_on_namedtuple | M13 | UNKNOWN (unparsed) | UNKNOWN (unparsed: operator + on these operands) | overload:package-math parse:namedtuple | admitted | UNKNOWN | UNKNOWN (unparsed: field access .rho) | yes |
| mut_destructure_non_namedtuple | M14 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple destructuring of a value that is not a NamedTuple) | overload:package-math | admitted | UNKNOWN | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |

22 / 23 as expected.

Verdict or reason different from the previous v4 state: 0 of 23; tags only: 13.

- nt_construct_field (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_shorthand_construct (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_destructure (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_destructure_reordered (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_positional_destructure (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_field_of_call (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_field_in_helper (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_run14_shape (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- nt_flux_bug (tags only): REFUTED, added ['ctor:SVector', 'ctor:SVector:fragment']
- mut_local_named_like_field (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- mut_shorthand_takes_reassigned_local (tags only): REFUTED, added ['ctor:SVector', 'ctor:SVector:fragment']
- mut_field_order_by_name (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- mut_field_order_positional (tags only): REFUTED, added ['ctor:SVector', 'ctor:SVector:fragment']

Previous v4 (run now) equal to out/toys.json as committed by the A1 step: 23 of 23.

## A3' toys (37; expectations of make_toys.py)

| toy | entry | expected | v4+A2 counted | v4+A2 tags | a2 | previous v4 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| sqrt_nan_intrinsic |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| sqrt_nan_real_only |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| sqrt_off_by_factor |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (1.01 * Base.sqrt(x)) is none of the A3' reductions)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_plus_epsilon |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (Base.sqrt(x) + 1.0e-14) is none of the A3' reductions)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_guard_wrong_side |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: `x > zero(x)` is not decided on x >= 0 (sqrt's domain))))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_wrong_intrinsic |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10))) |  | admitted | UNKNOWN | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10) | yes |
| m2_f32_intrinsic_in_float64_method |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f32 returns Float32; the ccall's return type is Float64)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_return_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the ccall's return type is Float32)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_argument_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 takes (Float64,); the ccall's argument types are (tuple))))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_method_type_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float32) at src/math.jl:10 not reduced: llvm.sqrt.f64 is Float64 in and out; the method's argument is Float32)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| m2_float32_all_match |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| m2_return_annotation_mismatch |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the method's return type is Float32)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| lnmean_named_but_arithmetic |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wrong_series_coefficient |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wide_switch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_no_diagonal_branch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) |  | admitted | UNKNOWN | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_exact_with_diagonal |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| lnmean_promote_forward |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| log_package_forward |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| log_package_wrong_in_helper |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: log at src/math.jl:10 (A3'-1: not accepted (operator overload: log (log(Real) at src/math.jl:10 not reduced: (2 * Base.log(x)) is none of the A3' reductions)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: log) | yes |
| pref_default_selects_true_sqrt |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| pref_default_selects_wrong_sqrt |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:13 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:13 not reduced: (2 * Base.sqrt(x)) is none of the A3' reductions)))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt) | yes |
| pref_not_static |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:11 (A3'-2: inside @static if at src/math.jl:10 whose condition is not decided statically (_PREFERENCE_SQRT is not a preference constant with a static default))) |  | admitted | UNKNOWN | UNKNOWN (operator overload: sqrt (inside @static if not decided: _PREFERENCE_SQRT is not a preference constant with a static default (src/math.jl:10))) | yes |
| c2_pref_bool_default |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| c2_log_intrinsic_in_helper |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| float64_only_with_wrong_generic |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10))) |  | admitted | UNKNOWN | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10) | yes |
| float64_only_single_method |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| ext_device_override |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| ext_cpu_override_wrong |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12))) |  | admitted | UNKNOWN | VERIFIED | yes |
| decl_with_methods |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| decl_without_methods |  | UNKNOWN (external call) | UNKNOWN (external call: cons2prim) | overload:package-math | admitted | UNKNOWN | UNKNOWN (external call: cons2prim) | yes |
| struct_nextline_ctor |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| struct_nextline_ctor_wrong |  | REFUTED | REFUTED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | REFUTED | REFUTED | yes |
| struct_nextline_no_ctor |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| unused_shadow_max |  | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED | yes |
| used_shadow_max |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | overload:package-math | admitted | UNKNOWN | UNKNOWN (operator overload: max) | yes |
| qualified_max_unused |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | overload:package-math | admitted | UNKNOWN | UNKNOWN (operator overload: max) | yes |

37 / 37 as expected.

Verdict or reason different from the previous v4 state: 0 of 37; tags only: 16.

- sqrt_nan_intrinsic (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- sqrt_nan_real_only (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- m2_float32_all_match (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- lnmean_exact_with_diagonal (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- lnmean_promote_forward (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- log_package_forward (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- pref_default_selects_true_sqrt (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- c2_pref_bool_default (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- c2_log_intrinsic_in_helper (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- float64_only_single_method (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- ext_device_override (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- decl_with_methods (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- struct_nextline_ctor (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- struct_nextline_ctor_wrong (tags only): REFUTED, added ['ctor:SVector', 'ctor:SVector:fragment']
- struct_nextline_no_ctor (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']
- unused_shadow_max (tags only): VERIFIED, added ['ctor:SVector', 'ctor:SVector:fragment']

Previous v4 (run now) equal to out/toys.json as committed by the A1 step: 37 of 37.

