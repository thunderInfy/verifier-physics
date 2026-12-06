# Docstrings from src/LBFGS/constrained_optimizer.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: unit_box_bfgs (src/LBFGS/constrained_optimizer.jl, line 62)]
signature: function unit_box_bfgs(

    unit_box_bfgs(u0, f; kwargs...)

Iterative line search optimization using BFGS intended for scaled problems where 0 ≤ u ≤ 1 and f ~ O(1).

This is a port of the MRST function `unitBoxBFGS`, relicensed under MIT.

# Arguments
- `u0`: Initial guess vector of length n with 0 ≤ u0 ≤ 1, must be feasible with respect to additional constraints
- `f`: Function handle that returns tuple `(v, g)` where:
    * `v`: objective value
    * `g`: objective gradient vector of length n

# Keywords
- `maximize::Bool=false`: Set to true to maximize objective
- `step_init::Float64=NaN`: Initial step (gradient scaling). If NaN, uses `max_initial_update/max(|initial gradient|)`
- `time_limit::Float64=Inf`: Time limit for optimizer.
- `max_initial_update::Float64=0.05`: Maximum initial update step
- `history::Any=nothing`: For warm starting based on previous optimization (requires `output_hessian=true`)

## Stopping Criteria
- `grad_tol::Float64=1e-3`: Absolute tolerance of inf-norm of projected gradient
- `obj_change_tol::Float64=5e-4`: Absolute objective update tolerance
- `max_it::Int=25`: Maximum number of iterations

## Line Search Options
- `line_searchmax_it::Int=5`: Maximum number of line-search iterations
- `stepIncreaseTol::Float64=10`: Maximum step increase factor between line search iterations
- `wolfe1::Float64=1e-4`: Objective improvement condition
- `wolfe2::Float64=0.9`: Gradient reduction condition

## Hessian Approximation
- `use_bfgs::Bool=true`: Use BFGS (false for pure gradient search)
- `limited_memory::Bool=true`: Use L-BFGS instead of full Hessian approximations
- `lbfgs_num::Int=5`: Number of vector-pairs stored for L-BFGS
- `lbfgs_strategy::Symbol=:dynamic`: Strategy for L-BFGS (:static or :dynamic)

## Linear Constraints
- `lin_eq::NamedTuple{(:A,:b)}`: Linear equality constraints A*u=b
- `lin_ineq::NamedTuple{(:A,:b)}`: Additional linear inequality constraints A*u≤b
- `enforce_feasible::Bool=false`: Attempt to repair constraint violations by projection

## Display Options
- `plotEvolution::Bool=true`: Plot optimization progress
- `logPlot::Bool=false`: Use logarithmic y-axis for objective plotting
- `output_hessian::Bool=false`: Include Hessian approximation in history output

# Returns
- `v`: Optimal or best objective value
- `u`: Control/parameter vector corresponding to v
- `history`: Named tuple containing iteration history with fields:
    * `val`: objective values
    * `u`: control/parameter vectors
    * `pg`: projected gradient norms
    * `alpha`: line-search step lengths
    * `lsit`: number of line-search iterations
    * `lsfl`: line-search flags
    * `hess`: Hessian inverse approximations (if requested)
