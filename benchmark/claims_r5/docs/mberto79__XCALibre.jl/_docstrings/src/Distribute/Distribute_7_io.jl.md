# Docstrings from src/Distribute/Distribute_7_io.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: gather (src/Distribute/Distribute_7_io.jl, line 32)]
signature: gather(f::ScalarField, dmesh::DistributedMesh; comm=getfield(dmesh, :comm), root=0) =

    gather(field, dmesh; comm=dmesh.comm, root=0)

Gather a distributed field to `root` in ORIGINAL (pre-partition) cell order.
Returns a `Vector` (ScalarField) or `(x, y, z)` NamedTuple of Vectors (VectorField)
on `root`, `nothing` on other ranks.
