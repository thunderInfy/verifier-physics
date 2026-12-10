# Round-2 review counts (toys only, blind)

Generator: `benchmark/ec_s4/review_r2/` (seeds, 13 mutation operators, 7 equivalence rewrites, 12 printing styles,
33 surface variants). Ground truth from the trees (`r2_truth.py`), never from the Julia text. Reader: the tree at the
start of this branch (main at 22672c9), certificates re-checked (`ec_recheck`). Command:

    uv run python benchmark/ec_s4/review_r2/r2_run.py --out /tmp/w1052-full.jsonl --summary /tmp/w1052-full-summary.json

## Before any fix (counted 2026-12-10, committed before any reader change)

How 'needless UNKNOWN' was judged (by hand, from the reason table below): an UNKNOWN on an EC case is needless when
no rule of READER_RULES.md requires the refusal. Required here: `abs2` (C11, unknown function), broadcast `.*` (C12),
`\` (R0.6/D8 list), a nested local function (C12; refused as a definition the index did not read, D7), and sqrt of
a non-monomial or of a square of a signed or composite quantity (N1). **Needless: 19** = 15 'unparsed: // of
non-literals' (the parser gives `//` the precedence of `*` and `/`; Julia gives it a higher one, so `x * 1//2` and
`x / 4//2` are refused) + 4 'unparsed: unexpected )' (a 1-tuple `(x,)` return).

The 19 're-check failed' cases are reader REFUTEDs that are right (the ground truth says not EC) but whose witness
the independent re-check could not evaluate, so the reader reported UNKNOWN. Cause: at a consistency witness,
`ln_mean(x, y)` with x and y formally equal but computed by different trace nodes (e.g. `rho` and `(2rho^2 / 2rho)`)
is evaluated by the reader with its extension value (H3), while the re-check's interval evaluation uses the
extension only when both arguments are the same node or the same exact point; its fixed-point division gives a
non-point interval, so ln x - ln y contains 0.

- total cases: 3326 (ground truth: EC 587, error 72, not EC 2661, undecided 6)
- false VERIFIED: 0
- false REFUTED: 0
- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): 19
- crashes: 0
- UNKNOWN on an EC case: 89; UNKNOWN on a not-EC / Julia-error case: 1030; correct VERIFIED / REFUTED: 2182; undecided: 6

| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| equiv | 299 | 293 | 0 | 0 | 0 | 6 | 0 | 0 |
| mutant | 639 | 508 | 0 | 0 | 0 | 18 | 113 | 0 |
| mutant2 | 275 | 185 | 0 | 0 | 0 | 1 | 89 | 0 |
| seed | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| surface | 364 | 271 | 0 | 0 | 0 | 64 | 29 | 0 |
| surface_mutant | 1738 | 914 | 0 | 0 | 19 | 0 | 799 | 6 |

| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| burgers_n | 153 | 82 | 0 | 0 | 0 | 9 | 62 | 0 |
| burgers_o | 156 | 82 | 0 | 0 | 0 | 7 | 66 | 1 |
| chandrashekar1d_o | 326 | 221 | 0 | 0 | 0 | 10 | 95 | 0 |
| chandrashekar2d_n | 384 | 261 | 0 | 0 | 6 | 9 | 108 | 0 |
| chandrashekar2d_o | 391 | 288 | 0 | 0 | 5 | 9 | 88 | 1 |
| ranocha1d_o | 315 | 191 | 0 | 0 | 1 | 7 | 114 | 2 |
| ranocha2d_n | 375 | 227 | 0 | 0 | 4 | 7 | 137 | 0 |
| ranocha2d_o | 382 | 253 | 0 | 0 | 3 | 9 | 117 | 0 |
| swe1d_o | 224 | 140 | 0 | 0 | 0 | 8 | 75 | 1 |
| swe2d_n | 310 | 215 | 0 | 0 | 0 | 7 | 88 | 0 |
| swe2d_o | 310 | 222 | 0 | 0 | 0 | 7 | 80 | 1 |

Per operator (mutants, two-edit mutants and equivalences; a two-edit mutant counts under both of its operators): ground truth / reader verdict.

| operator | cases | truth / verdict |
|---|---|---|
| commute | 43 | EC / UNKNOWN: 1, EC / VERIFIED: 42 |
| const_change | 81 | not EC / REFUTED: 61, not EC / UNKNOWN: 20 |
| drop_term | 119 | not EC / REFUTED: 102, not EC / UNKNOWN: 17 |
| dup_term | 98 | not EC / REFUTED: 77, not EC / UNKNOWN: 21 |
| gamma_change | 42 | not EC / REFUTED: 22, not EC / UNKNOWN: 20 |
| half_forms | 33 | EC / UNKNOWN: 3, EC / VERIFIED: 30 |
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
| style_tuple | 11 | EC / UNKNOWN: 2, EC / VERIFIED: 9 |
| swap_lr | 143 | EC / VERIFIED: 1, not EC / REFUTED: 132, not EC / UNKNOWN: 10 |
| swap_n12 | 20 | not EC / REFUTED: 20 |
| swap_v12 | 71 | not EC / REFUTED: 65, not EC / UNKNOWN: 6 |
| vanishing_term | 121 | EC / VERIFIED: 1, not EC / REFUTED: 91, not EC / UNKNOWN: 29 |
| wrong_component | 37 | not EC / REFUTED: 35, not EC / UNKNOWN: 2 |

Surface variants (on seeds and on not-EC mutants): accepted = read to a VERIFIED / REFUTED or a no-witness UNKNOWN; refused = a refusal reason.

| variant | kind | accepted | refused (reason: count) |
|---|---|---|---|
| abcd_pres | preserving | 71 | denominator sign: 4, ln of non-monomial: 2, re-check failed: 3, sqrt of non-monomial: 6 |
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
| juxt_sq_over | preserving | 43 | denominator sign: 1, ln of non-monomial: 1, re-check failed: 13, sqrt of non-monomial: 8 |
| ldiv | preserving | 0 | unparsed: 70 |
| ldiv_trap | trap | 0 | unparsed: 69 |
| local_helper_pres | preserving | 0 | external call: 69 |
| local_helper_trap | trap | 0 | external call: 73 |
| local_value_call | trap | 0 | unparsed: 72 |
| negneg_pow | preserving | 50 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 14 |
| negpow_trap | trap | 62 | denominator sign: 4, sqrt of non-monomial: 11 |
| pow_m1 | preserving | 21 | ln of non-monomial: 3, re-check failed: 3, sqrt of non-monomial: 1 |
| rat_coef | preserving | 70 | denominator sign: 4, sqrt of non-monomial: 8 |
| rat_slash | preserving | 0 | unparsed: 69 |
| shadow_before_def | preserving | 43 | sqrt of non-monomial: 4 |
| shadow_between_uses_trap | trap | 21 | denominator sign: 1, sqrt of non-monomial: 1 |
| split_continued | preserving | 62 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 8 |
| split_statement_trap | trap | 72 | denominator sign: 4, sqrt of non-monomial: 8 |
| ternary | preserving | 20 | sqrt of non-monomial: 2 |
| ternary_ne | preserving | 18 | sqrt of non-monomial: 1 |
| ternary_trap | trap | 22 | denominator sign: 1, sqrt of non-monomial: 2 |
| tuple_return | preserving | 53 | denominator sign: 5, ln of non-monomial: 1, sqrt of non-monomial: 12, unparsed: 19 |

UNKNOWN on EC cases, by last operator and reason:

| operator / variant | reason | cases |
|---|---|---|
| abs2 | external call: abs2 | 13 |
| broadcast_dot | unparsed: operator .* | 20 |
| commute | unparsed: // of non-literals | 1 |
| half_forms | unparsed: // of non-literals | 3 |
| ldiv | unparsed: operator \ | 9 |
| local_helper_pres | external call: avg (a definition the reader did not index: case.jl) | 9 |
| rat_slash | unparsed: // of non-literals | 11 |
| sign_flip | sqrt of non-monomial | 1 |
| sqrt_of_square | sqrt of non-monomial | 18 |
| style_tuple | unparsed: flux_case: line 8: unexpected ')' | 2 |
| tuple_return | unparsed: flux_case: line 8: unexpected ')' | 2 |

Bad outcomes (false verdicts, crashes, re-check failures):

- 01925 recheck_failed: sign_flip + juxt_sq_over on chandrashekar2d_o (add -> sub at ('bbind', 1, 3)[]; juxt_sq_over)
- 02037 recheck_failed: gamma_change + juxt_sq_over on chandrashekar2d_o (gamma - 1 -> 0.4 at ('bind', 10)[1, 2, 1]; juxt_sq_over)
- 02065 recheck_failed: wrong_component + abcd_pres on chandrashekar2d_o (swap out[1] components 3 and 4; abcd_pres)
- 02070 recheck_failed: wrong_component + wrong_component + pow_m1 on chandrashekar2d_o (swap out[1] components 3 and 4; swap out[2] components 2 and 3; pow_m1)
- 02105 recheck_failed: sqrt_of_square + gamma_change + juxt_sq_over on chandrashekar2d_o (beta_ll -> sqrt(beta_ll^2) at ('bind', 5)[2]; gamma - 1 -> gamma at ('bind', 10)[1, 2, 1]; juxt_sq_o)
- 02122 recheck_failed: sign_flip + pow_m1 on chandrashekar2d_n (sub -> add at ('bind', 10)[]; pow_m1)
- 02192 recheck_failed: lnmean_inv + abcd_pres on chandrashekar2d_n (log -> ilog at ('bind', 4)[]; abcd_pres)
- 02199 recheck_failed: const_change + abcd_pres on chandrashekar2d_n (const 1/2 -> 1/3 at ('bind', 10)[1, 1]; abcd_pres)
- 02205 recheck_failed: const_change + juxt_sq_over on chandrashekar2d_n (const 1/2 -> 1/3 at ('bind', 8)[1, 1]; juxt_sq_over)
- 02224 recheck_failed: dup_term + pow_m1 on chandrashekar2d_n (duplicate right term at ('bind', 10)[]; pow_m1)
- 02227 recheck_failed: dup_term + juxt_sq_over on chandrashekar2d_n (duplicate right term at ('bbind', 'n', 3)[]; juxt_sq_over)
- 02423 recheck_failed: vanishing_term + juxt_sq_over on ranocha1d_o (add (gamma - 7/5) * rho_ll * v1_rr to out[1][0]; juxt_sq_over)
- 02490 recheck_failed: sign_flip + juxt_sq_over on ranocha2d_o (negate f4 at ('out', 1, 3)[]; juxt_sq_over)
- 02522 recheck_failed: swap_v12 + juxt_sq_over on ranocha2d_o (v2_ll -> v1_ll at ('bind', 5)[2, 2, 1]; juxt_sq_over)
- 02577 recheck_failed: drop_term + juxt_sq_over on ranocha2d_o (drop subtracted term at ('bbind', 1, 3)[1, 2, 2, 2]; juxt_sq_over)
- 02749 recheck_failed: mean_replace + juxt_sq_over on ranocha2d_n (mean arith -> prod at ('bind', 4)[]; juxt_sq_over)
- 02764 recheck_failed: lnmean_inv + juxt_sq_over on ranocha2d_n (ilog -> log at ('bind', 1)[2]; juxt_sq_over)
- 02803 recheck_failed: dup_term + juxt_sq_over on ranocha2d_n (duplicate right term at ('bind', 6)[]; juxt_sq_over)
- 02889 recheck_failed: dup_term + wrong_component + juxt_sq_over on ranocha2d_n (duplicate right term at ('bind', 7)[]; swap out[n] components 3 and 4; juxt_sq_over)

Undecided (excluded from the counts):

- 01653 burgers_o: ue_rr -> sqrt(ue_rr^2) at ('out', 1, 0)[1, 2, 1]; ue_rr -> sqrt(ue_rr^2) at ('out', 1, 0)[1, 1, 2, 2]; negpow_ (max residual None)
- 02056 chandrashekar2d_o: f4 -> sqrt(f4^2) at ('out', 1, 3)[]; negpow_trap (max residual None)
- 02430 ranocha1d_o: f1 -> sqrt(f1^2) at ('bbind', 1, 1)[1, 1]; negpow_trap (max residual None)
- 02448 ranocha1d_o: gamma - 1 -> 0.4 at ('bbind', 1, 2)[1, 2, 2, 2]; v1_ll -> sqrt(v1_ll^2) at ('bbind', 1, 0)[2, 2]; negpow_trap (max residual None)
- 02958 swe1d_o: f1 -> sqrt(f1^2) at ('out', 1, 0)[]; drop right term at ('bbind', 1, 1)[]; negpow_trap (max residual None)
- 03106 swe2d_o: f1 -> sqrt(f1^2) at ('out', 1, 0)[]; negpow_trap (max residual None)

## Batch B, before any fix for it (counted 2026-12-10)

Added after the batch A count because batch A found no false verdict and we wanted harder surface traps (comments,
semicolons, dispatch, scope, short-circuit, exotic literals; see `r2_surface.PRESERVING_B` / `TRAPS_B`). Run on the
reader with the three batch-A fixes (commits e0409a6, e9c4d39, 82fbe3e), on the 11 seeds and on two random B
variants of each not-EC mutant of batch A:

    uv run python benchmark/ec_s4/review_r2/r2_run.py --batch B --out /tmp/w1052-batchb.jsonl

Needless UNKNOWN: 3, all `orientation == 1 && return ...` ('unparsed: and used as a value'). READER_RULES C6 reads
orientation branches written as if / ternary / ifelse only, so reading `&&` would extend the surface (a rule
change); not fixed, listed. The blockcomment_trap UNKNOWN on an EC case is a sqrt of a non-monomial in the
mutant (required).

- total cases: 1975 (ground truth: EC 175, error 68, not EC 1732)
- false VERIFIED: 0
- false REFUTED: 0
- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): 0
- crashes: 0
- UNKNOWN on an EC case: 4; UNKNOWN on a not-EC / Julia-error case: 407; correct VERIFIED / REFUTED: 1564; undecided: 0

| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| seed | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| surface | 242 | 224 | 0 | 0 | 0 | 3 | 15 | 0 |
| surface_mutant | 1722 | 1329 | 0 | 0 | 0 | 1 | 392 | 0 |

| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| burgers_n | 94 | 78 | 0 | 0 | 0 | 0 | 16 | 0 |
| burgers_o | 96 | 76 | 0 | 0 | 0 | 0 | 20 | 0 |
| chandrashekar1d_o | 191 | 155 | 0 | 0 | 0 | 0 | 36 | 0 |
| chandrashekar2d_n | 225 | 201 | 0 | 0 | 0 | 0 | 24 | 0 |
| chandrashekar2d_o | 231 | 178 | 0 | 0 | 0 | 1 | 52 | 0 |
| ranocha1d_o | 183 | 138 | 0 | 0 | 0 | 0 | 45 | 0 |
| ranocha2d_n | 227 | 184 | 0 | 0 | 0 | 0 | 43 | 0 |
| ranocha2d_o | 226 | 168 | 0 | 0 | 0 | 1 | 57 | 0 |
| swe1d_o | 132 | 87 | 0 | 0 | 0 | 1 | 44 | 0 |
| swe2d_n | 191 | 155 | 0 | 0 | 0 | 0 | 36 | 0 |
| swe2d_o | 179 | 144 | 0 | 0 | 0 | 1 | 34 | 0 |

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
| dispatch_float_trap | trap | 74 | denominator sign: 5, helper argument sign: 1, ln of non-monomial: 2, sqrt of non-monomial: 11 |
| dispatch_real_trap | trap | 69 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 9 |
| dispatch_type_pres | preserving | 81 | denominator sign: 2, ln of non-monomial: 2, sqrt of non-monomial: 8 |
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
| shortcircuit_return | unparsed: and used as a value | 3 |

Bad outcomes (false verdicts, crashes, re-check failures):


Undecided (excluded from the counts):


## After the fixes (batches A and B together, counted 2026-12-10)

    uv run python benchmark/ec_s4/review_r2/r2_run.py --batch AB --out /tmp/w1052-after.jsonl

The AB run draws its sites from one RNG stream over both variant lists, so its cases are a different sample from
the A and B runs above (same seeds, operators and variants). Fixes (each with a regression test in
`tests/test_ec_s4_reader_r2.py`): e0409a6 (re-check: ln_mean extension for formally equal arguments; the 19
're-check failed'), e9c4d39 (`//` precedence; 15 needless UNKNOWNs), 82fbe3e (1-tuple `(x,)`; 4 needless). No false
VERIFIED or false REFUTED was found in either batch, so none needed fixing. Remaining UNKNOWNs on EC cases are
required by the rules, except the 3 short-circuit returns (C6 surface; listed, not fixed).

- total cases: 3567 (ground truth: EC 762, error 79, not EC 2724, undecided 2)
- false VERIFIED: 0
- false REFUTED: 0
- REFUTED/VERIFIED without a re-checked certificate (reported as UNKNOWN 're-check failed'): 0
- crashes: 0
- UNKNOWN on an EC case: 78; UNKNOWN on a not-EC / Julia-error case: 853; correct VERIFIED / REFUTED: 2634; undecided: 2

| group | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| equiv | 299 | 299 | 0 | 0 | 0 | 0 | 0 | 0 |
| mutant | 639 | 499 | 0 | 0 | 0 | 22 | 118 | 0 |
| mutant2 | 275 | 191 | 0 | 0 | 0 | 1 | 83 | 0 |
| seed | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| surface | 617 | 514 | 0 | 0 | 0 | 55 | 48 | 0 |
| surface_mutant | 1726 | 1120 | 0 | 0 | 0 | 0 | 604 | 2 |

| seed | cases | ok | false V | false R | re-check failed | UNKNOWN (EC) | UNKNOWN (not EC) | undecided |
|---|---|---|---|---|---|---|---|---|
| burgers_n | 163 | 117 | 0 | 0 | 0 | 7 | 39 | 0 |
| burgers_o | 165 | 115 | 0 | 0 | 0 | 5 | 43 | 2 |
| chandrashekar1d_o | 352 | 257 | 0 | 0 | 0 | 7 | 88 | 0 |
| chandrashekar2d_n | 416 | 314 | 0 | 0 | 0 | 10 | 92 | 0 |
| chandrashekar2d_o | 424 | 316 | 0 | 0 | 0 | 9 | 99 | 0 |
| ranocha1d_o | 335 | 239 | 0 | 0 | 0 | 7 | 89 | 0 |
| ranocha2d_n | 396 | 294 | 0 | 0 | 0 | 5 | 97 | 0 |
| ranocha2d_o | 413 | 285 | 0 | 0 | 0 | 5 | 123 | 0 |
| swe1d_o | 239 | 178 | 0 | 0 | 0 | 8 | 53 | 0 |
| swe2d_n | 327 | 259 | 0 | 0 | 0 | 8 | 60 | 0 |
| swe2d_o | 337 | 260 | 0 | 0 | 0 | 7 | 70 | 0 |

Per operator (mutants, two-edit mutants and equivalences; a two-edit mutant counts under both of its operators): ground truth / reader verdict.

| operator | cases | truth / verdict |
|---|---|---|
| commute | 43 | EC / VERIFIED: 43 |
| const_change | 75 | not EC / REFUTED: 57, not EC / UNKNOWN: 18 |
| drop_term | 110 | EC / VERIFIED: 1, not EC / REFUTED: 97, not EC / UNKNOWN: 12 |
| dup_term | 93 | EC / VERIFIED: 1, not EC / REFUTED: 76, not EC / UNKNOWN: 16 |
| gamma_change | 44 | not EC / REFUTED: 26, not EC / UNKNOWN: 18 |
| half_forms | 33 | EC / VERIFIED: 33 |
| lnmean_inv | 31 | not EC / REFUTED: 24, not EC / UNKNOWN: 7 |
| mean_arg_swap | 35 | EC / VERIFIED: 35 |
| mean_replace | 138 | EC / VERIFIED: 2, not EC / REFUTED: 89, not EC / UNKNOWN: 47 |
| muladd_fma | 34 | EC / VERIFIED: 34 |
| reassociate | 11 | EC / VERIFIED: 11 |
| sign_flip | 154 | EC / UNKNOWN: 1, EC / VERIFIED: 10, not EC / REFUTED: 130, not EC / UNKNOWN: 13 |
| split_division | 3 | EC / VERIFIED: 3 |
| sqrt_of_square | 156 | EC / UNKNOWN: 23, EC / VERIFIED: 18, not EC / REFUTED: 15, not EC / UNKNOWN: 100 |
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
| swap_lr | 136 | EC / VERIFIED: 1, not EC / REFUTED: 125, not EC / UNKNOWN: 10 |
| swap_n12 | 24 | not EC / REFUTED: 22, not EC / UNKNOWN: 2 |
| swap_v12 | 82 | not EC / REFUTED: 78, not EC / UNKNOWN: 4 |
| vanishing_term | 114 | EC / VERIFIED: 1, not EC / REFUTED: 79, not EC / UNKNOWN: 34 |
| wrong_component | 32 | not EC / REFUTED: 29, not EC / UNKNOWN: 3 |

Surface variants (on seeds and on not-EC mutants): accepted = read to a VERIFIED / REFUTED or a no-witness UNKNOWN; refused = a refusal reason.

| variant | kind | accepted | refused (reason: count) |
|---|---|---|---|
| abcd_pres | preserving | 57 | denominator sign: 1, sqrt of non-monomial: 6 |
| abcd_trap | trap | 40 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 3 |
| abs2 | preserving | 0 | external call: 35 |
| avg_juxt | preserving | 45 | denominator sign: 1, sqrt of non-monomial: 4 |
| bare_tuple_return | preserving | 38 | denominator sign: 2, sqrt of non-monomial: 2 |
| begin_block | preserving | 57 | sqrt of non-monomial: 9 |
| blockcomment_pres | preserving | 37 | denominator sign: 1, ln of non-monomial: 3, sqrt of non-monomial: 2 |
| blockcomment_trap | trap | 40 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 8 |
| broadcast_dot | preserving | 0 | unparsed: 57 |
| comment_pres | preserving | 32 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 4 |
| comment_trap | trap | 48 | denominator sign: 1, ln of non-monomial: 4, sqrt of non-monomial: 1 |
| consts_dotlead | preserving | 38 | denominator sign: 1, sqrt of non-monomial: 7 |
| consts_f32 | preserving | 36 | denominator sign: 8, ln of non-monomial: 1, sqrt of non-monomial: 4 |
| consts_sci | preserving | 51 | denominator sign: 1, ln of non-monomial: 2, sqrt of non-monomial: 10 |
| consts_trailing0 | preserving | 50 | denominator sign: 4, sqrt of non-monomial: 8 |
| dead_return | preserving | 11 | sqrt of non-monomial: 2 |
| dead_vector_trap | trap | 36 | denominator sign: 1, sqrt of non-monomial: 3 |
| dispatch_arity_pres | preserving | 39 | denominator sign: 5, sqrt of non-monomial: 5 |
| dispatch_float_trap | trap | 27 | denominator sign: 3, ln of non-monomial: 4, sqrt of non-monomial: 4 |
| dispatch_real_trap | trap | 32 | denominator sign: 5, ln of non-monomial: 4, sqrt of non-monomial: 2 |
| dispatch_type_pres | preserving | 36 | denominator sign: 2, sqrt of non-monomial: 2 |
| early_return_trap | trap | 13 | sqrt of non-monomial: 1 |
| float32_literal_trap | trap | 39 | denominator sign: 5, ln of non-monomial: 1, sqrt of non-monomial: 2 |
| if_default_override | preserving | 9 | denominator sign: 2, sqrt of non-monomial: 1 |
| if_noelse | preserving | 12 | denominator sign: 2, sqrt of non-monomial: 2 |
| ifelse | preserving | 15 | sqrt of non-monomial: 1 |
| ilog_as_recip | preserving | 15 |  |
| implicit_return | preserving | 31 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 3 |
| intdiv_coef | preserving | 39 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 5 |
| intdiv_juxt_trap | trap | 49 | ln of non-monomial: 2, sqrt of non-monomial: 6 |
| inv | preserving | 36 | denominator sign: 3, sqrt of non-monomial: 6 |
| juxt_pair | preserving | 55 | ln of non-monomial: 1, sqrt of non-monomial: 6 |
| juxt_recip_trap | trap | 45 | denominator sign: 4, sqrt of non-monomial: 4 |
| juxt_sq_over | preserving | 44 | denominator sign: 1, sqrt of non-monomial: 5 |
| ldiv | preserving | 0 | unparsed: 48 |
| ldiv_trap | trap | 0 | unparsed: 50 |
| local_helper_pres | preserving | 0 | external call: 44 |
| local_helper_trap | trap | 0 | external call: 46 |
| local_value_call | trap | 0 | unparsed: 28 |
| negneg_pow | preserving | 40 | ln of non-monomial: 1, sqrt of non-monomial: 3 |
| negpow_trap | trap | 39 | sqrt of non-monomial: 5 |
| opassign | preserving | 50 | denominator sign: 3, ln of non-monomial: 1, sqrt of non-monomial: 4 |
| pow_as_mul | preserving | 43 | sqrt of non-monomial: 7 |
| pow_m1 | preserving | 13 | denominator sign: 1, ln of non-monomial: 1 |
| rat_coef | preserving | 44 | denominator sign: 4, ln of non-monomial: 2, sqrt of non-monomial: 2 |
| rat_slash | preserving | 39 | denominator sign: 2, ln of non-monomial: 1, sqrt of non-monomial: 3 |
| scope_leak_error | trap | 0 | external call: 51 |
| semicolon_trap | trap | 42 | denominator sign: 3, ln of non-monomial: 1, sqrt of non-monomial: 6 |
| shadow_before_def | preserving | 32 | denominator sign: 1, sqrt of non-monomial: 3 |
| shadow_between_uses_trap | trap | 7 | sqrt of non-monomial: 2 |
| shortcircuit_return | preserving | 0 | unparsed: 15 |
| split_continued | preserving | 43 | denominator sign: 1, ln of non-monomial: 1, sqrt of non-monomial: 3 |
| split_statement_trap | trap | 46 | denominator sign: 3, ln of non-monomial: 2, sqrt of non-monomial: 6 |
| ternary | preserving | 10 | denominator sign: 1, sqrt of non-monomial: 1 |
| ternary_ne | preserving | 9 | ln of non-monomial: 1 |
| ternary_trap | trap | 20 | ln of non-monomial: 2 |
| tuple_return | preserving | 42 | ln of non-monomial: 1, sqrt of non-monomial: 4 |

UNKNOWN on EC cases, by last operator and reason:

| operator / variant | reason | cases |
|---|---|---|
| abs2 | external call: abs2 | 13 |
| broadcast_dot | unparsed: operator .* | 20 |
| ldiv | unparsed: operator \ | 10 |
| local_helper_pres | external call: avg (a definition the reader did not index: case.jl) | 9 |
| shortcircuit_return | unparsed: and used as a value | 3 |
| sign_flip | sqrt of non-monomial | 1 |
| sqrt_of_square | sqrt of non-monomial | 22 |

Bad outcomes (false verdicts, crashes, re-check failures):


Undecided (excluded from the counts):

- 01898 burgers_o: ue_ll -> sqrt(ue_ll^2) at ('out', 1, 0)[1, 1, 2, 1]; ue_rr -> ue_ll at ('out', 1, 0)[1, 1, 2, 2]; negpow_trap (max residual None)
- 01926 burgers_o: negate ue_rr at ('out', 1, 0)[1, 2, 1]; ue_rr -> sqrt(ue_rr^2) at ('out', 1, 0)[1, 1, 2, 2]; negpow_trap (max residual None)
