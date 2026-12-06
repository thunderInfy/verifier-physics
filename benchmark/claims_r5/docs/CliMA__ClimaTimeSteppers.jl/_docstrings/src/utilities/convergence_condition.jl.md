# Docstrings from src/utilities/convergence_condition.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ConvergenceCondition (src/utilities/convergence_condition.jl, line 31)]
signature: abstract type ConvergenceCondition end

    ConvergenceCondition

An abstract type for objects that can check whether a sequence of non-negative
scalar values `val[0], val[1], val[2], ...` has converged to some limit `L`,
given the errors `err[iter] = |val[iter] - L|`.

Every subtype of `ConvergenceCondition` must define
    `has_converged(::ConvergenceCondition, cache, val, err, iter)`.
The `cache`, which is set to `nothing` by default, may be used to store
information from previous iterations that is useful for determining convergence.
In order to have access to a `cache` of some particular type, a subtype of
`ConvergenceCondition` should define
    `cache_type(::ConvergenceCondition, ::Type{FT})`.
To specify on which iterations this cache should be updated, it should define
    `needs_cache_update(::ConvergenceCondition, iter)`.
To specify how the cache should be update on those iterations, it should define
    `updated_cache(::ConvergenceCondition, cache, val, err, iter)`.

Although `cache_type` can call `promote_type` to prevent potential type
instability errors, this should be avoided in order to ensure that users write
type-stable code.

[docstring: MaximumError (src/utilities/convergence_condition.jl, line 41)]
signature: struct MaximumError{FT} <: ConvergenceCondition

    MaximumError(max_err)

Checks whether `err[iter] ≤ max_err`. Since `err[iter] ≥ 0`, this can only be
`true` if `max_err ≥ 0`.

[docstring: MaximumRelativeError (src/utilities/convergence_condition.jl, line 52)]
signature: struct MaximumRelativeError{FT} <: ConvergenceCondition

    MaximumRelativeError(max_rel_err)

Checks whether `err[iter] ≤ max_rel_err * val[iter]`. Since `err[iter] ≥ 0` and
`val[iter] ≥ 0`, this can only be `true` if `max_rel_err ≥ 0`.

[docstring: MaximumErrorReduction (src/utilities/convergence_condition.jl, line 66)]
signature: struct MaximumErrorReduction{FT} <: ConvergenceCondition

    MaximumErrorReduction(max_reduction)

Checks whether `err[iter] ≤ max_reduction * err[0]` for all `iter ≥ 1`. Since
`err[iter] ≥ 0`, this can only be `true` if `max_reduction ≥ 0`. Also, it must
be the case that `max_reduction ≤ 1` in order for the sequence to not diverge
(i.e., to avoid `err[iter] > err[0]`).

[docstring: MinimumRateOfConvergence (src/utilities/convergence_condition.jl, line 94)]
signature: struct MinimumRateOfConvergence{FT, FT2} <: ConvergenceCondition

    MinimumRateOfConvergence(rate, order = 1)

Stop iterating when convergence is too slow. Reports `has_converged = true`
(i.e., "stop the iteration") when `err[iter] ≥ rate * err[iter - 1]^order`
for any `iter ≥ 1`. In other words, if the error fails to decrease fast
enough relative to the previous iteration, the solver gives up.

!!! note
    Despite the name `has_converged`, a `true` result here means the
    iteration should *stop* because convergence is stalling — not that the
    sequence has converged to the limit. This is a **divergence / stagnation
    detector**, consistent with the `ConvergenceChecker` interface where
    `is_converged!` returning `true` triggers a `break`.

Typical values: `rate ∈ (0, 1]`, `order ≥ 1`.

[docstring: MultipleConditions (src/utilities/convergence_condition.jl, line 113)]
signature: struct MultipleConditions{CC, C} <: ConvergenceCondition

    MultipleConditions(condition_combiner = all, conditions...)

Checks multiple `ConvergenceCondition`s, combining their results with either
`all` or `any`.
