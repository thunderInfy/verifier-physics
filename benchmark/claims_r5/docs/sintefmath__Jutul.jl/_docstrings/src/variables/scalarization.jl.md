# Docstrings from src/variables/scalarization.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: scalarized_primary_variable_type (src/variables/scalarization.jl, line 23)]
signature: function scalarized_primary_variable_type(model, var::Jutul.ScalarVariable, T = Float64)

    scalarized_primary_variable_type(model, var::Jutul.ScalarVariable)

Get the type of a scalarized numerical variable (=Float64 for variables that are
already represented as scalars)

[docstring: scalarize_primary_variable (src/variables/scalarization.jl, line 49)]
signature: function scalarize_primary_variable(model, source_vec, var::Jutul.ScalarVariable, index; numeric::Bool = false)

    scalarize_primary_variable(model, source_vec, var::Jutul.ScalarVariable, index)

Scalarize a primary variable. For scalars, this means getting the value itself.

[docstring: descalarize_primary_variable! (src/variables/scalarization.jl, line 86)]
signature: function descalarize_primary_variable!(

    descalarize_primary_variable!(dest_array, model, V, var::Jutul.ScalarVariable, index)

Descalarize a primary variable, overwriting dest_array at entity `index`. The AD
status of entries in `dest_array` will be retained.

[docstring: scalarize_primary_variables (src/variables/scalarization.jl, line 142)]
signature: function scalarize_primary_variables(model, state, pvars = model.primary_variables)

    scalarize_primary_variables(model, state, pvars = model.primary_variables)

Create a vector where each entry corresponds to a tuple of values that minimally
defines the given variables. All variables must belong to the same type of
entity. This is checked by this function.

[docstring: scalarize_primary_variables! (src/variables/scalarization.jl, line 164)]
signature: function scalarize_primary_variables!(V::Vector{ScalarizedJutulVariables{T}}, model, state, pvars::NamedTuple) where {T}

    scalarize_primary_variables!(V::Vector{T}, model, state, pvars::NamedTuple) where T

Scalarize into array. See [`scalarize_primary_variables`](@ref) for more details.

[docstring: descalarize_primary_variables! (src/variables/scalarization.jl, line 179)]
signature: function descalarize_primary_variables!(state, model, V, pvars::NamedTuple = (; pairs(model.primary_variables)...), ind = eachindex(V))

    descalarize_primary_variables!(state, model, V, pvars::NamedTuple = (; pairs(model.primary_variables)...), ind = eachindex(V))

Replace values in `state` by the scalarized values found in V.
