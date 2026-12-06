# Docstrings from src/Discretise/boundary_conditions/zerogradient.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Zerogradient (src/Discretise/boundary_conditions/zerogradient.jl, line 15)]
signature: struct Zerogradient{I,V,R<:UnitRange} <: AbstractNeumann

    Zerogradient <: AbstractNeumann

Zerogradient boundary condition model *(explicitly applied to the boundary)*

# Input
- `ID` Name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID

# Example
    Zerogradient(:inlet)
