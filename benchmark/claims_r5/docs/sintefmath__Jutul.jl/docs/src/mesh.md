# Meshes and mesh utilities

## Mesh types

Jutul has two main internal mesh types: Cartesian meshes and unstructured meshes. The unstructured format is a general polyhedral mesh format, and a Cartesian mesh can easily be converted to an unstructured mesh. Coarsened meshes can be created by a fine scale mesh and a partition vector.

[docstring: JutulMesh (src/core_types/core_types.jl, line 566)]
signature: abstract type JutulMesh <: JutulDomain end

A mesh is a type of domain that has been discretized. Abstract subtype.

[docstring: CartesianMesh (src/meshes/cart.jl, line 30)]
signature: struct CartesianMesh{D, Δ, O, T} <: FiniteVolumeMesh

    CartesianMesh(dims, [Δ, [origin]])

Create a Cartesian mesh with dimensions specified by the `Tuple` `dims`.

# Arguments
- `dims::Tuple`: Number of grid cells in each direction. For example, `(nx, ny)` will give a 2D grids with `nx` cells in the x-direction.
- `Δ::Tuple=Tuple(ones(length(dims)))`: Equal length to `dims`. First option: A
`Tuple` of scalars where each entry is the length of each cell in that
direction. For example, specifying `(Δx, Δy) for a uniform grid with each grid
cell having area of `Δx*Δy`. Second option: A `Tuple` of vectors where each
entry contains the cell sizes in the direction.
- `origin=zeros(length(dims))`: The origin of the first corner in the grid.

# Examples
Generate a uniform 3D mesh that discretizes a domain of 2 by 3 by 5 units with 3 by 5 by 2 cells:
```julia-repl
julia> CartesianMesh((3, 5, 2), (2.0, 3.0, 5.0))
CartesianMesh (3D) with 3x5x2=30 cells
```

Generate a non-uniform 2D mesh:
```julia-repl
julia> CartesianMesh((2, 3), ([1.0, 2.0], [0.1, 3.0, 2.5]))
CartesianMesh (2D) with 2x3x1=6 cells
```

[docstring: UnstructuredMesh (src/meshes/unstructured/types.jl, line 299)]
signature: function UnstructuredMesh(g::CartesianMesh; warn_1d = true, kwarg...)

    UnstructuredMesh(g::CartesianMesh)

Convert `CartesianMesh` instance to unstructured grid. Note that the mesh must
be 2D and 3D for a 1-to-1 conversion. 1D meshes are implicitly converted to 2D.

[docstring: CoarseMesh (src/meshes/coarse.jl, line 24)]
signature: function CoarseMesh(G, p)

    CoarseMesh(G::JutulMesh, p)

Construct a coarse mesh from a given `JutulMesh` that can be converted to an
`UnstructuredMesh` instance. The second argument `p` should be a partition
Vector with one entry per cell in the original grid that assigns that cell to a
coarse block. Should be one-indexed and the numbering should be sequential and
contain at least one fine cell for each coarse index. This is tested by the
function.

[docstring: MRSTWrapMesh (src/meshes/mrst.jl, line 16)]
signature: function MRSTWrapMesh(G, N = nothing)

    MRSTWrapMesh(G, N = nothing)

Mesh that adapts an exported MRST mesh to the Jutul interface. `G` is assumed to
be read directly from file using `MAT.matread`. The raw exported grid can be
found under the `data` field.


## Plotting functions

Plotting requires that a Makie backend is loaded (typically GLMakie or CairoMakie). The documentation uses `CairoMakie` to work on machines without OpenGL enabled, but if you want fast and interactive plots, `GLMakie` should be preferred.

### Non-mutating

#### Interactive

These can be used to explore data and meshes with a full GUI. They are not really useful without an interactive backend for Makie.

[docstring: plot_interactive (src/ext/makie_ext.jl, line 16)]
signature: function plot_interactive(arg...; kwarg...)

    plot_interactive(mesh, vector_of_dicts; kwarg...)

Launch an interactive plot of a mesh with the given `vector_of_dicts` (or just a
dict). Each dict can have cell data either as vectors (one value per cell) or
matrices (one column per cell). For 3D plots, use `axis_view = :default|:xz|:yz|:xy`
to set the initial camera preset programmatically.

[docstring: plot_explorer (src/ext/makie_ext.jl, line 40)]
signature: function plot_explorer(arg...; kwarg...)

    plot_explorer(mesh::JutulMesh)
    plot_explorer(d::DataDomain)
    plot_explorer(mesh, static::Dict)
    plot_explorer(mesh, static::Dict, dynamic::Vector{Dict})
    plot_explorer(mesh, static = somedict, dynamic = vectorofdicts)
    plot_explorer(mesh, static = somedict, dynamic = vectorofdicts, sens = sensdict)

An interactive 3D plot of a mesh with static and dynamic data that is well
suited for interactive exploration and full screen usage. It also has prettier
defaults than `plot_interactive` and is the recommended way to quickly visualize
a mesh and its data. This plotter supports static data (via the `static`
argument), dynamic data (via the `dynamic` argument), and sensitivity data (via
the `sens` argument, plotted using a special colormap).


#### Programmatic

Plotters that just do the job of plotting something, useful for programmatic constructions of plots.

[docstring: plot_mesh (src/ext/makie_ext.jl, line 76)]
signature: function plot_mesh(arg...; kwarg...)

    plot_mesh(mesh)
    plot_mesh(mesh;
        cells = nothing,
        faces = nothing,
        boundaryfaces = nothing,
        outer = false,
        color = :lightblue,
    )

Plot a `mesh` with uniform colors. Optionally, indices `cells`, `faces` or
`boundaryfaces` can be passed to limit the plotting to a specific selection of
entities.

[docstring: plot_cell_data (src/ext/makie_ext.jl, line 143)]
signature: function plot_cell_data(arg...; kwarg...)

    plot_cell_data(mesh::JutulMesh, data::Vector; kwarg...)
    plot_cell_data(mesh, data;
        cells = nothing,
        faces = nothing,
        boundaryfaces = nothing
    )

Plot cell-wise values (as a vector) on the mesh. Optionally, indices `cells`,
`faces` or `boundaryfaces` can be passed to limit the plotting to a specific
selection of entities.

[docstring: plot_mesh_edges (src/ext/makie_ext.jl, line 107)]
signature: function plot_mesh_edges(arg...; kwarg...)

    plot_mesh_edges(mesh; kwarg...)

Plot the edges of all cells on the exterior of a mesh.


### Mutating

[docstring: plot_mesh! (src/ext/makie_ext.jl, line 92)]
signature: function plot_mesh!(arg...; kwarg...)

    plot_mesh!(ax, mesh)

Mutating version of `plot_mesh` that plots into an existing Makie `Axis`
instance.

[docstring: plot_cell_data! (src/ext/makie_ext.jl, line 157)]
signature: function plot_cell_data!(arg...; kwarg...)

    plot_cell_data!(ax, mesh, data; kwarg...)

Mutating version of `plot_cell_data` that plots into an existing Makie `Axis`

[docstring: plot_mesh_edges! (src/ext/makie_ext.jl, line 122)]
signature: function plot_mesh_edges!(arg...; kwarg...)

    plot_mesh_edges!(ax, mesh; kwarg...)

Plot the edges of all cells on the exterior of a mesh into existing Makie
`Axis` `ax`.


## Example: Cartesian meshes

For example, we can make a small 2D mesh with given physical dimensions and convert it:

```@example cart_mesh
using Jutul
nx = 10
ny = 5
g2d_cart = CartesianMesh((nx, ny), (100.0, 50.0))
```

```@example cart_mesh
g2d = UnstructuredMesh(g2d_cart)
```

We can then plot it, colorizing each cell by its enumeration:

```@example cart_mesh
using CairoMakie
fig, ax, plt = plot_cell_data(g2d, 1:number_of_cells(g2d))
plot_mesh_edges!(ax, g2d)
fig
```

If we want to drill down a bit further, we can make a plot:

We can make a 3D mesh in the same manner:

```@example cart_mesh
nz = 3
g3d = UnstructuredMesh(CartesianMesh((nx, ny, nz), (100.0, 50.0, 30.0)))
```

And plot it the same way:

```@example cart_mesh
using CairoMakie
nc = number_of_cells(g3d)
fig, ax, plt = plot_cell_data(g3d, 1:nc)
plot_mesh_edges!(ax, g3d)
fig
```

We can also plot only a subset of cells:

```@example cart_mesh
using CairoMakie
fig, ax, plt = plot_cell_data(g3d, 1:nc, cells = 1:2:nc)
fig
```

## Mesh API functions

### Queries

[docstring: number_of_cells (src/domains.jl, line 65)]
signature: function number_of_cells(D::Union{DataDomain, DiscretizedDomain})

    number_of_cells(D::Union{DataDomain, DiscretizedDomain})

Get the number of cells in a `DataDomain` or `DiscretizedDomain`.

[docstring: number_of_cells (src/meshes/meshes.jl, line 148)]
signature: number_of_cells(t::JutulMesh)

    number_of_cells(g)::Integer

Get the number of cells in a mesh.

[docstring: number_of_faces (src/domains.jl, line 74)]
signature: function number_of_faces(D::Union{DataDomain, DiscretizedDomain})

    number_of_faces(D::Union{DataDomain, DiscretizedDomain})

Get the number of faces in a `DataDomain` or `DiscretizedDomain`.

[docstring: number_of_faces (src/meshes/meshes.jl, line 155)]
signature: number_of_faces(G)

    number_of_faces(g)::Integer

Get the number of faces in a mesh.

[docstring: number_of_boundary_faces (src/meshes/meshes.jl, line 162)]
signature: function number_of_boundary_faces

    number_of_boundary_faces(g)

Get the number of boundary/exterior faces in a mesh.


### Manipulation

[docstring: extrude_mesh (src/meshes/extruded.jl, line 9)]
signature: function extrude_mesh(m2d::UnstructuredMesh, nlayers::Int; kwarg...)

    extrude_mesh(m2d::UnstructuredMesh, nlayers)
    extrude_mesh(m2d::UnstructuredMesh, [1, 2, 5, 10])

Extrude a 2D mesh into a 3D mesh by adding layers of cells in the z-direction.
The number of layers can be specified as an integer or as an array of depths.
The depths must be in increasing order.

[docstring: extract_submesh (src/meshes/unstructured/utils.jl, line 36)]
signature: function extract_submesh(g::UnstructuredMesh, cells; kwarg...)

    extract_submesh(g::UnstructuredMesh, cells)

Extract a subgrid for a given mesh and a iterable of `cells` to keep.


## Example: Mesh manipulation

We can quickly build new meshes by applying transformations to an already existing mesh. Let us create a Cartesian mesh and extract the cells that lie within a circle:

```@example extrude_submesh
using Jutul, CairoMakie
g = UnstructuredMesh(CartesianMesh((10, 10), (1.0, 1.0)))
geo = tpfv_geometry(g)
keep = Int[]
for c in 1:number_of_cells(g)
    x, y = geo.cell_centroids[:, c]
    if (x - 0.5)^2 + (y - 0.5)^2 < 0.25
        push!(keep, c)
    end
end
subg = extract_submesh(g, keep)
fig, ax, plt = plot_mesh(subg)
plot_mesh_edges!(ax, g, color = :red)
fig
```

We can turn this into a 3D mesh by extruding it, and then tweak the nodes:

```@example extrude_submesh
g3d = Jutul.extrude_mesh(subg, 20)
for node in eachindex(subg.node_points)
    g3d.node_points[node] += 0.01*rand(3)
end
fig, ax, plt = plot_mesh(g3d)
fig
```

### Geometry

[docstring: TwoPointFiniteVolumeGeometry (src/meshes/meshes.jl, line 28)]
signature: struct TwoPointFiniteVolumeGeometry <: JutulGeometry

    TwoPointFiniteVolumeGeometry(neighbors, areas, volumes, normals, cell_centers, face_centers)

Store two-point geometry information for a given list of `neighbors` specified as a `2` by `n` matrix
where `n` is the number of faces such that face `i` connectes cells `N[1, i]` and `N[2, i]`.

The two-point finite-volume geometry contains the minimal set of geometry information
required to compute standard finite-volume discretizations.

[docstring: tpfv_geometry (src/meshes/meshes.jl, line 17)]
signature: function tpfv_geometry end

    tpfv_geometry(g)

Generate two-point finite-volume geometry for a given grid, if supported.

See also [`TwoPointFiniteVolumeGeometry`](@ref).

[docstring: find_enclosing_cells (src/meshes/trajectories.jl, line 60)]
signature: function find_enclosing_cells(

    find_enclosing_cells(G, traj; geometry = tpfv_geometry(G), extra_out = false)

Find the cell indices of cells in the mesh `G` that are intersected by a given
piecewise linear trajectory `traj`. `traj` can be either a matrix with equal
number of columns as dimensions in G (i.e. three columns for 3D) or a `Vector`
of `SVector` instances with the same length.

The cells are returned in the order they are first visited when traversing the
trajectory from the first to the last point.

The search is done by computing the intersections between each segment of the
trajectory and the faces of the mesh. The crossing direction at each face
determines which cell the trajectory enters, so that each part of the
trajectory between two consecutive face intersections can be assigned to a
single cell. A uniform background grid of buckets is used to limit the number of
faces that must be checked for each segment.

The optional argument `geometry` is used to define the centroids and normals
used in the calculations. You can precompute this if you need to perform many
searches.

If `extra_out = true`, the function returns `(cells, extra)` where `extra` is a
`Dict` with the following per-cell entries (ordered as `cells`):
- `:lengths`: Length of the trajectory inside the cell.
- `:direction`: Mean direction of the trajectory inside the cell, scaled so that
  `direction .* lengths` is the vector sum of the subsegments inside the cell.
- `:normed_direction`: The vector sum of the subsegments divided by the
  dimensions of the cell.
- `:centroids`: Length-weighted centroid of the subsegments inside the cell.

`use_boundary` is by default set to `false`. If set to true, the boundary
normals from the geometry are used to determine if the trajectory enters or
exits the mesh at a boundary face. This requires that the boundary normals are
oriented outwards, which is currently not the case for all meshes from
downstream packages. Otherwise, the vector from the cell centroid to the
boundary face centroid is used.

`atol` is the tolerance used when checking if faces are inside the bounding box
of the trajectory.

`cells` can be used to limit the search to a subset of cells in the mesh. By
default all cells are used. Faces between a cell in the subset and a cell
outside it are treated as boundary faces.

The keyword arguments `n` and `limit_box` are retained for backwards
compatibility and have no effect.

[docstring: cells_inside_bounding_box (src/meshes/trajectories.jl, line 627)]
signature: function cells_inside_bounding_box(G::UnstructuredMesh, low_bb, high_bb; algorithm = :box, atol = 0.01)

cells_inside_bounding_box(G::UnstructuredMesh, low_bb, high_bb; algorithm = :box, atol = 0.01)


## Example: Cell intersection

```@example
using CairoMakie, Jutul
# 3D mesh
G = CartesianMesh((4, 4, 5), (100.0, 100.0, 100.0))
trajectory = [
    50.0 25.0 1;
    55 35.0 25;
    65.0 40.0 50.0;
    70.0 70.0 90.0
]

cells = Jutul.find_enclosing_cells(G, trajectory)

# Optional plotting, requires Makie:
fig, ax, plt = Jutul.plot_mesh_edges(G)
plot_mesh!(ax, G, cells = cells, alpha = 0.5, transparency = true)
lines!(ax, trajectory, linewidth = 10)
fig
```

2D version:

```@example
using CairoMakie, Jutul
# 2D mesh
G = CartesianMesh((50, 50), (1.0, 2.0))
trajectory = [
    0.1 0.1;
    0.2 0.4;
    0.3 1.2
]
fig, ax, plt = Jutul.plot_mesh_edges(G)
cells = Jutul.find_enclosing_cells(G, trajectory)
# Plotting, needs Makie
fig, ax, plt = Jutul.plot_mesh_edges(G)
plot_mesh!(ax, G, cells = cells, alpha = 0.5, transparency = true)
lines!(ax, trajectory[:, 1], trajectory[:, 2], linewidth = 3)
fig
```

## Mesh generation

### Gmsh support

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

[docstring: mesh_from_gmsh (src/ext/gmsh_ext.jl, line 14)]
signature: function mesh_from_gmsh

    G = mesh_from_gmsh(pth)
    G = mesh_from_gmsh()
    G = mesh_from_gmsh(pth; verbose = true)

Parse a Gmsh file and return a Jutul `UnstructuredMesh` (in 3D only). Requires
the Gmsh.jl package to be loaded. If no path is provided in `pth` it is assumed
that you are managing the Gmsh state manually and it will use the current
selected mesh inside Gmsh. Please note that Gmsh is GPL licensed unless you have
obtained another type of license from the authors.


### Radial mesh

```@example radial
using Jutul, CairoMakie
import Jutul.RadialMeshes: radial_mesh
import Jutul: plot_mesh_edges
nangle = 10
radii = [0.2, 0.5, 1.0]
m = radial_mesh(nangle, radii; centerpoint = true)
plot_mesh_edges(m)
```

Radial meshes can still be indexed as Cartesian meshes:

```@example radial
IJ = map(i -> cell_ijk(m, i), 1:number_of_cells(m))
```

```@example radial
fig, ax, plt = plot_cell_data(m, map(first, IJ))
fig
```

```@example radial
fig, ax, plt = plot_cell_data(m, map(ijk -> ijk[2], IJ))
fig
```

We can also plot the faces by using the nodes together with standard Makie plotting calls. We regenerate the mesh and make it contain a single cell in the middle before plotting it:

```@example radial
m = radial_mesh(nangle, radii; centerpoint = false)
ncells = number_of_cells(m)
fig, ax, plt = plot_cell_data(m, 1:ncells, alpha = 0.25)
scatter!(ax, m.node_points)
for face in 1:number_of_faces(m)
    n1, n2 = m.faces.faces_to_nodes[face]
    pt1 = m.node_points[n1]
    pt2 = m.node_points[n2]
    lines!(ax, [pt1, pt2], color = :red)
end

for bface in 1:number_of_boundary_faces(m)
    n1, n2 = m.boundary_faces.faces_to_nodes[bface]
    pt1 = m.node_points[n1]
    pt2 = m.node_points[n2]
    lines!(ax, [pt1, pt2], color = :blue)
end
fig
```

We can also zoom in on a single cell and plot the oriented normals:

```@example radial
using LinearAlgebra
geo = tpfv_geometry(m)
cellno = 1
fig, ax, plt = plot_mesh(m, cells = cellno)
for face in m.faces.cells_to_faces[cellno]
    n1, n2 = m.faces.faces_to_nodes[face]
    @info "Interior edge $n1 to $n2"
    pt1 = m.node_points[n1]
    pt2 = m.node_points[n2]
    lines!(ax, [pt1, pt2], color = :red)
    midpt = (pt1 + pt2) / 2
    if m.faces.neighbors[face][1] == cellno
        sgn = 1
    else
        sgn = -1
    end
    lines!(ax, [midpt, midpt + sgn*norm(pt2 - pt1, 2)*geo.normals[:, face]], color = :orange)
end
for bface in m.boundary_faces.cells_to_faces[cellno]
    n1, n2 = m.boundary_faces.faces_to_nodes[bface]
    @info "Exterior edge $n1 to $n2"
    pt1 = m.node_points[n1]
    pt2 = m.node_points[n2]
    lines!(ax, [pt1, pt2], color = :blue)
    midpt = (pt1 + pt2) / 2
    lines!(ax, [midpt, midpt + norm(pt2 - pt1, 2)*geo.boundary_normals[:, bface]], color = :green)
end
scatter!(ax, m.node_points)
fig
```

### Spiral meshes

[docstring: spiral_mesh (src/meshes/RadialMeshes/spiral.jl, line 7)]
signature: function spiral_mesh(n_angular_sections = 10, nrotations = 5; spacing = 0, start = 2π, A = 1.0, C = 0.0, kwarg...)

    mesh = spiral_mesh(10, 3, spacing = [0.0, 0.5, 1.0])

Spiral mesh generator. Generates a spiral mesh in 2D with an optional "spacing"
subdiscretization between each segment.


```@example spiral
using Jutul, CairoMakie
import Jutul.RadialMeshes: spiral_mesh
n_angular_sections = 10
nrotations = 4
spacing = [0.0, 0.5, 1.0]
rmesh = spiral_mesh(n_angular_sections, nrotations, spacing = spacing)
num_cells = number_of_cells(rmesh)

fig, ax, plt = plot_cell_data(rmesh, 1:number_of_cells(rmesh))
fig
```

[docstring: spiral_mesh_tags (src/meshes/RadialMeshes/utils.jl, line 7)]
signature: function spiral_mesh_tags(rmesh, spacing = missing)

    spiral_mesh_tags(rmesh, spacing = missing)

Get the tags for a spiral mesh. If spacing is provided, it will also return the
spacing and winding tags.


```@example spiral
import Jutul.RadialMeshes: spiral_mesh_tags
tags = spiral_mesh_tags(rmesh, spacing)
fig = Figure(size = (400, 1800))
for (figno, pp) in enumerate(pairs(tags))
    k, val = pp
    ax = Axis(fig[figno, 1], title = "Spiral tag $k")
    plot_cell_data!(ax, rmesh, val)
end
fig
```
