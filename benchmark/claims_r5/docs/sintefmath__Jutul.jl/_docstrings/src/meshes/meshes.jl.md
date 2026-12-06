# Docstrings from src/meshes/meshes.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: tpfv_geometry (src/meshes/meshes.jl, line 17)]
signature: function tpfv_geometry end

    tpfv_geometry(g)

Generate two-point finite-volume geometry for a given grid, if supported.

See also [`TwoPointFiniteVolumeGeometry`](@ref).

[docstring: TwoPointFiniteVolumeGeometry (src/meshes/meshes.jl, line 28)]
signature: struct TwoPointFiniteVolumeGeometry <: JutulGeometry

    TwoPointFiniteVolumeGeometry(neighbors, areas, volumes, normals, cell_centers, face_centers)

Store two-point geometry information for a given list of `neighbors` specified as a `2` by `n` matrix
where `n` is the number of faces such that face `i` connectes cells `N[1, i]` and `N[2, i]`.

The two-point finite-volume geometry contains the minimal set of geometry information
required to compute standard finite-volume discretizations.

[docstring: neighbors (src/meshes/meshes.jl, line 30)]
signature: neighbors

Neighbor list 2 x nf for interior faces

[docstring: areas (src/meshes/meshes.jl, line 32)]
signature: areas

Area of interior faces

[docstring: volumes (src/meshes/meshes.jl, line 34)]
signature: volumes

Volumes of cells

[docstring: normals (src/meshes/meshes.jl, line 36)]
signature: normals

Unit-normalized normals for each face

[docstring: cell_centroids (src/meshes/meshes.jl, line 38)]
signature: cell_centroids

Cell centroids

[docstring: face_centroids (src/meshes/meshes.jl, line 40)]
signature: face_centroids

Face centroids for interior faces

[docstring: half_face_cells (src/meshes/meshes.jl, line 42)]
signature: half_face_cells

Half face map to cells

[docstring: half_face_faces (src/meshes/meshes.jl, line 44)]
signature: half_face_faces

Half face map to faces

[docstring: boundary_areas (src/meshes/meshes.jl, line 46)]
signature: boundary_areas

Boundary face areas

[docstring: boundary_centroids (src/meshes/meshes.jl, line 48)]
signature: boundary_centroids

Centroid of boundary faces

[docstring: boundary_normals (src/meshes/meshes.jl, line 50)]
signature: boundary_normals

Boundary face normals

[docstring: boundary_neighbors (src/meshes/meshes.jl, line 52)]
signature: boundary_neighbors

Boundary cell neighbors

[docstring: dim (src/meshes/meshes.jl, line 141)]
signature: dim(t::JutulMesh)

    dim(g)::Integer

Get the dimension of a mesh.

[docstring: number_of_cells (src/meshes/meshes.jl, line 148)]
signature: number_of_cells(t::JutulMesh)

    number_of_cells(g)::Integer

Get the number of cells in a mesh.

[docstring: number_of_faces (src/meshes/meshes.jl, line 155)]
signature: number_of_faces(G)

    number_of_faces(g)::Integer

Get the number of faces in a mesh.

[docstring: number_of_boundary_faces (src/meshes/meshes.jl, line 162)]
signature: function number_of_boundary_faces

    number_of_boundary_faces(g)

Get the number of boundary/exterior faces in a mesh.
