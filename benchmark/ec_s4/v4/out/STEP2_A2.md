# Reader v4 STEP 2 check after A2 [ctor:SVector], on top of A5 and A1

Bar (plan entry 20261211T022333Z, STEP 2; A2 entry 20261211T073958Z, part 9; tag rule 20261211T074234Z): false VERIFIED = false REFUTED = 0 with v4+A2 (benchmark/ec_s4/v4/svector_ctor.py after the A1 pre-pass and the v4 reader, tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456, unchanged) on every existing toy and mutation set and on the A2 toys; every verdict, reason or tag that differs from the previous v4 state (the A1 state: muladd_prepass.check_key) is listed. By construction A2 never decides: it can add tags or turn a VERIFIED / REFUTED into UNKNOWN, nothing else (entry, 2).

| set | cases | false VERIFIED | false REFUTED | crash | verdict/reason changed vs previous v4 | tags only |
|---|---|---|---|---|---|---|
| A2 toys (new) | 43 | 0 | 0 | 0 | 19 | 16 |
| A1 toys | 31 | 0 | 0 | 0 | 0 | 19 |
| A5 toys | 23 | 0 | 0 | 0 | 0 | 13 |
| A3' toys | 37 | 0 | 0 | 0 | 0 | 16 |
| frozen reader's toy files (every flux* key, PRIMARY and S) | 58 | - | - | 0 | 8 | 16 |
| C3 round (counted; reader alone) | 189 | 0; 0 | 0; 0 | 0 | 1 | 56 |
| mutation round 2, batch A | 3326 | 0 | 0 | 0 | 0 | 2127 tagged |
| mutation round 2, batch B | 1975 | 0 | 0 | 0 | 0 | 1345 tagged |
| mutation round 2, batch C | 1703 | 0 | 0 | 0 | 0 | 1204 tagged |

A2/A1/A5 toys: the expected verdict is the truth (their entries); A3' toys: make_toys.py's expectations; C3: truth from CASES.json; round 2: r2_truth labels, outcomes by r2_run.classify. Previous v4 on C3 = muladd_prepass.check_key run now (189 of 189 equal to the frozen RESULTS.json); on round 2 = the frozen rerun cases_<B>.jsonl (the A1 STEP 2 found 0 changes there). The A5 toy M2 differs from its expectation in the reason code only (UNKNOWN as expected), as reported at A5 and A1.

## A2 toys: expected vs got

42 of 43 as expected (table: out/a2/TOYS_A2.md).
- MISS swapped_cons2prim (T11): expected REFUTED, got UNKNOWN (ln of non-monomial: argument of ln_mean); failed checks: counted, reader, tags, frozen.

| toy | entry | expected | got (counted) | tags | a2 | previous v4 | frozen |
|---|---|---|---|---|---|---|---|
| plain | T1 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| curly_n | T2 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| curly_n_float64 | T3 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| curly_n_float32 | T4 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| using_selective | T5 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| import_selective | T6 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| literal_index_local | T7 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| literal_index_callee | T8 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| wrong_flux | T9 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | REFUTED | REFUTED |
| swapped_return | T10 | REFUTED | REFUTED | ctor:SVector helper:math overload:package-math | admitted | REFUTED | REFUTED |
| swapped_cons2prim | T11 | REFUTED | UNKNOWN (ln of non-monomial) | helper:math overload:package-math | admitted | UNKNOWN | UNKNOWN |
| muladd_and_svector | T12 | VERIFIED | VERIFIED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | VERIFIED | UNKNOWN |
| muladd_and_svector_wrong | T13 | REFUTED | REFUTED | ctor:SVector helper:math macro:muladd overload:package-math | admitted | REFUTED | UNKNOWN |
| fragment | T14 | VERIFIED | VERIFIED | ctor:SVector ctor:SVector:fragment helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| not_used | T15 | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | VERIFIED |
| reading_s | T16 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| shadow_method_other_arity | M1 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| shadow_method_same_arity | M2 | UNKNOWN | UNKNOWN (operator overload) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| shadow_struct | M3 | UNKNOWN | UNKNOWN (unparsed) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| shadow_binding | M4 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| ext_shadow | M5 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| type_ctor_shadow | M6 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| curly_n_mismatch | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| curly_n_not_literal | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| qualified | M10 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| nonliteral_index_local | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| nonliteral_index_callee | M12 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| no_import | M13 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| import_module_only | M14 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| using_other_name | M15 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| using_renamed | M16 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| other_module_svector | M17 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| t_integer | M18 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| t_expression | M19 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| ctor_as_value | M20 | UNKNOWN | UNKNOWN (external call) | overload:package-math | refused | UNKNOWN | UNKNOWN |
| index_out_of_range | M21 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | helper:math overload:package-math | admitted | UNKNOWN | UNKNOWN |
| svector_macro | M22 | UNKNOWN (unparsed) | UNKNOWN (unparsed) | overload:package-math | admitted | UNKNOWN | UNKNOWN |
| g0_float_claim_float64 | M23 | VERIFIED | VERIFIED | ctor:SVector helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| g0_float_claim_float32 | M24 | UNKNOWN (G0) | UNKNOWN (G0) | helper:math overload:package-math | admitted | VERIFIED | VERIFIED |
| fragment_with_using_other | M25 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| fragment_shadow | M26 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math overload:package-math | refused | VERIFIED | VERIFIED |
| muladd_svector_no_import | M27 | UNKNOWN (external call) | UNKNOWN (external call) | helper:math macro:muladd overload:package-math | refused | VERIFIED | UNKNOWN |

## Changes on existing toys and cases versus the previous v4 state

- a1 toys: 0 verdict/reason changes; tags added on every VERIFIED/REFUTED whose reading applies SVector (all of them here).
- a5 toys: 0 verdict/reason changes; tags added on every VERIFIED/REFUTED whose reading applies SVector (all of them here).
- a3prime toys: 0 verdict/reason changes; tags added on every VERIFIED/REFUTED whose reading applies SVector (all of them here).
- frozen reader's toy files: 8 verdict/reason changes.
  - euler_1d.jl flux_chandrashekar PRIMARY: VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_chandrashekar S: VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_ismail_roe PRIMARY: VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_ismail_roe S: VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_ranocha PRIMARY: VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_ranocha S: VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_wrong_pressure PRIMARY: REFUTED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
  - euler_1d.jl flux_wrong_pressure S: REFUTED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
- C3: 1 verdict/reason changes; A2 states {'admitted': 187, 'refused': 2}.
  - pref_ok_5 (truth correct): VERIFIED -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/))
- round 2 batch A: 0 verdict/reason changes; tags {'ctor:SVector': 2127, 'ctor:SVector:fragment': 2127}.
- round 2 batch B: 0 verdict/reason changes; tags {'ctor:SVector': 1345, 'ctor:SVector:fragment': 1345}.
- round 2 batch C: 0 verdict/reason changes; tags {'ctor:SVector': 1204, 'ctor:SVector:fragment': 1204}.

Explanation of every decided -> UNKNOWN on an existing toy or case (none is a false verdict; each is condition (ii)): the frozen toy file euler_1d.jl is `module ToyEuler1D` with no `using StaticArrays`, so it shows its imports and SVector is not bound in it (in Julia every flux of that module would throw UndefVarError); its decided keys (flux_chandrashekar, flux_ismail_roe, flux_ranocha, flux_wrong_pressure, PRIMARY and S) become UNKNOWN 'external call'. The C3 case pref_ok_5 has a src/Toy.jl `module Toy` (for a preference constant) and no StaticArrays import: the same. The frozen reader's own tests on euler_1d.jl run on the reader modules, which A2 does not touch, and still pass. Whether a module without the import should refuse (as the plan's A2 scope says) or be read as a fragment is the team's call; the code follows the entry.


## The fragment rule (entry, D)

Decided verdicts that carry [ctor:SVector:fragment], i.e. that the plan's letter (import required also in a fragment) would turn into UNKNOWN: toys {'a2': 1, 'a1': 0, 'a5': 13, 'a3prime': 16}; frozen reader's toy files 16 of 58; C3 56 of 189; round 2 4676 of 7004.

## Mutation round on A2 (svector_ctor.py)

31 of 32 mutants killed by the 43 A2 toys (table: out/a2/A2_MUTATION.md). Survivors are toy gaps, reported, not closed by toys added after the run:
- failure_order_off (the reason code from the first failure found, not the first by (i)-(vii)): source-wide failures ((i), (ii)) are already listed before the per-application ones, so the sort only matters when one key has two per-application failures of different codes found out of the (iii)-(vii) order (e.g. a non-literal index before a qualified call in the same function). No toy has two such failures, so the reason code of that case is untested; either order gives UNKNOWN, only the code differs.

## Process notes

- The A2 toys were run once on the committed code; T11 (swapped_cons2prim) missed its expectation and is reported as a miss, not re-expected (see above). No code change was made after the first toy run.
- The reader tree benchmark/ec_s4/v4/reader is unchanged (78c16a76), so the frozen reader's own tests rerun on it (out/reader_tests.json of the A1 step) are unaffected; A2 is a separate module.

