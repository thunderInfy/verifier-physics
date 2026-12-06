# Docstrings from src/Discretise/boundary_conditions/periodic.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Periodic (src/Discretise/boundary_conditions/periodic.jl, line 22)]
signature: struct Periodic{I,V,R<:UnitRange} <: AbstractPeriodic

    [code block removed]

Implicit implementation of `Periodic` boundary condition. Note that to apply this condition two periodic patch pairs need to be constructed using the function `construct_periodic`. The implementation currently requires conformant patch pairs.

### Fields
- `ID` is the name of the boundary given as a symbol (e.g. :inlet). Internally it gets replaced with the boundary index ID
- `value` tuple containing information needed to apply this boundary

[docstring: construct_periodic (src/Discretise/boundary_conditions/periodic.jl, line 95)]
signature: function construct_periodic(mesh, backend, patch1::Symbol, patch2::Symbol; tol=1e-7)

    construct_periodic(mesh, backend, patch1::Symbol, patch2::Symbol; tol=1e-8)

Function for construction of periodic boundary conditions.

### Input
- `mesh` -- Mesh.
- `backend`  -- Backend configuraton.
- `patch1`  -- Primary periodic patch ID.
- `patch2`   -- Neighbour periodic patch ID.
- `tol` -- keyword argument providing the tolerance used to find matching face pairs

### Output
- periodic::Tuple - tuple containing boundary definitions for `patch1` and `patch2` i.e. (periodic1, periodic2). The fields of `periodic1` and `periodic2` are 

    - `ID` -- Index to access boundary information in mesh object
    - `value` represents a `PeriodicValue` struct with the following fields:
        - patchID -- boundary/patch ID
        - transform -- stores information to apply the patch pair matching e.g. LinearTransform.
        - face_map -- vector providing indices to faces of match patch
        - ismaster -- flat to identify one of the patch pairs as the main patch

### Example
    - `periodic = construct_periodic(mesh, CPU(), :top, :bottom)` - Example using CPU 
    backend with periodic boundaries named `top` and `bottom`.
