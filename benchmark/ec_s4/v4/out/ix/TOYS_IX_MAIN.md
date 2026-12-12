# Index allowlist toys (entry 20261212T012511Z): expected vs got on MAIN's svector_ctor.py

a2 = tripwire_v4.py + svector_ctor.py (A1 pre-pass, v4 reader, A2, the rule IX); a6 = tripwire_v4.py + dispatch_unique.py (A6 around evalpoly_sum.py around svector_ctor.py: the full v4). svector_ctor.py from main 85ed2f5e7a0f90c2c6057fc6bc38ef2afe680020 (before this entry's code); each toy's counted verdict is checked against the entry's prediction for main. ix = class of the rule's first failure (A2 inactive: certificate['ix']; A2 active: its (viii) failures). false = a decided verdict where Julia (out/ix/julia_ix.json, SVector or Vector states) throws, does not load, or (VERIFIED) differs. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_ix.py --label main`.

## ix

| toy | entry | expected | a2 stack | a6 stack | ix (a2 / a6) | false | pass |
|---|---|---|---|---|---|---|---|
| ix_base | K1 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_passed_on | K2 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_read_in_rhs | K3 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_input_read | K4 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_key_input_index | K5 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_inbounds_read | K6 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_g3_callee_param | K7 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_tuple_rebound | T1 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_rebound_float | R1 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_input | R1i | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_key_rebound_float | R2 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_let | R3 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_opassign | R4 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_tuple | R5 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_local | R6 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_int | R7 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_rebound_after_use | R8 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  |  | yes |
| ix_passed_on_rebound | R9 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_g3_callee_param_rebound | R10 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_bare_local | R11 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_typeassert | R13 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_paren | R14 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_namedtuple | R15 | VERIFIED | VERIFIED [helper:math overload:package-math parse:namedtuple] | VERIFIED [helper:math overload:package-math parse:namedtuple] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_rebound_wrong | R16 | REFUTED | REFUTED [helper:math overload:package-math] | REFUTED [helper:math overload:package-math] |  /  | a2: false REFUTED; a6: false REFUTED | yes |
| ix_rebound_inbounds | R17 | VERIFIED | VERIFIED [helper:math overload:package-math] | VERIFIED [helper:math overload:package-math] |  /  | a2: false VERIFIED; a6: false VERIFIED | yes |
| ix_for_in | F1 | UNKNOWN | UNKNOWN (loop: for) [overload:package-math] | UNKNOWN (loop: for) [overload:package-math] |  /  |  | yes |
| ix_for_eq | F2 | UNKNOWN | UNKNOWN (unparsed: pick: line 14: unexpected '=') [overload:package-math] | UNKNOWN (unparsed: pick: line 14: unexpected '=') [overload:package-math] |  /  |  | yes |
| ix_while_rebound | F3 | UNKNOWN | UNKNOWN (loop: while) [overload:package-math] | UNKNOWN (loop: while) [overload:package-math] |  /  |  | yes |
| ix_closure | F4 | UNKNOWN | UNKNOWN (unparsed: lambda) [overload:package-math] | UNKNOWN (unparsed: lambda) [overload:package-math] |  /  |  | yes |
| ix_anon_function | F5 | UNKNOWN | UNKNOWN (unparsed: call of a computed function) [overload:package-math] | UNKNOWN (unparsed: call of a computed function) [overload:package-math] |  /  |  | yes |
| ix_comprehension | F6 | UNKNOWN | UNKNOWN (loop: comprehension) [overload:package-math] | UNKNOWN (loop: comprehension) [overload:package-math] |  /  |  | yes |
| ix_generator | F7 | UNKNOWN | UNKNOWN (loop: comprehension) [overload:package-math] | UNKNOWN (loop: comprehension) [overload:package-math] |  /  |  | yes |
| ix_do_block | F8 | UNKNOWN | UNKNOWN (unparsed: pick: line 13: unexpected 'do') [overload:package-math] | UNKNOWN (unparsed: pick: line 13: unexpected 'do') [overload:package-math] |  /  |  | yes |
| ix_nested_function | F9 | UNKNOWN | UNKNOWN (external call: g (a definition the reader did not index: src/equations.jl)) [overload:package-math] | UNKNOWN (external call: g (a definition the reader did not index: src/equations.jl)) [overload:package-math] |  /  |  | yes |
| ix_nested_short | F10 | UNKNOWN | UNKNOWN (external call: g (a definition the reader did not index: src/equations.jl)) [overload:package-math] | UNKNOWN (external call: g (a definition the reader did not index: src/equations.jl)) [overload:package-math] |  /  |  | yes |
| ix_fastmath_rebound | F11 | UNKNOWN | UNKNOWN (arithmetic macro: @fastmath (expression level)) [overload:package-math] | UNKNOWN (arithmetic macro: @fastmath (expression level)) [overload:package-math] |  /  |  | yes |
| ix_global | F12 | UNKNOWN | UNKNOWN (unparsed: global) [overload:package-math] | UNKNOWN (unparsed: global) [overload:package-math] |  /  |  | yes |
| ix_try_rebound | F13 | UNKNOWN | UNKNOWN (unparsed: try) [overload:package-math] | UNKNOWN (unparsed: try) [overload:package-math] |  /  |  | yes |
| ix_ntuple_field_name | U1 | VERIFIED | VERIFIED [helper:math overload:package-math parse:namedtuple] | VERIFIED [helper:math overload:package-math parse:namedtuple] |  /  |  | yes |
| ix_broadcast_arg | U2 | UNKNOWN | UNKNOWN (external call: global float) [overload:package-math] | UNKNOWN (external call: global float) [overload:package-math] |  /  |  | yes |

40 / 40 as expected.

## False verdicts (against the Julia record)

- R1 ix_rebound_float: a2 false VERIFIED, a6 false VERIFIED
- R1i ix_rebound_input: a2 false VERIFIED, a6 false VERIFIED
- R2 ix_key_rebound_float: a2 false VERIFIED, a6 false VERIFIED
- R3 ix_rebound_let: a2 false VERIFIED, a6 false VERIFIED
- R4 ix_rebound_opassign: a2 false VERIFIED, a6 false VERIFIED
- R5 ix_rebound_tuple: a2 false VERIFIED, a6 false VERIFIED
- R6 ix_rebound_local: a2 false VERIFIED, a6 false VERIFIED
- R9 ix_passed_on_rebound: a2 false VERIFIED, a6 false VERIFIED
- R10 ix_g3_callee_param_rebound: a2 false VERIFIED, a6 false VERIFIED
- R11 ix_bare_local: a2 false VERIFIED, a6 false VERIFIED
- R13 ix_rebound_typeassert: a2 false VERIFIED, a6 false VERIFIED
- R14 ix_rebound_paren: a2 false VERIFIED, a6 false VERIFIED
- R15 ix_rebound_namedtuple: a2 false VERIFIED, a6 false VERIFIED
- R16 ix_rebound_wrong: a2 false REFUTED, a6 false REFUTED
- R17 ix_rebound_inbounds: a2 false VERIFIED, a6 false VERIFIED

15 toys with a false verdict on some stack.

