# Docstrings from src/meshes/EmbeddedMeshes/finite-volume.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: compute_half_face_trans (src/meshes/EmbeddedMeshes/finite-volume.jl, line 7)]
signature: function Jutul.compute_half_face_trans(mesh::EmbeddedMesh, cell_centroids, face_centroids, face_areas, perm, aperture, faces, facepos)

    Jutul.compute_half_face_trans(mesh::EmbeddedMesh, cell_centroids, face_centroids, face_areas, perm, faces, facepos)

Compute half-face transmissibilities for finite volume discretization in
embedded meshes.
