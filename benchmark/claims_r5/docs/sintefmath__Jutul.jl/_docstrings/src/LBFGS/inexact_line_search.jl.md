# Docstrings from src/LBFGS/inexact_line_search.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: inexact_line_search (src/LBFGS/inexact_line_search.jl, line 61)]
signature: function inexact_line_search(

    inexact_line_search(u0, v0, g0, d, f; kwargs...) -> (found_improvement, u, v, g, info)

Perform an inexact line search using strong Wolfe conditions with cubic and/or quadratic 
interpolation/extrapolation accounting for occasionally failed function evaluations and 
moderately noisy/inaccurate function values/gradients.

# Arguments
- `u0`: Initial point
- `v0`: Function value at initial point
- `g0`: Gradient at initial point
- `d`: Search direction (must be a descent direction, i.e., d'*g0 < 0)
- `f`: Function that evaluates objective value and gradient at a point u, returns (v, g)

# Keyword Arguments
- `max_it=5`: Maximum number of line search iterations
- `wolfe1=1e-4`: Armijo/sufficient decrease parameter (first Wolfe condition)
- `wolfe2=0.9`: Curvature condition parameter (strong second Wolfe condition)
- `max_step_increase=10.0`: Maximum factor by which step size can increase per iteration
- `max_step=1.0`: Maximum allowed step size (initial step size will be min(1.0, max_step))
- `step_diff_tol=1e-3`: Tolerance for considering two step sizes equal. Accordingly, any new
                        trial step is forced to be step_diff_tol away from existing evaluated points.
                        Function will return if bracketing interval becomes smaller 2x this tolerance.
- `value_diff_tol=sqrt(eps())`: Relative tolerance for considering function values equal
- `reduction_factor_failure=0.25`: Factor by which to reduce step size on failed evaluation
                                   NOTE: if failure occurs after successful improvement, we return 
                                   the best found evaluation instead of reducing step size
- `verbosity=1`: Verbosity level : 0=silent, only prints warnings
                                   1=minimal : only prints warnings and output from iteration 2 and onwards
                                   2=detailed : prints all iterations and line-search messages

# Returns
- `found_improvement`: Boolean indicating whether any improvement over initial point was found
- `u`: Best point found during line search
- `v`: Function value at best point
- `g`: Gradient at best point
- `info`: NamedTuple with fields:
  - `flag`: Boolean indicating if strong Wolfe conditions were satisfied
  - `step`: Final step size used
  - `nits`: Number of iterations performed
  - `values`: Vector of all objective values evaluated

# Description
The algorithm attempts to find a step size a satisfying the strong Wolfe conditions:
1. Sufficient decrease: f(u0 + a*d) ≤ f(u0) + wolfe1*a*d'*g0
2. Curvature: |d'*g(u0 + a*d)| ≤ wolfe2*|d'*g0|

The search uses bracketing with cubic and/or quadratic polynomial interpolation/extrapolation
roughly following (More & Thuente, 94) to efficiently locate acceptable step sizes. 
If function evaluations fail or Wolfe conditions cannot be satisfied within [0, max_step] or
within max_it iterations, the best evaluation found so far is returned.

# Notes
- The search direction d must satisfy d'*g0 < 0 (descent direction)
- If no improvement is found, initial point is returned with found_improvement=false
- Handles non-finite function values by reducing step size or returning early if
  improvement has already been found for another step size.
- The algorithm is hopefully quite robust wrt slightly noisy/inaccurate function evaluations
  and gradients, but this can be investigated further
