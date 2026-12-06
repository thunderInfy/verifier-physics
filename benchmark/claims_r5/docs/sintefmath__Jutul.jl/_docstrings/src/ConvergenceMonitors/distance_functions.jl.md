# Docstrings from src/ConvergenceMonitors/distance_functions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: compute_distance (src/ConvergenceMonitors/distance_functions.jl, line 8)]
signature: function compute_distance(

    compute_distance(report; distance_function = r -> scaled_residual_norm(r), mapping = v -> maximum(v))

Compute distance from convergence using a user-defined distance function, and
optionally apply a mapping to the distance. The function returns the distance
and the names of equation residual norms used in the distance computation.

[docstring: scaled_residual_norm (src/ConvergenceMonitors/distance_functions.jl, line 29)]
signature: function scaled_residual_norm(report)

    scaled_residual_norm(report)

Compute distance to convergence as the residual norm of the equations scaled by
their respective tolerances.

[docstring: nonconverged_equations (src/ConvergenceMonitors/distance_functions.jl, line 46)]
signature: function nonconverged_equations(report)

    nonconverged_equations(report)

Compute distance to convergence as non-converged equations, e.g., 1.0 for
non-converged and 0.0 for converged. The final distance is typically taken as
the sum of the output from this function.
