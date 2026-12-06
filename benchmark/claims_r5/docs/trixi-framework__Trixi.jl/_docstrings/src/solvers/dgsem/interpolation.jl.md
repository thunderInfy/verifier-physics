# Docstrings from src/solvers/dgsem/interpolation.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: multiply_dimensionwise (src/solvers/dgsem/interpolation.jl, line 69)]
signature: function multiply_dimensionwise(matrix::AbstractMatrix, data_in::AbstractArray{<:Any, 2})

    multiply_dimensionwise(matrix::AbstractMatrix, data_in::AbstractArray{<:Any, NDIMS+1})

Multiply the array `data_in` by `matrix` in each coordinate direction, where `data_in`
is assumed to have the first coordinate for the number of variables and the remaining coordinates
are multiplied by `matrix`.
