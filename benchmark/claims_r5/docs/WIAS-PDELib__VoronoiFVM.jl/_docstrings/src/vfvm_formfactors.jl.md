# Docstrings from src/vfvm_formfactors.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: cellfactors! (src/vfvm_formfactors.jl, line 12)]
signature: function cellfactors!(T::Type{Edge1D}, ::Type{Cartesian1D}, coord, cellnodes, icell, nodefac, edgefac)

$(SIGNATURES)

Calculate node volume  and voronoi surface contributions for cell.

[docstring: bfacefactors! (src/vfvm_formfactors.jl, line 244)]
signature: function bfacefactors!(T::Type{Vertex0D}, ::Type{Cartesian1D}, coord, bfacenodes, ibface, nodefac, edgefac)

$(SIGNATURES)

Calculate node volume  contributions for boundary face.

[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: edgevelocities (src/vfvm_formfactors.jl, line 397)]
signature: function edgevelocities(grid, velofunc::F; kwargs...) where {F}

$(SIGNATURES)

Project velocity onto grid edges.
That is, we compute the path integrals of the given `velofunc` along the 
Voronoi cell edges as provided by [`integrate`](@ref).

[docstring: bfacevelocities (src/vfvm_formfactors.jl, line 450)]
signature: function bfacevelocities(grid::ExtendableGrid{Tc, Ti}, velofunc::F; kwargs...) where {Tc, Ti, F}

$(SIGNATURES)

Similar to [`edgevelocities`](@ref), but for boundary faces.

[docstring: calc_divergences (src/vfvm_formfactors.jl, line 487)]
signature: function calc_divergences(sys, evelo, bfvelo)

$(SIGNATURES)

Calculate for each Voronoi cell associated with a node of sys.grid
the divergence of the velocity field used to obtain `evelo` and `bfvelo` via 
[`edgevelocities`](@ref) and [`bfacevelocities`](@ref) by means of summing
all `evelos` and `bfvelos` per Voronoi cell.

[docstring: bfacenodefactors (src/vfvm_formfactors.jl, line 544)]
signature: bfacenodefactors(sys)

$(SIGNATURES)

Node form factors per boundary face
