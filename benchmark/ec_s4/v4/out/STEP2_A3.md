# Reader v4 STEP 2 check after A3 [base:evalpoly] [base:sum-static], on top of A5, A1 and A2

Bar (plan entry 20261211T022333Z, STEP 2; A3 entry 20261211T092454Z, part 9): false VERIFIED = false REFUTED = 0, crash 0, with v4+A3 (benchmark/ec_s4/v4/evalpoly_sum.py: the A3 rewrite, then svector_ctor.py, muladd_prepass.py and the v4 reader, tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456, unchanged; then A3's tags and G0) on every existing toy and mutation set and on the new toys; every verdict, reason or tag that differs from current main's v4 (svector_ctor.check_key, without A3) is listed. A3 is new coverage: it can turn an 'external call' (or 'loop: comprehension') refusal into a decided verdict; it turns a decided verdict into UNKNOWN only by G0 (entry, 1).

| set | cases | false VERIFIED | false REFUTED | crash | verdict/reason changed vs main v4 | tags only |
|---|---|---|---|---|---|---|
| A3 toys (new) | 51 | 0 | 0 | 0 | 24 | 1 |
| A2 gap toys G1-G4 (new) | 4 | 0 | 0 | 0 | 0 | 0 |
| A2 toys | 43 | 0 | 0 | 0 | 0 | 0 |
| A1 toys | 38 | 0 | 0 | 0 | 0 | 0 |
| A5 toys | 23 | 0 | 0 | 0 | 0 | 0 |
| A3' toys | 37 | 0 | 0 | 0 | 0 | 0 |
| frozen reader's toy files (every flux* key, PRIMARY and S) | 58 | - | - | 0 | 0 | 0 |
| C3 round (counted; reader alone) | 189 | 0; 0 | 0; 0 | 0 | 0 | 0 |
| mutation round 2, batch A | 3326 | 0 | 0 | 0 | 0 | 0 A3-tagged; SVector tag counts equal to main: True |
| mutation round 2, batch B | 1975 | 0 | 0 | 0 | 0 | 0 A3-tagged; SVector tag counts equal to main: True |
| mutation round 2, batch C | 1703 | 0 | 0 | 0 | 0 | 0 A3-tagged; SVector tag counts equal to main: True |

Toys: the expected verdict is the truth (their entries); A3' toys: make_toys.py's expectations; C3: truth from CASES.json; round 2: r2_truth labels, outcomes by r2_run.classify. Main's v4 on the toys, C3 and the frozen toy files is svector_ctor.check_key run now; on round 2 it is the frozen rerun cases_<B>.jsonl (verdict, reason; the A2 STEP 2 found 0 changes there) and out/a2/r2.json (tag counts). A3 states on C3: {'inactive': 189}; on the frozen toy files: {'inactive': 58}.

## A3 toys: expected vs got

51 of 51 as expected (full table: out/a3/TOYS_A3.md).

| toy | entry | expected | got (counted) | tags | a3 | main v4 | frozen |
|---|---|---|---|---|---|---|---|
| evalpoly_linear | T1 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_quadratic | T2 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_one_coefficient | T3 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_multiline | T4 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| base_evalpoly | T5 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_tuple | T6 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_one_term | T7 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| base_sum | T8 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_generator_in | T9 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_generator_eq | T10 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_generator_elem | T11 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_generator_arith | T12 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_generator_juxtaposed | T13 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| nested | T14 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_reversed | T15 | REFUTED | REFUTED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_generator_short | T16 | REFUTED | REFUTED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| muladd_scope | T17 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| svector_arguments | T18 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| fragment | T19 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector ctor:SVector:fragment helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| not_used | T20 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | rewritten | VERIFIED | VERIFIED |
| reading_s | T21 | VERIFIED | VERIFIED | base:evalpoly base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| callee_sum | T22 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| nested_generator_shadow | T23 | VERIFIED | VERIFIED | base:sum-static ctor:SVector helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| coeffs_variable | M1 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| generator_nonliteral_bound | M2 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| generator_length_bound | M3 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| same_source_evalpoly | M4 | UNKNOWN | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| same_source_sum | M5 | UNKNOWN | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| base_sum_method | M6 | UNKNOWN | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| ext_method | M7 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| binding_sum | M8 | UNKNOWN | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| local_named_sum | M9 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| g0_evalpoly | M10 | UNKNOWN (G0) | UNKNOWN (G0) | helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| g0_sum | M11 | UNKNOWN (G0) | UNKNOWN (G0) | helper:math overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| empty_tuple_evalpoly | M12 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| empty_tuple_sum | M13 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| empty_range_sum | M14 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_function_argument | M15 | UNKNOWN | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| qualified_other | M16 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_vector_literal | M17 | UNKNOWN | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| generator_filter | M18 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| generator_step | M19 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| generator_over_tuple | M20 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_keyword | M21 | UNKNOWN | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_vector_coeffs | M22 | UNKNOWN | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_splat | M23 | UNKNOWN | UNKNOWN (external call) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| evalpoly_macro | M24 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | inactive | UNKNOWN | UNKNOWN |
| muladd_g0 | M25 | UNKNOWN (G0) | UNKNOWN (G0) | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| sum_as_value | M26 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| generator_body_lambda | M27 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |
| too_many_terms | M28 | UNKNOWN | UNKNOWN (loop) | overload:package-math | rewritten | UNKNOWN | UNKNOWN |

## A2 gap toys: expected vs got

4 of 4 as expected (full table: out/a3/TOYS_A3.md).

| toy | entry | expected | got (counted) | tags | a3 | main v4 | frozen |
|---|---|---|---|---|---|---|---|
| swapped_rho_p_cons2prim | G1 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | inactive | REFUTED | REFUTED |
| two_a2_failures | G2 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | inactive | UNKNOWN | VERIFIED |
| orientation_index_call_result | G3 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | inactive | VERIFIED | VERIFIED |
| orientation_index_through_parameter | G4 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | inactive | VERIFIED | VERIFIED |

## Changes on existing toys and cases versus main's v4

- a2 toys: 0 verdict/reason changes, 0 tag changes; A3 states {'inactive': 43}; toys not as their own expectation (as on main): ['swapped_cons2prim'].
- a1 toys: 0 verdict/reason changes, 0 tag changes; A3 states {'inactive': 38}; toys not as their own expectation (as on main): none.
- a5 toys: 0 verdict/reason changes, 0 tag changes; A3 states {'inactive': 23}; toys not as their own expectation (as on main): ['mut_wrong_field_destructure'].
- a3prime toys: 0 verdict/reason changes, 0 tag changes; A3 states {'inactive': 37}; toys not as their own expectation (as on main): none.
- frozen reader's toy files: 0 verdict/reason changes, 0 tag changes.
- C3: 0 verdict/reason changes, 0 tag changes.
- round 2 batch A: 0 verdict/reason changes; tags {'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 2127, 'ctor:SVector:fragment': 2127} (main: {'ctor:SVector': 2127, 'ctor:SVector:fragment': 2127}).
- round 2 batch B: 0 verdict/reason changes; tags {'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 1345, 'ctor:SVector:fragment': 1345} (main: {'ctor:SVector': 1345, 'ctor:SVector:fragment': 1345}).
- round 2 batch C: 0 verdict/reason changes; tags {'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 1204, 'ctor:SVector:fragment': 1204} (main: {'ctor:SVector': 1204, 'ctor:SVector:fragment': 1204}).

## Mutation round on A3 (evalpoly_sum.py)

25 of 37 mutants killed by the 51 A3 toys (table: out/a3/A3_MUTATION.md). Survivors are toy gaps, reported, not closed by toys added after the run:
- import_use_off ((ii) the name in a using / import not seen): no toy names evalpoly or sum in a using / import statement (e.g. `import Base: sum`); a same-source method after such an import is still caught by (i).
- semicolon_ok ((b) top-level `;` (keyword arguments) admitted): the only `;` toy (M21) is also refused by the top-level `=` check (`init = 0.0`), so the `;` check is not tested alone.
- keyword_eq_ok ((b) a top-level `name = value` argument admitted): the only keyword toy (M21) is refused first by the `;` check; a keyword passed after a comma (`sum(t, init = 0.0)`) is also refused as a two-argument sum.
- evalpoly_extra_args_ok ((c) evalpoly with more than two arguments admitted): no toy calls evalpoly with three or more arguments (Julia has no such method).
- negative_bound_sign_lost ((d) a negative bound read without its minus): no toy has a negative generator bound.
- filter_ok ((d) an `if` filter or a second `for` clause not refused by its own check): with the filter check dropped, `1:2 if i > 0` still fails the bound check (`2 if i > 0` is not an integer literal): two checks guard the same toy.
- step_ok ((d) the one-colon check dropped (a step range reaches the bound check)): with one colon not required, `1:1:2` still fails the bound check (`1:2` is not an integer literal).
- body_keywords_ok ((d) keywords in the generator body admitted): no toy has a keyword (let, if, begin, ...) in a generator body; the nested generator of T23 is rewritten before its outer one, so its `for` is gone by then.
- loopvar_call_ok ((d) the loop variable followed by ( [ { . admitted): no toy follows the loop variable by `(`, `[`, `{` or `.`.
- field_substituted (rewrite: a field name equal to the loop variable substituted too): no toy has a field name equal to the loop variable (e.g. `eq.i`).
- outermost_first (rewrite: outermost in-scope applications first instead of innermost): equivalent on these toys: an outer application whose body still holds an inner generator is refused (its body has `for`), so the inner one is rewritten first either way; for a sum of evalpolys (T14) both orders give the same text.
- g0_untouched (G0 (and the tags) also when A3 rewrote only functions the reading did not read): every float-claim toy (M10, M11, M25) has A3 touching the reading; none has a float claim with A3 rewriting only an unread function.

## A2 mutants rerun on the A2 toys plus G1-G4

32 of 32 killed (the A2 round alone: 31 of 32, survivor failure_order_off). failure_order_off: killed by a2gap:two_a2_failures.

## Process notes

- evalpoly_sum.py was committed before any toy ran and was not changed after the first toy run; the A3 and gap toys were run once, all as expected.
- Correction to the entry, part 1 (which said the reader refuses every evalpoly / sum call 'external call'): when sum's argument is a generator, the frozen reader's reason is 'loop: comprehension'. Every toy with a generator had its reason code left unfixed (code n.f.), so no expectation is affected.
- The 12 A3 mutation survivors are toy gaps (no toy exercises that check alone), reported here and not closed by toys added after the run. The entry's mutation plan listed the kinds of mutant only, not their number; the 37 were written before the round ran, and so were the survivor explanations in mutate_a3.py.
- mutate_a3.py was corrected once after its first run: it checked the A2-mutant rows (svector_ctor alone, no A3 state) against the gap toys' expected A3 state, so the 4 gap toys counted as failing in the unmutated base. Kills are differences against that base and that check was constant, so no kill could change; the round was rerun after the fix and gave the same killed / survived list for all 69 mutants.
- The record tests (tests/test_ec_s4_v4_a3.py) pin these results; three expectations of the unit tests (not of the entry) were corrected after their first run: a two-clause generator and a `let` body are refused by an earlier check than the test assumed, and the line-keeping test's closing line.

