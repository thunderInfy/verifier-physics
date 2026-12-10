# A3' toys: expected (written before the first run, make_toys.py) vs got

Counted = A3' tripwire (tripwire_a3.py) then the draft reader; reader = the draft reader alone on src/.

| toy | rule | expected counted | got counted | expected reader | got reader | tags got | pass |
|---|---|---|---|---|---|---|---|
| sqrt_nan_intrinsic | A3'-1 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| sqrt_nan_real_only | A3'-1 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| sqrt_off_by_factor | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| sqrt_plus_epsilon | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| sqrt_guard_wrong_side | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| sqrt_wrong_intrinsic | A3'-1 / A3'-3 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (type-specialised dispatch) | UNKNOWN (type-specialised dispatch) |  | yes |
| m2_f32_intrinsic_in_float64_method | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_return_type_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_argument_type_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_method_type_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_float32_all_match | A3'-1 M2 (C1) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| m2_return_annotation_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_named_but_arithmetic | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_wrong_series_coefficient | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_wide_switch | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_no_diagonal_branch | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_exact_with_diagonal | A3'-1 (helpers) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| lnmean_promote_forward | A3'-1 (helpers) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| log_package_forward | A3'-1 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| log_package_wrong_in_helper | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| pref_default_selects_true_sqrt | A3'-2 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| pref_default_selects_wrong_sqrt | A3'-2 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| pref_not_static | A3'-2 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| c2_pref_bool_default | A3'-2 (C2) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| c2_log_intrinsic_in_helper | A3'-1 M2 (C2) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| float64_only_with_wrong_generic | A3'-3 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (type-specialised dispatch) | UNKNOWN (type-specialised dispatch) |  | yes |
| float64_only_single_method | A3'-3 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| ext_device_override | A3'-4 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math + scope line | yes |
| ext_cpu_override_wrong | A3'-4 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | VERIFIED | VERIFIED |  | yes |
| decl_with_methods | A3'-5a | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| decl_without_methods | A3'-5a | UNKNOWN (external call) | UNKNOWN (external call) | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | yes |
| struct_nextline_ctor | A3'-5b | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| struct_nextline_ctor_wrong | A3'-5b | REFUTED | REFUTED | REFUTED | REFUTED | helper:math overload:package-math | yes |
| struct_nextline_no_ctor | A3'-5b | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| unused_shadow_max | A3'-1 (unused) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| used_shadow_max | A3'-1 (unused) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | overload:package-math | yes |
| qualified_max_unused | A3'-1 (unused) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | overload:package-math | yes |

37 / 37 toys as expected.

## Counted verdict texts (C2: scope lines included)

- sqrt_nan_intrinsic: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); trusts LLVM intrinsic llvm.sqrt.f32 = IEEE sqrt; trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt`
- sqrt_nan_real_only: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- sqrt_off_by_factor: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (1.01 * Base.sqrt(x)) is none of the A3' reductions))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- sqrt_plus_epsilon: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (Base.sqrt(x) + 1.0e-14) is none of the A3' reductions))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- sqrt_guard_wrong_side: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: `x > zero(x)` is not decided on x >= 0 (sqrt's domain)))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- sqrt_wrong_intrinsic: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10)); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- m2_f32_intrinsic_in_float64_method: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f32 returns Float32; the ccall's return type is Float64))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- m2_return_type_mismatch: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the ccall's return type is Float32))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- m2_argument_type_mismatch: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 takes (Float64,); the ccall's argument types are (tuple)))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- m2_method_type_mismatch: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float32) at src/math.jl:10 not reduced: llvm.sqrt.f64 is Float64 in and out; the method's argument is Float32))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- m2_float32_all_match: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); trusts LLVM intrinsic llvm.sqrt.f32 = IEEE sqrt; trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt`
- m2_return_annotation_mismatch: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the method's return type is Float32))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- lnmean_named_but_arithmetic: `UNKNOWN: operator overload: ln_mean`
- lnmean_wrong_series_coefficient: `UNKNOWN: operator overload: ln_mean`
- lnmean_wide_switch: `UNKNOWN: operator overload: ln_mean`
- lnmean_no_diagonal_branch: `UNKNOWN: operator overload: ln_mean`
- lnmean_exact_with_diagonal: `VERIFIED [helper:math, overload:package-math]`
- lnmean_promote_forward: `VERIFIED [helper:math, overload:package-math]; inv_ln_mean read as the exact reciprocal log mean; the source's series differs by <= 1.11e-17 (relative); ln_mean read as the exact log mean; the source's series differs by <= 1.11e-17 (relative)`
- log_package_forward: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- log_package_wrong_in_helper: `UNKNOWN: package-level overload: log at src/math.jl:10 (A3'-1: not accepted (operator overload: log (log(Real) at src/math.jl:10 not reduced: (2 * Base.log(x)) is none of the A3' reductions)))`
- pref_default_selects_true_sqrt: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); under the package default preferences: sqrt=sqrt_NaN`
- pref_default_selects_wrong_sqrt: `UNKNOWN: package-level overload: sqrt at src/math.jl:13 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:13 not reduced: (2 * Base.sqrt(x)) is none of the A3' reductions))); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); under the package default preferences: sqrt=sqrt_fast`
- pref_not_static: `UNKNOWN: package-level overload: sqrt at src/math.jl:11 (A3'-2: inside @static if at src/math.jl:10 whose condition is not decided statically (_PREFERENCE_SQRT is not a preference constant with a static default)); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- c2_pref_bool_default: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); under the package default preferences: fast_sqrt=false`
- c2_log_intrinsic_in_helper: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); trusts LLVM intrinsic llvm.log.f64 = IEEE log`
- float64_only_with_wrong_generic: `UNKNOWN: package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10)); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- float64_only_single_method: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt`
- ext_device_override: `VERIFIED [helper:math, overload:package-math]; covers CPU dispatch; extension overrides in ext/ToyGPUExt.jl are not read; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); trusts LLVM intrinsic llvm.sqrt.f32 = IEEE sqrt; trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt`
- ext_cpu_override_wrong: `UNKNOWN: package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12)); ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative); trusts LLVM intrinsic llvm.sqrt.f32 = IEEE sqrt; trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt`
- decl_with_methods: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- decl_without_methods: `UNKNOWN [overload:package-math]: external call: cons2prim; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- struct_nextline_ctor: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- struct_nextline_ctor_wrong: `REFUTED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- struct_nextline_no_ctor: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- unused_shadow_max: `VERIFIED [helper:math, overload:package-math]; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- used_shadow_max: `UNKNOWN [overload:package-math]: operator overload: max; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
- qualified_max_unused: `UNKNOWN [overload:package-math]: operator overload: max; ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)`
