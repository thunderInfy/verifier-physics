# Docstrings from src/Discretise/boundary_conditions/dirichlet.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Dirichlet (src/Discretise/boundary_conditions/dirichlet.jl, line 12)]
signature: struct Dirichlet{I,V,R<:UnitRange} <: AbstractDirichlet

    Dirichlet <: AbstractDirichlet

Dirichlet boundary condition model.

# Inputs
- `ID` Name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID
- `value` Scalar or Vector value for Dirichlet boundary condition
