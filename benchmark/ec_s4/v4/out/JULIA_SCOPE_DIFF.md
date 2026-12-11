# A1 @muladd scopes vs Julia's parser

Entry `benchmark/prereg/20261211T094846Z-ec-s4-v4-a1-julia-scope-diff-entry.md`. Julia 1.10.14 (`--startup-file=no`, no package loaded, nothing evaluated): JuliaSyntax byte spans give each `@muladd` macrocall's first and last line; Meta.parseall LineNumberNodes give the cross-check bounds L <= last <= U. Pre-pass: `muladd_prepass.scan_file` (sha256 `c87cbf75755a05341848e2c2095c0b1de39e791a6983c274115ca4a0b443ad1e`). Lines only: a difference within the last line is not visible here.

## A1 toys (T1-T29, M1-M24)

- .jl files scanned: 213, with a @muladd: 53; Julia @muladd macrocalls: 55; pre-pass applications: 55; scopes compared: 54
- EQUAL: 54, WIDER: 0, NARROWER: 0, REFUSED: 1, COUNT: 0, JULIA PARSE ERROR: 0
- cross-check failures (differential inconclusive): 0
- kill rule: **round 3 stands**

Not EQUAL:

- M11 qualified_macro `toys/a1/qualified_macro/src/flux.jl`:1: REFUSED (pre-pass: a qualified @muladd (X.@muladd)); Julia 1-23; no pre-pass scope

## Edge snippets (entry item 5; not under the kill rule)

- EQUAL: 2, WIDER: 4, NARROWER: 1, REFUSED: 0, COUNT: 0, JULIA PARSE ERROR: 0

| id | file | expected (line, Julia last, pre-pass last, class) | got | as expected |
|---|---|---|---|---|
| S1 | `s1_colon_plus.jl` | [2, 2, 3, 'WIDER'] | [2, 2, 3, 'WIDER'] | yes |
| S2 | `s2_colon_star_in_function.jl` | [3, 3, 4, 'WIDER'] | [3, 3, 4, 'WIDER'] | yes |
| S3 | `s3_colon_plus_blank_line.jl` | [2, 2, 4, 'WIDER'] | [2, 2, 4, 'WIDER'] | yes |
| S4 | `s4_colon_star_comment_line.jl` | [2, 2, 4, 'WIDER'] | [2, 2, 4, 'WIDER'] | yes |
| S5 | `s5_colon_plus_semicolon.jl` | [2, 2, 2, 'EQUAL'] | [2, 2, 2, 'EQUAL'] | yes |
| S6 | `s6_symbol_tuple_control.jl` | [2, 2, 2, 'EQUAL'] | [2, 2, 2, 'EQUAL'] | yes |
| S7 | `s7_trailing_in.jl` | [2, 3, 2, 'NARROWER'] | [2, 3, 2, 'NARROWER'] | yes |

## Every pair

| set | id | file | line | Julia last | L..U | pre-pass | pre-pass last | class |
|---|---|---|---|---|---|---|---|---|
| a1 | T6 | `toys/a1/all_files_wrapped/src/equations.jl` | 1 | 14 | 11..14 | scope | 14 | EQUAL |
| a1 | T6 | `toys/a1/all_files_wrapped/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T6 | `toys/a1/all_files_wrapped/src/math.jl` | 1 | 12 | 9..12 | scope | 12 | EQUAL |
| a1 | M14 | `toys/a1/args_permuted/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T2 | `toys/a1/block_wrapper_with_defs/src/flux.jl` | 1 | 27 | 24..28 | scope | 27 | EQUAL |
| a1 | T5 | `toys/a1/explicit_in_scope/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T18 | `toys/a1/explicit_outside_scope_with_macro/src/flux.jl` | 17 | 17 | 17..17 | scope | 17 | EQUAL |
| a1 | T4 | `toys/a1/expression_level/src/flux.jl` | 16 | 16 | 16..16 | scope | 16 | EQUAL |
| a1 | T4 | `toys/a1/expression_level/src/flux.jl` | 17 | 17 | 17..17 | scope | 17 | EQUAL |
| a1 | T25 | `toys/a1/expression_open_call_paren/src/flux.jl` | 17 | 18 | 17..18 | scope | 18 | EQUAL |
| a1 | T26 | `toys/a1/expression_open_group_paren/src/flux.jl` | 17 | 18 | 17..18 | scope | 18 | EQUAL |
| a1 | T17 | `toys/a1/expression_scope_extent/src/flux.jl` | 17 | 17 | 17..17 | scope | 17 | EQUAL |
| a1 | T27 | `toys/a1/expression_trailing_operator/src/flux.jl` | 17 | 18 | 17..18 | scope | 18 | EQUAL |
| a1 | T29 | `toys/a1/expression_trailing_operator_blank_line/src/flux.jl` | 17 | 19 | 17..19 | scope | 19 | EQUAL |
| a1 | T28 | `toys/a1/expression_trailing_operator_comment_line/src/flux.jl` | 17 | 19 | 17..19 | scope | 19 | EQUAL |
| a1 | M15 | `toys/a1/ext_shadow/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T1 | `toys/a1/file_wrapper/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T3 | `toys/a1/function_level/src/flux.jl` | 1 | 19 | 18..19 | scope | 19 | EQUAL |
| a1 | M18 | `toys/a1/function_level_fastmath/src/flux.jl` | 1 | 19 | 18..19 | scope | 19 | EQUAL |
| a1 | M7 | `toys/a1/g0_float_claim/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M8 | `toys/a1/g0_float_claim_untouched/src/flux.jl` | 1 | 7 | 4..8 | scope | 7 | EQUAL |
| a1 | M4 | `toys/a1/import_module_only/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T22 | `toys/a1/inbounds_inline_function/src/flux.jl` | 1 | 20 | 19..20 | scope | 20 | EQUAL |
| a1 | T20 | `toys/a1/inline_function_assign_first/src/flux.jl` | 1 | 20 | 19..20 | scope | 20 | EQUAL |
| a1 | M21 | `toys/a1/inline_function_fastmath_late/src/flux.jl` | 1 | 20 | 19..20 | scope | 20 | EQUAL |
| a1 | M22 | `toys/a1/inline_function_float_claim/src/flux.jl` | 1 | 20 | 19..20 | scope | 20 | EQUAL |
| a1 | T19 | `toys/a1/inline_function_let_first/src/flux.jl` | 1 | 20 | 19..20 | scope | 20 | EQUAL |
| a1 | T21 | `toys/a1/inline_function_nested_blocks/src/flux.jl` | 1 | 24 | 23..24 | scope | 24 | EQUAL |
| a1 | T23 | `toys/a1/inline_one_line_method/src/math.jl` | 10 | 10 | 10..10 | scope | 10 | EQUAL |
| a1 | T14 | `toys/a1/key_outside_scope/src/flux.jl` | 1 | 7 | 4..8 | scope | 7 | EQUAL |
| a1 | T16 | `toys/a1/key_reached_scope_only/src/equations.jl` | 5 | 10 | 9..10 | scope | 10 | EQUAL |
| a1 | M10 | `toys/a1/muladd_local_variable/src/flux.jl` | 1 | 24 | 21..24 | scope | 24 | EQUAL |
| a1 | M9 | `toys/a1/muladd_two_args/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T8 | `toys/a1/negative_third_arg_correct/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T9 | `toys/a1/nested_explicit/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M5 | `toys/a1/nested_fastmath/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M6 | `toys/a1/nested_macro_in_unread_function/src/flux.jl` | 1 | 25 | 23..25 | scope | 25 | EQUAL |
| a1 | T15 | `toys/a1/nested_muladd_macro/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T15 | `toys/a1/nested_muladd_macro/src/flux.jl` | 18 | 18 | 18..18 | scope | 18 | EQUAL |
| a1 | M3 | `toys/a1/no_import/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T24 | `toys/a1/one_line_method_then_fastmath/src/math.jl` | 10 | 10 | 10..11 | scope | 10 | EQUAL |
| a1 | M11 | `toys/a1/qualified_macro/src/flux.jl` | 1 | 23 | 20..23 | refused |  | REFUSED |
| a1 | T13 | `toys/a1/reading_s/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M1 | `toys/a1/shadow_function/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M2 | `toys/a1/shadow_macro/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M19 | `toys/a1/simd_in_block/src/flux.jl` | 1 | 31 | 28..31 | scope | 31 | EQUAL |
| a1 | M16 | `toys/a1/splat_args/src/flux.jl` | 1 | 24 | 21..24 | scope | 24 | EQUAL |
| a1 | M17 | `toys/a1/splat_third_arg/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T10 | `toys/a1/statement_block_in_body/src/flux.jl` | 15 | 19 | 18..19 | scope | 19 | EQUAL |
| a1 | M24 | `toys/a1/trailing_operator_comment_line_fastmath/src/flux.jl` | 17 | 19 | 19..19 | scope | 19 | EQUAL |
| a1 | M20 | `toys/a1/unknown_macro/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | M23 | `toys/a1/unread_function_loop_then_fastmath/src/flux.jl` | 21 | 27 | 26..27 | scope | 27 | EQUAL |
| a1 | T7 | `toys/a1/using_selective/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T11 | `toys/a1/wrong_flux_wrapper/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| a1 | T12 | `toys/a1/wrong_sign_explicit/src/flux.jl` | 1 | 23 | 20..23 | scope | 23 | EQUAL |
| edge | S1 | `toys/a1_julia_edge/s1_colon_plus.jl` | 2 | 2 | 2..2 | scope | 3 | WIDER |
| edge | S2 | `toys/a1_julia_edge/s2_colon_star_in_function.jl` | 3 | 3 | 3..3 | scope | 4 | WIDER |
| edge | S3 | `toys/a1_julia_edge/s3_colon_plus_blank_line.jl` | 2 | 2 | 2..3 | scope | 4 | WIDER |
| edge | S4 | `toys/a1_julia_edge/s4_colon_star_comment_line.jl` | 2 | 2 | 2..3 | scope | 4 | WIDER |
| edge | S5 | `toys/a1_julia_edge/s5_colon_plus_semicolon.jl` | 2 | 2 | 2..2 | scope | 2 | EQUAL |
| edge | S6 | `toys/a1_julia_edge/s6_symbol_tuple_control.jl` | 2 | 2 | 2..2 | scope | 2 | EQUAL |
| edge | S7 | `toys/a1_julia_edge/s7_trailing_in.jl` | 2 | 3 | 2..3 | scope | 2 | NARROWER |
