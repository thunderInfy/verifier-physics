# Docstrings from src/utilities/update_signal_handler.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: UpdateSignal (src/utilities/update_signal_handler.jl, line 11)]
signature: abstract type UpdateSignal end

    UpdateSignal

A signal that gets passed to an `UpdateSignalHandler`
whenever a certain operation is performed.

[docstring: UpdateSignalHandler (src/utilities/update_signal_handler.jl, line 20)]
signature: abstract type UpdateSignalHandler end

    UpdateSignalHandler

Decide whether to update a value upon receiving an appropriate
[`UpdateSignal`](@ref). Query via
`needs_update!(::UpdateSignalHandler, ::UpdateSignal)`.

[docstring: NewTimeStep (src/utilities/update_signal_handler.jl, line 29)]
signature: struct NewTimeStep{T} <: UpdateSignal

    NewTimeStep(t)

The signal for a new time step at time `t`.

[docstring: NewNewtonSolve (src/utilities/update_signal_handler.jl, line 39)]
signature: struct NewNewtonSolve <: UpdateSignal end

    NewNewtonSolve()

Signal emitted at the start of each Newton solve (once per implicit
Runge-Kutta stage).

[docstring: NewNewtonIteration (src/utilities/update_signal_handler.jl, line 46)]
signature: struct NewNewtonIteration <: UpdateSignal end

    NewNewtonIteration()

The signal for a new iteration of Newton's method.

[docstring: WithDSS (src/utilities/update_signal_handler.jl, line 65)]
signature: abstract type WithDSS <: UpdateSignal end

    WithDSS

Broadest DSS-site signal type. Use `UpdateEvery(WithDSS)` to fire a hook
at every `dss!` call (including pre-implicit and post-`initialize_imp!`).

[docstring: EndOfStage (src/utilities/update_signal_handler.jl, line 74)]
signature: abstract type EndOfStage <: WithDSS end

    EndOfStage

Signal type for state-ready-for-tendency-evaluation moments (post-Newton
in implicit stages, right after DSS in explicit-only stages, and end of
step). A subset of [`WithDSS`](@ref).

[docstring: EndOfStep (src/utilities/update_signal_handler.jl, line 81)]
signature: abstract type EndOfStep <: EndOfStage end

    EndOfStep

Signal type for the end of a full time step. A subset of [`EndOfStage`](@ref).

[docstring: UpdateEvery (src/utilities/update_signal_handler.jl, line 96)]
signature: struct UpdateEvery{U <: UpdateSignal} <: UpdateSignalHandler end

    UpdateEvery(update_signal_type)

Perform the update whenever `needs_update!` receives an `UpdateSignal`
whose type is `update_signal_type` **or a subtype of it**. The subtype
matching means a broad handler like `UpdateEvery(WithDSS)` fires on any
`EndOfStage` / `EndOfStep` event as well.

[docstring: UpdateEveryN (src/utilities/update_signal_handler.jl, line 110)]
signature: struct UpdateEveryN{U <: UpdateSignal, C, R <: Union{Nothing, UpdateSignal}} <:

    UpdateEveryN(n, update_signal_type, reset_signal_type = Nothing)

Perform the update every `n`-th time `needs_update!` receives an
`UpdateSignal` of type `update_signal_type`. The internal counter cycles
through `0, 1, …, n-1`, and the update is performed when the counter is `0`.
If `reset_signal_type` is specified, the counter is also reset to `0` whenever
`needs_update!` receives a signal of that type.

[docstring: UpdateEveryDt (src/utilities/update_signal_handler.jl, line 144)]
signature: struct UpdateEveryDt{T, BR, FTR} <: UpdateSignalHandler

    UpdateEveryDt(dt)

Perform the update whenever `needs_update!` receives a [`NewTimeStep`](@ref)
signal and the elapsed time since the last update is at least `dt`. The first
`NewTimeStep` always performs the update.
