# Docstrings from src/meshes/extruded.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: extrude_mesh (src/meshes/extruded.jl, line 9)]
signature: function extrude_mesh(m2d::UnstructuredMesh, nlayers::Int; kwarg...)

    extrude_mesh(m2d::UnstructuredMesh, nlayers)
    extrude_mesh(m2d::UnstructuredMesh, [1, 2, 5, 10])

Extrude a 2D mesh into a 3D mesh by adding layers of cells in the z-direction.
The number of layers can be specified as an integer or as an array of depths.
The depths must be in increasing order.
