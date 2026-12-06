# Docstrings from src/gridvisualize.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: gridplot (src/gridvisualize.jl, line 6)]
signature: GridVisualize.gridplot(sys::AbstractSystem; kwargs...)

    gridplot(sys; kwargs...)

Plot grid behind system.

[docstring: gridplot! (src/gridvisualize.jl, line 13)]
signature: GridVisualize.gridplot!(vis, sys::AbstractSystem; kwargs...)

    gridplot!(vis, sys; kwargs...)

Plot grid behind system in visualizer `vis`.

[docstring: scalarplot (src/gridvisualize.jl, line 20)]
signature: function GridVisualize.scalarplot(sys::AbstractSystem, sol::AbstractMatrix; species = 1, scale = 1.0, kwargs...)

    $(TYPEDSIGNATURES)

Plot one species from solution

[docstring: scalarplot! (src/gridvisualize.jl, line 29)]
signature: function GridVisualize.scalarplot!(vis, sys::AbstractSystem, sol::AbstractMatrix; species = 1, scale = 1.0, kwargs...)

    $(TYPEDSIGNATURES)

Plot one species from solution

[docstring: scalarplot (src/gridvisualize.jl, line 38)]
signature: function GridVisualize.scalarplot(

    $(TYPEDSIGNATURES)

Plot one species from transient solution

[docstring: scalarplot! (src/gridvisualize.jl, line 54)]
signature: function GridVisualize.scalarplot!(

    $(TYPEDSIGNATURES)

Plot one species from transient solution

[docstring: plothistory (src/gridvisualize.jl, line 95)]
signature: function plothistory(

    plothistory(tsol; 
                plots=[:timestepsizes,
                       :timestepupdates,
                       :newtonsteps,
                       :newtonupdates], 
                size=(700,600), 
                logmin=1.0e-20,
                Plotter=GridVisualize.default_plotter(),
                kwargs...)

Plot solution history stored in `tsol`. The `plots` argument allows to choose which plots are shown.
