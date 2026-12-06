# Docstrings from docs/src/dev/compute_convergence.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: test_convergence! (docs/src/dev/compute_convergence.jl, line 24)]
signature: function test_convergence!(

    test_convergence!(convergence_results, algorithm_name, test_case, default_num_steps; kwargs...)

Documentation-specific wrapper around the core convergence testing logic.
Computes convergence orders and stores detailed results (sampled errors,
solutions at default dt, etc.) in `convergence_results` for downstream
plotting by `summarize_convergence.jl`.

[docstring: elseif (docs/src/dev/compute_convergence.jl, line 92)]
signature: elseif abs(order - actual_predicted_order) > order_uncertainty

Timestepper does not converge for $alg_str ($test_name)

[docstring: elseif (docs/src/dev/compute_convergence.jl, line 94)]
signature: elseif order_uncertainty > actual_predicted_order / 10

Predicted order outside error bars for $alg_str ($test_name)

[docstring: else (docs/src/dev/compute_convergence.jl, line 96)]
signature: else

Order uncertainty too large for $alg_str ($test_name)
