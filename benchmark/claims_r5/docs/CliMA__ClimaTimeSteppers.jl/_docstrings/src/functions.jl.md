# Docstrings from src/functions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractClimaODEFunction (src/functions.jl, line 12)]
signature: abstract type AbstractClimaODEFunction end

    AbstractClimaODEFunction

Abstract supertype for ODE function wrappers in ClimaTimeSteppers.

Subtypes:
- [`ClimaODEFunction`](@ref): IMEX / Rosenbrock tendency container.

[docstring: ClimaODEFunction (src/functions.jl, line 105)]
signature: struct ClimaODEFunction{

    ClimaODEFunction(; T_imp!, [dss!], [constrain_state!], [initialize_imp!], [cache!], [cache_imp!])
    ClimaODEFunction(; T_exp!, [T_lim!], [T_imp!], [lim!], [dss!], [constrain_state!], [initialize_imp!], [cache!], [cache_imp!])
    ClimaODEFunction(; T_exp_T_lim!, [T_imp!], [lim!], [dss!], [constrain_state!], [initialize_imp!], [cache!], [cache_imp!])

Container for all tendency and auxiliary functions used by IMEX and Rosenbrock
time-stepping algorithms. Tendencies set to `nothing` are skipped, avoiding
unnecessary allocations.

# Keyword Arguments

**Tendency functions** (at least one must be provided):
- `T_exp!(du, u, p, t)`: explicit tendency (not limited).
- `T_lim!(du, u, p, t)`: explicit tendency passed through the limiter.
- `T_exp_T_lim!(du_exp, du_lim, u, p, t)`: fused alternative to separate `T_exp!`/`T_lim!`.
- `T_imp!`: implicit tendency — typically an [`ClimaTimeSteppers.ODEFunction`](@ref) carrying Jacobian info.
- `T_post_imp!(du, u, p, t)`: extra tendency evaluated at the Newton-solved stage
    state `U*` and applied as `U ← U* + dtγ · du`. This is *Lie-Trotter
    operator splitting* that approximates the fully-implicit stage equation
    `U = U_start + dtγ · (T_imp(U) + T_post_imp(U))` when including
    `T_post_imp` in the Newton residual and/or the Jacobian is inconvenient,
    expensive, or numerically fragile (e.g., upwind corrections where the sign
    of a velocity may flip during the Newton step). Instead, we solve
    `U' = U_start + dtγ · T_imp(U')` with Newton and correct
    `U ← U' + dtγ · T_post_imp(U')`. The splitting error at the stage is
    `−dtγ² · (J_imp + J_post) · T_post_imp(U*)`, i.e.
    `O(dtγ² · ‖T_post_imp‖ · ‖J‖)`; because the coefficient scales with
    `‖T_post_imp‖` rather than the whole `‖T_imp + T_post_imp‖`, it is smaller
    than what a quasi-Newton solve with the same partial Jacobian would give at
    `max_iters = 1`. The splitting error does not vanish with additional
    Newton iterations, so including this option is best reserved for
    `T_post_imp` terms whose magnitude is genuinely small (grid-scale flux
    corrections, weak nonlinear closures). The correction is folded into
    `T_imp[i]` for downstream stage assembly, but does NOT participate in the
    linear solve.

**Auxiliary functions** (default to no-ops):
- `lim!(u, p, t, u_ref)`: limiter applied after incrementing `u` from `u_ref` by `T_lim!`.
- `dss!(u, p, t)`: direct stiffness summation (spectral element continuity).
- `constrain_state!(u, p, t)`: applies physical constraints to `u`; fired at points
    controlled by `update_constrain_state` (defaults to every `EndOfStep`).
- `initialize_imp!(u, p, γdt)`: called once per implicit stage to set up the Newton solve.
- `cache!(u, p, t)`: update the parameter cache `p` to reflect state `u`; fired at
    points controlled by `update_cache` (defaults to every `EndOfStage`).
- `cache_imp!(u, p, t)`: update cache components needed by `T_imp!` (defaults to `cache!`).

**Update-signal handlers** (control when `cache!` / `constrain_state!` fire):
- `update_cache::UpdateSignalHandler`: policy for `cache!` (default: `UpdateEvery(EndOfStage)`).
- `update_constrain_state::UpdateSignalHandler`: policy for `constrain_state!`
    (default: `UpdateEvery(EndOfStep)`).

Use `UpdateEvery(EndOfStep)` to fire only at step end, `UpdateEvery(EndOfStage)` at
every state-ready-for-tendency-eval point, or `UpdateEvery(WithDSS)` immediately
before every `dss!` call (useful when constraints must be enforced on every
DSS-going state, including pre-implicit and post-`initialize_imp!` states).
Use `UpdateEveryN(n, ...)` to skip every N-th call; see [`UpdateSignalHandler`](@ref).

# Fields
- `T_exp_T_lim!`: fused explicit tendency function (built from `T_exp!`/`T_lim!` at construction).
- `T_imp!`: implicit tendency function (or `nothing`).
- `T_post_imp!`: post-Newton correction tendency function (or `nothing`).
- `lim!`: monotonicity limiter.
- `dss!`: direct stiffness summation operator.
- `constrain_state!`: physical-constraint enforcer.
- `initialize_imp!`: implicit-stage initializer.
- `cache!`: parameter cache updater.
- `cache_imp!`: implicit-specific cache updater.
- `update_cache`: signal-handler policy for `cache!`.
- `update_constrain_state`: signal-handler policy for `constrain_state!`.
- `HasLim` (type parameter): `true` when the limiter path should be used.
- `HasExp` (type parameter): `true` when there is an explicit tendency.
- `HasExpLim` (type parameter): `true` when there is a fused explicit/limiter tendency.
- `HasImp` (type parameter): `true` when there is an implicit tendency.
- `HasPostImp` (type parameter): `true` when there is a post-Newton correction tendency.

Internally, `T_exp!` and `T_lim!` are merged into a single `T_exp_T_lim!`
at construction time.

# Examples
[code block removed]

[docstring: has_T_exp (src/functions.jl, line 204)]
signature: has_T_exp(f)

Return `true` when the ODE function has an explicit tendency.

[docstring: has_T_lim (src/functions.jl, line 213)]
signature: has_T_lim(f)

Return `true` when the ODE function uses the limiter path.

[docstring: has_T_exp_T_lim (src/functions.jl, line 221)]
signature: has_T_exp_T_lim(f)

Return `true` when the ODE function has a fused explicit/limiter tendency.

[docstring: has_T_imp (src/functions.jl, line 230)]
signature: has_T_imp(f)

Return `true` when the ODE function has an implicit tendency.

[docstring: has_T_post_imp (src/functions.jl, line 239)]
signature: has_T_post_imp(f)

Return `true` when the ODE function has a post-Newton correction tendency.

[docstring: initialize_function! (src/functions.jl, line 254)]
signature: initialize_function!(f, u0, p, t0)

    initialize_function!(f, u0, p, t0)

Call the parameter-cache initializer for `f` at `(u0, p, t0)`. Called by
[`init`](@ref) to set up the initial cache state. No-op for non-Clima
functions.

[docstring: ForwardEulerODEFunction (src/functions.jl, line 272)]
signature: struct ForwardEulerODEFunction{F, J, W, T}

    ForwardEulerODEFunction(f; jac_prototype, Wfact, tgrad)

An ODE function whose call signature is `f(un, u, p, t, dt)`, computing a
forward-Euler-style update `un .= u .+ dt * tendency(u, p, t)`.

# Arguments
- `f`: callable with signature `f(un, u, p, t, dt)`

# Keyword Arguments
- `jac_prototype`: prototype matrix for the Jacobian
- `Wfact`: function `Wfact(W, u, p, dtγ, t)` computing ``W = dt\\gamma\\, J - I``.
- `tgrad`: function `tgrad(∂f∂t, u, p, t)` for the explicit time derivative.

[docstring: OffsetODEFunction (src/functions.jl, line 305)]
signature: mutable struct OffsetODEFunction{F, S, A}

    OffsetODEFunction(f, α, β, γ, x)

Internal wrapper used by multirate methods. Evaluate `f` with a time offset
and add a constant forcing term:

```math
f(u, p, \\alpha + \\beta t) + \\gamma \\cdot x
```

Supports 3-arg (out-of-place), 4-arg, 5-arg (`α`), and 6-arg (`α, β`)
in-place call forms.

# Fields
- `f`: the wrapped ODE function.
- `α`: time offset.
- `β`: time scaling factor.
- `γ`: forcing coefficient.
- `x`: forcing vector.

This is a `mutable struct`, so multirate outer solvers can update the scalar
coefficients (`α`, `β`, `γ`) in place between stages.
