# Docstrings from src/meshes/EmbeddedMeshes/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: EmbeddedMesh (src/meshes/EmbeddedMeshes/types.jl, line 17)]
signature: struct EmbeddedMesh <: Jutul.FiniteVolumeMesh

    EmbeddedMesh <: FiniteVolumeMesh

A mesh type for representing embedded lower-dimensional features (such as
fractures or faults) within a computational domain. The mesh consists of
interconnected faces.

# Fields
- `unstructured_mesh::UnstructuredMesh`: The underlying unstructured mesh representation
- `parent_faces::Vector{Int}`: Indices of the parent mesh faces that make up the embedded mesh
- `intersection_neighbors::Vector{Vector{Int}}`: Embedded mesh cells grouped per intersection
- `intersection_faces::Vector{Vector{Int}}`: Face indices per intersection, aligned with
  `intersection_neighbors`. For `:remove`, these are boundary face indices; for `:star_delta`
  and `:keep`, these are internal face indices.
- `intersection_cells::Vector{Int}`: Embedded mesh cell indices created for kept intersections

[docstring: EmbeddedMesh (src/meshes/EmbeddedMeshes/types.jl, line 47)]
signature: function EmbeddedMesh(mesh::UnstructuredMesh, faces; intersection_strategy = :star_delta)

    EmbeddedMesh(mesh::UnstructuredMesh, faces)

Construct an embedded mesh from selected faces of an unstructured mesh.

# Arguments
- `mesh::UnstructuredMesh`: Parent mesh containing the faces
- `faces`: Collection of face indices to include in the embedded mesh

# Keyword arguments
- `intersection_strategy::Symbol = :keep`: Strategy for handling intersections.
    - `:star_delta` (default): Intersections with three or more faces are split
      into pairwise internal connections.
    - `:remove`: Intersections are removed by duplicating the intersecting edge
      as a boundary edge for each face.
    - `:keep`: Intersections are kept as-is, with an additional cell created for
      each intersection and connected to all intersecting faces.

# Returns
- `EmbeddedMesh`: Embedded mesh made up of the specified faces.

[docstring: make_mesh_from_faces (src/meshes/EmbeddedMeshes/types.jl, line 65)]
signature: function make_mesh_from_faces(mesh, faces; intersection_strategy = :star_delta)

    make_mesh_from_faces(mesh, faces)

Helper for EmbeddedMesh constructor.
