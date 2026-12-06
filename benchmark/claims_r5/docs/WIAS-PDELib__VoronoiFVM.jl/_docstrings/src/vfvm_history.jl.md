# Docstrings from src/vfvm_history.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: @kwdef (src/vfvm_history.jl, line 10)]
signature: Base.@kwdef mutable struct NewtonSolverHistory <: AbstractVector{Float64}

    $(TYPEDEF)

History information for one Newton solve of a nonlinear system.
As an abstract vector it provides the history of the update norms.
See [`summary`](@ref) and [`details`](@ref) for other ways to extract information.

$(TYPEDFIELDS)

[docstring: nlu (src/vfvm_history.jl, line 12)]
signature: nlu::Int

 number of Jacobi matrix factorizations 

[docstring: nlin (src/vfvm_history.jl, line 15)]
signature: nlin::Int

 number of linear iteration steps / factorization solves

[docstring: time (src/vfvm_history.jl, line 18)]
signature: time::Float64

 Elapsed time for solution 

[docstring: tasm (src/vfvm_history.jl, line 21)]
signature: tasm::Float64

 Elapsed time for assembly 

[docstring: tlinsolve (src/vfvm_history.jl, line 24)]
signature: tlinsolve::Float64

 Elapsed time for linear solver: total 

[docstring: tlinsolve_setup (src/vfvm_history.jl, line 27)]
signature: tlinsolve_setup::Float64

 Elapsed time for linear solver: setup phase (assembly, preconditioner setup) 

[docstring: tlinsolve_solve (src/vfvm_history.jl, line 30)]
signature: tlinsolve_solve::Float64

 Elapsed time for linear solver: solve phase 

[docstring: updatenorm (src/vfvm_history.jl, line 33)]
signature: updatenorm

 History of norms of ``||u_{i+1}-u_i||``

[docstring: l1normdiff (src/vfvm_history.jl, line 36)]
signature: l1normdiff

 History of norms of ``|\\;||u_{i+1}||_1 - ||u_{i}||_1\\;|/ ||u_{i}||_1`` 

[docstring: summary (src/vfvm_history.jl, line 47)]
signature: function Base.summary(h::NewtonSolverHistory)

    summary(h::NewtonSolverHistory)

Return named tuple summarizing history.

[docstring: details (src/vfvm_history.jl, line 66)]
signature: function details(h::NewtonSolverHistory)

    details(h::NewtonSolverHistory)

Return array of named tuples  with info on each iteration step

[docstring: @kwdef (src/vfvm_history.jl, line 93)]
signature: Base.@kwdef mutable struct TransientSolverHistory <: AbstractVector{NewtonSolverHistory}

    $(TYPEDEF)

History information for transient solution/parameter embedding

As an abstract vector it provides the histories of each implicit Euler/embedding step.
See [`summary`](@ref) and [`details`](@ref) for other ways to extract information.


$(TYPEDFIELDS)

[docstring: histories (src/vfvm_history.jl, line 95)]
signature: histories

 Histories of each implicit Euler Newton iteration 

[docstring: times (src/vfvm_history.jl, line 98)]
signature: times

 Time values 

[docstring: updates (src/vfvm_history.jl, line 101)]
signature: updates

 Update norms used for step control

[docstring: summary (src/vfvm_history.jl, line 113)]
signature: function Base.summary(hh::TransientSolverHistory)

    summary(h::TransientSolverHistory)

Return named tuple summarizing history.

[docstring: details (src/vfvm_history.jl, line 135)]
signature: function details(hh::TransientSolverHistory)

    details(h::TransientSolverHistory)

Return array of details of each solver step

[docstring: @kwdef (src/vfvm_history.jl, line 156)]
signature: Base.@kwdef mutable struct DiffEqHistory

    $(TYPEDEF)

History information for DiffEqHistory
$(TYPEDFIELDS)

[docstring: nd (src/vfvm_history.jl, line 158)]
signature: nd

 number of combined jacobi/rhs evaluations

[docstring: njac (src/vfvm_history.jl, line 160)]
signature: njac

 number of combined jacobi evaluations

[docstring: nf (src/vfvm_history.jl, line 162)]
signature: nf

 number of rhs evaluations

[docstring: history (src/vfvm_history.jl, line 174)]
signature: history(sol)

    history(sol)

Return solver history if `log` was set to true.
See  see [`NewtonSolverHistory`](@ref), [`TransientSolverHistory`](@ref).

[docstring: history_details (src/vfvm_history.jl, line 182)]
signature: history_details(sol)

    history_details(sol)

Return details of solver history from last `solve` call, if `log` was set to true.
See [`details`](@ref).

[docstring: history_summary (src/vfvm_history.jl, line 189)]
signature: history_summary(sol)

    history_summary(sol)

Return summary of solver history from last `solve` call, if `log` was set to true.
