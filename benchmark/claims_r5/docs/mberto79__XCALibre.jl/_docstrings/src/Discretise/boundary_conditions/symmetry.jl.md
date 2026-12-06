# Docstrings from src/Discretise/boundary_conditions/symmetry.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Symmetry (src/Discretise/boundary_conditions/symmetry.jl, line 17)]
signature: struct Symmetry{I,V,R<:UnitRange} <: AbstractPhysicalConstraint

    Symmetry <: AbstractPhysicalConstraint

Symmetry boundary condition for vector and scalar fields. Scalars use an explicit
zero-normal-gradient condition. Vectors remove the face-normal component while
retaining both tangential components.

# Input
- `ID` is the boundary name (for example, `:freestream`). It is replaced by the
  boundary index during boundary assignment.

# Example
    Symmetry(:freestream)
