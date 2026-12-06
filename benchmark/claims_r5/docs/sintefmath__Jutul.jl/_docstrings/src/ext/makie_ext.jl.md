# Docstrings from src/ext/makie_ext.jl (Julia; signature line and docstring only, code bodies not shown)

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

[docstring: plot_mesh! (src/ext/makie_ext.jl, line 92)]
signature: function plot_mesh!(arg...; kwarg...)

    plot_mesh!(ax, mesh)

Mutating version of `plot_mesh` that plots into an existing Makie `Axis`
instance.

[docstring: plot_mesh_edges (src/ext/makie_ext.jl, line 107)]
signature: function plot_mesh_edges(arg...; kwarg...)

    plot_mesh_edges(mesh; kwarg...)

Plot the edges of all cells on the exterior of a mesh.

[docstring: plot_mesh_edges! (src/ext/makie_ext.jl, line 122)]
signature: function plot_mesh_edges!(arg...; kwarg...)

    plot_mesh_edges!(ax, mesh; kwarg...)

Plot the edges of all cells on the exterior of a mesh into existing Makie
`Axis` `ax`.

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

[docstring: plot_cell_data! (src/ext/makie_ext.jl, line 157)]
signature: function plot_cell_data!(arg...; kwarg...)

    plot_cell_data!(ax, mesh, data; kwarg...)

Mutating version of `plot_cell_data` that plots into an existing Makie `Axis`

[docstring: check_plotting_availability (src/ext/makie_ext.jl, line 182)]
signature: function check_plotting_availability(; throw = true, interactive = false)

    check_plotting_availability(; throw = true, interactive = false)

Check if plotting through at least one `Makie` backend is available in the Julia
session (after package has been loaded by for example `using GLMakie`). The
argument `throw` can be used to control if this function acts as a programmatic
check (`throw=false`) there the return value indicates availability, or if an
error message is to be printed telling the user how to get plotting working
(`throw=true`)

An additional check for specifically `interactive` plots can also be added.
