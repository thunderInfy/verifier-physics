# Docstrings from src/utilities/fused_increment.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: fused_increment (src/utilities/fused_increment.jl, line 36)]
signature: function fused_increment end

    fused_increment(u, dt, sc::SparseCoeffs, tend, v)

Return a lazy broadcasted expression equivalent to

    `u + ∑ⱼ dt scⱼ  tendⱼ for j in 1:i`
    or
    `u + ∑ⱼ dt scᵢⱼ tendⱼ for j in 1:(i-1)`

depending on the dimensions of the coefficients in `sc`. Zero
coefficients are dropped at compile-time via `SparseCoeffs`.

Implemented as `broadcasted(+, u, fused_raw_increment(dt, sc, tend, v))`;
when all coefficients are zero the `NullBroadcasted` returned by
[`fused_raw_increment`](@ref) makes the result equivalent to `u`.


# Examples

Fused 2D coefficients case:
```julia
for j in 1:(i - 1)
    iszero(a_imp[i, j]) && continue
    @. U += dt * a_imp[i, j] * T_imp[j]
end
```

Fused 1D coefficients case:
```julia
for j in 1:s
    iszero(b_exp[j]) && continue
    @. temp += dt * b_exp[j] * T_lim[j]
end
```

[docstring: fused_raw_increment (src/utilities/fused_increment.jl, line 111)]
signature: function fused_raw_increment end

    fused_raw_increment(dt, sc::SparseCoeffs, tend, v)

Return a lazy broadcasted expression equivalent to

    `∑ⱼ dt scⱼ  tendⱼ for j in 1:i`
    or
    `∑ⱼ dt scᵢⱼ tendⱼ for j in 1:(i-1)`

depending on the dimensions of the coefficients in `sc`. Zero
coefficients are dropped at compile-time via `SparseCoeffs`.

Return `NullBroadcasted()` when the index range is empty or all
coefficients are zero.

[docstring: fused_increment! (src/utilities/fused_increment.jl, line 186)]
signature: @inline function fused_increment!(u, dt, sc, tend, v)

    fused_increment!(u, dt, sc, tend, v)

Materialize the fused increment `∑ⱼ dt scⱼ tendⱼ` in place:

    `@. u += ∑ⱼ dt scⱼ tendⱼ`

No-op when all coefficients are zero.

[docstring: assign_fused_increment! (src/utilities/fused_increment.jl, line 204)]
signature: @inline function assign_fused_increment!(U, u, dt, sc, tend, v)

    assign_fused_increment!(U, u, dt, sc, tend, v)

Materialize the fused increment into `U`:

    `@. U = u + ∑ⱼ dt scⱼ tendⱼ`

When all coefficients are zero, this reduces to `@. U = u` (via
`NullBroadcasted`).

[docstring: assign_with_increments! (src/utilities/fused_increment.jl, line 223)]
signature: @inline function assign_with_increments!(

    assign_with_increments!(U, base, inc_exp, inc_imp)

Assign `U .= base + inc_exp + inc_imp`, safely handling the case where either
`inc_exp` or `inc_imp` (or both) is a `NullBroadcasted`.

The standard `@. U = base + inc_exp + inc_imp` expands to nested calls to
`Base.broadcasted`, which routes through `combine_styles` / `result_style`.
Because `NullBroadcasted <: AbstractBroadcasted` (not `<: BroadcastStyle`),
combining it with a real `Broadcasted` argument triggers a `MethodError` for
`result_style(::NullBroadcasted)`. This helper avoids that by dispatching on
the concrete types of both increments at compile time.
