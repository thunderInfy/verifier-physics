# Docstrings from src/Discretise/boundary_conditions/extrapolated.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Extrapolated (src/Discretise/boundary_conditions/extrapolated.jl, line 12)]
signature: struct Extrapolated{I,V,R<:UnitRange} <: AbstractNeumann

    Extrapolated <: AbstractNeumann

This boundary condition extrapolates the face value using the interior cell value. Equivalent to setting a zero gradient boundary condition (semi-implicitly). It applies to both scalar and vector fields.

# Example
    Extrapolated(:outlet)
