# Docstrings from ext/JutulGmshExt/interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: mesh_from_gmsh (ext/JutulGmshExt/interface.jl, line 53)]
signature: function Jutul.mesh_from_gmsh(

    Jutul.mesh_from_gmsh("path/to/file.geo"; manage_gmsh = true, verbose = false)
    Jutul.mesh_from_gmsh(; verbose = false)

Convert Gmsh mesh file to Jutul mesh. If `manage_gmsh` is true, the Gmsh API is
initialized and finalized automatically. Otherwise, the user is responsible for
calling `Gmsh.initialize()` and `Gmsh.finalize()` before and after this
function, respectively.

Without a path, the currently loaded Gmsh model is converted, and the caller is
responsible for initializing and finalizing Gmsh. Additional keyword arguments
are forwarded to `UnstructuredMesh`.

With `remove_faces = true` (the default), collapsed edges are removed from faces,
allowing quads to become triangles. Faces with fewer than three distinct vertices,
backtracking faces, and coincident faces within a cell are skipped. Cells with no
remaining faces are omitted from the returned mesh.

The returned mesh's `cell_map[i]` is the original index of cell `i` in the Gmsh
cell ordering before preprocessing. Removed cells leave gaps in this mapping,
regardless of `preserve_order`.

To use this function, you need to have the Gmsh library installed and loaded by
calling `using Gmsh`. Please note that, unlike Jutul, Gmsh is GPL licensed
software, and you should comply with the license terms when using it in your
projects.

# Keyword arguments
- `argv::Vector{String}`: Command-line arguments to pass to Gmsh during
  initialization when a path is provided. Defaults to `String[]`. Example:
  `["-v", "2"]` to set verbosity level to 2.
- `manage_gmsh::Bool`: Whether to initialize and finalize Gmsh automatically
  when a path is provided. Defaults to `true`.
- `verbose::Bool`: Whether to print messages about the mesh parsing process.
  Defaults to `false`.
- `reverse_z::Bool`: Whether to negate the z-coordinates of the mesh nodes.
  Defaults to `false`.
- `z_is_depth::Bool`: Whether to interpret z-coordinates as depth (positive
  downwards) in plots, passed onto the mesh constructor. Defaults to `false`.
- `remove_duplicate_nodes::Bool`: Whether to merge duplicate nodes before
  parsing the mesh. Defaults to `true`.
- `remove_duplicate_elements::Bool`: Whether to remove duplicate mesh elements
  before parsing the mesh. Defaults to `true`.
- `remove_faces::Bool`: Whether to normalize collapsed faces, skip invalid or
  coincident faces within cells, and omit cells with no remaining faces. Defaults
  to `true`.
- `preserve_order::Bool`: Whether to preserve the original relative ordering of
  retained cells based on the Gmsh tags. Defaults to `false`.
- `process_at_origin::Bool`: Whether to temporarily subtract each coordinate's
  minimum during Gmsh processing, then restore the translation in the returned
  mesh. Defaults to `false`.
