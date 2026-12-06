# Docstrings from src/Discretise/boundary_conditions/slip.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Slip (src/Discretise/boundary_conditions/slip.jl, line 19)]
signature: struct Slip{I,V,R<:UnitRange} <: AbstractPhysicalConstraint

    Slip <: AbstractPhysicalConstraint

Slip boundary condition for vector and scalar fields. Vectors keep both
tangential components and have the face-normal component removed, so the patch
is impermeable but exerts no tangential shear. Scalars use an explicit
zero-normal-gradient condition. Use `Wall` instead when the patch should apply
no-slip.

# Input
- `ID` is the boundary name (for example, `:plate`). It is replaced by the
  boundary index during boundary assignment.

# Example
    Slip(:plate)
