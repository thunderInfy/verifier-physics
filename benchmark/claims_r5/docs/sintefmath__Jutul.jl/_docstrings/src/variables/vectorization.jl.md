# Docstrings from src/variables/vectorization.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: vectorize_variables (src/variables/vectorization.jl, line 19)]
signature: function vectorize_variables(model, state_or_prm, type_or_map = :primary; config = nothing, T = Float64)

    vectorize_variables(model, state_or_prm, type_or_map = :primary; config = nothing, T = Float64)

Vectorize (flatten) the variables in `state_or_prm` according to the mapping
given by `type_or_map`. The result is a vector of type `T`. Optionally, `config`
can be passed to allow for variable exclusion, lumping or scaling.

The vectorized variables are stored in canonical order (i.e., all values for
each variable are stored contiguously). For example, a model with variables p, x
where p is scalar and x has two components a, b per entity will be stored as

    [p_1, p_2, ..., p_N, x_a_1, x_a_1, ..., x_a_N, x_b_1, x_b_2, ..., x_b_N]

where N is the number of entities.

[docstring: parameters_jacobian_wrt_data_domain (src/variables/vectorization.jl, line 282)]
signature: function parameters_jacobian_wrt_data_domain(

    parameters_jacobian_wrt_data_domain(model; copy = true, config = nothing)

Compute the (sparse) Jacobian of parameters with respect to data_domain values
(i.e. floating point values). Optionally, `config` can be passed to allow
`vectorize_variables` to only include a subset of the parameters.

[docstring: data_domain_to_parameters_gradient (src/variables/vectorization.jl, line 343)]
signature: function data_domain_to_parameters_gradient(model, parameter_gradient; dp_dd = missing, config = nothing, kwarg...)

    data_domain_to_parameters_gradient(model, parameter_gradient; dp_dd = missing, config = nothing)

Make a data_domain copy that contains the gradient of some objective with
respect to the fields in the data_domain, assuming that the parameters were
initialized directly from the data_domain via (`setup_parameters`)[@ref].
