# Docstrings from src/timesteps.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: pick_next_timestep (src/timesteps.jl, line 68)]
signature: function pick_next_timestep(sel::IterationTimestepSelector, sim, config, dt_prev, dT, forces, reports, current_reports, step_index, new_step)

    pick_next_timestep(sel::IterationTimestepSelector, sim, config, dt_prev, dT, forces, reports, current_reports, step_index, new_step)

Pick the next time-step for `IterationTimestepSelector`. This function uses the
number of iterations from previous timesteps to estimate the relationship
between the last and the new time step.

[docstring: @kwdef (src/timesteps.jl, line 158)]
signature: Base.@kwdef struct LimitByFailedTimestepSelector <: AbstractTimestepSelector

    sel = LimitByFailedTimestepSelector(num = 10, factor = 0.9)

Limit the timestep by the shortest of `num` failed timesteps, reducing the
timestep by `factor` multiplied by the shortest failed timestep. If no
time-steps failed during the last `num` steps, the timestep is not changed.

[docstring: successful_reports (src/timesteps.jl, line 181)]
signature: function successful_reports(old_reports, current_reports, step_index, n = 1; success = r -> r[:success])

    successful_reports(old_reports, current_reports, step_index, n = 1)

Get the `n` last successful solve reports from all previous reports
(old_reports) and the current ministep set. You can optionally provide a
function that replaces the default definition of `success=r->r[:success]`.

[docstring: successful_reports (src/timesteps.jl, line 218)]
signature: function successful_reports(reports, current_reports = missing; step = length(reports) + 1, n = 1, kwarg...)

    successful_reports(reports; step = length(reports), n = 1)

Get last n successful reports starting at the end of `step` and reversing
backwards until `n` values have been found. `n` can be set to `Inf` to produce
all successful reports.

[docstring: linear_timestep_selection (src/timesteps.jl, line 233)]
signature: function linear_timestep_selection(x, x0, x1, dt0, dt1, rtol = 1.0e-3)

    linear_timestep_selection(x, x0, x1, dt0, dt1)

Produce linear estimate of timestep `dt` for some value `x` from observed
observations. If the observations have the same `x` or `dt` values, a simple
scaling based on the `x1` value is used.

[docstring: compress_timesteps (src/timesteps.jl, line 255)]
signature: function compress_timesteps(timesteps, forces = nothing; max_step = Inf)

    compress_timesteps(timesteps, forces = nothing; max_step = Inf)

Compress a set of timesteps and forces to the largest possible steps that still
covers the same interval and changes forces at exactly the same points in time,
while being limited to a maximum size of `max_step`.

[docstring: compress_timesteps (src/timesteps.jl, line 311)]
signature: function compress_timesteps(case::JutulCase; kwarg...)

    compress_timesteps(case::JutulCase; max_step = Inf)

Compress time steps for a Jutul case. See [`compress_timesteps`](@ref) for the
general case.
