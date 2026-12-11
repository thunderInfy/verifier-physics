# A2 amendment toys (entry 20261211T212426Z): expected vs got

a2 = tripwire_v4.py + svector_ctor.py (A1 pre-pass, v4 reader, A2); a6 = tripwire_v4.py + dispatch_unique.py (A6 around evalpoly_sum.py around svector_ctor.py: the full v4). svector_ctor.py of this tree. viii = A2 failure (viii) (rebound index name) present. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a2x.py --label new`.

## a2x

| toy | entry | expected | a2 stack | a6 stack | a2 state | viii | pass |
|---|---|---|---|---|---|---|---|
| g3_two_calls | X1 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g4_passed_on | X2 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g4_index_arith | X3 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g4_vector_rebound | X4 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g3_g4_callee_param | X5 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g3_wrong_component | W1 | REFUTED | REFUTED [ctor:SVector helper:math overload:package-math] | REFUTED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g3_two_calls_wrong | W2 | REFUTED | REFUTED [ctor:SVector helper:math overload:package-math] | REFUTED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g4_wrong_component | W3 | REFUTED | REFUTED [ctor:SVector helper:math overload:package-math] | REFUTED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g4_swapped | W4 | REFUTED | REFUTED [ctor:SVector helper:math overload:package-math] | REFUTED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g4_passed_on_wrong | W5 | REFUTED | UNKNOWN (ln of non-monomial: argument of ln_mean) [helper:math overload:package-math] | UNKNOWN (ln of non-monomial: argument of ln_mean) [helper:math overload:package-math] | admitted |  | NO: a2:counted, a2:reader, a2:tags, a6:counted, a6:reader, a6:tags |
| g4_passed_on_wrong_velocity | W5b | REFUTED | REFUTED [ctor:SVector helper:math overload:package-math] | REFUTED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| g3_orientation_2_in_1d | W6 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) [overload:package-math] | UNKNOWN (unparsed: index out of range or not a vector) [overload:package-math] | admitted |  | yes |
| g4_out_of_range | W7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) [overload:package-math] | UNKNOWN (unparsed: index out of range or not a vector) [overload:package-math] | admitted |  | yes |
| g4_rebound_float | B1 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g3_key_rebound_float | B2 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_let | B3 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_opassign | B4 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_tuple | B5 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_local | B6 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_int | B7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_after_use | B8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))) [helper:math overload:package-math] | refused | yes | yes |
| g4_passed_on_rebound | B9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))) [helper:math overload:package-math] | refused | yes | yes |
| g3_g4_callee_param_rebound | B10 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))) [helper:math overload:package-math] | refused | yes | yes |
| g4_bare_local | B11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_and_qualified | B12 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) [helper:math overload:package-math] | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_typeassert | B13 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_paren | B14 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math] | refused | yes | yes |
| g4_rebound_namedtuple | B15 | UNKNOWN (unparsed) | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math parse:namedtuple] | UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) [helper:math overload:package-math parse:namedtuple] | refused | yes | yes |
| g4_float_arg | U1 | UNKNOWN (external call) | UNKNOWN (external call: pick) [overload:package-math] | UNKNOWN (external call: pick) [overload:package-math] | admitted |  | yes |
| g4_untyped_index | U2 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index that is not a literal or the orientation) [overload:package-math] | UNKNOWN (unparsed: index that is not a literal or the orientation) [overload:package-math] | admitted |  | yes |

29 / 30 as expected.

## a2gap

| toy | entry | expected | a2 stack | a6 stack | a2 state | viii | pass |
|---|---|---|---|---|---|---|---|
| swapped_rho_p_cons2prim | G1 | REFUTED | REFUTED [ctor:SVector helper:math overload:package-math] | REFUTED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| two_a2_failures | G2 | UNKNOWN (external call) | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) [helper:math overload:package-math] | UNKNOWN (external call: SVector (A2: a qualified X.SVector(...))) [helper:math overload:package-math] | refused |  | yes |
| orientation_index_call_result | G3 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |
| orientation_index_through_parameter | G4 | VERIFIED | VERIFIED [ctor:SVector helper:math overload:package-math] | VERIFIED [ctor:SVector helper:math overload:package-math] | admitted |  | yes |

4 / 4 as expected.

