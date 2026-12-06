# Docstrings from src/Discretise/boundary_conditions/robin.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Robin (src/Discretise/boundary_conditions/robin.jl, line 24)]
signature: struct Robin{I,V,R<:UnitRange} <: AbstractBoundary

    Robin <: AbstractBoundary

Robin (mixed) boundary condition `a·φ + b·∇φ·n = value` for scalar fields. `a=1, b=0` recovers `Dirichlet` and `a=0, b=1` recovers `Neumann`. Not supported by the density-based (Godunov) solver (`run!` throws an `ArgumentError`).

# Inputs
- `ID` Name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID
- `a` coefficient of the boundary value (default 1)
- `b` coefficient of the face normal gradient (default 0)
- `value` right-hand side of the constraint (default 0)

# Example
    Robin(:wall, a=1.0, b=0.5, value=10.0)
