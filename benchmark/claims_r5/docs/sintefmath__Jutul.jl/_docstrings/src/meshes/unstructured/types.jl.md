# Docstrings from src/meshes/unstructured/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FaceMap (src/meshes/unstructured/types.jl, line 5)]
signature: struct FaceMap{M, N}

Struct that contains mappings for a set of faces that are made up of nodes and
are part of cells.

[docstring: cells_to_faces (src/meshes/unstructured/types.jl, line 7)]
signature: cells_to_faces::M

IndirectionMap that maps cells to faces

[docstring: faces_to_nodes (src/meshes/unstructured/types.jl, line 9)]
signature: faces_to_nodes::M

IndirectionMap that maps faces to nodes

[docstring: neighbors (src/meshes/unstructured/types.jl, line 11)]
signature: neighbors::Vector{N}

Neighbors for each face

[docstring: tags (src/meshes/unstructured/types.jl, line 35)]
signature: tags::MeshEntityTags{T}

Tags on cells/faces/nodes

[docstring: z_is_depth (src/meshes/unstructured/types.jl, line 37)]
signature: z_is_depth::Bool

Interpret z coordinate as depths in plots

[docstring: UnstructuredMesh (src/meshes/unstructured/types.jl, line 299)]
signature: function UnstructuredMesh(g::CartesianMesh; warn_1d = true, kwarg...)

    UnstructuredMesh(g::CartesianMesh)

Convert `CartesianMesh` instance to unstructured grid. Note that the mesh must
be 2D and 3D for a 1-to-1 conversion. 1D meshes are implicitly converted to 2D.
