# Docstrings from src/Discretise/boundary_conditions/neumann.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Neumann (src/Discretise/boundary_conditions/neumann.jl, line 16)]
signature: struct Neumann{I,V,R<:UnitRange} <: AbstractNeumann

    Neumann <: AbstractNeumann

Neumann boundary condition model to set the face normal gradient at the boundary explicitly

# Inputs
- `ID` Name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID
- `value` Scalar providing face normal gradient

# Example
    Neumann(:outlet, 0)
