# Reader v4 STEP 2 check after A1 (the @muladd pre-pass), on top of A5

Bar (plan entry 20261211T022333Z, STEP 2; entry 20261211T054301Z, part 10): false VERIFIED = false REFUTED = 0 with v4 (the A1 pre-pass benchmark/ec_s4/v4/muladd_prepass.py, then the v4 reader benchmark/ec_s4/v4/reader, unchanged since A5) on every existing toy and mutation set and on the A1 toys; every verdict that differs from the frozen reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad) or from the previous v4 state (A5: this file and out/toys.json as of the A5 commits) is listed. The A5 version of this page is in the git history of this file.

| set | cases | false VERIFIED | false REFUTED | crash | changed vs frozen | changed vs previous v4 |
|---|---|---|---|---|---|---|
| A1 toys (new) | 31 | 0 | 0 | 0 | 15 | - |
| A5 toys | 23 | 0 | 0 | 0 | 23 | 0 |
| A3' toys | 37 | 0 | 0 | 0 | 0 | 0 |
| frozen reader's @muladd / @fastmath toy files (every flux* key, PRIMARY and S) | 12 | - | - | 0 | 0 | - |
| frozen reader's own tests (test_ec_s4_reader.py, test_ec_s4_reader_adversarial.py, test_ec_s4_reader_r2.py, test_ec_s4_reader_refreeze.py), on the v4 reader modules | 272 passed in 27.99s | - | - | - | 0 failing | - |
| C3 round (counted; reader alone), through the pre-pass | 189 | 0; 0 | 0; 0 | 0 | 0 | 0 |
| mutation round 2, batch A, through the pre-pass | 3326 | 0 | 0 | 0 | 0 | 0 |
| mutation round 2, batch B, through the pre-pass | 1975 | 0 | 0 | 0 | 0 | 0 |
| mutation round 2, batch C, through the pre-pass | 1703 | 0 | 0 | 0 | 0 | 0 |

C3 and round 2 had 0 changes against the frozen reader in the A5 state, so their change against the previous v4 state is their change against the frozen reader. A1 and A5 toys: the expected verdict is the truth (entries 20261211T054301Z, 20261211T030746Z); A3' toys: the expectations of make_toys.py. C3: truth from CASES.json; round 2: r2_truth labels (exact evaluation), outcomes by r2_run.classify. The A5 toy M2 still differs from its expectation in the reason code only (UNKNOWN as expected), as reported at A5.

## Pre-pass state on the existing sets

- A5 and A3' toys: {'inactive': 60}; C3: {'inactive': 189}; round 2: no case holds a `@muladd` macro (its explicit muladd/fma calls are read by the reader as before, [fn:muladd]), so the pre-pass is inactive on every case.
- frozen toy files: euler_1d_muladd.jl refused (@fastmath inside a @muladd scope; no `using MuladdMacro` or `using|import MuladdMacro: @muladd` in src/), so its keys keep the frozen verdicts and reasons; euler_1d_fastmath.jl inactive.

## Verdicts changed versus the frozen reader

- A1 toy file_wrapper (T1): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy block_wrapper_with_defs (T2): frozen UNKNOWN (arithmetic macro: @muladd (block level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy function_level (T3): frozen UNKNOWN (arithmetic macro: @muladd (function level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy expression_level (T4): frozen UNKNOWN (arithmetic macro: @muladd (expression level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy explicit_in_scope (T5): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy all_files_wrapped (T6): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy using_selective (T7): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy negative_third_arg_correct (T8): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy nested_explicit (T9): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy statement_block_in_body (T10): frozen UNKNOWN (arithmetic macro: @muladd (expression level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy wrong_flux_wrapper (T11): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 REFUTED [helper:math, macro:muladd, overload:package-math]
- A1 toy wrong_sign_explicit (T12): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 REFUTED [helper:math, macro:muladd, overload:package-math]
- A1 toy nested_muladd_macro (T15): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 VERIFIED [helper:math, macro:muladd, overload:package-math]
- A1 toy g0_float_claim (M7): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 UNKNOWN (G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there) [helper:math, macro:muladd, overload:package-math]
- A1 toy args_permuted (M14): frozen UNKNOWN (arithmetic macro: @muladd (file level)) -> v4 REFUTED [helper:math, macro:muladd, overload:package-math]

Each is UNKNOWN -> decided on an A1 toy, as the entry expected, except M7 (UNKNOWN 'arithmetic macro' -> UNKNOWN 'G0'), which is the G0 refusal the entry expected. On every existing toy, test and case: none (A5 toys: the A5 changes, 0 moved since).

## Mutation round on the pre-pass

23 of 27 mutants of muladd_prepass.py killed by the 31 A1 toys (table: out/PREPASS_MUTATION.md). Survivors, and what each means:
- splat_ok (a splat or keyword in muladd's arguments not refused): the splat/keyword check is never the deciding one: M16's `muladd(args...)` is also refused for having one argument. No toy has three positional arguments with a splat (`muladd(a, b, c...)`), which only this check refuses.
- tag_key_only (only the key's method counted as read (helpers, reached methods not)): no toy has a scope that covers a function the key reaches (cons2prim, a helper) without covering the key's own method; with this mutant such a verdict would miss [macro:muladd]. The tag rule's use of static.reachable / helpers / constructors is untested by a toy.
- scope_one_token (an expression-level scope cut to its first token): no toy has an expression-level @muladd whose expression spans several tokens AND holds something the scope decides (a nested macro after the first token, or a function starting on a later line); the scope extent of the expression form is untested.
- calls_everywhere (explicit muladd calls rewritten in every active file, inside a scope or not): no toy has an explicit muladd call outside every scope in a file that also applies @muladd; rewriting such a call is harmless over R (the reader reads muladd(a, b, c) as a*b + c anyway) but would put the call's line among the recorded spans and could over-tag.

These are gaps in the toys, not wrong verdicts: they are reported, not closed by toys added after the run. A next round would add the four toys above with expectations written first.

## Process notes

- The first run of the pre-pass on the A1 toys (before any result was committed) refused every active toy: the offset aligner compared a macro token's text, which the tokeniser stores without its `@`, with the source. After that fix, T7 (`using MuladdMacro: @muladd`) was refused because the `@muladd` in the import list was taken as an application. Both were code bugs; both were fixed in the pre-pass, no expectation was changed, and the committed results are from the fixed code.
- The A1 record (state, scopes, rewritten calls, refusals, touched) is in certificate["a1"] of a copy of the reader's certificate; the reader's own certificate hash is kept as a1.reader_sha256 and the result hash is recomputed. On an inactive pre-pass the reader's result is returned unchanged.

