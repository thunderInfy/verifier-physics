# Docstrings from src/Mesh/Mesh_1_functions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: bounding_box (src/Mesh/Mesh_1_functions.jl, line 497)]
signature: function bounding_box(mesh::AbstractMesh)

    pmin, pmax = bounding_box(mesh)

Return the corners of the axis-aligned box enclosing all mesh nodes as `SVector{3}`s of the
mesh float type. On a distributed mesh the box encloses the nodes of all ranks.
