# Solvers

The package comes with a [built-in solve method](@ref "Built-in solver") which solves 
stationary problems, homotopy embedding problems and transient problems 
via the implicit Euler method. In particular, the transient solver allows to use
nonlinear storage terms.

Alternatively, [OrdinaryDiffEq.jl based solvers](@ref diffeq) can be used 
for transient problems.


## Built-in solver
This solver and its default parameters are tuned for robustness,
possibly at the expense of solution speed. Careful tuning of the parameters, or -- in the case of transient problems --
the choice of a [OrdinaryDiffEq.jl based solver](@ref diffeq) can significantly improve the performance.

Overview:
- [Solve method](@ref "Solve method")
- [Solver control](@ref "Solver control")
- [System state](@ref "System state")
- [Linear solver control](@ref "Linear solver control")
- [History handling](@ref "History handling")
- [Matrix extraction](@ref "Matrix extraction")

### Solve method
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

### Solver control
[code block removed]
[docstring: fixed_timesteps! (src/vfvm_solvercontrol.jl, line 320)]
signature: function fixed_timesteps!(control, Δt; grow = 1.0)

````
fixed_timesteps!(control,Δt; grow=1.0)
````

Modify control data such that the time steps are fixed to a
geometric sequence such that Δt_new=Δt_old*grow

### System state

[docstring: SystemState (src/vfvm_state.jl, line 16)]
signature: mutable struct SystemState{

$(TYPEDEF)

Structure holding state information for finite volume system.


Type parameters:
- Tv: element type of solution vectors and matrix
- TMatrix:  matrix type
- TSolArray: type of solution vector: (Matrix or SparseMatrixCSC)
- TData: type of user data

Type fields:
$(TYPEDFIELDS)

[docstring: SystemState (src/vfvm_state.jl, line 99)]
signature: function SystemState(

    SystemState(Tv, system; data=system.physics.data, matrixtype=system.matrixtype)

Create state information for finite volume system.

Arguments:
- `Tv`: value type of unknowns, matrix
- `system`: Finite volume system

Keyword arguments:
- `data`: User data. Default: `data(system)`
- `matrixtype`. Default: `system.matrixtype`

[docstring: SystemState (src/vfvm_state.jl, line 165)]
signature: SystemState(system::AbstractSystem{Tv, Tc, Ti, Tm}; kwargs...) where {Tv, Tc, Ti, Tm}

    SystemState(system; kwargs...)

Shortcut for creating state with value type defined by `Tv` type parameter of system

[docstring: SystemState (src/vfvm_state.jl, line 16)]
signature: mutable struct SystemState{

$(TYPEDEF)

Structure holding state information for finite volume system.


Type parameters:
- Tv: element type of solution vectors and matrix
- TMatrix:  matrix type
- TSolArray: type of solution vector: (Matrix or SparseMatrixCSC)
- TData: type of user data

Type fields:
$(TYPEDFIELDS)

[docstring: SystemState (src/vfvm_state.jl, line 99)]
signature: function SystemState(

    SystemState(Tv, system; data=system.physics.data, matrixtype=system.matrixtype)

Create state information for finite volume system.

Arguments:
- `Tv`: value type of unknowns, matrix
- `system`: Finite volume system

Keyword arguments:
- `data`: User data. Default: `data(system)`
- `matrixtype`. Default: `system.matrixtype`

[docstring: SystemState (src/vfvm_state.jl, line 165)]
signature: SystemState(system::AbstractSystem{Tv, Tc, Ti, Tm}; kwargs...) where {Tv, Tc, Ti, Tm}

    SystemState(system; kwargs...)

Shortcut for creating state with value type defined by `Tv` type parameter of system

[docstring: SystemState (src/vfvm_state.jl, line 16)]
signature: mutable struct SystemState{

$(TYPEDEF)

Structure holding state information for finite volume system.


Type parameters:
- Tv: element type of solution vectors and matrix
- TMatrix:  matrix type
- TSolArray: type of solution vector: (Matrix or SparseMatrixCSC)
- TData: type of user data

Type fields:
$(TYPEDFIELDS)

[docstring: SystemState (src/vfvm_state.jl, line 99)]
signature: function SystemState(

    SystemState(Tv, system; data=system.physics.data, matrixtype=system.matrixtype)

Create state information for finite volume system.

Arguments:
- `Tv`: value type of unknowns, matrix
- `system`: Finite volume system

Keyword arguments:
- `data`: User data. Default: `data(system)`
- `matrixtype`. Default: `system.matrixtype`

[docstring: SystemState (src/vfvm_state.jl, line 165)]
signature: SystemState(system::AbstractSystem{Tv, Tc, Ti, Tm}; kwargs...) where {Tv, Tc, Ti, Tm}

    SystemState(system; kwargs...)

Shortcut for creating state with value type defined by `Tv` type parameter of system

[docstring: solve! (src/vfvm_impedance.jl, line 208)]
signature: function CommonSolve.solve!(UZ::AbstractMatrix{Complex{Tv}}, impedance_system::ImpedanceSystem{Tv}, ω) where {Tv}

$(SIGNATURES)

Solve the impedance system for given frequency `ω`.

[docstring: solve! (src/vfvm_solver.jl, line 551)]
signature: function CommonSolve.solve!(

    solve!(state; kwargs...)

Built-in solution method for [`VoronoiFVM.System`](@ref).  

Solves finite volume system the satate is belonging to.
Mutates the state and returns the solution.

For the keyword argumentsm see [`VoronoiFVM.solve`](@ref).

[docstring: similar (src/vfvm_sparsesolution.jl, line 87)]
signature: function Base.similar(this::SparseSolutionArray{T, N, Ti}) where {T, N, Ti}

$(SIGNATURES)

Create a similar uninitialized sparse solution array

[docstring: similar (src/vfvm_state.jl, line 173)]
signature: function Base.similar(state::SystemState; data = state.data)

    similar(state; data=state.data)

Create a new state of with the same system, different work arrays, and possibly different data.
The matrix of the new state initially shares the sparsity structure with `state`.


### Linear solver control
Linear systems are solved using LinearSolve.jl. 
Linear solve compatible solver strategies (factorizations, iterative solvers) can be
specified wia  `method_linear` keyword argument to LinearSolve (equivalent to the `method_linear` 
entry of [`SolverControl`](@ref).

Currently supported possibilities are documented in the
[documentation of ExtendableSparse.jl](https://wias-pdelib.github.io/ExtendableSparse.jl/stable/linearsolve/#Solving-with-LinearSolve.jl).

VoronoiFVM.jl provides partitioning methods for block preconditioners.
[docstring: Equationwise (src/vfvm_system.jl, line 1122)]
signature: struct Equationwise end

    $(TYPEDEF)

Equationwise partitioning mode.

[docstring: partitioning (src/vfvm_system.jl, line 1131)]
signature: function partitioning(system::DenseSystem, ::Equationwise)

    partitioning(system, mode)

Calculate partitioning of system unknowns to be used in block preconditioners.
Possible modes:
- [`Equationwise`](@ref)()



### History handling
If `log` is set to true in `solve`, the history of newton iterations and  time/embedding
steps is recorded and returned as `history(solution)`

[code block removed]
[code block removed]
[code block removed]
[docstring: summary (src/vfvm_history.jl, line 47)]
signature: function Base.summary(h::NewtonSolverHistory)

    summary(h::NewtonSolverHistory)

Return named tuple summarizing history.

[docstring: summary (src/vfvm_history.jl, line 113)]
signature: function Base.summary(hh::TransientSolverHistory)

    summary(h::TransientSolverHistory)

Return named tuple summarizing history.

[docstring: summary (src/vfvm_history.jl, line 47)]
signature: function Base.summary(h::NewtonSolverHistory)

    summary(h::NewtonSolverHistory)

Return named tuple summarizing history.

[docstring: summary (src/vfvm_history.jl, line 113)]
signature: function Base.summary(hh::TransientSolverHistory)

    summary(h::TransientSolverHistory)

Return named tuple summarizing history.

[docstring: details (src/vfvm_history.jl, line 66)]
signature: function details(h::NewtonSolverHistory)

    details(h::NewtonSolverHistory)

Return array of named tuples  with info on each iteration step

[docstring: details (src/vfvm_history.jl, line 135)]
signature: function details(hh::TransientSolverHistory)

    details(h::TransientSolverHistory)

Return array of details of each solver step

[docstring: history (src/vfvm_history.jl, line 174)]
signature: history(sol)

    history(sol)

Return solver history if `log` was set to true.
See  see [`NewtonSolverHistory`](@ref), [`TransientSolverHistory`](@ref).

[docstring: history (src/vfvm_state.jl, line 81)]
signature: history::Union{DiffEqHistory, Nothing}

History record for solution process
(used by differential equation interface)

[docstring: history (src/vfvm_transientsolution.jl, line 45)]
signature: history::Union{TransientSolverHistory, DiffEqHistory}

History

[docstring: history_details (src/vfvm_history.jl, line 182)]
signature: history_details(sol)

    history_details(sol)

Return details of solver history from last `solve` call, if `log` was set to true.
See [`details`](@ref).

[docstring: history_summary (src/vfvm_history.jl, line 189)]
signature: history_summary(sol)

    history_summary(sol)

Return summary of solver history from last `solve` call, if `log` was set to true.




### Matrix extraction
For testing and teaching purposes, one can obtain residual and linearization at a given vector of unknowns

[docstring: evaluate_residual_and_jacobian (src/vfvm_solver.jl, line 256)]
signature: function evaluate_residual_and_jacobian(sys, u; kwargs...)

    evaluate_residual_and_jacobian(system,u;
                                   t=0.0, tstep=Inf, embed=0.0, init_dirichlet=false)

Evaluate residual and jacobian at solution value u.
Returns a solution vector containing a copy of  residual, and an ExendableSparseMatrix
containing a copy of the linearization at u. The flag `init_dirichlet` controls whether
u should be adjusted to satisfy the Dirichlet boundary conditions specified by the system.


## [OrdinaryDiffEq.jl transient solver](@id diffeq)

For transient problems, as an alternative to the [built-in implicit Euler method](@ref "Built-in solver"), (stiff) ODE solvers from 
[OrdinaryDiffEq.jl](https://github.com/SciML/OrdinaryDiffEq.jl)  can be used.

The interface just provides two methods: creation of an [ODEProblem](https://diffeq.sciml.ai/stable/basics/overview/#Defining-Problems) from a [`VoronoiFVM.System`](@ref) and a reshape method
which turns the output of the ode solver into a [`TransientSolution`](@ref).

The basic usage pattern is as follows: use [OrdinaryDiffEq.jl](https://github.com/SciML/OrdinaryDiffEq.jl) and replace the call to the built-in solver
```julia
sol=solve(sys; times=(t0,t1), inival=inival)
```
by
```julia
problem = ODEProblem(sys,inival,(t0,t1))
odesol = solve(problem, solver)
sol=reshape(odesol,sys)
```
Here, `solver` is some  ODE/DAE solver from [OrdinaryDiffEq.jl](https://github.com/SciML/OrdinaryDiffEq.jl).
It is preferable to choose methods able to handle [stiff problems](https://diffeq.sciml.ai/stable/solvers/ode_solve/#Stiff-Problems).
Moreover, often, discretized PDE systems (e.g. containing elliptic equations) are differential agebraic equation (DAE) systems 
which should be solved by [DAE solvers](https://diffeq.sciml.ai/stable/solvers/dae_solve/).
Some choices to start with are Rosenbrock methods like 
[Rosenbrock23](https://docs.sciml.ai/DiffEqDocs/stable/solvers/dae_solve/#Rosenbrock-W-Methods)
and multistep methods like [QNDF](https://docs.sciml.ai/DiffEqDocs/stable/solvers/dae_solve/#Multistep-Methods)
and [FBDF](https://docs.sciml.ai/DiffEqDocs/stable/solvers/dae_solve/#Multistep-Methods).

If the [DifferentialEquations.jl](https://github.com/SciML/DifferentialEquations.jl)
package is loaded, the `solver` parameter can be omitted, and some default is chosen.

The solution `odesol` returned by `solve` conforms to the [ArrayInterface](https://docs.sciml.ai/DiffEqDocs/stable/basics/solution/#Array-Interface)
but "forgot" the VoronoiFVM species structure. Using 

Accessing `odesol(t)` will return an interpolated solution vector giving
the value of the solution at moment `t`. Using [`reshape(::AbstractVector, ::VoronoiFVM.AbstractSystem)`](@ref) on `(odesol(t),system)` it can be turned into into a
sparse or dense array reflecting the species structure of `system`. The order of the [interpolation](https://docs.sciml.ai/DiffEqDocs/stable/basics/solution/#Interpolations-and-Calculating-Derivatives)
depends on the ODE solver.

Using [`reshape(::AbstractDiffEqArray,::VoronoiFVM.AbstractSystem)`](@ref) on `(odesol, system)` returns a [`TransientSolution`](@ref) knowing
the species structure.

[docstring: ODEProblem (src/vfvm_diffeq_interface.jl, line 167)]
signature: function SciMLBase.ODEProblem(

    ODEProblem(state,inival,tspan,callback=SciMLBase.CallbackSet())

Create an [ODEProblem](https://diffeq.sciml.ai/stable/basics/overview/#Defining-Problems) from  a
system state. See [`SciMLBase.ODEProblem(sys::VoronoiFVM.System, inival, tspan;kwargs...)`](@ref)
for more documentation.

Defined in VoronoiFVM.jl.

[docstring: ODEProblem (src/vfvm_diffeq_interface.jl, line 194)]
signature: function SciMLBase.ODEProblem(

    ODEProblem(system,inival,tspan,callback=SciMLBase.CallbackSet())

Create an [ODEProblem](https://diffeq.sciml.ai/stable/basics/overview/#Defining-Problems)
in [mass matrix form](https://diffeq.sciml.ai/stable/solvers/dae_solve/#OrdinaryDiffEq.jl-(Mass-Matrix))
which can  be handled by ODE solvers from [DifferentialEquations.jl](https://github.com/SciML/DifferentialEquations.jl).

Parameters:
- `system`: A [`VoronoiFVM.System`](https://WIAS-PDELib.github.io/VoronoiFVM.jl/stable/system/#VoronoiFVM.System-Tuple{ExtendableGrid})
- `inival`: Initial value. Consider to  pass a stationary solution at `tspan[1]`.
- `tspan`: Time interval 
- `callback` : (optional) [callback](https://diffeq.sciml.ai/stable/features/callback_functions/#Using-Callbacks) for ODE solver 

The method returns an [ODEProblem](https://diffeq.sciml.ai/stable/basics/overview/#Defining-Problems) which can be solved
by [solve()](https://diffeq.sciml.ai/stable/basics/common_solver_opts/).

Defined in VoronoiFVM.jl.

[docstring: reshape (src/vfvm_diffeq_interface.jl, line 212)]
signature: function Base.reshape(sol::AbstractDiffEqArray, sys::AbstractSystem; times = nothing, state = nothing)

    reshape(ode_solution, system; times=nothing, state=nothing)
Create a [`TransientSolution`](@ref) from the output of the ode solver which
reflects the species structure of the system ignored by the ODE solver.
Howvever the interpolation behind `reshaped_sol(t)` will be linear and ignores the possibility
of higher order interpolations with `ode_sol`.

If `times` is specified, the (possibly higher order) interpolated solution at the given moments of time will be returned.

Defined in VoronoiFVM.jl.

[docstring: reshape (src/vfvm_system.jl, line 1251)]
signature: function Base.reshape(v::AbstractVector, system::AbstractSystem) end

$(SIGNATURES)

Reshape vector to fit as solution to system.

[docstring: ODEFunction (src/vfvm_diffeq_interface.jl, line 128)]
signature: function SciMLBase.ODEFunction(state::SystemState; jacval = unknowns(sys, 0), tjac = 0)

     ODEFunction(state; jacval = unknowns(sys, 0), tjac = 0 )

Create an [ODEFunction](https://diffeq.sciml.ai/stable/basics/overview/#Defining-Problems).
For more documentation, see [`SciMLBase.ODEFunction(state::VoronoiFVM.SystemState; kwargs...)`](@ref)
`jacval` and `tjac` are passed to [`prepare_diffeq!`](@ref) and used there to calculate the Jacobian prototype.

Defined in VoronoiFVM.jl.

[docstring: ODEFunction (src/vfvm_diffeq_interface.jl, line 156)]
signature: SciMLBase.ODEFunction(sys::System; kwargs...)

     ODEFunction(system; jacval=unknowns(system,inival=0),tjac=0)

Create an [ODEFunction](https://diffeq.sciml.ai/stable/basics/overview/#Defining-Problems)
in [mass matrix form](https://diffeq.sciml.ai/stable/solvers/dae_solve/#OrdinaryDiffEq.jl-(Mass-Matrix))
to be handled by ODE solvers from [DifferentialEquations.jl](https://github.com/SciML/DifferentialEquations.jl).

Parameters:
- `system`: A [`VoronoiFVM.System`](https://WIAS-PDELib.github.io/VoronoiFVM.jl/stable/system/#VoronoiFVM.System-Tuple{ExtendableGrid})
- `jacval` (optional): Initial value. Default is a zero vector. Consider to  pass a stationary solution at time `tjac`.
- `tjac` (optional): tjac, Default: 0

The `jacval` and `tjac` are passed  for a first evaluation of the Jacobian, allowing to detect
the sparsity pattern which is passed to the solver.

Defined in VoronoiFVM.jl.




## Legacy API
During the development of the code, a number of API variants have been developed which 
are supported for backward compatibility.

[docstring: NewtonControl (src/vfvm_solvercontrol.jl, line 340)]
signature: const NewtonControl

    NewtonControl

Legacy name of SolverControl
