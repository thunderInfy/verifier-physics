# Docstrings from src/callbacks_step/save_restart.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SaveRestartCallback (src/callbacks_step/save_restart.jl, line 15)]
signature: struct SaveRestartCallback

    SaveRestartCallback(; interval=0,
                          save_final_restart=true,
                          output_directory="out")

Save the current numerical solution in a restart file every `interval` time steps.

[docstring: load_time (src/callbacks_step/save_restart.jl, line 128)]
signature: function load_time(restart_file::AbstractString)

    load_time(restart_file::AbstractString)

Load the time saved in a `restart_file`.

[docstring: load_timestep (src/callbacks_step/save_restart.jl, line 139)]
signature: function load_timestep(restart_file::AbstractString)

    load_timestep(restart_file::AbstractString)

Load the time step number (`iter` in OrdinaryDiffEq.jl) saved in a `restart_file`.

[docstring: load_timestep! (src/callbacks_step/save_restart.jl, line 152)]
signature: function load_timestep!(integrator, restart_file::AbstractString)

    load_timestep!(integrator, restart_file::AbstractString)

Load the time step number saved in a `restart_file` and assign it to both the time step
number and the number of accepted steps
(`iter` and `stats.naccept` in OrdinaryDiffEq.jl, respectively) in `integrator`.

[docstring: load_dt (src/callbacks_step/save_restart.jl, line 162)]
signature: function load_dt(restart_file::AbstractString)

    load_dt(restart_file::AbstractString)

Load the time step size (`dt` in OrdinaryDiffEq.jl) saved in a `restart_file`.

[docstring: load_adaptive_time_integrator! (src/callbacks_step/save_restart.jl, line 178)]
signature: function load_adaptive_time_integrator!(integrator, restart_file::AbstractString)

    load_adaptive_time_integrator!(integrator, restart_file::AbstractString)

Load the context information for time integrators with error-based step size control
saved in a `restart_file`.
