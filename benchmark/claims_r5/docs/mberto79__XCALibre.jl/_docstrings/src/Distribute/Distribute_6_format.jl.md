# Docstrings from src/Distribute/Distribute_6_format.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: mesh_info (src/Distribute/Distribute_6_format.jl, line 123)]
signature: function mesh_info(path)

    mesh_info(path)

Header of a binary mesh file written by [`partition_mesh`](@ref), as a `NamedTuple`: `kind`
(`:serial` or `:partitioned`), `nranks` and `rank` (1 and 0 for a serial mesh), `mesh` (`Mesh2` or
`Mesh3`), the integer and float types `TI` and `TF`, `n_owned` and `n_ghost` cells, the format number
and the XCALibre and Julia versions that wrote it, and the length of every stored array.
