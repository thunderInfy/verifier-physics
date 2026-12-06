# Docstrings from src/vfvm_solvercontrol.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: @kwdef (src/vfvm_solvercontrol.jl, line 13)]
signature: Base.@kwdef mutable struct SolverControl

    SolverControl
    SolverControl(;kwargs...)

Solver control parameter for time stepping, embedding, Newton method and linear solver control.
All field names can be used as keyword arguments for [`solve(system::VoronoiFVM.AbstractSystem; kwargs...)`](@ref)

Newton's method solves ``F(u)=0`` by the iterative procedure ``u_{i+1}=u_{i} - d_i F'(u_i)^{-1}F(u_i)``
starting with some initial value ``u_0``, where ``d_i`` is a damping parameter.

$(TYPEDFIELDS)

[docstring: verbose (src/vfvm_solvercontrol.jl, line 30)]
signature: verbose::Union{Bool, String}

Verbosity control. A collection of output categories is given in a string composed of the
following letters:
-  a: allocation warnings
-  d: deprecation warnings
-  e: time/parameter evolution log
-  n: newton solver log
-  l: linear solver log
Alternatively, a Bool value can be given, resulting in
- true: "neda"
- false: "da"
Switch off all output including deprecation warnings via `verbose=""`.
In the output, corresponding messages are marked e.g. via '[n]', `[a]` etc. (besides of '[l]')

For switching between printing output and logging output, see [`log_output!`](@ref) and [`print_output!`](@ref) .

[docstring: abstol (src/vfvm_solvercontrol.jl, line 36)]
signature: abstol::Float64

Tolerance (in terms of norm of Newton update):  
terminate if ``\\Delta u_i=||u_{i+1}-u_i||_\\infty <`` `abstol`.

[docstring: reltol (src/vfvm_solvercontrol.jl, line 42)]
signature: reltol::Float64

Tolerance (relative to the size of the first update):
terminate if ``\\Delta u_i/\\Delta u_1<`` `reltol`.

[docstring: maxiters (src/vfvm_solvercontrol.jl, line 47)]
signature: maxiters::Int

Maximum number of newton iterations.

[docstring: tol_round (src/vfvm_solvercontrol.jl, line 53)]
signature: tol_round::Float64

Tolerance for roundoff error detection:
terminate if   ``|\\;||u_{i+1}||_1 - ||u_{i}||_1\\;|/ ||u_{i}||_1<`` `tol_round` occurred `max_round` times in a row.

[docstring: tol_mono (src/vfvm_solvercontrol.jl, line 59)]
signature: tol_mono::Float64

Tolerance for monotonicity test:
terminate with error if ``\\Delta u_i/\\Delta u_{i-1}>`` `1/tol_mono`.

[docstring: damp_initial (src/vfvm_solvercontrol.jl, line 65)]
signature: damp_initial::Float64

Initial damping parameter ``d_0``.
To handle convergence problems, set this to a value less than 1.

[docstring: damp_growth (src/vfvm_solvercontrol.jl, line 71)]
signature: damp_growth::Float64

Damping parameter growth factor: ``d_{i+1}=\\min(d_i\\cdot`` `max_growth` ``,1)``.
It should be larger than 1.

[docstring: max_round (src/vfvm_solvercontrol.jl, line 77)]
signature: max_round::Int

Maximum number of consecutive iterations within roundoff error tolerance
The default effectively disables this criterion.

[docstring: unorm (src/vfvm_solvercontrol.jl, line 82)]
signature: unorm::Function

Calculation of Newton update norm

[docstring: updatecontrol (src/vfvm_solvercontrol.jl, line 89)]
signature: updatecontrol::Bool

If true (default) use newton update for convergence rate control.
Otherwise, use the last residual. The latter may be the better choice if
iterative linear solvers are used.

[docstring: rnorm (src/vfvm_solvercontrol.jl, line 94)]
signature: rnorm::Function

Functional for roundoff error calculation

[docstring: method_linear (src/vfvm_solvercontrol.jl, line 106)]
signature: method_linear::Union{Nothing, LinearSolve.SciMLLinearSolveAlgorithm}

Solver method for linear systems (see LinearSolve.jl). If given `nothing`, as default
are chosen: 
- `UMFPACKFactorization()` for sparse matrices with Float64 
- `SparspakFactorization()` for sparse matrices with  general number types.
-  Defaults from LinearSolve.jl for tridiagonal and banded matrices 

Any sparse direct and iterative solver available via [LinearSolve.jl](https://docs.sciml.ai/LinearSolve/stable/solvers/solvers/#Sparse-Matrices) can be chosen.

[docstring: reltol_linear (src/vfvm_solvercontrol.jl, line 111)]
signature: reltol_linear::Float64

Relative tolerance of iterative linear solver.

[docstring: abstol_linear (src/vfvm_solvercontrol.jl, line 116)]
signature: abstol_linear::Float64

Absolute tolerance of iterative linear solver.

[docstring: maxiters_linear (src/vfvm_solvercontrol.jl, line 121)]
signature: maxiters_linear::Int

Maximum number of iterations of linear solver

[docstring: factorize_every_newtonstep (src/vfvm_solvercontrol.jl, line 126)]
signature: factorize_every_newtonstep::Bool

Update preconditioner in each Newton step ?

[docstring: factorize_every_timestep (src/vfvm_solvercontrol.jl, line 131)]
signature: factorize_every_timestep::Int

Update preconditioner in every i-th timestep

[docstring: Δp (src/vfvm_solvercontrol.jl, line 136)]
signature: Δp::Float64

Initial parameter step for embedding.

[docstring: Δp_max (src/vfvm_solvercontrol.jl, line 141)]
signature: Δp_max::Float64

Maximal parameter step size.

[docstring: Δp_min (src/vfvm_solvercontrol.jl, line 146)]
signature: Δp_min::Float64

Minimal parameter step size.

[docstring: Δp_grow (src/vfvm_solvercontrol.jl, line 151)]
signature: Δp_grow::Float64

Maximal parameter step size growth. 

[docstring: Δp_decrease (src/vfvm_solvercontrol.jl, line 156)]
signature: Δp_decrease::Float64

Parameter step decrease factor upon rejection

[docstring: Δt (src/vfvm_solvercontrol.jl, line 161)]
signature: Δt::Float64

Initial time step  size.

[docstring: Δt_max (src/vfvm_solvercontrol.jl, line 166)]
signature: Δt_max::Float64

Maximal time step size. 

[docstring: Δt_min (src/vfvm_solvercontrol.jl, line 171)]
signature: Δt_min::Float64

Minimal time step size.

[docstring: Δt_grow (src/vfvm_solvercontrol.jl, line 176)]
signature: Δt_grow::Float64

Maximal time step size growth.

[docstring: Δt_decrease (src/vfvm_solvercontrol.jl, line 181)]
signature: Δt_decrease::Float64

Time step decrease factor upon rejection

[docstring: Δu_opt (src/vfvm_solvercontrol.jl, line 188)]
signature: Δu_opt::Float64

Optimal size of update for time stepping and embedding.
The algorithm tries to keep the difference in norm between "old" and "new" 
solutions  approximately at this value.

[docstring: Δu_max_factor (src/vfvm_solvercontrol.jl, line 194)]
signature: Δu_max_factor::Float64

Control maximum  sice of update `Δu` for time stepping and embedding relative to
`Δu_opt`. Time steps with `Δu > Δu_max_factor*Δu_opt` will be rejected.

[docstring: force_first_step (src/vfvm_solvercontrol.jl, line 199)]
signature: force_first_step::Bool

Force first timestep.

[docstring: num_final_steps (src/vfvm_solvercontrol.jl, line 205)]
signature: num_final_steps::Int

Number of final steps to adjust at end of time interval in order 
to prevent breakdown of step size.

[docstring: handle_exceptions (src/vfvm_solvercontrol.jl, line 216)]
signature: handle_exceptions::Bool

Handle exceptions during transient solver and parameter embedding. 
If `true`, exceptions in Newton solves are caught, the embedding resp. time step is lowered, 
and solution is retried. Moreover, if embedding or time stepping fails (e.g. due to reaching
minimal step size), a warning is issued, and a solution is returned with all steps calculated
so far.

Otherwise (by default) errors are thrown.

[docstring: store_all (src/vfvm_solvercontrol.jl, line 221)]
signature: store_all::Bool

Store all steps of transient/embedding problem:

[docstring: in_memory (src/vfvm_solvercontrol.jl, line 226)]
signature: in_memory::Bool

Store transient/embedding solution in memory

[docstring: log (src/vfvm_solvercontrol.jl, line 231)]
signature: log

Record history

[docstring: edge_cutoff (src/vfvm_solvercontrol.jl, line 236)]
signature: edge_cutoff::Float64

Edge parameter cutoff for rectangular triangles.

[docstring: pre (src/vfvm_solvercontrol.jl, line 241)]
signature: pre::Function

Function `pre(sol,t)` called before time/embedding step

[docstring: post (src/vfvm_solvercontrol.jl, line 246)]
signature: post::Function

Function `post(sol,oldsol,t,Δt)` called after successful time/embedding step

[docstring: sample (src/vfvm_solvercontrol.jl, line 251)]
signature: sample::Function

Function `sample(sol,t)` to be called for each `t in times[2:end]`

[docstring: delta (src/vfvm_solvercontrol.jl, line 257)]
signature: delta::Function

Time step error estimator. A function `Δu=delta(system,u,uold,t,Δt)` to
calculate `Δu`.

[docstring: fixed_timesteps! (src/vfvm_solvercontrol.jl, line 320)]
signature: function fixed_timesteps!(control, Δt; grow = 1.0)

````
fixed_timesteps!(control,Δt; grow=1.0)
````

Modify control data such that the time steps are fixed to a
geometric sequence such that Δt_new=Δt_old*grow

[docstring: NewtonControl (src/vfvm_solvercontrol.jl, line 340)]
signature: const NewtonControl

    NewtonControl

Legacy name of SolverControl
