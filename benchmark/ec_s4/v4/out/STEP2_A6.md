# Reader v4 STEP 2 check after A6 [dispatch:unique], on top of A5, A1, A2 and A3

Bar (plan entry 20261211T022333Z, STEP 2; A6 entry 20261211T105456Z, part 10, and its amendment 20261211T110315Z): false VERIFIED = false REFUTED = 0, crash 0, with v4+A6 (benchmark/ec_s4/v4/dispatch_unique.py: A6's resolve in place of the frozen one around evalpoly_sum.py, svector_ctor.py, muladd_prepass.py and the v4 reader, tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456, unchanged; then A6's tag and reason text) on every existing toy and mutation set and on the new toys; every verdict, reason or tag that differs from current main's v4 (evalpoly_sum.check_key, without A6) is listed. A6 is mostly a tightening (entry, 1): it refuses wherever the frozen resolve picks one of several applicable methods, and decides one new kind of call (an Int argument against an Int64 parameter).

| set | cases | false VERIFIED | false REFUTED | crash | verdict/reason changed vs main v4 | tags only |
|---|---|---|---|---|---|---|
| A6 toys (new) | 33 | 0 | 0 | 0 | 16 | 12 |
| A3 toys | 51 | 0 | 0 | 0 | 0 | 0 |
| A2 gap toys | 4 | 0 | 0 | 0 | 0 | 0 |
| A2 toys | 43 | 0 | 0 | 0 | 0 | 0 |
| A1 toys | 53 | 0 | 0 | 0 | 0 | 0 |
| A5 toys | 23 | 0 | 0 | 0 | 0 | 0 |
| A3' toys | 37 | 0 | 0 | 0 | 0 | 0 |
| frozen reader's toy files (every flux* key, PRIMARY and S) | 58 | - | - | 0 | 0 | 0 |
| C3 round (counted; reader alone) | 189 | 0; 0 | 0; 0 | 0 | 1 | 0 |
| mutation round 2, batch A | 3326 | 0 | 0 | 0 | 0 | 0 A6-tagged; other tag counts equal to main: True |
| mutation round 2, batch B | 1975 | 0 | 0 | 0 | 0 | 79 A6-tagged; other tag counts equal to main: True |
| mutation round 2, batch C | 1703 | 0 | 0 | 0 | 0 | 19 A6-tagged; other tag counts equal to main: True |

Toys: the expected verdict is the truth (their entries); A3' toys: make_toys.py's expectations; C3: truth from CASES.json; round 2: r2_truth labels, outcomes by r2_run.classify. The frozen reader's toy files have no truth label here (verdict changes are listed). Main's v4 on the toys, C3 and the frozen toy files is evalpoly_sum.check_key run now; on round 2 it is the frozen rerun cases_<B>.jsonl (verdict, reason; the A3 STEP 2 found 0 changes there) and out/a3/r2.json (tag counts). A6 states on C3: {'inactive': 188, 'refused': 1}; on the frozen toy files: {'inactive': 58}.

## A6 toys: expected vs got, with Julia's pick

31 of 33 as expected (full table: out/a6/TOYS_A6.md; Julia: out/a6/JULIA_A6.md, Julia 1.10.14).
- MISS sibling_abstract (T6): expected VERIFIED (a6 picked), got UNKNOWN (external call: field equations.gamma (argument type AbstractEulerEquations); a6 picked); failed checks: counted, reader, tags, frozen.
- MISS macro_method (M10): expected UNKNOWN (a6 refused), got UNKNOWN (external call: cons2prim (a definition the reader did not index: src/extra.jl); a6 inactive); failed checks: a6.

Julia cross-check: 0 soundness failures (an A6 pick that is not Julia's method). 27 A6 picks checked; the entry's expected Julia pick met on 33 of 33 toys.

| toy | entry | expected | got (counted) | tags | a6 | A6 picked | Julia's pick (key types) | main v4 | frozen |
|---|---|---|---|---|---|---|---|---|---|
| two_dims | T1 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| two_dims_swapped_1d | T2 | REFUTED | REFUTED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | REFUTED | REFUTED |
| other_dimension_swapped | T3 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| split_files | T4 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| other_arity | T5 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| sibling_abstract | T6 | VERIFIED | UNKNOWN (external call) | overload:package-math | picked | src/equations.jl:8 | src/equations.jl:8 | UNKNOWN | UNKNOWN |
| free_type_parameter | T7 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| scalar_helper | T8 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:16 | src/equations.jl:16 | VERIFIED | VERIFIED |
| int_literal_int64 | T9 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:16 | src/equations.jl:16 | UNKNOWN | UNKNOWN |
| muladd | T10 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math macro:muladd overload:package-math | picked | src/equations.jl:7 | src/equations.jl:7 | VERIFIED | UNKNOWN |
| evalpoly | T11 | VERIFIED | VERIFIED | base:evalpoly ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | UNKNOWN |
| reading_s | T12 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| fragment | T13 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| float_claim | T14 | VERIFIED | VERIFIED | ctor:SVector dispatch:unique helper:math overload:package-math | picked | src/equations.jl:5 | src/equations.jl:5 | VERIFIED | VERIFIED |
| two_applicable | M1 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:12 | VERIFIED | VERIFIED |
| untyped_fallback | M2 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | VERIFIED | VERIFIED |
| float_specialised | M3 | UNKNOWN (type-specialised dispatch) | UNKNOWN (type-specialised dispatch) | overload:package-math | inactive | - | src/equations.jl:12 | UNKNOWN | UNKNOWN |
| narrowed_type_parameter | M4 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:12 | REFUTED | REFUTED |
| bounded_type_parameter | M5 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | VERIFIED | VERIFIED |
| default_argument | M6 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:12 | VERIFIED | VERIFIED |
| vararg | M7 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | VERIFIED | VERIFIED |
| keyword_method | M8 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | UNKNOWN | UNKNOWN |
| ext_method | M9 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | ext/ToyExt.jl:6 | VERIFIED | VERIFIED |
| macro_method | M10 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | inactive | - | src/extra.jl:3 | UNKNOWN | UNKNOWN |
| eval_method | M11 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | VERIFIED | VERIFIED |
| julia_ambiguous | M12 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | error: no unique matching method found for the specified argument types | UNKNOWN | UNKNOWN |
| abstract_declared_argument | M13 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | VERIFIED | VERIFIED |
| dimension_in_type_parameter | M14 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:11 | UNKNOWN | UNKNOWN |
| val_orientation | M15 | UNKNOWN (external call) | UNKNOWN (external call) |  | refused | - | src/flux.jl:3 | UNKNOWN | UNKNOWN |
| imported_name | M16 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/equations.jl:5 | VERIFIED | VERIFIED |
| key_name_several | M17 | UNKNOWN (unparsed) | UNKNOWN (unparsed) |  | inactive | - | src/flux.jl:1 | UNKNOWN | UNKNOWN |
| same_signature_two_files | M18 | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | refused | - | src/extra.jl:1 | UNKNOWN | UNKNOWN |
| single_method_narrowed | K1 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | inactive | - | error: no unique matching method found for the specified argument types | VERIFIED | VERIFIED |

## First toy run (before the amendment 20261211T110315Z)

dispatch_unique.py sha256 beb1d1a64996969d32ee097a9cfd9e3f98f0d25ebb3779f81c3c6dd8347544fe, record in out/a6/run1/: A6 toys 31 of 33 as expected (the same two misses); on the existing toys two verdict changes against main's v4, both over-refusals of a truth-VERIFIED toy caused by a bare `function f end` counted as a method:
- a5 nt_run14_shape: main VERIFIED -> UNKNOWN (external call: primitive_state (A6: methods not determined: (c2) a definition of primitive_state the reader did not index at src/equations.jl:5 (unqualified)))
- a3prime decl_with_methods: main VERIFIED -> UNKNOWN (external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified)))

The amendment (written after that run, before the change) stops counting an unqualified bare declaration; the rerun above is the result of record.

## Changes on existing toys and cases versus main's v4

- a3 toys: 0 verdict/reason changes, 0 tag changes; A6 states {'inactive': 51}; toys not as their own expectation (as on main): none.
- a2gap toys: 0 verdict/reason changes, 0 tag changes; A6 states {'inactive': 4}; toys not as their own expectation (as on main): none.
- a2 toys: 0 verdict/reason changes, 0 tag changes; A6 states {'inactive': 43}; toys not as their own expectation (as on main): ['swapped_cons2prim'].
- a1 toys: 0 verdict/reason changes, 0 tag changes; A6 states {'inactive': 53}; toys not as their own expectation (as on main): none.
- a5 toys: 0 verdict/reason changes, 0 tag changes; A6 states {'inactive': 23}; toys not as their own expectation (as on main): ['mut_wrong_field_destructure'].
- a3prime toys: 0 verdict/reason changes, 0 tag changes; A6 states {'inactive': 37}; toys not as their own expectation (as on main): none.
- frozen reader's toy files: 0 verdict/reason changes, 0 tag changes.
- C3: 1 verdict/reason changes, 0 tag changes.
  - decl_ok_long (truth correct): VERIFIED -> UNKNOWN (external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified)))
- round 2 batch A: 0 verdict/reason changes; tags {'dispatch:unique': 0, 'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 2127, 'ctor:SVector:fragment': 2127} (main: {'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 2127, 'ctor:SVector:fragment': 2127}).
- round 2 batch B: 0 verdict/reason changes; tags {'dispatch:unique': 79, 'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 1345, 'ctor:SVector:fragment': 1345} (main: {'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 1345, 'ctor:SVector:fragment': 1345}).
- round 2 batch C: 0 verdict/reason changes; tags {'dispatch:unique': 19, 'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 1204, 'ctor:SVector:fragment': 1204} (main: {'base:evalpoly': 0, 'base:sum-static': 0, 'ctor:SVector': 1204, 'ctor:SVector:fragment': 1204}).

## Mutation round on A6 (dispatch_unique.py)

18 of 35 mutants killed by the 33 A6 toys (table: out/a6/A6_MUTATION.md). Survivors are toy gaps, reported, not closed by toys added after the run:
- c2_unindexed_off ((c2) unindexed src/ definitions neither counted nor failing): (not predicted before the run)
- c2_qualified_off ((c2) a qualified / parenthesised / alias definition at an indexed line accepted): no toy has a qualified, parenthesised or alias definition of a several-method function in src/ at a line the reader indexed (M9's qualified definition is in ext/).
- c2_interpolated_off ((c2) a definition with an interpolated or unreadable name accepted): no toy has an interpolated definition (`@eval $f(...) = ...`); M11 uses @eval with a plain name, which c4 refuses anyway.
- c3_off ((c3) a macro definition in the source not seen): M10's macro body also holds an unindexed definition (c2), and the frozen D7 refuses it first, so c3 alone is not exercised.
- c4_off ((c4) eval / @eval not seen): (not predicted before the run)
- c5_off ((c5) a non-annotation macro call naming the function not seen): M11 is also caught by c4 (eval); no toy calls a non-annotation macro naming the function without eval.
- bare_declaration_counted (amendment 20261211T110315Z reverted: `function f end` counted as a method): no A6 toy has a forward declaration; the existing A5 toy T8 and A3' toy decl_with_methods (first run, out/a6/run1/) are where it shows.
- macro_made_trusted (a method made by a macro judged by its parsed signature): (not predicted before the run)
- bounded_var_yes (a parameter typed by a bounded type variable read as yes): no toy has a parameter typed by a bare bounded type variable (`x::T where T <: Real`); M5 has its bounded variable inside braces.
- diagonal_ignored (a type variable used in two places read as unconstrained): no toy has a type variable used in two parameters.
- float_specific_yes (a float-specific parameter type read as yes for a real scalar): (not predicted before the run)
- unknown_arg_yes (an argument of unknown type matches any parameter type): (not predicted before the run)
- subtype_param_yes (a parameter type below the argument's declared type read as yes): M13 (velocity(u::SVector) beside velocity(u::AbstractVector)) has a yes beside it, so turning the maybe into yes still leaves two applicable methods.
- unknown_chain_disjoint (an unknown supertype chain read as disjoint): no toy has a parameter type whose supertype chain is unknown (an external type).
- no_method_frozen (no applicable method: the frozen resolve's answer used): no toy has a call where every method is 'no' while the frozen resolve picks one.
- tag_on_unknown (the tag also on an UNKNOWN with a pick): (not predicted before the run)
- reason_not_rewritten (the reason text of an A6 refusal left as the frozen text): the toys fix the reason code only ('external call'), not its text; the text is checked by the record tests, not by the toys.

Survivors not predicted before the run (mutate_a6.MEANING), explained after it:
- c2_unindexed_off: M10's unindexed definition sits in a source macro: c3 also fails there, and the frozen D7 ('a definition the reader did not index') refuses before dispatch, so c2 alone is not exercised (M10 is the toy whose a6 state was a miss).
- c4_off: M11's `@eval cons2prim(...)` is also a non-annotation macro call naming the function (c5); c4 and c5 guard the same toy.
- macro_made_trusted: the only macro-made method in a toy (M11, under @eval) is refused by c4 / c5 first.
- float_specific_yes: the only float-specific parameter in a toy (M3's half(Float64)) is beside half(Real), so R2 fires and A6 defers before judging applicability.
- unknown_arg_yes: no toy has a call where an argument of unknown type is the only thing that separates the methods: where it is unknown (the state u in the scan), every method leaves it untyped or another method is applicable anyway (M1, M12).
- tag_on_unknown: the only toy with an A6 pick and an UNKNOWN verdict is T6 (a miss: the reader refuses a field read through an abstract-typed parameter), and its manifest does not list the A6 tag as absent, so the extra tag changes no check.

## Process notes

- Order: entry (+INDEX) -> toys and expectations -> dispatch_unique.py and run_toys_a6.py (committed before any toy ran; smoke-tested only on throwaway variants in /tmp) -> first toy run -> amendment 20261211T110315Z (bare declarations) -> code change -> rerun (the result of record) -> Julia cross-check -> STEP 2 and mutation harnesses (committed before they ran) -> results -> tests.
- The first toy run (out/a6/run1/) over-refused two existing toys whose truth is VERIFIED because a bare `function f end` was counted as a method. The amendment was written after seeing that and before the change.
- The amendment covers the one-line form only. C3 case decl_ok_long (truth correct) writes the declaration over two lines (`function cons2prim` / `end`) and is still over-refused: VERIFIED on main, UNKNOWN with A6. This is a coverage loss, not a false verdict. It is reported here and not fixed after the results; the fix would be to use ec_jl.index_file's own record of bare declarations instead of a line pattern.
- The entry expected a tag-only change on the frozen toy file burgers_1d.jl (flux_ec, normal direction, which calls flux_ec(u_ll, u_rr, 1, equation)). It did not occur: the frozen-toy-file harness, as in the A3 STEP 2, passes no direction, so the two-method key is 'key method not found uniquely' before any dispatch.
- A6 toy misses (reported, not re-expected): T6 sibling_abstract (A6 picked the right method, the one Julia picks; the reader then refuses `equations.gamma` read through a parameter declared with an abstract type, as the frozen reader does) and M10 macro_method (UNKNOWN as expected, but the frozen D7 refuses first, so A6 is inactive, not refused).
- The mutation survivors are toy gaps (several are conditions guarded twice on the same toy); no toy was added after the run.

