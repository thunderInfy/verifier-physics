# EC s4 mutation rerun after the refreeze: counts (raw, before any interpretation)

ADDENDUM_READER_2.md B1. Generator: `benchmark/ec_s4/review_r2/` unchanged, the round-2 seeds (GEN_SEED
20261211 for A and B, GEN_SEED_C 20261213 for C), no other option. Reader tree `HEAD:benchmark/ec_s4/reader` = ad8d00613b9ec0cf799cd4788fedfffb4334794b (the frozen tree of ADDENDUM_READER_2.md).
Commands:

    uv run python benchmark/ec_s4/review_r2/r2_run.py --batch A --out W/r2_A.jsonl   # B, C likewise
    uv run python benchmark/ec_s4/review_r2/r2_run.py --retabulate W/r2_A.jsonl --markdown A.md
    uv run python benchmark/ec_s4/review_r3/make_counts.py --work W

Per-case rows: `cases_<batch>.jsonl`.

## Next to round 2 (round 2: the 'Summary for the freeze' table of review_r2/COUNTS.md)

| batch | run | cases | non-EC (not EC + error) | REFUTED / UNKNOWN on non-EC | EC | VERIFIED / UNKNOWN on EC | false V | false R | crash |
|---|---|---|---|---|---|---|---|---|---|
| A | round 2 | 3326 | 2733 | 1761 / 972 | 587 | 517 / 70 | 0 | 0 | 0 |
| A | refreeze | 3326 | 2733 | 1761 / 972 | 587 | 517 / 70 | 0 | 0 | 0 |
| B | round 2 | 1975 | 1800 | 1393 / 407 | 175 | 171 / 4 | 0 | 0 | 0 |
| B | refreeze | 1975 | 1800 | 1183 / 617 | 175 | 162 / 13 | 0 | 0 | 0 |
| C | round 2 | 1703 | 1386 | 1003 / 383 | 316 | 288 / 28 | 0 | 0 | 0 |
| C | refreeze | 1703 | 1386 | 952 / 434 | 316 | 284 / 32 | 0 | 0 | 0 |

## Batch A (3326 cases)

- non-EC cases (not EC + error): 2733: REFUTED 1761, UNKNOWN 972, VERIFIED 0, crash 0
- EC cases: 587: VERIFIED 517, UNKNOWN 70, REFUTED 0, crash 0; UNKNOWN by reason: unparsed: 29, external call: 22, sqrt of non-monomial: 19
- 'error' rows (the text throws in Julia): 72: verdicts UNKNOWN 72; reasons unparsed: 72
- 0 false VERIFIED of 2733 non-EC cases: rule-of-three 95% upper bound on the false-VERIFIED rate about 3/2733 = 0.0011, for THIS mutant distribution only; it says nothing directly about real source keys.
- on the 'not EC' cases alone: 0 false VERIFIED of 2661, bound about 3/2661 = 0.0011 (same caveat).

- total cases: 3326 (ground truth: EC 587, error 72, not EC 2661, undecided 6)
- false VERIFIED: 0
- false REFUTED: 0
- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): 0
- crashes: 0
- UNKNOWN on an EC case: 70; UNKNOWN on a not-EC / Julia-error case: 972; correct VERIFIED / REFUTED: 2278; undecided: 6

| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| equiv | 299 | 299 | 0 | 0 | 0 | 0 | 0 | 0 |
| mutant | 639 | 509 | 0 | 0 | 0 | 18 | 112 | 0 |
| mutant2 | 275 | 186 | 0 | 0 | 0 | 1 | 88 | 0 |
| seed | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| surface | 364 | 284 | 0 | 0 | 0 | 51 | 29 | 0 |
| surface_mutant | 1738 | 989 | 0 | 0 | 0 | 0 | 743 | 6 |

| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| burgers_n | 153 | 89 | 0 | 0 | 0 | 7 | 57 | 0 |
| burgers_o | 156 | 91 | 0 | 0 | 0 | 5 | 59 | 1 |
| chandrashekar1d_o | 326 | 228 | 0 | 0 | 0 | 7 | 91 | 0 |
| chandrashekar2d_n | 384 | 271 | 0 | 0 | 0 | 7 | 106 | 0 |
| chandrashekar2d_o | 391 | 296 | 0 | 0 | 0 | 8 | 86 | 1 |
| ranocha1d_o | 315 | 197 | 0 | 0 | 0 | 5 | 111 | 2 |
| ranocha2d_n | 375 | 240 | 0 | 0 | 0 | 4 | 131 | 0 |
| ranocha2d_o | 382 | 271 | 0 | 0 | 0 | 8 | 103 | 0 |
| swe1d_o | 224 | 147 | 0 | 0 | 0 | 7 | 69 | 1 |
| swe2d_n | 310 | 219 | 0 | 0 | 0 | 6 | 85 | 0 |
| swe2d_o | 310 | 229 | 0 | 0 | 0 | 6 | 74 | 1 |

Per operator (mutants, two-edit mutants and equivalences; a two-edit mutant counts under both of its operators): ground truth / reader verdict.

| operator | cases | truth / verdict |
|---|---|---|
| commute | 43 | EC / VERIFIED: 43 |
| const_change | 81 | not EC / REFUTED: 62, not EC / UNKNOWN: 19 |
| drop_term | 119 | not EC / REFUTED: 102, not EC / UNKNOWN: 17 |
| dup_term | 98 | not EC / REFUTED: 77, not EC / UNKNOWN: 21 |
| gamma_change | 42 | not EC / REFUTED: 24, not EC / UNKNOWN: 18 |
| half_forms | 33 | EC / VERIFIED: 33 |
| lnmean_inv | 31 | not EC / REFUTED: 24, not EC / UNKNOWN: 7 |
| mean_arg_swap | 35 | EC / VERIFIED: 35 |
| mean_replace | 130 | not EC / REFUTED: 85, not EC / UNKNOWN: 45 |
| muladd_fma | 34 | EC / VERIFIED: 34 |
| reassociate | 11 | EC / VERIFIED: 11 |
| sign_flip | 148 | EC / UNKNOWN: 1, EC / VERIFIED: 10, not EC / REFUTED: 124, not EC / UNKNOWN: 13 |
| split_division | 3 | EC / VERIFIED: 3 |
| sqrt_of_square | 148 | EC / UNKNOWN: 19, EC / VERIFIED: 18, not EC / REFUTED: 10, not EC / UNKNOWN: 101 |
| sqrt_sq_positive | 36 | EC / VERIFIED: 36 |
| style_bare_tuple | 9 | EC / VERIFIED: 9 |
| style_cons2prim_fn | 9 | EC / VERIFIED: 9 |
| style_destructure | 11 | EC / VERIFIED: 11 |
| style_helper_avg | 11 | EC / VERIFIED: 11 |
| style_if_assign | 3 | EC / VERIFIED: 3 |
| style_ifelse | 3 | EC / VERIFIED: 3 |
| style_intdiv | 11 | EC / VERIFIED: 11 |
| style_let | 11 | EC / VERIFIED: 11 |
| style_over2 | 11 | EC / VERIFIED: 11 |
| style_rational | 11 | EC / VERIFIED: 11 |
| style_ternary | 3 | EC / VERIFIED: 3 |
| style_tuple | 11 | EC / VERIFIED: 11 |
| swap_lr | 143 | EC / VERIFIED: 1, not EC / REFUTED: 132, not EC / UNKNOWN: 10 |
| swap_n12 | 20 | not EC / REFUTED: 20 |
| swap_v12 | 71 | not EC / REFUTED: 65, not EC / UNKNOWN: 6 |
| vanishing_term | 121 | EC / VERIFIED: 1, not EC / REFUTED: 91, not EC / UNKNOWN: 29 |
| wrong_component | 37 | not EC / REFUTED: 35, not EC / UNKNOWN: 2 |

Surface variants (on seeds and on not-EC mutants): accepted = read to a VERIFIED / REFUTED or a no-witness UNKNOWN; refused = a refusal reason.

| variant | kind | accepted | refused (reason: count) |
|---|---|---|---|
| abcd_pres | preserving | 74 | denominator sign: 4, ln of non-monomial: 2, sqrt of non-monomial: 6 |
| abcd_trap | trap | 67 | denominator sign: 4, ln of non-monomial: 4, sqrt of non-monomial: 8 |
| abs2 | preserving | 0 | external call: 87 |
| bare_tuple_return | preserving | 66 | denominator sign: 5, ln of non-monomial: 1, sqrt of non-monomial: 4 |
| broadcast_dot | preserving | 0 | unparsed: 102 |
| dead_return | preserving | 19 | denominator sign: 2, sqrt of non-monomial: 3 |
| early_return_trap | trap | 22 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 2 |
| float32_literal_trap | trap | 62 | denominator sign: 4, ln of non-monomial: 2, sqrt of non-monomial: 7 |
| ifelse | preserving | 19 | denominator sign: 2, ln of non-monomial: 1, sqrt of non-monomial: 1 |
| intdiv_coef | preserving | 50 | denominator sign: 2, ln of non-monomial: 3, sqrt of non-monomial: 7 |
| intdiv_juxt_trap | trap | 63 | denominator sign: 7, sqrt of non-monomial: 11 |
| inv | preserving | 54 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 10 |
| juxt_pair | preserving | 79 | denominator sign: 5, sqrt of non-monomial: 10 |
| juxt_recip_trap | trap | 77 | denominator sign: 3, sqrt of non-monomial: 8 |
| juxt_sq_over | preserving | 56 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 8 |
| ldiv | preserving | 0 | unparsed: 70 |
| ldiv_trap | trap | 0 | unparsed: 69 |
| local_helper_pres | preserving | 0 | external call: 69 |
| local_helper_trap | trap | 0 | external call: 73 |
| local_value_call | trap | 0 | unparsed: 72 |
| negneg_pow | preserving | 50 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 14 |
| negpow_trap | trap | 62 | denominator sign: 4, sqrt of non-monomial: 11 |
| pow_m1 | preserving | 24 | ln of non-monomial: 3, sqrt of non-monomial: 1 |
| rat_coef | preserving | 70 | denominator sign: 4, sqrt of non-monomial: 8 |
| rat_slash | preserving | 58 | denominator sign: 2, sqrt of non-monomial: 9 |
| shadow_before_def | preserving | 43 | sqrt of non-monomial: 4 |
| shadow_between_uses_trap | trap | 21 | denominator sign: 1, sqrt of non-monomial: 1 |
| split_continued | preserving | 62 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 8 |
| split_statement_trap | trap | 72 | denominator sign: 4, sqrt of non-monomial: 8 |
| ternary | preserving | 20 | sqrt of non-monomial: 2 |
| ternary_ne | preserving | 18 | sqrt of non-monomial: 1 |
| ternary_trap | trap | 22 | denominator sign: 1, sqrt of non-monomial: 2 |
| tuple_return | preserving | 67 | denominator sign: 5, ln of non-monomial: 1, sqrt of non-monomial: 17 |

UNKNOWN on EC cases, by last operator and reason:

| operator / variant | reason | cases |
|---|---|---|
| abs2 | external call: abs2 | 13 |
| broadcast_dot | unparsed: operator .* | 20 |
| ldiv | unparsed: operator \ | 9 |
| local_helper_pres | external call: avg (a definition the reader did not index: case.jl) | 9 |
| sign_flip | sqrt of non-monomial | 1 |
| sqrt_of_square | sqrt of non-monomial | 18 |

Bad outcomes (false verdicts, crashes, re-check failures):


Undecided (excluded from the counts):

- 01653 burgers_o: ue_rr -> sqrt(ue_rr^2) at ('out', 1, 0)[1, 2, 1]; ue_rr -> sqrt(ue_rr^2) at ('out', 1, 0)[1, 1, 2, 2]; negpow_ (max residual None)
- 02056 chandrashekar2d_o: f4 -> sqrt(f4^2) at ('out', 1, 3)[]; negpow_trap (max residual None)
- 02430 ranocha1d_o: f1 -> sqrt(f1^2) at ('bbind', 1, 1)[1, 1]; negpow_trap (max residual None)
- 02448 ranocha1d_o: gamma - 1 -> 0.4 at ('bbind', 1, 2)[1, 2, 2, 2]; v1_ll -> sqrt(v1_ll^2) at ('bbind', 1, 0)[2, 2]; negpow_trap (max residual None)
- 02958 swe1d_o: f1 -> sqrt(f1^2) at ('out', 1, 0)[]; drop right term at ('bbind', 1, 1)[]; negpow_trap (max residual None)
- 03106 swe2d_o: f1 -> sqrt(f1^2) at ('out', 1, 0)[]; negpow_trap (max residual None)

## Batch B (1975 cases)

- non-EC cases (not EC + error): 1800: REFUTED 1183, UNKNOWN 617, VERIFIED 0, crash 0
- EC cases: 175: VERIFIED 162, UNKNOWN 13, REFUTED 0, crash 0; UNKNOWN by reason: type-specialised dispatch: 9, unparsed: 3, sqrt of non-monomial: 1
- 'error' rows (the text throws in Julia): 68: verdicts UNKNOWN 68; reasons external call: 68
- 0 false VERIFIED of 1800 non-EC cases: rule-of-three 95% upper bound on the false-VERIFIED rate about 3/1800 = 0.0017, for THIS mutant distribution only; it says nothing directly about real source keys.
- on the 'not EC' cases alone: 0 false VERIFIED of 1732, bound about 3/1732 = 0.0017 (same caveat).

- total cases: 1975 (ground truth: EC 175, error 68, not EC 1732)
- false VERIFIED: 0
- false REFUTED: 0
- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): 0
- crashes: 0
- UNKNOWN on an EC case: 13; UNKNOWN on a not-EC / Julia-error case: 617; correct VERIFIED / REFUTED: 1345; undecided: 0

| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| seed | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| surface | 242 | 197 | 0 | 0 | 0 | 12 | 33 | 0 |
| surface_mutant | 1722 | 1137 | 0 | 0 | 0 | 1 | 584 | 0 |

| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| burgers_n | 94 | 78 | 0 | 0 | 0 | 0 | 16 | 0 |
| burgers_o | 96 | 76 | 0 | 0 | 0 | 0 | 20 | 0 |
| chandrashekar1d_o | 191 | 127 | 0 | 0 | 0 | 1 | 63 | 0 |
| chandrashekar2d_n | 225 | 167 | 0 | 0 | 0 | 1 | 57 | 0 |
| chandrashekar2d_o | 231 | 162 | 0 | 0 | 0 | 2 | 67 | 0 |
| ranocha1d_o | 183 | 116 | 0 | 0 | 0 | 1 | 66 | 0 |
| ranocha2d_n | 227 | 157 | 0 | 0 | 0 | 1 | 69 | 0 |
| ranocha2d_o | 226 | 138 | 0 | 0 | 0 | 2 | 86 | 0 |
| swe1d_o | 132 | 77 | 0 | 0 | 0 | 2 | 53 | 0 |
| swe2d_n | 191 | 129 | 0 | 0 | 0 | 1 | 61 | 0 |
| swe2d_o | 179 | 118 | 0 | 0 | 0 | 2 | 59 | 0 |

Per operator (mutants, two-edit mutants and equivalences; a two-edit mutant counts under both of its operators): ground truth / reader verdict.

| operator | cases | truth / verdict |
|---|---|---|

Surface variants (on seeds and on not-EC mutants): accepted = read to a VERIFIED / REFUTED or a no-witness UNKNOWN; refused = a refusal reason.

| variant | kind | accepted | refused (reason: count) |
|---|---|---|---|
| avg_juxt | preserving | 93 | denominator sign: 4, ln of non-monomial: 2, sqrt of non-monomial: 8 |
| begin_block | preserving | 77 | denominator sign: 4, ln of non-monomial: 2, sqrt of non-monomial: 15 |
| blockcomment_pres | preserving | 70 | denominator sign: 4, sqrt of non-monomial: 6 |
| blockcomment_trap | trap | 77 | denominator sign: 1, helper argument sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 8 |
| comment_pres | preserving | 69 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 6 |
| comment_trap | trap | 78 | denominator sign: 3, ln of non-monomial: 1, sqrt of non-monomial: 3 |
| consts_dotlead | preserving | 94 | denominator sign: 5, sqrt of non-monomial: 14 |
| consts_f32 | preserving | 88 | denominator sign: 4, ln of non-monomial: 3, sqrt of non-monomial: 9 |
| consts_sci | preserving | 90 | ln of non-monomial: 3, sqrt of non-monomial: 10 |
| consts_trailing0 | preserving | 88 | denominator sign: 6, ln of non-monomial: 1, sqrt of non-monomial: 7 |
| dead_vector_trap | trap | 64 | denominator sign: 6, ln of non-monomial: 3, sqrt of non-monomial: 15 |
| dispatch_arity_pres | preserving | 81 | denominator sign: 5, ln of non-monomial: 1, sqrt of non-monomial: 7 |
| dispatch_float_trap | trap | 0 | type-specialised dispatch: 93 |
| dispatch_real_trap | trap | 0 | type-specialised dispatch: 83 |
| dispatch_type_pres | preserving | 0 | type-specialised dispatch: 93 |
| if_default_override | preserving | 16 | denominator sign: 1, sqrt of non-monomial: 2 |
| if_noelse | preserving | 33 | denominator sign: 2, ln of non-monomial: 1, sqrt of non-monomial: 5 |
| ilog_as_recip | preserving | 29 | denominator sign: 4, ln of non-monomial: 1, sqrt of non-monomial: 3 |
| implicit_return | preserving | 68 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 15 |
| opassign | preserving | 86 | denominator sign: 6, ln of non-monomial: 1, sqrt of non-monomial: 9 |
| pow_as_mul | preserving | 69 | denominator sign: 1, sqrt of non-monomial: 8 |
| scope_leak_error | trap | 0 | external call: 68 |
| semicolon_trap | trap | 85 | denominator sign: 3, sqrt of non-monomial: 8 |
| shortcircuit_return | preserving | 0 | unparsed: 27 |

UNKNOWN on EC cases, by last operator and reason:

| operator / variant | reason | cases |
|---|---|---|
| blockcomment_trap | sqrt of non-monomial | 1 |
| dispatch_type_pres | type-specialised dispatch: avg: avg(Integer, Integer) at case.jl:7; av | 9 |
| shortcircuit_return | unparsed: and used as a value | 3 |

Bad outcomes (false verdicts, crashes, re-check failures):


Undecided (excluded from the counts):


## Batch C (1703 cases)

- non-EC cases (not EC + error): 1386: REFUTED 952, UNKNOWN 434, VERIFIED 0, crash 0
- EC cases: 316: VERIFIED 284, UNKNOWN 32, REFUTED 0, crash 0; UNKNOWN by reason: unparsed: 15, external call: 8, sqrt of non-monomial: 5, type-specialised dispatch: 4
- 'error' rows (the text throws in Julia): 57: verdicts UNKNOWN 57; reasons external call: 34, unparsed: 23
- 0 false VERIFIED of 1386 non-EC cases: rule-of-three 95% upper bound on the false-VERIFIED rate about 3/1386 = 0.0022, for THIS mutant distribution only; it says nothing directly about real source keys.
- on the 'not EC' cases alone: 0 false VERIFIED of 1329, bound about 3/1329 = 0.0023 (same caveat).

- total cases: 1703 (ground truth: EC 316, error 57, not EC 1329, undecided 1)
- false VERIFIED: 0
- false REFUTED: 0
- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): 0
- crashes: 0
- UNKNOWN on an EC case: 32; UNKNOWN on a not-EC / Julia-error case: 434; correct VERIFIED / REFUTED: 1236; undecided: 1

| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| equiv | 132 | 132 | 0 | 0 | 0 | 0 | 0 | 0 |
| mutant | 347 | 285 | 0 | 0 | 0 | 5 | 57 | 0 |
| mutant2 | 100 | 75 | 0 | 0 | 0 | 0 | 25 | 0 |
| seed | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| surface | 262 | 205 | 0 | 0 | 0 | 27 | 30 | 0 |
| surface_mutant | 858 | 535 | 0 | 0 | 0 | 0 | 322 | 1 |

| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| chandrashekar3d_n | 434 | 315 | 0 | 0 | 0 | 9 | 110 | 0 |
| chandrashekar3d_o | 430 | 324 | 0 | 0 | 0 | 11 | 95 | 0 |
| ranocha3d_n | 407 | 303 | 0 | 0 | 0 | 6 | 98 | 0 |
| ranocha3d_o | 432 | 294 | 0 | 0 | 0 | 6 | 131 | 1 |

Per operator (mutants, two-edit mutants and equivalences; a two-edit mutant counts under both of its operators): ground truth / reader verdict.

| operator | cases | truth / verdict |
|---|---|---|
| commute | 16 | EC / VERIFIED: 16 |
| const_change | 29 | not EC / REFUTED: 20, not EC / UNKNOWN: 9 |
| drop_term | 47 | not EC / REFUTED: 43, not EC / UNKNOWN: 4 |
| dup_term | 53 | not EC / REFUTED: 44, not EC / UNKNOWN: 9 |
| gamma_change | 32 | not EC / REFUTED: 19, not EC / UNKNOWN: 13 |
| half_forms | 16 | EC / VERIFIED: 16 |
| lnmean_inv | 21 | not EC / REFUTED: 17, not EC / UNKNOWN: 4 |
| mean_arg_swap | 16 | EC / VERIFIED: 16 |
| mean_replace | 60 | not EC / REFUTED: 33, not EC / UNKNOWN: 27 |
| muladd_fma | 16 | EC / VERIFIED: 16 |
| reassociate | 14 | EC / VERIFIED: 14 |
| sign_flip | 44 | not EC / REFUTED: 40, not EC / UNKNOWN: 4 |
| split_division | 2 | EC / VERIFIED: 2 |
| sqrt_of_square | 47 | EC / UNKNOWN: 5, EC / VERIFIED: 13, not EC / REFUTED: 8, not EC / UNKNOWN: 21 |
| sqrt_sq_positive | 16 | EC / VERIFIED: 16 |
| style_bare_tuple | 4 | EC / VERIFIED: 4 |
| style_cons2prim_fn | 4 | EC / VERIFIED: 4 |
| style_destructure | 4 | EC / VERIFIED: 4 |
| style_helper_avg | 4 | EC / VERIFIED: 4 |
| style_intdiv | 4 | EC / VERIFIED: 4 |
| style_let | 4 | EC / VERIFIED: 4 |
| style_over2 | 4 | EC / VERIFIED: 4 |
| style_rational | 4 | EC / VERIFIED: 4 |
| style_tuple | 4 | EC / VERIFIED: 4 |
| swap_lr | 50 | not EC / REFUTED: 49, not EC / UNKNOWN: 1 |
| swap_n3 | 22 | not EC / REFUTED: 22 |
| swap_orient_branches | 10 | not EC / REFUTED: 10 |
| swap_v3 | 51 | not EC / REFUTED: 48, not EC / UNKNOWN: 3 |
| vanishing_term | 49 | not EC / REFUTED: 39, not EC / UNKNOWN: 10 |
| wrong_component | 32 | not EC / REFUTED: 30, not EC / UNKNOWN: 2 |

Surface variants (on seeds and on not-EC mutants): accepted = read to a VERIFIED / REFUTED or a no-witness UNKNOWN; refused = a refusal reason.

| variant | kind | accepted | refused (reason: count) |
|---|---|---|---|
| abcd_pres | preserving | 30 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 2 |
| abcd_trap | trap | 27 | denominator sign: 1, sqrt of non-monomial: 1 |
| abs2 | preserving | 0 | external call: 14 |
| avg_juxt | preserving | 15 | denominator sign: 2, ln of non-monomial: 1, sqrt of non-monomial: 2 |
| bare_tuple_return | preserving | 15 | denominator sign: 3, sqrt of non-monomial: 1 |
| begin_block | preserving | 20 | ln of non-monomial: 1, sqrt of non-monomial: 3 |
| blockcomment_pres | preserving | 24 | ln of non-monomial: 1, sqrt of non-monomial: 1 |
| blockcomment_trap | trap | 20 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 1 |
| broadcast_dot | preserving | 0 | unparsed: 19 |
| comment_pres | preserving | 29 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 4 |
| comment_trap | trap | 27 | ln of non-monomial: 1, sqrt of non-monomial: 1 |
| consts_dotlead | preserving | 17 | sqrt of non-monomial: 2 |
| consts_f32 | preserving | 20 | ln of non-monomial: 2, sqrt of non-monomial: 2 |
| consts_sci | preserving | 23 | denominator sign: 3, ln of non-monomial: 1, sqrt of non-monomial: 4 |
| consts_trailing0 | preserving | 26 | denominator sign: 1, ln of non-monomial: 1 |
| dead_vector_trap | trap | 12 | denominator sign: 1 |
| dispatch_arity_pres | preserving | 19 | denominator sign: 4, ln of non-monomial: 3, sqrt of non-monomial: 1 |
| dispatch_float_trap | trap | 0 | type-specialised dispatch: 26 |
| dispatch_real_trap | trap | 0 | type-specialised dispatch: 22 |
| dispatch_type_pres | preserving | 0 | type-specialised dispatch: 17 |
| float32_literal_trap | trap | 21 | denominator sign: 1, sqrt of non-monomial: 1 |
| ilog_as_recip | preserving | 13 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 1 |
| implicit_return | preserving | 8 |  |
| intdiv_coef | preserving | 20 | denominator sign: 1, ln of non-monomial: 1 |
| intdiv_juxt_trap | trap | 21 | ln of non-monomial: 2, sqrt of non-monomial: 2 |
| inv | preserving | 27 | denominator sign: 1 |
| juxt_pair | preserving | 16 | ln of non-monomial: 2, sqrt of non-monomial: 1 |
| juxt_recip_trap | trap | 25 | denominator sign: 2, ln of non-monomial: 1, sqrt of non-monomial: 1 |
| juxt_sq_over | preserving | 24 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 1 |
| ldiv | preserving | 0 | unparsed: 23 |
| ldiv_trap | trap | 0 | unparsed: 21 |
| local_helper_pres | preserving | 0 | external call: 24 |
| local_helper_trap | trap | 0 | external call: 29 |
| local_value_call | trap | 0 | unparsed: 23 |
| negneg_pow | preserving | 8 |  |
| negpow_trap | trap | 18 | ln of non-monomial: 1, sqrt of non-monomial: 2 |
| opassign | preserving | 36 | denominator sign: 1 |
| pow_as_mul | preserving | 14 |  |
| pow_m1 | preserving | 12 | sqrt of non-monomial: 1 |
| rat_coef | preserving | 33 | ln of non-monomial: 1, sqrt of non-monomial: 1 |
| rat_slash | preserving | 21 | ln of non-monomial: 1, sqrt of non-monomial: 1 |
| scope_leak_error | trap | 0 | external call: 34 |
| semicolon_trap | trap | 24 | denominator sign: 3, sqrt of non-monomial: 1 |
| shadow_before_def | preserving | 10 |  |
| shadow_between_uses_trap | trap | 11 | ln of non-monomial: 1 |
| split_continued | preserving | 27 | denominator sign: 3, sqrt of non-monomial: 3 |
| split_statement_trap | trap | 29 | ln of non-monomial: 4 |
| tuple_return | preserving | 10 | denominator sign: 3, ln of non-monomial: 5, sqrt of non-monomial: 2 |

UNKNOWN on EC cases, by last operator and reason:

| operator / variant | reason | cases |
|---|---|---|
| abs2 | external call: abs2 | 4 |
| broadcast_dot | unparsed: operator .* | 8 |
| dispatch_type_pres | type-specialised dispatch: avg: avg(Integer, Integer) at case.jl:7; av | 4 |
| ldiv | unparsed: operator \ | 7 |
| local_helper_pres | external call: avg (a definition the reader did not index: case.jl) | 4 |
| sqrt_of_square | sqrt of non-monomial | 5 |

Bad outcomes (false verdicts, crashes, re-check failures):


Undecided (excluded from the counts):

- 01408 ranocha3d_o: f2 -> sqrt(f2^2) at ('out', 3, 1)[]; negpow_trap (max residual None)
