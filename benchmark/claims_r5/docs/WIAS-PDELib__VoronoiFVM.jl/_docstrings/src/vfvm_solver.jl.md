# Docstrings from src/vfvm_solver.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: solve_step! (src/vfvm_solver.jl, line 13)]
signature: function solve_step!(

$(SIGNATURES)

Solve time step problem. This is the core routine
for implicit Euler and stationary solve.

[docstring: evaluate_residual_and_jacobian (src/vfvm_solver.jl, line 256)]
signature: function evaluate_residual_and_jacobian(sys, u; kwargs...)

    evaluate_residual_and_jacobian(system,u;
                                   t=0.0, tstep=Inf, embed=0.0, init_dirichlet=false)

Evaluate residual and jacobian at solution value u.
Returns a solution vector containing a copy of  residual, and an ExendableSparseMatrix
containing a copy of the linearization at u. The flag `init_dirichlet` controls whether
u should be adjusted to satisfy the Dirichlet boundary conditions specified by the system.

[docstring: solve_transient! (src/vfvm_solver.jl, line 267)]
signature: function solve_transient!(

        solve_transient(inival, system, times; kwargs...)
Solve transient or embedding problem.

[docstring: solve! (src/vfvm_solver.jl, line 551)]
signature: function CommonSolve.solve!(

    solve!(state; kwargs...)

Built-in solution method for [`VoronoiFVM.System`](@ref).  

Solves finite volume system the satate is belonging to.
Mutates the state and returns the solution.

For the keyword argumentsm see [`VoronoiFVM.solve`](@ref).

[docstring: solve (src/vfvm_solver.jl, line 665)]
signature: function CommonSolve.solve(sys::AbstractSystem; data = sys.physics.data, kwargs...)

    solve(system; kwargs...)

Built-in solution method for [`VoronoiFVM.System`](@ref).  

Keyword arguments:
- General for all solvers 
   - `inival` (default: 0) : Array created via [`unknowns`](@ref) or  number giving the initial value.
   - `control` (default: nothing): Pass instance of [`SolverControl`](@ref)
   -  All elements of [`SolverControl`](@ref) can be used as kwargs. Eventually overwrites values given via `control`
   - `params`: Parameters (Parameter handling is experimental and may change)

- __Stationary solver__:
  Invoked if neither `times` nor `embed`, nor `tstep` are given as keyword argument.
  - `time` (default: `0.0`): Set time value.
  Returns a [`DenseSolutionArray`](@ref) or [`SparseSolutionArray`](@ref)

- __Embedding (homotopy) solver__: Invoked if `embed` kwarg is given.
  Use homotopy embedding + damped Newton's method  to 
  solve a stationary problem or to solve series of parameter dependent problems.
  Parameter step control is performed according to solver control data.  Keyword arguments and default values are:
  - `embed` (default: `nothing` ): vector of parameter values to be reached exactly
  In addition,  all kwargs of the implicit Euler solver (besides `times`) are handled, including `handle_exceptions` (see below).  
  Step size control is performed based on the parameters `Δp, Δp_max, Δp_min, Δp_grow, Δp_decrease, Δu_opt, Δu_max_factor`.
  Returns a transient solution object `sol` containing the stored solution(s),  see [`TransientSolution`](@ref).

- __Implicit Euler transient solver__: Invoked if `times` kwarg is given.
  Use implicit Euler method  + damped   Newton's method  to 
  solve time dependent problem. Time step control is performed
  according to solver control data.  kwargs and default values are:
  - `times` (default: `nothing` ): vector of time values to be reached exactly
  - `pre` (default: `(sol,t)->nothing` ):  callback invoked before each time step
  - `post`  (default:  `(sol,oldsol, t, Δt)->nothing` ): callback invoked after each time step
  - `sample` (default:  `(sol,t)->nothing` ): callback invoked after timestep for all times in `times[2:end]`.
  - `delta` (default:  `(system, u,v,t, Δt)->norm(sys,u-v,Inf)` ):  Value  used to control the time step size `Δu`
  Step size control is performed based on the parameters `Δt, Δt_max, Δt_min, Δt_grow, Δt_decrease, Δu_opt, Δu_max_factor`.
  If `control.handle_exceptions` is true, if time step solution  throws an error,
  stepsize  is lowered, and  step solution is called again with a smaller time value.
  If `control.Δt<control.Δt_min`, solution is aborted with error.
  Returns a transient solution object `sol` containing the stored solution,  see [`TransientSolution`](@ref).

- __Implicit Euler timestep solver__.  Invoked if `tstep` kwarg is given. Solve one time step of the implicit Euler method.
  - `time` (default: `0`): Set time value. 
  - `tstep`: time step
  Returns a [`DenseSolutionArray`](@ref) or [`SparseSolutionArray`](@ref)
