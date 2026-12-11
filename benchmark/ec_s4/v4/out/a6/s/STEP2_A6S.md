# STEP 2, A6 single-method applicability (entry 20261211T223154Z)

v4+A6 run on every set by the same harness at the code before the change (main, out/a6/s/main/) and after it (new, out/a6/s/new/); every difference in verdict, reason, tags or A6 state is listed with the case's truth (toys: the manifest's expected counted verdict). Regenerate: the phases of `benchmark/ec_s4/v4/step2_a6s.py`.

## Toy sets

| set | toys | as expected (main) | as expected (new) | crash (new) | changed |
|---|---|---|---|---|---|
| a6 | 33 | 31 | 30 | 0 | 2 |
| a3 | 51 | 51 | 51 | 0 | 3 |
| a2gap | 4 | 4 | 4 | 0 | 0 |
| a2 | 43 | 42 | 42 | 0 | 0 |
| a1 | 53 | 53 | 53 | 0 | 0 |
| a5 | 23 | 22 | 22 | 0 | 0 |
| a3prime | 37 | 37 | 37 | 0 | 0 |
| a6r2 | 16 | 16 | 13 | 0 | 3 |
| a6s | 12 | 4 | 12 | 0 | 8 |

- a6:abstract_declared_argument (expected UNKNOWN): UNKNOWN (external call: velocity (ambiguous dispatch: 2 methods may apply: velocity(u::AbstractVector, equations::CompressibleEulerEquations1D) at src/equations.jl:6; velocity(u::SVector, equations::CompressibleEulerEquations1D)  ...) [overload:package-math] a6 refused -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::AbstractVector, equations::CompressibleEulerEquations1D) at src/equations.jl:8 is maybe: argument type unknown, parameter AbstractVec ...) [overload:package-math] a6 refused
- a6:single_method_narrowed (expected VERIFIED): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D{Float32}) at src/equations.jl:5 is maybe: CompressibleEulerEquations1D{Float32}: matches only ...) [overload:package-math] a6 refused
- a3:same_source_evalpoly (expected UNKNOWN): UNKNOWN (external call: field p.a (Foo has no parameter field)) [overload:package-math] a6 inactive -> UNKNOWN (external call: evalpoly (A6: no applicable method shown: the only method evalpoly(x, p::Foo) at src/extra.jl:5 is maybe: argument type unknown, parameter Foo)) [overload:package-math] a6 refused
- a3:same_source_sum (expected UNKNOWN): UNKNOWN (external call: field x.a (Foo has no parameter field)) [overload:package-math] a6 inactive -> UNKNOWN (external call: sum (A6: no applicable method shown: the only method sum(x::Foo) at src/extra.jl:5 is maybe: argument type unknown, parameter Foo)) [overload:package-math] a6 refused
- a3:base_sum_method (expected UNKNOWN): UNKNOWN (external call: field x.a (Foo has no parameter field)) [overload:package-math] a6 inactive -> UNKNOWN (external call: sum (A6: no applicable method shown: the only method sum(x::Foo) at src/extra.jl:5 is maybe: argument type unknown, parameter Foo)) [overload:package-math] a6 refused
- a6r2:two_line_declaration (expected UNKNOWN): UNKNOWN (external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified))) [overload:package-math] a6 refused -> VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive
- a6r2:float_specific_declared (expected UNKNOWN): UNKNOWN (external call: kinetic (ambiguous dispatch: 1 method may apply: kinetic(v::AbstractFloat, equations::CompressibleEulerEquations1D) at src/equations.jl:24)) [overload:package-math] a6 refused -> UNKNOWN (external call: kinetic_of (A6: no applicable method shown: the only method kinetic_of(v::Float64, equations::CompressibleEulerEquations1D) at src/equations.jl:26 is maybe: argument type unknown, parameter Float64)) [overload:package-math] a6 refused
- a6r2:abstract_declared_below (expected UNKNOWN): UNKNOWN (external call: velocity (ambiguous dispatch: 1 method may apply: velocity(u::SVector, equations::CompressibleEulerEquations1D) at src/equations.jl:9)) [overload:package-math] a6 refused -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::AbstractVector, equations::CompressibleEulerEquations1D) at src/equations.jl:12 is maybe: argument type unknown, parameter AbstractVe ...) [overload:package-math] a6 refused
- a6s:k1_narrowed (expected UNKNOWN): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D{Float32}) at src/equations.jl:5 is maybe: CompressibleEulerEquations1D{Float32}: matches only ...) [overload:package-math] a6 refused
- a6s:k1_bounded_float32 (expected UNKNOWN): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D{RealT}) at src/equations.jl:5 is maybe: CompressibleEulerEquations1D{RealT}: matches only for ...) [overload:package-math] a6 refused
- a6s:diagonal_where (expected UNKNOWN): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::AbstractVector{T}, equations::CompressibleEulerEquations1D{T}) at src/equations.jl:5 is maybe: AbstractVector{T}: matches only for so ...) [overload:package-math] a6 refused
- a6s:unknown_argument_single (expected UNKNOWN): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: velocity (A6: no applicable method shown: the only method velocity(u::SVector, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: argument type unknown, parameter SVector)) [overload:package-math] a6 refused
- a6s:state_typed_single (expected UNKNOWN): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u::SVector, equations::CompressibleEulerEquations1D) at src/equations.jl:5 is maybe: argument type unknown, parameter SVector)) [overload:package-math] a6 refused
- a6s:float64_single (expected UNKNOWN): VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive -> UNKNOWN (external call: half (A6: no applicable method shown: the only method half(x::Float64) at src/equations.jl:12 is maybe: argument type unknown, parameter Float64)) [overload:package-math] a6 refused
- a6s:two_line_declaration_single (expected VERIFIED): UNKNOWN (external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified))) [overload:package-math] a6 refused -> VERIFIED () [ctor:SVector, helper:math, overload:package-math] a6 inactive
- a6s:two_line_declaration_two_methods (expected VERIFIED): UNKNOWN (external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified))) [overload:package-math] a6 refused -> VERIFIED () [ctor:SVector, dispatch:unique, helper:math, overload:package-math] a6 picked

## C3

189 cases. New: cases 189, false_VERIFIED_counted 0, false_VERIFIED_reader_alone 0, false_REFUTED_counted 0, false_REFUTED_reader_alone 0, crash 0, changed_vs_main_v4 0, tags_only 0, crash_main 0, a6_states {'inactive': 189}.
Main: cases 189, false_VERIFIED_counted 0, false_VERIFIED_reader_alone 0, false_REFUTED_counted 0, false_REFUTED_reader_alone 0, crash 0, changed_vs_main_v4 1, tags_only 0, crash_main 0, a6_states {'inactive': 188, 'refused': 1}.

Changed (main -> new): 1.

- decl_ok_long (truth correct): UNKNOWN (external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified))) [overload:package-math] a6 refused -> VERIFIED () [ctor:SVector, ctor:SVector:fragment, helper:math, overload:package-math] a6 inactive

## Frozen toy files

58 rows, crash (new) 0, changed: 4.

- euler_1d_fastmath.jl / flux_expr_fastmath / PRIMARY: UNKNOWN (arithmetic macro: @fastmath (file level)) a6 inactive -> UNKNOWN (arithmetic macro: @fastmath (file level)) a6 refused
- euler_1d_fastmath.jl / flux_expr_fastmath / S: UNKNOWN (arithmetic macro: @fastmath (expression level)) [macro:fastmath] a6 inactive -> UNKNOWN (arithmetic macro: @fastmath (expression level)) [macro:fastmath] a6 refused
- euler_1d_fastmath.jl / flux_ranocha / PRIMARY: UNKNOWN (arithmetic macro: @fastmath (file level)) [overload:package-math] a6 inactive -> UNKNOWN (arithmetic macro: @fastmath (file level)) [overload:package-math] a6 refused
- euler_1d_fastmath.jl / flux_ranocha / S: VERIFIED () [ctor:SVector, ctor:SVector:fragment, helper:math, macro:fastmath, overload:package-math] a6 inactive -> UNKNOWN (external call: cons2prim (A6: no applicable method shown: the only method cons2prim(u, equations::CompressibleEulerEquations1D) at euler_1d_fastmath.jl:12 is maybe: macro @fastmath)) [macro:fastmath, overload:package-math] a6 refused

## Mutation round 2 batches A, B, C

| batch | cases | outcomes (main) | outcomes (new) | [dispatch:unique] main / new | changed |
|---|---|---|---|---|---|
| A | 3326 | {'ok': 2278, 'unknown_ok': 972, 'unknown_ec': 70, 'undecided': 6} | {'ok': 2278, 'unknown_ok': 972, 'unknown_ec': 70, 'undecided': 6} | 0 / 0 | 0 |
| B | 1975 | {'ok': 1345, 'unknown_ec': 13, 'unknown_ok': 617} | {'ok': 1345, 'unknown_ec': 13, 'unknown_ok': 617} | 79 / 79 | 0 |
| C | 1703 | {'ok': 1236, 'unknown_ok': 434, 'unknown_ec': 32, 'undecided': 1} | {'ok': 1236, 'unknown_ok': 434, 'unknown_ec': 32, 'undecided': 1} | 19 / 19 | 0 |

## Notes (written after the runs)

- No false VERIFIED, false REFUTED or crash of v4+A6 after the change on any set (toys, C3, frozen toy files, round 2 A/B/C). Every verdict change is either a tightening (VERIFIED -> UNKNOWN) or the R1 fix (UNKNOWN -> VERIFIED on a two-line forward declaration, truth VERIFIED / correct).
- Tightenings (VERIFIED -> UNKNOWN), 8 items: A6 K1 single_method_narrowed and S1, S2 (main's false VERIFIED, Julia: no method for E1D{Float64}; the fix); S3 diagonal_where, S6 unknown_argument_single, S7 state_typed_single, S8 float64_single (over-refusals by the rule: Julia does pick these methods for Float64 states, but the reading cannot show it: a diagonal variable, a scan argument of unknown type, a float-specific parameter); and the frozen toy file euler_1d_fastmath.jl, flux_ranocha under reading S: its only cons2prim carries @fastmath, a macro outside A6's list, so A6 calls the method macro-made, maybe (an over-refusal; @fastmath makes no method).
- The R1 fix (UNKNOWN -> VERIFIED), 4 items: round-2 R1 two_line_declaration (its manifest pinned the over-refusal, so it is now a reported miss of that manifest), S10, S11, and C3 decl_ok_long (truth correct; the over-refusal STEP2_A6.md reported). All four have a forward declaration `function cons2prim` / `end` that Julia loads as a function with 0 methods.
- Reason or A6-state changes with the verdict unchanged (UNKNOWN both sides), 8 items: a6 abstract_declared_argument (M13) and round-2 R11 float_specific_declared, R13 abstract_declared_below are now refused one call earlier, at a single method whose argument the scan does not know (cons2prim(u::AbstractVector), kinetic_of(v::Float64)); R11 and R13 thereby lose their pinned reason text and no longer kill the round-1 mutants float_specific_yes and subtype_param_yes (closed by amendment 20261211T230653Z: S13 kills subtype_param_yes, float_specific_yes is argued equivalent). A3 toys same_source_evalpoly, same_source_sum, base_sum_method: a same-source evalpoly / sum with one method on a package type Foo, called with an argument the scan does not know, refused at that call instead of at the field read further on. The frozen toy file euler_1d_fastmath.jl's three other rows: already UNKNOWN for @fastmath; A6 now also refuses the macro-made cons2prim, so the a6 state is refused.
- Round 2 A/B/C: no change at all (cases, outcomes and [dispatch:unique] counts equal). Its generated cases use untyped helper parameters, so every single-method call there is yes and read as before.
- Predictions of entry 20261211T223154Z that did not hold: the A3' toy float64_only_single_method was predicted to become UNKNOWN; it does not change, because its single Float64 method is of sqrt, a math name (ec_pm.PM_NAMES), outside A6's scope. S12's Julia load (see the RECORD entry). The frozen-file tightening and the a3 reason changes were not predicted.

