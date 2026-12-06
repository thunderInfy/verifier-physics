# Docstrings from src/Discretise/boundary_conditions/dirichletFunction.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DirichletFunction (src/Discretise/boundary_conditions/dirichletFunction.jl, line 28)]
signature: struct DirichletFunction{I,V,R<:UnitRange} <: AbstractDirichlet

    DirichletFunction(ID, value) <: AbstractDirichlet

Dirichlet boundary condition defined with user-provided function.

# Input
- `ID` Name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID
- `value` Custom function or struct (<:XCALibreUserFunctor) for Dirichlet boundary condition
- `IDs_range` Range of indices to access boundary patch faces

# Function requirements

The function passed to this boundary condition must have the following signature:

    [code block removed]

For a vector-value field, or: 

    [code block removed]

for a scalar field. In both cases, `coords` is the coordinate vector of the face, `time` is the current time (or iteration counter in steady simulations), and `index` is the local face index from `1` to `N`, where `N` is the number of faces on the boundary. The function must return either a three-component `SVector` (StaticArrays.jl) or a plain numeric value, depending on whether the boundary condition represents a vector or scalar field.
