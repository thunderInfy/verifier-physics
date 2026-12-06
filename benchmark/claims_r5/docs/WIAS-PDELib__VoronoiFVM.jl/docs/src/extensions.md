# [`ExtendableFEMBase`](https://github.com/WIAS-PDELib/ExtendableFEMBase.jl) Extension

The extension for [`ExtendableFEMBase`](https://github.com/WIAS-PDELib/ExtendableFEMBase.jl) extends the functions below for solution types of [`ExtendableFEM`](https://github.com/WIAS-PDELib/ExtendableFEM.jl/).
The name of the extension originates from the solution type `FEVectorBlock` that is defined in `ExtendableFEMBase`.

[docstring: edgevelocities (ext/VoronoiFVMExtendableFEMBaseExt.jl, line 114)]
signature: function VoronoiFVM.edgevelocities(grid::ExtendableGrid, vel::FEVectorBlock; kwargs...)

$(SIGNATURES)

Compute [`VoronoiFVM.edgevelocities`](@ref) for a finite element flow field computed
by [`ExtendableFEM`](https://github.com/WIAS-PDELib/ExtendableFEM.jl).

[docstring: edgevelocities (src/vfvm_formfactors.jl, line 397)]
signature: function edgevelocities(grid, velofunc::F; kwargs...) where {F}

$(SIGNATURES)

Project velocity onto grid edges.
That is, we compute the path integrals of the given `velofunc` along the 
Voronoi cell edges as provided by [`integrate`](@ref).

[docstring: bfacevelocities (ext/VoronoiFVMExtendableFEMBaseExt.jl, line 135)]
signature: function VoronoiFVM.bfacevelocities(grid::ExtendableGrid, vel::FEVectorBlock; kwargs...)

$(SIGNATURES)

Compute [`VoronoiFVM.bfacevelocities`](@ref) for a finite element flow field computed
by [`ExtendableFEM`](https://github.com/WIAS-PDELib/ExtendableFEM.jl).

[docstring: bfacevelocities (src/vfvm_formfactors.jl, line 450)]
signature: function bfacevelocities(grid::ExtendableGrid{Tc, Ti}, velofunc::F; kwargs...) where {Tc, Ti, F}

$(SIGNATURES)

Similar to [`edgevelocities`](@ref), but for boundary faces.
