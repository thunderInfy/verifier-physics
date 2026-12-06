# Type Stability Guide

This guide covers patterns for ensuring type-stable Julia code across the CliMA ecosystem, with emphasis on Float32 compatibility for GPU simulations.

## 1. Float32 pollution checklist

When targeting GPUs (which typically use `Float32`) or working within strict inference environments (such as `ClimaCore.lazy()` broadcasts), even a single `Float64` operation can cause the compiler to infer a `Union{Float32, Float64}` return type, which blocks kernel fusion and triggers `BroadcastInferenceError`.

Common sources and fixes:

| Source             | ❌ Bad                         | ✅ Good                                         |
|:-------------------|:-------------------------------|:------------------------------------------------|
| Float literal      | `x + 1.2` (`1.2` is `Float64`) | `x + FT(1.2)`                                   |
| Infinity / NaN     | `Inf`, `NaN`                   | `FT(Inf)`, `FT(NaN)`                            |
| Random numbers     | `rand()`                       | `rand(FT)`                                      |
| Math constants     | `2 * π` converts to `Float64`  | `2 * FT(π)` (`x * π` is sufficient if `x::FT`)  |
| Rational exponent  | `x^(2//3)` (`Rational{Int64}` promotes to `Float64`) | `cbrt(x)^2` (see [gpu_performance.md §10](gpu_performance.md)) |
| Literal zero/one   | `0.0`, `1.0`                   | `zero(FT)`, `one(FT)`                           |

## 2. Detecting type instability

### `@code_warntype`

Visual inspection of inferred types. Look for red `Any` or `Union` annotations in the output.

```julia
@code_warntype my_function(args...)
```

### `JET.@report_opt`

Finds dynamic dispatch call sites in deep call graphs. Prefer it over `@code_warntype` for deeply nested code.

```julia
using JET
JET.@report_opt my_tendency(Y, p, t)
```

### `@inferred`

Fails at test time when the compiler cannot fully infer the return type. Use as a CI regression gate.

```julia
@test @inferred(my_physics_func(FT(1.0), FT(2.0))) isa FT
```

## 3. Abstract types in struct fields

Struct fields should be concrete or parametric for type stability and performance. See [SDP 4](../code-quality/software_design_patterns.md).

### Splitting dispatch on `Union{T, Nothing}`

When a struct contains an optional field typed as `Union{T, Nothing}`, accessing that field in a hot path triggers runtime type checks. Split the method on the type parameter so the branch is compiled away.

[code block removed]

## 4. Type-stability test template

Gate type stability with a test that iterates over both precisions:

[code block removed]

For functions returning a `NamedTuple`, verify every field:

[code block removed]

## 5. Diagnosing `BroadcastInferenceError`

A `BroadcastInferenceError` from `ClimaCore` usually means a function inside a `@.` or `lazy()` broadcast has a `Union` return type.

### Diagnosis steps

1. **Test the scalar function directly** with `@inferred` and `Float32` inputs, in addition to the broadcast-level test.
2. **Trigger all branches**: type instability often hides in conditional branches (for example, `iszero(x) ? Inf : ...`). Make reproduction scripts cover the edge cases (zeros, thresholds) that reach every path.
3. **Check `@code_warntype` output**: look for `Union{Float32, Float64}` in the return type, which indicates one branch is polluting the floating-point context.

### Common "false pass" scenario

A unit test passes with standard inputs and the integrated simulation fails when only edge-case inputs (zero, negative, large) reach the path containing the `Float64`, `Inf`, or `NaN` literal.

## 6. Prefer Base Julia's generic number functions

Use Base's generic number predicates (`iszero`, `isfinite`, `isinf`, `isone`, `isodd`, `isnan`) rather than hand-written comparisons. They have optimized methods per numeric type and return consistent types across numeric inputs, which reduces the risk of type instability.

## Self-correction

If this guide is discovered to be stale or missing a pattern, update it.
