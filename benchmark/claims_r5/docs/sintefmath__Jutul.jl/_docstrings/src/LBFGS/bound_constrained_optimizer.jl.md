# Docstrings from src/LBFGS/bound_constrained_optimizer.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: optimize_bound_constrained (src/LBFGS/bound_constrained_optimizer.jl, line 70)]
signature: function optimize_bound_constrained(

    optimize_bound_constrained(u0, f, lb, ub; kwargs...)

Iterative line search optimization using L-BFGS for bound constrained problems using 
exact qp-solves for the search direction.

Partial translation/improvement of the MRST function `optimizeBoundConstrained`.

# Arguments
- `u0`: Initial guess vector of length n with 0 ≤ u0 ≤ 1, must be feasible
- `f`: Function handle `f(x)` that returns tuple `(v, g)` where:
    * `v`: objective value
    * `g`: objective gradient vector of length n
- `lb`: Lower bound(s) on u
- `ub`: Upper bound(s) on u 

# Keywords
- `maximize::Bool=false`: Set to true to maximize objective, false to minimize (default)
- `step_init::Float64=NaN`: Initial step (gradient scaling). If NaN, uses `max_initial_update/max(|initial gradient .* (ub-lb)|)`
- `max_initial_update::Float64=0.1`: Relative maximal initial update step
- `history::Any=nothing`: For warm starting based on previous optimization (requires `output_hessian=true`)

## Stopping Criteria
- `grad_tol::Float64=-Inf`: Absolute tolerance of inf-norm of projected gradient
- `grad_rel_tol::Float64=1.0e-4`: Relative gradient tolerance (sets `grad_tol` if finite)
- `obj_tol::Float64=-Inf`: Absolute tolerance on objective value (returns if abs(objective) < tol)
- `obj_rel_tol::Float64=1e-4`: Relative tolerance on objective value (sets `obj_tol` if finite)
- `obj_change_tol::Float64=-Inf`: Absolute tolerance on objective change between iterations
- `obj_change_tol_rel::Float64=1.0e-7`: Relative tolerance on objective change (sets `obj_change_tol` if finite)
- `max_it::Int=25`: Maximum number of iterations
- Line search failure also triggers termination (after Hessian reset attempts)

## Line Search Options)
- `use_new_line_search::Bool=false`: Whether to use new line search implementation (from inexact_line_search.jl) 
   or old one (from constrained_optimizer.jl). Some options are only relevant for the new line search.
- `ls_max_it::Int=5`: Maximum number of line-search iterations
- `ls_wolfe1::Float64=1e-4`: Objective improvement condition (Wolfe condition 1)
- `ls_wolfe2::Float64=0.9`: Gradient reduction condition (Wolfe condition 2)
- `ls_max_step_increase::Float64=10.0`: Maximum step increase factor between line search iterations
- `ls_step_diff_tol::Float64=1e-3`: Step difference tolerance for line search
- `ls_reduction_factor_failure::Float64=0.3`: Reduction factor applied on line search failure
- `ls_verbosity::Int=1`: Verbosity level for line search output
- `ls_safeguard_fac::Float64=1e-5`: Safeguard factor for line search

## Hessian Approximation (L-BFGS)
- `lbfgs_num::Int=5`: Number of vector-pairs stored for L-BFGS
- `lbfgs_strategy::Symbol=:dynamic`: Strategy for L-BFGS (:static or :dynamic)
- `lbfgs_require_wolfe::Bool=false`: Require Wolfe conditions for BFGS update

## QP Solve Options
- `max_it_qp::Int=50`: Maximum iterations for solving QP problem
- `active_chunk_tol::Float64=sqrt(eps())`: Tolerance for chunking active constraints

## Trust Region Options
- `use_trust_region::Bool=false`: Use infinity-norm trust region
- `radius_increase::Float64=2.0`: Update factor for 'good' approximations
- `radius_decrease::Float64=0.25`: Update factor for 'bad' approximations
- `ratio_thresholds::Vector{Float64}=[0.25, 0.75]`: Thresholds for trust region updates
- `trust_region_init::Float64=NaN`: Initial trust region radius (defaults to `max_initial_update`)

## Other Options
- `scale_to_unit_box::Bool=false`: Scale problem to unit box [0, 1]
- `output_hessian::Bool=false`: Include Hessian approximation in history output

# Returns
- `v`: Optimal or best objective value
- `u`: Control/parameter vector corresponding to v
- `history`: Named tuple containing iteration history

[docstring: get_search_direction_qp! (src/LBFGS/bound_constrained_optimizer.jl, line 316)]
signature: function get_search_direction_qp!(u, g, H, H_prev, lb, ub, grad_tol, max_it_qp, active_chunk_tol)

Get search direction by solving QP problem iteratively

[docstring: apply_reduced_hessian_inverse (src/LBFGS/bound_constrained_optimizer.jl, line 639)]
signature: function apply_reduced_hessian_inverse(H, v, active)

Only for testing purposes with general (non-BFGS) Hessians 
