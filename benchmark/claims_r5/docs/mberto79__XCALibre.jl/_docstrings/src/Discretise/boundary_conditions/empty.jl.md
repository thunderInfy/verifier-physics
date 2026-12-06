# Docstrings from src/Discretise/boundary_conditions/empty.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Empty (src/Discretise/boundary_conditions/empty.jl, line 18)]
signature: struct Empty{I,V,R<:UnitRange} <: AbstractPhysicalConstraint

    Empty <: AbstractPhysicalConstraint

Empty boundary condition model *(currently only configured for zero gradient)*

### Fields
- 'ID' -- Boundary ID
- `value` -- Scalar or Vector value for Empty boundary condition.
