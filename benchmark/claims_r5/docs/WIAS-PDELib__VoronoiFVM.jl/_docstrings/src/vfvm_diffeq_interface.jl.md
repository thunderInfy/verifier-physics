# Docstrings from src/vfvm_diffeq_interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: _eval_res_jac! (src/vfvm_diffeq_interface.jl, line 10)]
signature: function _eval_res_jac!(state, u, t)

    $(SIGNATURES)

Evaluate functiaon and Jacobian at u if they have not been evaluated before at u.
See https://github.com/SciML/DifferentialEquations.jl/issues/521 for discussion of another way to do this.

Evaluation needs to be done with tstep=Inf, like for a stationary problem, because the ODE solvers
handle the time derivative. 

[docstring: eval_rhs! (src/vfvm_diffeq_interface.jl, line 31)]
signature: function eval_rhs!(du, u, state, t)

$(SIGNATURES)

Interpret the  discrete problem as an ODE/DAE problem. Provide the 
rhs function for [`SciMLBase.ODEFunction`](@ref).

[docstring: eval_jacobian! (src/vfvm_diffeq_interface.jl, line 44)]
signature: function eval_jacobian!(J, u, state, t)

$(SIGNATURES)

Interpret the  discrete problem as an ODE/DAE problem. Provide the 
jacobi matrix calculation function for [`SciMLBase.ODEFunction`](@ref)

[docstring: mass_matrix (src/vfvm_diffeq_interface.jl, line 58)]
signature: function mass_matrix(state::SystemState{Tv, TMatrix, TSolArray, TData}) where {Tv, TMatrix, TSolArray, TData}

$(SIGNATURES)

Calculate the mass matrix for use with [`SciMLBase.ODEFunction`](@ref).
Return a Diagonal matrix if it occurs to be diagonal, otherwise return a sparse matrix

[docstring: prepare_diffeq! (src/vfvm_diffeq_interface.jl, line 108)]
signature: function prepare_diffeq!(state, jacval, tjac)

$(SIGNATURES)
Prepare system for use with VoronoiFVMDiffEq.

- `jacval`: value at which to evaluate jacobian to obtatin prototype
- `tjac`: time moment for jacobian

Returns a prototype for the jacobian.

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
