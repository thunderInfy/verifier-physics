# Docstrings from src/meshes/RadialMeshes/radial.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: radial_mesh (src/meshes/RadialMeshes/radial.jl, line 19)]
signature: function radial_mesh(angles, radii; centerpoint = false, kwarg...)

    radial_mesh(angles, radii; centerpoint = false, kwarg...)

Create a radial (polar) mesh with the specified angles and radii.

# Arguments
- `angles`: Either an integer specifying the number of angle segments (will
  create a uniform distribution from 0 to 2π), or a vector of angles in radians
  from 0 to 2π in increasing order.
- `radii`: A vector of radial distances from the center.
- `centerpoint`: Boolean indicating whether to include a point at the center of
  the mesh (default: false). When true, the center becomes a node and the mesh
  is divided into radial sectors all the way to the center. When false, the
  innermost radial ring forms a single cell.

# Returns
An `UnstructuredMesh` instance representing the radial mesh.
