# Docstrings from src/ConvergenceMonitors/contraction_factors.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: compute_contraction_factor (src/ConvergenceMonitors/contraction_factors.jl, line 10)]
signature: function compute_contraction_factor(d, N)

    compute_contraction_factor(r, N)

Compute contraction factor from a number of Newton iterate distances from
convergence (defined with a user-prescribed distance metric). For more than two
iterates, the contraction factor is estimated using least-squares assuming the
iterates follow a geometric series: rₙ = Θⁿr₀. The function also computes the
target contraction factor under this assumption assuming N iterations left.

[docstring: oscillation (src/ConvergenceMonitors/contraction_factors.jl, line 37)]
signature: function oscillation(contraction_factors, tol = 1.0)

    oscillation(contraction_factors, tol)

Check if the contraction factors are oscillating. The function checks if the
contraction factors are oscillating by checking if the last three contraction
factors are below a user-defined tolerance defining "slow" convergece. The
function returns true if the contraction factors are oscillating, and false
otherwise. If less than three contraction factors are provided, the function
returns false.
