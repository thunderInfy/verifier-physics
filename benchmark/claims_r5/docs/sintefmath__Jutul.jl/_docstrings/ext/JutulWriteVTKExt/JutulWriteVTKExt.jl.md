# Docstrings from ext/JutulWriteVTKExt/JutulWriteVTKExt.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: export_mesh_vtu (ext/JutulWriteVTKExt/JutulWriteVTKExt.jl, line 48)]
signature: function Jutul.export_mesh_vtu(

    Jutul.export_mesh_vtu(mesh, filename; folder = ".", point_data = NamedTuple(), cell_data = NamedTuple())

Export a Jutul `UnstructuredMesh`/`JutulMesh`-compatible mesh to VTK unstructured
format using WriteVTK.jl.

`filename` should be given **without** an extension — the correct extension
(`.vtu` or `.pvd`) is inferred automatically from `cell_data`. Use `folder` to
control the output directory (defaults to the current directory).

The mesh is expected to expose the following fields (as in Jutul's
`UnstructuredMesh`):
- `node_points`
- `faces.cells_to_faces`, `faces.faces_to_nodes`, `faces.neighbors`
- `boundary_faces.cells_to_faces`, `boundary_faces.faces_to_nodes`

The `cell_data` argument can be:
- A `NamedTuple` or `Dict` mapping names to arrays (one value per cell, or a
  matrix with one column per cell), representing a single state.
- A reservoir state `Dict` with keys like `:Pressure`, `:Saturations`, etc.
  (as returned by a single simulation timestep).
- A `Vector` of such state dicts (as returned by `simulate_reservoir`),
  in which case a `.pvd` collection is written with one `.vtu` file per
  timestep.

String vectors with one entry per cell are exported as string cell fields,
for example `cell_data = (component_name = ["Electrolyte", "Separator"],)`.

Matrix fields (e.g. `Saturations` with shape `nphases × ncells`) are
automatically split into one scalar field per row, named `Saturations_1`,
`Saturations_2`, etc.

When the mesh has `z_is_depth = true` (z increases downward, as is common in
reservoir models), the z coordinates are negated on export so that the mesh
appears correctly oriented in ParaView (z-up convention). Set `flip_z = false`
to export raw coordinates instead.

Returns the list of written file paths from `vtk_save`.
